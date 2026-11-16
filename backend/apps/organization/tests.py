import uuid
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import RequestFactory, TestCase
from rest_framework.views import APIView
from apps.organization.models import Department, DepartmentMembership
from apps.organization.permissions import (
    IsActiveDepartmentMember,
    user_has_active_department_membership,
)

User = get_user_model()


class DummyDepartmentScopedView(APIView):
    required_department_code = "IT"


class OrganizationModelsAndPermissionsTests(TestCase):
    """
    Test suite for TASK 05: Organization Foundation (`Department`,
    `DepartmentMembership`, multi-department membership, duplicate active
    membership prevention, and department permission checks).
    """

    def setUp(self):
        self.factory = RequestFactory()
        self.dept_it = Department.objects.create(
            code="it",
            name="  Information Technology Department  ",
        )
        self.dept_academic = Department.objects.create(
            code="ACADEMIC",
            name="Academic Affairs",
        )
        self.staff_user = User.objects.create_user(
            login_id="STF2026001",
            password="StaffPassword!2026",
            first_name="Sardor",
            last_name="Kamilov",
            user_type=User.UserType.STAFF,
            is_staff=True,
        )

    def test_create_department_defaults_and_normalization(self):
        """Department uses UUID PK, normalizes code to uppercase, and sets timestamps."""
        self.assertIsInstance(self.dept_it.id, uuid.UUID)
        self.assertEqual(self.dept_it.code, "IT")
        self.assertEqual(self.dept_it.name, "Information Technology Department")
        self.assertTrue(self.dept_it.is_active)
        self.assertIsNotNone(self.dept_it.created_at)
        self.assertIsNotNone(self.dept_it.updated_at)
        self.assertEqual(
            str(self.dept_it), "IT — Information Technology Department"
        )

    def test_department_unique_code_constraint(self):
        """
        Duplicate department codes (case-insensitive after normalization)
        raise IntegrityError.
        """
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Department.objects.create(
                    code="IT",
                    name="Duplicate IT Department",
                )

    def test_staff_member_can_belong_to_multiple_departments(self):
        """A single staff member can hold active memberships in multiple departments."""
        m1 = DepartmentMembership.objects.create(
            user=self.staff_user,
            department=self.dept_it,
            is_active=True,
        )
        m2 = DepartmentMembership.objects.create(
            user=self.staff_user,
            department=self.dept_academic,
            is_active=True,
        )

        self.assertIsInstance(m1.id, uuid.UUID)
        self.assertIsNotNone(m1.created_at)
        self.assertEqual(
            self.staff_user.department_memberships.filter(is_active=True).count(),
            2,
        )
        self.assertIn(
            m1,
            self.dept_it.memberships.filter(is_active=True),
        )
        self.assertIn(
            m2,
            self.dept_academic.memberships.filter(is_active=True),
        )

    def test_prevent_duplicate_active_memberships_in_same_department(self):
        """A user cannot have two active memberships in the same department."""
        DepartmentMembership.objects.create(
            user=self.staff_user,
            department=self.dept_it,
            is_active=True,
        )

        # Model validation (`clean`) catches duplicate active membership
        duplicate = DepartmentMembership(
            user=self.staff_user,
            department=self.dept_it,
            is_active=True,
        )
        with self.assertRaises(ValidationError):
            duplicate.full_clean()

        # Database partial unique constraint also enforces it at DB level
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                DepartmentMembership.objects.create(
                    user=self.staff_user,
                    department=self.dept_it,
                    is_active=True,
                )

    def test_inactive_historical_membership_allows_new_active_membership(self):
        """Deactivating an old membership allows creating a new active membership."""
        old_membership = DepartmentMembership.objects.create(
            user=self.staff_user,
            department=self.dept_it,
            is_active=False,
        )
        new_membership = DepartmentMembership.objects.create(
            user=self.staff_user,
            department=self.dept_it,
            is_active=True,
        )

        self.assertFalse(old_membership.is_active)
        self.assertTrue(new_membership.is_active)
        self.assertEqual(
            DepartmentMembership.objects.filter(
                user=self.staff_user, department=self.dept_it
            ).count(),
            2,
        )

    def test_department_membership_permission_checks(self):
        """Verify permission helper and IsActiveDepartmentMember enforce active status."""
        permission = IsActiveDepartmentMember()
        view = DummyDepartmentScopedView()
        request = self.factory.get("/dummy/")

        # 1. Before membership is created -> denied
        request.user = self.staff_user
        self.assertFalse(permission.has_permission(request, view))
        self.assertFalse(
            user_has_active_department_membership(self.staff_user, "IT")
        )

        # 2. Active membership in IT -> allowed for IT, denied for ACADEMIC
        membership = DepartmentMembership.objects.create(
            user=self.staff_user,
            department=self.dept_it,
            is_active=True,
        )
        self.assertTrue(permission.has_permission(request, view))
        self.assertTrue(
            user_has_active_department_membership(self.staff_user, "IT")
        )
        self.assertFalse(
            user_has_active_department_membership(self.staff_user, "ACADEMIC")
        )

        # 3. If membership is deactivated -> denied
        membership.is_active = False
        membership.save(update_fields=["is_active"])
        self.assertFalse(permission.has_permission(request, view))

        # 4. If membership is active again, but Department is deactivated -> denied
        membership.is_active = True
        membership.save(update_fields=["is_active"])
        self.dept_it.is_active = False
        self.dept_it.save(update_fields=["is_active"])
        self.assertFalse(permission.has_permission(request, view))

        # 5. Superuser is always permitted
        superuser = User.objects.create_superuser(
            login_id="SUPER_ORG_ADMIN",
            password="SuperSecretPassword!2026",
        )
        request.user = superuser
        self.assertTrue(permission.has_permission(request, view))

    def test_models_registered_in_django_admin(self):
        """Verify Department and DepartmentMembership are registered in Django Admin."""
        self.assertIn(Department, admin.site._registry)
        self.assertIn(DepartmentMembership, admin.site._registry)
