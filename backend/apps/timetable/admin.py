from django.contrib import admin
from apps.timetable.models import (
    BellSchedule,
    BellSchedulePeriod,
    Room,
    WeeklyLessonGroup,
    WeeklyLessonRule,
    WeeklyLessonTeacher,
)


class BellSchedulePeriodInline(admin.TabularInline):
    model = BellSchedulePeriod
    extra = 0
    readonly_fields = ("id", "created_at", "updated_at")
    fields = ("period_number", "start_time", "end_time", "created_at")


class WeeklyLessonGroupInline(admin.TabularInline):
    model = WeeklyLessonGroup
    extra = 0
    autocomplete_fields = ("academic_group",)
    readonly_fields = ("id", "created_at")
    fields = ("academic_group", "created_at")


class WeeklyLessonTeacherInline(admin.TabularInline):
    model = WeeklyLessonTeacher
    extra = 0
    raw_id_fields = ("teacher",)
    readonly_fields = ("id", "created_at")
    fields = ("teacher", "created_at")


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for Room.
    """

    list_display = (
        "code",
        "name",
        "building",
        "capacity",
        "is_active",
        "created_at",
    )
    list_filter = ("is_active", "building")
    search_fields = ("code", "name", "building")
    ordering = ("code",)
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(BellSchedule)
class BellScheduleAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for BellSchedule.
    """

    list_display = (
        "name",
        "academic_term",
        "is_active",
        "created_at",
    )
    list_filter = ("is_active", "academic_term")
    search_fields = ("name", "academic_term__name")
    ordering = ("name",)
    autocomplete_fields = ("academic_term",)
    readonly_fields = ("id", "created_at", "updated_at")
    inlines = [BellSchedulePeriodInline]


@admin.register(BellSchedulePeriod)
class BellSchedulePeriodAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for BellSchedulePeriod.
    """

    list_display = (
        "bell_schedule",
        "period_number",
        "start_time",
        "end_time",
        "created_at",
    )
    list_filter = ("bell_schedule", "period_number")
    search_fields = ("bell_schedule__name",)
    ordering = ("bell_schedule", "period_number")
    autocomplete_fields = ("bell_schedule",)
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(WeeklyLessonRule)
class WeeklyLessonRuleAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for WeeklyLessonRule.
    """

    list_display = (
        "course_offering",
        "weekday",
        "period",
        "start_time",
        "end_time",
        "room",
        "is_active",
        "created_at",
    )
    list_filter = (
        "is_active",
        "weekday",
        "room",
        "course_offering__academic_term",
    )
    search_fields = (
        "course_offering__code",
        "course_offering__subject__code",
        "room__code",
    )
    ordering = ("weekday", "start_time", "room__code")
    autocomplete_fields = ("course_offering", "room", "period")
    readonly_fields = ("id", "created_at", "updated_at")
    inlines = [WeeklyLessonGroupInline, WeeklyLessonTeacherInline]


@admin.register(WeeklyLessonGroup)
class WeeklyLessonGroupAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for WeeklyLessonGroup.
    """

    list_display = (
        "lesson_rule",
        "academic_group",
        "created_at",
    )
    list_filter = ("academic_group", "lesson_rule__weekday")
    search_fields = (
        "academic_group__code",
        "lesson_rule__course_offering__code",
    )
    autocomplete_fields = ("lesson_rule", "academic_group")
    readonly_fields = ("id", "created_at")


@admin.register(WeeklyLessonTeacher)
class WeeklyLessonTeacherAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for WeeklyLessonTeacher.
    """

    list_display = (
        "lesson_rule",
        "teacher",
        "created_at",
    )
    list_filter = ("lesson_rule__weekday",)
    search_fields = (
        "teacher__login_id",
        "teacher__first_name",
        "teacher__last_name",
        "lesson_rule__course_offering__code",
    )
    raw_id_fields = ("teacher",)
    autocomplete_fields = ("lesson_rule",)
    readonly_fields = ("id", "created_at")
