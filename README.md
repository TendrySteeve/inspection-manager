# Inspection Manager

## 1. Présentation du projet

**Inspection Manager** est une application web de gestion et de suivi des inspections des machines industrielles. Elle a pour vocation d'accompagner les responsables et les chefs de service dans le suivi de l'état des équipements, l'identification des anomalies et l'analyse des résultats des inspections.

L'application permet de centraliser les informations relatives aux inspections, de conserver un historique des anomalies constatées et de mettre à disposition des indicateurs statistiques facilitant la prise de décision.

L'application est accessible depuis un navigateur web. Les données sont centralisées sur un serveur, ce qui permet aux utilisateurs autorisés d'accéder aux informations selon les droits qui leur sont accordés.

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

Les principaux éléments sont :

- **Modèles (Models) :** définition des entités métier et gestion de la structure des données à l'aide de l'ORM Django.
- **Vues (Views) :** traitement des requêtes HTTP, application des règles de gestion et préparation des données à afficher.
- **Templates :** génération des pages HTML présentées aux utilisateurs.
- **Couche de services :** regroupement des traitements métier qui nécessitent une logique distincte des vues.
- **Base de données :** stockage centralisé des informations relatives aux branches, aux machines et aux inspections.
- **Navigateur web :** affichage de l'interface et interactions avec l'application via HTTP.

Les requêtes des utilisateurs sont traitées par le serveur Django. Celui-ci applique les traitements nécessaires, interagit avec la base de données et renvoie les pages ou les réponses adaptées au navigateur.

## 9. Périmètre de la première version

La première version de l'application se concentre sur les fonctionnalités essentielles :

1. Authentification et création du compte administrateur initial.
2. Gestion des branches.
3. Gestion des machines.
4. Enregistrement et consultation des inspections.
5. Recherche et filtrage de l'historique.
6. Tableau de bord statistique.
7. Exportation des données vers Excel.

Des fonctionnalités complémentaires, notamment le suivi de la résolution des anomalies, l'enregistrement des interventions réalisées et les analyses avancées, pourront être intégrées dans les versions ultérieures.

## 10. Résultat attendu

À terme, Inspection Manager doit fournir aux responsables une application web centralisée, simple d'utilisation et fiable pour gérer les inspections des machines industrielles.

L'application doit permettre de passer de simples enregistrements d'inspection à une exploitation structurée des données, offrant ainsi une meilleure visibilité sur l'état des équipements, les anomalies constatées et les besoins d'intervention.

L'objectif final est de faciliter le suivi des équipements et de fournir aux responsables des informations pertinentes pour orienter leurs décisions.

---

## 11. Installation et utilisation

### 11.1 Prérequis

- Python 3.11 ou supérieur
- Git
- Un navigateur web récent
- PostgreSQL (via Docker) ou SQLite (développement local)
- Docker et Docker Compose (recommandé)
- Node.js 20 ou supérieur (uniquement pour reconstruire le CSS Tailwind)

### 11.2 Installation en mode développement (Docker - recommandé)

```bash
# Cloner le dépôt
git clone <url-du-depot>
cd Inspection-manager

# Copier le fichier d'exemple d'environnement
cp .env.example .env
# Éditer .env avec vos valeurs (SECRET_KEY, mots de passe PostgreSQL, etc.)

# Lancer l'application (Docker Compose)
docker compose up --build
```

L'application est accessible à `http://localhost:8000/`.

Créer le compte administrateur dans un autre terminal :

```bash
docker compose exec web python manage.py createsuperuser
```

### 11.3 Installation en mode développement (local, sans Docker)

```bash
# Cloner le dépôt
git clone <url-du-depot>
cd Inspection-manager

# Créer et activer l'environnement virtuel
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Installer les dépendances
pip install -r requirements.txt

# Appliquer les migrations (SQLite par défaut)
python manage.py migrate

# (Optionnel) Générer des données de démonstration
python scripts/demo_data.py

# Créer le compte administrateur
python manage.py createsuperuser

# Lancer le serveur de développement
python manage.py runserver
```

L'application est ensuite accessible à `http://127.0.0.1:8000/`.

**Identifiants démo (si `scripts/demo_data.py` exécuté) :**
- Utilisateur : `admin`
- Mot de passe : `admin123`

### 11.4 Première utilisation

Après l'installation et l'application des migrations, créer le compte administrateur initial :

```bash
python manage.py createsuperuser
```

Cette commande interactive demande :
- **Nom d'utilisateur** (ex: `admin`)
- **Adresse e-mail** (ex: `admin@example.com`)
- **Mot de passe** (confirmation demandée)

Une fois le compte créé, accéder à l'application et se connecter.

**Rôles et permissions (D-02) :**
- **Superutilisateur (créé par `createsuperuser`)** : accès complet, peut supprimer des objets, gérer les utilisateurs via `/admin/`
- **Utilisateur authentifié standard** : lecture et écriture (création, modification) sur branches, machines, inspections ; **pas de suppression**

L'interface d'administration Django est accessible à `/admin/` (réservée aux superutilisateurs).

### 11.5 Commandes utiles au quotidien

