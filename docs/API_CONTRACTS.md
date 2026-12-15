# ASYNEX API Contracts

Ushbu hujjat ASYNEX REST API kontraktlari, joriy va rejalashtirilgan endpointlar spetsifikatsiyasini o'z ichiga oladi. Frontend (React) va Mobile (Flutter) dasturchilari ushbu shartnoma asosida integratsiya qiladilar.

---

## 1. Umumiy Standartlar

- **Asosiy URL:** `https://<backend-domain>/api/v1/` (Lokalda: `http://127.0.0.1:8000/api/v1/`)
- **Format:** `application/json` (barcha so'rov va javoblar uchun)
- **Vaqt formati:** ISO 8601 (`YYYY-MM-DDTHH:MM:SSZ`), Toshkent vaqti (`Asia/Tashkent`)
- **Standart HTTP Status Kodlari:**
  - `200 OK`: Muvaffaqiyatli GET/PUT/PATCH
  - `201 Created`: Yangi resurs muvaffaqiyatli yaratildi (POST)
  - `204 No Content`: Muvaffaqiyatli o'chirildi (DELETE)
  - `400 Bad Request`: Validatsiya yoki format xatosi
  - `401 Unauthorized`: Autentifikatsiya tokeni yo'q yoki yaroqsiz
  - `403 Forbidden`: Amalni bajarishga huquq yetarli emas
  - `404 Not Found`: Resurs topilmadi
  - `500 Internal Server Error`: Server ichki xatoligi

---

## 2. Joriy Amalga Oshirilgan Endpointlar (Implemented)

### 2.1. System Health Check
Tizim va API holatini tekshirish uchun ommaviy servis.

- **URL:** `/api/v1/health/`
- **Metod:** `GET`
- **Autentifikatsiya:** Kerak emas (`AllowAny`)
- **Kutilgan Javob (HTTP 200 OK):**
```json
{
  "status": "ok",
  "service": "asynex-api",
  "version": "v1"
}
```

### 2.2. Student Account Provisioning (Talaba Akkountini Ochish va Aktivatsiya Kodi Olish)
IT bo'limi xodimi (`IT_Staff` guruhi a'zosi) tomonidan yangi talaba uchun nofaol akkount va bir martalik aktivatsiya kodi yaratish.

- **URL:** `/api/v1/accounts/students/provision/`
- **Metod:** `POST`
- **Autentifikatsiya va Ruxsat:** `IsAuthenticated` + `IsITStaffGroupMember` (`IT_Staff` Django guruhi yoki `is_superuser`)
- **So'rov Tanasi (Request Body):**
```json
{
  "login_id": "STU2026101",
  "first_name": "Dilshod",
  "last_name": "Rahimov",
  "email": "dilshod@asynex.uz"
}
```
- **Muvaffaqiyatli Javob (HTTP 201 Created):**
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
  "expires_at": "2026-11-17T18:30:00+05:00"
}
```

### 2.3. Student Account Activation (Talaba Akkountini Faollashtirish)
Talaba IT xodimidan olgan bir martalik aktivatsiya kodi va yangi parolini yuborib, o'z akkountini faollashtiradi.

- **URL:** `/api/v1/accounts/students/activate/`
- **Metod:** `POST`
- **Autentifikatsiya:** Kerak emas (`AllowAny`)
- **So'rov Tanasi (Request Body):**
```json
{
  "login_id": "STU2026101",
  "activation_code": "K9M4P7X2W8",
  "new_password": "StrongStudentPass!2026"
}
```
- **Muvaffaqiyatli Javob (HTTP 200 OK):**
```json
{
  "status": "activated",
  "message": "Student account has been successfully activated.",
  "login_id": "STU2026101",
  "is_active": true
}
```
- **Xatolik Javoblari (HTTP 400 Bad Request):**
  - Noto'g'ri kod yoki login ID: `{"detail": "Invalid login ID or activation code."}`
  - Muddati o'tgan kod: `{"detail": "This activation code has expired."}`
  - Ko'p marta xato terilgan (bloklangan) kod: `{"detail": "Activation code is locked due to too many failed attempts."}`
  - Allaqachon ishlatilgan kod: `{"detail": "This activation code has already been used."}`
  - Zaif parol: `{"new_password": ["This password is too short. It must contain at least 8 characters."]}`

### 2.3.1. Student Activation Code Reissue (Mavjud Nofaol Talabaga Yangi Kod Chiqarish)
`IT_Staff` guruhi a'zosi muddati o'tgan yoki bloklangan kodga ega **mavjud nofaol** talaba uchun eski kodlarni bekor qilib, yangi 72 soatlik bir martalik aktivatsiya kodini chiqaradi.

- **URL:** `/api/v1/accounts/students/reissue-activation/`
- **Metod:** `POST`
- **Autentifikatsiya va Ruxsat:** `IsAuthenticated` + `IsITStaffGroupMember`
- **So'rov Tanasi (Request Body):**
```json
{
  "login_id": "TEST_STUDENT_01"
}
```
- **Muvaffaqiyatli Javob (HTTP 200 OK):** `provision` bilan bir xil format (`user_id`, `login_id`, `first_name`, `last_name`, `email`, `user_type`, `is_active: false`, `activation_code`, `expires_at`).
- **Xatoliklar:** Talaba topilmasa `404 Not Found`; allaqachon faollashtirilgan bo'lsa `400 Bad Request`.

### 2.4. JWT Login (`POST /api/v1/auth/login/`)
Institutsional `login_id` va `password` orqali tizimga kirish va `access` hamda `refresh` tokenlarni olish. Rate limiting (`5/min`) bilan himoyalangan.

- **URL:** `/api/v1/auth/login/`
- **Metod:** `POST`
- **Autentifikatsiya:** Kerak emas (`AllowAny`)
- **So'rov Tanasi (Request Body):**
```json
{
  "login_id": "STU2026500",
  "password": "ValidStudentPassword!2026"
}
```
- **Muvaffaqiyatli Javob (HTTP 200 OK):**
```json
{
  "refresh": "<jwt_refresh_token>",
  "access": "<jwt_access_token>",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "login_id": "STU2026500",
    "email": "javohir@asynex.uz",
    "first_name": "Javohir",
    "last_name": "Tursunov",
    "user_type": "student",
    "is_active": true,
    "is_staff": false,
    "last_login": "2026-11-14T18:50:00+05:00",
    "created_at": "2026-11-14T18:15:00+05:00"
  }
}
```
- **Xatolik Javoblari:**
  - `401 Unauthorized`: Noto'g'ri login/parol yoki nofaol (`is_active=false`) akkount.
  - `429 Too Many Requests`: Kirish urinishlari chegarasidan (`LOGIN_THROTTLE_RATE`) oshib ketdi.

### 2.5. JWT Token Refresh (`POST /api/v1/auth/refresh/`)
`refresh` token orqali yangi `access` va yangilangan `refresh` token olish (eski `refresh` token avtomatik qora ro'yxatga — blacklist ga tushadi).

- **URL:** `/api/v1/auth/refresh/`
- **Metod:** `POST`
- **Autentifikatsiya:** Kerak emas (`AllowAny`)
- **So'rov Tanasi:** `{"refresh": "<jwt_refresh_token>"}`
- **Muvaffaqiyatli Javob (HTTP 200 OK):** `{"access": "<new_access_token>", "refresh": "<new_refresh_token>"}`

### 2.6. JWT Logout (`POST /api/v1/auth/logout/`)
Foydalanuvchining `refresh` tokenini qora ro'yxatga (`token_blacklist`) kiritib, sessiyani xavfsiz yakunlash.

- **URL:** `/api/v1/auth/logout/`
- **Metod:** `POST`
- **Autentifikatsiya:** `Bearer <access_token>` (`IsAuthenticated`)
- **So'rov Tanasi:** `{"refresh": "<jwt_refresh_token>"}`
- **Muvaffaqiyatli Javob (HTTP 200 OK):**
```json
{
  "status": "logged_out",
  "message": "Successfully logged out."
}
```

### 2.7. Current Authenticated User (`GET /api/v1/auth/me/`)
Joriy tizimga kirgan foydalanuvchining profil ma'lumotlarini qaytaradi.

- **URL:** `/api/v1/auth/me/`
- **Metod:** `GET`
- **Autentifikatsiya:** `Bearer <access_token>` (`IsAuthenticated`)
- **Muvaffaqiyatli Javob (HTTP 200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "login_id": "STU2026500",
  "email": "javohir@asynex.uz",
  "first_name": "Javohir",
  "last_name": "Tursunov",
  "user_type": "student",
  "is_active": true,
  "is_staff": false,
  "last_login": "2026-11-14T18:50:00+05:00",
  "created_at": "2026-11-14T18:15:00+05:00"
}
```

