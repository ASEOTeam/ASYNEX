# ASYNEX Mobile (Flutter)

Talabalar uchun ASYNEX mobil ilovasi.

- **Auth:** akkauntni faollashtirish, login, JWT refresh, logout (Issue #4)
- **Dars jadvali:** kunlik jadval, sana navigatsiyasi, pull-to-refresh (Issue #9)
- **Davomat:** davomat tarixi, holatlar statistikasi (`summary`), davr filtri (7/30 kun, oraliq), pull-to-refresh (Issue #11)
- **Baholar:** kurslar, oraliq baholar, yakuniy baho va kreditlar, semestr filtri (`academic_term`), GPA faqat backend qaytarsa (Issue #13)
- **Bildirishnomalar:** inbox (o'qilgan/o'qilmagan), o'qilmagan soni badge'i, tafsilot ekrani (ochilganda avtomatik o'qilgan), pagination, pull-to-refresh, arxivlangan e'lonlar (Issue #15)

## Ishga tushirish

```bash
cd mobile
flutter pub get
```

**Mock rejim** (backend shart emas, javoblar `docs/API_CONTRACTS.md` ga mos):

```bash
flutter run --dart-define=USE_MOCK_API=true
```

Mock demo ma'lumotlari:

| Oqim | Login ID | Qiymat |
| :--- | :--- | :--- |
| Aktivatsiya | `STU2026101` | kod `K9M4P7X2W8`, keyin istalgan 8+ belgili parol |
| Login | `STU2026500` | parol `ValidStudentPassword!2026` |

Mock dars jadvali: Dushanba–Shanba darslar bor (Chorshanbada 3 guruh uchun umumiy dars), Yakshanba — bo'sh.
Mock davomat: oxirgi 35 kundagi mock darslar asosida yasaladi (asosan `present`, orasida `late`, `excused`, `absent`).
Mock baholar: 2 ta semestr (kuzgi — faol kurslar, yakuniy baho yo'q; bahorgi — yakunlangan kurslar, kreditlar bilan, bittasi tark etilgan), GPA `null`.

**Render staging** bilan:

```bash
flutter run --dart-define=API_BASE_URL=https://asynex-backend-staging.onrender.com/api/v1
```

**Lokal backend** bilan (`python manage.py runserver`):

```bash
# iOS simulator
flutter run --dart-define=API_BASE_URL=http://127.0.0.1:8000/api/v1
# Android emulator (host kompyuter 10.0.2.2 orqali ko'rinadi)
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1
```

## Push-bildirishnomalar (Firebase Cloud Messaging)

- Firebase loyihasi: `asynex-8c69a`. Android konfiguratsiyasi
  `android/app/google-services.json` — **Git ga qo'shilmaydi** (`.gitignore`).
  Faylni jamoadan oling va shu joyga qo'ying.
- Fayl bo'lmasa ilova baribir build bo'ladi (masalan CI), faqat push o'chiq bo'ladi.
- Hozircha faqat Android sozlangan; iOS da Firebase ishga tushirilmaydi.
- Login'dan keyin ruxsat so'raladi (Android 13+), FCM token
  `POST /me/devices/` ga yoziladi; logout'dan oldin `DELETE /me/devices/{id}/`.
- Bildirishnoma bosilganda payloaddagi `notification_id` / `announcement_id`
  bo'yicha inbox'dagi element topilib, tafsilot ekrani ochiladi.

## Tuzilma

```
lib/
  core/config/app_config.dart       API_BASE_URL, USE_MOCK_API
  core/network/api_client.dart      Bearer token, 401 → refresh → retry
  core/network/mock_backend.dart    kontraktga mos mock server
  features/auth/data/               modellar, token saqlash, repository
  features/auth/application/        AuthController (sessiya holati)
  features/auth/presentation/       Login va Activation ekranlari
  core/network/mock/                faqat mock rejim ma'lumotlari
  core/di/services_scope.dart       repositorylarni ekranlarga uzatish
  features/timetable/               model, repository, controller, ekran
  features/attendance/              davomat: model, repository, controller, ekran
  features/grades/                  baholar: model, repository, controller, ekran
  features/push/                    FCM: ruxsat, token ro'yxatdan o'tkazish, push xabarlar
  features/notifications/           bildirishnomalar: model, repository, ro'yxat + badge controllerlari, ekranlar
  core/widgets/state_views.dart     umumiy bo'sh/xato holat vidjetlari
  features/dashboard/               Dashboard
```

## Testlar

```bash
flutter analyze
flutter test
```

CI: `.github/workflows/mobile-ci.yml` — `develop`/`main` ga ochilgan PR da `mobile/` o'zgarsa
`pub get → analyze → test → build apk --debug` bajariladi (staging hisob ma'lumotlarisiz).

Haqiqiy backendga qarshi E2E test (ixtiyoriy, aks holda skip qilinadi):

```bash
flutter test test/live_backend_test.dart \
  --dart-define=LIVE_API_BASE_URL=http://127.0.0.1:8000/api/v1 \
  --dart-define=LIVE_LOGIN_ID=<provision qilingan login_id> \
  --dart-define=LIVE_ACTIVATION_CODE=<activation_code>
```

Dars jadvalini haqiqiy API da tekshirish (staging yoki lokal):

```bash
flutter test test/live_backend_test.dart --plain-name timetable \
  --dart-define=LIVE_API_BASE_URL=https://asynex-backend-staging.onrender.com/api/v1 \
  --dart-define=LIVE_LOGIN_ID=<talaba login_id> \
  --dart-define=LIVE_PASSWORD=<parol> \
  --dart-define=LIVE_TIMETABLE_DATE=2026-11-23
```
