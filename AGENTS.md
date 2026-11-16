# Permanent AI Development Guidelines — ASYNEX

Ushbu qoidalar ASYNEX loyihasida ishlaydigan barcha sun'iy intellekt (AI) agentlari, assistentlar va dasturchi modellar uchun **majburiy** hisoblanadi.

---

## 1. Asosiy Qoidalar (Core Rules)

### 1. Bitta Qadamda Bitta Vazifa (One Task at a Time)
- Har doim faqat foydalanuvchi buyurgan joriy topshiriq ustida ishlang.
- Hech qachon buyurilmagan vazifalarni (masalan, keyingi topshiriq modellarini yoki ruxsatsiz funksiyalarni) oldindan avtomatik boshlab yubormang.
- Vazifa yakunlangach, to'xtang va foydalanuvchi ko'rsatmasini kuting.

### 2. Tushuntirishlar Sodda O'zbek Tilida Bo'lishi Shart
- Har qanday kod kiritilgandan yoki o'zgartirilgandan so'ng, uning vazifasi, maqsadi va qanday ishlashi **SODDA VA RAVON O'ZBEK TILIDA** tushuntirilishi shart.
- Texnik atamalar (masalan, Endpoint, Middleware, Migration) o'rnida ishlatilishi mumkin, lekin umumiy mazmun tushunarli bo'lishi kerak.

### 3. Majburiy Testlar va Tizim Tekshiruvi (Test-Driven Verification)
- Har bir vazifa yakunida quyidagi tekshiruvlar terminalda bajarilishi shart:
  ```powershell
  python manage.py check
  python manage.py test <app_name>
  ```
- O'zingiz terminal orqali tekshirib ko'rmagan buyruqni "muvaffaqiyatli o'tdi" deb da'vo qilmang. Faqat real bajarilgan tekshiruv natijalarini hisobotda ko'rsating.

### 4. Progress Logini Doimiy Yangilash (Update Progress)
- Har bir task yakunlanganda `docs/PROGRESS.md` fayliga:
  - Bajarilgan ishlar qisqacha mazmuni;
  - Yaratilgan/o'zgartirilgan fayllar ro'yxati;
  - Test va tizim tekshiruvi natijalari;
  - Mavjud to'siqlar va keyingi qadamlar qayd etilishi shart.

### 5. Modular Monolith Intizomi
- Barcha yangi biznes ilovalar `backend/apps/<app_name>` ichida yaratiladi.
- `apps.core` umumiy utilitalar va bazaviy modellar uchun xizmat qiladi.
- Ilovalararo mantiq toza va ajratilgan bo'lishi, bir-birining xususiy ma'lumotlariga bevosita aralashmasligi kerak.

### 6. Ma'lumotlar Bazasi va Xavfsizlik Qoidalari
- Custom User modeli (`apps/accounts/models.py`) to'liq yaratilib, `AUTH_USER_MODEL` ko'rsatilmaguncha boshlang'ich migratsiyalarni ishga tushirmang (`python manage.py migrate`).
- Hech qachon maxfiy parollar, kalitlar (`SECRET_KEY`, `DATABASE_URL`) kod ichida qoldirilmasin; faqat `.env` orqali boshqarilsin.
- `.env` fayli Git ga qo'shilmasligi qat'iy nazoratda bo'lsin.

### 7. Git Cheklovlari
- Foydalanuvchining aniq buyrug'isiz avtomatik ravishda `git commit` yoki `git push` buyruqlarini bajarmang.
