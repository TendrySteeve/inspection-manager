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

- [ ] **D-01** Niveaux de criticité. Hypothèse : `LOW` (faible), `MEDIUM` (moyenne), `HIGH` (élevée), `CRITICAL` (critique).
- [ ] **D-02** Rôles et permissions. Hypothèse v1 : tout utilisateur authentifié peut lire/écrire ; seul l'administrateur gère les utilisateurs et peut supprimer.
- [ ] **D-03** Une inspection sans anomalie est-elle autorisée ? Hypothèse : oui (anomalie et criticité vides).
- [ ] **D-04** Unité du temps estimatif d'intervention. Hypothèse : minutes (`estimated_intervention_minutes`).
- [ ] **D-05** Champs des branches et machines. Hypothèse : branche = `name` (unique) + `description` ; machine = `name`, `reference` (unique), `branch`, `description`.
- [ ] **D-06** Convention de langue. Hypothèse : identifiants en anglais, interface/commentaires/commits/documentation en français.
- [ ] **D-07** Outillage qualité. Hypothèse : Ruff (lint + format), tests via `manage.py test`.

---

## Phase 0 - Initialisation du projet

- [ ] **T-001** Créer le dépôt Git, le `.gitignore` (Python, `.env`, `db.sqlite3`, `media/`, `.venv/`) et la branche `main` protégée
  - Responsable : à assigner · Dépend de : -
- [ ] **T-002** Créer le projet Django `config`, `manage.py`, `requirements.txt` et `requirements-dev.txt`
  - Responsable : à assigner · Dépend de : T-001
- [ ] **T-003** Séparer les réglages par environnement (`base`, `dev`, `prod`), lecture des variables d'environnement, fournir `.env.example`
  - Responsable : à assigner · Dépend de : T-002
  - Critères : aucun secret dans le dépôt ; `LANGUAGE_CODE = "fr"` ; fuseau horaire défini ; SQLite en dev local, PostgreSQL via variables
- [ ] **T-004** Configurer Ruff (lint + format) et les hooks `pre-commit`
  - Responsable : à assigner · Dépend de : T-002, D-07
- [ ] **T-005** Écrire `Dockerfile`, `compose.yaml` (services `web` et `db`, `healthcheck` PostgreSQL, volume persistant) et `.dockerignore`
  - Responsable : à assigner · Dépend de : T-003
  - Critères : `docker compose up --build` démarre l'application ; `web` attend que `db` soit sain
- [ ] **T-006** Créer le template `base.html`, la navigation, le CSS de base et la structure `static/`
  - Responsable : à assigner · Dépend de : T-002
- [ ] **T-007** Mettre en place l'intégration continue (lint + tests à chaque PR)
  - Responsable : à assigner · Dépend de : T-004

## Phase 1 - Authentification (`apps/accounts`)

- [ ] **T-010** Créer l'application `accounts` et brancher ses URL
  - Responsable : à assigner · Dépend de : T-002
- [ ] **T-011** Pages de connexion et de déconnexion (identifiant + mot de passe)
  - Responsable : à assigner · Dépend de : T-006, T-010
- [ ] **T-012** Protéger toutes les pages (sauf connexion) pour les utilisateurs authentifiés
  - Responsable : à assigner · Dépend de : T-011
- [ ] **T-013** Appliquer les permissions définies en D-02
  - Responsable : à assigner · Dépend de : T-012, D-02
- [ ] **T-014** Documenter et tester la création du compte administrateur initial (`createsuperuser`)
  - Responsable : à assigner · Dépend de : T-011
- [ ] **T-015** Tests : connexion réussie/échouée, accès refusé sans authentification
  - Responsable : à assigner · Dépend de : T-012

## Phase 2 - Gestion des branches (`apps/branches`)

- [ ] **T-020** Modèle `Branch` + migration + enregistrement dans l'admin
  - Responsable : à assigner · Dépend de : T-003, D-05
- [ ] **T-021** Liste et détail des branches
  - Responsable : à assigner · Dépend de : T-020, T-012
- [ ] **T-022** Création et modification d'une branche (formulaire validé)
  - Responsable : à assigner · Dépend de : T-021
- [ ] **T-023** Tests des modèles, services, selectors et vues des branches
  - Responsable : à assigner · Dépend de : T-022

## Phase 3 - Gestion des machines (`apps/machines`)

- [ ] **T-030** Modèle `Machine` (FK `Branch`, `on_delete=PROTECT`) + migration + admin
  - Responsable : à assigner · Dépend de : T-020, D-05
- [ ] **T-031** Liste des machines avec filtre par branche et recherche par nom/référence
  - Responsable : à assigner · Dépend de : T-030, T-012
- [ ] **T-032** Création et modification d'une machine
  - Responsable : à assigner · Dépend de : T-031
- [ ] **T-033** Page détail d'une machine avec l'historique de ses inspections
  - Responsable : à assigner · Dépend de : T-032, T-041
- [ ] **T-034** Tests des modèles, services, selectors et vues des machines
  - Responsable : à assigner · Dépend de : T-032

## Phase 4 - Gestion des inspections (`apps/inspections`)

- [ ] **T-040** Modèle `Inspection` (machine, date, heure, anomalie, criticité, temps estimatif, commentaire, `created_by`, horodatages) + migration + admin
  - Responsable : à assigner · Dépend de : T-030, D-01, D-03, D-04
  - Critères : criticité obligatoire si anomalie ; validation dans `clean()`
- [ ] **T-041** Services `create_inspection`, `update_inspection`, `delete_inspection`
  - Responsable : à assigner · Dépend de : T-040
