# ARCHITECTURE.md --- Inspection Manager

> Référence technique destinée aux agents IA et aux développeurs. Ce
> document définit l'architecture cible à respecter pendant la
> conception, le développement, les tests et la maintenance.
>
> **Documents complémentaires :** - `README.md` décrit le besoin, le
> périmètre et les technologies envisagées. - `AGENT.md` définit les
> consignes générales, les conventions et les comportements attendus des
> agents. - `TASK.md` organise les travaux en sprints et décrit les
> critères d'acceptation.
>
> En cas de contradiction, ne pas inventer une décision technique ou
> métier. Signaler la contradiction et demander une clarification si
> elle affecte le comportement ou la structure du logiciel.

------------------------------------------------------------------------

## 1. Objectifs architecturaux

L'application est un logiciel Desktop local de gestion des inspections
de machines industrielles. Son architecture doit :

-   séparer clairement l'interface, les règles métier, les services
    applicatifs et la persistance ;
-   rester simple et adaptée à une application monoposte utilisant
    SQLite ;
-   faciliter les tests sans démarrer l'interface graphique ;
-   limiter le couplage entre les modules ;
-   permettre de faire évoluer les fonctionnalités sans réécrire les
    autres couches ;
-   centraliser les règles métier et éviter leur duplication ;
-   préserver l'intégrité des données locales.

L'architecture retenue est une **architecture en couches**, organisée
autour de modules fonctionnels. Elle s'appuie sur les mécanismes adaptés
aux technologies utilisées : PyQt6 pour l'interface et son modèle
Model/View, SQLAlchemy pour la persistance, Matplotlib pour les
graphiques, OpenPyXL pour les fichiers Excel et PyInstaller pour la
distribution.

Il ne s'agit pas d'une architecture microservices : l'application est un
seul programme Desktop et ne doit pas être artificiellement découpée en
services réseau.

## 2. Technologies et responsabilités

  -----------------------------------------------------------------------
  Technologie             Responsabilité          Règle d'utilisation
                          architecturale          
  ----------------------- ----------------------- -----------------------
  Python                  Langage principal       Logique applicative et
                                                  métier

  PyQt6                   Interface Desktop       Fenêtres, widgets,
                                                  signaux/slots et
                                                  modèles de présentation

  SQLite                  Stockage local          Persistance des données
                                                  dans un fichier local

  SQLAlchemy              Couche de persistance   Modèles ORM, requêtes,
                                                  sessions et
                                                  transactions

  Matplotlib              Visualisation           Construction des
                                                  graphiques à partir de
                                                  données préparées

  OpenPyXL                Export Excel            Création et mise en
                                                  forme des classeurs
                                                  `.xlsx`

  PyInstaller             Packaging               Construction de
                                                  l'exécutable
                                                  distribuable
  -----------------------------------------------------------------------

Aucune technologie supplémentaire ne doit être introduite sans
justification et validation préalable. Ne pas remplacer les technologies
listées sans demande explicite.

## 3. Architecture logique en couches

Le flux principal est :

`Interface PyQt6 → Services applicatifs → Métier → Repositories → SQLAlchemy → SQLite`

Les résultats remontent ensuite vers l'interface. Les composants de
visualisation et d'export sont appelés par les services applicatifs à
partir de données préparées.

### 3.1. Couche Présentation --- PyQt6

**Responsabilités :** - afficher les fenêtres, pages, formulaires,
tableaux, boîtes de dialogue et graphiques ; - recueillir les actions et
les saisies de l'utilisateur ; - effectuer les validations purement
visuelles ou immédiates (champ vide, format de saisie évident) ; -
appeler les services applicatifs ; - présenter les résultats, erreurs
métier et confirmations.

