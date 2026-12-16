# ASYNEX Web Portal — Progress Log

## Completed Sprints

| Sprint | Scope | Branch | Status | Verification |
|---|---|---|---|---|
| **Sprint 0** | Independent Web Portal Foundation & Auth (`/login`, `/dashboard`, `RoleGuard`, i18n, theme) | `feat/web-portal-foundation` | Merged to `develop` | `typecheck`, `lint`, `vitest`, `build` passed |
| **Sprint 1** | Student Management & Activation Codes (`students/provision/`, `students/reissue-activation/`) | `feat/web-student-management` | Merged to `develop` (`d8259bf`) | `typecheck`, `lint`, `vitest` 10/10, `build` passed |
| **Sprint 1 (Staff & Teachers)** | Full Staff & Teacher Management integrated with Django REST APIs (`/accounts/users/*`, `/organization/departments/`, `/organization/memberships/*`) | `feat/web-staff-teacher-integration` | Merged to `develop` (`7c5de3a`) | `typecheck`, `lint`, `vitest` 15/15, `build` passed |
| **Sprint 2 (Departments & RBAC)** | Full Department, Membership, Role, Assignment & Effective Permissions integration | `feat/web-departments-rbac-integration` | Merged to `develop` (`cd2f45f`) | `typecheck`, `lint`, `vitest` 19/19, `build` passed |
| **Sprint 3 (Academic Management)** | Terms, Groups, Subjects, Course Offerings & Teaching Assignments integration | `feat/web-academic-management` | Merged to `develop` (`bf483d6`) | `typecheck`, `lint`, `vitest` 23/23, `build` passed |
| **Sprint 4 (Timetable Admin)** | Rooms, 08:00 Bell Schedules, Weekly Lesson Rules & Weekly View integration | `feat/web-timetable-integration` | Merged to `develop` (`b172209`) | `typecheck`, `lint`, `vitest` 27/27, `build` passed |
| **Sprint 5 (Announcements & Notifications)** | Department-scoped Announcements CRUD/publish/archive, Feed & Notifications Inbox | `feat/web-announcements-notifications` | Merged to `develop` (`2431333`) | `typecheck`, `lint`, `vitest` 31/31, `build` passed |
| **Sprint 6 (Teacher Dashboard, Attendance & Grades)** | Teacher Workspace, Attendance Session/Roster/Records & Course Gradebook/Assessments/Final Grades | `feat/web-teacher-dashboard-attendance-grades` | Merged to `develop` (`f9a52c6`) | `typecheck`, `lint`, `vitest` 37/37, `build` passed |
| **Final Integration Fixes** | Shared `DashboardLayout` nested route, live `DashboardHomePage`, `/dashboard/users` redirect, route-level lazy loading | `fix/web-portal-final-integration` | Ready for PR | `typecheck`, `lint`, `vitest` 42/42, `build` passed |

---

## Staff & Teacher Management Integration (`feat/web-staff-teacher-integration`)

- Connected `StaffManagementPage` (`/dashboard/staff`) and `TeacherManagementPage` (`/dashboard/teachers`) to live Django REST endpoints (`GET/POST /accounts/users/`, `GET/PATCH /accounts/users/{id}/`, `activate/`, `deactivate/`, `GET /organization/departments/`, `GET/POST/DELETE /organization/memberships/`).
- Added `PersonnelFormDialog` (create/edit with React Hook Form + Zod and Django `400` field error mapping), `PersonnelDetailDialog` (profile & department membership management), confirmation dialogs, pagination, search/filters, and 4-language translations (`uz`, `en`, `ru`, `ja`).
- Documented integration details in `web/docs/STAFF_TEACHER_INTEGRATION.md`.

## Teacher Dashboard, Attendance & Grades (`feat/web-teacher-dashboard-attendance-grades`)

- Implemented `TeacherDashboardPage` (`/dashboard/teacher`), `TeacherAttendancePage` (`/dashboard/attendance`), and `TeacherGradesPage` (`/dashboard/grades`) protected by `RoleGuard allowedRoles={['teacher']}`.
- Connected to `/api/v1/teacher/*`, `/api/v1/attendance/sessions/*`, and `/api/v1/grading/*` with 4-language translations (`en`, `uz`, `ru`, `ja`) and 6 new Vitest integration tests (`37/37` total passing).
- Documented endpoints and known limitations in `web/docs/TEACHER_DASHBOARD_ATTENDANCE_GRADES.md`.

## Final Web Portal Integration Fixes (`fix/web-portal-final-integration`)

- Converted `DashboardLayout` into a shared nested layout route in `web/src/app/router.tsx` and removed duplicate wrappers from `DashboardHomePage` and `ModulePlaceholderPage`.
- Replaced the outdated static `BACKEND_CAPABILITIES` table in `DashboardHomePage` with live role-appropriate counts and quick links.
- Removed the obsolete `Users` sidebar link and redirected `/dashboard/users` to `/dashboard/staff`.
- Added route-level `React.lazy` + `RouteSuspense` code splitting (reducing main chunk from `918.21 kB` to `727.19 kB`) and 5 regression tests in `web/src/test/layoutAndDashboard.test.tsx` (`42/42` passing).
- Updated `web/docs/FINAL_INTEGRATION_AUDIT.md`.
