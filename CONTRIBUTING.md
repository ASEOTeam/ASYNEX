# ASYNEX Jamoaviy Hissa Qo'shish Qo'llanmasi (Contributing Guide)

ASYNEX loyihasi 5 kishilik talabalar jamoasi tomonidan ishlab chiqilmoqda. Ushbu qo'llanma jamoaning tartibli, to'qnashuvlarsiz (conflict-free) va yuqori sifatli kod yozishini ta'minlash uchun xizmat qiladi.

---

## 1. Jamoa Tarkibi va Mas'uliyatlar

- **Loyiha Menejeri & Backend Lead:** Arxitektura, Django API, ma'lumotlar bazasi va PR tekshiruvi.
- **Ozodbek:** Flutter mobil ilovasi (iOS / Android).
- **Azizkhon:** React + TypeScript web boshqaruv paneli va QA testlari.
- **Sarvinoz & Samandar:** UI/UX dizayn tizimi va Figma prototiplari.

---

## 2. Git Tarmoqlanish Strategiyasi (Branching Strategy)

Loyiha soddalashtirilgan **GitFlow** modeli asosida ishlaydi:

```
[main]          <--- Jonli tizim (Production / Render & Vercel)
  ^
  | (Faqat reliz vaqtida merge qilinadi)
[develop]       <--- Asosiy integratsiya tarmog'i (Staging)
  ^
  |-- feat/backend-custom-user
  |-- feat/web-dashboard-layout
  |-- feat/mobile-attendance-screen
  |-- fix/cors-settings-bug
```

### Tarmoq nomlash qoidalari:
- `feat/<soha>-<qisqa-nom>`: Yangi funksionallik (masalan: `feat/backend-custom-user`, `feat/web-login`)
- `fix/<soha>-<qisqa-nom>`: Xatoliklarni tuzatish (masalan: `fix/mobile-token-refresh`)
- `docs/<nom>`: Hujjatlashtirish ishlari (masalan: `docs/api-contracts`)
- `chore/<nom>`: Sozlamalar yoki kutubxonalar yangilanishi (masalan: `chore/deps-update`)

> **Muhim Qoida:** Hech qachon `main` yoki `develop` tarmoqlariga to'g'ridan-to'g'ri `git push` qilmang!

---

## 3. Commit Xabarlari Standarti (Conventional Commits)

Commit xabarlari ingliz tilida, aniq va ixcham formatda yozilishi shart:

```text
<turi>(<modul>): <qisqacha tavsif>
```

### Turlari:
- `feat`: Yangi imkoniyat (masalan: `feat(accounts): implement custom user model`)
- `fix`: Xatolikni tuzatish (masalan: `fix(core): correct health check url resolution`)
- `docs`: Faqat hujjatlar o'zgarishi (masalan: `docs: update API contracts`)
- `refactor`: Funksional o'zgarmagan kod tozalash (masalan: `refactor(config): simplify settings loader`)
- `test`: Testlar qo'shish yoki tuzatish (masalan: `test(core): add APISimpleTestCase for health endpoint`)
- `chore`: Konfiguratsiya yoki bog'liqliklar (masalan: `chore: update .gitignore`)

---

## 4. Pull Request (PR) va Kodni Ko'rib Chiqish (Code Review)

1. **Yangi tarmoq ochish:**
   ```bash
   git checkout develop
   git pull origin develop
   git checkout -b feat/backend-custom-user
   ```

2. **Lokal testlarni tekshirish:**
   PR ochishdan oldin o'z sohangiz bo'yicha testlarni to'liq o'tkazing:
   - Backend: `python manage.py check` va `python manage.py test`
   - Web: `npm run lint` va `npm run build`
   - Mobile: `flutter analyze` va `flutter test`

3. **PR yaratish:**
   - Har doim `develop` tarmog'iga yo'naltiring (Target: `develop`).
   - PR andozasidagi savollarga to'liq javob yozing.
   - PR nomi va o'zgarishlar mazmunini tushuntiring.

4. **Kodni Tasdiqlash (Approval):**
   - Har bir PR kamida 1 kishi (Backend Lead yoki tegishli soha yetakchisi) tomonidan ko'rib chiqilib, tasdiqlangandan (`Approve`) so'ng `develop` ga ko'shiladi (`Merge`).

---

## 5. Flutter (Mobile) va React (Web) Dasturchilar Uchun Ishlash Tartibi

Monorepo ichida har bir jamoa a'zosi o'z papkasida ishlaydi va bir-birining kodini bosib yubormasligi uchun quyidagi tartibga amal qilinadi:

1. **Papka chegaralari (Directory Ownership):**
   - **Backend (`backend/`):** Django / DRF API va migratsiyalar.
   - **Web (`web/`):** React + TypeScript + Vite boshqaruv paneli.
   - **Mobile (`mobile/`):** Flutter (Android / iOS) ilovasi.
   - **Hujjatlar (`docs/`):** `API_CONTRACTS.md`, `PROGRESS.md`, `ARCHITECTURE.md`.
2. **Repozitoriyni klonlash va ishga tushirish:**
   ```bash
   git clone <GITHUB_REPO_URL>
   cd ASYNEX
   git checkout develop
   git pull origin develop
   ```
   - **Flutter dasturchi (Ozodbek):** `git checkout -b feat/mobile-<vazifa>` tarmog'ini ochib, faqat `mobile/` ichida ishlaydi.
   - **React dasturchi (Azizkhon):** `git checkout -b feat/web-<vazifa>` tarmog'ini ochib, faqat `web/` ichida ishlaydi.
3. **Nizolardan (Merge Conflict) Saqlanish Qoidalari:**
   - Har kuni ish boshlashdan oldin `git checkout develop && git pull origin develop` va o'z tarmog'ingizda `git merge develop` (yoki `rebase`) qiling.
   - Umumiy fayllar (`docs/`, `README.md`, `backend/`) ga zarurat bo'lmasa tegmang; API o'zgarishi kerak bo'lsa GitHub Issue oching.
   - Hech qachon `.env`, `db.sqlite3`, `.venv/`, `node_modules/`, `.dart_tool/`, yoki Firebase service account JSON kalitlarini commit qilmang (`git status` orqali doimo tekshiring).

---

## 6. GitHub Issue va Pull Request (PR) Ish Jarayoni

1. **Issue ochish:** GitHub da `.github/ISSUE_TEMPLATE/` (`bug_report.md` yoki `feature_request.md`) orqali vazifa/xatolik ochiladi.
2. **Branch yaratish:** `develop` dan `feat/...` yoki `fix/...` tarmog'i ochiladi.
3. **Commit va Push:** Kichik, mantiqiy commitlar qilinadi va o'z feature tarmog'ingizga `git push -u origin feat/...` qilinadi.
4. **PR ochish:** `develop` tarmog'iga PR ochiladi (`.github/pull_request_template.md` to'ldiriladi); `.github/workflows/backend-ci.yml` avtomatik tekshiruvni ishga tushiradi.
5. **Review va Merge:** Kamida 1 ta tasdiq (`Approve`) va CI yashil bo'lgach `develop` ga birlashtiriladi. Faqat sinovdan o'tgan relizlar `develop` -> `main` ga PR orqali chiqariladi.
