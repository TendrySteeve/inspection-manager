# Inspection Manager

## 1. Présentation du projet

**Inspection Manager** est une application web de gestion et de suivi des inspections des machines industrielles. Elle a pour vocation d'accompagner les responsables et les chefs de service dans le suivi de l'état des équipements, l'identification des anomalies et l'analyse des résultats des inspections.

L'application permet de centraliser les informations relatives aux inspections, de conserver un historique des anomalies constatées et de mettre à disposition des indicateurs statistiques facilitant la prise de décision.

<<<<<<< HEAD
Le logiciel est conçu sous forme d'une application web full stack développée avec Django, accessible depuis un navigateur et déployée dans un conteneur Docker. Son interface est simple et permet une utilisation accessible et efficace.
=======
L'application est accessible depuis un navigateur web. Les données sont centralisées sur un serveur, ce qui permet aux utilisateurs autorisés d'accéder aux informations selon les droits qui leur sont accordés.
>>>>>>> sprint/01-initialisation

## 2. Contexte

Dans une entreprise industrielle, les machines et les équipements nécessitent des inspections régulières afin de vérifier leur état de fonctionnement, de détecter les anomalies et d'anticiper les éventuelles défaillances.

Ces inspections génèrent différentes informations, notamment les dates d'inspection, les machines concernées, les anomalies constatées, leur niveau de criticité ainsi que les temps estimatifs d'intervention.

La centralisation et l'exploitation de ces informations représentent un enjeu important pour les responsables. En effet, une organisation insuffisante des données peut rendre difficile la consultation de l'historique, le suivi des anomalies et l'identification des équipements nécessitant une attention particulière.

Dans ce contexte, la mise en place d'un outil informatique dédié permet de structurer les informations, de faciliter leur consultation et de fournir une vision globale de la situation des équipements industriels.

## 3. Problématique

Comment centraliser les informations relatives aux inspections des machines industrielles et les exploiter efficacement afin de faciliter le suivi des anomalies et d'améliorer la prise de décision des responsables ?

## 4. Objectif général

Développer une application web de gestion et de suivi des inspections industrielles permettant aux responsables d'enregistrer, de consulter et d'analyser les informations relatives aux machines et aux anomalies détectées, tout en facilitant l'exploitation des données à travers des statistiques et des exports Excel.

## 5. Objectifs spécifiques

Le projet vise à :

- Centraliser les informations relatives aux inspections des machines.
- Organiser les équipements selon les différentes branches de l'entreprise.
- Enregistrer les anomalies constatées et évaluer leur niveau de criticité.
- Conserver un historique des inspections réalisées.
- Faciliter la recherche et le filtrage des informations.
- Présenter des statistiques sous forme d'indicateurs et de graphiques.
- Faciliter la prise de décision grâce à une meilleure visibilité sur les anomalies.
- Exporter les données vers des fichiers Excel modifiables.
- Sécuriser l'accès à l'application grâce à un système d'authentification.

## 6. Fonctionnalités principales

### 6.1. Authentification

- Création du compte administrateur initial à l'aide du mécanisme de gestion des utilisateurs de Django.
- Connexion sécurisée par identifiant et mot de passe.
- Gestion des sessions utilisateur.
- Protection de l'accès aux fonctionnalités de l'application selon les autorisations définies.

### 6.2. Gestion des branches

- Ajout et modification des branches.
- Consultation des branches enregistrées.
- Organisation des machines par branche.

### 6.3. Gestion des machines

- Enregistrement des machines.
- Modification des informations des équipements.
- Association des machines à leurs branches respectives.
- Consultation de l'historique des inspections par machine.

### 6.4. Gestion des inspections

Chaque inspection comporte les informations suivantes :

- Date de l'inspection.
- Branche concernée.
- Machine inspectée.
- Heure d'inspection.
- Anomalie constatée.
- Niveau de criticité.
- Temps estimatif d'intervention.
- Commentaire complémentaire.

### 6.5. Historique et consultation

- Affichage des inspections sous forme de tableau.
- Recherche par machine.
- Filtrage par branche, période et criticité.
- Consultation détaillée des inspections.
- Modification et suppression des enregistrements.

