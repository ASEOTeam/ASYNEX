from django.urls import path
from apps.grading.views import (
    AssessmentCreateView,
    AssessmentGradesRecordView,
    CourseFinalGradesRecordView,
    CourseGradesView,
)

app_name = "grading"

urlpatterns = [
    path(
        "assessments/",
        AssessmentCreateView.as_view(),
        name="assessment-create",
    ),
    path(
        "assessments/<uuid:assessment_id>/grades/",
        AssessmentGradesRecordView.as_view(),
        name="assessment-grades-record",
    ),
    path(
        "courses/<uuid:course_id>/grades/",
        CourseGradesView.as_view(),
        name="course-grades",
    ),
    path(
        "courses/<uuid:course_id>/final-grades/",
        CourseFinalGradesRecordView.as_view(),
        name="course-final-grades",
    ),
]
