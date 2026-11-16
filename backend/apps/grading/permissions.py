from rest_framework.permissions import BasePermission
from apps.academics.models import CourseEnrollment, CourseOffering
from apps.access_control.models import SystemPermissions
from apps.access_control.services import user_has_permission
from apps.grading.models import Assessment, FinalGrade, GradeRecord
from apps.grading.services import can_teacher_manage_course_grades


class CanManageCourseGradesPermission(BasePermission):
    """
    DRF permission class prepared for grading endpoints:
    verifies that the authenticated user is a teacher holding the `grades.manage`
    RBAC permission and is assigned to the relevant `CourseOffering` (or is an
    active superuser). Students are never allowed to modify grades.
    """

    message = "You do not have permission to manage grades for this course offering."

    def has_permission(self, request, view) -> bool:
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if getattr(user, "is_superuser", False):
            return True
        if not getattr(user, "is_teacher", False):
            return False
        department = getattr(view, "get_permission_department", lambda req: None)(
            request
        )
        return user_has_permission(
            user,
            SystemPermissions.GRADES_MANAGE,
            department=department,
        )

    def has_object_permission(self, request, view, obj) -> bool:
        department = getattr(view, "get_permission_department", lambda req: None)(
            request
        )
        if isinstance(obj, CourseOffering):
            course_offering = obj
        elif isinstance(obj, Assessment):
            course_offering = obj.course_offering
        elif isinstance(obj, GradeRecord):
            course_offering = obj.assessment.course_offering
        elif isinstance(obj, FinalGrade):
            course_offering = obj.course_offering
        elif isinstance(obj, CourseEnrollment):
            course_offering = obj.course_offering
        else:
            return False

        return can_teacher_manage_course_grades(
            request.user,
            course_offering,
            department=department,
        )
