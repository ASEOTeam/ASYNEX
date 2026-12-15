from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from apps.access_control.models import Role, SystemPermissions
from apps.access_control.services import ensure_default_permissions
from apps.organization.models import Department, DepartmentMembership

User = get_user_model()


class AccessControlAPITests(APITestCase):
    def setUp(self):
        ensure_default_permissions()
        self.admin_dept = Department.objects.create(
            code="ADMIN", name="Administration"
        )
        self.cs_dept = Department.objects.create(
            code="CS", name="Computer Science"
        )
        self.admin_user = User.objects.create_user(
            login_id="RBAC_ADM_01",
            password="StrongPassword123!",
            user_type=User.UserType.STAFF,
        )
        DepartmentMembership.objects.create(
            user=self.admin_user, department=self.admin_dept, is_active=True
        )
        self.staff_user = User.objects.create_user(
            login_id="RBAC_STF_01",
            password="StrongPassword123!",
            user_type=User.UserType.STAFF,
        )
        DepartmentMembership.objects.create(
            user=self.staff_user, department=self.cs_dept, is_active=True
        )

    def test_rbac_role_assignment_and_anti_self_escalation(self):
        self.client.force_authenticate(user=self.staff_user)
        self.assertEqual(
            self.client.get("/api/v1/access-control/roles/").status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.client.force_authenticate(user=self.admin_user)
        role_res = self.client.post(
            "/api/v1/access-control/roles/",
            {
                "code": "DEPT_PUBLISHER",
                "name": "Department Publisher",
                "scope": Role.Scope.DEPARTMENT,
                "permission_codes": [SystemPermissions.ANNOUNCEMENTS_PUBLISH],
            },
            format="json",
        )
        self.assertEqual(role_res.status_code, status.HTTP_201_CREATED)
        role_id = role_res.data["id"]

        # Self-assignment by non-superuser admin blocked (anti-escalation)
        self_assign = self.client.post(
            "/api/v1/access-control/assignments/",
            {
                "user": str(self.admin_user.id),
                "role": role_id,
                "department": str(self.cs_dept.id),
            },
            format="json",
        )
        self.assertEqual(self_assign.status_code, status.HTTP_403_FORBIDDEN)

        # Department-scoped role without department rejected (400)
        bad_scope = self.client.post(
            "/api/v1/access-control/assignments/",
            {"user": str(self.staff_user.id), "role": role_id},
            format="json",
        )
        self.assertEqual(bad_scope.status_code, status.HTTP_400_BAD_REQUEST)

        # Valid assignment
        assign_res = self.client.post(
            "/api/v1/access-control/assignments/",
            {
                "user": str(self.staff_user.id),
                "role": role_id,
                "department": str(self.cs_dept.id),
            },
            format="json",
        )
        self.assertEqual(assign_res.status_code, status.HTTP_201_CREATED)
        assignment_id = assign_res.data["id"]

        # Inspect effective permissions
        eff = self.client.get(
            f"/api/v1/access-control/users/{self.staff_user.id}/permissions/?department=CS"
        )
        self.assertEqual(eff.status_code, status.HTTP_200_OK)
        self.assertIn(SystemPermissions.ANNOUNCEMENTS_PUBLISH, eff.data["permissions"])

        # Revoke assignment
        revoke_res = self.client.delete(
            f"/api/v1/access-control/assignments/{assignment_id}/"
        )
        self.assertEqual(revoke_res.status_code, status.HTTP_204_NO_CONTENT)
