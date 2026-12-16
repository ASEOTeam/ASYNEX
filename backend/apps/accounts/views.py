import uuid
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from apps.accounts.permissions import IsITStaffGroupMember
from apps.accounts.serializers import (
    AdminUserCreateSerializer,
    AdminUserUpdateSerializer,
    AuthenticatedUserSerializer,
    LoginSerializer,
    LogoutSerializer,
    StudentActivationSerializer,
    StudentProvisionSerializer,
    StudentReissueActivationSerializer,
)
from apps.core.pagination import StandardAdminPagination
from apps.core.permissions import IsAdminDepartmentOrSuperuser
from apps.organization.models import DepartmentMembership
from apps.accounts.services import (
    ActivationError,
    activate_student_account,
    provision_student_account,
    reissue_student_activation_code,
)
from apps.accounts.throttles import LoginRateThrottle


class LoginView(TokenObtainPairView):
    """
    JWT Login endpoint using institutional `login_id` and `password`.
    Protected by LoginRateThrottle to prevent brute-force credential attacks.

    POST /api/v1/auth/login/
    """

    serializer_class = LoginSerializer
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [LoginRateThrottle]


class RefreshTokenView(TokenRefreshView):
    """
    JWT Refresh endpoint that rotates refresh tokens and blacklists the old token.

    POST /api/v1/auth/refresh/
    """

    authentication_classes = []
    permission_classes = [AllowAny]


class LogoutView(APIView):
    """
    JWT Logout endpoint that permanently blacklists the user's refresh token.

    POST /api/v1/auth/logout/
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = LogoutSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {
                "status": "logged_out",
                "message": "Successfully logged out.",
            },
            status=status.HTTP_200_OK,
        )


class CurrentUserView(APIView):
    """
    Endpoint returning the currently authenticated user's profile information.

    GET /api/v1/auth/me/
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        serializer = AuthenticatedUserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class StudentProvisionView(APIView):
    """
    Endpoint for authorized IT staff to provision a new inactive student account
    and generate a single-use activation code.

    POST /api/v1/accounts/students/provision/
    """

    permission_classes = [IsAuthenticated, IsITStaffGroupMember]

    def post(self, request, *args, **kwargs):
        serializer = StudentProvisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            user, activation_code, raw_code = provision_student_account(
                issued_by=request.user,
                login_id=serializer.validated_data["login_id"],
                first_name=serializer.validated_data.get("first_name", ""),
                last_name=serializer.validated_data.get("last_name", ""),
                email=serializer.validated_data.get("email"),
            )
        except ActivationError as exc:
            return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

        payload = {
            "user_id": str(user.id),
            "login_id": user.login_id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "user_type": user.user_type,
            "is_active": user.is_active,
            "activation_code": raw_code,
            "expires_at": activation_code.expires_at,
        }
        return Response(payload, status=status.HTTP_201_CREATED)


class StudentActivationView(APIView):
    """
    Public endpoint for a student to activate their provisioned account using
    their institutional login_id, single-use activation_code, and new_password.

    POST /api/v1/accounts/students/activate/
    """

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = StudentActivationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            user = activate_student_account(
                login_id=serializer.validated_data["login_id"],
                raw_code=serializer.validated_data["activation_code"],
                new_password=serializer.validated_data["new_password"],
            )
        except ActivationError as exc:
            return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

        payload = {
            "status": "activated",
            "message": "Student account has been successfully activated.",
            "login_id": user.login_id,
            "is_active": user.is_active,
        }
        return Response(payload, status=status.HTTP_200_OK)


class StudentReissueActivationView(APIView):
    """
    Endpoint for authorized IT staff to reissue a fresh single-use activation
    code for an existing inactive student account without creating a duplicate user.

    POST /api/v1/accounts/students/reissue-activation/
    """

    permission_classes = [IsAuthenticated, IsITStaffGroupMember]

    def post(self, request, *args, **kwargs):
        serializer = StudentReissueActivationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            user, activation_code, raw_code = reissue_student_activation_code(
                issued_by=request.user,
                login_id=serializer.validated_data["login_id"],
            )
        except ActivationError as exc:
            return Response(exc.detail, status=exc.status_code)

        payload = {
            "user_id": str(user.id),
            "login_id": user.login_id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "user_type": user.user_type,
            "is_active": user.is_active,
            "activation_code": raw_code,
            "expires_at": activation_code.expires_at,
        }
        return Response(payload, status=status.HTTP_200_OK)


