from django.contrib import admin
from apps.academics.models import (
    AcademicGroup,
    AcademicTerm,
    CourseEnrollment,
    CourseOffering,
    CourseOfferingGroup,
    StudentGroupMembership,
    Subject,
    TeachingAssignment,
)


class StudentGroupMembershipInline(admin.TabularInline):
    model = StudentGroupMembership
    extra = 0
    raw_id_fields = ("student",)
    readonly_fields = ("id", "created_at", "updated_at")
    fields = ("student", "enrollment_date", "is_active", "created_at")


class CourseOfferingGroupInline(admin.TabularInline):
    model = CourseOfferingGroup
    extra = 0
    autocomplete_fields = ("academic_group",)
    readonly_fields = ("id", "created_at")
    fields = ("academic_group", "created_at")


class TeachingAssignmentInline(admin.TabularInline):
    model = TeachingAssignment
    extra = 0
    raw_id_fields = ("teacher",)
    readonly_fields = ("id", "created_at", "updated_at")
    fields = ("teacher", "is_active", "created_at")


class CourseEnrollmentInline(admin.TabularInline):
    model = CourseEnrollment
    extra = 0
    raw_id_fields = ("student",)
    readonly_fields = ("id", "created_at", "updated_at")
    fields = ("student", "status", "enrollment_date", "is_active", "created_at")


@admin.register(AcademicTerm)
class AcademicTermAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for AcademicTerm.
    """

    list_display = (
        "name",
        "start_date",
        "end_date",
        "is_active",
        "created_at",
    )
    list_filter = ("is_active", "start_date", "end_date")
    search_fields = ("name",)
    ordering = ("-start_date", "name")
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(AcademicGroup)
class AcademicGroupAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for AcademicGroup.
    """

    list_display = (
        "code",
        "name",
        "academic_term",
        "is_active",
        "created_at",
    )
    list_filter = ("is_active", "academic_term")
    search_fields = ("code", "name", "academic_term__name")
    ordering = ("code",)
    autocomplete_fields = ("academic_term",)
    readonly_fields = ("id", "created_at", "updated_at")
    inlines = [StudentGroupMembershipInline]


@admin.register(StudentGroupMembership)
class StudentGroupMembershipAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for StudentGroupMembership.
    """

    list_display = (
        "student",
        "academic_group",
        "enrollment_date",
        "is_active",
        "created_at",
    )
    list_filter = ("is_active", "academic_group", "enrollment_date")
    search_fields = (
        "student__login_id",
        "student__first_name",
        "student__last_name",
        "academic_group__code",
        "academic_group__name",
    )
    ordering = ("-enrollment_date", "-created_at")
    raw_id_fields = ("student",)
    autocomplete_fields = ("academic_group",)
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for Subject.
    """

    list_display = (
        "code",
        "name",
        "credits",
        "is_active",
        "created_at",
    )
    list_filter = ("is_active", "credits")
    search_fields = ("code", "name")
    ordering = ("code",)
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(CourseOffering)
class CourseOfferingAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for CourseOffering.
    """

    list_display = (
        "code",
        "subject",
        "academic_term",
        "is_active",
        "created_at",
    )
    list_filter = ("is_active", "academic_term", "subject")
    search_fields = (
        "code",
        "subject__code",
        "subject__name",
        "academic_term__name",
    )
    ordering = ("-academic_term__start_date", "code")
    autocomplete_fields = ("subject", "academic_term")
    readonly_fields = ("id", "created_at", "updated_at")
    inlines = [
        CourseOfferingGroupInline,
        TeachingAssignmentInline,
        CourseEnrollmentInline,
    ]


@admin.register(CourseOfferingGroup)
class CourseOfferingGroupAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for CourseOfferingGroup.
    """

    list_display = (
        "course_offering",
        "academic_group",
        "created_at",
    )
    list_filter = (
        "course_offering__academic_term",
        "academic_group",
    )
    search_fields = (
        "course_offering__code",
        "course_offering__subject__code",
        "academic_group__code",
        "academic_group__name",
    )
    ordering = ("course_offering", "academic_group")
    autocomplete_fields = ("course_offering", "academic_group")
    readonly_fields = ("id", "created_at")


@admin.register(TeachingAssignment)
class TeachingAssignmentAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for TeachingAssignment.
    """

    list_display = (
        "teacher",
        "course_offering",
        "is_active",
        "created_at",
    )
    list_filter = (
        "is_active",
        "course_offering__academic_term",
    )
    search_fields = (
        "teacher__login_id",
        "teacher__first_name",
        "teacher__last_name",
        "course_offering__code",
        "course_offering__subject__code",
    )
    ordering = ("-created_at",)
    raw_id_fields = ("teacher",)
    autocomplete_fields = ("course_offering",)
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for CourseEnrollment.
    """

    list_display = (
        "student",
        "course_offering",
        "status",
        "enrollment_date",
        "is_active",
        "created_at",
    )
    list_filter = (
        "status",
        "is_active",
        "course_offering__academic_term",
        "enrollment_date",
    )
    search_fields = (
        "student__login_id",
        "student__first_name",
        "student__last_name",
        "course_offering__code",
        "course_offering__subject__code",
    )
    ordering = ("-enrollment_date", "-created_at")
    raw_id_fields = ("student",)
    autocomplete_fields = ("course_offering",)
    readonly_fields = ("id", "created_at", "updated_at")