---

### 2.8. Talabaning Kunlik Dars Jadvali (Student Timetable)
- **Endpoint:** `GET /api/v1/me/timetable/?date=YYYY-MM-DD`
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent` (Faqat JWT token orqali kirgan faol `student` akkountlar uchun; boshqa talabaning ID sini query parametrda berish `403 Forbidden` bilan rad etiladi)
- **Javob kodi:** `200 OK`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`
- **Javob formati (`200 OK`):**
```json
{
  "date": "2026-10-05",
  "weekday": 1,
  "weekday_name": "Monday",
  "count": 2,
  "lessons": [
    {
      "id": "880e8400-e29b-41d4-a716-446655440001",
      "date": "2026-10-05",
      "weekday": 1,
      "weekday_name": "Monday",
      "period_number": 1,
      "start_time": "08:00:00",
      "end_time": "09:20:00",
      "subject": {
        "id": "770e8400-e29b-41d4-a716-446655440001",
        "code": "CS101",
        "name": "Introduction to Programming",
        "credits": 4
      },
      "course_offering_code": "CS101-A",
      "room": {
        "id": "990e8400-e29b-41d4-a716-446655440001",
        "code": "A-101",
        "name": "Lecture Hall 101",
        "building": "Block A",
        "capacity": 100
      },
      "teacher_names": [
        "Anvar Qodirov"
      ],
      "academic_group_codes": [
        "23E",
        "23F"
      ]
    }
  ]
}
```

---

