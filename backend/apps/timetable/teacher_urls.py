from django.urls import path
from apps.timetable.views import TeacherLessonRuleListView, TeacherTimetableView

app_name = "timetable_teacher"

urlpatterns = [
    path(
        "lesson-rules/",
        TeacherLessonRuleListView.as_view(),
        name="teacher-lesson-rules",
    ),
    path(
        "timetable/",
        TeacherTimetableView.as_view(),
        name="teacher-timetable",
    ),
]
