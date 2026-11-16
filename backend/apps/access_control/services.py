from django.db import transaction
from django.utils import timezone
from apps.access_control.models import (
    Permission,
    Role,
    RoleAssignment,
    RolePermission,
    SystemPermissions,
)
from apps.organization.models import Department, DepartmentMembership


def _resolve_active_department(department: Department | str | None) -> Department | None:
    """
    Resolve a `Department` instance or department code string into an active
    `Department` instance. Returns None if not found or inactive.
    """
    if department is None:
        return None
    if isinstance(department, Department):
        return (
            Department.objects.filter(pk=department.pk, is_active=True).first()
        )
    if isinstance(department, str):
        clean_code = department.strip().upper()
        if not clean_code:
            return None
        return Department.objects.filter(code=clean_code, is_active=True).first()
    return None


def user_has_permission(
    user,
    permission_code: str,
    department: Department | str | None = None,
) -> bool:
    """
    Centralized RBAC permission-checking service for ASYNEX.

    Evaluates whether `user` holds the active permission identified by
    `permission_code`, optionally scoped to `department`.

    Rules enforced:
    1. `user` must be authenticated and `user.is_active` must be True.
    2. If `department` is specified, that `Department` must exist and have `is_active=True`.
    3. Active superusers are granted access (provided any target department is active).
    4. An active global `RoleAssignment` (`department=None`) on an active `Role`
       linked to the active `Permission` grants access globally and across active departments.
    5. A department-scoped `RoleAssignment` (`department=target_dept`) grants access
       ONLY for `target_dept` AND requires the user to hold an active
       `DepartmentMembership` (`is_active=True`) in `target_dept`.
    """
    if (
        not user
        or not getattr(user, "is_authenticated", False)
        or not getattr(user, "is_active", False)
    ):
        return False

    clean_code = str(permission_code).strip().lower()
    if not clean_code:
        return False

    target_dept = None
    if department is not None:
        target_dept = _resolve_active_department(department)
        if target_dept is None:
            return False

    if getattr(user, "is_superuser", False):
        return True

    # 1. Check active Global RoleAssignments (department is NULL)
    has_global_permission = RoleAssignment.objects.filter(
        user=user,
        is_active=True,
        department__isnull=True,
        role__is_active=True,
        role__role_permissions__permission__code=clean_code,
        role__role_permissions__permission__is_active=True,
    ).exists()
    if has_global_permission:
        return True

    # 2. Check Department-Scoped RoleAssignments if a target department was provided
    if target_dept is not None:
        has_active_membership = DepartmentMembership.objects.filter(
            user=user,
            department=target_dept,
            is_active=True,
        ).exists()
        if not has_active_membership:
            return False

        return RoleAssignment.objects.filter(
            user=user,
            is_active=True,
            department=target_dept,
            role__is_active=True,
            role__role_permissions__permission__code=clean_code,
            role__role_permissions__permission__is_active=True,
        ).exists()

    return False


def get_user_permissions(
    user,
    department: Department | str | None = None,
) -> set[str]:
    """
    Return the set of all active permission codes granted to `user`
    globally (and within `department` if provided).
    """
    if (
        not user
        or not getattr(user, "is_authenticated", False)
        or not getattr(user, "is_active", False)
    ):
        return set()

    target_dept = None
    if department is not None:
        target_dept = _resolve_active_department(department)
        if target_dept is None:
            return set()

    if getattr(user, "is_superuser", False):
        return set(
            Permission.objects.filter(is_active=True).values_list("code", flat=True)
        )

    # Global permissions
    codes = set(
        Permission.objects.filter(
            is_active=True,
            permission_roles__role__is_active=True,
            permission_roles__role__assignments__user=user,
            permission_roles__role__assignments__is_active=True,
            permission_roles__role__assignments__department__isnull=True,
        ).values_list("code", flat=True)
    )

    # Department-scoped permissions (requires active DepartmentMembership)
    if target_dept is not None:
        has_active_membership = DepartmentMembership.objects.filter(
            user=user,
            department=target_dept,
            is_active=True,
        ).exists()
        if has_active_membership:
            dept_codes = set(
                Permission.objects.filter(
                    is_active=True,
                    permission_roles__role__is_active=True,
                    permission_roles__role__assignments__user=user,
                    permission_roles__role__assignments__is_active=True,
                    permission_roles__role__assignments__department=target_dept,
                ).values_list("code", flat=True)
            )
            codes.update(dept_codes)

    return codes


def assign_permission_to_role(*, role: Role, permission: Permission) -> RolePermission:
    """Dynamically grant `permission` to `role`."""
    role_perm, _ = RolePermission.objects.get_or_create(
        role=role,
        permission=permission,
    )
    return role_perm


def remove_permission_from_role(*, role: Role, permission: Permission) -> int:
    """Dynamically remove `permission` from `role`."""
    deleted_count, _ = RolePermission.objects.filter(
        role=role,
        permission=permission,
    ).delete()
    return deleted_count


def assign_role(
    *,
    user,
    role: Role,
    department: Department | None = None,
    assigned_by=None,
) -> RoleAssignment:
    """
    Assign `role` to `user` (globally if `department=None`, or scoped to `department`).
    Validates role scope rules before saving.
    """
    with transaction.atomic():
        existing = RoleAssignment.objects.filter(
            user=user,
            role=role,
            department=department,
            is_active=True,
        ).first()
        if existing:
            return existing

        assignment = RoleAssignment(
            user=user,
            role=role,
            department=department,
            assigned_by=assigned_by,
            is_active=True,
        )
        assignment.full_clean()
        assignment.save()
        return assignment


def revoke_role(
    *,
    user,
    role: Role,
    department: Department | None = None,
) -> int:
    """
    Revoke active role assignment(s) matching `(user, role, department)`.
    Returns the number of assignments revoked.
    """
    now = timezone.now()
    return RoleAssignment.objects.filter(
        user=user,
        role=role,
        department=department,
        is_active=True,
    ).update(is_active=False, revoked_at=now, updated_at=now)


def ensure_default_permissions() -> list[Permission]:
    """
    Ensure the canonical ASYNEX permissions (`accounts.provision_student`,
    `timetable.manage`, `attendance.mark`, `grades.manage`, `announcements.publish`)
    exist in the database.
    """
    created_or_fetched = []
    for code, name, description in SystemPermissions.DEFAULT_DEFINITIONS:
        perm, _ = Permission.objects.get_or_create(
            code=code,
            defaults={
                "name": name,
                "description": description,
                "is_active": True,
            },
        )
        created_or_fetched.append(perm)
    return created_or_fetched
