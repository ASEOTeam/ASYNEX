from django.contrib.auth.base_user import BaseUserManager


class UserManager(BaseUserManager):
    """
    Custom user manager for ASYNEX where institutional `login_id`
    is the unique identifier for authentication instead of username/email.
    """

    def create_user(self, login_id, password=None, **extra_fields):
        """
        Create and save a User with the given institutional login_id and password.
        """
        if not login_id or not str(login_id).strip():
            raise ValueError("The login_id field must be set.")

        login_id = str(login_id).strip()

        email = extra_fields.get("email")
        if email:
            extra_fields["email"] = self.normalize_email(email)
        else:
            extra_fields["email"] = None

        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)

        user = self.model(login_id=login_id, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, login_id, password=None, **extra_fields):
        """
        Create and save a SuperUser with the given institutional login_id and password.
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("user_type", self.model.UserType.STAFF)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        if not password:
            raise ValueError("Superuser must have a password.")

        return self.create_user(login_id=login_id, password=password, **extra_fields)
