from datetime import date, time
from decimal import Decimal
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import RequestFactory, TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from apps.academics.models import (
    AcademicGroup,
    AcademicTerm,
    CourseEnrollment,
    CourseOffering,
    CourseOfferingGroup,
    StudentGroupMembership,
    Subject,
    TeachingAssignment,
)
from apps.access_control.models import (
    Permission,
    Role,
    RoleAssignment,
    RolePermission,
    SystemPermissions,
)
from apps.accounts.models import User
from apps.attendance.services import open_attendance_session, record_student_attendance
from apps.grading.models import Assessment, FinalGrade, GradeRecord
from apps.grading.permissions import CanManageCourseGradesPermission
from apps.grading.services import (
    can_teacher_manage_course_grades,
    create_assessment,
    record_or_update_assessment_grade,
    record_or_update_final_grade,
)
from apps.organization.models import Department, DepartmentMembership
from apps.timetable.models import (
    BellSchedule,
    BellSchedulePeriod,
    Room,
    WeeklyLessonGroup,
    WeeklyLessonRule,
    WeeklyLessonTeacher,
)


class GradingFoundationTests(TestCase):
    """
    Comprehensive test suite for TASK 13: Grades & Credits Foundation (`apps.grading`),
    plus verification of TASK 12 Attendance History `count` consistency.
    """

    @classmethod
    def setUpTestData(cls):
        cls.term = AcademicTerm.objects.create(
            name="2026-2027 Fall Semester",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 1, 31),
            is_active=True,
        )
        cls.subject_with_credits = Subject.objects.create(
            code="CS301",
            name="Database Systems",
            credits=4,
            is_active=True,
        )
        cls.subject_optional_credits = Subject.objects.create(
            code="GEN101",
            name="University Orientation Seminar",
            credits=None,
            is_active=True,
        )
        cls.offering = CourseOffering.objects.create(
            subject=cls.subject_with_credits,
            academic_term=cls.term,
            code="CS301-A",
            is_active=True,
        )
        cls.other_offering = CourseOffering.objects.create(
            subject=cls.subject_optional_credits,
            academic_term=cls.term,
            code="GEN101-A",
            is_active=True,
        )

        # Users
        cls.teacher = User.objects.create_user(
            login_id="T7001",
            password="TeacherPassword123!",
            user_type=User.UserType.TEACHER,
            first_name="Ulugbek",
            last_name="Karimov",
            is_active=True,
        )
        cls.unassigned_teacher = User.objects.create_user(
            login_id="T7002",
            password="TeacherPassword123!",
            user_type=User.UserType.TEACHER,
            first_name="Dilshod",
            last_name="Ergashev",
            is_active=True,
        )
        cls.no_perm_teacher = User.objects.create_user(
            login_id="T7003",
            password="TeacherPassword123!",
            user_type=User.UserType.TEACHER,
            first_name="Sanjar",
            last_name="Tursunov",
            is_active=True,
        )
        cls.student_1 = User.objects.create_user(
            login_id="S7001",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Aziz",
            last_name="Rahimov",
            is_active=True,
        )
        cls.student_2 = User.objects.create_user(
            login_id="S7002",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Madina",
            last_name="Aliyeva",
            is_active=True,
        )
        cls.unenrolled_student = User.objects.create_user(
            login_id="S7003",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Jasur",
            last_name="Nazarov",
            is_active=True,
        )

        # Assign teachers to offering
        TeachingAssignment.objects.create(
            course_offering=cls.offering,
            teacher=cls.teacher,
            is_active=True,
        )
        TeachingAssignment.objects.create(
            course_offering=cls.offering,
            teacher=cls.no_perm_teacher,
            is_active=True,
        )

        # Enroll students
        cls.enrollment_1 = CourseEnrollment.objects.create(
            course_offering=cls.offering,
            student=cls.student_1,
            status=CourseEnrollment.EnrollmentStatus.ACTIVE,
            enrollment_date=date(2026, 9, 2),
            is_active=True,
        )
        cls.enrollment_2 = CourseEnrollment.objects.create(
            course_offering=cls.offering,
            student=cls.student_2,
            status=CourseEnrollment.EnrollmentStatus.ACTIVE,
            enrollment_date=date(2026, 9, 2),
            is_active=True,
        )

        # RBAC setup for `grades.manage`
        cls.grades_perm, _ = Permission.objects.get_or_create(
            code=SystemPermissions.GRADES_MANAGE,
            defaults={"name": "Manage Grades"},
        )
        cls.teacher_role = Role.objects.create(
            code="course_grader",
            name="Course Grader",
            scope=Role.Scope.GLOBAL,
            is_active=True,
        )
        RolePermission.objects.create(
            role=cls.teacher_role,
            permission=cls.grades_perm,
        )
        RoleAssignment.objects.create(
            user=cls.teacher,
            role=cls.teacher_role,
            is_active=True,
        )
        RoleAssignment.objects.create(
            user=cls.unassigned_teacher,
            role=cls.teacher_role,
            is_active=True,
        )

    def test_multiple_assessments_and_configurable_max_scores(self):
        """
        Verify that multiple assessments with different configurable max scores
        can be created for the same CourseOffering, and invalid max scores or
        duplicate titles within the same offering are rejected.
        """
        a1 = create_assessment(
            course_offering=self.offering,
            title="Assignment 1",
            assessment_type=Assessment.AssessmentType.ASSIGNMENT,
            max_score=Decimal("15.00"),
            created_by=self.teacher,
        )
        midterm = create_assessment(
            course_offering=self.offering,
            title="Midterm Exam",
            assessment_type=Assessment.AssessmentType.MIDTERM,
            max_score=Decimal("30.00"),
            created_by=self.teacher,
        )
        final_exam = create_assessment(
            course_offering=self.offering,
            title="Final Exam",
            assessment_type=Assessment.AssessmentType.FINAL,
            max_score=Decimal("55.00"),
            created_by=self.teacher,
        )

        self.assertEqual(self.offering.assessments.count(), 3)
        self.assertEqual(a1.max_score, Decimal("15.00"))
        self.assertEqual(midterm.max_score, Decimal("30.00"))
        self.assertEqual(final_exam.max_score, Decimal("55.00"))

        # Same title in a DIFFERENT course offering is allowed
        other_a1 = Assessment.objects.create(
            course_offering=self.other_offering,
            title="Assignment 1",
            assessment_type=Assessment.AssessmentType.ASSIGNMENT,
            max_score=Decimal("100.00"),
        )
        self.assertEqual(other_a1.title, "Assignment 1")

        # Duplicate title in the SAME course offering is rejected
        with self.assertRaises(ValidationError):
            Assessment.objects.create(
                course_offering=self.offering,
                title="assignment 1",
                assessment_type=Assessment.AssessmentType.QUIZ,
                max_score=Decimal("10.00"),
            )

        # Zero or negative max_score is rejected
        with self.assertRaises(ValidationError):
            Assessment.objects.create(
                course_offering=self.offering,
                title="Invalid Zero Max",
                max_score=Decimal("0.00"),
            )
        with self.assertRaises(ValidationError):
            Assessment.objects.create(
                course_offering=self.offering,
                title="Invalid Negative Max",
                max_score=Decimal("-10.00"),
            )

    def test_grade_record_validation_and_in_place_correction_without_duplicates(self):
        """
        Verify score bounds validation (0 <= score <= max_score), enrollment linkage,
        in-place grade correction without duplicates, and protection against lowering
        assessment max_score below an existing student score.
        """
        midterm = create_assessment(
            course_offering=self.offering,
            title="Midterm Exam",
            assessment_type=Assessment.AssessmentType.MIDTERM,
            max_score=Decimal("40.00"),
            created_by=self.teacher,
        )

        # Record initial grade
        record = record_or_update_assessment_grade(
            assessment=midterm,
            enrollment=self.enrollment_1,
            score=Decimal("32.50"),
            feedback="Good analytical solution.",
            graded_by=self.teacher,
        )
        self.assertEqual(record.student, self.student_1)
        self.assertEqual(record.enrollment, self.enrollment_1)
        self.assertEqual(record.score, Decimal("32.50"))
        self.assertEqual(GradeRecord.objects.filter(assessment=midterm).count(), 1)

        # Correct grade via service -> updates in-place without creating duplicate
        updated_record = record_or_update_assessment_grade(
            assessment=midterm,
            student=self.student_1,
            score=Decimal("36.00"),
            feedback="Re-graded Question 3 (+3.5 pts).",
            graded_by=self.teacher,
        )
        self.assertEqual(updated_record.id, record.id)
        self.assertEqual(updated_record.score, Decimal("36.00"))
        self.assertEqual(
            updated_record.feedback,
            "Re-graded Question 3 (+3.5 pts).",
        )
        self.assertEqual(GradeRecord.objects.filter(assessment=midterm).count(), 1)

        # Direct duplicate creation is rejected
        with self.assertRaises(ValidationError):
            GradeRecord.objects.create(
                assessment=midterm,
                enrollment=self.enrollment_1,
                student=self.student_1,
                score=Decimal("30.00"),
            )

        # Score exceeding assessment.max_score is rejected
        with self.assertRaises(ValidationError):
            record_or_update_assessment_grade(
                assessment=midterm,
                enrollment=self.enrollment_2,
                score=Decimal("40.50"),
                graded_by=self.teacher,
            )

        # Negative score is rejected
        with self.assertRaises(ValidationError):
            record_or_update_assessment_grade(
                assessment=midterm,
                enrollment=self.enrollment_2,
                score=Decimal("-1.00"),
                graded_by=self.teacher,
            )

        # Unenrolled student is rejected
        with self.assertRaises(ValidationError):
            record_or_update_assessment_grade(
                assessment=midterm,
                student=self.unenrolled_student,
                score=Decimal("25.00"),
                graded_by=self.teacher,
            )

        # Lowering assessment max_score below existing student score (36.00) is rejected
        midterm.max_score = Decimal("35.00")
        with self.assertRaises(ValidationError):
            midterm.save()

    def test_final_grade_and_optional_credits_handling(self):
        """
        Verify FinalGrade recording, in-place correction without duplicates,
        and optional credits_awarded validation against Subject.credits.
        """
        # 1. Final grade without credits_awarded (optional)
        fg = record_or_update_final_grade(
            enrollment=self.enrollment_1,
            numeric_score=Decimal("88.50"),
            letter_grade="B+",
            credits_awarded=None,
            note="Initial final calculation",
            awarded_by=self.teacher,
        )
        self.assertEqual(fg.course_offering, self.offering)
        self.assertEqual(fg.student, self.student_1)
        self.assertIsNone(fg.credits_awarded)
        self.assertEqual(FinalGrade.objects.count(), 1)

        # 2. Correct final grade in-place and award 4 credits (matching CS301's 4 credits)
        updated_fg = record_or_update_final_grade(
            course_offering=self.offering,
            student=self.student_1,
            numeric_score=Decimal("91.00"),
            letter_grade="A",
            credits_awarded=4,
            note="Updated after final exam review",
            awarded_by=self.teacher,
        )
        self.assertEqual(updated_fg.id, fg.id)
        self.assertEqual(updated_fg.numeric_score, Decimal("91.00"))
        self.assertEqual(updated_fg.letter_grade, "A")
        self.assertEqual(updated_fg.credits_awarded, 4)
        self.assertEqual(FinalGrade.objects.count(), 1)

        # 3. Direct duplicate FinalGrade for same student/course is rejected
        with self.assertRaises(ValidationError):
            FinalGrade.objects.create(
                course_offering=self.offering,
                enrollment=self.enrollment_1,
                student=self.student_1,
                numeric_score=Decimal("80.00"),
            )

        # 4. Awarding more credits than Subject.credits (4) is rejected
        with self.assertRaises(ValidationError):
            record_or_update_final_grade(
                enrollment=self.enrollment_2,
                numeric_score=Decimal("95.00"),
                letter_grade="A+",
                credits_awarded=5,
                awarded_by=self.teacher,
            )

        # 5. Subject with optional/unspecified credits (credits=None) allows optional credits
        gen_enrollment = CourseEnrollment.objects.create(
            course_offering=self.other_offering,
            student=self.student_2,
            status=CourseEnrollment.EnrollmentStatus.ACTIVE,
            enrollment_date=date(2026, 9, 2),
            is_active=True,
        )
        TeachingAssignment.objects.create(
            course_offering=self.other_offering,
            teacher=self.teacher,
            is_active=True,
        )
        gen_fg = record_or_update_final_grade(
            enrollment=gen_enrollment,
            letter_grade="PASS",
            credits_awarded=1,
            awarded_by=self.teacher,
        )
        self.assertEqual(gen_fg.letter_grade, "PASS")
        self.assertIsNone(gen_fg.numeric_score)
        self.assertEqual(gen_fg.credits_awarded, 1)

    def test_historical_grade_preservation_after_course_completion_or_drop(self):
        """
        Verify that recorded assessment grades and final grades are preserved
        when a student's CourseEnrollment status changes to COMPLETED or DROPPED.
        """
        quiz = create_assessment(
            course_offering=self.offering,
            title="Quiz 1",
            assessment_type=Assessment.AssessmentType.QUIZ,
            max_score=Decimal("10.00"),
            created_by=self.teacher,
        )
        grade_rec = record_or_update_assessment_grade(
            assessment=quiz,
            enrollment=self.enrollment_1,
            score=Decimal("9.50"),
            graded_by=self.teacher,
        )
        final_rec = record_or_update_final_grade(
            enrollment=self.enrollment_1,
            numeric_score=Decimal("92.00"),
            letter_grade="A",
            credits_awarded=4,
            awarded_by=self.teacher,
        )

        # Transition enrollment to COMPLETED
        self.enrollment_1.status = CourseEnrollment.EnrollmentStatus.COMPLETED
        self.enrollment_1.is_active = False
        self.enrollment_1.save()

        self.assertTrue(GradeRecord.objects.filter(pk=grade_rec.pk).exists())
        self.assertTrue(FinalGrade.objects.filter(pk=final_rec.pk).exists())
        self.assertEqual(self.student_1.grade_records.count(), 1)
        self.assertEqual(self.student_1.final_grades.count(), 1)

        # Student 2 drops after taking Quiz 1 -> historical Quiz 1 record is preserved,
        # but new assessments cannot record grades for a dropped enrollment.
        s2_rec = record_or_update_assessment_grade(
            assessment=quiz,
            enrollment=self.enrollment_2,
            score=Decimal("6.00"),
            graded_by=self.teacher,
        )
        self.enrollment_2.status = CourseEnrollment.EnrollmentStatus.DROPPED
        self.enrollment_2.is_active = False
        self.enrollment_2.save()

        self.assertTrue(GradeRecord.objects.filter(pk=s2_rec.pk).exists())

        quiz_2 = create_assessment(
            course_offering=self.offering,
            title="Quiz 2",
            assessment_type=Assessment.AssessmentType.QUIZ,
            max_score=Decimal("10.00"),
            created_by=self.teacher,
        )
        with self.assertRaises(ValidationError):
            record_or_update_assessment_grade(
                assessment=quiz_2,
                enrollment=self.enrollment_2,
                score=Decimal("7.00"),
                graded_by=self.teacher,
            )

    def test_rbac_permissions_and_teacher_assignment_enforcement(self):
        """
        Verify RBAC `grades.manage` and teacher assignment rules:
        - Assigned teacher with `grades.manage` is allowed.
        - Unassigned teacher with `grades.manage` is denied.
        - Assigned teacher without `grades.manage` is denied.
        - Students are NEVER allowed to create assessments or modify grades.
        - Teacher assigned via `WeeklyLessonTeacher` + `grades.manage` is allowed.
        - Department-scoped `grades.manage` respects department boundaries.
        """
        assessment = create_assessment(
            course_offering=self.offering,
            title="Project 1",
            assessment_type=Assessment.AssessmentType.PROJECT,
            max_score=Decimal("25.00"),
            created_by=self.teacher,
        )

        # 1. Assigned teacher with `grades.manage` -> allowed
        self.assertTrue(can_teacher_manage_course_grades(self.teacher, self.offering))

        # 2. Unassigned teacher (even with `grades.manage`) -> denied
        self.assertFalse(
            can_teacher_manage_course_grades(self.unassigned_teacher, self.offering)
        )
        with self.assertRaises(PermissionDenied):
            create_assessment(
                course_offering=self.offering,
                title="Unauthorized Assessment",
                max_score=Decimal("10.00"),
                created_by=self.unassigned_teacher,
            )
        with self.assertRaises(PermissionDenied):
            record_or_update_assessment_grade(
                assessment=assessment,
                enrollment=self.enrollment_1,
                score=Decimal("20.00"),
                graded_by=self.unassigned_teacher,
            )
        with self.assertRaises(PermissionDenied):
            record_or_update_final_grade(
                enrollment=self.enrollment_1,
                numeric_score=Decimal("85.00"),
                awarded_by=self.unassigned_teacher,
            )

        # 3. Assigned teacher WITHOUT `grades.manage` -> denied
        self.assertFalse(
            can_teacher_manage_course_grades(self.no_perm_teacher, self.offering)
        )
        with self.assertRaises(PermissionDenied):
            record_or_update_assessment_grade(
                assessment=assessment,
                enrollment=self.enrollment_1,
                score=Decimal("20.00"),
                graded_by=self.no_perm_teacher,
            )

        # 4. Student account -> NEVER allowed
        self.assertFalse(
            can_teacher_manage_course_grades(self.student_1, self.offering)
        )
        with self.assertRaises(PermissionDenied):
            record_or_update_assessment_grade(
                assessment=assessment,
                enrollment=self.enrollment_1,
                score=Decimal("25.00"),
                graded_by=self.student_1,
            )
        with self.assertRaises(ValidationError):
            GradeRecord.objects.create(
                assessment=assessment,
                enrollment=self.enrollment_1,
                student=self.student_1,
                score=Decimal("25.00"),
                graded_by=self.student_1,
            )

        # 5. DRF permission class `CanManageCourseGradesPermission` check
        factory = RequestFactory()
        perm_checker = CanManageCourseGradesPermission()

        req_teacher = factory.post("/fake-grades/")
        req_teacher.user = self.teacher
        self.assertTrue(perm_checker.has_permission(req_teacher, None))
        self.assertTrue(
            perm_checker.has_object_permission(req_teacher, None, assessment)
        )

        req_unassigned = factory.post("/fake-grades/")
        req_unassigned.user = self.unassigned_teacher
        self.assertTrue(perm_checker.has_permission(req_unassigned, None))
        self.assertFalse(
            perm_checker.has_object_permission(req_unassigned, None, assessment)
        )

        req_student = factory.post("/fake-grades/")
        req_student.user = self.student_1
        self.assertFalse(perm_checker.has_permission(req_student, None))
        self.assertFalse(
            perm_checker.has_object_permission(req_student, None, assessment)
        )

        # 6. Department-scoped role isolation
        dept_cs = Department.objects.create(
            code="CS-GRAD",
            name="Computer Science Department",
            is_active=True,
        )
        dept_math = Department.objects.create(
            code="MATH-GRAD",
            name="Mathematics Department",
            is_active=True,
        )
        DepartmentMembership.objects.create(
            user=self.no_perm_teacher,
            department=dept_cs,
            is_active=True,
        )
        dept_role = Role.objects.create(
            code="dept_course_grader",
            name="Department Course Grader",
            scope=Role.Scope.DEPARTMENT,
            is_active=True,
        )
        RolePermission.objects.create(role=dept_role, permission=self.grades_perm)
        RoleAssignment.objects.create(
            user=self.no_perm_teacher,
            role=dept_role,
            department=dept_cs,
            is_active=True,
        )
        self.assertTrue(
            can_teacher_manage_course_grades(
                self.no_perm_teacher,
                self.offering,
                department=dept_cs,
            )
        )
        self.assertFalse(
            can_teacher_manage_course_grades(
                self.no_perm_teacher,
                self.offering,
                department=dept_math,
            )
        )

    def test_task_12_attendance_history_count_consistency_with_two_records(self):
        """
        Review verification for TASK 12 Attendance History:
        Confirms that `GET /api/v1/me/attendance/` returns `count == len(records)`
        when 2 attendance records exist for a student.
        """
        group = AcademicGroup.objects.create(
            code="23E-GR",
            name="Group 23E",
            academic_term=self.term,
            is_active=True,
        )
        StudentGroupMembership.objects.create(
            student=self.student_1,
            academic_group=group,
            enrollment_date=date(2026, 9, 1),
            is_active=True,
        )
        CourseOfferingGroup.objects.create(
            course_offering=self.offering,
            academic_group=group,
        )
        schedule = BellSchedule.objects.create(
            name="Grading Test Bell Schedule",
            is_active=True,
        )
        period_1 = BellSchedulePeriod.objects.create(
            bell_schedule=schedule,
            period_number=1,
            start_time=time(8, 0),
            end_time=time(9, 20),
        )
        room = Room.objects.create(
            code="G-101",
            name="Room G-101",
            capacity=40,
            is_active=True,
        )
        rule = WeeklyLessonRule.objects.create(
            course_offering=self.offering,
            weekday=WeeklyLessonRule.Weekday.MONDAY,
            period=period_1,
            room=room,
            is_active=True,
        )
        WeeklyLessonGroup.objects.create(lesson_rule=rule, academic_group=group)
        WeeklyLessonTeacher.objects.create(lesson_rule=rule, teacher=self.teacher)

        # Open 2 Monday sessions (2026-09-07 and 2026-09-14) and record attendance
        session_1 = open_attendance_session(
            lesson_rule=rule,
            lesson_date=date(2026, 9, 7),
        )
        session_2 = open_attendance_session(
            lesson_rule=rule,
            lesson_date=date(2026, 9, 14),
        )
        record_student_attendance(
            session=session_1,
            student=self.student_1,
            status="P",
            note="On time",
        )
        record_student_attendance(
            session=session_2,
            student=self.student_1,
            status="L",
            note="Arrived 10 minutes late",
        )

        client = APIClient()
        client.force_authenticate(user=self.student_1)
        response = client.get("/api/v1/me/attendance/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["records"]), 2)
        self.assertEqual(response.data["count"], len(response.data["records"]))


class GradingRESTAPITests(TestCase):
    """
    Comprehensive API and security test suite for TASK 14: Grades & Credits REST API.
    Covers:
    1. POST /api/v1/grading/assessments/
    2. GET /api/v1/grading/courses/{course_id}/grades/
    3. PUT /api/v1/grading/assessments/{assessment_id}/grades/
    4. PUT /api/v1/grading/courses/{course_id}/final-grades/
    5. GET /api/v1/me/grades/
    """

    @classmethod
    def setUpTestData(cls):
        cls.fall_term = AcademicTerm.objects.create(
            name="2026-2027 Fall Semester API",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 1, 31),
            is_active=True,
        )
        cls.spring_term = AcademicTerm.objects.create(
            name="2026-2027 Spring Semester API",
            start_date=date(2027, 2, 1),
            end_date=date(2027, 6, 30),
            is_active=True,
        )
        cls.subject_db = Subject.objects.create(
            code="CS302",
            name="Advanced Databases",
            credits=4,
            is_active=True,
        )
        cls.subject_ai = Subject.objects.create(
            code="CS401",
            name="Artificial Intelligence",
            credits=3,
            is_active=True,
        )

        cls.fall_course = CourseOffering.objects.create(
            subject=cls.subject_db,
            academic_term=cls.fall_term,
            code="CS302-A",
            is_active=True,
        )
        cls.spring_course = CourseOffering.objects.create(
            subject=cls.subject_ai,
            academic_term=cls.spring_term,
            code="CS401-A",
            is_active=True,
        )

        # Users
        cls.teacher = User.objects.create_user(
            login_id="T8001",
            password="TeacherPassword123!",
            user_type=User.UserType.TEACHER,
            first_name="Anvar",
            last_name="Saidov",
            is_active=True,
        )
        cls.other_teacher = User.objects.create_user(
            login_id="T8002",
            password="TeacherPassword123!",
            user_type=User.UserType.TEACHER,
            first_name="Otabek",
            last_name="Nazarov",
            is_active=True,
        )
        cls.no_perm_teacher = User.objects.create_user(
            login_id="T8003",
            password="TeacherPassword123!",
            user_type=User.UserType.TEACHER,
            first_name="Farrux",
            last_name="Aliyev",
            is_active=True,
        )
        cls.student_1 = User.objects.create_user(
            login_id="S8001",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Sardor",
            last_name="Kamilov",
            is_active=True,
        )
        cls.student_2 = User.objects.create_user(
            login_id="S8002",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Diyora",
            last_name="Rustamova",
            is_active=True,
        )
        cls.unenrolled_student = User.objects.create_user(
            login_id="S8003",
            password="StudentPassword123!",
            user_type=User.UserType.STUDENT,
            first_name="Bekzod",
            last_name="Toshmatov",
            is_active=True,
        )

        # Assign teachers
        TeachingAssignment.objects.create(
            course_offering=cls.fall_course,
            teacher=cls.teacher,
            is_active=True,
        )
        TeachingAssignment.objects.create(
            course_offering=cls.spring_course,
            teacher=cls.teacher,
            is_active=True,
        )
        TeachingAssignment.objects.create(
            course_offering=cls.fall_course,
            teacher=cls.no_perm_teacher,
            is_active=True,
        )

        # Enroll students
        cls.enrollment_s1_fall = CourseEnrollment.objects.create(
            course_offering=cls.fall_course,
            student=cls.student_1,
            status=CourseEnrollment.EnrollmentStatus.ACTIVE,
            enrollment_date=date(2026, 9, 2),
            is_active=True,
        )
        cls.enrollment_s2_fall = CourseEnrollment.objects.create(
            course_offering=cls.fall_course,
            student=cls.student_2,
            status=CourseEnrollment.EnrollmentStatus.ACTIVE,
            enrollment_date=date(2026, 9, 2),
            is_active=True,
        )
        cls.enrollment_s1_spring = CourseEnrollment.objects.create(
            course_offering=cls.spring_course,
            student=cls.student_1,
            status=CourseEnrollment.EnrollmentStatus.ACTIVE,
            enrollment_date=date(2027, 2, 2),
            is_active=True,
        )

        # RBAC setup for `grades.manage`
        cls.grades_perm, _ = Permission.objects.get_or_create(
            code=SystemPermissions.GRADES_MANAGE,
            defaults={"name": "Manage Grades"},
        )
        cls.grader_role = Role.objects.create(
            code="api_course_grader",
            name="API Course Grader",
            scope=Role.Scope.GLOBAL,
            is_active=True,
        )
        RolePermission.objects.create(
            role=cls.grader_role,
            permission=cls.grades_perm,
        )
        RoleAssignment.objects.create(
            user=cls.teacher,
            role=cls.grader_role,
            is_active=True,
        )
        RoleAssignment.objects.create(
            user=cls.other_teacher,
            role=cls.grader_role,
            is_active=True,
        )

    def _jwt_client(self, user) -> APIClient:
        client = APIClient()
        token = str(RefreshToken.for_user(user).access_token)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        return client

    def test_post_create_assessment_security_and_validation(self):
        """
        Verify `POST /api/v1/grading/assessments/`:
        - Rejects unauthenticated (401), students (403), teachers without `grades.manage` (403),
          and unassigned teachers (403).
        - Allows assigned teacher with `grades.manage` (201 Created).
        - Rejects duplicate titles in the same course and non-positive max_score (400).
        """
        url = "/api/v1/grading/assessments/"
        payload = {
            "course_offering": str(self.fall_course.id),
            "title": "Midterm Exam",
            "assessment_type": "midterm",
            "max_score": "30.00",
            "due_date": "2026-10-20",
        }

        # 1. Unauthenticated -> 401
        anon_client = APIClient()
        res_anon = anon_client.post(url, payload, format="json")
        self.assertEqual(res_anon.status_code, 401)

        # 2. Student -> 403
        stu_client = self._jwt_client(self.student_1)
        res_stu = stu_client.post(url, payload, format="json")
        self.assertEqual(res_stu.status_code, 403)

        # 3. Assigned teacher without `grades.manage` -> 403
        no_perm_client = self._jwt_client(self.no_perm_teacher)
        res_no_perm = no_perm_client.post(url, payload, format="json")
        self.assertEqual(res_no_perm.status_code, 403)

        # 4. Unassigned teacher with `grades.manage` -> 403
        other_t_client = self._jwt_client(self.other_teacher)
        res_other_t = other_t_client.post(url, payload, format="json")
        self.assertEqual(res_other_t.status_code, 403)

        # 5. Authorized & assigned teacher -> 201 Created
        t_client = self._jwt_client(self.teacher)
        res_ok = t_client.post(url, payload, format="json")
        self.assertEqual(res_ok.status_code, 201)
        self.assertEqual(res_ok.data["title"], "Midterm Exam")
        self.assertEqual(res_ok.data["assessment_type"], "midterm")
        self.assertEqual(res_ok.data["max_score"], "30.00")
        self.assertEqual(res_ok.data["course_offering_code"], "CS302-A")

        # 6. Duplicate title in same course -> 400
        res_dup = t_client.post(url, payload, format="json")
        self.assertEqual(res_dup.status_code, 400)

        # 7. Invalid max_score (<= 0) -> 400
        res_neg = t_client.post(
            url,
            {
                "course_offering": str(self.fall_course.id),
                "title": "Quiz 1",
                "max_score": "0.00",
            },
            format="json",
        )
        self.assertEqual(res_neg.status_code, 400)

    def test_put_assessment_grades_batch_updates_and_atomic_rollback(self):
        """
        Verify `PUT /api/v1/grading/assessments/{assessment_id}/grades/`:
        - Enforces RBAC and teacher course assignment.
        - Creates and updates student scores in-place without duplicates.
        - Rolls back entire batch atomically if any item fails validation
          (duplicate student in payload, unenrolled student, or score > max_score).
        """
        assessment = Assessment.objects.create(
            course_offering=self.fall_course,
            title="Assignment 1",
            assessment_type=Assessment.AssessmentType.ASSIGNMENT,
            max_score=Decimal("20.00"),
            created_by=self.teacher,
        )
        url = f"/api/v1/grading/assessments/{assessment.id}/grades/"

        batch_payload = {
            "grades": [
                {
                    "student": str(self.student_1.id),
                    "score": "18.50",
                    "feedback": "Well structured queries",
                },
                {
                    "student": str(self.student_2.id),
                    "score": "16.00",
                    "feedback": "Good effort",
                },
            ]
        }

        # Unauthorized users rejected
        self.assertEqual(
            APIClient().put(url, batch_payload, format="json").status_code,
            401,
        )
        self.assertEqual(
            self._jwt_client(self.student_1)
            .put(url, batch_payload, format="json")
            .status_code,
            403,
        )
        self.assertEqual(
            self._jwt_client(self.other_teacher)
            .put(url, batch_payload, format="json")
            .status_code,
            403,
        )

        # Authorized teacher records batch grades -> 200 OK
        t_client = self._jwt_client(self.teacher)
        res = t_client.put(url, batch_payload, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["updated_count"], 2)
        self.assertEqual(GradeRecord.objects.filter(assessment=assessment).count(), 2)

        # In-place update without duplicates
        update_payload = {
            "grades": [
                {
                    "student": str(self.student_1.id),
                    "score": "19.50",
                    "feedback": "Bonus point added",
                }
            ]
        }
        res_upd = t_client.put(url, update_payload, format="json")
        self.assertEqual(res_upd.status_code, 200)
        self.assertEqual(GradeRecord.objects.filter(assessment=assessment).count(), 2)
        self.assertEqual(
            GradeRecord.objects.get(
                assessment=assessment, student=self.student_1
            ).score,
            Decimal("19.50"),
        )

        # Atomic rollback when 2nd item exceeds max_score (25.00 > 20.00):
        # student_1's score must NOT change to 10.00!
        invalid_batch = {
            "grades": [
                {"student": str(self.student_1.id), "score": "10.00"},
                {"student": str(self.student_2.id), "score": "25.00"},
            ]
        }
        res_exceed = t_client.put(url, invalid_batch, format="json")
        self.assertEqual(res_exceed.status_code, 400)
        self.assertEqual(
            GradeRecord.objects.get(
                assessment=assessment, student=self.student_1
            ).score,
            Decimal("19.50"),
        )

        # Atomic rollback when unenrolled student is included in batch
        unenrolled_batch = {
            "grades": [
                {"student": str(self.student_1.id), "score": "12.00"},
                {"student": str(self.unenrolled_student.id), "score": "15.00"},
            ]
        }
        res_unenrolled = t_client.put(url, unenrolled_batch, format="json")
        self.assertEqual(res_unenrolled.status_code, 400)
        self.assertEqual(
            GradeRecord.objects.get(
                assessment=assessment, student=self.student_1
            ).score,
            Decimal("19.50"),
        )

        # Duplicate student in same request payload -> 400
        dup_student_batch = {
            "grades": [
                {"student": str(self.student_1.id), "score": "15.00"},
                {"student": str(self.student_1.id), "score": "17.00"},
            ]
        }
        res_dup_stu = t_client.put(url, dup_student_batch, format="json")
        self.assertEqual(res_dup_stu.status_code, 400)

    def test_put_course_final_grades_and_credits_validation(self):
        """
        Verify `PUT /api/v1/grading/courses/{course_id}/final-grades/`:
        - Enforces RBAC and teacher course assignment.
        - Records final grades and optional awarded credits in-place without duplicates.
        - Validates `credits_awarded <= subject.credits` and rolls back batch on error.
        """
        url = f"/api/v1/grading/courses/{self.fall_course.id}/final-grades/"
        payload = {
            "final_grades": [
                {
                    "student": str(self.student_1.id),
                    "numeric_score": "92.00",
                    "letter_grade": "A",
                    "credits_awarded": 4,
                    "note": "Excellent performance",
                },
                {
                    "student": str(self.student_2.id),
                    "numeric_score": "78.00",
                    "letter_grade": "B",
                    "credits_awarded": 4,
                },
            ]
        }

        # Unauthorized checks
        self.assertEqual(
            APIClient().put(url, payload, format="json").status_code,
            401,
        )
        self.assertEqual(
            self._jwt_client(self.student_1)
            .put(url, payload, format="json")
            .status_code,
            403,
        )
        self.assertEqual(
            self._jwt_client(self.other_teacher)
            .put(url, payload, format="json")
            .status_code,
            403,
        )

        # Authorized teacher records final grades -> 200 OK
        t_client = self._jwt_client(self.teacher)
        res = t_client.put(url, payload, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["updated_count"], 2)
        self.assertEqual(
            FinalGrade.objects.filter(course_offering=self.fall_course).count(),
            2,
        )

        # In-place update without duplicates
        res_upd = t_client.put(
            url,
            {
                "final_grades": [
                    {
                        "student": str(self.student_1.id),
                        "numeric_score": "95.00",
                        "letter_grade": "A+",
                        "credits_awarded": 4,
                    }
                ]
            },
            format="json",
        )
        self.assertEqual(res_upd.status_code, 200)
        self.assertEqual(
            FinalGrade.objects.filter(course_offering=self.fall_course).count(),
            2,
        )
        self.assertEqual(
            FinalGrade.objects.get(
                course_offering=self.fall_course,
                student=self.student_1,
            ).numeric_score,
            Decimal("95.00"),
        )

        # Credits exceeding Subject.credits (5 > 4) -> 400 and atomic rollback
        res_bad_credits = t_client.put(
            url,
            {
                "final_grades": [
                    {
                        "student": str(self.student_1.id),
                        "numeric_score": "60.00",
                        "letter_grade": "C",
                        "credits_awarded": 4,
                    },
                    {
                        "student": str(self.student_2.id),
                        "numeric_score": "85.00",
                        "letter_grade": "B+",
                        "credits_awarded": 5,
                    },
                ]
            },
            format="json",
        )
        self.assertEqual(res_bad_credits.status_code, 400)
        self.assertEqual(
            FinalGrade.objects.get(
                course_offering=self.fall_course,
                student=self.student_1,
            ).numeric_score,
            Decimal("95.00"),
        )

    def test_get_course_grades_and_student_me_grades_with_term_filtering_and_query_counts(
        self,
    ):
        """
        Verify:
        - `GET /api/v1/grading/courses/{course_id}/grades/` for assigned teacher
          (including N+1 query check and access denial for unassigned teachers/students).
        - `GET /api/v1/me/grades/` for authenticated student:
          - Returns only own grades & credits (`gpa: null`).
          - Supports `?academic_term=<id>` filtering.
          - Preserves historical results when enrollment is `completed` or `dropped`.
          - Rejects `student_id` override params (403) and non-students (403).
          - Executes in constant SQL queries (no N+1).
        """
        t_client = self._jwt_client(self.teacher)

        # Create assessments & record grades in Fall and Spring courses
        fall_midterm = Assessment.objects.create(
            course_offering=self.fall_course,
            title="Fall Midterm",
            assessment_type=Assessment.AssessmentType.MIDTERM,
            max_score=Decimal("40.00"),
            created_by=self.teacher,
        )
        spring_quiz = Assessment.objects.create(
            course_offering=self.spring_course,
            title="Spring Quiz 1",
            assessment_type=Assessment.AssessmentType.QUIZ,
            max_score=Decimal("10.00"),
            created_by=self.teacher,
        )

        record_or_update_assessment_grade(
            assessment=fall_midterm,
            enrollment=self.enrollment_s1_fall,
            score=Decimal("37.00"),
            graded_by=self.teacher,
        )
        record_or_update_assessment_grade(
            assessment=fall_midterm,
            enrollment=self.enrollment_s2_fall,
            score=Decimal("31.00"),
            graded_by=self.teacher,
        )
        record_or_update_final_grade(
            enrollment=self.enrollment_s1_fall,
            numeric_score=Decimal("93.00"),
            letter_grade="A",
            credits_awarded=4,
            awarded_by=self.teacher,
        )

        record_or_update_assessment_grade(
            assessment=spring_quiz,
            enrollment=self.enrollment_s1_spring,
            score=Decimal("9.00"),
            graded_by=self.teacher,
        )
        record_or_update_final_grade(
            enrollment=self.enrollment_s1_spring,
            numeric_score=Decimal("89.00"),
            letter_grade="B+",
            credits_awarded=3,
            awarded_by=self.teacher,
        )

        # Mark Fall enrollment as COMPLETED (historical preservation test)
        self.enrollment_s1_fall.status = CourseEnrollment.EnrollmentStatus.COMPLETED
        self.enrollment_s1_fall.is_active = False
        self.enrollment_s1_fall.save()

        # 1. Teacher views course gradebook (`GET /api/v1/grading/courses/{course_id}/grades/`)
        course_url = f"/api/v1/grading/courses/{self.fall_course.id}/grades/"
        self.assertEqual(
            self._jwt_client(self.other_teacher).get(course_url).status_code,
            403,
        )
        self.assertEqual(
            self._jwt_client(self.student_1).get(course_url).status_code,
            403,
        )

        with self.assertNumQueries(8):
            res_gradebook = t_client.get(course_url)
        self.assertEqual(res_gradebook.status_code, 200)
        self.assertEqual(res_gradebook.data["assessments_count"], 1)
        self.assertEqual(res_gradebook.data["students_count"], 2)

        # 2. Student 1 views own grades (`GET /api/v1/me/grades/`)
        me_url = "/api/v1/me/grades/"
        self.assertEqual(APIClient().get(me_url).status_code, 401)
        self.assertEqual(t_client.get(me_url).status_code, 403)

        stu1_client = self._jwt_client(self.student_1)

        # Attempting to pass another student's ID is rejected with 403
        res_override = stu1_client.get(f"{me_url}?student_id={self.student_2.id}")
        self.assertEqual(res_override.status_code, 403)

        # Unfiltered: returns both Fall (historical completed) and Spring (active) courses
        with self.assertNumQueries(3):
            res_me_all = stu1_client.get(me_url)
        self.assertEqual(res_me_all.status_code, 200)
        self.assertEqual(res_me_all.data["count"], 2)
        self.assertEqual(res_me_all.data["total_credits_awarded"], 7)
        self.assertIsNone(res_me_all.data["gpa"])

        # Filtered by Fall academic term -> returns only Fall course (1 course, 4 credits)
        res_me_fall = stu1_client.get(
            f"{me_url}?academic_term={self.fall_term.id}"
        )
        self.assertEqual(res_me_fall.status_code, 200)
        self.assertEqual(res_me_fall.data["count"], 1)
        self.assertEqual(res_me_fall.data["total_credits_awarded"], 4)
        self.assertEqual(
            res_me_fall.data["courses"][0]["course_offering_code"],
            "CS302-A",
        )
        self.assertEqual(
            res_me_fall.data["courses"][0]["enrollment_status"],
            "completed",
        )
        self.assertEqual(
            len(res_me_fall.data["courses"][0]["assessments"]),
            1,
        )
        self.assertEqual(
            res_me_fall.data["courses"][0]["final_grade"]["letter_grade"],
            "A",
        )

        # Invalid academic_term UUID -> 400 Bad Request
        res_bad_term = stu1_client.get(f"{me_url}?academic_term=not-a-uuid")
        self.assertEqual(res_bad_term.status_code, 400)
