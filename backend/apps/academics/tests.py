import uuid
from datetime import date
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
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

User = get_user_model()


class AcademicsFoundationTests(TestCase):
    """
    Test suite for TASK 07: Academics Foundation (`AcademicTerm`,
    `AcademicGroup`, `StudentGroupMembership`, and `Subject`).
    """

    def setUp(self):
        self.term_fall = AcademicTerm.objects.create(
            name="2026-2027 Fall Semester",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 1, 15),
        )
        self.group_23e = AcademicGroup.objects.create(
            code="23e",
            name="Engineering Cohort 23E",
            academic_term=self.term_fall,
        )
        self.group_n3c = AcademicGroup.objects.create(
            code="n3c",
            name="Japanese Language Level N3 Group C",
            academic_term=self.term_fall,
        )

        self.student_user = User.objects.create_user(
            login_id="STU_ACAD_01",
            password="StudentPassword!2026",
            first_name="Sardor",
            last_name="Aliyev",
            user_type=User.UserType.STUDENT,
        )
        self.teacher_user = User.objects.create_user(
            login_id="TCH_ACAD_01",
            password="TeacherPassword!2026",
            user_type=User.UserType.TEACHER,
        )
        self.staff_user = User.objects.create_user(
            login_id="STF_ACAD_01",
            password="StaffPassword!2026",
            user_type=User.UserType.STAFF,
        )

    def test_academic_term_creation_and_date_range_validation(self):
        """AcademicTerm validates that end_date is strictly after start_date."""
        self.assertIsInstance(self.term_fall.id, uuid.UUID)
        self.assertTrue(self.term_fall.is_active)
        self.assertEqual(
            str(self.term_fall),
            "2026-2027 Fall Semester (2026-09-01 — 2027-01-15)",
        )

        # Equal dates must fail validation
        with self.assertRaises(ValidationError):
            AcademicTerm.objects.create(
                name="Invalid Same Day Term",
                start_date=date(2026, 9, 1),
                end_date=date(2026, 9, 1),
            )

        # End date before start date must fail validation
        with self.assertRaises(ValidationError):
            AcademicTerm.objects.create(
                name="Invalid Reversed Term",
                start_date=date(2026, 12, 1),
                end_date=date(2026, 9, 1),
            )

    def test_academic_group_creation_and_unique_code(self):
        """
        AcademicGroup normalizes code to uppercase, links to AcademicTerm,
        and enforces unique code per term.
        """
        self.assertIsInstance(self.group_23e.id, uuid.UUID)
        self.assertEqual(self.group_23e.code, "23E")
        self.assertEqual(self.group_n3c.code, "N3C")
        self.assertEqual(self.group_23e.academic_term, self.term_fall)
        self.assertEqual(self.term_fall.groups.count(), 2)

        with self.assertRaises(ValidationError):
            AcademicGroup.objects.create(
                code="23E",
                name="Duplicate 23E Group",
                academic_term=self.term_fall,
            )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                AcademicGroup.objects.bulk_create(
                    [
                        AcademicGroup(
                            code="23E",
                            name="Duplicate 23E Group DB Level",
                            academic_term=self.term_fall,
                        )
                    ]
                )

    def test_student_group_membership_validates_user_is_student(self):
        """Only users with user_type='student' can be added to StudentGroupMembership."""
        membership = StudentGroupMembership.objects.create(
            student=self.student_user,
            academic_group=self.group_23e,
            enrollment_date=date(2026, 9, 2),
        )
        self.assertIsInstance(membership.id, uuid.UUID)
        self.assertTrue(membership.is_active)
        self.assertEqual(membership.enrollment_date, date(2026, 9, 2))

        # Teacher cannot be enrolled as a student
        with self.assertRaises(ValidationError):
            StudentGroupMembership.objects.create(
                student=self.teacher_user,
                academic_group=self.group_23e,
            )

        # Administrative staff cannot be enrolled as a student
        with self.assertRaises(ValidationError):
            StudentGroupMembership.objects.create(
                student=self.staff_user,
                academic_group=self.group_23e,
            )

    def test_student_can_belong_to_multiple_groups_simultaneously(self):
        """
        A student can hold active memberships in multiple different groups
        (e.g., 23E and N3C).
        """
        m_23e = StudentGroupMembership.objects.create(
            student=self.student_user,
            academic_group=self.group_23e,
            is_active=True,
        )
        m_n3c = StudentGroupMembership.objects.create(
            student=self.student_user,
            academic_group=self.group_n3c,
            is_active=True,
        )

        active_groups = self.student_user.group_memberships.filter(is_active=True)
        self.assertEqual(active_groups.count(), 2)
        self.assertIn(m_23e, active_groups)
        self.assertIn(m_n3c, active_groups)

    def test_prevent_duplicate_active_student_group_membership(self):
        """Duplicate active memberships for the same student and group are rejected."""
        StudentGroupMembership.objects.create(
            student=self.student_user,
            academic_group=self.group_23e,
            is_active=True,
        )

        with self.assertRaises(ValidationError):
            StudentGroupMembership.objects.create(
                student=self.student_user,
                academic_group=self.group_23e,
                is_active=True,
            )

    def test_historical_student_group_memberships_preserved(self):
        """
        Deactivating an old group membership preserves history and allows
        new active enrollment.
        """
        historical = StudentGroupMembership.objects.create(
            student=self.student_user,
            academic_group=self.group_n3c,
            enrollment_date=date(2026, 9, 1),
            is_active=False,
        )
        current = StudentGroupMembership.objects.create(
            student=self.student_user,
            academic_group=self.group_n3c,
            enrollment_date=date(2026, 10, 15),
            is_active=True,
        )

        self.assertFalse(historical.is_active)
        self.assertTrue(current.is_active)
        self.assertEqual(
            StudentGroupMembership.objects.filter(
                student=self.student_user,
                academic_group=self.group_n3c,
            ).count(),
            2,
        )

    def test_subject_creation_optional_credits_and_uniqueness(self):
        """Subject supports optional credits, normalizes code, and enforces unique code."""
        subj_cs = Subject.objects.create(
            code="cs101",
            name="  Algorithms & Data Structures  ",
            credits=4,
        )
        subj_seminar = Subject.objects.create(
            code="SEM01",
            name="Career Orientation Seminar",
            credits=None,
        )

        self.assertIsInstance(subj_cs.id, uuid.UUID)
        self.assertEqual(subj_cs.code, "CS101")
        self.assertEqual(subj_cs.name, "Algorithms & Data Structures")
        self.assertEqual(subj_cs.credits, 4)
        self.assertTrue(subj_cs.is_active)

        self.assertIsNone(subj_seminar.credits)
        self.assertTrue(subj_seminar.is_active)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Subject.objects.create(
                    code="CS101",
                    name="Duplicate Subject Code",
                    credits=3,
                )

    def test_models_registered_in_django_admin(self):
        """Verify all academics models are registered in Django Admin."""
        self.assertIn(AcademicTerm, admin.site._registry)
        self.assertIn(AcademicGroup, admin.site._registry)
        self.assertIn(StudentGroupMembership, admin.site._registry)
        self.assertIn(Subject, admin.site._registry)


