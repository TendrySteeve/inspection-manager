# ARCHITECTURE.md — Inspection Manager

> Référence technique destinée aux agents IA et aux développeurs. Ce document définit l'architecture cible à respecter pendant la conception, le développement, les tests, le déploiement et la maintenance.
>
> **Documents complémentaires :**
> - `README.md` décrit le besoin, le périmètre et les technologies envisagées.
> - `AGENT.md` définit les consignes générales, les conventions et les comportements attendus des agents.
> - `TASK.md` organise les travaux en sprints et décrit les critères d'acceptation.
>
> En cas de contradiction, ne pas inventer une décision technique ou métier. Signaler la contradiction et demander une clarification si elle affecte le comportement ou la structure du logiciel.

---

## 1. Objectifs architecturaux

L'application est une application web full stack de gestion des inspections de machines industrielles, développée avec Django et exécutée dans un conteneur Docker. Son architecture doit :

- séparer clairement l'interface, les règles métier, les services applicatifs et la persistance ;
- rester simple et adaptée à une application web de faible volumétrie utilisant SQLite (accès concurrents limités) ;
- faciliter les tests sans passer par un navigateur ;
- limiter le couplage entre les modules ;
- permettre de faire évoluer les fonctionnalités sans réécrire les autres couches ;
- centraliser les règles métier et éviter leur duplication ;
- préserver l'intégrité des données persistées dans le volume Docker.

L'architecture retenue est une **architecture en couches**, organisée autour de modules fonctionnels (applications Django). Elle s'appuie sur les mécanismes adaptés aux technologies utilisées : Django pour les vues, gabarits, formulaires, authentification et migrations, l'ORM Django pour la persistance, Matplotlib pour les graphiques, OpenPyXL pour les fichiers Excel, Docker et Docker Compose pour l'exécution et le déploiement.

Il ne s'agit pas d'une architecture microservices : l'application est un monolithe Django, exécuté dans un seul service conteneurisé. Docker Compose ne doit pas être utilisé pour découper artificiellement l'application. Les pages sont rendues côté serveur : ne pas ajouter d'API REST séparée ni de front-end JavaScript découplé sans demande explicite.

## 2. Technologies et responsabilités

| Technologie | Responsabilité architecturale | Règle d'utilisation |
|---|---|---|
| Python | Langage principal | Logique applicative et métier |
| Django | Framework web | Routage des URL, vues, gabarits, formulaires, authentification, sessions, migrations |
| SQLite | Stockage | Persistance dans un fichier situé dans un volume Docker |
| Django ORM | Couche de persistance | Modèles, requêtes, transactions et migrations |
| Matplotlib | Visualisation | Construction des graphiques à partir de données préparées, rendu côté serveur |
| OpenPyXL | Export Excel | Création et mise en forme des classeurs `.xlsx` |
| Docker et Docker Compose | Conteneurisation | Image de l'application, exécution, volumes et configuration |
| Gunicorn | Serveur d'application | Exécution WSGI de Django dans le conteneur |
| pytest | Tests | Tests automatisés sur une base de test distincte |

Aucune technologie supplémentaire ne doit être introduite sans justification et validation préalable. Cela concerne notamment le service des fichiers statiques (par exemple WhiteNoise), pytest-django, un framework CSS ou JavaScript, une file de tâches asynchrones, un serveur frontal et un autre SGBD. Ne pas remplacer les technologies listées sans demande explicite.

## 3. Architecture logique en couches

Le flux principal est :

`Navigateur → URL et vue Django (avec formulaire) → Services applicatifs → Métier → Repositories → ORM Django → SQLite`

Le résultat remonte ensuite vers la vue, qui rend un gabarit ou une redirection. Les composants de visualisation et d'export sont appelés par les services applicatifs à partir de données préparées.

### 3.1. Couche Présentation — vues, gabarits et formulaires Django

**Responsabilités :**

- afficher les pages, formulaires, tableaux et graphiques ;
- recueillir les saisies et les actions de l'utilisateur ;
- effectuer les validations de saisie propres aux formulaires (champ obligatoire, format évident) ;
- appeler les services applicatifs ;
- présenter les résultats, erreurs métier et confirmations (framework de messages de Django).

**Règles :**

