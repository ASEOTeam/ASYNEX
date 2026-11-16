from datetime import date, time
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from apps.academics.models import (
    AcademicGroup,
    AcademicTerm,
    CourseOffering,
    StudentGroupMembership,
    Subject,
)
from apps.access_control.models import Role, SystemPermissions
from apps.access_control.services import (
    assign_permission_to_role,
    assign_role,
    ensure_default_permissions,
)
from apps.attendance.models import AttendanceRecord, AttendanceSession
from apps.attendance.services import (
    can_teacher_mark_lesson_attendance,
    open_attendance_session,
    record_student_attendance,
)
from apps.timetable.models import (
    BellSchedule,
    Room,
    WeeklyLessonGroup,
    WeeklyLessonRule,
    WeeklyLessonTeacher,
)

User = get_user_model()


class AttendanceFoundationTests(TestCase):
    """
    Test suite for TASK 11: Attendance Foundation (`AttendanceSession`,
    `AttendanceRecord`, roster deduplication, eligibility validation, and RBAC integration).
    """

    def setUp(self):
        ensure_default_permissions()

        self.term_fall = AcademicTerm.objects.create(
            name="2026-2027 Fall Semester",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 1, 15),
            is_active=True,
        )

        self.subject_cs = Subject.objects.create(
            code="CS101",
            name="Introduction to Programming",
            credits=4,
        )
        self.offering_cs = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_fall,
            code="CS101-A",
        )

        self.group_23e = AcademicGroup.objects.create(
            code="23E",
            name="Engineering Cohort 23E",
            academic_term=self.term_fall,
        )
        self.group_23f = AcademicGroup.objects.create(
            code="23F",
            name="Engineering Cohort 23F",
            academic_term=self.term_fall,
        )
        self.group_other = AcademicGroup.objects.create(
            code="99Z",
            name="Unassigned Cohort 99Z",
            academic_term=self.term_fall,
        )

        self.student_1 = User.objects.create_user(
            login_id="STU_ATT_01",
            password="StudentPassword!2026",
            first_name="Sardor",
            last_name="Aliyev",
            user_type=User.UserType.STUDENT,
        )
        self.student_2 = User.objects.create_user(
            login_id="STU_ATT_02",
            password="StudentPassword!2026",
            first_name="Madina",
            last_name="Karimova",
            user_type=User.UserType.STUDENT,
        )
        self.student_3 = User.objects.create_user(
            login_id="STU_ATT_03",
            password="StudentPassword!2026",
            first_name="Bekzod",
            last_name="Usmonov",
            user_type=User.UserType.STUDENT,
        )
        self.student_unassigned = User.objects.create_user(
            login_id="STU_ATT_99",
            password="StudentPassword!2026",
            first_name="Otabek",
            last_name="Xolmatov",
            user_type=User.UserType.STUDENT,
        )

        self.teacher_assigned = User.objects.create_user(
            login_id="TCH_ATT_01",
            password="TeacherPassword!2026",
            first_name="Anvar",
            last_name="Qodirov",
            user_type=User.UserType.TEACHER,
        )
        self.teacher_unassigned = User.objects.create_user(
            login_id="TCH_ATT_02",
            password="TeacherPassword!2026",
            first_name="Dilshod",
            last_name="Nazarov",
            user_type=User.UserType.TEACHER,
        )

        # Group memberships:
        # student_1 & student_2 in 23E; student_3 in 23F; student_unassigned in 99Z
        self.mem_s1_23e = StudentGroupMembership.objects.create(
            student=self.student_1,
            academic_group=self.group_23e,
            is_active=True,
        )
        self.mem_s2_23e = StudentGroupMembership.objects.create(
            student=self.student_2,
            academic_group=self.group_23e,
            is_active=True,
        )
        self.mem_s3_23f = StudentGroupMembership.objects.create(
            student=self.student_3,
            academic_group=self.group_23f,
            is_active=True,
        )
        StudentGroupMembership.objects.create(
            student=self.student_unassigned,
            academic_group=self.group_other,
            is_active=True,
        )

        self.room_101 = Room.objects.create(
            code="A-101",
            name="Lecture Hall 101",
            capacity=120,
        )
        self.bell_schedule = BellSchedule.create_default_schedule(
            name="Fall 2026 Standard Schedule",
            academic_term=self.term_fall,
            first_start_time=time(8, 0),
        )
        self.period_1 = self.bell_schedule.periods.get(period_number=1)

        # Monday lesson shared by 23E and 23F
        self.monday_lesson = WeeklyLessonRule.objects.create(
            course_offering=self.offering_cs,
            room=self.room_101,
            period=self.period_1,
            weekday=WeeklyLessonRule.Weekday.MONDAY,
        )
        WeeklyLessonGroup.objects.create(
            lesson_rule=self.monday_lesson,
            academic_group=self.group_23e,
        )
        WeeklyLessonGroup.objects.create(
            lesson_rule=self.monday_lesson,
            academic_group=self.group_23f,
        )
        WeeklyLessonTeacher.objects.create(
            lesson_rule=self.monday_lesson,
            teacher=self.teacher_assigned,
        )

    def test_session_creation_date_weekday_term_validation_and_no_duplicates(self):
        """
        AttendanceSession validates lesson_date against AcademicTerm and weekday,
        prevents duplicate sessions for the same lesson and date, and does not
        automatically mark unrecorded students absent.
        """
        # 2026-10-05 is a Monday inside Fall 2026
        session = AttendanceSession.objects.create(
            lesson_rule=self.monday_lesson,
            lesson_date=date(2026, 10, 5),
            opened_by=self.teacher_assigned,
        )
        self.assertEqual(session.status, AttendanceSession.SessionStatus.OPEN)
        # Unrecorded students are NOT automatically marked absent
        self.assertEqual(session.records.count(), 0)

        # Duplicate session for the same lesson_rule and lesson_date must fail
        with self.assertRaises(ValidationError):
            AttendanceSession.objects.create(
                lesson_rule=self.monday_lesson,
                lesson_date=date(2026, 10, 5),
            )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                AttendanceSession.objects.bulk_create(
                    [
                        AttendanceSession(
                            lesson_rule=self.monday_lesson,
                            lesson_date=date(2026, 10, 5),
                        )
                    ]
                )

        # Wrong weekday (2026-10-06 is Tuesday, lesson is Monday) must fail
        with self.assertRaises(ValidationError):
            AttendanceSession.objects.create(
                lesson_rule=self.monday_lesson,
                lesson_date=date(2026, 10, 6),
            )

        # Date outside AcademicTerm (2026-08-03 is Monday before term start 2026-09-01) must fail
        with self.assertRaises(ValidationError):
            AttendanceSession.objects.create(
                lesson_rule=self.monday_lesson,
                lesson_date=date(2026, 8, 3),
            )

    def test_attendance_records_statuses_duplicates_and_student_eligibility(self):
        """
        AttendanceRecord supports present, absent, late, and excused statuses,
        prevents duplicate student records per session, and validates student
        group membership eligibility.
        """
        session = AttendanceSession.objects.create(
            lesson_rule=self.monday_lesson,
            lesson_date=date(2026, 10, 5),
        )

        rec_1 = AttendanceRecord.objects.create(
            session=session,
            student=self.student_1,
            status=AttendanceRecord.AttendanceStatus.PRESENT,
        )
        rec_2 = AttendanceRecord.objects.create(
            session=session,
            student=self.student_2,
            status=AttendanceRecord.AttendanceStatus.LATE,
            note="Arrived 10 minutes late",
        )
        rec_3 = AttendanceRecord.objects.create(
            session=session,
            student=self.student_3,
            status=AttendanceRecord.AttendanceStatus.EXCUSED,
            note="Medical certificate provided",
        )

        self.assertEqual(rec_1.status, "present")
        self.assertEqual(rec_2.status, "late")
        self.assertEqual(rec_3.status, "excused")

        # Update status to absent
        rec_1.status = AttendanceRecord.AttendanceStatus.ABSENT
        rec_1.save()
        self.assertEqual(rec_1.status, "absent")

        # Duplicate record for the same student in the same session must fail
        with self.assertRaises(ValidationError):
            AttendanceRecord.objects.create(
                session=session,
                student=self.student_1,
                status=AttendanceRecord.AttendanceStatus.PRESENT,
            )

        # Student not belonging to any group assigned to this lesson must fail
        with self.assertRaises(ValidationError):
            AttendanceRecord.objects.create(
                session=session,
                student=self.student_unassigned,
                status=AttendanceRecord.AttendanceStatus.PRESENT,
            )

        # Teacher cannot be recorded as a student in AttendanceRecord
        with self.assertRaises(ValidationError):
            AttendanceRecord.objects.create(
                session=session,
                student=self.teacher_assigned,
                status=AttendanceRecord.AttendanceStatus.PRESENT,
            )

    def test_multiple_groups_shared_lesson_roster_deduplication(self):
        """
        When a lesson is shared by multiple groups (23E and 23F) and a student
        belongs to both groups, get_eligible_roster() returns the student only once.
        """
        # Enroll student_1 into 23F as well as 23E
        StudentGroupMembership.objects.create(
            student=self.student_1,
            academic_group=self.group_23f,
            is_active=True,
        )

        session = AttendanceSession.objects.create(
            lesson_rule=self.monday_lesson,
            lesson_date=date(2026, 10, 5),
        )

        roster = list(session.get_eligible_roster())
        self.assertEqual(len(roster), 3)
        self.assertCountEqual(
            roster,
            [self.student_1, self.student_2, self.student_3],
        )

    def test_historical_attendance_records_preserved_after_membership_deactivation(self):
        """
        Deactivating a student's group membership preserves historical attendance
        records and allows updating notes on existing historical records.
        """
        session = AttendanceSession.objects.create(
            lesson_rule=self.monday_lesson,
            lesson_date=date(2026, 10, 5),
        )
        record = AttendanceRecord.objects.create(
            session=session,
            student=self.student_1,
            status=AttendanceRecord.AttendanceStatus.PRESENT,
        )

        # Student later leaves group 23E
        self.mem_s1_23e.is_active = False
        self.mem_s1_23e.save()

        # Historical record still exists and can have its note updated
        record.refresh_from_db()
        record.note = "Verified historical attendance"
        record.save()
        self.assertEqual(record.note, "Verified historical attendance")

    def test_rbac_integration_for_authorized_teachers(self):
        """
        Only teachers who hold the 'attendance.mark' RBAC permission AND are assigned
        to the lesson (or its CourseOffering) can open sessions and mark attendance
        via the attendance service layer.
        """
        from apps.access_control.models import Permission

        att_perm = Permission.objects.get(code=SystemPermissions.ATTENDANCE_MARK)
        teacher_role = Role.objects.create(
            code="TEACHER_ATTENDANCE",
            name="Teacher Attendance Marker",
            scope=Role.Scope.ANY,
        )
        assign_permission_to_role(role=teacher_role, permission=att_perm)

        # Before RBAC role assignment, teacher_assigned cannot mark attendance
        self.assertFalse(
            can_teacher_mark_lesson_attendance(
                self.teacher_assigned,
                self.monday_lesson,
            )
        )

        # Grant role to both teachers; only teacher_assigned is assigned to monday_lesson
        assign_role(user=self.teacher_assigned, role=teacher_role)
        assign_role(user=self.teacher_unassigned, role=teacher_role)

        self.assertTrue(
            can_teacher_mark_lesson_attendance(
                self.teacher_assigned,
                self.monday_lesson,
            )
        )
        self.assertFalse(
            can_teacher_mark_lesson_attendance(
                self.teacher_unassigned,
                self.monday_lesson,
            )
        )

        # Unassigned teacher cannot open session
        with self.assertRaises(PermissionDenied):
            open_attendance_session(
                lesson_rule=self.monday_lesson,
                lesson_date=date(2026, 10, 12),
                opened_by=self.teacher_unassigned,
            )

        # Assigned teacher opens session and marks student_1 present
        session = open_attendance_session(
            lesson_rule=self.monday_lesson,
            lesson_date=date(2026, 10, 12),
            opened_by=self.teacher_assigned,
        )
        rec = record_student_attendance(
            session=session,
            student=self.student_1,
            status=AttendanceRecord.AttendanceStatus.PRESENT,
            marked_by=self.teacher_assigned,
        )
        self.assertEqual(rec.status, AttendanceRecord.AttendanceStatus.PRESENT)
        # Student 2 and Student 3 remain unrecorded (not auto-marked absent)
        self.assertEqual(session.records.count(), 1)

    def test_attendance_models_registered_in_django_admin(self):
        """Verify AttendanceSession and AttendanceRecord are registered in Django Admin."""
        self.assertIn(AttendanceSession, admin.site._registry)
        self.assertIn(AttendanceRecord, admin.site._registry)


