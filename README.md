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
