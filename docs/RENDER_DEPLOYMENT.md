# ASYNEX — Render Staging Deployment Guide

Ushbu hujjat ASYNEX Django backendini **Render** Web Service ga xavfsiz staging muhiti sifatida deploy qilish tartibini belgilaydi. Staging muhiti alohida **Neon PostgreSQL staging branch** bilan ishlaydi va mavjud development bazasiga ta'sir qilmaydi.

> [!CAUTION]
> Hech qachon development (`dev`) ma'lumotlar bazasi URL manzilini staging/production muhitiga ulamang va real `SECRET_KEY`, `DATABASE_URL` yoki Firebase kalitlarini Git repository'ga commit qilmang.

---

## 1. Render Web Service Sozlamalari

Render Dashboard -> **New +** -> **Web Service** bo'limida quyidagi parametrlarni kiriting:

- **Repository:** `ASEOTeam/ASYNEX`
- **Branch:** `develop` (yoki tasdiqlangan release/staging branch)
- **Root Directory:** `backend`
- **Environment / Runtime:** `Python 3`
- **Health Check Path:** `/api/v1/health/`
- **Auto-Deploy:** `Yes` (yoki qo'lda nazorat qilish uchun `No`)

### Build va Start Buyruqlari

- **Build Command:**
  ```bash
  pip install -r requirements/production.txt && python manage.py collectstatic --noinput
  ```
- **Start Command:**
  ```bash
  gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60
  ```

> [!NOTE]
> `backend/config/wsgi.py` standart holatda `config.settings.development` ni yuklaydi, shuning uchun Render muhitida `DJANGO_SETTINGS_MODULE=config.settings.production` o'zgaruvchisini berish **majburiy**.

---

## 2. Majburiy va Ixtiyoriy Environment Variables

Render -> **Environment** -> **Environment Variables** bo'limida quyidagi o'zgaruvchilarni sozlang (haqiqiy qiymatlarni faqat Render panelida saqlang):

| O'zgaruvchi nomi | Majburiyligi | Tavsiya etilgan qiymat / Format | Izoh |
|---|---|---|---|
| `DJANGO_SETTINGS_MODULE` | **Majburiy** | `config.settings.production` | `DEBUG=False`, HTTPS, WhiteNoise va qat'iy tekshiruvlarni yoqadi |
| `SECRET_KEY` | **Majburiy** | >= 50 belgili tasodifiy kalit | `django-insecure-` bilan boshlanmasligi shart (`ImproperlyConfigured` chiqaradi) |
| `DATABASE_URL` | **Majburiy** | `postgresql://<user>:<password>@<neon-staging-host>/<db>?sslmode=require` | Faqat Neon **staging** branch URL manzili |
| `ALLOWED_HOSTS` | Tavsiya etiladi | `.onrender.com,<custom-domain>` | `RENDER_EXTERNAL_HOSTNAME` ham avtomatik qo'shiladi |
| `CSRF_TRUSTED_ORIGINS` | Tavsiya etiladi | `https://<service-name>.onrender.com` | HTTPS orqali Django Admin va CSRF himoyasi uchun |
| `CORS_ALLOWED_ORIGINS` | **Majburiy** (Frontend uchun) | `https://<react-staging-domain>,http://localhost:5173` | Vergul bilan ajratilgan aniq originlar (`CORS_ALLOW_ALL_ORIGINS=False`) |
| `DB_SSLMODE` | Tavsiya etiladi | `require` | PostgreSQL SSL ulanishini majburiy saqlaydi |
| `CONN_MAX_AGE` | Ixtiyoriy | `600` | PostgreSQL connection pooling muddati (soniya) |
| `SECURE_SSL_REDIRECT` | Ixtiyoriy | `True` | `/api/v1/health/` dan tashqari HTTP so'rovlarni HTTPS ga yo'naltiradi |
| `JWT_ACCESS_TOKEN_LIFETIME_MINUTES` | Ixtiyoriy | `15` | Access token muddati |
| `JWT_REFRESH_TOKEN_LIFETIME_DAYS` | Ixtiyoriy | `7` | Refresh token muddati |
| `LOGIN_THROTTLE_RATE` | Ixtiyoriy | `5/min` | Login brute-force himoyasi |
| `LOG_LEVEL` | Ixtiyoriy | `INFO` | Konsol log darajasi |
| `FIREBASE_CREDENTIALS_PATH` | Ixtiyoriy | *(bo'sh qoldiring yoki secret file yo'li)* | Bo'sh bo'lsa va `FIREBASE_CREDENTIALS_JSON` bo'lmasa Firebase o'chirilgan holda xavfsiz ishlaydi |
| `FIREBASE_CREDENTIALS_JSON` | Ixtiyoriy (Push uchun) | `{"type":"service_account",...}` | Render env var orqali Firebase service-account JSON berish (fayl talab qilmaydi) |
| `FCM_PUSH_ASYNC` | Ixtiyoriy | `True` | `publish_announcement` da push yuborishni fon oqimida (non-blocking) bajaradi |

---

## 3. Neon Staging Ma'lumotlar Bazasini Sozlash

1. Neon Console'ga kiring va ASYNEX loyihasini oching.
2. Mavjud development branchidan **alohida** yangi branch yarating:
   - Branch nomi: `staging`
   - Asos (Parent): schema toza bo'lsa `main` yoki `develop` branch (hech qachon development ma'lumotlarini buzmaslik uchun alohida branch ishlating).
