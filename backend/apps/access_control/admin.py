from django.contrib import admin
from apps.access_control.models import (
    Permission,
    Role,
    RoleAssignment,
    RolePermission,
)


class RolePermissionInline(admin.TabularInline):
    model = RolePermission
    extra = 0
    autocomplete_fields = ("permission",)
    readonly_fields = ("id", "created_at")


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    """
    Django Admin interface for managing RBAC Permissions.
    """

    list_display = ("code", "name", "is_active", "created_at", "updated_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("code", "name", "description")
    ordering = ("code",)
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """
    Django Admin interface for managing RBAC Roles and their inline permissions.
    """

    list_display = ("code", "name", "scope", "is_active", "created_at", "updated_at")
    list_filter = ("scope", "is_active", "created_at")
    search_fields = ("code", "name", "description")
    ordering = ("code",)
    readonly_fields = ("id", "created_at", "updated_at")
    inlines = [RolePermissionInline]


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    """
    Django Admin interface for Role-Permission mappings.
    """

    list_display = ("role", "permission", "created_at")
    list_filter = ("role", "created_at")
    search_fields = ("role__code", "role__name", "permission__code", "permission__name")
    ordering = ("role__code", "permission__code")
    autocomplete_fields = ("role", "permission")
    readonly_fields = ("id", "created_at")


@admin.register(RoleAssignment)
class RoleAssignmentAdmin(admin.ModelAdmin):
    """
    Django Admin interface for assigning and revoking user Roles (Global or Department-Scoped).
    """

    list_display = (
        "user",
        "role",
        "department",
        "is_active",
        "assigned_by",
        "revoked_at",
        "created_at",
    )
    list_filter = ("is_active", "role", "department", "created_at")
    search_fields = (
        "user__login_id",
        "user__first_name",
        "user__last_name",
        "role__code",
        "role__name",
        "department__code",
    )
    ordering = ("-created_at",)
    raw_id_fields = ("user", "assigned_by")
    autocomplete_fields = ("role", "department")
    readonly_fields = ("id", "revoked_at", "created_at", "updated_at")
