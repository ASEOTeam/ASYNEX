# ASYNEX Backend Architecture

Ushbu hujjat ASYNEX platformasining backend tizim arxitekturasi, modullararo munosabatlar va qabul qilingan muhandislik qarorlarini tavsiflaydi.

---

## 1. Arxitektura Turi: Modular Monolith

ASYNEX bitta universitetni boshqarish platformasi bo'lib, uning asosi sifatida **Modular Monolith** tanlangan. 

### Nima uchun Modular Monolith?
1. **Mikroxizmatlarga nisbatan soddalik:** Alohida serverlar, tarmoq kechikishlari (network latency) va murakkab taqsimlangan tranzaksiyalarsiz ishlaydi.
2. **Kengayuvchanlik (Modularity):** Har bir biznes sohasi (`accounts`, `academics`, `attendance`, `grading` va h.k.) alohida Django ilovasi sifatida ajratilgan. Har bir ilovaning o'z modellari, serializerlari, ko'rinishlari (views) va URL lari mavjud.
3. **Kelajakda ajratish osonligi:** Agar biron modul (masalan, `attendance` yoki `notifications`) alohida xizmatga muhtoj bo'lsa, chegaralari aniq belgilangani sababli uni osonlikcha microservice ga aylantirish mumkin.

---

## 2. Loyiha Strukturasi va Modullar Chegarasi

```text
backend/
├── config/                 # Tizimning "yuragi" (Global konfiguratsiya)
│   ├── settings/           # Muhit bo'yicha ajratilgan sozlamalar
│   ├── urls.py             # Global marshrutlar tarqatuvchisi (/api/v1/)
│   ├── wsgi.py             # Render / Gunicorn uchun kirish nuqtasi
│   └── asgi.py             # Asinxron xizmatlar (WebSockets/Channels) uchun
│
└── apps/                   # Biznes-mantiq ilovalari (Modules)
    ├── core/               # Barcha ilovalar uchun umumiy utilitalar, health check
    ├── accounts/           # Foydalanuvchilar, rollar, profillar (Task 02)
    ├── organization/       # Universitet tuzilmasi: fakultetlar, kafedralar, xonalar
    ├── access_control/     # Ruxsatlar va RBAC (Role-Based Access Control)
    ├── academics/          # O'quv rejalari, fanlar, semestrlar
    ├── timetable/          # Dars jadvali va xonalar taqsimoti
    ├── attendance/         # Talabalar davomati
    ├── grading/            # Baholash tizimi, oraliq/yakuniy nazoratlar, GPA
    ├── announcements/      # Universitet bo'ylab e'lonlar va xabarlar
    ├── notifications/      # Bildirishnomalar (Push, Email, SMS)
    └── audit/              # Tizim xavfsizlik va harakatlar jurnali (Audit log)
```

### Modullararo Bog'lanish Qoidalari:
- Modullar bir-biri bilan to'g'ridan-to'g'ri xom SQL orqali bog'lanmaydi; ular faqat Django ORM yoki xizmat qatlamlari (service layer / API) orqali muloqot qiladi.
- Umumiy modellar (masalan, `TimeStampedModel`, umumiy pagination va response shablonlari) `apps.core` ichida joylashadi.

---

## 3. Ma'lumotlar Bazasi Strategiyasi

```
+--------------------------------------------------------------+
|                         DATABASE_URL                         |
+--------------------------------------------------------------+
                               |
         +---------------------+---------------------+
         |                                           |
         v                                           v
[Lokal Dasturlash]                        [Staging & Production]
SQLite (db.sqlite3)                       Neon Serverless PostgreSQL
- Oflayn ishlaydi                         - Bulutli, avtomatik masshtablanadi
- Fayl asosida                            - SSL talab etiladi (sslmode=require)
- Tezkor boshlash uchun                   - Connection pooling (CONN_MAX_AGE = 600)
```

1. **Neon PostgreSQL (Development & Production Branches — TASK 17B.1):** Ulanish `psycopg` (v3) drayveri va `DATABASE_URL` orqali amalga oshiriladi. Lokal dasturlash uchun Neon `development` branch ishlatiladi (`production` branch dan alohida).
2. **SQLite Fallback:** Agar `DATABASE_URL` belgilanmagan bo'lsa, lokal dasturlashda `sqlite:///db.sqlite3` avtomatik tanlanadi. Mavjud `db.sqlite3` fayli saqlanib qoladi.
3. **Tranzaksiyalar, Sog'liqni Tekshirish va SSL Xavfsizligi:** Neon PostgreSQL ga ulanishda `OPTIONS['sslmode'] = 'require'` (standart), `CONN_MAX_AGE = 600` hamda `CONN_HEALTH_CHECKS = True` (Neon serverless uyqudan uyg'onganda uzilgan ulanishlarni avtomatik yangilash uchun) yoqilgan. Avtomatlashtirilgan testlar alohida izolyatsiya qilingan `test_<dbname>` bazasida ishlaydi.

---

## 4. Konfiguratsiya va Muhit Boshqaruvi (Settings Management)

Sozlamalar `django-environ` yordamida o'qiladi va quyidagicha ierarxiyaga ega:

- **`config.settings.base`:** Barcha muhitlar uchun umumiy:
  - `INSTALLED_APPS` (Django, Third-party: DRF, CORS; Local apps)
  - `MIDDLEWARE`
  - `REST_FRAMEWORK` sozlamalari
  - `LOGGING` sozlamalari
  - `TIME_ZONE = 'Asia/Tashkent'`
