import logging
import threading
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import connections
from django.utils import timezone
from firebase_admin import exceptions as firebase_exceptions, messaging
from apps.announcements.models import Announcement
from apps.notifications.firebase import initialize_firebase_app
from apps.notifications.models import (
    Device,
    Notification,
    NotificationDeviceDelivery,
    NotificationReceipt,
)

logger = logging.getLogger(__name__)

FCM_MULTICAST_BATCH_SIZE = 500
ASYNEX_ANNOUNCEMENTS_CHANNEL_ID = "asynex_announcements"
INVALID_TOKEN_ERROR_CODES = {
    "UNREGISTERED",
    "SENDER_ID_MISMATCH",
    "registration-token-not-registered",
    "invalid-registration-token",
    "mismatched-credential",
}
INVALID_TOKEN_MESSAGE_MARKERS = (
    "registration token",
    "not a valid fcm",
    "invalid-registration-token",
    "registration-token-not-registered",
)


def _chunk_tokens(tokens: list[str], batch_size: int) -> list[list[str]]:
    return [tokens[i : i + batch_size] for i in range(0, len(tokens), batch_size)]


def _is_invalid_token_error(exc: Exception | None) -> bool:
    """
    Returns True only when `exc` clearly indicates an invalid, unregistered,
    or mismatched FCM registration token. A general `InvalidArgumentError`
    (e.g. bad payload/TTL) must NOT deactivate a valid device token.
    """
    if exc is None:
        return False
    if isinstance(
        exc,
        (
            messaging.UnregisteredError,
            messaging.SenderIdMismatchError,
        ),
    ):
        return True

    err_code = str(getattr(exc, "code", "") or "")
    if err_code in INVALID_TOKEN_ERROR_CODES:
        return True

    if isinstance(exc, firebase_exceptions.InvalidArgumentError):
        msg = str(exc).lower()
        return any(marker in msg for marker in INVALID_TOKEN_MESSAGE_MARKERS)

    return False