User = get_user_model()


class UserListCreateView(APIView):
    """
    Admin endpoint to list/search/filter users (staff, teachers, students)
    and create new staff or teacher accounts.
    """

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    pagination_class = StandardAdminPagination

    def get(self, request):
        qs = User.objects.all().order_by("login_id")

        user_type = request.query_params.get("user_type")
        if user_type:
            qs = qs.filter(user_type=user_type.strip().lower())

        is_active_param = request.query_params.get("is_active")
        if is_active_param is not None and is_active_param != "":
            lowered = is_active_param.strip().lower()
            if lowered in ("true", "1"):
                qs = qs.filter(is_active=True)
            elif lowered in ("false", "0"):
                qs = qs.filter(is_active=False)

        dept_param = request.query_params.get("department")
        if dept_param:
            clean_dept = dept_param.strip()
            try:
                dept_uuid = uuid.UUID(clean_dept)
                qs = qs.filter(
                    department_memberships__department_id=dept_uuid,
                    department_memberships__is_active=True,
                ).distinct()
            except ValueError:
                qs = qs.filter(
                    department_memberships__department__code__iexact=clean_dept,
                    department_memberships__is_active=True,
                ).distinct()

        search = request.query_params.get("search")
        if search:
            term = search.strip()
            qs = qs.filter(
                Q(login_id__icontains=term)
                | Q(first_name__icontains=term)
                | Q(last_name__icontains=term)
                | Q(email__icontains=term)
            )

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = AuthenticatedUserSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        serializer = AdminUserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        with transaction.atomic():
            user = User.objects.create_user(
                login_id=data["login_id"],
                password=data["password"],
                user_type=data["user_type"],
                first_name=data.get("first_name", "").strip(),
                last_name=data.get("last_name", "").strip(),
                email=(data.get("email") or None),
                is_active=data.get("is_active", True),
            )
            for dept in data.get("department_ids", []):
                DepartmentMembership.objects.create(
                    user=user,
                    department=dept,
                    is_active=True,
                )

        return Response(
            AuthenticatedUserSerializer(user).data,
            status=status.HTTP_201_CREATED,
        )


class UserDetailUpdateView(APIView):
    """
    Admin endpoint to retrieve or update an individual user's profile/status.
    """

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]

    def get(self, request, user_id):
        user = get_object_or_404(User, pk=user_id)
        return Response(AuthenticatedUserSerializer(user).data, status=status.HTTP_200_OK)

    def patch(self, request, user_id):
        target = get_object_or_404(User, pk=user_id)
        if not request.user.is_superuser and (
            "is_superuser" in request.data or "is_staff" in request.data
        ):
            raise PermissionDenied(
                "Only superusers may modify is_superuser or is_staff flags."
            )

        serializer = AdminUserUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if "is_active" in data and data["is_active"] is False and target.pk == request.user.pk:
            raise ValidationError({"is_active": "You cannot deactivate your own account."})

        if "user_type" in data and target.user_type == User.UserType.STUDENT:
            raise ValidationError(
                {"user_type": "Cannot convert a student account via this endpoint."}
            )

        update_fields = []
        for field in ("first_name", "last_name", "user_type", "is_active"):
            if field in data:
                val = data[field].strip() if isinstance(data[field], str) else data[field]
                setattr(target, field, val)
                update_fields.append(field)
        if "email" in data:
            target.email = data["email"] or None
            update_fields.append("email")

        if update_fields:
            update_fields.append("updated_at")
            target.save(update_fields=update_fields)

        return Response(AuthenticatedUserSerializer(target).data, status=status.HTTP_200_OK)


class UserStatusActionView(APIView):
    """Explicit admin endpoint to activate or deactivate a user account."""

    permission_classes = [IsAuthenticated, IsAdminDepartmentOrSuperuser]
    target_active = True

    def post(self, request, user_id):
        target = get_object_or_404(User, pk=user_id)
        if not self.target_active and target.pk == request.user.pk:
            raise ValidationError({"detail": "You cannot deactivate your own account."})
        target.is_active = self.target_active
        target.save(update_fields=["is_active", "updated_at"])
        return Response(AuthenticatedUserSerializer(target).data, status=status.HTTP_200_OK)
