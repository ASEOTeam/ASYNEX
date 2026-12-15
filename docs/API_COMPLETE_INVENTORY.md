# ASYNEX — Complete Backend API Discovery & Verification

**Audit Date:** 2026-12-15  
**Source of Truth:** `D:\ASYNEX\backend` (`feat/web-staff-teacher-management`, no backend code modified)  
**Runtime Verification:** `manage.py check` (0 issues), Django URL resolver inspection, `manage.py test` (133/133 tests passed on isolated `sqlite:///:memory:`)

---

## A. Executive Summary

- **Total Discovered REST API Endpoints:** **28** (plus Django Admin at `/admin/`).
- **Django Applications under `backend/apps/`:** **11** (`core`, `accounts`, `organization`, `access_control`, `academics`, `timetable`, `attendance`, `grading`, `announcements`, `notifications`, `audit`).
- **Apps with Mounted REST URLs:** **8** URL modules (`core`, `accounts` auth + student endpoints, `timetable`, `attendance`, `grading`, `announcements`, `notifications`).
- **Apps with Models/Services ONLY (No REST URLs or Views):** `organization`, `access_control`, `academics`.
- **Placeholder App (`.gitkeep` only):** `audit`.
- **DRF Global Defaults (`config/settings/base.py`):**
  - `DEFAULT_PERMISSION_CLASSES`: `['rest_framework.permissions.IsAuthenticated']`
  - `DEFAULT_AUTHENTICATION_CLASSES`: `['rest_framework_simplejwt.authentication.JWTAuthentication', 'rest_framework.authentication.SessionAuthentication']`
  - `DEFAULT_THROTTLE_RATES`: `{'login': '5/min'}`
  - `DEFAULT_PAGINATION_CLASS`: None globally (pagination is configured explicitly only on `StudentAnnouncementFeedView` and `StudentNotificationListView`).

### Endpoint Count by Application

| Application | Registered Endpoints | Implemented | Partial | Notes |
|---|---:|---:|---:|---|
| `core` | 1 | 1 | 0 | Health check |
| `accounts` | 7 | 7 | 0 | 4 Auth (`/api/v1/auth/*`), 3 Student-only (`/api/v1/accounts/students/*`); no Staff/Teacher/User CRUD |
| `timetable` | 1 | 1 | 0 | Student timetable read; no admin/teacher timetable CRUD |
| `attendance` | 4 | 4 | 0 | Teacher session/roster/records + Student history |
| `grading` | 5 | 5 | 0 | Teacher assessments/grades/final-grades + Student own grades |
| `announcements` | 5 | 5 | 0 | Staff/Admin create/publish/archive + Student feed/detail (no staff list/edit/delete) |
| `notifications` | 5 | 5 | 0 | Student inbox/unread/mark-read + Device register/deactivate |
| `organization` | 0 | 0 | 0 | `Department`, `DepartmentMembership` models & permissions only (Django Admin) |
| `access_control` | 0 | 0 | 0 | `Permission`, `Role`, `RolePermission`, `RoleAssignment`, `HasRBACPermission` only (Django Admin) |
| `academics` | 0 | 0 | 0 | `AcademicTerm`, `AcademicGroup`, `Subject`, `CourseOffering`, `TeachingAssignment`, `CourseEnrollment` only |
| `audit` | 0 | 0 | 0 | `.gitkeep` placeholder only |
| **Total** | **28** | **28** | **0** | All 28 registered endpoints are implemented and tested |

---

## B. Complete Endpoint Catalog

### 1. Core (`apps.core`)

| Method | URL | View | Auth | Permissions | Request | Response | Pagination / Filtering | Status | Tests |
|---|---|---|---|---|---|---|---|---|---|
| `GET` | `/api/v1/health/` | `HealthCheckView` | Public | `AllowAny` | None | Health status JSON | None | Implemented | `apps.core.tests` |

### 2. Authentication (`apps.accounts.auth_urls`)

