# CONTRIBUTING.md — Inspection Manager

> Guide de contribution destiné aux développeurs et aux agents IA qui participent au développement, aux tests et à la maintenance d'Inspection Manager.
>
> Ce document complète `README.md`, `AGENT.md`, `ARCHITECTURE.md` et `TASK.md`. Il définit le processus à suivre pour proposer, réaliser, vérifier et intégrer une modification.

---

## 1. Principes de contribution

Toute contribution doit :

- répondre à un besoin identifié dans `TASK.md` ou à une demande explicitement validée ;
- respecter le périmètre fonctionnel décrit dans `README.md` ;
- respecter les consignes de `AGENT.md` et l'architecture définie dans `ARCHITECTURE.md` ;
- limiter les changements aux éléments nécessaires ;
- préserver les données locales et le travail déjà présent dans le dépôt ;
- être accompagnée des tests pertinents ;
- être documentée lorsque son fonctionnement ou son utilisation le nécessite.

La simplicité, la lisibilité et la maintenabilité priment sur l'ajout d'abstractions ou de dépendances non nécessaires.

## 2. Avant de commencer

Avant toute contribution, le développeur ou l'agent doit :

1. Lire `README.md`, `AGENT.md`, `ARCHITECTURE.md` et la partie pertinente de `TASK.md`.
2. Examiner l'état du dépôt et les éventuelles modifications locales.
3. Comprendre les modules existants concernés par la modification.
4. Identifier les couches impactées et les dépendances entre elles.
5. Vérifier si une tâche ou une spécification couvre déjà le besoin.
6. Signaler toute ambiguïté métier ou technique qui empêcherait une réalisation fiable.

Ne pas commencer par une refonte générale. Une contribution doit traiter le besoin demandé sans modifier inutilement les parties stables du logiciel.

### Vérification de l'état Git

Avant de créer une branche ou de modifier des fichiers :

```bash
git status
git branch --show-current
git log -5 --oneline
```

Ne jamais écraser, supprimer ou remplacer des modifications locales qui ne font pas partie de la contribution.

## 3. Organisation des branches

Le projet est organisé en sprints. Chaque sprint de `TASK.md` possède une branche dédiée.

### 3.1. Convention des branches de sprint

Utiliser les noms définis dans `TASK.md` :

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

Une tâche du sprint courant doit être développée sur la branche de ce sprint, sauf consigne contraire.

### 3.2. Autres branches

Si une correction urgente ou un travail transversal validé ne correspond pas au sprint en cours, utiliser un nom explicite :

```text
fix/description-courte
docs/description-courte
```

Ne pas créer plusieurs branches concurrentes pour une même tâche sans nécessité.

### 3.3. Protection du travail existant

- Vérifier la branche active avant toute opération Git.
- Ne pas travailler directement sur la branche principale, sauf instruction explicite.
- Ne pas utiliser `git reset --hard`, `git clean -fd` ou une commande destructive sans autorisation explicite et vérification de ses conséquences.
- Ne pas forcer un push (`git push --force`) pour résoudre un conflit ordinaire.
- Ne pas changer de branche en laissant des modifications non commitées qui risquent d'être perdues ou mélangées.

## 4. Convention des commits

Chaque tâche de `TASK.md` doit correspondre à un commit logique et autonome. Ne pas regrouper plusieurs tâches indépendantes dans un seul commit.

Utiliser une convention de type :

```text
type(scope): description courte
```

Types recommandés :

| Type | Utilisation |
|---|---|
| `feat` | Ajout d'une fonctionnalité |
| `fix` | Correction d'un défaut |
| `test` | Ajout ou modification de tests |
| `refactor` | Réorganisation interne sans changement fonctionnel attendu |
| `docs` | Modification de la documentation |
| `build` | Packaging, configuration de build ou dépendances de construction |
| `chore` | Maintenance technique ne relevant pas des catégories précédentes |

Exemples :

```text
feat(auth): implement administrator initialization
feat(branch): add branch management
fix(inspection): validate inspection data
test(machine): add machine service tests
build(windows): configure executable packaging
docs(project): document local setup
```

Règles :

- rédiger le message en anglais, conformément aux exemples du backlog ;
- utiliser un scope court et représentatif du module concerné ;
- commencer la description par un verbe lorsque cela est naturel ;
- décrire le changement réellement effectué ;
- éviter les messages vagues comme `update`, `changes`, `fix` ou `work`.

Avant de commiter :

```bash
git status
git diff
git diff --staged
```

Ne placer dans le commit que les fichiers liés à la tâche. Vérifier le contenu du commit après sa création.

