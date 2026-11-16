from django.urls import path
from apps.announcements.views import (
    StudentAnnouncementDetailView,
    StudentAnnouncementFeedView,
)

app_name = "announcements_me"

urlpatterns = [
    path(
        "announcements/",
        StudentAnnouncementFeedView.as_view(),
        name="student-announcement-feed",
    ),
    path(
        "announcements/<uuid:announcement_id>/",
        StudentAnnouncementDetailView.as_view(),
        name="student-announcement-detail",
    ),
]
