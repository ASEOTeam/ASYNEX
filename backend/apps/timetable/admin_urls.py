from django.urls import path
from apps.timetable.views import (
    BellScheduleListCreateView,
    RoomDetailView,
    RoomListCreateView,
    WeeklyLessonRuleDetailView,
    WeeklyLessonRuleListCreateView,
)

app_name = "timetable_admin"

urlpatterns = [
    path("rooms/", RoomListCreateView.as_view(), name="room-list-create"),
    path("rooms/<uuid:room_id>/", RoomDetailView.as_view(), name="room-detail"),
    path(
        "bell-schedules/",
        BellScheduleListCreateView.as_view(),
        name="bell-schedule-list-create",
    ),
    path(
        "lesson-rules/",
        WeeklyLessonRuleListCreateView.as_view(),
        name="lesson-rule-list-create",
    ),
    path(
        "lesson-rules/<uuid:rule_id>/",
        WeeklyLessonRuleDetailView.as_view(),
        name="lesson-rule-detail",
    ),
]
