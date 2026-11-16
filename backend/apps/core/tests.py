from django.db import IntegrityError, connection, transaction
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APISimpleTestCase
from apps.accounts.models import User
from apps.organization.models import Department, DepartmentMembership


class HealthCheckTests(APISimpleTestCase):
    """
    Automated test suite for the /api/v1/health/ endpoint.
    Inherits from APISimpleTestCase so no database connection or migrations are needed.
    """

    def test_health_check_success(self):
        """Verify that GET /api/v1/health/ returns HTTP 200 with the expected payload."""
        response = self.client.get('/api/v1/health/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        expected_data = {
            "status": "ok",
            "service": "asynex-api",
            "version": "v1",
        }
        self.assertEqual(response.json(), expected_data)

    def test_health_check_via_reverse_url(self):
        """Verify that reversing the URL name resolves and works correctly."""
        url = reverse('core:health-check')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json().get('status'), 'ok')


class PostgreSQLBehaviorTests(TestCase):
    """
    Verifies database-level transactions, partial unique constraints,
    row locking (`select_for_update`), and SSL configuration on PostgreSQL
    (and remains compatible with local SQLite).
    """

    def test_atomic_transaction_rollback_preserves_consistency(self):
        initial_count = Department.objects.count()
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                Department.objects.create(
                    code="ROLLBACK_DEPT",
                    name="Rollback Test Department",
                    is_active=True,
                )
                raise RuntimeError("Simulated failure inside transaction")

        self.assertEqual(Department.objects.count(), initial_count)
        self.assertFalse(Department.objects.filter(code="ROLLBACK_DEPT").exists())

    def test_database_partial_unique_constraint_enforced(self):
        dept = Department.objects.create(
            code="PG_CONST_DEPT",
            name="Constraint Test Department",
            is_active=True,
        )
        staff = User.objects.create_user(
            login_id="STF_PG_01",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=staff,
            department=dept,
            is_active=True,
        )

        # Inactive historical membership for same (user, department) is allowed
        DepartmentMembership.objects.bulk_create(
            [
                DepartmentMembership(
                    user=staff,
                    department=dept,
                    is_active=False,
                )
            ]
        )

        # Duplicate active membership bypassing Model.clean() must raise DB IntegrityError
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                DepartmentMembership.objects.bulk_create(
                    [
                        DepartmentMembership(
                            user=staff,
                            department=dept,
                            is_active=True,
                        )
                    ]
                )

    def test_select_for_update_row_locking_inside_transaction(self):
        dept = Department.objects.create(
            code="PG_LOCK_DEPT",
            name="Initial Name",
            is_active=True,
        )
        with transaction.atomic():
            locked = Department.objects.select_for_update().get(pk=dept.pk)
            locked.name = "Locked & Updated Name"
            locked.save()

        dept.refresh_from_db()
        self.assertEqual(dept.name, "Locked & Updated Name")

    def test_postgresql_ssl_configuration_when_active(self):
        if connection.vendor == "postgresql":
            sslmode = connection.settings_dict.get("OPTIONS", {}).get("sslmode")
            self.assertEqual(sslmode, "require")
