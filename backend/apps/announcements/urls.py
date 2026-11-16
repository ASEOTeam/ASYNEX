from django.urls import path
from apps.announcements.views import (
    AnnouncementArchiveView,
    AnnouncementCreateView,
    AnnouncementPublishView,
)

app_name = "announcements"

urlpatterns = [
    path(
        "",
        AnnouncementCreateView.as_view(),
        name="announcement-create",
    ),
    path(
        "<uuid:announcement_id>/publish/",
        AnnouncementPublishView.as_view(),
        name="announcement-publish",
    ),
    path(
        "<uuid:announcement_id>/archive/",
        AnnouncementArchiveView.as_view(),
        name="announcement-archive",
    ),
]
