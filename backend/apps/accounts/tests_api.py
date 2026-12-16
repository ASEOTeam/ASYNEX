from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from apps.organization.models import Department, DepartmentMembership

User = get_user_model()


class AdminUserManagementAPITests(APITestCase):
    def setUp(self):
        self.admin_dept = Department.objects.create(
            code="ADMIN", name="Administration"
        )
        self.it_dept = Department.objects.create(code="IT", name="IT Department")

        self.admin_user = User.objects.create_user(
            login_id="ADM_01",
            password="StrongPassword123!",
            user_type=User.UserType.STAFF,
        )
        DepartmentMembership.objects.create(
            user=self.admin_user, department=self.admin_dept, is_active=True
        )

        self.staff_user = User.objects.create_user(
            login_id="STF_01",
            password="StrongPassword123!",
            user_type=User.UserType.STAFF,
            first_name="Ali",
            last_name="Valiev",
        )
        DepartmentMembership.objects.create(
            user=self.staff_user, department=self.it_dept, is_active=True
        )

        self.teacher_user = User.objects.create_user(
            login_id="TCH_01",
            password="StrongPassword123!",
            user_type=User.UserType.TEACHER,
            first_name="Dilnoza",
            last_name="Karimova",
        )
        self.student_user = User.objects.create_user(
            login_id="STU_01",
            password="StrongPassword123!",
            user_type=User.UserType.STUDENT,
        )

    def test_requires_admin_permission(self):
        res = self.client.get("/api/v1/accounts/users/")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

        for user in (self.staff_user, self.teacher_user, self.student_user):
            self.client.force_authenticate(user=user)
            res = self.client.get("/api/v1/accounts/users/")
            self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_list_filter_and_search_users(self):
        self.client.force_authenticate(user=self.admin_user)

        res = self.client.get("/api/v1/accounts/users/?user_type=teacher")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["login_id"], "TCH_01")

        res = self.client.get("/api/v1/accounts/users/?department=IT&search=Ali")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["login_id"], "STF_01")

    def test_admin_can_create_staff_and_teacher_with_departments(self):
        self.client.force_authenticate(user=self.admin_user)

        res = self.client.post(
            "/api/v1/accounts/users/",
            {
                "login_id": "NEW_TCH_01",
                "password": "StrongPassword123!",
                "user_type": "teacher",
                "first_name": "Bekzod",
                "last_name": "Toshmatov",
                "email": "bekzod@asynex.local",
                "department_ids": [str(self.it_dept.id)],
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["web_role"], "teacher")
        self.assertNotIn("password", res.data)
        self.assertEqual(len(res.data["memberships"]), 1)

        # Duplicate login_id rejected
        dup = self.client.post(
            "/api/v1/accounts/users/",
            {
                "login_id": "NEW_TCH_01",
                "password": "StrongPassword123!",
                "user_type": "staff",
            },
            format="json",
        )
        self.assertEqual(dup.status_code, status.HTTP_400_BAD_REQUEST)

        # Student creation rejected here (must use students/provision/)
        stu = self.client.post(
            "/api/v1/accounts/users/",
            {
                "login_id": "NEW_STU_99",
                "password": "StrongPassword123!",
                "user_type": "student",
            },
            format="json",
        )
        self.assertEqual(stu.status_code, status.HTTP_400_BAD_REQUEST)

    def test_admin_update_and_anti_privilege_escalation(self):
        self.client.force_authenticate(user=self.admin_user)

        # Cannot escalate is_superuser/is_staff
        esc = self.client.patch(
            f"/api/v1/accounts/users/{self.staff_user.id}/",
            {"is_superuser": True},
            format="json",
        )
        self.assertEqual(esc.status_code, status.HTTP_403_FORBIDDEN)

        # Cannot self-deactivate
        self_deact = self.client.post(
            f"/api/v1/accounts/users/{self.admin_user.id}/deactivate/"
        )
        self.assertEqual(self_deact.status_code, status.HTTP_400_BAD_REQUEST)

        # Deactivate and reactivate staff user
        deact = self.client.post(
            f"/api/v1/accounts/users/{self.staff_user.id}/deactivate/"
        )
        self.assertEqual(deact.status_code, status.HTTP_200_OK)
        self.assertFalse(deact.data["is_active"])

        act = self.client.post(
            f"/api/v1/accounts/users/{self.staff_user.id}/activate/"
        )
        self.assertEqual(act.status_code, status.HTTP_200_OK)
        self.assertTrue(act.data["is_active"])
