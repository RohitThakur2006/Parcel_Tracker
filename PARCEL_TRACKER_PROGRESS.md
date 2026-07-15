# Parcel_Tracker Project Analysis

This document is a structured analysis of the current `Parcel_Tracker` repository state.

## 1. PROJECT STRUCTURE

### Main directories and purpose
- `core/` - Django project configuration (settings, root URLs, ASGI/WSGI entry modules).
- `tracker/` - Main Django app (models, serializers, API views, scraper logic, management commands).
- `frontend/` - React + Vite frontend app.
- `scraper_media/` - Runtime artifacts from scraper (e.g., CAPTCHA audio files, screenshots).
- `.git/` - Git metadata.

### Folder hierarchy (current source tree)
```text
Parcel Tracker/
├── .env
├── .gitignore
├── db.sqlite3
├── manage.py
├── PARCEL_TRACKER_PROGRESS.md
├── core/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── tracker/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── one_time_run.py
│   ├── scraper.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   ├── management/
│   │   ├── __init__.py
│   │   └── commands/
│   │       ├── __init__.py
│   │       ├── scrape_aftership.py
│   │       └── telegram_bot.py
│   └── migrations/
│       ├── __init__.py
│       ├── 0001_initial.py
│       └── 0002_remove_package_last_scrape_status_and_more.py
├── frontend/
│   ├── .gitignore
│   ├── README.md
│   ├── eslint.config.js
│   ├── index.html
│   ├── package-lock.json
│   ├── package.json
│   ├── vite.config.js
│   ├── public/
│   └── src/
│       ├── App.css
│       ├── App.jsx
│       ├── index.css
│       ├── main.jsx
│       └── assets/
└── scraper_media/
```

## 2. ENTRY POINT

- **Main backend entry point:** `manage.py`
- **Framework:** **Django** (with Django REST Framework for APIs)
- **Serving modules:** `core/wsgi.py` (WSGI), `core/asgi.py` (ASGI)
- **Frontend entry point:** `frontend/src/main.jsx` (React bootstrapping)

## 3. DEPENDENCIES

### Imports at the top of the main file (`manage.py`)
```python
import os
import sys
```
(`from django.core.management import execute_from_command_line` is imported inside `main()`.)

### Packages in `requirements.txt`
- No `requirements.txt` (or `requirements*.txt`) file is currently present in the repository.

### Dependencies inferred from code imports
- `django`
- `djangorestframework`
- `django-cors-headers`
- `python-dotenv`
- `playwright`
- `playwright-stealth`
- `requests`
- `groq`
- `python-telegram-bot`
- `asgiref`

### External APIs/services used
- **AfterShip web tracker** (`https://www.aftership.com/track`) via Playwright browser automation.
- **Google reCAPTCHA** challenge flow handling in scraper.
- **Groq Whisper transcription API** via `Groq(...).audio.transcriptions.create(...)`.
- **Telegram Bot API** via `python-telegram-bot`.

## 4. KEY FILES

### All Python files and their roles
- `manage.py` - Django CLI entry script (`runserver`, `migrate`, custom commands).
- `core/__init__.py` - Package marker.
- `core/asgi.py` - ASGI application setup.
- `core/wsgi.py` - WSGI application setup.
- `core/settings.py` - Global Django configuration (apps, DB, CORS, auth model).
- `core/urls.py` - Root URL routing (`admin/` + include tracker routes).
- `tracker/__init__.py` - Package marker.
- `tracker/apps.py` - Django app config.
- `tracker/admin.py` - Registers `User`, `Package`, `Checkpoint` in Django admin.
- `tracker/models.py` - Data models (`User`, `Package`, `Checkpoint`).
- `tracker/serializers.py` - DRF serializers for package/checkpoint API payloads.
- `tracker/views.py` - DRF generic API views (`PackageList`, `PackageDetail`).
- `tracker/urls.py` - App-level API routes.
- `tracker/scraper.py` - AfterShip scraper + CAPTCHA audio handling + data extraction.
- `tracker/one_time_run.py` - Orchestrates scrape result processing and DB persistence.
- `tracker/tests.py` - Test module (currently placeholder/empty).
- `tracker/migrations/__init__.py` - Migrations package marker.
- `tracker/migrations/0001_initial.py` - Initial schema migration.
- `tracker/migrations/0002_remove_package_last_scrape_status_and_more.py` - Schema update migration.
- `tracker/management/__init__.py` - Management package marker.
- `tracker/management/commands/__init__.py` - Commands package marker.
- `tracker/management/commands/scrape_aftership.py` - Test command for scraper + DB save check.
- `tracker/management/commands/telegram_bot.py` - Command that starts Telegram bot and `/track`.

### Role grouping
- **Models:** `tracker/models.py`
- **Routes:** `core/urls.py`, `tracker/urls.py`
- **Controllers/API handlers:** `tracker/views.py`
- **Utilities/services:** `tracker/scraper.py`, `tracker/one_time_run.py`
- **Operational commands:** `tracker/management/commands/*.py`

## 5. DATABASE

- **Database engine:** SQLite (`db.sqlite3`)
- **Configured in:** `core/settings.py` (`django.db.backends.sqlite3`)

### Application schema (tracker app)

#### `tracker_user` (custom auth user, Django model: `User`)
- `id` (BigAutoField, PK)
- Standard Django auth fields: `username`, `password`, `first_name`, `last_name`, `email`, `is_staff`, `is_active`, `is_superuser`, `last_login`, `date_joined`
- `telegram_chat_id` (CharField, nullable/blank)
- `telegram_link_token` (UUIDField, unique, auto-generated)