- **`config.settings.development`:**
  - `DEBUG = True`
  - `ALLOWED_HOSTS = ['*']`
  - `CORS_ALLOW_ALL_ORIGINS = True` (React Vite va Flutter ilovalari bilan qulay integratsiya)
- **`config.settings.production`:**
  - `DEBUG = False`
  - Qat'iy `ALLOWED_HOSTS` va `CORS_ALLOWED_ORIGINS`
  - `SECURE_SSL_REDIRECT = True`
  - `SESSION_COOKIE_SECURE = True`, `CSRF_COOKIE_SECURE = True`
  - `WhiteNoise` orqali statik fayllarni siqish va xeshlar bilan keshga saqlash

---

## 5. API Dizayn Tamoyillari

1. **Versiyalash:** Barcha API yo'llari `/api/v1/` bilan boshlanadi.
2. **Format:** Ma'lumotlar almashinuvi to'liq JSON formatida kechadi.
3. **Autentifikatsiya:** Tizim himoyalangan API larda Token/JWT (kelgusi bosqichda) orqali ishlaydi. Ommaviy xizmatlar (`/health/`) ochiq (`AllowAny`).
4. **Loglar:** Barcha xatolar va so'rovlar standart konsol logeriga chiqariladi.

---

## 6. Foydalanuvchilar Tizimi va Custom User Modeli (`apps.accounts`)

ASYNEX tizimida barcha foydalanuvchi toifalari yagona **`accounts.User`** modeli (`db_table = "accounts_users"`) orqali boshqariladi (`AUTH_USER_MODEL = 'accounts.User'`).

### Asosiy Arxitektura Qarorlari:
1. **UUID Primary Key (`id`):** Ketma-ket sonlar (`1, 2, 3...`) o'rniga `UUIDv4` ishlatiladi. Bu ID larni taxmin qilish (enumeration attack) xavfini yo'qotadi va kelajakda ma'lumotlarni birlashtirishni osonlashtiradi.
2. **Institutsional Login ID (`login_id`):** Universitetda har bir talaba, o'qituvchi va xodimga unikal institutsional ID beriladi (`USERNAME_FIELD = 'login_id'`). Elektron pochta (`email`) ixtiyoriy (`null=True, blank=True`).
3. **Yagona Model — Uch Toifa (`user_type`):**
   - `student` — Talaba
   - `teacher` — O'qituvchi
   - `staff` — Ma'muriy xodim
4. **Parol Xavfsizligi:** Parollar hech qachon ochiq matnda saqlanmaydi; Django ning `PBKDF2-SHA256` algoritmi va tuzlash (salting) mexanizmi orqali xeshlanadi.
5. **RBAC Tayyorgarligi va `user_type` Chegarasi:**
   - `user_type` faqat akkountning institutsional toifasini bildiradi, u **ruxsat (permission) bermaydi**.
   - To'liq RBAC (`apps.access_control`) moduli bitgunga qadar, talaba akkountlarini ochish huquqi cheklangan `IT_Staff` Django guruhi (`IsITStaffGroupMember`) orqali nazorat qilinadi.

---

## 7. Talaba Akkountini Xavfsiz Aktivatsiya Qilish Oqimi (TASK 03)

SMS yoki Email xizmatlariga bog'lanib qolmaslik uchun bir martalik **shaxsiy aktivatsiya kodi** mexanizmi joriy etilgan (`accounts.ActivationCode`, `db_table = "accounts_activation_codes"`):

1. **Provisioning (`POST /api/v1/accounts/students/provision/`):**
   - Faqat `IT_Staff` guruhiga mansub IT xodimi yangi talaba uchun `is_active=False` va yaroqsiz parolli (`unusable_password`) akkount yaratadi.
   - Tizim `secrets` (CSPRNG) moduli orqali 10 belgili tasodifiy kod yaratadi, uni `make_password()` (`PBKDF2-SHA256`) yordamida xeshlab bazaga yozadi va ochiq kodni faqat bir marta IT xodimiga qaytaradi.
2. **Activation (`POST /api/v1/accounts/students/activate/`):**
   - Talaba `login_id`, `activation_code` va `new_password` yuboradi.
   - `transaction.atomic()` va `select_for_update()` yordamida qatorlar bloklanadi (parallel ikki marta aktivatsiya qilishning oldi olinadi).
   - Kod muddati (`expires_at`), urinishlar soni (`failed_attempts < max_attempts`) va parol mustahkamligi (`validate_password`) tekshiriladi.
   - Muvaffaqiyatli bo'lsa, talaba `is_active=True` holatiga o'tadi va kod bir umrga bekor qilinadi (`is_used=True`, `is_invalidated=True`).

---

## 8. JWT Autentifikatsiya va Sessiya Xavfsizligi (TASK 04)

ASYNEX REST API `djangorestframework-simplejwt` asosida **stateless JWT + Refresh Token Blacklisting** modelidan foydalanadi:

1. **Kirish (`POST /api/v1/auth/login/`):**
   - Foydalanuvchi `login_id` va `password` yuboradi.
   - Nofaol (`is_active=False`) akkountlar va noto'g'ri parollar `HTTP 401 Unauthorized` bilan rad etiladi.
   - Brute-force hujumlaridan himoyalash uchun `LoginRateThrottle` (`LOGIN_THROTTLE_RATE`, standart `5/min`) qo'llanilgan (`HTTP 429 Too Many Requests`).
