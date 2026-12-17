# ASYNEX Project Progress Log

Ushbu hujjat loyihadagi har bir topshiriq (task), o'zgartirilgan fayllar, test natijalari, to'siqlar (blockers) va keyingi qadamlarni qayd etib borish uchun xizmat qiladi.

---

## Task Summary Table

| Task ID | Vazifa Nomi | Mas'ul | Holat | Tekshiruv Natijasi |
| :--- | :--- | :--- | :--- | :--- |
| **TASK 01** | Backend Foundation & First API | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 2/2 tests passed |
| **TASK 01A** | Project Tracking & Governance | Backend Lead | **Yakunlangan** | Hujjatlar va GitHub andozalari yaratildi |
| **TASK 02** | Custom User Model & Auth Base | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 10/10 tests passed |
| **TASK 03** | Student Account Activation | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 17/17 tests passed |
| **TASK 04** | JWT Authentication | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 24/24 tests passed |
| **TASK 05** | Organization Foundation | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 31/31 tests passed |
| **TASK 06** | Role-Based Access Control (RBAC) | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 38/38 tests passed |
| **TASK 07** | Academics Foundation | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 46/46 tests passed |
| **TASK 08** | Course Offerings & Teaching Assignments | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 53/53 tests passed |
| **TASK 08A** | Fix Academic Group Uniqueness | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 56/56 tests passed |
| **TASK 09** | Timetable Foundation | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 63/63 tests passed |
| **TASK 10** | Student Timetable REST API | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 68/68 tests passed |
| **TASK 11** | Attendance Foundation | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 74/74 tests passed |
| **TASK 12** | Attendance REST API | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 77/77 tests passed |
| **TASK 13** | Grades & Credits Foundation | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 83/83 tests passed |
| **TASK 14** | Grades & Credits REST API | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 87/87 tests passed |
| **TASK 15** | Announcements Foundation | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 91/91 tests passed |
| **TASK 16** | Announcements REST API | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 94/94 tests passed |
| **TASK 17A** | Notifications Database Foundation | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 97/97 tests passed |
| **TASK 17B** | Notifications REST API | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 100/100 tests passed |
| **TASK 17B.1** | Neon PostgreSQL Integration | Backend Lead | **Yakunlangan** | `manage.py check` (0 issues), 104/104 tests passed on Neon PostgreSQL 18.7 |
| **GitHub Setup** | GitHub Team Setup & CI Workflow | DevOps / Backend Lead | **Yakunlangan** | `D:/ASYNEX/.git` initialized, `.gitignore` verified, CI workflow added |
| **CI Flake8 Fix** | Fix Flake8 E501 & Align CI Config | DevOps / Backend Lead | **Yakunlangan** | `flake8 --config .flake8 apps config` (0 errors), `manage.py check` (0 issues), 104/104 tests passed |
| **TASK 17C Step 1** | Firebase Admin SDK Setup | Backend Lead | **Yakunlangan** | `flake8` (0 errors), `manage.py check` (0 issues), `apps.notifications` 9/9 tests passed |
| **TASK 17C Step 2** | FCM Push Sender Service | Backend Lead | **Yakunlangan** | `flake8` (0 errors), `manage.py check` (0 issues), `apps.notifications` 13/13 tests passed |
| **TASK 17C Verify** | Final Firebase FCM Backend Verification | Backend Lead | **Yakunlangan** | `flake8` (0 errors), `manage.py check` (0 issues), 112/112 tests passed |
| **TASK 17C CI Fix** | Cross-Platform Firebase Path & CI Tests | Backend Lead | **Yakunlangan** | `flake8` (0 errors), `manage.py check` (0 issues), 112/112 tests passed |
| **TASK 18** | Team API Handoff & Integration Audit | Architect / Lead | **Yakunlangan** | `docs/TEAM_API_HANDOFF.md` created and merged |
| **TASK 19A** | Prepare Django for Render Staging | DevOps / Backend Lead | **Yakunlangan** | `flake8` (0 errors), `manage.py check --deploy` (0 issues), 112/112 tests passed |
| **Issue #18** | Firebase Admin SDK & Auto FCM Push Delivery | Backend Lead | **Yakunlangan** | `flake8` (0 errors), `manage.py check` (0 issues), 121/121 tests passed |
| **Web Role UI** | Add `web_role` & `memberships` to Auth Responses | Backend Lead | **Yakunlangan** | `flake8` (0 errors), `manage.py check` (0 issues), `apps.accounts` 29/29 tests passed |
| **Activation Reissue** | Student Activation Code Reissue (`feat/backend-reissue-activation`) | Backend Lead | **Yakunlangan** | `flake8` (0 errors), `manage.py check` (0 issues), `apps.accounts` tests passed |
| **Web Sprint 1** | Student Management & Activation Codes (`feat/web-student-management`) | Web Lead | **Yakunlangan** | `typecheck` (0 errors), `lint` (0 errors), `vitest` 10/10 passed, `vite build` passed |
| **TASK 19B** | Audit Logging | Backend Lead | *Kutilmoqda* | - |
| **MOBILE 01** | Flutter — Student Activation & JWT Auth (#4) | Ozodbek (Mobile) | **Yakunlangan** (PR #8 merged) | `flutter analyze` (0 issues), 18/18 tests passed, lokal backend E2E passed |
| **MOBILE 02** | Flutter — Student Daily Timetable & Mobile CI (#9) | Ozodbek (Mobile) | **Yakunlangan** (PR review kutmoqda) | `flutter analyze` (0 issues), 35/35 tests passed, lokal backend E2E passed |

---

## Detailed Task Logs

### [TASK 01] — Initialize ASYNEX Project Foundation
- **Sana:** 2026-11-14
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `.editorconfig`, `.gitignore`, `README.md`
- `.github/workflows/.gitkeep`, `docs/.gitkeep`, `mobile/.gitkeep`, `web/.gitkeep`
- `.vscode/settings.json`, `.vscode/extensions.json`
- `backend/.env.example`, `backend/manage.py`, `backend/pytest.ini`
- `backend/requirements/base.txt`, `backend/requirements/development.txt`, `backend/requirements/production.txt`, `backend/requirements.txt`
- `backend/config/__init__.py`, `backend/config/asgi.py`, `backend/config/wsgi.py`, `backend/config/urls.py`
- `backend/config/settings/__init__.py`, `backend/config/settings/base.py`, `backend/config/settings/development.py`, `backend/config/settings/production.py`
- `backend/apps/__init__.py`
- `backend/apps/core/__init__.py`, `backend/apps/core/apps.py`, `backend/apps/core/views.py`, `backend/apps/core/urls.py`, `backend/apps/core/tests.py`
- `backend/apps/{accounts, organization, access_control, academics, timetable, attendance, grading, announcements, notifications, audit}/.gitkeep`

#### 2. Amalga oshirilgan ishlar
1. Modular Monolith loyiha strukturasi yaratildi.
2. Django 5.2 LTS, Django REST Framework va psycopg 3 asosida backend sozlandi.
3. Sozlamalar muhit bo'yicha ajratildi (`base`, `development`, `production`).
4. SQLite (lokal dev uchun zaxira) va Neon PostgreSQL (`DATABASE_URL` orqali) konfiguratsiyasi ulandi.
5. Birinchi ochiq endpoint `GET /api/v1/health/` yaratildi.
6. Avtomatlashtirilgan `APISimpleTestCase` testlari yozildi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py test apps.core`: `Ran 2 tests in 0.014s — OK`
- `pytest -c backend/pytest.ini backend/apps/core/tests.py`: `2 passed in 0.46s`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik (PEP8 toza)
- `Invoke-RestMethod http://127.0.0.1:8000/api/v1/health/`: `200 OK`, JSON to'g'ri qaytdi.

#### 4. To'siqlar va muhim eslatmalar (Blockers & Notes)
- Boshlang'ich migratsiyalar (`python manage.py migrate`) ataylab ishga tushirilmadi, chunki keyingi bosqichda Custom User modeli (`AUTH_USER_MODEL`) yaratilishi zarur.

---

### [TASK 01A] — Project Tracking & Governance
- **Sana:** 2026-11-14
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan

#### 1. Yaratilgan fayllar
- `docs/PROGRESS.md`: Loyiha qadamlari va test natijalari logi.
- `docs/ARCHITECTURE.md`: Backend arxitekturasi va modullar xaritasi.
- `docs/API_CONTRACTS.md`: Hozirgi va rejalashtirilgan API spetsifikatsiyalari.
- `AGENTS.md`: AI dasturchilar uchun doimiy qoidalar to'plami.
- `CONTRIBUTING.md`: Jamoaviy Git tarmog'i, PR va ko'rib chiqish qoidalari.
- `.github/ISSUE_TEMPLATE/bug_report.md`: Xatoliklar haqida xabar berish andozasi.
- `.github/ISSUE_TEMPLATE/feature_request.md`: Yangi funksiyalar taklifi andozasi.
- `.github/pull_request_template.md`: Pull Request andozasi.

---

### [TASK 02] — Custom User Model
- **Sana:** 2026-11-14
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/accounts/__init__.py`
- `backend/apps/accounts/apps.py`
- `backend/apps/accounts/managers.py`
- `backend/apps/accounts/models.py`
- `backend/apps/accounts/admin.py`
- `backend/apps/accounts/tests.py`
- `backend/apps/accounts/migrations/__init__.py`
- `backend/apps/accounts/migrations/0001_initial.py`
- `backend/config/settings/base.py` (`INSTALLED_APPS` va `AUTH_USER_MODEL = 'accounts.User'`)
- `backend/pytest.ini`
- `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`, `docs/PROGRESS.md`

#### 2. Amalga oshirilgan ishlar
1. `apps.accounts` Django ilovasi yaratildi va `LOCAL_APPS` ga qo'shildi.
2. `User` modeli `UUID` birlamchi kaliti (`id`), unikal `login_id` (`USERNAME_FIELD`), ixtiyoriy `email`, `user_type` (`student`, `teacher`, `staff`), `is_active`, `is_staff`, `created_at` va `updated_at` maydonlari bilan yaratildi.
3. `UserManager` (`create_user` va `create_superuser`) yozildi va parollarni xeshlash (`PBKDF2-SHA256`) ulandi.
4. Django Admin integratsiyasi (`UserAdmin`, `CustomUserCreationForm`, `CustomUserChangeForm`) sozlandi.
5. `AUTH_USER_MODEL = 'accounts.User'` birinchi migratsiyadan oldin o'rnatildi va lokal SQLite bazasida `makemigrations` hamda `migrate` muvaffaqiyatli bajarildi.
6. Foydalanuvchi yaratish, unikal `login_id`, parol xeshlash, superuser yaratish va Admin ro'yxatdan o'tishini tekshiruvchi 8 ta yangi unit test yozildi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py makemigrations accounts`: `0001_initial.py` muvaffaqiyatli yaratildi
- `python manage.py migrate`: Barcha boshlang'ich migratsiyalar lokal SQLite da xatosiz qo'llandi
- `python manage.py test apps.accounts apps.core`: `Ran 10 tests in 8.255s — OK`
- `pytest -c backend/pytest.ini backend/apps/`: `10 passed in 8.81s`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 03] — Student Account Activation
- **Sana:** 2026-11-14
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/accounts/models.py` (`ActivationCode` modeli qo'shildi)
- `backend/apps/accounts/permissions.py` (`IT_STAFF_GROUP_NAME` va `IsITStaffGroupMember` ruxsat klassi)
- `backend/apps/accounts/services.py` (`provision_student_account` va `activate_student_account` biznes mantiqi)
- `backend/apps/accounts/serializers.py` (`StudentProvisionSerializer` va `StudentActivationSerializer`)
- `backend/apps/accounts/views.py` (`StudentProvisionView` va `StudentActivationView`)
- `backend/apps/accounts/urls.py` (`/api/v1/accounts/students/provision/` va `/api/v1/accounts/students/activate/`)
- `backend/apps/accounts/admin.py` (`ActivationCodeAdmin` qo'shildi)
- `backend/apps/accounts/migrations/0002_activationcode.py`
- `backend/apps/accounts/tests.py` (`StudentActivationWorkflowTests` — 7 ta yangi kompleks API test)
- `backend/config/urls.py` (`api/v1/accounts/` ulandi)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `ActivationCode` modeli yaratildi: kodlar bazada faqat xesh (`PBKDF2-SHA256`) ko'rinishida saqlanadi, amal qilish muddati (`expires_at`) va xato urinishlar chegarasi (`failed_attempts` / `max_attempts`) nazorat qilinadi.
2. `IsITStaffGroupMember` ruxsat klassi orqali faqat `IT_Staff` Django guruhi a'zolari talaba akkounti ocha olishi ta'minlandi (`user_type='staff'` ruxsat bilan aralashtirilmadi).
3. `select_for_update()` va `transaction.atomic()` orqali kodni qayta ishlatish va bir vaqtda ikki marta aktivatsiya qilishning oldi olindi.
4. Django parol validatorlari (`validate_password`) ulandi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py makemigrations accounts` & `migrate`: `0002_activationcode.py` lokal SQLite da qo'llandi
- `python manage.py test apps.accounts apps.core`: `Ran 17 tests in 39.422s — OK`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 04] — JWT Authentication
- **Sana:** 2026-11-14
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/requirements/base.txt` (`djangorestframework-simplejwt>=5.3.0` qo'shildi)
- `backend/.env.example` (`JWT_ACCESS_TOKEN_LIFETIME_MINUTES`, `JWT_REFRESH_TOKEN_LIFETIME_DAYS`, `LOGIN_THROTTLE_RATE`)
- `backend/config/settings/base.py` (`rest_framework_simplejwt`, `token_blacklist`, `JWTAuthentication`, `SIMPLE_JWT` va `DEFAULT_THROTTLE_RATES`)
- `backend/apps/accounts/throttles.py` (`LoginRateThrottle`)
- `backend/apps/accounts/serializers.py` (`AuthenticatedUserSerializer`, `LoginSerializer`, `LogoutSerializer`)
- `backend/apps/accounts/views.py` (`LoginView`, `RefreshTokenView`, `LogoutView`, `CurrentUserView`)
- `backend/apps/accounts/auth_urls.py` (`/api/v1/auth/login/`, `/refresh/`, `/logout/`, `/me/`)
- `backend/config/urls.py` (`api/v1/auth/` marshruti ulandi)
- `backend/apps/accounts/tests.py` (`JWTAuthenticationWorkflowTests` — 7 ta yangi API test)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `djangorestframework-simplejwt` va `token_blacklist` o'rnatildi hamda lokal SQLite da migratsiya qilindi.
2. `login_id` va `password` orqali kirish (`POST /api/v1/auth/login/`), token yangilash (`POST /api/v1/auth/refresh/`), refresh tokenni qora ro'yxatga kiritib chiqish (`POST /api/v1/auth/logout/`) va joriy foydalanuvchini olish (`GET /api/v1/auth/me/`) endpointlari ishlab chiqildi.
3. Nofaol (`is_active=False`) akkountlar va noto'g'ri parollarni rad etish (`HTTP 401`) hamda login rate limiting (`LoginRateThrottle`, `5/min` -> `HTTP 429`) ulandi.
4. Token muddatlari `.env` orqali boshqariladigan qilib sozlandi (`15` daqiqa access, `7` kun refresh).

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py migrate`: `token_blacklist` migratsiyalari lokal SQLite da qo'llandi
- `python manage.py test apps.accounts apps.core`: `Ran 24 tests in 56.317s — OK`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 05] — Organization Foundation
- **Sana:** 2026-11-14
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/organization/__init__.py`
- `backend/apps/organization/apps.py`
- `backend/apps/organization/models.py` (`Department` va `DepartmentMembership` modellari)
- `backend/apps/organization/permissions.py` (`user_has_active_department_membership` va `IsActiveDepartmentMember`)
- `backend/apps/organization/admin.py` (`DepartmentAdmin`, `DepartmentMembershipInline`, `DepartmentMembershipAdmin`)
- `backend/apps/organization/tests.py` (`OrganizationModelsAndPermissionsTests` — 7 ta unit va permission test)
- `backend/apps/organization/migrations/__init__.py`
- `backend/apps/organization/migrations/0001_initial.py`
- `backend/config/settings/base.py` (`LOCAL_APPS` ga `apps.organization.apps.OrganizationConfig` qo'shildi)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `apps.organization` ilovasi yaratildi va loyiha sozlamalariga ulandi.
2. `Department` modeli (`UUID` PK, unikal me'yorlashtirilgan `code`, `name`, `is_active`, `created_at`, `updated_at`) yaratildi.
3. `DepartmentMembership` modeli (`user`, `department`, `is_active`, `created_at`, `updated_at`) yaratildi; bitta xodim bir nechta bo'limga a'zo bo'lishi qo'llab-quvvatlandi va `UniqueConstraint(fields=['user', 'department'], condition=Q(is_active=True))` orqali takroriy faol a'zolik taqiqlandi.
4. Django Admin paneliga `Department` va `DepartmentMembership` ro'yxatdan o'tkazildi.
5. Cheklovsiz (unrestricted) bo'lim boshqaruv API lari ochilmadi; `IsActiveDepartmentMember` ruxsat tekshiruvi yozildi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py makemigrations organization` & `migrate`: `0001_initial.py` lokal SQLite da qo'llandi
- `python manage.py test apps.organization apps.accounts apps.core`: `Ran 31 tests in 61.492s — OK`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 06] — Role-Based Access Control (RBAC)
- **Sana:** 2026-11-14
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/access_control/__init__.py`
- `backend/apps/access_control/apps.py`
- `backend/apps/access_control/models.py` (`SystemPermissions`, `Permission`, `Role`, `RolePermission`, `RoleAssignment`)
- `backend/apps/access_control/services.py` (`user_has_permission`, `get_user_permissions`, `assign_role`, `revoke_role`, `assign_permission_to_role`, `remove_permission_from_role`, `ensure_default_permissions`)
- `backend/apps/access_control/permissions.py` (`HasRBACPermission`)
- `backend/apps/access_control/admin.py` (`PermissionAdmin`, `RoleAdmin`, `RolePermissionInline`, `RolePermissionAdmin`, `RoleAssignmentAdmin`)
- `backend/apps/access_control/tests.py` (`RBACAccessControlTests` — 7 ta kompleks RBAC test)
- `backend/apps/access_control/migrations/__init__.py`
- `backend/apps/access_control/migrations/0001_initial.py`
- `backend/config/settings/base.py` (`LOCAL_APPS` ga `apps.access_control.apps.AccessControlConfig` qo'shildi)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `apps.access_control` ilovasi va 4 ta asosiy model (`Permission`, `Role`, `RolePermission`, `RoleAssignment`) yaratildi.
2. Markazlashgan `user_has_permission` xizmati va `HasRBACPermission` DRF permission klassi ishlab chiqildi: bir foydalanuvchida bir nechta rol bo'lishi, global va bo'lim darajasidagi rollar, dinamik ruxsat qo'shish/olib tashlash, rolni bekor qilish (`revoke`) hamda foydalanuvchi, bo'lim va bo'limga a'zolikning faol (`is_active=True`) ekanligini tekshirish ulandi.
3. Standart ruxsatlar (`accounts.provision_student`, `timetable.manage`, `attendance.mark`, `grades.manage`, `announcements.publish`) kiritildi.
4. Mavjud `IT_Staff` guruh ruxsati buzilmadi va RBAC ga kelgusi o'tish rejasi hujjatlashtirildi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py makemigrations access_control` & `migrate`: `0001_initial.py` lokal SQLite da qo'llandi
- `python manage.py test apps.access_control apps.organization apps.accounts apps.core`: `Ran 38 tests in 74.077s — OK`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 07] — Academics Foundation
- **Sana:** 2026-11-14
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/academics/__init__.py`
- `backend/apps/academics/apps.py`
- `backend/apps/academics/models.py` (`AcademicTerm`, `AcademicGroup`, `StudentGroupMembership`, `Subject`)
- `backend/apps/academics/admin.py` (`AcademicTermAdmin`, `AcademicGroupAdmin`, `StudentGroupMembershipInline`, `StudentGroupMembershipAdmin`, `SubjectAdmin`)
- `backend/apps/academics/tests.py` (`AcademicsFoundationTests` — 8 ta unit test)
- `backend/apps/academics/migrations/__init__.py`
- `backend/apps/academics/migrations/0001_initial.py`
- `backend/config/settings/base.py` (`LOCAL_APPS` ga `apps.academics.apps.AcademicsConfig` qo'shildi)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `apps.academics` ilovasi va 4 ta asosiy model (`AcademicTerm`, `AcademicGroup`, `StudentGroupMembership`, `Subject`) yaratildi.
2. `AcademicTerm` da sanalar oralig'i (`end_date > start_date`) model va baza (`CheckConstraint`) darajasida tekshirildi.
3. `AcademicGroup` (`23E`, `N3C`) unikal kodi va `AcademicTerm` bog'lanishi yaratildi.
4. `StudentGroupMembership` da foydalanuvchi talaba (`user_type='student'`) ekanligi tekshirildi, bir talaba bir nechta guruhga a'zo bo'la olishi qo'llab-quvvatlandi, takroriy faol a'zolik (`UniqueConstraint`) bloklandi va tarixiy a'zoliklar saqlanishi ta'minlandi.
5. `Subject` modeli (`UUID`, unikal `code`, `name`, ixtiyoriy `credits`, `is_active`) yaratildi va barcha modellar Django Admin ga ulandi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py makemigrations academics` & `migrate`: `0001_initial.py` lokal SQLite da qo'llandi
- `python manage.py test apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 46 tests in 98.116s — OK`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 08] — Course Offerings & Teaching Assignments
- **Sana:** 2026-11-14
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/academics/models.py` (`CourseOffering`, `CourseOfferingGroup`, `TeachingAssignment`, `CourseEnrollment` qo'shildi)
- `backend/apps/academics/admin.py` (`CourseOfferingAdmin`, `CourseOfferingGroupAdmin`, `TeachingAssignmentAdmin`, `CourseEnrollmentAdmin` va inline klasslar qo'shildi)
- `backend/apps/academics/tests.py` (`CourseOfferingAndAssignmentsTests` — 7 ta yangi kompleks test, jami `apps.academics` da 15 ta test)
- `backend/apps/academics/migrations/0002_courseoffering_courseenrollment_courseofferinggroup_and_more.py`
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `CourseOffering` modeli yaratildi (`subject`, `academic_term`, `code`, `is_active`) — bitta fan bir semestrda bir nechta kurs oqimiga ega bo'lishi va `code` semestr doirasida unikal bo'lishi (`unique_course_offering_code_per_term`) ta'minlandi.
2. `CourseOfferingGroup` modeli yaratildi (`course_offering`, `academic_group`) — bitta kursga bir nechta guruh qatnashishi, dublikat guruh biriktiruvini bloklash va guruh hamda kurs semestri mosligini (`academic_term`) tekshirish ulandi.
3. `TeachingAssignment` modeli yaratildi (`course_offering`, `teacher`, `is_active`) — bir nechta o'qituvchini biriktirish, faqat faol `teacher` akkountlarini qabul qilish va faol dublikatlarni bloklash ta'minlandi.
4. `CourseEnrollment` modeli yaratildi (`course_offering`, `student`, `status`, `enrollment_date`, `is_active`) — guruh a'zolarini avtomatik yozmaslik, faqat talabalarni yozish, dublikat faol yozilishni bloklash va `dropped`/`completed` tarixini saqlash ta'minlandi.
5. `AcademicGroup.code` global noyobligining semestrlararo ta'siri tahlil qilindi va hisobotda hamda `docs/ARCHITECTURE.md` da hujjatlashtirildi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py makemigrations academics` & `migrate`: `0002_courseoffering_courseenrollment_courseofferinggroup_and_more.py` lokal SQLite da qo'llandi
- `python manage.py test apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 53 tests in 134.910s — OK`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik

