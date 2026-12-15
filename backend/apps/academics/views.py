from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.academics.models import (
    AcademicGroup,
    AcademicTerm,
    CourseOffering,
    CourseOfferingGroup,
    Subject,
    TeachingAssignment,
)
from apps.academics.serializers import (
    AcademicGroupSerializer,
    AcademicTermSerializer,
    CourseOfferingSerializer,
    SubjectSerializer,
    TeachingAssignmentSerializer,
)
from apps.core.pagination import StandardAdminPagination
from apps.core.permissions import (
    IsAdminDepartmentOrSuperuser,
    IsAuthenticatedTeacher,
)


def _sync_offering_groups(offering: CourseOffering, group_ids: list) -> None:
    unique_ids = list(dict.fromkeys(group_ids))
    groups = list(AcademicGroup.objects.filter(id__in=unique_ids, is_active=True))
    if len(groups) != len(unique_ids):
        raise ValidationError(
            {"academic_group_ids": "One or more academic groups were not found."}
        )
    CourseOfferingGroup.objects.filter(course_offering=offering).delete()
    for group in groups:
        link = CourseOfferingGroup(course_offering=offering, academic_group=group)
        link.full_clean()
        link.save()


class AcademicTermListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = AcademicTerm.objects.all().order_by("-start_date", "name")
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(
            AcademicTermSerializer(page, many=True).data
        )

    def post(self, request):
        serializer = AcademicTermSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        term = serializer.save()
        return Response(
            AcademicTermSerializer(term).data, status=status.HTTP_201_CREATED
        )


class AcademicTermDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def get(self, request, term_id):
        term = get_object_or_404(AcademicTerm, pk=term_id)
        return Response(AcademicTermSerializer(term).data, status=status.HTTP_200_OK)

    def patch(self, request, term_id):
        term = get_object_or_404(AcademicTerm, pk=term_id)
        serializer = AcademicTermSerializer(term, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        term = serializer.save()
        return Response(AcademicTermSerializer(term).data, status=status.HTTP_200_OK)


class AcademicGroupListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = AcademicGroup.objects.select_related("academic_term").order_by("code")
        term_id = request.query_params.get("academic_term")
        if term_id:
            qs = qs.filter(academic_term_id=term_id)
        search = request.query_params.get("search")
        if search:
            term = search.strip()
            qs = qs.filter(Q(code__icontains=term) | Q(name__icontains=term))
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(
            AcademicGroupSerializer(page, many=True).data
        )

    def post(self, request):
        serializer = AcademicGroupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        group = serializer.save()
        return Response(
            AcademicGroupSerializer(group).data, status=status.HTTP_201_CREATED
        )


class AcademicGroupDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def get(self, request, group_id):
        group = get_object_or_404(
            AcademicGroup.objects.select_related("academic_term"), pk=group_id
        )
        return Response(AcademicGroupSerializer(group).data, status=status.HTTP_200_OK)

    def patch(self, request, group_id):
        group = get_object_or_404(AcademicGroup, pk=group_id)
        serializer = AcademicGroupSerializer(group, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        group = serializer.save()
        return Response(AcademicGroupSerializer(group).data, status=status.HTTP_200_OK)


class SubjectListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = Subject.objects.all().order_by("code")
        search = request.query_params.get("search")
        if search:
            term = search.strip()
            qs = qs.filter(Q(code__icontains=term) | Q(name__icontains=term))
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(SubjectSerializer(page, many=True).data)

    def post(self, request):
        serializer = SubjectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        subject = serializer.save()
        return Response(
            SubjectSerializer(subject).data, status=status.HTTP_201_CREATED
        )


class SubjectDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def get(self, request, subject_id):
        subject = get_object_or_404(Subject, pk=subject_id)
        return Response(SubjectSerializer(subject).data, status=status.HTTP_200_OK)

    def patch(self, request, subject_id):
        subject = get_object_or_404(Subject, pk=subject_id)
        serializer = SubjectSerializer(subject, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        subject = serializer.save()
        return Response(SubjectSerializer(subject).data, status=status.HTTP_200_OK)


class CourseOfferingListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = CourseOffering.objects.select_related(
            "subject", "academic_term"
        ).prefetch_related("offering_groups__academic_group").order_by("code")

        for param, field in (
            ("academic_term", "academic_term_id"),
            ("subject", "subject_id"),
        ):
            val = request.query_params.get(param)
            if val:
                qs = qs.filter(**{field: val})

        search = request.query_params.get("search")
        if search:
            term = search.strip()
            qs = qs.filter(
                Q(code__icontains=term)
                | Q(subject__code__icontains=term)
                | Q(subject__name__icontains=term)
            )

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(
            CourseOfferingSerializer(page, many=True).data
        )

    def post(self, request):
        serializer = CourseOfferingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        group_ids = serializer.validated_data.pop("academic_group_ids", None)

        try:
            with transaction.atomic():
                offering = CourseOffering.objects.create(**serializer.validated_data)
                if group_ids is not None:
                    _sync_offering_groups(offering, group_ids)
        except DjangoValidationError as exc:
            raise ValidationError(exc.message_dict or exc.messages) from exc

        return Response(
            CourseOfferingSerializer(offering).data,
            status=status.HTTP_201_CREATED,
        )


class CourseOfferingDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def get(self, request, offering_id):
        offering = get_object_or_404(
            CourseOffering.objects.select_related(
                "subject", "academic_term"
            ).prefetch_related("offering_groups__academic_group"),
            pk=offering_id,
        )
        return Response(
            CourseOfferingSerializer(offering).data, status=status.HTTP_200_OK
        )

    def patch(self, request, offering_id):
        offering = get_object_or_404(CourseOffering, pk=offering_id)
        serializer = CourseOfferingSerializer(
            offering, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        group_ids = serializer.validated_data.pop("academic_group_ids", None)

        try:
            with transaction.atomic():
                for field, value in serializer.validated_data.items():
                    setattr(offering, field, value)
                offering.full_clean()
                offering.save()
                if group_ids is not None:
                    _sync_offering_groups(offering, group_ids)
        except DjangoValidationError as exc:
            raise ValidationError(exc.message_dict or exc.messages) from exc

        return Response(
            CourseOfferingSerializer(offering).data, status=status.HTTP_200_OK
        )


class TeachingAssignmentListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = TeachingAssignment.objects.select_related(
            "course_offering", "teacher"
        ).order_by("-created_at")

        for param, field in (
            ("course_offering", "course_offering_id"),
            ("teacher", "teacher_id"),
        ):
            val = request.query_params.get(param)
            if val:
                qs = qs.filter(**{field: val})

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(
            TeachingAssignmentSerializer(page, many=True).data
        )

    def post(self, request):
        serializer = TeachingAssignmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        offering = serializer.validated_data["course_offering"]
        teacher = serializer.validated_data["teacher"]

        if TeachingAssignment.objects.filter(
            course_offering=offering, teacher=teacher, is_active=True
        ).exists():
            raise ValidationError(
                {"detail": "This teacher is already actively assigned to this course."}
            )

        assignment = serializer.save(is_active=True)
        return Response(
            TeachingAssignmentSerializer(assignment).data,
            status=status.HTTP_201_CREATED,
        )


class TeachingAssignmentDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def delete(self, request, assignment_id):
        assignment = get_object_or_404(TeachingAssignment, pk=assignment_id)
        assignment.is_active = False
        assignment.save(update_fields=["is_active", "updated_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class TeacherCourseListView(APIView):
    """Teacher endpoint listing active CourseOfferings assigned to the teacher."""

    permission_classes = [IsAuthenticated, IsAuthenticatedTeacher]

    def get(self, request):
        qs = (
            CourseOffering.objects.filter(
                teaching_assignments__teacher=request.user,
                teaching_assignments__is_active=True,
                is_active=True,
            )
            .select_related("subject", "academic_term")
            .prefetch_related("offering_groups__academic_group")
            .distinct()
            .order_by("code")
        )
        return Response(
            CourseOfferingSerializer(qs, many=True).data,
            status=status.HTTP_200_OK,
        )


class TeacherGroupListView(APIView):
    """Teacher endpoint listing active AcademicGroups for assigned courses."""

    permission_classes = [IsAuthenticated, IsAuthenticatedTeacher]

    def get(self, request):
        qs = (
            AcademicGroup.objects.filter(
                course_offering_links__course_offering__teaching_assignments__teacher=request.user,
                course_offering_links__course_offering__teaching_assignments__is_active=True,
                course_offering_links__course_offering__is_active=True,
                is_active=True,
            )
            .select_related("academic_term")
            .distinct()
            .order_by("code")
        )
        return Response(
            AcademicGroupSerializer(qs, many=True).data,
            status=status.HTTP_200_OK,
        )