2. **Token Muddatlari (Environment orqali boshqariladi):**
   - `ACCESS_TOKEN_LIFETIME`: qisqa muddatli (standart `15` daqiqa, `JWT_ACCESS_TOKEN_LIFETIME_MINUTES`).
   - `REFRESH_TOKEN_LIFETIME`: uzoqroq muddatli (standart `7` kun, `JWT_REFRESH_TOKEN_LIFETIME_DAYS`).
3. **Refresh Rotation va Blacklist (`POST /api/v1/auth/refresh/` & `POST /api/v1/auth/logout/`):**
   - `ROTATE_REFRESH_TOKENS = True` va `BLACKLIST_AFTER_ROTATION = True`: har safar token yangilanganda eski `refresh` token darhol qora ro'yxatga (`token_blacklist`) tushadi.
   - Foydalanuvchi tizimdan chiqqanda (`logout`), uning `refresh` tokeni bazadagi `BlacklistedToken` jadvaliga qo'shiladi va undan qayta foydalanib bo'lmaydi.
4. **Autentifikatsiya va RBAC Ajratilishi:**
   - JWT autentifikatsiya faqat **"Foydalanuvchi kim?"** (`request.user`) savoliga javob beradi.
   - **"Foydalanuvchi nima qila oladi?"** (Authorization/Permissions) esa alohida Permission klasslari va kelgusi `apps.access_control` moduli orqali boshqariladi.

---

## 9. Tashkiliy Tuzilma va Bo'limlar (`apps.organization` — TASK 05)

Universitetning ma'muriy va akademik bo'linmalari hamda xodimlarning ularga biriktirilishi `apps.organization` moduli orqali boshqariladi:

1. **`Department` (`db_table = "organization_departments"`):**
   - `id` (`UUID` primary key), unikal me'yorlashtirilgan `code` (masalan: `IT`, `HR`, `ACADEMIC`, `CS`), `name`, `is_active`, `created_at` va `updated_at`.
2. **`DepartmentMembership` (`db_table = "organization_department_memberships"`):**
   - `User` va `Department` o'rtasidagi explicit bog'lovchi model (`user`, `department`, `is_active`, `created_at`, `updated_at`).
   - **Ko'p bo'limga a'zolik:** Bitta xodim yoki o'qituvchi bir vaqtning o'zida bir nechta bo'limga (masalan, ham kafedraga, ham dekanatga) faol a'zo bo'la oladi.
   - **Takroriy faol a'zolikdan himoya (`UniqueConstraint`):** `condition=Q(is_active=True)` sharti orqali bitta foydalanuvchi bitta bo'limga bir vaqtda ikki marta faol (`is_active=True`) a'zo qilinishi ma'lumotlar bazasi va model darajasida taqiqlangan, lekin tarixiy nofaol (`is_active=False`) yozuvlar saqlanib qoladi.
   - **Xavfsizlik (`IsActiveDepartmentMember`):** Foydalanuvchining bo'limdagi huquqi faqat `user.is_active`, `membership.is_active` va `department.is_active` uchalasi ham `True` bo'lgandagina amal qiladi. To'liq RBAC bitmaguncha bo'limlarni cheklovsiz o'zgartiruvchi ochiq API lar chiqarilmagan.

---

## 10. Rolga Asoslangan Ruxsatlar Tizimi — RBAC (`apps.access_control` — TASK 06)

`apps.access_control` moduli universitet miqyosidagi (Global) va bo'lim/kafedra doirasidagi (Department-Scoped) ruxsatlarni markazlashgan holda boshqaradi.

### 10.1. Modellar
1. **`Permission` (`access_control_permissions`):** Tizimdagi atomik amallar (`accounts.provision_student`, `timetable.manage`, `attendance.mark`, `grades.manage`, `announcements.publish`).
2. **`Role` (`access_control_roles`):** Funksional rollar (`code`, `name`, `scope`: `any` / `global` / `department`, `is_active`).
3. **`RolePermission` (`access_control_role_permissions`):** Rollarga ruxsatlarni dinamik ulash va uzish jadvali.
4. **`RoleAssignment` (`access_control_role_assignments`):** Foydalanuvchiga rolni global (`department=None`) yoki muayyan bo'lim doirasida (`department=<Department>`) biriktirish va bekor qilish (`revoke()` -> `is_active=False, revoked_at=now`).

### 10.2. Markazlashgan Tekshiruv (`user_has_permission`)
`apps.access_control.services.user_has_permission(user, permission_code, department=None)` quyidagi 6 qatlamli xavfsizlikni tekshiradi:
1. Foydalanuvchi tizimga kirgan va `user.is_active == True` bo'lishi shart.
2. Agar `department` berilgan bo'lsa, u bo'lim mavjud va `department.is_active == True` bo'lishi shart.
3. Global rol (`department=None`) faol bo'lsa, ruxsat universitet bo'ylab amal qiladi.
4. Bo'lim doirasidagi rol (`department=target_dept`) faqat o'sha bo'lim uchun ishlaydi (boshqa bo'limlardan to'liq izolyatsiya qilingan) hamda foydalanuvchi shu bo'limda faol `DepartmentMembership` (`is_active=True`) ga ega bo'lishi talab etiladi.
5. `Role.is_active == True` va `Permission.is_active == True` bo'lishi shart.

