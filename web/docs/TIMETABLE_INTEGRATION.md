# ASYNEX Web Portal — Sprint 4: Timetable Administration Integration

**Branch:** `feat/web-timetable-integration`  
**Backend Staging:** `https://asynex-backend-staging.onrender.com/api/v1`  
**Status:** Integrated & Verified (`typecheck`, `lint`, `vitest` 27/27, `build` passed)

---

## 1. Connected Backend Endpoints

| Resource | Method & Path | Permission |
|---|---|---|
| Rooms | `GET/POST /api/v1/timetable/rooms/`, `GET/PATCH /api/v1/timetable/rooms/{id}/` | `IsAdminDepartmentOrSuperuser` |
| Bell Schedules | `GET/POST /api/v1/timetable/bell-schedules/` | `IsAdminDepartmentOrSuperuser` |
| Weekly Lesson Rules | `GET/POST /api/v1/timetable/lesson-rules/`, `GET/PATCH/DELETE /api/v1/timetable/lesson-rules/{id}/` | `IsAdminDepartmentOrSuperuser` |

---

## 2. Implemented Functionality

- **Timetable Administration (`/dashboard/timetable`)** protected by `RoleGuard allowedRoles={['admin']}` and linked in `DashboardLayout`:
  - **Weekly Timetable Tab:** Responsive Monday–Saturday schedule cards displaying lesson start/end times, room code, subject, academic groups, and teachers from live API data.
  - **Lesson Rules Tab:** Filter by weekday and room; create/edit weekly lesson rules with `course_offering`, `room`, `period`, `weekday`, `academic_group_ids`, and `teacher_ids`; delete (deactivate) with confirmation dialog; display backend room/group/teacher conflict errors (`400`).
  - **Rooms Tab:** Search, create, edit, and activate/deactivate classrooms with capacity validation.
  - **Bell Schedules Tab:** View periods and create standard 6-period schedules starting at **08:00** via `BellSchedule.create_default_schedule`.
- **Translations:** Uzbek (`uz`), English (`en`), Russian (`ru`), Japanese (`ja`).

---

## 3. Known Limitations

- Bell schedule creation uses the backend's standard 08:00 6-period generator (`POST /timetable/bell-schedules/` with `{ name }`); custom per-period editing is managed in Django Admin.