3. `staging` branch uchun **Connection String** ni nusxalang (`?sslmode=require` bilan) va faqat Render'dagi `DATABASE_URL` ga joylashtiring.
4. Lokal `backend/.env` faylidagi `DATABASE_URL` ni staging URL ga almashtirmang.

---

## 4. Xavfsiz Staging Migratsiya Tartibi (Render Free Cheklovlari Bilan)

> [!IMPORTANT]
> **Render Free Plan Cheklovlari:**
> - Render Free tarifida **interaktiv Shell (SSH/Dashboard Shell)** va **Pre-Deploy Command** mavjud emas.
> - Shuningdek, Free servis 15 daqiqa faolsizlikdan keyin uyqu rejimiga (spin down) o'tadi va keyingi birinchi so'rovda ~30–50 soniya kechikish bo'lishi mumkin.
> - Shu sababli staging migratsiyalari **lokal kompyuterdagi vaqtinchalik terminal sessiyasidan** to'g'ridan-to'g'ri Neon `staging` branchiga qarab xavfsiz bajariladi.

### Majburiy Xavfsizlik Tekshiruvi (Migratsiyadan Oldin)

1. Lokal `backend/.env` faylini **o'zgartirmang** (unda development bazasi turaversin).
2. Yangi PowerShell sessiyasini oching va **faqat shu sessiya uchun** `DATABASE_URL` ni Neon `staging` branch URL manziliga o'rnating:
   ```powershell
   cd d:\ASYNEX\backend
   $env:DATABASE_URL="postgresql://<user>:<password>@<neon-staging-host>/<db>?sslmode=require"
   ```
3. Migratsiya qilishdan **oldin** `DATABASE_URL` haqiqatan ham `staging` bazasiga qaraganini (development bazasi emasligini!) tekshiring:
   ```powershell
   .\.venv\Scripts\python.exe -c "import os; from urllib.parse import urlparse; u = urlparse(os.environ['DATABASE_URL']); print('Target host:', u.hostname, 'DB:', u.path)"
   ```
   > [!CAUTION]
   > Agar chiqarilgan `Target host` development bazasiga tegishli bo'lsa, **darhol to'xtang**! Hech qachon development bazasiga qarata staging migratsiyasini ishga tushirmang.
4. Joriy migratsiya holati va rejasini tekshiring:
   ```powershell
   .\.venv\Scripts\python.exe manage.py showmigrations
   .\.venv\Scripts\python.exe manage.py migrate --plan
   ```
5. Reja to'g'riligini tasdiqlagach, staging migratsiyasini bajaring:
   ```powershell
   .\.venv\Scripts\python.exe manage.py migrate --noinput
   ```
6. Zarur bo'lsa, staging uchun birinchi superuserni yarating:
   ```powershell
   .\.venv\Scripts\python.exe manage.py createsuperuser
   ```
7. Ish tugagach terminal oynasini yoping (yoki `Remove-Item Env:DATABASE_URL` bajaring) — shunda keyingi buyruqlar tasodifan staging bazasiga ulanib qolmaydi.

---

## 5. Deploydan Keyingi Tekshiruv (Verification)

1. **Health Check:**
   `GET https://<your-service>.onrender.com/api/v1/health/`
   Kutilgan javob (`200 OK`):
   ```json
   {
     "status": "ok",
     "service": "asynex-api",
     "version": "v1"
   }
   ```
2. **Static fayllar (WhiteNoise):**
   `https://<your-service>.onrender.com/admin/` sahifasi CSS/JS stillari bilan to'g'ri ochilishini tekshiring.
3. **CORS va Auth:**
   React staging/local ilovadan `POST /api/v1/auth/login/` so'rovi CORS xatosisiz ishlashini tekshiring.
4. **Firebase (ixtiyoriy):**
   `FIREBASE_CREDENTIALS_PATH` bo'sh bo'lganda logda `WARNING Firebase Admin SDK credentials file was not found; skipping initialization.` chiqadi va servis normal ishlayveradi.

---

## 6. Muammolarni Hal Qilish va Rollback

- **`ImproperlyConfigured: A strong SECRET_KEY...`:** Render `SECRET_KEY` o'zgaruvchisi 50 belgidan uzun va `django-insecure-` bilan boshlanmasligini tekshiring.
- **`ImproperlyConfigured: DATABASE_URL must be explicitly configured...`:** Render `DATABASE_URL` kiritilganini tekshiring.
- **`400 Bad Request / DisallowedHost`:** `ALLOWED_HOSTS` da `.onrender.com` yoki aniq hostname borligini tekshiring.
- **CORS xatoligi brauzerda:** Frontend origin (`https://...` yoki `http://localhost:5173`) `CORS_ALLOWED_ORIGINS` ro'yxatida oxirgi `/` belgisiz yozilganini tekshiring.
- **Rollback:**
  - Kod bo'yicha muammo chiqsa: Render Dashboard -> **Events / Deploys** -> oldingi barqaror deployda **Rollback to this deploy** tugmasini bosing.
  - Ma'lumotlar bazasi bo'yicha muammo chiqsa: Neon Console -> `staging` branch -> **Restore (Point-in-Time Recovery)** orqali migratsiyadan oldingi holatga qaytaring.
