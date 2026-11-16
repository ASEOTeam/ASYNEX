import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class AcademicTerm(models.Model):
    """
    Represents an academic term or semester (e.g., '2026-2027 Fall Semester').
    Enforces that `end_date` is strictly after `start_date`.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    name = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Term Name",
        help_text="Unique academic term name (e.g., 2026-2027 Fall Semester).",
    )
    start_date = models.DateField(
        verbose_name="Start Date",
    )
    end_date = models.DateField(
        verbose_name="End Date",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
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
        db_table = "academics_terms"
        verbose_name = "Academic Term"
        verbose_name_plural = "Academic Terms"
        ordering = ["-start_date", "name"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_date__gt=models.F("start_date")),
                name="academic_term_end_date_after_start_date",
            )
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.start_date} — {self.end_date})"

    def clean(self) -> None:
        super().clean()
        if self.name:
            self.name = self.name.strip()
        if not self.name:
            raise ValidationError({"name": "Academic term name cannot be blank."})
        if self.start_date and self.end_date and self.end_date <= self.start_date:
            raise ValidationError(
                {"end_date": "End date must be strictly after start date."}
            )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class AcademicGroup(models.Model):
    """
    Represents a student academic or language cohort group (e.g., '23E', 'N3C')
    associated with an `AcademicTerm`.

    Rules enforced:
    - `code` is normalized to uppercase (`strip().upper()`).
    - `code` is unique per `academic_term` (`unique_academic_group_code_per_term`),
      allowing the same group code (e.g., '23E', 'N3C') to exist across different
      academic terms/semesters while preventing duplicates within the same term.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    code = models.CharField(
        max_length=32,
        db_index=True,
        verbose_name="Group Code",
        help_text="Group code unique within the academic term (e.g., 23E, N3C).",
    )
    name = models.CharField(
        max_length=150,
        verbose_name="Group Name",
    )
    academic_term = models.ForeignKey(
        AcademicTerm,
        on_delete=models.PROTECT,
        related_name="groups",
        verbose_name="Academic Term",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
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
        db_table = "academics_groups"
        verbose_name = "Academic Group"
        verbose_name_plural = "Academic Groups"
        ordering = ["code"]
        constraints = [
            models.UniqueConstraint(
                fields=["academic_term", "code"],
                name="unique_academic_group_code_per_term",
            )
        ]

    def __str__(self) -> str:
        return f"{self.code} — {self.name}"

    def clean(self) -> None:
        super().clean()
        if self.code:
            self.code = self.code.strip().upper()
        if self.name:
            self.name = self.name.strip()
        if not self.code:
            raise ValidationError({"code": "Group code cannot be blank."})
        if not self.name:
            raise ValidationError({"name": "Group name cannot be blank."})
        if self.academic_term_id and self.code:
            duplicate_qs = AcademicGroup.objects.filter(
                academic_term_id=self.academic_term_id,
                code=self.code,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    {
                        "code": (
                            "An academic group with this code already exists "
                            "in the selected academic term."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class StudentGroupMembership(models.Model):
    """
    Enrolls a student user into an `AcademicGroup`.

    Rules enforced:
    - `student` must have `user_type == 'student'` (`student.is_student == True`).
    - A student may belong to multiple different groups simultaneously (e.g., '23E' and 'N3C').
    - Duplicate active memberships in the same group are prevented.
    - Historical inactive memberships (`is_active=False`) are preserved.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="group_memberships",
        verbose_name="Student",
    )
    academic_group = models.ForeignKey(
        AcademicGroup,
        on_delete=models.CASCADE,
        related_name="student_memberships",
        verbose_name="Academic Group",
    )
    enrollment_date = models.DateField(
        default=timezone.localdate,
        verbose_name="Enrollment Date",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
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
        db_table = "academics_student_group_memberships"
        verbose_name = "Student Group Membership"
        verbose_name_plural = "Student Group Memberships"
        ordering = ["-enrollment_date", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "academic_group"],
                condition=models.Q(is_active=True),
                name="unique_active_student_group_membership",
            )
        ]

    def __str__(self) -> str:
        status_label = "active" if self.is_active else "inactive"
        return f"{self.student.login_id} -> {self.academic_group.code} ({status_label})"

    def clean(self) -> None:
        super().clean()
        if self.student_id and not self.student.is_student:
            raise ValidationError(
                {
                    "student": (
                        "Only users with 'student' account type can be enrolled "
                        "in an academic group."
                    )
                }
            )
        if self.is_active and self.student_id and self.academic_group_id:
            duplicate_qs = StudentGroupMembership.objects.filter(
                student_id=self.student_id,
                academic_group_id=self.academic_group_id,
                is_active=True,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    "An active membership for this student in this academic group already exists."
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class Subject(models.Model):
    """
    Represents an academic course/subject in the university catalog
    (e.g., 'CS101 — Introduction to Programming', 'JLPT-N3 — Japanese N3').
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    code = models.CharField(
        max_length=32,
        unique=True,
        db_index=True,
        verbose_name="Subject Code",
        help_text="Unique subject identifier (e.g., CS101, JLPT-N3).",
    )
    name = models.CharField(
        max_length=200,
        verbose_name="Subject Name",
    )
    credits = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name="Credits",
        help_text="Optional credit value for the subject.",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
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
        db_table = "academics_subjects"
        verbose_name = "Subject"
        verbose_name_plural = "Subjects"
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} — {self.name}"

    def clean(self) -> None:
        super().clean()
        if self.code:
            self.code = self.code.strip().upper()
        if self.name:
            self.name = self.name.strip()
        if not self.code:
            raise ValidationError({"code": "Subject code cannot be blank."})
        if not self.name:
            raise ValidationError({"name": "Subject name cannot be blank."})

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class CourseOffering(models.Model):
    """
    Represents a concrete instance of a `Subject` offered during a specific
    `AcademicTerm` (e.g., 'CS101-A' and 'CS101-B' both offering 'CS101' in Fall 2026).

    Rules enforced:
    - The same `Subject` can have multiple offerings within the same `AcademicTerm`.
    - `code` is normalized to uppercase and must be unique within `academic_term`.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="course_offerings",
        verbose_name="Subject",
    )
    academic_term = models.ForeignKey(
        AcademicTerm,
        on_delete=models.PROTECT,
        related_name="course_offerings",
        verbose_name="Academic Term",
    )
    code = models.CharField(
        max_length=64,
        db_index=True,
        verbose_name="Offering Code",
        help_text="Unique offering code within the academic term (e.g., CS101-A, JLPT-N3-01).",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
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
        db_table = "academics_course_offerings"
        verbose_name = "Course Offering"
        verbose_name_plural = "Course Offerings"
        ordering = ["-academic_term__start_date", "code"]
        constraints = [
            models.UniqueConstraint(
                fields=["academic_term", "code"],
                name="unique_course_offering_code_per_term",
            )
        ]

    def __str__(self) -> str:
        return f"{self.code} ({self.subject.code} — {self.academic_term.name})"

    def clean(self) -> None:
        super().clean()
        if self.code:
            self.code = self.code.strip().upper()
        if not self.code:
            raise ValidationError({"code": "Course offering code cannot be blank."})
        if self.academic_term_id and self.code:
            duplicate_qs = CourseOffering.objects.filter(
                academic_term_id=self.academic_term_id,
                code=self.code,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    {
                        "code": (
                            "A course offering with this code already exists "
                            "in the selected academic term."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class CourseOfferingGroup(models.Model):
    """
    Links an `AcademicGroup` to a `CourseOffering`.

    Rules enforced:
    - Multiple `AcademicGroup` cohorts can attend the same `CourseOffering`.
    - Duplicate `(course_offering, academic_group)` assignments are prevented.
    - `course_offering.academic_term` and `academic_group.academic_term` must match.
    - Does not automatically enroll group members into `CourseEnrollment`.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    course_offering = models.ForeignKey(
        CourseOffering,
        on_delete=models.CASCADE,
        related_name="offering_groups",
        verbose_name="Course Offering",
    )
    academic_group = models.ForeignKey(
        AcademicGroup,
        on_delete=models.CASCADE,
        related_name="course_offering_links",
        verbose_name="Academic Group",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )

    class Meta:
        db_table = "academics_course_offering_groups"
        verbose_name = "Course Offering Group"
        verbose_name_plural = "Course Offering Groups"
        ordering = ["course_offering", "academic_group"]
        constraints = [
            models.UniqueConstraint(
                fields=["course_offering", "academic_group"],
                name="unique_course_offering_group",
            )
        ]

    def __str__(self) -> str:
        return f"{self.course_offering.code} <-> {self.academic_group.code}"

    def clean(self) -> None:
        super().clean()
        if self.course_offering_id and self.academic_group_id:
            if (
                self.course_offering.academic_term_id
                != self.academic_group.academic_term_id
            ):
                raise ValidationError(
                    {
                        "academic_group": (
                            "The academic group's term must match the course offering's "
                            "academic term."
                        )
                    }
                )
            duplicate_qs = CourseOfferingGroup.objects.filter(
                course_offering_id=self.course_offering_id,
                academic_group_id=self.academic_group_id,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    "This academic group is already assigned to this course offering."
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class TeachingAssignment(models.Model):
    """
    Assigns a teacher (`accounts.User` with `user_type == 'teacher'`) to a `CourseOffering`.

    Rules enforced:
    - Multiple teachers can be assigned to the same `CourseOffering`.
    - `teacher` must have `user_type == 'teacher'` (`teacher.is_teacher == True`).
    - An active assignment requires the teacher account itself to be active.
    - Duplicate active assignments for the same `(course_offering, teacher)` are prevented.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    course_offering = models.ForeignKey(
        CourseOffering,
        on_delete=models.CASCADE,
        related_name="teaching_assignments",
        verbose_name="Course Offering",
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="teaching_assignments",
        verbose_name="Teacher",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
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
        db_table = "academics_teaching_assignments"
        verbose_name = "Teaching Assignment"
        verbose_name_plural = "Teaching Assignments"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["course_offering", "teacher"],
                condition=models.Q(is_active=True),
                name="unique_active_teaching_assignment",
            )
        ]

    def __str__(self) -> str:
        status_label = "active" if self.is_active else "inactive"
        return f"{self.teacher.login_id} -> {self.course_offering.code} ({status_label})"

    def clean(self) -> None:
        super().clean()
        if self.teacher_id:
            if not self.teacher.is_teacher:
                raise ValidationError(
                    {
                        "teacher": (
                            "Only users with 'teacher' account type are eligible "
                            "for teaching assignments."
                        )
                    }
                )
            if self.is_active and not self.teacher.is_active:
                raise ValidationError(
                    {
                        "teacher": (
                            "An inactive teacher account cannot hold an active "
                            "teaching assignment."
                        )
                    }
                )
        if self.is_active and self.course_offering_id and self.teacher_id:
            duplicate_qs = TeachingAssignment.objects.filter(
                course_offering_id=self.course_offering_id,
                teacher_id=self.teacher_id,
                is_active=True,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    "An active teaching assignment for this teacher on this course "
                    "offering already exists."
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class CourseEnrollment(models.Model):
    """
    Enrolls an individual student (`accounts.User` with `user_type == 'student'`)
    into a `CourseOffering`.

    Rules enforced:
    - `student` must have `user_type == 'student'` (`student.is_student == True`).
    - Tracks `status` (`active`, `dropped`, `completed`), `is_active`, and `enrollment_date`.
    - Duplicate active enrollments in the same `CourseOffering` are prevented.
    - Historical (`dropped` / `completed`, `is_active=False`) enrollments are preserved.
    - Students are enrolled explicitly (not auto-enrolled from `CourseOfferingGroup`).
    """

    class EnrollmentStatus(models.TextChoices):
        ACTIVE = "active", "Active"
        DROPPED = "dropped", "Dropped"
        COMPLETED = "completed", "Completed"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    course_offering = models.ForeignKey(
        CourseOffering,
        on_delete=models.CASCADE,
        related_name="enrollments",
        verbose_name="Course Offering",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="course_enrollments",
        verbose_name="Student",
    )
    status = models.CharField(
        max_length=20,
        choices=EnrollmentStatus.choices,
        default=EnrollmentStatus.ACTIVE,
        db_index=True,
        verbose_name="Enrollment Status",
    )
    enrollment_date = models.DateField(
        default=timezone.localdate,
        verbose_name="Enrollment Date",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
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
        db_table = "academics_course_enrollments"
        verbose_name = "Course Enrollment"
        verbose_name_plural = "Course Enrollments"
        ordering = ["-enrollment_date", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["course_offering", "student"],
                condition=models.Q(is_active=True),
                name="unique_active_course_enrollment",
            )
        ]

    def __init__(self, *args, **kwargs):
        if "status" in kwargs and "is_active" not in kwargs:
            kwargs["is_active"] = kwargs["status"] == self.EnrollmentStatus.ACTIVE
        elif "is_active" in kwargs and "status" not in kwargs:
            if not kwargs["is_active"]:
                kwargs["status"] = self.EnrollmentStatus.DROPPED
        super().__init__(*args, **kwargs)
        self._initial_status = self.status
        self._initial_is_active = self.is_active

    def __str__(self) -> str:
        return f"{self.student.login_id} -> {self.course_offering.code} ({self.status})"

    def clean(self) -> None:
        super().clean()
        if self.status != self._initial_status:
            self.is_active = self.status == self.EnrollmentStatus.ACTIVE
        elif self.is_active != self._initial_is_active:
            if self.is_active:
                self.status = self.EnrollmentStatus.ACTIVE
            elif self.status == self.EnrollmentStatus.ACTIVE:
                self.status = self.EnrollmentStatus.DROPPED
        else:
            self.is_active = self.status == self.EnrollmentStatus.ACTIVE

        if self.student_id and not self.student.is_student:
            raise ValidationError(
                {
                    "student": (
                        "Only users with 'student' account type can be enrolled "
                        "in a course offering."
                    )
                }
            )
        if self.is_active and self.course_offering_id and self.student_id:
            duplicate_qs = CourseEnrollment.objects.filter(
                course_offering_id=self.course_offering_id,
                student_id=self.student_id,
                is_active=True,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    "An active enrollment for this student in this course offering already exists."
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
        self._initial_status = self.status
        self._initial_is_active = self.is_active
