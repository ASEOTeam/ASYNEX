from rest_framework import serializers
from apps.announcements.models import Announcement
from apps.notifications.models import Device, NotificationReceipt


class StudentNotificationReceiptSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for a student's notification inbox (`GET /api/v1/me/notifications/`
    and `PATCH /api/v1/me/notifications/{id}/read/`).
    Masks title/message content if the linked announcement has been archived.
    """

    notification_id = serializers.UUIDField(source="notification.id", read_only=True)
    announcement_id = serializers.UUIDField(
        source="notification.announcement_id",
        read_only=True,
    )
    announcement_status = serializers.CharField(
        source="notification.announcement.status",
        read_only=True,
    )
    department_code = serializers.CharField(
        source="notification.announcement.department.code",
        read_only=True,
    )
    department_name = serializers.CharField(
        source="notification.announcement.department.name",
        read_only=True,
    )
    title = serializers.SerializerMethodField()
    message = serializers.SerializerMethodField()
    is_read = serializers.BooleanField(read_only=True)
    is_archived = serializers.SerializerMethodField()

    class Meta:
        model = NotificationReceipt
        fields = (
            "id",
            "notification_id",
            "announcement_id",
            "announcement_status",
            "is_archived",
            "department_code",
            "department_name",
            "title",
            "message",
            "is_read",
            "read_at",
            "created_at",
        )
        read_only_fields = fields

    def _is_announcement_archived(self, obj: NotificationReceipt) -> bool:
        return obj.notification.announcement.status == Announcement.Status.ARCHIVED

    def get_is_archived(self, obj: NotificationReceipt) -> bool:
        return self._is_announcement_archived(obj)

    def get_title(self, obj: NotificationReceipt) -> str:
        if self._is_announcement_archived(obj):
            return "Archived Announcement"
        return obj.notification.title

    def get_message(self, obj: NotificationReceipt) -> str:
        if self._is_announcement_archived(obj):
            return ""
        return obj.notification.message


class RegisterDeviceSerializer(serializers.Serializer):
    """
    Validates input for `POST /api/v1/me/devices/`.
    Accepts `fcm_token` and `platform` (`android` or `ios`).
    """

    fcm_token = serializers.CharField(max_length=512, required=True)
    platform = serializers.ChoiceField(
        choices=Device.Platform.choices,
        required=True,
    )

    def to_internal_value(self, data):
        if isinstance(data, dict):
            mutable = dict(data)
            if isinstance(mutable.get("platform"), str):
                mutable["platform"] = mutable["platform"].strip().lower()
            data = mutable
        return super().to_internal_value(data)


class DeviceResponseSerializer(serializers.ModelSerializer):
    """
    Safe serializer for registered user devices.
    NEVER includes `fcm_token` in API responses.
    """

    class Meta:
        model = Device
        fields = (
            "id",
            "platform",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields
