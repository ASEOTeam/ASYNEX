from django.core.exceptions import (
    PermissionDenied as DjangoPermissionDenied,
    ValidationError as DjangoValidationError,
)
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.attendance.models import AttendanceRecord, AttendanceSession
from apps.attendance.permissions import CanMarkAttendancePermission
from apps.attendance.serializers import (
    AttendanceRecordResponseSerializer,
    AttendanceSessionResponseSerializer,
    BatchAttendanceRecordSerializer,
    OpenAttendanceSessionSerializer,
    StudentAttendanceDateFilterSerializer,
    StudentOwnAttendanceHistorySerializer,
)
from apps.attendance.services import (
    batch_record_attendance,
    get_session_roster_with_attendance,
    open_attendance_session,
)
from apps.timetable.permissions import IsAuthenticatedStudent

FORBIDDEN_STUDENT_OVERRIDE_PARAMS = {"student_id", "student", "user_id", "login_id"}


def _format_django_validation_error(exc: DjangoValidationError) -> dict:
    if hasattr(exc, "message_dict"):
        return exc.message_dict
    return {"detail": exc.messages if hasattr(exc, "messages") else [str(exc)]}


class AttendanceSessionCreateView(APIView):
    """
    POST /api/v1/attendance/sessions/
    Authorized teacher opens an attendance session for a lesson and date.
    """

    permission_classes = [IsAuthenticated, CanMarkAttendancePermission]
    http_method_names = ["post", "options"]

    def post(self, request, *args, **kwargs):
        serializer = OpenAttendanceSessionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        lesson_rule = serializer.validated_data["lesson_rule"]
        lesson_date = serializer.validated_data["lesson_date"]

        self.check_object_permissions(request, lesson_rule)

        try:
            session = open_attendance_session(
                lesson_rule=lesson_rule,
                lesson_date=lesson_date,
                opened_by=request.user,
            )
        except DjangoPermissionDenied as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_403_FORBIDDEN,
            )
        except DjangoValidationError as exc:
            return Response(
                _format_django_validation_error(exc),
                status=status.HTTP_400_BAD_REQUEST,
            )

        response_data = AttendanceSessionResponseSerializer(session).data
        return Response(response_data, status=status.HTTP_201_CREATED)


class AttendanceSessionRosterView(APIView):
    """
    GET /api/v1/attendance/sessions/{id}/roster/
    Returns eligible students (deduplicated across shared groups) and their
    recorded attendance statuses. Unmarked students remain unmarked (not absent).
    """

    permission_classes = [IsAuthenticated, CanMarkAttendancePermission]
    http_method_names = ["get", "head", "options"]

    def get(self, request, session_id, *args, **kwargs):
        session = get_object_or_404(
            AttendanceSession.objects.select_related(
                "lesson_rule",
                "lesson_rule__course_offering",
                "lesson_rule__course_offering__subject",
                "lesson_rule__course_offering__academic_term",
                "lesson_rule__period",
                "lesson_rule__room",
            ),
            pk=session_id,
        )
        self.check_object_permissions(request, session)

        roster = get_session_roster_with_attendance(session)
        return Response(
            {
                "session": AttendanceSessionResponseSerializer(session).data,
                "count": len(roster),
                "roster": roster,
            },
            status=status.HTTP_200_OK,
        )


class AttendanceSessionRecordsView(APIView):
    """
    PUT /api/v1/attendance/sessions/{id}/records/
    Records or updates student attendance in a single atomic transaction.
    Supports P (present), A (absent), E (excused), L (late) as well as full names.
    Rejects modifications to closed or cancelled sessions.
    """

    permission_classes = [IsAuthenticated, CanMarkAttendancePermission]
    http_method_names = ["put", "options"]

    def put(self, request, session_id, *args, **kwargs):
        session = get_object_or_404(
            AttendanceSession.objects.select_related(
                "lesson_rule",
                "lesson_rule__course_offering",
                "lesson_rule__course_offering__academic_term",
            ),
            pk=session_id,
        )
        self.check_object_permissions(request, session)

        serializer = BatchAttendanceRecordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            saved_records = batch_record_attendance(
                session=session,
                items=serializer.validated_data["records"],
                marked_by=request.user,
            )
        except DjangoPermissionDenied as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_403_FORBIDDEN,
            )
        except DjangoValidationError as exc:
            return Response(
                _format_django_validation_error(exc),
                status=status.HTTP_400_BAD_REQUEST,
            )

        serialized_records = AttendanceRecordResponseSerializer(
            saved_records,
            many=True,
        ).data
        return Response(
            {
                "session_id": str(session.id),
                "lesson_date": session.lesson_date.isoformat(),
                "updated_count": len(serialized_records),
                "records": serialized_records,
            },
            status=status.HTTP_200_OK,
        )


class StudentAttendanceHistoryView(APIView):
    """
    GET /api/v1/me/attendance/
    Read-only endpoint for an authenticated student to view only their own
    attendance history, with optional date filtering (`date`, `date_from`/`start_date`,
    `date_to`/`end_date`). Preserves historical attendance records.
    """

    permission_classes = [IsAuthenticated, IsAuthenticatedStudent]
    http_method_names = ["get", "head", "options"]

    def get(self, request, *args, **kwargs):
        forbidden_passed = FORBIDDEN_STUDENT_OVERRIDE_PARAMS.intersection(
            request.query_params.keys()
        )
        if forbidden_passed:
            return Response(
                {
                    "detail": (
                        "Specifying a student identifier is not permitted. "
                        "Students may only view their own attendance history."
                    )
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        filter_serializer = StudentAttendanceDateFilterSerializer(
            data=request.query_params
        )
        filter_serializer.is_valid(raise_exception=True)
        filters = filter_serializer.validated_data

        records_qs = (
            AttendanceRecord.objects.filter(student=request.user)
            .select_related(
                "session",
                "session__lesson_rule",
                "session__lesson_rule__course_offering",
                "session__lesson_rule__course_offering__subject",
                "session__lesson_rule__period",
                "session__lesson_rule__room",
            )
            .order_by(
                "-session__lesson_date",
                "session__lesson_rule__start_time",
            )
        )

        if filters.get("date"):
            records_qs = records_qs.filter(session__lesson_date=filters["date"])
        if filters.get("resolved_from"):
            records_qs = records_qs.filter(
                session__lesson_date__gte=filters["resolved_from"]
            )
        if filters.get("resolved_to"):
            records_qs = records_qs.filter(
                session__lesson_date__lte=filters["resolved_to"]
            )

        records = list(records_qs)
        serialized = StudentOwnAttendanceHistorySerializer(records, many=True).data

        summary = {
            "present": sum(
                1
                for r in records
                if r.status == AttendanceRecord.AttendanceStatus.PRESENT
            ),
            "absent": sum(
                1
                for r in records
                if r.status == AttendanceRecord.AttendanceStatus.ABSENT
            ),
            "late": sum(
                1
                for r in records
                if r.status == AttendanceRecord.AttendanceStatus.LATE
            ),
            "excused": sum(
                1
                for r in records
                if r.status == AttendanceRecord.AttendanceStatus.EXCUSED
            ),
        }

        return Response(
            {
                "count": len(serialized),
                "summary": summary,
                "records": serialized,
            },
            status=status.HTTP_200_OK,
        )
