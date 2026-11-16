from django.contrib.auth import get_user_model
from rest_framework import serializers
from apps.attendance.models import AttendanceRecord, AttendanceSession
from apps.attendance.services import (
    get_status_short_code,
    normalize_attendance_status,
)
from apps.timetable.models import WeeklyLessonRule

User = get_user_model()


class OpenAttendanceSessionSerializer(serializers.Serializer):
    """
    Validates input for `POST /api/v1/attendance/sessions/`.
    Supports `lesson_rule` (or `lesson_rule_id`) and `lesson_date` (`YYYY-MM-DD`).
    """

    lesson_rule = serializers.PrimaryKeyRelatedField(
        queryset=WeeklyLessonRule.objects.select_related(
            "course_offering",
            "course_offering__academic_term",
            "course_offering__subject",
            "room",
            "period",
        ).all(),
        required=True,
    )
    lesson_date = serializers.DateField(
        required=True,
        input_formats=["%Y-%m-%d"],
    )

    def to_internal_value(self, data):
        if isinstance(data, dict):
            mutable = dict(data)
            if "lesson_rule" not in mutable and "lesson_rule_id" in mutable:
                mutable["lesson_rule"] = mutable.pop("lesson_rule_id")
            data = mutable
        return super().to_internal_value(data)


class AttendanceSessionResponseSerializer(serializers.ModelSerializer):
    course_offering_code = serializers.CharField(
        source="lesson_rule.course_offering.code",
        read_only=True,
    )
    subject_code = serializers.CharField(
        source="lesson_rule.course_offering.subject.code",
        read_only=True,
    )
    subject_name = serializers.CharField(
        source="lesson_rule.course_offering.subject.name",
        read_only=True,
    )
    weekday = serializers.IntegerField(
        source="lesson_rule.weekday",
        read_only=True,
    )
    period_number = serializers.IntegerField(
        source="lesson_rule.period.period_number",
        read_only=True,
    )
    room_code = serializers.CharField(
        source="lesson_rule.room.code",
        read_only=True,
    )

    class Meta:
        model = AttendanceSession
        fields = (
            "id",
            "lesson_rule",
            "course_offering_code",
            "subject_code",
            "subject_name",
            "lesson_date",
            "weekday",
            "period_number",
            "room_code",
            "status",
            "opened_by",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class BatchAttendanceItemSerializer(serializers.Serializer):
    """
    Validates a single student attendance item in `PUT /api/v1/attendance/sessions/{id}/records/`.
    Accepts `P` (present), `A` (absent), `E` (excused), `L` (late) or full status names.
    """

    student = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=True,
    )
    status = serializers.CharField(required=True, max_length=20)
    note = serializers.CharField(
        required=False,
        allow_blank=True,
        default="",
    )

    def to_internal_value(self, data):
        if isinstance(data, dict):
            mutable = dict(data)
            if "student" not in mutable and "student_id" in mutable:
                mutable["student"] = mutable.pop("student_id")
            data = mutable
        return super().to_internal_value(data)

    def validate_status(self, value: str) -> str:
        try:
            return normalize_attendance_status(value)
        except Exception as exc:
            if hasattr(exc, "message_dict"):
                raise serializers.ValidationError(exc.message_dict.get("status", str(exc)))
            raise serializers.ValidationError(str(exc))


class BatchAttendanceRecordSerializer(serializers.Serializer):
    """
    Validates batch attendance records payload for `PUT /api/v1/attendance/sessions/{id}/records/`.
    """

    records = BatchAttendanceItemSerializer(many=True, allow_empty=False)


class AttendanceRecordResponseSerializer(serializers.ModelSerializer):
    login_id = serializers.CharField(source="student.login_id", read_only=True)
    full_name = serializers.SerializerMethodField()
    status_code = serializers.SerializerMethodField()

    class Meta:
        model = AttendanceRecord
        fields = (
            "id",
            "session",
            "student",
            "login_id",
            "full_name",
            "status",
            "status_code",
            "note",
            "marked_by",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    def get_full_name(self, obj: AttendanceRecord) -> str:
        full_name = f"{obj.student.first_name} {obj.student.last_name}".strip()
        return full_name if full_name else obj.student.login_id

    def get_status_code(self, obj: AttendanceRecord) -> str | None:
        return get_status_short_code(obj.status)


class StudentAttendanceDateFilterSerializer(serializers.Serializer):
    """
    Validates optional date filtering query parameters for `GET /api/v1/me/attendance/`:
    - `date`: exact date (`YYYY-MM-DD`)
    - `date_from` or `start_date`: lower bound (`YYYY-MM-DD`)
    - `date_to` or `end_date`: upper bound (`YYYY-MM-DD`)
    """

    date = serializers.DateField(required=False, input_formats=["%Y-%m-%d"])
    date_from = serializers.DateField(required=False, input_formats=["%Y-%m-%d"])
    date_to = serializers.DateField(required=False, input_formats=["%Y-%m-%d"])
    start_date = serializers.DateField(required=False, input_formats=["%Y-%m-%d"])
    end_date = serializers.DateField(required=False, input_formats=["%Y-%m-%d"])

    def validate(self, attrs):
        lower = attrs.get("date_from") or attrs.get("start_date")
        upper = attrs.get("date_to") or attrs.get("end_date")
        if lower and upper and upper < lower:
            raise serializers.ValidationError(
                {"date_to": "End date cannot be earlier than start date."}
            )
        attrs["resolved_from"] = lower
        attrs["resolved_to"] = upper
        return attrs


class StudentOwnAttendanceHistorySerializer(serializers.ModelSerializer):
    """
    Read-only serializer for a student's own attendance history (`GET /api/v1/me/attendance/`).
    """

    session_id = serializers.UUIDField(source="session.id", read_only=True)
    lesson_date = serializers.DateField(source="session.lesson_date", read_only=True)
    weekday = serializers.IntegerField(
        source="session.lesson_rule.weekday",
        read_only=True,
    )
    weekday_name = serializers.CharField(
        source="session.lesson_rule.get_weekday_display",
        read_only=True,
    )
    period_number = serializers.IntegerField(
        source="session.lesson_rule.period.period_number",
        read_only=True,
    )
    start_time = serializers.TimeField(
        source="session.lesson_rule.start_time",
        read_only=True,
    )
    end_time = serializers.TimeField(
        source="session.lesson_rule.end_time",
        read_only=True,
    )
    subject_code = serializers.CharField(
        source="session.lesson_rule.course_offering.subject.code",
        read_only=True,
    )
    subject_name = serializers.CharField(
        source="session.lesson_rule.course_offering.subject.name",
        read_only=True,
    )
    course_offering_code = serializers.CharField(
        source="session.lesson_rule.course_offering.code",
        read_only=True,
    )
    room_code = serializers.CharField(
        source="session.lesson_rule.room.code",
        read_only=True,
    )
    status_code = serializers.SerializerMethodField()

    class Meta:
        model = AttendanceRecord
        fields = (
            "id",
            "session_id",
            "lesson_date",
            "weekday",
            "weekday_name",
            "period_number",
            "start_time",
            "end_time",
            "subject_code",
            "subject_name",
            "course_offering_code",
            "room_code",
            "status",
            "status_code",
            "note",
            "updated_at",
        )
        read_only_fields = fields

    def get_status_code(self, obj: AttendanceRecord) -> str | None:
        return get_status_short_code(obj.status)
