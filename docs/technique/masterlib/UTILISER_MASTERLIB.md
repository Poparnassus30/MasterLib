---
id: "utiliser_masterlib"
title: "Utiliser MasterLib dans une application"
description: "Guide d’intégration de l’app_core : responsabilités, appels, supervision, cycle de vie et limites documentées."
category: "technique"
role: "guide"
shared: false
component: "masterlib"
---

# Utiliser MasterLib dans une application

Ce guide décrit les API présentes dans le dépôt. Il sert de point de repère pour
ReineRouge et les prochaines applications métier.

## Les responsabilités

| Élément | Rôle |
| --- | --- |
| `masterboot` | Prépare le workspace et démarre/arrête le processus du noyau. |
| `masterkernel.runtime` | Construit les chemins, `System`, le contexte et le `Kernel`. |
| `Kernel` | Tient la boucle principale, démarre le `KernelBus` et orchestre l’arrêt. |
| `System` | Regroupe la configuration, le registre, `thread_manager`, `process_manager` et `errors`. |
| `KernelBus` | Route les requêtes internes au processus Kernel vers ses handlers. |
| `masterbus.MasterBusClient` | API publique pour communiquer entre processus locaux via le broker MasterBus. |
| `masterbus.broker.MasterBusBroker` | Broker IPC local, lancé et supervisé comme processus enfant du Kernel. |
| `masterihm.ServiceIhm` | Produit un snapshot commun du noyau, du transport, du registre et des incidents. |
| `masterihm.console.KernelIhm` | Client Rich indépendant : lit le snapshot via IPC et l’affiche dans le terminal. |
| Application métier | Contient le comportement propre au logiciel, par exemple le cerveau de ReineRouge. |

Le paquet `masterbus` porte le bus interprocessus; `masterservice.bus` reste
disponible comme ancien chemin d’import. Le MasterBus actuel communique entre
processus locaux, pas entre nœuds réseau.

2026-12-20 — Le paquet `masterihm` regroupe ServiceIhm (noyau), Rich (client externe `master monitor`, lecture seule) et le serveur web supervisé `master web`. D05a–d publiés ; P0020 propose la seule action locale dédiée Actualiser UML (D05e). Les deux IHM lisent l'état et les métriques via MasterBus. Voir [contrat web](../masterihm/MASTERIHM_WEB.md). Ancienne description désormais dépassée :

