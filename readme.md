### 1) Objectif :

MasterLib est un dépôt global fournissant un châssis logiciel unifié pour les applications Poparnassus.

Il regroupe :
- un lanceur d’instance (masterboot)
- un noyau superviseur (masterkernel)
- un bus interprocessus local (masterbus)
- des interfaces système (masterihm)
- une structure contractuelle fixe (masterstruct)
- des services partagés (masterservice)
- des outils génériques (masterlib)
- des modules métiers encapsulables (mastermodule)

L’objectif n’est pas de créer une “grosse app monolithique”, mais un système fractalisé :
- chaque application peut être autonome, tout en pouvant être pilotée, observée et étendue par un MasterKernel.


### 2) Philosophie (important à lire) :

Pas de cascade d’exécution :
- Les modules ne s’appellent pas les uns les autres de manière incontrôlée.

Fractalisation :
- Un masterkernel peut exécuter des modules codés avec masterkernel sans s’imbriquer récursivement.

Unification :
- Le KernelBus route les requêtes internes au processus Kernel.
- MasterBus transporte les messages entre processus locaux.

Séparation stricte :
- Structure
- Kernel
- Services
- Modules
- Application métier
chacun a son rôle, ses responsabilités, et ses frontières.



### 3) Cartographie du dépôt :

    MasterLib/
    └── src/
        ├── masterboot/      # Lance et arrête une instance
        ├── masterkernel/    # Noyau superviseur et KernelBus
        ├── masterbus/       # Messages IPC entre processus locaux
        ├── masterihm/       # Service de supervision et adaptateurs IHM
        ├── masterstruct/    # Contrats, schémas et invariants
        ├── masterservice/   # Transport IPC, erreurs et services partagés
        ├── masterlib/       # Outils génériques
        ├── mastermodule/    # Modules métiers
        └── masterchaine/    # (en cours / réservé)


### 4) Communication : KernelBus et MasterBus

MasterLib possède deux bus locaux, avec des périmètres différents.

- `KernelBus` route les requêtes internes au processus Kernel vers les handlers
  du noyau, dont le registre et le service de supervision.
- `MasterBus` est un broker dans un processus enfant supervisé par le Kernel.
  Les processus locaux utilisent `masterbus.MasterBusClient` pour s’inscrire,
  publier un événement, envoyer une requête ciblée ou recevoir un message.

MasterBus utilise le transport IPC local de MasterLib. Il ne communique pas
encore entre nœuds et ne constitue pas un transport DHT ou réseau. Le Kernel
fournit aux processus enfants le chemin de l’endpoint et leur identité. Les
identifiants de composants, variables d’environnement et format des enveloppes
restent distincts des chemins Python.

Le paquet officiel est `masterbus`. Les anciens imports sous
`masterservice.bus` sont conservés comme ré-exports de compatibilité.

### 5) IHM — interface de supervision

#### 5.0) Architecture et état actuel

*Édité le 11/12/2026 — démarrage prêt après MasterBus/ServiceIhm, arrêt coordonné de Rich et reconnexion.*

MasterLib dispose actuellement d’une IHM console Rich en lecture seule. `ServiceIhm` répond à `ihm.snapshot` pour fournir l’état initial, puis publie `ihm.snapshot.changed` lorsqu’un changement visible du registre ou des incidents est détecté. Chaque publication porte une révision et un snapshot filtré. Les mesures système sont transmises séparément sur `ihm.metrics`.

Les flux actuels sont les suivants :

| Flux | Chemin |
|---|---|
| Snapshot initial | Rich demande `ihm.snapshot` à MasterBus, qui le transmet à ServiceIhm. |
| État applicatif | ServiceIhm publie `ihm.snapshot.changed` après une transition visible ; les clients abonnés le reçoivent par MasterBus. |
| Métriques système | Le producteur de métriques publie `ihm.metrics` à sa fréquence de relevé, sans modifier la révision applicative. |
| IHM Web | Elle réutilisera le snapshot initial, les événements d’état et le flux de métriques (cible future). |

Le navigateur ne se connectera pas directement au broker. Pour la future IHM Web, un serveur web séparé recevra les requêtes HTTP, récupérera le snapshot initial via MasterBus, puis consommera les événements d’état et le flux de métriques.

Le `KernelBus` reste distinct : il route les requêtes internes au processus Kernel. Le Kernel utilise aussi son propre transport IPC local. MasterBus est un broker séparé, exécuté dans un processus enfant supervisé par le Kernel ; son endpoint IPC est distinct de celui du Kernel.

