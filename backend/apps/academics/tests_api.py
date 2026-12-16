from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from apps.organization.models import Department, DepartmentMembership

User = get_user_model()


class AcademicsAndTeacherAPITests(APITestCase):
    def setUp(self):
        self.admin_dept = Department.objects.create(
            code="ADMIN", name="Administration"
        )
        self.admin_user = User.objects.create_user(
            login_id="ACAD_ADM_01",
            password="StrongPassword123!",
            user_type=User.UserType.STAFF,
        )
        DepartmentMembership.objects.create(
            user=self.admin_user, department=self.admin_dept, is_active=True
        )
        self.teacher_1 = User.objects.create_user(
            login_id="ACAD_TCH_01",
            password="StrongPassword123!",
            user_type=User.UserType.TEACHER,
        )
        self.teacher_2 = User.objects.create_user(
            login_id="ACAD_TCH_02",
            password="StrongPassword123!",
            user_type=User.UserType.TEACHER,
        )
        self.student = User.objects.create_user(
            login_id="ACAD_STU_01",
            password="StrongPassword123!",
            user_type=User.UserType.STUDENT,
        )

    def test_academics_crud_and_teacher_scoped_access(self):
        self.client.force_authenticate(user=self.admin_user)

        term = self.client.post(
            "/api/v1/academics/terms/",
            {
                "name": "Fall 2026",
                "start_date": "2026-09-01",
                "end_date": "2026-12-30",
            },
            format="json",
        )
        self.assertEqual(term.status_code, status.HTTP_201_CREATED)
        term_id = term.data["id"]

        group = self.client.post(
            "/api/v1/academics/groups/",
            {"code": "SE-101", "name": "Software Eng 101", "academic_term": term_id},
            format="json",
        )
        self.assertEqual(group.status_code, status.HTTP_201_CREATED)
        group_id = group.data["id"]

        subject = self.client.post(
            "/api/v1/academics/subjects/",
            {"code": "CS101", "name": "Algorithms", "credits": 6},
            format="json",
        )
        self.assertEqual(subject.status_code, status.HTTP_201_CREATED)
        subject_id = subject.data["id"]

        offering = self.client.post(
            "/api/v1/academics/course-offerings/",
            {
                "code": "CS101-F26",
                "subject": subject_id,
                "academic_term": term_id,
                "academic_group_ids": [group_id],
            },
            format="json",
        )
        self.assertEqual(offering.status_code, status.HTTP_201_CREATED)
        offering_id = offering.data["id"]

        assign = self.client.post(
            "/api/v1/academics/teaching-assignments/",
            {"course_offering": offering_id, "teacher": str(self.teacher_1.id)},
            format="json",
        )
        self.assertEqual(assign.status_code, status.HTTP_201_CREATED)

        # Duplicate teaching assignment rejected
        dup = self.client.post(
            "/api/v1/academics/teaching-assignments/",
            {"course_offering": offering_id, "teacher": str(self.teacher_1.id)},
            format="json",
        )
        self.assertEqual(dup.status_code, status.HTTP_400_BAD_REQUEST)

        # Teacher 1 sees assigned course and group
        self.client.force_authenticate(user=self.teacher_1)
        t1_courses = self.client.get("/api/v1/teacher/courses/")
        self.assertEqual(t1_courses.status_code, status.HTTP_200_OK)
        self.assertEqual(len(t1_courses.data), 1)
        self.assertEqual(t1_courses.data[0]["code"], "CS101-F26")

        t1_groups = self.client.get("/api/v1/teacher/groups/")
        self.assertEqual(t1_groups.status_code, status.HTTP_200_OK)
        self.assertEqual(len(t1_groups.data), 1)
        self.assertEqual(t1_groups.data[0]["code"], "SE-101")

        # Teacher 2 sees nothing (isolated)
        self.client.force_authenticate(user=self.teacher_2)
        t2_courses = self.client.get("/api/v1/teacher/courses/")
        self.assertEqual(t2_courses.status_code, status.HTTP_200_OK)
        self.assertEqual(len(t2_courses.data), 0)

        # Student denied
        self.client.force_authenticate(user=self.student)
        self.assertEqual(
            self.client.get("/api/v1/teacher/courses/").status_code,
            status.HTTP_403_FORBIDDEN,
        )
