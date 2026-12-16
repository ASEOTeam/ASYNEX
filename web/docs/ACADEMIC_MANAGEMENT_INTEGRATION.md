# ASYNEX Web Portal — Sprint 3: Academic Management Integration

**Branch:** `feat/web-academic-management`  
**Backend Staging:** `https://asynex-backend-staging.onrender.com/api/v1`  
**Status:** Integrated & Verified (`typecheck`, `lint`, `vitest` 23/23, `build` passed)

---

## 1. Connected Backend Endpoints

| Resource | Method & Path | Permission |
|---|---|---|
| Academic Terms | `GET/POST /api/v1/academics/terms/`, `GET/PATCH /api/v1/academics/terms/{id}/` | `IsAdminDepartmentOrSuperuser` |
| Academic Groups | `GET/POST /api/v1/academics/groups/`, `GET/PATCH /api/v1/academics/groups/{id}/` | `IsAdminDepartmentOrSuperuser` |
| Subjects | `GET/POST /api/v1/academics/subjects/`, `GET/PATCH /api/v1/academics/subjects/{id}/` | `IsAdminDepartmentOrSuperuser` |
| Course Offerings | `GET/POST /api/v1/academics/course-offerings/`, `GET/PATCH /api/v1/academics/course-offerings/{id}/` | `IsAdminDepartmentOrSuperuser` |
| Teaching Assignments | `GET/POST /api/v1/academics/teaching-assignments/`, `DELETE /api/v1/academics/teaching-assignments/{id}/` | `IsAdminDepartmentOrSuperuser` |

---

## 2. Implemented Functionality

- **Academic Management (`/dashboard/academics`)** protected by `RoleGuard allowedRoles={['admin']}` and linked in `DashboardLayout`:
  - **Terms Tab:** List, create, edit, activate/deactivate (`ConfirmationDialog`), date range validation (`end_date >= start_date`).
  - **Groups Tab:** List, search, filter by term, create, edit, activate/deactivate.
  - **Subjects Tab:** List, search, create, edit (credits `1..30`), activate/deactivate.
  - **Course Offerings Tab:** List, search, filter by term, create/edit with `academic_group_ids` multi-select, activate/deactivate.
  - **Teaching Assignments Tab:** List, assign active teacher (`user_type='teacher'`) to active course offering, remove assignment with confirmation (`DELETE`).
- **Error & State Handling:** Loading, empty, success status banner, `400` field errors, `401` session expired, and `403` permission denied.
- **Translations:** Uzbek (`uz`), English (`en`), Russian (`ru`), Japanese (`ja`).

---

## 3. Known Limitations

- `StudentGroupMembership` and `CourseEnrollment` management endpoints are not yet exposed on `apps/academics/urls.py` and remain managed via Django Admin.
