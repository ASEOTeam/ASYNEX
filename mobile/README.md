# ASYNEX Mobile (Flutter)

Talabalar uchun ASYNEX mobil ilovasi. Hozirgi bosqich: **akkauntni faollashtirish + JWT autentifikatsiya** (Issue #4).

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

**Lokal backend** bilan (`python manage.py runserver`):

```bash
# iOS simulator
flutter run --dart-define=API_BASE_URL=http://127.0.0.1:8000/api/v1
# Android emulator (host kompyuter 10.0.2.2 orqali ko'rinadi)
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1
```

## Tuzilma

```
lib/
  core/config/app_config.dart       API_BASE_URL, USE_MOCK_API
  core/network/api_client.dart      Bearer token, 401 → refresh → retry
  core/network/mock_backend.dart    kontraktga mos mock server
  features/auth/data/               modellar, token saqlash, repository
  features/auth/application/        AuthController (sessiya holati)
  features/auth/presentation/       Login va Activation ekranlari
  features/dashboard/               Dashboard placeholder
```

## Testlar

```bash
flutter analyze
flutter test
```

Haqiqiy backendga qarshi E2E test (ixtiyoriy, aks holda skip qilinadi):

```bash
flutter test test/live_backend_test.dart \
  --dart-define=LIVE_API_BASE_URL=http://127.0.0.1:8000/api/v1 \
  --dart-define=LIVE_LOGIN_ID=<provision qilingan login_id> \
  --dart-define=LIVE_ACTIVATION_CODE=<activation_code>
```
