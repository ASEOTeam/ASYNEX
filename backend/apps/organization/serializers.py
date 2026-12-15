from django.contrib.auth import get_user_model
from rest_framework import serializers
from apps.organization.models import Department, DepartmentMembership

User = get_user_model()


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ("id", "code", "name", "is_active", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_code(self, value: str) -> str:
        cleaned = value.strip().upper()
        if not cleaned:
            raise serializers.ValidationError("Department code cannot be blank.")
        qs = Department.objects.filter(code=cleaned)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "A department with this code already exists."
            )
        return cleaned

    def validate_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Department name cannot be blank.")
        return cleaned


class DepartmentMembershipSerializer(serializers.ModelSerializer):
    user_login_id = serializers.CharField(source="user.login_id", read_only=True)
    user_type = serializers.CharField(source="user.user_type", read_only=True)
    department_code = serializers.CharField(source="department.code", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = DepartmentMembership
        fields = (
            "id",
            "user",
            "user_login_id",
            "user_type",
            "department",
            "department_code",
            "department_name",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class DepartmentMembershipCreateSerializer(serializers.Serializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    department = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.filter(is_active=True)
    )

    def validate(self, attrs):
        user = attrs["user"]
        department = attrs["department"]
        if user.user_type == User.UserType.STUDENT:
            raise serializers.ValidationError(
                {"user": "Students cannot hold staff department memberships."}
            )
        if DepartmentMembership.objects.filter(
            user=user, department=department, is_active=True
        ).exists():
            raise serializers.ValidationError(
                "An active membership for this user in this department already exists."
            )
        return attrs


class DepartmentMembershipUpdateSerializer(serializers.Serializer):
    is_active = serializers.BooleanField(required=True)