##### Responsabilités des composants

| Composant | État et responsabilité |
|---|---|
| `ServiceIhm` | Présent. Ses threads de réception, de notification et de métriques sont gérés par le Kernel. Il répond au snapshot initial, publie les changements du registre et des incidents avec une révision, puis émet les métriques dans un flux distinct. Il ne dépend pas de Rich ou d’une bibliothèque web. |
| `MasterBusClient` | Présent. Le consommateur garde une session de réception ouverte; le broker attend sur un worker IPC dédié, réutilisé entre les messages, afin de rester disponible pour les autres composants. |
| IHM console Rich | Présente. Processus client indépendant, en lecture seule ; elle attend le snapshot initial, reçoit les changements et métriques, puis se reconnecte avec un délai progressif si le bus revient. `master stop` lui demande de se fermer avant l'arrêt du Kernel. Elle reste non supervisée et n'est pas relancée automatiquement. |
| IHM Web MasterLib | À concevoir et implémenter. Le serveur web sera un processus séparé du Kernel, démarré et supervisé par celui-ci. Il utilisera MasterBus pour obtenir le snapshot initial puis recevoir les événements et les métriques avant de les exposer au navigateur. |
| Kernel | Présent. Maintient l’état opérationnel et le registre, démarre et supervise les composants de l’instance, notamment MasterBus, ServiceIhm et l’application métier. Le serveur web sera lui aussi supervisé. Le seul processus d’IHM non supervisé est le moniteur Rich lancé séparément par `master monitor`. |

##### Snapshot et flux de supervision actuels

Le snapshot porte le schéma versionné `3`. Il contient l’heure de génération, le nom de l’application, l’identité du nœud, l’état du noyau, l’état du transport IPC du Kernel, les entrées filtrées du registre et les incidents récents sans leur contexte interne complet. Les transitions du registre et l’ajout d’incidents déclenchent un événement `ihm.snapshot.changed` avec une révision croissante et le snapshot applicatif correspondant. Les clients reçoivent d’abord `ihm.snapshot`, puis peuvent s’abonner aux changements.

Les ressources sont séparées de l’état applicatif. `ihm.metrics` publie périodiquement les mesures CPU/RAM de l’hôte et CPU/RSS des processus ; ces échantillons ne changent pas la révision du snapshot. Le premier échantillon CPU d’un nouveau processus reste vide, car il sert à établir la base de mesure. Les threads n’affichent pas de mesures de processus afin d’éviter de dupliquer celles de leur processus hôte.

Dans la vue Rich, le registre fait apparaître le broker MasterBus comme subprocess, son thread de transport, le service IHM et ses threads, ainsi que l’application métier lorsqu’elle est lancée. Le champ `transport` du snapshot décrit le transport IPC du Kernel ; le broker MasterBus est visible séparément dans le registre.

Le snapshot est une vue de supervision système, pas un registre métier. Les données propres à ReineRouge et à ses modules pourront être ajoutées plus tard par des mécanismes d’extension.

##### Chemins des fichiers et état

| Chemin | Rôle | État |
|---|---|---|
| `src/masterihm/__init__.py` | Expose `ServiceIhm`. | Présent |
| `src/masterihm/service_ihm.py` | Construit le snapshot et répond via MasterBus. | Présent |
| `src/masterihm/console/kernel_ihm.py` | Présente le snapshot avec Rich via `MasterBusClient`. | Présent |
| `src/masterihm/web/__init__.py` | Réserve l’espace aux adaptateurs web. | Présent, serveur non implémenté |
| `src/masterkernel/kernel/kernel_ihm.py` | Chemin historique conservé pour compatibilité. | Ré-export |
| `src/masterkernel/kernel/kernel_ihm_web.py` | Ancien stub conservé comme repère. | Compatibilité documentaire |

Les anciens imports sous `masterservice.service.ihm` et `masterkernel.kernel.kernel_ihm` sont conservés pour compatibilité. Les nouveaux développements doivent utiliser `masterihm`.

##### Cycle de vie et rafraîchissement

Le noyau est lancé par `master start` dans son propre processus. Il reste actif sans console Rich ni serveur web. Au démarrage, il lance MasterBus et vérifie que le broker répond. Une fois le broker prêt, il démarre ServiceIhm et, si un point d’entrée métier est configuré, l’application métier.

La commande `master monitor` lance le client Rich au premier plan dans le terminal où elle est exécutée. Le client s’inscrit auprès de MasterBus et demande le snapshot ; il ne démarre pas de thread de collecte dans le noyau.

