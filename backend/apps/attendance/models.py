import uuid
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import models
from apps.academics.models import StudentGroupMembership


class AttendanceSession(models.Model):
    """
    Represents an actual occurrence of a recurring `WeeklyLessonRule` on a
    specific calendar date (`lesson_date`) for recording student attendance.

    Rules enforced:
    - `lesson_date` must fall within the lesson's `AcademicTerm` `[start_date, end_date]`.
    - `lesson_date.isoweekday()` must match `lesson_rule.weekday`.
    - Duplicate sessions for the same `(lesson_rule, lesson_date)` are prevented.
    - Supports lessons shared by multiple `AcademicGroup` cohorts and deduplicates
      students in `get_eligible_roster()`.
    - Does not automatically mark unrecorded students absent.
    """

    class SessionStatus(models.TextChoices):
        OPEN = "open", "Open"
        CLOSED = "closed", "Closed"
        CANCELLED = "cancelled", "Cancelled"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    lesson_rule = models.ForeignKey(
        "timetable.WeeklyLessonRule",
        on_delete=models.PROTECT,
        related_name="attendance_sessions",
        verbose_name="Weekly Lesson Rule",
    )
    lesson_date = models.DateField(
        db_index=True,
        verbose_name="Lesson Date",
    )
    status = models.CharField(
        max_length=20,
        choices=SessionStatus.choices,
        default=SessionStatus.OPEN,
        db_index=True,
        verbose_name="Session Status",
    )
    opened_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="opened_attendance_sessions",
        verbose_name="Opened By",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Updated At",
    )

    class Meta:
        db_table = "attendance_sessions"
        verbose_name = "Attendance Session"
        verbose_name_plural = "Attendance Sessions"
        ordering = ["-lesson_date", "lesson_rule__start_time"]
        constraints = [
            models.UniqueConstraint(
                fields=["lesson_rule", "lesson_date"],
                name="unique_attendance_session_per_lesson_and_date",
            )
        ]

    def __str__(self) -> str:
        return (
            f"{self.lesson_rule.course_offering.code} | {self.lesson_date} "
            f"({self.status})"
        )

    def clean(self) -> None:
        super().clean()
        if self.status not in self.SessionStatus.values:
            raise ValidationError({"status": "Invalid attendance session status."})

        if self.opened_by_id:
            if not (self.opened_by.is_teacher or self.opened_by.is_superuser):
                raise ValidationError(
                    {
                        "opened_by": (
                            "Only teacher accounts or superusers can open an "
                            "attendance session."
                        )
                    }
                )
            if not self.opened_by.is_active:
                raise ValidationError(
                    {
                        "opened_by": (
                            "Inactive accounts cannot open an attendance session."
                        )
                    }
                )

        if self.lesson_rule_id and self.lesson_date:
            lesson = self.lesson_rule
            term = lesson.course_offering.academic_term

            # 1. Validate lesson_date against AcademicTerm date range
            if self.lesson_date < term.start_date or self.lesson_date > term.end_date:
                raise ValidationError(
                    {
                        "lesson_date": (
                            f"Lesson date ({self.lesson_date}) must fall within the "
                            f"academic term '{term.name}' ({term.start_date} — {term.end_date})."
                        )
                    }
                )

            # 2. Validate lesson_date weekday matches WeeklyLessonRule.weekday
            if self.lesson_date.isoweekday() != lesson.weekday:
                raise ValidationError(
                    {
                        "lesson_date": (
                            f"Lesson date ({self.lesson_date}) weekday does not match "
                            f"the scheduled lesson weekday ({lesson.get_weekday_display()})."
                        )
                    }
                )

            # 3. Prevent duplicate sessions for the same lesson_rule and lesson_date
            duplicate_qs = AttendanceSession.objects.filter(
                lesson_rule_id=self.lesson_rule_id,
                lesson_date=self.lesson_date,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    "An attendance session for this lesson and date already exists."
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def get_eligible_roster(self):
        """
        Returns a deduplicated QuerySet of eligible students (`accounts.User`)
        across all active `AcademicGroup` cohorts assigned to `self.lesson_rule`.
        Ensures students who belong to multiple groups attending the same shared
        lesson appear only once in the roster.
        """
        User = get_user_model()
        return (
            User.objects.filter(
                user_type=User.UserType.STUDENT,
                is_active=True,
                group_memberships__is_active=True,
                group_memberships__academic_group__is_active=True,
                group_memberships__academic_group__weekly_lesson_links__lesson_rule_id=(
                    self.lesson_rule_id
                ),
            )
            .distinct()
            .order_by("last_name", "first_name", "login_id")
        )


class AttendanceRecord(models.Model):
    """
    Records an individual student's attendance status (`present`, `absent`,
    `late`, `excused`) and optional note for an `AttendanceSession`.

    Rules enforced:
    - `student` must have `user_type == 'student'`.
    - Duplicate records for the same `(session, student)` are prevented.
    - Student eligibility is validated against active `StudentGroupMembership`
      in the groups assigned to `session.lesson_rule`.
    - Historical attendance records are preserved even if a student's group
      membership is later deactivated (`is_active=False`).
    """

    class AttendanceStatus(models.TextChoices):
        PRESENT = "present", "Present"
        ABSENT = "absent", "Absent"
        LATE = "late", "Late"
        EXCUSED = "excused", "Excused"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    session = models.ForeignKey(
        AttendanceSession,
        on_delete=models.CASCADE,
        related_name="records",
        verbose_name="Attendance Session",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="attendance_records",
        verbose_name="Student",
    )
    status = models.CharField(
        max_length=20,
        choices=AttendanceStatus.choices,
        db_index=True,
        verbose_name="Attendance Status",
    )
    note = models.TextField(
        blank=True,
        default="",
        verbose_name="Note",
    )
    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="marked_attendance_records",
        verbose_name="Marked By",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Updated At",
    )

    class Meta:
        db_table = "attendance_records"
        verbose_name = "Attendance Record"
        verbose_name_plural = "Attendance Records"
        ordering = ["student__last_name", "student__first_name", "student__login_id"]
        constraints = [
            models.UniqueConstraint(
                fields=["session", "student"],
                name="unique_student_attendance_per_session",
            )
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._initial_session_id = self.session_id
        self._initial_student_id = self.student_id

    def __str__(self) -> str:
        return (
            f"{self.student.login_id} | {self.session.lesson_date} "
            f"-> {self.status}"
        )

    def clean(self) -> None:
        super().clean()
        if self.note:
            self.note = self.note.strip()

        if self.status not in self.AttendanceStatus.values:
            raise ValidationError(
                {
                    "status": (
                        "Attendance status must be one of: "
                        "present, absent, late, excused."
                    )
                }
            )

        if self.student_id and not self.student.is_student:
            raise ValidationError(
                {
                    "student": (
                        "Only users with 'student' account type can have "
                        "attendance records."
                    )
                }
            )

        if self.marked_by_id:
            if not (self.marked_by.is_teacher or self.marked_by.is_superuser):
                raise ValidationError(
                    {
                        "marked_by": (
                            "Only teacher accounts or superusers can mark attendance."
                        )
                    }
                )
            if not self.marked_by.is_active:
                raise ValidationError(
                    {"marked_by": "Inactive accounts cannot mark attendance."}
                )

        if self.session_id and self.student_id:
            # 1. Prevent duplicate records for the same session and student
            duplicate_qs = AttendanceRecord.objects.filter(
                session_id=self.session_id,
                student_id=self.student_id,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    "An attendance record for this student in this session already exists."
                )

            # 2. Validate student eligibility via active group membership in the lesson's groups
            # If updating an existing historical record where session and student have not changed,
            # also allow historical (inactive) group membership in the lesson's groups so historical
            # records remain preserved and editable even after a student leaves a group.
            is_new_or_reassigned = (
                self._state.adding
                or self.session_id != self._initial_session_id
                or self.student_id != self._initial_student_id
            )
            lesson_rule_id = self.session.lesson_rule_id
            membership_qs = StudentGroupMembership.objects.filter(
                student_id=self.student_id,
                academic_group__weekly_lesson_links__lesson_rule_id=lesson_rule_id,
            )
            if is_new_or_reassigned:
                membership_qs = membership_qs.filter(
                    is_active=True,
                    academic_group__is_active=True,
                )

            if not membership_qs.exists():
                raise ValidationError(
                    {
                        "student": (
                            "Student does not hold an active membership in any "
                            "academic group assigned to this lesson."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
        self._initial_session_id = self.session_id
        self._initial_student_id = self.student_id