### 2.9. Davomat Sessiyasini Ochish (Open Attendance Session)
- **Endpoint:** `POST /api/v1/attendance/sessions/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanMarkAttendancePermission` (`attendance.mark` RBAC ruxsati + darsga biriktirilgan o'qituvchi)
- **So'rov (Request Body):**
```json
{
  "lesson_rule": "880e8400-e29b-41d4-a716-446655440001",
  "lesson_date": "2026-10-05"
}
```
- **Javob (`201 Created`):**
```json
{
  "id": "aa0e8400-e29b-41d4-a716-446655440001",
  "lesson_rule": "880e8400-e29b-41d4-a716-446655440001",
  "course_offering_code": "CS101-A",
  "subject_code": "CS101",
  "subject_name": "Introduction to Programming",
  "lesson_date": "2026-10-05",
  "weekday": 1,
  "period_number": 1,
  "room_code": "A-101",
  "status": "open",
  "opened_by": "550e8400-e29b-41d4-a716-446655440099",
  "created_at": "2026-10-05T08:01:00+05:00",
  "updated_at": "2026-10-05T08:01:00+05:00"
}
```

---

### 2.10. Sessiya Talabalar Ro'yxati va Davomati (Session Roster)
- **Endpoint:** `GET /api/v1/attendance/sessions/{id}/roster/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanMarkAttendancePermission`
- **Javob (`200 OK`):**
```json
{
  "session": {
    "id": "aa0e8400-e29b-41d4-a716-446655440001",
    "lesson_rule": "880e8400-e29b-41d4-a716-446655440001",
    "course_offering_code": "CS101-A",
    "subject_code": "CS101",
    "subject_name": "Introduction to Programming",
    "lesson_date": "2026-10-05",
    "weekday": 1,
    "period_number": 1,
    "room_code": "A-101",
    "status": "open",
    "opened_by": "550e8400-e29b-41d4-a716-446655440099",
    "created_at": "2026-10-05T08:01:00+05:00",
    "updated_at": "2026-10-05T08:01:00+05:00"
  },
  "count": 2,
  "roster": [
    {
      "student_id": "550e8400-e29b-41d4-a716-446655440001",
      "login_id": "STU_01",
      "full_name": "Sardor Aliyev",
      "first_name": "Sardor",
      "last_name": "Aliyev",
      "record_id": "bb0e8400-e29b-41d4-a716-446655440001",
      "status": "present",
      "status_code": "P",
      "note": "",
      "is_marked": true,
      "updated_at": "2026-10-05T08:05:00+05:00"
    },
    {
      "student_id": "550e8400-e29b-41d4-a716-446655440002",
      "login_id": "STU_02",
      "full_name": "Madina Karimova",
      "first_name": "Madina",
      "last_name": "Karimova",
      "record_id": null,
      "status": null,
      "status_code": null,
      "note": "",
      "is_marked": false,
      "updated_at": null
    }
  ]
}
```

---

### 2.11. Davomatni Kiritish yoki Yangilash (Record / Update Attendance)
- **Endpoint:** `PUT /api/v1/attendance/sessions/{id}/records/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanMarkAttendancePermission`
- **Qo'llab-quvvatlanadigan status kodlar:** `P` (`present`), `A` (`absent`), `E` (`excused`), `L` (`late`)
- **So'rov (Request Body):**
```json
{
  "records": [
    {
      "student": "550e8400-e29b-41d4-a716-446655440001",
      "status": "P"
    },
    {
      "student": "550e8400-e29b-41d4-a716-446655440002",
      "status": "L",
      "note": "Arrived 10 minutes late"
    }
  ]
}
```
- **Javob (`200 OK`):**
```json
{
  "session_id": "aa0e8400-e29b-41d4-a716-446655440001",
  "lesson_date": "2026-10-05",
  "updated_count": 2,
  "records": [
    {
      "id": "bb0e8400-e29b-41d4-a716-446655440001",
      "session": "aa0e8400-e29b-41d4-a716-446655440001",
      "student": "550e8400-e29b-41d4-a716-446655440001",
      "login_id": "STU_01",
      "full_name": "Sardor Aliyev",
      "status": "present",
      "status_code": "P",
      "note": "",
      "marked_by": "550e8400-e29b-41d4-a716-446655440099",
      "created_at": "2026-10-05T08:05:00+05:00",
      "updated_at": "2026-10-05T08:05:00+05:00"
    }
  ]
}
```

---

### 2.12. Talabaning Shaxsiy Davomat Tarixi (Student Own Attendance History)
- **Endpoint:** `GET /api/v1/me/attendance/?date=YYYY-MM-DD` (yoki `?date_from=YYYY-MM-DD&date_to=YYYY-MM-DD`)
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent` (Talaba faqat o'z davomat tarixini ko'ra oladi)
- **Javob (`200 OK`, `count` har doim `len(records)` ga teng):**
```json
{
  "count": 2,
  "summary": {
    "present": 1,
    "absent": 0,
    "late": 1,
    "excused": 0
  },
  "records": [
    {
      "id": "bb0e8400-e29b-41d4-a716-446655440002",
      "session_id": "aa0e8400-e29b-41d4-a716-446655440002",
      "lesson_date": "2026-10-12",
      "weekday": 1,
      "weekday_name": "Monday",
      "period_number": 1,
      "start_time": "08:00:00",
      "end_time": "09:20:00",
      "subject_code": "CS101",
      "subject_name": "Introduction to Programming",
      "course_offering_code": "CS101-A",
      "room_code": "A-101",
      "status": "late",
      "status_code": "L",
      "note": "5 min late",
      "updated_at": "2026-10-12T08:10:00+05:00"
    },
    {
      "id": "bb0e8400-e29b-41d4-a716-446655440001",
      "session_id": "aa0e8400-e29b-41d4-a716-446655440001",
      "lesson_date": "2026-10-05",
      "weekday": 1,
      "weekday_name": "Monday",
      "period_number": 1,
      "start_time": "08:00:00",
      "end_time": "09:20:00",
      "subject_code": "CS101",
      "subject_name": "Introduction to Programming",
      "course_offering_code": "CS101-A",
      "room_code": "A-101",
      "status": "present",
      "status_code": "P",
      "note": "",
      "updated_at": "2026-10-05T08:05:00+05:00"
    }
  ]
}
```

---

### 2.13. Nazorat Ishi Yaratish (Create Assessment)
- **Endpoint:** `POST /api/v1/grading/assessments/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanManageCourseGradesPermission` (`grades.manage` + shu kursga biriktirilgan faol o'qituvchi)
- **So'rov (Request Body):**
```json
{
  "course_offering": "11104ccb-c99e-408c-9868-0b63963676bd",
  "title": "Midterm Exam",
  "assessment_type": "midterm",
  "max_score": "30.00",
  "due_date": "2026-10-20"
}
```
- **Javob (`201 Created`):**
```json
{
  "id": "8f849a3f-6af6-40d8-b150-ca5317504b5e",
  "course_offering": "11104ccb-c99e-408c-9868-0b63963676bd",
  "course_offering_code": "CS302-A",
  "subject_code": "CS302",
  "subject_name": "Advanced Databases",
  "academic_term_id": "5e3bace6-78b4-4697-9321-ac7266060251",
  "academic_term_name": "2026-2027 Fall Semester",
  "title": "Midterm Exam",
  "assessment_type": "midterm",
  "max_score": "30.00",
  "due_date": "2026-10-20",
  "is_active": true,
  "created_by": "f956f029-26e6-4cb8-b44e-3c063bf98b79",
  "created_at": "2026-11-16T18:30:00+05:00",
  "updated_at": "2026-11-16T18:30:00+05:00"
}
```

---

### 2.14. Kurs Baholar Jurnali (Teacher Course Gradebook)
- **Endpoint:** `GET /api/v1/grading/courses/{course_id}/grades/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanManageCourseGradesPermission` (`grades.manage` + shu kursga biriktirilgan faol o'qituvchi)
- **Javob (`200 OK`):**
```json
{
  "course_offering": {
    "id": "11104ccb-c99e-408c-9868-0b63963676bd",
    "code": "CS302-A",
    "subject_code": "CS302",
    "subject_name": "Advanced Databases",
    "subject_credits": 4,
    "academic_term_id": "5e3bace6-78b4-4697-9321-ac7266060251",
    "academic_term_name": "2026-2027 Fall Semester"
  },
  "assessments_count": 1,
  "assessments": [
    {
      "id": "8f849a3f-6af6-40d8-b150-ca5317504b5e",
      "course_offering": "11104ccb-c99e-408c-9868-0b63963676bd",
      "course_offering_code": "CS302-A",
      "subject_code": "CS302",
      "subject_name": "Advanced Databases",
      "academic_term_id": "5e3bace6-78b4-4697-9321-ac7266060251",
      "academic_term_name": "2026-2027 Fall Semester",
      "title": "Midterm Exam",
      "assessment_type": "midterm",
      "max_score": "30.00",
      "due_date": "2026-10-20",
      "is_active": true,
      "created_by": "f956f029-26e6-4cb8-b44e-3c063bf98b79",
      "created_at": "2026-11-16T18:30:00+05:00",
      "updated_at": "2026-11-16T18:30:00+05:00"
    }
  ],
  "students_count": 1,
  "students": [
    {
      "enrollment_id": "32ec9db2-82cc-4f77-a46c-288983d825e8",
      "student_id": "770e8400-e29b-41d4-a716-446655440001",
      "login_id": "S8001",
      "full_name": "Sardor Kamilov",
      "enrollment_status": "active",
      "is_active": true,
      "grades": [
        {
          "id": "cc0e8400-e29b-41d4-a716-446655440001",
          "assessment_id": "8f849a3f-6af6-40d8-b150-ca5317504b5e",
          "assessment_title": "Midterm Exam",
          "assessment_type": "midterm",
          "score": "27.50",
          "max_score": "30.00",
          "feedback": "Well structured queries",
          "graded_by": "f956f029-26e6-4cb8-b44e-3c063bf98b79",
          "updated_at": "2026-11-16T18:31:00+05:00"
        }
      ],
      "final_grade": {
        "id": "dd0e8400-e29b-41d4-a716-446655440001",
        "numeric_score": "92.00",
        "letter_grade": "A",
        "credits_awarded": 4,
        "note": "Excellent performance",
        "awarded_by": "f956f029-26e6-4cb8-b44e-3c063bf98b79",
        "updated_at": "2026-11-16T18:32:00+05:00"
      }
    }
  ]
}
```

---

### 2.18. Qoralama E'lon Yaratish (Create Draft Announcement)
- **Endpoint:** `POST /api/v1/announcements/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanPublishAnnouncementPermission` (`announcements.publish` + maqsadli bo'limda faol `DepartmentMembership`)
- **So'rov (Request Body):**
```json
{
  "department": "660e8400-e29b-41d4-a716-446655440000",
  "title": "Midterm Schedule Update",
  "content": "Midterm week starts October 19.",
  "target_all_students": false,
  "academic_groups": ["440e8400-e29b-41d4-a716-446655440001"],
  "students": []
}
```
- **Javob (`201 Created`):**
```json
{
  "id": "990e8400-e29b-41d4-a716-446655440001",
  "department": "660e8400-e29b-41d4-a716-446655440000",
  "department_code": "ACADEMIC",
  "department_name": "Academic Affairs",
  "author": "550e8400-e29b-41d4-a716-446655440010",
  "author_name": "Dilrabo Azimova",
  "title": "Midterm Schedule Update",
  "content": "Midterm week starts October 19.",
  "status": "draft",
  "target_all_students": false,
  "academic_groups": [
    {
      "id": "440e8400-e29b-41d4-a716-446655440001",
      "code": "23E",
      "name": "Group 23E"
    }
  ],
  "students": [],
  "published_at": null,
  "created_at": "2026-11-16T19:05:00+05:00",
  "updated_at": "2026-11-16T19:05:00+05:00"
}
```

---

### 2.19. E'lonni Chop Etish (Publish Announcement)
- **Endpoint:** `POST /api/v1/announcements/{id}/publish/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanPublishAnnouncementPermission`
- **Javob (`200 OK`):** Yuqoridagi boshqaruv obyekti (`"status": "published"`, `"published_at"` to'ldirilgan holda).

---

### 2.20. E'lonni Arxivlash (Archive Announcement)
- **Endpoint:** `POST /api/v1/announcements/{id}/archive/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanPublishAnnouncementPermission`
- **Javob (`200 OK`):** Yuqoridagi boshqaruv obyekti (`"status": "archived"`).

---

### 2.21. Talabaning Yagona E'lonlar Lentasi (Student Unified Announcements Feed)
- **Endpoint:** `GET /api/v1/me/announcements/?page=1&page_size=20`
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent`
- **Javob (`200 OK`):**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "990e8400-e29b-41d4-a716-446655440001",
      "department_code": "ACADEMIC",
      "department_name": "Academic Affairs",
      "author_name": "Dilrabo Azimova",
      "title": "Midterm Schedule Update",
      "content": "Midterm week starts October 19.",
      "target_all_students": false,
      "published_at": "2026-11-16T19:06:00+05:00",
      "created_at": "2026-11-16T19:05:00+05:00"
    }
  ]
}
```

---

### 2.22. Talaba Uchun E'lon Tafsiloti (Student Announcement Detail)
- **Endpoint:** `GET /api/v1/me/announcements/{id}/`
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent` (Faqat ruxsat etilgan qabul qiluvchi talaba ko'ra oladi; boshqalar uchun `403 Forbidden`).

---

### 2.23. Talabaning Bildirishnomalar Qutisi (Student Notifications Inbox)
- **Endpoint:** `GET /api/v1/me/notifications/?page=1&page_size=20`
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent`
- **Javob (`200 OK`):**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "aa1e8400-e29b-41d4-a716-446655440001",
      "notification_id": "bb1e8400-e29b-41d4-a716-446655440001",
      "announcement_id": "990e8400-e29b-41d4-a716-446655440001",
      "announcement_status": "published",
      "is_archived": false,
      "department_code": "ACADEMIC",
      "department_name": "Academic Affairs",
      "title": "Midterm Schedule Update",
      "message": "Midterm week starts October 19.",
      "is_read": false,
      "read_at": null,
      "created_at": "2026-11-16T19:06:00+05:00"
    }
  ]
}
```
*(Eslatma: Agar bog'liq e'lon arxivlangan bo'lsa, `is_archived: true`, `title: "Archived Announcement"` va `message: ""` qaytariladi.)*

---

### 2.24. Bildirishnomani O'qilgan Deb Belgilash (Mark Notification Read)
- **Endpoint:** `PATCH /api/v1/me/notifications/{id}/read/`
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent` (Faqat o'z yozuvi uchun; boshqa talaba yozuvi uchun `403 Forbidden`)
- **Javob (`200 OK`):** Yuqoridagi receipt obyekti (`"is_read": true`, `"read_at"` to'ldirilgan holda).

---

### 2.25. O'qilmagan Bildirishnomalar Soni (Unread Notifications Count)
- **Endpoint:** `GET /api/v1/me/notifications/unread-count/`
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent`
- **Javob (`200 OK`):**
```json
{
  "unread_count": 2
}
```

---

### 2.26. Qurilma FCM Tokenini Ro'yxatdan O'tkazish / Yangilash (Register or Update Device)
- **Endpoint:** `POST /api/v1/me/devices/`
- **Ruxsat (Auth):** `IsAuthenticated`
- **So'rov (Request Body):**
```json
{
  "fcm_token": "fcm_token_example_from_mobile_sdk",
  "platform": "android"
}
```
- **Javob (`201 Created` yoki `200 OK` — `fcm_token` javobda QAYTARILMAYDI):**
```json
{
  "id": "cc1e8400-e29b-41d4-a716-446655440001",
  "platform": "android",
  "is_active": true,
  "created_at": "2026-11-16T20:05:00+05:00",
  "updated_at": "2026-11-16T20:05:00+05:00"
}
```

---

### 2.27. Qurilmani Nofaol Qilish (Deactivate Own Device)
- **Endpoint:** `DELETE /api/v1/me/devices/{id}/`
- **Ruxsat (Auth):** `IsAuthenticated` (Faqat qurilma egasi uchun; boshqa foydalanuvchi qurilmasi uchun `403 Forbidden`)
- **Javob (`204 No Content`)**

---

### 2.15. Nazorat Baholarini Kiritish va Yangilash (Record / Batch Update Assessment Grades)
- **Endpoint:** `PUT /api/v1/grading/assessments/{assessment_id}/grades/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanManageCourseGradesPermission` (`grades.manage` + shu kursga biriktirilgan faol o'qituvchi)
- **So'rov (Request Body):**
```json
{
  "grades": [
    {
      "student": "770e8400-e29b-41d4-a716-446655440001",
      "score": "27.50",
      "feedback": "Well structured queries"
    }
  ]
}
```
- **Javob (`200 OK`):**
```json
{
  "assessment_id": "8f849a3f-6af6-40d8-b150-ca5317504b5e",
  "assessment_title": "Midterm Exam",
  "course_offering_id": "11104ccb-c99e-408c-9868-0b63963676bd",
  "max_score": "30.00",
  "updated_count": 1,
  "grades": [
    {
      "id": "cc0e8400-e29b-41d4-a716-446655440001",
      "assessment": "8f849a3f-6af6-40d8-b150-ca5317504b5e",
      "assessment_title": "Midterm Exam",
      "assessment_type": "midterm",
      "max_score": "30.00",
      "enrollment": "32ec9db2-82cc-4f77-a46c-288983d825e8",
      "student": "770e8400-e29b-41d4-a716-446655440001",
      "login_id": "S8001",
      "full_name": "Sardor Kamilov",
      "score": "27.50",
      "feedback": "Well structured queries",
      "graded_by": "f956f029-26e6-4cb8-b44e-3c063bf98b79",
      "created_at": "2026-11-16T18:31:00+05:00",
      "updated_at": "2026-11-16T18:31:00+05:00"
    }
  ]
}
```

---

### 2.16. Yakuniy Baholar va Kreditlarni Kiritish (Record / Update Final Grades & Credits)
- **Endpoint:** `PUT /api/v1/grading/courses/{course_id}/final-grades/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanManageCourseGradesPermission` (`grades.manage` + shu kursga biriktirilgan faol o'qituvchi)
- **So'rov (Request Body):**
```json
{
  "final_grades": [
    {
      "student": "770e8400-e29b-41d4-a716-446655440001",
      "numeric_score": "92.00",
      "letter_grade": "A",
      "credits_awarded": 4,
      "note": "Excellent performance"
    }
  ]
}
```
- **Javob (`200 OK`):**
```json
{
  "course_offering_id": "11104ccb-c99e-408c-9868-0b63963676bd",
  "course_offering_code": "CS302-A",
  "updated_count": 1,
  "final_grades": [
    {
      "id": "dd0e8400-e29b-41d4-a716-446655440001",
      "course_offering": "11104ccb-c99e-408c-9868-0b63963676bd",
      "course_offering_code": "CS302-A",
      "enrollment": "32ec9db2-82cc-4f77-a46c-288983d825e8",
      "student": "770e8400-e29b-41d4-a716-446655440001",
      "login_id": "S8001",
      "full_name": "Sardor Kamilov",
      "numeric_score": "92.00",
      "letter_grade": "A",
      "credits_awarded": 4,
      "note": "Excellent performance",
      "awarded_by": "f956f029-26e6-4cb8-b44e-3c063bf98b79",
      "created_at": "2026-11-16T18:32:00+05:00",
      "updated_at": "2026-11-16T18:32:00+05:00"
    }
  ]
}
```

---

### 2.17. Talabaning Shaxsiy Baholari va Kreditlari (Student Own Grades & Credits)
- **Endpoint:** `GET /api/v1/me/grades/?academic_term=UUID`
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent` (Talaba faqat o'z baholarini ko'ra oladi)
- **Javob (`200 OK`):**
```json
{
  "count": 1,
  "total_credits_awarded": 4,
  "gpa": null,
  "courses": [
    {
      "enrollment_id": "32ec9db2-82cc-4f77-a46c-288983d825e8",
      "enrollment_status": "completed",
      "is_active": false,
      "enrollment_date": "2026-09-02",
      "course_offering_id": "11104ccb-c99e-408c-9868-0b63963676bd",
      "course_offering_code": "CS302-A",
      "subject_code": "CS302",
      "subject_name": "Advanced Databases",
      "subject_credits": 4,
      "academic_term_id": "5e3bace6-78b4-4697-9321-ac7266060251",
      "academic_term_name": "2026-2027 Fall Semester",
      "assessments": [
        {
          "id": "cc0e8400-e29b-41d4-a716-446655440001",
          "assessment_id": "8f849a3f-6af6-40d8-b150-ca5317504b5e",
          "assessment_title": "Midterm Exam",
          "assessment_type": "midterm",
          "score": "27.50",
          "max_score": "30.00",
          "feedback": "Well structured queries",
          "graded_by": "f956f029-26e6-4cb8-b44e-3c063bf98b79",
          "updated_at": "2026-11-16T18:31:00+05:00"
        }
      ],
      "final_grade": {
        "id": "dd0e8400-e29b-41d4-a716-446655440001",
        "numeric_score": "92.00",
        "letter_grade": "A",
        "credits_awarded": 4,
        "note": "Excellent performance",
        "awarded_by": "f956f029-26e6-4cb8-b44e-3c063bf98b79",
        "updated_at": "2026-11-16T18:32:00+05:00"
      }
    }
  ]
}
```

---

### 2.18. Qoralama E'lon Yaratish (Create Draft Announcement)
- **Endpoint:** `POST /api/v1/announcements/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanPublishAnnouncementPermission` (`announcements.publish` + maqsadli bo'limda faol `DepartmentMembership`)
- **So'rov (Request Body):**
```json
{
  "department": "660e8400-e29b-41d4-a716-446655440000",
  "title": "Midterm Schedule Update",
  "content": "Midterm week starts October 19.",
  "target_all_students": false,
  "academic_groups": ["440e8400-e29b-41d4-a716-446655440001"],
  "students": []
}
```
- **Javob (`201 Created`):**
```json
{
  "id": "990e8400-e29b-41d4-a716-446655440001",
  "department": "660e8400-e29b-41d4-a716-446655440000",
  "department_code": "ACADEMIC",
  "department_name": "Academic Affairs",
  "author": "550e8400-e29b-41d4-a716-446655440010",
  "author_name": "Dilrabo Azimova",
  "title": "Midterm Schedule Update",
  "content": "Midterm week starts October 19.",
  "status": "draft",
  "target_all_students": false,
  "academic_groups": [
    {
      "id": "440e8400-e29b-41d4-a716-446655440001",
      "code": "23E",
      "name": "Group 23E"
    }
  ],
  "students": [],
  "published_at": null,
  "created_at": "2026-11-16T19:05:00+05:00",
  "updated_at": "2026-11-16T19:05:00+05:00"
}
```

---

### 2.19. E'lonni Chop Etish (Publish Announcement)
- **Endpoint:** `POST /api/v1/announcements/{id}/publish/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanPublishAnnouncementPermission`
- **Javob (`200 OK`):** Yuqoridagi boshqaruv obyekti (`"status": "published"`, `"published_at"` to'ldirilgan holda).

---

### 2.20. E'lonni Arxivlash (Archive Announcement)
- **Endpoint:** `POST /api/v1/announcements/{id}/archive/`
- **Ruxsat (Auth):** `IsAuthenticated` + `CanPublishAnnouncementPermission`
- **Javob (`200 OK`):** Yuqoridagi boshqaruv obyekti (`"status": "archived"`).

---

### 2.21. Talabaning Yagona E'lonlar Lentasi (Student Unified Announcements Feed)
- **Endpoint:** `GET /api/v1/me/announcements/?page=1&page_size=20`
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent`
- **Javob (`200 OK`):**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "990e8400-e29b-41d4-a716-446655440001",
      "department_code": "ACADEMIC",
      "department_name": "Academic Affairs",
      "author_name": "Dilrabo Azimova",
      "title": "Midterm Schedule Update",
      "content": "Midterm week starts October 19.",
      "target_all_students": false,
      "published_at": "2026-11-16T19:06:00+05:00",
      "created_at": "2026-11-16T19:05:00+05:00"
    }
  ]
}
```

---

### 2.22. Talaba Uchun E'lon Tafsiloti (Student Announcement Detail)
- **Endpoint:** `GET /api/v1/me/announcements/{id}/`
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent` (Faqat ruxsat etilgan qabul qiluvchi talaba ko'ra oladi; boshqalar uchun `403 Forbidden`).

---

### 2.23. Talabaning Bildirishnomalar Qutisi (Student Notifications Inbox)
- **Endpoint:** `GET /api/v1/me/notifications/?page=1&page_size=20`
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent`
- **Javob (`200 OK`):**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "aa1e8400-e29b-41d4-a716-446655440001",
      "notification_id": "bb1e8400-e29b-41d4-a716-446655440001",
      "announcement_id": "990e8400-e29b-41d4-a716-446655440001",
      "announcement_status": "published",
      "is_archived": false,
      "department_code": "ACADEMIC",
      "department_name": "Academic Affairs",
      "title": "Midterm Schedule Update",
      "message": "Midterm week starts October 19.",
      "is_read": false,
      "read_at": null,
      "created_at": "2026-11-16T19:06:00+05:00"
    }
  ]
}
```
*(Eslatma: Agar bog'liq e'lon arxivlangan bo'lsa, `is_archived: true`, `title: "Archived Announcement"` va `message: ""` qaytariladi.)*

---

### 2.24. Bildirishnomani O'qilgan Deb Belgilash (Mark Notification Read)
- **Endpoint:** `PATCH /api/v1/me/notifications/{id}/read/`
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent` (Faqat o'z yozuvi uchun; boshqa talaba yozuvi uchun `403 Forbidden`)
- **Javob (`200 OK`):** Yuqoridagi receipt obyekti (`"is_read": true`, `"read_at"` to'ldirilgan holda).

---

### 2.25. O'qilmagan Bildirishnomalar Soni (Unread Notifications Count)
- **Endpoint:** `GET /api/v1/me/notifications/unread-count/`
- **Ruxsat (Auth):** `IsAuthenticated` + `IsAuthenticatedStudent`
- **Javob (`200 OK`):**
```json
{
  "unread_count": 2
}
```

---

### 2.26. Qurilma FCM Tokenini Ro'yxatdan O'tkazish / Yangilash (Register or Update Device)
- **Endpoint:** `POST /api/v1/me/devices/`
- **Ruxsat (Auth):** `IsAuthenticated`
- **So'rov (Request Body):**
```json
{
  "fcm_token": "fcm_token_example_from_mobile_sdk",
  "platform": "android"
}
```
- **Javob (`201 Created` yoki `200 OK` — `fcm_token` javobda QAYTARILMAYDI):**
```json
{
  "id": "cc1e8400-e29b-41d4-a716-446655440001",
  "platform": "android",
  "is_active": true,
  "created_at": "2026-11-16T20:05:00+05:00",
  "updated_at": "2026-11-16T20:05:00+05:00"
}
```

---

### 2.27. Qurilmani Nofaol Qilish (Deactivate Own Device)
- **Endpoint:** `DELETE /api/v1/me/devices/{id}/`
- **Ruxsat (Auth):** `IsAuthenticated` (Faqat qurilma egasi uchun; boshqa foydalanuvchi qurilmasi uchun `403 Forbidden`)
- **Javob (`204 No Content`)**

---

## 3. Rejalashtirilgan Endpointlar (Planned API Endpoints)

### 3.1. Foydalanuvchilar Boshqaruvi (`accounts`)
| Metod | Endpoint | Tavsif | Kirish huquqi |
| :--- | :--- | :--- | :--- |
| `PUT` | `/api/v1/users/me/` | Profilni yangilash | Autentifikatsiyalangan |
| `GET` | `/api/v1/users/` | Foydalanuvchilar ro'yxati | Admin / Menejer |

### 3.2. Universitet Tuzilmasi (`organization`)

#### Bo'lim va A'zolik Ma'lumotlar Modeli (`Department` & `DepartmentMembership` — TASK 05 da yaratildi)
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440000",
  "code": "IT",
  "name": "Information Technology Department",
  "is_active": true,
  "created_at": "2026-11-14T19:00:00+05:00",
  "updated_at": "2026-11-14T19:00:00+05:00"
}
```
- *Eslatma: TASK 05 doirasida xavfsizlik talabiga binoan bo'limlarni cheklovsiz boshqaruvchi ochiq HTTP endpointlar chiqarilmadi; RBAC (`apps.access_control`) tayyor bo'lgach ochiladi.*

| Metod | Endpoint | Tavsif |
| :--- | :--- | :--- |
| `GET` | `/api/v1/organization/faculties/` | Fakultetlar ro'yxati |
| `POST` | `/api/v1/organization/faculties/` | Yangi fakultet qo'shish |
| `GET` | `/api/v1/organization/departments/` | Bo'limlar / kafedralar ro'yxati |
| `GET` | `/api/v1/organization/buildings/` | O'quv binolari va xonalar ro'yxati |

### 3.3. Ruxsatlar Tizimi (`access_control` — TASK 06 da poydevori yaratildi)

#### Tizimning Standart RBAC Ruxsat Kodlari (`SystemPermissions`):
- `accounts.provision_student` — Talaba akkountini ochish va aktivatsiya kodi berish
- `timetable.manage` — Dars jadvallarini tuzish va o'zgartirish
- `attendance.mark` — Talabalar davomatini belgilash
- `grades.manage` — Talabalar baholarini kiritish va tahrirlash
- `announcements.publish` — Universitet va bo'lim e'lonlarini chop etish

*Eslatma: TASK 06 doirasida RBAC modellari (`Role`, `Permission`, `RolePermission`, `RoleAssignment`), markazlashgan `user_has_permission` xizmati va Django Admin interfeysi yaratildi; ortiqcha boshqaruv API lari talabga ko'ra chiqarilmadi.*

| Metod | Endpoint | Tavsif |
| :--- | :--- | :--- |
| `GET` | `/api/v1/access/roles/` | Tizimdagi rollar (Talaba, O'qituvchi, Dekan va h.k.) |
| `GET` | `/api/v1/access/permissions/` | Barcha mavjud funksional huquqlar |

### 3.4. O'quv Davrlari, Guruhlar, Fanlar va Kurs Oqimlari (`academics` — TASK 07 & TASK 08 da ma'lumotlar poydevori yaratildi)

#### Akademik Modellar (`AcademicTerm`, `AcademicGroup`, `StudentGroupMembership`, `Subject`, `CourseOffering`, `CourseOfferingGroup`, `TeachingAssignment`, `CourseEnrollment`):
- `AcademicTerm`: `id` (UUID), `name`, `start_date`, `end_date`, `is_active`
- `AcademicGroup`: `id` (UUID), `code` (`"23E"`, `"N3C"`), `name`, `academic_term`, `is_active`
- `StudentGroupMembership`: `id` (UUID), `student`, `academic_group`, `enrollment_date`, `is_active`
- `Subject`: `id` (UUID), `code`, `name`, `credits` (ixtiyoriy), `is_active`
- `CourseOffering`: `id` (UUID), `subject`, `academic_term`, `code` (semestr ichida unikal, masalan `"CS101-A"`), `is_active`
- `CourseOfferingGroup`: `id` (UUID), `course_offering`, `academic_group` (semestrlari mos bo'lishi shart)
- `TeachingAssignment`: `id` (UUID), `course_offering`, `teacher`, `is_active`
- `CourseEnrollment`: `id` (UUID), `course_offering`, `student`, `status` (`active | dropped | completed`), `enrollment_date`, `is_active`
- *Eslatma: TASK 07 va TASK 08 talabiga binoan ochiq boshqaruv API lari hali chiqarilmadi; modellar Django Admin orqali boshqariladi.*

| Metod | Endpoint | Tavsif |
| :--- | :--- | :--- |
| `GET` | `/api/v1/academics/subjects/` | Fanlar katalogi ro'yxati |
| `GET` | `/api/v1/academics/groups/` | Akademik guruhlar ro'yxati |
| `GET` | `/api/v1/academics/terms/` | Akademik semestrlar / o'quv davrlari |
| `GET` | `/api/v1/academics/offerings/` | Semestr bo'yicha o'qitiladigan kurs oqimlari (`CourseOffering`) |

### 3.5. Dars Jadvali (`timetable` — TASK 09 da ma'lumotlar va konflikt-nazorat poydevori yaratildi)

#### Dars Jadvali Modellari (`Room`, `BellSchedule`, `BellSchedulePeriod`, `WeeklyLessonRule`, `WeeklyLessonGroup`, `WeeklyLessonTeacher`):
- `Room`: `id` (UUID), `code` (`"A-101"`), `name`, `building`, `capacity`, `is_active`
- `BellSchedule`: `id` (UUID), `name`, `academic_term` (ixtiyoriy), `is_active`
- `BellSchedulePeriod`: `id` (UUID), `bell_schedule`, `period_number` (`1..6+`), `start_time` (1-juftlik `08:00`), `end_time`
- `WeeklyLessonRule`: `id` (UUID), `course_offering`, `room`, `period`, `weekday` (`1=Monday .. 7=Sunday`), `start_time`, `end_time`, `is_active`
- `WeeklyLessonGroup`: `id` (UUID), `lesson_rule`, `academic_group`
- `WeeklyLessonTeacher`: `id` (UUID), `lesson_rule`, `teacher`
- *Eslatma: TASK 09 talabiga binoan dars jadvali REST API lari hali chiqarilmadi; modellar va to'qnashuvlar tekshiruvi Django Admin hamda ORM darajasida ishlaydi.*

| Metod | Endpoint | Tavsif |
| :--- | :--- | :--- |
| `GET` | `/api/v1/timetable/schedule/` | Talaba yoki guruh uchun dars jadvali |
| `POST` | `/api/v1/timetable/schedule/` | Jadvalga dars kiritish / o'zgartirish |

### 3.6. Davomat (`attendance` — TASK 11 da ma'lumotlar va RBAC xizmat poydevori yaratildi)

#### Davomat Modellari (`AttendanceSession`, `AttendanceRecord`):
- `AttendanceSession`: `id` (UUID), `lesson_rule`, `lesson_date` (`YYYY-MM-DD`), `status` (`open | closed | cancelled`), `opened_by`
- `AttendanceRecord`: `id` (UUID), `session`, `student`, `status` (`present | absent | late | excused`), `note` (ixtiyoriy), `marked_by`
- *Eslatma: TASK 11 talabiga binoan davomat REST API lari hali chiqarilmadi; modellar, RBAC xizmat qatlami (`can_teacher_mark_lesson_attendance`, `open_attendance_session`, `record_student_attendance`) va Django Admin interfeysi yaratildi.*

| Metod | Endpoint | Tavsif |
| :--- | :--- | :--- |
| `POST` | `/api/v1/attendance/check-in/` | Darsga qatnashganlikni belgilash |
| `GET` | `/api/v1/attendance/my-summary/` | Talabaning dars qoldirish statistikasi |
| `GET` | `/api/v1/attendance/groups/:id/` | Guruh bo'yicha davomat hisoboti |

### 3.7. Baholash va Kreditlar Tizimi (`grading` — TASK 13 & TASK 14 da poydevori va REST API lari yaratildi)

#### Baholash Modellari (`Assessment`, `GradeRecord`, `FinalGrade`):
- `Assessment`: `id` (UUID), `course_offering`, `title` (kurs oqimi ichida unikal), `assessment_type` (`assignment | quiz | midterm | final | project | lab | other`), `max_score` (`> 0`, sozlanuvchi), `due_date` (ixtiyoriy), `is_active`, `created_by`
- `GradeRecord`: `id` (UUID), `assessment`, `enrollment` (`CourseEnrollment`), `student`, `score` (`0 <= score <= assessment.max_score`), `feedback` (ixtiyoriy), `graded_by`
- `FinalGrade`: `id` (UUID), `course_offering`, `enrollment` (`OneToOneField` -> `CourseEnrollment`), `student`, `numeric_score` (`>= 0`, ixtiyoriy), `letter_grade` (ixtiyoriy), `credits_awarded` (ixtiyoriy, `<= subject.credits`), `note` (ixtiyoriy), `awarded_by`
- **RBAC va Xavfsizlik:** `grades.manage` (`SystemPermissions.GRADES_MANAGE`) ruxsati + o'qituvchining aynan shu `CourseOffering` ga biriktirilganligi (`can_teacher_manage_course_grades`, `CanManageCourseGradesPermission`); talabalar baholarni o'zgartira olmaydi.
- **Kutilayotgan Universitet Qoidalari (Pending University Requirements):** Universitetning rasmiy GPA hisoblash formulasi, o'tish ballari (passing thresholds) va nazorat og'irliklari (grading weights) universitet talablari tasdiqlangach qo'shiladi; hozircha kodda qotib qoldirilmagan (`gpa: null`).
- *Eslatma: TASK 14 doirasida 5 ta asosiy REST API endpoint (`POST /api/v1/grading/assessments/`, `GET /api/v1/grading/courses/{course_id}/grades/`, `PUT /api/v1/grading/assessments/{assessment_id}/grades/`, `PUT /api/v1/grading/courses/{course_id}/final-grades/`, `GET /api/v1/me/grades/`) to'liq ishga tushirildi (2.13–2.17 bo'limlarga qarang).*

| Metod | Endpoint | Tavsif |
| :--- | :--- | :--- |
| `GET` | `/api/v1/grading/gpa/` | Talabaning umumiy GPA ko'rsatkichi (universitet GPA qoidalari tasdiqlangach) |

### 3.8. E'lonlar va Bildirishnomalar (`announcements` & `notifications` — TASK 15, TASK 16 & TASK 17A)

#### E'lonlar Modellari (`Announcement`, `AnnouncementGroupTarget`, `AnnouncementStudentTarget`):
- `Announcement`: `id` (UUID), `department` (`Department`), `author`, `title`, `content`, `status` (`draft | published | archived`), `target_all_students`, `published_at`, `created_at`, `updated_at`
- `AnnouncementGroupTarget`: `id` (UUID), `announcement`, `academic_group` (dublikatlar bloklangan)
- `AnnouncementStudentTarget`: `id` (UUID), `announcement`, `student` (faqat `student`, dublikatlar bloklangan)
- **RBAC va Xavfsizlik:** `announcements.publish` (`SystemPermissions.ANNOUNCEMENTS_PUBLISH`) ruxsati + maqsadli bo'limda faol `DepartmentMembership` (`can_user_publish_for_department`, `CanPublishAnnouncementPermission`); talabalar e'lon chop eta olmaydi; yagona talaba lentasi (`get_unified_student_feed`) orqali barcha bo'limlardan kelgan e'lonlar bir joyda ko'rsatiladi (TASK 16 da 2.18–2.22 endpointlar ishga tushirildi).

#### Bildirishnomalar Modellari (`Device`, `Notification`, `NotificationReceipt` — TASK 17A & TASK 17B da yaratildi):
- `Device`: `id` (UUID), `user`, `fcm_token` (unikal, API/Admin/loglarda oshkor etilmaydi), `platform` (`android | ios`), `is_active`, `created_at`, `updated_at`
- `Notification`: `id` (UUID), `announcement` (`OneToOneField` -> `Announcement`, dublikatsiz), `title`, `message`, `created_at`
- `NotificationReceipt`: `id` (UUID), `notification`, `student` (`(notification, student)` unikal), `read_at` (nullable, mustaqil Read/Unread holati), `created_at`
- *Eslatma: TASK 17B da 5 ta bildirishnoma va qurilma REST API endpointlari (`2.23–2.27`) hamda e'lon chop etish bilan avtomatik integratsiya ishga tushirildi; Firebase FCM SDK orqali push yuborish keyingi bosqichga qoldirildi.*

#### Kelajakdagi Bildirishnoma Endpointlari (`notifications`):
| Metod | Endpoint | Tavsif | Kirish huquqi |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/me/notifications/read-all/` | Barcha o'qilmagan bildirishnomalarni o'qilgan deb belgilash | `IsAuthenticatedStudent` |

### 3.9. Tizim Auditi (`audit`)
| Metod | Endpoint | Tavsif |
| :--- | :--- | :--- |
| `GET` | `/api/v1/audit/logs/` | Muhim amallar tarixi (faqat Superadmin uchun) |