class CourseOfferingAndAssignmentsTests(TestCase):
    """
    Test suite for TASK 08: Course Offerings & Teaching Assignments
    (`CourseOffering`, `CourseOfferingGroup`, `TeachingAssignment`, `CourseEnrollment`).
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
            name="Introduction to Computer Science",
            credits=4,
        )
        self.subject_jp = Subject.objects.create(
            code="JLPT-N3",
            name="Japanese Language Level N3",
            credits=6,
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
        self.group_spring_24a = AcademicGroup.objects.create(
            code="24A",
            name="Engineering Cohort 24A (Spring)",
            academic_term=self.term_spring,
        )

        self.student_1 = User.objects.create_user(
            login_id="STU_C01",
            password="StudentPassword!2026",
            first_name="Aziz",
            last_name="Karimov",
            user_type=User.UserType.STUDENT,
        )
        self.student_2 = User.objects.create_user(
            login_id="STU_C02",
            password="StudentPassword!2026",
            first_name="Malika",
            last_name="Rustamova",
            user_type=User.UserType.STUDENT,
        )
        self.teacher_1 = User.objects.create_user(
            login_id="TCH_C01",
            password="TeacherPassword!2026",
            first_name="Bobur",
            last_name="Tursunov",
            user_type=User.UserType.TEACHER,
        )
        self.teacher_2 = User.objects.create_user(
            login_id="TCH_C02",
            password="TeacherPassword!2026",
            first_name="Nilufar",
            last_name="Saidova",
            user_type=User.UserType.TEACHER,
        )
        self.inactive_teacher = User.objects.create_user(
            login_id="TCH_INACTIVE",
            password="TeacherPassword!2026",
            user_type=User.UserType.TEACHER,
            is_active=False,
        )
        self.staff_user = User.objects.create_user(
            login_id="STF_C01",
            password="StaffPassword!2026",
            user_type=User.UserType.STAFF,
        )

    def test_course_offering_multiple_per_subject_and_unique_code_per_term(self):
        """
        The same Subject can have multiple CourseOfferings in one AcademicTerm,
        offering codes are unique per term, and the same code can be reused in another term.
        """
        offering_a = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_fall,
            code=" cs101-a ",
        )
        offering_b = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_fall,
            code="CS101-B",
        )
        offering_spring_a = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_spring,
            code="CS101-A",
        )

        self.assertEqual(offering_a.code, "CS101-A")
        self.assertEqual(offering_b.code, "CS101-B")
        self.assertEqual(offering_spring_a.code, "CS101-A")
        self.assertEqual(
            self.subject_cs.course_offerings.filter(academic_term=self.term_fall).count(),
            2,
        )

        # Duplicate offering code within the same term must fail
        with self.assertRaises(ValidationError):
            CourseOffering.objects.create(
                subject=self.subject_jp,
                academic_term=self.term_fall,
                code="CS101-A",
            )

    def test_course_offering_shared_by_multiple_groups_and_prevent_duplicates(self):
        """
        A CourseOffering can be shared by multiple AcademicGroups in the same term,
        and duplicate group assignments are prevented.
        """
        offering = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_fall,
            code="CS101-SHARED",
        )
        link_23e = CourseOfferingGroup.objects.create(
            course_offering=offering,
            academic_group=self.group_23e,
        )
        link_23f = CourseOfferingGroup.objects.create(
            course_offering=offering,
            academic_group=self.group_23f,
        )

        self.assertEqual(offering.offering_groups.count(), 2)
        self.assertIn(link_23e, offering.offering_groups.all())
        self.assertIn(link_23f, offering.offering_groups.all())

        # Duplicate group assignment to the same course offering must fail
        with self.assertRaises(ValidationError):
            CourseOfferingGroup.objects.create(
                course_offering=offering,
                academic_group=self.group_23e,
            )

    def test_course_offering_group_validates_matching_academic_terms(self):
        """
        CourseOfferingGroup rejects linking an AcademicGroup from a different AcademicTerm.
        """
        fall_offering = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_fall,
            code="CS101-FALL",
        )

        with self.assertRaises(ValidationError):
            CourseOfferingGroup.objects.create(
                course_offering=fall_offering,
                academic_group=self.group_spring_24a,
            )

    def test_teaching_assignment_multiple_teachers_eligibility_and_duplicates(self):
        """
        TeachingAssignment supports co-teaching, enforces teacher account eligibility,
        blocks duplicate active assignments, and preserves historical assignments.
        """
        offering = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_fall,
            code="CS101-TEAM",
        )

        assign_1 = TeachingAssignment.objects.create(
            course_offering=offering,
            teacher=self.teacher_1,
        )
        assign_2 = TeachingAssignment.objects.create(
            course_offering=offering,
            teacher=self.teacher_2,
        )

        self.assertEqual(offering.teaching_assignments.filter(is_active=True).count(), 2)
        self.assertTrue(assign_1.is_active)
        self.assertTrue(assign_2.is_active)

        # Student cannot be assigned as teacher
        with self.assertRaises(ValidationError):
            TeachingAssignment.objects.create(
                course_offering=offering,
                teacher=self.student_1,
            )

        # Administrative staff cannot be assigned as teacher
        with self.assertRaises(ValidationError):
            TeachingAssignment.objects.create(
                course_offering=offering,
                teacher=self.staff_user,
            )

        # Inactive teacher cannot receive an active teaching assignment
        with self.assertRaises(ValidationError):
            TeachingAssignment.objects.create(
                course_offering=offering,
                teacher=self.inactive_teacher,
                is_active=True,
            )

        # Duplicate active assignment for the same teacher on the same offering is blocked
        with self.assertRaises(ValidationError):
            TeachingAssignment.objects.create(
                course_offering=offering,
                teacher=self.teacher_1,
                is_active=True,
            )

        # Deactivating assignment preserves history and allows future active re-assignment
        assign_1.is_active = False
        assign_1.save()

        reassigned = TeachingAssignment.objects.create(
            course_offering=offering,
            teacher=self.teacher_1,
            is_active=True,
        )
        self.assertTrue(reassigned.is_active)
        self.assertEqual(
            TeachingAssignment.objects.filter(
                course_offering=offering,
                teacher=self.teacher_1,
            ).count(),
            2,
        )

    def test_course_enrollment_validation_duplicates_and_history(self):
        """
        CourseEnrollment validates student account type, prevents duplicate active
        enrollments, and preserves historical dropped/completed records.
        """
        offering = CourseOffering.objects.create(
            subject=self.subject_jp,
            academic_term=self.term_fall,
            code="JLPT-N3-01",
        )

        enrollment = CourseEnrollment.objects.create(
            course_offering=offering,
            student=self.student_1,
            enrollment_date=date(2026, 9, 3),
        )
        self.assertEqual(enrollment.status, CourseEnrollment.EnrollmentStatus.ACTIVE)
        self.assertTrue(enrollment.is_active)

        # Non-students cannot enroll in courses
        with self.assertRaises(ValidationError):
            CourseEnrollment.objects.create(
                course_offering=offering,
                student=self.teacher_1,
            )

        with self.assertRaises(ValidationError):
            CourseEnrollment.objects.create(
                course_offering=offering,
                student=self.staff_user,
            )

        # Duplicate active enrollment for the same student and course offering is blocked
        with self.assertRaises(ValidationError):
            CourseEnrollment.objects.create(
                course_offering=offering,
                student=self.student_1,
            )

        # Dropping the course updates is_active to False and preserves history
        enrollment.status = CourseEnrollment.EnrollmentStatus.DROPPED
        enrollment.save()
        self.assertFalse(enrollment.is_active)

        # Student can re-enroll later with a new active record while keeping history
        reenrollment = CourseEnrollment.objects.create(
            course_offering=offering,
            student=self.student_1,
            enrollment_date=date(2026, 10, 1),
        )
        self.assertTrue(reenrollment.is_active)
        self.assertEqual(
            reenrollment.status,
            CourseEnrollment.EnrollmentStatus.ACTIVE,
        )
        self.assertEqual(
            CourseEnrollment.objects.filter(
                course_offering=offering,
                student=self.student_1,
            ).count(),
            2,
        )

    def test_group_assignment_does_not_auto_enroll_group_members(self):
        """
        Assigning an AcademicGroup to a CourseOffering does NOT automatically enroll
        every group member into CourseEnrollment.
        """
        StudentGroupMembership.objects.create(
            student=self.student_1,
            academic_group=self.group_23e,
            is_active=True,
        )
        StudentGroupMembership.objects.create(
            student=self.student_2,
            academic_group=self.group_23e,
            is_active=True,
        )
        offering = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_fall,
            code="CS101-NO-AUTO",
        )
        CourseOfferingGroup.objects.create(
            course_offering=offering,
            academic_group=self.group_23e,
        )

        # Zero CourseEnrollments should exist until explicitly created
        self.assertEqual(CourseEnrollment.objects.filter(course_offering=offering).count(), 0)

    def test_task08_models_registered_in_django_admin(self):
        """Verify TASK 08 models are registered in Django Admin."""
        self.assertIn(CourseOffering, admin.site._registry)
        self.assertIn(CourseOfferingGroup, admin.site._registry)
        self.assertIn(TeachingAssignment, admin.site._registry)
        self.assertIn(CourseEnrollment, admin.site._registry)

    def test_academic_group_same_code_allowed_across_different_semesters(self):
        """
        TASK 08A: The same group code (e.g., 23E, N3C) can exist in different
        academic terms, with consistent uppercase normalization.
        """
        spring_23e = AcademicGroup.objects.create(
            code="  23e  ",
            name="Engineering Cohort 23E (Spring)",
            academic_term=self.term_spring,
        )
        spring_n3c = AcademicGroup.objects.create(
            code="n3c",
            name="Japanese Language Level N3 Group C (Spring)",
            academic_term=self.term_spring,
        )

        self.assertEqual(spring_23e.code, "23E")
        self.assertEqual(spring_n3c.code, "N3C")
        self.assertNotEqual(self.group_23e.id, spring_23e.id)
        self.assertEqual(self.group_23e.academic_term, self.term_fall)
        self.assertEqual(spring_23e.academic_term, self.term_spring)
        self.assertEqual(AcademicGroup.objects.filter(code="23E").count(), 2)

    def test_academic_group_same_code_rejected_within_same_semester(self):
        """
        TASK 08A: Duplicate group codes within the same AcademicTerm are rejected
        both by model clean() validation and by the database UniqueConstraint.
        """
        with self.assertRaises(ValidationError):
            AcademicGroup.objects.create(
                code=" 23e ",
                name="Duplicate Fall 23E",
                academic_term=self.term_fall,
            )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                AcademicGroup.objects.bulk_create(
                    [
                        AcademicGroup(
                            code="23E",
                            name="Duplicate Fall 23E via bulk_create",
                            academic_term=self.term_fall,
                        )
                    ]
                )

    def test_existing_course_offering_group_relationships_remain_valid(self):
        """
        TASK 08A: CourseOfferingGroup relationships remain valid when the same
        group code ('23E') exists in both Fall and Spring terms, and cross-term
        mismatches are still rejected.
        """
        spring_23e = AcademicGroup.objects.create(
            code="23E",
            name="Engineering Cohort 23E (Spring)",
            academic_term=self.term_spring,
        )
        fall_offering = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_fall,
            code="CS101-FALL",
        )
        spring_offering = CourseOffering.objects.create(
            subject=self.subject_cs,
            academic_term=self.term_spring,
            code="CS101-SPRING",
        )

        fall_link = CourseOfferingGroup.objects.create(
            course_offering=fall_offering,
            academic_group=self.group_23e,
        )
        spring_link = CourseOfferingGroup.objects.create(
            course_offering=spring_offering,
            academic_group=spring_23e,
        )

        self.assertEqual(fall_link.academic_group, self.group_23e)
        self.assertEqual(spring_link.academic_group, spring_23e)

        # Cross-term assignment (Fall 23E -> Spring CourseOffering) must still fail
        with self.assertRaises(ValidationError):
            CourseOfferingGroup.objects.create(
                course_offering=spring_offering,
                academic_group=self.group_23e,
            )
