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

```bash
docker compose up --build
docker compose exec web python manage.py migrate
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

Exemples :

```text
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

Le relecteur vérifie, dans cet ordre :

1. **Correct** : la PR répond à la tâche, sans effet de bord.
2. **Sûr** : validation, permissions, injection, secrets.
3. **Lisible** : noms clairs, fonctions courtes, responsabilités séparées.
4. **Cohérent** : conventions, structure, réutilisation de l'existant.
5. **Testé** : cas nominaux et cas limites.
6. **Performant** : pas de N+1, pagination sur les listes.

Les commentaires sont constructifs et précis ; l'auteur répond ou corrige, puis demande une nouvelle revue. Une PR est fusionnée après au moins une approbation et des vérifications automatiques au vert.

## 11. Travailler avec l'agent IA

- L'agent lit `CLAUDE.md` à chaque session et suit les mêmes règles que les développeurs.
- Une tâche à la fois, avec un périmètre précis : indiquer l'identifiant `T-xxx` dans la demande.
- Le travail de l'agent passe par une branche et une PR, relue par un humain avant fusion.
- L'agent ne prend pas de décision métier : il pose la question (voir "Décisions à valider" dans `TASK.md`).
- Si l'agent se trompe de façon répétée sur une règle, la corriger dans `CLAUDE.md` plutôt que de la répéter à chaque session.

## 12. Faire évoluer ces règles

Proposer le changement par une PR `docs/...` modifiant ce fichier, `ARCHITECTURE.md` ou `CLAUDE.md`. Les trois documents doivent rester cohérents entre eux.
