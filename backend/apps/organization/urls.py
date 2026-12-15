from django.urls import path
from apps.organization.views import (
    DepartmentDetailView,
    DepartmentListCreateView,
    DepartmentMembershipDetailView,
    DepartmentMembershipListCreateView,
)

app_name = "organization"

urlpatterns = [
    path(
        "departments/",
        DepartmentListCreateView.as_view(),
        name="department-list-create",
    ),
    path(
        "departments/<uuid:department_id>/",
        DepartmentDetailView.as_view(),
        name="department-detail",
    ),
    path(
        "memberships/",
        DepartmentMembershipListCreateView.as_view(),
        name="membership-list-create",
    ),
    path(
        "memberships/<uuid:membership_id>/",
        DepartmentMembershipDetailView.as_view(),
        name="membership-detail",
    ),
]
