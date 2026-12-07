<<<<<<< HEAD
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
=======
# CLAUDE.md - Inspection Manager

Instructions pour l'agent IA (Claude Code). Lire ce fichier en entier avant toute action.
Détails complémentaires : `ARCHITECTURE.md` (structure et nommages), `CONTRIBUTING.md` (méthode de travail), `TASK.md` (tâches à réaliser), `README.md` (présentation fonctionnelle).

## 1. Le projet en bref

Application web Django de gestion et de suivi des inspections de machines industrielles.
Les responsables enregistrent des **branches**, des **machines** et des **inspections** (avec anomalie, criticité, temps estimatif d'intervention), consultent l'historique, filtrent, visualisent des statistiques et exportent en Excel.

- Architecture MVT de Django, avec une couche de services pour la logique métier.
- Rendu côté serveur (Django Templates). Pas d'API REST ni de SPA en v1.
- Interface et textes utilisateur en **français**. Identifiants du code en **anglais**.

## 2. Stack

Python 3.11+ · Django · Django Templates · HTML5/CSS3/JavaScript · Chart.js · OpenPyXL · PostgreSQL (Docker) · SQLite (dev local facultatif) · Docker / Docker Compose · Git.

N'ajoute aucune dépendance sans l'avoir justifiée et sans l'ajouter à `requirements.txt` (ou `requirements-dev.txt` pour l'outillage).

## 3. Commandes

```bash
# Développement local (SQLite)
python manage.py runserver
python manage.py makemigrations <app> --name <nom_explicite>
python manage.py migrate
python manage.py createsuperuser

# Qualité (à lancer avant chaque commit)
python manage.py check
ruff check .
ruff format .
python manage.py test                                   # tous les tests
python manage.py test apps.inspections                  # une application
python manage.py test apps.inspections.tests.test_services.CreateInspectionTests  # une classe

# Docker
docker compose up --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py test
```

Si une commande échoue, lis l'erreur et corrige la cause. Ne contourne jamais un test ou un linter en le désactivant.

## 4. Structure (résumé)

```text
config/        Réglages Django (settings, urls, wsgi, asgi)
apps/          accounts · branches · machines · inspections · dashboard
templates/     base.html + un dossier par application
static/        css/ js/ img/
tests/         Tests transverses (les tests d'une app vivent dans apps/<app>/tests/)
```

