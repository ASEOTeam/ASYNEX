from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.core.pagination import StandardAdminPagination
from apps.core.permissions import IsAdminDepartmentOrSuperuser
from apps.organization.models import Department, DepartmentMembership
from apps.organization.serializers import (
    DepartmentMembershipCreateSerializer,
    DepartmentMembershipSerializer,
    DepartmentMembershipUpdateSerializer,
    DepartmentSerializer,
)


class DepartmentListCreateView(APIView):
    """Admin endpoint to list/search/filter and create university departments."""

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = Department.objects.all().order_by("code")

        is_active_param = request.query_params.get("is_active")
        if is_active_param is not None and is_active_param != "":
            lowered = is_active_param.strip().lower()
            if lowered in ("true", "1"):
                qs = qs.filter(is_active=True)
            elif lowered in ("false", "0"):
                qs = qs.filter(is_active=False)

        search = request.query_params.get("search")
        if search:
            term = search.strip()
            qs = qs.filter(Q(code__icontains=term) | Q(name__icontains=term))

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(
            DepartmentSerializer(page, many=True).data
        )

    def post(self, request):
        serializer = DepartmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dept = serializer.save()
        return Response(DepartmentSerializer(dept).data, status=status.HTTP_201_CREATED)


class DepartmentDetailView(APIView):
    """Admin endpoint to retrieve or update a department."""

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def get(self, request, department_id):
        dept = get_object_or_404(Department, pk=department_id)
        return Response(DepartmentSerializer(dept).data, status=status.HTTP_200_OK)

    def patch(self, request, department_id):
        dept = get_object_or_404(Department, pk=department_id)
        serializer = DepartmentSerializer(dept, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        dept = serializer.save()
        return Response(DepartmentSerializer(dept).data, status=status.HTTP_200_OK)


class DepartmentMembershipListCreateView(APIView):
    """Admin endpoint to list and assign user department memberships."""

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = DepartmentMembership.objects.select_related("user", "department").order_by(
            "-created_at"
        )

        dept_id = request.query_params.get("department")
        if dept_id:
            qs = qs.filter(department_id=dept_id)

        user_id = request.query_params.get("user")
        if user_id:
            qs = qs.filter(user_id=user_id)

        is_active_param = request.query_params.get("is_active")
        if is_active_param is not None and is_active_param != "":
            lowered = is_active_param.strip().lower()
            if lowered in ("true", "1"):
                qs = qs.filter(is_active=True)
            elif lowered in ("false", "0"):
                qs = qs.filter(is_active=False)

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(
            DepartmentMembershipSerializer(page, many=True).data
        )

    def post(self, request):
        serializer = DepartmentMembershipCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        membership = DepartmentMembership.objects.create(
            user=serializer.validated_data["user"],
            department=serializer.validated_data["department"],
            is_active=True,
        )
        return Response(
            DepartmentMembershipSerializer(membership).data,
            status=status.HTTP_201_CREATED,
        )


class DepartmentMembershipDetailView(APIView):
    """Admin endpoint to update or deactivate a department membership."""

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def patch(self, request, membership_id):
        membership = get_object_or_404(
            DepartmentMembership.objects.select_related("user", "department"),
            pk=membership_id,
        )
        serializer = DepartmentMembershipUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        membership.is_active = serializer.validated_data["is_active"]
        membership.full_clean()
        membership.save(update_fields=["is_active", "updated_at"])
        return Response(
            DepartmentMembershipSerializer(membership).data,
            status=status.HTTP_200_OK,
        )

    def delete(self, request, membership_id):
        membership = get_object_or_404(DepartmentMembership, pk=membership_id)
        membership.is_active = False
        membership.save(update_fields=["is_active", "updated_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)
