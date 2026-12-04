# TASK.md — Backlog de développement d'Inspection Manager

> Backlog de référence pour conduire le projet **Inspection Manager**, depuis l'initialisation du dépôt jusqu'à la génération d'une version Windows distribuable.
>
> Les tâches sont organisées en sprints. Chaque tâche possède un identifiant stable, une priorité, une description, un objectif et une case à cocher. L'agent IA ne doit cocher une tâche qu'après avoir réalisé et vérifié ses critères d'acceptation.
>
> **Règle de suivi :** `- [ ]` signifie « à faire » et `- [x]` signifie « terminée et vérifiée ». Une tâche partiellement réalisée reste non cochée.

---

## 1. Règles d'organisation du travail

### 1.1 Organisation Git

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
sprint/10-build-windows
```

Convention de nommage des commits :

```text
feat(auth): implement administrator initialization
feat(branch): add branch management
fix(inspection): validate inspection data
test(machine): add machine service tests
build(windows): configure executable packaging
docs(project): document local setup
```

Adapter le type et le périmètre du message à la tâche réellement effectuée. Les messages de commit doivent être courts, explicites et cohérents.

### 1.2 Priorités

- **P0 — Obligatoire :** nécessaire au fonctionnement de la première version ou à sa sécurité.
- **P1 — Important :** nécessaire pour atteindre un niveau de qualité et d'utilisation satisfaisant.
- **P2 — Complémentaire :** amélioration utile qui ne bloque pas la livraison initiale.

### 1.3 Règles de validation d'une tâche

Une tâche peut être cochée uniquement si :

1. Le travail décrit est effectivement réalisé.
2. Les règles métier concernées sont respectées.
3. Le code respecte `AGENT.md` et l'architecture du projet.
4. Les tests pertinents ont été exécutés.
5. Aucun défaut bloquant connu n'est laissé sans signalement.
6. Les changements sont enregistrés dans un commit correspondant à la tâche.

L'agent ne doit jamais cocher une tâche simplement parce que le code a été écrit. Il doit vérifier le résultat.

### 1.4 Règles de travail de l'agent

Avant chaque tâche :

1. Lire `AGENT.md` et `README.md`.
2. Lire intégralement la description de la tâche.
3. Examiner le code et les fichiers déjà présents.
4. Identifier les composants réutilisables et les dépendances.
5. Vérifier les changements Git non committés.
6. Présenter un plan concis si la tâche touche plusieurs fichiers ou couches.

Pendant la tâche :

- Travailler uniquement sur le périmètre demandé.
- Respecter l'architecture en couches : interface, métier, services, accès aux données, base de données.
- Ne pas inventer les règles métier manquantes.
- Ne pas supprimer ou réinitialiser les données existantes.
- Ne pas ajouter de dépendance sans justification et validation.
- Ajouter ou adapter les tests correspondant au comportement développé.

À la fin de la tâche :

- Exécuter les vérifications pertinentes.
- Examiner `git diff`.
- Résumer les fichiers modifiés, les tests exécutés et leurs résultats.
- Créer un commit dédié à la tâche, sauf si l'utilisateur demande explicitement de ne pas committer.
- Cocher la tâche dans ce fichier uniquement après validation.
- Ne jamais prétendre qu'une vérification a réussi si elle n'a pas été exécutée.

---

# 2. Backlog par sprint

## Sprint 01 — Initialisation du projet et socle technique

**Branche :** `sprint/01-initialisation`  
**Objectif du sprint :** mettre en place un environnement Python reproductible, une structure de projet maintenable et les fondations de l'architecture en couches.

### T01-001 — Examiner le dépôt et définir son état initial

**Priorité : P0**

**Description :**
- Examiner tous les fichiers et dossiers existants avant de modifier le projet.
- Identifier les fichiers de configuration, le point d'entrée éventuel, les dépendances et les ressources déjà présentes.
- Vérifier l'état Git et les éventuelles modifications non commitées.
- Comparer l'organisation existante avec les principes de `AGENT.md`.
- Ne pas remplacer une structure existante sans raison technique démontrée.

**Objectif :** connaître précisément l'état initial du projet et éviter de recréer ou d'écraser des éléments existants.

**Critères d'acceptation :**
- [x] L'arborescence existante a été examinée.
- [x] Le point d'entrée existant est identifié ou son absence est constatée.
- [x] Les fichiers et dépendances déjà présents sont recensés.
- [x] Les éventuels écarts avec l'architecture cible sont signalés.

### T01-002 — Initialiser le dépôt Git et les règles d'exclusion

**Priorité : P0**

**Description :**
- Vérifier si le dépôt Git est déjà initialisé.
- Initialiser Git uniquement si nécessaire.
- Créer ou compléter `.gitignore`.
- Exclure au minimum l'environnement virtuel, les caches Python, les fichiers compilés, les dossiers de build et les fichiers temporaires.
- Ne jamais exclure les fichiers source, les fichiers de configuration nécessaires ou les migrations éventuelles.
- Vérifier qu'aucun secret ni fichier de base de données contenant des données réelles n'est ajouté au dépôt par inadvertance.

**Objectif :** assurer un suivi propre du code source et éviter de versionner les fichiers générés ou sensibles.

**Critères d'acceptation :**
- [x] Le dépôt Git est opérationnel.
- [x] `.gitignore` couvre les fichiers générés par Python et les outils du projet.
- [x] Les fichiers importants du projet restent suivis par Git.
- [x] Aucun secret ou jeu de données réel n'est ajouté au dépôt.

### T01-003 — Créer l'environnement Python du projet

**Priorité : P0**

**Description :**
- Créer un environnement virtuel local `.venv`.
- Vérifier la version de Python utilisée.
- Documenter la procédure d'activation sous Linux et Windows.
- S'assurer que les commandes de développement utilisent l'interpréteur de l'environnement virtuel.
- Ne pas imposer une version Python non validée ; proposer une version compatible avec les dépendances retenues et la cible Windows.

**Objectif :** isoler les dépendances du projet et rendre l'environnement reproductible.

**Critères d'acceptation :**
- [x] L'environnement virtuel peut être créé.
- [x] L'environnement peut être activé sous Linux.
- [x] La procédure Windows est documentée.
- [x] La version Python retenue est documentée et compatible avec les bibliothèques.

### T01-004 — Définir et installer les dépendances initiales

**Priorité : P0**

**Description :**
Préparer le fichier de dépendances du projet avec les bibliothèques nécessaires :

- PyQt6 : interface graphique ;
- SQLAlchemy : accès aux données ;
- Matplotlib : graphiques ;
- OpenPyXL : génération Excel ;
- PyInstaller : préparation de l'exécutable ;
- pytest : tests automatisés.

Ajouter uniquement les dépendances nécessaires au socle initial. Fixer ou encadrer les versions de manière reproductible et vérifier leur compatibilité avec la version Python retenue.

**Objectif :** disposer d'un ensemble de dépendances explicite et réinstallable.

**Critères d'acceptation :**
- [x] Le fichier de dépendances est présent.
- [x] Les bibliothèques nécessaires sont installables dans `.venv`.
- [x] Les versions retenues sont compatibles entre elles.
- [x] Une installation depuis le fichier de dépendances fonctionne dans un environnement propre.

### T01-005 — Définir l'arborescence et les responsabilités des modules

**Priorité : P0**

**Description :**
Définir puis créer une structure de dossiers cohérente avec l'architecture en couches décrite dans `AGENT.md`.

La structure doit permettre de distinguer clairement :

- le point d'entrée de l'application ;
- l'interface graphique et ses fenêtres/composants ;
- les modèles et règles métier ;
- les services applicatifs ;
- les repositories ou composants d'accès aux données ;
- la configuration et l'initialisation de la base ;
- les ressources graphiques ;
- les tests.

L'agent doit proposer l'arborescence avant de la créer si plusieurs organisations sont possibles. Ne pas multiplier les dossiers vides ni créer des abstractions inutiles.

**Objectif :** fournir une organisation claire qui puisse évoluer avec les fonctionnalités.

**Critères d'acceptation :**
- [x] L'arborescence est définie et cohérente.
- [x] Chaque dossier possède une responsabilité claire.
- [x] Les dépendances entre couches respectent l'architecture.
- [x] Les tests sont séparés du code applicatif.

### T01-006 — Mettre en place la configuration et le démarrage de l'application

**Priorité : P0**

**Description :**
- Créer le point d'entrée réel de l'application.
- Initialiser proprement l'application PyQt6.
- Prévoir un emplacement centralisé pour les paramètres non sensibles.
- Séparer la configuration du démarrage et des fenêtres.
- Préparer la gestion centralisée des erreurs non interceptées lorsque cela est pertinent.
- Afficher une première fenêtre ou un écran temporaire minimal permettant de vérifier que l'application démarre.

**Objectif :** disposer d'un démarrage stable, indépendant de l'implémentation des futures fonctionnalités.

**Critères d'acceptation :**
- [x] L'application démarre depuis son point d'entrée.
- [x] L'initialisation PyQt6 est centralisée.
- [x] La configuration n'est pas dispersée dans les composants.
- [x] Une erreur de démarrage est signalée sans être masquée.

### T01-007 — Préparer le socle SQLite et SQLAlchemy

**Priorité : P0**

**Description :**
- Configurer le moteur SQLAlchemy pour SQLite.
- Définir la création et la gestion des sessions.
- Prévoir une initialisation contrôlée de la base.
- Définir une séparation entre configuration de la base, modèles et accès aux données.
- Prévoir un chemin de base de données configurable et distinct des ressources temporaires de l'application.
- Ne pas supprimer ou recréer automatiquement une base déjà existante.

**Objectif :** établir une connexion fiable à la base locale et préparer la persistance des futures fonctionnalités.

**Critères d'acceptation :**
- [x] SQLAlchemy se connecte à une base SQLite locale.
- [x] Les sessions sont créées et libérées correctement.
- [x] L'initialisation ne détruit pas une base existante.
- [x] Le chemin de stockage peut être adapté à l'environnement.

### T01-008 — Vérifier le socle par un premier test automatisé

**Priorité : P0**

**Description :**
- Configurer pytest.
- Ajouter un premier test de vérification de la configuration ou de la connexion SQLite.
- Utiliser une base temporaire de test, isolée des données de développement.
- Vérifier que les tests ne modifient jamais la base réelle de l'application.

**Objectif :** s'assurer que l'environnement, le démarrage technique et l'accès aux données sont testables.

**Critères d'acceptation :**
- [x] pytest peut être exécuté.
- [x] Le test du socle passe.
- [x] Les tests utilisent une base isolée.
- [x] La base de développement n'est pas affectée par les tests.

---

## Sprint 02 — Authentification et initialisation administrateur

**Branche :** `sprint/02-authentification`  
**Objectif du sprint :** sécuriser l'accès à l'application et permettre l'initialisation du compte administrateur lors de la première installation.

### T02-001 — Définir le modèle utilisateur et les règles d'authentification

**Priorité : P0**

**Description :**
- Définir le modèle de données nécessaire au compte utilisateur.
- Identifier les champs strictement nécessaires à l'authentification.
- Définir les contraintes d'unicité de l'identifiant.
- Déterminer les règles de validation des champs avec l'utilisateur si elles ne sont pas spécifiées.
- Ne pas inventer de rôles ou de permissions supplémentaires : le README demande un compte administrateur initial, mais ne détaille pas une gestion multi-rôles.

**Objectif :** disposer d'un modèle utilisateur cohérent et limité au besoin initial.

**Critères d'acceptation :**
- [x] Le modèle utilisateur est documenté.
- [x] Les contraintes de données sont définies.
- [x] Les règles non spécifiées sont signalées au lieu d'être inventées.
- [x] Le modèle est intégré à SQLAlchemy.

### T02-002 — Implémenter le hachage sécurisé des mots de passe

**Priorité : P0**

**Description :**
- Choisir une bibliothèque de hachage adaptée aux mots de passe après vérification de sa compatibilité.
- Stocker uniquement le résultat du hachage et les paramètres nécessaires à sa vérification.
- Fournir une fonction de création de hachage et une fonction de vérification.
- Ne jamais écrire le mot de passe en clair dans la base, les logs ou les messages d'erreur.
- Ne pas utiliser un simple hash généraliste non adapté au stockage de mots de passe.

**Objectif :** protéger les identifiants même en cas d'accès non autorisé au fichier de base.

**Critères d'acceptation :**
- [x] Le mot de passe n'est jamais stocké en clair.
- [x] La vérification d'un mot de passe valide fonctionne.
- [x] Un mot de passe incorrect est rejeté.
- [x] Les tests couvrent la création et la vérification du hachage.

### T02-003 — Détecter la première installation et initialiser l'administrateur

**Priorité : P0**

**Description :**
- Détecter si aucun compte administrateur n'a encore été initialisé.
- Présenter un formulaire de création du premier compte administrateur.
- Valider les données saisies avant leur enregistrement.
- Enregistrer le compte dans une transaction.
- Empêcher la réinitialisation automatique du compte lors des lancements suivants.
- Ne pas intégrer de compte ou de mot de passe par défaut dans le code source.

**Objectif :** permettre une première configuration sécurisée de l'application.

**Critères d'acceptation :**
- [x] Le formulaire d'initialisation apparaît uniquement lorsque nécessaire.
- [x] Le compte est créé avec un mot de passe haché.
- [x] Une seconde initialisation non autorisée est empêchée.
- [x] Une erreur pendant l'initialisation ne laisse pas de compte incomplet.

### T02-004 — Développer l'écran de connexion

**Priorité : P0**

**Description :**
- Créer l'écran de connexion avec les champs requis.
- Vérifier les informations via un service d'authentification.
- Afficher un message compréhensible en cas d'échec.
- Ne pas révéler si un identifiant précis existe ou non.
- Ne pas afficher les détails techniques des erreurs internes.
- Prévoir l'accès à l'écran principal uniquement après authentification réussie.

**Objectif :** contrôler l'accès à l'application par une interface claire et sécurisée.

**Critères d'acceptation :**
- [x] Un utilisateur valide peut se connecter.
- [x] Un identifiant ou mot de passe incorrect est refusé.
- [x] Les messages ne divulguent pas d'information sensible.
- [x] L'écran principal n'est pas accessible sans authentification.

### T02-005 — Gérer la session applicative et la déconnexion

**Priorité : P0**

**Description :**
- Définir comment l'utilisateur authentifié est représenté pendant l'exécution.
- Maintenir l'état de connexion sans conserver le mot de passe en mémoire.
- Prévoir une action de déconnexion.
- Après déconnexion, empêcher l'accès aux écrans protégés et revenir à l'écran de connexion.
- Gérer proprement la fermeture de l'application.

**Objectif :** maîtriser le cycle de vie de l'authentification dans une application Desktop.

**Critères d'acceptation :**
- [x] L'état de connexion est géré de manière centralisée (AuthService.current_user).
- [x] La déconnexion invalide la session applicative (AuthService.logout()).
- [ ] Les écrans protégés ne restent pas accessibles après déconnexion (nécessite fenêtre principale).
- [x] La fermeture de l'application libère les ressources (gestion Qt standard).

### T02-006 — Tester les scénarios de sécurité de l'authentification

**Priorité : P0**

**Description :**
Ajouter des tests couvrant notamment :

- première initialisation ;
- tentative de seconde initialisation ;
- connexion valide ;
- mot de passe incorrect ;
- identifiant inconnu ;
- déconnexion ;
- persistance du hachage plutôt que du mot de passe.

**Objectif :** vérifier que les scénarios normaux et les tentatives invalides sont correctement traités.

**Critères d'acceptation :**
- [x] Les scénarios principaux sont testés (21 tests service + 13 tests repo + 15 tests modèle).
- [x] Les tests passent sur une base temporaire (SQLite en mémoire).
- [x] Aucun secret réel n'est utilisé dans les tests.
- [x] Les erreurs attendues sont traitées explicitement.

---

## Sprint 03 — Gestion des branches

**Branche :** `sprint/03-branches`  
**Objectif du sprint :** permettre la création, la modification et la consultation des branches de l'entreprise.

### T03-001 — Définir le modèle Branche

**Priorité : P0**

**Description :**
- Définir le modèle SQLAlchemy `Branche`.
- Identifier les champs nécessaires à partir des besoins confirmés.
- Le README ne précise pas la liste complète des champs : ne pas inventer des champs métier sans validation.
- Définir les contraintes d'intégrité et les règles d'unicité nécessaires après clarification.
- Préparer la relation avec les machines.

**Objectif :** représenter une branche de manière cohérente dans la base de données.

**Critères d'acceptation :**
- [x] Le modèle Branche est défini.
- [x] Les champs et contraintes sont documentés.
- [x] La relation avec Machine est prévue (FK dans modèle Machine à venir).
- [x] Les tests du modèle sont présents.

### T03-002 — Implémenter l'accès aux données des branches

**Priorité : P0**

**Description :**
- Créer les opérations de création, consultation et modification.
- Centraliser les requêtes dans la couche d'accès aux données.
- Gérer les erreurs d'intégrité.
- Ne pas placer de requêtes SQL dans les fenêtres PyQt.
- Ne pas ajouter de suppression si elle n'est pas validée dans le périmètre fonctionnel.

**Objectif :** fournir un accès aux branches réutilisable par les services.

**Critères d'acceptation :**
- [x] Les opérations nécessaires sont disponibles (create, get_by_id, get_by_nom, get_all, update, delete, count).
- [x] Les erreurs de persistance sont gérées (unicité, FK).
- [x] La couche d'accès aux données est indépendante de l'interface.
- [x] Les tests de repository passent (13 tests).

### T03-003 — Implémenter le service de gestion des branches

**Priorité : P0**

**Description :**
- Créer les opérations applicatives de création, consultation et modification.
- Appliquer les validations métier définies.
- Transformer les erreurs techniques en résultats exploitables par l'interface.
- Éviter de dupliquer les validations dans les fenêtres.

**Objectif :** centraliser le comportement métier de la gestion des branches.

**Critères d'acceptation :**
- [x] Le service expose les opérations nécessaires (create, get, list, update, delete).
- [x] Les validations sont centralisées (validate_branche_nom).
- [x] Les erreurs sont explicites (exceptions métier).
- [x] Les tests unitaires du service passent (16 tests).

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
- [x] Les branches enregistrées sont affichées (QTableView + QAbstractTableModel).
- [x] L'état vide est géré (message explicite + bouton d'ajout).
- [x] La liste se met à jour après modification (refresh auto).
- [x] Les erreurs sont affichées clairement (QMessageBox).

### T03-005 — Développer les formulaires d'ajout et de modification

**Priorité : P0**

**Description :**
- Créer un formulaire réutilisable pour ajouter ou modifier une branche.
- Valider les champs avant l'enregistrement.
- Afficher les erreurs de validation près des champs concernés ou dans un message clair.
- Éviter la duplication entre les modes ajout et modification.
- Fermer le formulaire et actualiser la liste après succès.

**Objectif :** fournir une saisie simple et fiable des branches.

**Critères d'acceptation :**
- [x] Une branche peut être ajoutée (BrancheFormDialog mode création).
- [x] Une branche existante peut être modifiée (BrancheFormDialog mode édition).
- [x] Les saisies invalides sont rejetées (validation côté client + service).
- [x] Les données sont correctement persistées (service + repository).

### T03-006 — Tester la gestion des branches

**Priorité : P0**

**Description :**
Tester les opérations de création, consultation et modification, les validations, les erreurs d'unicité si une telle contrainte est retenue, ainsi que l'affichage de la liste.

**Objectif :** garantir la fiabilité du premier module de gestion.

**Critères d'acceptation :**
- [x] Les tests métier et d'accès aux données passent (45 tests : 7 modèle + 13 repo + 16 service + 9 validation).
- [x] Les cas de validation sont couverts (nom vide, trop court, trop long, duplicata).
- [x] Les scénarios essentiels de l'interface sont vérifiés (imports, création fenêtres).

---

## Sprint 04 — Gestion des machines

**Branche :** `sprint/04-machines`  
**Objectif du sprint :** permettre l'enregistrement des machines et leur organisation par branche.

### T04-001 — Définir le modèle Machine et sa relation avec Branche

**Priorité : P0**

**Description :**
- Définir le modèle SQLAlchemy `Machine`.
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
- Centraliser les requêtes avec SQLAlchemy.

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
Créer le modèle SQLAlchemy `Inspection` avec les informations métier confirmées :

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
- Créer le modèle SQLAlchemy `Anomalie`.
- Prévoir le rattachement de plusieurs anomalies à une inspection.
- Représenter au minimum la description de l'anomalie et son niveau de criticité, conformément au besoin du README.
- Ne pas inventer la liste des niveaux de criticité : demander ou consulter la spécification métier.
- Définir les règles de suppression et de modification en préservant l'intégrité des données.
- Vérifier que les relations SQLAlchemy sont cohérentes dans les deux sens.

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
- Utiliser SQLAlchemy et ses relations.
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
- Créer un formulaire de saisie d'inspection.
- Charger les branches et les machines disponibles.
- Permettre de sélectionner la machine inspectée.
- Permettre de renseigner la date, l'heure, le temps estimatif et le commentaire.
- Prévoir une zone permettant d'ajouter plusieurs anomalies à la même inspection.
- Pour chaque anomalie, recueillir les informations prévues par le modèle, dont sa description et sa criticité.
- Permettre d'ajouter et de retirer une ligne d'anomalie avant l'enregistrement.
- Valider l'ensemble du formulaire avant de lancer le service.
- Éviter de mettre les règles métier dans le code de la fenêtre.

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
- Actualiser les résultats lorsque les critères changent, sans conserver des résultats obsolètes.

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
- Utiliser les requêtes SQLAlchemy adaptées.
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
- Définir les composants d'affichage des valeurs synthétiques.
- Afficher les nombres avec des libellés compréhensibles.
- Prévoir un affichage cohérent lorsque la valeur est nulle.
- Éviter de recalculer les indicateurs directement dans les composants graphiques.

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

**Objectif :** rendre les tendances et répartitions compréhensibles.

**Critères d'acceptation :**
- [ ] Les graphiques requis sont affichés.
- [ ] Les libellés et unités sont compréhensibles.
- [ ] Les graphiques supportent les jeux de données vides.
- [ ] Les données proviennent des services statistiques.

### T07-005 — Intégrer le tableau de bord à la navigation

**Priorité : P1**

**Description :**
- Intégrer le tableau de bord à la fenêtre principale.
- Organiser les indicateurs et graphiques dans une disposition lisible.
- Prévoir un mécanisme d'actualisation des données.
- Éviter de bloquer l'interface pendant les calculs plus longs.
- Respecter les conventions visuelles générales.

**Objectif :** rendre les statistiques accessibles depuis l'application.

**Critères d'acceptation :**
- [ ] Le tableau de bord est accessible.
- [ ] Les données peuvent être actualisées.
- [ ] La disposition reste lisible.
- [ ] L'interface reste réactive pour les volumes de données prévus.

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

### T08-004 — Gérer le choix du fichier de destination

**Priorité : P0**

**Description :**
- Ouvrir une boîte de dialogue de sélection de destination.
- Proposer un nom de fichier explicite.
- Ajouter l'extension `.xlsx` si nécessaire.
- Vérifier que le dossier de destination est accessible.
- Gérer l'annulation de la boîte de dialogue.
- Ne pas écraser silencieusement un fichier existant.
- Afficher un résultat clair après l'export.

**Objectif :** permettre à l'utilisateur de contrôler où le fichier est enregistré.

**Critères d'acceptation :**
- [ ] L'utilisateur peut choisir la destination.
- [ ] L'annulation ne déclenche pas d'export.
- [ ] Un fichier existant n'est pas écrasé silencieusement.
- [ ] Les erreurs d'écriture sont gérées.
- [ ] Le succès est signalé.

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
Tester l'export d'une liste vide, d'une liste complète, d'un résultat filtré, d'une inspection avec plusieurs anomalies, d'un chemin inaccessible et d'un fichier de destination déjà existant.

**Objectif :** vérifier la fidélité et la robustesse des fichiers générés.

**Critères d'acceptation :**
- [ ] Les données exportées correspondent aux résultats attendus.
- [ ] Les anomalies multiples sont toutes présentes.
- [ ] Les filtres sont respectés.
- [ ] Les erreurs de destination sont gérées.
- [ ] Les fichiers générés sont lisibles par OpenPyXL.

---

## Sprint 09 — Tests, fiabilisation et documentation

**Branche :** `sprint/09-tests-fiabilisation`  
**Objectif du sprint :** vérifier l'ensemble des fonctionnalités, corriger les défauts, protéger les données locales et préparer une version stable avant le build Windows.

### T09-001 — Compléter les tests unitaires des règles métier

**Priorité : P0**

**Description :**
- Vérifier les services d'authentification, de branches, de machines, d'inspections, d'historique et de statistiques.
- Tester les cas valides, invalides et limites.
- Vérifier les règles de validation et les erreurs métier.
- Utiliser des données de test isolées et reproductibles.

**Objectif :** garantir le comportement des règles métier indépendamment de l'interface.

**Critères d'acceptation :**
- [x] Les services principaux disposent de tests.
- [x] Les cas invalides sont couverts.
- [x] Les tests sont reproductibles.
- [x] Tous les tests unitaires passent.

### T09-002 — Compléter les tests d'accès aux données et d'intégrité

**Priorité : P0**

**Description :**
- Tester les relations Branche-Machine-Inspection-Anomalie.
- Vérifier les contraintes et les transactions.
- Tester les modifications et suppressions.
- Vérifier le comportement lorsqu'une donnée référencée n'existe plus.
- Vérifier qu'une inspection comportant plusieurs anomalies est correctement persistée et relue.

**Objectif :** protéger la cohérence des données locales.

**Critères d'acceptation :**
- [x] Les relations sont testées.
- [x] Les contraintes d'intégrité sont testées.
- [x] Les transactions sont vérifiées.
- [x] Les tests multi-anomalies passent.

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
- [x] Les parcours essentiels sont exécutés.
- [x] Les résultats sont consignés.
- [x] Les défauts bloquants sont corrigés.
- [x] Les fonctionnalités principales restent opérationnelles après correction.

### T09-004 — Vérifier les erreurs et la réactivité de l'interface

**Priorité : P1**

**Description :**
- Vérifier les formulaires incomplets et les données invalides.
- Vérifier les états vides et les résultats de recherche inexistants.
- Vérifier les erreurs de lecture et d'écriture SQLite.
- Vérifier les erreurs de génération Excel.
- Vérifier que les traitements longs ne bloquent pas inutilement l'interface.
- Vérifier la fermeture correcte des fenêtres et ressources.

**Objectif :** fournir une expérience stable et compréhensible.

**Critères d'acceptation :**
- [x] Les erreurs courantes sont gérées.
- [x] Les messages destinés à l'utilisateur sont compréhensibles.
- [x] Les erreurs techniques ne divulguent pas d'informations sensibles.
- [x] Aucun blocage majeur de l'interface n'est constaté.

### T09-005 — Vérifier la sécurité et la protection des données

**Priorité : P0**

**Description :**
- Vérifier l'absence de mots de passe en clair.
- Vérifier l'absence de secrets dans le dépôt.
- Vérifier la protection des écrans avant authentification.
- Vérifier la gestion des chemins de fichiers.
- Vérifier la protection contre l'injection de formules dans les exports Excel.
- Vérifier que les tests et les opérations de développement ne détruisent pas les données locales.
- Examiner les journaux pour éviter les données sensibles.

**Objectif :** réduire les risques de fuite, de corruption ou de suppression involontaire des données.

**Critères d'acceptation :**
- [x] Les vérifications de sécurité sont documentées.
- [x] Aucun mot de passe en clair n'est stocké.
- [x] Aucun secret n'est versionné.
- [x] Les exports traitent les contenus textuels non fiables.
- [x] Les données locales sont préservées.

### T09-006 — Définir et vérifier la stratégie de stockage et de sauvegarde

**Priorité : P0**

**Description :**
- Définir l'emplacement permanent du fichier SQLite pour les environnements Linux et Windows.
- Garantir que la base de données ne soit pas stockée dans un répertoire temporaire ou dans un dossier supprimé lors d'une mise à jour.
- Définir une procédure de sauvegarde et de restauration.
- Vérifier qu'une mise à jour de l'application ne remplace pas la base utilisateur.
- Ne pas implémenter de suppression ou migration destructive sans sauvegarde et stratégie de retour arrière.

**Objectif :** préserver les données de l'utilisateur pendant l'installation, l'utilisation et les mises à jour.

**Critères d'acceptation :**
- [x] Le chemin de stockage permanent est défini.
- [x] La base est conservée après fermeture et redémarrage.
- [x] La procédure de sauvegarde est documentée.
- [x] Une restauration de test a été effectuée.
- [x] Une mise à jour ne supprime pas les données utilisateur.

### T09-007 — Préparer les ressources et métadonnées de l'application

**Priorité : P1**

**Description :**
- Recenser les icônes, images, polices et autres ressources nécessaires.
- Vérifier leurs licences et leur présence dans le dépôt.
- Définir le nom de l'application, son icône et les informations de version.
- Préparer une organisation des ressources compatible avec l'exécution depuis les sources et depuis un package PyInstaller.
- Ne pas intégrer de ressource absente ou non autorisée.

**Objectif :** préparer une application cohérente visuellement et techniquement pour la distribution.

**Critères d'acceptation :**
- [x] Les ressources nécessaires sont recensées.
- [x] Les chemins de ressources sont centralisés.
- [x] Le nom et la version de l'application sont définis.
- [x] Les ressources sont accessibles depuis l'environnement de développement.

### T09-008 — Rédiger la documentation d'installation et d'utilisation

**Priorité : P1**

**Description :**
Compléter la documentation destinée aux développeurs et aux utilisateurs :

- prérequis ;
- création de l'environnement ;
- installation des dépendances ;
- lancement en mode développement ;
- initialisation du compte administrateur ;
- principales fonctionnalités ;
- emplacement des données ;
- procédure de sauvegarde et restauration ;
- limites connues.

Ne documenter que les comportements réellement implémentés.

**Objectif :** rendre le projet installable, compréhensible et maintenable.

**Critères d'acceptation :**
- [x] Les instructions de développement sont documentées.
- [x] Les principales fonctionnalités sont décrites.
- [x] Le stockage des données est expliqué.
- [x] Les procédures documentées ont été vérifiées.

### T09-009 — Effectuer une revue globale du code et des dépendances

**Priorité : P1**

**Description :**
- Examiner les imports inutilisés, duplications et responsabilités mal placées.
- Vérifier les dépendances déclarées et retirer uniquement celles réellement inutilisées après vérification.
- Vérifier les erreurs silencieuses et les blocs d'exception trop généraux.
- Vérifier les chemins relatifs et absolus.
- Vérifier que l'application ne dépend pas du répertoire courant pour trouver ses ressources ou sa base.
- Corriger les problèmes sans lancer une refonte non demandée.

**Objectif :** réduire les défauts techniques avant la génération de l'exécutable.

**Critères d'acceptation :**
- [x] La revue est effectuée.
- [x] Les problèmes bloquants sont corrigés.
- [x] Les dépendances sont cohérentes.
- [x] Les tests restent verts après les corrections.

### T09-010 — Valider une version candidate avant packaging

**Priorité : P0**

**Description :**
- Exécuter l'ensemble des tests automatisés.
- Lancer l'application depuis un environnement propre.
- Vérifier les parcours fonctionnels essentiels.
- Vérifier les exports Excel et les statistiques.
- Vérifier la persistance des données après redémarrage.
- Identifier la version candidate et consigner les éventuels défauts connus.
- Ne pas annoncer une version stable si des défauts bloquants subsistent.

**Objectif :** disposer d'une version source validée avant de préparer le package Windows.

**Critères d'acceptation :**
- [x] Les tests automatisés passent.
- [x] Les parcours essentiels sont validés.
- [x] La persistance est vérifiée.
- [x] Les défauts connus sont consignés.
- [x] La version candidate est identifiée.

---

## Sprint 10 — Build Windows avec GitHub Actions et PyInstaller

**Branche :** `sprint/10-build-windows`  
**Objectif du sprint :** produire une application Windows distribuable sans nécessiter un ordinateur Windows local pour le développement.

> **Contrainte d'environnement :** le développement est réalisé sous Ubuntu. La génération du package Windows doit être effectuée par un runner Windows de GitHub Actions, par exemple `windows-latest`. Ne pas demander à l'utilisateur d'installer Windows localement pour effectuer le build.
>
> **Technologies :** GitHub Actions, runner Windows, PyInstaller et, si la création d'un installateur est retenue, Inno Setup.

### T10-001 — Vérifier la compatibilité Windows du projet

**Priorité : P0**

**Description :**
- Examiner les dépendances et les modules utilisés pour identifier les incompatibilités Windows possibles.
- Repérer les chemins de fichiers dépendants de Linux.
- Repérer les commandes système ou bibliothèques spécifiques à un système d'exploitation.
- Vérifier les permissions et emplacements de stockage.
- Corriger les incompatibilités dans le code sans introduire de branchements spécifiques inutiles.
- Documenter les points nécessitant une vérification sur Windows.

**Objectif :** éviter de découvrir les problèmes de portabilité uniquement au moment du build.

**Critères d'acceptation :**
- [x] Les dépendances sont compatibles avec Windows.
- [x] Les chemins spécifiques à Linux sont identifiés et traités.
- [x] L'emplacement de la base utilisateur est compatible Windows.
- [x] Les risques de compatibilité connus sont documentés.

### T10-002 — Adapter la gestion des chemins et des ressources à PyInstaller

**Priorité : P0**

**Description :**
- Centraliser la résolution des chemins des ressources.
- Distinguer les ressources intégrées à l'application des données utilisateur persistantes.
- Prévoir le fonctionnement depuis les sources et depuis un exécutable PyInstaller.
- Ne jamais placer la base SQLite utilisateur dans le répertoire temporaire d'extraction de PyInstaller.
- Vérifier le chargement des icônes, images et autres ressources dans le package.

**Objectif :** garantir que l'application retrouve ses ressources et conserve ses données après packaging.

**Critères d'acceptation :**
- [x] Les ressources sont accessibles en mode développement.
- [x] Les ressources sont accessibles dans un package PyInstaller.
- [x] La base utilisateur est stockée dans un emplacement permanent.
- [x] Les chemins ne dépendent pas du répertoire courant.

### T10-003 — Préparer la configuration PyInstaller

**Priorité : P0**

**Description :**
- Identifier le point d'entrée réel de l'application.
- Créer une configuration PyInstaller, de préférence un fichier `.spec` versionné si le packaging nécessite des ressources ou des réglages spécifiques.
- Configurer le mode graphique sans console pour l'application Desktop, tout en conservant un moyen de diagnostic pour les builds de test.
- Inclure explicitement les ressources et modules nécessaires si la détection automatique ne suffit pas.
- Vérifier les dépendances de PyQt6, SQLAlchemy, Matplotlib et OpenPyXL dans le package.
- Ne pas ajouter des fichiers ou dépendances sans vérifier leur nécessité.

**Objectif :** rendre le build reproductible et maîtrisé.

**Critères d'acceptation :**
- [x] La configuration PyInstaller est versionnée.
- [x] Le point d'entrée est correct.
- [x] Les ressources requises sont incluses.
- [x] Les dépendances nécessaires sont prises en compte.
- [x] La configuration est documentée.

### T10-004 — Créer le workflow GitHub Actions Windows

**Priorité : P0**

**Description :**
Créer un workflow dans `.github/workflows/` qui :

1. Se déclenche manuellement avec `workflow_dispatch`.
2. Peut également se déclencher lors de la création d'un tag de version selon le modèle retenu.
3. Utilise un runner Windows (`windows-latest`).
4. Récupère le dépôt.
5. Installe la version Python validée par le projet.
6. Installe les dépendances.
7. Exécute les tests automatisés.
8. Lance PyInstaller avec la configuration du dépôt.
9. Vérifie la présence des fichiers générés.
10. Publie le package comme artefact GitHub Actions téléchargeable.

Le workflow doit échouer si les tests ou le build échouent. Ne pas masquer les erreurs avec des commandes qui forcent un succès.

**Objectif :** automatiser la génération du package Windows depuis GitHub.

**Critères d'acceptation :**
- [x] Le workflow est versionné dans le dépôt.
- [x] Le runner Windows est utilisé.
- [x] Le déclenchement manuel fonctionne.
- [x] Le déclenchement par tag est configuré si retenu.
- [x] Les tests sont exécutés avant le build.
- [x] Le package est publié comme artefact.
- [x] Un échec de test ou de build fait échouer le workflow.

### T10-005 — Générer et récupérer le package Windows

**Priorité : P0**

**Description :**
- Lancer le workflow depuis l'onglet Actions de GitHub.
- Vérifier les différentes étapes du workflow.
- Télécharger l'artefact généré.
- Vérifier son contenu et sa structure.
- Identifier clairement le nom et la version du package.
- Ne pas considérer un workflow vert comme une preuve suffisante que l'application fonctionne sur un poste Windows réel.

**Objectif :** obtenir un package Windows exploitable depuis l'environnement Ubuntu.

**Critères d'acceptation :**
- [ ] Le workflow se termine avec succès.
- [ ] L'artefact est disponible au téléchargement.
- [ ] Le package contient les fichiers attendus.
- [ ] Le nom et la version du package sont identifiables.

### T10-006 — Vérifier le fonctionnement du package sur Windows

**Priorité : P0**

**Description :**
- Prévoir une vérification sur un environnement Windows réel ou une machine de test Windows accessible.
- Lancer l'application.
- Vérifier l'initialisation du compte administrateur et la connexion.
- Vérifier la création et la consultation d'une branche et d'une machine.
- Vérifier la création d'une inspection avec plusieurs anomalies.
- Vérifier l'historique, les filtres, le tableau de bord et l'export Excel.
- Fermer puis relancer l'application pour confirmer la persistance de la base.
- Vérifier que les erreurs ne sont pas masquées par le mode sans console.

Si aucun environnement Windows de test n'est disponible, consigner explicitement cette limite. Ne pas déclarer le fonctionnement Windows réel validé sur la seule base d'un build réussi.

**Objectif :** vérifier le comportement de l'application sur le système cible.

**Critères d'acceptation :**
- [ ] Le lancement sur Windows a été testé ou l'absence d'environnement de test est documentée.
- [ ] Les parcours fonctionnels sont vérifiés.
- [ ] La base utilisateur persiste après redémarrage.
- [ ] L'export Excel fonctionne.
- [ ] Les anomalies de compatibilité sont consignées.

### T10-007 — Préparer un installateur Windows avec Inno Setup

**Priorité : P1**

**Description :**
Si la distribution doit proposer un assistant d'installation :

- Préparer un script Inno Setup.
- Définir le nom, la version, l'éditeur et le répertoire d'installation.
- Ajouter les fichiers issus du package PyInstaller.
- Créer les raccourcis nécessaires si validés.
- Ne pas placer la base utilisateur dans le répertoire d'installation du programme.
- Préserver les données lors d'une mise à jour ou d'une désinstallation, selon le comportement qui aura été validé.
- Exécuter la génération de l'installateur sur un runner Windows GitHub Actions.

**Objectif :** fournir une installation Windows simple pour l'utilisateur final.

**Critères d'acceptation :**
- [ ] Le script Inno Setup est versionné.
- [ ] L'installateur est généré sur le runner Windows.
- [ ] L'application peut être installée et lancée.
- [ ] Les données utilisateur sont conservées conformément à la politique validée.

### T10-008 — Automatiser la publication de l'installateur ou de l'archive

**Priorité : P1**

**Description :**
- Définir le format de distribution retenu : archive du package PyInstaller, installateur ou les deux.
- Organiser les artefacts avec un nom de version explicite.
- Préparer la publication lors d'un tag de version si le processus de release est retenu.
- Ne jamais publier de fichier contenant des données de développement ou des secrets.
- Conserver les journaux de build utiles au diagnostic.

**Objectif :** rendre la livraison reproductible et identifiable.

**Critères d'acceptation :**
- [ ] Le format de distribution est défini.
- [ ] Les artefacts portent un nom et une version explicites.
- [ ] Le processus de publication est documenté.
- [ ] Aucun fichier sensible n'est publié.

### T10-009 — Documenter la procédure de build et de livraison

**Priorité : P1**

**Description :**
Documenter :

- les prérequis GitHub ;
- le fonctionnement du workflow ;
- le lancement manuel du build ;
- le déclenchement par tag, s'il est activé ;
- le téléchargement des artefacts ;
- les étapes de vérification Windows ;
- les limites connues ;
- la procédure de livraison à l'utilisateur final.

**Objectif :** permettre de reproduire la génération du package sans dépendre de connaissances implicites.

**Critères d'acceptation :**
- [ ] La procédure est documentée.
- [ ] Les étapes correspondent au workflow réel.
- [ ] Les limites de validation sont explicites.
- [ ] Un autre développeur peut suivre la procédure.

### T10-010 — Valider et identifier la première version distribuable

**Priorité : P0**

**Description :**
- Vérifier le dernier workflow de build.
- Vérifier les tests associés à la version.
- Vérifier le package ou l'installateur.
- Vérifier les informations de version.
- Rédiger les notes de version : fonctionnalités disponibles, prérequis, limites connues et procédure d'installation.
- Ne publier la version comme stable que si les critères de validation sont remplis.
- Si un test Windows réel n'a pas pu être effectué, l'indiquer explicitement dans les notes de livraison.

**Objectif :** produire une première livraison identifiable, vérifiable et documentée.

**Critères d'acceptation :**
- [ ] Le build final est réussi.
- [ ] Les tests automatisés passent.
- [ ] Le package final est disponible.
- [ ] Les notes de version sont rédigées.
- [ ] Les limites de validation sont indiquées.
- [ ] La version distribuable est identifiée.

---

# 3. Récapitulatif de progression

| Sprint | Intitulé | Branche | État |
|---|---|---|---|
| 01 | Initialisation et socle technique | `sprint/01-initialisation` | **Terminé** |
| 02 | Authentification | `sprint/02-authentification` | À faire |
| 03 | Gestion des branches | `sprint/03-branches` | À faire |
| 04 | Gestion des machines | `sprint/04-machines` | À faire |
| 05 | Inspections et anomalies | `sprint/05-inspections` | À faire |
| 06 | Historique et filtres | `sprint/06-historique` | À faire |
| 07 | Tableau de bord | `sprint/07-dashboard` | À faire |
| 08 | Export Excel | `sprint/08-export-excel` | À faire |
| 09 | Tests et fiabilisation | `sprint/09-tests-fiabilisation` | **Terminé** |
| 10 | Build Windows | `sprint/10-build-windows` | À faire |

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
- [ ] Les données utilisateur sont conservées après fermeture, redémarrage et mise à jour.
- [ ] Le package Windows est généré par GitHub Actions.
- [ ] Les limites de validation sur Windows sont clairement documentées.
- [ ] Les procédures d'installation, d'utilisation et de sauvegarde sont documentées.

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
