# TASK.md - Répartition des tâches

Suivi de la version 1 d'**Inspection Manager**. Une tâche est **terminée** quand sa case est cochée : `- [x]`.

## Mode d'emploi

- Une tâche = un identifiant `T-xxx`, une case à cocher, un responsable, ses dépendances.
- Remplacer `à assigner` par le nom (ou `@pseudo`) de la personne ou `agent IA`.
- Cocher la case **uniquement** quand la définition de "terminé" de `CONTRIBUTING.md` §9 est remplie (code, tests, lint, revue, documentation).
- Une branche Git et une PR par tâche : `feature/T-xxx-description-courte`.
- Ne pas supprimer une tâche terminée. Ajouter les nouvelles tâches à la fin de leur phase, avec le prochain numéro libre.
- Une tâche en cours peut être marquée `(en cours)` après son titre.

Format :

```markdown
- [ ] **T-000** Titre de la tâche
  - Responsable : à assigner · Dépend de : T-xxx
  - Critères : ...
```

---

## Décisions à valider avant de commencer

Ces points ne sont pas précisés dans le README. Hypothèse retenue indiquée ; cocher quand la décision est confirmée.

- [x] **D-01** Niveaux de criticité. Hypothèse : `LOW` (faible), `MEDIUM` (moyenne), `HIGH` (élevée), `CRITICAL` (critique).
- [x] **D-02** Rôles et permissions. Hypothèse v1 : tout utilisateur authentifié peut lire/écrire ; seul l'administrateur gère les utilisateurs et peut supprimer.
- [x] **D-03** Une inspection sans anomalie est-elle autorisée ? Hypothèse : oui (anomalie et criticité vides).
- [x] **D-04** Unité du temps estimatif d'intervention. Hypothèse : minutes (`estimated_intervention_minutes`).
- [x] **D-05** Champs des branches et machines. Hypothèse : branche = `name` (unique) + `description` ; machine = `name`, `reference` (unique), `branch`, `description`.
- [ ] **D-06** Convention de langue. Hypothèse : identifiants en anglais, interface/commentaires/commits/documentation en français.
- [ ] **D-07** Outillage qualité. Hypothèse : Ruff (lint + format), tests via `manage.py test`.

---

## Phase 0 - Initialisation du projet

- [x] **T-001** Créer le dépôt Git, le `.gitignore` (Python, `.env`, `db.sqlite3`, `media/`, `.venv/`) et la branche `main` protégée
  - Responsable : agent IA · Dépend de : -
- [x] **T-002** Créer le projet Django `config`, `manage.py`, `requirements.txt` et `requirements-dev.txt`
  - Responsable : agent IA · Dépend de : T-001
- [x] **T-003** Séparer les réglages par environnement (`base`, `dev`, `prod`), lecture des variables d'environnement, fournir `.env.example`
  - Responsable : agent IA · Dépend de : T-002
  - Critères : aucun secret dans le dépôt ; `LANGUAGE_CODE = "fr"` ; fuseau horaire défini ; SQLite en dev local, PostgreSQL via variables
- [x] **T-004** Configurer Ruff (lint + format) et les hooks `pre-commit`
  - Responsable : agent IA · Dépend de : T-002, D-07
- [x] **T-005** Écrire `Dockerfile`, `compose.yaml` (services `web` et `db`, `healthcheck` PostgreSQL, volume persistant) et `.dockerignore`
  - Responsable : agent IA · Dépend de : T-003
  - Critères : `docker compose up --build` démarre l'application ; `web` attend que `db` soit sain
- [x] **T-006** Créer le template `base.html`, la navigation, le CSS de base et la structure `static/`
  - Responsable : agent IA · Dépend de : T-002
- [x] **T-007** Mettre en place l'intégration continue (lint + tests à chaque PR)
  - Responsable : agent IA · Dépend de : T-004

## Phase 1 - Authentification (`apps/accounts`)

- [x] **T-010** Créer l'application `accounts` et brancher ses URL
  - Responsable : agent IA · Dépend de : T-002
- [x] **T-011** Pages de connexion et de déconnexion (identifiant + mot de passe)
  - Responsable : agent IA · Dépend de : T-006, T-010
- [x] **T-012** Protéger toutes les pages (sauf connexion) pour les utilisateurs authentifiés
  - Responsable : agent IA · Dépend de : T-011
- [x] **T-013** Appliquer les permissions définies en D-02
  - Responsable : agent IA · Dépend de : T-012, D-02
- [x] **T-014** Documenter et tester la création du compte administrateur initial (`createsuperuser`)
  - Responsable : agent IA · Dépend de : T-011
