# ASYNEX Web Portal — Progress Log

## Completed Sprints

| Sprint | Scope | Branch | Status | Verification |
|---|---|---|---|---|
| **Sprint 0** | Independent Web Portal Foundation & Auth (`/login`, `/dashboard`, `RoleGuard`, i18n, theme) | `feat/web-portal-foundation` | Merged to `develop` | `typecheck`, `lint`, `vitest`, `build` passed |
| **Sprint 1** | Student Management & Activation Codes (`students/provision/`, `students/reissue-activation/`) | `feat/web-student-management` | Merged to `develop` (`d8259bf`) | `typecheck`, `lint`, `vitest` 10/10, `build` passed |
| **Sprint 1 (Staff & Teachers)** | Full Staff & Teacher Management integrated with Django REST APIs (`/accounts/users/*`, `/organization/departments/`, `/organization/memberships/*`) | `feat/web-staff-teacher-integration` | Merged to `develop` (`7c5de3a`) | `typecheck`, `lint`, `vitest` 15/15, `build` passed |
| **Sprint 2 (Departments & RBAC)** | Full Department, Membership, Role, Assignment & Effective Permissions integration | `feat/web-departments-rbac-integration` | Merged to `develop` (`cd2f45f`) | `typecheck`, `lint`, `vitest` 19/19, `build` passed |
| **Sprint 3 (Academic Management)** | Terms, Groups, Subjects, Course Offerings & Teaching Assignments integration | `feat/web-academic-management` | Ready for PR | `typecheck`, `lint`, `vitest` 23/23, `build` passed |

---

## Staff & Teacher Management Integration (`feat/web-staff-teacher-integration`)

- Connected `StaffManagementPage` (`/dashboard/staff`) and `TeacherManagementPage` (`/dashboard/teachers`) to live Django REST endpoints (`GET/POST /accounts/users/`, `GET/PATCH /accounts/users/{id}/`, `activate/`, `deactivate/`, `GET /organization/departments/`, `GET/POST/DELETE /organization/memberships/`).
- Added `PersonnelFormDialog` (create/edit with React Hook Form + Zod and Django `400` field error mapping), `PersonnelDetailDialog` (profile & department membership management), confirmation dialogs, pagination, search/filters, and 4-language translations (`uz`, `en`, `ru`, `ja`).
- Documented integration details in `web/docs/STAFF_TEACHER_INTEGRATION.md`.
