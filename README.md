# Inspection Manager

## 1. Présentation du projet

**Inspection Manager** est un logiciel de gestion et de suivi des inspections des machines industrielles. Il a pour vocation d'accompagner les responsables et les chefs de service dans le suivi de l'état des équipements, l'identification des anomalies et l'analyse des résultats des inspections.

L'application permet de centraliser les informations relatives aux inspections, de conserver un historique des anomalies constatées et de mettre à disposition des indicateurs statistiques facilitant la prise de décision.

Le logiciel est conçu sous forme d'une application Desktop, avec un fonctionnement local et une interface simple permettant une utilisation accessible et efficace.

## 2. Contexte

Dans une entreprise industrielle, les machines et les équipements nécessitent des inspections régulières afin de vérifier leur état de fonctionnement, de détecter les anomalies et d'anticiper les éventuelles défaillances.

Ces inspections génèrent différentes informations, notamment les dates d'inspection, les machines concernées, les anomalies constatées, leur niveau de criticité ainsi que les temps estimatifs d'intervention.

La centralisation et l'exploitation de ces informations représentent un enjeu important pour les responsables. En effet, une organisation insuffisante des données peut rendre difficile la consultation de l'historique, le suivi des anomalies et l'identification des équipements nécessitant une attention particulière.

Dans ce contexte, la mise en place d'un outil informatique dédié permet de structurer les informations, de faciliter leur consultation et de fournir une vision globale de la situation des équipements industriels.

## 3. Problématique

Comment centraliser les informations relatives aux inspections des machines industrielles et les exploiter efficacement afin de faciliter le suivi des anomalies et d'améliorer la prise de décision des responsables ?

## 4. Objectif général

Développer un logiciel de gestion et de suivi des inspections industrielles permettant aux responsables d'enregistrer, de consulter et d'analyser les informations relatives aux machines et aux anomalies détectées, tout en facilitant l'exploitation des données à travers des statistiques et des exports Excel.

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
- Sécuriser l'accès au logiciel grâce à un système d'authentification.

## 6. Fonctionnalités principales

### 6.1. Authentification

- Initialisation du compte administrateur lors de la première installation.
- Connexion sécurisée par identifiant et mot de passe.
- Protection de l'accès aux fonctionnalités du logiciel.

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
| PyQt6 | Développement de l'interface graphique |
| SQLite | Gestion de la base de données locale |
| SQLAlchemy | Gestion des interactions avec la base de données |
| Matplotlib | Génération des graphiques statistiques |
| OpenPyXL | Création et mise en forme des fichiers Excel |
| PyInstaller | Génération de l'application exécutable |

## 8. Architecture générale

L'application adopte une architecture en couches afin de séparer les responsabilités et de faciliter la maintenance.

Les principales couches sont :

- **Interface graphique :** gestion de l'affichage et des interactions avec l'utilisateur.
- **Couche métier :** application des règles de gestion.
- **Couche de services :** traitement des opérations et calcul des statistiques.
- **Couche d'accès aux données :** gestion des opérations sur la base de données.
- **Base de données :** stockage local des informations.

## 9. Périmètre de la première version

La première version du logiciel se concentre sur les fonctionnalités essentielles :

1. Authentification et initialisation du compte administrateur.
2. Gestion des branches.
3. Gestion des machines.
4. Enregistrement et consultation des inspections.
5. Recherche et filtrage de l'historique.
6. Tableau de bord statistique.
7. Exportation des données vers Excel.

Des fonctionnalités complémentaires, notamment le suivi de la résolution des anomalies, l'enregistrement des interventions réalisées et les analyses avancées, pourront être intégrées dans les versions ultérieures.

## 10. Résultat attendu

À terme, Inspection Manager doit fournir aux responsables un outil centralisé, simple d'utilisation et fiable pour gérer les inspections des machines industrielles.

Le logiciel doit permettre de passer de simples enregistrements d'inspection à une exploitation structurée des données, offrant ainsi une meilleure visibilité sur l'état des équipements, les anomalies constatées et les besoins d'intervention.