- `Ctrl+C` ferme le moniteur Rich sans arrêter le noyau.
- `master stop` demande l’arrêt du noyau.
- `master monitor ... --once` demande un snapshot, l’affiche une fois puis quitte.
- Le serveur web sera un processus optionnel démarré et supervisé par le Kernel. La console Rich lancée par `master monitor` reste un processus client séparé et non supervisé par le Kernel.

ServiceIhm attend les requêtes et les messages dans MasterBus, sans boucle de lecture à vide. Rich récupère un snapshot initial puis reçoit les changements et les métriques ; le Kernel conserve son contrôle périodique de santé du broker pour le superviser.

#### 5.1) Rôle de l’IHM

*Édité le 10/12/2026 — clarification du périmètre actuel.*

MasterLib fournit une IHM système commune aux applications qui utilisent la bibliothèque. Son rôle actuel est d’observer une instance locale : noyau, registre, transport, services, subprocess, threads et incidents disponibles.

L’IHM Rich actuelle est en lecture seule. La première version de l’IHM Web MasterLib suivra le même principe : visualisation et diagnostic, sans commande de pilotage direct. Les futures commandes d’administration décrites plus loin restent une piste d’évolution, hors du périmètre actuel.

Les fonctions propres à l’application métier restent dans cette application. ReineRouge pourra ajouter ses propres vues métier lorsque le socle web de supervision existera.

#### 5.2) IHM console — outil de diagnostic disponible

*Édité le 10/12/2026 — affichage initial puis mises à jour reçues par événements.*

L’IHM console Rich est présente et sert à observer le noyau depuis un terminal. Elle affiche un résumé de l’état du noyau, le transport IPC du Kernel, les mesures CPU/RAM de l’hôte, l’arbre du registre local avec les mesures CPU/RSS des processus et les incidents récents. Elle demande un snapshot initial, puis actualise l’affichage quand elle reçoit un changement applicatif ou un relevé de métriques. L’arbre permet notamment de voir MasterBus et son thread de transport, ainsi que ServiceIhm et ses threads.

Elle est en lecture seule : elle affiche les informations disponibles et n’envoie pas de commande aux services ou aux modules. Elle s’exécute comme client séparé ; la fermer ne ferme pas le noyau. Elle reste utile pendant le développement et pourra être désactivée si l’IHM Web remplit ensuite correctement son rôle.

Le client Rich ne collecte pas lui-même les métriques : il présente les valeurs envoyées par ServiceIhm dans le flux `ihm.metrics`, séparé des changements du snapshot. Les mesures GPU ne sont pas incluses dans cette étape.

#### 5.3) IHM Web locale — cible à réaliser

*Édité le 10/12/2026 — distinction entre la cible et le code déjà présent.*

La cible retenue est une interface Web de supervision locale, par défaut sur `127.0.0.1`, avec une adresse et un port configurés par l’application. **Le serveur et les pages web ne sont pas encore implémentés.**

La première version doit présenter l’état système de manière plus visuelle et confortable que la console Rich, tout en restant en lecture seule. Elle pourra reprendre le même snapshot que Rich et proposer une vue d’ensemble, des vues détaillées du registre et une consultation des incidents. Elle ne démarrera pas la console Rich.

WebSocket peut être envisagé pour transmettre les changements d’état en direct ; il s’agit d’une évolution possible, pas d’une capacité déjà présente. Le serveur web sera un processus distinct du navigateur, démarré et supervisé par le Kernel, et utilisera MasterBus sans connexion directe du navigateur au broker. À l’arrêt du Kernel, le serveur web supervisé sera arrêté avec les composants de l’instance.

L’interface ne doit pas afficher de secrets. Le serveur doit écouter localement par défaut ; un accès distant éventuel nécessitera plus tard un tunnel et une politique d’accès authentifiée.

#### 5.4) Vues communes fournies par MasterLib — cible d’évolution

*Édité le 10/12/2026 — état des vues distingué des idées conservées.*

À terme, l’IHM système de MasterLib pourra proposer les vues génériques suivantes :

- **Vue d’ensemble** : identité de l’application et UUID de l’instance, état du MasterKernel, état des composants connus, alertes et événements récents.
- **Registre** : consultation des entrées locales, avec type, nom, identifiant, PID/TID, état, parent, relations et dates.
- **Modules** : catalogue déclaré, état installé ou activé, lorsqu’il est connu.
- **Journaux et ressources** : consultation des événements et journaux accessibles, puis affichage des ressources et processus suivis par le système.

