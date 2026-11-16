import uuid
from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone
from apps.accounts.managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model for ASYNEX University Management Platform.

    Supports student, teacher, and administrative staff accounts within a single
    unified identity model using a UUID primary key and a unique institutional
    `login_id` for authentication.

    Prepared for future Role-Based Access Control (RBAC) via PermissionsMixin
    and future `apps.access_control` integration.
    """

    class UserType(models.TextChoices):
        STUDENT = "student", "Student"
        TEACHER = "teacher", "Teacher"
        STAFF = "staff", "Administrative Staff"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    login_id = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        verbose_name="Institutional Login ID",
        help_text="Unique institutional identifier (e.g., student ID, teacher ID, or staff ID).",
    )
    email = models.EmailField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Email Address",
        help_text="Optional email address for notifications and recovery.",
    )
    first_name = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="First Name",
    )
    last_name = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Last Name",
    )
    user_type = models.CharField(
        max_length=20,
        choices=UserType.choices,
        default=UserType.STUDENT,
        db_index=True,
        verbose_name="Account Type",
        help_text="Account classification: student, teacher, or administrative staff.",
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Active",
        help_text="Designates whether this user account is active.",
    )
    is_staff = models.BooleanField(
        default=False,
        verbose_name="Staff Status",
        help_text="Designates whether the user can log into the Django admin site.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Updated At",
    )

    objects = UserManager()

    USERNAME_FIELD = "login_id"
    REQUIRED_FIELDS = []

    class Meta:
        db_table = "accounts_users"
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        full_name = self.get_full_name()
        if full_name:
            return f"{self.login_id} ({full_name})"
        return self.login_id

    def get_full_name(self) -> str:
        """Return the first_name plus the last_name, with a space in between."""
        return f"{self.first_name} {self.last_name}".strip()

    def get_short_name(self) -> str:
        """Return the short name for the user."""
        return self.first_name or self.login_id

    @property
    def is_student(self) -> bool:
        return self.user_type == self.UserType.STUDENT

    @property
    def is_teacher(self) -> bool:
        return self.user_type == self.UserType.TEACHER

    @property
    def is_admin_staff(self) -> bool:
        return self.user_type == self.UserType.STAFF


class ActivationCode(models.Model):
    """
    Single-use, time-limited, hashed activation code for student account onboarding.

    Security characteristics:
    - Activation code is hashed using Django's password hasher (`make_password`),
      never stored in plaintext.
    - Enforces an expiration timestamp (`expires_at`).
    - Tracks failed verification attempts (`failed_attempts` / `max_attempts`) to
      prevent brute-force guessing.
    - Permanently invalidated upon successful activation
      (`is_used=True`, `is_invalidated=True`) or lockout.
    """

    DEFAULT_MAX_ATTEMPTS = 5
    DEFAULT_EXPIRY_HOURS = 72

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="activation_codes",
        verbose_name="Student User",
    )
    code_hash = models.CharField(
        max_length=255,
        verbose_name="Activation Code Hash",
        help_text="Hashed representation of the activation code (never plaintext).",
    )
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="issued_activation_codes",
        verbose_name="Issued By",
    )
    expires_at = models.DateTimeField(
        verbose_name="Expires At",
        db_index=True,
    )
    failed_attempts = models.PositiveSmallIntegerField(
        default=0,
        verbose_name="Failed Attempts",
    )
    max_attempts = models.PositiveSmallIntegerField(
        default=DEFAULT_MAX_ATTEMPTS,
        verbose_name="Maximum Allowed Attempts",
    )
    is_used = models.BooleanField(
        default=False,
        db_index=True,
        verbose_name="Is Used",
    )
    used_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Used At",
    )
    is_invalidated = models.BooleanField(
        default=False,
        db_index=True,
        verbose_name="Is Invalidated",
        help_text="True if the code was superseded, locked due to failed attempts, or consumed.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )

    class Meta:
        db_table = "accounts_activation_codes"
        verbose_name = "Activation Code"
        verbose_name_plural = "Activation Codes"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        status_label = (
            "used" if self.is_used else ("invalidated" if self.is_invalidated else "active")
        )
        return f"ActivationCode({self.user.login_id}, {status_label})"

    def set_code(self, raw_code: str) -> None:
        """Hash and store the raw activation code."""
        self.code_hash = make_password(raw_code)

    def verify_code(self, raw_code: str) -> bool:
        """Verify a raw activation code against the stored hash."""
        if not raw_code or not self.code_hash:
            return False
        return check_password(raw_code, self.code_hash)

    @property
    def is_expired(self) -> bool:
        """Return True if the current time has passed expires_at."""
        return timezone.now() >= self.expires_at

    @property
    def is_locked(self) -> bool:
        """Return True if failed attempts have reached or exceeded max_attempts."""
        return self.failed_attempts >= self.max_attempts

    @property
    def is_usable(self) -> bool:
        """Return True if the code is neither used, invalidated, expired, nor locked."""
        return (
            not self.is_used
            and not self.is_invalidated
            and not self.is_expired
            and not self.is_locked
        )
