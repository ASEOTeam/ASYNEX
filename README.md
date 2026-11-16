# ASYNEX — Single-University Management Platform

[![Django](https://img.shields.io/badge/Django-5.2%20LTS-092E20?logo=django)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python)](https://www.python.org/)
[![DRF](https://img.shields.io/badge/Django%20REST%20Framework-3.18-red)](https://www.django-rest-framework.org/)
[![Database](https://img.shields.io/badge/Database-PostgreSQL%20(Neon)-336791?logo=postgresql)](https://neon.tech/)

ASYNEX is a modern, modular university management platform designed to streamline administrative, academic, attendance, and grading workflows for higher education institutions.

---

## 1. Project Team & Roles

| Member | Role | Primary Responsibilities |
| :--- | :--- | :--- |
| **Project Manager** | PM & Django Backend Lead | Architecture, API design, Database models, DevOps |
| **Ozodbek** | Flutter Mobile Developer | Mobile application (iOS & Android) |
| **Azizkhon** | React + TypeScript Developer & QA | Web dashboard (Vite + React) & Quality Assurance |
| **Sarvinoz & Samandar** | UI/UX Designers | Design system, User research, Figma prototypes |

---

## 2. Technology Stack

- **Backend:** Python 3.12, Django 5.2 LTS, Django REST Framework
- **Architecture:** Modular Monolith
- **Database:** PostgreSQL on [Neon](https://neon.tech/) (SQLite fallback for offline/local dev)
- **Web Frontend:** React + TypeScript + Vite
- **Mobile Frontend:** Flutter
- **Deployment & Hosting:** Render (Backend API), Vercel (Web Dashboard)
- **Version Control:** GitHub

---

## 3. Repository Structure

```text
ASYNEX/
├── .github/
│   └── workflows/          # CI/CD workflows
├── .vscode/                # Recommended VS Code workspace settings & extensions
├── backend/                # Django REST Framework backend
│   ├── apps/               # Modular monolithic applications
│   │   ├── accounts/       # User identities, profiles, credentials (Task 02)
│   │   ├── organization/   # Faculties, departments, buildings, rooms
│   │   ├── access_control/ # RBAC, permissions, role assignments
│   │   ├── academics/      # Curricula, courses, semesters, syllabi
│   │   ├── timetable/      # Schedules, slots, room allocations
│   │   ├── attendance/     # Student check-ins, logs, excuses
│   │   ├── grading/        # Exams, grading scales, GPA calculations
│   │   ├── announcements/  # University-wide news & announcements
│   │   ├── notifications/  # Push notifications, email, webhooks
│   │   ├── audit/          # System audit logs & security telemetry
│   │   └── core/           # Shared utilities, base models, health check API
│   ├── config/             # Django project configuration
│   │   ├── settings/       # Modular settings (base, development, production)
│   │   ├── asgi.py
│   │   ├── wsgi.py
│   │   └── urls.py         # Root URL router (/api/v1/)
│   ├── requirements/       # Split dependency specifications
│   │   ├── base.txt
│   │   ├── development.txt
│   │   └── production.txt
│   ├── .env.example        # Environment variable template
│   ├── manage.py           # Django administrative CLI
│   └── pytest.ini          # Pytest configuration
├── docs/                   # Architectural & technical documentation
├── mobile/                 # Flutter mobile application
├── web/                    # React + TypeScript + Vite web application
├── .editorconfig           # Formatting & whitespace standard
├── .gitignore              # Multi-stack Git ignore rules
└── README.md               # Project documentation
```

---

## 4. Backend Getting Started (Local Development)

### 4.1. Prerequisites
- **Python 3.12+**
- **Git**
- **VS Code** (recommended)

### 4.2. Setup Virtual Environment

On Windows (PowerShell):
```powershell
# Navigate into backend directory
cd backend

# Create virtual environment (if not already created)
python -m venv .venv

# Activate virtual environment
.\.venv\Scripts\Activate.ps1
```

On macOS / Linux:
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
```

### 4.3. Install Dependencies
```bash
pip install -r requirements/development.txt
```

### 4.4. Environment Variables
Copy the environment template to `.env`:
```powershell
cp .env.example .env
```
By default, `DATABASE_URL` is configured to use local `sqlite:///db.sqlite3` so no remote database connection is required for initial development. When ready to connect to Neon PostgreSQL, update `DATABASE_URL` with your Neon connection string.

> **Note on Migrations:** Initial database migrations have intentionally NOT been run yet. The custom `User` model will be created in Task 02 prior to running first migrations.

### 4.5. Run System Checks & Automated Tests
```powershell
python manage.py check
python manage.py test apps.core
```
Or run with pytest:
```powershell
pytest
```

### 4.6. Start Development Server
```powershell
python manage.py runserver
```
Visit the health check endpoint:
[http://127.0.0.1:8000/api/v1/health/](http://127.0.0.1:8000/api/v1/health/)

Expected response:
```json
{
  "status": "ok",
  "service": "asynex-api",
  "version": "v1"
}
```
