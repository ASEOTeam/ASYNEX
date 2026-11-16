from django.contrib import admin
from apps.attendance.models import AttendanceRecord, AttendanceSession


class AttendanceRecordInline(admin.TabularInline):
    model = AttendanceRecord
    extra = 0
    raw_id_fields = ("student", "marked_by")
    readonly_fields = ("id", "created_at", "updated_at")
    fields = ("student", "status", "note", "marked_by", "created_at")


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for AttendanceSession.
    """

    list_display = (
        "lesson_rule",
        "lesson_date",
        "status",
        "opened_by",
        "created_at",
    )
    list_filter = (
        "status",
        "lesson_date",
        "lesson_rule__course_offering__academic_term",
    )
    search_fields = (
        "lesson_rule__course_offering__code",
        "lesson_rule__course_offering__subject__code",
        "opened_by__login_id",
    )
    ordering = ("-lesson_date", "lesson_rule__start_time")
    autocomplete_fields = ("lesson_rule",)
    raw_id_fields = ("opened_by",)
    readonly_fields = ("id", "created_at", "updated_at")
    inlines = [AttendanceRecordInline]


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for AttendanceRecord.
    """

    list_display = (
        "student",
        "session",
        "status",
        "marked_by",
        "created_at",
    )
    list_filter = (
        "status",
        "session__lesson_date",
        "session__lesson_rule__course_offering__academic_term",
    )
    search_fields = (
        "student__login_id",
        "student__first_name",
        "student__last_name",
        "session__lesson_rule__course_offering__code",
        "note",
    )
    ordering = ("-session__lesson_date", "student__last_name", "student__login_id")
    autocomplete_fields = ("session",)
    raw_id_fields = ("student", "marked_by")
    readonly_fields = ("id", "created_at", "updated_at")
