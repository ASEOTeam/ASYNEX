# ASYNEX — Team API Handoff & Integration Audit

Ushbu hujjat **ASYNEX** backendining joriy holatini haqiqiy Django kodi (`backend/apps/`, `backend/config/urls.py`) asosida to'liq audit qilib, **React (Staff/Admin Web)** va **Flutter (Student Mobile)** dasturchilari uchun amaliy integratsiya qo'llanmasini taqdim etadi.

> [!IMPORTANT]
> **Infratuzilma va Deployment Holati:**
> - **Ma'lumotlar bazasi:** Neon PostgreSQL 18.7 ulangan va migratsiyalar tasdiqlangan.
> - **Staging Server:** Hozircha **ommaviy (publicly accessible) staging backend deploy qilinmagan**.
> - Shu sababli jamoa a'zolari hozircha backendni lokalda (`http://127.0.0.1:8000/api/v1/`) ishga tushirib yoki ushbu hujjatdagi tasdiqlangan JSON kontraktlar asosida mock/local muhitda ishlab turadilar.

---

## 1. Arxitektura va GitHub Repository Umumiy Ko'rinishi

- **GitHub Repository:** `https://github.com/ASEOTeam/ASYNEX.git`
- **Asosiy branchlar:**
  - `main` — barqaror (production) branch (to'g'ridan-to'g'ri push taqiqlangan).
  - `develop` — jamoaviy integratsiya branchi (barcha PR lar shu branchga ochiladi).