| Method | URL | View | Auth | Permissions | Request (`Serializer`) | Response | Pagination / Filtering | Status | Tests |
|---|---|---|---|---|---|---|---|---|---|
| `POST` | `/api/v1/auth/login/` | `LoginView` | Public | `AllowAny` + `LoginRateThrottle` (`5/min`) | `LoginSerializer` (`login_id`, `password`) | `{access, refresh, user: AuthenticatedUserSerializer}` | None | Implemented | `apps.accounts.tests` |
| `POST` | `/api/v1/auth/refresh/` | `RefreshTokenView` | Public | `AllowAny` (valid refresh token) | `{refresh}` | `{access, refresh}` | None | Implemented | `apps.accounts.tests` |
| `POST` | `/api/v1/auth/logout/` | `LogoutView` | Authenticated | `IsAuthenticated` | `LogoutSerializer` (`refresh`) | `204` / logout confirmation | None | Implemented | `apps.accounts.tests` |
| `GET` | `/api/v1/auth/me/` | `CurrentUserView` | Authenticated | `IsAuthenticated` | None | `AuthenticatedUserSerializer` (`id`, `login_id`, `email`, `first_name`, `last_name`, `user_type`, `web_role`, `memberships`, `is_active`, `is_staff`, `last_login`, `created_at`) | None | Implemented | `apps.accounts.tests` |

### 3. Student Accounts (`apps.accounts.urls`)

| Method | URL | View | Auth | Permissions | Request (`Serializer`) | Response | Pagination / Filtering | Status | Tests |
|---|---|---|---|---|---|---|---|---|---|
| `POST` | `/api/v1/accounts/students/provision/` | `StudentProvisionView` | Authenticated | `IsAuthenticated`, `IsITStaffGroupMember` | `StudentProvisionSerializer` (`login_id`, `first_name?`, `last_name?`, `email?`) | `201`: `{user_id, login_id, first_name, last_name, email, user_type, is_active: false, activation_code, expires_at}` | None | Implemented | `apps.accounts.tests` |
| `POST` | `/api/v1/accounts/students/activate/` | `StudentActivationView` | Public | `AllowAny` | `StudentActivationSerializer` (`login_id`, `activation_code`, `new_password`) | Activation confirmation | None | Implemented | `apps.accounts.tests` |
| `POST` | `/api/v1/accounts/students/reissue-activation/` | `StudentReissueActivationView` | Authenticated | `IsAuthenticated`, `IsITStaffGroupMember` | `StudentReissueActivationSerializer` (`login_id`) | `200`: same schema as `provision` | None | Implemented | `apps.accounts.tests` |

### 4. Timetable (`apps.timetable.urls`)

| Method | URL | View | Auth | Permissions | Request (`Serializer`) | Response | Pagination / Filtering | Status | Tests |
|---|---|---|---|---|---|---|---|---|---|
| `GET` | `/api/v1/me/timetable/` | `StudentTimetableView` | Authenticated | `IsAuthenticated`, `IsAuthenticatedStudent` | Query: `TimetableDateQuerySerializer` (`date?`) | `StudentTimetableLessonSerializer[]` (`id`, `date`, `weekday`, `weekday_name`, `period_number`, `start_time`, `end_time`, `subject`, `course_offering_code`, `room`, `teacher_names`, `academic_group_codes`) | Filtering: `date` | Implemented | `apps.timetable.tests` |

### 5. Attendance (`apps.attendance.me_urls` & `apps.attendance.urls`)

| Method | URL | View | Auth | Permissions | Request (`Serializer`) | Response | Pagination / Filtering | Status | Tests |
|---|---|---|---|---|---|---|---|---|---|
| `GET` | `/api/v1/me/attendance/` | `StudentAttendanceHistoryView` | Authenticated | `IsAuthenticated`, `IsAuthenticatedStudent` | Query: `StudentAttendanceDateFilterSerializer` (`date?`, `date_from?`, `date_to?`, `start_date?`, `end_date?`) | `StudentOwnAttendanceHistorySerializer[]` | Filtering: date range params | Implemented | `apps.attendance.tests` |
| `POST` | `/api/v1/attendance/sessions/` | `AttendanceSessionCreateView` | Authenticated | `IsAuthenticated`, `CanMarkAttendancePermission` | `OpenAttendanceSessionSerializer` (`lesson_rule`, `lesson_date`) | `AttendanceSessionResponseSerializer` | None | Implemented | `apps.attendance.tests` |
| `GET` | `/api/v1/attendance/sessions/<uuid:session_id>/roster/` | `AttendanceSessionRosterView` | Authenticated | `IsAuthenticated`, `CanMarkAttendancePermission` | None | `AttendanceSessionResponseSerializer` + enrolled student roster | None | Implemented | `apps.attendance.tests` |
| `PUT` | `/api/v1/attendance/sessions/<uuid:session_id>/records/` | `AttendanceSessionRecordsView` | Authenticated | `IsAuthenticated`, `CanMarkAttendancePermission` | `BatchAttendanceRecordSerializer` (items: `student`, `status`, `note?`) | `AttendanceRecordResponseSerializer[]` | None | Implemented | `apps.attendance.tests` |

