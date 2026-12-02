from datetime import date
import json
import os
from pathlib import Path
import tempfile
from unittest.mock import MagicMock, patch
from django.contrib.admin.sites import AdminSite
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from django.test import SimpleTestCase, TestCase, override_settings
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from apps.academics.models import AcademicGroup, AcademicTerm, StudentGroupMembership
from apps.access_control.models import (
    Permission,
    Role,
    RoleAssignment,
    RolePermission,
    SystemPermissions,
)
from apps.accounts.models import User
from apps.announcements.models import Announcement
from apps.announcements.services import (
    archive_announcement,
    create_draft_announcement,
    publish_announcement,
)
from apps.notifications.admin import DeviceAdmin
from apps.notifications.fcm import (
    ASYNEX_ANNOUNCEMENTS_CHANNEL_ID,
    dispatch_notification_push,
    send_notification_push,
)
from apps.notifications.firebase import (
    initialize_firebase_app,
    resolve_firebase_credentials_path,
)
from apps.notifications.models import Device, Notification, NotificationReceipt
from apps.organization.models import Department, DepartmentMembership
from firebase_admin import exceptions as firebase_exceptions, messaging


class NotificationsFoundationTests(TestCase):
    """
    Comprehensive test suite for TASK 17A: Notifications Database Foundation
    (`apps.notifications`).
    Covers:
    - Multiple devices per user (Android & iOS) and unique FCM token enforcement
    - Device token confidentiality in `__str__` and Django Admin
    - Notification 1-to-1 uniqueness per Announcement and history preservation
    - NotificationReceipt uniqueness per `(notification, student)` and
      independent Read/Unread states per student
    """

    @classmethod
    def setUpTestData(cls):
        cls.department = Department.objects.create(
            code="NOTIF_DEPT",
            name="Student Services",
            is_active=True,
        )
        cls.staff_user = User.objects.create_user(
            login_id="STF9501",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            first_name="Dilshod",
            last_name="Karimov",
            is_active=True,
        )
        cls.student_1 = User.objects.create_user(
            login_id="S9501",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Aziza",
            last_name="Raxmonova",
            is_active=True,
        )
        cls.student_2 = User.objects.create_user(
            login_id="S9502",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Umid",
            last_name="Toshmatov",
            is_active=True,
        )
        cls.announcement = Announcement.objects.create(
            department=cls.department,
            author=cls.staff_user,
            title="Dormitory Registration Open",
            content="Apply before September 10.",
            status=Announcement.Status.PUBLISHED,
            target_all_students=True,
        )

    def test_multiple_devices_per_user_unique_token_and_confidentiality(self):
        """
        Verify a user can register multiple devices (Android & iOS),
        duplicate FCM tokens are rejected, and tokens are never exposed in
        `__str__` or `DeviceAdmin`.
        """
        android_token = "fcm_secret_android_token_abc123"
        ios_token = "fcm_secret_ios_token_xyz789"

        d_android = Device.objects.create(
            user=self.student_1,
            fcm_token=android_token,
            platform=Device.Platform.ANDROID,
            is_active=True,
        )
        d_ios = Device.objects.create(
            user=self.student_1,
            fcm_token=ios_token,
            platform=Device.Platform.IOS,
            is_active=True,
        )

        self.assertEqual(self.student_1.notification_devices.count(), 2)
        self.assertNotIn(android_token, str(d_android))
        self.assertNotIn(ios_token, str(d_ios))

        # DeviceAdmin must not expose raw fcm_token
        device_admin = DeviceAdmin(Device, AdminSite())
        self.assertNotIn("fcm_token", device_admin.list_display)
        self.assertNotIn("fcm_token", device_admin.search_fields)
        self.assertIn("fcm_token", device_admin.exclude)
        self.assertTrue(device_admin.has_token(d_android))

        # Duplicate token across another user (or same user) is rejected
        with self.assertRaises(ValidationError):
            Device.objects.create(
                user=self.student_2,
                fcm_token=android_token,
                platform=Device.Platform.ANDROID,
            )

        # Blank token or invalid platform is rejected
        with self.assertRaises(ValidationError):
            Device.objects.create(
                user=self.student_2,
                fcm_token="   ",
                platform=Device.Platform.IOS,
            )
        with self.assertRaises(ValidationError):
            Device.objects.create(
                user=self.student_2,
                fcm_token="valid_token_999",
                platform="windows_phone",
            )

    def test_notification_unique_per_announcement_and_history_protection(self):
        """
        Verify only one `Notification` can be created per `Announcement`,
        blank fields are rejected, and history is protected from deletion.
        """
        notif = Notification.objects.create(
            announcement=self.announcement,
            title=self.announcement.title,
            message="Dormitory registration is now open.",
        )
        self.assertEqual(self.announcement.notification.id, notif.id)

        # Duplicate notification for same announcement is rejected
        with self.assertRaises(ValidationError):
            Notification.objects.create(
                announcement=self.announcement,
                title="Duplicate Notification",
                message="Should fail.",
            )

        # Blank title or message is rejected
        other_ann = Announcement.objects.create(
            department=self.department,
            author=self.staff_user,
            title="Library Hours",
            content="Open until 22:00.",
            status=Announcement.Status.PUBLISHED,
            target_all_students=True,
        )
        with self.assertRaises(ValidationError):
            Notification.objects.create(
                announcement=other_ann,
                title="   ",
                message="Valid message",
            )
        with self.assertRaises(ValidationError):
            Notification.objects.create(
                announcement=other_ann,
                title="Valid title",
                message="   ",
            )

        # Announcement cannot be deleted while Notification exists (preserves history)
        with self.assertRaises(ProtectedError):
            self.announcement.delete()

    def test_notification_receipts_uniqueness_and_independent_read_unread_states(self):
        """
        Verify one notification can have multiple student receipts,
        duplicate `(notification, student)` receipts are prevented,
        non-students are rejected, and each student has an independent
        Read/Unread state.
        """
        notif = Notification.objects.create(
            announcement=self.announcement,
            title="Dormitory Registration Open",
            message="Apply before September 10.",
        )

        receipt_s1 = NotificationReceipt.objects.create(
            notification=notif,
            student=self.student_1,
        )
        receipt_s2 = NotificationReceipt.objects.create(
            notification=notif,
            student=self.student_2,
        )

        self.assertEqual(notif.receipts.count(), 2)
        self.assertFalse(receipt_s1.is_read)
        self.assertIsNone(receipt_s1.read_at)
        self.assertFalse(receipt_s2.is_read)
        self.assertIsNone(receipt_s2.read_at)

        # Duplicate receipt for same (notification, student) is rejected
        with self.assertRaises(ValidationError):
            NotificationReceipt.objects.create(
                notification=notif,
                student=self.student_1,
            )

        # Non-student cannot receive a NotificationReceipt
        with self.assertRaises(ValidationError):
            NotificationReceipt.objects.create(
                notification=notif,
                student=self.staff_user,
            )

        # Independent Read/Unread state: student_1 reads; student_2 stays unread
        receipt_s1.mark_as_read()
        receipt_s1.refresh_from_db()
        receipt_s2.refresh_from_db()

        self.assertTrue(receipt_s1.is_read)
        self.assertIsNotNone(receipt_s1.read_at)
        self.assertFalse(receipt_s2.is_read)
        self.assertIsNone(receipt_s2.read_at)

        # Mark back as unread
        receipt_s1.mark_as_unread()
        receipt_s1.refresh_from_db()
        self.assertFalse(receipt_s1.is_read)
        self.assertIsNone(receipt_s1.read_at)


