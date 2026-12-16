from django.contrib.auth import get_user_model
from rest_framework import serializers
from apps.academics.models import (
    AcademicGroup,
    AcademicTerm,
    CourseOffering,
    Subject,
    TeachingAssignment,
)

User = get_user_model()


class AcademicTermSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicTerm
        fields = ("id", "name", "start_date", "end_date", "is_active", "created_at")
        read_only_fields = ("id", "created_at")

    def validate(self, attrs):
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start and end and end < start:
            raise serializers.ValidationError(
                {"end_date": "end_date cannot be earlier than start_date."}
            )
        return attrs


class AcademicGroupSerializer(serializers.ModelSerializer):
    academic_term_name = serializers.CharField(
        source="academic_term.name", read_only=True
    )

    class Meta:
        model = AcademicGroup
        fields = (
            "id",
            "code",
            "name",
            "academic_term",
            "academic_term_name",
            "is_active",
            "created_at",
        )
        read_only_fields = ("id", "created_at")


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ("id", "code", "name", "credits", "is_active", "created_at")
        read_only_fields = ("id", "created_at")


class CourseOfferingSerializer(serializers.ModelSerializer):
    subject_code = serializers.CharField(source="subject.code", read_only=True)
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    academic_term_name = serializers.CharField(
        source="academic_term.name", read_only=True
    )
    academic_groups = serializers.SerializerMethodField()
    academic_group_ids = serializers.ListField(
        child=serializers.UUIDField(),
        write_only=True,
        required=False,
    )

    class Meta:
        model = CourseOffering
        fields = (
            "id",
            "code",
            "subject",
            "subject_code",
            "subject_name",
            "academic_term",
            "academic_term_name",
            "academic_groups",
            "academic_group_ids",
            "is_active",
            "created_at",
        )
        read_only_fields = ("id", "created_at")

    def get_academic_groups(self, obj) -> list[dict]:
        return [
            {
                "id": str(link.academic_group_id),
                "code": link.academic_group.code,
                "name": link.academic_group.name,
            }
            for link in obj.offering_groups.select_related("academic_group").all()
        ]


class TeachingAssignmentSerializer(serializers.ModelSerializer):
    teacher_login_id = serializers.CharField(source="teacher.login_id", read_only=True)
    teacher_name = serializers.SerializerMethodField()
    course_offering_code = serializers.CharField(
        source="course_offering.code", read_only=True
    )

    class Meta:
        model = TeachingAssignment
        fields = (
            "id",
            "course_offering",
            "course_offering_code",
            "teacher",
            "teacher_login_id",
            "teacher_name",
            "is_active",
            "created_at",
        )
        read_only_fields = ("id", "created_at")

    def get_teacher_name(self, obj) -> str:
        full = f"{obj.teacher.first_name} {obj.teacher.last_name}".strip()
        return full or obj.teacher.login_id

    def validate_teacher(self, value):
        if value.user_type != User.UserType.TEACHER:
            raise serializers.ValidationError(
                "Assigned user must have user_type='teacher'."
            )
        if not value.is_active:
            raise serializers.ValidationError("Assigned teacher must be active.")
        return value
