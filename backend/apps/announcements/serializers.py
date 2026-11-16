from django.contrib.auth import get_user_model
from rest_framework import serializers
from apps.academics.models import AcademicGroup
from apps.announcements.models import Announcement
from apps.organization.models import Department

User = get_user_model()


class CreateAnnouncementSerializer(serializers.Serializer):
    """
    Validates input for `POST /api/v1/announcements/`.
    Author is NEVER accepted from the client; it is always derived from `request.user`.
    """

    department = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all(),
        required=True,
    )
    title = serializers.CharField(max_length=200, required=True)
    content = serializers.CharField(required=True)
    target_all_students = serializers.BooleanField(required=False, default=False)
    academic_groups = serializers.PrimaryKeyRelatedField(
        queryset=AcademicGroup.objects.all(),
        many=True,
        required=False,
        default=list,
    )
    students = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        many=True,
        required=False,
        default=list,
    )

    def to_internal_value(self, data):
        if isinstance(data, dict):
            mutable = dict(data)
            if "department" not in mutable and "department_id" in mutable:
                mutable["department"] = mutable.pop("department_id")
            if "academic_groups" not in mutable and "academic_group_ids" in mutable:
                mutable["academic_groups"] = mutable.pop("academic_group_ids")
            if "students" not in mutable and "student_ids" in mutable:
                mutable["students"] = mutable.pop("student_ids")
            data = mutable
        return super().to_internal_value(data)

    def validate_academic_groups(self, groups):
        deduped = []
        seen_ids = set()
        for group in groups:
            if not group.is_active:
                raise serializers.ValidationError(
                    f"Academic group '{group.code}' is inactive and cannot be targeted."
                )
            if group.id not in seen_ids:
                seen_ids.add(group.id)
                deduped.append(group)
        return deduped

    def validate_students(self, users):
        deduped = []
        seen_ids = set()
        for user in users:
            if not user.is_student:
                raise serializers.ValidationError(
                    f"User '{user.login_id}' is not a student account."
                )
            if not user.is_active:
                raise serializers.ValidationError(
                    f"Student '{user.login_id}' is inactive and cannot be targeted."
                )
            if user.id not in seen_ids:
                seen_ids.add(user.id)
                deduped.append(user)
        return deduped


class AnnouncementManagementResponseSerializer(serializers.ModelSerializer):
    department_code = serializers.CharField(source="department.code", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)
    author_name = serializers.SerializerMethodField()
    academic_groups = serializers.SerializerMethodField()
    students = serializers.SerializerMethodField()

    class Meta:
        model = Announcement
        fields = (
            "id",
            "department",
            "department_code",
            "department_name",
            "author",
            "author_name",
            "title",
            "content",
            "status",
            "target_all_students",
            "academic_groups",
            "students",
            "published_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    def get_author_name(self, obj: Announcement) -> str:
        full_name = f"{obj.author.first_name} {obj.author.last_name}".strip()
        return full_name if full_name else obj.author.login_id

    def get_academic_groups(self, obj: Announcement) -> list[dict]:
        return [
            {
                "id": str(target.academic_group.id),
                "code": target.academic_group.code,
                "name": target.academic_group.name,
            }
            for target in obj.group_targets.all()
        ]

    def get_students(self, obj: Announcement) -> list[dict]:
        items = []
        for target in obj.student_targets.all():
            student = target.student
            full_name = f"{student.first_name} {student.last_name}".strip()
            items.append(
                {
                    "id": str(student.id),
                    "login_id": student.login_id,
                    "full_name": full_name if full_name else student.login_id,
                }
            )
        return items


class StudentAnnouncementFeedSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for a student's unified announcement feed (`GET /api/v1/me/announcements/`
    and `GET /api/v1/me/announcements/{id}/`). Uses `select_related("department", "author")`
    and does not expose other recipients' private details.
    """

    department_code = serializers.CharField(source="department.code", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)
    author_name = serializers.SerializerMethodField()

    class Meta:
        model = Announcement
        fields = (
            "id",
            "department_code",
            "department_name",
            "author_name",
            "title",
            "content",
            "target_all_students",
            "published_at",
            "created_at",
        )
        read_only_fields = fields

    def get_author_name(self, obj: Announcement) -> str:
        full_name = f"{obj.author.first_name} {obj.author.last_name}".strip()
        return full_name if full_name else obj.author.login_id
