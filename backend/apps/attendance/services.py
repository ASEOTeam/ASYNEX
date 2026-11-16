from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from apps.access_control.models import SystemPermissions
from apps.access_control.services import user_has_permission
from apps.academics.models import TeachingAssignment
from apps.attendance.models import AttendanceRecord, AttendanceSession
from apps.timetable.models import WeeklyLessonRule, WeeklyLessonTeacher

STATUS_CODE_TO_VALUE = {
    "P": AttendanceRecord.AttendanceStatus.PRESENT,
    "PRESENT": AttendanceRecord.AttendanceStatus.PRESENT,
    "A": AttendanceRecord.AttendanceStatus.ABSENT,
    "ABSENT": AttendanceRecord.AttendanceStatus.ABSENT,
    "E": AttendanceRecord.AttendanceStatus.EXCUSED,
    "EXCUSED": AttendanceRecord.AttendanceStatus.EXCUSED,
    "L": AttendanceRecord.AttendanceStatus.LATE,
    "LATE": AttendanceRecord.AttendanceStatus.LATE,
}

STATUS_VALUE_TO_CODE = {
    AttendanceRecord.AttendanceStatus.PRESENT: "P",
    AttendanceRecord.AttendanceStatus.ABSENT: "A",
    AttendanceRecord.AttendanceStatus.EXCUSED: "E",
    AttendanceRecord.AttendanceStatus.LATE: "L",
}


def normalize_attendance_status(raw_status: str) -> str:
    """
    Normalizes short codes ('P', 'A', 'E', 'L') or full status strings
    ('present', 'absent', 'excused', 'late') into canonical `AttendanceStatus` values.
    Raises `ValidationError` if unrecognized.
    """
    if not isinstance(raw_status, str) or not raw_status.strip():
        raise ValidationError(
            {
                "status": (
                    "Attendance status is required (use P, A, E, L or "
                    "present, absent, excused, late)."
                )
            }
        )
    key = raw_status.strip().upper()
    if key not in STATUS_CODE_TO_VALUE:
        raise ValidationError(
            {
                "status": (
                    f"Invalid attendance status '{raw_status}'. "
                    "Supported values: P (present), A (absent), E (excused), L (late)."
                )
            }
        )
    return STATUS_CODE_TO_VALUE[key]


def get_status_short_code(status_value: str | None) -> str | None:
    """
    Returns the single-letter code ('P', 'A', 'E', 'L') for a canonical status value,
    or None if unmarked.
    """
    if not status_value:
        return None
    return STATUS_VALUE_TO_CODE.get(status_value)


def can_teacher_mark_lesson_attendance(
    user,
    lesson_rule: WeeklyLessonRule,
    department=None,
) -> bool:
    """
    Determines whether `user` is authorized to open/mark attendance for `lesson_rule`.

    Rules enforced:
    1. `user` must be authenticated and `user.is_active` must be True.
    2. Active superusers are authorized.
    3. Otherwise, `user` must be a teacher (`user.is_teacher == True`), must hold the
       RBAC permission `attendance.mark` via `user_has_permission`, AND must be assigned
       to `lesson_rule` (`WeeklyLessonTeacher`) or its `course_offering`
       (`TeachingAssignment(is_active=True)`).
    """
    if (
        not user
        or not getattr(user, "is_authenticated", False)
        or not getattr(user, "is_active", False)
    ):
        return False

    if getattr(user, "is_superuser", False):
        return True

    if not getattr(user, "is_teacher", False):
        return False

    if not user_has_permission(
        user,
        SystemPermissions.ATTENDANCE_MARK,
        department=department,
    ):
        return False

    is_lesson_teacher = WeeklyLessonTeacher.objects.filter(
        lesson_rule=lesson_rule,
        teacher=user,
    ).exists()
    if is_lesson_teacher:
        return True

    is_offering_teacher = TeachingAssignment.objects.filter(
        course_offering_id=lesson_rule.course_offering_id,
        teacher=user,
        is_active=True,
    ).exists()
    return is_offering_teacher


def open_attendance_session(
    *,
    lesson_rule: WeeklyLessonRule,
    lesson_date,
    opened_by=None,
    department=None,
) -> AttendanceSession:
    """
    Opens a new `AttendanceSession` for `(lesson_rule, lesson_date)`.
    Does NOT automatically mark unrecorded students absent.
    If `opened_by` is provided, verifies authorization via `can_teacher_mark_lesson_attendance`.
    """
    if opened_by is not None and not can_teacher_mark_lesson_attendance(
        opened_by,
        lesson_rule,
        department=department,
    ):
        raise PermissionDenied(
            "You do not have permission to open an attendance session for this lesson."
        )

    session = AttendanceSession(
        lesson_rule=lesson_rule,
        lesson_date=lesson_date,
        status=AttendanceSession.SessionStatus.OPEN,
        opened_by=opened_by,
    )
    session.save()
    return session