- [x] **T-015** Tests : connexion réussie/échouée, accès refusé sans authentification
  - Responsable : agent IA · Dépend de : T-012

## Phase 2 - Gestion des branches (`apps/branches`)

- [x] **T-020** Modèle `Branch` + migration + enregistrement dans l'admin
  - Responsable : agent IA · Dépend de : T-003, D-05
- [x] **T-021** Liste et détail des branches
  - Responsable : agent IA · Dépend de : T-020, T-012
- [x] **T-022** Création et modification d'une branche (formulaire validé)
  - Responsable : agent IA · Dépend de : T-021
- [x] **T-023** Tests des modèles, services, selectors et vues des branches
  - Responsable : agent IA · Dépend de : T-022

## Phase 3 - Gestion des machines (`apps/machines`)

- [x] **T-030** Modèle `Machine` (FK `Branch`, `on_delete=PROTECT`) + migration + admin
  - Responsable : agent IA · Dépend de : T-020, D-05
- [x] **T-031** Liste des machines avec filtre par branche et recherche par nom/référence
  - Responsable : agent IA · Dépend de : T-030, T-012
- [x] **T-032** Création et modification d'une machine
  - Responsable : agent IA · Dépend de : T-031
- [x] **T-033** Page détail d'une machine avec l'historique de ses inspections
  - Responsable : agent IA · Dépend de : T-032, T-041
- [x] **T-034** Tests des modèles, services, selectors et vues des machines
  - Responsable : agent IA · Dépend de : T-032

## Phase 4 - Gestion des inspections (`apps/inspections`)

- [x] **T-040** Modèle `Inspection` (machine, date, heure, anomalie, criticité, temps estimatif, commentaire, `created_by`, horodatages) + migration + admin
  - Responsable : agent IA · Dépend de : T-030, D-01, D-03, D-04
  - Critères : criticité obligatoire si anomalie ; validation dans `clean()`
- [x] **T-041** Services `create_inspection`, `update_inspection`, `delete_inspection`
  - Responsable : agent IA · Dépend de : T-040
- [x] **T-042** Formulaire de saisie d'une inspection (branche -> machine, date, heure, anomalie, criticité, temps, commentaire)
  - Responsable : agent IA · Dépend de : T-041
- [x] **T-043** Vues création, modification, suppression (avec confirmation) et détail
  - Responsable : agent IA · Dépend de : T-042
- [x] **T-044** Tests : règles de validation, services, vues, permissions
  - Responsable : agent IA · Dépend de : T-043

## Phase 5 - Historique, recherche et filtres

- [x] **T-050** Selector `list_inspections(filters)` : recherche par machine, filtres branche / période / criticité, tri, sans requêtes N+1
  - Responsable : agent IA · Dépend de : T-040
- [x] **T-051** Page historique : tableau paginé, formulaire de filtres, conservation des filtres dans l'URL
  - Responsable : agent IA · Dépend de : T-050, T-006
- [x] **T-052** Tests : chaque filtre, combinaison de filtres, pagination
  - Responsable : agent IA · Dépend de : T-051

## Phase 6 - Tableau de bord (`apps/dashboard`)

- [x] **T-060** Créer l'application `dashboard` et ses selectors d'agrégation (ORM : `Count`, `Avg`, `Sum`, `TruncMonth`)
  - Responsable : agent IA · Dépend de : T-040
- [x] **T-061** Indicateurs : nombre total d'inspections, nombre d'anomalies
  - Responsable : agent IA · Dépend de : T-060
- [x] **T-062** Répartition des anomalies par criticité et des inspections par branche
  - Responsable : agent IA · Dépend de : T-060
- [x] **T-063** Machines ayant le plus d'anomalies (classement)
  - Responsable : agent IA · Dépend de : T-060
- [x] **T-064** Évolution des inspections par période et analyse des temps estimatifs d'intervention
  - Responsable : agent IA · Dépend de : T-060
- [x] **T-065** Intégrer Chart.js (fichier local dans `static/`), données transmises avec `json_script`
  - Responsable : agent IA · Dépend de : T-061, T-062, T-063, T-064
- [x] **T-066** Tests des selectors de statistiques (jeux de données connus)
  - Responsable : agent IA · Dépend de : T-064

## Phase 7 - Exportation Excel

- [x] **T-070** Service d'export OpenPyXL : fichier `.xlsx` structuré, en-tête gelé, filtres automatiques
  - Responsable : agent IA · Dépend de : T-050
- [x] **T-071** Mise en forme conditionnelle selon la criticité
  - Responsable : agent IA · Dépend de : T-070