Chaque application contient : `models.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, `selectors.py` (lectures), `services.py` (écritures et règles métier), `tests/`.
Voir `ARCHITECTURE.md` pour le détail et les règles de dépendance entre applications.

## 5. Règles de code essentielles

1. **Pas de logique métier dans les vues.** Une vue : lire la requête, appeler un service ou un selector, renvoyer une réponse.
2. **Requêtes ORM** dans les `selectors.py`. Utilise `select_related` / `prefetch_related` pour éviter les requêtes N+1. Pas de SQL brut sauf justification écrite.
3. **Écritures et règles métier** dans les `services.py`, avec `transaction.atomic` quand plusieurs écritures vont ensemble.
4. **Validation** dans les formulaires et dans `Model.clean()`. Ne jamais faire confiance aux données du navigateur.
5. **Dépendances entre apps** : `machines` -> `branches`, `inspections` -> `machines`, `dashboard` lit `inspections`/`machines`/`branches`. Aucune dépendance inverse, aucun import circulaire.
6. **Suppression** : les clés étrangères utilisent `on_delete=PROTECT` pour ne pas perdre l'historique par accident.
7. Une seule responsabilité par fonction. Fonctions courtes. Annotations de types sur les services et selectors.
8. Pas de `print()`, utilise `logging`. Pas de code commenté laissé dans le dépôt.

## 6. Nommage (rappel, détail dans ARCHITECTURE.md §10)

| Élément | Convention | Exemple |
|---|---|---|
| Modules, fonctions, variables | `snake_case` | `list_inspections` |
| Classes | `PascalCase` | `InspectionListView` |
| Constantes | `UPPER_SNAKE_CASE` | `DEFAULT_PAGE_SIZE` |
| Applications Django | nom pluriel, `snake_case` | `inspections` |
| Modèles | nom singulier, `PascalCase` | `Inspection` |
| Dates / heures / horodatages | `*_date` / `*_time` / `*_at` | `inspection_date`, `created_at` |
| Noms d'URL | `<modele>_<action>` | `inspection_list` |
| Templates | `<app>/<modele>_<usage>.html` | `inspections/inspection_list.html` |
| Variables d'environnement | `UPPER_SNAKE_CASE` | `DJANGO_SECRET_KEY` |

Vocabulaire métier (français -> code) : Branche = `Branch`, Machine = `Machine`, Inspection = `Inspection`, Anomalie = `anomaly`, Criticité = `criticality`, Temps estimatif d'intervention = `estimated_intervention_minutes`, Tableau de bord = `dashboard`, Historique = liste des inspections.

## 7. Règles métier à respecter

- Une inspection est liée à **une machine** ; la branche est celle de la machine (pas de branche saisie séparément).
- Une inspection avec anomalie doit avoir un niveau de criticité. Une inspection sans anomalie est valide.
- Les filtres de l'historique (machine, branche, période, criticité) s'appliquent de la même façon à la liste, aux statistiques éventuelles et à l'export Excel. Réutilise le même selector.
- Toute page (sauf connexion) exige un utilisateur authentifié.

## 8. Sécurité

- Aucun secret dans le dépôt (clé Django, mots de passe, identifiants PostgreSQL). Tout passe par les variables d'environnement. Mets à jour `.env.example` (sans valeurs réelles) quand tu ajoutes une variable.
- Ne désactive jamais CSRF, l'échappement automatique des templates ni les validateurs de mot de passe.
- Données transmises à Chart.js : utilise `json_script`, jamais d'injection directe de texte dans du JavaScript.
- **Export Excel** : neutralise l'injection de formules (toute cellule texte commençant par `=`, `+`, `-` ou `@` doit être préfixée pour ne pas être interprétée).
- `runserver` et `DEBUG=True` sont réservés au développement.

## 9. Façon de travailler

1. Ouvre `TASK.md`, prends **une seule tâche** à la fois (celle demandée, sinon la première non cochée dont les dépendances sont terminées).
2. Explore le code existant avant d'écrire. Réutilise ce qui existe.
3. Pour une tâche non triviale, annonce brièvement ton plan, puis implémente par petites étapes.
4. Écris ou mets à jour les tests avec le code. Une tâche sans test n'est pas terminée.
5. Lance `python manage.py check`, `ruff check .`, `ruff format .` et les tests concernés.
6. Coche la case de la tâche dans `TASK.md` **uniquement** quand la définition de "terminé" (`CONTRIBUTING.md` §9) est remplie.
7. Commits au format Conventional Commits, en français : `feat(inspections): ajouter le filtre par criticité`.
8. Reste dans le périmètre de la tâche. Signale les améliorations utiles trouvées en chemin au lieu de les implémenter.

## 10. À ne pas faire

- Ne pas pousser sur `main`, ne pas réécrire l'historique Git, ne pas supprimer de branche sans demande.
- Ne pas modifier une migration déjà appliquée ou versionnée : en créer une nouvelle.
- Ne pas committer `.env`, `db.sqlite3`, `media/`, `.venv/`.
- Ne pas ajouter de fonctionnalité hors périmètre v1 (suivi de résolution des anomalies, interventions réalisées, analyses avancées).
- Ne pas inventer une règle métier : si une information manque, pose la question (voir "Décisions à valider" dans `TASK.md`).

## 11. En cas de doute

Demande plutôt que de deviner, surtout pour : les rôles et permissions, les niveaux de criticité, les champs optionnels, tout ce qui touche aux données existantes ou à la sécurité.
>>>>>>> sprint/01-initialisation
