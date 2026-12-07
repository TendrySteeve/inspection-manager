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
- PostgreSQL si cette base de données est utilisée à la place de SQLite

### 11.2 Installation en mode développement

```bash
# Cloner le dépôt
git clone <url-du-depot>
cd Inspection-manager

# Créer l'environnement virtuel
python -m venv .venv

# Activer l'environnement virtuel
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Installer les dépendances
pip install -r requirements.txt

# Appliquer les migrations
python manage.py migrate

# Créer le compte administrateur
python manage.py createsuperuser

# Lancer le serveur de développement
python manage.py runserver
```

L'application est ensuite accessible à l'adresse `http://127.0.0.1:8000/`.

### 11.3 Première utilisation

Après l'installation et l'application des migrations, créer le compte administrateur initial avec la commande :

```bash
python manage.py createsuperuser
```

Cette commande interactive demande :
- **Nom d'utilisateur** (ex: `admin`)
- **Adresse e-mail** (ex: `admin@example.com`)
- **Mot de passe** (confirmation demandée)

Une fois le compte créé, accéder à l'application à l'adresse `http://127.0.0.1:8000/` et se connecter avec les identifiants définis.

**Rôles et permissions (D-02) :**
- **Superutilisateur (créé par `createsuperuser`)** : accès complet, peut supprimer des objets, gérer les utilisateurs via `/admin/`
- **Utilisateur authentifié standard** : lecture et écriture (création, modification) sur branches, machines, inspections ; **pas de suppression**

L'interface d'administration Django est accessible à `/admin/` (réservée aux superutilisateurs).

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