Le registre, les incidents et les mesures CPU/RAM de l’hôte et des processus sont exposés dans le snapshot et affichés dans Rich. Les vues web correspondantes restent à construire. Le catalogue des modules, les journaux détaillés et les autres mesures de ressources, notamment GPU, restent à réaliser.

Une évolution future pourra proposer des demandes d’activation ou de désactivation des modules, selon la configuration et les permissions disponibles. Cette capacité n’est pas présente dans l’IHM actuelle ni dans la première version web en lecture seule. Si elle est réalisée, chaque demande devra passer par le Kernel, qui la validera et pilotera le composant concerné.

#### 5.5) Extensions propres aux applications métier

Une application pourra ajouter ses propres vues à l’IHM sans modifier le cœur générique de MasterLib. Cette extension reste à concevoir.

Par exemple, ReineRouge pourra fournir des vues dédiées à son réseau d’instances, à leurs rôles et à sa blockchain. Ces éléments ne font pas partie de la supervision commune de MasterLib et ne sont pas implémentés à ce jour.

À terme, une vue métier utilisera les interfaces fournies par MasterLib pour consulter des informations ou transmettre des commandes. Elle ne contournera pas le Kernel pour piloter directement les services ou les modules.

#### 5.6) État de l’implémentation

*Édité le 10/12/2026 — réception événementielle et métriques séparées incluses dans l’état du code.*

- **En place** : MasterBus comme subprocess supervisé ; réception bloquante isolée par worker IPC ; boîtes de réception bornées avec signalement de saturation ; ServiceIhm géré par le Kernel ; snapshot initial, événements d’état révisés et flux séparé de métriques CPU/RAM/RSS ; IHM Rich indépendante et non supervisée par le Kernel, en lecture seule, qui reçoit les mises à jour.
- **À compléter dans la supervision système** : exposition plus détaillée de l’état propre à MasterBus ; GPU et autres métriques éventuelles ; vues et informations supplémentaires selon les besoins du tableau de bord.
- **À réaliser** : serveur web MasterLib, API de lecture du snapshot, pages de visualisation, cycle de vie supervisé du serveur et mécanisme de rafraîchissement web.
- **À définir plus tard** : extensions métier ReineRouge, vues des modules, accès distant, WebSocket éventuel et commandes d’administration avec validation des permissions.

*Édité le 11/12/2026 — catalogue déclaratif Pyreverse et distinction job/service.*

Le catalogue des modules repose désormais sur des manifestes lus sans importer
leur code. Pyreverse est le seul module activé dans cette V1 : il est déclaré
comme `job`, lancé dans un processus supervisé par MasterKernel, reçoit sa
commande par MasterBus, analyse un arbre Python local et publie le résultat du
job. Les autres modules restent en pause. Le manifeste accepte aussi le mode
`service`, mais aucun module service n'est activé dans cette V1 : son runtime
reste à réaliser.

Le contrôleur de modules reçoit les demandes par MasterBus, lance le processus
avec `ManagerSubprocess`, attend son inscription puis lui relaie le job par le
bus. Le demandeur reçoit d'abord un identifiant de job, puis un événement final
avec le statut et les chemins des diagrammes. Les sources sont lues localement
et ne sont pas modifiées. La V1 ne clone pas de dépôt distant.

MasterLib crée et gère un journal par module sous
`data/logs/modules/<module_id>.log`, avec rotation. Les erreurs d'exécution
sont consignées dans ce journal et remontées au gestionnaire central d'incidents.
Les diagrammes sont enregistrés sous `data/reports/pyreverse/<job_id>/`.
Le format SVG demande que Graphviz (`dot`) soit installé sur la machine ; le
format DOT ne demande pas cette dépendance système.

L'IHM Rich reçoit le champ `execution_mode` dans le snapshot et l'affiche à
côté du module (`job` ou `service`). L'IHM reste en lecture seule.

*Édité le 11/12/2026 — correction du chargement du runtime Pyreverse et de la fermeture des processus orphelins.*

Le helper de journalisation des modules est nommé `module_logging.py` pour ne pas masquer le paquet standard Python `logging` lorsque le runtime est lancé par chemin. MasterKernel transmet son PID à app_core afin que ReineRouge détecte la disparition de son noyau propriétaire.

*Édité le 11/12/2026 — ajout d'une commande locale pour soumettre un job Pyreverse.*

