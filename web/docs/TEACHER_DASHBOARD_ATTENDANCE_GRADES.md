# Teacher Dashboard, Attendance & Grades Integration

## Overview

Sprint 6 integrates the ASYNEX Web Portal for teachers (`web_role === "teacher"`) with the verified Django REST APIs for Teacher Self-Service, Attendance, and Grading.

All teacher routes are protected by `ProtectedRoute` and `RoleGuard allowedRoles={['teacher']}`:
- `/dashboard/teacher` — `TeacherDashboardPage`
- `/dashboard/attendance` — `TeacherAttendancePage`
- `/dashboard/grades` — `TeacherGradesPage`

## Verified Backend Endpoints

### Teacher Self-Service
- `GET /api/v1/teacher/courses/` — Lists active `CourseOffering` records assigned to the authenticated teacher.
- `GET /api/v1/teacher/groups/` — Lists active `AcademicGroup` records linked to the teacher's course offerings.
- `GET /api/v1/teacher/lesson-rules/` — Lists active `WeeklyLessonRule` records for the teacher's courses.
- `GET /api/v1/teacher/timetable/?date=YYYY-MM-DD` — Returns the teacher's scheduled lessons for the requested date (defaults to today on the backend when omitted).

### Attendance
- `POST /api/v1/attendance/sessions/` — Opens (or retrieves) an attendance session for `{ lesson_rule, lesson_date }`.
- `GET /api/v1/attendance/sessions/{id}/roster/` — Returns session metadata and enrolled student roster with current statuses (`P`, `A`, `E`, `L`, or `null`).
- `PUT /api/v1/attendance/sessions/{id}/records/` — Batch upserts attendance records `{ records: [{ student, status, note? }] }`.

### Grading
- `GET /api/v1/grading/courses/{id}/grades/` — Returns course offering details, assessments, and enrolled students with assessment grades and final grade.
- `POST /api/v1/grading/assessments/` — Creates an assessment `{ course_offering, title, assessment_type, max_score, due_date? }`.
- `PUT /api/v1/grading/assessments/{id}/grades/` — Batch upserts assessment grades `{ grades: [{ enrollment, student, score, feedback? }] }`.
- `PUT /api/v1/grading/courses/{id}/final-grades/` — Batch upserts official final grades `{ final_grades: [{ enrollment, student, numeric_score, letter_grade, credits_awarded?, note? }] }`.

## Known Limitations

- **No Attendance Session Listing Endpoint:** The backend does not expose `GET /api/v1/attendance/sessions/` for listing historical sessions. Teachers open a session by `(lesson_rule, lesson_date)` (which also returns an existing session if one already exists for that rule and date) or resume by entering an existing `sessionId` UUID directly.
- **No Student / Parent Web Portal:** Student self-service endpoints (`/api/v1/me/attendance/`, `/api/v1/me/grades/`) remain reserved for the mobile application, as students are blocked from the staff/teacher web portal.
