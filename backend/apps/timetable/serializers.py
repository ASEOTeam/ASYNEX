from rest_framework import serializers
from apps.academics.models import Subject
from apps.timetable.models import Room, WeeklyLessonRule


class TimetableDateQuerySerializer(serializers.Serializer):
    """
    Validates the required `date` query parameter (`YYYY-MM-DD`) for
    `GET /api/v1/me/timetable/?date=YYYY-MM-DD`.
    """

    date = serializers.DateField(
        required=True,
        input_formats=["%Y-%m-%d"],
        error_messages={
            "required": "The 'date' query parameter is required (format: YYYY-MM-DD).",
            "invalid": "Invalid date format. Use YYYY-MM-DD.",
        },
    )


class TimetableSubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ("id", "code", "name", "credits")
        read_only_fields = fields


class TimetableRoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ("id", "code", "name", "building", "capacity")
        read_only_fields = fields


class StudentTimetableLessonSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for a single lesson in the student's daily timetable.
    Assumes `select_related` and `prefetch_related` have been applied to avoid N+1 queries.
    """

    date = serializers.SerializerMethodField()
    weekday_name = serializers.CharField(
        source="get_weekday_display",
        read_only=True,
    )
    period_number = serializers.IntegerField(
        source="period.period_number",
        read_only=True,
    )
    subject = TimetableSubjectSerializer(
        source="course_offering.subject",
        read_only=True,
    )
    course_offering_code = serializers.CharField(
        source="course_offering.code",
        read_only=True,
    )
    room = TimetableRoomSerializer(read_only=True)
    teacher_names = serializers.SerializerMethodField()
    academic_group_codes = serializers.SerializerMethodField()

    class Meta:
        model = WeeklyLessonRule
        fields = (
            "id",
            "date",
            "weekday",
            "weekday_name",
            "period_number",
            "start_time",
            "end_time",
            "subject",
            "course_offering_code",
            "room",
            "teacher_names",
            "academic_group_codes",
        )
        read_only_fields = fields

    def get_date(self, obj: WeeklyLessonRule) -> str:
        target_date = self.context.get("target_date")
        return target_date.isoformat() if target_date else ""

    def get_teacher_names(self, obj: WeeklyLessonRule) -> list[str]:
        names = []
        for link in obj.lesson_teachers.all():
            teacher = link.teacher
            if not teacher.is_active:
                continue
            full_name = f"{teacher.first_name} {teacher.last_name}".strip()
            names.append(full_name if full_name else teacher.login_id)
        return names

    def get_academic_group_codes(self, obj: WeeklyLessonRule) -> list[str]:
        return [
            link.academic_group.code
            for link in obj.lesson_groups.all()
            if link.academic_group.is_active
        ]