**Règles :** - aucune requête SQL ou utilisation directe de session
SQLAlchemy dans un widget ; - aucune règle métier complexe dans les
fenêtres, widgets ou slots ; - ne pas manipuler directement les fichiers
SQLite ; - les widgets ne doivent pas calculer eux-mêmes les
statistiques métier ; - les traitements longs ne doivent pas bloquer la
boucle d'événements Qt ; - connecter les signaux Qt à des méthodes
courtes qui délèguent le travail aux services.

Pour les tableaux, privilégier le mécanisme **Qt Model/View**
(`QAbstractTableModel` ou une classe dérivée adaptée) lorsque les
données nécessitent tri, rafraîchissement ou affichage structuré. Éviter
de construire toute la logique de données dans un `QTableWidget` lorsque
le besoin relève d'un véritable modèle de données.

Les vues doivent recevoir des données prêtes à afficher, idéalement sous
forme d'objets de transfert simples ou de structures clairement
définies. Elles ne doivent pas dépendre des détails internes des modèles
ORM.

### 3.2. Couche applicative --- Services

**Responsabilités :** - exposer les opérations utilisées par l'interface
; - orchestrer les cas d'utilisation (créer une branche, enregistrer une
inspection, rechercher dans l'historique, préparer un export) ; -
coordonner les repositories et les composants spécialisés ; - gérer les
frontières transactionnelles ; - transformer les résultats en données
adaptées à la présentation.

**Règles :** - un service représente un domaine fonctionnel ou un cas
d'utilisation cohérent ; - les services ne doivent pas contenir de code
de construction de widgets ; - ils ne doivent pas exécuter eux-mêmes des
requêtes SQL dispersées si un repository est prévu ; - ils ne doivent
pas devenir des classes fourre-tout ; - ils doivent être testables sans
lancer l'application PyQt ; - les exceptions techniques doivent être
traduites en erreurs applicatives compréhensibles lorsque nécessaire.

Exemples de responsabilités : `AuthService`, `BrancheService`,
`MachineService`, `InspectionService`, `HistoriqueService`,
`DashboardService` et `ExportService`. Ces noms sont des exemples
d'organisation, à adapter à l'arborescence réelle et sans créer de
modules inutiles.

### 3.3. Couche métier --- Domain

**Responsabilités :** - représenter les concepts métier : utilisateur,
branche, machine, inspection et anomalie ; - porter les règles et
invariants métier ; - définir les validations qui ne dépendent ni de
PyQt6 ni de SQLite ; - exprimer les relations et comportements propres
au domaine.

**Règles :** - ne pas importer PyQt6 dans le domaine ; - ne pas dépendre
des widgets ou de l'interface ; - éviter de faire dépendre les règles
métier de SQLAlchemy lorsque des objets métier simples suffisent ; - ne
pas dupliquer une règle métier dans plusieurs services ou vues ; - ne
pas inventer les champs, statuts, seuils ou valeurs autorisées qui ne
sont pas spécifiés.

Les modèles ORM peuvent représenter les données persistées, mais les
règles métier doivent rester accessibles et testables sans dépendre de
la présentation. Si le projet choisit de faire porter certaines
validations par les entités ORM, documenter cette décision et éviter les
dépendances vers l'interface.

### 3.4. Couche d'accès aux données --- Repositories

**Responsabilités :** - encapsuler les requêtes SQLAlchemy ; - créer,
lire, modifier et supprimer les données selon les besoins ; - gérer les
relations et les chargements nécessaires ; - fournir aux services des
résultats cohérents ; - éviter que les détails SQLAlchemy se propagent
dans l'interface.

**Règles :** - utiliser SQLAlchemy pour tout accès à SQLite ; - ne pas
construire de requêtes par concaténation de saisies utilisateur ; -
garder les requêtes dans les repositories ou dans un composant de
persistance clairement identifié ; - éviter les requêtes redondantes et
les chargements relationnels non maîtrisés ; - ne pas placer de règles
d'affichage dans les repositories ; - ne pas valider ici les règles
métier qui relèvent des services ou du domaine.

### 3.5. Infrastructure et configuration

Cette partie regroupe les éléments techniques transversaux :

