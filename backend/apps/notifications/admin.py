from django.contrib import admin
from apps.notifications.models import Device, Notification, NotificationReceipt


class NotificationReceiptInline(admin.TabularInline):
    model = NotificationReceipt
    extra = 0
    autocomplete_fields = ["student"]
    readonly_fields = ["read_at", "created_at"]


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    """
    Safe Django Admin configuration for `Device`.
    Excludes raw `fcm_token` from list, search, and detail views so device
    push tokens are never exposed unnecessarily.
    """

    list_display = [
        "user",
        "platform",
        "is_active",
        "has_token",
        "updated_at",
        "created_at",
    ]
    list_filter = ["platform", "is_active", "created_at"]
    search_fields = [
        "user__login_id",
        "user__first_name",
        "user__last_name",
    ]
    autocomplete_fields = ["user"]
    exclude = ["fcm_token"]
    readonly_fields = ["id", "has_token", "created_at", "updated_at"]

    @admin.display(boolean=True, description="Token Registered")
    def has_token(self, obj: Device) -> bool:
        return bool(obj.fcm_token)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "announcement",
        "created_at",
    ]
    list_filter = ["created_at", "announcement__department"]
    search_fields = [
        "title",
        "message",
        "announcement__title",
    ]
    autocomplete_fields = ["announcement"]
    readonly_fields = ["id", "created_at"]
    inlines = [NotificationReceiptInline]


@admin.register(NotificationReceipt)
class NotificationReceiptAdmin(admin.ModelAdmin):
    list_display = [
        "student",
        "notification",
        "read_at",
        "created_at",
    ]
    list_filter = ["read_at", "created_at"]
    search_fields = [
        "student__login_id",
        "student__first_name",
        "student__last_name",
        "notification__title",
    ]
    autocomplete_fields = ["notification", "student"]
    readonly_fields = ["id", "created_at"]
