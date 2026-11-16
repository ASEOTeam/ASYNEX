import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Announcement(models.Model):
    """
    Represents an official university announcement published by a `Department`.

    Rules enforced:
    - Every announcement belongs to an active `Department` (publisher).
    - `author` must be an active non-student account.
    - Supports `draft`, `published`, and `archived` lifecycle statuses.
    - Supports unified targeting: all students (`target_all_students=True`),
      specific `AcademicGroup`s (`AnnouncementGroupTarget`), and/or individual
      students (`AnnouncementStudentTarget`).
    - Works dynamically with any future `Department` without hardcoded names.
    """

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    department = models.ForeignKey(
        "organization.Department",
        on_delete=models.PROTECT,
        related_name="announcements",
        verbose_name="Publishing Department",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="authored_announcements",
        verbose_name="Author",
    )
    title = models.CharField(
        max_length=200,
        verbose_name="Title",
    )
    content = models.TextField(
        verbose_name="Content",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
        verbose_name="Status",
    )
    target_all_students = models.BooleanField(
        default=False,
        db_index=True,
        verbose_name="Target All Students",
        help_text="If checked, this announcement is visible to all active students.",
    )
    published_at = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True,
        verbose_name="Published At",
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
        db_table = "announcements_announcements"
        verbose_name = "Announcement"
        verbose_name_plural = "Announcements"
        ordering = ["-published_at", "-created_at"]

    def __str__(self) -> str:
        return f"[{self.department.code}] {self.title} ({self.status})"

    def clean(self) -> None:
        super().clean()
        if self.title:
            self.title = self.title.strip()
        if self.content:
            self.content = self.content.strip()

        if not self.title:
            raise ValidationError({"title": "Announcement title cannot be blank."})
        if not self.content:
            raise ValidationError({"content": "Announcement content cannot be blank."})

        if self.status not in self.Status.values:
            raise ValidationError({"status": "Invalid announcement status."})

        if self.department_id and not self.department.is_active:
            if self._state.adding or self.status != self.Status.ARCHIVED:
                raise ValidationError(
                    {
                        "department": (
                            "Announcements cannot be created or published for an "
                            "inactive department."
                        )
                    }
                )

        if self.author_id:
            if self.author.is_student:
                raise ValidationError(
                    {"author": "Student accounts cannot author or publish announcements."}
                )
            if not self.author.is_active:
                raise ValidationError(
                    {"author": "Inactive accounts cannot author or publish announcements."}
                )

        if self.status == self.Status.PUBLISHED and self.published_at is None:
            self.published_at = timezone.now()

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class AnnouncementGroupTarget(models.Model):
    """
    Targets an `Announcement` to a specific `AcademicGroup`.
    Prevents duplicate group targets on the same announcement.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    announcement = models.ForeignKey(
        Announcement,
        on_delete=models.CASCADE,
        related_name="group_targets",
        verbose_name="Announcement",
    )
    academic_group = models.ForeignKey(
        "academics.AcademicGroup",
        on_delete=models.CASCADE,
        related_name="announcement_targets",
        verbose_name="Academic Group",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )

    class Meta:
        db_table = "announcements_group_targets"
        verbose_name = "Announcement Group Target"
        verbose_name_plural = "Announcement Group Targets"
        ordering = ["academic_group__code"]
        constraints = [
            models.UniqueConstraint(
                fields=["announcement", "academic_group"],
                name="unique_announcement_group_target",
            )
        ]

    def __str__(self) -> str:
        return f"{self.announcement.title} -> Group {self.academic_group.code}"

    def clean(self) -> None:
        super().clean()
        if self.announcement_id and self.academic_group_id:
            duplicate_qs = AnnouncementGroupTarget.objects.filter(
                announcement_id=self.announcement_id,
                academic_group_id=self.academic_group_id,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    "This academic group is already targeted by this announcement."
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class AnnouncementStudentTarget(models.Model):
    """
    Targets an `Announcement` to an individual student (`accounts.User`).
    Prevents duplicate student targets on the same announcement.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    announcement = models.ForeignKey(
        Announcement,
        on_delete=models.CASCADE,
        related_name="student_targets",
        verbose_name="Announcement",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="announcement_targets",
        verbose_name="Student",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )

    class Meta:
        db_table = "announcements_student_targets"
        verbose_name = "Announcement Student Target"
        verbose_name_plural = "Announcement Student Targets"
        ordering = ["student__login_id"]
        constraints = [
            models.UniqueConstraint(
                fields=["announcement", "student"],
                name="unique_announcement_student_target",
            )
        ]

    def __str__(self) -> str:
        return f"{self.announcement.title} -> {self.student.login_id}"

    def clean(self) -> None:
        super().clean()
        if self.student_id and not self.student.is_student:
            raise ValidationError(
                {
                    "student": (
                        "Only users with 'student' account type can be targeted "
                        "as student recipients."
                    )
                }
            )
        if self.announcement_id and self.student_id:
            duplicate_qs = AnnouncementStudentTarget.objects.filter(
                announcement_id=self.announcement_id,
                student_id=self.student_id,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    "This student is already targeted by this announcement."
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