-   création et configuration du moteur SQLAlchemy ;
-   gestion de la fabrique de sessions ;
-   initialisation de la base et mécanisme d'évolution du schéma ;
-   chemins de stockage et configuration de l'application ;
-   journalisation ;
-   gestion des ressources nécessaires au fonctionnement et au
    packaging.

La configuration ne doit pas être dispersée dans les fenêtres ou les
services. Les chemins doivent être déterminés de façon compatible avec
le lancement depuis les sources et avec l'application empaquetée.

### 3.6. Adaptateurs de sortie --- Graphiques et Excel

**Matplotlib :** - recevoir des données déjà calculées et structurées
; - se concentrer sur la représentation graphique ; - ne pas contenir
les requêtes SQL ni redéfinir les règles de calcul métier.

**OpenPyXL :** - recevoir les données et colonnes à exporter ; - gérer
la création du classeur, les feuilles, les formats, filtres et largeurs
; - ne pas refaire une recherche différente de celle utilisée par
l'historique ; - ne pas accéder directement aux widgets pour récupérer
les données.

L'export filtré doit utiliser les mêmes critères et la même logique de
recherche que l'écran d'historique.

## 4. Organisation fonctionnelle des modules

Le code doit être organisé par responsabilité et, autant que possible,
par domaine fonctionnel. Les domaines principaux sont :

-   **Authentification** : initialisation du compte administrateur et
    connexion ;
-   **Branches** : gestion des branches ;
-   **Machines** : gestion des équipements et rattachement à une branche
    ;
-   **Inspections** : enregistrement et consultation d'une inspection ;
-   **Anomalies** : anomalies associées à une inspection et niveau de
    criticité ;
-   **Historique** : recherche, filtres, détail et navigation ;
-   **Tableau de bord** : indicateurs et graphiques ;
-   **Exportation** : génération des classeurs Excel.

Une inspection peut être associée à plusieurs anomalies. Le modèle et
les écrans doivent respecter cette cardinalité, conformément au backlog.

Ne pas créer un module distinct pour chaque petit fichier sans raison.
Le découpage doit rester compréhensible et proportionné à la taille du
projet.

## 5. Structure de dossiers cible

La structure ci-dessous est une **proposition de référence**. Avant de
créer ou déplacer des fichiers, l'agent doit examiner le dépôt et
s'aligner sur son état réel. Il ne doit pas écraser ou réorganiser une
structure existante sans nécessité et validation.

``` text
inspection-manager/
├── README.md
├── AGENT.md
├── ARCHITECTURE.md
├── TASK.md
├── requirements.txt
├── .gitignore
├── main.py
├── app/
│   ├── __init__.py
│   ├── bootstrap.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   ├── enums/
│   │   └── exceptions/
│   ├── application/
│   │   ├── __init__.py
│   │   ├── services/
│   │   └── dto/
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── session.py
│   │   │   ├── models/
│   │   │   └── repositories/
│   │   ├── logging/
│   │   └── paths.py
│   ├── presentation/
│   │   ├── __init__.py
│   │   ├── windows/
│   │   ├── views/
│   │   ├── widgets/
│   │   ├── models/
│   │   └── resources/
│   └── integrations/
│       ├── charts/
│       └── excel/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── ui/
├── scripts/
└── packaging/
```

### 5.1. Règles de placement

-   `main.py` : point d'entrée minimal ; il démarre l'application via le
    bootstrap.
-   `app/bootstrap.py` : construit et relie les dépendances principales,
    initialise les ressources et démarre l'interface.
-   `app/domain/` : concepts et règles métier indépendants de
    l'interface et de la base.
-   `app/application/` : services applicatifs et objets de transfert.
-   `app/infrastructure/database/` : configuration SQLAlchemy, modèles
    ORM, sessions et repositories.
-   `app/presentation/` : fenêtres, vues, widgets et modèles Qt.
-   `app/integrations/charts/` : intégration Matplotlib.
-   `app/integrations/excel/` : génération des fichiers Excel avec
    OpenPyXL.