- aucune requête ORM complexe ni SQL dans une vue, un formulaire ou un gabarit ;
- aucune règle métier complexe dans les vues, formulaires ou gabarits ;
- les vues restent courtes et délèguent le travail aux services ;
- les gabarits ne calculent pas les statistiques métier et ne déclenchent pas de requêtes supplémentaires (problème « N+1 ») ;
- toute action qui modifie des données utilise `POST` avec protection CSRF, jamais `GET` ;
- après un `POST` réussi, rediriger vers une page de consultation (Post/Redirect/Get) ;
- toute suppression demande une confirmation ;
- toutes les vues non publiques sont protégées par authentification ;
- les données saisies par l'utilisateur ne sont jamais rendues sans l'échappement automatique des gabarits (ne pas utiliser `|safe` ou `mark_safe` sur des données utilisateur) ;
- ne pas manipuler directement le fichier SQLite.

Pour les écrans simples, les gabarits peuvent afficher des instances de modèles fournies par les services. Pour les données calculées (statistiques, listes agrégées), les services fournissent des structures dédiées (dataclasses ou dictionnaires) afin que les gabarits ne dépendent pas des détails de requêtes.

Les filtres de l'historique sont transmis par paramètres de requête (`GET`) et validés par un formulaire de filtrage. Ce même formulaire est réutilisé par l'export Excel.

La saisie de plusieurs anomalies pour une même inspection peut s'appuyer sur les formsets Django. L'ajout et le retrait dynamiques de lignes peuvent être réalisés avec un JavaScript minimal, sans bibliothèque supplémentaire.

### 3.2. Couche applicative — Services

**Responsabilités :**

- exposer les opérations utilisées par les vues ;
- orchestrer les cas d'utilisation (créer une branche, enregistrer une inspection, rechercher dans l'historique, préparer un export) ;
- coordonner les repositories et les composants spécialisés ;
- gérer les frontières transactionnelles ;
- transformer les résultats en données adaptées à la présentation.

**Règles :**

- un service représente un domaine fonctionnel ou un cas d'utilisation cohérent ;
- les services ne manipulent pas les objets HTTP (`HttpRequest`, `HttpResponse`) et ne construisent pas de gabarits ;
- ils ne doivent pas exécuter eux-mêmes des requêtes dispersées si un repository est prévu ;
- ils ne doivent pas devenir des classes fourre-tout ;
- ils doivent être testables sans client HTTP ;
- les exceptions techniques doivent être traduites en erreurs applicatives compréhensibles lorsque nécessaire.

Exemples de responsabilités : `AuthService`, `BrancheService`, `MachineService`, `InspectionService`, `HistoriqueService`, `DashboardService` et `ExportService`. Ces noms sont des exemples d'organisation, à adapter à l'arborescence réelle et sans créer de modules inutiles.

### 3.3. Couche métier — règles et modèles

**Responsabilités :**

- représenter les concepts métier : utilisateur, branche, machine, inspection et anomalie ;
- porter les règles et invariants métier ;
- définir les validations qui ne dépendent ni des vues ni des formulaires ;
- exprimer les relations et comportements propres au domaine.

**Règles :**

- les règles métier sont écrites dans des fonctions ou classes simples (par exemple `rules.py` dans chaque application), sans importer `django.http`, `django.shortcuts`, `django.template` ni `django.forms` ;
- les modèles Django portent le schéma et les contraintes d'intégrité (clés étrangères, unicité, contraintes de validation) ;
- ne pas dupliquer une règle métier dans plusieurs services, formulaires ou vues ;
- ne pas inventer les champs, statuts, seuils ou valeurs autorisées qui ne sont pas spécifiés.

Si le projet choisit de faire porter certaines validations par les modèles (par exemple `clean()`), documenter cette décision et éviter les dépendances vers l'interface. Les règles métier doivent rester accessibles et testables sans client HTTP.

### 3.4. Couche d'accès aux données — Repositories

**Responsabilités :**

- encapsuler les requêtes de l'ORM Django ;
- créer, lire, modifier et supprimer les données selon les besoins ;
- gérer les relations et les chargements nécessaires ;
- fournir aux services des résultats cohérents ;
- éviter que les détails de l'ORM se propagent dans les vues et les gabarits.

