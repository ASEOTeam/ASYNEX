from django.urls import path
from apps.attendance.views import (
    AttendanceSessionCreateView,
    AttendanceSessionRecordsView,
    AttendanceSessionRosterView,
)

app_name = "attendance"

urlpatterns = [
    path(
        "sessions/",
        AttendanceSessionCreateView.as_view(),
        name="session-create",
    ),
    path(
        "sessions/<uuid:session_id>/roster/",
        AttendanceSessionRosterView.as_view(),
        name="session-roster",
    ),
    path(
        "sessions/<uuid:session_id>/records/",
        AttendanceSessionRecordsView.as_view(),
        name="session-records",
    ),
]