-   `tests/` : tests unitaires, d'intégration et tests d'interface si
    nécessaires.
-   `packaging/` : fichiers et ressources spécifiques à la construction
    de l'application.

Ne pas créer à l'avance tous ces dossiers s'ils ne sont pas nécessaires
au sprint en cours.

## 6. Sens des dépendances

Les dépendances doivent aller de l'extérieur vers l'intérieur :

-   la présentation peut appeler les services applicatifs ;
-   les services applicatifs peuvent utiliser le domaine et les
    interfaces de persistance ;
-   l'infrastructure implémente les opérations de persistance
    nécessaires ;
-   le domaine ne dépend ni de PyQt6, ni de SQLAlchemy, ni de
    Matplotlib, ni d'OpenPyXL.

Interdictions : - `domain` ne doit jamais importer `presentation` ; -
`domain` ne doit jamais importer PyQt6 ; - les widgets ne doivent jamais
ouvrir une session SQLAlchemy ; - les repositories ne doivent jamais
importer les fenêtres ou widgets ; - les composants Excel et graphiques
ne doivent pas accéder directement à SQLite ; - éviter les imports
circulaires.

Le bootstrap est le point de composition : il instancie les dépendances
et les fournit aux composants qui en ont besoin. Éviter les singletons
globaux cachés et les accès à des variables globales mutables.

## 7. Architecture de la persistance avec SQLAlchemy et SQLite

### 7.1. Modèles et relations

Les modèles ORM doivent représenter les données persistées et leurs
relations. Les concepts fonctionnels principaux identifiés sont :

-   utilisateur ;
-   branche ;
-   machine ;
-   inspection ;
-   anomalie.

La relation entre inspection et anomalie doit autoriser plusieurs
anomalies pour une même inspection.

La structure exacte des champs, les contraintes d'unicité, les valeurs
de criticité et les règles de suppression doivent être déterminées à
partir des spécifications validées. Ne pas inventer ces éléments.

### 7.2. Moteur et sessions

-   créer un moteur SQLAlchemy centralisé ;
-   centraliser la configuration SQLite ;
-   utiliser une fabrique de sessions ;
-   ouvrir une session pour une unité de travail définie ;
-   fermer systématiquement la session, y compris en cas d'exception ;
-   ne pas partager une même session entre plusieurs fenêtres ou
    opérations concurrentes ;
-   ne pas conserver une session ouverte pendant toute la durée de vie
    de l'application ;
-   définir clairement qui est responsable du commit et du rollback.

### 7.3. Transactions

Une opération qui modifie plusieurs enregistrements liés doit être
atomique. Par exemple, l'enregistrement d'une inspection et de ses
anomalies doit réussir entièrement ou être annulé entièrement.

Les services applicatifs définissent les frontières transactionnelles.
Les repositories exécutent les opérations de persistance sans masquer
les erreurs nécessaires au rollback.

### 7.4. Évolution du schéma

Toute modification du schéma doit prendre en compte les bases locales
déjà créées :

-   ne pas supprimer ou recréer automatiquement la base au démarrage ;
-   ne pas utiliser une initialisation destructive pour corriger une
    erreur de schéma ;
-   prévoir une stratégie de migration ou de mise à niveau ;
-   sauvegarder ou préserver les données avant toute opération
    potentiellement destructive ;
-   documenter les changements de schéma et tester la mise à niveau.

Le mécanisme de migration à retenir doit être vérifié dans le dépôt et
validé avant son introduction.

## 8. Interface PyQt6 et cycle d'exécution

### 8.1. Point d'entrée

Le point d'entrée doit rester léger : 1. charger la configuration ; 2.
initialiser la journalisation et les ressources ; 3. initialiser l'accès
aux données ; 4. construire les dépendances ; 5. créer l'application Qt
et la fenêtre principale ; 6. lancer la boucle d'événements.