### 6.6. Tableau de bord et statistiques

- Nombre total d'inspections.
- Nombre d'anomalies constatées.
- Répartition des anomalies par niveau de criticité.
- Répartition des inspections par branche.
- Identification des machines présentant le plus d'anomalies.
- Évolution des inspections selon les périodes.
- Analyse des temps estimatifs d'intervention.

### 6.7. Exportation Excel

- Exportation de la liste des inspections.
- Génération de fichiers Excel structurés et modifiables.
- Application de filtres et de mises en forme pour faciliter la lecture.
- Exportation des résultats selon les critères de recherche sélectionnés.

## 7. Technologies envisagées

Le projet repose sur les technologies suivantes :

| Technologie | Utilisation |
|---|---|
| Python | Langage de programmation principal |
<<<<<<< HEAD
| Django | Framework web full stack : vues, gabarits (templates), formulaires, authentification, ORM et migrations |
| SQLite | Gestion de la base de données (fichier stocké dans un volume Docker) |
| Django ORM | Gestion des interactions avec la base de données et de l'évolution du schéma (migrations) |
| Matplotlib | Génération des graphiques statistiques (rendu côté serveur) |
| OpenPyXL | Création et mise en forme des fichiers Excel |
| Docker et Docker Compose | Conteneurisation et déploiement de l'application |
| Gunicorn | Serveur WSGI utilisé pour exécuter Django dans le conteneur |
| pytest | Tests automatisés |

Le service des fichiers statiques en production (par exemple WhiteNoise ou un serveur frontal) et les bibliothèques de test complémentaires (par exemple pytest-django) sont à valider lors de la définition des dépendances (T01-004).

## 8. Architecture générale

L'application est un monolithe Django. Elle adopte une architecture en couches afin de séparer les responsabilités et de faciliter la maintenance.
=======
| Django | Framework backend et gestion de l'application web |
| Django Templates | Génération des pages HTML côté serveur |
| HTML5 | Structure des pages web |
| CSS3 | Mise en forme des interfaces |
| JavaScript | Interactions côté navigateur |
| PostgreSQL | Base de données relationnelle utilisée dans l'environnement conteneurisé |
| SQLite | Base de données facultative pour un développement local sans Docker |
| Django ORM | Gestion des interactions avec la base de données |
| Docker | Création et exécution des conteneurs de l'application |
| Docker Compose | Orchestration du serveur Django et de la base de données |
| Chart.js | Génération des graphiques statistiques côté navigateur |
| OpenPyXL | Création et mise en forme des fichiers Excel |
| Git | Gestion des versions du code source |

## 8. Architecture générale

L'application adopte l'architecture MVT (Model-View-Template) proposée par Django, tout en séparant les responsabilités pour faciliter la maintenance et l'évolution du projet.
>>>>>>> sprint/01-initialisation

Les principaux éléments sont :

<<<<<<< HEAD
- **Interface web :** vues Django, gabarits (templates) et formulaires, chargés de l'affichage et des interactions avec l'utilisateur.
- **Couche métier :** application des règles de gestion.
- **Couche de services :** traitement des opérations et calcul des statistiques.
- **Couche d'accès aux données :** gestion des opérations sur la base de données avec l'ORM Django.
- **Base de données :** stockage des informations dans SQLite.

L'application est exécutée dans un conteneur Docker. Les données de la base sont conservées dans un volume persistant, distinct de l'image.
=======
- **Modèles (Models) :** définition des entités métier et gestion de la structure des données à l'aide de l'ORM Django.
- **Vues (Views) :** traitement des requêtes HTTP, application des règles de gestion et préparation des données à afficher.
- **Templates :** génération des pages HTML présentées aux utilisateurs.
- **Couche de services :** regroupement des traitements métier qui nécessitent une logique distincte des vues.
- **Base de données :** stockage centralisé des informations relatives aux branches, aux machines et aux inspections.
- **Navigateur web :** affichage de l'interface et interactions avec l'application via HTTP.