### 6. Grading (`apps.grading.me_urls` & `apps.grading.urls`)

| Method | URL | View | Auth | Permissions | Request (`Serializer`) | Response | Pagination / Filtering | Status | Tests |
|---|---|---|---|---|---|---|---|---|---|
| `GET` | `/api/v1/me/grades/` | `StudentOwnGradesView` | Authenticated | `IsAuthenticated`, `IsAuthenticatedStudent` | Query: `StudentGradesFilterSerializer` (`academic_term?`) | `StudentCourseGradesSerializer[]` | Filtering: `academic_term` | Implemented | `apps.grading.tests` |
| `POST` | `/api/v1/grading/assessments/` | `AssessmentCreateView` | Authenticated | `IsAuthenticated`, `CanManageCourseGradesPermission` | `CreateAssessmentSerializer` (`course_offering`, `title`, `assessment_type`, `max_score`, `due_date?`) | `AssessmentResponseSerializer` | None | Implemented | `apps.grading.tests` |
| `PUT` | `/api/v1/grading/assessments/<uuid:assessment_id>/grades/` | `AssessmentGradesRecordView` | Authenticated | `IsAuthenticated`, `CanManageCourseGradesPermission` | `BatchAssessmentGradeSerializer` (items: `student`/`enrollment`, `score`, `feedback?`) | `GradeRecordResponseSerializer[]` | None | Implemented | `apps.grading.tests` |
| `GET` | `/api/v1/grading/courses/<uuid:course_id>/grades/` | `CourseGradesView` | Authenticated | `IsAuthenticated`, `CanManageCourseGradesPermission` | None | `AssessmentResponseSerializer[]` + `CourseStudentGradebookSerializer[]` | None | Implemented | `apps.grading.tests` |
| `PUT` | `/api/v1/grading/courses/<uuid:course_id>/final-grades/` | `CourseFinalGradesRecordView` | Authenticated | `IsAuthenticated`, `CanManageCourseGradesPermission` | `BatchFinalGradeSerializer` (items: `student`/`enrollment`, `numeric_score`, `letter_grade`, `credits_awarded`, `note?`) | `FinalGradeResponseSerializer[]` | None | Implemented | `apps.grading.tests` |

### 7. Announcements (`apps.announcements.me_urls` & `apps.announcements.urls`)

| Method | URL | View | Auth | Permissions | Request (`Serializer`) | Response | Pagination / Filtering | Status | Tests |
|---|---|---|---|---|---|---|---|---|---|
| `GET` | `/api/v1/me/announcements/` | `StudentAnnouncementFeedView` | Authenticated | `IsAuthenticated`, `IsAuthenticatedStudent` | None | Paginated `StudentAnnouncementFeedSerializer` | `StandardAnnouncementPagination` | Implemented | `apps.announcements.tests` |
| `GET` | `/api/v1/me/announcements/<uuid:announcement_id>/` | `StudentAnnouncementDetailView` | Authenticated | `IsAuthenticated`, `IsAuthenticatedStudent` | None | `StudentAnnouncementFeedSerializer` | None | Implemented | `apps.announcements.tests` |
| `POST` | `/api/v1/announcements/` | `AnnouncementCreateView` | Authenticated | `IsAuthenticated`, `CanPublishAnnouncementPermission` | `CreateAnnouncementSerializer` (`department`, `title`, `content`, `target_all_students`, `academic_groups`, `students`) | `AnnouncementManagementResponseSerializer` | None | Implemented | `apps.announcements.tests` |
| `POST` | `/api/v1/announcements/<uuid:announcement_id>/publish/` | `AnnouncementPublishView` | Authenticated | `IsAuthenticated`, `CanPublishAnnouncementPermission` | None | `AnnouncementManagementResponseSerializer` (also creates notifications & triggers FCM) | None | Implemented | `apps.announcements.tests` |
| `POST` | `/api/v1/announcements/<uuid:announcement_id>/archive/` | `AnnouncementArchiveView` | Authenticated | `IsAuthenticated`, `CanPublishAnnouncementPermission` | None | `AnnouncementManagementResponseSerializer` | None | Implemented | `apps.announcements.tests` |

