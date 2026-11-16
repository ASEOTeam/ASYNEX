from rest_framework.permissions import BasePermission
from apps.organization.models import DepartmentMembership


def user_has_active_department_membership(
    user, department_code: str | None = None
) -> bool:
    """
    Return True if `user` is an active authenticated user who holds an active
    membership (`is_active=True`) in an active Department (`department.is_active=True`).

    If `department_code` is specified, checks membership in that specific department.
    """
    if not user or not user.is_authenticated or not user.is_active:
        return False

    qs = DepartmentMembership.objects.filter(
        user=user,
        is_active=True,
        department__is_active=True,
    )
    if department_code:
        qs = qs.filter(department__code=department_code.strip().upper())

    return qs.exists()


class IsActiveDepartmentMember(BasePermission):
    """
    DRF Permission class that allows access only to active users who hold an
    active membership in an active Department (or superusers).

    Views may optionally define `required_department_code = "IT"` to require
    membership in a specific department.
    """

    message = "Active department membership is required to perform this action."

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if user.is_superuser:
            return True

        required_code = getattr(view, "required_department_code", None)
        return user_has_active_department_membership(
            user=user,
            department_code=required_code,
        )
