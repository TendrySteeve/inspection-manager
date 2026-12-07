# AGENT.md — Inspection Manager

> Document de référence destiné aux agents IA qui participent à l'analyse, à la conception, au développement, aux tests et à la maintenance du projet **Inspection Manager**.
>
> **Règle de priorité :** respecter les demandes explicites de l'utilisateur, le présent document et les spécifications fonctionnelles disponibles. En cas de contradiction ou d'information manquante, ne pas inventer de règle : signaler le problème et demander une clarification lorsque cela peut modifier le comportement du logiciel.

---

## 1. Présentation du projet

**Inspection Manager** est une application web de gestion et de suivi des inspections de machines industrielles, développée avec Django (full stack) et déployée dans un conteneur Docker.

Il accompagne les responsables et les chefs de service dans :

- le suivi de l'état des équipements ;
- l'identification et l'évaluation des anomalies ;
- la consultation de l'historique des inspections ;
- l'analyse des résultats au moyen d'indicateurs et de graphiques ;
- l'exportation des données vers des fichiers Excel modifiables.

L'application est utilisée depuis un navigateur. Elle doit proposer une interface simple, accessible, fiable et adaptée à une utilisation professionnelle.

### 1.1 Objectif général

Développer une application web permettant d'enregistrer, de consulter et d'analyser les informations relatives aux machines et aux anomalies détectées, tout en facilitant la prise de décision grâce aux statistiques et aux exports Excel.

### 1.2 Utilisateurs concernés

Le README identifie principalement les responsables et les chefs de service comme utilisateurs cibles. Les rôles détaillés, les permissions associées et les éventuels profils supplémentaires ne sont pas encore spécifiés dans ce document.

Ne pas inventer de système de rôles ou de permissions sans spécification complémentaire.

---

## 2. Périmètre fonctionnel

La première version couvre les fonctionnalités suivantes.

### 2.1 Authentification

- Initialisation du compte administrateur lors de la première installation.
- Connexion par identifiant et mot de passe.
- Protection de l'accès aux fonctionnalités du logiciel.

### 2.2 Gestion des branches

- Ajouter et modifier une branche.
- Consulter les branches enregistrées.
- Organiser les machines par branche.

### 2.3 Gestion des machines

- Enregistrer une machine.
- Modifier ses informations.
- L'associer à une branche.
- Consulter son historique d'inspections.

### 2.4 Gestion des inspections

Une inspection contient les informations suivantes :

- date de l'inspection ;
- branche concernée ;
- machine inspectée ;
- heure d'inspection ;
- anomalie constatée ;
- niveau de criticité ;
- temps estimatif d'intervention ;
- commentaire complémentaire.

Les valeurs autorisées, les champs obligatoires, les limites numériques et les règles de validation détaillées doivent provenir des spécifications fonctionnelles. Ne pas les déduire arbitrairement.

### 2.5 Historique et consultation

- Afficher les inspections sous forme de tableau.
- Rechercher par machine.
- Filtrer par branche, période et criticité.
- Consulter le détail d'une inspection.
- Modifier et supprimer les enregistrements.

### 2.6 Tableau de bord et statistiques

Le tableau de bord doit notamment présenter :

- le nombre total d'inspections ;
- le nombre d'anomalies constatées ;
- la répartition des anomalies par niveau de criticité ;
- la répartition des inspections par branche ;
- les machines présentant le plus d'anomalies ;
- l'évolution des inspections selon les périodes ;
- l'analyse des temps estimatifs d'intervention.

Les calculs doivent être cohérents avec les données enregistrées. Éviter de dupliquer les règles de calcul dans plusieurs écrans.

### 2.7 Exportation Excel

