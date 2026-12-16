from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.access_control.models import Permission, Role, RoleAssignment, RolePermission
from apps.access_control.serializers import (
    PermissionSerializer,
    RoleAssignmentCreateSerializer,
    RoleAssignmentSerializer,
    RoleCreateUpdateSerializer,
    RoleSerializer,
)
from apps.access_control.services import (
    assign_permission_to_role,
    assign_role,
    get_user_permissions,
    remove_permission_from_role,
)
from apps.core.pagination import StandardAdminPagination
from apps.core.permissions import IsAdminDepartmentOrSuperuser

User = get_user_model()


class PermissionListView(APIView):
    """Admin endpoint to list available RBAC permissions."""

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def get(self, request):
        perms = Permission.objects.filter(is_active=True).order_by("code")
        return Response(
            PermissionSerializer(perms, many=True).data,
            status=status.HTTP_200_OK,
        )


class RoleListCreateView(APIView):
    """Admin endpoint to list and create RBAC roles."""

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = Role.objects.prefetch_related("role_permissions__permission").order_by(
            "code"
        )
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(RoleSerializer(page, many=True).data)

    def post(self, request):
        serializer = RoleCreateUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if not data.get("code") or not data.get("name"):
            raise ValidationError({"detail": "Both code and name are required."})
        if Role.objects.filter(code=data["code"]).exists():
            raise ValidationError({"code": "A role with this code already exists."})

        with transaction.atomic():
            role = Role.objects.create(
                code=data["code"],
                name=data["name"].strip(),
                description=data.get("description", ""),
                scope=data.get("scope", Role.Scope.ANY),
                is_active=data.get("is_active", True),
            )
            for perm in data.get("permission_codes", []):
                assign_permission_to_role(role=role, permission=perm)

        return Response(RoleSerializer(role).data, status=status.HTTP_201_CREATED)


class RoleDetailView(APIView):
    """Admin endpoint to retrieve or update an RBAC role and its permissions."""

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def get(self, request, role_id):
        role = get_object_or_404(
            Role.objects.prefetch_related("role_permissions__permission"),
            pk=role_id,
        )
        return Response(RoleSerializer(role).data, status=status.HTTP_200_OK)

    def patch(self, request, role_id):
        role = get_object_or_404(Role, pk=role_id)
        serializer = RoleCreateUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        with transaction.atomic():
            if "code" in data:
                if Role.objects.filter(code=data["code"]).exclude(pk=role.pk).exists():
                    raise ValidationError({"code": "A role with this code already exists."})
                role.code = data["code"]
            if "name" in data:
                role.name = data["name"].strip()
            if "description" in data:
                role.description = data["description"]
            if "scope" in data:
                role.scope = data["scope"]
            if "is_active" in data:
                role.is_active = data["is_active"]
            role.full_clean()
            role.save()

            if "permission_codes" in data:
                desired_perms = data["permission_codes"]
                desired_ids = {p.id for p in desired_perms}
                existing_links = RolePermission.objects.filter(role=role).select_related(
                    "permission"
                )
                for link in existing_links:
                    if link.permission_id not in desired_ids:
                        remove_permission_from_role(
                            role=role, permission=link.permission
                        )
                for perm in desired_perms:
                    assign_permission_to_role(role=role, permission=perm)

        return Response(RoleSerializer(role).data, status=status.HTTP_200_OK)


class RoleAssignmentListCreateView(APIView):
    """Admin endpoint to list and assign RBAC roles to institutional users."""

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = RoleAssignment.objects.select_related(
            "user", "role", "department"
        ).order_by("-created_at")

        for param, field in (
            ("user", "user_id"),
            ("role", "role_id"),
            ("department", "department_id"),
        ):
            val = request.query_params.get(param)
            if val:
                qs = qs.filter(**{field: val})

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
            RoleAssignmentSerializer(page, many=True).data
        )

    def post(self, request):
        serializer = RoleAssignmentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        target_user = serializer.validated_data["user"]
        role = serializer.validated_data["role"]
        department = serializer.validated_data.get("department")

        if not request.user.is_superuser and target_user.pk == request.user.pk:
            raise PermissionDenied(
                "Administrators cannot modify their own RBAC role assignments."
            )

        try:
            assignment = assign_role(
                user=target_user,
                role=role,
                department=department,
                assigned_by=request.user,
            )
        except DjangoValidationError as exc:
            raise ValidationError(exc.message_dict or exc.messages) from exc

        return Response(
            RoleAssignmentSerializer(assignment).data,
            status=status.HTTP_201_CREATED,
        )


class RoleAssignmentRevokeView(APIView):
    """Admin endpoint to revoke an active RBAC role assignment."""

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def delete(self, request, assignment_id):
        assignment = get_object_or_404(RoleAssignment, pk=assignment_id)
        if not request.user.is_superuser and assignment.user_id == request.user.pk:
            raise PermissionDenied(
                "Administrators cannot revoke their own RBAC role assignments."
            )
        if assignment.is_active:
            assignment.revoke()
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserEffectivePermissionsView(APIView):
    """Admin endpoint to inspect a user's effective active RBAC permission codes."""

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def get(self, request, user_id):
        target_user = get_object_or_404(User, pk=user_id)
        department = request.query_params.get("department")
        codes = sorted(get_user_permissions(target_user, department=department))
        return Response(
            {
                "user_id": str(target_user.id),
                "login_id": target_user.login_id,
                "department": department,
                "permissions": codes,
            },
            status=status.HTTP_200_OK,
        )