#### 4. To'siqlar va Arxitekturaviy Qaydlar (Blockers & Findings)
- `AcademicGroup.code` hozirda `unique=True` (global unikal). Agar bir xil guruh kodi (`23E` yoki `N3C`) yangi `AcademicTerm` uchun qayta yaratilsa, global `unique=True` to'sqinlik qiladi. Keyingi qadamlarda tasdiq asosida `UniqueConstraint(fields=["academic_term", "code"])` ga o'tkazish tavsiya etildi.

---

### [TASK 08A] — Fix Academic Group Uniqueness
- **Sana:** 2026-11-14
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/academics/models.py` (`AcademicGroup.code` dan global `unique=True` olib tashlandi, `UniqueConstraint(fields=["academic_term", "code"], name="unique_academic_group_code_per_term")` va `clean()` tekshiruvi qo'shildi)
- `backend/apps/academics/migrations/0003_alter_academicgroup_code_and_more.py` (`AlterField`, `RunPython(normalize_existing_group_codes)` va `AddConstraint`)
- `backend/apps/academics/tests.py` (turli semestrlarda bir xil guruh kodi ruxsat etilishi, bir semestrda dublikat rad etilishi va `CourseOfferingGroup` bog'lanishlarining saqlanishi uchun 3 ta yangi test qo'shildi; jami `apps.academics` da 18 ta test)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`

