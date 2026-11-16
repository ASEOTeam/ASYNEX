from django.db.models import Prefetch
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.timetable.models import (
    WeeklyLessonGroup,
    WeeklyLessonRule,
    WeeklyLessonTeacher,
)
from apps.timetable.permissions import IsAuthenticatedStudent
from apps.timetable.serializers import (
    StudentTimetableLessonSerializer,
    TimetableDateQuerySerializer,
)

FORBIDDEN_STUDENT_OVERRIDE_PARAMS = {"student_id", "student", "user_id", "login_id"}


class StudentTimetableView(APIView):
    """
    Read-only endpoint returning the authenticated student's timetable for a given date:
        GET /api/v1/me/timetable/?date=YYYY-MM-DD

    Security & business rules:
    - Uses the authenticated student from the JWT token (`request.user`).
    - Rejects unauthenticated users (401), non-student users (403), and any attempt
      to pass another student's identifier in query parameters (403).
    - Resolves lessons via active `StudentGroupMembership`, active `AcademicGroup`,
      active `AcademicTerm` covering the requested `date`, and active `WeeklyLessonRule`.
    - Does not require `CourseEnrollment` for group lessons.
    - Deduplicates shared multi-group lessons and prevents N+1 queries via
      `select_related` and `prefetch_related`.
    """

    permission_classes = [IsAuthenticated, IsAuthenticatedStudent]
    http_method_names = ["get", "head", "options"]

    def get(self, request, *args, **kwargs):
        # Prevent any attempt to specify or override student identity via query params
        forbidden_passed = FORBIDDEN_STUDENT_OVERRIDE_PARAMS.intersection(
            request.query_params.keys()
        )
        if forbidden_passed:
            return Response(
                {
                    "detail": (
                        "Specifying a student identifier is not permitted. "
                        "This endpoint only returns the authenticated student's timetable."
                    )
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        query_serializer = TimetableDateQuerySerializer(data=request.query_params)
        query_serializer.is_valid(raise_exception=True)
        target_date = query_serializer.validated_data["date"]
        weekday = target_date.isoweekday()
        weekday_name = WeeklyLessonRule.Weekday(weekday).label

        student = request.user

        lessons_qs = (
            WeeklyLessonRule.objects.filter(
                is_active=True,
                weekday=weekday,
                room__is_active=True,
                period__bell_schedule__is_active=True,
                course_offering__is_active=True,
                course_offering__subject__is_active=True,
                course_offering__academic_term__is_active=True,
                course_offering__academic_term__start_date__lte=target_date,
                course_offering__academic_term__end_date__gte=target_date,
                lesson_groups__academic_group__is_active=True,
                lesson_groups__academic_group__student_memberships__student=student,
                lesson_groups__academic_group__student_memberships__is_active=True,
            )
            .select_related(
                "course_offering",
                "course_offering__subject",
                "course_offering__academic_term",
                "period",
                "period__bell_schedule",
                "room",
            )
            .prefetch_related(
                Prefetch(
                    "lesson_groups",
                    queryset=WeeklyLessonGroup.objects.select_related(
                        "academic_group"
                    ).order_by("academic_group__code"),
                ),
                Prefetch(
                    "lesson_teachers",
                    queryset=WeeklyLessonTeacher.objects.select_related(
                        "teacher"
                    ).order_by(
                        "teacher__last_name",
                        "teacher__first_name",
                        "teacher__login_id",
                    ),
                ),
            )
            .distinct()
            .order_by("start_time", "period__period_number", "room__code")
        )

        lessons = list(lessons_qs)
        serializer = StudentTimetableLessonSerializer(
            lessons,
            many=True,
            context={"target_date": target_date},
        )

        return Response(
            {
                "date": target_date.isoformat(),
                "weekday": weekday,
                "weekday_name": weekday_name,
                "count": len(serializer.data),
                "lessons": serializer.data,
            },
            status=status.HTTP_200_OK,
        )