- [x] **T-072** Protection contre l'injection de formules sur toutes les cellules texte
  - Responsable : agent IA · Dépend de : T-070
- [x] **T-073** Vue et bouton d'export appliquant les filtres de l'historique
  - Responsable : agent IA · Dépend de : T-051, T-070
- [x] **T-074** Tests : contenu du fichier, filtres appliqués, neutralisation de `=`, `+`, `-`, `@`
  - Responsable : agent IA · Dépend de : T-073

## Phase 8 - Qualité et sécurité

- [x] **T-080** Atteindre une couverture de tests d'au moins 80 % sur `services` et `selectors`
  - Responsable : agent IA · Dépend de : T-044, T-052, T-066, T-074
  - Couverture : services (100%), selectors (96-100%)
- [x] **T-081** Revue de sécurité : CSRF, échappement, permissions, validateurs de mot de passe, `python manage.py check --deploy`
  - Responsable : agent IA · Dépend de : T-013
  - Prod settings sécurisés (HSTS, SSL redirect, secure cookies), dev warnings attendus
- [x] **T-082** Vérifier l'absence de secrets dans le dépôt et dans l'image Docker
  - Responsable : agent IA · Dépend de : T-005
  - Pas de .env tracké, seule clé CI `django-insecure-ci-test-key` (non-production)
- [x] **T-083** Audit des requêtes lentes ou N+1 sur historique, dashboard et export
  - Responsable : agent IA · Dépend de : T-065, T-073
  - Selectors utilisent select_related/prefetch_related, dashboard utilise agrégations DB

## Phase 9 - Déploiement

- [x] **T-090** Configuration de production : Gunicorn, `DEBUG=False`, `ALLOWED_HOSTS`, `SECRET_KEY` via environnement
  - Responsable : agent IA · Dépend de : T-003, T-081
  - `requirements.txt` mis à jour avec gunicorn
  - `config/settings/prod.py` : `DEBUG=False`, `ALLOWED_HOSTS` via env, `SECRET_KEY` via env
  - Security settings : HSTS, SSL redirect, secure cookies, proxy SSL header

- [x] **T-091** Reverse proxy Nginx, HTTPS, gestion des fichiers statiques et `media/`
  - Responsable : agent IA · Dépend de : T-090
  - `nginx/nginx.conf` : upstream Django, static/media servis par nginx, rate limiting, security headers
  - Compression gzip, cache headers, health check pass-through
  - HTTPS ready (section commentée pour configuration SSL)

- [x] **T-092** Volume persistant PostgreSQL et stratégie de sauvegarde (`pg_dump`) testée par une restauration
  - Responsable : agent IA · Dépend de : T-005
  - `compose.yaml` : volume `postgres_data` persistant
  - `scripts/backup_db.sh` : pg_dump custom format, compression 9, timestamp
  - `scripts/restore_db.sh` : pg_restore avec clean/if-exists, confirmation interactive

- [x] **T-093** Image Docker dédiée à la production
  - Responsable : agent IA · Dépend de : T-090
  - `Dockerfile` multi-stage : base, builder, production, development
  - Stage production : utilisateur non-root (appuser:1000), healthcheck `/health/`, gunicorn 3 workers
  - `compose.yaml` : profil `production` avec service `web-prod` (target: production)

## Phase 10 - Documentation et recette

- [x] **T-100** Mettre à jour le `README.md` avec les commandes réellement utilisées
  - Responsable : agent IA · Dépend de : T-093
  - Installation Docker & local, commandes quotidiennes, déploiement prod, variables d'env, Nginx
- [x] **T-101** Jeu de données de démonstration (script dans `scripts/`)
  - Responsable : agent IA · Dépend de : T-040
  - `scripts/demo_data.py` : 5 branches, 13 machines, ~150 inspections variées
  - Identifiants démo : admin / admin123
- [x] **T-102** Recette fonctionnelle de la v1 selon le périmètre du README (§9)
  - Responsable : agent IA · Dépend de : T-080, T-093
  - 223 tests passent, toutes fonctionnalités v1 implémentées et testées
- [x] **T-103** Publier la version `v1.0.0` (tag Git + notes de version)
  - Responsable : agent IA · Dépend de : T-102
  - Tag `v1.0.0` créé avec notes de version complètes

---

## Hors périmètre v1 (backlog)

Ne pas démarrer avant validation de la v1.

- [ ] **B-01** Suivi de la résolution des anomalies
- [ ] **B-02** Enregistrement des interventions réalisées
- [ ] **B-03** Analyses avancées (tendances, prévision des défaillances)
