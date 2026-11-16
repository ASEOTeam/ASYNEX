from rest_framework.permissions import BasePermission
from apps.access_control.services import user_has_permission


class HasRBACPermission(BasePermission):
    """
    DRF Permission class that enforces RBAC permissions via the centralized
    `user_has_permission` service.

    Usage on a DRF View:
        permission_classes = [IsAuthenticated, HasRBACPermission]
        required_permission = "timetable.manage"

    Optional department resolution:
        Views may define `required_department = "CS"` or implement
        `get_rbac_department(self, request)` to scope permission evaluation
        to a specific `Department`.
    """

    message = "You do not have the required permission to perform this action."

    def has_permission(self, request, view) -> bool:
        required_permission = getattr(view, "required_permission", None)
        if not required_permission:
            return False

        department = None
        if hasattr(view, "get_rbac_department") and callable(view.get_rbac_department):
            department = view.get_rbac_department(request)
        else:
            department = getattr(view, "required_department", None)

        return user_has_permission(
            user=request.user,
            permission_code=required_permission,
            department=department,
        )
