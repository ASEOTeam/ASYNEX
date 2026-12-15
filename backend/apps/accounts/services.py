import secrets
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.utils import timezone
from apps.accounts.models import ActivationCode

User = get_user_model()

# Unambiguous uppercase alphanumeric alphabet (excludes 0, O, 1, I)
ACTIVATION_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
ACTIVATION_CODE_LENGTH = 10


class ActivationError(Exception):
    """Domain exception raised when account provisioning or activation fails."""

    def __init__(self, detail, status_code: int = 400):
        self.detail = detail
        self.status_code = status_code
        super().__init__(str(detail))


def generate_raw_activation_code(length: int = ACTIVATION_CODE_LENGTH) -> str:
    """
    Generate a cryptographically secure random activation code.
    Uses Python's `secrets` module for CSPRNG security.
    """
    return "".join(secrets.choice(ACTIVATION_CODE_ALPHABET) for _ in range(length))


def provision_student_account(
    *,
    issued_by,
    login_id: str,
    first_name: str = "",
    last_name: str = "",
    email: str | None = None,
    expiry_hours: int = ActivationCode.DEFAULT_EXPIRY_HOURS,
    max_attempts: int = ActivationCode.DEFAULT_MAX_ATTEMPTS,
):
    """
    Create an inactive student account with an unusable password and generate
    a single-use hashed activation code.

    Returns a tuple of `(user, activation_code_instance, raw_code)`.
    """
    clean_login_id = str(login_id).strip()
    if not clean_login_id:
        raise ActivationError({"login_id": ["The login_id field must be set."]})

    with transaction.atomic():
        if User.objects.filter(login_id=clean_login_id).exists():
            raise ActivationError(
                {"login_id": ["A user with this institutional login_id already exists."]}
            )

        user = User.objects.create_user(
            login_id=clean_login_id,
            password=None,
            first_name=first_name.strip() if first_name else "",
            last_name=last_name.strip() if last_name else "",
            email=email.strip() if email else None,
            user_type=User.UserType.STUDENT,
            is_active=False,
            is_staff=False,
            is_superuser=False,
        )

        # Invalidate any pre-existing unused codes for safety
        ActivationCode.objects.filter(user=user, is_invalidated=False).update(
            is_invalidated=True
        )

        raw_code = generate_raw_activation_code()
        expires_at = timezone.now() + timedelta(hours=expiry_hours)

        activation_code = ActivationCode(
            user=user,
            issued_by=issued_by,
            expires_at=expires_at,
            max_attempts=max_attempts,
        )
        activation_code.set_code(raw_code)
        activation_code.save()

    return user, activation_code, raw_code


def activate_student_account(*, login_id: str, raw_code: str, new_password: str):
    """
    Validate a student's activation code and new password, activate the student
    account, and permanently invalidate the activation code.

    Uses `select_for_update()` inside `transaction.atomic()` to prevent
    concurrent double activation and race conditions on `failed_attempts`.
    """
    clean_login_id = str(login_id).strip()
    clean_code = str(raw_code).strip()

    error_detail = None

    with transaction.atomic():
        user = (
            User.objects.select_for_update()
            .filter(login_id=clean_login_id, user_type=User.UserType.STUDENT)
            .first()
        )

        if not user:
            error_detail = {"detail": "Invalid login ID or activation code."}
        elif user.is_active and user.has_usable_password():
            error_detail = {"detail": "This student account is already activated."}
        else:
            code_obj = (
                ActivationCode.objects.select_for_update()
                .filter(user=user)
                .order_by("-created_at")
                .first()
            )

            if not code_obj:
                error_detail = {"detail": "No activation code found for this account."}
            elif code_obj.is_used:
                error_detail = {"detail": "This activation code has already been used."}
            elif code_obj.is_locked:
                error_detail = {
                    "detail": "Activation code is locked due to too many failed attempts."
                }
            elif code_obj.is_invalidated:
                error_detail = {"detail": "This activation code is no longer valid."}
            elif code_obj.is_expired:
                code_obj.is_invalidated = True
                code_obj.save(update_fields=["is_invalidated"])
                error_detail = {"detail": "This activation code has expired."}
            elif not code_obj.verify_code(clean_code):
                code_obj.failed_attempts += 1
                if code_obj.failed_attempts >= code_obj.max_attempts:
                    code_obj.is_invalidated = True
                code_obj.save(update_fields=["failed_attempts", "is_invalidated"])

                if code_obj.is_locked:
                    error_detail = {
                        "detail": "Activation code is locked due to too many failed attempts."
                    }
                else:
                    error_detail = {"detail": "Invalid login ID or activation code."}
            else:
                try:
                    validate_password(new_password, user=user)
                except DjangoValidationError as exc:
                    error_detail = {"new_password": list(exc.messages)}
                else:
                    now = timezone.now()
                    code_obj.is_used = True
                    code_obj.is_invalidated = True
                    code_obj.used_at = now
                    code_obj.save(update_fields=["is_used", "is_invalidated", "used_at"])

                    ActivationCode.objects.filter(
                        user=user, is_invalidated=False
                    ).exclude(pk=code_obj.pk).update(is_invalidated=True)

                    user.set_password(new_password)
                    user.is_active = True
                    user.save(update_fields=["password", "is_active", "updated_at"])

    if error_detail is not None:
        raise ActivationError(error_detail)

    return user


def reissue_student_activation_code(
    *,
    issued_by,
    login_id: str,
    expiry_hours: int = ActivationCode.DEFAULT_EXPIRY_HOURS,
    max_attempts: int = ActivationCode.DEFAULT_MAX_ATTEMPTS,
):
    """
    Reissue a fresh single-use activation code for an existing inactive student
    account inside an atomic transaction.

    - Locks the student row (`select_for_update()`) to serialize concurrent requests.
    - Rejects nonexistent students (404) and already-activated students (400).
    - Invalidates all previous non-invalidated codes for the student.
    - Generates and hashes a new CSPRNG activation code with 72h expiry.

    Returns `(user, activation_code_instance, raw_code)`.
    """
    clean_login_id = str(login_id).strip()
    if not clean_login_id:
        raise ActivationError(
            {"login_id": ["login_id cannot be blank."]},
            status_code=400,
        )

    with transaction.atomic():
        user = (
            User.objects.select_for_update()
            .filter(login_id=clean_login_id, user_type=User.UserType.STUDENT)
            .first()
        )
        if not user:
            raise ActivationError(
                {"detail": "Student account not found."},
                status_code=404,
            )

        if user.is_active:
            raise ActivationError(
                {"detail": "This student account is already activated."},
                status_code=400,
            )

        ActivationCode.objects.select_for_update().filter(
            user=user,
            is_invalidated=False,
        ).update(is_invalidated=True)

        raw_code = generate_raw_activation_code()
        expires_at = timezone.now() + timedelta(hours=expiry_hours)

        activation_code = ActivationCode(
            user=user,
            issued_by=issued_by,
            expires_at=expires_at,
            max_attempts=max_attempts,
        )
        activation_code.set_code(raw_code)
        activation_code.save()

    return user, activation_code, raw_code