class NotificationsIntegrationAndAPITests(TestCase):
    """
    Comprehensive integration and API test suite for TASK 17B:
    - Publishing integration (Announcement -> Notification + deduplicated NotificationReceipts)
    - Transaction rollback & duplicate notification prevention
    - GET /api/v1/me/notifications/ (pagination, N+1 check, archived masking)
    - PATCH /api/v1/me/notifications/{id}/read/
    - GET /api/v1/me/notifications/unread-count/
    - POST /api/v1/me/devices/ (register/update, token confidentiality)
    - DELETE /api/v1/me/devices/{id}/ (ownership check, deactivation)
    """

    @classmethod
    def setUpTestData(cls):
        cls.department = Department.objects.create(
            code="NOTIF_API",
            name="Academic Affairs",
            is_active=True,
        )
        cls.staff_user = User.objects.create_user(
            login_id="STF9601",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            first_name="Kamola",
            last_name="Saidova",
            is_active=True,
        )
        cls.student_1 = User.objects.create_user(
            login_id="S9601",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Aziz",
            last_name="Karimov",
            is_active=True,
        )
        cls.student_2 = User.objects.create_user(
            login_id="S9602",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Malika",
            last_name="Nazarova",
            is_active=True,
        )
        cls.inactive_student = User.objects.create_user(
            login_id="S9603",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Inactive",
            last_name="Student",
            is_active=False,
        )

        DepartmentMembership.objects.create(
            user=cls.staff_user,
            department=cls.department,
            is_active=True,
        )
        perm, _ = Permission.objects.get_or_create(
            code=SystemPermissions.ANNOUNCEMENTS_PUBLISH,
            defaults={"name": "Publish Announcements"},
        )
        role = Role.objects.create(
            code="notif_api_announcer",
            name="Notif API Announcer",
            scope=Role.Scope.DEPARTMENT,
            is_active=True,
        )
        RolePermission.objects.create(role=role, permission=perm)
        RoleAssignment.objects.create(
            user=cls.staff_user,
            role=role,
            department=cls.department,
            is_active=True,
        )

        cls.term = AcademicTerm.objects.create(
            name="2026-2027 Fall Notif API",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 1, 31),
            is_active=True,
        )
        cls.group_23e = AcademicGroup.objects.create(
            code="23E-NOTIF",
            name="Group 23E",
            academic_term=cls.term,
            is_active=True,
        )
        cls.group_n3c = AcademicGroup.objects.create(
            code="N3C-NOTIF",
            name="Group N3C",
            academic_term=cls.term,
            is_active=True,
        )

        # student_1 belongs to BOTH groups (tests deduplication!)
        StudentGroupMembership.objects.create(
            student=cls.student_1,
            academic_group=cls.group_23e,
            enrollment_date=date(2026, 9, 1),
            is_active=True,
        )
        StudentGroupMembership.objects.create(
            student=cls.student_1,
            academic_group=cls.group_n3c,
            enrollment_date=date(2026, 9, 1),
            is_active=True,
        )
        # student_2 belongs to group_n3c
        StudentGroupMembership.objects.create(
            student=cls.student_2,
            academic_group=cls.group_n3c,
            enrollment_date=date(2026, 9, 1),
            is_active=True,
        )

    def _jwt_client(self, user) -> APIClient:
        client = APIClient()
        token = str(RefreshToken.for_user(user).access_token)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        return client

    def test_announcement_publishing_creates_notification_and_deduped_receipts(self):
        """
        Verify publishing an announcement via API/service creates:
        - Exactly ONE Notification
        - Deduplicated NotificationReceipts for eligible active students
          (across all-students, multi-group, and individual targets)
        - No duplicate notifications on repeated publish attempts
        - Full atomic rollback if notification creation fails
        """
        staff_client = self._jwt_client(self.staff_user)

        # 1. Draft targeting overlapping groups (23E, N3C) AND student_1 directly
        draft = create_draft_announcement(
            department=self.department,
            author=self.staff_user,
            title="Exam Room Change",
            content="Moved to Hall A.",
            academic_groups=[self.group_23e, self.group_n3c],
            students=[self.student_1],
        )

        # Test atomic rollback: if notification creation fails, announcement stays draft
        with patch(
            "apps.notifications.services.create_notification_for_announcement",
            side_effect=RuntimeError("Simulated DB error"),
        ):
            with self.assertRaises(RuntimeError):
                publish_announcement(announcement=draft, published_by=self.staff_user)

        draft.refresh_from_db()
        self.assertEqual(draft.status, Announcement.Status.DRAFT)
        self.assertEqual(Notification.objects.filter(announcement=draft).count(), 0)

        # 2. Publish via REST API -> creates 1 Notification & 2 receipts (student_1, student_2)
        res_pub = staff_client.post(f"/api/v1/announcements/{draft.id}/publish/")
        self.assertEqual(res_pub.status_code, 200)
        self.assertEqual(Notification.objects.filter(announcement=draft).count(), 1)
        notif = Notification.objects.get(announcement=draft)
        self.assertEqual(notif.receipts.count(), 2)
        self.assertEqual(
            set(notif.receipts.values_list("student_id", flat=True)),
            {self.student_1.id, self.student_2.id},
        )

        # 3. Repeated publish request is rejected (400) and does NOT duplicate Notification
        res_dup = staff_client.post(f"/api/v1/announcements/{draft.id}/publish/")
        self.assertEqual(res_dup.status_code, 400)
        self.assertEqual(Notification.objects.filter(announcement=draft).count(), 1)

        # 4. All-students announcement targets all active students (excludes inactive/staff)
        all_draft = create_draft_announcement(
            department=self.department,
            author=self.staff_user,
            title="Campus Maintenance",
            content="Water shutdown on Sunday.",
            target_all_students=True,
        )
        publish_announcement(announcement=all_draft, published_by=self.staff_user)
        all_notif = Notification.objects.get(announcement=all_draft)
        recipient_ids = set(all_notif.receipts.values_list("student_id", flat=True))
        self.assertIn(self.student_1.id, recipient_ids)
        self.assertIn(self.student_2.id, recipient_ids)
        self.assertNotIn(self.inactive_student.id, recipient_ids)
        self.assertNotIn(self.staff_user.id, recipient_ids)

    def test_student_notifications_list_unread_count_mark_read_and_archived_masking(
        self,
    ):
        """
        Verify:
        - JWT auth required (401) and non-students rejected (403)
        - GET /api/v1/me/notifications/ returns paginated, newest-first receipts
          with constant SQL queries (no N+1)
        - GET /api/v1/me/notifications/unread-count/ & PATCH .../read/
        - Cross-student access to another student's receipt -> 403
        - Archived announcements preserve receipt history without exposing content
        """
        ann_1 = create_draft_announcement(
            department=self.department,
            author=self.staff_user,
            title="First Notice",
            content="Secret content of first notice.",
            students=[self.student_1, self.student_2],
        )
        publish_announcement(announcement=ann_1, published_by=self.staff_user)

        ann_2 = create_draft_announcement(
            department=self.department,
            author=self.staff_user,
            title="Second Notice",
            content="Details for second notice.",
            students=[self.student_1],
        )
        publish_announcement(announcement=ann_2, published_by=self.staff_user)

        list_url = "/api/v1/me/notifications/"
        unread_url = "/api/v1/me/notifications/unread-count/"

        # Unauthenticated & non-student checks
        self.assertEqual(APIClient().get(list_url).status_code, 401)
        self.assertEqual(APIClient().get(unread_url).status_code, 401)
        self.assertEqual(
            self._jwt_client(self.staff_user).get(list_url).status_code,
            403,
        )
        self.assertEqual(
            self._jwt_client(self.staff_user).get(unread_url).status_code,
            403,
        )

        stu1_client = self._jwt_client(self.student_1)
        stu2_client = self._jwt_client(self.student_2)

        # Unread count initially 2 for student_1, 1 for student_2
        self.assertEqual(stu1_client.get(unread_url).data["unread_count"], 2)
        self.assertEqual(stu2_client.get(unread_url).data["unread_count"], 1)

        # Constant query count check (no N+1)
        with self.assertNumQueries(3):
            res_list = stu1_client.get(f"{list_url}?page=1&page_size=10")
        self.assertEqual(res_list.status_code, 200)
        self.assertEqual(res_list.data["count"], 2)
        self.assertEqual(len(res_list.data["results"]), 2)
        self.assertEqual(res_list.data["results"][0]["title"], "Second Notice")
        self.assertFalse(res_list.data["results"][0]["is_read"])

        # Mark Second Notice as read
        s1_receipt_2_id = res_list.data["results"][0]["id"]
        res_read = stu1_client.patch(f"{list_url}{s1_receipt_2_id}/read/")
        self.assertEqual(res_read.status_code, 200)
        self.assertTrue(res_read.data["is_read"])
        self.assertIsNotNone(res_read.data["read_at"])
        self.assertEqual(stu1_client.get(unread_url).data["unread_count"], 1)

        # student_2 CANNOT mark student_1's receipt as read -> 403 Forbidden
        res_cross = stu2_client.patch(f"{list_url}{s1_receipt_2_id}/read/")
        self.assertEqual(res_cross.status_code, 403)

        # Archive ann_1 -> receipt preserved, but title & message masked
        archive_announcement(announcement=ann_1, archived_by=self.staff_user)
        res_after_archive = stu1_client.get(list_url)
        self.assertEqual(res_after_archive.data["count"], 2)
        archived_item = res_after_archive.data["results"][1]
        self.assertTrue(archived_item["is_archived"])
        self.assertEqual(archived_item["title"], "Archived Announcement")
        self.assertEqual(archived_item["message"], "")

    def test_device_registration_update_ownership_and_token_confidentiality(self):
        """
        Verify:
        - POST /api/v1/me/devices/ registers new device (201) and updates existing
          token without duplicates (200)
        - FCM token is NEVER exposed in API response JSON
        - Invalid platform/blank token -> 400
        - DELETE /api/v1/me/devices/{id}/ deactivates own device (204) and blocks
          deactivating another user's device (403)
        """
        devices_url = "/api/v1/me/devices/"
        secret_token = "fcm_super_secret_device_token_12345"

        # Unauthenticated -> 401
        self.assertEqual(
            APIClient()
            .post(
                devices_url,
                {"fcm_token": secret_token, "platform": "android"},
                format="json",
            )
            .status_code,
            401,
        )

        stu1_client = self._jwt_client(self.student_1)
        stu2_client = self._jwt_client(self.student_2)

        # Invalid platform -> 400
        self.assertEqual(
            stu1_client.post(
                devices_url,
                {"fcm_token": secret_token, "platform": "desktop"},
                format="json",
            ).status_code,
            400,
        )

        # Register new Android device -> 201 Created, token NOT in response
        res_create = stu1_client.post(
            devices_url,
            {"fcm_token": secret_token, "platform": "android"},
            format="json",
        )
        self.assertEqual(res_create.status_code, 201)
        self.assertNotIn("fcm_token", res_create.data)
        self.assertNotIn(secret_token, str(res_create.data))
        self.assertEqual(res_create.data["platform"], "android")
        self.assertTrue(res_create.data["is_active"])
        device_id = res_create.data["id"]

        # Re-registering same token updates without duplicate -> 200 OK
        res_update = stu1_client.post(
            devices_url,
            {"fcm_token": secret_token, "platform": "ios"},
            format="json",
        )
        self.assertEqual(res_update.status_code, 200)
        self.assertEqual(res_update.data["id"], device_id)
        self.assertEqual(res_update.data["platform"], "ios")
        self.assertEqual(Device.objects.filter(fcm_token=secret_token).count(), 1)

        # Another user cannot deactivate student_1's device -> 403 Forbidden
        res_forbidden_del = stu2_client.delete(f"{devices_url}{device_id}/")
        self.assertEqual(res_forbidden_del.status_code, 403)

        # Owner deactivates own device -> 204 No Content
        res_del = stu1_client.delete(f"{devices_url}{device_id}/")
        self.assertEqual(res_del.status_code, 204)
        device_obj = Device.objects.get(pk=device_id)
        self.assertFalse(device_obj.is_active)


