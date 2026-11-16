from rest_framework.permissions import BasePermission
from apps.access_control.models import RoleAssignment, SystemPermissions
from apps.access_control.services import user_has_permission
from apps.announcements.models import Announcement
from apps.announcements.services import can_user_publish_for_department
from apps.organization.models import Department, DepartmentMembership


class CanPublishAnnouncementPermission(BasePermission):
    """
    DRF permission class for announcement management endpoints:
    verifies that the authenticated user is non-student institutional staff
    holding `announcements.publish` RBAC permission and an active
    `DepartmentMembership` for the publishing department.
    """

    message = "You do not have permission to publish announcements for this department."

    def has_permission(self, request, view) -> bool:
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if getattr(user, "is_superuser", False):
            return True
        if getattr(user, "is_student", False):
            return False

        department = getattr(view, "get_permission_department", lambda req: None)(
            request
        )
        if department is not None:
            return can_user_publish_for_department(user, department)

        if user_has_permission(user, SystemPermissions.ANNOUNCEMENTS_PUBLISH):
            return DepartmentMembership.objects.filter(
                user=user,
                is_active=True,
                department__is_active=True,
            ).exists()

        # Also allow staff who hold a department-scoped `announcements.publish` role
        # in at least one active department where they have active membership.
        active_member_dept_ids = DepartmentMembership.objects.filter(
            user=user,
            is_active=True,
            department__is_active=True,
        ).values_list("department_id", flat=True)
        return RoleAssignment.objects.filter(
            user=user,
            is_active=True,
            department_id__in=active_member_dept_ids,
            role__is_active=True,
            role__role_permissions__permission__code=SystemPermissions.ANNOUNCEMENTS_PUBLISH,
            role__role_permissions__permission__is_active=True,
        ).exists()

    def has_object_permission(self, request, view, obj) -> bool:
        if isinstance(obj, Announcement):
            department = obj.department
        elif isinstance(obj, Department):
            department = obj
        else:
            return False

        return can_user_publish_for_department(request.user, department)