### 8. Notifications & Devices (`apps.notifications.me_urls`)

| Method | URL | View | Auth | Permissions | Request (`Serializer`) | Response | Pagination / Filtering | Status | Tests |
|---|---|---|---|---|---|---|---|---|---|
| `GET` | `/api/v1/me/notifications/` | `StudentNotificationListView` | Authenticated | `IsAuthenticated`, `IsAuthenticatedStudent` | None | Paginated `StudentNotificationReceiptSerializer` | `StandardNotificationPagination` | Implemented | `apps.notifications.tests` |
| `GET` | `/api/v1/me/notifications/unread-count/` | `StudentNotificationUnreadCountView` | Authenticated | `IsAuthenticated`, `IsAuthenticatedStudent` | None | `{unread_count}` | None | Implemented | `apps.notifications.tests` |
| `PATCH` | `/api/v1/me/notifications/<uuid:receipt_id>/read/` | `StudentNotificationMarkReadView` | Authenticated | `IsAuthenticated`, `IsAuthenticatedStudent` | None | `StudentNotificationReceiptSerializer` | None | Implemented | `apps.notifications.tests` |
| `POST` | `/api/v1/me/devices/` | `UserDeviceRegisterView` | Authenticated | `IsAuthenticated` | `RegisterDeviceSerializer` (`fcm_token`, `platform`) | `DeviceResponseSerializer` | None | Implemented | `apps.notifications.tests` |
| `DELETE` | `/api/v1/me/devices/<uuid:device_id>/` | `UserDeviceDeactivateView` | Authenticated | `IsAuthenticated` | None | `204 No Content` | None | Implemented | `apps.notifications.tests` |

---

## C. Module-by-Module Audit

1. **Authentication & Authorization (`accounts`, `access_control`):** Auth endpoints (`login`, `refresh`, `logout`, `me`) are complete with `web_role` and `memberships`. RBAC models (`Permission`, `Role`, `RolePermission`, `RoleAssignment`) and `HasRBACPermission` exist, but have **no REST APIs**.
2. **User Accounts (`accounts`):** Custom `User` model (`student`, `teacher`, `staff`) exists. No generic user list/detail/update/status REST endpoints exist.
3. **Student Management & Activation (`accounts`):** `provision/`, `activate/`, `reissue-activation/` are implemented. Student directory/list/profile-edit endpoints do **not** exist.
4. **Staff Management:** **No REST endpoints** (Django Admin only).
5. **Teacher Management:** **No REST endpoints** (Django Admin only).
6. **Departments & Organization (`organization`):** `Department`, `DepartmentMembership` models & permissions exist; **no REST endpoints**.
7. **Groups & Academic Structures (`academics`):** `AcademicTerm`, `AcademicGroup`, `StudentGroupMembership` models exist; **no REST endpoints**.
8. **Subjects & Courses (`academics`):** `Subject`, `CourseOffering`, `CourseOfferingGroup`, `TeachingAssignment`, `CourseEnrollment` models exist; **no REST endpoints**.
9. **Timetable & Scheduling (`timetable`):** Student read endpoint `GET /api/v1/me/timetable/` is implemented. `Room`, `BellSchedule`, `BellSchedulePeriod`, `WeeklyLessonRule` management endpoints do **not** exist.
10. **Attendance (`attendance`):** Teacher session creation, roster, batch record marking, and student attendance history are all implemented.
11. **Grades & Assessments (`grading`):** Teacher assessment creation, assessment grade recording, course gradebook read, final grade recording, and student own grades are all implemented.
12. **Announcements & Notifications (`announcements`, `notifications`):** Staff/admin create/publish/archive, student announcement feed/detail, student notification inbox/unread/read, and FCM device registration + automatic push dispatch are implemented. Staff announcement list/edit/delete endpoints are not implemented.
13. **File Uploads & Documents:** **Not implemented** (no models, views, or storage endpoints).
14. **Dashboard & Statistics:** **Not implemented** (no aggregation/analytics endpoints).
15. **AI-Related Functionality:** **Not implemented**.
16. **Audit (`audit`):** Placeholder app containing `.gitkeep` only.