## 5. Règles de développement

### 5.1. Respect de l'architecture

Respecter les responsabilités définies dans `ARCHITECTURE.md` :

- **Présentation (PyQt6)** : affichage, saisie utilisateur et interactions ; pas de requêtes SQL ni de règles métier complexes dans les widgets.
- **Services applicatifs** : orchestration des cas d'utilisation et des transactions.
- **Domaine** : concepts et règles métier indépendants de l'interface.
- **Repositories** : accès aux données via SQLAlchemy.
- **Infrastructure** : configuration, sessions, chemins et journalisation.
- **Intégrations** : graphiques Matplotlib et exports Excel avec OpenPyXL à partir de données préparées.

Ne pas introduire de dépendance dans le mauvais sens. En particulier, le domaine ne doit pas dépendre de PyQt6 et les widgets ne doivent pas ouvrir directement des sessions SQLAlchemy.

### 5.2. Conventions Python

- Respecter PEP 8.
- Utiliser `snake_case` pour les modules, fonctions et variables.
- Utiliser `PascalCase` pour les classes.
- Choisir des noms explicites liés au domaine métier.
- Ajouter des annotations de types lorsqu'elles améliorent la compréhension.
- Garder les fonctions, méthodes et classes centrées sur une responsabilité cohérente.
- Éviter les duplications, les imports circulaires et les dépendances globales cachées.
- Commenter les décisions non évidentes plutôt que de commenter chaque ligne.

### 5.3. Interface PyQt6

- Utiliser les signaux et slots pour gérer les interactions.
- Garder les slots courts et déléguer les traitements aux services.
- Ne pas bloquer la boucle d'événements avec un traitement long.
- Manipuler les widgets depuis le thread principal.
- Ne pas partager une session SQLAlchemy entre plusieurs threads.
- Séparer les données, les modèles Qt et les vues pour les tableaux structurés.

### 5.4. Base de données et données utilisateur

- Accéder à SQLite au moyen de SQLAlchemy.
- Centraliser la création du moteur et de la fabrique de sessions.
- Fermer les sessions même lorsqu'une opération échoue.
- Utiliser des transactions pour les opérations portant sur plusieurs enregistrements liés.
- Préserver les données existantes lors des évolutions du schéma.
- Ne jamais vider, supprimer ou recréer la base réelle pour faciliter un test ou corriger une erreur.
- Utiliser une base de test distincte pour les tests automatisés.
- Ne pas inclure une base contenant des données personnelles ou de développement dans le package de distribution.

### 5.5. Dépendances

Avant d'ajouter, de retirer ou de mettre à jour une dépendance :

1. Vérifier si les bibliothèques déjà présentes permettent de répondre au besoin.
2. Expliquer pourquoi la modification est nécessaire.
3. Évaluer son impact sur l'installation, les tests et le packaging.
4. Obtenir la validation requise avant de modifier les dépendances du projet.

Ne pas ajouter une bibliothèque uniquement pour éviter une petite implémentation simple avec les outils déjà retenus.

## 6. Tests et vérifications

Toute contribution doit être vérifiée à un niveau adapté à son impact.

### 6.1. Types de tests

- **Tests unitaires** : règles métier et services, sans démarrer inutilement l'interface.
- **Tests d'intégration** : repositories, relations SQLAlchemy, transactions et opérations SQLite.
- **Tests d'interface** : parcours PyQt6 essentiels lorsque cela est pertinent.
- **Tests d'export** : contenu et structure des fichiers Excel générés.
- **Tests de packaging** : démarrage de l'application empaquetée et accès aux ressources nécessaires.

Les tests ne doivent jamais utiliser la base de données réelle de l'utilisateur.

### 6.2. Commandes de vérification

Si les outils sont installés et configurés dans le projet, les commandes de référence sont :

```bash
python -m compileall .
python -m pytest
```

La commande de compilation vérifie la syntaxe ; elle ne remplace pas les tests fonctionnels.

Si une commande ne peut pas être exécutée, indiquer clairement la raison. Ne jamais annoncer qu'un test ou un build a réussi sans l'avoir réellement exécuté.

### 6.3. Vérifications avant commit

Avant chaque commit :

- vérifier les changements avec `git diff` ;
- exécuter les tests pertinents ;
- vérifier qu'aucun fichier temporaire, cache, base de test ou secret n'est ajouté ;
- vérifier que la modification respecte les critères d'acceptation de la tâche ;
- corriger les régressions détectées ou les signaler explicitement.

## 7. Documentation