Les requêtes des utilisateurs sont traitées par le serveur Django. Celui-ci applique les traitements nécessaires, interagit avec la base de données et renvoie les pages ou les réponses adaptées au navigateur.
>>>>>>> sprint/01-initialisation

## 9. Périmètre de la première version

La première version de l'application se concentre sur les fonctionnalités essentielles :

1. Authentification et création du compte administrateur initial.
2. Gestion des branches.
3. Gestion des machines.
4. Enregistrement et consultation des inspections.
5. Recherche et filtrage de l'historique.
6. Tableau de bord statistique.
7. Exportation des données vers Excel.
8. Conteneurisation de l'application avec Docker.

Des fonctionnalités complémentaires, notamment le suivi de la résolution des anomalies, l'enregistrement des interventions réalisées et les analyses avancées, pourront être intégrées dans les versions ultérieures.

## 10. Résultat attendu

À terme, Inspection Manager doit fournir aux responsables une application web centralisée, simple d'utilisation et fiable pour gérer les inspections des machines industrielles.

L'application doit permettre de passer de simples enregistrements d'inspection à une exploitation structurée des données, offrant ainsi une meilleure visibilité sur l'état des équipements, les anomalies constatées et les besoins d'intervention.

L'objectif final est de faciliter le suivi des équipements et de fournir aux responsables des informations pertinentes pour orienter leurs décisions.

---

## 11. Installation et utilisation

<<<<<<< HEAD
> **Remarque :** les procédures ci-dessous décrivent la cible de la version web. Elles sont vérifiées et ajustées au fil des sprints (voir `TASK.md`, tâches T09-008 et T10-009). Seuls les comportements réellement implémentés doivent y figurer.

### 11.1 Prérequis

- Docker Engine et Docker Compose v2 (déploiement et exécution conteneurisée)
- Git
- Python 3.11 ou supérieur (uniquement pour le développement local sans conteneur)

### 11.2 Lancement avec Docker
=======
### 11.1 Prérequis

- Python 3.11 ou supérieur
- Git
- Un navigateur web récent
- PostgreSQL si cette base de données est utilisée à la place de SQLite

### 11.2 Installation en mode développement
>>>>>>> sprint/01-initialisation

```bash
# Cloner le dépôt
git clone <url-du-depot>
cd Inspection-manager

<<<<<<< HEAD
# Créer le fichier de configuration local (ne jamais le versionner)
cp .env.example .env
# puis renseigner au minimum DJANGO_SECRET_KEY et DJANGO_ALLOWED_HOSTS

# Construire l'image et démarrer l'application
docker compose up --build -d

# Appliquer les migrations de la base
docker compose exec web python manage.py migrate
```

L'application est ensuite accessible dans un navigateur à l'adresse indiquée par la configuration (par défaut `http://localhost:8000`). Le port exact et l'application automatique ou manuelle des migrations au démarrage sont à confirmer lors du sprint 10.

Commandes courantes :

```bash
docker compose logs -f web   # Consulter les journaux
docker compose stop          # Arrêter l'application (les données sont conservées)
docker compose up -d         # Redémarrer l'application
```

> **Attention :** `docker compose down -v` supprime les volumes, donc la base de données. Ne jamais l'exécuter sans sauvegarde préalable.

### 11.3 Développement local sans Docker

```bash
# Créer l'environnement virtuel
python -m venv .venv
=======
# Créer l'environnement virtuel
python -m venv .venv

# Activer l'environnement virtuel
>>>>>>> sprint/01-initialisation
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Installer les dépendances
pip install -r requirements.txt

<<<<<<< HEAD
# Initialiser la base et lancer le serveur de développement
python manage.py migrate
python manage.py runserver
```

Le serveur de développement (`runserver`) ne doit pas être utilisé en production.

### 11.4 Première utilisation

À la première connexion à l'application, si aucun compte administrateur n'existe, l'écran d'initialisation s'affiche :

1. Saisir un nom d'utilisateur (3-50 caractères, alphanumérique + `_` `-`)
2. Saisir un mot de passe (8-128 caractères, au moins 1 majuscule, 1 minuscule, 1 chiffre)
3. Confirmer le mot de passe
4. Valider pour créer le compte administrateur

