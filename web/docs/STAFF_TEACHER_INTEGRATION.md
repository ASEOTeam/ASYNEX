# ASYNEX Web Portal — Staff & Teacher Integration

**Branch:** `feat/web-staff-teacher-integration`  
**Backend Staging:** `https://asynex-backend-staging.onrender.com/api/v1`  
**Status:** Integrated & Verified (`typecheck`, `lint`, `vitest` 15/15, `build` passed)

---

## 1. Connected Backend Endpoints

| Operation | Method & Path | Permission |
|---|---|---|
| List / Search / Filter / Paginate Staff & Teachers | `GET /api/v1/accounts/users/?user_type=staff\|teacher&search=&is_active=&department=&page=` | `IsAdminDepartmentOrSuperuser` |
| Create Staff or Teacher Account | `POST /api/v1/accounts/users/` | `IsAdminDepartmentOrSuperuser` |
| View Staff / Teacher Profile | `GET /api/v1/accounts/users/{id}/` | `IsAdminDepartmentOrSuperuser` |
| Edit Staff / Teacher Profile | `PATCH /api/v1/accounts/users/{id}/` | `IsAdminDepartmentOrSuperuser` |
| Activate Account | `POST /api/v1/accounts/users/{id}/activate/` | `IsAdminDepartmentOrSuperuser` |
| Deactivate Account | `POST /api/v1/accounts/users/{id}/deactivate/` | `IsAdminDepartmentOrSuperuser` |
| List Active Departments (for filters & assignment) | `GET /api/v1/organization/departments/?is_active=true` | `IsAdminDepartmentOrSuperuser` |
| List User Department Memberships | `GET /api/v1/organization/memberships/?user={id}&is_active=true` | `IsAdminDepartmentOrSuperuser` |
| Assign Department Membership | `POST /api/v1/organization/memberships/` | `IsAdminDepartmentOrSuperuser` |
| Remove (Deactivate) Department Membership | `DELETE /api/v1/organization/memberships/{id}/` | `IsAdminDepartmentOrSuperuser` |

---

## 2. Supported Frontend Features

- **Staff Management (`/dashboard/staff`)** and **Teacher Management (`/dashboard/teachers`)** protected by `RoleGuard allowedRoles={['admin']}` and mounted in `DashboardLayout` for `admin` users.
- **Directory Table:** Server-side search (`login_id`, `first_name`, `last_name`, `email`), active status filter, department filter, pagination (`Previous` / `Next`), loading/empty/error states (`401`, `403`, `404`).
- **Create & Edit Modal (`PersonnelFormDialog`):** React Hook Form + Zod validation, initial department multi-select on creation, Django field error mapping (`400`).
- **Details & Departments Modal (`PersonnelDetailDialog`):** Live user profile (`GET /accounts/users/{id}/`), active department memberships list, assign department (`POST /organization/memberships/`), and remove membership with confirmation (`DELETE /organization/memberships/{id}/`).
- **Account Status Toggle:** Activate/Deactivate with confirmation dialog and self-deactivation guard.
- **Translations:** Uzbek (`uz`), English (`en`), Russian (`ru`), Japanese (`ja`).

---

## 3. Remaining Blockers / Next Sprints

- Dedicated Departments CRUD page (`/dashboard/departments`), RBAC Roles page (`/dashboard/roles`), Academics/Timetable Admin pages, Announcements Management, and Teacher Attendance/Grades pages will be integrated in subsequent sprints.
