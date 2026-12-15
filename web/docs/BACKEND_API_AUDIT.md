# ASYNEX Web Portal — Backend API Audit

**Sana:** 2026-12-15  
**Manba:** Haqiqiy Django kodi (`backend/config/urls.py`, `backend/apps/*/urls.py`, `views.py`, `serializers.py`, `permissions.py`, `services.py`) va `docs/API_CONTRACTS.md`, `docs/TEAM_API_HANDOFF.md`.  
**Staging URL:** `https://asynex-backend-staging.onrender.com/api/v1`

---

## 1. Autentifikatsiya va Sessiya Mexanizmi

- **Format:** `application/json`, `Authorization: Bearer <access_token>`
- **JWT Muddatlari (`config/settings/base.py`):**
  - `ACCESS_TOKEN_LIFETIME`: `15 daqiqa`
  - `REFRESH_TOKEN_LIFETIME`: `7 kun`
  - `ROTATE_REFRESH_TOKENS`: `True`
  - `BLACKLIST_AFTER_ROTATION`: `True` (har `/auth/refresh/` da yangi `refresh` qaytadi, eskisi qora ro'yxatga tushadi)
- **Rate Limiting:** `POST /api/v1/auth/login/` -> `5/min` (`429 Too Many Requests`).
- **Web Rol Aniqlash (`AuthenticatedUserSerializer`):**
  - `web_role`: `"admin" | "staff" | "teacher" | null`
  - Ustuvorlik: `student` -> `null`; `ADMIN` (`ADMIN_DEPARTMENT_CODES`) bo'limidagi faol a'zo -> `"admin"`; `staff` -> `"staff"`; `teacher` -> `"teacher"`.
  - `memberships`: `[{ department_id, department_code, department_name }]` (faqat faol `DepartmentMembership` va faol `Department`).

---

## 2. Mavjud HTTP Endpointlar (28 ta)

### 2.1. Tizim va Auth
| Metod | Endpoint | Ruxsat | Request | Response |
|---|---|---|---|---|
| `GET` | `/api/v1/health/` | `AllowAny` | — | `{"status":"ok","service":"asynex-api","version":"v1"}` |
| `POST` | `/api/v1/auth/login/` | `AllowAny` (`5/min`) | `{"login_id","password"}` | `{"access","refresh","user":{...AuthUser}}` |
| `POST` | `/api/v1/auth/refresh/` | `AllowAny` | `{"refresh"}` | `{"access","refresh"}` |
| `POST` | `/api/v1/auth/logout/` | `IsAuthenticated` | `{"refresh"}` | `{"status":"logged_out","message":"..."}` |
| `GET` | `/api/v1/auth/me/` | `IsAuthenticated` | — | `AuthUser` (`id, login_id, email, first_name, last_name, user_type, web_role, memberships, is_active, is_staff, last_login, created_at`) |

### 2.2. IT Staff — Talabalar Boshqaruvi
| Metod | Endpoint | Ruxsat | Request | Response |
|---|---|---|---|---|
| `POST` | `/api/v1/accounts/students/provision/` | `IsAuthenticated` + `IsITStaffGroupMember` | `{"login_id","first_name?","last_name?","email?"}` | `201`: `{"user_id","login_id","first_name","last_name","email","user_type","is_active":false,"activation_code","expires_at"}` |
| `POST` | `/api/v1/accounts/students/reissue-activation/` | `IsAuthenticated` + `IsITStaffGroupMember` | `{"login_id"}` | `200`: `provision` formati (`404` topilmasa, `400` faol bo'lsa) |
| `POST` | `/api/v1/accounts/students/activate/` | `AllowAny` | `{"login_id","activation_code","new_password"}` | `200`: `{"status":"activated","message","login_id","is_active":true}` |

### 2.3. O'qituvchi — Davomat (`attendance.mark` + biriktirilgan dars)
| Metod | Endpoint | Request / Params | Response |
|---|---|---|---|
| `POST` | `/api/v1/attendance/sessions/` | `{"lesson_rule","lesson_date":"YYYY-MM-DD"}` | `201`: `AttendanceSession` |
| `GET` | `/api/v1/attendance/sessions/{id}/roster/` | — | `200`: `{"session","count","roster":[...]}` |
| `PUT` | `/api/v1/attendance/sessions/{id}/records/` | `{"records":[{"student","status":"P|A|E|L","note?"}]}` | `200`: `{"session_id","lesson_date","updated_count","records":[...]}` |

### 2.4. O'qituvchi — Baholash (`grades.manage` + biriktirilgan kurs)
| Metod | Endpoint | Request / Params | Response |
|---|---|---|---|
| `POST` | `/api/v1/grading/assessments/` | `{"course_offering","title","assessment_type","max_score","due_date?"}` | `201`: `Assessment` |
| `GET` | `/api/v1/grading/courses/{course_id}/grades/` | — | `200`: `{"course_offering","assessments_count","assessments","students_count","students"}` |
| `PUT` | `/api/v1/grading/assessments/{assessment_id}/grades/` | `{"grades":[{"student"|"enrollment","score","feedback?"}]}` | `200`: `{"assessment_id",...,"updated_count","grades"}` |
| `PUT` | `/api/v1/grading/courses/{course_id}/final-grades/` | `{"final_grades":[{"student"|"enrollment","numeric_score?","letter_grade?","credits_awarded?","note?"}]}` | `200`: `{"course_offering_id",...,"updated_count","final_grades"}` |

### 2.5. Staff — E'lonlar (`announcements.publish` + faol `DepartmentMembership`)
| Metod | Endpoint | Request | Response |
|---|---|---|---|
| `POST` | `/api/v1/announcements/` | `{"department","title","content","target_all_students?","academic_groups?","students?"}` | `201`: `AnnouncementManagement` (`status:"draft"`) |
| `POST` | `/api/v1/announcements/{id}/publish/` | — | `200`: `AnnouncementManagement` (`status:"published"`) + avtomatik in-app & FCM push |
| `POST` | `/api/v1/announcements/{id}/archive/` | — | `200`: `AnnouncementManagement` (`status:"archived"`) |

### 2.6. Talaba Self-Service (`/api/v1/me/...` — Web portalga kirmaydi)
- `GET /api/v1/me/timetable/?date=YYYY-MM-DD`, `GET /api/v1/me/attendance/`, `GET /api/v1/me/grades/`, `GET /api/v1/me/announcements/`, `GET /api/v1/me/announcements/{id}/`, `GET /api/v1/me/notifications/`, `GET /api/v1/me/notifications/unread-count/`, `PATCH /api/v1/me/notifications/{id}/read/`, `POST /api/v1/me/devices/`, `DELETE /api/v1/me/devices/{id}/`.

---

## 3. Xatolik Formatlari (DRF)
- Validatsiya (`400`): `{"field": ["error"]}` yoki `{"detail": "..."}`
- Auth (`401`): `{"detail": "..."}`
- Ruxsat (`403`): `{"detail": "..."}`
- Topilmadi (`404`): `{"detail": "..."}`
- Rate limit (`429`): `{"detail": "Request was throttled..."}`

---

## 4. Yetishmayotgan Backend Endpointlari (Web Uchun To'siqlar)
1. **O'qituvchi ro'yxatlari (P0):** `GET /api/v1/me/teaching-lessons/` va `GET /api/v1/me/courses/` yo'q (UUID larni olish uchun zarur).
2. **E'lonlar ro'yxati/tahrirlash (P0):** `GET /api/v1/announcements/` va `PATCH /api/v1/announcements/{id}/` yo'q.
3. **Ma'lumotnomalar (P0/P1):** `GET` users, students, departments, academic terms, academic groups, roles/permissions endpointlari yo'q.
4. **Davomat sessiyasini yopish (P1):** `POST/PATCH /api/v1/attendance/sessions/{id}/close/` yo'q.
5. **Admin CRUD va Statistika (P2):** Dashboard statistikasi, foydalanuvchi/bo'lim/rol boshqaruvi CRUD endpointlari yo'q.
