from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.permissions import BasePermission
from apps.organization.models import DepartmentMembership

User = get_user_model()


def is_admin_user(user) -> bool:
    """
    Return True if `user` is an active superuser or holds an active
    DepartmentMembership in one of `ADMIN_DEPARTMENT_CODES`.
    """
    if not user or not user.is_authenticated or not user.is_active:
        return False
    if user.is_superuser:
        return True

    admin_codes = [
        str(code).strip().upper()
        for code in getattr(settings, "ADMIN_DEPARTMENT_CODES", ["ADMIN"])
        if str(code).strip()
    ]
    if not admin_codes:
        return False

    return DepartmentMembership.objects.filter(
        user=user,
        is_active=True,
        department__is_active=True,
        department__code__in=admin_codes,
    ).exists()


class IsAdminDepartmentOrSuperuser(BasePermission):
    """
    Restricts administrative endpoints to active superusers or active members
    of an institutional ADMIN department.
    """

    message = "Administrator privileges are required to perform this action."

    def has_permission(self, request, view) -> bool:
        return is_admin_user(request.user)


class IsAuthenticatedTeacher(BasePermission):
    """
    Restricts teacher self-service endpoints to active authenticated teachers
    (or superusers).
    """

    message = "Teacher account privileges are required to perform this action."

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if user.is_superuser:
            return True
        return user.user_type == User.UserType.TEACHER
