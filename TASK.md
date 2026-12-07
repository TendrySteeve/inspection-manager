# TASK.md - Répartition des tâches

<<<<<<< HEAD
> Backlog de référence pour conduire le projet **Inspection Manager**, depuis l'initialisation du dépôt jusqu'à la livraison d'une version web Django conteneurisée avec Docker.
>
> Les tâches sont organisées en sprints. Chaque tâche possède un identifiant stable, une priorité, une description, un objectif et une case à cocher. L'agent IA ne doit cocher une tâche qu'après avoir réalisé et vérifié ses critères d'acceptation.
>
> **Règle de suivi :** `- [ ]` signifie « à faire » et `- [x]` signifie « terminée et vérifiée ». Une tâche partiellement réalisée reste non cochée.
>
> **Note de migration (Desktop → web) :** le projet est passé d'une application Desktop (PyQt6, SQLAlchemy, PyInstaller) à une application web Django conteneurisée avec Docker. Les cases cochées de la version Desktop ont été remises à zéro, car elles ne valident pas le code Django. Le code Desktop existant peut servir de référence fonctionnelle (règles de validation, cas de test) mais n'est pas réutilisé tel quel. Aucune règle métier n'a été ajoutée ni modifiée par cette migration.
=======
Suivi de la version 1 d'**Inspection Manager**. Une tâche est **terminée** quand sa case est cochée : `- [x]`.
>>>>>>> sprint/01-initialisation

## Mode d'emploi

- Une tâche = un identifiant `T-xxx`, une case à cocher, un responsable, ses dépendances.
- Remplacer `à assigner` par le nom (ou `@pseudo`) de la personne ou `agent IA`.
- Cocher la case **uniquement** quand la définition de "terminé" de `CONTRIBUTING.md` §9 est remplie (code, tests, lint, revue, documentation).
- Une branche Git et une PR par tâche : `feature/T-xxx-description-courte`.
- Ne pas supprimer une tâche terminée. Ajouter les nouvelles tâches à la fin de leur phase, avec le prochain numéro libre.
- Une tâche en cours peut être marquée `(en cours)` après son titre.

Format :

<<<<<<< HEAD
- Un sprint correspond à une branche Git dédiée.
- Une tâche correspond à un commit logique et autonome.
- Ne pas regrouper plusieurs tâches indépendantes dans un seul commit.
- Ne pas passer au sprint suivant tant que les tâches du sprint courant ne sont pas terminées, vérifiées et intégrées.
- Avant de créer une branche, vérifier l'état du dépôt et ne jamais écraser le travail local existant.

Convention de nommage des branches :

```text
sprint/01-initialisation
sprint/02-authentification
sprint/03-branches
sprint/04-machines
sprint/05-inspections
sprint/06-historique
sprint/07-dashboard
sprint/08-export-excel
sprint/09-tests-fiabilisation
sprint/10-docker
=======
```markdown
- [ ] **T-000** Titre de la tâche
  - Responsable : à assigner · Dépend de : T-xxx
  - Critères : ...
