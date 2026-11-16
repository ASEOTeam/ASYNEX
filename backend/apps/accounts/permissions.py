from rest_framework.permissions import BasePermission

IT_STAFF_GROUP_NAME = "IT_Staff"


class IsITStaffGroupMember(BasePermission):
    """
    Restricts access to authenticated active users who belong to the
    restricted `IT_Staff` Django Group (or are superusers).

    Important architectural note:
    `user.user_type` ('student', 'teacher', 'staff') is an institutional
    account category, NOT a permission mechanism. Having `user_type='staff'`
    or `is_staff=True` alone is NOT sufficient to provision student accounts.
    """

    message = (
        "Only authorized IT staff members can provision student accounts "
        "and issue activation codes."
    )

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if user.is_superuser:
            return True
        return user.groups.filter(name=IT_STAFF_GROUP_NAME).exists()