La logique de démarrage ne doit pas être dispersée dans les widgets.

### 8.2. Signaux et slots

-   utiliser les signaux et slots Qt pour communiquer les actions de
    l'utilisateur ;
-   connecter les signaux lors de l'initialisation des composants ;
-   éviter les connexions dupliquées lors des rafraîchissements ;
-   déconnecter ou libérer proprement les ressources lorsque nécessaire
    ;
-   garder les slots courts et déléguer les traitements aux services.

### 8.3. Traitements longs

Les opérations susceptibles de prendre du temps (exports volumineux,
calculs importants ou traitements de fichiers) ne doivent pas bloquer
l'interface.

Utiliser les mécanismes de concurrence compatibles avec Qt, par exemple
`QThread` ou `QThreadPool`, uniquement lorsque cela est nécessaire.
Respecter les règles Qt : les widgets sont manipulés depuis le thread
principal. Ne pas partager une session SQLAlchemy entre threads ; chaque
opération de travail doit disposer de sa propre session.

Ne pas introduire de concurrence pour de simples opérations rapides sur
une base locale.

### 8.4. Modèles de tableaux

Pour les tableaux, séparer : - les données reçues du service ; - le
modèle Qt chargé de les exposer à la vue ; - la vue qui assure
l'affichage et les interactions.

Le modèle Qt ne doit pas devenir un repository et ne doit pas effectuer
de requêtes SQL.

## 9. Règles de conception des cas d'utilisation

Chaque fonctionnalité suit autant que possible le même parcours :

1.  L'utilisateur déclenche une action dans la vue.
2.  La vue récupère les valeurs saisies et effectue les contrôles
    immédiats.
3.  La vue appelle une méthode de service applicatif.
4.  Le service valide les règles métier et orchestre le cas
    d'utilisation.
5.  Le service utilise les repositories nécessaires.
6.  Les repositories exécutent les opérations SQLAlchemy.
7.  Le service retourne un résultat ou une erreur applicative.
8.  La vue met à jour l'affichage et informe l'utilisateur.

Les cas d'utilisation doivent être indépendants de la façon dont
l'interface est affichée.

### Exemple : enregistrer une inspection

-   Le formulaire recueille les informations de l'inspection et une
    liste d'anomalies.
-   `InspectionService` valide les données et les relations.
-   Le service ouvre ou utilise une unité de travail transactionnelle.
-   Les repositories enregistrent l'inspection et ses anomalies.
-   Si une étape échoue, la transaction est annulée.
-   Le service retourne un résultat explicite.
-   L'interface affiche une confirmation ou un message d'erreur.

Cet exemple décrit le flux architectural, pas les champs obligatoires ni
les règles métier qui restent à confirmer dans les spécifications.

## 10. Statistiques et tableau de bord

-   centraliser les calculs statistiques dans les services applicatifs
    ou dans des composants métier dédiés ;
-   définir précisément la signification de chaque indicateur ;
-   calculer les indicateurs à partir des données persistées, sans
    valeurs fictives ;
-   éviter de dupliquer les formules dans plusieurs widgets ;
-   fournir à Matplotlib des séries et catégories déjà préparées ;
-   gérer les bases vides et les périodes sans données ;
-   vérifier les cas où plusieurs anomalies sont associées à une même
    inspection afin d'éviter les doubles comptages involontaires.

Les définitions exactes des indicateurs doivent rester cohérentes avec
les besoins fonctionnels validés.

## 11. Exportation Excel avec OpenPyXL

L'export suit le flux :

`Filtres validés → Service de recherche → Données cohérentes → ExportService → OpenPyXL → Fichier .xlsx`

Règles : - réutiliser la même logique de recherche et de filtrage que
l'historique ; - exporter les résultats correspondant réellement aux
critères choisis ; - séparer la récupération des données de la mise en
forme Excel ; - appliquer une structure lisible et des formats cohérents
; - traiter les erreurs d'écriture et les problèmes de droits d'accès
; - ne pas écraser silencieusement un fichier existant ; - demander un
chemin de destination via une interface adaptée ; - ne jamais inclure de
mots de passe ou de secrets dans un export.