---

## D. Staff & Teacher Verification (Definitive Evidence)

Inspected `config/urls.py`, `apps/accounts/urls.py`, `apps/accounts/views.py`, `apps/organization/`, and `apps/access_control/`:
- List staff accounts: **DOES NOT EXIST**
- List teacher accounts: **DOES NOT EXIST**
- Search/filter personnel: **DOES NOT EXIST**
- Create staff or teacher accounts via API: **DOES NOT EXIST** (`apps/accounts/urls.py` only registers `students/provision/`, `students/activate/`, `students/reissue-activation/`)
- Update personnel profiles or toggle `is_active`: **DOES NOT EXIST**
- List/assign departments or manage `DepartmentMembership` via API: **DOES NOT EXIST** (`apps/organization` has no `urls.py` or `views.py`)
- List/assign RBAC roles or manage permissions via API: **DOES NOT EXIST** (`apps/access_control` has no `urls.py` or `views.py`)

---

## E. Missing API Report

Genuinely missing backend capabilities needed for a full Web Admin Portal:
1. **User / Staff / Teacher CRUD & Directory (`apps.accounts`):** `GET /api/v1/accounts/users/`, `POST /api/v1/accounts/users/`, `PATCH /api/v1/accounts/users/{id}/` (with `user_type`, `search`, `is_active`, pagination).
2. **Organization & Department REST APIs (`apps.organization`):** `GET/POST/PATCH /api/v1/organization/departments/` and membership assignment endpoints.
3. **RBAC Management REST APIs (`apps.access_control`):** `GET /api/v1/access-control/roles/`, `GET /api/v1/access-control/permissions/`, role assignment endpoints.
4. **Academics & Timetable Admin APIs (`apps.academics`, `apps.timetable`):** CRUD for terms, groups, subjects, course offerings, enrollments, teaching assignments, rooms, bell schedules, and weekly lesson rules.
5. **Staff Announcement Listing & Editing (`apps.announcements`):** `GET /api/v1/announcements/` (drafts/published/archived list for staff) and `PATCH/DELETE /api/v1/announcements/{id}/`.
6. **Teacher Course / Session Discovery:** Teacher-scoped endpoints to list assigned `CourseOffering`s and `WeeklyLessonRule`s so the Teacher Web Portal can pick `course_id` / `lesson_rule` IDs without manual UUID entry.

---

## F. Frontend Integration Matrix

| Module | Classification | Notes |
|---|---|---|
| Authentication & Role Resolution | **Ready** | `POST /auth/login/`, `POST /auth/refresh/`, `POST /auth/logout/`, `GET /auth/me/` |
| Student Provisioning & Activation Reissue | **Ready** | `POST /accounts/students/provision/`, `POST /accounts/students/reissue-activation/` |
| Student Directory / Listing | **Blocked** | Missing `GET /api/v1/accounts/users/?user_type=student` |
| Staff & Teacher Management | **Blocked** | Missing User, Department, and RBAC REST endpoints |
| Departments & RBAC | **Blocked** | `apps.organization` and `apps.access_control` have no REST APIs |
| Academics & Timetable Management | **Blocked** | `apps.academics` has no REST APIs; `timetable` only has student `GET /me/timetable/` |
| Announcements (Create / Publish / Archive) | **Partially Ready** | Create/Publish/Archive exist, but staff listing & department selector APIs are missing |
| Attendance (Teacher Marking) | **Partially Ready** | Session/roster/records endpoints exist, but teacher needs a `lesson_rule` list endpoint |
| Grading (Teacher Gradebook) | **Partially Ready** | Assessment/gradebook/final-grade endpoints exist, but teacher needs a `course_offering` list endpoint |
| Mobile Student Features | **Ready** | Timetable, attendance, grades, announcements, notifications, devices all implemented |

---

## G. Test Coverage

