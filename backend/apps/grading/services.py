from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Prefetch
from apps.academics.models import CourseEnrollment, CourseOffering, TeachingAssignment
from apps.access_control.models import SystemPermissions
from apps.access_control.services import user_has_permission
from apps.grading.models import Assessment, FinalGrade, GradeRecord
from apps.timetable.models import WeeklyLessonTeacher


def can_teacher_manage_course_grades(
    user,
    course_offering: CourseOffering,
    department=None,
) -> bool:
    """
    Determines whether `user` is authorized to create assessments or record/modify
    grades for `course_offering`.

    Rules enforced:
    1. `user` must be authenticated and `user.is_active` must be True.
    2. Active superusers are authorized.
    3. Students (`user.is_student`) are NEVER allowed to modify grades.
    4. Otherwise, `user` must be a teacher (`user.is_teacher == True`), must hold the
       RBAC permission `grades.manage` via `user_has_permission`, AND must be assigned
       to `course_offering` via `TeachingAssignment(is_active=True)` or assigned to an
       active `WeeklyLessonRule` of `course_offering` (`WeeklyLessonTeacher`).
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
        SystemPermissions.GRADES_MANAGE,
        department=department,
    ):
        return False

    is_offering_teacher = TeachingAssignment.objects.filter(
        course_offering=course_offering,
        teacher=user,
        is_active=True,
    ).exists()
    if is_offering_teacher:
        return True

    is_lesson_teacher = WeeklyLessonTeacher.objects.filter(
        lesson_rule__course_offering=course_offering,
        lesson_rule__is_active=True,
        teacher=user,
    ).exists()
    return is_lesson_teacher


def create_assessment(
    *,
    course_offering: CourseOffering,
    title: str,
    max_score,
    assessment_type: str = Assessment.AssessmentType.ASSIGNMENT,
    due_date=None,
    created_by=None,
    department=None,
) -> Assessment:
    """
    Creates a new `Assessment` for `course_offering`.
    If `created_by` is provided, verifies authorization via `can_teacher_manage_course_grades`.
    """
    if created_by is not None and not can_teacher_manage_course_grades(
        created_by,
        course_offering,
        department=department,
    ):
        raise PermissionDenied(
            "You do not have permission to create assessments for this course offering."
        )

    assessment = Assessment(
        course_offering=course_offering,
        title=title,
        assessment_type=assessment_type,
        max_score=max_score,
        due_date=due_date,
        created_by=created_by,
    )
    assessment.save()
    return assessment


def record_or_update_assessment_grade(
    *,
    assessment: Assessment,
    score,
    enrollment: CourseEnrollment | None = None,
    student=None,
    feedback: str = "",
    graded_by=None,
    department=None,
    _skip_perm_check: bool = False,
) -> GradeRecord:
    """
    Records a student's score for `assessment` or updates an existing `GradeRecord`
    in-place without creating duplicate records.
    If `graded_by` is provided, verifies RBAC (`grades.manage`) and course assignment.
    """
    if (
        not _skip_perm_check
        and graded_by is not None
        and not can_teacher_manage_course_grades(
            graded_by,
            assessment.course_offering,
            department=department,
        )
    ):
        raise PermissionDenied(
            "You do not have permission to manage grades for this course offering."
        )

    if enrollment is None and student is None:
        raise ValidationError(
            "Either course enrollment or student must be provided to record a grade."
        )

    with transaction.atomic():
        target_student = student or (enrollment.student if enrollment else None)
        existing_qs = GradeRecord.objects.filter(assessment=assessment).select_related(
            "student", "enrollment"
        )
        if enrollment is not None:
            existing = existing_qs.filter(enrollment=enrollment).first()
        else:
            existing = existing_qs.filter(student=target_student).first()

        if existing:
            if enrollment is not None and existing.enrollment_id != enrollment.id:
                raise ValidationError(
                    {
                        "enrollment": (
                            "Cannot change enrollment on an existing grade record."
                        )
                    }
                )
            existing.score = score
            existing.feedback = feedback
            if graded_by is not None:
                existing.graded_by = graded_by
            existing.save()
            return existing

        record = GradeRecord(
            assessment=assessment,
            enrollment=enrollment,
            student=target_student,
            score=score,
            feedback=feedback,
            graded_by=graded_by,
        )
        record.save()
        return record


def batch_record_assessment_grades(
    *,
    assessment: Assessment,
    items: list[dict],
    graded_by,
    department=None,
) -> list[GradeRecord]:
    """
    Records or updates multiple students' scores for `assessment` in a single
    atomic transaction.
    Rejects unauthorized teachers, duplicate students within the same request
    payload, unenrolled students, and invalid scores.
    """
    if not can_teacher_manage_course_grades(
        graded_by,
        assessment.course_offering,
        department=department,
    ):
        raise PermissionDenied(
            "You do not have permission to manage grades for this course offering."
        )

    seen_student_ids = set()
    for item in items:
        enrollment = item.get("enrollment")
        student = item.get("student") or (
            enrollment.student if enrollment is not None else None
        )
        if student is None:
            raise ValidationError(
                {"grades": "Each grade item must specify a student or enrollment."}
            )
        if student.id in seen_student_ids:
            raise ValidationError(
                {
                    "grades": (
                        f"Duplicate grade entry for student '{student.login_id}' "
                        "in the same request payload."
                    )
                }
            )
        seen_student_ids.add(student.id)

    saved_records = []
    with transaction.atomic():
        for item in items:
            record = record_or_update_assessment_grade(
                assessment=assessment,
                enrollment=item.get("enrollment"),
                student=item.get("student"),
                score=item["score"],
                feedback=item.get("feedback", ""),
                graded_by=graded_by,
                department=department,
                _skip_perm_check=True,
            )
            saved_records.append(record)

    return saved_records


def record_or_update_final_grade(
    *,
    course_offering: CourseOffering | None = None,
    enrollment: CourseEnrollment | None = None,
    student=None,
    numeric_score=None,
    letter_grade: str = "",
    credits_awarded: int | None = None,
    note: str = "",
    awarded_by=None,
    department=None,
    _skip_perm_check: bool = False,
) -> FinalGrade:
    """
    Records or updates a student's `FinalGrade` for a course offering in-place
    without creating duplicate records.
    Supports optional `credits_awarded`. Does not assume university-specific GPA
    formulas, grading weights, or passing thresholds.
    """
    target_offering = course_offering or (
        enrollment.course_offering if enrollment is not None else None
    )
    if target_offering is None:
        raise ValidationError(
            {"course_offering": "Course offering or enrollment must be provided."}
        )

    if (
        not _skip_perm_check
        and awarded_by is not None
        and not can_teacher_manage_course_grades(
            awarded_by,
            target_offering,
            department=department,
        )
    ):
        raise PermissionDenied(
            "You do not have permission to manage final grades for this course offering."
        )

    if enrollment is None and student is None:
        raise ValidationError(
            "Either course enrollment or student must be provided to record a final grade."
        )

    with transaction.atomic():
        target_student = student or (enrollment.student if enrollment else None)
        existing_qs = FinalGrade.objects.filter(
            course_offering=target_offering
        ).select_related("student", "enrollment")
        if enrollment is not None:
            existing = existing_qs.filter(enrollment=enrollment).first()
        else:
            existing = existing_qs.filter(student=target_student).first()

        if existing:
            existing.numeric_score = numeric_score
            existing.letter_grade = letter_grade
            existing.credits_awarded = credits_awarded
            existing.note = note
            if awarded_by is not None:
                existing.awarded_by = awarded_by
            existing.save()
            return existing

        final_grade = FinalGrade(
            course_offering=target_offering,
            enrollment=enrollment,
            student=target_student,
            numeric_score=numeric_score,
            letter_grade=letter_grade,
            credits_awarded=credits_awarded,
            note=note,
            awarded_by=awarded_by,
        )
        final_grade.save()
        return final_grade


def batch_record_final_grades(
    *,
    course_offering: CourseOffering,
    items: list[dict],
    awarded_by,
    department=None,
) -> list[FinalGrade]:
    """
    Records or updates multiple students' final grades and awarded credits for
    `course_offering` in a single atomic transaction.
    Rejects unauthorized teachers, duplicate students within the same payload,
    unenrolled students, and invalid scores or credits.
    """
    if not can_teacher_manage_course_grades(
        awarded_by,
        course_offering,
        department=department,
    ):
        raise PermissionDenied(
            "You do not have permission to manage final grades for this course offering."
        )

    seen_student_ids = set()
    for item in items:
        enrollment = item.get("enrollment")
        student = item.get("student") or (
            enrollment.student if enrollment is not None else None
        )
        if student is None:
            raise ValidationError(
                {
                    "final_grades": (
                        "Each final grade item must specify a student or enrollment."
                    )
                }
            )
        if student.id in seen_student_ids:
            raise ValidationError(
                {
                    "final_grades": (
                        f"Duplicate final grade entry for student '{student.login_id}' "
                        "in the same request payload."
                    )
                }
            )
        seen_student_ids.add(student.id)

    saved_final_grades = []
    with transaction.atomic():
        for item in items:
            fg = record_or_update_final_grade(
                course_offering=course_offering,
                enrollment=item.get("enrollment"),
                student=item.get("student"),
                numeric_score=item.get("numeric_score"),
                letter_grade=item.get("letter_grade", ""),
                credits_awarded=item.get("credits_awarded"),
                note=item.get("note", ""),
                awarded_by=awarded_by,
                department=department,
                _skip_perm_check=True,
            )
            saved_final_grades.append(fg)

    return saved_final_grades


def get_course_gradebook(course_offering: CourseOffering) -> dict:
    """
    Retrieves the complete gradebook for `course_offering` without N+1 queries:
    - All assessments for the course offering
    - All enrolled students (active and historical `completed`/`dropped` enrollments)
      along with their recorded `GradeRecord`s and `FinalGrade`.
    """
    assessments = list(
        Assessment.objects.filter(course_offering=course_offering)
        .select_related(
            "course_offering",
            "course_offering__subject",
            "course_offering__academic_term",
            "created_by",
        )
        .order_by("created_at", "title")
    )
    enrollments = list(
        CourseEnrollment.objects.filter(course_offering=course_offering)
        .select_related("student", "final_grade", "final_grade__awarded_by")
        .prefetch_related(
            Prefetch(
                "grade_records",
                queryset=GradeRecord.objects.select_related(
                    "assessment", "graded_by"
                ).order_by("assessment__created_at", "assessment__title"),
            )
        )
        .order_by(
            "student__last_name",
            "student__first_name",
            "student__login_id",
            "-is_active",
        )
    )
    return {
        "assessments": assessments,
        "enrollments": enrollments,
    }


def get_student_grades_overview(student, academic_term=None) -> list[CourseEnrollment]:
    """
    Retrieves all course enrollments (including historical `completed` and `dropped`
    records) for `student`, optionally filtered by `academic_term`, with all
    related `GradeRecord`s and `FinalGrade` preloaded in constant queries (no N+1).
    """
    enrollments_qs = (
        CourseEnrollment.objects.filter(student=student)
        .select_related(
            "course_offering",
            "course_offering__subject",
            "course_offering__academic_term",
            "final_grade",
        )
        .prefetch_related(
            Prefetch(
                "grade_records",
                queryset=GradeRecord.objects.select_related("assessment").order_by(
                    "assessment__created_at",
                    "assessment__title",
                ),
            )
        )
        .order_by(
            "-course_offering__academic_term__start_date",
            "course_offering__code",
            "-enrollment_date",
        )
    )
    if academic_term is not None:
        enrollments_qs = enrollments_qs.filter(
            course_offering__academic_term=academic_term
        )
    return list(enrollments_qs)
