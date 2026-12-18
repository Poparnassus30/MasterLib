# IHM web de supervision MasterLib

## Périmètre

L’IHM web de MasterLib observe une instance MasterKernel. Elle utilise ServiceIhm
et MasterBus pour lire le même état que l’IHM Rich. Elle dispose de son propre
processus HTTP, supervisé par le noyau. La fermeture d’un onglet ne l’arrête pas.
Une panne web n’arrête ni le noyau ni l’application métier.

L’interface métier de `app_core` appartient à l’application, par exemple
ReineRouge. Elle peut avoir son propre serveur HTTP et son propre point d’entrée.
Un reverse proxy pourra réunir les deux accès plus tard. Le serveur MasterLib
ne charge pas l’interface métier.

## D05a — serveur local

Après le démarrage du broker et de ServiceIhm, le noyau lance
`masterihm.web.runtime` via son gestionnaire de processus. Le processus apparaît
dans le registre. En cas d’arrêt inattendu, le noyau tente une relance avec délai.
L’arrêt du noyau arrête aussi le serveur web. Sous POSIX, le serveur quitte
également si son processus parent disparaît.

```bash
master start
master web
master monitor
master stop
```

Ouvrir dans le navigateur le lien affiché par `master web`. Un nouveau lien est
généré à chaque démarrage du processus web. Le lien contient un secret local,
placé après `#` afin qu’il ne soit pas envoyé dans la requête HTTP. La page le
conserve dans la session de l’onglet et retire le fragment de la barre d’adresse.
Après un redémarrage web, récupérer un nouveau lien. Si le serveur est encore
en cours de démarrage, relancer `master web` quelques instants plus tard.

Le serveur écoute uniquement sur `127.0.0.1`, sur un port choisi par le système.
`GET /api/snapshot` exige le jeton local et passe par le profil MasterBus `web`,
limité à `ihm.snapshot`. Les fichiers de coordonnées sont privés au compte.
Un autre processus du même compte, ou root, peut accéder au secret. Ne pas
partager le lien ni exposer ce serveur par un tunnel. L’accès distant demandera
une authentification, un transport sécurisé et une politique de filtrage.

La page affiche les données de supervision en lecture seule. Elle ne permet pas
encore de commander les services.

## D05b — registre et actualisation

Le serveur web s’abonne une fois aux changements et aux métriques de ServiceIhm.
Il charge un snapshot initial, applique les révisions avec `SnapshotSync` et
recharge l’état après un écart ou une reconnexion. Les onglets lisent ce cache.
Une interruption laisse le dernier état visible avec un avertissement de
fraîcheur. Les mesures de processus proviennent de ServiceIhm.

La page présente l’arbre du registre, les PID, TID, PPID, états, relations,
mesures CPU/RAM et incidents. Les branches peuvent être repliées.
L’actualisation automatique interroge le serveur toutes les cinq secondes
lorsque l’onglet est visible. La case permet de l’arrêter et le bouton conserve
l’actualisation manuelle. Après des erreurs HTTP, le délai augmente jusqu’à
30 secondes. Une réponse conditionnelle évite de retransmettre un état inchangé.
Le navigateur ne reçoit aucun droit de commande.

## Étapes prévues

| Étape | Affichage | État |
| --- | --- | --- |
| D05a | Serveur local supervisé et résumé du snapshot | Validé et publié dans 94c0e6f |
| D05b | Registre, services, processus, incidents et mises à jour de l’état | Patch préparé, validation locale attendue |
| D05c | Graphes de classes et paquets Pyreverse full, navigation repliable | À faire |
| D05d | Échanges observés sur MasterBus, horodatage et animation activable | À faire |

Le graphe Pyreverse décrit les relations du code analysé. Le registre décrit
les éléments observés à l’exécution. Les traces MasterBus décrivent les échanges
effectivement enregistrés. La vue devra signaler les éléments inconnus et la
fraîcheur de chaque source.

L’animation sera désactivée par défaut. Quand elle est coupée, la page cessera
de demander les traces destinées à l’animation. La journalisation propre à D03
restera indépendante de cet interrupteur.
