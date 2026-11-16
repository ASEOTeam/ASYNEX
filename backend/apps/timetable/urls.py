from django.urls import path
from apps.timetable.views import StudentTimetableView

app_name = "timetable"

urlpatterns = [
    path(
        "timetable/",
        StudentTimetableView.as_view(),
        name="student-timetable",
    ),
]