- **Backend Arxitekturasi (Modular Monolith):**
  - Framework: Django + Django REST Framework + SimpleJWT (`HS256` JWT).
  - Modullar (`backend/apps/`):
    - `core` — tizim salomatligi (`/api/v1/health/`) va bazaviy modellar.
    - `accounts` — `login_id` asosidagi Custom User (`student`, `teacher`, `staff`), JWT auth, talaba akkountini ochish (`provision`) va aktivatsiya.
    - `organization` — `Department`, `DepartmentMembership` (hozircha faqat modellar + Django Admin, REST API yo'q).
    - `access_control` — RBAC (`Permission`, `Role`, `RolePermission`, `RoleAssignment`; hozircha faqat modellar + xizmatlar, REST API yo'q).
    - `academics` — `AcademicTerm`, `AcademicGroup`, `StudentGroupMembership`, `Subject`, `CourseOffering`, `TeachingAssignment`, `CourseEnrollment` (REST API hozircha yo'q).
    - `timetable` — `Room`, `BellSchedule`, `WeeklyLessonRule` va talaba kunlik dars jadvali API (`GET /api/v1/me/timetable/`).
    - `attendance` — `AttendanceSession`, `AttendanceRecord` (o'qituvchi va talaba API lari mavjud).
    - `grading` — `Assessment`, `GradeRecord`, `FinalGrade` (o'qituvchi va talaba API lari mavjud).
    - `announcements` — `Announcement`, maqsadli guruh/talaba targetlari (xodim va talaba API lari mavjud).
    - `notifications` — `Notification`, `NotificationReceipt`, `Device`, Firebase Admin SDK va FCM push yuboruvchi (`apps.notifications.fcm`).
- **CI (GitHub Actions):** Har bir PR da `flake8 --config .flake8 apps config`, `python manage.py check` va izolyatsiya qilingan test bazasida **112 ta backend test** avtomatik tekshiriladi.

---

## 2. Haqiqiy Backend Auditi: READY / PARTIAL / MISSING

Quyidagi tasnif faqat `backend/config/urls.py` va barcha `views.py` / `serializers.py` fayllarini tekshirish natijasiga asoslangan.

### 2.1. READY (To'liq amalga oshirilgan va testlangan — 27 ta endpoint)

| # | Modul | Metod | Path | Ruxsat (Permission) | Holat |
|---|---|---|---|---|---|
| 1 | `core` | `GET` | `/api/v1/health/` | `AllowAny` | **READY** |
| 2 | `accounts` | `POST` | `/api/v1/auth/login/` | `AllowAny` (Throttle: `5/min`) | **READY** |
| 3 | `accounts` | `POST` | `/api/v1/auth/refresh/` | `AllowAny` | **READY** |
| 4 | `accounts` | `POST` | `/api/v1/auth/logout/` | `IsAuthenticated` | **READY** |
| 5 | `accounts` | `GET` | `/api/v1/auth/me/` | `IsAuthenticated` | **READY** |
| 6 | `accounts` | `POST` | `/api/v1/accounts/students/provision/` | `IsAuthenticated` + `IsITStaffGroupMember` (`IT_Staff` guruhi yoki `is_superuser`) | **READY** |
| 7 | `accounts` | `POST` | `/api/v1/accounts/students/activate/` | `AllowAny` | **READY** |
| 8 | `timetable` | `GET` | `/api/v1/me/timetable/?date=YYYY-MM-DD` | `IsAuthenticated` + `IsAuthenticatedStudent` | **READY** |
| 9 | `attendance` | `GET` | `/api/v1/me/attendance/` | `IsAuthenticated` + `IsAuthenticatedStudent` | **READY** |
| 10 | `grading` | `GET` | `/api/v1/me/grades/` | `IsAuthenticated` + `IsAuthenticatedStudent` | **READY** |
| 11 | `announcements` | `GET` | `/api/v1/me/announcements/` | `IsAuthenticated` + `IsAuthenticatedStudent` | **READY** |
| 12 | `announcements` | `GET` | `/api/v1/me/announcements/{id}/` | `IsAuthenticated` + `IsAuthenticatedStudent` | **READY** |
| 13 | `notifications` | `GET` | `/api/v1/me/notifications/` | `IsAuthenticated` + `IsAuthenticatedStudent` | **READY** |
| 14 | `notifications` | `GET` | `/api/v1/me/notifications/unread-count/` | `IsAuthenticated` + `IsAuthenticatedStudent` | **READY** |
| 15 | `notifications` | `PATCH` | `/api/v1/me/notifications/{id}/read/` | `IsAuthenticated` + `IsAuthenticatedStudent` (faqat o'z receipti) | **READY** |
| 16 | `notifications` | `POST` | `/api/v1/me/devices/` | `IsAuthenticated` | **READY** |
| 17 | `notifications` | `DELETE` | `/api/v1/me/devices/{id}/` | `IsAuthenticated` (faqat o'z qurilmasi) | **READY** |
| 18 | `attendance` | `POST` | `/api/v1/attendance/sessions/` | `IsAuthenticated` + `CanMarkAttendancePermission` (`attendance.mark`) | **READY** |
| 19 | `attendance` | `GET` | `/api/v1/attendance/sessions/{id}/roster/` | `IsAuthenticated` + `CanMarkAttendancePermission` | **READY** |
| 20 | `attendance` | `PUT` | `/api/v1/attendance/sessions/{id}/records/` | `IsAuthenticated` + `CanMarkAttendancePermission` | **READY** |
| 21 | `grading` | `POST` | `/api/v1/grading/assessments/` | `IsAuthenticated` + `CanManageCourseGradesPermission` (`grades.manage`) | **READY** |
| 22 | `grading` | `GET` | `/api/v1/grading/courses/{course_id}/grades/` | `IsAuthenticated` + `CanManageCourseGradesPermission` | **READY** |
| 23 | `grading` | `PUT` | `/api/v1/grading/assessments/{assessment_id}/grades/` | `IsAuthenticated` + `CanManageCourseGradesPermission` | **READY** |
| 24 | `grading` | `PUT` | `/api/v1/grading/courses/{course_id}/final-grades/` | `IsAuthenticated` + `CanManageCourseGradesPermission` | **READY** |
| 25 | `announcements` | `POST` | `/api/v1/announcements/` | `IsAuthenticated` + `CanPublishAnnouncementPermission` (`announcements.publish` + faol `DepartmentMembership`) | **READY** |
| 26 | `announcements` | `POST` | `/api/v1/announcements/{id}/publish/` | `IsAuthenticated` + `CanPublishAnnouncementPermission` | **READY** |
| 27 | `announcements` | `POST` | `/api/v1/announcements/{id}/archive/` | `IsAuthenticated` + `CanPublishAnnouncementPermission` | **READY** |

### 2.2. PARTIAL (Qisman tayyor — qo'shimcha integratsiya talab qiladi)

| Funksiya | Nima ishlaydi | Nima yetishmaydi |
|---|---|---|
| **E'lon chop etilganda Push yuborish** (`POST /api/v1/announcements/{id}/publish/`) | `Announcement` `published` bo'ladi va `Notification` + `NotificationReceipt` yozuvlari bazada yaratiladi (in-app inbox darhol ishlaydi). | `apps.notifications.fcm.send_notification_push` avtomatik ravishda `publish_announcement` ichida chaqirilmaydi (TASK 18+ da ulanadi). |
| **Staging & Browser CORS** | Backend lokalda ishlaydi va Neon PostgreSQL ulangan. | Ommaviy staging URL yo'q; React brauzerdan boshqa portda (`localhost:5173` / `3000`) ulanishi uchun Vite/CRA proxy yoki `django-cors-headers` sozlanishi kerak. |

### 2.3. MISSING (Hali yaratilmagan — Frontend/Mobile uchun kerakli endpointlar)

1. **O'qituvchi darslari va kurslari ro'yxati:**
   - `GET /api/v1/me/teaching-lessons/` (o'qituvchi `lesson_rule` UUID larini olishi uchun — aks holda davomat sessiyasini ochib bo'lmaydi).
   - `GET /api/v1/me/courses/` (o'qituvchi o'ziga biriktirilgan `CourseOffering` UUID larini olishi uchun — baholar jurnali va assessment ochish uchun).
2. **Davomat sessiyasini yopish/bekor qilish:**
   - `POST` / `PATCH /api/v1/attendance/sessions/{id}/close/` (modelda `closed`/`cancelled` holatlari bor, lekin endpoint hali yo'q).
3. **E'lonlar boshqaruvi ro'yxati va tahrirlash (Staff Portal):**
   - `GET /api/v1/announcements/` (xodim o'z bo'limidagi `draft`, `published`, `archived` e'lonlarni ko'rishi uchun).
   - `PATCH /api/v1/announcements/{id}/` (draft e'lonni tahrirlash).
4. **Ma'lumotnoma (Lookup) endpointlari (React dropdown/filterlar uchun):**
   - `GET /api/v1/organization/departments/`
   - `GET /api/v1/academics/terms/`
   - `GET /api/v1/academics/groups/`
   - `GET /api/v1/accounts/students/` (IT xodimlari va e'lon target tanlash uchun talabalar ro'yxati/qidiruvi).
5. **Talaba qo'shimcha qulayliklari (ixtiyoriy):**
   - `POST /api/v1/me/notifications/mark-all-read/`
   - `GET /api/v1/me/devices/`

---

## 3. Autentifikatsiya, JWT, Refresh, Logout va Talaba Aktivatsiyasi

### 3.1. JWT Konfiguratsiyasi (`backend/config/settings/base.py`)
- **Header:** `Authorization: Bearer <access_token>`
- **Access token muddati:** `15 daqiqa` (`JWT_ACCESS_TOKEN_LIFETIME_MINUTES=15`)
- **Refresh token muddati:** `7 kun` (`JWT_REFRESH_TOKEN_LIFETIME_DAYS=7`)
- **Token rotation:** `ROTATE_REFRESH_TOKENS = True` va `BLACKLIST_AFTER_ROTATION = True` — har safar `/api/v1/auth/refresh/` chaqirilganda yangi `refresh` token qaytadi va eskisi qora ro'yxatga tushadi.
- **Brute-force himoyasi:** `/api/v1/auth/login/` endpointi `5/min` (`LoginRateThrottle`) bilan cheklangan (6-urinish `429 Too Many Requests` qaytaradi).
- **Nofaol akkountlar:** `is_active=False` foydalanuvchi login qilishga urinsa `401 Unauthorized` (`inactive_account`) qaytariladi.

### 3.2. Talaba Akkountini Ochish va Aktivatsiya Oqimi
1. **IT Staff** (`IT_Staff` Django guruhi a'zosi) React portalda `POST /api/v1/accounts/students/provision/` orqali yangi talaba (`is_active=False`) yaratadi va bir martalik `activation_code` oladi.
2. **Talaba** Flutter ilovada "Activate Account" ekraniga `login_id`, `activation_code` va `new_password` ni kiritib `POST /api/v1/accounts/students/activate/` ga yuboradi.
3. Akkount `is_active=True` bo'lgach, talaba `POST /api/v1/auth/login/` orqali tizimga kiradi.

---

## 4. Tasdiqlangan Request va Response JSON Namunalari

Quyidagi barcha JSON maydonlari to'g'ridan-to'g'ri Django serializer va view kodidan tekshirilgan.

### 4.1. Auth & Accounts

#### `POST /api/v1/auth/login/` (`AllowAny`)
**Request:**
```json
{
  "login_id": "STU2026500",
  "password": "ValidStudentPassword!2026"
}
```
**Response (`200 OK`):**
```json
{
  "refresh": "<jwt_refresh_token>",
  "access": "<jwt_access_token>",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "login_id": "STU2026500",
    "email": "student@asynex.uz",
    "first_name": "Aziz",
    "last_name": "Karimov",
    "user_type": "student",
    "is_active": true,
    "is_staff": false,
    "last_login": "2026-11-17T10:15:00+05:00",
    "created_at": "2026-11-14T09:00:00+05:00"
  }
}
```

#### `POST /api/v1/auth/refresh/` (`AllowAny`)
**Request:**
```json
{
  "refresh": "<jwt_refresh_token>"
}
```
**Response (`200 OK`):**
```json
{
  "access": "<new_jwt_access_token>",
  "refresh": "<new_jwt_refresh_token>"
}
```

#### `POST /api/v1/auth/logout/` (`IsAuthenticated`)
**Request:**
```json
{
  "refresh": "<jwt_refresh_token>"
}
```
**Response (`200 OK`):**
```json
{
  "status": "logged_out",
  "message": "Successfully logged out."
}
```

#### `GET /api/v1/auth/me/` (`IsAuthenticated`)
**Response (`200 OK`):** `AuthenticatedUserSerializer` (`id`, `login_id`, `email`, `first_name`, `last_name`, `user_type`, `web_role` (`"admin" | "staff" | "teacher" | null`), `memberships` (`[{department_id, department_code, department_name}]`), `is_active`, `is_staff`, `last_login`, `created_at`). Ustuvorlik: `admin` (`ADMIN` bo'limi faol a'zosi) > `staff` > `teacher`; `student` -> `null`.

#### `POST /api/v1/accounts/students/provision/` (`IsAuthenticated` + `IsITStaffGroupMember`)
**Request:**
```json
{
  "login_id": "STU2026101",
  "first_name": "Dilshod",
  "last_name": "Rahimov",
  "email": "dilshod@asynex.uz"
}
```
**Response (`201 Created`):**
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "login_id": "STU2026101",
  "first_name": "Dilshod",
  "last_name": "Rahimov",
  "email": "dilshod@asynex.uz",
  "user_type": "student",
  "is_active": false,
  "activation_code": "K9M4P7X2W8",
  "expires_at": "2026-11-18T10:15:00+05:00"
}
```

#### `POST /api/v1/accounts/students/reissue-activation/` (`IsAuthenticated` + `IsITStaffGroupMember`)
**Request:** `{"login_id": "TEST_STUDENT_01"}`  
**Response (`200 OK`):** Mavjud nofaol talaba uchun eski kodlarni bekor qilib, yangi `activation_code` va `expires_at` qaytaradi (`provision` formatida). Topilmasa `404`, faol bo'lsa `400`.

#### `POST /api/v1/accounts/students/activate/` (`AllowAny`)
**Request:**
```json
{
  "login_id": "STU2026101",
  "activation_code": "K9M4P7X2W8",
  "new_password": "StrongStudentPass!2026"
}
```
**Response (`200 OK`):**
```json
{
  "status": "activated",
  "message": "Student account has been successfully activated.",
  "login_id": "STU2026101",
  "is_active": true
}
```

---

### 4.2. Student Self-Service (`/api/v1/me/...`)

> [!NOTE]
> Barcha `/api/v1/me/timetable/`, `/api/v1/me/attendance/`, `/api/v1/me/grades/` endpointlari `student_id`, `student`, `user_id`, `login_id` query parametrlarini yuborishga urinishni **`403 Forbidden`** bilan bloklaydi — shaxsiyat har doim JWT tokendan olinadi.

#### `GET /api/v1/me/timetable/?date=2026-11-17` (`IsAuthenticatedStudent`)
**Response (`200 OK`):**
```json
{
  "date": "2026-11-17",
  "weekday": 2,
  "weekday_name": "Tuesday",
  "count": 1,
  "lessons": [
    {
      "id": "a1b2c3d4-0000-0000-0000-000000000001",
      "date": "2026-11-17",
      "weekday": 2,
      "weekday_name": "Tuesday",
      "period_number": 1,
      "start_time": "09:00:00",
      "end_time": "10:20:00",
      "subject": {
        "id": "sub-uuid",
        "code": "CS101",
        "name": "Introduction to Programming",
        "credits": 6
      },
      "course_offering_code": "CS101-FALL26-A",
      "room": {
        "id": "room-uuid",
        "code": "B-204",
        "name": "Lecture Hall 204",
        "building": "Main Building",
        "capacity": 60
      },
      "teacher_names": ["Alisher Valiyev"],
      "academic_group_codes": ["SE-26-01"]
    }
  ]
}
```

#### `GET /api/v1/me/attendance/` (`IsAuthenticatedStudent`)
Ixtiyoriy query parametrlar: `date`, `date_from` (yoki `start_date`), `date_to` (yoki `end_date`) — format `YYYY-MM-DD`.
**Response (`200 OK`):**
```json
{
  "count": 1,
  "summary": {
    "present": 1,
    "absent": 0,
    "late": 0,
    "excused": 0
  },
  "records": [
    {
      "id": "record-uuid",
      "session_id": "session-uuid",
      "lesson_date": "2026-11-17",
      "weekday": 2,
      "weekday_name": "Tuesday",
      "period_number": 1,
      "start_time": "09:00:00",
      "end_time": "10:20:00",
      "subject_code": "CS101",
      "subject_name": "Introduction to Programming",
      "course_offering_code": "CS101-FALL26-A",
      "room_code": "B-204",
      "status": "present",
      "status_code": "P",
      "note": "",
      "updated_at": "2026-11-17T09:10:00+05:00"
    }
  ]
}
```

#### `GET /api/v1/me/grades/` (`IsAuthenticatedStudent`)
Ixtiyoriy query parametr: `academic_term` (yoki `term`, `academic_term_id`, `term_id`). Eslatma: `gpa` hozircha `null` qaytadi.
**Response (`200 OK`):**
```json
{
  "count": 1,
  "total_credits_awarded": 6,
  "gpa": null,
  "courses": [
    {
      "enrollment_id": "enrollment-uuid",
      "enrollment_status": "enrolled",
      "is_active": true,
      "enrollment_date": "2026-09-01",
      "course_offering_id": "course-uuid",
      "course_offering_code": "CS101-FALL26-A",
      "subject_code": "CS101",
      "subject_name": "Introduction to Programming",
      "subject_credits": 6,
      "academic_term_id": "term-uuid",
      "academic_term_name": "Fall 2026",
      "assessments": [
        {
          "id": "grade-record-uuid",
          "assessment_id": "assessment-uuid",
          "assessment_title": "Midterm Exam",
          "assessment_type": "exam",
          "score": "88.00",
          "max_score": "100.00",
          "feedback": "Good work",
          "graded_by": "teacher-uuid",
          "updated_at": "2026-11-10T14:00:00+05:00"
        }
      ],
      "final_grade": {
        "id": "final-grade-uuid",
        "numeric_score": "90.00",
        "letter_grade": "A",
        "credits_awarded": 6,
        "note": "",
        "awarded_by": "teacher-uuid",
        "updated_at": "2026-11-15T16:00:00+05:00"
      }
    }
  ]
}
```

#### `GET /api/v1/me/announcements/` (`IsAuthenticatedStudent`, paginated `page_size=20`, max `100`)
**Response (`200 OK`):**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "announcement-uuid",
      "department_code": "CS",
      "department_name": "Computer Science",
      "author_name": "Alisher Valiyev",
      "title": "Midterm Schedule Update",
      "content": "Room changed to B-204.",
      "target_all_students": false,
      "published_at": "2026-11-16T12:00:00+05:00",
      "created_at": "2026-11-16T11:45:00+05:00"
    }
  ]
}
```
`GET /api/v1/me/announcements/{id}/` bitta obyektni xuddi shu formatda qaytaradi.

#### Notifications & Devices (`/api/v1/me/notifications/...` va `/api/v1/me/devices/...`)
- `GET /api/v1/me/notifications/` (`IsAuthenticatedStudent`, paginated `page_size=20`, max `100`):
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "receipt-uuid",
      "notification_id": "notification-uuid",
      "announcement_id": "announcement-uuid",
      "announcement_status": "published",
      "is_archived": false,
      "department_code": "CS",
      "department_name": "Computer Science",
      "title": "Midterm Schedule Update",
      "message": "Room changed to B-204.",
      "is_read": false,
      "read_at": null,
      "created_at": "2026-11-16T12:00:00+05:00"
    }
  ]
}
```
*(Eslatma: agar e'lon `archived` bo'lsa, `is_archived: true`, `title: "Archived Announcement"`, `message: ""` ko'rinishida maskalanadi.)*

- `GET /api/v1/me/notifications/unread-count/` -> `{"unread_count": 3}`
- `PATCH /api/v1/me/notifications/{id}/read/` -> Yangilangan `NotificationReceipt` obyektini (`is_read: true`, `read_at: "..."`) qaytaradi (body talab qilinmaydi).
- `POST /api/v1/me/devices/` (`IsAuthenticated`):
  - **Request:** `{"fcm_token": "<device_fcm_token>", "platform": "android"}` (`android` yoki `ios`)
  - **Response (`201 Created` yoki `200 OK`):**
```json
{
  "id": "device-uuid",
  "platform": "android",
  "is_active": true,
  "created_at": "2026-11-17T10:00:00+05:00",
  "updated_at": "2026-11-17T10:00:00+05:00"
}
```
*(Xavfsizlik: `fcm_token` hech qachon API javobida qaytarilmaydi.)*
- `DELETE /api/v1/me/devices/{id}/` (`IsAuthenticated`) -> `204 No Content`.

---

### 4.3. Teacher & Staff Endpoints

#### Davomat (`CanMarkAttendancePermission` — `attendance.mark`)
- `POST /api/v1/attendance/sessions/`
  - **Request:** `{"lesson_rule": "<uuid>", "lesson_date": "2026-11-17"}` (`lesson_rule_id` ham qabul qilinadi)
  - **Response (`201 Created`):** `id`, `lesson_rule`, `course_offering_code`, `subject_code`, `subject_name`, `lesson_date`, `weekday`, `period_number`, `room_code`, `status`, `opened_by`, `created_at`, `updated_at`.
- `GET /api/v1/attendance/sessions/{id}/roster/`
  - **Response (`200 OK`):** `{"session": {...}, "count": N, "roster": [{"student_id", "login_id", "full_name", "first_name", "last_name", "record_id", "status", "status_code", "note", "is_marked", "updated_at"}]}`.
- `PUT /api/v1/attendance/sessions/{id}/records/`
  - **Request:** `{"records": [{"student": "<uuid>", "status": "P", "note": ""}]}` (`P`/`present`, `A`/`absent`, `E`/`excused`, `L`/`late`; `student_id` ham qabul qilinadi).
  - **Response (`200 OK`):** `{"session_id", "lesson_date", "updated_count", "records": [...]}`.

#### Baholash (`CanManageCourseGradesPermission` — `grades.manage`)
- `POST /api/v1/grading/assessments/`
  - **Request:** `{"course_offering": "<uuid>", "title": "Midterm", "assessment_type": "exam", "max_score": "100.00", "due_date": "2026-11-20"}` (`course_offering_id` yoki `course_id` ham qabul qilinadi).
  - **Response (`201 Created`):** `AssessmentResponseSerializer`.
- `GET /api/v1/grading/courses/{course_id}/grades/`
  - **Response (`200 OK`):** `{"course_offering": {...}, "assessments_count", "assessments": [...], "students_count", "students": [{"enrollment_id", "student_id", "login_id", "full_name", "enrollment_status", "is_active", "grades": [...], "final_grade": {...}}]}`.
- `PUT /api/v1/grading/assessments/{assessment_id}/grades/`
  - **Request:** `{"grades": [{"student": "<uuid>", "score": "88.00", "feedback": "Good"}]}` (`records` yoki bitta obyekt ham qabul qilinadi; `enrollment`/`enrollment_id` ham ishlaydi).
  - **Response (`200 OK`):** `{"assessment_id", "assessment_title", "course_offering_id", "max_score", "updated_count", "grades": [...]}`.
- `PUT /api/v1/grading/courses/{course_id}/final-grades/`
  - **Request:** `{"final_grades": [{"student": "<uuid>", "numeric_score": "90.00", "letter_grade": "A", "credits_awarded": 6, "note": ""}]}`.
  - **Response (`200 OK`):** `{"course_offering_id", "course_offering_code", "updated_count", "final_grades": [...]}`.

#### E'lonlar (`CanPublishAnnouncementPermission` — `announcements.publish` + faol `DepartmentMembership`)
- `POST /api/v1/announcements/`
  - **Request:** `{"department": "<uuid>", "title": "...", "content": "...", "target_all_students": false, "academic_groups": ["<uuid>"], "students": []}` (`department_id`, `academic_group_ids`, `student_ids` ham qabul qilinadi).
  - **Response (`201 Created`):** `AnnouncementManagementResponseSerializer` (`status: "draft"`).
- `POST /api/v1/announcements/{id}/publish/` -> `200 OK` (`status: "published"`, `published_at` to'ldiriladi va talabalar uchun `NotificationReceipt` lar yaratiladi).
- `POST /api/v1/announcements/{id}/archive/` -> `200 OK` (`status: "archived"`).

---

## 5. Flutter Mobile (Ozodbek) — Ekranlar va API Xaritasi

| Flutter Ekrani | Kerakli API lar | Holat |
|---|---|---|
| **Splash / Auth Guard** | `GET /api/v1/auth/me/`, `POST /api/v1/auth/refresh/` | **READY** |
| **Student Login** | `POST /api/v1/auth/login/` | **READY** |
| **Account Activation** | `POST /api/v1/accounts/students/activate/` | **READY** |
| **Daily Timetable** | `GET /api/v1/me/timetable/?date=YYYY-MM-DD` | **READY** |
| **Attendance History** | `GET /api/v1/me/attendance/` (`summary` + `records`, sana filtrlari) | **READY** |
| **Grades & Credits** | `GET /api/v1/me/grades/` (`total_credits_awarded`, `courses`, `assessments`, `final_grade`) | **READY** |
| **Announcements Feed & Detail** | `GET /api/v1/me/announcements/`, `GET /api/v1/me/announcements/{id}/` | **READY** |
| **Notification Inbox & Badge** | `GET /api/v1/me/notifications/`, `GET /api/v1/me/notifications/unread-count/`, `PATCH /api/v1/me/notifications/{id}/read/` | **READY** |
| **Push Device Registration & Logout** | `POST /api/v1/me/devices/`, `DELETE /api/v1/me/devices/{id}/`, `POST /api/v1/auth/logout/` | **READY** *(Avtomatik FCM push yuborish `publish_announcement` ga ulangan)* |

**Xulosa (Flutter):** Talaba ilovasi uchun zarur bo'lgan **barcha asosiy ekranlarning API lari 100% READY**.

---

## 6. React Staff/Admin Web (Azizkhon) — Ekranlar va API Xaritasi

| React Ekrani | Kerakli API lar | Holat |
|---|---|---|
| **Staff/Teacher Login & Session** | `POST /api/v1/auth/login/`, `POST /api/v1/auth/refresh/`, `POST /api/v1/auth/logout/`, `GET /api/v1/auth/me/` | **READY** |
| **IT Staff: Student Provisioning** | `POST /api/v1/accounts/students/provision/` | **READY** *(talabalar ro'yxati `GET` hali MISSING)* |
| **Teacher: My Lessons / Courses List** | `GET /api/v1/me/teaching-lessons/`, `GET /api/v1/me/courses/` | **MISSING** *(P0 ustuvorlik)* |
| **Teacher: Attendance Marking** | `POST /api/v1/attendance/sessions/`, `GET /api/v1/attendance/sessions/{id}/roster/`, `PUT /api/v1/attendance/sessions/{id}/records/` | **READY** *(yopish endpointi MISSING)* |
| **Teacher: Gradebook & Final Grades** | `POST /api/v1/grading/assessments/`, `GET /api/v1/grading/courses/{course_id}/grades/`, `PUT .../grades/`, `PUT .../final-grades/` | **READY** |
| **Staff: Announcements Management** | `POST /api/v1/announcements/`, `POST .../{id}/publish/`, `POST .../{id}/archive/` | **PARTIAL** *(ro'yxat `GET /api/v1/announcements/` va bo'lim/guruh lookup lari MISSING)* |
| **Admin: Org / Academics / RBAC CRUD** | Departments, Terms, Groups, Subjects, Courses, Roles API lari | **MISSING** *(hozircha Django `/admin/` orqali)* |

---

## 7. Backend Uchun Ustuvor Yetishmayotgan Endpointlar (Roadmap)

1. **P0 (React Teacher/Staff blokirovkasini ochish uchun):**
   - `GET /api/v1/me/teaching-lessons/` — o'qituvchining `WeeklyLessonRule` ro'yxati.
   - `GET /api/v1/me/courses/` — o'qituvchining `CourseOffering` ro'yxati.
   - `GET /api/v1/announcements/` + `PATCH /api/v1/announcements/{id}/` — xodim e'lonlari ro'yxati va tahrirlash.
   - Lookup endpointlar: `departments`, `academic-terms`, `academic-groups`, `students`.
2. **P1 (Operatsion to'liqlik va Push):**
   - `publish_announcement` ichida `send_notification_push` ni ulash (TASK 18+).
   - `POST /api/v1/attendance/sessions/{id}/close/` — davomat sessiyasini yopish.
   - Public Staging Backend deploy + `CORS_ALLOWED_ORIGINS`.
3. **P2 (Admin & Qulaylik):**
   - `POST /api/v1/me/notifications/mark-all-read/`, `GET /api/v1/me/devices/`.
   - `apps.audit` moduli.

---

## 8. Notification API lari va Firebase FCM Integratsiya Holati

- **In-App Notifications:** To'liq ishlaydi. E'lon `publish` qilinganda `Notification` va har bir maqsadli talaba uchun `NotificationReceipt` bazada yaratiladi.
- **Device Registration:** `POST /api/v1/me/devices/` va `DELETE /api/v1/me/devices/{id}/` tayyor (`fcm_token` xavfsiz saqlanadi va response da qaytarilmaydi).
- **Firebase Admin SDK (`apps/notifications/firebase.py`):** Kross-platforma (`Windows` va `Linux`) `FIREBASE_CREDENTIALS_PATH` yuklash va ishga tushirish tayyor.
- **FCM Push Sender (`apps/notifications/fcm.py`):** `send_notification_push` xizmati (500 talik batch, `dry_run`, noto'g'ri tokenni o'chirish, tarixni saqlash) tayyor va mock testlardan o'tgan.
- **Hali ulanmagan qism:** `publish_announcement` hozircha real FCM push yubormaydi (`send_notification_push` hali ulanmagan).

---

## 9. Jamoa Uchun Git Branch va Pull Request Jarayoni

1. Hech qachon `main` yoki `develop` ga to'g'ridan-to'g'ri push qilmang.
2. Har bir yangi vazifa uchun `develop` dan yangi branch oching:
   - React (Azizkhon): `feat/web-<vazifa-nomi>` (masalan: `feat/web-auth-and-shell`)
   - Flutter (Ozodbek): `feat/mobile-<vazifa-nomi>` (masalan: `feat/mobile-auth-and-timetable`)
3. Pull Requestni faqat `develop` branchga oching.
4. `.env`, Firebase service account JSON yoki boshqa maxfiy kalitlarni hech qachon commit qilmang.

---

## 10. Birinchi Development Milestone Tavsiyasi

### Ozodbek (Flutter Student Mobile) — 1-Milestone
Barcha talaba API lari allaqachon **READY** bo'lgani uchun to'liq MVP oqimini boshlash mumkin:
1. **Auth & Activation moduli:** `login`, `activate`, `refresh` (JWT interceptor bilan) va `logout`.
2. **Kunlik dars jadvali ekrani:** `GET /api/v1/me/timetable/?date=YYYY-MM-DD`.
3. **Asosiy navigation shell:** Timetable, Attendance, Grades, Announcements, Notifications tablari (keyingi sprintda ulanadi).

### Azizkhon (React Staff/Admin Web) — 1-Milestone
Backendda lookup va teacher-list endpointlari qo'shilgunicha tayyor API lar ustida ishlash mumkin:
1. **Auth & Protected App Shell:** `login`, `refresh`, `logout`, `GET /api/v1/auth/me/` va `user_type` / RBAC asosidagi layout.
2. **IT Staff Student Provisioning sahifasi:** `POST /api/v1/accounts/students/provision/` formasi va bir martalik `activation_code` ni nusxalash (copy) oynasi.
3. **Attendance & Gradebook UI komponentlari:** `GET .../roster/`, `PUT .../records/`, `GET .../grades/` kontraktlari asosida mock/test ID lar bilan UI ni tayyorlash (P0 endpointlar chiqishi bilan darhol ulanadi).
