from django.contrib.auth import get_user_model
from rest_framework import serializers
from apps.access_control.models import Permission, Role, RoleAssignment
from apps.organization.models import Department

User = get_user_model()


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ("id", "code", "name", "description", "is_active")
        read_only_fields = fields


class RoleSerializer(serializers.ModelSerializer):
    permission_codes = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = (
            "id",
            "code",
            "name",
            "description",
            "scope",
            "is_active",
            "permission_codes",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def get_permission_codes(self, obj) -> list[str]:
        return list(
            obj.role_permissions.filter(permission__is_active=True)
            .values_list("permission__code", flat=True)
            .order_by("permission__code")
        )


class RoleCreateUpdateSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=64, required=False)
    name = serializers.CharField(max_length=150, required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    scope = serializers.ChoiceField(choices=Role.Scope.choices, required=False)
    is_active = serializers.BooleanField(required=False)
    permission_codes = serializers.ListField(
        child=serializers.CharField(max_length=100),
        required=False,
    )

    def validate_code(self, value: str) -> str:
        cleaned = value.strip().upper()
        if not cleaned:
            raise serializers.ValidationError("Role code cannot be blank.")
        return cleaned

    def validate_permission_codes(self, value: list[str]) -> list[Permission]:
        cleaned_codes = [c.strip().lower() for c in value if c.strip()]
        unique_codes = list(dict.fromkeys(cleaned_codes))
        perms = list(Permission.objects.filter(code__in=unique_codes, is_active=True))
        if len(perms) != len(unique_codes):
            raise serializers.ValidationError(
                "One or more permission codes do not exist or are inactive."
            )
        return perms


class RoleAssignmentSerializer(serializers.ModelSerializer):
    user_login_id = serializers.CharField(source="user.login_id", read_only=True)
    role_code = serializers.CharField(source="role.code", read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True)
    department_code = serializers.CharField(
        source="department.code", read_only=True, allow_null=True
    )

    class Meta:
        model = RoleAssignment
        fields = (
            "id",
            "user",
            "user_login_id",
            "role",
            "role_code",
            "role_name",
            "department",
            "department_code",
            "assigned_by",
            "is_active",
            "revoked_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class RoleAssignmentCreateSerializer(serializers.Serializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(is_active=True))
    role = serializers.PrimaryKeyRelatedField(queryset=Role.objects.filter(is_active=True))
    department = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.filter(is_active=True),
        required=False,
        allow_null=True,
    )

    def validate_user(self, value):
        if value.user_type == User.UserType.STUDENT:
            raise serializers.ValidationError(
                "Administrative RBAC roles cannot be assigned to student accounts."
            )
        return value