**Règles :**

- utiliser l'ORM Django pour tout accès à SQLite ;
- ne pas construire de requêtes par concaténation de saisies utilisateur ; en cas de SQL brut indispensable, utiliser des requêtes paramétrées ;
- garder les requêtes dans les repositories ou dans un composant de persistance clairement identifié ;
- éviter les requêtes redondantes et les chargements relationnels non maîtrisés (`select_related`, `prefetch_related`, agrégations) ;
- éviter les doublons d'inspections causés par les jointures avec les anomalies (par exemple avec des sous-requêtes `Exists` ou `distinct()`) ;
- ne pas placer de règles d'affichage dans les repositories ;
- ne pas valider ici les règles métier qui relèvent des services ou du métier.

### 3.5. Infrastructure et configuration

Cette partie regroupe les éléments techniques transversaux :

- paramètres Django (`config/settings.py`), lus depuis les variables d'environnement ;
- configuration de la base SQLite et chemin du fichier de base ;
- mécanisme d'évolution du schéma (migrations Django) ;
- journalisation ;
- gestion des fichiers statiques ;
- point d'entrée WSGI (`config/wsgi.py`) et configuration de Gunicorn.

La configuration ne doit pas être dispersée dans les vues ou les services. Aucun secret ne doit figurer dans le code ou dans l'image : la configuration est fournie par variables d'environnement. Les chemins doivent être déterminés de façon compatible avec le lancement local et avec l'exécution dans le conteneur.

### 3.6. Adaptateurs de sortie — Graphiques et Excel

**Matplotlib :**

- recevoir des données déjà calculées et structurées ;
- se concentrer sur la représentation graphique ;
- ne pas contenir de requêtes ni redéfinir les règles de calcul métier ;
- utiliser le backend non interactif `Agg` et l'API orientée objet (`Figure`) plutôt que l'état global de `pyplot`, car le serveur peut traiter plusieurs requêtes en parallèle ;
- produire l'image en mémoire (PNG ou SVG) renvoyée par une vue protégée par authentification ;
- prévoir un répertoire de configuration Matplotlib accessible en écriture pour l'utilisateur du conteneur.

**OpenPyXL :**

- recevoir les données et colonnes à exporter ;
- gérer la création du classeur, les feuilles, les formats, filtres et largeurs ;
- ne pas refaire une recherche différente de celle utilisée par l'historique ;
- générer le classeur en mémoire et le renvoyer en téléchargement ; ne pas écrire de fichier sur le serveur.

L'export filtré doit utiliser les mêmes critères et la même logique de recherche que l'écran d'historique.

## 4. Organisation fonctionnelle des modules

Le code doit être organisé par responsabilité et, autant que possible, par domaine fonctionnel. Chaque domaine correspond à une application Django. Les domaines principaux sont :

- **Authentification** : initialisation du compte administrateur et connexion ;
- **Branches** : gestion des branches ;
- **Machines** : gestion des équipements et rattachement à une branche ;
- **Inspections** : enregistrement et consultation d'une inspection ;
- **Anomalies** : anomalies associées à une inspection et niveau de criticité ;
- **Historique** : recherche, filtres, détail et navigation ;
- **Tableau de bord** : indicateurs et graphiques ;
- **Exportation** : génération des classeurs Excel.

Une inspection peut être associée à plusieurs anomalies. Le modèle et les écrans doivent respecter cette cardinalité, conformément au backlog.

Ne pas créer une application Django distincte pour chaque petit fichier sans raison. Le découpage doit rester compréhensible et proportionné à la taille du projet. Par exemple, les anomalies et l'historique peuvent être regroupés avec les inspections.

## 5. Structure de dossiers cible

La structure ci-dessous est une **proposition de référence**. Avant de créer ou déplacer des fichiers, l'agent doit examiner le dépôt et s'aligner sur son état réel. Il ne doit pas écraser ou réorganiser une structure existante sans nécessité et validation.

