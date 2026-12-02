import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Device(models.Model):
    """
    Stores a user's registered mobile device and Firebase FCM token for future
    push notification delivery.

    Rules enforced:
    - Multiple devices per user are supported.
    - `fcm_token` is globally unique.
    - Never expose `fcm_token` in `__str__`, logs, API responses, or admin lists.
    """

    class Platform(models.TextChoices):
        ANDROID = "android", "Android"
        IOS = "ios", "iOS"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_devices",
        verbose_name="User",
    )
    fcm_token = models.CharField(
        max_length=512,
        unique=True,
        db_index=True,
        verbose_name="FCM Registration Token",
        help_text="Unique Firebase Cloud Messaging registration token (kept confidential).",
    )
    platform = models.CharField(
        max_length=16,
        choices=Platform.choices,
        db_index=True,
        verbose_name="Platform",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Updated At",
    )

    class Meta:
        db_table = "notifications_devices"
        verbose_name = "Device"
        verbose_name_plural = "Devices"
        ordering = ["-updated_at", "-created_at"]

    def __str__(self) -> str:
        status_label = "active" if self.is_active else "inactive"
        return f"{self.user.login_id} — {self.get_platform_display()} ({status_label})"

    def clean(self) -> None:
        super().clean()
        if self.fcm_token:
            self.fcm_token = self.fcm_token.strip()
        if not self.fcm_token:
            raise ValidationError({"fcm_token": "FCM registration token cannot be blank."})

        if self.platform not in self.Platform.values:
            raise ValidationError(
                {"platform": "Platform must be either 'android' or 'ios'."}
            )

        if self.fcm_token:
            duplicate_qs = Device.objects.filter(fcm_token=self.fcm_token).exclude(
                pk=self.pk
            )
            if duplicate_qs.exists():
                raise ValidationError(
                    {"fcm_token": "This FCM registration token is already registered."}
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class Notification(models.Model):
    """
    Represents a single notification event linked to a published `Announcement`.

    Rules enforced:
    - One-to-one relationship with `announcements.Announcement` prevents duplicate
      notification events for the same announcement.
    - Preserves notification history (`on_delete=models.PROTECT`).
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    announcement = models.OneToOneField(
        "announcements.Announcement",
        on_delete=models.PROTECT,
        related_name="notification",
        verbose_name="Announcement",
    )
    title = models.CharField(
        max_length=200,
        verbose_name="Title",
    )
    message = models.TextField(
        verbose_name="Message",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        verbose_name="Created At",
    )
    push_dispatched_at = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True,
        verbose_name="Push Dispatched At",
        help_text="Timestamp when FCM push delivery was claimed/dispatched to prevent duplicates.",
    )

    class Meta:
        db_table = "notifications_notifications"
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Notification: {self.title}"

    def clean(self) -> None:
        super().clean()
        if self.title:
            self.title = self.title.strip()
        if self.message:
            self.message = self.message.strip()

        if not self.title:
            raise ValidationError({"title": "Notification title cannot be blank."})
        if not self.message:
            raise ValidationError({"message": "Notification message cannot be blank."})

        if self.announcement_id:
            duplicate_qs = Notification.objects.filter(
                announcement_id=self.announcement_id
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    {
                        "announcement": (
                            "A notification for this announcement already exists."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class NotificationReceipt(models.Model):
    """
    Tracks an individual student's receipt and Read/Unread state for a `Notification`.

    Rules enforced:
    - Snapshots recipients at publishing time rather than recalculating dynamically.
    - Each `(notification, student)` pair is unique.
    - Each student has an independent `read_at` timestamp (null = unread).
    - Preserves notification history (`on_delete=models.PROTECT` on `student`).
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name="receipts",
        verbose_name="Notification",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="notification_receipts",
        verbose_name="Student",
    )
    read_at = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True,
        verbose_name="Read At",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        verbose_name="Created At",
    )

    class Meta:
        db_table = "notifications_receipts"
        verbose_name = "Notification Receipt"
        verbose_name_plural = "Notification Receipts"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["notification", "student"],
                name="unique_notification_receipt_per_student",
            )
        ]

    def __str__(self) -> str:
        state = "read" if self.is_read else "unread"
        return f"{self.student.login_id} <- {self.notification.title} ({state})"

    @property
    def is_read(self) -> bool:
        return self.read_at is not None

    def mark_as_read(self, at=None) -> None:
        if self.read_at is None:
            self.read_at = at or timezone.now()
            self.save(update_fields=["read_at"])

    def mark_as_unread(self) -> None:
        if self.read_at is not None:
            self.read_at = None
            self.save(update_fields=["read_at"])

    def clean(self) -> None:
        super().clean()
        if self.student_id and not self.student.is_student:
            raise ValidationError(
                {
                    "student": (
                        "Only users with 'student' account type can receive "
                        "notification receipts."
                    )
                }
            )
        if self.notification_id and self.student_id:
            duplicate_qs = NotificationReceipt.objects.filter(
                notification_id=self.notification_id,
                student_id=self.student_id,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    "A notification receipt for this student already exists."
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class NotificationDeviceDelivery(models.Model):
    """
    Tracks successful FCM push delivery per `(notification, device)` pair so
    retries after partial batch failures never send duplicate pushes to
    devices that already succeeded.
    """

    class DeliveryStatus(models.TextChoices):
        SENT = "sent", "Sent"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name="device_deliveries",
        verbose_name="Notification",
    )
    device = models.ForeignKey(
        Device,
        on_delete=models.CASCADE,
        related_name="push_deliveries",
        verbose_name="Device",
    )
    status = models.CharField(
        max_length=16,
        choices=DeliveryStatus.choices,
        default=DeliveryStatus.SENT,
        verbose_name="Delivery Status",
    )
    sent_at = models.DateTimeField(
        default=timezone.now,
        verbose_name="Sent At",
    )

    class Meta:
        db_table = "notifications_device_deliveries"
        verbose_name = "Notification Device Delivery"
        verbose_name_plural = "Notification Device Deliveries"
        constraints = [
            models.UniqueConstraint(
                fields=["notification", "device"],
                name="unique_push_delivery_per_notification_and_device",
            )
        ]
