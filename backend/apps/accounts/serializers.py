from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class AuthenticatedUserSerializer(serializers.ModelSerializer):
    """
    Read-only serializer representing the authenticated user's profile
    returned by `GET /api/v1/auth/me/` and the login endpoint.
    """

    class Meta:
        model = User
        fields = (
            "id",
            "login_id",
            "email",
            "first_name",
            "last_name",
            "user_type",
            "is_active",
            "is_staff",
            "last_login",
            "created_at",
        )
        read_only_fields = fields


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