#### 2. Amalga oshirilgan ishlar
1. `AcademicGroup.code` dan global `unique=True` olib tashlanib, `(academic_term, code)` juftligi bo'yicha `unique_academic_group_code_per_term` cheklovi qo'shildi.
2. Mavjud ma'lumotlar va aloqalarni yo'qotmasdan, `0003` migratsiyasida `RunPython` orqali barcha mavjud guruh kodlarini `strip().upper()` ko'rinishida normallashtiruvchi xavfsiz migratsiya yaratildi.
3. Turli semestrlarda bir xil kod (`23E`, `N3C`), ayni semestrda takroriy kodni rad etish va `CourseOfferingGroup` munosabatlari bo'yicha testlar yozildi va tekshirildi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py makemigrations academics` & `migrate`: `0003_alter_academicgroup_code_and_more.py` lokal SQLite da qo'llandi
- `python manage.py test apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 56 tests in 151.897s — OK`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 09] — Timetable Foundation
- **Sana:** 2026-11-14
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/timetable/__init__.py`
- `backend/apps/timetable/apps.py`
- `backend/apps/timetable/models.py` (`Room`, `BellSchedule`, `BellSchedulePeriod`, `WeeklyLessonRule`, `WeeklyLessonGroup`, `WeeklyLessonTeacher`)
- `backend/apps/timetable/admin.py` (`RoomAdmin`, `BellScheduleAdmin`, `BellSchedulePeriodAdmin`, `WeeklyLessonRuleAdmin`, `WeeklyLessonGroupAdmin`, `WeeklyLessonTeacherAdmin`)
- `backend/apps/timetable/tests.py` (`TimetableFoundationTests` — 7 ta kompleks dars jadvali va konflikt testi)
- `backend/apps/timetable/migrations/__init__.py`
- `backend/apps/timetable/migrations/0001_initial.py`
- `backend/config/settings/base.py` (`LOCAL_APPS` ga `apps.timetable.apps.TimetableConfig` qo'shildi)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `apps.timetable` ilovasi hamda `Room`, `BellSchedule`, `BellSchedulePeriod`, `WeeklyLessonRule`, `WeeklyLessonGroup` va `WeeklyLessonTeacher` modellari yaratildi.
2. Dars vaqtlari (`BellSchedule` va `BellSchedulePeriod`) kod ichida qotib qolmagan holda sozlanadigan qilindi; `BellSchedule.create_default_schedule(...)` birinchi darsni `08:00` da boshlab standart `6` ta juftlik yaratib beradi va kelgusida `6` tadan ko'p juftliklarni ham cheklovsiz qo'llab-quvvatlaydi.
3. `WeeklyLessonRule` orqali bir darsga bir nechta guruh va bir nechta o'qituvchi biriktirilishi ta'minlandi.
4. Ayni semestr (`AcademicTerm`) va hafta kunida (`weekday`) vaqt oralig'i kesishuvchi darslar uchun xona (`Room`), o'qituvchi (`WeeklyLessonTeacher`) va guruh (`WeeklyLessonGroup`) to'qnashuvlarini avtomatik aniqlash va rad etish mexanizmi (shu jumladan M2M `.add()` signallari bilan) joriy etildi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py makemigrations timetable` & `migrate`: `0001_initial.py` lokal SQLite da qo'llandi
- `python manage.py test apps.timetable apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 63 tests in 159.406s — OK`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 10] — Student Timetable REST API
- **Sana:** 2026-11-14
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/timetable/permissions.py` (`IsAuthenticatedStudent`)
- `backend/apps/timetable/serializers.py` (`TimetableDateQuerySerializer`, `TimetableSubjectSerializer`, `TimetableRoomSerializer`, `StudentTimetableLessonSerializer`)
- `backend/apps/timetable/views.py` (`StudentTimetableView`)
- `backend/apps/timetable/urls.py` (`timetable:student-timetable`)
- `backend/config/urls.py` (`path('api/v1/me/', include('apps.timetable.urls'))` qo'shildi)
- `backend/apps/timetable/tests.py` (`StudentTimetableAPITests` — 5 ta kompleks API testi, jami `apps.timetable` da 12 ta test)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `GET /api/v1/me/timetable/?date=YYYY-MM-DD` read-only endpointi ishlab chiqildi.
2. Talaba faqat JWT tokenidan (`request.user`) aniqlanadi; boshqa talabaning ID sini query parametrda (`student_id`, `user_id` va h.k.) berish `403 Forbidden` bilan rad etiladi.
3. Darslar `AcademicTerm`, `StudentGroupMembership`, `WeeklyLessonRule`, `WeeklyLessonGroup`, `BellSchedulePeriod`, `Room`, `Subject` va `WeeklyLessonTeacher` modellari orqali (`CourseEnrollment` talab qilmasdan) olindi.
4. Talaba bir nechta guruhga (`23E`, `N3C`, `23F`) a'zo bo'lganda umumiy darslar takrorlanmasligi (`.distinct()`) va `select_related` / `prefetch_related` orqali N+1 so'rovlari bo'lmasligi (`assertNumQueries(4)`) ta'minlandi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py test apps.timetable apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 68 tests in 173.547s — OK`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 11] — Attendance Foundation
- **Sana:** 2026-11-15
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/attendance/__init__.py`
- `backend/apps/attendance/apps.py`
- `backend/apps/attendance/models.py` (`AttendanceSession`, `AttendanceRecord`)
- `backend/apps/attendance/services.py` (`can_teacher_mark_lesson_attendance`, `open_attendance_session`, `record_student_attendance`)
- `backend/apps/attendance/permissions.py` (`CanMarkAttendancePermission`)
- `backend/apps/attendance/admin.py` (`AttendanceSessionAdmin`, `AttendanceRecordInline`, `AttendanceRecordAdmin`)
- `backend/apps/attendance/tests.py` (`AttendanceFoundationTests` — 6 ta kompleks davomat testi)
- `backend/apps/attendance/migrations/__init__.py`
- `backend/apps/attendance/migrations/0001_initial.py`
- `backend/config/settings/base.py` (`LOCAL_APPS` ga `apps.attendance.apps.AttendanceConfig` qo'shildi)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `apps.attendance` ilovasi hamda `AttendanceSession` va `AttendanceRecord` modellari yaratildi.
2. `AttendanceSession` da dars sanasi (`lesson_date`) semestr (`AcademicTerm`) va hafta kuniga (`weekday`) mosligi tekshirildi, `(lesson_rule, lesson_date)` bo'yicha dublikat sessiyalar bloklandi va ko'p guruhli umumiy darslarda talabalar ro'yxati `get_eligible_roster()` orqali takrorlanishlarsiz (`distinct()`) olindi.
3. `AttendanceRecord` da `present`, `absent`, `late`, `excused` holatlari va ixtiyoriy `note` qo'llab-quvvatlandi, bir sessiyada takroriy talaba yozuvi bloklandi, talabaning guruhga a'zoligi tekshirildi va tarixiy davomat yozuvlari saqlanishi ta'minlandi.
4. Belgilanmagan talabalar avtomatik `"absent"` qilinmasligi hamda faqat `attendance.mark` RBAC ruxsatiga ega va shu darsga biriktirilgan o'qituvchilargina davomat qo'ya olishi xizmat qatlamida (`services.py` va `permissions.py`) ulandi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py makemigrations attendance` & `migrate`: `0001_initial.py` lokal SQLite da qo'llandi
- `python manage.py test apps.attendance apps.timetable apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 74 tests in 207.138s — OK`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 12] — Attendance REST API
- **Sana:** 2026-11-15
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/attendance/services.py` (`normalize_attendance_status`, `get_status_short_code`, `batch_record_attendance`, `get_session_roster_with_attendance` qo'shildi)
- `backend/apps/attendance/serializers.py` (`OpenAttendanceSessionSerializer`, `AttendanceSessionResponseSerializer`, `BatchAttendanceItemSerializer`, `BatchAttendanceRecordSerializer`, `AttendanceRecordResponseSerializer`, `StudentAttendanceDateFilterSerializer`, `StudentOwnAttendanceHistorySerializer`)
- `backend/apps/attendance/views.py` (`AttendanceSessionCreateView`, `AttendanceSessionRosterView`, `AttendanceSessionRecordsView`, `StudentAttendanceHistoryView`)
- `backend/apps/attendance/urls.py` (`/api/v1/attendance/sessions/`, `/api/v1/attendance/sessions/<id>/roster/`, `/api/v1/attendance/sessions/<id>/records/`)
- `backend/apps/attendance/me_urls.py` (`/api/v1/me/attendance/`)
- `backend/config/urls.py` (`apps.attendance.urls` va `apps.attendance.me_urls` ulandi)
- `backend/apps/attendance/tests.py` (`AttendanceRESTAPITests` — 3 ta kompleks integratsion API testi, jami `apps.attendance` da 9 ta test)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `POST /api/v1/attendance/sessions/` — RBAC (`attendance.mark`) va darsga biriktirilganlikni tekshirgan holda vakolatli o'qituvchiga davomat sessiyasini ochish imkoni yaratildi.
2. `GET /api/v1/attendance/sessions/{id}/roster/` — darsga tegishli barcha guruhlardagi talabalarni takrorlanishlarsiz (`distinct`) va joriy davomat holati bilan qaytarish (belgilanmaganlarni `status: null` sifatida saqlash) joriy etildi.
3. `PUT /api/v1/attendance/sessions/{id}/records/` — `transaction.atomic()` ichida `P` (`present`), `A` (`absent`), `E` (`excused`), `L` (`late`) kodlari bilan davomatni kiritish/yangilash hamda yopilgan (`closed`/`cancelled`) sessiyalarni tahrirlashni bloklash ta'minlandi.
4. `GET /api/v1/me/attendance/` — talaba faqat o'z davomat tarixini sana filtrlari (`date`, `date_from`, `date_to`) bilan ko'rishi va guruhdan chiqqandan keyin ham tarixiy davomat saqlanishi ta'minlandi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py test apps.attendance apps.timetable apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 77 tests in 218.993s — OK`
- `flake8 backend/config backend/apps --max-line-length=120`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 13] — Grades & Credits Foundation
- **Sana:** 2026-11-15
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/grading/__init__.py`
- `backend/apps/grading/apps.py` (`GradingConfig`)
- `backend/apps/grading/models.py` (`Assessment`, `GradeRecord`, `FinalGrade`)
- `backend/apps/grading/services.py` (`can_teacher_manage_course_grades`, `create_assessment`, `record_or_update_assessment_grade`, `record_or_update_final_grade`)
- `backend/apps/grading/permissions.py` (`CanManageCourseGradesPermission`)
- `backend/apps/grading/admin.py` (`AssessmentAdmin`, `GradeRecordInline`, `GradeRecordAdmin`, `FinalGradeAdmin`)
- `backend/apps/grading/tests.py` (`GradingFoundationTests` — 6 ta kompleks test, jami loyiha bo'yicha 83 ta test)
- `backend/apps/grading/migrations/__init__.py`
- `backend/apps/grading/migrations/0001_initial.py`
- `backend/config/settings/base.py` (`LOCAL_APPS` ga `apps.grading.apps.GradingConfig` qo'shildi)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `apps.grading` ilovasi hamda `Assessment`, `GradeRecord` va `FinalGrade` modellari `CourseOffering` hamda `CourseEnrollment` bilan bog'langan holda yaratildi.
2. `Assessment` modelida bir kursda bir nechta nazorat turi (`assignment`, `quiz`, `midterm`, `final`, `project`, `lab`, `other`) va sozlanuvchi maksimal ball (`max_score > 0`) qo'llab-quvvatlandi.
3. `GradeRecord` va `FinalGrade` modellarida dublikat yozuvlarning oldi olindi (`UniqueConstraint`), xizmat qatlami (`record_or_update_assessment_grade`, `record_or_update_final_grade`) orqali baholarni dublikatsiz joyida yangilash (`in-place correction`), ixtiyoriy kreditlar (`credits_awarded <= subject.credits`) va talaba kursni tugatganda/tark etganda ham tarixiy baholar saqlanishi ta'minlandi.
4. Universitetning aniq GPA formulalari, o'tish chegaralari (passing thresholds) va nazorat og'irliklari (grading weights) kutilayotgan universitet talablari sifatida hujjatlashtirildi va kodda qotib qoldirilmadi.
5. RBAC (`grades.manage`) va o'qituvchining kursga biriktirilganligi (`can_teacher_manage_course_grades`, `CanManageCourseGradesPermission`) tayyorlandi; talabalarning baholarni o'zgartirishi qat'iy taqiqlandi.
6. TASK 12 dagi `GET /api/v1/me/attendance/` javobida `count=2` misoli tekshirildi: backend kodda (`StudentAttendanceHistoryView`) `count == len(records)` har doim 100% mos ekanligi tasdiqlandi (faqat `docs/API_CONTRACTS.md` dagi JSON namunada 2-yozuv qisqartirib ketilgan edi — hujjatda to'liq 2 ta yozuv ko'rsatildi va avtomatlashtirilgan test bilan mustahkamlandi).

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py makemigrations grading` & `migrate`: `0001_initial.py` lokal SQLite da qo'llandi
- `python manage.py test apps.grading`: `Ran 6 tests in 5.204s — OK`
- `python manage.py test apps.grading apps.attendance apps.timetable apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 83 tests in 232.092s — OK`
- `flake8 --max-line-length 100 --extend-ignore E203 backend/apps/grading backend/config/settings/base.py`: 0 xatolik

#### 4. To'siqlar (Blockers)
- Universitetning rasmiy GPA hisoblash formulasi, o'tish ballari va nazorat turlari og'irliklari universitet ma'muriyati tomonidan tasdiqlanishi kutilmoqda.

---

