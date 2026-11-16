from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from apps.accounts.models import ActivationCode, User


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("login_id", "email", "first_name", "last_name", "user_type")


class CustomUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = (
            "login_id",
            "email",
            "first_name",
            "last_name",
            "user_type",
            "is_active",
            "is_staff",
            "is_superuser",
            "groups",
            "user_permissions",
        )


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Django Admin configuration for the custom ASYNEX User model.
    """

    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = User

    list_display = (
        "login_id",
        "email",
        "first_name",
        "last_name",
        "user_type",
        "is_active",
        "is_staff",
        "created_at",
    )
    list_filter = ("user_type", "is_active", "is_staff", "is_superuser")
    search_fields = ("login_id", "email", "first_name", "last_name")
    ordering = ("-created_at",)
    readonly_fields = ("id", "created_at", "updated_at", "last_login")

    fieldsets = (
        ("Identity & Credentials", {"fields": ("id", "login_id", "password")}),
        (
            "Personal Information",
            {"fields": ("first_name", "last_name", "email", "user_type")},
        ),
        (
            "Permissions & Access",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (
            "Important Dates",
            {"fields": ("last_login", "created_at", "updated_at")},
        ),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "login_id",
                    "email",
                    "first_name",
                    "last_name",
                    "user_type",
                    "password1",
                    "password2",
                    "is_active",
                    "is_staff",
                ),
            },
        ),
    )


@admin.register(ActivationCode)
class ActivationCodeAdmin(admin.ModelAdmin):
    """
    Read-oriented Django Admin configuration for ActivationCode audit and inspection.
    """

    list_display = (
        "user",
        "issued_by",
        "is_used",
        "is_invalidated",
        "failed_attempts",
        "max_attempts",
        "expires_at",
        "used_at",
        "created_at",
    )
    list_filter = ("is_used", "is_invalidated", "created_at", "expires_at")
    search_fields = ("user__login_id", "issued_by__login_id")
    ordering = ("-created_at",)
    readonly_fields = (
        "id",
        "user",
        "code_hash",
        "issued_by",
        "expires_at",
        "failed_attempts",
        "max_attempts",
        "is_used",
        "used_at",
        "is_invalidated",
        "created_at",
    )
