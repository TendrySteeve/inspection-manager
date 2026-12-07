# CLAUDE.md - Inspection Manager

Instructions pour l'agent IA (Claude Code). Lire ce fichier en entier avant toute action.
Détails complémentaires : `ARCHITECTURE.md` (structure et nommages), `CONTRIBUTING.md` (méthode de travail), `TASK.md` (tâches à réaliser), `README.md` (présentation fonctionnelle).

## 1. Le projet en bref

Application web Django de gestion et de suivi des inspections de machines industrielles.
Les responsables enregistrent des **branches**, des **machines** et des **inspections** (avec anomalie, criticité, temps estimatif d'intervention), consultent l'historique, filtrent, visualisent des statistiques et exportent en Excel.

- Architecture MVT de Django, avec une couche de services pour la logique métier.
- Rendu côté serveur (Django Templates). Pas d'API REST ni de SPA en v1.
- Interface et textes utilisateur en **français**. Identifiants du code en **anglais**.

## 2. Stack

Python 3.11+ · Django · Django Templates · HTML5/CSS3/JavaScript · Chart.js · OpenPyXL · PostgreSQL (Docker) · SQLite (dev local facultatif) · Docker / Docker Compose · Git.

N'ajoute aucune dépendance sans l'avoir justifiée et sans l'ajouter à `requirements.txt` (ou `requirements-dev.txt` pour l'outillage).

## 3. Commandes

```bash
# Développement local (SQLite)
python manage.py runserver
python manage.py makemigrations <app> --name <nom_explicite>
python manage.py migrate
python manage.py createsuperuser

# Qualité (à lancer avant chaque commit)
python manage.py check
ruff check .
ruff format .
python manage.py test                                   # tous les tests
python manage.py test apps.inspections                  # une application
python manage.py test apps.inspections.tests.test_services.CreateInspectionTests  # une classe

# Docker
docker compose up --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py test
```

Si une commande échoue, lis l'erreur et corrige la cause. Ne contourne jamais un test ou un linter en le désactivant.

## 4. Structure (résumé)

```text
config/        Réglages Django (settings, urls, wsgi, asgi)
apps/          accounts · branches · machines · inspections · dashboard
templates/     base.html + un dossier par application
static/        css/ js/ img/
tests/         Tests transverses (les tests d'une app vivent dans apps/<app>/tests/)
```

