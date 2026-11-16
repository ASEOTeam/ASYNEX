from datetime import date, timedelta
import uuid
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import RequestFactory, TestCase
from django.utils import timezone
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
from apps.announcements.models import (
    Announcement,
    AnnouncementGroupTarget,
    AnnouncementStudentTarget,
)
from apps.announcements.permissions import CanPublishAnnouncementPermission
from apps.announcements.services import (
    archive_announcement,
    can_user_publish_for_department,
    create_draft_announcement,
    get_unified_student_feed,
    publish_announcement,
)
from apps.organization.models import Department, DepartmentMembership


class AnnouncementsFoundationTests(TestCase):
    """
    Comprehensive test suite for TASK 15: Announcements Foundation (`apps.announcements`).
    Covers:
    - Announcement draft, publish, and archive lifecycle
    - Targeting (all students, multiple groups, multiple individual students)
    - Duplicate target prevention
    - Unified student feed across arbitrary/future departments without duplicates
    - RBAC (`announcements.publish`), active department membership, and scope isolation
    - Student publishing prohibition
    """

    @classmethod
    def setUpTestData(cls):
        # Departments (including an arbitrary future department)
        cls.dept_academic = Department.objects.create(
            code="ACADEMIC",
            name="Academic Affairs",
            is_active=True,
        )
        cls.dept_it = Department.objects.create(
            code="IT",
            name="IT Department",
            is_active=True,
        )
        cls.dept_future = Department.objects.create(
            code="CAREER_CENTER",
            name="Career & Alumni Center",
            is_active=True,
        )
        cls.dept_inactive = Department.objects.create(
            code="ARCHIVED_DEPT",
            name="Inactive Department",
            is_active=False,
        )

        # Staff & Teacher & Student users
        cls.academic_staff = User.objects.create_user(
            login_id="STF9001",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            first_name="Kamola",
            last_name="Yusupova",
            is_active=True,
        )
        cls.global_staff = User.objects.create_user(
            login_id="STF9002",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            first_name="Bobur",
            last_name="Ismoilov",
            is_active=True,
        )
        cls.no_perm_staff = User.objects.create_user(
            login_id="STF9003",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            first_name="Dilnoza",
            last_name="Karimova",
            is_active=True,
        )
        cls.student_1 = User.objects.create_user(
            login_id="S9001",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Aziz",
            last_name="Tursunov",
            is_active=True,
        )
        cls.student_2 = User.objects.create_user(
            login_id="S9002",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Malika",
            last_name="Sobirova",
            is_active=True,
        )
        cls.student_3 = User.objects.create_user(
            login_id="S9003",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Temur",
            last_name="Qodirov",
            is_active=True,
        )

        # Department memberships
        DepartmentMembership.objects.create(
            user=cls.academic_staff,
            department=cls.dept_academic,
            is_active=True,
        )
        # academic_staff is also a member of dept_it, but lacks publish role in dept_it
        DepartmentMembership.objects.create(
            user=cls.academic_staff,
            department=cls.dept_it,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=cls.global_staff,
            department=cls.dept_future,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=cls.no_perm_staff,
            department=cls.dept_it,
            is_active=True,
        )

        # RBAC setup
        cls.publish_perm, _ = Permission.objects.get_or_create(
            code=SystemPermissions.ANNOUNCEMENTS_PUBLISH,
            defaults={"name": "Publish Announcements"},
        )
        cls.dept_publisher_role = Role.objects.create(
            code="dept_announcer",
            name="Department Announcer",
            scope=Role.Scope.DEPARTMENT,
            is_active=True,
        )
        RolePermission.objects.create(
            role=cls.dept_publisher_role,
            permission=cls.publish_perm,
        )
        cls.global_publisher_role = Role.objects.create(
            code="global_announcer",
            name="Global Announcer",
            scope=Role.Scope.GLOBAL,
            is_active=True,
        )
        RolePermission.objects.create(
            role=cls.global_publisher_role,
            permission=cls.publish_perm,
        )

        RoleAssignment.objects.create(
            user=cls.academic_staff,
            role=cls.dept_publisher_role,
            department=cls.dept_academic,
            is_active=True,
        )
        RoleAssignment.objects.create(
            user=cls.global_staff,
            role=cls.global_publisher_role,
            department=None,
            is_active=True,
        )

        # Academic term & groups
        cls.term = AcademicTerm.objects.create(
            name="2026-2027 Fall Announcements",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 1, 31),
            is_active=True,
        )
        cls.group_23e = AcademicGroup.objects.create(
            code="23E",
            name="Group 23E",
            academic_term=cls.term,
            is_active=True,
        )
        cls.group_n3c = AcademicGroup.objects.create(
            code="N3C",
            name="Group N3C",
            academic_term=cls.term,
            is_active=True,
        )
        cls.group_other = AcademicGroup.objects.create(
            code="24B",
            name="Group 24B",
            academic_term=cls.term,
            is_active=True,
        )

        # student_1 belongs to both 23E and N3C; student_2 belongs to 24B; student_3 has no group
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
        StudentGroupMembership.objects.create(
            student=cls.student_2,
            academic_group=cls.group_other,
            enrollment_date=date(2026, 9, 1),
            is_active=True,
        )

    def test_draft_publish_and_archive_lifecycle(self):
        """
        Verify draft creation, target requirement before publishing, publishing,
        and archiving lifecycle.
        """
        draft = create_draft_announcement(
            department=self.dept_academic,
            author=self.academic_staff,
            title="  Final Exam Schedule  ",
            content="  Please check your timetable for exam rooms.  ",
            target_all_students=False,
        )
        self.assertEqual(draft.status, Announcement.Status.DRAFT)
        self.assertIsNone(draft.published_at)
        self.assertEqual(draft.title, "Final Exam Schedule")
        self.assertEqual(draft.content, "Please check your timetable for exam rooms.")

        # Cannot publish without any target
        with self.assertRaises(ValidationError):
            publish_announcement(
                announcement=draft,
                published_by=self.academic_staff,
            )

        # Add a group target and publish
        AnnouncementGroupTarget.objects.create(
            announcement=draft,
            academic_group=self.group_23e,
        )
        published = publish_announcement(
            announcement=draft,
            published_by=self.academic_staff,
        )
        self.assertEqual(published.status, Announcement.Status.PUBLISHED)
        self.assertIsNotNone(published.published_at)

        # Archive announcement
        archived = archive_announcement(
            announcement=published,
            archived_by=self.academic_staff,
        )
        self.assertEqual(archived.status, Announcement.Status.ARCHIVED)

        # Archived announcement cannot be published directly
        with self.assertRaises(ValidationError):
            publish_announcement(
                announcement=archived,
                published_by=self.academic_staff,
            )

    def test_targeting_and_duplicate_prevention(self):
        """
        Verify targeting all students, multiple groups, and multiple students,
        while preventing duplicate group/student targets and invalid recipients.
        """
        ann = create_draft_announcement(
            department=self.dept_academic,
            author=self.academic_staff,
            title="Scholarship Application",
            content="Submit your documents by Friday.",
            academic_groups=[self.group_23e, self.group_23e, self.group_n3c],
            students=[self.student_1, self.student_1, self.student_2],
        )
        self.assertEqual(ann.group_targets.count(), 2)
        self.assertEqual(ann.student_targets.count(), 2)

        # Direct duplicate group target is rejected
        with self.assertRaises(ValidationError):
            AnnouncementGroupTarget.objects.create(
                announcement=ann,
                academic_group=self.group_23e,
            )

        # Direct duplicate student target is rejected
        with self.assertRaises(ValidationError):
            AnnouncementStudentTarget.objects.create(
                announcement=ann,
                student=self.student_1,
            )

        # Non-student account cannot be targeted as a student recipient
        with self.assertRaises(ValidationError):
            AnnouncementStudentTarget.objects.create(
                announcement=ann,
                student=self.academic_staff,
            )

    def test_unified_student_feed_across_departments_without_duplicates(self):
        """
        Verify that published announcements from multiple dynamic departments
        appear in ONE unified feed for a student, deduplicated even when
        matched by multiple groups and direct student targeting.
        """
        # 1. Published by ACADEMIC targeting all students
        ann_all = create_draft_announcement(
            department=self.dept_academic,
            author=self.academic_staff,
            title="University Holiday Notice",
            content="Campus closed next Monday.",
            target_all_students=True,
        )
        publish_announcement(announcement=ann_all, published_by=self.academic_staff)

        # 2. Published by CAREER_CENTER (future/arbitrary dept) targeting both of student_1's
        # groups AND student_1 directly -> must appear ONLY ONCE in student_1's feed!
        ann_multi = create_draft_announcement(
            department=self.dept_future,
            author=self.global_staff,
            title="Tech Career Fair",
            content="Bring your CV to the main hall.",
            academic_groups=[self.group_23e, self.group_n3c],
            students=[self.student_1],
        )
        publish_announcement(announcement=ann_multi, published_by=self.global_staff)

        # 3. Published by ACADEMIC targeting only group_other (24B) -> NOT visible to student_1
        ann_other_group = create_draft_announcement(
            department=self.dept_academic,
            author=self.academic_staff,
            title="24B Lab Rescheduled",
            content="Moved to Room B-202.",
            academic_groups=[self.group_other],
        )
        publish_announcement(
            announcement=ann_other_group,
            published_by=self.academic_staff,
        )

        # 4. Draft targeting all students -> NOT visible in student feed
        create_draft_announcement(
            department=self.dept_academic,
            author=self.academic_staff,
            title="Unpublished Draft",
            content="Still editing.",
            target_all_students=True,
        )

        # Unified feed for student_1: ann_all + ann_multi (2 items total, no duplicates)
        feed_s1 = list(get_unified_student_feed(self.student_1))
        self.assertEqual(len(feed_s1), 2)
        self.assertEqual({a.id for a in feed_s1}, {ann_all.id, ann_multi.id})

        # Unified feed for student_2 (group 24B): ann_all + ann_other_group
        feed_s2 = list(get_unified_student_feed(self.student_2))
        self.assertEqual(len(feed_s2), 2)
        self.assertEqual({a.id for a in feed_s2}, {ann_all.id, ann_other_group.id})

        # Unified feed for student_3 (no group): only ann_all
        feed_s3 = list(get_unified_student_feed(self.student_3))
        self.assertEqual(len(feed_s3), 1)
        self.assertEqual(feed_s3[0].id, ann_all.id)

        # Non-student gets empty feed
        self.assertEqual(list(get_unified_student_feed(self.academic_staff)), [])

    def test_security_rbac_department_membership_and_scope_isolation(self):
        """
        Verify strict authorization rules:
        - Requires `announcements.publish` RBAC permission.
        - Requires active `DepartmentMembership` in the target department.
        - Staff cannot publish on behalf of unauthorized departments.
        - Students cannot publish announcements.
        """
        # 1. academic_staff authorized for dept_academic, NOT for dept_it or dept_future
        self.assertTrue(
            can_user_publish_for_department(self.academic_staff, self.dept_academic)
        )
        self.assertFalse(
            can_user_publish_for_department(self.academic_staff, self.dept_it)
        )
        self.assertFalse(
            can_user_publish_for_department(self.academic_staff, self.dept_future)
        )

        with self.assertRaises(PermissionDenied):
            create_draft_announcement(
                department=self.dept_it,
                author=self.academic_staff,
                title="Unauthorized IT Notice",
                content="Should fail.",
                target_all_students=True,
            )

        # 2. global_staff has global `announcements.publish` + membership in dept_future,
        #    but NO membership in dept_academic -> blocked from publishing for dept_academic!
        self.assertTrue(
            can_user_publish_for_department(self.global_staff, self.dept_future)
        )
        self.assertFalse(
            can_user_publish_for_department(self.global_staff, self.dept_academic)
        )
        with self.assertRaises(PermissionDenied):
            create_draft_announcement(
                department=self.dept_academic,
                author=self.global_staff,
                title="Unauthorized Academic Notice",
                content="Should fail due to missing department membership.",
                target_all_students=True,
            )

        # 3. no_perm_staff has membership in dept_it but NO `announcements.publish` -> denied
        self.assertFalse(
            can_user_publish_for_department(self.no_perm_staff, self.dept_it)
        )

        # 4. Inactive department -> denied even for global staff or superuser
        self.assertFalse(
            can_user_publish_for_department(self.global_staff, self.dept_inactive)
        )

        # 5. Inactive membership -> denied
        membership = DepartmentMembership.objects.get(
            user=self.academic_staff,
            department=self.dept_academic,
        )
        membership.is_active = False
        membership.save()
        self.assertFalse(
            can_user_publish_for_department(self.academic_staff, self.dept_academic)
        )
        membership.is_active = True
        membership.save()

        # 6. Students can NEVER publish announcements
        self.assertFalse(
            can_user_publish_for_department(self.student_1, self.dept_academic)
        )
        with self.assertRaises(PermissionDenied):
            create_draft_announcement(
                department=self.dept_academic,
                author=self.student_1,
                title="Student Notice",
                content="Should fail.",
                target_all_students=True,
            )
        with self.assertRaises(ValidationError):
            Announcement.objects.create(
                department=self.dept_academic,
                author=self.student_1,
                title="Direct Model Bypass",
                content="Should fail.",
                target_all_students=True,
            )

        # 7. DRF permission class check
        factory = RequestFactory()
        perm = CanPublishAnnouncementPermission()

        req_staff = factory.post("/fake-announcements/")
        req_staff.user = self.academic_staff
        self.assertTrue(
            perm.has_object_permission(req_staff, None, self.dept_academic)
        )
        self.assertFalse(
            perm.has_object_permission(req_staff, None, self.dept_it)
        )

        req_student = factory.post("/fake-announcements/")
        req_student.user = self.student_1
        self.assertFalse(perm.has_permission(req_student, None))
        self.assertFalse(
            perm.has_object_permission(req_student, None, self.dept_academic)
        )


