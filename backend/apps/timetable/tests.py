from datetime import date, time
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from apps.academics.models import (
    AcademicGroup,
    AcademicTerm,
    CourseEnrollment,
    CourseOffering,
    StudentGroupMembership,
    Subject,
)
from apps.timetable.models import (
    BellSchedule,
    BellSchedulePeriod,
    Room,
    WeeklyLessonGroup,
    WeeklyLessonRule,
    WeeklyLessonTeacher,
)

User = get_user_model()


class TimetableFoundationTests(TestCase):
    """
    Test suite for TASK 09: Timetable Foundation (`Room`, `BellSchedule`,
    `BellSchedulePeriod`, `WeeklyLessonRule`, `WeeklyLessonGroup`, `WeeklyLessonTeacher`).
    """

    def setUp(self):
        self.term_fall = AcademicTerm.objects.create(
            name="2026-2027 Fall Semester",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 1, 15),
        )
        self.term_spring = AcademicTerm.objects.create(
            name="2026-2027 Spring Semester",
            start_date=date(2027, 2, 1),
            end_date=date(2027, 6, 15),
        )

        self.subject_cs = Subject.objects.create(
            code="CS101",
            name="Introduction to Programming",
            credits=4,
        )
        self.subject_math = Subject.objects.create(
            code="MATH101",
            name="Calculus I",
            credits=4,
        )

        self.offering_cs_fall = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_fall,
            code="CS101-A",
        )
        self.offering_math_fall = CourseOffering.objects.create(
            subject=self.subject_math,
            academic_term=self.term_fall,
            code="MATH101-A",
        )
        self.offering_cs_spring = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_spring,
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
        self.group_spring_23e = AcademicGroup.objects.create(
            code="23E",
            name="Engineering Cohort 23E (Spring)",
            academic_term=self.term_spring,
        )

        self.teacher_1 = User.objects.create_user(
            login_id="TCH_TIME_01",
            password="TeacherPassword!2026",
            first_name="Anvar",
            last_name="Qodirov",
            user_type=User.UserType.TEACHER,
        )
        self.teacher_2 = User.objects.create_user(
            login_id="TCH_TIME_02",
            password="TeacherPassword!2026",
            first_name="Dilnoza",
            last_name="Nazarova",
            user_type=User.UserType.TEACHER,
        )
        self.student_user = User.objects.create_user(
            login_id="STU_TIME_01",
            password="StudentPassword!2026",
            user_type=User.UserType.STUDENT,
        )

        self.room_101 = Room.objects.create(
            code=" a-101 ",
            name="Lecture Hall 101",
            building="Block A",
            capacity=120,
        )
        self.room_202 = Room.objects.create(
            code="B-202",
            name="Computer Lab 202",
            building="Block B",
            capacity=40,
        )

        # Default configurable 6-period schedule starting at 08:00
        self.bell_schedule = BellSchedule.create_default_schedule(
            name="2026 Standard 6-Period Schedule",
            first_start_time=time(8, 0),
            lesson_duration_minutes=80,
            break_duration_minutes=10,
            period_count=6,
        )
        self.period_1 = self.bell_schedule.periods.get(period_number=1)
        self.period_2 = self.bell_schedule.periods.get(period_number=2)

    def test_valid_lesson_scheduling_0800_start_six_periods_and_extensible(self):
        """
        Verifies default 08:00 first lesson start, 6 configurable periods without
        a permanent upper limit, and valid WeeklyLessonRule creation.
        """
        self.assertEqual(self.room_101.code, "A-101")
        self.assertEqual(self.bell_schedule.periods.count(), 6)
        self.assertEqual(self.period_1.start_time, time(8, 0))
        self.assertEqual(self.period_1.end_time, time(9, 20))
        self.assertEqual(self.period_2.start_time, time(9, 30))
        self.assertEqual(self.period_2.end_time, time(10, 50))

        # Verify no hardcoded 6-period ceiling: adding period 7 and 8 succeeds
        period_7 = BellSchedulePeriod.objects.create(
            bell_schedule=self.bell_schedule,
            period_number=7,
            start_time=time(17, 0),
            end_time=time(18, 20),
        )
        period_8 = BellSchedulePeriod.objects.create(
            bell_schedule=self.bell_schedule,
            period_number=8,
            start_time=time(18, 30),
            end_time=time(19, 50),
        )
        self.assertEqual(period_7.period_number, 7)
        self.assertEqual(period_8.period_number, 8)
        self.assertEqual(self.bell_schedule.periods.count(), 8)

        # Create a valid weekly lesson rule
        lesson = WeeklyLessonRule.objects.create(
            course_offering=self.offering_cs_fall,
            room=self.room_101,
            period=self.period_1,
            weekday=WeeklyLessonRule.Weekday.MONDAY,
        )
        self.assertEqual(lesson.start_time, time(8, 0))
        self.assertEqual(lesson.end_time, time(9, 20))

        WeeklyLessonGroup.objects.create(
            lesson_rule=lesson,
            academic_group=self.group_23e,
        )
        WeeklyLessonTeacher.objects.create(
            lesson_rule=lesson,
            teacher=self.teacher_1,
        )

        self.assertEqual(lesson.groups.count(), 1)
        self.assertEqual(lesson.teachers.count(), 1)

    def test_multiple_groups_and_multiple_teachers_in_one_lesson(self):
        """
        A single WeeklyLessonRule supports multiple academic groups and multiple teachers,
        while preventing duplicates and non-teacher assignments.
        """
        lesson = WeeklyLessonRule.objects.create(
            course_offering=self.offering_cs_fall,
            room=self.room_101,
            period=self.period_1,
            weekday=WeeklyLessonRule.Weekday.TUESDAY,
        )

        WeeklyLessonGroup.objects.create(
            lesson_rule=lesson,
            academic_group=self.group_23e,
        )
        WeeklyLessonGroup.objects.create(
            lesson_rule=lesson,
            academic_group=self.group_23f,
        )

        WeeklyLessonTeacher.objects.create(
            lesson_rule=lesson,
            teacher=self.teacher_1,
        )
        WeeklyLessonTeacher.objects.create(
            lesson_rule=lesson,
            teacher=self.teacher_2,
        )

        self.assertEqual(lesson.groups.count(), 2)
        self.assertEqual(lesson.teachers.count(), 2)

        # Duplicate group in the same lesson must fail
        with self.assertRaises(ValidationError):
            WeeklyLessonGroup.objects.create(
                lesson_rule=lesson,
                academic_group=self.group_23e,
            )

        # Duplicate teacher in the same lesson must fail
        with self.assertRaises(ValidationError):
            WeeklyLessonTeacher.objects.create(
                lesson_rule=lesson,
                teacher=self.teacher_1,
            )

        # Student cannot be assigned as lesson teacher
        with self.assertRaises(ValidationError):
            WeeklyLessonTeacher.objects.create(
                lesson_rule=lesson,
                teacher=self.student_user,
            )

    def test_room_conflicts_prevented_and_non_overlapping_or_different_term_allowed(self):
        """
        Prevents booking the same Room at the same or overlapping time on the same
        weekday and AcademicTerm, while allowing different periods, days, or terms.
        """
        WeeklyLessonRule.objects.create(
            course_offering=self.offering_cs_fall,
            room=self.room_101,
            period=self.period_1,
            weekday=WeeklyLessonRule.Weekday.MONDAY,
        )

        # Exact same period, room, weekday, and term must fail
        with self.assertRaises(ValidationError):
            WeeklyLessonRule.objects.create(
                course_offering=self.offering_math_fall,
                room=self.room_101,
                period=self.period_1,
                weekday=WeeklyLessonRule.Weekday.MONDAY,
            )

        # Partial time overlap (08:30 - 10:00 vs 08:00 - 09:20) in same room,
        # day, and term must fail
        with self.assertRaises(ValidationError):
            WeeklyLessonRule.objects.create(
                course_offering=self.offering_math_fall,
                room=self.room_101,
                period=self.period_1,
                weekday=WeeklyLessonRule.Weekday.MONDAY,
                start_time=time(8, 30),
                end_time=time(10, 0),
            )

        # Same room and weekday but Period 2 (09:30 - 10:50) succeeds
        lesson_p2 = WeeklyLessonRule.objects.create(
            course_offering=self.offering_math_fall,
            room=self.room_101,
            period=self.period_2,
            weekday=WeeklyLessonRule.Weekday.MONDAY,
        )
        self.assertEqual(lesson_p2.period, self.period_2)

        # Same room, weekday, and Period 1 in a DIFFERENT AcademicTerm (Spring) succeeds
        lesson_spring = WeeklyLessonRule.objects.create(
            course_offering=self.offering_cs_spring,
            room=self.room_101,
            period=self.period_1,
            weekday=WeeklyLessonRule.Weekday.MONDAY,
        )
        self.assertEqual(lesson_spring.course_offering, self.offering_cs_spring)

    def test_teacher_conflicts_prevented(self):
        """
        Prevents assigning the same teacher to two overlapping lessons in the same
        AcademicTerm and weekday, even in different rooms.
        """
        lesson_1 = WeeklyLessonRule.objects.create(
            course_offering=self.offering_cs_fall,
            room=self.room_101,
            period=self.period_1,
            weekday=WeeklyLessonRule.Weekday.WEDNESDAY,
        )
        WeeklyLessonTeacher.objects.create(
            lesson_rule=lesson_1,
            teacher=self.teacher_1,
        )

        lesson_2 = WeeklyLessonRule.objects.create(
            course_offering=self.offering_math_fall,
            room=self.room_202,
            period=self.period_1,
            weekday=WeeklyLessonRule.Weekday.WEDNESDAY,
        )

        # Assigning teacher_1 to overlapping lesson_2 via WeeklyLessonTeacher must fail
        with self.assertRaises(ValidationError):
            WeeklyLessonTeacher.objects.create(
                lesson_rule=lesson_2,
                teacher=self.teacher_1,
            )

        # Assigning teacher_1 via M2M .teachers.add() must also fail validation
        with self.assertRaises(ValidationError):
            with transaction.atomic():
                lesson_2.teachers.add(self.teacher_1)

        # Assigning teacher_2 (who is free) to lesson_2 succeeds
        WeeklyLessonTeacher.objects.create(
            lesson_rule=lesson_2,
            teacher=self.teacher_2,
        )
        self.assertIn(self.teacher_2, lesson_2.teachers.all())

    def test_group_conflicts_prevented_and_term_matching_enforced(self):
        """
        Prevents assigning the same AcademicGroup to two overlapping lessons in the
        same AcademicTerm and weekday, and rejects groups from a different term.
        """
        lesson_1 = WeeklyLessonRule.objects.create(
            course_offering=self.offering_cs_fall,
            room=self.room_101,
            period=self.period_1,
            weekday=WeeklyLessonRule.Weekday.THURSDAY,
        )
        WeeklyLessonGroup.objects.create(
            lesson_rule=lesson_1,
            academic_group=self.group_23e,
        )

        lesson_2 = WeeklyLessonRule.objects.create(
            course_offering=self.offering_math_fall,
            room=self.room_202,
            period=self.period_1,
            weekday=WeeklyLessonRule.Weekday.THURSDAY,
        )

        # Assigning group_23e to overlapping lesson_2 must fail
        with self.assertRaises(ValidationError):
            WeeklyLessonGroup.objects.create(
                lesson_rule=lesson_2,
                academic_group=self.group_23e,
            )

        # Assigning group_23e via M2M .groups.add() must also fail validation
        with self.assertRaises(ValidationError):
            with transaction.atomic():
                lesson_2.groups.add(self.group_23e)

        # Assigning Spring group to a Fall lesson must fail term validation
        with self.assertRaises(ValidationError):
            WeeklyLessonGroup.objects.create(
                lesson_rule=lesson_2,
                academic_group=self.group_spring_23e,
            )

    def test_invalid_time_ranges_and_overlapping_bell_periods_rejected(self):
        """
        Rejects invalid time ranges (end_time <= start_time) on BellSchedulePeriod
        and WeeklyLessonRule, overlapping periods within a BellSchedule, and invalid Room capacity.
        """
        # BellSchedulePeriod with end_time <= start_time must fail
        with self.assertRaises(ValidationError):
            BellSchedulePeriod.objects.create(
                bell_schedule=self.bell_schedule,
                period_number=10,
                start_time=time(10, 0),
                end_time=time(9, 0),
            )

        # BellSchedulePeriod overlapping with Period 1 (08:00 - 09:20) must fail
        with self.assertRaises(ValidationError):
            BellSchedulePeriod.objects.create(
                bell_schedule=self.bell_schedule,
                period_number=11,
                start_time=time(9, 0),
                end_time=time(10, 20),
            )

        # WeeklyLessonRule with end_time <= start_time must fail
        with self.assertRaises(ValidationError):
            WeeklyLessonRule.objects.create(
                course_offering=self.offering_cs_fall,
                room=self.room_101,
                period=self.period_1,
                weekday=WeeklyLessonRule.Weekday.FRIDAY,
                start_time=time(12, 0),
                end_time=time(11, 0),
            )

        # Room with zero capacity must fail
        with self.assertRaises(ValidationError):
            Room.objects.create(
                code="INVALID-ROOM",
                capacity=0,
            )

    def test_timetable_models_registered_in_django_admin(self):
        """Verify all timetable models are registered in Django Admin."""
        self.assertIn(Room, admin.site._registry)
        self.assertIn(BellSchedule, admin.site._registry)
        self.assertIn(BellSchedulePeriod, admin.site._registry)
        self.assertIn(WeeklyLessonRule, admin.site._registry)
        self.assertIn(WeeklyLessonGroup, admin.site._registry)
        self.assertIn(WeeklyLessonTeacher, admin.site._registry)