Chaque application contient : `models.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, `selectors.py` (lectures), `services.py` (écritures et règles métier), `tests/`.
Voir `ARCHITECTURE.md` pour le détail et les règles de dépendance entre applications.

## 5. Règles de code essentielles

1. **Pas de logique métier dans les vues.** Une vue : lire la requête, appeler un service ou un selector, renvoyer une réponse.
2. **Requêtes ORM** dans les `selectors.py`. Utilise `select_related` / `prefetch_related` pour éviter les requêtes N+1. Pas de SQL brut sauf justification écrite.
3. **Écritures et règles métier** dans les `services.py`, avec `transaction.atomic` quand plusieurs écritures vont ensemble.
4. **Validation** dans les formulaires et dans `Model.clean()`. Ne jamais faire confiance aux données du navigateur.
5. **Dépendances entre apps** : `machines` -> `branches`, `inspections` -> `machines`, `dashboard` lit `inspections`/`machines`/`branches`. Aucune dépendance inverse, aucun import circulaire.
6. **Suppression** : les clés étrangères utilisent `on_delete=PROTECT` pour ne pas perdre l'historique par accident.
7. Une seule responsabilité par fonction. Fonctions courtes. Annotations de types sur les services et selectors.
8. Pas de `print()`, utilise `logging`. Pas de code commenté laissé dans le dépôt.

## 6. Nommage (rappel, détail dans ARCHITECTURE.md §10)

| Élément | Convention | Exemple |
|---|---|---|
| Modules, fonctions, variables | `snake_case` | `list_inspections` |
| Classes | `PascalCase` | `InspectionListView` |
| Constantes | `UPPER_SNAKE_CASE` | `DEFAULT_PAGE_SIZE` |
| Applications Django | nom pluriel, `snake_case` | `inspections` |
| Modèles | nom singulier, `PascalCase` | `Inspection` |
| Dates / heures / horodatages | `*_date` / `*_time` / `*_at` | `inspection_date`, `created_at` |
| Noms d'URL | `<modele>_<action>` | `inspection_list` |
| Templates | `<app>/<modele>_<usage>.html` | `inspections/inspection_list.html` |
| Variables d'environnement | `UPPER_SNAKE_CASE` | `DJANGO_SECRET_KEY` |

Vocabulaire métier (français -> code) : Branche = `Branch`, Machine = `Machine`, Inspection = `Inspection`, Anomalie = `anomaly`, Criticité = `criticality`, Temps estimatif d'intervention = `estimated_intervention_minutes`, Tableau de bord = `dashboard`, Historique = liste des inspections.

## 7. Règles métier à respecter

- Une inspection est liée à **une machine** ; la branche est celle de la machine (pas de branche saisie séparément).
- Une inspection avec anomalie doit avoir un niveau de criticité. Une inspection sans anomalie est valide.
- Les filtres de l'historique (machine, branche, période, criticité) s'appliquent de la même façon à la liste, aux statistiques éventuelles et à l'export Excel. Réutilise le même selector.
- Toute page (sauf connexion) exige un utilisateur authentifié.

## 8. Sécurité

- Aucun secret dans le dépôt (clé Django, mots de passe, identifiants PostgreSQL). Tout passe par les variables d'environnement. Mets à jour `.env.example` (sans valeurs réelles) quand tu ajoutes une variable.
- Ne désactive jamais CSRF, l'échappement automatique des templates ni les validateurs de mot de passe.
- Données transmises à Chart.js : utilise `json_script`, jamais d'injection directe de texte dans du JavaScript.
- **Export Excel** : neutralise l'injection de formules (toute cellule texte commençant par `=`, `+`, `-` ou `@` doit être préfixée pour ne pas être interprétée).
- `runserver` et `DEBUG=True` sont réservés au développement.

## 9. Façon de travailler

1. Ouvre `TASK.md`, prends **une seule tâche** à la fois (celle demandée, sinon la première non cochée dont les dépendances sont terminées).
2. Explore le code existant avant d'écrire. Réutilise ce qui existe.
3. Pour une tâche non triviale, annonce brièvement ton plan, puis implémente par petites étapes.
4. Écris ou mets à jour les tests avec le code. Une tâche sans test n'est pas terminée.
5. Lance `python manage.py check`, `ruff check .`, `ruff format .` et les tests concernés.
6. Coche la case de la tâche dans `TASK.md` **uniquement** quand la définition de "terminé" (`CONTRIBUTING.md` §9) est remplie.
7. Commits au format Conventional Commits, en français : `feat(inspections): ajouter le filtre par criticité`.
8. Reste dans le périmètre de la tâche. Signale les améliorations utiles trouvées en chemin au lieu de les implémenter.

## 10. À ne pas faire

- Ne pas pousser sur `main`, ne pas réécrire l'historique Git, ne pas supprimer de branche sans demande.
- Ne pas modifier une migration déjà appliquée ou versionnée : en créer une nouvelle.
- Ne pas committer `.env`, `db.sqlite3`, `media/`, `.venv/`.
- Ne pas ajouter de fonctionnalité hors périmètre v1 (suivi de résolution des anomalies, interventions réalisées, analyses avancées).
- Ne pas inventer une règle métier : si une information manque, pose la question (voir "Décisions à valider" dans `TASK.md`).

## 11. En cas de doute

Demande plutôt que de deviner, surtout pour : les rôles et permissions, les niveaux de criticité, les champs optionnels, tout ce qui touche aux données existantes ou à la sécurité.
