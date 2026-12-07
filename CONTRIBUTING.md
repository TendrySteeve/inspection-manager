# CONTRIBUTING.md - Façon de travailler

Ce document décrit comment contribuer à **Inspection Manager** : organisation du travail, Git, qualité du code, tests, revue. Il s'applique aux développeurs comme à l'agent IA (voir `CLAUDE.md`).

Documents liés : `README.md` (présentation), `ARCHITECTURE.md` (structure et nommages), `TASK.md` (tâches).

## 1. Principes

1. **Petit et fréquent** : de petites modifications, relues et fusionnées souvent.
2. **Une tâche = une branche = une PR.** Chaque tâche de `TASK.md` a un identifiant `T-xxx`.
3. **Le code est écrit pour être relu** : clair, simple, cohérent avec l'existant.
4. **Rien n'est terminé sans test** et sans passage des vérifications automatiques.
5. **Aucun secret dans le dépôt.**

## 2. Mise en place de l'environnement

L'installation de base est décrite dans le `README.md` (§11). Pour contribuer, ajouter :

```bash
pip install -r requirements-dev.txt     # Ruff, outils de test
pre-commit install                      # hooks avant commit (si configurés)
cp .env.example .env                    # puis renseigner les valeurs locales
```

Avec Docker :

<<<<<<< HEAD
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
sprint/10-docker
=======
```bash
docker compose up --build
docker compose exec web python manage.py migrate
>>>>>>> sprint/01-initialisation
```

## 3. Cycle de travail d'une tâche

1. Choisir une tâche non cochée dans `TASK.md` dont les dépendances sont terminées, et s'y assigner.
2. Mettre à jour `main` puis créer la branche : `git switch -c feature/T-041-services-inspection`.
3. Développer par petites étapes, avec les tests.
4. Lancer les vérifications (§7).
5. Cocher la tâche dans `TASK.md` dans la même PR.
6. Ouvrir la PR (§5), obtenir une revue, corriger.
7. Fusionner en *squash*, supprimer la branche.

## 4. Git

### 4.1 Branches

<<<<<<< HEAD
Ne pas créer plusieurs branches concurrentes pour une même tâche sans nécessité.

### 3.3. Protection du travail existant

- Vérifier la branche active avant toute opération Git.
- Ne pas travailler directement sur la branche principale, sauf instruction explicite.
- Ne pas utiliser `git reset --hard`, `git clean -fd` ou une commande destructive sans autorisation explicite et vérification de ses conséquences.
- Ne pas utiliser `docker compose down -v`, `docker volume rm`, `docker volume prune` ni `docker system prune --volumes` sans autorisation explicite et sauvegarde préalable : ces commandes suppriment les volumes, donc la base de données.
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
| `build` | Docker, configuration de build ou dépendances de construction |
| `chore` | Maintenance technique ne relevant pas des catégories précédentes |
=======
| Branche | Rôle |
|---|---|
| `main` | Toujours stable et déployable. Protégée : pas de push direct, PR obligatoire. |
| `feature/T-xxx-slug` | Nouvelle fonctionnalité |
| `fix/T-xxx-slug` | Correction de bug |
| `chore/slug` | Outillage, dépendances, configuration |
| `docs/slug` | Documentation seule |
| `refactor/slug` | Refactorisation sans changement de comportement |

Le `slug` est en minuscules, en anglais ou français sans accents, mots séparés par `-`, 5 mots maximum.

### 4.2 Messages de commit (Conventional Commits)

Format : `type(scope): description`