### 10.3. `IT_Staff` Guruhidan RBAC ga Kelgusi O'tish Rejasi (Future Migration Plan)
- Hozirda `POST /api/v1/accounts/students/provision/` endpointi TASK 03 da kiritilgan `IsITStaffGroupMember` (`IT_Staff` Django guruhi) bilan ishlamoqda va orqaga moslik (backward compatibility) uchun o'zgartirilmadi.
- Keyingi bosqichda `IsITStaffGroupMember` markazlashgan `HasRBACPermission` (`required_permission = "accounts.provision_student"`) bilan almashtiriladi va IT bo'limi xodimlariga `IT_PROVISIONER` roli biriktiriladi.

---

## 11. Akademik Tizim Poydevori va Kurs O'qitish (`apps.academics` — TASK 07 & TASK 08)

Universitetning o'quv davrlari, guruhlari, talabalarning guruhlarga a'zoligi, fanlar katalogi, kurs o'qitilishi (Course Offerings) va o'qituvchilar biriktiruvi `apps.academics` modulida joylashgan:

### 11.1. TASK 07 — Bazaviy Akademik Modellar
1. **`AcademicTerm` (`academics_terms`):**
   - Akademik semestr yoki o'quv davri (`name`, `start_date`, `end_date`, `is_active`).
   - `CheckConstraint(condition=Q(end_date__gt=F("start_date")))` va model `clean()` metodi orqali tugash sanasi boshlanish sanasidan keyin bo'lishi qat'iy tekshiriladi.
2. **`AcademicGroup` (`academics_groups`):**
   - O'quv yoki til guruhlari (masalan: `23E`, `N3C`), unikal `code`, `name`, `academic_term` (`PROTECT`) va `is_active`.
3. **`StudentGroupMembership` (`academics_student_group_memberships`):**
   - Talabani (`student`) akademik guruhga (`academic_group`) `enrollment_date` va `is_active` bilan biriktiradi.
   - **Talaba ekanligini tekshirish:** Faqat `student.user_type == 'student'` bo'lgan foydalanuvchilargina guruhga talaba sifatida qo'shila oladi.
   - **Ko'p guruhlilik va Tarix:** Talaba bir vaqtning o'zida bir nechta guruhda (masalan, mutaxassislik guruhi `23E` va yapon tili guruhi `N3C`) o'qishi mumkin; guruh o'zgarganda eski a'zolik `is_active=False` qilinib tarixda saqlanadi, bir guruhga ikki marta faol yozilish esa `UniqueConstraint` bilan bloklanadi.
4. **`Subject` (`academics_subjects`):**
   - Fanlar katalogi (`code`, `name`, ixtiyoriy `credits`, `is_active`).

### 11.2. TASK 08 — Kurs O'qitilishi va Biriktiruvlar (`CourseOffering`, `CourseOfferingGroup`, `TeachingAssignment`, `CourseEnrollment`)
1. **`CourseOffering` (`academics_course_offerings`):**
   - Muayyan `Subject` (fan) ning aniq bir `AcademicTerm` (semestr) dagi o'qitilish oqimi (`code`, `is_active`).
   - Bitta fan bir semestrda bir nechta oqimga (`CS101-A`, `CS101-B`) ega bo'lishi mumkin; `UniqueConstraint(fields=["academic_term", "code"])` semestr doirasida kod noyobligini ta'minlaydi.