- **Command Run:** `python manage.py test apps.core apps.accounts apps.organization apps.access_control apps.academics apps.timetable apps.attendance apps.grading apps.announcements apps.notifications` (with `DATABASE_URL="sqlite:///:memory:"`)
- **Result:** **133 tests ran in 308.281s — OK** (`System check identified no issues (0 silenced)`).
- Every registered endpoint has test coverage in its respective `apps/*/tests.py`.
- `apps/audit` has no code or tests (`.gitkeep` only).

---

## H. Evidence Index

- URL Root: `backend/config/urls.py`
- Settings & DRF Config: `backend/config/settings/base.py`
- App URL Modules: `apps/core/urls.py`, `apps/accounts/auth_urls.py`, `apps/accounts/urls.py`, `apps/timetable/urls.py`, `apps/attendance/me_urls.py`, `apps/attendance/urls.py`, `apps/grading/me_urls.py`, `apps/grading/urls.py`, `apps/announcements/me_urls.py`, `apps/announcements/urls.py`, `apps/notifications/me_urls.py`
- Apps without URLs/Views: `apps/organization/`, `apps/access_control/`, `apps/academics/`, `apps/audit/`


---

## I. Administration & Teacher APIs Update (`feat/backend-administration-apis`)

Following the initial 28-endpoint audit, the missing University Administration & Teacher Self-Service REST APIs were implemented with zero database schema changes (`makemigrations --check --dry-run`: no changes detected) and verified with **143/143 passing backend tests** (`flake8`: 0 errors, `manage.py check`: 0 issues):

- **Accounts (`apps.accounts`):**
  - `GET/POST /api/v1/accounts/users/` (`UserListCreateView` — search, filter `user_type`/`is_active`/`department`, pagination, staff/teacher creation with `department_ids`)
  - `GET/PATCH /api/v1/accounts/users/<uuid:user_id>/` (`UserDetailUpdateView` — anti-privilege-escalation for `is_superuser`/`is_staff`, self-deactivation guard)
  - `POST /api/v1/accounts/users/<uuid:user_id>/activate/` & `deactivate/` (`UserStatusActionView`)
- **Organization (`apps.organization`):**
  - `GET/POST /api/v1/organization/departments/` & `GET/PATCH /api/v1/organization/departments/<uuid:department_id>/`
  - `GET/POST /api/v1/organization/memberships/` & `PATCH/DELETE /api/v1/organization/memberships/<uuid:membership_id>/`
- **Access Control / RBAC (`apps.access_control`):**
  - `GET /api/v1/access-control/permissions/`
  - `GET/POST /api/v1/access-control/roles/` & `GET/PATCH /api/v1/access-control/roles/<uuid:role_id>/`
  - `GET/POST /api/v1/access-control/assignments/` & `DELETE /api/v1/access-control/assignments/<uuid:assignment_id>/` (anti-self-escalation guard)
  - `GET /api/v1/access-control/users/<uuid:user_id>/permissions/`
- **Academics (`apps.academics`):**
  - `GET/POST` & `GET/PATCH` for `/api/v1/academics/terms/`, `groups/`, `subjects/`, `course-offerings/`
  - `GET/POST` & `DELETE` for `/api/v1/academics/teaching-assignments/`
- **Timetable Administration (`apps.timetable`):**
  - `GET/POST` & `GET/PATCH` for `/api/v1/timetable/rooms/`
  - `GET/POST /api/v1/timetable/bell-schedules/` (08:00 first-period standard)
  - `GET/POST` & `GET/PATCH/DELETE` for `/api/v1/timetable/lesson-rules/` (room, group, and teacher conflict validation)
- **Announcements Extension (`apps.announcements`):**
  - `GET /api/v1/announcements/` (department-scoped listing with `?status=` and `?department=`)
  - `GET/PATCH/DELETE /api/v1/announcements/<uuid:announcement_id>/` (draft-only edit/delete, department object permission)
- **Teacher Self-Service (`apps.academics` & `apps.timetable`):**
  - `GET /api/v1/teacher/courses/`
  - `GET /api/v1/teacher/groups/`
  - `GET /api/v1/teacher/lesson-rules/`
  - `GET /api/v1/teacher/timetable/?date=YYYY-MM-DD`