L'objectif final est de faciliter le suivi des équipements et de fournir aux responsables des informations pertinentes pour orienter leurs décisions.

---

## 11. Installation et utilisation

### 11.1 Prérequis

- Python 3.11 ou supérieur
- Git

### 11.2 Installation en mode développement

```bash
# Cloner le dépôt
git clone <url-du-depot>
cd Inspection-manager

# Créer l'environnement virtuel
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
python main.py
```

### 11.3 Première utilisation

Au premier lancement, l'application détecte qu'aucun compte administrateur n'existe et affiche l'écran d'initialisation :

1. Saisir un nom d'utilisateur (3-50 caractères, alphanumérique + `_` `-`)
2. Saisir un mot de passe (8-128 caractères, au moins 1 majuscule, 1 minuscule, 1 chiffre)
3. Confirmer le mot de passe
4. Valider pour créer le compte administrateur

Une fois initialisé, l'écran de connexion s'affiche à chaque démarrage.

### 11.4 Emplacement des données

La base de données SQLite est stockée dans un répertoire persistant utilisateur :

- **Linux** : `~/.local/share/InspectionManager/inspection_manager.db`
- **Windows** : `%APPDATA%\InspectionManager\inspection_manager.db`

Ce répertoire est préservé lors des mises à jour de l'application.

### 11.5 Sauvegarde et restauration

Un script de sauvegarde est fourni dans `scripts/backup_db.py` :

```bash
# Créer une sauvegarde
python scripts/backup_db.py backup

# Lister les sauvegardes
python scripts/backup_db.py list

# Restaurer une sauvegarde
python scripts/backup_db.py restore /chemin/vers/sauvegarde.db
```

Les sauvegardes sont stockées par défaut dans :
- **Linux** : `~/.local/share/InspectionManager/backups/`
- **Windows** : `%APPDATA%\InspectionManager\backups/`

### 11.6 Exportation Excel

Depuis l'historique des inspections, cliquer sur "📥 Exporter Excel" pour générer un fichier `.xlsx` contenant les inspections filtrées avec :
- Mise en forme conditionnelle selon la criticité
- Filtres automatiques
- Ligne d'en-tête gelée
- Protection contre l'injection de formules

### 11.7 Limites connues

- L'application ne gère qu'un seul compte administrateur (pas de multi-utilisateurs).
- Les graphiques Matplotlib utilisent le backend 'Agg' (non interactif).
- Pas de synchronisation réseau ou cloud dans cette version.
- L'export Excel ne prend pas en charge les images ou graphiques embarqués.

---

## 12. Développement

### 12.1 Structure du projet

```
Inspection-manager/
├── app/                    # Code source principal
│   ├── application/        # Services applicatifs (DTO, Services)
│   ├── config/             # Configuration
│   ├── domain/             # Modèles métier (Entités, Exceptions)
│   ├── infrastructure/     # Accès données, Sécurité, Logging
│   ├── presentation/       # Interface PyQt6 (Fenêtres, Widgets)
│   └── integrations/       # Intégrations externes (Charts, Excel)
├── tests/
│   ├── unit/               # Tests unitaires (269 tests)
│   └── integration/        # Tests d'intégration (10 tests)
├── scripts/                # Scripts utilitaires (backup)
├── packaging/              # Configuration PyInstaller (futur)
├── main.py                 # Point d'entrée
├── requirements.txt        # Dépendances Python
└── README.md               # Ce fichier
```

### 12.2 Lancer les tests

```bash
# Tous les tests
pytest tests/

# Tests unitaires uniquement
pytest tests/unit/

# Tests d'intégration uniquement
pytest tests/integration/

# Avec couverture
pytest --cov=app tests/
```

### 12.3 Architecture

L'application suit une architecture en couches stricte :
1. **Présentation** (PyQt6) → 2. **Services applicatifs** → 3. **Domaine** (Entités, Exceptions) → 4. **Infrastructure** (Repositories, SQLAlchemy) → 5. **SQLite**

Les dépendances ne vont que dans un sens (haut vers bas). Chaque couche est testable indépendamment grâce à l'injection de dépendances via des factories de session.