## 12. Sécurité et protection des données

-   ne jamais stocker les mots de passe en clair ;
-   utiliser un mécanisme de hachage dédié aux mots de passe ;
-   ne jamais journaliser les mots de passe ou les données sensibles
    d'authentification ;
-   protéger les opérations d'authentification et l'initialisation du
    premier administrateur ;
-   valider les données avant leur persistance ;
-   utiliser les paramètres SQLAlchemy plutôt que construire des
    requêtes à partir de chaînes utilisateur ;
-   ne pas exposer de trace technique détaillée dans les messages
    destinés aux utilisateurs ;
-   conserver les fichiers de base et exports dans des emplacements
    adaptés ;
-   ne pas supprimer les données utilisateur lors d'une mise à jour ou
    d'un lancement ;
-   limiter les permissions des fichiers lorsque le système le permet ;
-   ne pas intégrer de secret, mot de passe ou chemin personnel dans le
    code source.

Le fait que l'application soit locale ne dispense pas de protéger les
identifiants et les données.

## 13. Gestion des erreurs et journalisation

-   gérer explicitement les erreurs attendues : validation, absence de
    résultat, fichier inaccessible, contrainte d'intégrité ou erreur de
    connexion à la base ;
-   afficher à l'utilisateur un message compréhensible et actionnable ;
-   enregistrer les détails techniques utiles dans les journaux, sans
    secrets ;
-   ne jamais avaler une exception sans traitement ;
-   utiliser des exceptions métier ou applicatives lorsque cela clarifie
    les cas d'erreur ;
-   éviter les blocs `except Exception` trop larges ; s'ils sont
    indispensables à une frontière applicative, journaliser correctement
    et préserver le diagnostic ;
-   ne pas afficher de stack trace brute dans l'interface de production.

## 14. Stratégie de tests

Les tests doivent respecter les couches et ne pas nécessiter
systématiquement le démarrage de l'application Desktop.

### 14.1. Tests unitaires

Couvrir prioritairement : - les règles métier ; - les validations ; -
les services applicatifs ; - les calculs statistiques ; - la préparation
des données d'export.

Ils doivent être rapides et isoler les dépendances externes lorsque cela
est pertinent.

### 14.2. Tests d'intégration

Couvrir : - les modèles SQLAlchemy et leurs relations ; - les
repositories ; - les transactions ; - les scénarios avec SQLite ; - la
création et la mise à niveau de la base ; - les exports Excel produits
avec OpenPyXL.

Utiliser une base de test distincte. Ne jamais lancer les tests sur la
base réelle de l'utilisateur.

### 14.3. Tests d'interface

Tester les parcours essentiels PyQt6 lorsque cela apporte une valeur
réelle : - affichage des fenêtres ; - interactions de formulaires ; -
signaux et slots importants ; - états vides et messages d'erreur ; -
parcours de création et consultation.

Les tests d'interface ne remplacent pas les tests métier et de
persistance.

## 15. Packaging avec PyInstaller

La distribution est une application Desktop empaquetée avec PyInstaller.

Règles : - garder la configuration de packaging séparée du code métier
; - identifier explicitement les ressources nécessaires (icônes,
fichiers de configuration, traductions ou autres ressources réellement
présentes) ; - ne pas inclure de base de données personnelle ou de
données de développement dans l'exécutable ; - déterminer un emplacement
de données utilisateur adapté au système ; - vérifier le démarrage,
l'accès à la base et les exports depuis l'application empaquetée ; -
traiter les imports et ressources que PyInstaller ne détecte pas
automatiquement ; - ne pas supposer qu'un build Linux produit un
exécutable Windows.

Le build Windows doit être réalisé via GitHub Actions sur un runner
Windows (`windows-latest`), conformément au backlog. Les artefacts
doivent être vérifiés avant d'être considérés comme livrables.

