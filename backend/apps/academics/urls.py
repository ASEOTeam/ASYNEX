from django.urls import path
from apps.academics.views import (
    AcademicGroupDetailView,
    AcademicGroupListCreateView,
    AcademicTermDetailView,
    AcademicTermListCreateView,
    CourseOfferingDetailView,
    CourseOfferingListCreateView,
    SubjectDetailView,
    SubjectListCreateView,
    TeachingAssignmentDetailView,
    TeachingAssignmentListCreateView,
)

app_name = "academics"

urlpatterns = [
    path("terms/", AcademicTermListCreateView.as_view(), name="term-list-create"),
    path("terms/<uuid:term_id>/", AcademicTermDetailView.as_view(), name="term-detail"),
    path("groups/", AcademicGroupListCreateView.as_view(), name="group-list-create"),
    path(
        "groups/<uuid:group_id>/",
        AcademicGroupDetailView.as_view(),
        name="group-detail",
    ),
    path("subjects/", SubjectListCreateView.as_view(), name="subject-list-create"),
    path(
        "subjects/<uuid:subject_id>/",
        SubjectDetailView.as_view(),
        name="subject-detail",
    ),
    path(
        "course-offerings/",
        CourseOfferingListCreateView.as_view(),
        name="course-offering-list-create",
    ),
    path(
        "course-offerings/<uuid:offering_id>/",
        CourseOfferingDetailView.as_view(),
        name="course-offering-detail",
    ),
    path(
        "teaching-assignments/",
        TeachingAssignmentListCreateView.as_view(),
        name="teaching-assignment-list-create",
    ),
    path(
        "teaching-assignments/<uuid:assignment_id>/",
        TeachingAssignmentDetailView.as_view(),
        name="teaching-assignment-detail",
    ),
]