Une fois initialisé, l'écran de connexion s'affiche pour tout accès et l'écran d'initialisation n'est plus accessible.

Ces règles de saisie sont celles retenues pour la version Desktop. Elles sont à confirmer pour la version web. Comme l'écran d'initialisation est accessible par le réseau tant qu'aucun administrateur n'existe, la manière de le protéger (accès restreint pendant la première mise en service, commande d'administration dans le conteneur ou autre) est à valider (voir T02-003).

### 11.5 Configuration

La configuration est fournie par variables d'environnement (fichier `.env` non versionné). Noms de référence, à confirmer lors de l'implémentation :

| Variable | Rôle |
|---|---|
| `DJANGO_SECRET_KEY` | Clé secrète Django (obligatoire, jamais versionnée) |
| `DJANGO_DEBUG` | Mode débogage (doit être désactivé en production) |
| `DJANGO_ALLOWED_HOSTS` | Noms d'hôtes autorisés |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Origines de confiance pour les formulaires, si l'application est servie derrière un autre nom ou port |
| `DATABASE_PATH` | Chemin du fichier SQLite (dans le conteneur : un emplacement du volume de données) |

Le fuseau horaire de l'application est à définir avec l'utilisateur.

### 11.6 Emplacement des données

La base de données SQLite est stockée dans un volume Docker nommé, monté dans le conteneur (par exemple sous `/data/inspection_manager.db`). Elle n'est jamais incluse dans l'image.

Ce volume est préservé lors des mises à jour de l'application (reconstruction de l'image, redémarrage du conteneur). Il n'est supprimé que par une action explicite sur les volumes.

### 11.7 Sauvegarde et restauration

Un script de sauvegarde est prévu dans `scripts/backup_db.py` et s'exécute dans le conteneur :

```bash
# Créer une sauvegarde
docker compose exec web python scripts/backup_db.py backup

# Lister les sauvegardes
docker compose exec web python scripts/backup_db.py list

# Restaurer une sauvegarde
docker compose exec web python scripts/backup_db.py restore /chemin/vers/sauvegarde.db
```

Les sauvegardes sont stockées par défaut dans le dossier `backups/` du volume de données. Une sauvegarde située dans le même volume que la base ne protège pas contre la perte de ce volume : copier régulièrement les sauvegardes en dehors de l'hôte ou du volume.

Le script existant dans le dépôt (version Desktop) doit être adapté et vérifié pour le conteneur (voir T09-006).

### 11.8 Exportation Excel

Depuis l'historique des inspections, cliquer sur "📥 Exporter Excel" pour télécharger un fichier `.xlsx` contenant les inspections filtrées avec :
- Mise en forme conditionnelle selon la criticité
- Filtres automatiques
- Ligne d'en-tête gelée
- Protection contre l'injection de formules

Le fichier est généré en mémoire et envoyé au navigateur ; le serveur n'y écrit pas de fichier.

### 11.9 Limites connues

- L'application ne gère qu'un seul compte administrateur (pas de multi-utilisateurs ni de rôles).
- Les graphiques Matplotlib utilisent le backend 'Agg' (non interactif) et sont générés côté serveur.
- SQLite limite les accès concurrents en écriture : l'application est destinée à un usage de faible volumétrie, avec une seule instance.
- Pas de haute disponibilité, de montée en charge horizontale ni de synchronisation cloud dans cette version.
- Le chiffrement des échanges (HTTPS) n'est pas fourni par l'application : il dépend du déploiement (à définir).
- L'export Excel ne prend pas en charge les images ou graphiques embarqués.

---
=======
# Appliquer les migrations
python manage.py migrate

# Créer le compte administrateur
python manage.py createsuperuser

# Lancer le serveur de développement
python manage.py runserver
```

L'application est ensuite accessible à l'adresse `http://127.0.0.1:8000/`.

### 11.3 Première utilisation

Après l'installation et l'application des migrations, créer le compte administrateur avec la commande `python manage.py createsuperuser`.

