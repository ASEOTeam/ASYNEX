from rest_framework.permissions import BasePermission


class IsAuthenticatedStudent(BasePermission):
    """
    Allows access only to authenticated, active users whose account type is 'student'.
    Prevents teachers, administrative staff, or unauthenticated users from accessing
    student-only endpoints.
    """

    message = "Only authenticated student accounts can access this timetable endpoint."

    def has_permission(self, request, view) -> bool:
        user = getattr(request, "user", None)
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and getattr(user, "is_student", False)
        )
