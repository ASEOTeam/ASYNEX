from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.academics.models import AcademicGroup
from apps.core.pagination import StandardAdminPagination
from apps.core.permissions import (
    IsAdminDepartmentOrSuperuser,
    IsAuthenticatedTeacher,
)
from apps.timetable.models import (
    BellSchedule,
    Room,
    WeeklyLessonGroup,
    WeeklyLessonRule,
    WeeklyLessonTeacher,
)
from apps.timetable.permissions import IsAuthenticatedStudent
from apps.timetable.serializers import (
    BellScheduleAdminSerializer,
    RoomAdminSerializer,
    StudentTimetableLessonSerializer,
    TimetableDateQuerySerializer,
    WeeklyLessonRuleAdminSerializer,
)

User = get_user_model()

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


def _validate_and_sync_lesson_links(
    *,
    rule: WeeklyLessonRule,
    group_ids: list | None,
    teacher_ids: list | None,
) -> None:
    if group_ids is not None:
        unique_groups = list(dict.fromkeys(group_ids))
        groups = list(AcademicGroup.objects.filter(id__in=unique_groups, is_active=True))
        if len(groups) != len(unique_groups):
            raise ValidationError(
                {"academic_group_ids": "One or more academic groups were not found."}
            )
        if rule.is_active:
            conflict = WeeklyLessonGroup.objects.filter(
                academic_group_id__in=unique_groups,
                lesson_rule__is_active=True,
                lesson_rule__weekday=rule.weekday,
                lesson_rule__period=rule.period,
            ).exclude(lesson_rule=rule)
            if conflict.exists():
                raise ValidationError(
                    {
                        "academic_group_ids": (
                            "Group already has another active lesson at this weekday and period."
                        )
                    }
                )
        WeeklyLessonGroup.objects.filter(lesson_rule=rule).delete()
        for grp in groups:
            link = WeeklyLessonGroup(lesson_rule=rule, academic_group=grp)
            link.full_clean()
            link.save()

    if teacher_ids is not None:
        unique_teachers = list(dict.fromkeys(teacher_ids))
        teachers = list(
            User.objects.filter(
                id__in=unique_teachers,
                user_type=User.UserType.TEACHER,
                is_active=True,
            )
        )
        if len(teachers) != len(unique_teachers):
            raise ValidationError(
                {"teacher_ids": "One or more active teachers were not found."}
            )
        if rule.is_active:
            conflict = WeeklyLessonTeacher.objects.filter(
                teacher_id__in=unique_teachers,
                lesson_rule__is_active=True,
                lesson_rule__weekday=rule.weekday,
                lesson_rule__period=rule.period,
            ).exclude(lesson_rule=rule)
            if conflict.exists():
                raise ValidationError(
                    {
                        "teacher_ids": (
                            "Teacher already has another active lesson at this weekday and period."
                        )
                    }
                )
        WeeklyLessonTeacher.objects.filter(lesson_rule=rule).delete()
        for teacher in teachers:
            link = WeeklyLessonTeacher(lesson_rule=rule, teacher=teacher)
            link.full_clean()
            link.save()


class RoomListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = Room.objects.all().order_by("code")
        search = request.query_params.get("search")
        if search:
            term = search.strip()
            qs = qs.filter(
                Q(code__icontains=term)
                | Q(name__icontains=term)
                | Q(building__icontains=term)
            )
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(
            RoomAdminSerializer(page, many=True).data
        )

    def post(self, request):
        serializer = RoomAdminSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        room = serializer.save()
        return Response(RoomAdminSerializer(room).data, status=status.HTTP_201_CREATED)


class RoomDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def get(self, request, room_id):
        room = get_object_or_404(Room, pk=room_id)
        return Response(RoomAdminSerializer(room).data, status=status.HTTP_200_OK)

    def patch(self, request, room_id):
        room = get_object_or_404(Room, pk=room_id)
        serializer = RoomAdminSerializer(room, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        room = serializer.save()
        return Response(RoomAdminSerializer(room).data, status=status.HTTP_200_OK)


class BellScheduleListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = BellSchedule.objects.prefetch_related("periods").order_by("name")
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(
            BellScheduleAdminSerializer(page, many=True).data
        )

    def post(self, request):
        name = str(request.data.get("name", "")).strip()
        if not name:
            raise ValidationError({"name": "Bell schedule name cannot be blank."})
        if BellSchedule.objects.filter(name=name).exists():
            raise ValidationError({"name": "A bell schedule with this name exists."})
        try:
            schedule = BellSchedule.create_default_schedule(
                name=name,
                academic_term=None,
            )
        except DjangoValidationError as exc:
            raise ValidationError(exc.message_dict or exc.messages) from exc
        return Response(
            BellScheduleAdminSerializer(schedule).data,
            status=status.HTTP_201_CREATED,
        )


class WeeklyLessonRuleListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = (
            WeeklyLessonRule.objects.select_related(
                "course_offering",
                "course_offering__subject",
                "room",
                "period",
            )
            .prefetch_related(
                "lesson_groups__academic_group",
                "lesson_teachers__teacher",
            )
            .order_by("weekday", "period__period_number", "room__code")
        )
        for param, field in (
            ("course_offering", "course_offering_id"),
            ("room", "room_id"),
            ("weekday", "weekday"),
        ):
            val = request.query_params.get(param)
            if val:
                qs = qs.filter(**{field: val})

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(
            WeeklyLessonRuleAdminSerializer(page, many=True).data
        )

    def post(self, request):
        serializer = WeeklyLessonRuleAdminSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        group_ids = data.pop("academic_group_ids", None)
        teacher_ids = data.pop("teacher_ids", None)

        try:
            with transaction.atomic():
                rule = WeeklyLessonRule(**data)
                rule.full_clean()
                rule.save()
                _validate_and_sync_lesson_links(
                    rule=rule,
                    group_ids=group_ids,
                    teacher_ids=teacher_ids,
                )
        except DjangoValidationError as exc:
            raise ValidationError(exc.message_dict or exc.messages) from exc

        return Response(
            WeeklyLessonRuleAdminSerializer(rule).data,
            status=status.HTTP_201_CREATED,
        )


class WeeklyLessonRuleDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def get(self, request, rule_id):
        rule = get_object_or_404(
            WeeklyLessonRule.objects.select_related(
                "course_offering",
                "course_offering__subject",
                "room",
                "period",
            ).prefetch_related(
                "lesson_groups__academic_group",
                "lesson_teachers__teacher",
            ),
            pk=rule_id,
        )
        return Response(
            WeeklyLessonRuleAdminSerializer(rule).data,
            status=status.HTTP_200_OK,
        )

    def patch(self, request, rule_id):
        rule = get_object_or_404(WeeklyLessonRule, pk=rule_id)
        serializer = WeeklyLessonRuleAdminSerializer(
            rule, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        group_ids = data.pop("academic_group_ids", None)
        teacher_ids = data.pop("teacher_ids", None)

        try:
            with transaction.atomic():
                for field, value in data.items():
                    setattr(rule, field, value)
                rule.full_clean()
                rule.save()
                _validate_and_sync_lesson_links(
                    rule=rule,
                    group_ids=group_ids,
                    teacher_ids=teacher_ids,
                )
        except DjangoValidationError as exc:
            raise ValidationError(exc.message_dict or exc.messages) from exc

        return Response(
            WeeklyLessonRuleAdminSerializer(rule).data,
            status=status.HTTP_200_OK,
        )

    def delete(self, request, rule_id):
        rule = get_object_or_404(WeeklyLessonRule, pk=rule_id)
        rule.is_active = False
        rule.save(update_fields=["is_active", "updated_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class TeacherLessonRuleListView(APIView):
    """Teacher endpoint listing active WeeklyLessonRules assigned to the teacher."""

    permission_classes = [IsAuthenticated, IsAuthenticatedTeacher]

    def get(self, request):
        qs = (
            WeeklyLessonRule.objects.filter(
                is_active=True,
                lesson_teachers__teacher=request.user,
                course_offering__is_active=True,
                room__is_active=True,
            )
            .select_related(
                "course_offering",
                "course_offering__subject",
                "room",
                "period",
            )
            .prefetch_related(
                "lesson_groups__academic_group",
                "lesson_teachers__teacher",
            )
            .distinct()
            .order_by("weekday", "period__period_number")
        )
        return Response(
            WeeklyLessonRuleAdminSerializer(qs, many=True).data,
            status=status.HTTP_200_OK,
        )


class TeacherTimetableView(APIView):
    """Teacher endpoint returning the teacher's schedule for a given date."""

    permission_classes = [IsAuthenticated, IsAuthenticatedTeacher]

    def get(self, request):
        date_str = request.query_params.get("date")
        if date_str:
            query_serializer = TimetableDateQuerySerializer(data=request.query_params)
            query_serializer.is_valid(raise_exception=True)
            target_date = query_serializer.validated_data["date"]
        else:
            target_date = timezone.localdate()

        weekday = target_date.isoweekday()
        weekday_name = WeeklyLessonRule.Weekday(weekday).label
        qs = (
            WeeklyLessonRule.objects.filter(
                is_active=True,
                weekday=weekday,
                lesson_teachers__teacher=request.user,
                room__is_active=True,
                period__bell_schedule__is_active=True,
                course_offering__is_active=True,
                course_offering__academic_term__is_active=True,
                course_offering__academic_term__start_date__lte=target_date,
                course_offering__academic_term__end_date__gte=target_date,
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
                "lesson_groups__academic_group",
                "lesson_teachers__teacher",
            )
            .distinct()
            .order_by("start_time", "period__period_number")
        )
        serialized = StudentTimetableLessonSerializer(
            list(qs),
            many=True,
            context={"target_date": target_date},
        ).data
        return Response(
            {
                "date": target_date.isoformat(),
                "weekday": weekday,
                "weekday_name": weekday_name,
                "count": len(serialized),
                "lessons": serialized,
            },
            status=status.HTTP_200_OK,
        )