#### `tracker_package` (Django model: `Package`)
- `id` (BigAutoField, PK)
- `user_id` (FK -> `tracker_user`)
- `tracking_number` (CharField)
- `custom_name` (CharField, nullable/blank)
- `courier_name` (CharField, nullable/blank)
- `is_active` (BooleanField, default `True`)
- `error_retry_count` (IntegerField, default `0`)
- `last_checked_at` (DateTimeField, nullable/blank)

#### `tracker_checkpoint` (Django model: `Checkpoint`)
- `id` (BigAutoField, PK)
- `package_id` (FK -> `tracker_package`)
- `scan_time` (DateTimeField)
- `location` (CharField, nullable/blank)
- `message` (CharField)
- `status_type` (CharField, nullable/blank)
- `expected_delivery` (CharField, nullable/blank)
- Unique constraint: `(package, scan_time, message)` named `unique_checkpoint_update`

### How DB is initialized
1. Django reads DB config from `core/settings.py`.
2. Tables are created via migrations (`tracker/migrations/*.py`) using:
   ```bash
   python manage.py migrate
   ```
3. Runtime data is written through models/ORM and API calls.

## 6. ROUTES / ENDPOINTS

### Backend routes
- `GET /api/packages/`
  - Returns list of package records (with nested checkpoint messages).
  - Handler: `tracker.views.PackageList`
  - Params: none

- `POST /api/packages/`
  - Creates a package.
  - Handler: `tracker.views.PackageList`
  - Request body fields accepted by serializer/model include:
    - `user` (currently required by model; frontend uses `1`)
    - `tracking_number` (required)
    - Optional: `custom_name`, `courier_name`, `is_active`, `error_retry_count`, `last_checked_at`

- `GET /api/packages/<int:pk>/`
  - Retrieves a single package by ID.
  - Handler: `tracker.views.PackageDetail`
  - Params: path `pk`

- `PUT/PATCH /api/packages/<int:pk>/`
  - Updates package by ID.
  - Handler: `tracker.views.PackageDetail`
  - Params: path `pk`, JSON body fields

- `DELETE /api/packages/<int:pk>/`
  - Deletes package by ID.
  - Handler: `tracker.views.PackageDetail`
  - Params: path `pk`

- `GET /admin/`
  - Django admin interface.

## 7. MODELS

### Main classes/objects
- `tracker.models.User` (extends `AbstractUser`)
- `tracker.models.Package`
- `tracker.models.Checkpoint`

### Related support classes
- `tracker.serializers.CheckpointSerializer`
- `tracker.serializers.MiniCheckpointSerializer`
- `tracker.serializers.PackageSerializer`
- `tracker.views.PackageList`
- `tracker.views.PackageDetail`
- `tracker.apps.TrackerConfig`
- `tracker.management.commands.telegram_bot.Command`
- `tracker.management.commands.scrape_aftership.Command`

## 8. FRONTEND

### HTML templates
- `frontend/index.html` (single Vite HTML host page)
- No Django template files are currently present.

### JavaScript/JSX files
- `frontend/vite.config.js` - Vite config.
- `frontend/eslint.config.js` - ESLint config.
- `frontend/src/main.jsx` - React render entry.
- `frontend/src/App.jsx` - Dashboard UI logic (fetch/add/delete packages).

### CSS files
- `frontend/src/index.css` - Base global styling (default Vite style).
- `frontend/src/App.css` - Component/page-level style file (mostly default template style).

## 9. FEATURES IMPLEMENTED

### Working backend/API features
- CRUD-style package API using DRF generic views.
- Package responses include nested checkpoint summaries.
- Django admin registration for all main models.

### Working tracking/scraper features
- Automated scraping from AfterShip tracking page.
- CAPTCHA detection with audio challenge path.
- Audio transcription via Groq Whisper API.
- Checkpoint persistence with duplicate protection (`get_or_create` + unique constraint).
- Retry counter increment/reset logic around scraper failures/success.

### Working bot/operations features
- Telegram bot command `/track <tracking_number>` returns latest parcel status snapshot.
- Management command to run scraper against a sample tracking number and print DB results.

### Working frontend features
- Fetch package list from backend.
- Add package by tracking number.
- Delete package from dashboard.
- Display latest checkpoint message if available.

## 10. CONFIGURATION

### Environment variables needed (by code)
- `SECRET_KEY` - Django secret key (`core/settings.py`).
- `TELEGRAM_BOT` - Telegram bot token (`tracker/management/commands/telegram_bot.py`).
- `GROQ_API_KEY` - Groq API key (`tracker/scraper.py`).

### Configuration files present
- `.env` - local environment variables.
- `core/settings.py` - Django app/database/cors/auth config.
- `core/urls.py` and `tracker/urls.py` - route config.
- `frontend/package.json` - frontend scripts/dependencies.
- `frontend/vite.config.js` - Vite config.
- `frontend/eslint.config.js` - lint config.

### Suggested local setup steps
1. Create and activate a Python virtual environment.
2. Install Python dependencies (based on imported packages, since `requirements.txt` is missing).
3. Add required values to `.env` (`SECRET_KEY`, `TELEGRAM_BOT`, `GROQ_API_KEY`).
4. Run migrations:
   ```bash
   python manage.py migrate
   ```
5. Start backend:
   ```bash
   python manage.py runserver
   ```
6. In `frontend/`, install and run frontend:
   ```bash
   npm install
   npm run dev
   ```
7. Optional operations:
   - Run Telegram bot:
     ```bash
     python manage.py telegram_bot
     ```
   - Run scraper test command:
     ```bash
     python manage.py scrape_aftership
     ```
