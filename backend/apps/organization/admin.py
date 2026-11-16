from django.contrib import admin
from apps.organization.models import Department, DepartmentMembership


class DepartmentMembershipInline(admin.TabularInline):
    model = DepartmentMembership
    extra = 0
    raw_id_fields = ("user",)
    readonly_fields = ("id", "created_at", "updated_at")
    fields = ("user", "is_active", "created_at", "updated_at")


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for university Departments.
    """

    list_display = ("code", "name", "is_active", "created_at", "updated_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("code", "name")
    ordering = ("code",)
    readonly_fields = ("id", "created_at", "updated_at")
    inlines = [DepartmentMembershipInline]


@admin.register(DepartmentMembership)
class DepartmentMembershipAdmin(admin.ModelAdmin):
    """
    Django Admin configuration for DepartmentMemberships.
    """

    list_display = (
        "user",
        "department",
        "is_active",
        "created_at",
        "updated_at",
    )
    list_filter = ("is_active", "department", "created_at")
    search_fields = (
        "user__login_id",
        "user__first_name",
        "user__last_name",
        "department__code",
        "department__name",
    )
    ordering = ("-created_at",)
    raw_id_fields = ("user",)
    readonly_fields = ("id", "created_at", "updated_at")
