from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from apps.organization.models import Department, DepartmentMembership

User = get_user_model()


class OrganizationAPITests(APITestCase):
    def setUp(self):
        self.admin_dept = Department.objects.create(
            code="ADMIN", name="Administration"
        )
        self.admin_user = User.objects.create_user(
            login_id="ORG_ADM_01",
            password="StrongPassword123!",
            user_type=User.UserType.STAFF,
        )
        DepartmentMembership.objects.create(
            user=self.admin_user, department=self.admin_dept, is_active=True
        )
        self.staff_user = User.objects.create_user(
            login_id="ORG_STF_01",
            password="StrongPassword123!",
            user_type=User.UserType.STAFF,
        )
        self.student_user = User.objects.create_user(
            login_id="ORG_STU_01",
            password="StrongPassword123!",
            user_type=User.UserType.STUDENT,
        )

    def test_non_admin_denied(self):
        self.assertEqual(
            self.client.get("/api/v1/organization/departments/").status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.client.force_authenticate(user=self.staff_user)
        self.assertEqual(
            self.client.get("/api/v1/organization/departments/").status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_department_and_membership_lifecycle(self):
        self.client.force_authenticate(user=self.admin_user)

        create_dept = self.client.post(
            "/api/v1/organization/departments/",
            {"code": "cs", "name": "Computer Science"},
            format="json",
        )
        self.assertEqual(create_dept.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_dept.data["code"], "CS")
        dept_id = create_dept.data["id"]

        # Duplicate department code rejected
        dup_dept = self.client.post(
            "/api/v1/organization/departments/",
            {"code": "CS", "name": "Duplicate"},
            format="json",
        )
        self.assertEqual(dup_dept.status_code, status.HTTP_400_BAD_REQUEST)

        # Assign staff user
        assign = self.client.post(
            "/api/v1/organization/memberships/",
            {"user": str(self.staff_user.id), "department": dept_id},
            format="json",
        )
        self.assertEqual(assign.status_code, status.HTTP_201_CREATED)
        membership_id = assign.data["id"]

        # Duplicate active membership rejected
        dup_assign = self.client.post(
            "/api/v1/organization/memberships/",
            {"user": str(self.staff_user.id), "department": dept_id},
            format="json",
        )
        self.assertEqual(dup_assign.status_code, status.HTTP_400_BAD_REQUEST)

        # Student membership rejected
        stu_assign = self.client.post(
            "/api/v1/organization/memberships/",
            {"user": str(self.student_user.id), "department": dept_id},
            format="json",
        )
        self.assertEqual(stu_assign.status_code, status.HTTP_400_BAD_REQUEST)

        # Deactivate membership
        delete_res = self.client.delete(
            f"/api/v1/organization/memberships/{membership_id}/"
        )
        self.assertEqual(delete_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            DepartmentMembership.objects.get(pk=membership_id).is_active
        )
