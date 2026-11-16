from decimal import Decimal
import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from apps.academics.models import CourseEnrollment


class Assessment(models.Model):
    """
    Represents a graded evaluation item within a `CourseOffering`
    (e.g., Assignment, Quiz, Midterm Exam, Final Exam, Project).

    Rules enforced:
    - Multiple assessments can exist per `CourseOffering`.
    - `max_score` is configurable per assessment and must be strictly positive (`> 0`).
    - `title` is unique within a `CourseOffering`.
    - Does not hardcode university grading weights or passing thresholds
      (documented as pending university requirements).
    """

    class AssessmentType(models.TextChoices):
        ASSIGNMENT = "assignment", "Assignment"
        QUIZ = "quiz", "Quiz"
        MIDTERM = "midterm", "Midterm Exam"
        FINAL = "final", "Final Exam"
        PROJECT = "project", "Project"
        LAB = "lab", "Laboratory Work"
        OTHER = "other", "Other"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    course_offering = models.ForeignKey(
        "academics.CourseOffering",
        on_delete=models.PROTECT,
        related_name="assessments",
        verbose_name="Course Offering",
    )
    title = models.CharField(
        max_length=150,
        verbose_name="Assessment Title",
        help_text="Name of the assessment (e.g., Midterm Exam, Assignment 1).",
    )
    assessment_type = models.CharField(
        max_length=32,
        choices=AssessmentType.choices,
        default=AssessmentType.ASSIGNMENT,
        db_index=True,
        verbose_name="Assessment Type",
    )
    max_score = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        verbose_name="Maximum Score",
        help_text="Configurable maximum possible score (must be > 0).",
    )
    due_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Due / Exam Date",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_assessments",
        verbose_name="Created By",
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
        db_table = "grading_assessments"
        verbose_name = "Assessment"
        verbose_name_plural = "Assessments"
        ordering = ["course_offering", "created_at", "title"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(max_score__gt=0),
                name="grading_assessment_max_score_positive",
            ),
            models.UniqueConstraint(
                fields=["course_offering", "title"],
                name="unique_assessment_title_per_course_offering",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.course_offering.code} — {self.title} (max: {self.max_score})"

    def clean(self) -> None:
        super().clean()
        if self.title:
            self.title = self.title.strip()
        if not self.title:
            raise ValidationError({"title": "Assessment title cannot be blank."})

        if self.assessment_type not in self.AssessmentType.values:
            raise ValidationError({"assessment_type": "Invalid assessment type."})

        if self.max_score is None or Decimal(str(self.max_score)) <= Decimal("0"):
            raise ValidationError(
                {"max_score": "Maximum score must be strictly greater than zero."}
            )

        if self.created_by_id:
            if not (self.created_by.is_teacher or self.created_by.is_superuser):
                raise ValidationError(
                    {
                        "created_by": (
                            "Only teacher accounts or superusers can create assessments."
                        )
                    }
                )
            if not self.created_by.is_active:
                raise ValidationError(
                    {"created_by": "Inactive accounts cannot create assessments."}
                )

        if self.course_offering_id and self.title:
            duplicate_qs = Assessment.objects.filter(
                course_offering_id=self.course_offering_id,
                title__iexact=self.title,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    {
                        "title": (
                            "An assessment with this title already exists for this "
                            "course offering."
                        )
                    }
                )

        if self.pk and Assessment.objects.filter(pk=self.pk).exists():
            exceeding_record = self.grade_records.filter(
                score__gt=self.max_score
            ).first()
            if exceeding_record:
                raise ValidationError(
                    {
                        "max_score": (
                            f"Cannot set max_score ({self.max_score}) below an already "
                            f"recorded student score ({exceeding_record.score})."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class GradeRecord(models.Model):
    """
    Stores a student's score for a specific `Assessment`, linked to both
    `Assessment` (which belongs to `CourseOffering`) and `CourseEnrollment`.

    Rules enforced:
    - `0 <= score <= assessment.max_score`.
    - `enrollment.course_offering` must match `assessment.course_offering`.
    - `enrollment.student` must match `student` (`user_type == 'student'`).
    - Supports grade correction in-place without creating duplicate records.
    - Preserves historical grade records even if the student later completes
      or drops the course.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.PROTECT,
        related_name="grade_records",
        verbose_name="Assessment",
    )
    enrollment = models.ForeignKey(
        "academics.CourseEnrollment",
        on_delete=models.PROTECT,
        related_name="grade_records",
        verbose_name="Course Enrollment",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="grade_records",
        verbose_name="Student",
    )
    score = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        verbose_name="Score",
    )
    feedback = models.TextField(
        blank=True,
        default="",
        verbose_name="Feedback / Note",
    )
    graded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="graded_assessment_records",
        verbose_name="Graded By",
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
        db_table = "grading_grade_records"
        verbose_name = "Grade Record"
        verbose_name_plural = "Grade Records"
        ordering = ["assessment", "student__last_name", "student__login_id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(score__gte=0),
                name="grading_grade_record_score_non_negative",
            ),
            models.UniqueConstraint(
                fields=["assessment", "enrollment"],
                name="unique_grade_record_per_assessment_and_enrollment",
            ),
            models.UniqueConstraint(
                fields=["assessment", "student"],
                name="unique_grade_record_per_assessment_and_student",
            ),
        ]

    def __str__(self) -> str:
        return (
            f"{self.student.login_id} | {self.assessment.title}: "
            f"{self.score}/{self.assessment.max_score}"
        )

    def clean(self) -> None:
        super().clean()
        if self.feedback:
            self.feedback = self.feedback.strip()

        # Auto-resolve student from enrollment or enrollment from (course_offering, student)
        if self.enrollment_id and not self.student_id:
            self.student = self.enrollment.student
        elif self.student_id and self.assessment_id and not self.enrollment_id:
            resolved_enrollment = (
                CourseEnrollment.objects.filter(
                    course_offering_id=self.assessment.course_offering_id,
                    student_id=self.student_id,
                )
                .order_by("-is_active", "-enrollment_date", "-created_at")
                .first()
            )
            if resolved_enrollment:
                self.enrollment = resolved_enrollment
            else:
                raise ValidationError(
                    {
                        "enrollment": (
                            "Student is not enrolled in this assessment's course offering."
                        )
                    }
                )

        if self.student_id and not self.student.is_student:
            raise ValidationError(
                {"student": "Only student accounts can receive assessment grades."}
            )

        if self.graded_by_id:
            if not (self.graded_by.is_teacher or self.graded_by.is_superuser):
                raise ValidationError(
                    {
                        "graded_by": (
                            "Only teacher accounts or superusers can record or modify grades."
                        )
                    }
                )
            if not self.graded_by.is_active:
                raise ValidationError(
                    {"graded_by": "Inactive accounts cannot record or modify grades."}
                )

        if self.enrollment_id and self.student_id:
            if self.enrollment.student_id != self.student_id:
                raise ValidationError(
                    {
                        "student": (
                            "The selected student does not match the course enrollment's student."
                        )
                    }
                )

        if self.assessment_id and self.enrollment_id:
            if (
                self.enrollment.course_offering_id
                != self.assessment.course_offering_id
            ):
                raise ValidationError(
                    {
                        "enrollment": (
                            "The course enrollment must belong to the same course offering "
                            "as the assessment."
                        )
                    }
                )

            # New grade records require an active enrollment (or completed enrollment)
            if (
                self._state.adding
                and self.enrollment.status == CourseEnrollment.EnrollmentStatus.DROPPED
            ):
                raise ValidationError(
                    {
                        "enrollment": (
                            "Cannot record a new assessment grade for a dropped course enrollment."
                        )
                    }
                )

            duplicate_qs = GradeRecord.objects.filter(
                assessment_id=self.assessment_id,
                student_id=self.student_id,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    "A grade record for this student on this assessment already exists. "
                    "Update the existing record instead of creating a duplicate."
                )

        if self.score is None:
            raise ValidationError({"score": "Score is required."})

        score_val = Decimal(str(self.score))
        if score_val < Decimal("0"):
            raise ValidationError({"score": "Score cannot be negative."})

        if self.assessment_id and score_val > Decimal(str(self.assessment.max_score)):
            raise ValidationError(
                {
                    "score": (
                        f"Score ({self.score}) cannot exceed the assessment's "
                        f"maximum score ({self.assessment.max_score})."
                    )
                }
            )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class FinalGrade(models.Model):
    """
    Stores a student's final course result and optional credits awarded,
    linked to `CourseOffering` and `CourseEnrollment`.

    Rules enforced:
    - Linked to `CourseOffering`, `CourseEnrollment`, and `student`.
    - Prevents duplicate final grades per enrollment / `(course_offering, student)`.
    - Supports in-place grade correction and preserves historical final grades.
    - `credits_awarded` is optional (`null=True, blank=True`); if provided and
      the subject defines `credits`, `credits_awarded` cannot exceed `subject.credits`.
    - Does not hardcode GPA formulas or passing thresholds (pending university rules).
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    course_offering = models.ForeignKey(
        "academics.CourseOffering",
        on_delete=models.PROTECT,
        related_name="final_grades",
        verbose_name="Course Offering",
    )
    enrollment = models.OneToOneField(
        "academics.CourseEnrollment",
        on_delete=models.PROTECT,
        related_name="final_grade",
        verbose_name="Course Enrollment",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="final_grades",
        verbose_name="Student",
    )
    numeric_score = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Final Numeric Score",
    )
    letter_grade = models.CharField(
        max_length=16,
        blank=True,
        default="",
        verbose_name="Final Letter / Result Grade",
        help_text="Optional grade representation (e.g., A, B+, Pass).",
    )
    credits_awarded = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name="Credits Awarded",
        help_text="Optional credits awarded for completing the course.",
    )
    note = models.TextField(
        blank=True,
        default="",
        verbose_name="Note",
    )
    awarded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="awarded_final_grades",
        verbose_name="Awarded By",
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
        db_table = "grading_final_grades"
        verbose_name = "Final Grade"
        verbose_name_plural = "Final Grades"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(numeric_score__isnull=True)
                    | models.Q(numeric_score__gte=0)
                ),
                name="grading_final_grade_score_non_negative",
            ),
            models.UniqueConstraint(
                fields=["course_offering", "student"],
                name="unique_final_grade_per_course_offering_and_student",
            ),
        ]

    def __str__(self) -> str:
        result_parts = []
        if self.numeric_score is not None:
            result_parts.append(str(self.numeric_score))
        if self.letter_grade:
            result_parts.append(self.letter_grade)
        result_str = " / ".join(result_parts) if result_parts else "N/A"
        credits_str = (
            f" ({self.credits_awarded} cr)"
            if self.credits_awarded is not None
            else ""
        )
        return (
            f"{self.student.login_id} -> {self.course_offering.code}: "
            f"{result_str}{credits_str}"
        )

    def clean(self) -> None:
        super().clean()
        if self.letter_grade:
            self.letter_grade = self.letter_grade.strip().upper()
        if self.note:
            self.note = self.note.strip()

        # Auto-sync course_offering and student from enrollment, or resolve enrollment
        if self.enrollment_id:
            if not self.course_offering_id:
                self.course_offering = self.enrollment.course_offering
            if not self.student_id:
                self.student = self.enrollment.student
        elif self.course_offering_id and self.student_id:
            resolved_enrollment = (
                CourseEnrollment.objects.filter(
                    course_offering_id=self.course_offering_id,
                    student_id=self.student_id,
                )
                .order_by("-is_active", "-enrollment_date", "-created_at")
                .first()
            )
            if resolved_enrollment:
                self.enrollment = resolved_enrollment
            else:
                raise ValidationError(
                    {
                        "enrollment": (
                            "Student does not have a course enrollment in this course offering."
                        )
                    }
                )

        if self.student_id and not self.student.is_student:
            raise ValidationError(
                {"student": "Only student accounts can receive final course grades."}
            )

        if self.awarded_by_id:
            if not (self.awarded_by.is_teacher or self.awarded_by.is_superuser):
                raise ValidationError(
                    {
                        "awarded_by": (
                            "Only teacher accounts or superusers can award final grades."
                        )
                    }
                )
            if not self.awarded_by.is_active:
                raise ValidationError(
                    {"awarded_by": "Inactive accounts cannot award final grades."}
                )

        if self.enrollment_id and self.course_offering_id:
            if self.enrollment.course_offering_id != self.course_offering_id:
                raise ValidationError(
                    {
                        "course_offering": (
                            "The course offering must match the enrollment's course offering."
                        )
                    }
                )

        if self.enrollment_id and self.student_id:
            if self.enrollment.student_id != self.student_id:
                raise ValidationError(
                    {
                        "student": (
                            "The student must match the enrollment's student."
                        )
                    }
                )
            if (
                self._state.adding
                and self.enrollment.status == CourseEnrollment.EnrollmentStatus.DROPPED
            ):
                raise ValidationError(
                    {
                        "enrollment": (
                            "Cannot record a new final grade for a dropped course enrollment."
                        )
                    }
                )

        if self.numeric_score is None and not self.letter_grade:
            raise ValidationError(
                "At least one of numeric_score or letter_grade must be provided."
            )

        if (
            self.numeric_score is not None
            and Decimal(str(self.numeric_score)) < Decimal("0")
        ):
            raise ValidationError(
                {"numeric_score": "Final numeric score cannot be negative."}
            )

        if self.credits_awarded is not None and self.course_offering_id:
            subject_credits = self.course_offering.subject.credits
            if subject_credits is not None and self.credits_awarded > subject_credits:
                raise ValidationError(
                    {
                        "credits_awarded": (
                            f"Credits awarded ({self.credits_awarded}) cannot exceed "
                            f"the subject's maximum credits ({subject_credits})."
                        )
                    }
                )

        if self.course_offering_id and self.student_id:
            duplicate_qs = FinalGrade.objects.filter(
                course_offering_id=self.course_offering_id,
                student_id=self.student_id,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    "A final grade for this student in this course offering already exists. "
                    "Update the existing final grade instead of creating a duplicate."
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
