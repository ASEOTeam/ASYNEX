from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from apps.accounts.permissions import IsITStaffGroupMember
from apps.accounts.serializers import (
    AuthenticatedUserSerializer,
    LoginSerializer,
    LogoutSerializer,
    StudentActivationSerializer,
    StudentProvisionSerializer,
    StudentReissueActivationSerializer,
)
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