## 16. Conventions de code liées à l'architecture

-   respecter PEP 8 ;
-   utiliser `snake_case` pour les modules, fonctions et variables ;
-   utiliser `PascalCase` pour les classes ;
-   préférer des noms métier explicites ;
-   ajouter des annotations de types lorsque cela améliore la clarté ;
-   limiter chaque classe à une responsabilité cohérente ;
-   éviter les fonctions longues, les dépendances cachées et les imports
    circulaires ;
-   ne pas créer de couche ou d'abstraction sans besoin identifié ;
-   documenter les décisions architecturales non évidentes ;
-   conserver les textes de l'interface en français, sauf demande
    contraire.

## 17. Règles impératives pour les agents IA

Avant toute tâche : 1. Lire `AGENT.md`, `ARCHITECTURE.md` et la tâche
correspondante dans `TASK.md`. 2. Examiner l'arborescence et le code
existants avant de proposer des modifications. 3. Identifier les couches
et modules concernés. 4. Vérifier les dépendances déjà installées et les
conventions existantes. 5. Présenter les éventuelles ambiguïtés qui
empêchent une implémentation sûre.

Pendant le développement : - respecter les responsabilités et le sens
des dépendances ; - limiter les modifications au périmètre de la tâche
; - réutiliser les composants existants ; - ne pas contourner les
services ou repositories pour aller plus vite ; - ne pas modifier le
schéma de base sans prévoir la mise à niveau des données existantes ; -
ne pas ajouter de dépendance ou changer de technologie sans validation
; - ne pas créer de fichiers ou dossiers inutiles ; - ne pas supprimer
de données, fichiers ou fonctionnalités sans autorisation.

Avant de terminer : 1. exécuter les tests pertinents ; 2. vérifier les
critères d'acceptation de la tâche ; 3. contrôler les imports et les
dépendances entre couches ; 4. vérifier que l'interface reste réactive ;
5. mettre à jour la documentation si l'architecture ou le comportement a
changé ; 6. ne cocher dans `TASK.md` que les éléments réellement
vérifiés.

## 18. Comportements architecturaux interdits

Un agent ne doit jamais :

-   placer des requêtes SQL dans une fenêtre, un widget ou un modèle Qt
    ;
-   placer les règles métier dans les slots ou les widgets ;
-   faire importer PyQt6 par le domaine ;
-   faire dépendre les repositories de l'interface ;
-   accéder à SQLite directement depuis Matplotlib ou OpenPyXL ;
-   partager une session SQLAlchemy entre threads ;
-   lancer des traitements longs sur le thread principal de l'interface
    ;
-   dupliquer les calculs statistiques ou la logique des filtres ;
-   créer une architecture microservices ou ajouter une API réseau sans
    demande explicite ;
-   ajouter une nouvelle bibliothèque sans expliquer son utilité et
    obtenir validation ;
-   réinitialiser ou supprimer la base de données pour résoudre un
    problème ;
-   ignorer une erreur de persistance ou masquer une exception ;
-   déclarer une tâche terminée sans exécuter les vérifications prévues
    ;
-   réorganiser massivement le dépôt dans le cadre d'une tâche locale
    sans justification et accord.

## 19. Évolution de l'architecture

L'architecture peut évoluer si une contrainte technique ou un besoin
fonctionnel le justifie.

Toute évolution significative doit : 1. décrire le problème rencontré ;
2. présenter la solution envisagée ; 3. préciser les modules et
dépendances concernés ; 4. évaluer les conséquences sur les tests, les
données et le packaging ; 5. obtenir une validation avant une
modification structurante ; 6. mettre à jour ce document après
validation.

**Principe directeur :** choisir la solution la plus simple qui respecte
les responsabilités, les technologies et les besoins du projet. Ne pas
ajouter de complexité architecturale uniquement pour appliquer un modèle
théorique.
