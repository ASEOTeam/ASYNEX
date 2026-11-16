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
from apps.announcements.models import Announcement
from apps.announcements.permissions import CanPublishAnnouncementPermission
from apps.announcements.serializers import (
    AnnouncementManagementResponseSerializer,
    CreateAnnouncementSerializer,
    StudentAnnouncementFeedSerializer,
)
from apps.announcements.services import (
    archive_announcement,
    create_draft_announcement,
    get_unified_student_feed,
    publish_announcement,
)
from apps.timetable.permissions import IsAuthenticatedStudent


def _format_django_validation_error(exc: DjangoValidationError) -> dict:
    if hasattr(exc, "message_dict"):
        return exc.message_dict
    return {"detail": exc.messages if hasattr(exc, "messages") else [str(exc)]}


def _reload_announcement_for_management(announcement_id) -> Announcement:
    return (
        Announcement.objects.select_related("department", "author")
        .prefetch_related(
            "group_targets__academic_group",
            "student_targets__student",
        )
        .get(pk=announcement_id)
    )


class StandardAnnouncementPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class AnnouncementCreateView(APIView):
    """
    POST /api/v1/announcements/
    Authorized department staff create a draft announcement with optional
    targeting (`target_all_students`, `academic_groups`, `students`).
    Author is always set from `request.user` (JWT).
    """

    permission_classes = [IsAuthenticated, CanPublishAnnouncementPermission]
    http_method_names = ["post", "options"]

    def post(self, request, *args, **kwargs):
        serializer = CreateAnnouncementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        department = serializer.validated_data["department"]
        self.check_object_permissions(request, department)

        try:
            announcement = create_draft_announcement(
                department=department,
                author=request.user,
                title=serializer.validated_data["title"],
                content=serializer.validated_data["content"],
                target_all_students=serializer.validated_data["target_all_students"],
                academic_groups=serializer.validated_data["academic_groups"],
                students=serializer.validated_data["students"],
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

        reloaded = _reload_announcement_for_management(announcement.id)
        return Response(
            AnnouncementManagementResponseSerializer(reloaded).data,
            status=status.HTTP_201_CREATED,
        )


class AnnouncementPublishView(APIView):
    """
    POST /api/v1/announcements/{id}/publish/
    Authorized department staff publish a draft announcement.
    Prevents duplicate publishing and publishing without targets.
    """

    permission_classes = [IsAuthenticated, CanPublishAnnouncementPermission]
    http_method_names = ["post", "options"]

    def post(self, request, announcement_id, *args, **kwargs):
        announcement = get_object_or_404(
            Announcement.objects.select_related("department", "author"),
            pk=announcement_id,
        )
        self.check_object_permissions(request, announcement)

        try:
            published = publish_announcement(
                announcement=announcement,
                published_by=request.user,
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

        reloaded = _reload_announcement_for_management(published.id)
        return Response(
            AnnouncementManagementResponseSerializer(reloaded).data,
            status=status.HTTP_200_OK,
        )


class AnnouncementArchiveView(APIView):
    """
    POST /api/v1/announcements/{id}/archive/
    Authorized department staff archive an announcement.
    """

    permission_classes = [IsAuthenticated, CanPublishAnnouncementPermission]
    http_method_names = ["post", "options"]

    def post(self, request, announcement_id, *args, **kwargs):
        announcement = get_object_or_404(
            Announcement.objects.select_related("department", "author"),
            pk=announcement_id,
        )
        self.check_object_permissions(request, announcement)

        try:
            archived = archive_announcement(
                announcement=announcement,
                archived_by=request.user,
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

        reloaded = _reload_announcement_for_management(archived.id)
        return Response(
            AnnouncementManagementResponseSerializer(reloaded).data,
            status=status.HTTP_200_OK,
        )


class StudentAnnouncementFeedView(APIView):
    """
    GET /api/v1/me/announcements/
    Returns ONE unified, paginated, newest-first feed of published announcements
    for the authenticated student across all departments.
    """

    permission_classes = [IsAuthenticated, IsAuthenticatedStudent]
    http_method_names = ["get", "head", "options"]

    def get(self, request, *args, **kwargs):
        queryset = get_unified_student_feed(request.user)
        paginator = StandardAnnouncementPagination()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = StudentAnnouncementFeedSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)


class StudentAnnouncementDetailView(APIView):
    """
    GET /api/v1/me/announcements/{id}/
    Returns announcement details only if the authenticated student is an
    authorized recipient of the published announcement.
    """

    permission_classes = [IsAuthenticated, IsAuthenticatedStudent]
    http_method_names = ["get", "head", "options"]

    def get(self, request, announcement_id, *args, **kwargs):
        if not Announcement.objects.filter(pk=announcement_id).exists():
            return Response(
                {"detail": "Announcement not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        announcement = (
            get_unified_student_feed(request.user)
            .filter(pk=announcement_id)
            .first()
        )
        if announcement is None:
            return Response(
                {"detail": "You do not have permission to view this announcement."},
                status=status.HTTP_403_FORBIDDEN,
            )

        return Response(
            StudentAnnouncementFeedSerializer(announcement).data,
            status=status.HTTP_200_OK,
        )
