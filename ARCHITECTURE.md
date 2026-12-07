# ARCHITECTURE.md - Architecture et organisation du code

Ce document décrit comment **Inspection Manager** est structuré, comment les responsabilités sont réparties et comment nommer les éléments du code. Son but : faciliter la maintenance et garantir un code uniforme, quel que soit l'auteur.

Documents liés : `README.md` (présentation fonctionnelle), `CONTRIBUTING.md` (méthode de travail), `CLAUDE.md` (instructions pour l'agent IA), `TASK.md` (tâches).

## 1. Objectifs de l'architecture

- **Séparer les responsabilités** : affichage, orchestration HTTP, règles métier, accès aux données.
- **Limiter le couplage** entre applications Django.
- **Retrouver facilement** où se trouve une fonctionnalité (un endroit par type de code).
- **Uniformiser les noms** pour que le code se lise de la même façon partout.
- **Faciliter les tests** : la logique métier est testable sans passer par HTTP.

## 2. Vue d'ensemble

```text
Navigateur (HTML, CSS, JS, Chart.js)
        │  HTTP
        ▼
URLconf (config/urls.py -> apps/<app>/urls.py)
        │
        ▼
Views ──────────────► Forms (validation des saisies)
   │  │
   │  └────────────► Selectors (lectures / requêtes / filtres)
   │
   └───────────────► Services (écritures / règles métier / export Excel)
                          │
                          ▼
                     Models (Django ORM)
                          │
                          ▼
                 PostgreSQL (Docker) · SQLite (dev local)

Views ──► Templates (rendu HTML renvoyé au navigateur)
```

Principe : **les lectures passent par les selectors, les écritures par les services, les vues ne font qu'orchestrer.**

## 3. Structure des dossiers

```text
Inspection-manager/
├── config/                         # Projet Django (réglages et routage)
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py                 # Réglages communs
│   │   ├── dev.py                  # Développement (DEBUG, SQLite possible)
│   │   └── prod.py                 # Production (sécurité, PostgreSQL)
│   ├── urls.py                     # Routage principal
│   ├── asgi.py
│   └── wsgi.py
├── apps/
│   ├── core/                       # (si besoin) briques partagées : modèle abstrait d'horodatage, mixins
│   ├── accounts/                   # Authentification et utilisateurs
│   ├── branches/                   # Branches de l'entreprise
│   ├── machines/                   # Machines, rattachées à une branche
│   ├── inspections/                # Inspections, historique, filtres, export Excel
│   └── dashboard/                  # Indicateurs et statistiques
├── templates/
│   ├── base.html                   # Gabarit principal
│   ├── includes/                   # Fragments partagés (navbar, pagination, messages)
│   └── <app>/                      # Templates de chaque application
├── static/
│   ├── css/
│   ├── js/
│   ├── img/
│   └── vendor/                     # Bibliothèques tierces locales (Chart.js)
├── media/                          # Fichiers téléversés (non versionné)
├── tests/                          # Tests transverses (plusieurs applications)
├── scripts/                        # Scripts utilitaires (jeu de données de démo, sauvegarde)
├── manage.py
├── requirements.txt                # Dépendances d'exécution
├── requirements-dev.txt            # Outils de développement (Ruff, etc.)
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .env.example
├── README.md
├── CLAUDE.md
├── CONTRIBUTING.md
├── ARCHITECTURE.md
└── TASK.md
```

> Évolution par rapport au README : les réglages sont répartis en `config/settings/` (base, dev, prod) pour séparer clairement développement et production.

### 3.1 Contenu type d'une application

```text
apps/inspections/
├── __init__.py
├── apps.py                 # AppConfig : name = "apps.inspections"
├── models.py               # Entités et contraintes
├── forms.py                # Formulaires de saisie et de filtrage
├── selectors.py            # Lectures : list_inspections(), get_inspection()
├── services.py             # Écritures et règles métier : create_inspection()
├── exports.py              # Export Excel (propre à l'application)
├── views.py                # Vues (orchestration HTTP)
├── urls.py                 # URL de l'application (app_name défini)
├── admin.py                # Configuration de l'admin Django
├── migrations/
└── tests/
    ├── __init__.py
    ├── test_models.py
    ├── test_forms.py
    ├── test_selectors.py
    ├── test_services.py
    └── test_views.py
```

Règle : ne créer un fichier que s'il est utile. Si `services.py` ou `views.py` dépasse environ 300 lignes, le transformer en package (`services/`, `views/`) avec un module par thème.

## 4. Responsabilités par couche

| Couche | Fichier | Rôle | Interdit |
|---|---|---|---|
| Modèles | `models.py` | Champs, relations, contraintes, `clean()`, propriétés simples | Logique d'orchestration, accès HTTP |
| Formulaires | `forms.py` | Validation et nettoyage des saisies, formulaires de filtres | Requêtes complexes |
| Selectors | `selectors.py` | Requêtes de lecture, filtres, agrégations, `select_related` | Écritures en base |
| Services | `services.py` | Créer / modifier / supprimer, règles métier, transactions | Objets `request`/`response` |
| Vues | `views.py` | Lire la requête, appeler forms/selectors/services, choisir le template ou la redirection | Règles métier, requêtes ORM complexes |
| Templates | `templates/` | Affichage | Logique métier, `|safe` sur données utilisateur |
| Export | `exports.py` | Construction des fichiers Excel avec OpenPyXL | Accès direct à `request` |

## 5. Règles de dépendance entre applications

```text
accounts            (indépendante)
branches            (indépendante)
machines    ───────► branches
inspections ───────► machines  (la branche s'obtient via machine.branch)
dashboard   ───────► inspections, machines, branches  (lecture seule, via selectors)
core                (importable par toutes, ne dépend d'aucune)
```

- Une application ne dépend que de celles situées **en dessous** d'elle dans ce schéma.
- Aucun import circulaire. Si deux applications se référencent mutuellement, extraire la partie commune dans `core` ou revoir le découpage.
- Les références entre modèles d'applications différentes utilisent la chaîne `"app_label.Model"` (ex. `"machines.Machine"`).
- Une application n'importe **pas** les modèles d'une autre application à l'intérieur d'un `models.py` si une chaîne suffit ; elle utilise les **selectors** ou **services** de l'application voisine pour lire ou écrire ses données.

## 6. Modèle de données

```mermaid
erDiagram
    BRANCH ||--o{ MACHINE : "contient"
    MACHINE ||--o{ INSPECTION : "fait l'objet de"
    USER ||--o{ INSPECTION : "enregistre"

    BRANCH {
        int id PK
        string name UK
        text description
        datetime created_at
        datetime updated_at
    }
    MACHINE {
        int id PK
        string name
        string reference UK
        int branch_id FK
        text description
        datetime created_at
        datetime updated_at
    }
    INSPECTION {
        int id PK
        int machine_id FK
        date inspection_date
        time inspection_time
        text anomaly
        string criticality
        int estimated_intervention_minutes
        text comment
        int created_by_id FK
        datetime created_at
        datetime updated_at
    }
```

Règles :

- `Machine.branch` et `Inspection.machine` : `on_delete=PROTECT`. On ne peut pas supprimer une branche qui a des machines, ni une machine qui a des inspections.
- `Inspection.created_by` : `on_delete=SET_NULL`, nullable, pour conserver l'inspection si l'utilisateur est supprimé.
- La **branche d'une inspection** est dérivée de `inspection.machine.branch` (propriété `branch`), jamais dupliquée en base.
- `anomaly` est facultative ; `criticality` est obligatoire si `anomaly` est renseignée (contrôle dans `clean()` et dans le formulaire).
- `criticality` utilise `models.TextChoices` : `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`.
- Index recommandés : `Inspection(inspection_date)`, `Inspection(machine, inspection_date)`, `Inspection(criticality)`.
- Tous les modèles ont `created_at` et `updated_at` (modèle abstrait `TimeStampedModel` dans `core`).
- `__str__` lisible sur chaque modèle ; `Meta.ordering` explicite ; `verbose_name` en français.

> Les niveaux de criticité, l'unité du temps d'intervention et les champs de `Branch`/`Machine` sont des hypothèses à confirmer (voir "Décisions à valider" dans `TASK.md`).

## 7. Routage (URL)

- `config/urls.py` inclut chaque application avec un **namespace** : `path("inspections/", include("apps.inspections.urls"))`.
- Chaque `urls.py` définit `app_name = "<app>"`.
- Les chemins sont en minuscules, au pluriel, en anglais, sans accent ; les mots sont séparés par `-`.

| Action | Chemin | Nom d'URL |
|---|---|---|
| Liste | `/inspections/` | `inspections:inspection_list` |
| Création | `/inspections/new/` | `inspections:inspection_create` |
| Détail | `/inspections/<int:pk>/` | `inspections:inspection_detail` |
| Modification | `/inspections/<int:pk>/edit/` | `inspections:inspection_update` |
| Suppression | `/inspections/<int:pk>/delete/` | `inspections:inspection_delete` |
| Export Excel | `/inspections/export/` | `inspections:inspection_export_excel` |
| Tableau de bord | `/dashboard/` | `dashboard:dashboard_index` |
| Connexion | `/accounts/login/` | `accounts:login` |
| Déconnexion | `/accounts/logout/` | `accounts:logout` |

Dans le code et les templates, toujours passer par `reverse()` / `{% url %}`, jamais de chemin écrit en dur.

## 8. Templates et fichiers statiques

- `templates/base.html` définit les blocs `title`, `content`, `extra_css`, `extra_js`.
- Un dossier par application : `templates/inspections/inspection_list.html`.
- Fragments réutilisables : préfixe `_` (`_inspection_table.html`, `_filter_form.html`), globaux dans `templates/includes/`.
- Les données destinées à Chart.js sont passées avec le filtre `json_script`, puis lues par un fichier JS dédié dans `static/js/dashboard/`.
- Chart.js est servi depuis `static/vendor/` (pas de dépendance à un CDN en production).
- CSS : un fichier global `static/css/main.css` + un fichier par page si nécessaire. Pas de style en ligne.

## 9. Configuration et environnements

- Les réglages sensibles et variables sont lus dans l'environnement.
- `config/settings/dev.py` : `DEBUG=True`, SQLite autorisée si `POSTGRES_HOST` n'est pas défini.
- `config/settings/prod.py` : `DEBUG=False`, hôtes autorisés, cookies sécurisés, HTTPS, PostgreSQL obligatoire.
- Variables d'environnement (documentées dans `.env.example`) :

| Variable | Rôle |
|---|---|
| `DJANGO_SETTINGS_MODULE` | Module de réglages (`config.settings.dev` / `config.settings.prod`) |
| `DJANGO_SECRET_KEY` | Clé secrète Django |
| `DJANGO_DEBUG` | Mode debug (`1` / `0`) |
| `DJANGO_ALLOWED_HOSTS` | Hôtes autorisés, séparés par des virgules |
| `POSTGRES_DB` | Nom de la base |
| `POSTGRES_USER` | Utilisateur PostgreSQL |
| `POSTGRES_PASSWORD` | Mot de passe PostgreSQL |
| `POSTGRES_HOST` | Hôte PostgreSQL (`db` dans Docker) |
| `POSTGRES_PORT` | Port PostgreSQL |

- Docker Compose : services `web` (Django) et `db` (PostgreSQL) ; `web` démarre après que `db` est déclaré sain (`healthcheck`) ; la base utilise un volume persistant.
- Production : Gunicorn derrière Nginx, HTTPS, `collectstatic`, `python manage.py check --deploy` sans avertissement bloquant.

## 10. Conventions de nommage

### 10.1 Langue

- **Identifiants du code** (variables, fonctions, classes, champs, URL) : anglais.
- **Interface utilisateur** (libellés, messages, `verbose_name`, titres) : français.
- **Commentaires, docstrings, commits, documentation** : français.

### 10.2 Glossaire métier (français -> code)

| Français | Code |
|---|---|
| Branche | `Branch` / `branch` |
| Machine | `Machine` / `machine` |
| Inspection | `Inspection` / `inspection` |
| Anomalie | `anomaly` |
| Criticité | `criticality` |
| Temps estimatif d'intervention | `estimated_intervention_minutes` |
| Commentaire | `comment` |
| Historique | liste des inspections (`inspection_list`) |
| Tableau de bord | `dashboard` |
| Exportation Excel | `export_excel` |

Utiliser **toujours** le même terme anglais pour un même concept. Pas de synonymes (`defect`, `issue`, `severity`...).

### 10.3 Python

| Élément | Convention | Exemple |
|---|---|---|
| Modules et packages | `snake_case`, court | `selectors.py` |
| Classes | `PascalCase` | `InspectionFilterForm` |
| Fonctions et méthodes | `snake_case`, verbe + complément | `create_inspection` |
| Variables | `snake_case`, nom explicite | `filtered_inspections` |
| Constantes | `UPPER_SNAKE_CASE` | `DEFAULT_PAGE_SIZE` |
| Attribut/méthode interne | préfixe `_` | `_build_header_row` |
| Booléens | préfixe `is_`, `has_`, `can_` | `is_critical` |
| QuerySet / liste | nom pluriel | `inspections` |
| Objet unique | nom singulier | `inspection` |

Pas d'abréviations obscures (`insp`, `mch`, `cnt`). Exceptions courantes admises : `qs`, `pk`, `id`, `url`.

### 10.4 Django

| Élément | Convention | Exemple |
|---|---|---|
| Application | pluriel, `snake_case` | `inspections` |
| Modèle | singulier, `PascalCase` | `Inspection` |
| Champ date | suffixe `_date` | `inspection_date` |
| Champ heure | suffixe `_time` | `inspection_time` |
| Champ date + heure | suffixe `_at` | `created_at`, `updated_at` |
| Clé étrangère | nom du modèle ciblé, singulier | `machine`, `branch` |
| Quantité | suffixe avec l'unité | `estimated_intervention_minutes` |
| `related_name` | pluriel du modèle porteur | `machines`, `inspections` |
| Choix (`TextChoices`) | `PascalCase` + valeurs `UPPER_SNAKE` | `Criticality.HIGH` |
| Vue basée sur classe | `<Model><Action>View` | `InspectionListView`, `InspectionCreateView` |
| Vue fonction | `verbe_complément` | `export_inspections_excel` |
| Formulaire de saisie | `<Model>Form` | `InspectionForm` |
| Formulaire de filtres | `<Model>FilterForm` | `InspectionFilterForm` |
| Nom d'URL | `<model>_<action>` | `inspection_list` |
| Migration | nom explicite via `--name` | `add_criticality_to_inspection` |
| Tests | `test_<module>.py`, `<Sujet>Tests`, `test_<comportement>` | `test_rejects_missing_criticality` |

Actions standard : `list`, `detail`, `create`, `update`, `delete`, `export_excel`.

### 10.5 Services et selectors

| Type | Préfixe | Exemples |
|---|---|---|
| Lecture d'une liste | `list_` | `list_inspections(filters)` |
| Lecture d'un objet | `get_` | `get_inspection(pk)` |
| Agrégation / statistique | `count_`, `compute_` | `count_anomalies_by_criticality()` |
| Création | `create_` | `create_inspection(data, user)` |
| Modification | `update_` | `update_inspection(inspection, data)` |
| Suppression | `delete_` | `delete_inspection(inspection)` |
| Export | `build_` | `build_inspections_workbook(inspections)` |

### 10.5 bis Templates, statique et URL

| Élément | Convention | Exemple |
|---|---|---|
| Template | `<app>/<model>_<usage>.html` | `inspections/inspection_form.html` |
| Fragment | préfixe `_` | `_inspection_table.html` |
| Fichiers CSS / JS | `kebab-case` | `inspection-list.js` |
| Classes CSS | `kebab-case` (style BEM léger) | `inspection-table__row--critical` |
| Identifiants HTML | `kebab-case` | `criticality-chart` |
| Chemins d'URL | minuscules, pluriel, `-` | `/inspections/export/` |

### 10.6 Git, configuration, divers

| Élément | Convention | Exemple |
|---|---|---|
| Branches | `type/T-xxx-slug` | `feature/T-041-services-inspection` |
| Commits | Conventional Commits | `feat(inspections): ajouter le filtre par criticité` |
| Variables d'environnement | `UPPER_SNAKE_CASE`, préfixe `DJANGO_` ou `POSTGRES_` | `DJANGO_SECRET_KEY` |
| Services Docker | minuscules | `web`, `db` |
| Fichiers de script | `snake_case.py` | `load_demo_data.py` |

## 11. Gestion des erreurs et journalisation

- Les erreurs métier prévisibles lèvent `ValidationError` (Django) ; les vues les convertissent en messages utilisateur.
- Utiliser `get_object_or_404` pour les objets introuvables.
- Pas de `except:` nu ni d'`except Exception` silencieux.
- Journaliser avec `logging.getLogger(__name__)` ; ne jamais journaliser de mot de passe ni de secret.
- Messages utilisateur en français via le framework `messages`.

## 12. Performance

- Toujours paginer les listes (25 éléments par page par défaut).
- Éviter les N+1 : `select_related("machine__branch")` pour l'historique.
- Calculer les statistiques en base (`Count`, `Avg`, `Sum`, `TruncMonth`) et non en Python.
- Ajouter un index avant d'optimiser autrement, après mesure.

## 13. Sécurité

- Authentification obligatoire sur toutes les pages hors connexion.
- CSRF activé, échappement automatique des templates conservé.
- Mots de passe validés par les validateurs Django.
- Export Excel : neutralisation de l'injection de formules.
- Cookies de session sécurisés en production, HTTPS, `check --deploy`.
- Aucun secret dans le dépôt ni dans l'image Docker.

## 14. Ajouter une fonctionnalité : check-list

1. Identifier la tâche dans `TASK.md`.
2. Déterminer l'application concernée (ou en créer une en respectant §5).
3. Modèle -> migration nommée.
4. Selectors (lecture) et services (écriture).
5. Formulaire.
6. Vue + URL (nom conforme au §7).
7. Template (`<app>/<model>_<usage>.html`).
8. Tests (modèle, services/selectors, vue, permissions).
9. Mettre à jour les documents si l'architecture ou les nommages changent.
10. Lint, tests, PR (voir `CONTRIBUTING.md`).

## 15. Décisions d'architecture

| # | Décision | Raison |
|---|---|---|
| ADR-1 | MVT Django + couche `services` / `selectors` | Vues fines, logique testable, maintenance facilitée |
| ADR-2 | Rendu côté serveur, pas d'API REST en v1 | Périmètre v1 centré sur l'interface web |
| ADR-3 | Branche d'une inspection dérivée de la machine | Éviter les incohérences entre branche et machine |
| ADR-4 | `on_delete=PROTECT` sur les relations | Préserver l'historique des inspections |
| ADR-5 | Réglages séparés dev / prod | Sécurité de production, clarté |
| ADR-6 | Chart.js en local (`static/vendor/`) | Pas de dépendance externe au runtime |
| ADR-7 | Identifiants en anglais, interface en français | Code homogène, interface adaptée aux utilisateurs |

Toute nouvelle décision structurante est ajoutée à ce tableau dans la PR qui l'introduit.

## 16. Évolutions prévues (hors v1)

Le découpage en applications permet d'ajouter sans refonte : suivi de la résolution des anomalies, interventions réalisées (nouvelle application `interventions` dépendant de `inspections`), analyses avancées (extension de `dashboard`), éventuelle API REST (couche supplémentaire s'appuyant sur les mêmes services et selectors).