- [ ] **T-042** Formulaire de saisie d'une inspection (branche -> machine, date, heure, anomalie, criticité, temps, commentaire)
  - Responsable : à assigner · Dépend de : T-041
- [ ] **T-043** Vues création, modification, suppression (avec confirmation) et détail
  - Responsable : à assigner · Dépend de : T-042
- [ ] **T-044** Tests : règles de validation, services, vues, permissions
  - Responsable : à assigner · Dépend de : T-043

## Phase 5 - Historique, recherche et filtres

- [ ] **T-050** Selector `list_inspections(filters)` : recherche par machine, filtres branche / période / criticité, tri, sans requêtes N+1
  - Responsable : à assigner · Dépend de : T-040
- [ ] **T-051** Page historique : tableau paginé, formulaire de filtres, conservation des filtres dans l'URL
  - Responsable : à assigner · Dépend de : T-050, T-006
- [ ] **T-052** Tests : chaque filtre, combinaison de filtres, pagination
  - Responsable : à assigner · Dépend de : T-051

## Phase 6 - Tableau de bord (`apps/dashboard`)

- [ ] **T-060** Créer l'application `dashboard` et ses selectors d'agrégation (ORM : `Count`, `Avg`, `Sum`, `TruncMonth`)
  - Responsable : à assigner · Dépend de : T-040
- [ ] **T-061** Indicateurs : nombre total d'inspections, nombre d'anomalies
  - Responsable : à assigner · Dépend de : T-060
- [ ] **T-062** Répartition des anomalies par criticité et des inspections par branche
  - Responsable : à assigner · Dépend de : T-060
- [ ] **T-063** Machines ayant le plus d'anomalies (classement)
  - Responsable : à assigner · Dépend de : T-060
- [ ] **T-064** Évolution des inspections par période et analyse des temps estimatifs d'intervention
  - Responsable : à assigner · Dépend de : T-060
- [ ] **T-065** Intégrer Chart.js (fichier local dans `static/`), données transmises avec `json_script`
  - Responsable : à assigner · Dépend de : T-061, T-062, T-063, T-064
- [ ] **T-066** Tests des selectors de statistiques (jeux de données connus)
  - Responsable : à assigner · Dépend de : T-064

## Phase 7 - Exportation Excel

- [ ] **T-070** Service d'export OpenPyXL : fichier `.xlsx` structuré, en-tête gelé, filtres automatiques
  - Responsable : à assigner · Dépend de : T-050
- [ ] **T-071** Mise en forme conditionnelle selon la criticité
  - Responsable : à assigner · Dépend de : T-070
- [ ] **T-072** Protection contre l'injection de formules sur toutes les cellules texte
  - Responsable : à assigner · Dépend de : T-070
- [ ] **T-073** Vue et bouton d'export appliquant les filtres de l'historique
  - Responsable : à assigner · Dépend de : T-051, T-070
- [ ] **T-074** Tests : contenu du fichier, filtres appliqués, neutralisation de `=`, `+`, `-`, `@`
  - Responsable : à assigner · Dépend de : T-073

## Phase 8 - Qualité et sécurité

- [ ] **T-080** Atteindre une couverture de tests d'au moins 80 % sur `services` et `selectors`
  - Responsable : à assigner · Dépend de : T-044, T-052, T-066, T-074
- [ ] **T-081** Revue de sécurité : CSRF, échappement, permissions, validateurs de mot de passe, `python manage.py check --deploy`
  - Responsable : à assigner · Dépend de : T-013
- [ ] **T-082** Vérifier l'absence de secrets dans le dépôt et dans l'image Docker
  - Responsable : à assigner · Dépend de : T-005
- [ ] **T-083** Audit des requêtes lentes ou N+1 sur historique, dashboard et export
  - Responsable : à assigner · Dépend de : T-065, T-073

## Phase 9 - Déploiement

- [ ] **T-090** Configuration de production : Gunicorn, `DEBUG=False`, `ALLOWED_HOSTS`, `SECRET_KEY` via environnement
  - Responsable : à assigner · Dépend de : T-003, T-081
- [ ] **T-091** Reverse proxy Nginx, HTTPS, gestion des fichiers statiques et `media/`
  - Responsable : à assigner · Dépend de : T-090
- [ ] **T-092** Volume persistant PostgreSQL et stratégie de sauvegarde (`pg_dump`) testée par une restauration
  - Responsable : à assigner · Dépend de : T-005
- [ ] **T-093** Image Docker dédiée à la production
  - Responsable : à assigner · Dépend de : T-090

## Phase 10 - Documentation et recette

- [ ] **T-100** Mettre à jour le `README.md` avec les commandes réellement utilisées
  - Responsable : à assigner · Dépend de : T-093
- [ ] **T-101** Jeu de données de démonstration (script dans `scripts/`)
  - Responsable : à assigner · Dépend de : T-040
- [ ] **T-102** Recette fonctionnelle de la v1 selon le périmètre du README (§9)
  - Responsable : à assigner · Dépend de : T-080, T-093
- [ ] **T-103** Publier la version `v1.0.0` (tag Git + notes de version)
  - Responsable : à assigner · Dépend de : T-102

---

## Hors périmètre v1 (backlog)

Ne pas démarrer avant validation de la v1.

- [ ] **B-01** Suivi de la résolution des anomalies
- [ ] **B-02** Enregistrement des interventions réalisées
- [ ] **B-03** Analyses avancées (tendances, prévision des défaillances)
