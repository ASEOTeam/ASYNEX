from datetime import date
from unittest.mock import patch
from django.contrib.admin.sites import AdminSite
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from django.test import TestCase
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
from apps.notifications.models import Device, Notification, NotificationReceipt
from apps.organization.models import Department, DepartmentMembership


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