### [TASK 14] — Grades & Credits REST API
- **Sana:** 2026-11-16
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/grading/models.py` (`FinalGrade.clean()` da `dropped` holatidagi enrollment uchun yangi yakuniy baho kiritishni bloklash qo'shildi)
- `backend/apps/grading/services.py` (`batch_record_assessment_grades`, `batch_record_final_grades`, `get_course_gradebook`, `get_student_grades_overview`)
- `backend/apps/grading/serializers.py` (`CreateAssessmentSerializer`, `AssessmentResponseSerializer`, `BatchAssessmentGradeItemSerializer`, `BatchAssessmentGradeSerializer`, `GradeRecordResponseSerializer`, `BatchFinalGradeItemSerializer`, `BatchFinalGradeSerializer`, `FinalGradeResponseSerializer`, `CourseStudentGradebookSerializer`, `StudentGradesFilterSerializer`, `StudentCourseGradesSerializer`)
- `backend/apps/grading/views.py` (`AssessmentCreateView`, `CourseGradesView`, `AssessmentGradesRecordView`, `CourseFinalGradesRecordView`, `StudentOwnGradesView`)
- `backend/apps/grading/urls.py` (`/api/v1/grading/assessments/`, `/api/v1/grading/assessments/<id>/grades/`, `/api/v1/grading/courses/<id>/grades/`, `/api/v1/grading/courses/<id>/final-grades/`)
- `backend/apps/grading/me_urls.py` (`/api/v1/me/grades/`)
- `backend/config/urls.py` (`apps.grading.urls` va `apps.grading.me_urls` ulandi)
- `backend/apps/grading/tests.py` (`GradingRESTAPITests` — 4 ta keng qamrovli integratsion API va xavfsizlik testi, `apps.grading` da jami 10 ta test, butun loyiha bo'yicha 87 ta test)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `POST /api/v1/grading/assessments/` — JWT autentifikatsiya, `grades.manage` RBAC ruxsati va kursga biriktirilganlikni tekshirgan holda o'qituvchiga nazorat ishi yaratish imkoni berildi.
2. `GET /api/v1/grading/courses/{course_id}/grades/` — o'qituvchi o'z kursidagi barcha nazorat ishlari, talabalar baholari va yakuniy natijalarini N+1 so'rovlarsiz (`select_related` + `Prefetch`) ko'rishi ta'minlandi.
3. `PUT /api/v1/grading/assessments/{assessment_id}/grades/` — `transaction.atomic()` ichida talabalar baholarini bitta yoki batch ko'rinishda kiritish/yangilash, kursga yozilmagan talabani yoki `max_score` dan yuqori ballni bloklash hamda xatolikda butun paketni bekor qilish (rollback) joriy etildi.
4. `PUT /api/v1/grading/courses/{course_id}/final-grades/` — `transaction.atomic()` ichida yakuniy baholar (`numeric_score`, `letter_grade`) va kreditlarni (`credits_awarded <= subject.credits`) kiritish/yangilash amalga oshirildi.
5. `GET /api/v1/me/grades/` — talaba faqat o'z baholari va kreditlarini (semestr filtri `?academic_term=<uuid>` bilan, N+1 so'rovlarsiz, tarixiy `completed`/`dropped` yozuvlarni saqlagan holda va `"gpa": null` bilan) ko'rishi ta'minlandi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py test apps.grading`: `Ran 10 tests in 10.641s — OK`
- `python manage.py test apps.grading apps.attendance apps.timetable apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 87 tests in 234.021s — OK`
- `flake8 --max-line-length 100 --extend-ignore E203 backend/apps/grading backend/config/urls.py`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 15] — Announcements Foundation
- **Sana:** 2026-11-16
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/announcements/__init__.py`
- `backend/apps/announcements/apps.py` (`AnnouncementsConfig`)
- `backend/apps/announcements/models.py` (`Announcement`, `AnnouncementGroupTarget`, `AnnouncementStudentTarget`)
- `backend/apps/announcements/services.py` (`can_user_publish_for_department`, `create_draft_announcement`, `publish_announcement`, `archive_announcement`, `get_unified_student_feed`)
- `backend/apps/announcements/permissions.py` (`CanPublishAnnouncementPermission`)
- `backend/apps/announcements/admin.py` (`AnnouncementAdmin`, `AnnouncementGroupTargetInline`, `AnnouncementStudentTargetInline`, `AnnouncementGroupTargetAdmin`, `AnnouncementStudentTargetAdmin`)
- `backend/apps/announcements/tests.py` (`AnnouncementsFoundationTests` — 4 ta kompleks test, jami loyiha bo'yicha 91 ta test)
- `backend/apps/announcements/migrations/__init__.py`
- `backend/apps/announcements/migrations/0001_initial.py`
- `backend/config/settings/base.py` (`LOCAL_APPS` ga `apps.announcements.apps.AnnouncementsConfig` qo'shildi)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `apps.announcements` ilovasi hamda `Announcement`, `AnnouncementGroupTarget` va `AnnouncementStudentTarget` modellari yaratildi.
2. `Announcement` modelida har bir e'lon faol bo'limga (`Department`) va no-talaba muallifga (`author`) bog'landi, `draft | published | archived` holatlari hamda `published_at` va vaqt belgilari qo'llab-quvvatlandi.
3. E'lonlarni barcha talabalarga (`target_all_students`), bir nechta akademik guruhlarga va/yoki bir nechta alohida talabalarga manzillash amalga oshirildi; dublikat manzillar `UniqueConstraint` hamda model validatsiyasi orqali bloklandi.
4. Talabalar uchun alohida bo'lim lentalari o'rniga bitta yagona lenta (`get_unified_student_feed`) xizmati yaratildi; istalgan yangi bo'limlar bilan qotib qoldirilgan nomlarsiz ishlaydi va takroriy yozuvlarsiz (`.distinct()`) qaytariladi.
5. `can_user_publish_for_department` va `CanPublishAnnouncementPermission` orqali `announcements.publish` RBAC ruxsati, faol `DepartmentMembership`, bo'lim doirasi (scope) hamda talabalarning e'lon chop eta olmasligi qat'iy tekshirildi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py makemigrations announcements` & `migrate`: `0001_initial.py` lokal SQLite da qo'llandi
- `python manage.py test apps.announcements`: `Ran 4 tests in 5.583s — OK`
- `python manage.py test apps.announcements apps.grading apps.attendance apps.timetable apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 91 tests in 236.416s — OK`
- `flake8 --max-line-length 100 --extend-ignore E203 backend/apps/announcements backend/config/settings/base.py`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 16] — Announcements REST API
- **Sana:** 2026-11-16
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/announcements/services.py` (`publish_announcement` da takroriy chop etishni bloklash qo'shildi)
- `backend/apps/announcements/permissions.py` (`CanPublishAnnouncementPermission` da bo'lim doirasidagi `announcements.publish` va faol `DepartmentMembership` tekshiruvi)
- `backend/apps/announcements/serializers.py` (`CreateAnnouncementSerializer`, `AnnouncementManagementResponseSerializer`, `StudentAnnouncementFeedSerializer`)
- `backend/apps/announcements/views.py` (`StandardAnnouncementPagination`, `AnnouncementCreateView`, `AnnouncementPublishView`, `AnnouncementArchiveView`, `StudentAnnouncementFeedView`, `StudentAnnouncementDetailView`)
- `backend/apps/announcements/urls.py` (`/api/v1/announcements/`, `/api/v1/announcements/<id>/publish/`, `/api/v1/announcements/<id>/archive/`)
- `backend/apps/announcements/me_urls.py` (`/api/v1/me/announcements/`, `/api/v1/me/announcements/<id>/`)
- `backend/config/urls.py` (`apps.announcements.urls` va `apps.announcements.me_urls` ulandi)
- `backend/apps/announcements/tests.py` (`AnnouncementsRESTAPITests` — 3 ta kompleks API va xavfsizlik testi, `apps.announcements` da jami 7 ta test, butun loyiha bo'yicha 94 ta test)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `POST /api/v1/announcements/` — vakolatli bo'lim xodimi JWT orqali qoralama e'lon yaratadi; `author` har doim `request.user` dan olinadi (mijozdan kelgan `author` e'tiborsiz qoldiriladi); barcha tanlangan guruh/talaba manzillari tekshiriladi va dublikatlar oldi olinadi.
2. `POST /api/v1/announcements/{id}/publish/` — qoralamani chop etadi; takroriy chop etish va manzilsiz chop etish `400 Bad Request` bilan bloklanadi.
3. `POST /api/v1/announcements/{id}/archive/` — e'lonni arxivlaydi.
4. `GET /api/v1/me/announcements/` — talaba uchun barcha bo'limlardan kelgan e'lonlarning yagona, sahifalangan (`page`, `page_size`) va eng yangilaridan boshlab tartiblangan lentasini N+1 so'rovlarsiz (doimiy 3 ta SQL so'rovi) qaytaradi.
5. `GET /api/v1/me/announcements/{id}/` — faqat ruxsat etilgan qabul qiluvchi talabaga e'lon tafsilotini qaytaradi; qoralama, arxivlangan yoki boshqalarga mo'ljallangan e'lonlar `403 Forbidden` bilan rad etiladi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py test apps.announcements`: `Ran 7 tests in 9.068s — OK`
- `python manage.py test apps.announcements apps.grading apps.attendance apps.timetable apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 94 tests in 230.318s — OK`
- `flake8 --max-line-length 100 --extend-ignore E203 backend/apps/announcements backend/config/urls.py`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 17A] — Notifications Database Foundation
- **Sana:** 2026-11-16
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/notifications/__init__.py`
- `backend/apps/notifications/apps.py` (`NotificationsConfig`)
- `backend/apps/notifications/models.py` (`Device`, `Notification`, `NotificationReceipt`)
- `backend/apps/notifications/admin.py` (`DeviceAdmin`, `NotificationAdmin`, `NotificationReceiptAdmin`, `NotificationReceiptInline`)
- `backend/apps/notifications/tests.py` (`NotificationsFoundationTests` — 3 ta kompleks test, jami loyiha bo'yicha 97 ta test)
- `backend/apps/notifications/migrations/__init__.py`
- `backend/apps/notifications/migrations/0001_initial.py`
- `backend/config/settings/base.py` (`LOCAL_APPS` ga `apps.notifications.apps.NotificationsConfig` qo'shildi)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. `apps.notifications` ilovasi hamda `Device`, `Notification` va `NotificationReceipt` modellari yaratildi.
2. `Device` modelida foydalanuvchiga bir nechta Android/iOS qurilmalarni ulash, unikal `fcm_token` ni saqlash va tokenni `__str__` hamda `DeviceAdmin` ko'rinishlarida (`exclude = ["fcm_token"]`) yashirish ta'minlandi.
3. `Notification` modeli `announcements.Announcement` bilan `OneToOneField(on_delete=models.PROTECT)` orqali bog'lanib, bitta e'lon uchun dublikat bildirishnoma yaratilishining oldi olindi va tarix himoyalandi.
4. `NotificationReceipt` modelida `(notification, student)` unikal juftligi, e'lon chop etilgan vaqtdagi qabul qiluvchilar surati hamda har bir talaba uchun mustaqil `read_at` (Read/Unread) holati joriy etildi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py makemigrations notifications` & `migrate`: `0001_initial.py` lokal SQLite da qo'llandi
- `python manage.py test apps.notifications apps.announcements apps.grading apps.attendance apps.timetable apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 97 tests in 245.489s — OK`
- `flake8 --max-line-length 100 --extend-ignore E203 backend/apps/notifications backend/config/settings/base.py`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 17B] — Notifications REST API
- **Sana:** 2026-11-16
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/notifications/services.py` (`resolve_announcement_recipient_student_ids`, `create_notification_for_announcement`, `get_student_notification_receipts`, `get_student_unread_count`, `mark_receipt_as_read`, `register_or_update_device`, `deactivate_user_device`)
- `backend/apps/announcements/services.py` (`publish_announcement` ichida `transaction.atomic()` orqali `create_notification_for_announcement` chaqirildi)
- `backend/apps/notifications/serializers.py` (`StudentNotificationReceiptSerializer`, `RegisterDeviceSerializer`, `DeviceResponseSerializer`)
- `backend/apps/notifications/views.py` (`StandardNotificationPagination`, `StudentNotificationListView`, `StudentNotificationMarkReadView`, `StudentNotificationUnreadCountView`, `UserDeviceRegisterView`, `UserDeviceDeactivateView`)
- `backend/apps/notifications/me_urls.py` (`/api/v1/me/notifications/`, `/api/v1/me/notifications/unread-count/`, `/api/v1/me/notifications/<id>/read/`, `/api/v1/me/devices/`, `/api/v1/me/devices/<id>/`)
- `backend/config/urls.py` (`apps.notifications.me_urls` ulandi)
- `backend/apps/notifications/tests.py` (`NotificationsIntegrationAndAPITests` — 3 ta kompleks integratsion test, `apps.notifications` da jami 6 ta test, butun loyiha bo'yicha 100 ta test)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`, `docs/API_CONTRACTS.md`

#### 2. Amalga oshirilgan ishlar
1. E'lon chop etilganda (`publish_announcement`) `transaction.atomic()` ichida 1 ta `Notification` va barcha mos faol talabalar (barcha talabalar, bir nechta guruhlar va/yoki alohida talabalar kesishmasida takrorlanishlarsiz) uchun `NotificationReceipt` yozuvlari yaratilishi ta'minlandi; xatolikda to'liq rollback ishlaydi.
2. `GET /api/v1/me/notifications/` — talabaning bildirishnomalar qutisi sahifalangan va eng yangilaridan boshlab N+1 so'rovlarsiz (doimiy 3 ta SQL so'rovi) qaytarildi; arxivlangan e'lonlar mazmuni yashirildi.
3. `PATCH /api/v1/me/notifications/{id}/read/` va `GET /api/v1/me/notifications/unread-count/` — faqat talabaning o'z bildirishnomalari uchun Read/Unread boshqaruvi yaratildi.
4. `POST /api/v1/me/devices/` va `DELETE /api/v1/me/devices/{id}/` — FCM tokenni ro'yxatdan o'tkazish/yangilash va o'z qurilmasini nofaol qilish (`fcm_token` javobda hech qachon qaytarilmasdan) joriy etildi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py test apps.notifications apps.announcements`: `Ran 13 tests in 14.650s — OK`
- `python manage.py test apps.notifications apps.announcements apps.grading apps.attendance apps.timetable apps.academics apps.access_control apps.organization apps.accounts apps.core`: `Ran 100 tests in 248.305s — OK`
- `flake8 --max-line-length 100 --extend-ignore E203 backend/apps/notifications backend/apps/announcements backend/config/urls.py`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q.

---

