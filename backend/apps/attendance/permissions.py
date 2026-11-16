from rest_framework.permissions import BasePermission
from apps.access_control.models import SystemPermissions
from apps.access_control.services import user_has_permission
from apps.attendance.models import AttendanceRecord, AttendanceSession
from apps.attendance.services import can_teacher_mark_lesson_attendance
from apps.timetable.models import WeeklyLessonRule


class CanMarkAttendancePermission(BasePermission):
    """
    DRF permission class prepared for attendance endpoints:
    verifies that the authenticated user holds the `attendance.mark` RBAC permission
    and is an authorized teacher for the target lesson/session.
    """

    message = "You do not have permission to mark attendance for this lesson."

    def has_permission(self, request, view) -> bool:
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if getattr(user, "is_superuser", False):
            return True
        if not getattr(user, "is_teacher", False):
            return False
        department = getattr(view, "get_permission_department", lambda req: None)(request)
        return user_has_permission(
            user,
            SystemPermissions.ATTENDANCE_MARK,
            department=department,
        )

    def has_object_permission(self, request, view, obj) -> bool:
        department = getattr(view, "get_permission_department", lambda req: None)(request)
        if isinstance(obj, WeeklyLessonRule):
            lesson_rule = obj
        elif isinstance(obj, AttendanceSession):
            lesson_rule = obj.lesson_rule
        elif isinstance(obj, AttendanceRecord):
            lesson_rule = obj.session.lesson_rule
        else:
            return False
        return can_teacher_mark_lesson_attendance(
            request.user,
            lesson_rule,
            department=department,
        )
