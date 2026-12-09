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
| `KernelBus` | Reçoit les requêtes, les route vers les handlers et renvoie des réponses structurées. |
| `ServiceIhm` | Produit un snapshot commun du noyau, du transport, du registre et des incidents. |
| `KernelIhm` | Lit ce snapshot via IPC et l’affiche dans le terminal avec Rich. |
| Application métier | Contient le comportement propre au logiciel, par exemple le cerveau de ReineRouge. |

Le registre représente l’état observé et conserve une dernière erreur sur les
entrées supervisées. Il ne lance pas les tâches et ne remplace pas les
gestionnaires runtime.

## Démarrer du travail supervisé

Tout thread créé par MasterLib doit être lancé par `system.thread_manager.run`.
Le gestionnaire crée l’entrée de registre avant le démarrage, attribue le PID
hôte et le TID natif, puis suit l’état. Une exception non interceptée dans la
fonction est enregistrée comme `CRASHED` avec un code et un `error_id`.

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

Les sous-processus doivent passer par `system.process_manager.run(...)`, puis
`stop(...)` ou `stop_all()`. L'API actuelle cherche un script
`<chemin_module>/<nom>.py` (par défaut le répertoire configuré `modules`). Elle
enregistre le PID du processus enfant, son PPID, son propriétaire et son état.
Le contrôle de disponibilité par socket est facultatif pour le démarrage,
mais un démarrage non confirmé produit l'incident
`MLIB.KERNEL.PROCESS.STARTUP_UNCONFIRMED`.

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

- Le `runtime.Context` contient `app_core`, `paths` et `system`, mais le
  `Kernel` actuel ne démarre pas encore l'objet `app_core` et ne fournit pas de
  hook documenté de cycle de vie métier. Cette intégration devra être ajoutée
  avant que ReineRouge puisse démarrer sa boucle depuis ce point d'entrée.
- Le gestionnaire observe les tâches qui lui sont confiées. Il ne peut pas
  inventorier automatiquement un thread ou un processus créé directement avec
  `threading.Thread` ou `subprocess.Popen` ailleurs dans le code.
- Une politique de redémarrage et la détection d'une boucle de redémarrages ne
  sont pas encore implémentées. Le catalogue contient un code prévu pour la
  limite de relances, mais aucun superviseur ne l'émet actuellement.
- Les métriques CPU et mémoire ne sont pas encore renseignées dans le snapshot
  des entrées. L'affichage peut réserver ces colonnes, mais ne constitue pas
  encore une mesure exploitable de charge.

Ce document est un guide des API observées à cette révision. Il ne signifie pas
que les limites ci-dessus ont déjà été levées.
