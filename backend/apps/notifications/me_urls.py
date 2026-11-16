from django.urls import path
from apps.notifications.views import (
    StudentNotificationListView,
    StudentNotificationMarkReadView,
    StudentNotificationUnreadCountView,
    UserDeviceDeactivateView,
    UserDeviceRegisterView,
)

app_name = "notifications_me"

urlpatterns = [
    path(
        "notifications/",
        StudentNotificationListView.as_view(),
        name="student-notifications-list",
    ),
    path(
        "notifications/unread-count/",
        StudentNotificationUnreadCountView.as_view(),
        name="student-notifications-unread-count",
    ),
    path(
        "notifications/<uuid:receipt_id>/read/",
        StudentNotificationMarkReadView.as_view(),
        name="student-notification-mark-read",
    ),
    path(
        "devices/",
        UserDeviceRegisterView.as_view(),
        name="user-device-register",
    ),
    path(
        "devices/<uuid:device_id>/",
        UserDeviceDeactivateView.as_view(),
        name="user-device-deactivate",
    ),
]