>>>>>>> sprint/01-initialisation
```

---

<<<<<<< HEAD
```text
feat(auth): implement administrator initialization
feat(branch): add branch management
fix(inspection): validate inspection data
test(machine): add machine service tests
build(docker): configure application image
docs(project): document local setup
```
=======
## Décisions à valider avant de commencer
>>>>>>> sprint/01-initialisation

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

<<<<<<< HEAD
**Branche :** `sprint/01-initialisation`  
**Objectif du sprint :** mettre en place un environnement Python reproductible, un projet Django maintenable et les fondations de l'architecture en couches.
=======
## Phase 1 - Authentification (`apps/accounts`)
>>>>>>> sprint/01-initialisation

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

<<<<<<< HEAD
**Description :**
- Examiner tous les fichiers et dossiers existants avant de modifier le projet.
- Identifier les fichiers de configuration, le point d'entrée éventuel, les dépendances et les ressources déjà présentes.
- Vérifier l'état Git et les éventuelles modifications non commitées.
- Comparer l'organisation existante avec les principes de `AGENT.md`.
- Identifier le code de la version Desktop (PyQt6, SQLAlchemy) éventuellement présent : il sert de référence fonctionnelle, mais ne doit pas être supprimé sans autorisation.
- Ne pas remplacer une structure existante sans raison technique démontrée.
=======
- [ ] **T-020** Modèle `Branch` + migration + enregistrement dans l'admin
  - Responsable : à assigner · Dépend de : T-003, D-05
- [ ] **T-021** Liste et détail des branches
  - Responsable : à assigner · Dépend de : T-020, T-012
- [ ] **T-022** Création et modification d'une branche (formulaire validé)
  - Responsable : à assigner · Dépend de : T-021
- [ ] **T-023** Tests des modèles, services, selectors et vues des branches
  - Responsable : à assigner · Dépend de : T-022
>>>>>>> sprint/01-initialisation

## Phase 3 - Gestion des machines (`apps/machines`)

<<<<<<< HEAD
**Critères d'acceptation :**
- [ ] L'arborescence existante a été examinée.
- [ ] Le point d'entrée existant est identifié ou son absence est constatée.
- [ ] Les fichiers et dépendances déjà présents sont recensés.
- [ ] Les éventuels écarts avec l'architecture cible sont signalés.
=======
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
>>>>>>> sprint/01-initialisation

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

<<<<<<< HEAD
**Description :**
- Vérifier si le dépôt Git est déjà initialisé.
- Initialiser Git uniquement si nécessaire.
- Créer ou compléter `.gitignore`.
- Exclure au minimum l'environnement virtuel, les caches Python, les fichiers compilés, les dossiers de build, les fichiers temporaires, le fichier `.env`, les bases SQLite, les sauvegardes et les fichiers statiques collectés.
- Ne jamais exclure les fichiers source, les fichiers de configuration nécessaires (dont `.env.example`) ni les migrations Django.
- Vérifier qu'aucun secret ni fichier de base de données contenant des données réelles n'est ajouté au dépôt par inadvertance.
=======
## Phase 5 - Historique, recherche et filtres
>>>>>>> sprint/01-initialisation

- [ ] **T-050** Selector `list_inspections(filters)` : recherche par machine, filtres branche / période / criticité, tri, sans requêtes N+1
  - Responsable : à assigner · Dépend de : T-040
- [ ] **T-051** Page historique : tableau paginé, formulaire de filtres, conservation des filtres dans l'URL
  - Responsable : à assigner · Dépend de : T-050, T-006
- [ ] **T-052** Tests : chaque filtre, combinaison de filtres, pagination
  - Responsable : à assigner · Dépend de : T-051

<<<<<<< HEAD
**Critères d'acceptation :**
- [ ] Le dépôt Git est opérationnel.
- [ ] `.gitignore` couvre les fichiers générés par Python et les outils du projet.
- [ ] Les fichiers importants du projet restent suivis par Git.
- [ ] Aucun secret ou jeu de données réel n'est ajouté au dépôt.
=======
## Phase 6 - Tableau de bord (`apps/dashboard`)
>>>>>>> sprint/01-initialisation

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

<<<<<<< HEAD
**Description :**
- Créer un environnement virtuel local `.venv`.
- Vérifier la version de Python utilisée.
- Documenter la procédure d'activation sous Linux et Windows.
- S'assurer que les commandes de développement utilisent l'interpréteur de l'environnement virtuel.
- Ne pas imposer une version Python non validée ; proposer une version compatible avec les dépendances retenues et avec l'image Docker prévue.
=======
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
>>>>>>> sprint/01-initialisation

## Phase 8 - Qualité et sécurité

<<<<<<< HEAD
**Critères d'acceptation :**
- [ ] L'environnement virtuel peut être créé.
- [ ] L'environnement peut être activé sous Linux.
- [ ] La procédure Windows est documentée.
- [ ] La version Python retenue est documentée et compatible avec les bibliothèques.
=======
- [ ] **T-080** Atteindre une couverture de tests d'au moins 80 % sur `services` et `selectors`
  - Responsable : à assigner · Dépend de : T-044, T-052, T-066, T-074
- [ ] **T-081** Revue de sécurité : CSRF, échappement, permissions, validateurs de mot de passe, `python manage.py check --deploy`
  - Responsable : à assigner · Dépend de : T-013
- [ ] **T-082** Vérifier l'absence de secrets dans le dépôt et dans l'image Docker
  - Responsable : à assigner · Dépend de : T-005
- [ ] **T-083** Audit des requêtes lentes ou N+1 sur historique, dashboard et export
  - Responsable : à assigner · Dépend de : T-065, T-073
>>>>>>> sprint/01-initialisation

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

<<<<<<< HEAD
- Django : framework web full stack ;
- Matplotlib : graphiques ;
- OpenPyXL : génération Excel ;
- Gunicorn : serveur WSGI pour le conteneur ;
- pytest : tests automatisés.

Ajouter uniquement les dépendances nécessaires au socle initial. Fixer ou encadrer les versions de manière reproductible et vérifier leur compatibilité avec la version Python retenue.

Les éléments suivants sont à justifier et à faire valider avant ajout : intégration de pytest avec Django (pytest-django) ou usage de l'exécuteur de tests de Django, service des fichiers statiques en production (par exemple WhiteNoise). Ne pas ajouter de framework CSS ou JavaScript sans validation.

**Objectif :** disposer d'un ensemble de dépendances explicite et réinstallable.

**Critères d'acceptation :**
- [ ] Le fichier de dépendances est présent.
- [ ] Les bibliothèques nécessaires sont installables dans `.venv`.
- [ ] Les versions retenues sont compatibles entre elles.
- [ ] Une installation depuis le fichier de dépendances fonctionne dans un environnement propre.
- [ ] Les dépendances à valider (tests Django, fichiers statiques) sont soumises à l'utilisateur avant ajout.

### T01-005 — Définir l'arborescence et les responsabilités des modules

**Priorité : P0**

**Description :**
Définir puis créer une structure de dossiers cohérente avec l'architecture en couches décrite dans `AGENT.md` et `ARCHITECTURE.md`.

La structure doit permettre de distinguer clairement :

- le projet Django (`config/`) et son point d'entrée (`manage.py`) ;
- les applications Django par domaine fonctionnel ;
- les vues, formulaires et gabarits (présentation) ;
- les modèles et règles métier ;
- les services applicatifs ;
- les repositories ou composants d'accès aux données ;
- la configuration et l'initialisation de la base ;
- les fichiers statiques et gabarits communs ;
- les tests ;
- les fichiers de conteneurisation (`Dockerfile`, `docker-compose.yml`).

L'agent doit proposer l'arborescence avant de la créer si plusieurs organisations sont possibles. Ne pas multiplier les dossiers vides ni créer des abstractions inutiles.

**Objectif :** fournir une organisation claire qui puisse évoluer avec les fonctionnalités.

**Critères d'acceptation :**
- [ ] L'arborescence est définie et cohérente.
- [ ] Chaque dossier et chaque application Django possède une responsabilité claire.
- [ ] Les dépendances entre couches respectent l'architecture.
- [ ] Les tests sont séparés du code applicatif.

### T01-006 — Mettre en place la configuration et le démarrage de l'application

**Priorité : P0**

**Description :**
- Créer le projet Django et son point d'entrée réel (`manage.py`, `config/wsgi.py`).
- Prévoir un emplacement centralisé pour la configuration, lue depuis les variables d'environnement (clé secrète, mode débogage, hôtes autorisés, chemin de la base).
- Fournir un fichier `.env.example` sans secret ; ne jamais versionner `.env`.
- Définir la langue de l'interface (français) ; le fuseau horaire est à définir avec l'utilisateur.
- Séparer la configuration du démarrage et des vues.
- Préparer la journalisation vers la sortie standard.
- Créer un gabarit de base commun et une première page minimale permettant de vérifier que l'application démarre.

**Objectif :** disposer d'un démarrage stable, indépendant de l'implémentation des futures fonctionnalités.

**Critères d'acceptation :**
- [ ] L'application démarre depuis son point d'entrée et la première page s'affiche.
- [ ] La configuration est centralisée et lue depuis l'environnement.
- [ ] Aucun secret n'est présent dans le code ; `.env.example` ne contient aucun secret.
- [ ] Une erreur de configuration (par exemple clé secrète absente) est signalée sans être masquée.

### T01-007 — Préparer le socle SQLite et Django ORM

**Priorité : P0**

**Description :**
- Configurer SQLite comme base de données Django.
- Fournir le chemin du fichier de base par la configuration, distinct des ressources de l'application et du code.
- Initialiser le mécanisme de migrations Django.
- Définir une séparation entre configuration de la base, modèles et accès aux données (repositories).
- Prévoir une initialisation contrôlée de la base.
- Ne pas supprimer ou recréer automatiquement une base déjà existante.

**Objectif :** établir une connexion fiable à la base et préparer la persistance des futures fonctionnalités.

**Critères d'acceptation :**
- [ ] Django se connecte à une base SQLite dont le chemin est configurable.
- [ ] Les migrations s'appliquent sur une base vide.
- [ ] L'initialisation ne détruit pas une base existante.
- [ ] Le chemin de stockage peut être adapté à l'environnement (local ou conteneur).

### T01-008 — Vérifier le socle par un premier test automatisé

**Priorité : P0**

**Description :**
- Configurer pytest selon la solution validée pour les tests Django (T01-004).
- Ajouter un premier test de vérification de la configuration ou de la connexion SQLite.
- Utiliser une base temporaire de test, isolée des données de développement.
- Vérifier que les tests ne modifient jamais la base réelle de l'application.

**Objectif :** s'assurer que l'environnement, le démarrage technique et l'accès aux données sont testables.

**Critères d'acceptation :**
- [ ] pytest peut être exécuté.
- [ ] Le test du socle passe.
- [ ] Les tests utilisent une base isolée.
- [ ] La base de développement n'est pas affectée par les tests.
=======
- [ ] **T-100** Mettre à jour le `README.md` avec les commandes réellement utilisées
  - Responsable : à assigner · Dépend de : T-093
- [ ] **T-101** Jeu de données de démonstration (script dans `scripts/`)
  - Responsable : à assigner · Dépend de : T-040
- [ ] **T-102** Recette fonctionnelle de la v1 selon le périmètre du README (§9)
  - Responsable : à assigner · Dépend de : T-080, T-093
- [ ] **T-103** Publier la version `v1.0.0` (tag Git + notes de version)
  - Responsable : à assigner · Dépend de : T-102
>>>>>>> sprint/01-initialisation

---

## Hors périmètre v1 (backlog)

Ne pas démarrer avant validation de la v1.

<<<<<<< HEAD
### T02-001 — Définir le modèle utilisateur et les règles d'authentification

**Priorité : P0**

**Description :**
- Définir le modèle de données nécessaire au compte utilisateur.
- Identifier les champs strictement nécessaires à l'authentification.
- Définir les contraintes d'unicité de l'identifiant.
- Déterminer les règles de validation des champs avec l'utilisateur si elles ne sont pas spécifiées.
- Choisir, avec l'utilisateur, entre le modèle utilisateur Django par défaut et un modèle personnalisé. Ce choix doit être fait avant la première migration, car il est difficile à modifier ensuite.
- Ne pas inventer de rôles ou de permissions supplémentaires : le README demande un compte administrateur initial, mais ne détaille pas une gestion multi-rôles.

**Objectif :** disposer d'un modèle utilisateur cohérent et limité au besoin initial.

**Critères d'acceptation :**
- [ ] Le modèle utilisateur est documenté.
- [ ] Les contraintes de données sont définies.
- [ ] Les règles non spécifiées sont signalées au lieu d'être inventées.
- [ ] Le modèle utilisateur est retenu, intégré à Django et migré.

### T02-002 — Implémenter le hachage sécurisé des mots de passe

**Priorité : P0**

**Description :**
- Utiliser les hacheurs de mots de passe fournis par Django. Tout autre algorithme nécessitant une dépendance supplémentaire (par exemple Argon2) est à justifier et à faire valider.
- Stocker uniquement le résultat du hachage et les paramètres nécessaires à sa vérification.
- Fournir une fonction de création de hachage et une fonction de vérification.
- Ne jamais écrire le mot de passe en clair dans la base, les logs ou les messages d'erreur.
- Ne pas utiliser un simple hash généraliste non adapté au stockage de mots de passe.

**Objectif :** protéger les identifiants même en cas d'accès non autorisé au fichier de base.

**Critères d'acceptation :**
- [ ] Le mot de passe n'est jamais stocké en clair.
- [ ] La vérification d'un mot de passe valide fonctionne.
- [ ] Un mot de passe incorrect est rejeté.
- [ ] Les tests couvrent la création et la vérification du hachage.

### T02-003 — Détecter la première installation et initialiser l'administrateur

**Priorité : P0**

**Description :**
- Détecter si aucun compte administrateur n'a encore été initialisé.
- Présenter un formulaire de création du premier compte administrateur.
- Valider les données saisies avant leur enregistrement.
- Enregistrer le compte dans une transaction.
- Empêcher la réinitialisation automatique du compte lors des accès suivants.
- Ne pas intégrer de compte ou de mot de passe par défaut dans le code source.
- Évaluer le risque propre au contexte web : tant qu'aucun administrateur n'existe, l'écran d'initialisation est accessible à toute personne qui peut joindre le serveur. Proposer à l'utilisateur les options de protection (accès restreint pendant la première mise en service, commande d'administration exécutée dans le conteneur, autre) et faire valider le choix avant implémentation.

**Objectif :** permettre une première configuration sécurisée de l'application.

**Critères d'acceptation :**
- [ ] Le formulaire d'initialisation apparaît uniquement lorsque nécessaire.
- [ ] Le compte est créé avec un mot de passe haché.
- [ ] Une seconde initialisation non autorisée est empêchée.
- [ ] Une erreur pendant l'initialisation ne laisse pas de compte incomplet.
- [ ] Le risque d'exposition de l'écran d'initialisation est documenté et la protection retenue est appliquée.

### T02-004 — Développer l'écran de connexion

**Priorité : P0**

**Description :**
- Créer l'écran de connexion avec les champs requis.
- Vérifier les informations via un service d'authentification.
- Afficher un message compréhensible en cas d'échec.
- Ne pas révéler si un identifiant précis existe ou non.
- Ne pas afficher les détails techniques des erreurs internes.
- Rediriger vers la connexion toute demande d'une page protégée sans authentification.
- Protéger le formulaire par le mécanisme CSRF de Django.

**Objectif :** contrôler l'accès à l'application par une interface claire et sécurisée.

**Critères d'acceptation :**
- [ ] Un utilisateur valide peut se connecter.
- [ ] Un identifiant ou mot de passe incorrect est refusé.
- [ ] Les messages ne divulguent pas d'information sensible.
- [ ] Les pages protégées ne sont pas accessibles sans authentification.

### T02-005 — Gérer la session et la déconnexion

**Priorité : P0**

**Description :**
- Utiliser le système de sessions de Django pour représenter l'utilisateur authentifié.
- Ne jamais conserver le mot de passe dans la session.
- Prévoir une action de déconnexion déclenchée par une requête `POST`.
- Après déconnexion, empêcher l'accès aux pages protégées et rediriger vers la page de connexion.
- Définir avec l'utilisateur la durée de vie de la session et son expiration à l'inactivité (valeurs non spécifiées : ne pas les inventer).

**Objectif :** maîtriser le cycle de vie de l'authentification dans une application web.

**Critères d'acceptation :**
- [ ] L'état de connexion est géré par les sessions Django.
- [ ] La déconnexion invalide la session.
- [ ] Les pages protégées ne sont plus accessibles après déconnexion.
- [ ] La durée de session est définie avec l'utilisateur et documentée.

### T02-006 — Tester les scénarios de sécurité de l'authentification

**Priorité : P0**

**Description :**
Ajouter des tests couvrant notamment :

- première initialisation ;
- tentative de seconde initialisation ;
- connexion valide ;
- mot de passe incorrect ;
- identifiant inconnu ;
- accès refusé aux pages protégées sans authentification ;
- déconnexion ;
- persistance du hachage plutôt que du mot de passe.

**Objectif :** vérifier que les scénarios normaux et les tentatives invalides sont correctement traités.

**Critères d'acceptation :**
- [ ] Les scénarios principaux sont testés.
- [ ] Les tests passent sur une base temporaire.
- [ ] Aucun secret réel n'est utilisé dans les tests.
- [ ] Les erreurs attendues sont traitées explicitement.

---

## Sprint 03 — Gestion des branches

**Branche :** `sprint/03-branches`  
**Objectif du sprint :** permettre la création, la modification et la consultation des branches de l'entreprise.

### T03-001 — Définir le modèle Branche

**Priorité : P0**

**Description :**
- Définir le modèle Django `Branche`.
- Identifier les champs nécessaires à partir des besoins confirmés.
- Le README ne précise pas la liste complète des champs : ne pas inventer des champs métier sans validation.
- Définir les contraintes d'intégrité et les règles d'unicité nécessaires après clarification.
- Préparer la relation avec les machines.

**Objectif :** représenter une branche de manière cohérente dans la base de données.

**Critères d'acceptation :**
- [ ] Le modèle Branche est défini.
- [ ] Les champs et contraintes sont documentés.
- [ ] La relation avec Machine est prévue.
- [ ] Les tests du modèle sont présents.

### T03-002 — Implémenter l'accès aux données des branches

**Priorité : P0**

**Description :**
- Créer les opérations de création, consultation et modification.
- Centraliser les requêtes dans la couche d'accès aux données.
- Gérer les erreurs d'intégrité.
- Ne pas placer de requêtes SQL ou ORM complexes dans les vues, formulaires et gabarits.
- Ne pas ajouter de suppression si elle n'est pas validée dans le périmètre fonctionnel.

**Objectif :** fournir un accès aux branches réutilisable par les services.

**Critères d'acceptation :**
- [ ] Les opérations nécessaires sont disponibles.
- [ ] Les erreurs de persistance sont gérées.
- [ ] La couche d'accès aux données est indépendante de l'interface.
- [ ] Les tests de repository passent.

### T03-003 — Implémenter le service de gestion des branches

**Priorité : P0**

**Description :**
- Créer les opérations applicatives de création, consultation et modification.
- Appliquer les validations métier définies.
- Transformer les erreurs techniques en résultats exploitables par l'interface.
- Éviter de dupliquer les validations dans les vues et les formulaires.

**Objectif :** centraliser le comportement métier de la gestion des branches.

**Critères d'acceptation :**
- [ ] Le service expose les opérations nécessaires.
- [ ] Les validations sont centralisées.
- [ ] Les erreurs sont explicites.
- [ ] Les tests unitaires du service passent.

### T03-004 — Développer l'écran de liste des branches

**Priorité : P0**

**Description :**
- Créer un écran présentant les branches enregistrées.
- Prévoir un état vide compréhensible lorsqu'aucune branche n'existe.
- Permettre l'ouverture du formulaire d'ajout et de modification.
- Actualiser la liste après une opération réussie.
- Conserver une présentation cohérente avec le reste de l'application.

**Objectif :** permettre à l'utilisateur de consulter les branches et d'accéder à leur gestion.

**Critères d'acceptation :**
- [ ] Les branches enregistrées sont affichées.
- [ ] L'état vide est géré.
- [ ] La liste se met à jour après modification.
- [ ] Les erreurs sont affichées clairement.

### T03-005 — Développer les formulaires d'ajout et de modification

**Priorité : P0**

**Description :**
- Créer un formulaire Django réutilisable pour ajouter ou modifier une branche.
- Valider les champs avant l'enregistrement.
- Afficher les erreurs de validation près des champs concernés ou dans un message clair.
- Éviter la duplication entre les modes ajout et modification.
- Rediriger vers la liste après succès et afficher un message de confirmation.

**Objectif :** fournir une saisie simple et fiable des branches.

**Critères d'acceptation :**
- [ ] Une branche peut être ajoutée.
- [ ] Une branche existante peut être modifiée.
- [ ] Les saisies invalides sont rejetées.
- [ ] Les données sont correctement persistées.

### T03-006 — Tester la gestion des branches

**Priorité : P0**

**Description :**
Tester les opérations de création, consultation et modification, les validations, les erreurs d'unicité si une telle contrainte est retenue, ainsi que l'affichage de la liste.

**Objectif :** garantir la fiabilité du premier module de gestion.

**Critères d'acceptation :**
- [ ] Les tests métier et d'accès aux données passent.
- [ ] Les cas de validation sont couverts.
- [ ] Les scénarios essentiels des pages sont vérifiés avec le client de test de Django.

---

## Sprint 04 — Gestion des machines

**Branche :** `sprint/04-machines`  
**Objectif du sprint :** permettre l'enregistrement des machines et leur organisation par branche.

### T04-001 — Définir le modèle Machine et sa relation avec Branche

**Priorité : P0**

**Description :**
- Définir le modèle Django `Machine`.
- Identifier les champs nécessaires à partir des spécifications confirmées.
- Mettre en place la relation entre une machine et sa branche.
- Définir les contraintes référentielles.
- Prévoir la consultation des inspections associées sans créer de dépendance circulaire dans les couches applicatives.

**Objectif :** représenter les équipements et leur rattachement organisationnel.

**Critères d'acceptation :**
- [ ] Le modèle Machine est défini.
- [ ] La relation avec Branche fonctionne.
- [ ] Les contraintes référentielles sont testées.
- [ ] Les champs non spécifiés ont été clarifiés.

### T04-002 — Implémenter le repository des machines

**Priorité : P0**

**Description :**
- Implémenter la création, la consultation et la modification des machines.
- Permettre la récupération des machines d'une branche.
- Gérer les références vers des branches inexistantes.
- Centraliser les requêtes avec l'ORM Django.

**Objectif :** fournir des opérations de persistance réutilisables pour le module Machine.

**Critères d'acceptation :**
- [ ] Les opérations de base fonctionnent.
- [ ] La recherche par branche fonctionne.
- [ ] Les références invalides sont rejetées.
- [ ] Les tests du repository passent.

### T04-003 — Implémenter le service de gestion des machines

**Priorité : P0**

**Description :**
- Centraliser les validations métier de création et de modification.
- Vérifier que la branche choisie existe.
- Préparer les données nécessaires à l'affichage.
- Gérer les erreurs sans exposer les détails techniques.

**Objectif :** appliquer les règles de gestion des machines indépendamment de l'interface.

**Critères d'acceptation :**
- [ ] Le service gère les opérations attendues.
- [ ] Les validations sont centralisées.
- [ ] Les erreurs métier sont identifiables.
- [ ] Les tests unitaires passent.

### T04-004 — Développer la liste des machines

**Priorité : P0**

**Description :**
- Afficher les machines enregistrées sous forme de tableau ou de liste structurée.
- Présenter leur branche de rattachement.
- Prévoir un état vide.
- Permettre l'accès aux formulaires d'ajout et de modification.
- Préparer un accès à l'historique des inspections de chaque machine.

**Objectif :** faciliter la consultation et la navigation dans le parc de machines.

**Critères d'acceptation :**
- [ ] Les machines sont affichées.
- [ ] Leur branche est visible.
- [ ] L'état vide est géré.
- [ ] La navigation vers les opérations de gestion fonctionne.

### T04-005 — Développer les formulaires des machines

**Priorité : P0**

**Description :**
- Créer le formulaire d'ajout et de modification.
- Charger les branches disponibles dans un champ de sélection.
- Empêcher l'enregistrement si la branche requise n'est pas valide.
- Appliquer les validations définies pour les champs.
- Actualiser la liste après enregistrement.

**Objectif :** permettre une saisie cohérente des équipements et de leur rattachement.

**Critères d'acceptation :**
- [ ] Une machine peut être créée.
- [ ] Une machine peut être modifiée.
- [ ] La branche peut être sélectionnée.
- [ ] Une branche inexistante ne peut pas être associée.
- [ ] Les erreurs de saisie sont affichées.

### T04-006 — Préparer la consultation des inspections par machine

**Priorité : P1**

**Description :**
- Préparer dans les services et les accès aux données la récupération de l'historique d'une machine.
- Ne pas développer un second historique indépendant du module global prévu au Sprint 06.
- Prévoir un filtre ou un contexte machine qui pourra être transmis à l'écran d'historique.

**Objectif :** permettre au futur module Historique d'afficher les inspections d'une machine donnée.

**Critères d'acceptation :**
- [ ] Le service permet de récupérer les inspections par machine lorsque le modèle Inspection sera disponible.
- [ ] Le contrat d'appel est documenté.
- [ ] Aucun traitement d'historique redondant n'est créé.

### T04-007 — Tester la gestion des machines

**Priorité : P0**

**Description :**
Tester la création, la modification, le rattachement à une branche, la récupération par branche et les références invalides.

**Objectif :** garantir l'intégrité des équipements enregistrés.

**Critères d'acceptation :**
- [ ] Les tests des modèles et repositories passent.
- [ ] Les tests des services passent.
- [ ] Les cas d'association invalide sont couverts.

---

## Sprint 05 — Gestion des inspections et des anomalies

**Branche :** `sprint/05-inspections`  
**Objectif du sprint :** permettre l'enregistrement d'une inspection liée à une machine, avec les anomalies constatées et leurs niveaux de criticité.

> **Règle de modélisation à respecter :** une inspection peut être associée à plusieurs anomalies. Le modèle doit donc permettre de rattacher plusieurs anomalies à une même inspection, et non limiter systématiquement une inspection à une seule anomalie. Les champs détaillés d'une anomalie et les valeurs autorisées de criticité doivent être confirmés dans les spécifications métier.

### T05-001 — Définir le modèle Inspection

**Priorité : P0**

**Description :**
Créer le modèle Django `Inspection` avec les informations métier confirmées :

- date de l'inspection ;
- heure de l'inspection ;
- branche concernée ;
- machine inspectée ;
- temps estimatif d'intervention ;
- commentaire complémentaire.

Vérifier la cohérence entre la branche sélectionnée et la branche de rattachement de la machine. La règle exacte doit être validée avant implémentation si elle n'est pas déjà définie.

Définir les contraintes de données et les relations avec Machine et Anomalie.

**Objectif :** représenter une opération d'inspection et son contexte.

**Critères d'acceptation :**
- [ ] Le modèle Inspection est créé.
- [ ] Les champs confirmés sont représentés.
- [ ] Les relations avec Machine et Anomalie sont définies.
- [ ] Les contraintes sont documentées et testées.

### T05-002 — Définir le modèle Anomalie et la relation multiple avec Inspection

**Priorité : P0**

**Description :**
- Créer le modèle Django `Anomalie`.
- Prévoir le rattachement de plusieurs anomalies à une inspection.
- Représenter au minimum la description de l'anomalie et son niveau de criticité, conformément au besoin du README.
- Ne pas inventer la liste des niveaux de criticité : demander ou consulter la spécification métier.
- Définir les règles de suppression et de modification en préservant l'intégrité des données.
- Vérifier que les relations Django (clé étrangère et accès inverse) sont cohérentes dans les deux sens.

**Objectif :** permettre de consigner plusieurs constats d'anomalie au cours d'une même inspection.

**Critères d'acceptation :**
- [ ] Le modèle Anomalie est créé.
- [ ] Une inspection peut être associée à plusieurs anomalies.
- [ ] Chaque anomalie possède un niveau de criticité validé.
- [ ] Les relations et contraintes sont testées.

### T05-003 — Définir les validations métier d'une inspection

**Priorité : P0**

**Description :**
Définir et implémenter les validations des données d'inspection :

- présence des informations obligatoires confirmées ;
- format et cohérence de la date et de l'heure ;
- existence de la machine et de la branche ;
- cohérence des relations ;
- validité du temps estimatif d'intervention ;
- cohérence des anomalies rattachées et de leur criticité ;
- longueur et traitement du commentaire.

Les valeurs limites et les champs obligatoires non spécifiés doivent être clarifiés. Ne pas inventer de seuils métier.

**Objectif :** empêcher l'enregistrement d'inspections incohérentes.

**Critères d'acceptation :**
- [ ] Les règles validées sont centralisées dans la couche métier.
- [ ] Les valeurs invalides sont rejetées.
- [ ] Les erreurs sont explicites.
- [ ] Les cas limites documentés sont testés.

### T05-004 — Implémenter les repositories des inspections et anomalies

**Priorité : P0**

**Description :**
- Implémenter les opérations nécessaires à la création et à la consultation des inspections.
- Permettre de récupérer les anomalies d'une inspection.
- Permettre la récupération des inspections d'une machine.
- Utiliser l'ORM Django et ses relations (chargement maîtrisé avec `select_related` et `prefetch_related`).
- Prévoir les transactions nécessaires aux opérations portant sur l'inspection et ses anomalies.

**Objectif :** fournir une persistance cohérente pour les inspections et leurs anomalies.

**Critères d'acceptation :**
- [ ] Les opérations de persistance nécessaires sont disponibles.
- [ ] Les relations sont correctement chargées.
- [ ] Les erreurs d'intégrité sont gérées.
- [ ] Les tests des repositories passent.

### T05-005 — Implémenter le service d'enregistrement d'une inspection

**Priorité : P0**

**Description :**
- Créer un service qui orchestre l'enregistrement d'une inspection et de ses anomalies.
- Valider les données avant persistance.
- Enregistrer l'inspection et toutes ses anomalies dans une transaction atomique.
- Si l'enregistrement d'une anomalie échoue, annuler l'ensemble de l'opération afin d'éviter une inspection partiellement enregistrée.
- Retourner un résultat exploitable par l'interface.

**Objectif :** garantir qu'une inspection et ses anomalies sont enregistrées de manière cohérente.

**Critères d'acceptation :**
- [ ] Une inspection avec plusieurs anomalies peut être enregistrée.
- [ ] Les données sont enregistrées dans une transaction.
- [ ] Un échec annule l'opération complète.
- [ ] Les tests couvrent le succès et l'échec transactionnel.

### T05-006 — Développer le formulaire de création d'une inspection

**Priorité : P0**

**Description :**
- Créer un formulaire de saisie d'inspection, avec un formset Django pour les anomalies.
- Charger les branches et les machines disponibles.
- Permettre de sélectionner la machine inspectée.
- Permettre de renseigner la date, l'heure, le temps estimatif et le commentaire.
- Prévoir une zone permettant d'ajouter plusieurs anomalies à la même inspection.
- Pour chaque anomalie, recueillir les informations prévues par le modèle, dont sa description et sa criticité.
- Permettre d'ajouter et de retirer une ligne d'anomalie avant l'enregistrement (formset et JavaScript minimal, sans bibliothèque supplémentaire).
- Valider l'ensemble du formulaire avant de lancer le service.
- Éviter de mettre les règles métier dans la vue ou le formulaire.

**Objectif :** fournir une saisie complète et ergonomique d'une inspection avec plusieurs anomalies.

**Critères d'acceptation :**
- [ ] Le formulaire permet de sélectionner une machine.
- [ ] Les informations de l'inspection peuvent être saisies.
- [ ] Plusieurs anomalies peuvent être ajoutées.
- [ ] Les anomalies peuvent être retirées avant validation.
- [ ] Les données invalides sont signalées.
- [ ] L'enregistrement utilise le service métier.

### T05-007 — Développer la consultation détaillée d'une inspection

**Priorité : P1**

**Description :**
- Présenter les informations d'une inspection.
- Afficher toutes les anomalies associées et leur criticité.
- Afficher la machine et la branche concernées.
- Gérer le cas où certaines informations facultatives sont absentes.
- Ne pas afficher uniquement la première anomalie lorsqu'il en existe plusieurs.

**Objectif :** permettre aux responsables de consulter le contenu complet d'une inspection.

**Critères d'acceptation :**
- [ ] Les informations principales sont affichées.
- [ ] Toutes les anomalies sont visibles.
- [ ] La criticité de chaque anomalie est identifiable.
- [ ] Les données absentes sont gérées proprement.

### T05-008 — Implémenter la modification et la suppression d'une inspection

**Priorité : P0**

**Description :**
- Permettre la modification des informations d'une inspection.
- Permettre la modification de ses anomalies associées.
- Définir précisément le comportement d'ajout, de modification et de retrait d'une anomalie.
- Demander une confirmation avant une suppression.
- Préserver l'intégrité référentielle et éviter les suppressions involontaires.
- Ne pas supprimer automatiquement une machine ou une branche liée à une inspection.

**Objectif :** permettre la maintenance des enregistrements sans compromettre la cohérence des données.

**Critères d'acceptation :**
- [ ] Une inspection peut être modifiée.
- [ ] Ses anomalies peuvent être mises à jour.
- [ ] La suppression nécessite une confirmation.
- [ ] Les relations restent cohérentes après modification ou suppression.
- [ ] Les tests couvrent les opérations sensibles.

### T05-009 — Tester les inspections et les anomalies

**Priorité : P0**

**Description :**
Couvrir notamment :

- création d'une inspection valide ;
- création avec plusieurs anomalies ;
- absence d'une donnée obligatoire ;
- criticité invalide ;
- machine ou branche inexistante ;
- échec lors de l'enregistrement d'une anomalie ;
- modification des informations et des anomalies ;
- suppression et intégrité référentielle.

**Objectif :** fiabiliser le module central du logiciel.

**Critères d'acceptation :**
- [ ] Les tests métier passent.
- [ ] Les tests transactionnels passent.
- [ ] Les tests de relations passent.
- [ ] Les scénarios d'erreur sont couverts.

---

## Sprint 06 — Historique, recherche et filtrage

**Branche :** `sprint/06-historique`  
**Objectif du sprint :** permettre la consultation efficace des inspections et la recherche des informations selon plusieurs critères.

### T06-001 — Définir les critères de recherche et de filtrage

**Priorité : P0**

**Description :**
Définir les paramètres de recherche pris en charge :

- recherche par machine ;
- filtre par branche ;
- filtre par période ;
- filtre par criticité.

Préciser le comportement lorsque plusieurs filtres sont combinés. La période doit être interprétée de façon cohérente et les bornes inclusives ou exclusives doivent être définies.

Le filtrage par criticité doit tenir compte des anomalies associées à une inspection : une inspection doit pouvoir être retrouvée selon la criticité d'une de ses anomalies.

**Objectif :** établir un comportement de recherche prévisible et cohérent.

**Critères d'acceptation :**
- [ ] Les critères sont documentés.
- [ ] Le comportement de combinaison est défini.
- [ ] Le filtre de criticité prend en compte les anomalies liées.
- [ ] Les cas limites sont identifiés.

### T06-002 — Implémenter les requêtes d'historique

**Priorité : P0**

**Description :**
- Créer les opérations d'accès aux données permettant de consulter les inspections.
- Charger les informations nécessaires à la liste sans multiplier inutilement les requêtes.
- Permettre la recherche par machine.
- Appliquer les filtres branche, période et criticité.
- Éviter les doublons d'inspections lorsque plusieurs anomalies correspondent au filtre.
- Prévoir un ordre d'affichage cohérent, par exemple du plus récent au plus ancien, à valider selon le besoin.

**Objectif :** fournir un accès performant et correct à l'historique.

**Critères d'acceptation :**
- [ ] La liste des inspections est récupérable.
- [ ] Chaque critère fonctionne séparément.
- [ ] Les critères combinés fonctionnent.
- [ ] Les inspections ne sont pas dupliquées par les jointures.
- [ ] Les tests de requêtes passent.

### T06-003 — Implémenter le service de recherche et de filtrage

**Priorité : P0**

**Description :**
- Centraliser l'application des critères de recherche.
- Valider les paramètres reçus.
- Fournir des résultats cohérents à l'interface.
- Permettre de réutiliser le même service pour l'affichage et l'export Excel.
- Ne pas implémenter des filtres séparés avec des règles différentes dans chaque écran.

**Objectif :** garantir que l'historique et les exports reposent sur la même logique de filtrage.

**Critères d'acceptation :**
- [ ] Le service accepte les critères documentés.
- [ ] Les paramètres invalides sont traités.
- [ ] Le service est réutilisable par l'export.
- [ ] Les tests du service passent.

### T06-004 — Développer l'écran d'historique

**Priorité : P0**

**Description :**
- Afficher les inspections sous forme de tableau.
- Présenter les informations utiles à l'identification d'une inspection : date, heure, branche, machine et indicateurs d'anomalies selon le modèle d'affichage validé.
- Permettre d'ouvrir le détail d'une inspection.
- Permettre l'accès aux actions de modification et de suppression.
- Prévoir un état vide et un état sans résultat de recherche.
- Éviter de surcharger le tableau avec toutes les descriptions d'anomalies.

**Objectif :** donner une vue structurée et lisible de l'historique.

**Critères d'acceptation :**
- [ ] Les inspections sont présentées dans un tableau.
- [ ] Le détail peut être consulté.
- [ ] Les actions autorisées sont accessibles.
- [ ] Les états vides et sans résultat sont gérés.

### T06-005 — Développer les contrôles de recherche et les filtres

**Priorité : P0**

**Description :**
- Ajouter un champ de recherche par machine.
- Ajouter un filtre par branche.
- Ajouter un filtre de période.
- Ajouter un filtre par criticité.
- Permettre de combiner les critères.
- Prévoir une remise à zéro des filtres.
- Transmettre les critères par paramètres de requête (`GET`) validés par un formulaire de filtrage, afin que les résultats affichés correspondent toujours aux critères de l'URL et que le même formulaire puisse être réutilisé par l'export.

**Objectif :** faciliter la localisation rapide des inspections recherchées.

**Critères d'acceptation :**
- [ ] Tous les critères sont disponibles.
- [ ] Les filtres peuvent être combinés.
- [ ] La remise à zéro fonctionne.
- [ ] Les résultats affichés correspondent aux critères sélectionnés.

### T06-006 — Relier l'historique au détail et aux machines

**Priorité : P1**

**Description :**
- Permettre d'ouvrir une inspection depuis l'historique.
- Permettre de consulter l'historique d'une machine en appliquant automatiquement le filtre correspondant.
- Conserver les autres critères uniquement si le comportement est explicitement souhaité.
- Éviter de développer deux écrans d'historique ayant des règles divergentes.

**Objectif :** assurer une navigation cohérente entre machines et inspections.

**Critères d'acceptation :**
- [ ] L'ouverture du détail fonctionne.
- [ ] L'historique d'une machine est filtré correctement.
- [ ] Les composants et services sont réutilisés.

### T06-007 — Tester la recherche et l'historique

**Priorité : P0**

**Description :**
Tester les recherches par machine, les filtres individuels, les combinaisons, les périodes sans résultat, les inspections comportant plusieurs anomalies et les modifications/suppressions depuis l'historique.

**Objectif :** garantir la fiabilité des résultats présentés.

**Critères d'acceptation :**
- [ ] Les tests de filtres passent.
- [ ] Les cas combinés sont couverts.
- [ ] Les inspections avec plusieurs anomalies ne sont pas dupliquées.
- [ ] Les résultats sont cohérents après modification ou suppression.

---

## Sprint 07 — Tableau de bord et statistiques

**Branche :** `sprint/07-dashboard`  
**Objectif du sprint :** fournir une vue synthétique de l'activité d'inspection et des anomalies à l'aide d'indicateurs et de graphiques.

### T07-001 — Définir les indicateurs et leurs règles de calcul

**Priorité : P0**

**Description :**
Documenter la définition de chaque indicateur :

- nombre total d'inspections ;
- nombre d'anomalies constatées ;
- répartition des anomalies par criticité ;
- répartition des inspections par branche ;
- machines présentant le plus d'anomalies ;
- évolution des inspections selon les périodes ;
- analyse des temps estimatifs d'intervention.

Préciser les périodes, les unités et les règles de comptage. Distinguer le nombre d'inspections du nombre d'anomalies : une inspection peut contenir plusieurs anomalies.

Ne pas inventer de formule métier ni de période par défaut sans validation.

**Objectif :** éviter les statistiques ambiguës ou incohérentes.

**Critères d'acceptation :**
- [ ] Chaque indicateur possède une définition.
- [ ] Les règles de comptage sont documentées.
- [ ] Les périodes et unités sont précisées.
- [ ] Le cas des inspections contenant plusieurs anomalies est pris en compte.

### T07-002 — Implémenter les calculs statistiques dans les services

**Priorité : P0**

**Description :**
- Implémenter les calculs dans la couche de services.
- Utiliser les requêtes adaptées de l'ORM Django (agrégations et regroupements).
- Éviter de charger inutilement toutes les données en mémoire si un calcul peut être effectué efficacement par la base.
- Centraliser les règles de calcul pour qu'elles soient réutilisables.
- Gérer correctement les bases vides et les périodes sans données.

**Objectif :** fournir des données statistiques fiables et indépendantes de l'interface.

**Critères d'acceptation :**
- [ ] Chaque indicateur est calculé par un service.
- [ ] Les résultats sont corrects sur un jeu de données de référence.
- [ ] Les bases vides ne provoquent pas d'erreur.
- [ ] Les calculs sont testés.

### T07-003 — Créer les composants graphiques des indicateurs

**Priorité : P0**

**Description :**
- Définir les composants d'affichage (gabarits partiels réutilisables) des valeurs synthétiques.
- Afficher les nombres avec des libellés compréhensibles.
- Prévoir un affichage cohérent lorsque la valeur est nulle.
- Éviter de recalculer les indicateurs directement dans les gabarits.

**Objectif :** présenter rapidement les principaux chiffres de l'activité.

**Critères d'acceptation :**
- [ ] Les indicateurs principaux sont affichés.
- [ ] Les valeurs correspondent aux services.
- [ ] Les états sans données sont gérés.
- [ ] Les composants sont réutilisables lorsque cela est pertinent.

### T07-004 — Développer les graphiques avec Matplotlib

**Priorité : P0**

**Description :**
Créer les visualisations nécessaires pour représenter les statistiques définies :

- répartition des anomalies par criticité ;
- répartition des inspections par branche ;
- machines les plus concernées par les anomalies ;
- évolution des inspections selon les périodes ;
- analyse des temps estimatifs d'intervention.

Choisir le type de graphique adapté à chaque indicateur. Éviter les graphiques décoratifs qui ne facilitent pas la lecture.

Les graphiques sont générés côté serveur avec le backend `Agg` et l'API orientée objet (`Figure`), en mémoire (PNG ou SVG), puis servis par des vues protégées par authentification.

**Objectif :** rendre les tendances et répartitions compréhensibles.

**Critères d'acceptation :**
- [ ] Les graphiques requis sont affichés.
- [ ] Les libellés et unités sont compréhensibles.
- [ ] Les graphiques supportent les jeux de données vides.
- [ ] Les données proviennent des services statistiques.
- [ ] Les graphiques sont servis par des vues protégées par authentification.

### T07-005 — Intégrer le tableau de bord à la navigation

**Priorité : P1**

**Description :**
- Intégrer le tableau de bord à la navigation de l'application.
- Organiser les indicateurs et graphiques dans une disposition lisible.
- Prévoir l'actualisation des données (les valeurs sont recalculées à chaque affichage de la page).
- Garder des temps de réponse acceptables pour les volumes prévus, en laissant la base effectuer les agrégations.
- Respecter les conventions visuelles générales.

**Objectif :** rendre les statistiques accessibles depuis l'application.

**Critères d'acceptation :**
- [ ] Le tableau de bord est accessible.
- [ ] Les données peuvent être actualisées.
- [ ] La disposition reste lisible.
- [ ] La page répond dans un délai acceptable pour les volumes de données prévus.

### T07-006 — Tester les calculs statistiques

**Priorité : P0**

**Description :**
Créer des jeux de données de test couvrant plusieurs branches, machines, inspections, niveaux de criticité et plusieurs anomalies pour une même inspection. Vérifier les résultats attendus pour chaque indicateur.

**Objectif :** garantir l'exactitude des chiffres présentés aux responsables.

**Critères d'acceptation :**
- [ ] Les indicateurs sont vérifiés sur des données connues.
- [ ] Les répartitions sont exactes.
- [ ] Les inspections et anomalies sont comptées distinctement.
- [ ] Les cas sans données sont testés.

---

## Sprint 08 — Exportation Excel

**Branche :** `sprint/08-export-excel`  
**Objectif du sprint :** permettre l'exportation des inspections vers des fichiers Excel structurés, modifiables et cohérents avec les filtres de l'historique.

### T08-001 — Définir le contenu et la structure du classeur Excel

**Priorité : P0**

**Description :**
Définir les colonnes et la présentation du fichier exporté. Les données disponibles incluent notamment :

- date et heure de l'inspection ;
- branche ;
- machine ;
- anomalies constatées ;
- criticité de chaque anomalie ;
- temps estimatif d'intervention ;
- commentaire complémentaire.

Une inspection pouvant contenir plusieurs anomalies, choisir une représentation qui conserve toutes les anomalies sans perte d'information. Proposer la structure avant de l'implémenter et la faire valider.

**Objectif :** produire un export lisible et fidèle aux données.

**Critères d'acceptation :**
- [ ] Les colonnes sont définies.
- [ ] La représentation des inspections multi-anomalies est validée.
- [ ] Les unités et formats sont définis.
- [ ] Le contenu de l'export est documenté.

### T08-002 — Implémenter le service de préparation des données exportées

**Priorité : P0**

**Description :**
- Réutiliser le service de recherche et de filtrage du Sprint 06.
- Préparer les données sous une forme indépendante du format Excel.
- Garantir que les critères sélectionnés sont appliqués à l'export.
- Préserver toutes les anomalies associées aux inspections.
- Éviter les doublons et les pertes d'information.

**Objectif :** partager la même logique de sélection des données entre l'historique et l'export.

**Critères d'acceptation :**
- [ ] Les données préparées respectent les filtres.
- [ ] Les relations et anomalies sont conservées.
- [ ] Les données sont structurées pour la génération Excel.
- [ ] Les tests de préparation passent.

### T08-003 — Générer le classeur avec OpenPyXL

**Priorité : P0**

**Description :**
- Créer le classeur et la feuille de données.
- Ajouter les en-têtes.
- Insérer les données préparées.
- Générer le classeur en mémoire, sans écrire de fichier sur le serveur.
- Appliquer une mise en forme lisible : largeur des colonnes, formats de dates/heures, formats numériques et styles d'en-tête.
- Activer les filtres automatiques si adaptés.
- Geler la ligne d'en-tête si cela améliore la consultation.
- Garantir que le fichier reste modifiable dans un tableur compatible.

**Objectif :** générer un fichier Excel exploitable par les responsables.

**Critères d'acceptation :**
- [ ] Le fichier `.xlsx` est généré.
- [ ] Les colonnes et valeurs sont correctes.
- [ ] La mise en forme est appliquée.
- [ ] Le fichier peut être ouvert et modifié dans un tableur compatible.

### T08-004 — Gérer le téléchargement du fichier exporté

**Priorité : P0**

**Description :**
- Déclencher l'export depuis l'historique par une action de l'utilisateur authentifié, avec les filtres actuellement appliqués.
- Renvoyer le fichier au navigateur sous forme de téléchargement, avec le type de contenu et l'en-tête adaptés.
- Proposer un nom de fichier explicite, construit côté serveur, avec l'extension `.xlsx`, sans reprendre de saisie utilisateur non contrôlée.
- Gérer les erreurs de génération avec un message compréhensible, sans exposer de détail technique.
- Ne pas écrire de fichier sur le serveur.

**Objectif :** permettre à l'utilisateur de récupérer simplement et sûrement le fichier exporté.

**Critères d'acceptation :**
- [ ] L'utilisateur authentifié peut télécharger le fichier.
- [ ] Un utilisateur non authentifié ne peut pas exporter.
- [ ] Le nom du fichier est explicite et généré côté serveur.
- [ ] Aucun fichier n'est écrit sur le serveur.
- [ ] Les erreurs de génération sont gérées.

### T08-005 — Ajouter les informations sur les filtres appliqués

**Priorité : P1**

**Description :**
- Déterminer les critères de recherche utilisés lors de l'export.
- Ajouter au classeur une indication claire des filtres appliqués, si cette présentation est validée.
- Distinguer un export complet d'un export filtré.
- Ne pas afficher de filtre qui n'a pas réellement été appliqué.

**Objectif :** permettre au lecteur du fichier de comprendre le périmètre des données exportées.

**Critères d'acceptation :**
- [ ] Les filtres appliqués sont correctement identifiés.
- [ ] L'export complet est distinguable de l'export filtré.
- [ ] Les informations affichées correspondent aux données exportées.

### T08-006 — Tester la génération Excel

**Priorité : P0**

**Description :**
Tester l'export d'une liste vide, d'une liste complète, d'un résultat filtré, d'une inspection avec plusieurs anomalies, d'une demande sans authentification et du contenu du téléchargement (type de contenu et nom du fichier).

**Objectif :** vérifier la fidélité et la robustesse des fichiers générés.

**Critères d'acceptation :**
- [ ] Les données exportées correspondent aux résultats attendus.
- [ ] Les anomalies multiples sont toutes présentes.
- [ ] Les filtres sont respectés.
- [ ] Une demande d'export sans authentification est refusée.
- [ ] Les fichiers générés sont lisibles par OpenPyXL.

---

## Sprint 09 — Tests, fiabilisation et documentation

**Branche :** `sprint/09-tests-fiabilisation`  
**Objectif du sprint :** vérifier l'ensemble des fonctionnalités, corriger les défauts, protéger les données et préparer une version stable avant la conteneurisation.

### T09-001 — Compléter les tests unitaires des règles métier

**Priorité : P0**

**Description :**
- Vérifier les services d'authentification, de branches, de machines, d'inspections, d'historique et de statistiques.
- Tester les cas valides, invalides et limites.
- Vérifier les règles de validation et les erreurs métier.
- Utiliser des données de test isolées et reproductibles.

**Objectif :** garantir le comportement des règles métier indépendamment de l'interface.

**Critères d'acceptation :**
- [ ] Les services principaux disposent de tests.
- [ ] Les cas invalides sont couverts.
- [ ] Les tests sont reproductibles.
- [ ] Tous les tests unitaires passent.

### T09-002 — Compléter les tests d'accès aux données et d'intégrité

**Priorité : P0**

**Description :**
- Tester les relations Branche-Machine-Inspection-Anomalie.
- Vérifier les contraintes et les transactions.
- Tester les modifications et suppressions.
- Vérifier le comportement lorsqu'une donnée référencée n'existe plus.
- Vérifier qu'une inspection comportant plusieurs anomalies est correctement persistée et relue.

**Objectif :** protéger la cohérence des données.

**Critères d'acceptation :**
- [ ] Les relations sont testées.
- [ ] Les contraintes d'intégrité sont testées.
- [ ] Les transactions sont vérifiées.
- [ ] Les tests multi-anomalies passent.

### T09-003 — Vérifier les principaux parcours utilisateur

**Priorité : P0**

**Description :**
Vérifier les parcours complets :

1. Première installation et création du compte administrateur.
2. Connexion.
3. Création d'une branche.
4. Création d'une machine rattachée à cette branche.
5. Création d'une inspection avec une ou plusieurs anomalies.
6. Consultation du détail.
7. Recherche et filtrage dans l'historique.
8. Consultation du tableau de bord.
9. Exportation Excel.
10. Déconnexion.

Les tests peuvent combiner tests automatisés et vérifications manuelles documentées.

**Objectif :** vérifier que les modules fonctionnent ensemble et pas uniquement isolément.

**Critères d'acceptation :**
- [ ] Les parcours essentiels sont exécutés.
- [ ] Les résultats sont consignés.
- [ ] Les défauts bloquants sont corrigés.
- [ ] Les fonctionnalités principales restent opérationnelles après correction.

### T09-004 — Vérifier les erreurs et la réactivité de l'application

**Priorité : P1**

**Description :**
- Vérifier les formulaires incomplets et les données invalides.
- Vérifier les états vides et les résultats de recherche inexistants.
- Vérifier les erreurs de lecture et d'écriture SQLite.
- Vérifier les erreurs de génération Excel.
- Vérifier les temps de réponse des pages les plus lourdes (tableau de bord, historique, export).
- Vérifier les pages d'erreur (404, 500) : elles ne doivent pas afficher de trace technique.

**Objectif :** fournir une expérience stable et compréhensible.

**Critères d'acceptation :**
- [ ] Les erreurs courantes sont gérées.
- [ ] Les messages destinés à l'utilisateur sont compréhensibles.
- [ ] Les erreurs techniques ne divulguent pas d'informations sensibles.
- [ ] Aucun temps de réponse anormal n'est constaté pour les volumes prévus.

### T09-005 — Vérifier la sécurité et la protection des données

**Priorité : P0**

**Description :**
- Vérifier l'absence de mots de passe en clair.
- Vérifier l'absence de secrets dans le dépôt (clé secrète, `.env`).
- Vérifier la protection des pages avant authentification.
- Vérifier la protection CSRF des formulaires et l'absence de modification de données par `GET`.
- Vérifier l'échappement des données affichées (pas de `|safe` ni `mark_safe` sur des saisies utilisateur).
- Vérifier la configuration de sécurité de Django (`DEBUG` désactivé, `ALLOWED_HOSTS`, résultats de `python manage.py check --deploy`).
- Vérifier la protection contre l'injection de formules dans les exports Excel.
- Vérifier que les tests et les opérations de développement ne détruisent pas les données.
- Examiner les journaux pour éviter les données sensibles.

**Objectif :** réduire les risques de fuite, de corruption ou de suppression involontaire des données.

**Critères d'acceptation :**
- [ ] Les vérifications de sécurité sont documentées.
- [ ] Aucun mot de passe en clair n'est stocké.
- [ ] Aucun secret n'est versionné.
- [ ] La configuration de sécurité de Django est vérifiée et les écarts sont traités ou documentés.
- [ ] Les exports traitent les contenus textuels non fiables.
- [ ] Les données sont préservées.

### T09-006 — Définir et vérifier la stratégie de stockage et de sauvegarde

**Priorité : P0**

**Description :**
- Définir l'emplacement permanent du fichier SQLite (volume Docker en conteneur, chemin configurable en développement local).
- Garantir que la base de données ne soit pas stockée dans l'image, dans un répertoire temporaire ni dans un dossier supprimé lors d'une mise à jour.
- Définir une procédure de sauvegarde et de restauration, y compris l'emplacement des sauvegardes. Une sauvegarde placée dans le même volume que la base ne protège pas contre la perte de ce volume : prévoir une copie externe.
- Adapter et vérifier le script de sauvegarde pour le conteneur.
- Vérifier qu'une mise à jour de l'application ne remplace pas la base utilisateur.
- Ne pas implémenter de suppression ou migration destructive sans sauvegarde et stratégie de retour arrière.

**Objectif :** préserver les données de l'utilisateur pendant l'installation, l'utilisation et les mises à jour.

**Critères d'acceptation :**
- [ ] Le chemin de stockage permanent est défini.
- [ ] La base est conservée après arrêt et redémarrage de l'application.
- [ ] La procédure de sauvegarde est documentée.
- [ ] Une restauration de test a été effectuée.
- [ ] Une mise à jour ne supprime pas les données utilisateur.

### T09-007 — Préparer les ressources et métadonnées de l'application

**Priorité : P1**

**Description :**
- Recenser les icônes, images, polices, feuilles de style et scripts nécessaires.
- Vérifier leurs licences et leur présence dans le dépôt.
- Définir le nom de l'application, son icône (favicon) et les informations de version.
- Organiser les fichiers statiques de façon compatible avec leur collecte (`collectstatic`) et avec l'image Docker.
- Ne pas intégrer de ressource absente ou non autorisée, ni charger de ressource externe sans validation.

**Objectif :** préparer une application cohérente visuellement et techniquement pour le déploiement.

**Critères d'acceptation :**
- [ ] Les ressources nécessaires sont recensées.
- [ ] Les fichiers statiques sont organisés et collectables.
- [ ] Le nom et la version de l'application sont définis.
- [ ] Les ressources sont accessibles depuis l'environnement de développement.

### T09-008 — Rédiger la documentation d'installation et d'utilisation

**Priorité : P1**

**Description :**
Compléter la documentation destinée aux développeurs et aux utilisateurs :

- prérequis ;
- lancement avec Docker ;
- développement local (environnement, dépendances, lancement) ;
- configuration par variables d'environnement ;
- initialisation du compte administrateur ;
- principales fonctionnalités ;
- emplacement des données ;
- procédure de sauvegarde et restauration ;
- limites connues.

Ne documenter que les comportements réellement implémentés.

**Objectif :** rendre le projet installable, compréhensible et maintenable.

**Critères d'acceptation :**
- [ ] Les instructions de développement sont documentées.
- [ ] Les principales fonctionnalités sont décrites.
- [ ] Le stockage des données est expliqué.
- [ ] Les procédures documentées ont été vérifiées.

### T09-009 — Effectuer une revue globale du code et des dépendances

**Priorité : P1**

**Description :**
- Examiner les imports inutilisés, duplications et responsabilités mal placées.
- Vérifier les dépendances déclarées et retirer uniquement celles réellement inutilisées après vérification.
- Vérifier les erreurs silencieuses et les blocs d'exception trop généraux.
- Vérifier les chemins relatifs et absolus.
- Vérifier que l'application ne dépend pas du répertoire courant pour trouver ses ressources ou sa base.
- Corriger les problèmes sans lancer une refonte non demandée.

**Objectif :** réduire les défauts techniques avant la conteneurisation.

**Critères d'acceptation :**
- [ ] La revue est effectuée.
- [ ] Les problèmes bloquants sont corrigés.
- [ ] Les dépendances sont cohérentes.
- [ ] Les tests restent verts après les corrections.

### T09-010 — Valider une version candidate avant conteneurisation

**Priorité : P0**

**Description :**
- Exécuter l'ensemble des tests automatisés.
- Lancer l'application depuis un environnement propre.
- Vérifier les parcours fonctionnels essentiels.
- Vérifier les exports Excel et les statistiques.
- Vérifier la persistance des données après redémarrage.
- Identifier la version candidate et consigner les éventuels défauts connus.
- Ne pas annoncer une version stable si des défauts bloquants subsistent.

**Objectif :** disposer d'une version source validée avant de finaliser la conteneurisation.

**Critères d'acceptation :**
- [ ] Les tests automatisés passent.
- [ ] Les parcours essentiels sont validés.
- [ ] La persistance est vérifiée.
- [ ] Les défauts connus sont consignés.
- [ ] La version candidate est identifiée.

---

## Sprint 10 — Conteneurisation avec Docker

**Branche :** `sprint/10-docker`  
**Objectif du sprint :** produire une application conteneurisée, exécutable avec Docker Compose, dont les données sont conservées dans un volume persistant.

> **Contrainte d'environnement :** le développement est réalisé sous Ubuntu avec Docker. Une intégration continue GitHub Actions sur un runner Linux (`ubuntu-latest`) peut exécuter les tests et construire l'image. Ne pas demander à l'utilisateur d'installer un autre système d'exploitation pour construire ou lancer l'application.
>
> **Technologies :** Docker, Docker Compose, Gunicorn et, pour l'intégration continue, GitHub Actions.

### T10-001 — Vérifier la préparation du projet à la conteneurisation

**Priorité : P0**

**Description :**
- Examiner le projet pour identifier ce qui dépend de la machine de développement : chemins absolus, répertoire courant, valeurs codées en dur, secrets.
- Vérifier que la configuration (clé secrète, mode débogage, hôtes autorisés, chemin de la base) est lue depuis l'environnement.
- Vérifier la gestion des fichiers statiques et les besoins d'écriture de l'application (base SQLite, configuration de Matplotlib).
- Corriger les écarts dans le code sans introduire de branchements spécifiques inutiles.
- Documenter les points nécessitant une vérification dans le conteneur.

**Objectif :** éviter de découvrir les problèmes de portabilité uniquement au moment de la construction de l'image.

**Critères d'acceptation :**
- [ ] Aucune dépendance au répertoire courant ou à un chemin personnel n'est détectée.
- [ ] Aucun secret n'est codé en dur.
- [ ] Les besoins d'écriture de l'application sont identifiés.
- [ ] Les points à vérifier dans le conteneur sont documentés.

### T10-002 — Externaliser la configuration et les données

**Priorité : P0**

**Description :**
- Lire toute la configuration depuis les variables d'environnement et fournir `.env.example` sans secret.
- Définir l'emplacement de la base SQLite dans un chemin destiné à être monté sur un volume.
- Définir la collecte et le service des fichiers statiques en production (solution à valider, voir T01-004).
- Envoyer les journaux vers la sortie standard.
- Prévoir un répertoire accessible en écriture pour la configuration de Matplotlib.
- Ne jamais placer la base dans le système de fichiers de l'image.

**Objectif :** séparer le code de l'application, la configuration et les données.

**Critères d'acceptation :**
- [ ] L'application fonctionne uniquement avec la configuration fournie par l'environnement.
- [ ] Le chemin de la base est configurable et distinct du code.
- [ ] Les fichiers statiques sont collectables et servis selon la solution validée.
- [ ] Les journaux sont visibles sur la sortie standard.

### T10-003 — Écrire le Dockerfile

**Priorité : P0**

**Description :**
- Créer un `Dockerfile` à partir d'une image Python dont la version correspond à la version validée par le projet.
- Installer les dépendances depuis `requirements.txt`.
- Exécuter l'application avec Gunicorn et un utilisateur non administrateur.
- Créer un `.dockerignore` excluant au minimum `.env`, les bases SQLite, les sauvegardes, l'environnement virtuel, les caches et le dossier `.git`.
- Ne copier aucun secret ni aucune donnée dans l'image.
- Ne pas ajouter de fichier ou de dépendance sans vérifier leur nécessité.

**Objectif :** construire une image reproductible, minimale et sûre.

**Critères d'acceptation :**
- [ ] Le `Dockerfile` et le `.dockerignore` sont versionnés.
- [ ] L'image se construit sans erreur.
- [ ] L'application s'exécute avec un utilisateur non administrateur.
- [ ] L'image ne contient ni secret, ni base de données, ni sauvegarde.
- [ ] La configuration est documentée.

### T10-004 — Configurer Docker Compose et le volume de données

**Priorité : P0**

**Description :**
- Créer `docker-compose.yml` avec un service pour l'application.
- Déclarer un volume nommé pour la base de données et le monter dans le conteneur.
- Fournir la configuration par fichier d'environnement et définir le port exposé.
- Définir la politique de redémarrage.
- Décider avec l'utilisateur si les migrations sont appliquées au démarrage du conteneur ou manuellement. Ne pas automatiser une migration potentiellement destructive sans sauvegarde.
- Vérifier que l'utilisateur du conteneur peut écrire dans le volume.
- Ne pas ajouter de service supplémentaire (base, cache, serveur frontal) sans validation.

**Objectif :** exécuter l'application avec une seule commande tout en préservant les données.

**Critères d'acceptation :**
- [ ] `docker-compose.yml` est versionné.
- [ ] La base est stockée dans un volume nommé.
- [ ] La stratégie d'application des migrations est décidée et documentée.
- [ ] Aucun secret n'est présent dans `docker-compose.yml`.

### T10-005 — Construire et lancer l'application conteneurisée

**Priorité : P0**

**Description :**
- Construire l'image avec Docker Compose et démarrer l'application.
- Vérifier l'accès à l'application depuis un navigateur.
- Vérifier les journaux de démarrage et le chargement des fichiers statiques.
- Exécuter les tests automatisés dans le conteneur.
- Ne pas considérer une construction réussie comme une preuve suffisante que l'application fonctionne.

**Objectif :** obtenir une application exploitable depuis l'environnement Ubuntu avec Docker.

**Critères d'acceptation :**
- [ ] L'image se construit et le service démarre.
- [ ] L'application est accessible dans un navigateur.
- [ ] Les fichiers statiques sont chargés.
- [ ] Les tests passent dans le conteneur.

### T10-006 — Vérifier le fonctionnement dans le conteneur et la persistance

**Priorité : P0**

**Description :**
- Lancer l'application depuis un environnement propre (sans volume existant).
- Vérifier l'initialisation du compte administrateur et la connexion.
- Vérifier la création et la consultation d'une branche et d'une machine.
- Vérifier la création d'une inspection avec plusieurs anomalies.
- Vérifier l'historique, les filtres, le tableau de bord (graphiques affichés) et le téléchargement de l'export Excel.
- Arrêter puis relancer le conteneur, puis reconstruire l'image, pour confirmer la persistance de la base.
- Vérifier la sauvegarde et la restauration dans le conteneur.
- Vérifier que `DEBUG` est désactivé et que les erreurs n'exposent pas de trace technique.

Si un environnement Docker de test n'est pas disponible, consigner explicitement cette limite. Ne pas déclarer le fonctionnement conteneurisé validé sur la seule base d'une construction réussie.

**Objectif :** vérifier le comportement de l'application dans son environnement d'exécution cible.

**Critères d'acceptation :**
- [ ] Les parcours fonctionnels sont vérifiés dans le conteneur.
- [ ] La base persiste après redémarrage du conteneur et reconstruction de l'image.
- [ ] La sauvegarde et la restauration fonctionnent.
- [ ] Les graphiques et l'export Excel fonctionnent.
- [ ] Les anomalies constatées sont consignées.

### T10-007 — Mettre en place l'intégration continue avec GitHub Actions

**Priorité : P1**

**Description :**
Créer un workflow dans `.github/workflows/` qui :

1. Se déclenche manuellement avec `workflow_dispatch` et, selon le modèle retenu, lors d'un push ou d'une Pull Request.
2. Utilise un runner Linux (`ubuntu-latest`).
3. Récupère le dépôt.
4. Installe la version Python validée par le projet.
5. Installe les dépendances.
6. Exécute `python manage.py check`, `python manage.py makemigrations --check --dry-run` et les tests automatisés.
7. Construit l'image Docker sans la publier.

Le workflow doit échouer si une étape échoue. Ne pas masquer les erreurs avec des commandes qui forcent un succès. Ne placer aucun secret réel dans le workflow.

**Objectif :** détecter automatiquement les régressions et vérifier que l'image se construit.

**Critères d'acceptation :**
- [ ] Le workflow est versionné dans le dépôt.
- [ ] Le runner Linux est utilisé.
- [ ] Le déclenchement manuel fonctionne.
- [ ] Les vérifications et les tests sont exécutés avant la construction de l'image.
- [ ] Un échec de test ou de construction fait échouer le workflow.

### T10-008 — Définir la publication de l'image

**Priorité : P1**

**Description :**
- Définir avec l'utilisateur si l'image est publiée dans un registre et lequel. Ne pas choisir un registre sans validation.
- Définir les étiquettes de version explicites des images.
- Préparer, si le processus de release est retenu, la publication lors d'un tag de version.
- Ne jamais publier une image contenant des données de développement ou des secrets.
- Conserver les journaux de construction utiles au diagnostic.

**Objectif :** rendre la livraison reproductible et identifiable.

**Critères d'acceptation :**
- [ ] Le mode de livraison (registre ou construction locale) est défini.
- [ ] Les images portent une étiquette de version explicite.
- [ ] Le processus de publication est documenté.
- [ ] Aucun fichier sensible n'est publié.

### T10-009 — Documenter la procédure de déploiement et de mise à jour

**Priorité : P1**

**Description :**
Documenter :

- les prérequis (Docker, Docker Compose) ;
- la configuration par variables d'environnement ;
- le premier lancement et l'initialisation de l'administrateur ;
- la consultation des journaux ;
- la mise à jour de l'application (reconstruction de l'image, sauvegarde préalable, application des migrations) ;
- la sauvegarde et la restauration de la base ;
- les commandes à ne jamais exécuter sans sauvegarde (`docker compose down -v`, suppression de volume) ;
- les limites connues (SQLite, instance unique, HTTPS à fournir par le déploiement).

**Objectif :** permettre de déployer et de mettre à jour l'application sans dépendre de connaissances implicites.

**Critères d'acceptation :**
- [ ] La procédure est documentée.
- [ ] Les étapes correspondent à la configuration Docker réelle.
- [ ] Les limites de validation sont explicites.
- [ ] Un autre développeur peut suivre la procédure.

### T10-010 — Valider et identifier la première version distribuable

**Priorité : P0**

**Description :**
- Vérifier le dernier workflow d'intégration continue, s'il est en place.
- Vérifier les tests associés à la version.
- Vérifier l'image et le démarrage avec Docker Compose.
- Vérifier les informations de version.
- Rédiger les notes de version : fonctionnalités disponibles, prérequis, limites connues et procédure de déploiement.
- Ne publier la version comme stable que si les critères de validation sont remplis.
- Si une vérification dans un environnement de déploiement réel n'a pas pu être effectuée, l'indiquer explicitement dans les notes de livraison.

**Objectif :** produire une première livraison identifiable, vérifiable et documentée.

**Critères d'acceptation :**
- [ ] La construction finale est réussie.
- [ ] Les tests automatisés passent.
- [ ] L'image finale est disponible.
- [ ] Les notes de version sont rédigées.
- [ ] Les limites de validation sont indiquées.
- [ ] La version distribuable est identifiée.

---

# 3. Récapitulatif de progression

| Sprint | Intitulé | Branche | État |
|---|---|---|---|
| 01 | Initialisation et socle technique | `sprint/01-initialisation` | À faire |
| 02 | Authentification | `sprint/02-authentification` | À faire |
| 03 | Gestion des branches | `sprint/03-branches` | À faire |
| 04 | Gestion des machines | `sprint/04-machines` | À faire |
| 05 | Inspections et anomalies | `sprint/05-inspections` | À faire |
| 06 | Historique et filtres | `sprint/06-historique` | À faire |
| 07 | Tableau de bord | `sprint/07-dashboard` | À faire |
| 08 | Export Excel | `sprint/08-export-excel` | À faire |
| 09 | Tests et fiabilisation | `sprint/09-tests-fiabilisation` | À faire |
| 10 | Conteneurisation Docker | `sprint/10-docker` | À faire |

---

# 4. Conditions générales de livraison

La première version est considérée comme prête à être livrée lorsque :

- [ ] Les fonctionnalités du périmètre initial du README sont implémentées.
- [ ] L'authentification protège l'accès au logiciel.
- [ ] Les branches et les machines sont gérées correctement.
- [ ] Les inspections et leurs anomalies sont enregistrées de manière cohérente.
- [ ] Une inspection peut contenir plusieurs anomalies.
- [ ] L'historique, la recherche et les filtres fonctionnent.
- [ ] Les indicateurs et graphiques sont cohérents avec les données.
- [ ] L'export Excel conserve les informations et respecte les filtres.
- [ ] Les tests automatisés passent.
- [ ] Les données utilisateur sont conservées après arrêt du conteneur, redémarrage, reconstruction de l'image et mise à jour.
- [ ] L'application est conteneurisée et démarre avec Docker Compose.
- [ ] Les limites de déploiement (SQLite, instance unique, HTTPS) sont clairement documentées.
- [ ] Les procédures de déploiement, d'utilisation et de sauvegarde sont documentées.

---

# 5. Règle finale pour l'agent

Ce backlog décrit **ce qui doit être réalisé**, tandis que `AGENT.md` définit **comment l'agent doit travailler**.

Pour chaque tâche :

1. Lire sa description et ses critères d'acceptation.
2. Vérifier les décisions déjà prises dans le code et la documentation.
3. Demander une clarification si une règle métier indispensable manque.
4. Implémenter la tâche en respectant l'architecture.
5. Tester le comportement réel.
6. Examiner les modifications.
7. Créer un commit correspondant à la tâche.
8. Cocher la tâche uniquement après validation.

Ne jamais avancer artificiellement la progression, supprimer une tâche non terminée ou modifier le périmètre du backlog sans instruction explicite de l'utilisateur.
=======
- [ ] **B-01** Suivi de la résolution des anomalies
- [ ] **B-02** Enregistrement des interventions réalisées
- [ ] **B-03** Analyses avancées (tendances, prévision des défaillances)
>>>>>>> sprint/01-initialisation