```text
inspection-manager/
├── README.md
├── AGENT.md
├── ARCHITECTURE.md
├── TASK.md
├── CONTRIBUTING.md
├── requirements.txt
├── .gitignore
├── .dockerignore
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── manage.py
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   ├── __init__.py
│   ├── core/
│   ├── accounts/
│   ├── branches/
│   ├── machines/
│   ├── inspections/
│   ├── dashboard/
│   └── exports/
├── integrations/
│   ├── charts/
│   └── excel/
├── templates/
│   └── base.html
├── static/
├── tests/
├── scripts/
└── docker/
```

Structure interne d'une application Django du projet :

```text
apps/<domaine>/
├── __init__.py
├── models.py
├── migrations/
├── rules.py
├── repositories.py
├── services.py
├── forms.py
├── views.py
├── urls.py
├── templates/<domaine>/
└── tests/
```

### 5.1. Règles de placement

- `manage.py` : point d'entrée Django en développement ; il ne contient pas de logique métier.
- `config/` : projet Django (paramètres, routage principal, point d'entrée WSGI).
- `apps/<domaine>/models.py` et `migrations/` : modèles Django et évolution du schéma.
- `apps/<domaine>/rules.py` : règles métier indépendantes de l'interface.
- `apps/<domaine>/repositories.py` : requêtes ORM du domaine.
- `apps/<domaine>/services.py` : services applicatifs.
- `apps/<domaine>/forms.py`, `views.py`, `urls.py` et `templates/` : couche de présentation du domaine.
- `apps/core/` : éléments réellement partagés (exceptions métier, utilitaires). Ne pas en faire un dossier fourre-tout.
- `integrations/charts/` : intégration Matplotlib.
- `integrations/excel/` : génération des fichiers Excel avec OpenPyXL.
- `templates/` et `static/` : gabarit de base et ressources communes.
- `tests/` : tests transverses (parcours complets, conteneur). Les tests propres à un domaine se trouvent dans `apps/<domaine>/tests/`.
- `scripts/` : scripts utilitaires (sauvegarde et restauration).
- `Dockerfile`, `docker-compose.yml`, `.dockerignore`, `.env.example` et `docker/` : conteneurisation et configuration du déploiement.

Ne pas créer à l'avance tous ces dossiers s'ils ne sont pas nécessaires au sprint en cours.

## 6. Sens des dépendances

Les dépendances doivent aller de l'extérieur vers l'intérieur :

- les vues peuvent appeler les services applicatifs ;
- les services applicatifs peuvent utiliser les règles métier et les repositories ;
- les repositories utilisent les modèles et l'ORM ;
- les règles métier ne dépendent ni de Django (web, gabarits, formulaires), ni de Matplotlib, ni d'OpenPyXL.

Interdictions :

- les règles métier ne doivent jamais importer les vues, formulaires ou gabarits ;
- les règles métier ne doivent jamais importer `django.http`, `django.shortcuts` ni `django.forms` ;
- les vues et gabarits ne doivent jamais exécuter de requêtes ORM complexes ;
- les repositories ne doivent jamais importer les vues ou formulaires ;
- les composants Excel et graphiques ne doivent pas accéder directement à la base de données ;
- une application Django ne doit pas importer les vues d'une autre application ;
- éviter les imports circulaires, y compris entre applications Django.

Les dépendances entre applications passent par les services. Éviter les singletons globaux cachés et les accès à des variables globales mutables.

## 7. Architecture de la persistance avec l'ORM Django et SQLite

### 7.1. Modèles et relations

Les modèles Django doivent représenter les données persistées et leurs relations. Les concepts fonctionnels principaux identifiés sont :

- utilisateur ;
- branche ;
- machine ;
- inspection ;
- anomalie.

La relation entre inspection et anomalie doit autoriser plusieurs anomalies pour une même inspection.

La structure exacte des champs, les contraintes d'unicité, les valeurs de criticité et les règles de suppression doivent être déterminées à partir des spécifications validées. Ne pas inventer ces éléments. Le modèle utilisateur (modèle Django par défaut ou modèle personnalisé) doit être choisi avant la première migration, car il est difficile à changer ensuite.

### 7.2. Connexions et accès à la base

- laisser Django gérer les connexions à la base ;
- centraliser la configuration SQLite dans les paramètres Django ;
- fournir le chemin du fichier de base par la configuration, vers un emplacement du volume de données ;
- ne pas ouvrir de connexion SQLite parallèle en dehors de Django, sauf pour le script de sauvegarde et de restauration ;
- définir clairement qui est responsable des transactions : les services ;
- limiter le nombre de processus de travail du serveur d'application et vérifier le comportement en cas de verrouillage de la base, car SQLite n'accepte qu'une écriture à la fois.

### 7.3. Transactions

Une opération qui modifie plusieurs enregistrements liés doit être atomique. Par exemple, l'enregistrement d'une inspection et de ses anomalies doit réussir entièrement ou être annulé entièrement.

Les services applicatifs définissent les frontières transactionnelles avec `transaction.atomic`. Les repositories exécutent les opérations de persistance sans masquer les erreurs nécessaires au rollback.

### 7.4. Évolution du schéma

Toute modification du schéma passe par une migration Django et doit prendre en compte la base déjà créée dans le volume :

- générer les migrations avec `makemigrations`, les relire puis les appliquer avec `migrate` ;
- versionner les migrations dans le dépôt ;
- ne jamais modifier ni supprimer une migration déjà appliquée sur une base réelle ;
- ne pas supprimer ou recréer automatiquement la base au démarrage ;
- ne pas utiliser une initialisation destructive pour corriger une erreur de schéma ;
- sauvegarder la base avant d'appliquer une migration sur des données réelles ;
- prévoir des migrations de données lorsque l'évolution l'exige ;
- tester la mise à niveau sur une copie de base.

L'application des migrations au démarrage du conteneur ou par une commande manuelle est une décision à valider. Elle ne doit pas être automatisée tant qu'une migration destructive est possible sans sauvegarde.

## 8. Cycle d'exécution de l'application web

### 8.1. Démarrage

Le démarrage doit rester léger :

1. charger la configuration depuis les variables d'environnement ;
2. initialiser la journalisation ;
3. initialiser Django et l'accès aux données ;
4. exposer l'application WSGI (`config/wsgi.py`) ;
5. lancer le serveur Gunicorn dans le conteneur.

En développement local, `manage.py runserver` peut être utilisé. Il ne doit pas être utilisé en production. La logique de démarrage ne doit pas être dispersée dans les vues.

### 8.2. Cycle d'une requête

1. Django route l'URL vers la vue concernée.
2. Le middleware applique notamment la session, la protection CSRF et l'authentification.
3. La vue valide la saisie avec un formulaire.
4. La vue appelle le service.
5. La vue rend un gabarit ou renvoie une redirection, un fichier ou une image.

Garder les vues courtes. Ne pas stocker d'état applicatif dans des variables globales du processus : le serveur peut exécuter plusieurs processus.

### 8.3. Traitements longs

Les opérations susceptibles de prendre du temps (export volumineux, calcul statistique important) s'exécutent pour l'instant dans la requête HTTP. Les rendre efficaces (agrégations par la base, chargements maîtrisés) avant d'envisager une autre approche.

Ne pas introduire de file de tâches, de tâche planifiée ni de thread dédié sans besoin démontré et validation. Ne pas partager d'objets non prévus pour la concurrence entre requêtes.

### 8.4. Tableaux et formulaires

Pour les tableaux et formulaires, séparer :

- les données reçues du service ;
- les formulaires et formsets Django qui valident la saisie ;
- les gabarits qui assurent l'affichage.

Les formulaires ne doivent pas devenir des repositories ni effectuer de requêtes dispersées. Les états vides (aucune donnée, aucun résultat de recherche) sont gérés dans les gabarits.

## 9. Règles de conception des cas d'utilisation

Chaque fonctionnalité suit autant que possible le même parcours :

1. L'utilisateur déclenche une action dans le navigateur (requête HTTP).
2. La vue récupère les valeurs saisies et les valide avec un formulaire.
3. La vue appelle une méthode de service applicatif.
4. Le service valide les règles métier et orchestre le cas d'utilisation.
5. Le service utilise les repositories nécessaires.
6. Les repositories exécutent les opérations de l'ORM.
7. Le service retourne un résultat ou une erreur applicative.
8. La vue affiche le résultat, un message d'erreur ou redirige l'utilisateur.

Les cas d'utilisation doivent être indépendants de la façon dont l'interface est affichée.

### Exemple : enregistrer une inspection

- Le formulaire recueille les informations de l'inspection et une liste d'anomalies (formset).
- `InspectionService` valide les données et les relations.
- Le service ouvre une transaction (`transaction.atomic`).
- Les repositories enregistrent l'inspection et ses anomalies.
- Si une étape échoue, la transaction est annulée.
- Le service retourne un résultat explicite.
- La vue affiche une confirmation (redirection) ou un message d'erreur.

Cet exemple décrit le flux architectural, pas les champs obligatoires ni les règles métier qui restent à confirmer dans les spécifications.

## 10. Statistiques et tableau de bord

- centraliser les calculs statistiques dans les services applicatifs ou dans des composants métier dédiés ;
- définir précisément la signification de chaque indicateur ;
- calculer les indicateurs à partir des données persistées, sans valeurs fictives ;
- éviter de dupliquer les formules dans plusieurs vues ou gabarits ;
- fournir à Matplotlib des séries et catégories déjà préparées ;
- gérer les bases vides et les périodes sans données ;
- vérifier les cas où plusieurs anomalies sont associées à une même inspection afin d'éviter les doubles comptages involontaires.

Les définitions exactes des indicateurs doivent rester cohérentes avec les besoins fonctionnels validés.

## 11. Exportation Excel avec OpenPyXL

L'export suit le flux :

`Filtres validés (formulaire) → Service de recherche → Données cohérentes → ExportService → OpenPyXL → Réponse HTTP (.xlsx)`

Règles :

- réutiliser la même logique de recherche et de filtrage que l'historique ;
- exporter les résultats correspondant réellement aux critères choisis ;
- séparer la récupération des données de la mise en forme Excel ;
- appliquer une structure lisible et des formats cohérents ;
- générer le fichier en mémoire et le renvoyer avec le type de contenu et l'en-tête de téléchargement adaptés ;
- construire le nom du fichier côté serveur, sans reprendre de saisie utilisateur non contrôlée ;
- réserver l'export aux utilisateurs authentifiés ;
- protéger les cellules contre l'injection de formules ;
- traiter les erreurs de génération avec un message compréhensible ;
- ne jamais inclure de mots de passe ou de secrets dans un export.

## 12. Sécurité et protection des données

- ne jamais stocker les mots de passe en clair ;
- utiliser le système d'authentification de Django et ses hacheurs de mots de passe ;
- ne jamais journaliser les mots de passe ou les données sensibles d'authentification ;
- protéger les opérations d'authentification et l'initialisation du premier administrateur, y compris contre un accès réseau avant la création du compte ;
- garder activées les protections CSRF et la gestion des sessions de Django ;
- protéger toutes les vues non publiques par authentification ;
- valider les données avant leur persistance ;
- utiliser l'ORM et les requêtes paramétrées plutôt que construire des requêtes à partir de chaînes utilisateur ;
- ne pas exposer de trace technique détaillée dans les messages destinés aux utilisateurs ;
- désactiver `DEBUG` hors développement et renseigner explicitement `ALLOWED_HOSTS` et, si nécessaire, `CSRF_TRUSTED_ORIGINS` ;
- activer les cookies sécurisés et les en-têtes de sécurité lorsque l'application est servie en HTTPS ; la mise en place de HTTPS dépend du déploiement et doit être définie avec l'utilisateur ;
- conserver la base et les sauvegardes dans le volume de données, jamais dans l'image ;
- ne pas supprimer les données utilisateur lors d'une mise à jour, d'une reconstruction de l'image ou d'un redémarrage ;
- exécuter le conteneur avec un utilisateur non administrateur ;
- ne pas intégrer de secret, mot de passe ou chemin personnel dans le code source, le `Dockerfile`, `docker-compose.yml` ou l'image.

Le fait que l'application soit déployée dans un environnement interne ne dispense pas de protéger les identifiants et les données.

## 13. Gestion des erreurs et journalisation

- gérer explicitement les erreurs attendues : validation, absence de résultat (404), accès refusé, contrainte d'intégrité, erreur de connexion à la base ou erreur de génération d'un export ;
- afficher à l'utilisateur un message compréhensible et actionnable ;
- enregistrer les détails techniques utiles dans les journaux, sans secrets ;
- envoyer les journaux vers la sortie standard du conteneur afin de les consulter avec `docker compose logs` ;
- ne jamais avaler une exception sans traitement ;
- utiliser des exceptions métier ou applicatives lorsque cela clarifie les cas d'erreur ;
- éviter les blocs `except Exception` trop larges ; s'ils sont indispensables à une frontière applicative, journaliser correctement et préserver le diagnostic ;
- fournir des pages d'erreur (404, 500) qui n'exposent pas de trace technique ; ne jamais afficher la page de débogage de Django en production.

## 14. Stratégie de tests

Les tests doivent respecter les couches et ne pas nécessiter systématiquement un navigateur.

### 14.1. Tests unitaires

Couvrir prioritairement :

- les règles métier ;
- les validations ;
- les services applicatifs ;
- les calculs statistiques ;
- la préparation des données d'export.

Ils doivent être rapides et isoler les dépendances externes lorsque cela est pertinent.

### 14.2. Tests d'intégration

Couvrir :

- les modèles Django et leurs relations ;
- les repositories ;
- les transactions ;
- les scénarios avec SQLite ;
- la création de la base et l'application des migrations, y compris la mise à niveau d'une base existante ;
- les exports Excel produits avec OpenPyXL.

Utiliser une base de test distincte. Ne jamais lancer les tests sur la base réelle de l'utilisateur.

### 14.3. Tests des vues

Tester les parcours essentiels avec le client de test de Django lorsque cela apporte une valeur réelle :

- accès refusé sans authentification ;
- affichage des pages ;
- soumission des formulaires et messages d'erreur ;
- états vides ;
- protection CSRF des actions qui modifient des données ;
- parcours de création et consultation ;
- téléchargement de l'export.

Les tests de vues ne remplacent pas les tests métier et de persistance. Un outil de test de navigateur ne doit pas être ajouté sans validation.

### 14.4. Tests du conteneur

Vérifier, lorsque la conteneurisation est en place :

- la construction de l'image ;
- le démarrage du service et l'accès à l'application ;
- l'exécution des tests dans le conteneur ;
- l'accès à la base dans le volume ;
- la persistance des données après arrêt, redémarrage et reconstruction de l'image.

## 15. Conteneurisation avec Docker

L'application est distribuée sous forme d'image Docker, exécutée avec Docker Compose.

Règles :

- garder la configuration Docker séparée du code métier ;
- construire l'image à partir d'une image Python dont la version correspond à la version de Python validée par le projet, sans étiquette flottante imprécise ;
- installer les dépendances à partir de `requirements.txt` ;
- exécuter l'application avec un utilisateur non administrateur et avec Gunicorn ;
- ne pas inclure dans l'image la base de données, le fichier `.env`, les sauvegardes, les caches ni les données de développement (`.dockerignore`) ;
- stocker la base SQLite dans un volume nommé monté dans le conteneur, dont le chemin est fourni par la configuration ;
- vérifier que l'utilisateur du conteneur peut écrire dans le volume ;
- fournir la configuration par variables d'environnement (`.env`, modèle `.env.example` sans secret) ;
- définir comment les fichiers statiques sont collectés et servis ;
- fournir un répertoire accessible en écriture pour la configuration de Matplotlib ;
- ne pas ajouter de service supplémentaire (base, cache, serveur frontal) dans Docker Compose sans validation ;
- ne jamais supprimer les volumes (`docker compose down -v`, `docker volume rm`, `docker volume prune`, `docker system prune --volumes`) sans autorisation explicite et sauvegarde préalable ;
- vérifier le démarrage, l'accès à la base, les graphiques, les exports et la persistance dans le conteneur.

Le développement est réalisé sous Ubuntu avec Docker. Une intégration continue GitHub Actions sur un runner Linux (`ubuntu-latest`) peut exécuter les tests et construire l'image, conformément au backlog. La publication de l'image dans un registre est à définir avec l'utilisateur. Les artefacts doivent être vérifiés avant d'être considérés comme livrables.

## 16. Conventions de code liées à l'architecture

- respecter PEP 8 ;
- utiliser `snake_case` pour les modules, fonctions, variables et noms d'applications Django ;
- utiliser `PascalCase` pour les classes, y compris les modèles ;
- préférer des noms métier explicites ;
- ajouter des annotations de types lorsque cela améliore la clarté ;
- limiter chaque classe à une responsabilité cohérente ;
- éviter les fonctions longues, les dépendances cachées et les imports circulaires ;
- ne pas créer de couche ou d'abstraction sans besoin identifié ;
- documenter les décisions architecturales non évidentes ;
- conserver les textes de l'interface en français, sauf demande contraire.

## 17. Règles impératives pour les agents IA

Avant toute tâche :

1. Lire `AGENT.md`, `ARCHITECTURE.md` et la tâche correspondante dans `TASK.md`.
2. Examiner l'arborescence et le code existants avant de proposer des modifications.
3. Identifier les couches et modules concernés.
4. Vérifier les dépendances déjà installées et les conventions existantes.
5. Présenter les éventuelles ambiguïtés qui empêchent une implémentation sûre.

Pendant le développement :

- respecter les responsabilités et le sens des dépendances ;
- limiter les modifications au périmètre de la tâche ;
- réutiliser les composants existants ;
- ne pas contourner les services ou repositories pour aller plus vite ;
- ne pas modifier le schéma de base sans migration ni stratégie de mise à niveau des données existantes ;
- ne pas ajouter de dépendance ou changer de technologie sans validation ;
- ne pas créer de fichiers ou dossiers inutiles ;
- ne pas supprimer de données, volumes, fichiers ou fonctionnalités sans autorisation.

Avant de terminer :

1. exécuter les tests pertinents ;
2. vérifier les critères d'acceptation de la tâche ;
3. contrôler les imports et les dépendances entre couches ;
4. vérifier que les pages et les formulaires répondent correctement, y compris dans le conteneur lorsque la tâche l'exige ;
5. mettre à jour la documentation si l'architecture ou le comportement a changé ;
6. ne cocher dans `TASK.md` que les éléments réellement vérifiés.

## 18. Comportements architecturaux interdits

Un agent ne doit jamais :

- placer des requêtes SQL ou des requêtes ORM complexes dans une vue, un formulaire ou un gabarit ;
- placer les règles métier dans les vues, les formulaires ou les gabarits ;
- faire importer `django.http`, `django.shortcuts` ou `django.forms` par les règles métier ;
- faire dépendre les repositories des vues ou formulaires ;
- accéder à la base directement depuis Matplotlib ou OpenPyXL ;
- modifier des données par une requête `GET` ;
- désactiver la protection CSRF, activer `DEBUG` en production ou ouvrir `ALLOWED_HOSTS` à `*` pour contourner un problème ;
- utiliser `|safe` ou `mark_safe` sur des données saisies par l'utilisateur ;
- utiliser `pyplot` et son état global dans le code de génération des graphiques côté serveur ;
- stocker un état applicatif dans des variables globales du processus ;
- dupliquer les calculs statistiques ou la logique des filtres ;
- créer une architecture microservices, une API REST séparée ou un front-end découplé sans demande explicite ;
- ajouter une nouvelle bibliothèque sans expliquer son utilité et obtenir validation ;
- réinitialiser ou supprimer la base de données, ou le volume qui la contient, pour résoudre un problème ;
- modifier ou supprimer une migration déjà appliquée sur une base réelle ;
- intégrer dans l'image Docker ou dans le dépôt un secret, un fichier `.env`, une base ou une sauvegarde ;
- ignorer une erreur de persistance ou masquer une exception ;
- déclarer une tâche terminée sans exécuter les vérifications prévues ;
- réorganiser massivement le dépôt dans le cadre d'une tâche locale sans justification et accord.

## 19. Évolution de l'architecture

L'architecture peut évoluer si une contrainte technique ou un besoin fonctionnel le justifie.

Toute évolution significative doit :

1. décrire le problème rencontré ;
2. présenter la solution envisagée ;
3. préciser les modules et dépendances concernés ;
4. évaluer les conséquences sur les tests, les données et le déploiement ;
5. obtenir une validation avant une modification structurante ;
6. mettre à jour ce document après validation.

**Principe directeur :** choisir la solution la plus simple qui respecte les responsabilités, les technologies et les besoins du projet. Ne pas ajouter de complexité architecturale uniquement pour appliquer un modèle théorique.
