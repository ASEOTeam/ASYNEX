from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from apps.academics.models import StudentGroupMembership
from apps.access_control.models import SystemPermissions
from apps.access_control.services import user_has_permission
from apps.announcements.models import (
    Announcement,
    AnnouncementGroupTarget,
    AnnouncementStudentTarget,
)
from apps.organization.models import Department, DepartmentMembership


def can_user_publish_for_department(user, department: Department) -> bool:
    """
    Determines whether `user` is authorized to draft, publish, or archive
    official announcements on behalf of `department`.

    Rules enforced:
    1. `user` must be authenticated and `user.is_active` must be True.
    2. `department` must be provided and active (`department.is_active == True`).
    3. Active superusers are authorized for active departments.
    4. Students (`user.is_student`) are NEVER allowed to publish announcements.
    5. User must hold an active `DepartmentMembership` (`is_active=True`) in
       `department` (prevents staff from publishing for unauthorized departments).
    6. User must hold the `announcements.publish` RBAC permission in the scope
       of `department` via `user_has_permission`.
    """
    if (
        not user
        or not getattr(user, "is_authenticated", False)
        or not getattr(user, "is_active", False)
    ):
        return False

    if not isinstance(department, Department):
        return False

    if not Department.objects.filter(pk=department.pk, is_active=True).exists():
        return False

    if getattr(user, "is_superuser", False):
        return True

    if getattr(user, "is_student", False):
        return False

    has_active_membership = DepartmentMembership.objects.filter(
        user=user,
        department=department,
        is_active=True,
    ).exists()
    if not has_active_membership:
        return False

    return user_has_permission(
        user,
        SystemPermissions.ANNOUNCEMENTS_PUBLISH,
        department=department,
    )


def create_draft_announcement(
    *,
    department: Department,
    author,
    title: str,
    content: str,
    target_all_students: bool = False,
    academic_groups=None,
    students=None,
) -> Announcement:
    """
    Creates a draft `Announcement` for `department` with optional initial targets
    (`target_all_students`, `academic_groups`, `students`) in a single atomic transaction.
    """
    if not can_user_publish_for_department(author, department):
        raise PermissionDenied(
            "You do not have permission to create announcements for this department."
        )

    with transaction.atomic():
        announcement = Announcement(
            department=department,
            author=author,
            title=title,
            content=content,
            status=Announcement.Status.DRAFT,
            target_all_students=target_all_students,
        )
        announcement.save()

        if academic_groups:
            seen_group_ids = set()
            for group in academic_groups:
                if group.id not in seen_group_ids:
                    seen_group_ids.add(group.id)
                    AnnouncementGroupTarget.objects.create(
                        announcement=announcement,
                        academic_group=group,
                    )

        if students:
            seen_student_ids = set()
            for student in students:
                if student.id not in seen_student_ids:
                    seen_student_ids.add(student.id)
                    AnnouncementStudentTarget.objects.create(
                        announcement=announcement,
                        student=student,
                    )

    return announcement


def publish_announcement(
    *,
    announcement: Announcement,
    published_by,
) -> Announcement:
    """
    Publishes a draft `Announcement` after verifying department publishing
    authorization and ensuring at least one recipient target is configured.
    """
    if not can_user_publish_for_department(published_by, announcement.department):
        raise PermissionDenied(
            "You do not have permission to publish announcements for this department."
        )

    if announcement.status == Announcement.Status.PUBLISHED:
        raise ValidationError(
            {"status": "This announcement has already been published."}
        )

    if announcement.status == Announcement.Status.ARCHIVED:
        raise ValidationError(
            {"status": "Archived announcements cannot be published directly."}
        )

    has_targets = (
        announcement.target_all_students
        or announcement.group_targets.exists()
        or announcement.student_targets.exists()
    )
    if not has_targets:
        raise ValidationError(
            "Announcement must target all students or at least one group or student "
            "before publishing."
        )

    with transaction.atomic():
        announcement.status = Announcement.Status.PUBLISHED
        if announcement.published_at is None:
            announcement.published_at = timezone.now()
        announcement.save()

        from apps.notifications.fcm import dispatch_notification_push
        from apps.notifications.services import create_notification_for_announcement

        notification = create_notification_for_announcement(announcement)
        transaction.on_commit(lambda: dispatch_notification_push(notification.id))

    return announcement


def archive_announcement(
    *,
    announcement: Announcement,
    archived_by,
) -> Announcement:
    """
    Archives an `Announcement` so it is no longer shown in active student feeds.
    """
    if not can_user_publish_for_department(archived_by, announcement.department):
        raise PermissionDenied(
            "You do not have permission to archive announcements for this department."
        )

    announcement.status = Announcement.Status.ARCHIVED
    announcement.save()
    return announcement


def get_unified_student_feed(student):
    """
    Returns ONE unified, deduplicated queryset of published `Announcement`s
    targeted to `student` across all departments:
    - `target_all_students=True`
    - OR targeted to any active `AcademicGroup` the student belongs to
    - OR targeted directly to `student`
    """
    if (
        not student
        or not getattr(student, "is_authenticated", True)
        or not getattr(student, "is_active", False)
        or not getattr(student, "is_student", False)
    ):
        return Announcement.objects.none()

    active_group_ids = StudentGroupMembership.objects.filter(
        student=student,
        is_active=True,
        academic_group__is_active=True,
    ).values_list("academic_group_id", flat=True)

    return (
        Announcement.objects.filter(status=Announcement.Status.PUBLISHED)
        .filter(
            Q(target_all_students=True)
            | Q(group_targets__academic_group_id__in=active_group_ids)
            | Q(student_targets__student=student)
        )
        .select_related("department", "author")
        .distinct()
        .order_by("-published_at", "-created_at")
    )