class AttendanceRESTAPITests(APITestCase):
    """
    Test suite for TASK 12: Attendance REST APIs:
    - POST /api/v1/attendance/sessions/
    - GET  /api/v1/attendance/sessions/{id}/roster/
    - PUT  /api/v1/attendance/sessions/{id}/records/
    - GET  /api/v1/me/attendance/
    """

    def setUp(self):
        from apps.access_control.models import Permission

        ensure_default_permissions()

        self.term_fall = AcademicTerm.objects.create(
            name="2026-2027 Fall Semester",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 1, 15),
            is_active=True,
        )

        self.subject_cs = Subject.objects.create(
            code="CS101",
            name="Introduction to Programming",
            credits=4,
        )
        self.offering_cs = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_fall,
            code="CS101-A",
        )

        self.group_23e = AcademicGroup.objects.create(
            code="23E",
            name="Engineering Cohort 23E",
            academic_term=self.term_fall,
        )
        self.group_23f = AcademicGroup.objects.create(
            code="23F",
            name="Engineering Cohort 23F",
            academic_term=self.term_fall,
        )
        self.group_unassigned = AcademicGroup.objects.create(
            code="99Z",
            name="Unassigned Cohort 99Z",
            academic_term=self.term_fall,
        )

        self.student_1 = User.objects.create_user(
            login_id="STU_API_ATT_01",
            password="StudentPassword!2026",
            first_name="Sardor",
            last_name="Aliyev",
            user_type=User.UserType.STUDENT,
        )
        self.student_2 = User.objects.create_user(
            login_id="STU_API_ATT_02",
            password="StudentPassword!2026",
            first_name="Madina",
            last_name="Karimova",
            user_type=User.UserType.STUDENT,
        )
        self.student_3 = User.objects.create_user(
            login_id="STU_API_ATT_03",
            password="StudentPassword!2026",
            first_name="Bekzod",
            last_name="Usmonov",
            user_type=User.UserType.STUDENT,
        )
        self.student_outsider = User.objects.create_user(
            login_id="STU_API_ATT_99",
            password="StudentPassword!2026",
            first_name="Otabek",
            last_name="Xolmatov",
            user_type=User.UserType.STUDENT,
        )

        self.teacher_assigned = User.objects.create_user(
            login_id="TCH_API_ATT_01",
            password="TeacherPassword!2026",
            first_name="Anvar",
            last_name="Qodirov",
            user_type=User.UserType.TEACHER,
        )
        self.teacher_unassigned = User.objects.create_user(
            login_id="TCH_API_ATT_02",
            password="TeacherPassword!2026",
            first_name="Dilshod",
            last_name="Nazarov",
            user_type=User.UserType.TEACHER,
        )
        self.teacher_no_rbac = User.objects.create_user(
            login_id="TCH_API_ATT_03",
            password="TeacherPassword!2026",
            user_type=User.UserType.TEACHER,
        )

        # Grant RBAC 'attendance.mark' role to teacher_assigned and teacher_unassigned
        att_perm = Permission.objects.get(code=SystemPermissions.ATTENDANCE_MARK)
        self.teacher_role = Role.objects.create(
            code="TEACHER_ATTENDANCE_API",
            name="Teacher Attendance Role",
            scope=Role.Scope.ANY,
        )
        assign_permission_to_role(role=self.teacher_role, permission=att_perm)
        assign_role(user=self.teacher_assigned, role=self.teacher_role)
        assign_role(user=self.teacher_unassigned, role=self.teacher_role)

        # Group memberships: student_1 in both 23E and 23F; student_2 in 23E; student_3 in 23F
        self.mem_s1_23e = StudentGroupMembership.objects.create(
            student=self.student_1,
            academic_group=self.group_23e,
            is_active=True,
        )
        self.mem_s1_23f = StudentGroupMembership.objects.create(
            student=self.student_1,
            academic_group=self.group_23f,
            is_active=True,
        )
        self.mem_s2_23e = StudentGroupMembership.objects.create(
            student=self.student_2,
            academic_group=self.group_23e,
            is_active=True,
        )
        self.mem_s3_23f = StudentGroupMembership.objects.create(
            student=self.student_3,
            academic_group=self.group_23f,
            is_active=True,
        )
        StudentGroupMembership.objects.create(
            student=self.student_outsider,
            academic_group=self.group_unassigned,
            is_active=True,
        )

        self.room_101 = Room.objects.create(
            code="A-101",
            name="Lecture Hall 101",
            capacity=120,
        )
        self.bell_schedule = BellSchedule.create_default_schedule(
            name="Fall 2026 API Schedule",
            academic_term=self.term_fall,
            first_start_time=time(8, 0),
        )
        self.period_1 = self.bell_schedule.periods.get(period_number=1)

        self.monday_lesson = WeeklyLessonRule.objects.create(
            course_offering=self.offering_cs,
            room=self.room_101,
            period=self.period_1,
            weekday=WeeklyLessonRule.Weekday.MONDAY,
        )
        WeeklyLessonGroup.objects.create(
            lesson_rule=self.monday_lesson,
            academic_group=self.group_23e,
        )
        WeeklyLessonGroup.objects.create(
            lesson_rule=self.monday_lesson,
            academic_group=self.group_23f,
        )
        WeeklyLessonTeacher.objects.create(
            lesson_rule=self.monday_lesson,
            teacher=self.teacher_assigned,
        )
        WeeklyLessonTeacher.objects.create(
            lesson_rule=self.monday_lesson,
            teacher=self.teacher_no_rbac,
        )

        self.sessions_url = reverse("attendance:session-create")
        self.me_attendance_url = reverse("attendance_me:student-attendance-history")

    def _authenticate(self, user):
        access_token = str(RefreshToken.for_user(user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    def test_post_open_session_security_validation_and_duplicate_prevention(self):
        """
        POST /api/v1/attendance/sessions/:
        Enforces JWT auth, RBAC 'attendance.mark', teacher-to-lesson assignment,
        term/weekday validation, and duplicate session prevention.
        """
        payload = {
            "lesson_rule": str(self.monday_lesson.id),
            "lesson_date": "2026-10-05",
        }

        # 1. Unauthenticated -> 401
        resp_unauth = self.client.post(self.sessions_url, payload, format="json")
        self.assertEqual(resp_unauth.status_code, status.HTTP_401_UNAUTHORIZED)

        # 2. Student -> 403
        self._authenticate(self.student_1)
        resp_student = self.client.post(self.sessions_url, payload, format="json")
        self.assertEqual(resp_student.status_code, status.HTTP_403_FORBIDDEN)

        # 3. Assigned teacher WITHOUT 'attendance.mark' RBAC permission -> 403
        self._authenticate(self.teacher_no_rbac)
        resp_no_rbac = self.client.post(self.sessions_url, payload, format="json")
        self.assertEqual(resp_no_rbac.status_code, status.HTTP_403_FORBIDDEN)

        # 4. Teacher WITH 'attendance.mark' RBAC permission but NOT assigned to lesson -> 403
        self._authenticate(self.teacher_unassigned)
        resp_unassigned = self.client.post(self.sessions_url, payload, format="json")
        self.assertEqual(resp_unassigned.status_code, status.HTTP_403_FORBIDDEN)

        # 5. Authorized & assigned teacher -> 201 Created
        self._authenticate(self.teacher_assigned)
        resp_ok = self.client.post(self.sessions_url, payload, format="json")
        self.assertEqual(resp_ok.status_code, status.HTTP_201_CREATED)
        data = resp_ok.json()
        self.assertEqual(data["lesson_date"], "2026-10-05")
        self.assertEqual(data["status"], "open")
        self.assertEqual(data["course_offering_code"], "CS101-A")

        # 6. Duplicate session for same lesson and date -> 400 Bad Request
        resp_dup = self.client.post(self.sessions_url, payload, format="json")
        self.assertEqual(resp_dup.status_code, status.HTTP_400_BAD_REQUEST)

        # 7. Wrong weekday (2026-10-06 is Tuesday) -> 400 Bad Request
        resp_wrong_day = self.client.post(
            self.sessions_url,
            {"lesson_rule": str(self.monday_lesson.id), "lesson_date": "2026-10-06"},
            format="json",
        )
        self.assertEqual(resp_wrong_day.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_roster_and_put_records_short_codes_unmarked_and_closed_session(self):
        """
        GET /api/v1/attendance/sessions/{id}/roster/ &
        PUT /api/v1/attendance/sessions/{id}/records/:
        - Deduplicates students across shared groups (student_1 in 23E & 23F appears once).
        - Keeps unmarked students unmarked (status=None), never auto-marked absent.
        - Supports P (present), A (absent), E (excused), L (late).
        - Rejects modifications to closed or cancelled sessions and rolls back invalid batches.
        """
        self._authenticate(self.teacher_assigned)
        create_resp = self.client.post(
            self.sessions_url,
            {"lesson_rule": str(self.monday_lesson.id), "lesson_date": "2026-10-05"},
            format="json",
        )
        session_id = create_resp.json()["id"]
        roster_url = reverse(
            "attendance:session-roster",
            kwargs={"session_id": session_id},
        )
        records_url = reverse(
            "attendance:session-records",
            kwargs={"session_id": session_id},
        )

        # Unassigned teacher cannot view roster or mark records -> 403
        self._authenticate(self.teacher_unassigned)
        self.assertEqual(
            self.client.get(roster_url).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.put(
                records_url,
                {"records": [{"student": str(self.student_1.id), "status": "P"}]},
                format="json",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        # Authorized teacher fetches initial roster: 3 students, all unmarked (status=None)
        self._authenticate(self.teacher_assigned)
        roster_resp = self.client.get(roster_url)
        self.assertEqual(roster_resp.status_code, status.HTTP_200_OK)
        roster_data = roster_resp.json()
        self.assertEqual(roster_data["count"], 3)
        for item in roster_data["roster"]:
            self.assertIsNone(item["status"])
            self.assertIsNone(item["status_code"])
            self.assertFalse(item["is_marked"])

        # Mark student_1 as 'P' and student_2 as 'L', leaving student_3 unmarked
        put_resp = self.client.put(
            records_url,
            {
                "records": [
                    {"student": str(self.student_1.id), "status": "P"},
                    {
                        "student": str(self.student_2.id),
                        "status": "L",
                        "note": "Traffic delay",
                    },
                ]
            },
            format="json",
        )
        self.assertEqual(put_resp.status_code, status.HTTP_200_OK)
        put_data = put_resp.json()
        self.assertEqual(put_data["updated_count"], 2)

        # Verify roster reflects P and L while student_3 remains unmarked (not absent!)
        roster_after = self.client.get(roster_url).json()["roster"]
        by_login = {item["login_id"]: item for item in roster_after}
        self.assertEqual(by_login["STU_API_ATT_01"]["status"], "present")
        self.assertEqual(by_login["STU_API_ATT_01"]["status_code"], "P")
        self.assertTrue(by_login["STU_API_ATT_01"]["is_marked"])

        self.assertEqual(by_login["STU_API_ATT_02"]["status"], "late")
        self.assertEqual(by_login["STU_API_ATT_02"]["status_code"], "L")
        self.assertEqual(by_login["STU_API_ATT_02"]["note"], "Traffic delay")

        self.assertIsNone(by_login["STU_API_ATT_03"]["status"])
        self.assertIsNone(by_login["STU_API_ATT_03"]["status_code"])
        self.assertFalse(by_login["STU_API_ATT_03"]["is_marked"])

        # Update student_1 to 'E' (excused) and mark student_3 as 'A' (absent)
        put_resp_2 = self.client.put(
            records_url,
            {
                "records": [
                    {
                        "student": str(self.student_1.id),
                        "status": "E",
                        "note": "Dean excuse",
                    },
                    {"student": str(self.student_3.id), "status": "A"},
                ]
            },
            format="json",
        )
        self.assertEqual(put_resp_2.status_code, status.HTTP_200_OK)
        self.assertEqual(
            AttendanceRecord.objects.filter(session_id=session_id).count(),
            3,
        )

        # Atomic rollback check: batch with outsider student must fail and not alter student_1
        bad_batch_resp = self.client.put(
            records_url,
            {
                "records": [
                    {"student": str(self.student_1.id), "status": "A"},
                    {"student": str(self.student_outsider.id), "status": "P"},
                ]
            },
            format="json",
        )
        self.assertEqual(bad_batch_resp.status_code, status.HTTP_400_BAD_REQUEST)
        rec_s1 = AttendanceRecord.objects.get(
            session_id=session_id,
            student=self.student_1,
        )
        self.assertEqual(rec_s1.status, AttendanceRecord.AttendanceStatus.EXCUSED)

        # Close session -> further PUT modifications must be rejected with 400
        session = AttendanceSession.objects.get(pk=session_id)
        session.status = AttendanceSession.SessionStatus.CLOSED
        session.save()

        closed_resp = self.client.put(
            records_url,
            {"records": [{"student": str(self.student_1.id), "status": "P"}]},
            format="json",
        )
        self.assertEqual(closed_resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_student_me_attendance_history_isolation_date_filtering_and_history_preservation(self):
        """
        GET /api/v1/me/attendance/:
        - Students view only their own attendance history.
        - Supports exact date and date range filtering.
        - Preserves historical attendance even after group membership deactivation.
        """
        self._authenticate(self.teacher_assigned)
        s1_resp = self.client.post(
            self.sessions_url,
            {"lesson_rule": str(self.monday_lesson.id), "lesson_date": "2026-10-05"},
            format="json",
        )
        s2_resp = self.client.post(
            self.sessions_url,
            {"lesson_rule": str(self.monday_lesson.id), "lesson_date": "2026-10-12"},
            format="json",
        )
        session_1_id = s1_resp.json()["id"]
        session_2_id = s2_resp.json()["id"]

        self.client.put(
            reverse("attendance:session-records", kwargs={"session_id": session_1_id}),
            {
                "records": [
                    {"student": str(self.student_1.id), "status": "P"},
                    {"student": str(self.student_2.id), "status": "A"},
                ]
            },
            format="json",
        )
        self.client.put(
            reverse("attendance:session-records", kwargs={"session_id": session_2_id}),
            {
                "records": [
                    {"student": str(self.student_1.id), "status": "L", "note": "5 min late"},
                ]
            },
            format="json",
        )

        # Teacher cannot call /api/v1/me/attendance/ -> 403
        self.assertEqual(
            self.client.get(self.me_attendance_url).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        # Student 1 views own attendance history (2 records: 2026-10-12 and 2026-10-05)
        self._authenticate(self.student_1)
        hist_resp = self.client.get(self.me_attendance_url)
        self.assertEqual(hist_resp.status_code, status.HTTP_200_OK)
        hist_data = hist_resp.json()
        self.assertEqual(hist_data["count"], 2)
        self.assertEqual(hist_data["summary"]["present"], 1)
        self.assertEqual(hist_data["summary"]["late"], 1)
        self.assertEqual(hist_data["summary"]["absent"], 0)

        # Filter by exact date (?date=2026-10-05)
        filtered_resp = self.client.get(
            self.me_attendance_url,
            {"date": "2026-10-05"},
        )
        self.assertEqual(filtered_resp.status_code, status.HTTP_200_OK)
        filtered_data = filtered_resp.json()
        self.assertEqual(filtered_data["count"], 1)
        self.assertEqual(filtered_data["records"][0]["lesson_date"], "2026-10-05")
        self.assertEqual(filtered_data["records"][0]["status_code"], "P")

        # Filter by date range (?date_from=2026-10-10&date_to=2026-10-15)
        range_resp = self.client.get(
            self.me_attendance_url,
            {"date_from": "2026-10-10", "date_to": "2026-10-15"},
        )
        self.assertEqual(range_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(range_resp.json()["count"], 1)
        self.assertEqual(range_resp.json()["records"][0]["lesson_date"], "2026-10-12")
        self.assertEqual(range_resp.json()["records"][0]["status_code"], "L")

        # Attempting to pass student_id query parameter is rejected with 403
        snoop_resp = self.client.get(
            self.me_attendance_url,
            {"student_id": str(self.student_2.id)},
        )
        self.assertEqual(snoop_resp.status_code, status.HTTP_403_FORBIDDEN)

        # Deactivating Student 1's group memberships preserves historical attendance
        # in /me/attendance/
        self.mem_s1_23e.is_active = False
        self.mem_s1_23e.save()
        self.mem_s1_23f.is_active = False
        self.mem_s1_23f.save()

        preserved_resp = self.client.get(self.me_attendance_url)
        self.assertEqual(preserved_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(preserved_resp.json()["count"], 2)
