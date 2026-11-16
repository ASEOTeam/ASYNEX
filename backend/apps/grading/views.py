from django.core.exceptions import (
    ObjectDoesNotExist,
    PermissionDenied as DjangoPermissionDenied,
    ValidationError as DjangoValidationError,
)
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.academics.models import CourseOffering
from apps.grading.models import Assessment
from apps.grading.permissions import CanManageCourseGradesPermission
from apps.grading.serializers import (
    AssessmentResponseSerializer,
    BatchAssessmentGradeSerializer,
    BatchFinalGradeSerializer,
    CourseStudentGradebookSerializer,
    CreateAssessmentSerializer,
    FinalGradeResponseSerializer,
    GradeRecordResponseSerializer,
    StudentCourseGradesSerializer,
    StudentGradesFilterSerializer,
)
from apps.grading.services import (
    batch_record_assessment_grades,
    batch_record_final_grades,
    create_assessment,
    get_course_gradebook,
    get_student_grades_overview,
)
from apps.timetable.permissions import IsAuthenticatedStudent

FORBIDDEN_STUDENT_OVERRIDE_PARAMS = {"student_id", "student", "user_id", "login_id"}


def _format_django_validation_error(exc: DjangoValidationError) -> dict:
    if hasattr(exc, "message_dict"):
        return exc.message_dict
    return {"detail": exc.messages if hasattr(exc, "messages") else [str(exc)]}


class AssessmentCreateView(APIView):
    """
    POST /api/v1/grading/assessments/
    Authorized teacher creates an assessment for an assigned course offering.
    """

    permission_classes = [IsAuthenticated, CanManageCourseGradesPermission]
    http_method_names = ["post", "options"]

    def post(self, request, *args, **kwargs):
        serializer = CreateAssessmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        course_offering = serializer.validated_data["course_offering"]
        self.check_object_permissions(request, course_offering)

        try:
            assessment = create_assessment(
                course_offering=course_offering,
                title=serializer.validated_data["title"],
                assessment_type=serializer.validated_data["assessment_type"],
                max_score=serializer.validated_data["max_score"],
                due_date=serializer.validated_data.get("due_date"),
                created_by=request.user,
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

        response_data = AssessmentResponseSerializer(assessment).data
        return Response(response_data, status=status.HTTP_201_CREATED)


class CourseGradesView(APIView):
    """
    GET /api/v1/grading/courses/{course_id}/grades/
    Authorized teacher views assessments, student assessment scores, and final
    grades for an assigned course offering without N+1 queries.
    """

    permission_classes = [IsAuthenticated, CanManageCourseGradesPermission]
    http_method_names = ["get", "head", "options"]

    def get(self, request, course_id, *args, **kwargs):
        course_offering = get_object_or_404(
            CourseOffering.objects.select_related("subject", "academic_term"),
            pk=course_id,
        )
        self.check_object_permissions(request, course_offering)

        gradebook = get_course_gradebook(course_offering)
        serialized_assessments = AssessmentResponseSerializer(
            gradebook["assessments"],
            many=True,
        ).data
        serialized_students = CourseStudentGradebookSerializer(
            gradebook["enrollments"],
            many=True,
        ).data

        return Response(
            {
                "course_offering": {
                    "id": str(course_offering.id),
                    "code": course_offering.code,
                    "subject_code": course_offering.subject.code,
                    "subject_name": course_offering.subject.name,
                    "subject_credits": course_offering.subject.credits,
                    "academic_term_id": str(course_offering.academic_term_id),
                    "academic_term_name": course_offering.academic_term.name,
                },
                "assessments_count": len(serialized_assessments),
                "assessments": serialized_assessments,
                "students_count": len(serialized_students),
                "students": serialized_students,
            },
            status=status.HTTP_200_OK,
        )


class AssessmentGradesRecordView(APIView):
    """
    PUT /api/v1/grading/assessments/{assessment_id}/grades/
    Creates or updates student scores for an assessment (including batch updates)
    inside a single atomic transaction.
    """

    permission_classes = [IsAuthenticated, CanManageCourseGradesPermission]
    http_method_names = ["put", "options"]

    def put(self, request, assessment_id, *args, **kwargs):
        assessment = get_object_or_404(
            Assessment.objects.select_related(
                "course_offering",
                "course_offering__subject",
                "course_offering__academic_term",
            ),
            pk=assessment_id,
        )
        self.check_object_permissions(request, assessment)

        serializer = BatchAssessmentGradeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            saved_records = batch_record_assessment_grades(
                assessment=assessment,
                items=serializer.validated_data["grades"],
                graded_by=request.user,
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

        for record in saved_records:
            record.assessment = assessment

        serialized_records = GradeRecordResponseSerializer(
            saved_records,
            many=True,
        ).data
        return Response(
            {
                "assessment_id": str(assessment.id),
                "assessment_title": assessment.title,
                "course_offering_id": str(assessment.course_offering_id),
                "max_score": str(assessment.max_score),
                "updated_count": len(serialized_records),
                "grades": serialized_records,
            },
            status=status.HTTP_200_OK,
        )


class CourseFinalGradesRecordView(APIView):
    """
    PUT /api/v1/grading/courses/{course_id}/final-grades/
    Records or updates final grades and awarded credits for a course offering
    inside a single atomic transaction.
    """

    permission_classes = [IsAuthenticated, CanManageCourseGradesPermission]
    http_method_names = ["put", "options"]

    def put(self, request, course_id, *args, **kwargs):
        course_offering = get_object_or_404(
            CourseOffering.objects.select_related("subject", "academic_term"),
            pk=course_id,
        )
        self.check_object_permissions(request, course_offering)

        serializer = BatchFinalGradeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            saved_final_grades = batch_record_final_grades(
                course_offering=course_offering,
                items=serializer.validated_data["final_grades"],
                awarded_by=request.user,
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

        for fg in saved_final_grades:
            fg.course_offering = course_offering

        serialized_final_grades = FinalGradeResponseSerializer(
            saved_final_grades,
            many=True,
        ).data
        return Response(
            {
                "course_offering_id": str(course_offering.id),
                "course_offering_code": course_offering.code,
                "updated_count": len(serialized_final_grades),
                "final_grades": serialized_final_grades,
            },
            status=status.HTTP_200_OK,
        )


class StudentOwnGradesView(APIView):
    """
    GET /api/v1/me/grades/
    Read-only endpoint for an authenticated student to view only their own
    assessment grades, final grades, and awarded credits, with optional
    academic term filtering (`academic_term`, `term`, `academic_term_id`, `term_id`).
    Does not calculate GPA without university-approved rules.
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
                        "Students may only view their own grades."
                    )
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        filter_serializer = StudentGradesFilterSerializer(data=request.query_params)
        filter_serializer.is_valid(raise_exception=True)
        academic_term = filter_serializer.validated_data.get("academic_term")

        enrollments = get_student_grades_overview(
            request.user,
            academic_term=academic_term,
        )
        serialized_courses = StudentCourseGradesSerializer(
            enrollments,
            many=True,
        ).data

        total_credits_awarded = 0
        for enrollment in enrollments:
            try:
                fg = enrollment.final_grade
            except ObjectDoesNotExist:
                fg = None
            if fg is not None and fg.credits_awarded is not None:
                total_credits_awarded += fg.credits_awarded

        return Response(
            {
                "count": len(serialized_courses),
                "total_credits_awarded": total_credits_awarded,
                "gpa": None,
                "courses": serialized_courses,
            },
            status=status.HTTP_200_OK,
        )