class FirebaseSDKSetupTests(SimpleTestCase):
    """
    Tests for TASK 17C Step 1: Firebase Admin SDK Setup (`apps.notifications.firebase`).
    Verifies Windows `%USERPROFILE%` expansion, safe initialization without sending
    notifications, and graceful handling of missing/blank credentials.
    """

    def test_resolve_firebase_credentials_path_expands_windows_userprofile(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            raw_path = r"%USERPROFILE%\.secrets\firebase-service-account.json"
            with patch.dict(os.environ, {"USERPROFILE": tmpdir}):
                with override_settings(FIREBASE_CREDENTIALS_PATH=raw_path):
                    resolved = resolve_firebase_credentials_path()
                    self.assertEqual(
                        resolved,
                        Path(tmpdir) / ".secrets" / "firebase-service-account.json",
                    )

            posix_path = "$FIREBASE_TEST_DIR/.secrets/firebase-service-account.json"
            with patch.dict(os.environ, {"FIREBASE_TEST_DIR": tmpdir}):
                with override_settings(FIREBASE_CREDENTIALS_PATH=posix_path):
                    resolved = resolve_firebase_credentials_path()
                    self.assertEqual(
                        resolved,
                        Path(tmpdir) / ".secrets" / "firebase-service-account.json",
                    )

        # Simulate POSIX/Linux environment behavior explicitly as well
        with patch("apps.notifications.firebase.os.name", "posix"):
            with patch.dict(os.environ, {"USERPROFILE": "/tmp/asynex-ci-test"}):
                resolved = resolve_firebase_credentials_path(
                    r"%USERPROFILE%\.secrets\firebase-service-account.json"
                )
                self.assertEqual(
                    resolved.as_posix(),
                    "/tmp/asynex-ci-test/.secrets/firebase-service-account.json",
                )

        with override_settings(FIREBASE_CREDENTIALS_PATH="   "):
            self.assertIsNone(resolve_firebase_credentials_path())

    def test_initialize_firebase_app_with_valid_credentials_mocked(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cred_file = Path(tmpdir) / "firebase-service-account.json"
            cred_file.write_text('{"type": "service_account"}', encoding="utf-8")

            mock_app = MagicMock(name="FirebaseApp")
            mock_cert = MagicMock(name="Certificate")

            with patch.dict(os.environ, {"USERPROFILE": tmpdir}):
                with override_settings(
                    FIREBASE_CREDENTIALS_PATH=r"%USERPROFILE%\firebase-service-account.json"
                ):
                    with patch("apps.notifications.firebase.firebase_admin._apps", {}):
                        with patch(
                            "apps.notifications.firebase.credentials.Certificate",
                            return_value=mock_cert,
                        ) as cert_cls:
                            with patch(
                                "apps.notifications.firebase.firebase_admin.initialize_app",
                                return_value=mock_app,
                            ) as init_app:
                                app = initialize_firebase_app()
                                self.assertIs(app, mock_app)
                                cert_cls.assert_called_once_with(str(cred_file))
                                init_app.assert_called_once_with(mock_cert)

    def test_initialize_firebase_app_missing_or_empty_path(self):
        with override_settings(FIREBASE_CREDENTIALS_PATH=""):
            with patch("apps.notifications.firebase.firebase_admin._apps", {}):
                self.assertIsNone(initialize_firebase_app())

        with tempfile.TemporaryDirectory() as tmpdir:
            missing_path = str(Path(tmpdir) / "nonexistent.json")
            with override_settings(FIREBASE_CREDENTIALS_PATH=missing_path):
                with patch("apps.notifications.firebase.firebase_admin._apps", {}):
                    self.assertIsNone(initialize_firebase_app(raise_on_missing=False))
                    with self.assertRaises(FileNotFoundError):
                        initialize_firebase_app(raise_on_missing=True)


class FCMPushSenderTests(TestCase):
    """
    Tests for TASK 17C Step 2: Reusable FCM Push Sender (`apps.notifications.fcm`).
    All Firebase calls are mocked — no real push notifications are sent.
    """

    @classmethod
    def setUpTestData(cls):
        cls.department = Department.objects.create(
            code="FCM_DEPT",
            name="Academic Affairs",
            is_active=True,
        )
        cls.staff_user = User.objects.create_user(
            login_id="STF9701",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            is_active=True,
        )
        cls.student_1 = User.objects.create_user(
            login_id="S9701",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            is_active=True,
        )
        cls.student_2 = User.objects.create_user(
            login_id="S9702",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=cls.staff_user,
            department=cls.department,
            is_active=True,
        )
        perm, _ = Permission.objects.get_or_create(
            code=SystemPermissions.ANNOUNCEMENTS_PUBLISH,
            defaults={"name": "Publish Announcements"},
        )
        role = Role.objects.create(
            code="fcm_announcer",
            name="FCM Announcer",
            scope=Role.Scope.DEPARTMENT,
            is_active=True,
        )
        RolePermission.objects.create(role=role, permission=perm)
        RoleAssignment.objects.create(
            user=cls.staff_user,
            role=role,
            department=cls.department,
            is_active=True,
        )

        # Devices: student_1 has 2 active + 1 inactive; student_2 has 1 active
        cls.d1_android = Device.objects.create(
            user=cls.student_1,
            fcm_token="tok_s1_android_valid_001",
            platform=Device.Platform.ANDROID,
            is_active=True,
        )
        cls.d1_ios = Device.objects.create(
            user=cls.student_1,
            fcm_token="tok_s1_ios_invalid_002",
            platform=Device.Platform.IOS,
            is_active=True,
        )
        cls.d1_inactive = Device.objects.create(
            user=cls.student_1,
            fcm_token="tok_s1_inactive_003",
            platform=Device.Platform.ANDROID,
            is_active=False,
        )
        cls.d2_android = Device.objects.create(
            user=cls.student_2,
            fcm_token="tok_s2_android_valid_004",
            platform=Device.Platform.ANDROID,
            is_active=True,
        )

        cls.announcement = create_draft_announcement(
            department=cls.department,
            author=cls.staff_user,
            title="Scholarship Deadline",
            content="Submit applications by Friday.",
            students=[cls.student_1, cls.student_2],
        )
        publish_announcement(
            announcement=cls.announcement,
            published_by=cls.staff_user,
        )
        cls.notification = Notification.objects.get(announcement=cls.announcement)

    def test_only_published_announcements_can_send_push(self):
        archived_ann = create_draft_announcement(
            department=self.department,
            author=self.staff_user,
            title="Old Notice",
            content="Archived content.",
            students=[self.student_1],
        )
        publish_announcement(announcement=archived_ann, published_by=self.staff_user)
        archived_notif = Notification.objects.get(announcement=archived_ann)
        archive_announcement(announcement=archived_ann, archived_by=self.staff_user)

        with patch(
            "apps.notifications.fcm.messaging.send_each_for_multicast"
        ) as mock_send:
            with self.assertRaises(ValidationError):
                send_notification_push(archived_notif)
            mock_send.assert_not_called()

    def test_dry_run_mode_sends_nothing_and_returns_counts(self):
        with patch("apps.notifications.fcm.initialize_firebase_app") as mock_init:
            with patch(
                "apps.notifications.fcm.messaging.send_each_for_multicast"
            ) as mock_send:
                result = send_notification_push(
                    self.notification,
                    dry_run=True,
                    batch_size=2,
                )

        mock_init.assert_not_called()
        mock_send.assert_not_called()
        self.assertTrue(result["dry_run"])
        self.assertEqual(result["target_students_count"], 2)
        self.assertEqual(result["target_devices_count"], 3)
        self.assertEqual(result["batches_count"], 2)
        self.assertEqual(result["sent_count"], 0)
        self.assertEqual(result["failed_count"], 0)
        self.assertEqual(result["deactivated_devices_count"], 0)

    def test_batch_sending_multiple_devices_with_mocked_firebase(self):
        mock_app = MagicMock(name="FirebaseApp")

        def _fake_multicast(multicast_msg, app=None):
            resps = []
            for _ in multicast_msg.tokens:
                r = MagicMock()
                r.success = True
                r.exception = None
                resps.append(r)
            batch_resp = MagicMock()
            batch_resp.responses = resps
            return batch_resp

        with patch(
            "apps.notifications.fcm.initialize_firebase_app",
            return_value=mock_app,
        ):
            with patch(
                "apps.notifications.fcm.messaging.send_each_for_multicast",
                side_effect=_fake_multicast,
            ) as mock_send:
                result = send_notification_push(
                    self.notification,
                    dry_run=False,
                    batch_size=2,
                )

        self.assertEqual(mock_send.call_count, 2)
        sent_tokens = [
            tok
            for call in mock_send.call_args_list
            for tok in call.args[0].tokens
        ]
        self.assertEqual(len(sent_tokens), 3)
        self.assertNotIn("tok_s1_inactive_003", sent_tokens)
        self.assertEqual(result["sent_count"], 3)
        self.assertEqual(result["failed_count"], 0)
        self.assertEqual(result["deactivated_devices_count"], 0)

    def test_invalid_token_deactivation_and_history_preservation_on_errors(self):
        # Student 1 marks receipt as read before push attempt
        receipt_s1 = NotificationReceipt.objects.get(
            notification=self.notification,
            student=self.student_1,
        )
        receipt_s1.mark_as_read()
        original_read_at = receipt_s1.read_at

        mock_app = MagicMock(name="FirebaseApp")

        def _fake_send(multicast_msg, app=None):
            if "tok_s1_ios_invalid_002" not in multicast_msg.tokens:
                raise RuntimeError("Transient Firebase network error")
            resps = []
            for tok in multicast_msg.tokens:
                r = MagicMock()
                if tok == "tok_s1_ios_invalid_002":
                    r.success = False
                    r.exception = messaging.UnregisteredError("Token unregistered")
                else:
                    r.success = True
                    r.exception = None
                resps.append(r)
            batch_resp = MagicMock()
            batch_resp.responses = resps
            return batch_resp

        with patch(
            "apps.notifications.fcm.initialize_firebase_app",
            return_value=mock_app,
        ):
            with patch(
                "apps.notifications.fcm.messaging.send_each_for_multicast",
                side_effect=_fake_send,
            ):
                with self.assertLogs("apps.notifications.fcm", level="WARNING") as logs:
                    result = send_notification_push(
                        self.notification,
                        dry_run=False,
                        batch_size=2,
                    )

        # Invalid token must be deactivated; valid tokens remain active
        self.d1_ios.refresh_from_db()
        self.d1_android.refresh_from_db()
        self.d2_android.refresh_from_db()
        self.assertFalse(self.d1_ios.is_active)
        self.assertTrue(self.d1_android.is_active)
        self.assertTrue(self.d2_android.is_active)
        self.assertEqual(result["deactivated_devices_count"], 1)
        self.assertEqual(result["sent_count"] + result["failed_count"], 3)
        self.assertGreaterEqual(result["failed_count"], 2)

        # Notification and Read/Unread states must NEVER be deleted or altered
        self.assertTrue(Notification.objects.filter(pk=self.notification.pk).exists())
        receipt_s1.refresh_from_db()
        self.assertEqual(receipt_s1.read_at, original_read_at)
        receipt_s2 = NotificationReceipt.objects.get(
            notification=self.notification,
            student=self.student_2,
        )
        self.assertIsNone(receipt_s2.read_at)

        # Logs must NEVER contain device tokens
        joined_logs = "\n".join(logs.output)
        self.assertNotIn("tok_s1_android_valid_001", joined_logs)
        self.assertNotIn("tok_s1_ios_invalid_002", joined_logs)
        self.assertNotIn("tok_s2_android_valid_004", joined_logs)

    def test_general_invalid_argument_error_does_not_deactivate_valid_token(self):
        """
        Verify a general InvalidArgumentError (e.g., payload error) does NOT
        deactivate a valid device token, whereas an explicit token-related
        InvalidArgumentError DOES deactivate the invalid token.
        """
        mock_app = MagicMock(name="FirebaseApp")

        def _fake_send(multicast_msg, app=None):
            resps = []
            for tok in multicast_msg.tokens:
                r = MagicMock()
                r.success = False
                if tok == "tok_s1_ios_invalid_002":
                    r.exception = firebase_exceptions.InvalidArgumentError(
                        "The registration token is not a valid FCM registration token"
                    )
                else:
                    r.exception = firebase_exceptions.InvalidArgumentError(
                        "Message payload exceeds size limit"
                    )
                resps.append(r)
            batch_resp = MagicMock()
            batch_resp.responses = resps
            return batch_resp

        with patch(
            "apps.notifications.fcm.initialize_firebase_app",
            return_value=mock_app,
        ):
            with patch(
                "apps.notifications.fcm.messaging.send_each_for_multicast",
                side_effect=_fake_send,
            ):
                result = send_notification_push(
                    self.notification,
                    dry_run=False,
                    batch_size=10,
                )

        self.d1_android.refresh_from_db()
        self.d1_ios.refresh_from_db()
        self.d2_android.refresh_from_db()

        # Valid tokens with general payload InvalidArgumentError remain active
        self.assertTrue(self.d1_android.is_active)
        self.assertTrue(self.d2_android.is_active)
        # Explicit invalid-registration-token error deactivates only that token
        self.assertFalse(self.d1_ios.is_active)
        self.assertEqual(result["deactivated_devices_count"], 1)
        self.assertEqual(result["failed_count"], 3)

    def test_duplicate_retry_prevention_via_push_dispatched_at(self):
        """
        Verify calling send_notification_push a second time for the same
        Notification does NOT send duplicate push notifications.
        """
        mock_app = MagicMock(name="FirebaseApp")

        def _fake_send(multicast_msg, app=None):
            # Also verify Ozodbek's Android channel ID & data payload
            self.assertEqual(
                multicast_msg.android.notification.channel_id,
                ASYNEX_ANNOUNCEMENTS_CHANNEL_ID,
            )
            self.assertEqual(multicast_msg.data["type"], "announcement")
            self.assertEqual(
                multicast_msg.data["notification_id"],
                str(self.notification.id),
            )
            self.assertEqual(
                multicast_msg.data["announcement_id"],
                str(self.announcement.id),
            )
            resps = []
            for _ in multicast_msg.tokens:
                r = MagicMock()
                r.success = True
                r.exception = None
                resps.append(r)
            batch_resp = MagicMock()
            batch_resp.responses = resps
            return batch_resp

        with patch(
            "apps.notifications.fcm.initialize_firebase_app",
            return_value=mock_app,
        ):
            with patch(
                "apps.notifications.fcm.messaging.send_each_for_multicast",
                side_effect=_fake_send,
            ) as mock_send:
                first_result = send_notification_push(self.notification)
                self.notification.refresh_from_db()
                second_result = send_notification_push(self.notification)

        self.assertEqual(mock_send.call_count, 1)
        self.assertFalse(first_result["already_dispatched"])
        self.assertEqual(first_result["sent_count"], 3)
        self.assertIsNotNone(self.notification.push_dispatched_at)
        self.assertTrue(second_result["already_dispatched"])
        self.assertEqual(second_result["sent_count"], 0)

    def test_total_fcm_failure_allows_clean_retry(self):
        """
        Verify a transient total Firebase failure does NOT set `push_dispatched_at`,
        allowing a subsequent retry to deliver to all active devices.
        """
        mock_app = MagicMock(name="FirebaseApp")

        def _succeed(multicast_msg, app=None):
            resps = []
            for _ in multicast_msg.tokens:
                r = MagicMock()
                r.success = True
                r.exception = None
                resps.append(r)
            batch_resp = MagicMock()
            batch_resp.responses = resps
            return batch_resp

        with patch(
            "apps.notifications.fcm.initialize_firebase_app",
            return_value=mock_app,
        ):
            with patch(
                "apps.notifications.fcm.messaging.send_each_for_multicast",
                side_effect=RuntimeError("Transient outage"),
            ):
                failed_result = send_notification_push(self.notification)

        self.notification.refresh_from_db()
        self.assertIsNone(self.notification.push_dispatched_at)
        self.assertEqual(failed_result["sent_count"], 0)
        self.assertEqual(failed_result["failed_count"], 3)

        with patch(
            "apps.notifications.fcm.initialize_firebase_app",
            return_value=mock_app,
        ):
            with patch(
                "apps.notifications.fcm.messaging.send_each_for_multicast",
                side_effect=_succeed,
            ):
                retry_result = send_notification_push(self.notification)

        self.notification.refresh_from_db()
        self.assertIsNotNone(self.notification.push_dispatched_at)
        self.assertEqual(retry_result["sent_count"], 3)
        self.assertEqual(retry_result["failed_count"], 0)

    def test_partial_batch_failure_retries_only_failed_devices_without_duplicates(self):
        """
        Verify when batch 1 succeeds and batch 2 fails transiently, retrying
        only targets the failed device from batch 2 without duplicating batch 1.
        """
        mock_app = MagicMock(name="FirebaseApp")
        attempt_1_tokens = []
        attempt_2_tokens = []

        def _partial_fail(multicast_msg, app=None):
            attempt_1_tokens.append(list(multicast_msg.tokens))
            if len(attempt_1_tokens) == 2:
                raise RuntimeError("Transient batch 2 failure")
            resps = []
            for _ in multicast_msg.tokens:
                r = MagicMock()
                r.success = True
                r.exception = None
                resps.append(r)
            batch_resp = MagicMock()
            batch_resp.responses = resps
            return batch_resp

        def _retry_succeed(multicast_msg, app=None):
            attempt_2_tokens.append(list(multicast_msg.tokens))
            resps = []
            for _ in multicast_msg.tokens:
                r = MagicMock()
                r.success = True
                r.exception = None
                resps.append(r)
            batch_resp = MagicMock()
            batch_resp.responses = resps
            return batch_resp

        with patch(
            "apps.notifications.fcm.initialize_firebase_app",
            return_value=mock_app,
        ):
            with patch(
                "apps.notifications.fcm.messaging.send_each_for_multicast",
                side_effect=_partial_fail,
            ):
                first_res = send_notification_push(self.notification, batch_size=2)

        self.notification.refresh_from_db()
        self.assertIsNone(self.notification.push_dispatched_at)
        self.assertEqual(first_res["sent_count"], 2)
        self.assertEqual(first_res["failed_count"], 1)

        with patch(
            "apps.notifications.fcm.initialize_firebase_app",
            return_value=mock_app,
        ):
            with patch(
                "apps.notifications.fcm.messaging.send_each_for_multicast",
                side_effect=_retry_succeed,
            ):
                retry_res = send_notification_push(self.notification, batch_size=2)

        self.notification.refresh_from_db()
        self.assertIsNotNone(self.notification.push_dispatched_at)
        self.assertEqual(retry_res["sent_count"], 1)
        self.assertEqual(retry_res["failed_count"], 0)
        # Only the 1 failed token from batch 2 was retried; batch 1 tokens were skipped
        self.assertEqual(attempt_2_tokens, [attempt_1_tokens[1]])


class FirebaseEnvJsonSetupTests(SimpleTestCase):
    """
    Tests for loading Firebase credentials from `FIREBASE_CREDENTIALS_JSON`
    and graceful handling of invalid JSON / certificate data.
    """

    def test_initialize_firebase_app_from_env_json(self):
        dummy_cred_json = json.dumps(
            {
                "type": "service_account",
                "project_id": "asynex-test-project",
                "private_key_id": "dummy-key-id",
                "private_key": "-----BEGIN PRIVATE KEY-----\nDUMMY\n-----END PRIVATE KEY-----\n",
                "client_email": "firebase-adminsdk@asynex-test-project.iam.gserviceaccount.com",
            }
        )
        mock_cert = MagicMock(name="MockCertificate")
        mock_app = MagicMock(name="MockFirebaseApp")

        with override_settings(
            FIREBASE_CREDENTIALS_JSON=dummy_cred_json,
            FIREBASE_CREDENTIALS_PATH="",
        ):
            with patch(
                "apps.notifications.firebase.is_firebase_initialized",
                return_value=False,
            ):
                with patch(
                    "apps.notifications.firebase.credentials.Certificate",
                    return_value=mock_cert,
                ) as cert_cls:
                    with patch(
                        "apps.notifications.firebase.firebase_admin.initialize_app",
                        return_value=mock_app,
                    ) as init_app:
                        app = initialize_firebase_app(raise_on_missing=True)

        self.assertIs(app, mock_app)
        cert_cls.assert_called_once()
        init_app.assert_called_once_with(mock_cert)

    def test_invalid_firebase_credentials_json_handled_gracefully(self):
        with override_settings(
            FIREBASE_CREDENTIALS_JSON="{invalid-json",
            FIREBASE_CREDENTIALS_PATH="",
        ):
            with patch(
                "apps.notifications.firebase.is_firebase_initialized",
                return_value=False,
            ):
                with self.assertLogs("apps.notifications.firebase", level="WARNING") as logs:
                    app = initialize_firebase_app(raise_on_missing=False)
                self.assertIsNone(app)
                self.assertIn(
                    "Invalid FIREBASE_CREDENTIALS_JSON configuration",
                    "\n".join(logs.output),
                )

                with self.assertRaises(ValueError):
                    initialize_firebase_app(raise_on_missing=True)


class AutomaticAnnouncementPushTests(TestCase):
    """
    Integration tests verifying automatic FCM push delivery when an announcement
    is published via `publish_announcement` (`transaction.on_commit`).
    """

    @classmethod
    def setUpTestData(cls):
        cls.department = Department.objects.create(
            code="AUTO_PUSH_DEPT",
            name="Auto Push Department",
            is_active=True,
        )
        cls.staff = User.objects.create_user(
            login_id="STF_AUTOPUSH_01",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=cls.staff,
            department=cls.department,
            is_active=True,
        )
        perm = Permission.objects.create(
            code=SystemPermissions.ANNOUNCEMENTS_PUBLISH,
            name="Publish Announcements",
            is_active=True,
        )
        role = Role.objects.create(name="Auto Push Publisher", is_active=True)
        RolePermission.objects.create(role=role, permission=perm)
        RoleAssignment.objects.create(
            user=cls.staff,
            role=role,
            department=cls.department,
            is_active=True,
        )

        cls.student = User.objects.create_user(
            login_id="STU_AUTOPUSH_01",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            is_active=True,
        )
        cls.device = Device.objects.create(
            user=cls.student,
            fcm_token="tok_autopush_student_001",
            platform=Device.Platform.ANDROID,
            is_active=True,
        )

    @override_settings(FCM_PUSH_ASYNC=False)
    def test_publish_announcement_triggers_automatic_fcm_push_on_commit(self):
        draft = create_draft_announcement(
            department=self.department,
            author=self.staff,
            title="Exam Schedule Released",
            content="Check your timetable for final exam rooms.",
            students=[self.student],
        )

        mock_app = MagicMock(name="FirebaseApp")
        sent_messages = []

        def _fake_send(multicast_msg, app=None):
            sent_messages.append(multicast_msg)
            r = MagicMock()
            r.success = True
            r.exception = None
            batch_resp = MagicMock()
            batch_resp.responses = [r for _ in multicast_msg.tokens]
            return batch_resp

        with patch(
            "apps.notifications.fcm.initialize_firebase_app",
            return_value=mock_app,
        ):
            with patch(
                "apps.notifications.fcm.messaging.send_each_for_multicast",
                side_effect=_fake_send,
            ):
                with self.captureOnCommitCallbacks(execute=True):
                    published = publish_announcement(
                        announcement=draft,
                        published_by=self.staff,
                    )

        self.assertEqual(published.status, Announcement.Status.PUBLISHED)
        notification = Notification.objects.get(announcement=published)
        self.assertIsNotNone(notification.push_dispatched_at)
        self.assertEqual(len(sent_messages), 1)
        self.assertEqual(sent_messages[0].tokens, ["tok_autopush_student_001"])
        self.assertEqual(
            sent_messages[0].data["announcement_id"],
            str(published.id),
        )
        self.assertEqual(
            sent_messages[0].data["notification_id"],
            str(notification.id),
        )

    @override_settings(FCM_PUSH_ASYNC=False)
    def test_publish_announcement_succeeds_even_if_fcm_delivery_fails(self):
        draft = create_draft_announcement(
            department=self.department,
            author=self.staff,
            title="Library Hours",
            content="Library open until 22:00 this week.",
            students=[self.student],
        )

        with patch(
            "apps.notifications.fcm.send_notification_push",
            side_effect=RuntimeError("Simulated Firebase outage"),
        ):
            with self.assertLogs("apps.notifications.fcm", level="WARNING") as logs:
                with self.captureOnCommitCallbacks(execute=True):
                    published = publish_announcement(
                        announcement=draft,
                        published_by=self.staff,
                    )

        published.refresh_from_db()
        self.assertEqual(published.status, Announcement.Status.PUBLISHED)
        notification = Notification.objects.get(announcement=published)
        self.assertTrue(
            NotificationReceipt.objects.filter(
                notification=notification,
                student=self.student,
            ).exists()
        )
        self.assertIn(
            "Unexpected error during automatic FCM push delivery",
            "\n".join(logs.output),
        )

    @override_settings(
        FCM_PUSH_ASYNC=False,
        FIREBASE_CREDENTIALS_PATH="",
        FIREBASE_CREDENTIALS_JSON="",
    )
    def test_publish_announcement_succeeds_with_missing_firebase_credentials(self):
        draft = create_draft_announcement(
            department=self.department,
            author=self.staff,
            title="No Firebase Credentials Test",
            content="Publishing must still succeed without Firebase config.",
            students=[self.student],
        )

        with patch(
            "apps.notifications.firebase.is_firebase_initialized",
            return_value=False,
        ):
            with self.captureOnCommitCallbacks(execute=True):
                published = publish_announcement(
                    announcement=draft,
                    published_by=self.staff,
                )

        published.refresh_from_db()
        self.assertEqual(published.status, Announcement.Status.PUBLISHED)
        notification = Notification.objects.get(announcement=published)
        self.assertIsNone(notification.push_dispatched_at)
        self.assertTrue(
            NotificationReceipt.objects.filter(
                notification=notification,
                student=self.student,
            ).exists()
        )

    @override_settings(FCM_PUSH_ASYNC=True)
    def test_dispatch_notification_push_spawns_non_daemon_thread_when_async(self):
        with patch("apps.notifications.fcm.threading.Thread") as mock_thread_cls:
            mock_thread = MagicMock()
            mock_thread_cls.return_value = mock_thread
            dispatch_notification_push("00000000-0000-0000-0000-000000000001")

        mock_thread_cls.assert_called_once()
        _, kwargs = mock_thread_cls.call_args
        self.assertFalse(kwargs["daemon"])
        mock_thread.start.assert_called_once()
