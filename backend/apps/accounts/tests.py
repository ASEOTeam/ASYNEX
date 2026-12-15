import uuid
from datetime import timedelta
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from apps.accounts.models import ActivationCode
from apps.accounts.permissions import IT_STAFF_GROUP_NAME
from apps.organization.models import Department, DepartmentMembership

User = get_user_model()


class CustomUserModelTests(TestCase):
    """
    Test suite for the custom ASYNEX User model and UserManager.
    Covers UUID primary key, unique institutional login_id, optional email,
    password hashing, account types (student, teacher, staff), and superuser creation.
    """

    def test_create_student_user_defaults(self):
        """Test creating a standard user defaults to active student with UUID PK."""
        user = User.objects.create_user(
            login_id="STU2026001",
            password="SecurePassword123!",
        )

        self.assertIsInstance(user.id, uuid.UUID)
        self.assertEqual(user.login_id, "STU2026001")
        self.assertIsNone(user.email)
        self.assertEqual(user.user_type, User.UserType.STUDENT)
        self.assertTrue(user.is_student)
        self.assertFalse(user.is_teacher)
        self.assertFalse(user.is_admin_staff)
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertIsNotNone(user.created_at)
        self.assertIsNotNone(user.updated_at)
        self.assertEqual(str(user), "STU2026001")

    def test_create_teacher_and_staff_users_with_email(self):
        """Test creating teacher and administrative staff accounts through the same User model."""
        teacher = User.objects.create_user(
            login_id="TCH1001",
            password="TeacherPassword123!",
            email="Teacher.One@ASYNEX.UZ",
            first_name="Alisher",
            last_name="Navoiy",
            user_type=User.UserType.TEACHER,
        )
        staff = User.objects.create_user(
            login_id="STF5001",
            password="StaffPassword123!",
            first_name="Bobur",
            last_name="Mirzo",
            user_type=User.UserType.STAFF,
        )

        self.assertTrue(teacher.is_teacher)
        self.assertEqual(teacher.email, "Teacher.One@asynex.uz")
        self.assertEqual(teacher.get_full_name(), "Alisher Navoiy")
        self.assertEqual(teacher.get_short_name(), "Alisher")
        self.assertEqual(str(teacher), "TCH1001 (Alisher Navoiy)")

        self.assertTrue(staff.is_admin_staff)
        self.assertIsNone(staff.email)
        self.assertEqual(staff.get_full_name(), "Bobur Mirzo")

    def test_unique_login_id_constraint(self):
        """Test that duplicate institutional login_id raises IntegrityError."""
        User.objects.create_user(
            login_id="STU2026999",
            password="Password123!",
        )
        with self.assertRaises(IntegrityError):
            User.objects.create_user(
                login_id="STU2026999",
                password="AnotherPassword123!",
            )

    def test_create_user_without_login_id_raises_value_error(self):
        """Test that empty or missing login_id raises ValueError."""
        with self.assertRaises(ValueError):
            User.objects.create_user(login_id="", password="Password123!")

        with self.assertRaises(ValueError):
            User.objects.create_user(login_id="   ", password="Password123!")

        with self.assertRaises(ValueError):
            User.objects.create_user(login_id=None, password="Password123!")

    def test_password_hashing(self):
        """
        Test that passwords are hashed with Django's password hasher and never
        stored in plain text.
        """
        raw_password = "MySecretUniversityPassword!2026"
        user = User.objects.create_user(
            login_id="STU2026777",
            password=raw_password,
        )

        self.assertNotEqual(user.password, raw_password)
        self.assertTrue(user.password.startswith("pbkdf2_sha256$"))
        self.assertTrue(user.check_password(raw_password))
        self.assertFalse(user.check_password("WrongPassword!"))

    def test_create_superuser(self):
        """Test creating a superuser sets staff, superuser, active flags, and staff account type."""
        admin_user = User.objects.create_superuser(
            login_id="ADMIN001",
            password="SuperAdminPassword123!",
            email="admin@asynex.uz",
        )

        self.assertIsInstance(admin_user.id, uuid.UUID)
        self.assertEqual(admin_user.login_id, "ADMIN001")
        self.assertEqual(admin_user.email, "admin@asynex.uz")
        self.assertEqual(admin_user.user_type, User.UserType.STAFF)
        self.assertTrue(admin_user.is_active)
        self.assertTrue(admin_user.is_staff)
        self.assertTrue(admin_user.is_superuser)
        self.assertTrue(admin_user.check_password("SuperAdminPassword123!"))

    def test_create_superuser_invalid_flags_raises_value_error(self):
        """
        Test superuser creation fails if is_staff=False, is_superuser=False,
        or password is missing.
        """
        with self.assertRaises(ValueError):
            User.objects.create_superuser(
                login_id="ADMIN002",
                password="Password123!",
                is_staff=False,
            )

        with self.assertRaises(ValueError):
            User.objects.create_superuser(
                login_id="ADMIN003",
                password="Password123!",
                is_superuser=False,
            )

        with self.assertRaises(ValueError):
            User.objects.create_superuser(
                login_id="ADMIN004",
                password="",
            )

    def test_user_model_registered_in_admin(self):
        """Verify that the custom User model is registered in Django Admin."""
        self.assertIn(User, admin.site._registry)


