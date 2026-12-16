# ASYNEX Web Portal — Sprint 2: Departments & RBAC Integration

**Branch:** `feat/web-departments-rbac-integration`  
**Backend Staging:** `https://asynex-backend-staging.onrender.com/api/v1`  
**Status:** Integrated & Verified (`typecheck`, `lint`, `vitest` 19/19, `build` passed)

---

## 1. Connected Backend Endpoints

### Organization & Departments
| Operation | Method & Path | Permission |
|---|---|---|
| List / Search / Filter Departments | `GET /api/v1/organization/departments/` | `IsAdminDepartmentOrSuperuser` |
| Create Department | `POST /api/v1/organization/departments/` | `IsAdminDepartmentOrSuperuser` |
| Get Department Detail | `GET /api/v1/organization/departments/{id}/` | `IsAdminDepartmentOrSuperuser` |
| Update / Toggle Department | `PATCH /api/v1/organization/departments/{id}/` | `IsAdminDepartmentOrSuperuser` |
| List Department Memberships | `GET /api/v1/organization/memberships/` | `IsAdminDepartmentOrSuperuser` |
| Assign User to Department | `POST /api/v1/organization/memberships/` | `IsAdminDepartmentOrSuperuser` |
| Update Membership Status | `PATCH /api/v1/organization/memberships/{id}/` | `IsAdminDepartmentOrSuperuser` |
| Remove (Deactivate) Membership | `DELETE /api/v1/organization/memberships/{id}/` | `IsAdminDepartmentOrSuperuser` |

### Access Control (RBAC)
| Operation | Method & Path | Permission |
|---|---|---|
| List System Permissions (read-only) | `GET /api/v1/access-control/permissions/` | `IsAdminDepartmentOrSuperuser` |
| List Roles | `GET /api/v1/access-control/roles/` | `IsAdminDepartmentOrSuperuser` |
| Create Role | `POST /api/v1/access-control/roles/` | `IsAdminDepartmentOrSuperuser` |
| Get Role Detail | `GET /api/v1/access-control/roles/{id}/` | `IsAdminDepartmentOrSuperuser` |
| Update Role & Permissions | `PATCH /api/v1/access-control/roles/{id}/` | `IsAdminDepartmentOrSuperuser` |
| List Role Assignments | `GET /api/v1/access-control/assignments/` | `IsAdminDepartmentOrSuperuser` |
| Assign Role to User | `POST /api/v1/access-control/assignments/` | `IsAdminDepartmentOrSuperuser` |
| Revoke Role Assignment | `DELETE /api/v1/access-control/assignments/{id}/` | `IsAdminDepartmentOrSuperuser` |
| Inspect User Effective Permissions | `GET /api/v1/access-control/users/{id}/permissions/` | `IsAdminDepartmentOrSuperuser` |

---

## 2. Implemented Features

- **Departments Management (`/dashboard/departments`):** Search, active/inactive filter, pagination, create/edit modal (`DepartmentFormDialog`), activate/deactivate confirmation, and `DepartmentMembersDialog` (list, assign user, toggle active, remove with confirmation).
- **RBAC Management (`/dashboard/roles`):** Roles table, create/edit role modal (`RoleFormDialog`) with permission bindings, read-only System Permissions panel, Role Assignments (assign global or department-scoped role, revoke with confirmation), and Effective Permissions Inspector.
- **Security:** Protected by `RoleGuard allowedRoles={['admin']}` and authoritative Django permissions (`401`/`403` error handling, no arbitrary permission creation).
- **Translations:** Uzbek (`uz`), English (`en`), Russian (`ru`), Japanese (`ja`).

---

## 3. Known Limitations / Staging Notes

- Canonical `Permission` rows are read-only from the API (`ensure_default_permissions()` / Django Admin). If staging `permissions/` is empty (`len=0`), roles can still be created, and permission checkboxes appear automatically once default permissions are seeded.
