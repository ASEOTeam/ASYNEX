from django.urls import path
from apps.access_control.views import (
    PermissionListView,
    RoleAssignmentListCreateView,
    RoleAssignmentRevokeView,
    RoleDetailView,
    RoleListCreateView,
    UserEffectivePermissionsView,
)

app_name = "access_control"

urlpatterns = [
    path(
        "permissions/",
        PermissionListView.as_view(),
        name="permission-list",
    ),
    path(
        "roles/",
        RoleListCreateView.as_view(),
        name="role-list-create",
    ),
    path(
        "roles/<uuid:role_id>/",
        RoleDetailView.as_view(),
        name="role-detail",
    ),
    path(
        "assignments/",
        RoleAssignmentListCreateView.as_view(),
        name="assignment-list-create",
    ),
    path(
        "assignments/<uuid:assignment_id>/",
        RoleAssignmentRevokeView.as_view(),
        name="assignment-revoke",
    ),
    path(
        "users/<uuid:user_id>/permissions/",
        UserEffectivePermissionsView.as_view(),
        name="user-effective-permissions",
    ),
]
