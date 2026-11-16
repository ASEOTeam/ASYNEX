from django.urls import path
from apps.attendance.views import StudentAttendanceHistoryView

app_name = "attendance_me"

urlpatterns = [
    path(
        "attendance/",
        StudentAttendanceHistoryView.as_view(),
        name="student-attendance-history",
    ),
]
