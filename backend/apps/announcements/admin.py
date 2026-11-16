from django.contrib import admin
from apps.announcements.models import (
    Announcement,
    AnnouncementGroupTarget,
    AnnouncementStudentTarget,
)


class AnnouncementGroupTargetInline(admin.TabularInline):
    model = AnnouncementGroupTarget
    extra = 0
    autocomplete_fields = ["academic_group"]
    readonly_fields = ["created_at"]


class AnnouncementStudentTargetInline(admin.TabularInline):
    model = AnnouncementStudentTarget
    extra = 0
    autocomplete_fields = ["student"]
    readonly_fields = ["created_at"]


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "department",
        "author",
        "status",
        "target_all_students",
        "published_at",
        "created_at",
    ]
    list_filter = [
        "status",
        "target_all_students",
        "department",
        "published_at",
    ]
    search_fields = [
        "title",
        "content",
        "department__code",
        "department__name",
        "author__login_id",
        "author__first_name",
        "author__last_name",
    ]
    autocomplete_fields = ["department", "author"]
    readonly_fields = ["id", "published_at", "created_at", "updated_at"]
    inlines = [AnnouncementGroupTargetInline, AnnouncementStudentTargetInline]


@admin.register(AnnouncementGroupTarget)
class AnnouncementGroupTargetAdmin(admin.ModelAdmin):
    list_display = ["announcement", "academic_group", "created_at"]
    list_filter = ["academic_group__academic_term", "announcement__department"]
    search_fields = ["announcement__title", "academic_group__code"]
    autocomplete_fields = ["announcement", "academic_group"]
    readonly_fields = ["id", "created_at"]


@admin.register(AnnouncementStudentTarget)
class AnnouncementStudentTargetAdmin(admin.ModelAdmin):
    list_display = ["announcement", "student", "created_at"]
    list_filter = ["announcement__department"]
    search_fields = [
        "announcement__title",
        "student__login_id",
        "student__first_name",
        "student__last_name",
    ]
    autocomplete_fields = ["announcement", "student"]
    readonly_fields = ["id", "created_at"]