def send_notification_push(
    notification: Notification,
    *,
    dry_run: bool = False,
    batch_size: int = FCM_MULTICAST_BATCH_SIZE,
) -> dict:
    """
    Sends push notifications via Firebase Cloud Messaging (FCM) for a
    `Notification` linked to a PUBLISHED `Announcement`.

    Rules enforced:
    - Only sends notifications belonging to `Announcement.Status.PUBLISHED`.
    - Resolves recipients from existing `NotificationReceipt` records.
    - Sends to all active registered `Device`s of those recipients in batches
      of up to `batch_size` (default 500).
    - Deactivates invalid/unregistered device tokens safely.
    - Never deletes `Notification` or alters `NotificationReceipt.read_at`.
    - Never logs or prints Firebase credentials or device tokens.
    - Supports `dry_run=True` without making any Firebase network calls.
    """
    if batch_size <= 0 or batch_size > FCM_MULTICAST_BATCH_SIZE:
        raise ValidationError(
            {
                "batch_size": (
                    f"Batch size must be between 1 and {FCM_MULTICAST_BATCH_SIZE}."
                )
            }
        )

    announcement = notification.announcement
    if announcement.status != Announcement.Status.PUBLISHED:
        raise ValidationError(
            {
                "announcement": (
                    "Push notifications can only be sent for published announcements."
                )
            }
        )

    if not dry_run and notification.push_dispatched_at is not None:
        logger.info(
            "Push delivery already dispatched for notification %s; skipping duplicate.",
            notification.id,
        )
        return {
            "notification_id": str(notification.id),
            "dry_run": False,
            "already_dispatched": True,
            "target_students_count": 0,
            "target_devices_count": 0,
            "batches_count": 0,
            "sent_count": 0,
            "failed_count": 0,
            "deactivated_devices_count": 0,
        }

    recipient_student_ids = list(
        NotificationReceipt.objects.filter(notification=notification)
        .values_list("student_id", flat=True)
        .distinct()
    )

    if not recipient_student_ids:
        return {
            "notification_id": str(notification.id),
            "dry_run": dry_run,
            "already_dispatched": False,
            "target_students_count": 0,
            "target_devices_count": 0,
            "batches_count": 0,
            "sent_count": 0,
            "failed_count": 0,
            "deactivated_devices_count": 0,
        }

    eligible_devices_qs = Device.objects.filter(
        user_id__in=recipient_student_ids,
        is_active=True,
        user__is_active=True,
    )
    if not dry_run:
        eligible_devices_qs = eligible_devices_qs.exclude(
            push_deliveries__notification=notification,
            push_deliveries__status=NotificationDeviceDelivery.DeliveryStatus.SENT,
        )

    device_rows = list(eligible_devices_qs.values_list("id", "fcm_token"))

    # Deduplicate tokens while preserving order and mapping token -> device_id
    token_to_device_id: dict = {}
    tokens: list[str] = []
    for device_id, raw_token in device_rows:
        if raw_token and raw_token not in token_to_device_id:
            token_to_device_id[raw_token] = device_id
            tokens.append(raw_token)

    batches = _chunk_tokens(tokens, batch_size) if tokens else []

    if dry_run:
        return {
            "notification_id": str(notification.id),
            "dry_run": True,
            "target_students_count": len(recipient_student_ids),
            "target_devices_count": len(tokens),
            "batches_count": len(batches),
            "sent_count": 0,
            "failed_count": 0,
            "deactivated_devices_count": 0,
        }

    if not tokens:
        return {
            "notification_id": str(notification.id),
            "dry_run": False,
            "already_dispatched": False,
            "target_students_count": len(recipient_student_ids),
            "target_devices_count": 0,
            "batches_count": 0,
            "sent_count": 0,
            "failed_count": 0,
            "deactivated_devices_count": 0,
        }

    app = initialize_firebase_app(raise_on_missing=False)
    if app is None:
        logger.warning(
            "Firebase Admin SDK is not initialized; push send skipped for notification %s.",
            notification.id,
        )
        return {
            "notification_id": str(notification.id),
            "dry_run": False,
            "already_dispatched": False,
            "target_students_count": len(recipient_student_ids),
            "target_devices_count": len(tokens),
            "batches_count": len(batches),
            "sent_count": 0,
            "failed_count": len(tokens),
            "deactivated_devices_count": 0,
        }

    sent_count = 0
    failed_count = 0
    retryable_failures = 0
    invalid_tokens: list[str] = []
    succeeded_device_ids = []

    data_payload = {
        "type": "announcement",
        "notification_id": str(notification.id),
        "announcement_id": str(notification.announcement_id),
    }

    for batch_tokens in batches:
        multicast_message = messaging.MulticastMessage(
            notification=messaging.Notification(
                title=notification.title,
                body=notification.message[:200],
            ),
            data=data_payload,
            android=messaging.AndroidConfig(
                notification=messaging.AndroidNotification(
                    channel_id=ASYNEX_ANNOUNCEMENTS_CHANNEL_ID,
                )
            ),
            tokens=batch_tokens,
        )
        try:
            batch_response = messaging.send_each_for_multicast(
                multicast_message,
                app=app,
            )
        except Exception:
            logger.warning(
                "Firebase multicast send failed for notification %s (%d devices in batch).",
                notification.id,
                len(batch_tokens),
            )
            failed_count += len(batch_tokens)
            retryable_failures += len(batch_tokens)
            continue

        for token, resp in zip(batch_tokens, batch_response.responses):
            if resp.success:
                sent_count += 1
                device_id = token_to_device_id.get(token)
                if device_id is not None:
                    succeeded_device_ids.append(device_id)
            else:
                failed_count += 1
                if _is_invalid_token_error(getattr(resp, "exception", None)):
                    invalid_tokens.append(token)
                else:
                    retryable_failures += 1

    if succeeded_device_ids:
        NotificationDeviceDelivery.objects.bulk_create(
            [
                NotificationDeviceDelivery(
                    notification=notification,
                    device_id=device_id,
                    status=NotificationDeviceDelivery.DeliveryStatus.SENT,
                )
                for device_id in succeeded_device_ids
            ],
            ignore_conflicts=True,
        )

    deactivated_count = 0
    if invalid_tokens:
        deactivated_count = Device.objects.filter(
            fcm_token__in=invalid_tokens,
            is_active=True,
        ).update(is_active=False)

    # Mark notification fully dispatched ONLY when zero retryable failures remain.
    # If transient errors occurred, push_dispatched_at stays NULL so retries can
    # safely re-attempt only the failed active devices without duplicating sent ones.
    if retryable_failures == 0:
        Notification.objects.filter(
            pk=notification.pk,
            push_dispatched_at__isnull=True,
        ).update(push_dispatched_at=timezone.now())

    return {
        "notification_id": str(notification.id),
        "dry_run": False,
        "already_dispatched": False,
        "target_students_count": len(recipient_student_ids),
        "target_devices_count": len(tokens),
        "batches_count": len(batches),
        "sent_count": sent_count,
        "failed_count": failed_count,
        "deactivated_devices_count": deactivated_count,
    }


def _deliver_notification_push_safely(notification_id, *, close_connections: bool) -> None:
    try:
        notification = (
            Notification.objects.select_related("announcement")
            .filter(pk=notification_id)
            .first()
        )
        if notification is None:
            return
        send_notification_push(notification)
    except Exception:
        logger.warning(
            "Unexpected error during automatic FCM push delivery for notification %s.",
            notification_id,
        )
    finally:
        if close_connections:
            connections.close_all()


def dispatch_notification_push(notification_id) -> None:
    """
    Dispatches automatic FCM push delivery for `notification_id`.
    Runs in a non-daemon background thread when `settings.FCM_PUSH_ASYNC` is True
    so publishing requests are not blocked while graceful worker shutdown can wait
    for in-flight push requests, and never raises to callers.
    """
    if getattr(settings, "FCM_PUSH_ASYNC", True):
        worker = threading.Thread(
            target=_deliver_notification_push_safely,
            args=(notification_id,),
            kwargs={"close_connections": True},
            daemon=False,
        )
        worker.start()
        return

    _deliver_notification_push_safely(notification_id, close_connections=False)
