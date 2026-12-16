from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from apps.access_control.models import Role, SystemPermissions
from apps.access_control.services import (
    assign_permission_to_role,
    assign_role,
    ensure_default_permissions,
)
from apps.announcements.models import Announcement
from apps.organization.models import Department, DepartmentMembership

User = get_user_model()


class AnnouncementAdminExtensionTests(APITestCase):
    def setUp(self):
        perms = {p.code: p for p in ensure_default_permissions()}
        self.pub_role = Role.objects.create(
            code="PUBLISHER", name="Publisher", scope=Role.Scope.DEPARTMENT
        )
        assign_permission_to_role(
            role=self.pub_role,
            permission=perms[SystemPermissions.ANNOUNCEMENTS_PUBLISH],
        )

        self.dept_a = Department.objects.create(code="DEPTA", name="Dept A")
        self.dept_b = Department.objects.create(code="DEPTB", name="Dept B")

        self.staff_a = User.objects.create_user(
            login_id="ANN_STF_A",
            password="StrongPassword123!",
            user_type=User.UserType.STAFF,
        )
        DepartmentMembership.objects.create(
            user=self.staff_a, department=self.dept_a, is_active=True
        )
        assign_role(user=self.staff_a, role=self.pub_role, department=self.dept_a)

        self.staff_b = User.objects.create_user(
            login_id="ANN_STF_B",
            password="StrongPassword123!",
            user_type=User.UserType.STAFF,
        )
        DepartmentMembership.objects.create(
            user=self.staff_b, department=self.dept_b, is_active=True
        )
        assign_role(user=self.staff_b, role=self.pub_role, department=self.dept_b)

    def test_department_scoped_list_patch_and_delete(self):
        self.client.force_authenticate(user=self.staff_a)

        created = self.client.post(
            "/api/v1/announcements/",
            {
                "department": str(self.dept_a.id),
                "title": "Draft Title",
                "content": "Draft content",
                "target_all_students": True,
            },
            format="json",
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        ann_id = created.data["id"]

        # Staff A sees Dept A announcement
        list_a = self.client.get("/api/v1/announcements/")
        self.assertEqual(list_a.status_code, status.HTTP_200_OK)
        self.assertEqual(list_a.data["count"], 1)

        # Staff B cannot see Dept A announcement in list or detail
        self.client.force_authenticate(user=self.staff_b)
        list_b = self.client.get("/api/v1/announcements/")
        self.assertEqual(list_b.status_code, status.HTTP_200_OK)
        self.assertEqual(list_b.data["count"], 0)
        self.assertEqual(
            self.client.get(f"/api/v1/announcements/{ann_id}/").status_code,
            status.HTTP_403_FORBIDDEN,
        )

        # Staff A can PATCH draft
        self.client.force_authenticate(user=self.staff_a)
        patched = self.client.patch(
            f"/api/v1/announcements/{ann_id}/",
            {"title": "Updated Draft Title"},
            format="json",
        )
        self.assertEqual(patched.status_code, status.HTTP_200_OK)
        self.assertEqual(patched.data["title"], "Updated Draft Title")

        # Staff A can DELETE draft
        deleted = self.client.delete(f"/api/v1/announcements/{ann_id}/")
        self.assertEqual(deleted.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Announcement.objects.filter(pk=ann_id).exists())