- Exporter la liste des inspections (téléchargement d'un fichier `.xlsx` depuis le navigateur).
- Générer des fichiers Excel structurés et modifiables.
- Appliquer des filtres et une mise en forme facilitant la lecture.
- Exporter les résultats selon les critères de recherche sélectionnés.

Un export filtré doit respecter les filtres réellement appliqués à l'écran ou explicitement demandés par l'utilisateur.

### 2.8 Éléments hors périmètre initial

Le suivi de la résolution des anomalies, l'enregistrement des interventions réalisées et les analyses avancées sont prévus comme évolutions possibles. Ne pas les intégrer à la première version sans demande explicite.

---

## 3. Technologies utilisées

Les technologies prévues dans le README sont les suivantes :

| Technologie | Rôle |
|---|---|
| Python | Langage principal |
| Django | Framework web full stack : vues, gabarits, formulaires, authentification, ORM, migrations |
| SQLite | Stockage des données (fichier dans un volume Docker) |
| Django ORM | Accès aux données et évolution du schéma (migrations) |
| Matplotlib | Graphiques et visualisations statistiques (rendu côté serveur) |
| OpenPyXL | Création et mise en forme des fichiers Excel |
| Docker et Docker Compose | Conteneurisation et déploiement |
| Gunicorn | Serveur WSGI dans le conteneur |
| pytest | Tests automatisés |

### 3.1 Règles technologiques

- Utiliser Python comme langage principal.
- Utiliser Django pour l'interface (vues, gabarits, formulaires), l'authentification et les migrations. Les pages sont rendues côté serveur.
- Utiliser l'ORM Django pour les opérations d'accès aux données.
- Utiliser SQLite comme base de données.
- Utiliser Matplotlib pour les graphiques statistiques.
- Utiliser OpenPyXL pour les exports Excel.
- Utiliser Docker et Docker Compose pour la construction et l'exécution de l'application.

Ne pas remplacer une technologie prévue par une autre sans autorisation explicite. En particulier, ne pas changer de SGBD (par exemple vers PostgreSQL), ne pas introduire de front-end JavaScript découplé (SPA) ni d'API REST séparée sans demande explicite.

Ne pas ajouter une dépendance simplement parce qu'elle semble pratique. Expliquer son utilité, son impact et les alternatives avant de proposer son ajout. Cela concerne notamment le service des fichiers statiques (par exemple WhiteNoise), pytest-django, un framework CSS ou JavaScript, une file de tâches asynchrones ou un serveur frontal.

---

## 4. Architecture générale

L'application est un monolithe Django suivant une **architecture en couches**. Chaque couche doit avoir une responsabilité clairement définie. Elle s'exécute dans un seul service conteneurisé.

### 4.1 Interface web — vues, gabarits et formulaires Django

Responsabilités :

- afficher les pages, formulaires, tableaux et graphiques ;
- recueillir les saisies et les actions de l'utilisateur (requêtes HTTP) ;
- effectuer les validations de saisie propres aux formulaires (format, champ obligatoire) ;
- afficher les résultats et les messages de validation ;
- transmettre les demandes aux services appropriés.

Les vues et les gabarits ne doivent pas contenir de requêtes ORM complexes ni porter les règles métier. Un gabarit n'effectue aucun calcul métier.

### 4.2 Couche métier

Responsabilités :

- porter les règles de gestion ;
- vérifier la cohérence fonctionnelle des opérations ;
- contrôler les contraintes métier ;
- garantir la cohérence des traitements indépendamment de l'interface.

Les règles métier ne doivent pas être dupliquées dans les formulaires, les vues ou les gabarits. Elles ne dépendent pas des objets HTTP de Django.

### 4.3 Couche de services

Responsabilités :

- orchestrer les opérations applicatives ;
- coordonner les traitements entre les composants ;
- définir les transactions (`transaction.atomic`) ;
- effectuer les calculs statistiques ;
- préparer les données destinées aux exports ;
- fournir aux vues des résultats exploitables.

Les services ne doivent pas devenir un emplacement où l'on regroupe sans distinction toutes les responsabilités de l'application.

### 4.4 Couche d'accès aux données

Responsabilités :

- gérer les opérations de lecture et d'écriture ;
- utiliser l'ORM Django pour communiquer avec SQLite ;
- centraliser les requêtes et les opérations de persistance (repositories) ;
- éviter les requêtes redondantes (`select_related`, `prefetch_related`, agrégations).

L'accès à la base de données doit rester isolé des vues et des gabarits.

### 4.5 Base de données — SQLite

Elle assure le stockage des informations relatives notamment :

- aux comptes utilisateurs ;
- aux branches ;
- aux machines ;
- aux inspections ;
- aux anomalies.

Le fichier SQLite est conservé dans un volume Docker persistant et n'est jamais intégré à l'image. Le schéma définitif, les relations, les contraintes et les règles de suppression doivent être déterminés par la conception fonctionnelle et technique du projet, et versionnés sous forme de migrations Django.

### 4.6 Flux général

Le flux attendu est le suivant :

1. L'utilisateur effectue une action dans le navigateur (requête HTTP).
2. L'URL est routée vers la vue concernée, qui valide la saisie avec un formulaire.
3. La vue transmet la demande au service concerné.
4. Le service applique ou fait appliquer les règles métier.
5. La couche d'accès aux données effectue les opérations nécessaires avec l'ORM Django.
6. Le résultat remonte vers le service puis vers la vue.
7. La vue rend un gabarit (ou une redirection) présenté à l'utilisateur.

Pour un export ou un graphique, le service prépare les données et délègue la génération au composant adapté (OpenPyXL ou Matplotlib). La vue renvoie le fichier ou l'image à l'utilisateur.

### 4.7 Respect de l'architecture

- Respecter la séparation des responsabilités.
- Éviter les dépendances circulaires entre couches et entre applications Django.
- Ne pas accéder directement à SQLite depuis une vue ou un gabarit.
- Ne pas placer les règles métier dans les vues, formulaires ou gabarits.
- Ne pas mélanger la génération Excel avec les opérations de persistance.
- Réutiliser les services et composants existants au lieu de recréer des traitements similaires.
- Toute évolution de l'architecture doit être justifiée et documentée.

Le découpage exact des dossiers et des modules doit être vérifié dans le dépôt avant toute modification. Ne pas supposer une arborescence qui n'existe pas.

---

## 5. Conventions de développement

### 5.1 Style Python

Appliquer les conventions suivantes :

- Respecter les conventions PEP 8.
- Utiliser des noms explicites et cohérents.
- Préférer `snake_case` pour les variables, fonctions et modules.
- Utiliser `PascalCase` pour les classes.
- Utiliser `UPPER_SNAKE_CASE` pour les constantes.
- Ajouter des annotations de types lorsque cela améliore la compréhension et la fiabilité.
- Écrire des fonctions courtes, ciblées et faciles à tester.
- Documenter les classes et fonctions publiques lorsque leur rôle n'est pas évident.
- Éviter les abréviations ambiguës et les noms génériques tels que `data`, `temp` ou `manager` lorsqu'un nom plus précis est possible.

### 5.2 Qualité du code

- Privilégier la lisibilité et la simplicité.
- Éviter la duplication de code.
- Respecter les responsabilités de chaque classe et module.
- Éviter les fonctions trop longues et les classes surchargées.
- Ne pas introduire de complexité sans besoin fonctionnel.
- Supprimer les imports, variables et fonctions inutilisés.
- Éviter les valeurs codées en dur lorsqu'elles devraient être configurables.
- Traiter explicitement les erreurs attendues.
- Ne jamais masquer silencieusement une exception.

### 5.3 Interface web Django

- Séparer autant que possible la présentation et les traitements.
- Garder une interface cohérente entre les différents écrans (gabarit de base commun).
- Fournir des messages compréhensibles en cas de validation, d'erreur ou de confirmation (formulaires Django, framework de messages).
- Empêcher les actions incohérentes lorsque les données nécessaires sont absentes.
- Utiliser `POST` avec protection CSRF pour toute action qui modifie des données (création, modification, suppression, déconnexion). Ne jamais modifier des données par une requête `GET`.
- Demander une confirmation avant toute suppression.
- Après un traitement réussi par `POST`, rediriger vers une page de consultation (Post/Redirect/Get).
- Éviter les traitements longs dans une requête HTTP.
- Protéger toutes les vues non publiques par authentification.

### 5.4 Base de données

- Utiliser l'ORM Django pour les interactions avec SQLite.
- Définir explicitement les relations et contraintes nécessaires (clés étrangères, contraintes d'unicité et de validation).
- Utiliser des transactions (`transaction.atomic`) pour les opérations qui doivent être atomiques.
- Éviter les suppressions en cascade non justifiées (privilégier `PROTECT` lorsque l'historique doit être préservé).
- Préserver l'intégrité des données.
- Toute modification du schéma passe par une migration Django, documentée et accompagnée d'une stratégie de mise à niveau des bases existantes. Ne jamais modifier une migration déjà appliquée sur une base réelle.

### 5.5 Langue et terminologie

- Utiliser le français pour les textes visibles par l'utilisateur, sauf demande contraire.
- Conserver une terminologie fonctionnelle cohérente : branche, machine, inspection, anomalie et criticité.
- Rédiger des messages courts, précis et compréhensibles.
- Ne pas modifier arbitrairement les libellés métier déjà validés.

---

## 6. Règles de sécurité

La sécurité doit être prise en compte dès la conception, et pas uniquement lors de la finalisation.

### 6.1 Authentification

- Ne jamais stocker les mots de passe en clair.
- Utiliser le système d'authentification de Django et ses hacheurs de mots de passe.
- Ne jamais afficher ou journaliser un mot de passe.
- Valider les données d'authentification.
- Protéger les vues qui nécessitent une authentification.
- Prévoir une initialisation du compte administrateur qui ne puisse pas être réutilisée librement après la première configuration.
- Garder activées les protections de Django : CSRF, gestion des sessions, validation des mots de passe.

Le choix du modèle utilisateur (modèle Django par défaut ou modèle personnalisé), la politique de mot de passe, les paramètres des sessions et la protection de l'écran d'initialisation (accessible par le réseau tant qu'aucun administrateur n'existe) doivent être définis dans la conception technique. Le choix du modèle utilisateur doit être fait avant la première migration.

### 6.2 Base de données

- Ne pas construire de requêtes SQL par concaténation de chaînes à partir de saisies utilisateur.
- Utiliser l'ORM Django et ses mécanismes de liaison des paramètres. En cas de SQL brut indispensable, utiliser des requêtes paramétrées.
- Valider les données avant leur persistance.
- Gérer les erreurs de base de données sans exposer de détails internes à l'utilisateur.
- Protéger le fichier SQLite et le volume qui le contient contre les accès non autorisés.
- Ne pas supprimer ou réinitialiser la base de données sans autorisation explicite.

### 6.3 Données et fichiers exportés

- Valider les données avant de les exporter.
- Générer les exports en mémoire et les envoyer en téléchargement. Ne pas écrire sur le serveur de fichiers dont le nom dépend d'une saisie utilisateur.
- Construire le nom du fichier téléchargé côté serveur, sans y reprendre de saisie utilisateur non contrôlée.
- Prévenir les risques d'injection de formules dans les cellules Excel lorsque des données textuelles proviennent des utilisateurs.
- Ne pas exporter de données qui ne font pas partie du périmètre demandé.
- Réserver les exports aux utilisateurs authentifiés.
- Ne pas exposer d'informations sensibles dans les journaux.

### 6.4 Gestion des erreurs et journalisation

- Ne pas afficher les traces techniques complètes à l'utilisateur final.
- Conserver des journaux utiles au diagnostic sans y inscrire de mots de passe ou de données sensibles.
- Éviter les blocs `except` trop généraux qui ignorent les erreurs.
- Fournir des messages d'erreur adaptés au contexte.

### 6.5 Dépendances et configuration

- Ne pas intégrer de secrets, mots de passe ou clés privées dans le code source, dans le `Dockerfile`, dans `docker-compose.yml` ni dans l'image.
- Fournir les secrets et la configuration par variables d'environnement (fichier `.env` non versionné, accompagné d'un `.env.example` sans secret).
- Ne pas installer de paquet provenant d'une source non fiable.
- Limiter les dépendances au strict nécessaire.
- Vérifier la compatibilité d'une dépendance avec les versions de Python et de Django utilisées par le projet.
- Ne pas modifier arbitrairement les versions des dépendances.

### 6.6 Application web et conteneur

- Désactiver `DEBUG` en dehors du développement et ne jamais afficher de page de débogage Django à l'utilisateur final.
- Renseigner `ALLOWED_HOSTS` (et `CSRF_TRUSTED_ORIGINS` si nécessaire) explicitement.
- Si l'application est servie en HTTPS, activer les cookies sécurisés et les en-têtes de sécurité correspondants. La mise en place de HTTPS dépend du déploiement et doit être définie avec l'utilisateur.
- Exécuter l'application dans le conteneur avec un utilisateur non administrateur.
- Ne pas copier dans l'image la base de données, le fichier `.env`, les sauvegardes ni les données de développement (`.dockerignore`).
- Ne pas exposer d'autres ports que ceux nécessaires.
- Ne pas utiliser `runserver` comme serveur de production.

---

## 7. Commandes importantes

Les commandes ci-dessous sont des commandes de référence. Adapter les chemins et les noms de fichiers à l'arborescence réellement présente dans le dépôt.

### 7.1 Vérifier Python et pip

```bash
python --version
python -m pip --version
```

### 7.2 Créer un environnement virtuel (développement local sans Docker)

Linux :

```bash
python -m venv .venv
source .venv/bin/activate
```

Windows :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 7.3 Installer les dépendances

Si le projet possède un fichier `requirements.txt` :

```bash
python -m pip install -r requirements.txt
```

Installer ou mettre à jour une dépendance uniquement lorsque cela est nécessaire et autorisé :

```bash
python -m pip install nom-du-paquet
```

### 7.4 Lancer l'application

En développement local, avec le point d'entrée Django `manage.py` (après vérification de sa présence dans le dépôt) :

```bash
python manage.py migrate
python manage.py runserver
```

Avec Docker :

```bash
docker compose up --build -d
docker compose logs -f web
```

Ne pas créer un nouveau point d'entrée uniquement pour faire fonctionner ces commandes sans vérifier l'organisation existante.

### 7.5 Vérifier le code et lancer les tests

Si les outils correspondants sont installés et configurés :

```bash
python -m compileall .
python manage.py check
python manage.py makemigrations --check --dry-run
python -m pytest
```

Dans le conteneur :

```bash
docker compose run --rm web python -m pytest
```

`makemigrations --check` détecte les modifications de modèles qui n'ont pas de migration. Ne pas considérer une compilation syntaxique ou `manage.py check` comme un remplacement des tests fonctionnels. Les tests doivent s'exécuter sur une base de test, jamais sur la base réelle.

### 7.6 Migrations de la base

```bash
python manage.py makemigrations
python manage.py migrate
```

Examiner chaque migration générée avant de l'appliquer. Sauvegarder la base avant d'appliquer une migration sur des données réelles. Ne jamais supprimer ni réécrire une migration déjà appliquée.

### 7.7 Construire et gérer le conteneur

```bash
docker compose build
docker compose up -d
docker compose stop
docker compose logs -f web
```

Ne jamais lancer sans autorisation explicite et sauvegarde préalable : `docker compose down -v`, `docker volume rm`, `docker volume prune`, `docker system prune --volumes`. Ces commandes suppriment les volumes, donc la base de données.

La configuration définitive (`Dockerfile`, `docker-compose.yml`, volumes, variables d'environnement) doit être définie dans le dépôt lors du sprint de conteneurisation et ne doit pas être considérée comme figée avant sa validation.

### 7.8 Git

```bash
git status
git diff
git diff --staged
git log -5 --oneline
```

Avant toute modification importante, examiner l'état du dépôt et les changements déjà présents.

Ne jamais écraser le travail non commité de l'utilisateur.

---

## 8. Instructions destinées à l'agent IA

### 8.1 Comprendre avant d'agir

Avant de commencer une tâche :

1. Lire ce fichier `AGENT.md`.
2. Lire le `README.md`.
3. Lire les spécifications, consignes ou fichiers de tâches concernés.
4. Examiner l'arborescence du projet.
5. Identifier les modules et composants déjà existants.
6. Comprendre les conventions déjà appliquées dans le code.
7. Repérer les dépendances, le point d'entrée réel (`manage.py`) et la configuration Docker réellement présents.

Ne pas proposer une refonte avant d'avoir compris l'existant.

### 8.2 Planifier les tâches

Pour toute tâche qui touche plusieurs fichiers ou plusieurs couches :

1. Reformuler brièvement l'objectif.
2. Identifier les fichiers concernés.
3. Présenter les principales étapes de réalisation.
4. Signaler les éventuelles ambiguïtés ou décisions techniques nécessaires.
5. Réaliser uniquement le périmètre demandé.
6. Vérifier le résultat.

Pour une modification simple et sans ambiguïté, éviter une planification inutilement longue.

### 8.3 Pendant le développement

- Respecter les technologies et l'architecture du projet.
- Réutiliser les composants existants lorsqu'ils répondent au besoin.
- Limiter les modifications aux fichiers nécessaires.
- Respecter les règles métier documentées.
- Ne pas inventer de fonctionnalités.
- Ne pas modifier le comportement existant sans raison liée à la tâche.
- Ajouter ou adapter les tests lorsque cela est pertinent.
- Vérifier les impacts sur les autres couches.
- Signaler clairement les éléments non testés.

### 8.4 En cas d'incertitude

Si une information nécessaire manque :

- rechercher d'abord si elle est définie dans le code ou la documentation ;
- distinguer les faits constatés des hypothèses ;
- ne pas inventer de règle métier ;
- demander une clarification si plusieurs interprétations peuvent produire des résultats différents ;
- proposer une solution argumentée lorsque plusieurs choix techniques sont possibles.

### 8.5 À la fin de chaque tâche

Présenter un compte rendu concis indiquant :

- les changements réalisés ;
- les fichiers créés ou modifiés ;
- les choix techniques importants ;
- les tests exécutés et leurs résultats ;
- les éventuels points restant à traiter.

Ne pas prétendre qu'un test, un build ou une vérification a réussi s'il n'a pas réellement été exécuté.

---

## 9. Comportements interdits

L'agent ne doit jamais :

1. Remplacer une technologie du projet sans autorisation.
2. Modifier l'architecture générale sans justification et validation.
3. Inventer des règles métier, des champs, des statuts ou des niveaux de criticité.
4. Ajouter des fonctionnalités hors périmètre sans demande explicite.
5. Supprimer des fichiers, des données ou des fonctionnalités sans autorisation.
6. Réinitialiser, vider ou supprimer la base SQLite ou le volume Docker qui la contient sans confirmation explicite.
7. Modifier le schéma de la base de données sans analyser les conséquences sur les données existantes.
8. Écraser les modifications locales ou le travail non commité de l'utilisateur.
9. Installer ou mettre à jour des dépendances sans nécessité et sans expliquer l'impact.
10. Introduire des secrets ou des mots de passe dans le code source.
11. Stocker des mots de passe en clair.
12. Contourner les validations ou les règles de sécurité pour simplifier l'implémentation.
13. Placer des requêtes SQL ou des règles métier complexes dans les vues, formulaires ou gabarits.
14. Dupliquer une fonctionnalité ou une règle métier déjà implémentée sans raison.
15. Masquer les erreurs avec des exceptions ignorées ou des valeurs de remplacement silencieuses.
16. Modifier plusieurs parties sans rapport avec la tâche demandée.
17. Déclarer une fonctionnalité terminée sans vérification adaptée.
18. Fabriquer des résultats de tests, des captures, des données ou des preuves d'exécution.
19. Lancer une commande destructive ou difficilement réversible sans autorisation.
20. Considérer une hypothèse technique comme une exigence validée.
21. Lancer `docker compose down -v`, `docker volume rm`, `docker volume prune` ou `docker system prune --volumes` sans autorisation explicite et sauvegarde préalable.
22. Intégrer dans l'image Docker ou dans le dépôt un secret, un fichier `.env`, une base de données ou une sauvegarde.
23. Désactiver la protection CSRF, activer `DEBUG` en production ou élargir `ALLOWED_HOSTS` à `*` pour contourner un problème.
24. Modifier ou supprimer une migration déjà appliquée sur une base réelle.

En cas de risque de perte de données, de régression importante ou de modification irréversible, arrêter l'opération et demander une validation.

---

## 10. Principes de décision

En cas de choix entre plusieurs solutions, privilégier dans cet ordre :

1. La conformité aux exigences fonctionnelles.
2. La sécurité et l'intégrité des données.
3. Le respect de l'architecture définie.
4. La simplicité de mise en œuvre et de maintenance.
5. La réutilisation du code existant.
6. La facilité de test et d'évolution.
7. La limitation des dépendances et de la complexité.

Ne pas choisir une solution uniquement parce qu'elle est plus moderne ou plus populaire.

---

## 11. État des informations et documents complémentaires

Ce fichier définit le cadre général du projet. Il ne remplace pas les spécifications détaillées ni les consignes propres à chaque tâche.

Les points suivants doivent être précisés dans les documents de conception ou de réalisation lorsqu'ils seront décidés :

- arborescence définitive des dossiers, des applications Django et des modules ;
- modèle de données détaillé et relations ;
- règles de validation des champs ;
- niveaux de criticité et leurs valeurs autorisées ;
- règles de suppression et de conservation de l'historique ;
- rôles, permissions et règles d'accès ;
- choix du modèle utilisateur Django (par défaut ou personnalisé), avant la première migration ;
- protection de l'écran d'initialisation de l'administrateur dans un contexte web ;
- politique de sauvegarde et de restauration (volume Docker, emplacement des sauvegardes) ;
- versions exactes de Python, de Django et des dépendances ;
- point d'entrée de l'application et commande de démarrage du conteneur ;
- configuration Docker (`Dockerfile`, `docker-compose.yml`, volumes, port, utilisateur du conteneur) ;
- application des migrations au démarrage du conteneur ou manuellement ;
- service des fichiers statiques, HTTPS et éventuel serveur frontal ;
- fuseau horaire et langue de l'application ;
- stratégie de tests (pytest, pytest-django ou exécuteur Django).

**Consigne finale :** en cas de contradiction entre une hypothèse de l'agent et une exigence explicitement validée par l'utilisateur, l'exigence validée prévaut. L'agent doit préserver la cohérence du projet et expliquer les décisions qui ont un impact fonctionnel ou technique.
