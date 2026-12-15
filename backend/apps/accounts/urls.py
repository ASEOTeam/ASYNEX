from django.urls import path
from apps.accounts.views import (
    StudentActivationView,
    StudentProvisionView,
    StudentReissueActivationView,
    UserDetailUpdateView,
    UserListCreateView,
    UserStatusActionView,
)

app_name = "accounts"

urlpatterns = [
    path(
        "users/",
        UserListCreateView.as_view(),
        name="user-list-create",
    ),
    path(
        "users/<uuid:user_id>/",
        UserDetailUpdateView.as_view(),
        name="user-detail-update",
    ),
    path(
        "users/<uuid:user_id>/activate/",
        UserStatusActionView.as_view(target_active=True),
        name="user-activate",
    ),
    path(
        "users/<uuid:user_id>/deactivate/",
        UserStatusActionView.as_view(target_active=False),
        name="user-deactivate",
    ),
    path(
        "students/provision/",
        StudentProvisionView.as_view(),
        name="student-provision",
    ),
    path(
        "students/activate/",
        StudentActivationView.as_view(),
        name="student-activate",
    ),
    path(
        "students/reissue-activation/",
        StudentReissueActivationView.as_view(),
        name="student-reissue-activation",
    ),
]
