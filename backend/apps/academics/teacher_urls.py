from django.urls import path
from apps.academics.views import TeacherCourseListView, TeacherGroupListView

app_name = "academics_teacher"

urlpatterns = [
    path("courses/", TeacherCourseListView.as_view(), name="teacher-courses"),
    path("groups/", TeacherGroupListView.as_view(), name="teacher-groups"),
]
