import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Department(models.Model):
    """
    Represents an institutional university department (administrative or academic).

    Examples: IT Department ('IT'), Academic Affairs ('ACADEMIC'), Computer Science ('CS').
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
        verbose_name="Department Code",
        help_text="Unique institutional code for the department (e.g., IT, HR, CS).",
    )
    name = models.CharField(
        max_length=200,
        verbose_name="Department Name",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
        help_text="Designates whether this department is currently active.",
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
        db_table = "organization_departments"
        verbose_name = "Department"
        verbose_name_plural = "Departments"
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
            raise ValidationError({"code": "Department code cannot be blank."})
        if not self.name:
            raise ValidationError({"name": "Department name cannot be blank."})

    def save(self, *args, **kwargs):
        if self.code:
            self.code = self.code.strip().upper()
        if self.name:
            self.name = self.name.strip()
        super().save(*args, **kwargs)


class DepartmentMembership(models.Model):
    """
    Links a staff/faculty user to a university Department.

    - Allows a staff member to belong to multiple different departments simultaneously.
    - Enforces a partial unique constraint so a user cannot have duplicate active
      memberships in the same department, while preserving inactive historical records.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="department_memberships",
        verbose_name="User",
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name="memberships",
        verbose_name="Department",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
        help_text="Designates whether this department membership is currently active.",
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
        db_table = "organization_department_memberships"
        verbose_name = "Department Membership"
        verbose_name_plural = "Department Memberships"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "department"],
                condition=models.Q(is_active=True),
                name="unique_active_department_membership",
            )
        ]

    def __str__(self) -> str:
        status_label = "active" if self.is_active else "inactive"
        return f"{self.user.login_id} -> {self.department.code} ({status_label})"

    def clean(self) -> None:
        super().clean()
        if self.is_active and self.user_id and self.department_id:
            duplicate_qs = DepartmentMembership.objects.filter(
                user_id=self.user_id,
                department_id=self.department_id,
                is_active=True,
            ).exclude(pk=self.pk)
            if duplicate_qs.exists():
                raise ValidationError(
                    "An active membership for this user in this department already exists."
                )