Depuis la racine du projet dont le Kernel est actif, la CLI peut soumettre le
job par MasterBus puis attendre son événement final :

```bash
master pyreverse pyreverse.analyze --source "$HOME/github/reinerouge" --format svg
```

`--source` accepte un dossier local ; `--format` accepte `svg` ou `dot` et
`--timeout-seconds` règle la durée maximale. Depuis un autre dossier, préciser
`--project-root` (et éventuellement `--project-name`). La commande affiche
l'identifiant du job puis les chemins des diagrammes ou l'erreur retournée.
Interrompre l'attente avec `Ctrl+C` ne demande pas l'annulation du job : son
cycle de vie reste sous la supervision du Kernel.

*Édité le 10/12/2026 — clarification des brouillons encore présents dans le dépôt.*

Les squelettes `JobCore`, `kernel_services`, le service Nmap et certains points d’entrée de modules ne sont pas des fonctionnalités disponibles : leur implémentation reste à réaliser. Le fichier `mastermodule_contrat.py` conserve le contrat sous forme documentaire, tandis que `masterboot/kernel_launcher.py` est un lanceur historique non utilisé par le point d’entrée CLI actuel. Les idées futures et les contrats sont conservés comme références de conception.

### 6) Activation des services :

Les services sont pilotés par configuration, pas par code.
Exemple : conf_service.ini

[service.wrapper]
    service_nmap = True

[service.interne]
    ia_connector = True   # Sert à interconnecter des IAs

Fonctionnement :
- le kernel surveille la config
- détecte les changements
- consigne l’état dans le registre
- déclenche les actions associées
- l’IHM système affiche l’état

### 7) Réseau et blockchain — axe de développement

### 7.1) Objectif

MasterLib est conçu pour permettre à des applications de communiquer et de
fonctionner en réseau.

À terme, MasterLib pourra fournir une capacité réseau et un registre distribué
réutilisables, éventuellement sous la forme d’un module ou service optionnel.
Une application pourra choisir de l’utiliser sans que toutes les applications
MasterLib soient obligées de rejoindre une blockchain.

### 7.2) Répartition des responsabilités

MasterLib fournira les mécanismes communs nécessaires au fonctionnement distribué,
selon une architecture qui reste à définir :
- communication entre instances ;
- identité des nœuds et vérification des messages ;
- stockage et synchronisation d’un registre partagé ;
- validation des données et des opérations.

Chaque application définira les informations et les règles propres à son usage :
- types de données ou d’opérations échangées ;
- droits accordés aux nœuds ;
- conditions d’adhésion au réseau ;
- rôle éventuel d’une instance maîtresse et des instances rattachées.

ReineRouge pourra être la première application à utiliser cette capacité pour
superviser ses instances et coordonner leurs échanges. Ses règles de gouvernance
et ses données métier resteront propres à ReineRouge.

### 7.3) Sécurité

Les opérations sensibles devront être authentifiées et vérifiables. Les clés
privées resteront protégées sur les machines qui les détiennent et ne seront
jamais publiées dans le dépôt ni intégrées au code source.

Les règles de confiance, la gestion des clés et les mécanismes de validation
devront être définis avant toute mise en service d’un réseau réel.

### 7.4) État et étapes

La blockchain et la communication entre instances ne sont pas encore implémentées.
Le KernelBus actuel fonctionne dans le processus local et ne constitue pas encore
un transport réseau.

Les étapes de développement envisagées sont :
    1. stabiliser le fonctionnement local du noyau, du registre et du bus ;
    2. définir les contrats de communication entre instances ;
    3. mettre en place une communication réseau sécurisée ;
    4. définir le registre distribué, sa validation et sa synchronisation ;
    5. intégrer ces capacités dans une première application, ReineRouge.

Le mécanisme de consensus, la découverte des nœuds et la procédure de création
ou de rejoint d’un réseau restent à concevoir.


### 8) Utiliser MasterLib (HOW TO)

### 8.1) Commandes de l’instance

La commande `master` est installée avec MasterLib. Elle sert à initialiser,
démarrer, vérifier, superviser et arrêter une instance locale.

Depuis la racine du projet, `--project-root` peut être omis : le répertoire
courant est utilisé par défaut. Dans les exemples ci-dessous, il est indiqué
explicitement pour éviter toute ambiguïté.

- `master init reinerouge --project-root "$HOME/github/reinerouge"`
    Initialise le projet si nécessaire, notamment sa configuration et son dossier
    `data/`.

