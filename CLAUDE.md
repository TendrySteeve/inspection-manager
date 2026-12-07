# CLAUDE.md — Inspection Manager

> This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Inspection Manager** — Django web application for managing and tracking industrial machine inspections. Containerized with Docker. Server-rendered monolith (no separate REST API or SPA).

**Current State**: Main branch contains documentation only. Django code not yet implemented. Project is at Sprint 01 (initialization).

**Stack**: Python 3.11+, Django (views, templates, forms, auth, ORM, migrations), SQLite (Docker volume), Matplotlib (server-side charts), OpenPyXL (Excel export), Gunicorn, Docker Compose, pytest.

---

## Key Commands

```bash
# Local development (once Django project exists)
python manage.py runserver              # Dev server
python manage.py check                  # Check project
python manage.py makemigrations --check --dry-run  # Verify migrations
python -m pytest                        # Run tests (uses test database)

# Docker (once configured)
docker compose up --build -d            # Start containerized
docker compose run --rm web python -m pytest  # Tests in container
docker compose logs -f web              # View logs
docker compose exec web python manage.py migrate  # Apply migrations

# Windows build (PyInstaller - legacy Desktop version)
pyinstaller --clean packaging/inspection_manager.spec
```

---

## Architecture (Target Structure)

```
inspection-manager/
├── config/                 # Django project (settings, urls, wsgi)
├── apps/                   # Django apps by functional domain
│   ├── core/               # Shared elements (exceptions, utilities)
│   ├── accounts/           # Authentication, admin initialization
│   ├── branches/           # Branch management
│   ├── machines/           # Machine management
│   ├── inspections/        # Inspections, anomalies, history
│   ├── dashboard/          # Indicators and charts
│   └── exports/            # Excel export
├── integrations/           # Output adapters
│   ├── charts/             # Matplotlib charts
│   └── excel/              # OpenPyXL export
├── templates/              # Common templates (base.html)
├── static/                 # Static files
├── tests/                  # Cross-cutting tests (journeys, container)
├── scripts/                # Utility scripts (backup_db.py)
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .env.example            # Config template (no secrets)
├── manage.py
├── requirements.txt
└── README.md
```

**Per-app structure**:
```
apps/<domain>/
├── models.py               # Django models, constraints
├── migrations/             # Schema migrations
├── rules.py                # Business rules (no Django web imports)
├── repositories.py         # ORM queries only
├── services.py             # Application services, transactions
├── forms.py                # Django forms
├── views.py                # Django views
├── urls.py                 # App URL routing
├── templates/<domain>/     # App templates
└── tests/                  # Domain-specific tests
```

---

## Layer Rules (Strict)

| Layer | Can Call | Cannot Call |
|-------|----------|-------------|
| Views/Templates/Forms | Services | ORM, business rules directly |
| Services | Rules, Repositories | HTTP objects, templates |
| Rules (business logic) | Pure Python | Django web, forms, Matplotlib, OpenPyXL |
| Repositories | Models, ORM | Views, forms, business rules |
| Charts/Excel | Prepared data | Database, ORM |

**Forbidden**:
- ORM in views/forms/templates
- Business logic in views/forms/templates
- `django.http`, `django.shortcuts`, `django.forms` in `rules.py`
- Raw SQL concatenation
- `|safe` or `mark_safe` on user data
- `pyplot` global state (use `Figure` API with `Agg` backend)
- `GET` for data modification
- `DEBUG=True` in production

---

## Non-Negotiable Rules

1. **Data modification**: POST + CSRF only, redirect after success, confirm before delete
2. **Auth protection**: All non-public views require authentication
3. **No secrets**: No `.env`, SQLite, backups in repo or image — config via env vars
4. **Migrations only**: Schema changes via Django migrations; never edit applied migrations
5. **Data safety**: Never delete/reset database or volume without explicit approval + backup
6. **Container user**: Non-root user in container

---

## Undecided Items (Don't Decide Alone)

- Django user model (default vs custom — decide before first migration)
- Admin initialization screen protection
- Migrations at container startup vs manual
- HTTPS/reverse proxy setup
- Static files serving (WhiteNoise vs other)
- Timezone
- Session duration
- Criticity values and deletion rules
- Password rules (Desktop version rules need confirmation for web)

---

## Development Workflow

1. **One task at a time** from `TASK.md`, on sprint branch (`sprint/NN-name`)
2. **Check `git status` and existing code** before modifying
3. **Short plan** before multi-file tasks
4. **Stay in scope** — no refactoring, no unnecessary abstractions
5. **Test** (normal, edge, error cases) then review `git diff`
6. **One commit per task**: `type(scope): description` (feat, fix, test, refactor, docs, build, chore)
7. **Check TASK.md box only after full verification**
8. **Summary**: task, files changed, technical choices, tests run, commit, limitations

---

## Testing Strategy

- **Unit**: Rules, validations, services, statistics, export data prep (fast, isolated)
- **Integration**: Models, repositories, transactions, SQLite, migrations, Excel output
- **Views**: Django test client — auth, pages, forms, CSRF, empty states, exports
- **Container**: Image build, startup, DB access, persistence across restarts
- **Test DB**: Always separate from real data — never run tests on production DB

---

## Docker & Deployment

- Base image: specific Python version (no floating tags)
- Dependencies from `requirements.txt`
- Non-root user + Gunicorn
- SQLite in named volume (path from config)
- Config via env vars (`.env.example` template)
- Static files collection defined
- Matplotlib config dir writable by container user
- No extra services in Compose without validation

---

## Reference Documents

| File | Purpose |
|------|---------|
| `ARCHITECTURE.md` | Full technical architecture (layers, Docker, tests, security) |
| `README.md` | Requirements, scope, features, install guide |
| `TASK.md` | Sprint backlog with acceptance criteria |
| `AGENT.md` | Detailed agent instructions & conventions |
| `CONTRIBUTING.md` | Git, commits, checks, reporting |
| `.github/workflows/build-windows.yml` | Legacy Desktop Windows build |

---

## Conventions

- **Code**: PEP 8, `snake_case` (modules/functions), `PascalCase` (classes/models), useful type hints
- **Language**: French for UI, messages, documentation
- **Commits**: Conventional commits in English
- **Branch**: `sprint/NN-name` per sprint
- **Env**: `.env` (never committed), `.env.example` (template)

---

## Current Sprint Status

**Sprint 01 — Initialisation** (branch: `sprint/01-initialisation`):
- T01-001: Examine repo ✓
- T01-002: Git + .gitignore ✓
- T01-003: Python venv ✓
- T01-004: Dependencies (Django, Matplotlib, OpenPyXL, Gunicorn, pytest) ✓
- T01-005: Define folder structure ✓
- T01-006: Django config + bootstrap ⬜
- T01-007: SQLite + ORM setup ⬜
- T01-008: First automated test ⬜

*Check `TASK.md` for current task and acceptance criteria before starting work.*