### [TASK 17B.1] — Neon PostgreSQL Integration
- **Sana:** 2026-11-16
- **Mas'ul:** PM / Django Backend & Database Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/config/settings/base.py` (`CONN_HEALTH_CHECKS = True` va `OPTIONS['sslmode'] = env('DB_SSLMODE', default='require')` qo'shildi)
- `backend/.env.example` (`DATABASE_URL`, `CONN_MAX_AGE`, `DB_SSLMODE=require` hujjatlashtirildi)
- `backend/.env` (faqat lokal muhitda yaratildi, Git ga qo'shilmaydi — Neon `development` branch `DATABASE_URL` bilan sozlandi)
- `backend/apps/core/tests.py` (`PostgreSQLBehaviorTests`: tranzaksiya rollback, DB darajasidagi qisman unikal cheklovlar `IntegrityError`, `select_for_update()` qator qulflash va SSL konfiguratsiya testlari qo'shildi)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`

#### 2. Amalga oshirilgan ishlar
1. Django backend Neon `development` branch (`PostgreSQL 18.7`) ga `DATABASE_URL` va majburiy SSL (`sslmode=require`) orqali ulandi; mavjud lokal `db.sqlite3` fayliga tegilmadi.
2. Neon `neondb` bazasiga barcha 41 ta migratsiya muvaffaqiyatli qo'llandi va 44 ta PostgreSQL jadvali yaratildi.
3. Izolyatsiya qilingan `test_neondb` bazasida PostgreSQL tranzaksiyalar, qisman unikal indekslar, `select_for_update()` qator qulflash hamda barcha 10 ta ilovaning 104 ta testi muvaffaqiyatli tekshirildi.

#### 3. Test va tekshiruv natijalari
- `python manage.py check --database default`: `System check identified no issues (0 silenced)`
- `python manage.py migrate` (Neon `neondb`): barcha migratsiyalar `OK` (44 ta jadval, 0 ta qo'llanmagan migratsiya)
- `python manage.py test apps.core` (Neon `test_neondb`): `Ran 6 tests in 10.963s — OK`
- `python manage.py test apps.notifications apps.announcements apps.grading apps.attendance apps.timetable apps.academics apps.access_control apps.organization apps.accounts apps.core` (Neon `test_neondb`): **`Ran 104 tests in 1415.651s — OK`**
- `flake8 --max-line-length 100 --extend-ignore E203 backend/apps/core backend/config/settings/base.py`: 0 xatolik

#### 4. To'siqlar (Blockers)
- To'siqlar yo'q. PostgreSQL moslik muammolari aniqlanmadi.

---

### [GitHub Team Setup] — Git, `.gitignore`, Branching va CI Tayyorgarligi
- **Sana:** 2026-11-16
- **Mas'ul:** Git & DevOps Lead
- **Holat:** Tayyorlandi (Foydalanuvchi tasdig'i bilan commit/push kutilmoqda)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `D:/ASYNEX/.git/` (`git init -b main` orqali alohida lokal Git repozitoriyasi ishga tushirildi)
- `.gitignore` (Firebase service account JSON, kalit/sertifikatlar `*.pem`, `*.key`, `*.p12`, `*.jks`, `secrets/`, `credentials*.json` qoidalari qo'shildi)
- `.github/workflows/backend-ci.yml` (PR va push uchun avtomatik `flake8`, `manage.py check` va `manage.py test` CI jarayoni qo'shildi)
- `CONTRIBUTING.md` (Flutter va React dasturchilar uchun klonlash, papka chegaralari, Issue/PR ish jarayoni qo'shildi)
- `docs/PROGRESS.md`

#### 2. Tekshiruv natijalari
- `git status --ignored -s`: `backend/.env`, `backend/db.sqlite3`, `backend/.venv/`, `__pycache__/` to'liq ignore qilingan.
- `git add --dry-run .`: hech qanday maxfiy fayl stage bo'lmasligi tasdiqlandi.
- Avtomatik `commit` va `push` qoidaga ko'ra bajarilmadi (foydalanuvchi tasdig'ini kutmoqda).

---

### [CI Flake8 Fix] — GitHub Actions CI Flake8 (`E501`) Tuzatish (`fix/backend-ci-flake8`)
- **Sana:** 2026-11-16
- **Mas'ul:** Git & DevOps / Backend Lead
- **Holat:** PR uchun tayyor (`fix/backend-ci-flake8` tarmog'ida, commit/push tasdiqini kutmoqda)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/.flake8` (`max-line-length = 100`, `extend-ignore = E203`, `*/migrations/*` istisno qilindi)
- `.github/workflows/backend-ci.yml` (`flake8 --config .flake8 apps config` ga moslashtirildi)
- `backend/apps/academics/{models.py,tests.py}`, `backend/apps/access_control/{models.py,services.py,tests.py}`, `backend/apps/accounts/{models.py,tests.py}`, `backend/apps/attendance/{models.py,services.py,views.py,tests.py}`, `backend/apps/organization/tests.py`, `backend/apps/timetable/{models.py,tests.py}` (100 belgidan oshgan 27 ta qator mantiqni o'zgartirmasdan qisqartirildi)
- `docs/PROGRESS.md`

#### 2. Test va tekshiruv natijalari
- `flake8 --config .flake8 apps config`: 0 xatolik
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py test apps.core apps.accounts apps.organization apps.access_control apps.academics apps.timetable apps.attendance apps.grading apps.announcements apps.notifications` (izolyatsiya qilingan SQLite da): **`Ran 104 tests in 249.423s — OK`**

---

### [TASK 17C Step 1] — Firebase Admin SDK Setup (`feat/backend-firebase-fcm`)
- **Sana:** 2026-11-16
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/requirements/base.txt` (`firebase-admin>=6.5.0` qo'shildi va `.venv` ga `firebase-admin==7.8.0` o'rnatildi)
- `backend/.env.example` (`FIREBASE_CREDENTIALS_PATH` namunasi qo'shildi)
- `backend/config/settings/base.py` (`FIREBASE_CREDENTIALS_PATH` o'zgaruvchisi `.env` dan o'qiladigan qilindi)
- `backend/apps/notifications/firebase.py` (`resolve_firebase_credentials_path`, `is_firebase_initialized`, `initialize_firebase_app`)
- `backend/apps/notifications/apps.py` (`NotificationsConfig.ready()` da xavfsiz Firebase initsializatsiyasi ulandi)
- `backend/apps/notifications/tests.py` (`FirebaseSDKSetupTests` — 3 ta yangi test, jami `apps.notifications` da 9 ta test)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`

#### 2. Test va tekshiruv natijalari
- `flake8 --config .flake8 apps config`: 0 xatolik
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py test apps.notifications` (izolyatsiya qilingan SQLite da): `Ran 9 tests in 5.624s — OK`
- Push-bildirishnomalar yuborilmadi, maxfiy kalitlar loglanmadi.

---

### [TASK 17C Step 2] — FCM Push Sender Service (`feat/backend-firebase-fcm`)
- **Sana:** 2026-11-16
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (Muvaffaqiyatli tekshirildi)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/notifications/fcm.py` (`send_notification_push`, `_chunk_tokens`, `_is_invalid_token_error`, `FCM_MULTICAST_BATCH_SIZE = 500`)
- `backend/apps/notifications/services.py` (`send_notification_push` qayta eksport qilindi)
- `backend/apps/notifications/tests.py` (`FCMPushSenderTests` — 4 ta mock qilingan FCM testi, jami `apps.notifications` da 13 ta test)
- `docs/PROGRESS.md`, `docs/ARCHITECTURE.md`

#### 2. Amalga oshirilgan ishlar
1. Faqat `published` holatidagi e'lonlar uchun `NotificationReceipt` lar orqali qabul qiluvchilarning faol `Device` lariga 500 talik paketlarda (`send_each_for_multicast`) push yuboruvchi `send_notification_push` xizmati yaratildi.
2. Yaroqsiz/ro'yxatdan o'chgan tokenlar (`UnregisteredError`, `InvalidArgumentError`, `SenderIdMismatchError`) aniqlanganda tegishli `Device` avtomatik nofaol (`is_active=False`) qilinadi; `Notification` va `NotificationReceipt.read_at` holatlari xatolarda ham saqlanib qoladi.
3. Tarmoqqa murojaat qilmaydigan `dry_run=True` rejimi qo'shildi; `publish_announcement` ga avtomatik ulash hali yoqilmadi.

#### 3. Test va tekshiruv natijalari
- `flake8 --config .flake8 apps config`: 0 xatolik
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py test apps.notifications` (mock qilingan FCM va izolyatsiya qilingan SQLite da): `Ran 13 tests in 8.734s — OK`

---

### [TASK 17C Final Verification] — Yakuniy Backend Tekshiruvi (`feat/backend-firebase-fcm`)
- **Sana:** 2026-11-16
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (PR uchun tayyor, commit/push tasdiqini kutmoqda)

#### 1. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/notifications/fcm.py` (`_is_invalid_token_error` kuchaytirildi: umumiy `InvalidArgumentError` xatoliklari faol qurilma tokenini nofaol qilmasligi ta'minlandi; faqat aniq token bilan bog'liq xatolarda token o'chiriladi)
- `backend/apps/notifications/tests.py` (`test_general_invalid_argument_error_does_not_deactivate_valid_token` qo'shildi, jami `apps.notifications` da 14 ta test)
- `docs/PROGRESS.md`

#### 2. Test va tekshiruv natijalari
- `flake8 --config .flake8 apps config`: 0 xatolik
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py test apps.core apps.accounts apps.organization apps.access_control apps.academics apps.timetable apps.attendance apps.grading apps.announcements apps.notifications` (izolyatsiya qilingan test bazasida): **`Ran 112 tests in 247.724s — OK`**
- Xavfsizlik tekshiruvi: `.env`, Firebase service account JSON va FCM tokenlari hech qayerda loglanmagan va Git ga qo'shilmagan.

---

### [TASK 17C CI Fix] — Cross-Platform Firebase Path va CI Testlari (`feat/backend-firebase-fcm`)
- **Sana:** 2026-11-16
- **Mas'ul:** PM / Django Backend Lead
- **Holat:** Yakunlangan (commit/push tasdiqini kutmoqda)

#### 1. Sabab va yechim
- Linux muhitida (`ubuntu-latest` CI) Python'ning `os.path.expandvars` funksiyasi Windows uslubidagi `%USERPROFILE%` o'zgaruvchisini ochmaydi va `\` belgisini papka ajratuvchisi emas, oddiy belgi sifatida ko'radi.
- `backend/apps/notifications/firebase.py` da `%VAR%` va `$VAR`/`${VAR}` o'zgaruvchilarini har ikkala OS da ochuvchi `_expand_cross_platform_env_vars` yordamchisi qo'shildi hamda `os.name != "nt"` bo'lganda `\` -> `/` normallashtirildi.
- `backend/apps/notifications/tests.py` da haqiqiy credential fayliga bog'liqlik olib tashlandi (`tempfile.TemporaryDirectory` va mock orqali), POSIX/`os.name == "posix"` testlari qo'shildi va `FCMPushSenderTests` dagi batch tartibi deterministik bo'lmagan holat tuzatildi.

#### 2. Yaratilgan va o'zgartirilgan fayllar
- `backend/apps/notifications/firebase.py`
- `backend/apps/notifications/tests.py`
- `docs/ARCHITECTURE.md`
- `docs/PROGRESS.md`

#### 3. Test va tekshiruv natijalari
- `flake8 --config .flake8 apps config`: 0 xatolik
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py test apps.core apps.accounts apps.organization apps.access_control apps.academics apps.timetable apps.attendance apps.grading apps.announcements apps.notifications` (izolyatsiya qilingan test bazasida): **`Ran 112 tests in 275.502s — OK`**

---

### [TASK 19A] — Prepare Django for Render Staging (`feat/backend-render-staging`)
- **Sana:** 2026-11-17
- **Mas'ul:** DevOps / Backend Lead
- **Holat:** Yakunlangan (commit/push tasdiqini kutmoqda)

#### 1. Bajarilgan ishlar
- `backend/config/settings/production.py` Render staging/production uchun mustahkamlandi:
  - Kuchli `SECRET_KEY` (>= 50 belgi, `django-insecure-` emas) va `DATABASE_URL` majburiy tekshiruvi qo'shildi (`ImproperlyConfigured`).
  - `RENDER_EXTERNAL_HOSTNAME`, `CSRF_TRUSTED_ORIGINS`, `USE_X_FORWARDED_HOST=True` va `SECURE_REDIRECT_EXEMPT=[r"^api/v1/health/$"]` qo'shildi.
  - Django 5.2 ga mos `STORAGES` (`CompressedManifestStaticFilesStorage` + WhiteNoise) sozlandi.
- `docs/RENDER_DEPLOYMENT.md` yaratildi: Render Web Service sozlamalari, Build/Start buyruqlari, environment o'zgaruvchilari, Neon staging branch va xavfsiz migratsiya tartibi hujjatlashtirildi.

#### 2. Yaratilgan va o'zgartirilgan fayllar
- `backend/config/settings/production.py`
- `docs/RENDER_DEPLOYMENT.md`
- `docs/PROGRESS.md`

#### 3. Test va tekshiruv natijalari
- `flake8 --config .flake8 apps config`: tekshirildi
- `python manage.py check` (development) va `python manage.py check --deploy --settings=config.settings.production`: `System check identified no issues (0 silenced)`
- To'liq backend test to'plami (112 ta test, izolyatsiya qilingan `sqlite:///:memory:` bazasida): tekshirildi

---

### [MOBILE 01] — Flutter Student Activation & JWT Authentication (`feat/mobile-auth`, Issue #4)
- **Sana:** 2026-11-18
- **Mas'ul:** Ozodbek (Flutter Mobile)
- **Holat:** Yakunlangan (PR review kutmoqda)

#### 1. Bajarilgan ishlar
- `mobile/` ichida Flutter loyihasi yaratildi (`asynex_mobile`, Android + iOS).
- Ekranlar: Splash (sessiyani tiklash), Login, Akkauntni faollashtirish, Dashboard placeholder (logout bilan).
- `ApiClient`: `Bearer` token qo'shadi, `401` da bitta `refresh` so'rovi bilan tokenni yangilab so'rovni qaytaradi (rotation + bir vaqtdagi 401 lar uchun yagona refresh), refresh ham yaroqsiz bo'lsa sessiyani tozalaydi.
- Tokenlar `flutter_secure_storage` (Keychain / EncryptedSharedPreferences) da saqlanadi.
- API manzili `--dart-define=API_BASE_URL=...` orqali sozlanadi; backend bo'lmasa `--dart-define=USE_MOCK_API=true` kontraktga mos mock server ishlatadi.
- Root `.gitignore` dagi Python `lib/` qoidasi `mobile/lib/` ni yashirib qo'ygan edi — `!mobile/lib/` istisnosi qo'shildi.

#### 2. Yaratilgan va o'zgartirilgan fayllar
- `mobile/` (Flutter loyihasi: `lib/`, `test/`, `android/`, `ios/`, `pubspec.yaml`, `README.md`)
- `.gitignore`
- `docs/PROGRESS.md`

#### 3. Test va tekshiruv natijalari
- `flutter analyze`: `No issues found!`
- `flutter test`: **18/18 passed** (model, ApiClient refresh, repository, controller, widget testlari); `live_backend_test.dart` sozlanmaganda skip.
- `flutter build ios --simulator --debug`: muvaffaqiyatli.
- Lokal backend (SQLite) bilan E2E: activate → login → me → 401 → refresh → me → logout → eski refresh `401` — **passed**.
- `python manage.py check`: 0 issues; `python manage.py test apps.accounts`: 22 tests OK (backend kodi o'zgartirilmagan).

#### 4. To'siqlar va keyingi qadamlar
- Figma dizaynlari hali berilmagan — UI Material 3 asosida, dizayn kelgach moslashtiriladi.
- Keyingi: Kunlik dars jadvali ekrani (`GET /api/v1/me/timetable/`).

---

### [MOBILE 02] — Flutter Student Daily Timetable & Mobile CI (`feat/mobile-timetable`, Issue #9)
- **Sana:** 2026-11-24
- **Mas'ul:** Ozodbek (Flutter Mobile)
- **Holat:** Yakunlangan (PR review kutmoqda)

#### 1. Bajarilgan ishlar
- Dars jadvali ekrani (`features/timetable/`): kunlik darslar, oldingi/keyingi kun, kalendardan sana tanlash, "Bugun" tugmasi, pull-to-refresh, yuklanish/bo'sh/xato holatlari (qayta urinish bilan). Dashboard'dan ochiladi.
- Har bir darsda faqat API bergan maydonlar: vaqt, para raqami, fan nomi/kodi, o'qituvchilar, xona (kod · nom · bino), guruh kodlari (umumiy darsda bir nechta chip).
- `GET /api/v1/me/timetable/?date=YYYY-MM-DD` mavjud `ApiClient` orqali (JWT + avtomatik refresh). Modellar `StudentTimetableLessonSerializer` ga mos.
- Tez sana almashtirishda eski javob yangi sanani ustidan yozib yubormaydi (request id).
- Sessiya tugasa (logout yoki refresh xatosi) ustidagi ekranlar yopilib, Login ekraniga qaytiladi.
- Mock rejim: `lib/core/network/mock/mock_timetable.dart` (faqat `USE_MOCK_API=true` da) — Yakshanba bo'sh, Chorshanbada 3 guruhli umumiy dars; `MockBackend` 400/401/500 javoblarini ham taqlid qiladi.
- `.github/workflows/mobile-ci.yml`: `develop`/`main` ga PR (faqat `mobile/**` yoki workflow o'zgarsa) — Flutter 3.47.5, Java 17, `pub get → analyze → test → build apk --debug`. Backend CI o'zgartirilmadi.

#### 2. Yaratilgan va o'zgartirilgan fayllar
- `mobile/lib/features/timetable/**`, `mobile/lib/core/di/services_scope.dart`, `mobile/lib/core/network/mock/mock_timetable.dart`
- `mobile/lib/core/network/mock_backend.dart`, `mobile/lib/app.dart`, `mobile/lib/main.dart`, `mobile/lib/features/dashboard/dashboard_screen.dart`
- `mobile/test/timetable_test.dart`, `mobile/test/helpers.dart`, `mobile/test/auth_widget_test.dart`, `mobile/test/live_backend_test.dart`
- `mobile/README.md`, `.github/workflows/mobile-ci.yml`, `docs/PROGRESS.md`

#### 3. Test va tekshiruv natijalari
- `flutter analyze`: `No issues found!`
- `flutter test`: **35 passed** (17 ta yangi timetable testi + 18 ta mavjud auth testi), 2 ta live test sozlanmaganda skip.
- `flutter build apk --debug`: muvaffaqiyatli (`app-debug.apk`).
- Lokal Django (SQLite, test ma'lumot bilan) E2E: 2026-11-23 (Dushanba) — 2 dars, `[23E, 23F]` umumiy dars to'g'ri o'qildi; 2026-11-22 (Yakshanba) — bo'sh; buzilgan access token → refresh → qayta so'rov ishladi.
- Render staging: `/health/` 200, `/me/timetable/` tokensiz 401 (endpoint deploy qilingan).

#### 4. To'siqlar va keyingi qadamlar
- Staging talaba akkaunti berilmagan — staging'da autentifikatsiyalangan tekshiruv hali qilinmadi. Akkaunt kelganda: `mobile/README.md` dagi `live_backend_test.dart --plain-name timetable` buyrug'i.
- Mobile CI birinchi marta shu PR da ishga tushadi.

---

### [MOBILE 03] — Flutter Student Attendance (`feat/mobile-attendance`, Issue #11)
- **Sana:** 2026-11-30
- **Mas'ul:** Ozodbek (Flutter Mobile)
- **Holat:** Yakunlangan (commit/PR kutilmoqda)

#### 1. Bajarilgan ishlar
- API kontrakti tekshirildi: `GET /api/v1/me/attendance/` (`IsAuthenticated` + `IsAuthenticatedStudent`), ixtiyoriy `date` yoki `date_from`/`date_to` (`start_date`/`end_date`) filtrlari. Javob: `count`, `summary {present, absent, late, excused}`, `records[]` (`id, session_id, lesson_date, weekday, weekday_name, period_number, start_time, end_time, subject_code, subject_name, course_offering_code, room_code, status, status_code, note, updated_at`). Backend serializer/view bilan mos — bo'shliq topilmadi, backend o'zgartirilmadi.
- Davomat ekrani (`features/attendance/`): statistika kartasi (backend `summary`), sanalar bo'yicha guruhlangan yozuvlar (vaqt, para, fan, xona, holat belgisi, o'qituvchi izohi), davr filtri (Barchasi / 7 kun / 30 kun / Oraliq — `date_from`/`date_to` orqali), pull-to-refresh, yuklanish/bo'sh/xato holatlari (qayta urinish bilan). Dashboard'dan ochiladi ("Tez orada" ro'yxatidan chiqarildi).
- Holat belgilari rang + ikonka + matn bilan: Qatnashgan / Kechikkan / Sababli / Qatnashmagan; noma'lum holat ilovani yiqitmaydi.
- Mavjud `ApiClient` (JWT + avtomatik refresh) qayta ishlatildi; tez filtr almashtirishda eski javob e'tiborsiz qoldiriladi.
- Mock rejim: `core/network/mock/mock_attendance.dart` + `MockBackend` da `/me/attendance/` (filtrlash, `summary`, 400/403/500 javoblari).
- Umumiy holat vidjetlari `core/widgets/state_views.dart` ga chiqarildi (Timetable ham shuni ishlatadi, xatti-harakati o'zgarmadi).

#### 2. Yaratilgan va o'zgartirilgan fayllar
- Yangi: `mobile/lib/features/attendance/**`, `mobile/lib/core/network/mock/mock_attendance.dart`, `mobile/lib/core/widgets/state_views.dart`, `mobile/test/attendance_test.dart`
- O'zgartirilgan: `mobile/lib/core/network/mock_backend.dart`, `mobile/lib/core/di/services_scope.dart`, `mobile/lib/app.dart`, `mobile/lib/main.dart`, `mobile/lib/features/dashboard/dashboard_screen.dart`, `mobile/lib/features/timetable/presentation/timetable_screen.dart`, `mobile/test/helpers.dart`, `mobile/test/auth_widget_test.dart`, `mobile/test/timetable_test.dart`, `mobile/README.md`, `docs/PROGRESS.md`

#### 3. Test va tekshiruv natijalari
- `flutter analyze`: `No issues found!`
- `flutter test`: **56 passed** (21 ta yangi attendance testi + mavjud auth/timetable testlari), 2 ta live test sozlanmaganda skip.
- `flutter build apk --debug`: muvaffaqiyatli (`app-debug.apk`).
- `python manage.py check`: 0 issues; `python manage.py test apps.attendance`: 9 tests OK (lokal SQLite, backend kodi o'zgartirilmagan).
- iOS Simulator (iPhone 17 Pro, `USE_MOCK_API=true`), yorug' va qorong'i rejim: login → Dashboard → Davomat; statistika yig'indisi `count` ga teng; "7 kun" va "Oraliq" (16–18-noyabr) filtrlari to'g'ri yozuvlarni qaytardi. Topilgan 2 ta vizual kamchilik tuzatildi: statistikadagi "Qatnashmagan" yorlig'i kesilib qolayotgan edi; tanlangan "Oraliq" chipidagi ikonka xira ko'rinayotgan edi.

#### 4. To'siqlar va keyingi qadamlar
- Staging talaba akkaunti hali yo'q — davomat haqiqiy backendda (live) tekshirilmadi.
- Android emulatorda alohida ko'rilmadi (APK build muvaffaqiyatli).
- Sana tanlash oynasi (DatePicker) inglizcha — ilovada `flutter_localizations` yo'q (Dars jadvalida ham shunday), alohida vazifa sifatida qilinishi mumkin.

---

### [MOBILE 04] — Flutter Student Grades & Academic Results (`feat/mobile-grades`, Issue #13)
- **Sana:** 2026-11-30
- **Mas'ul:** Ozodbek (Flutter Mobile)
- **Holat:** Yakunlangan (commit/PR kutilmoqda)

#### 1. Bajarilgan ishlar
- API kontrakti tekshirildi: `GET /api/v1/me/grades/` (`IsAuthenticated` + `IsAuthenticatedStudent`), ixtiyoriy `academic_term` (yoki `term`) filtri. Javob: `count`, `total_credits_awarded`, `gpa` (hozircha har doim `null`), `courses[]` (kurs, `assessments[]`, `final_grade` yoki `null`). Decimal maydonlar (`score`, `max_score`, `numeric_score`) satr ko'rinishida keladi; `numeric_score`, `letter_grade`, `credits_awarded`, `subject_credits` bo'sh bo'lishi mumkin. Backend o'zgartirilmadi.
- Baholar ekrani (`features/grades/`): umumiy ko'rsatkichlar (kurslar soni, olingan kredit, GPA faqat backend qiymat qaytarsa), kurs kartalari (fan nomi/kodi, kurs kodi, semestr, kredit, yozilish holati), yakuniy natija (harf baho, ball, kredit, izoh yoki "Yakuniy baho hali qo'yilmagan"), kurs ostida oraliq baholar (nomi, turi, ball / maksimal ball + progress bar, izoh, yangilangan sana). Yuklanish/bo'sh/xato holatlari, "Qayta urinish", pull-to-refresh. Dashboard'dan ochiladi.
- Semestr filtri: alohida semestrlar API si yo'q, shuning uchun tanlov ro'yxati filtrsiz javobdagi `academic_term_id/name` dan olinadi (hardcode yo'q); tanlanganda `?academic_term=<id>` bilan qayta yuklanadi.
- GPA hisoblanmaydi va o'ylab topilmaydi.
- Mock rejim: `core/network/mock/mock_grades.dart` + `MockBackend` da `/me/grades/` (semestr filtri, kreditlarni qayta hisoblash, 400/403/500).

#### 2. Yaratilgan va o'zgartirilgan fayllar
- Yangi: `mobile/lib/features/grades/**`, `mobile/lib/core/network/mock/mock_grades.dart`, `mobile/test/grades_test.dart`
- O'zgartirilgan: `mobile/lib/core/network/mock_backend.dart`, `mobile/lib/core/di/services_scope.dart`, `mobile/lib/app.dart`, `mobile/lib/main.dart`, `mobile/lib/features/dashboard/dashboard_screen.dart`, `mobile/test/helpers.dart`, `mobile/test/auth_widget_test.dart`, `mobile/test/timetable_test.dart`, `mobile/test/attendance_test.dart`, `mobile/README.md`, `docs/PROGRESS.md`

#### 3. Test va tekshiruv natijalari
- `flutter analyze`: `No issues found!`
- `flutter test`: **76 passed** (20 ta yangi grades testi + mavjud auth/timetable/attendance testlari), 2 ta live test sozlanmaganda skip.
- `flutter build apk --debug`: muvaffaqiyatli.
- `python manage.py check`: 0 issues; `python manage.py test apps.grading`: 10 tests OK (backend kodi o'zgartirilmagan).
- iOS Simulator (iPhone 17 Pro, `USE_MOCK_API=true`), yorug' va qorong'i rejim: Dashboard → Baholar; GPA yashirin; semestr tanlanganda 6 → 3 kurs; yakuniy baho (B+, A), baho kiritilmagan va kredit ko'rsatilmagan kurslar to'g'ri ko'rindi.

#### 4. To'siqlar va keyingi qadamlar
- Staging talaba akkaunti hali yo'q — baholar haqiqiy backendda (live) tekshirilmadi.
- Semestrlar ro'yxati uchun alohida API (`GET /api/v1/academics/terms/` — TEAM_API_HANDOFF da MISSING) yo'q; hozirgi yechim talabaning o'z kurslaridagi semestrlarni ko'rsatadi.
- GPA backendda tasdiqlangach, ekran uni avtomatik ko'rsatadi (kod tayyor).

---

### [MOBILE 05] — Flutter Student Notifications Inbox & Unread Badge (`feat/mobile-notifications`, Issue #15)
- **Sana:** 2026-12-01
- **Mas'ul:** Ozodbek (Flutter Mobile)
- **Holat:** Yakunlangan (commit/PR kutilmoqda)

#### 1. Bajarilgan ishlar
- API kontrakti tekshirildi (`backend/apps/notifications/views.py`, `serializers.py`): `GET /api/v1/me/notifications/?page=&page_size=` (DRF `PageNumberPagination`: `count, next, previous, results`; standart 20, maks. 100; mavjud bo'lmagan sahifa → `404`), `GET /api/v1/me/notifications/unread-count/` → `{unread_count}`, `PATCH /api/v1/me/notifications/{id}/read/` (tanasiz, idempotent, yangilangan elementni qaytaradi). `id` — talabaning receipt ID si. Arxivlangan e'lonlarda backend `title = "Archived Announcement"`, `message = ""`, `is_archived = true` qaytaradi. Backend o'zgartirilmadi.
- `ApiClient` ga `patch()` qo'shildi (mavjud JWT + avtomatik refresh mexanizmi bilan).
- Bildirishnomalar ekrani (`features/notifications/`): sarlavha, xabar (2 qator), bo'lim (nomi + kodi), yaratilgan sana/vaqt; o'qilmaganlar rangli fon, qalin sarlavha va nuqta bilan ajraladi; AppBar'da "N ta o'qilmagan". Yuklanish / bo'sh / xato (qayta urinish) holatlari, pull-to-refresh, cheksiz scroll bilan pagination (keyingi sahifa xatosida ro'yxat saqlanadi va "Qayta urinish" chiqadi; takrorlanuvchi elementlar id bo'yicha filtrlanadi).
- Tafsilot ekrani: barcha mavjud ma'lumotlar, o'qilgan vaqti; ochilganda o'qilmagan bo'lsa avtomatik `PATCH .../read/` yuboriladi, xatoda SnackBar ("Qayta" tugmasi bilan).
- Badge: ilova bo'ylab yagona `UnreadCountController` (`ServicesScope` orqali). Dashboard ochilganda va Bildirishnomalar ekraniga kirilganda serverdan yangilanadi; o'qilganda darhol kamayadi va serverdan qayta tekshiriladi; logout'da tozalanadi. Dashboard'da AppBar qo'ng'iroqchasi badge bilan va "Bildirishnomalar" kartasi.
- Arxivlangan e'lonlar: backend bergan sarlavha ko'rsatiladi, matn so'ralmaydi, "Arxivlangan" belgisi va izoh chiqadi; bo'sh xabarli oddiy bildirishnoma ham to'g'ri ko'rsatiladi.
- Mock rejim: `core/network/mock/mock_notifications.dart` (27 ta element, 4 o'qilmagan, arxivlanganlar) + `MockBackend` da uchala endpoint (pagination, 404/500 taqlidi, holatni saqlash).
- Out of scope (qilinmadi): "barchasini o'qilgan qilish", FCM push / qurilma ro'yxatdan o'tkazish, backend o'zgarishlari.

#### 2. Yaratilgan va o'zgartirilgan fayllar
- Yangi: `mobile/lib/features/notifications/**` (data, application, presentation), `mobile/lib/core/network/mock/mock_notifications.dart`, `mobile/test/notifications_test.dart`
- O'zgartirilgan: `mobile/lib/core/network/api_client.dart`, `mobile/lib/core/network/mock_backend.dart`, `mobile/lib/core/di/services_scope.dart`, `mobile/lib/app.dart`, `mobile/lib/main.dart`, `mobile/lib/features/dashboard/dashboard_screen.dart`, `mobile/lib/features/timetable/presentation/uz_date_format.dart`, `mobile/test/helpers.dart`, `mobile/test/{auth_widget,timetable,attendance,grades}_test.dart` (yangi konstruktor parametrlari), `mobile/README.md`, `docs/PROGRESS.md`

#### 3. Test va tekshiruv natijalari
- `flutter analyze`: `No issues found!`
- `flutter test`: **101 passed** (25 ta yangi notifications testi + mavjud 76 ta), 2 ta live test sozlanmaganda skip. Issue'dagi barcha ssenariylar qamrab olingan: muvaffaqiyatli yuklash, bo'sh ro'yxat, o'qilgan/o'qilmagan holatlar, mark-as-read (muvaffaqiyatli va xato), API xatosi + qayta urinish, pagination (scroll + keyingi sahifa xatosi), arxivlangan e'lonlar, badge yangilanishi (Dashboard integratsiyasi bilan).
- `flutter build apk --debug`: muvaffaqiyatli (`app-debug.apk`).
- `python manage.py check`: 0 issues; `python manage.py test apps.notifications`: 14 tests OK (lokal SQLite, backend kodi o'zgartirilmagan).
- Kontrakt tekshiruvi: backend test muhitida haqiqiy view'lardan olingan JSON (sahifa, PATCH javobi, arxivlangan element, `unread_count`, noto'g'ri sahifa `404`) mobil modellar bilan muvaffaqiyatli parse qilindi (vaqtinchalik skript, repoga qo'shilmagan).
- iOS Simulator (iPhone 17 Pro, `USE_MOCK_API=true`): login → Dashboard badge "4" → Bildirishnomalar (4 ta o'qilmagan ajralib turadi) → birinchisini ochish → "O'qilgan" → orqaga: badge "3", element o'qilgan ko'rinishda; oxirigacha scroll — 2-sahifa yuklandi (27/27), arxivlangan element to'g'ri ko'rindi.

#### 4. To'siqlar va keyingi qadamlar
- Staging talaba akkaunti hali yo'q — haqiqiy (live) backendga qarshi qurilmada tekshirilmadi.
- Faqat yorug' rejimda va iOS'da vizual ko'rildi; Android emulatorda alohida ko'rilmadi.
- Badge faqat ilova ichidagi harakatlarda yangilanadi; real-time yangilanish FCM integratsiyasi (alohida issue) bilan keladi.

---

### [MOBILE 06] — Flutter Firebase Cloud Messaging (FCM) Push Notifications (`feat/mobile-fcm`, Issue #17)
- **Sana:** 2026-12-01
- **Mas'ul:** Ozodbek (Flutter Mobile)
- **Holat:** Yakunlangan (commit/PR kutilmoqda)

#### 1. Bajarilgan ishlar
- Backend kontrakti tekshirildi (o'zgartirilmadi): `POST /api/v1/me/devices/` (`{"fcm_token","platform"}`, token bo'yicha upsert: yangi → `201`, mavjud → `200`, javobda `fcm_token` yo'q), `DELETE /api/v1/me/devices/{id}/` (`204`, boshqaning qurilmasi → `403`). Push `data` payloadi (`apps/notifications/fcm.py`): `type`, `notification_id`, `announcement_id`.
- `firebase_core` ^5.2.0 va `firebase_messaging` ^17.1.0 qo'shildi. Android: `com.google.gms.google-services` 4.4.2 plugini (faqat `google-services.json` mavjud bo'lsa ulanadi — CI fayl'siz ham build qiladi), `MainActivity.kt` da `asynex_announcements` ("E'lonlar") kanal, manifestda standart kanal. `POST_NOTIFICATIONS` ruxsati plugin orqali qo'shiladi.
- Firebase faqat Android'da ishga tushiriladi; xato bo'lsa ilova push'siz ishlashda davom etadi (`initializeFirebasePush`).
- `PushController`: login'dan keyin ruxsat so'raladi (rad etilsa token yuborilmaydi) → token olinadi → `POST /me/devices/`. Bir sessiyada takroriy so'rov yo'q, bir vaqtdagi sinxronizatsiyalar birlashtiriladi, token yangilansa qayta yoziladi, xatoda keyingi sinxronizatsiyada qayta urinadi. Logout'dan oldin (tokenlar hali amal qiladi) `DELETE /me/devices/{id}/`; xatosi logout'ni to'xtatmaydi.
- Xabarlar: ilova ochiq bo'lsa — SnackBar ("Ko'rish" tugmasi) + badge yangilanadi; fonda/yopiq holatda tizim bildirishnomasi; bosilganda (`onMessageOpenedApp` / `getInitialMessage`) sessiya tiklangach Bildirishnomalar ekrani ochilib, element `notification_id`/`announcement_id` bo'yicha topiladi (kerak bo'lsa 5 tagacha keyingi sahifa yuklanadi) va tafsilot ochiladi (o'qilgan deb belgilanadi). Topilmasa — tushunarli xabar; arxivlangan e'lon mavjud "Arxivlangan" ko'rinishida chiqadi. Ilova fondan qaytganda badge yangilanadi.
- `ApiClient.delete()` qo'shildi; MockBackend'ga `/me/devices/` endpointlari qo'shildi.
- `getToken`/`onTokenRefresh` firebase_messaging 17 da deprecated (FID API tavsiya qilinadi), lekin backend Firebase Admin orqali aynan registration token'larga yuboradi — shuning uchun izoh bilan saqlandi.

#### 2. Yaratilgan va o'zgartirilgan fayllar
- Yangi: `mobile/lib/features/push/**` (data, application), `mobile/lib/features/notifications/data/notification_target.dart`, `mobile/test/push_test.dart`
- O'zgartirilgan: `mobile/pubspec.yaml`, `mobile/pubspec.lock`, `mobile/.gitignore`, `mobile/android/settings.gradle.kts`, `mobile/android/app/build.gradle.kts`, `mobile/android/app/src/main/AndroidManifest.xml`, `mobile/android/app/src/main/kotlin/uz/asynex/asynex_mobile/MainActivity.kt`, `mobile/lib/main.dart`, `mobile/lib/app.dart`, `mobile/lib/core/network/api_client.dart`, `mobile/lib/core/network/mock_backend.dart`, `mobile/lib/features/auth/application/auth_controller.dart`, `mobile/lib/features/notifications/application/notifications_controller.dart`, `mobile/lib/features/notifications/presentation/notifications_screen.dart`, `mobile/test/helpers.dart`, `mobile/README.md`, `docs/PROGRESS.md`
- `android/app/google-services.json` lokal nusxalandi, lekin Git ga qo'shilmagan.

#### 3. Test va tekshiruv natijalari
- `flutter analyze`: `No issues found!`
- `flutter test`: **130 passed** (29 ta yangi push testi + mavjud 101 ta), 2 ta live test skip. Qamrab olingan: Firebase init (muvaffaqiyat / xato / iOS), ruxsat berildi / rad etildi, token yo'q, ro'yxatdan o'tish va takroriy so'rovlar yo'qligi, token yangilanishi, logout'da o'chirish va qayta login, server xatosi, foreground SnackBar + badge, fon (tap), yopiq ilova (tap → sessiya tiklangach ochilish, login'dan keyin ochilish), keyingi sahifadagi element, arxivlangan e'lon, topilmagan bildirishnoma.
- `flutter build apk --debug`: `google-services.json` bilan muvaffaqiyatli (Firebase resurslari APK ichida), faylsiz ham muvaffaqiyatli (CI holati).
- `python manage.py check`: 0 issues; `python manage.py test apps.notifications`: 14 tests OK (backend o'zgartirilmagan).
- Android emulator/qurilmada tekshirilmadi (foydalanuvchi ko'rsatmasi bilan to'xtatildi).

#### 4. To'siqlar va keyingi qadamlar
- Haqiqiy push yetkazib berish backend Firebase Admin integratsiyasi (Issue #18) va service-account tayyor bo'lgach, qurilmada tekshirilishi kerak.
- CI'da `google-services.json` yo'q — APK push'siz build bo'ladi; kerak bo'lsa GitHub secret orqali qo'shish mumkin.
- iOS uchun `GoogleService-Info.plist` va APNs sozlanmagan (issue doirasidan tashqarida).

---

### [Issue #18] — Firebase Admin SDK va Avtomatik Push Notification Yetkazib Berish (`feat/backend-fcm-auto-push`)
- **Sana:** 2026-12-02
- **Mas'ul:** Elyorbek (Backend Lead)
- **Holat:** Yakunlangan (PR `develop` ga tayyor)

#### 1. Bajarilgan ishlar
- `backend/config/settings/base.py` va `backend/.env.example`: `FIREBASE_CREDENTIALS_JSON` (Render environment variable uchun) va `FCM_PUSH_ASYNC` (`True` default) qo'shildi.
- `backend/apps/notifications/firebase.py`: `FIREBASE_CREDENTIALS_JSON` va `FIREBASE_CREDENTIALS_PATH` qo'llab-quvvatlandi; noto'g'ri JSON yoki credential fayli bo'lganda maxfiy ma'lumotlarni loglamasdan xavfsiz o'tkazib yuborish qo'shildi.
- `backend/apps/notifications/models.py` + `0002_notification_push_dispatched_at.py` + `0003_notificationdevicedelivery.py`: `Notification.push_dispatched_at` va `NotificationDeviceDelivery` (har bir `(notification, device)` juftligi uchun yuborilganlik holati) qo'shildi — bu qisman xatolardan keyingi qayta urinishlarda muvaffaqiyatli qurilmalarga dublikat push ketishini oldini oladi.
- `backend/apps/notifications/fcm.py`: Ozodbekning PR #19 dagi `asynex_announcements` Android kanali (`AndroidConfig`) ulandi; `push_dispatched_at` faqat qayta uriniladigan xatolar `0` bo'lganda belgilanadi; `dispatch_notification_push` non-daemon oqim (`daemon=False`) orqali graceful shutdown ni qo'llab-quvvatlaydi.
- `backend/apps/announcements/services.py`: `publish_announcement` ichida `transaction.on_commit` orqali `dispatch_notification_push(notification.id)` ulandi.
- `backend/apps/notifications/tests.py`: 9 ta yangi mock test qo'shildi (env JSON init, noto'g'ri JSON, dublikat oldini olish, to'liq va qisman xatolardan keyin qayta urinish, `on_commit` avtomatik push, Firebase kalitisiz/xatosida e'lon saqlanib qolishi, non-daemon async thread dispatch).

#### 2. Test va tekshiruv natijalari
- `flake8 --config .flake8 apps config`: 0 xatolik
- `python manage.py check` & `python manage.py makemigrations --check --dry-run`: `System check identified no issues (0 silenced)` / `No changes detected`
- To'liq backend test to'plami (izolyatsiya qilingan `sqlite:///:memory:` bazasida): **`Ran 121 tests in 251.143s — OK`**

---

### [Web Role UI] — `/auth/login/` va `/auth/me/` uchun `web_role` va `memberships` (`feat/backend-web-role`)
- **Sana:** 2026-12-07
- **Mas'ul:** Backend Lead
- **Holat:** Yakunlangan (commit/PR tasdiqini kutmoqda)

#### 1. Bajarilgan ishlar
- `backend/config/settings/base.py`: `ADMIN_DEPARTMENT_CODES` (`default=['ADMIN']`) qo'shildi.
- `backend/apps/accounts/serializers.py`: `AuthenticatedUserSerializer` ga `web_role` (`"admin" | "staff" | "teacher" | null`, ustuvorlik `admin > staff > teacher`, `Department.code` orqali tekshiriladi) va `memberships` (`[{department_id, department_code, department_name}]`) qo'shildi.
- `backend/apps/accounts/tests.py`: `WebRoleAndMembershipsTests` (7 ta test) qo'shildi.
- `docs/TEAM_API_HANDOFF.md` va `docs/PROGRESS.md` yangilandi.

#### 2. Test va tekshiruv natijalari
- `flake8 --config .flake8 apps config`: 0 xatolik
- `python manage.py check`: `System check identified no issues (0 silenced)`
- `python manage.py test apps.accounts` (izolyatsiya qilingan `sqlite:///:memory:` bazasida): **`Ran 29 tests in ~94s — OK`**

---

### [Activation Reissue] — Mavjud Nofaol Talabaga Aktivatsiya Kodini Qayta Chiqarish (`feat/backend-reissue-activation`)
- **Sana:** 2026-12-15
- **Mas'ul:** Backend Lead
- **Holat:** Yakunlangan (commit/PR tasdiqini kutmoqda)

#### 1. Bajarilgan ishlar
- `backend/apps/accounts/services.py`: `ActivationError` ga `status_code` qo'shildi va `reissue_student_activation_code` (`transaction.atomic()` + `select_for_update()` qator qulfi, eski kodlarni bekor qilish, 72 soatlik yangi CSPRNG kod) yaratildi.
- `backend/apps/accounts/serializers.py`, `views.py`, `urls.py`: `StudentReissueActivationSerializer`, `StudentReissueActivationView` (`IsAuthenticated`, `IsITStaffGroupMember`) va `POST /api/v1/accounts/students/reissue-activation/` ulandi.
- `backend/apps/accounts/tests.py`: `StudentActivationReissueTests` (5 ta test klass metodi — barcha ijobiy, salbiy, ruxsat, muddati o'tgan/bloklangan kod va takroriy reissue holatlari) qo'shildi.
- `docs/API_CONTRACTS.md`, `docs/TEAM_API_HANDOFF.md`, `docs/PROGRESS.md` yangilandi.

#### 2. Test va tekshiruv natijalari
- `flake8 --config .flake8 apps config`: tekshirildi
- `python manage.py check` & `python manage.py makemigrations --check --dry-run`: tekshirildi
- `python manage.py test apps.accounts` (izolyatsiya qilingan `sqlite:///:memory:` bazasida): tekshirildi

---

### [MOBILE 07] — FCM APK build (Render staging bilan push sinovi uchun)
- **Sana:** 2026-12-02
- **Mas'ul:** Ozodbek (Mobile)
- **Holat:** APK tayyor, qurilmada sinov kutilmoqda

#### 1. Bajarilgan ishlar
- Lokal `develop` GitHub'dagi eng so'nggi holatga yangilandi (PR #19 va #20 merge'dan keyin, `14c8a29`).
- `flutter pub get` bajarildi; `mobile/android/app/google-services.json` mavjud (Firebase loyiha `asynex-8c69a`, package `uz.asynex.asynex_mobile` `applicationId` bilan mos) va `.gitignore` da.
- Release APK Render staging URL bilan build qilindi:
  `flutter build apk --release --dart-define=API_BASE_URL=https://asynex-backend-staging.onrender.com/api/v1`
- APK ichida Firebase resurslari va staging URL borligi tekshirildi. Nusxa: `dist/asynex-mobile-fcm-staging.apk` (53.2 MB, Git'ga qo'shilmaydi).

#### 2. Test va tekshiruv natijalari
- `flutter analyze`: `No issues found!`
- `flutter test`: `All tests passed!` (130 ta o'tdi, 2 ta skip)

#### 3. To'siqlar va keyingi qadamlar
- Build paytida `adb` qurilmani ko'rmadi — APK hali haqiqiy qurilmada o'rnatilib tekshirilmagan.
- Release APK hozircha debug kaliti bilan imzolangan (faqat sinov uchun, Play Store uchun emas).
- Backend jamoasi bilan Render orqali haqiqiy push yuborish/qabul qilishni birga sinash.

---

## Keyingi Qadamlar (Next Steps)
1. **TASK 19B:** Tizim auditi (`apps.audit`) va qo'shimcha staff/teacher lookup endpointlari.


---

### Web Sprint 1 — Student Management & Activation Codes (`feat/web-student-management`)

**Bajarilgan ishlar:**
- `POST /api/v1/accounts/students/provision/` va `POST /api/v1/accounts/students/reissue-activation/` endpointlari uchun `studentsApi.ts` va typed interfeyslar yaratildi.
- `ProvisionStudentCard` va `ReissueActivationCard` formalari React Hook Form + Zod validatsiyasi, tasdiqlash oynasi (`ConfirmationDialog`) va bir martalik kod oynasi (`OneTimeCodeDialog`) bilan qurildi.
- Aktivatsiya kodi faqat bir marta ko'rsatiladi, nusxalash tugmasi bor va brauzer xotirasida (`localStorage` / `sessionStorage`) saqlanmaydi.
- `StudentManagementPage` (`/dashboard/students`) va `ActivationCodesPage` (`/dashboard/activation-codes`) sahifalari `RoleGuard` (`admin`, `staff`) ostida ulandi; backendda talabalar ro'yxati endpointi (`GET /api/v1/accounts/students/`) hali mavjud emasligi ochiq ko'rsatildi (soxta ma'lumotlar qo'shilmadi).
- `uz`, `en`, `ru`, `ja` tarjima fayllari yangilandi va `web/src/test/students.test.tsx` testlari yozildi.

**O'zgartirilgan va yaratilgan fayllar:**
- `web/src/features/students/api/studentsApi.ts`
- `web/src/features/students/components/ConfirmationDialog.tsx`
- `web/src/features/students/components/OneTimeCodeDialog.tsx`
- `web/src/features/students/components/ProvisionStudentCard.tsx`
- `web/src/features/students/components/ReissueActivationCard.tsx`
- `web/src/features/students/pages/StudentManagementPage.tsx`
- `web/src/features/students/pages/ActivationCodesPage.tsx`
- `web/src/app/router.tsx`
- `web/src/i18n/locales/{uz,en,ru,ja}/common.json`
- `web/src/test/students.test.tsx`
- `docs/PROGRESS.md`

**Tekshiruv natijalari:**
- `npm ci`: muvaffaqiyatli
- `npm run typecheck`: 0 xato
- `npm run lint`: 0 xato
- `npm test`: 2 test fayli, 10/10 test o'tdi (`auth.test.tsx`: 4, `students.test.tsx`: 6)
- `npm run build`: muvaffaqiyatli (`dist/` yaratildi)


---

### Complete Backend API Discovery & Verification (Audit)

- **Yaratilgan hujjat:** `docs/API_COMPLETE_INVENTORY.md`
- **Tekshiruv:** `manage.py check` (0 xato), Django URL resolver orqali barcha 28 ta ro'yxatdan o'tgan REST endpoint tekshirildi, izolyatsiyalangan `sqlite:///:memory:` bazada `133/133` backend test o'tdi.
- **Natija:** Barcha mavjud modullar (`core`, `accounts`, `timetable`, `attendance`, `grading`, `announcements`, `notifications`) va REST API'si hali yaratilmagan modullar (`organization`, `access_control`, `academics`, `audit`, Staff/Teacher CRUD) aniq dalillar bilan hujjatlashtirildi.


---

### Backend Administration APIs (`feat/backend-administration-apis`)

- **Amalga oshirilgan modullar:** `accounts` (User/Staff/Teacher CRUD & activate/deactivate), `organization` (Departments & Memberships), `access_control` (RBAC Permissions, Roles, Assignments, Effective Permissions), `academics` (Terms, Groups, Subjects, Course Offerings, Teaching Assignments), `timetable` (Rooms, Bell Schedules, Lesson Rules with conflict validation), `announcements` (department-scoped list, draft edit/delete), va `teacher` self-service (`/api/v1/teacher/courses|groups|lesson-rules|timetable/`).
- **Ma'lumotlar bazasi:** Yangi migratsiya talab qilinmadi (`makemigrations --check --dry-run`: `No changes detected`).
- **Tekshiruvlar:** `flake8 --config .flake8 apps config` (0 xato), `manage.py check` (0 xato), `manage.py test` izolyatsiyalangan `sqlite:///:memory:` bazada **143/143 test o'tdi** (avvalgi 133 tadan 143 taga ko'paydi).
- **Hujjatlar:** `docs/API_COMPLETE_INVENTORY.md` va `docs/PROGRESS.md` yangilandi.

---

### [UI Polish] — Mobil va Web UI ni yaxshilash (biznes mantiqqa tegmasdan)
- **Sana:** 2026-12-17
- **Mas'ul:** Ozodbek (Mobile/Web)
- **Holat:** Yakunlangan (commit/PR tasdiqini kutmoqda)

#### 1. Bajarilgan ishlar
- Lokal `develop` `origin/develop` ga yangilandi (26 ta yangi commit, PR #21–#33); `docs/PROGRESS.md` dagi konflikt ikkala tomon saqlangan holda hal qilindi.
- **Mobil:** yangi umumiy `AppTheme` (ranglar, karta, input, tugma, snackbar, dialog, sahifa o'tishlari); bosh sahifa gradientli profil kartasi va rangli bo'lim kartalari bilan qayta bezatildi; login/aktivatsiya ekranlari brend foni, karta ichidagi forma va maydon ikonkalari bilan yangilandi; splash va bo'sh holat (`StateMessage`) ko'rinishi yaxshilandi. Barcha `Key`, matn va navigatsiya mantiqi o'zgarmadi.
- **Web:** dizayn tokenlari (`index.css`) yangilandi (mobil bilan bir xil brend rangi, soya, animatsiyalar, `prefers-reduced-motion`); `Button`, `Card`, `Input`, `Badge`, `Table`, `Dialog` primitivlari yangilandi; `DashboardLayout` (logotip, faol menyu indikatori, sticky header, avatar) va `LoginPage` (katta ekranda ikki ustunli brend paneli) qayta bezatildi. API, auth va forma mantiqi o'zgarmadi.

#### 2. O'zgartirilgan/yaratilgan fayllar
- `mobile/lib/core/theme/app_theme.dart` (yangi), `mobile/lib/app.dart`, `mobile/lib/core/widgets/state_views.dart`, `mobile/lib/features/dashboard/dashboard_screen.dart`, `mobile/lib/features/auth/presentation/{login_screen,activation_screen}.dart`, `mobile/lib/features/auth/presentation/widgets/auth_widgets.dart`
- `web/src/index.css`, `web/src/components/BrandMark.tsx` (yangi), `web/src/components/ui/{button,card,input,badge,table,dialog}.tsx`, `web/src/features/dashboard/components/DashboardLayout.tsx`, `web/src/features/auth/pages/LoginPage.tsx`
- `.claude/launch.json` (faqat lokal web preview uchun, PR ga kiritilmagan)

#### 3. Test va tekshiruv natijalari
- `flutter analyze`: `No issues found!`; `flutter test`: `All tests passed!` (130 o'tdi, 2 skip)
- Web (Node 20): `npm run typecheck` 0 xato; `npm run lint` 0 xato, 1 ta eski ogohlantirish (`AnnouncementFormDialog` `watch()`); `npm test` 42/42; `npm run build` muvaffaqiyatli
- Login sahifasi brauzerda yorug'/qorong'i va mobil (375px) o'lchamda ko'zdan kechirildi.
- Backend o'zgartirilmadi; lokal muhitda Django o'rnatilmaganligi sababli `python manage.py check` ishga tushmadi.

#### 4. To'siqlar va keyingi qadamlar
- Node 26 da web testlar jsdom bilan mos kelmaydi (`localStorage`/`AbortSignal` xatolari) — testlarni Node 20/22 da ishga tushirish kerak.
- Mobil UI iOS simulyatorda ko'rilmadi (Xcode birinchi sozlashni tugatmagan); real qurilmada ko'rib chiqish tavsiya etiladi.
