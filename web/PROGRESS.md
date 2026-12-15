# ASYNEX Web Portal — Progress Log

## Completed Sprints

| Sprint | Scope | Branch | Status | Verification |
|---|---|---|---|---|
| **Sprint 0** | Independent Web Portal Foundation & Auth (`/login`, `/dashboard`, `RoleGuard`, i18n, theme) | `feat/web-portal-foundation` | Merged to `develop` | `typecheck`, `lint`, `vitest`, `build` passed |
| **Sprint 1** | Student Management & Activation Codes (`students/provision/`, `students/reissue-activation/`) | `feat/web-student-management` | Merged to `develop` (`d8259bf`) | `typecheck`, `lint`, `vitest` 10/10, `build` passed |
| **Sprint 2** | Staff & Teacher Management (`staffTeachers`, `BACKEND_STAFF_TEACHER_AUDIT.md`) | `feat/web-staff-teacher-management` | Ready for PR | `typecheck`, `lint`, `vitest` 15/15, `build` passed |

---

## Staff & Teacher Management (`feat/web-staff-teacher-management`)

### Implemented
- Audited actual Django backend (`backend/config/urls.py`, `apps.accounts`, `apps.organization`, `apps.access_control`) and documented findings in `web/docs/BACKEND_STAFF_TEACHER_AUDIT.md`.
- Implemented `StaffManagementPage` (`/dashboard/staff`) and `TeacherManagementPage` (`/dashboard/teachers`) under `RoleGuard allowedRoles={['admin']}` with sidebar links in `DashboardLayout`.
- Connected live `/api/v1/auth/me/` admin context (`login_id`, `web_role`, active `memberships`) and an honest Backend Capability Matrix (zero fake records, zero invented endpoints).
- Added translations in `uz`, `en`, `ru`, and `ja`, plus automated tests in `web/src/test/staffTeachers.test.tsx`.

### Unavailable Backend Capabilities (Blocked by Missing APIs)
- `GET /api/v1/accounts/users/?user_type=staff|teacher` (listing, search, pagination)
- `POST /api/v1/accounts/staff/` & `POST /api/v1/accounts/teachers/` (account creation)
- `PATCH /api/v1/accounts/users/{id}/` (profile editing & `is_active` toggle)
- `GET /api/v1/organization/departments/` & membership assignment endpoints
- `GET /api/v1/access-control/roles/` & RBAC role assignment endpoints

### Remaining Dependencies for Full CRUD
- Backend implementation of User, Department, and RBAC REST APIs (currently managed only in Django Admin `/admin/`).
