from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from apps.organization.models import Department, DepartmentMembership

User = get_user_model()


class AuthenticatedUserSerializer(serializers.ModelSerializer):
    """
    Read-only serializer representing the authenticated user's profile
    returned by `GET /api/v1/auth/me/` and the login endpoint.
    Includes `web_role` (`admin`, `staff`, `teacher`, or `None`) and active
    `memberships` for frontend UI navigation.
    """

    web_role = serializers.SerializerMethodField()
    memberships = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "login_id",
            "email",
            "first_name",
            "last_name",
            "user_type",
            "web_role",
            "memberships",
            "is_active",
            "is_staff",
            "last_login",
            "created_at",
        )
        read_only_fields = fields

    def _get_active_memberships(self, obj) -> list[DepartmentMembership]:
        cache_attr = "_cached_active_memberships"
        cached = getattr(obj, cache_attr, None)
        if cached is None:
            cached = list(
                DepartmentMembership.objects.filter(
                    user=obj,
                    is_active=True,
                    department__is_active=True,
                )
                .select_related("department")
                .order_by("department__code")
            )
            setattr(obj, cache_attr, cached)
        return cached

    def get_web_role(self, obj) -> str | None:
        if obj.user_type == User.UserType.STUDENT:
            return None

        admin_codes = {
            str(code).strip().upper()
            for code in getattr(settings, "ADMIN_DEPARTMENT_CODES", ["ADMIN"])
            if str(code).strip()
        }
        memberships = self._get_active_memberships(obj)
        if any(m.department.code.upper() in admin_codes for m in memberships):
            return "admin"
        if obj.user_type == User.UserType.STAFF:
            return "staff"
        if obj.user_type == User.UserType.TEACHER:
            return "teacher"
        return None

    def get_memberships(self, obj) -> list[dict]:
        return [
            {
                "department_id": str(m.department_id),
                "department_code": m.department.code,
                "department_name": m.department.name,
            }
            for m in self._get_active_memberships(obj)
        ]


class LoginSerializer(TokenObtainPairSerializer):
    """
    Custom JWT login serializer authenticating via institutional `login_id`
    and `password`.

    Rejects inactive users and invalid credentials with HTTP 401 Unauthorized.
    """

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Identity metadata only (authentication is kept separate from RBAC permissions)
        token["login_id"] = user.login_id
        token["user_type"] = user.user_type
        return token

    def validate(self, attrs):
        login_id = str(attrs.get(self.username_field, "")).strip()
        password = attrs.get("password", "")
        attrs[self.username_field] = login_id

        # Explicitly check if account exists and is inactive before delegating to parent
        candidate = User.objects.filter(login_id=login_id).first()
        if candidate and not candidate.is_active and candidate.check_password(password):
            raise AuthenticationFailed(
                "User account is inactive or not yet activated.",
                code="inactive_account",
            )

        data = super().validate(attrs)
        data["user"] = AuthenticatedUserSerializer(self.user).data
        return data


class LogoutSerializer(serializers.Serializer):
    """
    Serializer for logging out by blacklisting the user's refresh token.
    """

    refresh = serializers.CharField(
        required=True,
        write_only=True,
        help_text="The refresh token to permanently blacklist.",
    )

    def save(self, **kwargs):
        refresh_token = self.validated_data["refresh"]
        request = self.context.get("request")
        try:
            token = RefreshToken(refresh_token)
            if (
                request
                and request.user
                and request.user.is_authenticated
                and str(token.get("user_id")) != str(request.user.id)
            ):
                raise serializers.ValidationError(
                    {"refresh": ["Refresh token does not belong to the authenticated user."]}
                )
            token.blacklist()
        except TokenError:
            raise serializers.ValidationError(
                {"refresh": ["Token is invalid or already blacklisted."]}
            )


class StudentProvisionSerializer(serializers.Serializer):
    """
    Serializer for IT staff to provision a new inactive student account
    and generate a single-use activation code.
    """

    login_id = serializers.CharField(
        max_length=50,
        required=True,
        help_text="Unique institutional student login ID.",
    )
    first_name = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True,
        default="",
    )
    last_name = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True,
        default="",
    )
    email = serializers.EmailField(
        max_length=255,
        required=False,
        allow_null=True,
        allow_blank=True,
        default=None,
    )

    def validate_login_id(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("login_id cannot be blank.")
        return cleaned


class StudentActivationSerializer(serializers.Serializer):
    """
    Serializer for a student to activate their account using their
    institutional login_id, single-use activation_code, and new_password.
    """

    login_id = serializers.CharField(
        max_length=50,
        required=True,
        help_text="Unique institutional student login ID.",
    )
    activation_code = serializers.CharField(
        max_length=64,
        required=True,
        write_only=True,
        help_text="Single-use activation code provided by IT staff.",
    )
    new_password = serializers.CharField(
        max_length=128,
        required=True,
        write_only=True,
        trim_whitespace=False,
        help_text="New password that satisfies Django password validators.",
    )


class StudentReissueActivationSerializer(serializers.Serializer):
    """
    Serializer for IT staff to reissue a fresh single-use activation code
    for an existing inactive student account.
    """

    login_id = serializers.CharField(
        max_length=50,
        required=True,
        help_text="Unique institutional student login ID.",
    )

    def validate_login_id(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("login_id cannot be blank.")
        return cleaned


class AdminUserCreateSerializer(serializers.Serializer):
    """Serializer for administrators to create staff or teacher accounts."""

    login_id = serializers.CharField(max_length=50, required=True)
    password = serializers.CharField(
        max_length=128,
        required=True,
        write_only=True,
        trim_whitespace=False,
    )
    user_type = serializers.ChoiceField(
        choices=[User.UserType.STAFF, User.UserType.TEACHER],
        required=True,
    )
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    email = serializers.EmailField(
        max_length=255,
        required=False,
        allow_null=True,
        allow_blank=True,
    )
    is_active = serializers.BooleanField(required=False, default=True)
    department_ids = serializers.ListField(
        child=serializers.UUIDField(),
        required=False,
        default=list,
    )

    def validate_login_id(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("login_id cannot be blank.")
        if User.objects.filter(login_id=cleaned).exists():
            raise serializers.ValidationError(
                "A user with this institutional login_id already exists."
            )
        return cleaned

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def validate_department_ids(self, value: list) -> list[Department]:
        if not value:
            return []
        unique_ids = list(dict.fromkeys(value))
        departments = list(Department.objects.filter(id__in=unique_ids, is_active=True))
        if len(departments) != len(unique_ids):
            raise serializers.ValidationError(
                "One or more departments were not found or are inactive."
            )
        return departments


class AdminUserUpdateSerializer(serializers.Serializer):
    """Serializer for administrators to update user profiles and status."""

    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    email = serializers.EmailField(
        max_length=255,
        required=False,
        allow_null=True,
        allow_blank=True,
    )
    user_type = serializers.ChoiceField(
        choices=[User.UserType.STAFF, User.UserType.TEACHER],
        required=False,
    )
    is_active = serializers.BooleanField(required=False)
