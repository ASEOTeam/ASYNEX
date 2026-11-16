from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import RequestFactory, TestCase
from rest_framework.views import APIView
from apps.access_control.models import (
    Permission,
    Role,
    RoleAssignment,
    RolePermission,
    SystemPermissions,
)
from apps.access_control.permissions import HasRBACPermission
from apps.access_control.services import (
    assign_permission_to_role,
    assign_role,
    ensure_default_permissions,
    get_user_permissions,
    remove_permission_from_role,
    revoke_role,
    user_has_permission,
)
from apps.organization.models import Department, DepartmentMembership

User = get_user_model()


class DummyTimetableView(APIView):
    required_permission = SystemPermissions.TIMETABLE_MANAGE

    def get_rbac_department(self, request):
        return request.GET.get("dept")


class RBACAccessControlTests(TestCase):
    """
    Comprehensive test suite for TASK 06: Role-Based Access Control (RBAC).
    Tests authorized actions, unauthorized actions, multiple roles, department
    isolation, role revocation, dynamic permission updates, and inactive
    user/department/membership checks.
    """

    def setUp(self):
        self.factory = RequestFactory()
        ensure_default_permissions()

        self.perm_provision = Permission.objects.get(
            code=SystemPermissions.ACCOUNTS_PROVISION_STUDENT
        )
        self.perm_timetable = Permission.objects.get(
            code=SystemPermissions.TIMETABLE_MANAGE
        )
        self.perm_attendance = Permission.objects.get(
            code=SystemPermissions.ATTENDANCE_MARK
        )
        self.perm_grades = Permission.objects.get(
            code=SystemPermissions.GRADES_MANAGE
        )
        self.perm_announcements = Permission.objects.get(
            code=SystemPermissions.ANNOUNCEMENTS_PUBLISH
        )

        # Departments
        self.dept_cs = Department.objects.create(
            code="CS",
            name="Computer Science Department",
        )
        self.dept_math = Department.objects.create(
            code="MATH",
            name="Mathematics Department",
        )

        # Roles
        self.role_it_global = Role.objects.create(
            code="IT_PROVISIONER",
            name="Global IT Provisioner",
            scope=Role.Scope.GLOBAL,
        )
        assign_permission_to_role(
            role=self.role_it_global,
            permission=self.perm_provision,
        )
        assign_permission_to_role(
            role=self.role_it_global,
            permission=self.perm_announcements,
        )

        self.role_teacher = Role.objects.create(
            code="TEACHER",
            name="Department Teacher",
            scope=Role.Scope.DEPARTMENT,
        )
        assign_permission_to_role(
            role=self.role_teacher,
            permission=self.perm_attendance,
        )
        assign_permission_to_role(
            role=self.role_teacher,
            permission=self.perm_grades,
        )

        self.role_scheduler = Role.objects.create(
            code="SCHEDULER",
            name="Department Timetable Scheduler",
            scope=Role.Scope.DEPARTMENT,
        )
        assign_permission_to_role(
            role=self.role_scheduler,
            permission=self.perm_timetable,
        )

        # Users
        self.staff_user = User.objects.create_user(
            login_id="STF_RBAC_01",
            password="StaffPassword!2026",
            user_type=User.UserType.STAFF,
        )
        self.teacher_user = User.objects.create_user(
            login_id="TCH_RBAC_01",
            password="TeacherPassword!2026",
            user_type=User.UserType.TEACHER,
        )
        self.unprivileged_user = User.objects.create_user(
            login_id="STU_RBAC_01",
            password="StudentPassword!2026",
            user_type=User.UserType.STUDENT,
        )

    def test_authorized_and_unauthorized_actions(self):
        """Global role grants authorized permissions and blocks unassigned permissions."""
        assign_role(
            user=self.staff_user,
            role=self.role_it_global,
            department=None,
        )

        # Authorized actions
        self.assertTrue(
            user_has_permission(
                self.staff_user, SystemPermissions.ACCOUNTS_PROVISION_STUDENT
            )
        )
        self.assertTrue(
            user_has_permission(
                self.staff_user, SystemPermissions.ANNOUNCEMENTS_PUBLISH
            )
        )
        # Global role also works when scoped to an active department
        self.assertTrue(
            user_has_permission(
                self.staff_user,
                SystemPermissions.ANNOUNCEMENTS_PUBLISH,
                department=self.dept_cs,
            )
        )

        # Unauthorized actions (permission not in role, or user has no roles)
        self.assertFalse(
            user_has_permission(self.staff_user, SystemPermissions.GRADES_MANAGE)
        )
        self.assertFalse(
            user_has_permission(
                self.unprivileged_user,
                SystemPermissions.ACCOUNTS_PROVISION_STUDENT,
            )
        )

    def test_multiple_roles_per_user_combine_permissions(self):
        """A user holding multiple roles receives the combined permissions of all active roles."""
        DepartmentMembership.objects.create(
            user=self.teacher_user,
            department=self.dept_cs,
            is_active=True,
        )
        assign_role(
            user=self.teacher_user,
            role=self.role_teacher,
            department=self.dept_cs,
        )
        assign_role(
            user=self.teacher_user,
            role=self.role_scheduler,
            department=self.dept_cs,
        )
        assign_role(
            user=self.teacher_user,
            role=self.role_it_global,
            department=None,
        )

        cs_perms = get_user_permissions(
            self.teacher_user, department=self.dept_cs
        )
        self.assertEqual(
            cs_perms,
            {
                SystemPermissions.ATTENDANCE_MARK,
                SystemPermissions.GRADES_MANAGE,
                SystemPermissions.TIMETABLE_MANAGE,
                SystemPermissions.ACCOUNTS_PROVISION_STUDENT,
                SystemPermissions.ANNOUNCEMENTS_PUBLISH,
            },
        )

    def test_department_isolation_and_scope_enforcement(self):
        """A department-scoped role in CS does NOT grant permissions in MATH or globally."""
        DepartmentMembership.objects.create(
            user=self.teacher_user,
            department=self.dept_cs,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=self.teacher_user,
            department=self.dept_math,
            is_active=True,
        )
        assign_role(
            user=self.teacher_user,
            role=self.role_teacher,
            department=self.dept_cs,
        )

        # Allowed in CS
        self.assertTrue(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.GRADES_MANAGE,
                department=self.dept_cs,
            )
        )
        self.assertTrue(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.ATTENDANCE_MARK,
                department="CS",
            )
        )

        # Isolated: NOT allowed in MATH
        self.assertFalse(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.GRADES_MANAGE,
                department=self.dept_math,
            )
        )

        # Isolated: NOT allowed globally (department=None)
        self.assertFalse(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.GRADES_MANAGE,
                department=None,
            )
        )

        # Scope validation: Global-only role cannot be assigned to a department
        with self.assertRaises(ValidationError):
            assign_role(
                user=self.teacher_user,
                role=self.role_it_global,
                department=self.dept_cs,
            )

        # Scope validation: Department-only role cannot be assigned globally
        with self.assertRaises(ValidationError):
            assign_role(
                user=self.teacher_user,
                role=self.role_teacher,
                department=None,
            )

    def test_role_revocation_and_dynamic_permission_updates(self):
        """Revoking a role or removing a permission dynamically revokes access immediately."""
        DepartmentMembership.objects.create(
            user=self.teacher_user,
            department=self.dept_cs,
            is_active=True,
        )
        assignment = assign_role(
            user=self.teacher_user,
            role=self.role_teacher,
            department=self.dept_cs,
        )
        self.assertTrue(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.GRADES_MANAGE,
                department=self.dept_cs,
            )
        )

        # Dynamic permission removal from Role
        remove_permission_from_role(
            role=self.role_teacher,
            permission=self.perm_grades,
        )
        self.assertFalse(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.GRADES_MANAGE,
                department=self.dept_cs,
            )
        )
        # Re-add permission dynamically
        assign_permission_to_role(
            role=self.role_teacher,
            permission=self.perm_grades,
        )
        self.assertTrue(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.GRADES_MANAGE,
                department=self.dept_cs,
            )
        )

        # Revoke role assignment
        revoke_role(
            user=self.teacher_user,
            role=self.role_teacher,
            department=self.dept_cs,
        )
        assignment.refresh_from_db()
        self.assertFalse(assignment.is_active)
        self.assertIsNotNone(assignment.revoked_at)
        self.assertFalse(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.GRADES_MANAGE,
                department=self.dept_cs,
            )
        )

    def test_inactive_user_department_and_membership_checks(self):
        """
        Access is denied if user, department, department membership, role,
        or permission is inactive.
        """
        membership = DepartmentMembership.objects.create(
            user=self.teacher_user,
            department=self.dept_cs,
            is_active=True,
        )
        assign_role(
            user=self.teacher_user,
            role=self.role_scheduler,
            department=self.dept_cs,
        )

        self.assertTrue(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.TIMETABLE_MANAGE,
                department=self.dept_cs,
            )
        )

        # 1. Inactive DepartmentMembership -> denied
        membership.is_active = False
        membership.save(update_fields=["is_active"])
        self.assertFalse(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.TIMETABLE_MANAGE,
                department=self.dept_cs,
            )
        )
        membership.is_active = True
        membership.save(update_fields=["is_active"])

        # 2. Inactive Department -> denied
        self.dept_cs.is_active = False
        self.dept_cs.save(update_fields=["is_active"])
        self.assertFalse(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.TIMETABLE_MANAGE,
                department=self.dept_cs,
            )
        )
        self.dept_cs.is_active = True
        self.dept_cs.save(update_fields=["is_active"])

        # 3. Inactive User -> denied
        self.teacher_user.is_active = False
        self.teacher_user.save(update_fields=["is_active"])
        self.assertFalse(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.TIMETABLE_MANAGE,
                department=self.dept_cs,
            )
        )
        self.teacher_user.is_active = True
        self.teacher_user.save(update_fields=["is_active"])

        # 4. Inactive Role -> denied
        self.role_scheduler.is_active = False
        self.role_scheduler.save(update_fields=["is_active"])
        self.assertFalse(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.TIMETABLE_MANAGE,
                department=self.dept_cs,
            )
        )
        self.role_scheduler.is_active = True
        self.role_scheduler.save(update_fields=["is_active"])

        # 5. Inactive Permission -> denied
        self.perm_timetable.is_active = False
        self.perm_timetable.save(update_fields=["is_active"])
        self.assertFalse(
            user_has_permission(
                self.teacher_user,
                SystemPermissions.TIMETABLE_MANAGE,
                department=self.dept_cs,
            )
        )
        self.perm_timetable.is_active = True
        self.perm_timetable.save(update_fields=["is_active"])

    def test_drf_has_rbac_permission_class(self):
        """Verify HasRBACPermission DRF permission class with department-scoped view."""
        DepartmentMembership.objects.create(
            user=self.teacher_user,
            department=self.dept_cs,
            is_active=True,
        )
        assign_role(
            user=self.teacher_user,
            role=self.role_scheduler,
            department=self.dept_cs,
        )

        perm_check = HasRBACPermission()
        view = DummyTimetableView()

        # Authorized request for CS
        req_cs = self.factory.get("/timetable/?dept=CS")
        req_cs.user = self.teacher_user
        self.assertTrue(perm_check.has_permission(req_cs, view))

        # Unauthorized request for MATH
        req_math = self.factory.get("/timetable/?dept=MATH")
        req_math.user = self.teacher_user
        self.assertFalse(perm_check.has_permission(req_math, view))

    def test_rbac_models_registered_in_admin(self):
        """Verify Role, Permission, RolePermission, and RoleAssignment are registered in Admin."""
        self.assertIn(Permission, admin.site._registry)
        self.assertIn(Role, admin.site._registry)
        self.assertIn(RolePermission, admin.site._registry)
        self.assertIn(RoleAssignment, admin.site._registry)