- `master start reinerouge --project-root "$HOME/github/reinerouge"`
    Prépare l’espace de travail puis démarre le MasterKernel en arrière-plan.
    La commande confirme le démarrage quand le Kernel, MasterBus et ServiceIhm
    sont prêts.

- `master status --project-root "$HOME/github/reinerouge"`
    Affiche l’état du processus et du noyau.

- `master monitor reinerouge --project-root "$HOME/github/reinerouge"`
    Ouvre l’IHM console Rich en lecture seule. Elle affiche un snapshot initial,
    puis reçoit les changements et métriques par MasterBus. Si le bus devient
    indisponible, elle affiche la déconnexion et retente la connexion. `Ctrl+C` ou
    `master stop` ferme le moniteur ; le kernel ne le supervise pas et ne le relance pas.

- `master monitor reinerouge --project-root "$HOME/github/reinerouge" --once`
    Affiche un seul état puis quitte.

- `master stop --project-root "$HOME/github/reinerouge"`
    Ferme d’abord les moniteurs Rich enregistrés, puis demande l’arrêt ordonné
    des processus et threads du Kernel.

- `master pyreverse pyreverse.analyze --source "$HOME/github/reinerouge" --format svg --project-root "$HOME/github/reinerouge"`
    Soumet un job ponctuel au contrôleur MasterModule via MasterBus, attend son
    résultat et affiche les chemins produits. Le Kernel lance et supervise le
    processus Pyreverse.

Séquence habituelle :

```bash
master start reinerouge --project-root "$HOME/github/reinerouge"
master status --project-root "$HOME/github/reinerouge"
master monitor reinerouge --project-root "$HOME/github/reinerouge"
master stop --project-root "$HOME/github/reinerouge"
```

### 8.2) Créer une application métier

Structure recommandée (classique Python src/) :

reinerouge/
├── pyproject.toml
├── main.py
└── src/
    └── reinerouge/
        ├── __init__.py
        ├── core.py
        └── cli.py


### 8.3) CLI minimal (obligatoire)

Chaque application métier doit exposer un CLI minimal.
Ce CLI **ne contient aucune logique métier** : il délègue entièrement le démarrage à MasterLib.

#### Template fourni
Un fichier modèle est fourni dans MasterLib :
    - MasterLib/templates/cli_project_stub.py

Un fichier modèle est fourni dans MasterLib :


Ce fichier est **prévu pour être copié** dans chaque projet métier.

#### Mise en place dans le projet
Dans un projet utilisant le layout classique `src/`, procéder ainsi :
    1) Copier le template :
        src/template/cli_project_stub.py
    2) Le coller dans le package métier et le renommer :
        src/<nom_du_package>/cli.py

        Exemple pour ReineRouge :
            copié de "MasterLib/templates/cli_project_stub.py" vers "src/reinerouge/cli.py"

            #### Contenu minimal attendu

            ```python
            from pathlib import Path
            from masterlib.bootstrap import run_project_cli

            def main() -> int:
                # En layout src/, la racine du projet est deux niveaux au-dessus
                app_dir = Path(__file__).resolve().parents[2]
                return run_project_cli(app_dir=app_dir, app_name="reinerouge")
        Aucun autre CLI n’est nécessaire.
        Toute la logique de démarrage (résolution de MasterLib, cache, online/offline, installation editable, etc.)
        est gérée par MasterLib.

> ⚠️ Convention :  
> Tous les projets Poparnassus30 utilisent le layout `src/`.  
> Toute déviation doit être justifiée explicitement.


### 8.4) pyproject.toml minimal

    [build-system]
    requires = ["setuptools>=68", "wheel"]
    build-backend = "setuptools.build_meta"

    [project]
    name = "reinerouge"
    version = "0.0.1"
    requires-python = ">=3.10"

    [tool.setuptools.packages.find]
    where = ["src"]

    [project.scripts]
    reinerouge = "reinerouge.cli:main"


### 8.5) Lancer l’application

    pip install -e .
    reinerouge



### 9) Sécurité dev (important)

Jamais de git pull/reset sur un repo MasterLib local
Le code non committé est sacré
Les mises à jour automatiques ne se font que dans le cache jetable

    export MASTERLIB_LOCAL=/home/poparnassus/github/MasterLib
    export MASTERLIB_REF=dev


En résumé :

    MasterLib = châssis
    masterkernel = cerveau
    kernel_bus = langage commun
    services = capacités activables
    modules = fonctions métiers encapsulables
    application métier = chef d’orchestre externe

Si tu connais la carte, tu es en terrain ami 😄