> ["
> Le paquet `masterihm` regroupe le service de snapshot et ses adaptateurs
> d’affichage. Le service reste hébergé dans le noyau; le moniteur Rich est un
> processus client lancé par `master monitor`. Le serveur web n’est pas encore
> implémenté.
> "]

Le registre représente l’état observé et conserve une dernière erreur sur les
entrées supervisées. Il ne lance pas les tâches et ne remplace pas les
gestionnaires runtime.

## Démarrer du travail supervisé

2026-12-19 — Pour un worker du noyau, utiliser `system.thread_manager.run` avec son propriétaire et un cycle de vie explicite. Les threads internes à un processus enfant (par exemple broker ou app_core) sont sous responsabilité de ce processus supervisé ; ne pas prétendre que le registre recense automatiquement tous les threads.

Ancienne formulation générale, désormais précisée :

> ["
> Tout thread créé par MasterLib doit être lancé par `system.thread_manager.run`.
> "]

Tout thread opérationnel géré dans le noyau doit être lancé par `system.thread_manager.run`.
Le gestionnaire crée l’entrée de registre avant le démarrage, attribue le PID
hôte et le TID natif, puis suit l’état. Une exception non interceptée dans la
fonction est enregistrée comme `CRASHED` avec un code et un `error_id`.

2026-12-19 — Exemple historique illustrant l’API du gestionnaire uniquement : la boucle ci-dessous ne prévoit pas l’arrêt et ne doit pas être utilisée telle quelle dans un nouveau service. Le worker réel doit disposer d’un signal de fin et d’un réveil borné. Ne jamais remplacer pour autant la réception bloquante MasterBus par une boucle de polling.

```python
def traiter_evenements(queue_evenements):
    while True:
        evenement = queue_evenements.get()
        traiter(evenement)


# À appeler depuis un composant qui reçoit l'objet System.
thread = system.thread_manager.run(
    "reinerouge.event_loop",
    traiter_evenements,
    queue_evenements,
    owner_name="reinerouge",
)
```

Le gestionnaire refuse de faire disparaître silencieusement les échecs du
thread : si le code métier sait récupérer d'une erreur et continuer, il peut
la capturer localement puis la signaler explicitement avec
`system.errors.report(...)`. Si l'erreur empêche la tâche de continuer, il faut
la laisser remonter jusqu'au wrapper géré. Ne la signale pas puis ne la relance
pas : cela créerait deux incidents pour la même panne.

2026-12-19 — L'API `system.process_manager.run(...)` existe pour la résolution historique d'un script de module, mais le parcours actif de jobs passe par MasterService puis `ModuleController`, qui utilise `system.process_manager.run_script(...)` pour le runtime déclaré. Ne pas démarrer un job métier directement avec ces gestionnaires. Voir [MasterModule](../mastermodule/MASTERMODULE.md). Ancienne description du mécanisme :

> ["
> Les sous-processus de modules passent par `system.process_manager.run(...)`,
> puis `stop(...)` ou `stop_all()`. Cette API cherche un script
> `<chemin_module>/<nom>.py` (par défaut le répertoire configuré `modules`).
> "]

La boucle du Kernel rafraîchit périodiquement les processus enregistrés.
`ManagerSubprocess` constate leurs sorties, met à jour leur état et enregistre
au plus un incident pour chaque lancement de processus. Le Kernel applique la
politique de relance à partir de cet état et ne signale pas une seconde fois
la même sortie. 2026-12-19 — ServiceIhm construit et publie le snapshot d'état et collecte les métriques via un worker séparé ; les clients Rich/web consomment ces flux sans provoquer eux-mêmes un sondage du processus à chaque rendu. Description précédente à nuancer :

> ["
> la même sortie. `masterihm.ServiceIhm` et le client Rich ne font que lire le snapshot : leur
> rafraîchissement ne déclenche ni sondage ni incident.
> "]

Le processus métier principal est déclaré par le point d'entrée
`<racine_du_projet>/src/app.py`. Lorsqu'il existe, `master start` le transmet au
noyau comme `app_core`. Le noyau le lance comme processus enfant via
`system.process_manager.run_script(...)`, sans contrôle de socket de module.
L'entrée ReineRouge apparaît dans le registre avec son PID, son PPID et son lien
vers le noyau. Si `src/app.py` est absent, le noyau démarre sans processus
métier.

Le noyau surveille la sortie de `app_core`. Tant que son arrêt n'a pas été
demandé, une fin inattendue déclenche jusqu'à trois relances dans une fenêtre
de 60 secondes, avec des délais de 1, 2 puis 4 secondes. Après ces tentatives,
l'entrée passe à `ERROR` et `ErrorManager` enregistre
`MLIB.KERNEL.SUPERVISION.RESTART_LIMIT_REACHED`. Un arrêt normal demandé par
`master stop` ne déclenche pas de relance.

## Cycle de vie et erreurs

Les états décrivent le cycle de vie :

| État | Sens |
| --- | --- |
| `STARTING` | Lancement en cours. |
| `RUNNING` | Tâche active et observée. |
| `STOPPING` | Arrêt demandé ou en cours. |
| `STOPPED` | Arrêt normal ou demandé terminé. |
| `CRASHED` | Exception ou sortie inattendue. |
| `ERROR` | Incident de fonctionnement qui ne correspond pas nécessairement à une sortie du processus. |

Une exception est un événement diagnostique, tandis que l'état indique ce qui
est arrivé à l'élément. Chaque incident normalisé porte un code `MLIB.*`, un
`error_id`, une gravité, un composant, une opération et un horodatage.

```python
from masterservice.errors import ErrorCodes, MasterLibError

raise MasterLibError(
    ErrorCodes.KERNEL_PROCESS_START_FAILED,
    "Le worker de traitement n'a pas pu démarrer.",
    component="reinerouge.worker",
    operation="start",
    context={"worker": "analyse"},
)
```

Pour une erreur récupérable que le code métier intercepte :

```python
try:
    rafraichir_source()
except OSError as exc:
    system.errors.report(
        exc,
        code=ErrorCodes.APPLICATION_OPERATION_FAILED,
        component="reinerouge.source",
        operation="refresh",
        severity="warning",
        context={"source": "instructions"},
    )
    # Le traitement peut continuer si cette erreur est réellement récupérable.
```

N'ajoute pas un code générique dans le code métier lorsqu'un code précis
existe. Pour une nouvelle situation récurrente, ajoute une constante et une
description dans `masterservice/errors/codes.py`, puis utilise la constante
dans l'appel à `report` ou dans `MasterLibError`.

## Où retrouver un incident

`ErrorManager` est créé par `System` et expose `system.errors` :

- le journal local contient le code, l'identifiant et le détail technique de
  l'exception;
- une entrée de thread ou de processus en échec porte `last_error_code` et
  `last_error_id`;
- `ServiceIhm` expose les derniers incidents dans `snapshot.errors` et le
  registre dans `snapshot.registry.entries`;
- l'écran Rich lit le snapshot via `ihm.snapshot` et affiche les incidents
  récents.

L'historique en mémoire est borné aux 200 derniers incidents et le snapshot
IHM en renvoie au plus 50. L'entrée du registre conserve la dernière erreur,
pas tout l'historique. Pour enquêter, cherche le même `error_id` dans le log.

## Limites actuelles à connaître

- La politique de relance de `app_core` est fixe pour l'instant : trois
  tentatives dans une fenêtre de 60 secondes, avec un délai de 1, 2 puis
  4 secondes. Elle n'est pas encore configurable depuis `config.ini`.
- Le gestionnaire observe les tâches qui lui sont confiées. Il ne peut pas
  inventorier automatiquement un thread ou un processus créé directement avec
  `threading.Thread` ou `subprocess.Popen` ailleurs dans le code.
- 2026-12-19 — ServiceIhm calcule les mesures CPU/RAM système et CPU/RSS des processus connus, via le flux autonome `ihm.metrics`, avec sa propre séquence et les références d'état. Ce ne sont pas des champs métier du snapshot ni des métriques par thread ; certaines valeurs sont indisponibles ou nulles. Rich et l'IHM web utilisent les mesures séparées. D17 doit mesurer la charge réelle ; l'existence des métriques n'est pas un benchmark. Ancienne description devenue obsolète :

> ["
> - Les métriques CPU et mémoire ne sont pas encore renseignées dans le snapshot
>   des entrées. L'affichage peut réserver ces colonnes, mais ne constitue pas
>   encore une mesure exploitable de charge.
> "]

Ce document reste un guide des API : les notes datées ci-dessus précisent les évolutions observées ; les passages historiques encadrés ne sont plus des consignes actives. Vérifier le [code analysé](../../analyse_code/ANALYSE_CODE.md) et les contrats de la brique concernée.

## 2026-12-19 — Contrat consommateur app_core (P0008-r2)

Toute application doit appliquer [REGLES_APP_CORE.md](../../methodes/REGLES_APP_CORE.md). L'application utilise les interfaces documentées, pas les détails de l'admission, de la création de processus et de supervision. Pour un job, le client public `MasterModuleClient.submit_job(module_id, command, arguments)` renvoie l'admission, puis `wait_job(job_id)` attend le résultat et peut consulter l'état terminal. Voir `src/mastermodule/client.py` et [MasterModule](../mastermodule/MASTERMODULE.md). P0009 fournit la découverte locale `ModuleCatalog.installed().discover()` et l’admission générique via le client public ; le catalogue local n’est pas une preuve d’autorisation ni de présence dans le noyau actif. P0010 a publié le second module réel Benchmark ; son contrat `benchmark.measure` est décrit dans la [fiche Benchmark](../mastermodule/benchmark/BENCHMARK.md).

## Historique avant P0009 (non actif)

> ["
> Toute application doit appliquer [REGLES_APP_CORE.md](../../methodes/REGLES_APP_CORE.md). L'application utilise les interfaces documentées, pas les détails de l'admission, de la création de processus et de supervision. Pour un job, le client public `MasterModuleClient.submit_job(module_id, command, arguments)` renvoie l'admission, puis `wait_job(job_id)` attend le résultat et peut consulter l'état terminal. Voir `src/mastermodule/client.py` et [MasterModule](../mastermodule/MASTERMODULE.md). Les commandes intégrées de Benchmark et la découverte générique restent à définir/valider en D09a ; aucune nouvelle capacité n'est activée par ce texte.
> "]

## Historique avant P0010 (non actif)

> ["
> Toute application doit appliquer [REGLES_APP_CORE.md](../../methodes/REGLES_APP_CORE.md). L'application utilise les interfaces documentées, pas les détails de l'admission, de la création de processus et de supervision. Pour un job, le client public `MasterModuleClient.submit_job(module_id, command, arguments)` renvoie l'admission, puis `wait_job(job_id)` attend le résultat et peut consulter l'état terminal. Voir `src/mastermodule/client.py` et [MasterModule](../mastermodule/MASTERMODULE.md). P0009 propose la découverte locale `ModuleCatalog.installed().discover()` et l’admission générique via le client public ; le catalogue local n’est pas une preuve d’autorisation ni de présence dans le noyau actif. Benchmark reste autonome jusqu’au lot suivant D09a.
> "]

## Historique avant P0011 (non actif)

> ["
> Toute application doit appliquer [REGLES_APP_CORE.md](../../methodes/REGLES_APP_CORE.md). L'application utilise les interfaces documentées, pas les détails de l'admission, de la création de processus et de supervision. Pour un job, le client public `MasterModuleClient.submit_job(module_id, command, arguments)` renvoie l'admission, puis `wait_job(job_id)` attend le résultat et peut consulter l'état terminal. Voir `src/mastermodule/client.py` et [MasterModule](../mastermodule/MASTERMODULE.md). P0009 fournit la découverte locale `ModuleCatalog.installed().discover()` et l’admission générique via le client public ; le catalogue local n’est pas une preuve d’autorisation ni de présence dans le noyau actif. P0010 propose le second module réel Benchmark ; son contrat `benchmark.measure` est décrit dans la [fiche Benchmark](../mastermodule/benchmark/BENCHMARK.md).
> "]

## Historique avant P0020

> ["
>
> 2026-12-19 — Le paquet `masterihm` regroupe ServiceIhm (hébergé dans le noyau), Rich (client externe lancé par `master monitor`) et le serveur web local supervisé, en lecture seule. D05a à D05d sont publiés et validés visuellement dans le périmètre du [contrat web](../masterihm/MASTERIHM_WEB.md). Rich et le web consomment l'état et les métriques via MasterBus. Ancienne description désormais dépassée :
>
> "]
