from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from apps.academics.models import (
    AcademicGroup,
    AcademicTerm,
    CourseOffering,
    Subject,
)
from apps.organization.models import Department, DepartmentMembership

User = get_user_model()


class TimetableAdminAndTeacherAPITests(APITestCase):
    def setUp(self):
        self.admin_dept = Department.objects.create(
            code="ADMIN", name="Administration"
        )
        self.admin_user = User.objects.create_user(
            login_id="TT_ADM_01",
            password="StrongPassword123!",
            user_type=User.UserType.STAFF,
        )
        DepartmentMembership.objects.create(
            user=self.admin_user, department=self.admin_dept, is_active=True
        )
        self.teacher = User.objects.create_user(
            login_id="TT_TCH_01",
            password="StrongPassword123!",
            user_type=User.UserType.TEACHER,
        )
        self.term = AcademicTerm.objects.create(
            name="Spring 2026",
            start_date="2026-01-01",
            end_date="2026-12-31",
            is_active=True,
        )
        self.group = AcademicGroup.objects.create(
            code="CS-201", name="CS 201", academic_term=self.term
        )
        self.subject = Subject.objects.create(code="CS201", name="Databases", credits=5)
        self.offering_1 = CourseOffering.objects.create(
            code="CS201-A", subject=self.subject, academic_term=self.term
        )
        self.offering_2 = CourseOffering.objects.create(
            code="CS201-B", subject=self.subject, academic_term=self.term
        )

    def test_bell_schedule_08_00_and_lesson_conflict_validation(self):
        self.client.force_authenticate(user=self.admin_user)

        room_1 = self.client.post(
            "/api/v1/timetable/rooms/",
            {"code": "A-101", "name": "Room 101", "building": "Main", "capacity": 40},
            format="json",
        )
        self.assertEqual(room_1.status_code, status.HTTP_201_CREATED)

        room_2 = self.client.post(
            "/api/v1/timetable/rooms/",
            {"code": "A-102", "name": "Room 102", "building": "Main", "capacity": 40},
            format="json",
        )
        self.assertEqual(room_2.status_code, status.HTTP_201_CREATED)

        schedule = self.client.post(
            "/api/v1/timetable/bell-schedules/",
            {"name": "Main Bell Schedule"},
            format="json",
        )
        self.assertEqual(schedule.status_code, status.HTTP_201_CREATED)
        periods = schedule.data["periods"]
        self.assertEqual(periods[0]["start_time"], "08:00:00")
        period_1_id = periods[0]["id"]

        rule_1 = self.client.post(
            "/api/v1/timetable/lesson-rules/",
            {
                "course_offering": str(self.offering_1.id),
                "room": room_1.data["id"],
                "period": period_1_id,
                "weekday": 1,
                "academic_group_ids": [str(self.group.id)],
                "teacher_ids": [str(self.teacher.id)],
            },
            format="json",
        )
        self.assertEqual(rule_1.status_code, status.HTTP_201_CREATED)

        # Room conflict in same room, weekday, period -> 400
        room_conflict = self.client.post(
            "/api/v1/timetable/lesson-rules/",
            {
                "course_offering": str(self.offering_2.id),
                "room": room_1.data["id"],
                "period": period_1_id,
                "weekday": 1,
            },
            format="json",
        )
        self.assertEqual(room_conflict.status_code, status.HTTP_400_BAD_REQUEST)

        # Teacher conflict in different room at same weekday/period -> 400
        teacher_conflict = self.client.post(
            "/api/v1/timetable/lesson-rules/",
            {
                "course_offering": str(self.offering_2.id),
                "room": room_2.data["id"],
                "period": period_1_id,
                "weekday": 1,
                "teacher_ids": [str(self.teacher.id)],
            },
            format="json",
        )
        self.assertEqual(teacher_conflict.status_code, status.HTTP_400_BAD_REQUEST)

        # Teacher self-service lesson rules & timetable
        self.client.force_authenticate(user=self.teacher)
        t_rules = self.client.get("/api/v1/teacher/lesson-rules/")
        self.assertEqual(t_rules.status_code, status.HTTP_200_OK)
        self.assertEqual(len(t_rules.data), 1)

        t_tt = self.client.get("/api/v1/teacher/timetable/?date=2026-12-14")
        self.assertEqual(t_tt.status_code, status.HTTP_200_OK)
        self.assertEqual(t_tt.data["count"], 1)
