# Backend Audit: Staff & Teacher Management

**Audit Date:** 2026-12-15  
**Branch:** `feat/web-staff-teacher-management`  
**Audited Repository:** `D:\ASYNEX\backend`

---

## 1. Executive Summary

The ASYNEX Django backend defines the database models and permission primitives for Staff, Teachers, Departments, and RBAC (`apps.accounts`, `apps.organization`, `apps.access_control`), and exposes the authenticated user's resolved `web_role` and `memberships` via `/api/v1/auth/login/` and `/api/v1/auth/me/`.

However, **no REST API endpoints exist yet** for listing, creating, updating, activating/deactivating, or assigning departments/roles to Staff or Teacher accounts. Those administrative operations currently exist **only in Django Admin (`/admin/`)**.

Per ASYNEX Web Portal engineering rules, the frontend **must not invent endpoints or fabricate records**. The Staff & Teacher Management pages therefore display live `/api/v1/auth/me/` context and an honest backend capability status matrix until the backend REST endpoints are implemented.

---

## 2. Verified Mounted URL Prefixes (`backend/config/urls.py`)

| Prefix | Included Module | Purpose |
|---|---|---|
| `/admin/` | `django.contrib.admin` | Django Admin (only current UI for Staff/Teacher/Department/RBAC CRUD) |
| `/api/v1/` | `apps.core.urls` | `GET /api/v1/health/` |
| `/api/v1/auth/` | `apps.accounts.auth_urls` | `POST login/`, `POST refresh/`, `POST logout/`, `GET me/` |
| `/api/v1/accounts/` | `apps.accounts.urls` | Student-only: `students/provision/`, `students/activate/`, `students/reissue-activation/` |
| `/api/v1/me/` | `timetable`, `attendance`, `grading`, `announcements`, `notifications` | Student/authenticated personal endpoints |
| `/api/v1/attendance/` | `apps.attendance.urls` | Attendance sessions, roster, records |
| `/api/v1/grading/` | `apps.grading.urls` | Assessments and grades |
| `/api/v1/announcements/` | `apps.announcements.urls` | Create, publish, archive announcements |

Notice that `apps.organization` and `apps.access_control` have **no `urls.py` and no `views.py`**.

---

## 3. Existing Models & Auth Response Schema

### `apps.accounts.models.User`
- `id`: UUID primary key
- `login_id`: `CharField(max_length=50, unique=True)`
- `email`: `EmailField(max_length=255, blank=True, null=True)`
- `first_name`: `CharField(max_length=150, blank=True)`
- `last_name`: `CharField(max_length=150, blank=True)`
- `user_type`: `student` | `teacher` | `staff`
- `is_active`: `BooleanField(default=True)`
- `is_staff`: `BooleanField(default=False)` (Django Admin access flag)
- `created_at`, `updated_at`: `DateTimeField`

### `apps.organization.models`
- `Department`: `id` (UUID), `code` (`max_length=32`, unique, uppercase), `name` (`max_length=200`), `is_active`
- `DepartmentMembership`: `id` (UUID), `user` (FK), `department` (FK), `is_active`

### `apps.access_control.permissions.HasRBACPermission`
- DRF permission class evaluating `user_has_permission(user, permission_code, department)`
- Used for fine-grained RBAC checks when views define `required_permission`

### `AuthenticatedUserSerializer` (`GET /api/v1/auth/me/` & `POST /api/v1/auth/login/`)
```json
{
  "id": "uuid",
  "login_id": "TEST_ADMIN_01",
  "email": "admin@asynex.local",
  "first_name": "Test",
  "last_name": "Admin",
  "user_type": "staff",
  "web_role": "admin",
  "memberships": [
    {
      "department_id": "uuid",
      "department_code": "ADMIN",
      "department_name": "University Administration"
    }
  ],
  "is_active": true,
  "is_staff": false,
  "last_login": null,
  "created_at": "2026-12-01T00:00:00Z"
}
```
`web_role` resolution order in `AuthenticatedUserSerializer.get_web_role`:
1. `user_type == "student"` → `null`
2. Active membership in `ADMIN_DEPARTMENT_CODES` (default `["ADMIN"]`) → `"admin"`
3. `user_type == "staff"` → `"staff"`
4. `user_type == "teacher"` → `"teacher"`

---

## 4. Capability Matrix for Staff & Teacher Management

| Capability | Status | Backend Reality |
|---|---|---|
| List Staff accounts | **MISSING** | No `GET /api/v1/accounts/users/` or `GET /api/v1/accounts/staff/` endpoint |
| List Teacher accounts | **MISSING** | No `GET /api/v1/accounts/users/` or `GET /api/v1/accounts/teachers/` endpoint |
| Search / filter / paginate Staff or Teachers | **MISSING** | Depends on missing listing endpoints |
| Create Staff / Teacher account | **MISSING** | Only `students/provision/` exists in `apps/accounts/urls.py` |
| Edit Staff / Teacher profile | **MISSING** | No `PATCH /api/v1/accounts/users/{id}/` endpoint |
| Activate / deactivate Staff or Teacher | **MISSING** | No status management endpoint |
| List / manage Departments & Memberships | **MISSING** | `apps/organization` has no REST views or URLs |
| List / assign RBAC Roles | **MISSING** | `apps/access_control` has no REST views or URLs |
| Current authenticated user role & memberships | **READY** | `GET /api/v1/auth/me/` returns `user_type`, `web_role`, `memberships` |

---

## 5. Required Backend Endpoints to Unblock Full CRUD

To support full Staff & Teacher Management in the React Web Portal, the backend needs:
1. `GET /api/v1/accounts/users/?user_type=staff|teacher&search=&is_active=&page=` (paginated directory)
2. `POST /api/v1/accounts/users/` (or dedicated `staff/` & `teachers/` creation endpoints)
3. `PATCH /api/v1/accounts/users/{id}/` (profile update & `is_active` toggle)
4. `GET /api/v1/organization/departments/` + membership assignment endpoints
5. `GET /api/v1/access-control/roles/` + user role assignment endpoints