def record_student_attendance(
    *,
    session: AttendanceSession,
    student,
    status: str,
    note: str = "",
    marked_by=None,
    department=None,
) -> AttendanceRecord:
    """
    Creates or updates a single student's `AttendanceRecord` for `session`.
    Supports both short codes ('P', 'A', 'E', 'L') and canonical status names.
    Validates session openness, teacher RBAC authorization (if `marked_by` is provided),
    and student group membership eligibility.
    Never automatically creates 'absent' records for other unrecorded students.
    """
    if session.status != AttendanceSession.SessionStatus.OPEN:
        raise ValidationError(
            {"session": "Cannot mark or modify attendance on a closed or cancelled session."}
        )

    if marked_by is not None and not can_teacher_mark_lesson_attendance(
        marked_by,
        session.lesson_rule,
        department=department,
    ):
        raise PermissionDenied(
            "You do not have permission to mark attendance for this lesson."
        )

    normalized_status = normalize_attendance_status(status)

    with transaction.atomic():
        existing = AttendanceRecord.objects.filter(
            session=session,
            student=student,
        ).first()
        if existing:
            existing.status = normalized_status
            existing.note = note
            if marked_by is not None:
                existing.marked_by = marked_by
            existing.save()
            return existing

        record = AttendanceRecord(
            session=session,
            student=student,
            status=normalized_status,
            note=note,
            marked_by=marked_by,
        )
        record.save()
        return record


def batch_record_attendance(
    *,
    session: AttendanceSession,
    items: list[dict],
    marked_by,
    department=None,
) -> list[AttendanceRecord]:
    """
    Records or updates multiple students' attendance in a single atomic transaction.
    Rejects closed/cancelled sessions, unauthorized teachers, duplicate students
    within the request payload, and ineligible students.
    """
    if session.status != AttendanceSession.SessionStatus.OPEN:
        raise ValidationError(
            {"session": "Cannot mark or modify attendance on a closed or cancelled session."}
        )

    if not can_teacher_mark_lesson_attendance(
        marked_by,
        session.lesson_rule,
        department=department,
    ):
        raise PermissionDenied(
            "You do not have permission to mark attendance for this lesson."
        )

    seen_student_ids = set()
    for item in items:
        student = item["student"]
        if student.id in seen_student_ids:
            raise ValidationError(
                {
                    "records": (
                        f"Duplicate attendance entry for student '{student.login_id}' "
                        "in the same request payload."
                    )
                }
            )
        seen_student_ids.add(student.id)

    saved_records = []
    with transaction.atomic():
        for item in items:
            record = record_student_attendance(
                session=session,
                student=item["student"],
                status=item["status"],
                note=item.get("note", ""),
                marked_by=marked_by,
                department=department,
            )
            saved_records.append(record)

    return saved_records


def get_session_roster_with_attendance(session: AttendanceSession) -> list[dict]:
    """
    Builds the complete attendance roster for `session`, combining:
    1. All currently eligible students across the lesson's assigned `AcademicGroup`s
       (deduplicated via `session.get_eligible_roster()`).
    2. Any students who already have a recorded `AttendanceRecord` in `session`
       (preserving historical attendance even if a student later left a group).

    Unrecorded students remain unmarked (`status=None`, `status_code=None`),
    never automatically marked absent.
    """
    eligible_students = list(session.get_eligible_roster())
    existing_records = list(
        session.records.select_related("student", "marked_by").all()
    )
    records_by_student_id = {rec.student_id: rec for rec in existing_records}

    # Combine eligible students + any historical recorded students not in current active groups
    students_by_id = {stu.id: stu for stu in eligible_students}
    for rec in existing_records:
        if rec.student_id not in students_by_id:
            students_by_id[rec.student_id] = rec.student

    sorted_students = sorted(
        students_by_id.values(),
        key=lambda u: (u.last_name or "", u.first_name or "", u.login_id),
    )

    roster_items = []
    for student in sorted_students:
        record = records_by_student_id.get(student.id)
        full_name = f"{student.first_name} {student.last_name}".strip()
        roster_items.append(
            {
                "student_id": student.id,
                "login_id": student.login_id,
                "full_name": full_name if full_name else student.login_id,
                "first_name": student.first_name,
                "last_name": student.last_name,
                "record_id": record.id if record else None,
                "status": record.status if record else None,
                "status_code": get_status_short_code(record.status) if record else None,
                "note": record.note if record else "",
                "is_marked": record is not None,
                "updated_at": record.updated_at if record else None,
            }
        )
    return roster_items
