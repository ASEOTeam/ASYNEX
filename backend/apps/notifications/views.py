from django.core.exceptions import (
    PermissionDenied as DjangoPermissionDenied,
    ValidationError as DjangoValidationError,
)
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.notifications.models import Device, NotificationReceipt
from apps.notifications.serializers import (
    DeviceResponseSerializer,
    RegisterDeviceSerializer,
    StudentNotificationReceiptSerializer,
)
from apps.notifications.services import (
    deactivate_user_device,
    get_student_notification_receipts,
    get_student_unread_count,
    mark_receipt_as_read,
    register_or_update_device,
)
from apps.timetable.permissions import IsAuthenticatedStudent


def _format_django_validation_error(exc: DjangoValidationError) -> dict:
    if hasattr(exc, "message_dict"):
        return exc.message_dict
    return {"detail": exc.messages if hasattr(exc, "messages") else [str(exc)]}


class StandardNotificationPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class StudentNotificationListView(APIView):
    """
    GET /api/v1/me/notifications/
    Returns paginated notification receipts for the authenticated student,
    newest first, without N+1 queries.
    """

    permission_classes = [IsAuthenticated, IsAuthenticatedStudent]
    http_method_names = ["get", "head", "options"]

    def get(self, request, *args, **kwargs):
        queryset = get_student_notification_receipts(request.user)
        paginator = StandardNotificationPagination()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = StudentNotificationReceiptSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)


class StudentNotificationMarkReadView(APIView):
    """
    PATCH /api/v1/me/notifications/{id}/read/
    Marks the authenticated student's own notification receipt as read.
    Rejects access to another student's receipt with 403 Forbidden.
    """

    permission_classes = [IsAuthenticated, IsAuthenticatedStudent]
    http_method_names = ["patch", "options"]

    def patch(self, request, receipt_id, *args, **kwargs):
        receipt = get_object_or_404(
            NotificationReceipt.objects.select_related(
                "notification",
                "notification__announcement",
                "notification__announcement__department",
            ),
            pk=receipt_id,
        )
        try:
            updated = mark_receipt_as_read(
                student=request.user,
                receipt=receipt,
            )
        except DjangoPermissionDenied as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_403_FORBIDDEN,
            )

        return Response(
            StudentNotificationReceiptSerializer(updated).data,
            status=status.HTTP_200_OK,
        )


class StudentNotificationUnreadCountView(APIView):
    """
    GET /api/v1/me/notifications/unread-count/
    Returns the authenticated student's unread notification count.
    """

    permission_classes = [IsAuthenticated, IsAuthenticatedStudent]
    http_method_names = ["get", "head", "options"]

    def get(self, request, *args, **kwargs):
        return Response(
            {"unread_count": get_student_unread_count(request.user)},
            status=status.HTTP_200_OK,
        )


class UserDeviceRegisterView(APIView):
    """
    POST /api/v1/me/devices/
    Registers or updates the authenticated user's FCM device token.
    Never exposes `fcm_token` in responses or logs.
    """

    permission_classes = [IsAuthenticated]
    http_method_names = ["post", "options"]

    def post(self, request, *args, **kwargs):
        serializer = RegisterDeviceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            device, created = register_or_update_device(
                user=request.user,
                fcm_token=serializer.validated_data["fcm_token"],
                platform=serializer.validated_data["platform"],
            )
        except DjangoValidationError as exc:
            return Response(
                _format_django_validation_error(exc),
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            DeviceResponseSerializer(device).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class UserDeviceDeactivateView(APIView):
    """
    DELETE /api/v1/me/devices/{id}/
    Deactivates the authenticated user's own registered device.
    Rejects deactivation of another user's device with 403 Forbidden.
    """

    permission_classes = [IsAuthenticated]
    http_method_names = ["delete", "options"]

    def delete(self, request, device_id, *args, **kwargs):
        device = get_object_or_404(Device, pk=device_id)
        try:
            deactivate_user_device(user=request.user, device=device)
        except DjangoPermissionDenied as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_403_FORBIDDEN,
            )

        return Response(status=status.HTTP_204_NO_CONTENT)