class StudentActivationWorkflowTests(APITestCase):
    """
    Test suite for TASK 03: Student Account Provisioning and Activation.
    Covers IT staff authorization, hashed activation code storage, successful
    student activation, code expiration, reuse prevention, brute-force attempt
    limits, and Django password validation.
    """

    def setUp(self):
        self.provision_url = reverse("accounts:student-provision")
        self.activate_url = reverse("accounts:student-activate")

        self.it_group, _ = Group.objects.get_or_create(name=IT_STAFF_GROUP_NAME)
        self.it_staff_user = User.objects.create_user(
            login_id="IT_STAFF_01",
            password="ITStaffPass!2026",
            user_type=User.UserType.STAFF,
            is_staff=True,
        )
        self.it_staff_user.groups.add(self.it_group)

    def test_it_staff_provisions_student_and_hashes_activation_code(self):
        """
        Authorized IT staff creates an inactive student account and DB stores
        only a hashed code.
        """
        self.client.force_authenticate(user=self.it_staff_user)
        response = self.client.post(
            self.provision_url,
            {
                "login_id": "STU2026101",
                "first_name": "Dilshod",
                "last_name": "Rahimov",
                "email": "dilshod@asynex.uz",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        raw_code = response.data["activation_code"]
        self.assertEqual(len(raw_code), 10)
        self.assertFalse(response.data["is_active"])
        self.assertEqual(response.data["user_type"], User.UserType.STUDENT)

        student = User.objects.get(login_id="STU2026101")
        self.assertFalse(student.is_active)
        self.assertFalse(student.has_usable_password())

        code_record = ActivationCode.objects.get(user=student)
        self.assertNotEqual(code_record.code_hash, raw_code)
        self.assertTrue(code_record.code_hash.startswith("pbkdf2_sha256$"))
        self.assertTrue(code_record.verify_code(raw_code))
        self.assertEqual(code_record.issued_by, self.it_staff_user)

    def test_student_activates_account_successfully(self):
        """
        Student submits valid login_id, activation_code, and strong password
        to activate account.
        """
        self.client.force_authenticate(user=self.it_staff_user)
        prov_res = self.client.post(
            self.provision_url,
            {"login_id": "STU2026102"},
            format="json",
        )
        raw_code = prov_res.data["activation_code"]

        # Unauthenticated student activates account
        self.client.force_authenticate(user=None)
        act_res = self.client.post(
            self.activate_url,
            {
                "login_id": "STU2026102",
                "activation_code": raw_code,
                "new_password": "StrongStudentPass!2026",
            },
            format="json",
        )

        self.assertEqual(act_res.status_code, status.HTTP_200_OK)
        self.assertEqual(act_res.data["status"], "activated")
        self.assertTrue(act_res.data["is_active"])

        student = User.objects.get(login_id="STU2026102")
        self.assertTrue(student.is_active)
        self.assertTrue(student.check_password("StrongStudentPass!2026"))

        code_record = ActivationCode.objects.get(user=student)
        self.assertTrue(code_record.is_used)
        self.assertTrue(code_record.is_invalidated)
        self.assertIsNotNone(code_record.used_at)

    def test_expired_activation_code_is_rejected(self):
        """Expired activation code cannot be used and gets marked invalidated."""
        self.client.force_authenticate(user=self.it_staff_user)
        prov_res = self.client.post(
            self.provision_url,
            {"login_id": "STU2026103"},
            format="json",
        )
        raw_code = prov_res.data["activation_code"]

        student = User.objects.get(login_id="STU2026103")
        code_record = ActivationCode.objects.get(user=student)
        code_record.expires_at = timezone.now() - timedelta(hours=1)
        code_record.save(update_fields=["expires_at"])

        self.client.force_authenticate(user=None)
        act_res = self.client.post(
            self.activate_url,
            {
                "login_id": "STU2026103",
                "activation_code": raw_code,
                "new_password": "StrongStudentPass!2026",
            },
            format="json",
        )

        self.assertEqual(act_res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("expired", str(act_res.data).lower())

        student.refresh_from_db()
        code_record.refresh_from_db()
        self.assertFalse(student.is_active)
        self.assertTrue(code_record.is_invalidated)

    def test_activation_code_reuse_is_prevented(self):
        """A single-use activation code cannot be reused after activation."""
        self.client.force_authenticate(user=self.it_staff_user)
        prov_res = self.client.post(
            self.provision_url,
            {"login_id": "STU2026104"},
            format="json",
        )
        raw_code = prov_res.data["activation_code"]

        self.client.force_authenticate(user=None)
        first_res = self.client.post(
            self.activate_url,
            {
                "login_id": "STU2026104",
                "activation_code": raw_code,
                "new_password": "FirstStrongPassword!2026",
            },
            format="json",
        )
        self.assertEqual(first_res.status_code, status.HTTP_200_OK)

        # Second attempt with the same activation code must fail
        second_res = self.client.post(
            self.activate_url,
            {
                "login_id": "STU2026104",
                "activation_code": raw_code,
                "new_password": "SecondAttemptPassword!2026",
            },
            format="json",
        )
        self.assertEqual(second_res.status_code, status.HTTP_400_BAD_REQUEST)

        # Even if user is_active is set to False, the used code itself is rejected
        student = User.objects.get(login_id="STU2026104")
        student.is_active = False
        student.save(update_fields=["is_active"])

        third_res = self.client.post(
            self.activate_url,
            {
                "login_id": "STU2026104",
                "activation_code": raw_code,
                "new_password": "ThirdAttemptPassword!2026",
            },
            format="json",
        )
        self.assertEqual(third_res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("already been used", str(third_res.data).lower())
        student.refresh_from_db()
        self.assertTrue(student.check_password("FirstStrongPassword!2026"))

    def test_invalid_code_increments_failed_attempts_and_locks_code(self):
        """
        Submitting wrong codes increments failed_attempts and permanently locks
        the code after max_attempts.
        """
        self.client.force_authenticate(user=self.it_staff_user)
        prov_res = self.client.post(
            self.provision_url,
            {"login_id": "STU2026105"},
            format="json",
        )
        raw_code = prov_res.data["activation_code"]
        student = User.objects.get(login_id="STU2026105")
        code_record = ActivationCode.objects.get(user=student)

        self.client.force_authenticate(user=None)
        for attempt in range(1, code_record.max_attempts + 1):
            bad_res = self.client.post(
                self.activate_url,
                {
                    "login_id": "STU2026105",
                    "activation_code": "WRONGCODE9",
                    "new_password": "StrongStudentPass!2026",
                },
                format="json",
            )
            self.assertEqual(bad_res.status_code, status.HTTP_400_BAD_REQUEST)
            code_record.refresh_from_db()
            self.assertEqual(code_record.failed_attempts, attempt)

        self.assertTrue(code_record.is_locked)
        self.assertTrue(code_record.is_invalidated)

        # Now even the valid code must be rejected because the code is locked
        locked_res = self.client.post(
            self.activate_url,
            {
                "login_id": "STU2026105",
                "activation_code": raw_code,
                "new_password": "StrongStudentPass!2026",
            },
            format="json",
        )
        self.assertEqual(locked_res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("locked", str(locked_res.data).lower())
        student.refresh_from_db()
        self.assertFalse(student.is_active)

    def test_weak_password_rejected_without_consuming_code(self):
        """Weak passwords fail Django password validation without consuming the activation code."""
        self.client.force_authenticate(user=self.it_staff_user)
        prov_res = self.client.post(
            self.provision_url,
            {"login_id": "STU2026106"},
            format="json",
        )
        raw_code = prov_res.data["activation_code"]

        self.client.force_authenticate(user=None)
        weak_res = self.client.post(
            self.activate_url,
            {
                "login_id": "STU2026106",
                "activation_code": raw_code,
                "new_password": "12345",
            },
            format="json",
        )
        self.assertEqual(weak_res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("new_password", weak_res.data)

        # Student can immediately retry with the same activation code and a strong password
        strong_res = self.client.post(
            self.activate_url,
            {
                "login_id": "STU2026106",
                "activation_code": raw_code,
                "new_password": "ValidUniversityPass!2026",
            },
            format="json",
        )
        self.assertEqual(strong_res.status_code, status.HTTP_200_OK)

    def test_only_authorized_it_staff_group_can_provision_students(self):
        """Verify that unauthenticated users, students, teachers, and non-IT staff are forbidden."""
        # 1. Unauthenticated user
        self.client.force_authenticate(user=None)
        unauth_res = self.client.post(self.provision_url, {"login_id": "STU2026201"}, format="json")
        self.assertIn(
            unauth_res.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )

        # 2. Student user
        student_user = User.objects.create_user(
            login_id="STU_EXISTING",
            password="StudentPass!2026",
            user_type=User.UserType.STUDENT,
        )
        self.client.force_authenticate(user=student_user)
        stu_res = self.client.post(self.provision_url, {"login_id": "STU2026202"}, format="json")
        self.assertEqual(stu_res.status_code, status.HTTP_403_FORBIDDEN)

        # 3. Teacher user
        teacher_user = User.objects.create_user(
            login_id="TCH_EXISTING",
            password="TeacherPass!2026",
            user_type=User.UserType.TEACHER,
        )
        self.client.force_authenticate(user=teacher_user)
        tch_res = self.client.post(self.provision_url, {"login_id": "STU2026203"}, format="json")
        self.assertEqual(tch_res.status_code, status.HTTP_403_FORBIDDEN)

        # 4. Administrative staff user NOT in IT_Staff group (user_type != permission!)
        regular_staff = User.objects.create_user(
            login_id="HR_STAFF_01",
            password="HRStaffPass!2026",
            user_type=User.UserType.STAFF,
            is_staff=True,
        )
        self.client.force_authenticate(user=regular_staff)
        staff_res = self.client.post(self.provision_url, {"login_id": "STU2026204"}, format="json")
        self.assertEqual(staff_res.status_code, status.HTTP_403_FORBIDDEN)


class JWTAuthenticationWorkflowTests(APITestCase):
    """
    Test suite for TASK 04: JWT Authentication (Login, Refresh, Logout, Me, Rate Limiting).
    """

    def setUp(self):
        cache.clear()
        self.login_url = reverse("auth:login")
        self.refresh_url = reverse("auth:refresh")
        self.logout_url = reverse("auth:logout")
        self.me_url = reverse("auth:me")

        self.active_user = User.objects.create_user(
            login_id="STU2026500",
            password="ValidStudentPassword!2026",
            first_name="Javohir",
            last_name="Tursunov",
            email="javohir@asynex.uz",
            user_type=User.UserType.STUDENT,
            is_active=True,
        )
        self.inactive_user = User.objects.create_user(
            login_id="STU2026501",
            password="ValidStudentPassword!2026",
            user_type=User.UserType.STUDENT,
            is_active=False,
        )

    def tearDown(self):
        cache.clear()

    def test_login_success_with_valid_credentials(self):
        """Active user logs in with login_id and password and receives access & refresh tokens."""
        response = self.client.post(
            self.login_url,
            {
                "login_id": "STU2026500",
                "password": "ValidStudentPassword!2026",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertIn("user", response.data)
        self.assertEqual(response.data["user"]["login_id"], "STU2026500")
        self.assertEqual(response.data["user"]["user_type"], User.UserType.STUDENT)

    def test_login_rejects_invalid_credentials(self):
        """Wrong password or unknown login_id returns HTTP 401 Unauthorized."""
        wrong_pass_res = self.client.post(
            self.login_url,
            {
                "login_id": "STU2026500",
                "password": "WrongPassword!999",
            },
            format="json",
        )
        self.assertEqual(wrong_pass_res.status_code, status.HTTP_401_UNAUTHORIZED)

        unknown_user_res = self.client.post(
            self.login_url,
            {
                "login_id": "NON_EXISTENT_ID",
                "password": "ValidStudentPassword!2026",
            },
            format="json",
        )
        self.assertEqual(unknown_user_res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_rejects_inactive_account(self):
        """Inactive or unactivated user cannot obtain JWT tokens."""
        response = self.client.post(
            self.login_url,
            {
                "login_id": "STU2026501",
                "password": "ValidStudentPassword!2026",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("inactive", str(response.data).lower())

    def test_me_endpoint_for_authenticated_and_unauthenticated_requests(self):
        """
        GET /api/v1/auth/me/ returns current user profile with valid JWT
        and rejects unauthenticated or inactive users.
        """
        # 1. Unauthenticated request is rejected
        unauth_res = self.client.get(self.me_url)
        self.assertEqual(unauth_res.status_code, status.HTTP_401_UNAUTHORIZED)

        # 2. Authenticate with JWT access token
        login_res = self.client.post(
            self.login_url,
            {
                "login_id": "STU2026500",
                "password": "ValidStudentPassword!2026",
            },
            format="json",
        )
        access_token = login_res.data["access"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
        me_res = self.client.get(self.me_url)
        self.assertEqual(me_res.status_code, status.HTTP_200_OK)
        self.assertEqual(me_res.data["id"], str(self.active_user.id))
        self.assertEqual(me_res.data["login_id"], "STU2026500")
        self.assertEqual(me_res.data["email"], "javohir@asynex.uz")
        self.assertEqual(me_res.data["first_name"], "Javohir")
        self.assertEqual(me_res.data["last_name"], "Tursunov")
        self.assertEqual(me_res.data["user_type"], User.UserType.STUDENT)

        # 3. If user becomes inactive, existing access token is rejected
        self.active_user.is_active = False
        self.active_user.save(update_fields=["is_active"])
        inactive_me_res = self.client.get(self.me_url)
        self.assertEqual(inactive_me_res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_refresh_rotates_and_blacklists_old_refresh_token(self):
        """POST /api/v1/auth/refresh/ issues new tokens and blacklists the old refresh token."""
        login_res = self.client.post(
            self.login_url,
            {
                "login_id": "STU2026500",
                "password": "ValidStudentPassword!2026",
            },
            format="json",
        )
        initial_refresh = login_res.data["refresh"]

        refresh_res = self.client.post(
            self.refresh_url,
            {"refresh": initial_refresh},
            format="json",
        )
        self.assertEqual(refresh_res.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh_res.data)
        self.assertIn("refresh", refresh_res.data)
        self.assertNotEqual(refresh_res.data["refresh"], initial_refresh)

        # Reusing the old rotated refresh token must fail
        reuse_res = self.client.post(
            self.refresh_url,
            {"refresh": initial_refresh},
            format="json",
        )
        self.assertEqual(reuse_res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_logout_blacklists_refresh_token(self):
        """
        POST /api/v1/auth/logout/ blacklists the refresh token so it can no
        longer be refreshed.
        """
        login_res = self.client.post(
            self.login_url,
            {
                "login_id": "STU2026500",
                "password": "ValidStudentPassword!2026",
            },
            format="json",
        )
        access_token = login_res.data["access"]
        refresh_token = login_res.data["refresh"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
        logout_res = self.client.post(
            self.logout_url,
            {"refresh": refresh_token},
            format="json",
        )
        self.assertEqual(logout_res.status_code, status.HTTP_200_OK)
        self.assertEqual(logout_res.data["status"], "logged_out")

        # Attempting to refresh with the blacklisted token must fail with 401
        self.client.credentials()
        refresh_res = self.client.post(
            self.refresh_url,
            {"refresh": refresh_token},
            format="json",
        )
        self.assertEqual(refresh_res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_rate_limiting_blocks_excessive_attempts(self):
        """Exceeding the configured login rate limit (5/min) returns HTTP 429 Too Many Requests."""
        for _ in range(5):
            res = self.client.post(
                self.login_url,
                {"login_id": "STU2026500", "password": "WrongPassword!"},
                format="json",
            )
            self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

        throttled_res = self.client.post(
            self.login_url,
            {"login_id": "STU2026500", "password": "ValidStudentPassword!2026"},
            format="json",
        )
        self.assertEqual(
            throttled_res.status_code,
            status.HTTP_429_TOO_MANY_REQUESTS,
        )


class WebRoleAndMembershipsTests(APITestCase):
    """
    Tests for `web_role` and `memberships` returned in
    `POST /api/v1/auth/login/` and `GET /api/v1/auth/me/`.
    """

    def setUp(self):
        cache.clear()
        self.login_url = reverse("auth:login")
        self.me_url = reverse("auth:me")
        self.password = "ValidRolePassword!2026"

        self.admin_dept = Department.objects.create(
            code="ADMIN",
            name="University Administration",
            is_active=True,
        )
        self.it_dept = Department.objects.create(
            code="IT",
            name="Information Technology",
            is_active=True,
        )
        self.inactive_admin_dept = Department.objects.create(
            code="LEGACY_ADMIN",
            name="Administration",
            is_active=True,
        )

        self.student = User.objects.create_user(
            login_id="STU_ROLE_01",
            password=self.password,
            user_type=User.UserType.STUDENT,
            is_active=True,
        )
        self.teacher = User.objects.create_user(
            login_id="TCH_ROLE_01",
            password=self.password,
            user_type=User.UserType.TEACHER,
            is_active=True,
        )
        self.it_staff = User.objects.create_user(
            login_id="STF_IT_ROLE_01",
            password=self.password,
            user_type=User.UserType.STAFF,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=self.it_staff,
            department=self.it_dept,
            is_active=True,
        )

        self.admin_staff = User.objects.create_user(
            login_id="STF_ADM_ROLE_01",
            password=self.password,
            user_type=User.UserType.STAFF,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=self.admin_staff,
            department=self.admin_dept,
            is_active=True,
        )

        # Teacher who also has active membership in ADMIN -> priority admin > staff > teacher
        self.admin_teacher = User.objects.create_user(
            login_id="TCH_ADM_ROLE_01",
            password=self.password,
            user_type=User.UserType.TEACHER,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=self.admin_teacher,
            department=self.admin_dept,
            is_active=True,
        )

        # Staff in a department named "Administration" with code="LEGACY_ADMIN" -> "staff"
        self.name_only_staff = User.objects.create_user(
            login_id="STF_NAME_ONLY_01",
            password=self.password,
            user_type=User.UserType.STAFF,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=self.name_only_staff,
            department=self.inactive_admin_dept,
            is_active=True,
        )

    def _login_and_me(self, login_id: str) -> tuple[dict, dict]:
        login_res = self.client.post(
            self.login_url,
            {"login_id": login_id, "password": self.password},
            format="json",
        )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")
        me_res = self.client.get(self.me_url)
        self.assertEqual(me_res.status_code, status.HTTP_200_OK)
        self.client.credentials()
        return login_res.data["user"], me_res.data

    def test_student_returns_null_web_role(self):
        login_user, me_user = self._login_and_me("STU_ROLE_01")
        self.assertIsNone(login_user["web_role"])
        self.assertIsNone(me_user["web_role"])
        self.assertEqual(me_user["memberships"], [])

    def test_teacher_returns_teacher_web_role(self):
        login_user, me_user = self._login_and_me("TCH_ROLE_01")
        self.assertEqual(login_user["web_role"], "teacher")
        self.assertEqual(me_user["web_role"], "teacher")

    def test_non_admin_staff_returns_staff_and_memberships(self):
        login_user, me_user = self._login_and_me("STF_IT_ROLE_01")
        self.assertEqual(login_user["web_role"], "staff")
        self.assertEqual(me_user["web_role"], "staff")
        self.assertEqual(
            me_user["memberships"],
            [
                {
                    "department_id": str(self.it_dept.id),
                    "department_code": "IT",
                    "department_name": "Information Technology",
                }
            ],
        )

    def test_admin_department_staff_returns_admin_web_role(self):
        login_user, me_user = self._login_and_me("STF_ADM_ROLE_01")
        self.assertEqual(login_user["web_role"], "admin")
        self.assertEqual(me_user["web_role"], "admin")

    def test_admin_priority_over_teacher(self):
        login_user, me_user = self._login_and_me("TCH_ADM_ROLE_01")
        self.assertEqual(login_user["web_role"], "admin")
        self.assertEqual(me_user["web_role"], "admin")

    def test_department_checked_by_code_not_name(self):
        _, me_user = self._login_and_me("STF_NAME_ONLY_01")
        self.assertEqual(me_user["web_role"], "staff")

    def test_inactive_admin_membership_does_not_grant_admin(self):
        DepartmentMembership.objects.filter(user=self.admin_staff).update(is_active=False)
        _, me_user = self._login_and_me("STF_ADM_ROLE_01")
        self.assertEqual(me_user["web_role"], "staff")
        self.assertEqual(me_user["memberships"], [])


class StudentActivationReissueTests(APITestCase):
    """
    Tests for `POST /api/v1/accounts/students/reissue-activation/`.
    """

    def setUp(self):
        cache.clear()
        self.provision_url = reverse("accounts:student-provision")
        self.reissue_url = reverse("accounts:student-reissue-activation")
        self.activate_url = reverse("accounts:student-activate")
        self.login_url = reverse("auth:login")

        self.it_group, _ = Group.objects.get_or_create(name=IT_STAFF_GROUP_NAME)
        self.it_staff = User.objects.create_user(
            login_id="IT_REISSUE_01",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            is_active=True,
        )
        self.it_staff.groups.add(self.it_group)

        self.regular_staff = User.objects.create_user(
            login_id="REG_STAFF_REISSUE_01",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            is_active=True,
        )
        self.superuser = User.objects.create_superuser(
            login_id="SUPER_REISSUE_01",
            password="SuperPassword123!",
            user_type=User.UserType.STAFF,
        )
        self.active_student = User.objects.create_user(
            login_id="STU_ACTIVE_REISSUE_01",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            is_active=True,
        )

    def _provision_inactive_student(self, login_id="STU_REISSUE_01"):
        self.client.force_authenticate(user=self.it_staff)
        res = self.client.post(
            self.provision_url,
            {
                "login_id": login_id,
                "first_name": "Test",
                "last_name": "Student",
                "email": "reissue@asynex.uz",
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        return res.data

    def test_reissue_for_existing_inactive_student_and_activate(self):
        prov = self._provision_inactive_student("STU_REISSUE_01")
        old_code = prov["activation_code"]
        user_id = prov["user_id"]

        self.client.force_authenticate(user=self.it_staff)
        res = self.client.post(
            self.reissue_url,
            {"login_id": "STU_REISSUE_01"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["user_id"], user_id)
        self.assertEqual(res.data["login_id"], "STU_REISSUE_01")
        self.assertFalse(res.data["is_active"])
        new_code = res.data["activation_code"]
        self.assertNotEqual(new_code, old_code)
        self.assertEqual(len(new_code), 10)
        self.assertIn("expires_at", res.data)

        # Only one non-invalidated code should remain, and stored hashed
        codes = ActivationCode.objects.filter(user_id=user_id)
        self.assertEqual(codes.count(), 2)
        self.assertEqual(codes.filter(is_invalidated=False).count(), 1)
        latest = codes.order_by("-created_at").first()
        self.assertNotEqual(latest.code_hash, new_code)

        # Old code must NOT activate the student
        self.client.force_authenticate(user=None)
        old_act = self.client.post(
            self.activate_url,
            {
                "login_id": "STU_REISSUE_01",
                "activation_code": old_code,
                "new_password": "StrongStudentPass!2026",
            },
            format="json",
        )
        self.assertEqual(old_act.status_code, status.HTTP_400_BAD_REQUEST)

        # New code activates the existing student and preserves user_id
        new_act = self.client.post(
            self.activate_url,
            {
                "login_id": "STU_REISSUE_01",
                "activation_code": new_code,
                "new_password": "StrongStudentPass!2026",
            },
            format="json",
        )
        self.assertEqual(new_act.status_code, status.HTTP_200_OK)
        self.assertTrue(new_act.data["is_active"])
        self.assertEqual(User.objects.filter(login_id="STU_REISSUE_01").count(), 1)

        login_res = self.client.post(
            self.login_url,
            {"login_id": "STU_REISSUE_01", "password": "StrongStudentPass!2026"},
            format="json",
        )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        self.assertEqual(login_res.data["user"]["id"], user_id)

    def test_reissue_replaces_expired_and_locked_codes(self):
        prov = self._provision_inactive_student("STU_EXPIRED_01")
        code_obj = ActivationCode.objects.get(user_id=prov["user_id"])
        code_obj.expires_at = timezone.now() - timedelta(hours=1)
        code_obj.failed_attempts = 5
        code_obj.is_invalidated = True
        code_obj.save()

        self.client.force_authenticate(user=self.it_staff)
        res = self.client.post(
            self.reissue_url,
            {"login_id": "STU_EXPIRED_01"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        new_code = res.data["activation_code"]

        self.client.force_authenticate(user=None)
        act_res = self.client.post(
            self.activate_url,
            {
                "login_id": "STU_EXPIRED_01",
                "activation_code": new_code,
                "new_password": "StrongStudentPass!2026",
            },
            format="json",
        )
        self.assertEqual(act_res.status_code, status.HTTP_200_OK)

    def test_reissue_rejects_already_activated_and_nonexistent_students(self):
        self.client.force_authenticate(user=self.it_staff)

        active_res = self.client.post(
            self.reissue_url,
            {"login_id": "STU_ACTIVE_REISSUE_01"},
            format="json",
        )
        self.assertEqual(active_res.status_code, status.HTTP_400_BAD_REQUEST)

        missing_res = self.client.post(
            self.reissue_url,
            {"login_id": "NONEXISTENT_STU_999"},
            format="json",
        )
        self.assertEqual(missing_res.status_code, status.HTTP_404_NOT_FOUND)

    def test_reissue_permissions_enforced(self):
        self._provision_inactive_student("STU_PERM_01")

        # Unauthenticated -> 401
        self.client.force_authenticate(user=None)
        unauth_res = self.client.post(
            self.reissue_url,
            {"login_id": "STU_PERM_01"},
            format="json",
        )
        self.assertEqual(unauth_res.status_code, status.HTTP_401_UNAUTHORIZED)

        # Student -> 403
        self.client.force_authenticate(user=self.active_student)
        stu_res = self.client.post(
            self.reissue_url,
            {"login_id": "STU_PERM_01"},
            format="json",
        )
        self.assertEqual(stu_res.status_code, status.HTTP_403_FORBIDDEN)

        # Regular non-IT staff -> 403
        self.client.force_authenticate(user=self.regular_staff)
        staff_res = self.client.post(
            self.reissue_url,
            {"login_id": "STU_PERM_01"},
            format="json",
        )
        self.assertEqual(staff_res.status_code, status.HTTP_403_FORBIDDEN)

        # Superuser -> 200
        self.client.force_authenticate(user=self.superuser)
        super_res = self.client.post(
            self.reissue_url,
            {"login_id": "STU_PERM_01"},
            format="json",
        )
        self.assertEqual(super_res.status_code, status.HTTP_200_OK)

    def test_sequential_reissue_leaves_only_one_valid_code(self):
        self._provision_inactive_student("STU_DUP_01")
        self.client.force_authenticate(user=self.it_staff)

        first = self.client.post(
            self.reissue_url, {"login_id": "STU_DUP_01"}, format="json"
        )
        second = self.client.post(
            self.reissue_url, {"login_id": "STU_DUP_01"}, format="json"
        )
        self.assertEqual(first.status_code, status.HTTP_200_OK)
        self.assertEqual(second.status_code, status.HTTP_200_OK)
        self.assertNotEqual(
            first.data["activation_code"], second.data["activation_code"]
        )

        codes = ActivationCode.objects.filter(user__login_id="STU_DUP_01")
        self.assertEqual(codes.count(), 3)
        self.assertEqual(codes.filter(is_invalidated=False).count(), 1)