2. **`CourseOfferingGroup` (`academics_course_offering_groups`):**
   - `CourseOffering` va `AcademicGroup` o'rtasidagi ko'prik jadval. Bir dars oqimiga bir nechta guruh (masalan, umumiy ma'ruzada `23E` va `23F`) qatnashishini qo'llab-quvvatlaydi.
   - Guruhning `academic_term` maydoni kursning `academic_term` maydoni bilan bir xil bo'lishini tekshiradi va dublikat biriktiruvlarni bloklaydi.
3. **`TeachingAssignment` (`academics_teaching_assignments`):**
   - O'qituvchini (`teacher`) `CourseOffering` ga biriktiradi (`is_active`). Bir kursga bir nechta o'qituvchi (ma'ruzachi + amaliyotchi) biriktirilishi mumkin.
   - Faqat `user_type == 'teacher'` va faol (`user.is_active == True`) foydalanuvchilargina faol biriktiruv olishi mumkin; shartli `UniqueConstraint` dublikat faol biriktiruvni bloklaydi.
4. **`CourseEnrollment` (`academics_course_enrollments`):**
   - Talabani (`student`) `CourseOffering` ga individual yozadi (`status`: `active | dropped | completed`, `enrollment_date`, `is_active`).
   - Guruh kursga biriktirilganda guruh a'zolari avtomatik ravishda kursga yozilmaydi (har bir talaba individual nazorat qilinadi), dublikat faol yozilish bloklanadi va `dropped`/`completed` tarixi saqlanadi.

### 11.3. `AcademicGroup.code` Semestr Doirasidagi Noyobligi (TASK 08A)
- **Muammo va yechim:** TASK 07 da `AcademicGroup.code` global miqyosda `unique=True` qilib belgilangan edi. Biroq `CourseOfferingGroup` kursi va guruhning `academic_term` semestri mos kelishini (`course_offering.academic_term == academic_group.academic_term`) talab qiladi.
- **TASK 08A o'zgarishi:** `AcademicGroup.code` ustunidan global `unique=True` olib tashlandi va o'rniga `UniqueConstraint(fields=["academic_term", "code"], name="unique_academic_group_code_per_term")` hamda model [`clean()`](file:///d:/ASYNEX/backend/apps/academics/models.py#L140-L162) tekshiruvi o'rnatildi.
- **Natija:** Endi bir xil guruh kodi (masalan, `23E` yoki `N3C`) turli semestrlarda (`Fall 2026`, `Spring 2027`) xatosiz yaratilishi mumkin, lekin ayni bir semestr ichida takroriy kod kiritilishi ham Python, ham ma'lumotlar bazasi darajasida qat'iy bloklanadi. `0003` migratsiyasida mavjud guruh kodlarini xavfsiz normallashtiruvchi (`RunPython`) qadam qo'shildi.

---

## 12. Dars Jadvali Poydevori va Talaba Jadvali API (`apps.timetable` — TASK 09 & TASK 10)

Universitetning o'quv xonalari, qo'ng'iroqlar jadvali (Bell Schedule), haftalik takrorlanuvchi dars qoidalari va talabaning kunlik dars jadvali API si `apps.timetable` modulida joylashgan:

1. **`Room` (`timetable_rooms`):**
   - O'quv xonasi yoki laboratoriya (`code`, `name`, `building`, `capacity > 0`, `is_active`).
2. **`BellSchedule` (`timetable_bell_schedules`) va `BellSchedulePeriod` (`timetable_bell_schedule_periods`):**
   - Dars vaqtlari kod ichida qotib qolmagan (hardcoded emas) — ma'lumotlar bazasida sozlanadi.
   - `BellSchedule.create_default_schedule(...)` yordamchi metodi birinchi darsni `08:00` da boshlab, standart `6` ta juftlik (period) yaratib beradi, shu bilan birga `period_number >= 1` bo'lgani uchun 7, 8 va undan ko'p dars juftliklarini ham hech qanday cheklovsiz qo'llab-quvvatlaydi.
   - Bir `BellSchedule` ichidagi juftliklar vaqti ustma-ust tushmasligi (`start_time < end_time` va o'zaro kesishmasligi) tekshiriladi.
3. **`WeeklyLessonRule` (`timetable_weekly_lesson_rules`), `WeeklyLessonGroup` va `WeeklyLessonTeacher`:**
   - Haftalik darsni `CourseOffering`, `Room`, `BellSchedulePeriod` va hafta kuni (`weekday = 1..7`) bilan bog'laydi.
   - Bitta darsda bir nechta akademik guruh (`WeeklyLessonGroup`) va bir nechta o'qituvchi (`WeeklyLessonTeacher`) qatnashishini qo'llab-quvvatlaydi.
4. **Dars To'qnashuvlarini (Conflicts) Oldini Olish Mexanizmi:**
   - Ayni bir `AcademicTerm` (semestr) va ayni `weekday` (hafta kuni) da vaqt oralig'i kesishuvchi (`existing.start_time < new.end_time` va `existing.end_time > new.start_time`) faol darslar uchun:
     - **Xona to'qnashuvi (Room conflict):** Bitta xonaga bir vaqtda ikkita dars qo'yish bloklanadi.
     - **O'qituvchi to'qnashuvi (Teacher conflict):** Bitta o'qituvchini bir vaqtda ikkita darsga biriktirish bloklanadi.
     - **Guruh to'qnashuvi (Group conflict):** Bitta akademik guruhni bir vaqtda ikkita darsga qo'yish bloklanadi.
5. **Talaba Dars Jadvali Read-Only REST API (`GET /api/v1/me/timetable/?date=YYYY-MM-DD` — TASK 10):**
   - **Xavfsizlik (`IsAuthenticated` + `IsAuthenticatedStudent`):** Talaba faqat JWT tokenidan (`request.user`) aniqlanadi; boshqa talabaning ID sini query parametrda (`student_id`, `user_id` va h.k.) berish `403 Forbidden` bilan rad etiladi.
   - **Biznes mantiq:** So'ralgan `date` (`YYYY-MM-DD`) asosida hafta kuni (`weekday`) hisoblanadi, talabaning faol `StudentGroupMembership` guruhlari hamda shu sanani qamrab oluvchi faol `AcademicTerm` tekshiriladi. Guruh darslari uchun `CourseEnrollment` talab etilmaydi.
   - **Samaradorlik (N+1 siz):** `select_related` va `prefetch_related` (`Prefetch`) hamda `.distinct()` yordamida ko'p guruhli umumiy darslar takrorlanmasdan doimiy 3 ta SQL so'rovi bilan olinadi.

---

## 13. Davomat Tizimi Poydevori va REST API (`apps.attendance` — TASK 11 & TASK 12)

Talabalar davomatini sessiyalar va yozuvlar asosida boshqarish hamda davomat REST API lari `apps.attendance` modulida joylashgan:

1. **`AttendanceSession` (`attendance_sessions`):**
   - Haftalik dars qoidasining (`WeeklyLessonRule`) muayyan kalendar sanadagi (`lesson_date`) haqiqiy o'tilgan dars sessiyasi (`status`: `open | closed | cancelled`, `opened_by`).
   - **Validatsiya:** `lesson_date` sanasi kursning `AcademicTerm` (`start_date <= lesson_date <= end_date`) oralig'ida bo'lishi va sananing hafta kuni `lesson_rule.weekday` bilan mos kelishi shart; `(lesson_rule, lesson_date)` bo'yicha dublikat sessiyalar bloklanadi.
   - **Ko'p guruhli ro'yxat (`get_eligible_roster()`):** Darsga biriktirilgan barcha faol guruhlardagi talabalarni `.distinct()` orqali takrorlanishlarsiz qaytaradi. Dars sessiyasi ochilganda belgilanmagan talabalar avtomatik `"absent"` qilinmaydi.
2. **`AttendanceRecord` (`attendance_records`):**
   - Har bir talaba uchun sessiya davomati (`status`: `present | absent | late | excused`, ixtiyoriy `note`, `marked_by`).
   - **Validatsiya va Tarix:** Bir sessiyada bitta talaba uchun faqat bitta yozuvga ruxsat beriladi (`unique_student_attendance_per_session`), talaba darsga biriktirilgan guruhlardan birining a'zosi bo'lishi tekshiriladi va keyinchalik talaba guruhdan chiqsa ham (`is_active=False`), uning tarixiy davomat yozuvlari saqlab qolinadi.
3. **RBAC va Xavfsizlik Integratsiyasi (`apps.attendance.services` & `permissions`):**
   - `can_teacher_mark_lesson_attendance` xizmati va `CanMarkAttendancePermission` klassi faqat `attendance.mark` RBAC ruxsatiga ega hamda aynan shu dars (`WeeklyLessonTeacher`) yoki kurs oqimiga (`TeachingAssignment`) biriktirilgan faol o'qituvchilargagina davomat belgilash huquqini beradi.
4. **Davomat REST API Endpointlari (`apps.attendance.views` — TASK 12):**
   - `POST /api/v1/attendance/sessions/`: Vakolatli o'qituvchi dars va sana uchun yangi sessiya ochadi.
   - `GET /api/v1/attendance/sessions/{id}/roster/`: Sessiyaga tegishli talabalar ro'yxati va ularning joriy davomat holatini qaytaradi (belgilanmagan talabalar `status: null` bo'lib qoladi).
   - `PUT /api/v1/attendance/sessions/{id}/records/`: `transaction.atomic()` ichida `P` (`present`), `A` (`absent`), `E` (`excused`), `L` (`late`) kodlari bilan davomatni kiritadi yoki yangilaydi; yopilgan (`closed`) yoki bekor qilingan (`cancelled`) sessiyalarni o'zgartirishni bloklaydi.
   - `GET /api/v1/me/attendance/`: Talaba faqat o'zining davomat tarixini (`date`, `date_from`/`start_date`, `date_to`/`end_date` filtrlari bilan) ko'radi.

---

## 14. Baholash va Kreditlar Poydevori hamda REST API (`apps.grading` — TASK 13 & TASK 14)

Akademik baholar, nazorat ishlari (assessments), yakuniy kurs natijalari (`FinalGrade`) va ularning REST API lari `apps.grading` modulida joylashgan:

1. **`Assessment` (`grading_assessments`):**
   - Kurs oqimi (`CourseOffering`) doirasidagi baholash tadbiri (`assignment`, `quiz`, `midterm`, `final`, `project`, `lab`, `other`).
   - Har bir kursda bir nechta nazorat turi bo'lishini va har birining maksimal bali (`max_score > 0`) moslashuvchan sozlanishini qo'llab-quvvatlaydi.
   - Bir `CourseOffering` ichida nazorat nomi (`title`) takrorlanmasligi (`unique_assessment_title_per_course_offering`) hamda mavjud talaba bahosidan pastroq `max_score` ga tushirilmasligi nazorat qilinadi.
2. **`GradeRecord` (`grading_grade_records`):**
   - Talabaning muayyan `Assessment` bo'yicha olgan bali (`0 <= score <= assessment.max_score`), izohi (`feedback`) va baholagan o'qituvchi (`graded_by`).
   - Ham `Assessment` (va uning `CourseOffering` i), ham `CourseEnrollment` va `student` bilan bog'langan.
   - **Dublikatsiz tahrirlash va tarixni saqlash:** `(assessment, enrollment)` va `(assessment, student)` juftliklari unikal bo'lib, `record_or_update_assessment_grade` xizmati bahoni dublikat yozuv yaratmasdan joyida (`in-place`) yangilaydi. Talaba kursni tugatganda (`completed`) yoki tark etganda (`dropped`) ham oldingi baholar tarixi o'chib ketmaydi (`on_delete=models.PROTECT`).
3. **`FinalGrade` (`grading_final_grades`):**
   - Talabaning kurs bo'yicha yakuniy natijasi (`numeric_score` va/yoki `letter_grade`) hamda ixtiyoriy berilgan kreditlari (`credits_awarded`, `null=True, blank=True`).
   - `CourseOffering` va `CourseEnrollment` (`OneToOneField`) bilan bog'langan; agar fan (`Subject.credits`) kredit miqdorini belgilagan bo'lsa, `credits_awarded <= subject.credits` sharti tekshiriladi.
   - `record_or_update_final_grade` xizmati yakuniy baho va kreditlarni dublikat yozuvlarsiz joyida yangilaydi.
4. **RBAC va Xavfsizlik Integratsiyasi (`apps.grading.services` & `permissions`):**
   - `can_teacher_manage_course_grades` xizmati va `CanManageCourseGradesPermission` DRF ruxsat klassi faqat `grades.manage` (`SystemPermissions.GRADES_MANAGE`) huquqiga ega bo'lgan VA aynan shu `CourseOffering` ga biriktirilgan (`TeachingAssignment` yoki `WeeklyLessonTeacher`) faol o'qituvchilargagina baho qo'yish/o'zgartirish ruxsatini beradi.
   - Talabalar (`user_type='student'`) hech qachon baholarni kirita olmaydi yoki o'zgartira olmaydi.
5. **Baholash va Kreditlar REST API Endpointlari (`apps.grading.views` — TASK 14):**
   - `POST /api/v1/grading/assessments/`: Vakolatli o'qituvchi o'ziga biriktirilgan kurs oqimi uchun yangi nazorat ishi (`Assessment`) yaratadi.
   - `GET /api/v1/grading/courses/{course_id}/grades/`: O'qituvchi o'z kursidagi barcha nazorat ishlari, talabalarning baholari va yakuniy natijalarini N+1 so'rovlarsiz (`select_related` + `Prefetch`) ko'radi.
   - `PUT /api/v1/grading/assessments/{assessment_id}/grades/`: `transaction.atomic()` ichida bitta yoki bir nechta talabaning (batch) nazorat baholarini kiritadi yoki dublikatsiz yangilaydi; har qanday validatsiya xatosida butun paket (batch) bekor qilinadi (rollback).
   - `PUT /api/v1/grading/courses/{course_id}/final-grades/`: `transaction.atomic()` ichida kurs bo'yicha yakuniy baholar (`numeric_score`, `letter_grade`) va berilgan kreditlarni (`credits_awarded`) kiritadi yoki yangilaydi.
   - `GET /api/v1/me/grades/`: Talaba faqat o'zining nazorat baholari, yakuniy baholari va kreditlarini (semestr filtri `?academic_term=<uuid>` bilan, N+1 so'rovlarsiz, doimiy 3 ta SQL so'rovi orqali) ko'radi; boshqa talabaning ID sini berish `403 Forbidden` bilan rad etiladi.
6. **Kutilayotgan Universitet Qoidalari (Pending University Requirements):**
   - Universitetning aniq GPA hisoblash formulalari, o'tish ballari (passing thresholds), nazorat turlarining ulushlari (grading weights) va harfiy baholar shkalasi (masalan, `A`, `B+`, `Pass/Fail` konvertatsiyasi) universitet ma'muriyati tomonidan tasdiqlangunga qadar kodda qotib qoldirilmagan (`GET /api/v1/me/grades/` javobida `"gpa": null` qaytariladi).

---

## 15. Rasmiy E'lonlar Poydevori va REST API (`apps.announcements` — TASK 15 & TASK 16)

Universitet bo'limlari tomonidan chop etiladigan rasmiy e'lonlar, maqsadli auditoriya va e'lonlar REST API lari `apps.announcements` modulida joylashgan:

1. **`Announcement` (`announcements_announcements`):**
   - Har bir e'lon biror bo'limga (`Department`) va muallifga (`author`) bog'lanadi; kelajakda yaratiladigan istalgan yangi bo'limlar bilan hech qanday qotib qoldirilgan nomlarsiz ishlaydi.
   - Holatlar (`status`): `draft` (qoralama), `published` (chop etilgan), `archived` (arxivlangan) hamda `published_at` va vaqt belgilari (`created_at`, `updated_at`).
2. **Maqsadli Auditoriya (Targeting — `AnnouncementGroupTarget` & `AnnouncementStudentTarget`):**
   - Uch xil manzillashni qo'llab-quvvatlaydi: barcha talabalar (`target_all_students=True`), bir nechta akademik guruhlar (`AnnouncementGroupTarget`) va bir nechta alohida talabalar (`AnnouncementStudentTarget`).
   - Dublikat manzillar `UniqueConstraint` (`unique_announcement_group_target`, `unique_announcement_student_target`) va model validatsiyasi orqali bloklanadi.
3. **Yagona Talaba Lentasi (Unified Student Feed):**
   - Talabalar uchun alohida bo'lim lentalari yoki chat o'rniga **bitta yagona lenta (`get_unified_student_feed`)** xizmati yaratildi; bir nechta bo'limdan kelgan yoki bir nechta guruh/shaxsiy manzilga mos tushgan e'lonlar `.distinct()` orqali takrorlanmasdan ko'rsatiladi.
4. **RBAC va Bo'lim Xavfsizligi (`can_user_publish_for_department` & `CanPublishAnnouncementPermission`):**
   - Faqat `announcements.publish` (`SystemPermissions.ANNOUNCEMENTS_PUBLISH`) RBAC ruxsatiga ega VA aynan shu bo'limda faol a'zolikka (`DepartmentMembership(is_active=True)`) ega bo'lgan no-talaba xodimlargina e'lon yaratishi, chop etishi va arxivlashi mumkin.
   - Talabalar hech qachon e'lon chop eta olmaydi; xodimlar ruxsatsiz bo'lim nomidan e'lon bera olmaydi.
5. **E'lonlar REST API Endpointlari (`apps.announcements.views` — TASK 16):**
   - `POST /api/v1/announcements/`: Vakolatli bo'lim xodimi qoralama (`draft`) e'lon yaratadi; `author` har doim JWT tokendan (`request.user`) olinadi.
   - `POST /api/v1/announcements/{id}/publish/`: Qoralamani chop etadi (takroriy chop etish va manzilsiz chop etish bloklangan).
   - `POST /api/v1/announcements/{id}/archive/`: E'lonni arxivlaydi.
   - `GET /api/v1/me/announcements/`: Talaba uchun barcha bo'limlardan kelgan e'lonlarning yagona, sahifalangan (`page`, `page_size`) va eng yangilaridan boshlab tartiblangan lentasini N+1 so'rovlarsiz (doimiy 3 ta SQL so'rovi) qaytaradi.
   - `GET /api/v1/me/announcements/{id}/`: Faqat talaba ruxsat etilgan qabul qiluvchi bo'lgan taqdirdagina e'lon tafsilotini qaytaradi (qoralama, arxivlangan yoki boshqa talabalarga mo'ljallangan e'lonlar uchun `403 Forbidden`).

---

## 16. Bildirishnomalar Ma'lumotlar Bazasi Poydevori va REST API (`apps.notifications` — TASK 17A & TASK 17B)

Firebase FCM push-bildirishnomalaridan oldingi ma'lumotlar bazasi poydevori, e'lon bilan integratsiya va bildirishnomalar REST API lari `apps.notifications` modulida joylashgan:

1. **`Device` (`notifications_devices`):**
   - Foydalanuvchining mobil qurilmalari (`android | ios`), faol holati (`is_active`) va unikal Firebase FCM ro'yxatdan o'tish tokenini (`fcm_token`) saqlaydi.
   - Bitta foydalanuvchi bir nechta qurilmani ro'yxatdan o'tkazishi mumkin.
   - **Maxfiylik:** `fcm_token` hech qachon `__str__`, loglar, API javoblari (`DeviceResponseSerializer`) yoki ortiqcha Django Admin ko'rinishlarida (`DeviceAdmin` da `exclude = ["fcm_token"]`) ochiq ko'rsatilmaydi.
2. **`Notification` (`notifications_notifications`):**
   - Chop etilgan `Announcement` bilan `OneToOneField` (`on_delete=models.PROTECT`) orqali bog'langan bildirishnoma hodisasi (`title`, `message`, `created_at`).
   - Bitta e'lon uchun dublikat bildirishnoma yaratilishi ma'lumotlar bazasi darajasida bloklangan va bildirishnoma tarixi saqlab qolinadi.
3. **`NotificationReceipt` (`notifications_receipts`):**
   - E'lon chop etilgan paytdagi qabul qiluvchi talabalar ro'yxatini (`notification` + `student` unikal juftligi) hamda har bir talabaning mustaqil o'qilgan/o'qilmagan (`read_at` nullable) holatini saqlaydi.
   - Qabul qiluvchilar dinamik qayta hisoblanmasdan, chop etish vaqtidagi surat (snapshot) sifatida saqlanadi va tarix `on_delete=models.PROTECT` bilan himoyalanadi.
4. **E'lon Chop Etish Integratsiyasi (`publish_announcement` -> `create_notification_for_announcement`):**
   - `publish_announcement` xizmati `transaction.atomic()` ichida e'lonni `published` holatiga o'tkazib, darhol 1 ta `Notification` va barcha mos faol talabalar uchun takrorlanishlarsiz (`set` + `bulk_create`) `NotificationReceipt` yozuvlarini yaratadi. Xatolik yuz bersa, butun tranzaksiya bekor qilinadi (`rollback`).
5. **Bildirishnomalar va Qurilmalar REST API Endpointlari (`apps.notifications.views` — TASK 17B):**
   - `GET /api/v1/me/notifications/`: Talaba uchun sahifalangan bildirishnomalar qutisi (N+1 so'rovlarsiz, doimiy 3 ta SQL so'rovi; arxivlangan e'lonlar mazmuni yashiriladi).
   - `PATCH /api/v1/me/notifications/{id}/read/`: Talabaning o'z bildirishnomasini o'qilgan deb belgilaydi (`403 Forbidden` boshqa talaba yozuvi uchun).
   - `GET /api/v1/me/notifications/unread-count/`: O'qilmagan bildirishnomalar sonini qaytaradi.
   - `POST /api/v1/me/devices/`: Foydalanuvchi qurilmasini ro'yxatdan o'tkazadi yoki mavjud tokenni yangilaydi (`fcm_token` javobda qaytarilmaydi).
   - `DELETE /api/v1/me/devices/{id}/`: Faqat qurilma egasining o'z qurilmasini nofaol (`is_active=False`) qiladi.
6. **Firebase Admin SDK Sozlanmasi va Avtomatik FCM Push Yuboruvchi (`apps.notifications.firebase` & `fcm` — TASK 17C & Issue #18):**
   - `FIREBASE_CREDENTIALS_JSON` (Render/bulut muhit o'zgaruvchisi) va `FIREBASE_CREDENTIALS_PATH` (lokal fayl, Windows `%USERPROFILE%`, `\` hamda Linux/POSIX `$HOME`, `~`, `/` kross-platforma kengaytirish bilan) qo'llab-quvvatlanadi. Noto'g'ri yoki mavjud bo'lmagan konfiguratsiyada servis xavfsiz ogohlantirish yozib, qulamasdan ishlaydi.
   - `NotificationsConfig.ready()` ishga tushganda `initialize_firebase_app(raise_on_missing=False)` chaqiriladi; maxfiy kalitlar hech qachon loglanmaydi va Git ga qo'shilmaydi.
   - `publish_announcement` muvaffaqiyatli commit bo'lgandan so'ng (`transaction.on_commit`), `dispatch_notification_push(notification.id)` chaqiriladi (`FCM_PUSH_ASYNC=True` bo'lganda daemon thread orqali asinxron ishlaydi, so'rovni bloklamaydi va xato bo'lsa e'lonni bekor qilmaydi).
   - `send_notification_push(notification, dry_run=False, batch_size=500)` xizmati `Notification.push_dispatched_at` orqali takroriy yuborishni bloklaydi, `asynex_announcements` Android kanaliga va `type`/`notification_id`/`announcement_id` data payloadi bilan 500 talik paketlarda (`send_each_for_multicast`) push yuboradi, yaroqsiz tokenlarni avtomatik nofaol qiladi hamda `Notification` yoki `read_at` holatini o'zgartirmaydi.