Mettre à jour la documentation lorsqu'une contribution modifie :

- les étapes d'installation ou de lancement ;
- les dépendances ;
- l'organisation ou les décisions architecturales ;
- les règles métier validées ;
- la procédure de test ;
- la génération ou la distribution de l'exécutable.

Garder les documents cohérents :

- `README.md` : présentation, objectifs, fonctionnalités et informations générales du projet ;
- `AGENT.md` : consignes générales destinées aux agents IA ;
- `ARCHITECTURE.md` : organisation technique et règles architecturales ;
- `TASK.md` : backlog, sprints, tâches et critères d'acceptation ;
- `CONTRIBUTING.md` : processus et règles de contribution.

Ne pas recopier intégralement les autres documents dans `CONTRIBUTING.md`. Les référencer lorsqu'ils contiennent déjà la règle détaillée.

## 8. Processus de contribution d'une tâche

Suivre ce processus pour chaque tâche :

1. **Sélectionner** une tâche non terminée dans le sprint courant de `TASK.md`.
2. **Comprendre** ses objectifs, sa description et ses critères d'acceptation.
3. **Inspecter** le dépôt, les fichiers concernés et l'état Git.
4. **Planifier** les changements lorsque plusieurs fichiers ou couches sont concernés.
5. **Développer** uniquement le périmètre validé.
6. **Tester** les cas normaux, les cas limites et les erreurs pertinentes.
7. **Relire** les changements et vérifier l'absence de régression connue.
8. **Documenter** les modifications qui affectent l'utilisation ou la maintenance.
9. **Commiter** la tâche avec un message explicite.
10. **Mettre à jour** la case de la tâche dans `TASK.md` uniquement après vérification complète.

Une tâche partiellement réalisée ou insuffisamment testée doit rester non cochée.

### 8.1. Intégration

Lorsque le dépôt est utilisé avec des Pull Requests :

- ouvrir une Pull Request vers la branche d'intégration définie pour le projet ;
- décrire le besoin et les changements apportés ;
- référencer l'identifiant de la tâche de `TASK.md` ;
- indiquer les tests exécutés et leurs résultats ;
- signaler les limites, risques ou vérifications non réalisées ;
- vérifier les changements avant l'intégration.

Pour un travail réalisé seul sans Pull Request, effectuer la même revue avant d'intégrer les changements dans la branche principale. Ne pas intégrer une tâche incomplète.

## 9. Sécurité et fichiers à ne pas versionner

Ne jamais commiter :

- mots de passe, jetons, clés privées ou autres secrets ;
- fichiers de configuration locaux contenant des informations sensibles ;
- bases SQLite contenant des données réelles ou personnelles ;
- environnements virtuels Python ;
- caches Python et fichiers temporaires ;
- fichiers de build ou de distribution générés, sauf s'ils sont explicitement prévus comme livrables versionnés.

Vérifier et compléter `.gitignore` si nécessaire. En cas de doute sur un fichier, ne pas le commiter avant d'avoir vérifié son contenu et son utilité.

## 10. Gestion des problèmes et des changements de périmètre

Si un défaut est découvert pendant une tâche :

- déterminer s'il empêche la tâche en cours de fonctionner correctement ;
- corriger le défaut s'il est directement lié et si la correction reste dans le périmètre ;
- sinon, le signaler et proposer une tâche distincte ;
- ne pas élargir silencieusement la contribution.

Si une spécification est contradictoire ou incomplète :

- consulter les documents et le code existants ;
- distinguer les faits, les hypothèses et les propositions ;
- ne pas inventer une règle métier ;
- demander une clarification lorsque le choix peut modifier les données ou le comportement du logiciel.

## 11. Compte rendu de fin de contribution

À la fin d'une tâche, fournir un compte rendu concis contenant :

- l'identifiant et l'intitulé de la tâche ;
- les changements réalisés ;
- les fichiers créés ou modifiés ;
- les choix techniques importants ;
- les tests exécutés et leurs résultats ;
- le commit créé ;
- les points restant à traiter ou les limites connues.

Le compte rendu doit refléter l'état réel du dépôt. Ne pas cocher une tâche, annoncer une livraison ou déclarer un build validé si les vérifications correspondantes n'ont pas été effectuées.

---

## 12. Règle finale

Une contribution est acceptable lorsqu'elle répond au besoin demandé, respecte les documents de référence, préserve les données, passe les vérifications pertinentes et peut être comprise et maintenue par un autre développeur.

En cas de doute, privilégier la solution la plus simple qui respecte l'architecture et demander une clarification avant toute décision risquée.