class StudentTimetableAPITests(APITestCase):
    """
    Test suite for TASK 10: Student Timetable REST API
    (`GET /api/v1/me/timetable/?date=YYYY-MM-DD`).
    """

    def setUp(self):
        self.url = reverse("timetable:student-timetable")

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
        self.subject_jp = Subject.objects.create(
            code="JLPT-N3",
            name="Japanese Language Level N3",
            credits=6,
        )

        self.offering_cs = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_fall,
            code="CS101-A",
        )
        self.offering_jp = CourseOffering.objects.create(
            subject=self.subject_jp,
            academic_term=self.term_fall,
            code="JLPT-N3-01",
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
        self.group_n3c = AcademicGroup.objects.create(
            code="N3C",
            name="Japanese Level N3 Group C",
            academic_term=self.term_fall,
        )

        self.student_main = User.objects.create_user(
            login_id="STU_API_01",
            password="StudentPassword!2026",
            first_name="Sardor",
            last_name="Aliyev",
            user_type=User.UserType.STUDENT,
        )
        self.student_other = User.objects.create_user(
            login_id="STU_API_02",
            password="StudentPassword!2026",
            first_name="Jasur",
            last_name="Ergashev",
            user_type=User.UserType.STUDENT,
        )
        self.teacher_cs = User.objects.create_user(
            login_id="TCH_API_01",
            password="TeacherPassword!2026",
            first_name="Anvar",
            last_name="Qodirov",
            user_type=User.UserType.TEACHER,
        )
        self.teacher_jp = User.objects.create_user(
            login_id="TCH_API_02",
            password="TeacherPassword!2026",
            first_name="Kenji",
            last_name="Tanaka",
            user_type=User.UserType.TEACHER,
        )
        self.staff_user = User.objects.create_user(
            login_id="STF_API_01",
            password="StaffPassword!2026",
            user_type=User.UserType.STAFF,
        )

        # Student belongs to both 23E and N3C (multi-group membership)
        self.membership_23e = StudentGroupMembership.objects.create(
            student=self.student_main,
            academic_group=self.group_23e,
            is_active=True,
        )
        self.membership_n3c = StudentGroupMembership.objects.create(
            student=self.student_main,
            academic_group=self.group_n3c,
            is_active=True,
        )

        self.room_101 = Room.objects.create(
            code="A-101",
            name="Lecture Hall 101",
            building="Block A",
            capacity=100,
        )
        self.room_305 = Room.objects.create(
            code="C-305",
            name="Language Room 305",
            building="Block C",
            capacity=30,
        )

        self.bell_schedule = BellSchedule.create_default_schedule(
            name="Fall 2026 Bell Schedule",
            academic_term=self.term_fall,
            first_start_time=time(8, 0),
        )
        self.period_1 = self.bell_schedule.periods.get(period_number=1)
        self.period_2 = self.bell_schedule.periods.get(period_number=2)

        # Monday Period 1 (08:00 - 09:20): CS101-A for group 23E & 23F in A-101
        self.lesson_cs_monday = WeeklyLessonRule.objects.create(
            course_offering=self.offering_cs,
            room=self.room_101,
            period=self.period_1,
            weekday=WeeklyLessonRule.Weekday.MONDAY,
        )
        WeeklyLessonGroup.objects.create(
            lesson_rule=self.lesson_cs_monday,
            academic_group=self.group_23e,
        )
        WeeklyLessonGroup.objects.create(
            lesson_rule=self.lesson_cs_monday,
            academic_group=self.group_23f,
        )
        WeeklyLessonTeacher.objects.create(
            lesson_rule=self.lesson_cs_monday,
            teacher=self.teacher_cs,
        )

        # Monday Period 2 (09:30 - 10:50): JLPT-N3-01 for group N3C in C-305
        self.lesson_jp_monday = WeeklyLessonRule.objects.create(
            course_offering=self.offering_jp,
            room=self.room_305,
            period=self.period_2,
            weekday=WeeklyLessonRule.Weekday.MONDAY,
        )
        WeeklyLessonGroup.objects.create(
            lesson_rule=self.lesson_jp_monday,
            academic_group=self.group_n3c,
        )
        WeeklyLessonTeacher.objects.create(
            lesson_rule=self.lesson_jp_monday,
            teacher=self.teacher_jp,
        )

    def _authenticate(self, user):
        access_token = str(RefreshToken.for_user(user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    def test_authenticated_student_retrieves_multi_group_timetable_without_course_enrollment(self):
        """
        Authenticated student retrieves lessons across all active StudentGroupMemberships
        (23E and N3C) for a valid date in the AcademicTerm without requiring CourseEnrollment.
        """
        self.assertEqual(CourseEnrollment.objects.count(), 0)
        self._authenticate(self.student_main)

        # 2026-10-05 is a Monday inside Fall 2026 (2026-09-01 to 2027-01-15)
        response = self.client.get(self.url, {"date": "2026-10-05"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()
        self.assertEqual(data["date"], "2026-10-05")
        self.assertEqual(data["weekday"], 1)
        self.assertEqual(data["weekday_name"], "Monday")
        self.assertEqual(data["count"], 2)
        self.assertEqual(len(data["lessons"]), 2)

        first = data["lessons"][0]
        self.assertEqual(first["date"], "2026-10-05")
        self.assertEqual(first["period_number"], 1)
        self.assertEqual(first["start_time"], "08:00:00")
        self.assertEqual(first["end_time"], "09:20:00")
        self.assertEqual(first["subject"]["code"], "CS101")
        self.assertEqual(first["subject"]["name"], "Introduction to Programming")
        self.assertEqual(first["room"]["code"], "A-101")
        self.assertEqual(first["teacher_names"], ["Anvar Qodirov"])
        self.assertEqual(first["academic_group_codes"], ["23E", "23F"])

        second = data["lessons"][1]
        self.assertEqual(second["period_number"], 2)
        self.assertEqual(second["start_time"], "09:30:00")
        self.assertEqual(second["end_time"], "10:50:00")
        self.assertEqual(second["subject"]["code"], "JLPT-N3")
        self.assertEqual(second["room"]["code"], "C-305")
        self.assertEqual(second["teacher_names"], ["Kenji Tanaka"])
        self.assertEqual(second["academic_group_codes"], ["N3C"])

    def test_shared_lesson_across_multiple_student_groups_not_duplicated(self):
        """
        If a student belongs to two groups (23E and 23F) that both attend the same
        shared lesson, the lesson is returned only once (no duplicate entries).
        """
        StudentGroupMembership.objects.create(
            student=self.student_main,
            academic_group=self.group_23f,
            is_active=True,
        )
        self._authenticate(self.student_main)

        response = self.client.get(self.url, {"date": "2026-10-05"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        # Still 2 lessons total (CS101-A once + JLPT-N3-01 once)
        self.assertEqual(data["count"], 2)
        lesson_ids = [item["id"] for item in data["lessons"]]
        self.assertEqual(len(lesson_ids), len(set(lesson_ids)))

    def test_inactive_membership_and_out_of_term_dates_and_invalid_date_param(self):
        """
        Deactivated group memberships are excluded, dates outside the AcademicTerm
        return 0 lessons, and missing/malformed date query params return 400.
        """
        self._authenticate(self.student_main)

        # Deactivate N3C membership -> only 23E lesson should remain
        self.membership_n3c.is_active = False
        self.membership_n3c.save()

        response = self.client.get(self.url, {"date": "2026-10-05"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(
            response.json()["lessons"][0]["subject"]["code"],
            "CS101",
        )

        # Date outside AcademicTerm range (2026-08-03 is a Monday before 2026-09-01)
        out_of_term_resp = self.client.get(self.url, {"date": "2026-08-03"})
        self.assertEqual(out_of_term_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(out_of_term_resp.json()["count"], 0)

        # Missing date query parameter -> 400 Bad Request
        missing_date_resp = self.client.get(self.url)
        self.assertEqual(missing_date_resp.status_code, status.HTTP_400_BAD_REQUEST)

        # Invalid date format -> 400 Bad Request
        invalid_date_resp = self.client.get(self.url, {"date": "05-10-2026"})
        self.assertEqual(invalid_date_resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_security_unauthenticated_non_student_and_student_isolation(self):
        """
        Rejects unauthenticated requests (401), non-student roles (403), attempts to
        pass another student's ID in query params (403), and isolates students' data.
        """
        # 1. Unauthenticated -> 401
        unauth_resp = self.client.get(self.url, {"date": "2026-10-05"})
        self.assertEqual(unauth_resp.status_code, status.HTTP_401_UNAUTHORIZED)

        # 2. Teacher -> 403
        self._authenticate(self.teacher_cs)
        teacher_resp = self.client.get(self.url, {"date": "2026-10-05"})
        self.assertEqual(teacher_resp.status_code, status.HTTP_403_FORBIDDEN)

        # 3. Administrative staff -> 403
        self._authenticate(self.staff_user)
        staff_resp = self.client.get(self.url, {"date": "2026-10-05"})
        self.assertEqual(staff_resp.status_code, status.HTTP_403_FORBIDDEN)

        # 4. Another student with no group memberships sees 0 lessons
        self._authenticate(self.student_other)
        other_resp = self.client.get(self.url, {"date": "2026-10-05"})
        self.assertEqual(other_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(other_resp.json()["count"], 0)

        # 5. Attempting to pass student_id query param to access student_main's timetable -> 403
        snooping_resp = self.client.get(
            self.url,
            {"date": "2026-10-05", "student_id": str(self.student_main.id)},
        )
        self.assertEqual(snooping_resp.status_code, status.HTTP_403_FORBIDDEN)

        # 6. Read-only enforcement: POST -> 405 Method Not Allowed
        post_resp = self.client.post(self.url, {"date": "2026-10-05"})
        self.assertEqual(post_resp.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_efficient_orm_queries_no_n_plus_one(self):
        """
        Fetching the daily timetable executes a constant 4 SQL queries
        (1 JWT user authentication lookup + 1 select_related main query +
        2 prefetch_related queries for groups & teachers), even as more lessons are added.
        """
        self._authenticate(self.student_main)
        with self.assertNumQueries(4):
            response = self.client.get(self.url, {"date": "2026-10-05"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["count"], 2)

        # Add a 3rd lesson on Monday (Period 3) and verify query count remains 4
        period_3 = self.bell_schedule.periods.get(period_number=3)
        lesson_3 = WeeklyLessonRule.objects.create(
            course_offering=self.offering_cs,
            room=self.room_101,
            period=period_3,
            weekday=WeeklyLessonRule.Weekday.MONDAY,
        )
        WeeklyLessonGroup.objects.create(
            lesson_rule=lesson_3,
            academic_group=self.group_23e,
        )
        WeeklyLessonTeacher.objects.create(
            lesson_rule=lesson_3,
            teacher=self.teacher_cs,
        )

        with self.assertNumQueries(4):
            response_3 = self.client.get(self.url, {"date": "2026-10-05"})
        self.assertEqual(response_3.status_code, status.HTTP_200_OK)
        self.assertEqual(response_3.json()["count"], 3)