class AnnouncementsRESTAPITests(TestCase):
    """
    Comprehensive API and security test suite for TASK 16: Announcements REST API.
    Covers:
    1. POST /api/v1/announcements/
    2. POST /api/v1/announcements/{id}/publish/
    3. POST /api/v1/announcements/{id}/archive/
    4. GET /api/v1/me/announcements/
    5. GET /api/v1/me/announcements/{id}/
    """

    @classmethod
    def setUpTestData(cls):
        cls.dept_academic = Department.objects.create(
            code="ACAD_API",
            name="Academic Affairs API",
            is_active=True,
        )
        cls.dept_it = Department.objects.create(
            code="IT_API",
            name="IT Department API",
            is_active=True,
        )
        cls.dept_career = Department.objects.create(
            code="CAREER_API",
            name="Career Center API",
            is_active=True,
        )

        cls.academic_staff = User.objects.create_user(
            login_id="STF9101",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            first_name="Dilrabo",
            last_name="Azimova",
            is_active=True,
        )
        cls.global_staff = User.objects.create_user(
            login_id="STF9102",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            first_name="Sardor",
            last_name="Bekmurodov",
            is_active=True,
        )
        cls.no_perm_staff = User.objects.create_user(
            login_id="STF9103",
            password="StaffPassword123!",
            user_type=User.UserType.STAFF,
            first_name="Nodira",
            last_name="Xamidova",
            is_active=True,
        )
        cls.student_1 = User.objects.create_user(
            login_id="S9101",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Jasur",
            last_name="Olimov",
            is_active=True,
        )
        cls.student_2 = User.objects.create_user(
            login_id="S9102",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Madina",
            last_name="Raximova",
            is_active=True,
        )

        # Memberships
        DepartmentMembership.objects.create(
            user=cls.academic_staff,
            department=cls.dept_academic,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=cls.academic_staff,
            department=cls.dept_it,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=cls.global_staff,
            department=cls.dept_career,
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=cls.no_perm_staff,
            department=cls.dept_it,
            is_active=True,
        )

        # RBAC
        cls.publish_perm, _ = Permission.objects.get_or_create(
            code=SystemPermissions.ANNOUNCEMENTS_PUBLISH,
            defaults={"name": "Publish Announcements"},
        )
        cls.dept_role = Role.objects.create(
            code="api_dept_announcer",
            name="API Department Announcer",
            scope=Role.Scope.DEPARTMENT,
            is_active=True,
        )
        RolePermission.objects.create(role=cls.dept_role, permission=cls.publish_perm)

        cls.global_role = Role.objects.create(
            code="api_global_announcer",
            name="API Global Announcer",
            scope=Role.Scope.GLOBAL,
            is_active=True,
        )
        RolePermission.objects.create(
            role=cls.global_role, permission=cls.publish_perm
        )

        RoleAssignment.objects.create(
            user=cls.academic_staff,
            role=cls.dept_role,
            department=cls.dept_academic,
            is_active=True,
        )
        RoleAssignment.objects.create(
            user=cls.global_staff,
            role=cls.global_role,
            department=None,
            is_active=True,
        )

        # Term & groups
        cls.term = AcademicTerm.objects.create(
            name="2026-2027 Fall Ann API",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 1, 31),
            is_active=True,
        )
        cls.group_23e = AcademicGroup.objects.create(
            code="23E-API",
            name="Group 23E API",
            academic_term=cls.term,
            is_active=True,
        )
        cls.group_n3c = AcademicGroup.objects.create(
            code="N3C-API",
            name="Group N3C API",
            academic_term=cls.term,
            is_active=True,
        )
        cls.group_inactive = AcademicGroup.objects.create(
            code="OLD-API",
            name="Inactive Group API",
            academic_term=cls.term,
            is_active=False,
        )

        StudentGroupMembership.objects.create(
            student=cls.student_1,
            academic_group=cls.group_23e,
            enrollment_date=date(2026, 9, 1),
            is_active=True,
        )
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

    def test_authorization_department_isolation_and_author_spoofing_prevention(self):
        """
        Verify:
        - Unauthenticated -> 401
        - Students -> 403 on create/publish/archive
        - Staff without permission or without target department authorization -> 403
        - Client-provided `author` is ignored; `author` is always `request.user`
        - Invalid targets (inactive group, non-student recipient) -> 400
        """
        create_url = "/api/v1/announcements/"
        valid_payload = {
            "department": str(self.dept_academic.id),
            "author": str(self.global_staff.id),  # spoof attempt must be ignored
            "title": "Academic Calendar Update",
            "content": "Midterm week starts October 19.",
            "academic_groups": [str(self.group_23e.id), str(self.group_23e.id)],
            "students": [str(self.student_1.id), str(self.student_1.id)],
        }

        # 1. Unauthenticated -> 401
        self.assertEqual(
            APIClient().post(create_url, valid_payload, format="json").status_code,
            401,
        )

        # 2. Student -> 403
        self.assertEqual(
            self._jwt_client(self.student_1)
            .post(create_url, valid_payload, format="json")
            .status_code,
            403,
        )

        # 3. Staff without `announcements.publish` -> 403
        self.assertEqual(
            self._jwt_client(self.no_perm_staff)
            .post(
                create_url,
                {
                    "department": str(self.dept_it.id),
                    "title": "Test",
                    "content": "Body",
                    "target_all_students": True,
                },
                format="json",
            )
            .status_code,
            403,
        )

        # 4. Department isolation: academic_staff cannot create for dept_it
        self.assertEqual(
            self._jwt_client(self.academic_staff)
            .post(
                create_url,
                {
                    "department": str(self.dept_it.id),
                    "title": "IT Maintenance",
                    "content": "Unauthorized department attempt.",
                    "target_all_students": True,
                },
                format="json",
            )
            .status_code,
            403,
        )

        # 5. Global staff without membership in dept_academic cannot create for dept_academic
        self.assertEqual(
            self._jwt_client(self.global_staff)
            .post(create_url, valid_payload, format="json")
            .status_code,
            403,
        )

        # 6. Invalid targets -> 400
        acad_client = self._jwt_client(self.academic_staff)
        res_inactive_grp = acad_client.post(
            create_url,
            {
                "department": str(self.dept_academic.id),
                "title": "Bad Group",
                "content": "Inactive group target",
                "academic_groups": [str(self.group_inactive.id)],
            },
            format="json",
        )
        self.assertEqual(res_inactive_grp.status_code, 400)

        res_non_student = acad_client.post(
            create_url,
            {
                "department": str(self.dept_academic.id),
                "title": "Bad Recipient",
                "content": "Non-student recipient",
                "students": [str(self.global_staff.id)],
            },
            format="json",
        )
        self.assertEqual(res_non_student.status_code, 400)

        # 7. Authorized staff creates draft; author is request.user and targets are deduped
        res_ok = acad_client.post(create_url, valid_payload, format="json")
        self.assertEqual(res_ok.status_code, 201)
        self.assertEqual(res_ok.data["status"], "draft")
        self.assertEqual(res_ok.data["author"], self.academic_staff.id)
        self.assertEqual(len(res_ok.data["academic_groups"]), 1)
        self.assertEqual(len(res_ok.data["students"]), 1)

    def test_announcement_lifecycle_publish_duplicate_prevention_and_archive(self):
        """
        Verify draft -> publish -> duplicate publish rejected (400) -> archive ->
        re-publish archived rejected (400), plus cross-department publish/archive denial.
        """
        acad_client = self._jwt_client(self.academic_staff)
        global_client = self._jwt_client(self.global_staff)
        stu_client = self._jwt_client(self.student_1)

        # Create draft without targets first
        res_no_target = acad_client.post(
            "/api/v1/announcements/",
            {
                "department": str(self.dept_academic.id),
                "title": "Empty Target Draft",
                "content": "Will fail on publish until targeted.",
            },
            format="json",
        )
        self.assertEqual(res_no_target.status_code, 201)
        no_target_id = res_no_target.data["id"]

        # Publishing without targets -> 400
        self.assertEqual(
            acad_client.post(
                f"/api/v1/announcements/{no_target_id}/publish/"
            ).status_code,
            400,
        )

        # Create targeted draft
        res_draft = acad_client.post(
            "/api/v1/announcements/",
            {
                "department": str(self.dept_academic.id),
                "title": "Registration Deadline",
                "content": "Course add/drop closes Friday.",
                "target_all_students": True,
            },
            format="json",
        )
        self.assertEqual(res_draft.status_code, 201)
        ann_id = res_draft.data["id"]

        publish_url = f"/api/v1/announcements/{ann_id}/publish/"
        archive_url = f"/api/v1/announcements/{ann_id}/archive/"

        # Student and unauthorized staff from another department cannot publish/archive
        self.assertEqual(stu_client.post(publish_url).status_code, 403)
        self.assertEqual(global_client.post(publish_url).status_code, 403)
        self.assertEqual(stu_client.post(archive_url).status_code, 403)
        self.assertEqual(global_client.post(archive_url).status_code, 403)

        # Authorized staff publishes -> 200 OK
        res_pub = acad_client.post(publish_url)
        self.assertEqual(res_pub.status_code, 200)
        self.assertEqual(res_pub.data["status"], "published")
        self.assertIsNotNone(res_pub.data["published_at"])

        # Duplicate publishing is prevented -> 400 Bad Request
        res_dup_pub = acad_client.post(publish_url)
        self.assertEqual(res_dup_pub.status_code, 400)

        # Archive -> 200 OK
        res_arch = acad_client.post(archive_url)
        self.assertEqual(res_arch.status_code, 200)
        self.assertEqual(res_arch.data["status"], "archived")

        # Publishing archived announcement -> 400 Bad Request
        self.assertEqual(acad_client.post(publish_url).status_code, 400)

    def test_unified_student_feed_targeting_pagination_private_access_and_queries(self):
        """
        Verify `GET /api/v1/me/announcements/` and `GET /api/v1/me/announcements/{id}/`:
        - Unified feed across multiple departments (all-student, group, individual)
        - Newest-first ordering and pagination
        - Private announcement access control (403 for draft/archived/other-student)
        - Non-student blocked (403), unauthenticated blocked (401)
        - Constant SQL query count (no N+1)
        """
        now = timezone.now()

        # 1. Older all-student announcement from dept_academic
        ann_all = Announcement.objects.create(
            department=self.dept_academic,
            author=self.academic_staff,
            title="Oldest All-Student Notice",
            content="Welcome to Fall Semester.",
            status=Announcement.Status.PUBLISHED,
            target_all_students=True,
            published_at=now - timedelta(days=2),
        )

        # 2. Middle group-targeted announcement from dept_career (group_23e -> student_1)
        ann_group = Announcement.objects.create(
            department=self.dept_career,
            author=self.global_staff,
            title="23E Internship Workshop",
            content="Room C-301 at 14:00.",
            status=Announcement.Status.PUBLISHED,
            target_all_students=False,
            published_at=now - timedelta(days=1),
        )
        AnnouncementGroupTarget.objects.create(
            announcement=ann_group,
            academic_group=self.group_23e,
        )

        # 3. Newest individual-targeted announcement from dept_academic (student_1 only)
        ann_private_s1 = Announcement.objects.create(
            department=self.dept_academic,
            author=self.academic_staff,
            title="Personal Transcript Ready",
            content="Please pick up your signed transcript.",
            status=Announcement.Status.PUBLISHED,
            target_all_students=False,
            published_at=now,
        )
        AnnouncementStudentTarget.objects.create(
            announcement=ann_private_s1,
            student=self.student_1,
        )

        # 4. Private announcement for student_2 only (must NOT be visible to student_1)
        ann_private_s2 = Announcement.objects.create(
            department=self.dept_academic,
            author=self.academic_staff,
            title="Private Notice for Student 2",
            content="Confidential.",
            status=Announcement.Status.PUBLISHED,
            target_all_students=False,
            published_at=now,
        )
        AnnouncementStudentTarget.objects.create(
            announcement=ann_private_s2,
            student=self.student_2,
        )

        # 5. Draft and archived announcements (must NOT be visible to anyone)
        ann_draft = Announcement.objects.create(
            department=self.dept_academic,
            author=self.academic_staff,
            title="Draft All Students",
            content="Not published yet.",
            status=Announcement.Status.DRAFT,
            target_all_students=True,
        )
        ann_archived = Announcement.objects.create(
            department=self.dept_academic,
            author=self.academic_staff,
            title="Archived All Students",
            content="Old archived notice.",
            status=Announcement.Status.ARCHIVED,
            target_all_students=True,
            published_at=now - timedelta(days=5),
        )

        feed_url = "/api/v1/me/announcements/"
        self.assertEqual(APIClient().get(feed_url).status_code, 401)
        self.assertEqual(
            self._jwt_client(self.academic_staff).get(feed_url).status_code,
            403,
        )

        stu1_client = self._jwt_client(self.student_1)

        # Unified feed query count check (constant queries, no N+1)
        with self.assertNumQueries(3):
            res_p1 = stu1_client.get(f"{feed_url}?page=1&page_size=2")
        self.assertEqual(res_p1.status_code, 200)
        self.assertEqual(res_p1.data["count"], 3)
        self.assertIsNotNone(res_p1.data["next"])
        self.assertIsNone(res_p1.data["previous"])
        self.assertEqual(len(res_p1.data["results"]), 2)
        # Newest-first ordering: ann_private_s1 -> ann_group -> ann_all
        self.assertEqual(res_p1.data["results"][0]["id"], str(ann_private_s1.id))
        self.assertEqual(res_p1.data["results"][1]["id"], str(ann_group.id))

        res_p2 = stu1_client.get(f"{feed_url}?page=2&page_size=2")
        self.assertEqual(res_p2.status_code, 200)
        self.assertEqual(len(res_p2.data["results"]), 1)
        self.assertEqual(res_p2.data["results"][0]["id"], str(ann_all.id))

        # Detail endpoint: authorized recipient -> 200 OK
        res_detail = stu1_client.get(f"{feed_url}{ann_private_s1.id}/")
        self.assertEqual(res_detail.status_code, 200)
        self.assertEqual(res_detail.data["title"], "Personal Transcript Ready")

        # Detail endpoint: private to student_2, draft, or archived -> 403 Forbidden
        self.assertEqual(
            stu1_client.get(f"{feed_url}{ann_private_s2.id}/").status_code,
            403,
        )
        self.assertEqual(
            stu1_client.get(f"{feed_url}{ann_draft.id}/").status_code,
            403,
        )
        self.assertEqual(
            stu1_client.get(f"{feed_url}{ann_archived.id}/").status_code,
            403,
        )

        # Non-existent UUID -> 404 Not Found
        self.assertEqual(
            stu1_client.get(f"{feed_url}{uuid.uuid4()}/").status_code,
            404,
        )
