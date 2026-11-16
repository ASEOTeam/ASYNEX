from django.urls import path
from apps.grading.views import StudentOwnGradesView

app_name = "grading_me"

urlpatterns = [
    path(
        "grades/",
        StudentOwnGradesView.as_view(),
        name="student-own-grades",
    ),
]