Une fois le compte créé, accéder à l'application depuis le navigateur et se connecter avec les identifiants définis. L'accès à l'interface d'administration Django est disponible à l'adresse `/admin/`, sous réserve de configuration.

### 11.4 Emplacement des données

En configuration de développement, la base de données SQLite est stockée dans le fichier `db.sqlite3` à la racine du projet, sauf configuration différente dans les paramètres Django.

En production, il est recommandé d'utiliser une base de données PostgreSQL hébergée sur le serveur ou sur un service de base de données adapté. Les informations de connexion doivent être définies dans la configuration de l'environnement et ne doivent pas être enregistrées directement dans le dépôt.

### 11.5 Sauvegarde et restauration

La sauvegarde et la restauration dépendent du moteur de base de données utilisé.

- **SQLite :** sauvegarder le fichier de base de données après avoir pris les précautions nécessaires pour garantir une copie cohérente.
- **PostgreSQL :** utiliser les outils adaptés, notamment `pg_dump` pour créer une sauvegarde et `pg_restore` ou `psql` pour la restaurer.

Les sauvegardes doivent être conservées dans un emplacement distinct du répertoire de l'application et protégées contre les accès non autorisés.

### 11.6 Exportation Excel

Depuis l'historique des inspections, utiliser l'action d'exportation Excel pour générer un fichier `.xlsx` contenant les inspections correspondant aux critères de recherche sélectionnés, avec :

- Mise en forme conditionnelle selon la criticité.
- Filtres automatiques.
- Ligne d'en-tête gelée.
- Protection contre l'injection de formules.

### 11.7 Déploiement et sécurité

Docker et Docker Compose facilitent également le déploiement en permettant de reproduire les services nécessaires sur un serveur. La configuration de développement décrite dans ce README utilise le serveur Django `runserver` : celui-ci ne doit pas être utilisé en production.

Le déploiement en production devra notamment prévoir :

- Une image Docker dédiée à l'application.
- Un serveur d'application compatible avec Django, tel que Gunicorn.
- Un serveur web ou un reverse proxy, tel que Nginx.
- L'utilisation de HTTPS.
- La configuration des variables d'environnement et de la clé secrète Django.
- La configuration des hôtes autorisés et des paramètres de sécurité.
- La gestion des fichiers statiques et des éventuels fichiers envoyés par les utilisateurs.
- Un volume persistant pour les données PostgreSQL.
- Une stratégie régulière de sauvegarde de la base de données.

Les mots de passe, clés secrètes et autres paramètres sensibles doivent être fournis par l'environnement de déploiement et ne doivent pas être intégrés à l'image Docker ni versionnés dans le dépôt.
>>>>>>> sprint/01-initialisation

## 12. Développement

### 12.1 Structure du projet

<<<<<<< HEAD
Structure cible, à confirmer à l'implémentation :

```
Inspection-manager/
├── config/                 # Projet Django (settings, urls, wsgi)
├── apps/                   # Applications Django par domaine fonctionnel
│   ├── core/               # Éléments partagés (exceptions métier, utilitaires)
│   ├── accounts/           # Authentification, initialisation de l'administrateur
│   ├── branches/           # Gestion des branches
│   ├── machines/           # Gestion des machines
│   ├── inspections/        # Inspections, anomalies, historique et recherche
│   ├── dashboard/          # Indicateurs et graphiques
│   └── exports/            # Exportation Excel
├── integrations/           # Adaptateurs de sortie (charts Matplotlib, excel OpenPyXL)
├── templates/              # Gabarits communs
├── static/                 # Fichiers statiques
├── tests/                  # Tests transverses (parcours, conteneur)
├── scripts/                # Scripts utilitaires (sauvegarde)
├── Dockerfile              # Image de l'application
├── docker-compose.yml      # Exécution et volumes
├── .dockerignore
├── .env.example            # Modèle de configuration (sans secret)
├── manage.py               # Point d'entrée Django
├── requirements.txt        # Dépendances Python
└── README.md               # Ce fichier
```

Chaque application Django contient ses propres modèles, formulaires, vues, gabarits, services et tests (voir `ARCHITECTURE.md`).

### 12.2 Lancer les tests