- `type` : `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `style`, `perf`, `build`, `ci`
- `scope` : nom de l'application (`accounts`, `branches`, `machines`, `inspections`, `dashboard`) ou `config`, `docker`, `deps`
- `description` : en français, à l'infinitif, sans point final, 72 caractères maximum
>>>>>>> sprint/01-initialisation

Exemples :

```text
<<<<<<< HEAD
feat(auth): implement administrator initialization
feat(branch): add branch management
fix(inspection): validate inspection data
test(machine): add machine service tests
build(docker): configure application image
docs(project): document local setup
=======
feat(inspections): ajouter le filtre par criticité
fix(dashboard): corriger le total des anomalies par branche
test(machines): couvrir la suppression protégée par PROTECT
chore(deps): mettre à jour openpyxl
```

Un commit = un changement logique. Un changement incompatible est signalé par `!` (`feat(inspections)!: ...`) et expliqué dans le corps du message.

## 5. Pull Request

Titre au format d'un commit. Description minimale :

```markdown
## Contexte
Tâche : T-xxx (lien ou résumé)

## Changements
- ...

## Tests réalisés
- ...

## Points d'attention pour la revue
- ...
```

Une PR doit rester lisible : visez moins de 400 lignes modifiées. Au-delà, découpez la tâche.

## 6. Règles de code

### 6.1 Style

- Formatage et lint par **Ruff** (`ruff format .` puis `ruff check .`). Aucune discussion de style en revue : l'outil tranche.
- Imports triés automatiquement. Pas d'import `*`.
- Annotations de types sur les services et les selectors.
- Docstrings en français pour les fonctions publiques non évidentes (une ligne suffit souvent).
- Commentaires pour expliquer le **pourquoi**, pas le quoi. Pas de code commenté.
- `logging` à la place de `print()`.
- Les conventions de nommage sont dans `ARCHITECTURE.md` §10. Elles sont obligatoires.

### 6.2 Organisation Django

| Besoin | Où le placer |
|---|---|
| Structure des données, contraintes, validation de cohérence | `models.py` (`Meta`, `clean()`) |
| Validation des saisies utilisateur | `forms.py` |
| Lecture / requêtes / filtres | `selectors.py` |
| Écritures et règles métier | `services.py` |
| Orchestration HTTP | `views.py` |
| Affichage | `templates/<app>/` |

Règles :

- **Vues fines** : pas de requête complexe ni de règle métier dans une vue.
- **Pas de N+1** : `select_related` pour les clés étrangères, `prefetch_related` pour les relations inverses.
- **Transactions** : `transaction.atomic` dans les services qui font plusieurs écritures.
- **Pas de SQL brut**, sauf justification écrite dans la PR.
- **Pas de dépendance circulaire** entre applications (sens autorisé : `machines` -> `branches`, `inspections` -> `machines`, `dashboard` -> `inspections`).
- **Suppressions** : `on_delete=PROTECT` par défaut.

### 6.3 Migrations

- Nommer explicitement : `python manage.py makemigrations inspections --name add_criticality_to_inspection`.
- Versionner les migrations avec le code qui les nécessite, dans la même PR.
- Ne jamais modifier une migration déjà fusionnée : en créer une nouvelle.
- Relire le fichier généré avant de le committer.
- Toute migration doit être applicable sur une base existante (valeur par défaut ou `null=True` temporaire pour un nouveau champ obligatoire).
- En cas de conflit de migrations : `makemigrations --merge`, puis vérification.

### 6.4 Templates, CSS, JavaScript

- Templates : hérités de `base.html`, un dossier par application, fragments réutilisables préfixés par `_`.
- Ne jamais utiliser `|safe` ou `mark_safe` sur une donnée saisie par un utilisateur.
- Pas de logique métier dans les templates.
- CSS : classes en `kebab-case`, pas de styles en ligne.
- JavaScript : fichiers dans `static/js/`, pas de script volumineux en ligne dans les templates. Données transmises avec `json_script`.

## 7. Tests et vérifications

Avant chaque commit et avant chaque PR :

```bash
python manage.py check
ruff format .
ruff check .
python manage.py test
>>>>>>> sprint/01-initialisation
```

Règles :

- Les tests d'une application sont dans `apps/<app>/tests/` (`test_models.py`, `test_services.py`, `test_selectors.py`, `test_views.py`, `test_forms.py`). Les tests qui traversent plusieurs applications sont dans `tests/`.
- Nom de fichier `test_<module>.py`, classe `<Sujet>Tests`, méthode `test_<comportement_attendu>`.
- Tester : les règles de validation, les cas limites, les permissions (accès refusé sans connexion), chaque filtre, l'export Excel.
- Un bug corrigé = un test qui l'aurait détecté.
- Les tests sont indépendants, déterministes et n'utilisent pas de données de production.
- Objectif : au moins 80 % de couverture sur `services.py` et `selectors.py`.

## 8. Sécurité et données

- Secrets, clé Django et identifiants PostgreSQL uniquement dans les variables d'environnement. `.env` n'est jamais versionné ; `.env.example` ne contient que des valeurs factices.
- Ne jamais committer `db.sqlite3`, des sauvegardes, des exports Excel réels ou des fichiers de `media/`.
- Ne pas désactiver CSRF, l'échappement automatique ni les validateurs de mot de passe.
- L'export Excel neutralise les cellules commençant par `=`, `+`, `-`, `@`.
- Une dépendance ajoutée est justifiée dans la PR (besoin, maintenance, licence).
- Une faille de sécurité découverte est signalée en privé au responsable du projet, pas dans un ticket public.

## 9. Définition de "terminé"

Une tâche peut être cochée dans `TASK.md` seulement si :

- [ ] le comportement demandé est implémenté et les critères de la tâche sont remplis ;
- [ ] les tests couvrent le nouveau code et passent ;
- [ ] `python manage.py check`, `ruff format .` et `ruff check .` passent sans erreur ;
- [ ] les migrations nécessaires sont présentes et relues ;
- [ ] les conventions de nommage et la structure de `ARCHITECTURE.md` sont respectées ;
- [ ] aucune donnée sensible n'est ajoutée au dépôt ;
- [ ] la documentation concernée est à jour (`README.md`, `ARCHITECTURE.md`, `.env.example`) ;
- [ ] la PR a été relue et approuvée.

## 10. Revue de code

<<<<<<< HEAD
- **Présentation (vues, formulaires et gabarits Django)** : affichage, saisie utilisateur et interactions ; pas de requêtes SQL ni de règles métier complexes dans les vues, formulaires et gabarits.
- **Services applicatifs** : orchestration des cas d'utilisation et des transactions.
- **Métier** : concepts et règles métier indépendants de l'interface.
- **Repositories** : accès aux données via l'ORM Django.
- **Infrastructure** : configuration (variables d'environnement), paramètres Django, migrations, fichiers statiques et journalisation.
- **Intégrations** : graphiques Matplotlib et exports Excel avec OpenPyXL à partir de données préparées.

Ne pas introduire de dépendance dans le mauvais sens. En particulier, les règles métier ne doivent pas dépendre des vues, des formulaires ou de `django.http`, et les vues et gabarits ne doivent pas exécuter de requêtes ORM complexes.
=======
Le relecteur vérifie, dans cet ordre :

1. **Correct** : la PR répond à la tâche, sans effet de bord.
2. **Sûr** : validation, permissions, injection, secrets.
3. **Lisible** : noms clairs, fonctions courtes, responsabilités séparées.
4. **Cohérent** : conventions, structure, réutilisation de l'existant.
5. **Testé** : cas nominaux et cas limites.
6. **Performant** : pas de N+1, pagination sur les listes.
>>>>>>> sprint/01-initialisation

Les commentaires sont constructifs et précis ; l'auteur répond ou corrige, puis demande une nouvelle revue. Une PR est fusionnée après au moins une approbation et des vérifications automatiques au vert.

## 11. Travailler avec l'agent IA

<<<<<<< HEAD
### 5.3. Interface web Django

- Garder les vues courtes et déléguer les traitements aux services.
- Valider les saisies avec les formulaires Django et les règles métier avec les services.
- Utiliser `POST` avec protection CSRF pour toute action qui modifie des données, jamais `GET`.
- Rediriger après un `POST` réussi et demander une confirmation avant une suppression.
- Protéger toutes les vues non publiques par authentification.
- Ne pas utiliser `|safe` ou `mark_safe` sur des données saisies par l'utilisateur.
- Éviter les traitements longs dans une requête HTTP.
- Séparer les données préparées par les services, les formulaires et les gabarits pour les tableaux structurés.

### 5.4. Base de données et données utilisateur

- Accéder à SQLite au moyen de l'ORM Django.
- Centraliser la configuration de la base dans les paramètres Django.
- Utiliser `transaction.atomic` pour les opérations portant sur plusieurs enregistrements liés.
- Faire évoluer le schéma uniquement par des migrations Django versionnées ; ne jamais modifier une migration déjà appliquée sur une base réelle.
- Préserver les données existantes lors des évolutions du schéma et sauvegarder la base avant de migrer des données réelles.
- Ne jamais vider, supprimer ou recréer la base réelle, ni le volume Docker qui la contient, pour faciliter un test ou corriger une erreur.
- Utiliser une base de test distincte pour les tests automatisés.
- Ne pas inclure une base contenant des données personnelles ou de développement dans l'image Docker (`.dockerignore`).

### 5.5. Dépendances

Avant d'ajouter, de retirer ou de mettre à jour une dépendance :

1. Vérifier si les bibliothèques déjà présentes permettent de répondre au besoin.
2. Expliquer pourquoi la modification est nécessaire.
3. Évaluer son impact sur l'installation, les tests et l'image Docker.
4. Obtenir la validation requise avant de modifier les dépendances du projet.

Ne pas ajouter une bibliothèque uniquement pour éviter une petite implémentation simple avec les outils déjà retenus.

## 6. Tests et vérifications

Toute contribution doit être vérifiée à un niveau adapté à son impact.

### 6.1. Types de tests

- **Tests unitaires** : règles métier et services, sans démarrer inutilement le serveur web.
- **Tests d'intégration** : repositories, relations de l'ORM Django, transactions, migrations et opérations SQLite.
- **Tests de vues** : parcours essentiels avec le client de test de Django (authentification, formulaires, états vides, téléchargement) lorsque cela est pertinent.
- **Tests d'export** : contenu et structure des fichiers Excel générés.
- **Tests du conteneur** : construction de l'image, démarrage de l'application, accès à la base du volume et persistance des données après redémarrage.

Les tests ne doivent jamais utiliser la base de données réelle de l'utilisateur.

### 6.2. Commandes de vérification

Si les outils sont installés et configurés dans le projet, les commandes de référence sont :

```bash
python -m compileall .
python manage.py check
python manage.py makemigrations --check --dry-run
python -m pytest
```

Dans le conteneur, lorsque la conteneurisation est en place :

```bash
docker compose run --rm web python -m pytest
```

La commande de compilation et `manage.py check` vérifient la syntaxe et la configuration ; ils ne remplacent pas les tests fonctionnels. `makemigrations --check` détecte les modifications de modèles sans migration.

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
- la construction de l'image Docker, la configuration du conteneur ou le déploiement ;
- les variables d'environnement (mettre à jour `.env.example`, sans secret).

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
- fichiers de configuration locaux contenant des informations sensibles, notamment `.env` (seul `.env.example`, sans secret, est versionné) ;
- bases SQLite contenant des données réelles ou personnelles, et sauvegardes de ces bases ;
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
=======
- L'agent lit `CLAUDE.md` à chaque session et suit les mêmes règles que les développeurs.
- Une tâche à la fois, avec un périmètre précis : indiquer l'identifiant `T-xxx` dans la demande.
- Le travail de l'agent passe par une branche et une PR, relue par un humain avant fusion.
- L'agent ne prend pas de décision métier : il pose la question (voir "Décisions à valider" dans `TASK.md`).
- Si l'agent se trompe de façon répétée sur une règle, la corriger dans `CLAUDE.md` plutôt que de la répéter à chaque session.

## 12. Faire évoluer ces règles

Proposer le changement par une PR `docs/...` modifiant ce fichier, `ARCHITECTURE.md` ou `CLAUDE.md`. Les trois documents doivent rester cohérents entre eux.
>>>>>>> sprint/01-initialisation
