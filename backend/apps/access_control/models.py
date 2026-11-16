import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class SystemPermissions:
    """
    Canonical permission codes used across the ASYNEX platform.
    """

    ACCOUNTS_PROVISION_STUDENT = "accounts.provision_student"
    TIMETABLE_MANAGE = "timetable.manage"
    ATTENDANCE_MARK = "attendance.mark"
    GRADES_MANAGE = "grades.manage"
    ANNOUNCEMENTS_PUBLISH = "announcements.publish"

    DEFAULT_DEFINITIONS = (
        (
            ACCOUNTS_PROVISION_STUDENT,
            "Provision Student Accounts",
            "Create unactivated student accounts and issue activation codes.",
        ),
        (
            TIMETABLE_MANAGE,
            "Manage Timetables",
            "Create, update, and schedule academic timetable slots.",
        ),
        (
            ATTENDANCE_MARK,
            "Mark Student Attendance",
            "Record and update student attendance for sessions.",
        ),
        (
            GRADES_MANAGE,
            "Manage Student Grades",
            "Enter and modify student assessment and course grades.",
        ),
        (
            ANNOUNCEMENTS_PUBLISH,
            "Publish Announcements",
            "Create and publish university or department announcements.",
        ),
    )


class Permission(models.Model):
    """
    Represents an atomic functional capability in the ASYNEX system
    (e.g., `accounts.provision_student`, `timetable.manage`, `grades.manage`).
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    code = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        verbose_name="Permission Code",
        help_text="Unique dot-separated code (e.g., timetable.manage, attendance.mark).",
    )
    name = models.CharField(
        max_length=150,
        verbose_name="Permission Name",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Description",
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
        db_table = "access_control_permissions"
        verbose_name = "Permission"
        verbose_name_plural = "Permissions"
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} ({self.name})"

    def clean(self) -> None:
        super().clean()
        if self.code:
            self.code = self.code.strip().lower()
        if self.name:
            self.name = self.name.strip()
        if not self.code:
            raise ValidationError({"code": "Permission code cannot be blank."})
        if not self.name:
            raise ValidationError({"name": "Permission name cannot be blank."})

    def save(self, *args, **kwargs):
        if self.code:
            self.code = self.code.strip().lower()
        if self.name:
            self.name = self.name.strip()
        super().save(*args, **kwargs)


class Role(models.Model):
    """
    Represents an institutional role (e.g., `IT_ADMIN`, `DEAN`, `TEACHER`, `REGISTRAR`)
    that bundles a dynamic set of Permissions via `RolePermission`.
    """

    class Scope(models.TextChoices):
        ANY = "any", "Global or Department-Scoped"
        GLOBAL = "global", "Global Only"
        DEPARTMENT = "department", "Department-Scoped Only"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    code = models.CharField(
        max_length=64,
        unique=True,
        db_index=True,
        verbose_name="Role Code",
        help_text="Unique uppercase role identifier (e.g., DEAN, DEPARTMENT_HEAD, TEACHER).",
    )
    name = models.CharField(
        max_length=150,
        verbose_name="Role Name",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Description",
    )
    scope = models.CharField(
        max_length=20,
        choices=Scope.choices,
        default=Scope.ANY,
        verbose_name="Allowed Scope",
    )
    permissions = models.ManyToManyField(
        Permission,
        through="RolePermission",
        related_name="roles",
        verbose_name="Permissions",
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
        db_table = "access_control_roles"
        verbose_name = "Role"
        verbose_name_plural = "Roles"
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
            raise ValidationError({"code": "Role code cannot be blank."})
        if not self.name:
            raise ValidationError({"name": "Role name cannot be blank."})

    def save(self, *args, **kwargs):
        if self.code:
            self.code = self.code.strip().upper()
        if self.name:
            self.name = self.name.strip()
        super().save(*args, **kwargs)


class RolePermission(models.Model):
    """
    Explicit association linking a `Role` to a `Permission`.
    Enables dynamic assignment and removal of permissions on roles.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="role_permissions",
        verbose_name="Role",
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="permission_roles",
        verbose_name="Permission",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )

    class Meta:
        db_table = "access_control_role_permissions"
        verbose_name = "Role Permission"
        verbose_name_plural = "Role Permissions"
        ordering = ["role__code", "permission__code"]
        constraints = [
            models.UniqueConstraint(
                fields=["role", "permission"],
                name="unique_role_permission",
            )
        ]

    def __str__(self) -> str:
        return f"{self.role.code} -> {self.permission.code}"


class RoleAssignment(models.Model):
    """
    Assigns a `Role` to a `User`, either globally (`department=None`)
    or scoped to a specific `Department` (`department=<Department>`).

    Supports:
    - Multiple roles per user (across global and multiple departments).
    - Instant role revocation (`revoke()` sets `is_active=False` and `revoked_at`).
    - Partial unique constraints preventing duplicate active assignments.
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
        related_name="role_assignments",
        verbose_name="User",
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="assignments",
        verbose_name="Role",
    )
    department = models.ForeignKey(
        "organization.Department",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="role_assignments",
        verbose_name="Department Scope",
        help_text=(
            "Leave empty for a global university-wide role; select a department "
            "for a department-scoped role."
        ),
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_role_assignments",
        verbose_name="Assigned By",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
        help_text="Designates whether this role assignment is currently active (False if revoked).",
    )
    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Revoked At",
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
        db_table = "access_control_role_assignments"
        verbose_name = "Role Assignment"
        verbose_name_plural = "Role Assignments"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "role"],
                condition=models.Q(department__isnull=True, is_active=True),
                name="unique_active_global_role_assignment",
            ),
            models.UniqueConstraint(
                fields=["user", "role", "department"],
                condition=models.Q(department__isnull=False, is_active=True),
                name="unique_active_department_role_assignment",
            ),
        ]

    def __str__(self) -> str:
        scope_label = self.department.code if self.department else "GLOBAL"
        status_label = "active" if self.is_active else "revoked"
        return f"{self.user.login_id} :: {self.role.code} [{scope_label}] ({status_label})"

    def clean(self) -> None:
        super().clean()
        if self.role_id:
            if self.role.scope == Role.Scope.GLOBAL and self.department_id is not None:
                raise ValidationError(
                    {
                        "department": (
                            f"Role '{self.role.code}' is global-only and cannot be "
                            "scoped to a department."
                        )
                    }
                )
            if self.role.scope == Role.Scope.DEPARTMENT and self.department_id is None:
                raise ValidationError(
                    {"department": f"Role '{self.role.code}' requires a department scope."}
                )

    def revoke(self) -> None:
        """Revoke this role assignment immediately."""
        self.is_active = False
        self.revoked_at = timezone.now()
        self.save(update_fields=["is_active", "revoked_at", "updated_at"])