```bash
# Tous les tests
python -m pytest

# Tests d'un domaine
python -m pytest apps/branches

# Avec couverture
python -m pytest --cov=apps

# Dans le conteneur
docker compose run --rm web python -m pytest
```

Les tests utilisent une base de test distincte et ne touchent jamais la base réelle.

### 12.3 Architecture

L'application suit une architecture en couches stricte :
1. **Interface web** (vues, gabarits, formulaires Django) → 2. **Services applicatifs** → 3. **Métier** (règles) → 4. **Accès aux données** (repositories, ORM Django) → 5. **SQLite**

Les dépendances ne vont que dans un sens (haut vers bas). Chaque couche est testable indépendamment des vues et des gabarits.
=======
La structure cible du projet Django est organisée autour du projet principal et des applications fonctionnelles :

```text
Inspection-manager/
├── config/                     # Configuration principale du projet Django
│   ├── settings.py             # Paramètres de l'application
│   ├── urls.py                 # Routage principal
│   ├── asgi.py
│   └── wsgi.py
├── apps/                       # Applications fonctionnelles Django
│   ├── accounts/               # Authentification et utilisateurs
│   ├── branches/               # Gestion des branches
│   ├── machines/               # Gestion des machines
│   ├── inspections/            # Gestion des inspections et historique
│   └── dashboard/              # Indicateurs et statistiques
├── templates/                  # Templates HTML
├── static/                     # Fichiers CSS, JavaScript et images
├── media/                      # Fichiers téléversés, si nécessaire
├── tests/                      # Tests du projet
├── scripts/                    # Scripts utilitaires
├── manage.py                   # Point d'entrée des commandes Django
├── requirements.txt            # Dépendances Python
├── Dockerfile                   # Construction de l'image Django
├── compose.yaml                 # Services Django et PostgreSQL
├── .dockerignore                # Fichiers exclus de l'image Docker
├── .env.example                 # Exemple de variables d'environnement
└── README.md                    # Ce fichier
```

Cette structure constitue une organisation de référence. Les applications Django pourront être ajustées selon les besoins réels du développement, sans mélanger les responsabilités métier.

Les fichiers Docker ont les rôles suivants :

- `Dockerfile` : définit l'environnement et les étapes de construction de l'image de l'application Django.
- `compose.yaml` : déclare les services `web` (Django) et `db` (PostgreSQL), leur réseau et le volume persistant de la base de données.
- `.dockerignore` : exclut notamment l'environnement virtuel, les caches et les fichiers locaux inutiles de l'image.
- `.env.example` : documente les variables nécessaires à la configuration locale. Le fichier `.env` réel reste privé.

Le service Django doit attendre que PostgreSQL soit déclaré en bonne santé avant de démarrer. La configuration Django doit lire les paramètres de connexion à PostgreSQL depuis les variables d'environnement.

### 12.2 Lancer les tests

Les tests peuvent être exécutés avec le système de tests intégré à Django :

```bash
# Tous les tests du projet
python manage.py test

# Tests d'une application
python manage.py test apps.inspections

# Vérifier la configuration du projet
python manage.py check
```

Si `pytest` et `pytest-django` sont ajoutés au projet, les tests peuvent également être exécutés avec :

```bash
# Tous les tests
pytest

# Avec couverture
pytest --cov=apps
```

### 12.3 Architecture

L'application suit l'organisation MVT de Django :

1. **URLconf** : associe les URL aux vues correspondantes.
2. **Views** : reçoit les requêtes HTTP et orchestre les traitements.
3. **Services applicatifs** : regroupe les traitements métier lorsque leur séparation est nécessaire.
4. **Models** : définit les entités et les règles liées aux données.
5. **Django ORM** : assure l'accès à la base de données.
6. **Templates** : génère les pages HTML renvoyées au navigateur.

Les dépendances doivent rester organisées afin de limiter le couplage entre les applications. Les traitements métier ne doivent pas être inutilement concentrés dans les vues, et les règles d'accès aux données doivent rester cohérentes avec les modèles et les services concernés.
>>>>>>> sprint/01-initialisation
