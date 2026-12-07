# CLAUDE.md — Inspection Manager

Application web Django (full stack) de gestion et de suivi des inspections de machines industrielles, conteneurisée avec Docker. Monolithe : pages rendues côté serveur, un seul service conteneurisé.

## Stack

Python 3.11+, Django (vues, gabarits, formulaires, auth, ORM, migrations), SQLite (volume Docker), Matplotlib (graphiques côté serveur), OpenPyXL (export Excel), Gunicorn, Docker et Docker Compose, pytest.

Ne pas remplacer une technologie ni ajouter une dépendance sans validation (WhiteNoise, pytest-django, framework CSS/JS, Celery, autre SGBD : tous à valider). Pas d'API REST séparée ni de SPA.

## Documents de référence

Lire avant de coder, selon la tâche :
- `ARCHITECTURE.md` : couches, dépendances, persistance, Docker, tests.
- `CONTRIBUTING.md` : branches, commits, vérifications, compte rendu.
- `TASK.md` : backlog. Lire uniquement le sprint et la tâche en cours, pas le fichier entier.
- `AGENT.md` : consignes détaillées. `README.md` : besoin et périmètre.

En cas de contradiction ou d'ambiguïté métier, ne rien inventer : signaler et demander.

## Commandes

Commandes cibles, à ajuster dès que le squelette du Sprint 01 existe.

```bash
python manage.py runserver                          # développement local
python manage.py check
python manage.py makemigrations --check --dry-run
python -m pytest                                    # tests (base de test, jamais la base réelle)
docker compose up --build -d                        # exécution conteneurisée
docker compose run --rm web python -m pytest        # tests dans le conteneur
docker compose logs -f web
```

## Architecture (résumé)

Flux : `Navigateur → vue Django + formulaire → service → règles métier + repository → ORM → SQLite`. Structure cible : `config/`, `apps/<domaine>/` (models, rules, repositories, services, forms, views, urls, templates, tests), `integrations/charts`, `integrations/excel`.

- Vues, formulaires et gabarits : pas de requêtes ORM complexes ni de règles métier.
- Services : orchestrent et définissent les transactions (`transaction.atomic`) ; pas d'objets HTTP.
- `rules.py` : aucune importation de `django.http`, `shortcuts`, `forms` ni des vues.
- Repositories : seul endroit des requêtes ORM ; éviter le N+1 et les doublons de jointure.
- Matplotlib : backend `Agg`, API `Figure` (pas `pyplot`), image en mémoire servie par une vue protégée.
- Export Excel : classeur généré en mémoire et téléchargé ; mêmes filtres que l'historique ; protection contre l'injection de formules.

## Règles non négociables

- Toute modification de données : `POST` avec CSRF, jamais `GET` ; redirection après succès ; confirmation avant suppression.
- Toutes les vues non publiques sont protégées par authentification.
- Pas de `|safe` ni `mark_safe` sur des données utilisateur. Pas de SQL concaténé.
- Pas de secret, `.env`, base SQLite ou sauvegarde dans le dépôt ou l'image. Configuration par variables d'environnement.
- Jamais de `DEBUG` actif en production, ni `ALLOWED_HOSTS = *`, ni CSRF désactivé.
- Schéma modifié uniquement par migration Django ; ne jamais modifier une migration déjà appliquée sur une base réelle ; sauvegarder avant de migrer des données réelles.
- Ne jamais supprimer ni réinitialiser la base ou le volume. Interdit sans autorisation explicite et sauvegarde : `docker compose down -v`, `docker volume rm`, `docker volume prune`, `docker system prune --volumes`, `git reset --hard`, `git clean -fd`, `git push --force`.
- Conteneur exécuté avec un utilisateur non administrateur.

## Points non tranchés : ne pas décider seul

Modèle utilisateur Django (par défaut ou personnalisé, à choisir avant la première migration) ; protection de l'écran d'initialisation de l'administrateur ; migrations au démarrage du conteneur ou manuelles ; HTTPS et serveur frontal ; service des fichiers statiques ; fuseau horaire ; durée de session ; valeurs de criticité et règles de suppression ; règles de mot de passe (celles de la version Desktop sont à confirmer). Une inspection peut avoir plusieurs anomalies.

## Façon de travailler

1. Une tâche de `TASK.md` à la fois, sur la branche du sprint (`sprint/NN-nom`). Examiner `git status` et le code existant avant de modifier.
2. Plan court avant toute tâche touchant plusieurs fichiers.
3. Rester dans le périmètre : pas de refonte, pas de dossiers ou abstractions inutiles.
4. Tester (cas normaux, limites, erreurs) puis relire `git diff`.
5. Un commit par tâche : `type(scope): description` en anglais (`feat`, `fix`, `test`, `refactor`, `docs`, `build`, `chore`).
6. Cocher la case dans `TASK.md` uniquement après vérification complète. Ne jamais annoncer qu'un test ou un build a réussi sans l'avoir exécuté.
7. Terminer par un compte rendu : tâche, fichiers modifiés, choix techniques, tests exécutés, commit, limites.

## Conventions

PEP 8, `snake_case` pour modules et fonctions, `PascalCase` pour les classes et modèles, annotations de types utiles. Interface, messages et documentation en français. Une base de test distincte pour les tests automatisés.