```bash
# Vérifier la configuration Django
python manage.py check

# Lancer tous les tests
python manage.py test

# Lancer les tests d'une application spécifique
python manage.py test apps.inspections

# Créer une migration (après modification des modèles)
python manage.py makemigrations <app> --name <nom_explicite>

# Appliquer les migrations
python manage.py migrate

# Collecter les fichiers statiques (production)
python manage.py collectstatic --noinput

# Créer des données de démonstration
python scripts/demo_data.py

# Sauvegarder la base PostgreSQL
./scripts/backup_db.sh

# Restaurer la base PostgreSQL
./scripts/restore_db.sh <fichier_sauvegarde.sql>
```

### 11.6 Emplacement des données

En configuration de développement locale (sans Docker), la base de données SQLite est stockée dans `db.sqlite3` à la racine du projet.

Avec Docker Compose (développement ou production), les données PostgreSQL sont persistées dans le volume Docker `postgres_data`.

En production, utilisez PostgreSQL avec les variables d'environnement définies dans `.env` (ne jamais versionner ce fichier).

### 11.7 Sauvegarde et restauration

Scripts fournis dans `scripts/` :

- **Sauvegarde :** `./scripts/backup_db.sh [fichier_sortie]`
  - Format custom compressé (pg_dump --format=custom --compress=9)
  - Horodatage automatique si aucun fichier spécifié
- **Restauration :** `./scripts/restore_db.sh <fichier_sauvegarde>`
  - Nettoie la base avant restauration (--clean --if-exists)
  - Demande confirmation interactive

Les sauvegardes doivent être stockées dans un emplacement distinct et sécurisé.

### 11.8 Exportation Excel

Depuis l'historique des inspections, cliquer sur **"Exporter Excel"** pour générer un fichier `.xlsx` contenant les inspections filtrées avec :

- Mise en forme conditionnelle selon la criticité (vert/jaune/rouge/rouge foncé)
- Filtres automatiques sur les en-têtes
- Ligne d'en-tête gelée
- Protection contre l'injection de formules (`=`, `+`, `-`, `@` préfixés)
- Largeurs de colonnes ajustées automatiquement

### 11.9 Déploiement production

L'application est prête pour la production avec :

- **Image Docker multi-stage** : `Dockerfile` (target `production`)
- **Gunicorn** : 3 workers, bind 0.0.0.0:8000
- **Utilisateur non-root** : `appuser` (UID 1000)
- **Healthcheck** : endpoint `/health/`
- **Variables d'environnement** : `DJANGO_SECRET_KEY`, `POSTGRES_*`, `DJANGO_ALLOWED_HOSTS`
- **Settings production** : `config.settings.prod` (DEBUG=False, HSTS, secure cookies, SSL redirect)

#### Lancer en production avec Docker Compose

```bash
# Copier et configurer .env pour la production
cp .env.example .env
# Éditer .env : SECRET_KEY longue et aléatoire, mots de passe forts, ALLOWED_HOSTS

# Lancer avec le profil production
docker compose --profile production up --build -d

# Appliquer les migrations
docker compose --profile production exec web-prod python manage.py migrate

# Collecter les fichiers statiques
docker compose --profile production exec web-prod python manage.py collectstatic --noinput

# Créer superutilisateur
docker compose --profile production exec web-prod python manage.py createsuperuser
```

#### Reverse Proxy Nginx

Configuration fournie dans `nginx/nginx.conf` :
- Terminaison SSL (section commentée à configurer)
- Service des fichiers statiques/media par Nginx
- Rate limiting (API: 10 req/s, Login: 5 req/min)
- Compression gzip, cache headers
- Headers de sécurité

Copier vers `/etc/nginx/nginx.conf` sur le serveur et recharger Nginx.

### 11.10 Variables d'environnement

Fichier `.env.example` documenté à la racine. Variables principales :

| Variable | Description | Exemple |
|---|---|---|
| `DJANGO_SECRET_KEY` | Clé secrète Django (50+ caractères aléatoires) | `django-insecure-...` |
| `DJANGO_DEBUG` | Mode debug (0/1) | `0` |
| `DJANGO_ALLOWED_HOSTS` | Hôtes autorisés (séparés par virgules) | `mon-domaine.com,www.mon-domaine.com` |
| `POSTGRES_DB` | Nom de la base PostgreSQL | `inspection_manager` |
| `POSTGRES_USER` | Utilisateur PostgreSQL | `postgres` |
| `POSTGRES_PASSWORD` | Mot de passe PostgreSQL (fort) | `...` |
| `POSTGRES_HOST` | Hôte PostgreSQL | `db` (Docker) ou IP serveur |
| `POSTGRES_PORT` | Port PostgreSQL | `5432` |

**Générer une SECRET_KEY sécurisée :**
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## 12. Développement

### 12.1 Structure du projet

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

### 12.4 Interface et Tailwind CSS

L'interface utilise Tailwind CSS. Le CSS compilé (`static/css/app.css`) est versionné afin que Docker et la production n'aient pas besoin de Node.js.

```bash
# Installer les dépendances front (une seule fois)
npm ci

# Reconstruire le CSS après une modification des templates ou des classes
npm run build:css

# Mode développement avec reconstruction automatique
npm run watch:css
```

Le fichier source est `static/css/input.css` : il contient le thème du projet (couleurs, composants `.btn`, `.card`, `.form-input`, etc.) et les directives Tailwind. Les templates et les widgets Python sont scannés automatiquement pour ne conserver que les classes utilisées.

Après toute modification de template, reconstruire `app.css` et versionner le résultat.
