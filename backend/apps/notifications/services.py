from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from apps.academics.models import StudentGroupMembership
from apps.announcements.models import Announcement, AnnouncementStudentTarget
from apps.notifications.fcm import send_notification_push  # noqa: F401
from apps.notifications.models import Device, Notification, NotificationReceipt

User = get_user_model()


def resolve_announcement_recipient_student_ids(announcement: Announcement) -> list:
    """
    Resolves the deduplicated list of active student user IDs eligible to receive
    a notification for `announcement` at publishing time:
    - If `target_all_students=True`: all active student accounts.
    - Otherwise: active students in targeted active `AcademicGroup`s UNION
      targeted active individual students.
    """
    if announcement.target_all_students:
        return list(
            User.objects.filter(
                user_type=User.UserType.STUDENT,
                is_active=True,
            ).values_list("id", flat=True)
        )

    group_student_ids = set(
        StudentGroupMembership.objects.filter(
            academic_group__announcement_targets__announcement=announcement,
            academic_group__is_active=True,
            is_active=True,
            student__user_type=User.UserType.STUDENT,
            student__is_active=True,
        ).values_list("student_id", flat=True)
    )
    direct_student_ids = set(
        AnnouncementStudentTarget.objects.filter(
            announcement=announcement,
            student__user_type=User.UserType.STUDENT,
            student__is_active=True,
        ).values_list("student_id", flat=True)
    )
    return list(group_student_ids | direct_student_ids)


def create_notification_for_announcement(announcement: Announcement) -> Notification:
    """
    Atomically creates one `Notification` and deduplicated `NotificationReceipt`
    records for all eligible student recipients at announcement publishing time.
    Prevents duplicate notifications for the same announcement.
    """
    with transaction.atomic():
        existing = Notification.objects.filter(announcement=announcement).first()
        if existing is not None:
            return existing

        notification = Notification(
            announcement=announcement,
            title=announcement.title,
            message=announcement.content,
        )
        notification.save()

        recipient_ids = resolve_announcement_recipient_student_ids(announcement)
        if recipient_ids:
            receipts = [
                NotificationReceipt(
                    notification=notification,
                    student_id=student_id,
                )
                for student_id in recipient_ids
            ]
            NotificationReceipt.objects.bulk_create(receipts, ignore_conflicts=True)

        return notification


def get_student_notification_receipts(student):
    """
    Returns all `NotificationReceipt` records belonging to `student`, newest first,
    preloading notification, announcement, and department to avoid N+1 queries.
    """
    return (
        NotificationReceipt.objects.filter(student=student)
        .select_related(
            "notification",
            "notification__announcement",
            "notification__announcement__department",
        )
        .order_by("-created_at")
    )


def get_student_unread_count(student) -> int:
    """
    Returns the count of unread `NotificationReceipt` records for `student`.
    """
    return NotificationReceipt.objects.filter(
        student=student,
        read_at__isnull=True,
    ).count()


def mark_receipt_as_read(*, student, receipt: NotificationReceipt) -> NotificationReceipt:
    """
    Marks a student's `NotificationReceipt` as read.
    Rejects attempts by another user with `PermissionDenied`.
    """
    if receipt.student_id != student.id:
        raise PermissionDenied(
            "You do not have permission to modify this notification receipt."
        )
    receipt.mark_as_read()
    return receipt


def register_or_update_device(
    *,
    user,
    fcm_token: str,
    platform: str,
) -> tuple[Device, bool]:
    """
    Registers a new mobile `Device` for `user` or updates an existing `Device`
    matching `fcm_token` (reactivating and assigning ownership to `user`).
    Never logs or exposes `fcm_token`.
    """
    clean_token = (fcm_token or "").strip()
    if not clean_token:
        raise ValidationError({"fcm_token": "FCM registration token cannot be blank."})

    clean_platform = (platform or "").strip().lower()
    if clean_platform not in Device.Platform.values:
        raise ValidationError(
            {"platform": "Platform must be either 'android' or 'ios'."}
        )

    with transaction.atomic():
        existing = Device.objects.filter(fcm_token=clean_token).first()
        if existing is not None:
            existing.user = user
            existing.platform = clean_platform
            existing.is_active = True
            existing.save()
            return existing, False

        device = Device(
            user=user,
            fcm_token=clean_token,
            platform=clean_platform,
            is_active=True,
        )
        device.save()
        return device, True


def deactivate_user_device(*, user, device: Device) -> Device:
    """
    Deactivates `device` after verifying that `user` owns it.
    """
    if device.user_id != user.id:
        raise PermissionDenied(
            "You do not have permission to deactivate another user's device."
        )
    if device.is_active:
        device.is_active = False
        device.save(update_fields=["is_active", "updated_at"])
    return device
