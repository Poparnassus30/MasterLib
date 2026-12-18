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

La première page affiche un résumé actualisé à la demande. Elle ne permet pas
encore de commander les services.

## Étapes prévues

| Étape | Affichage | État |
| --- | --- | --- |
| D05a | Serveur local supervisé et résumé du snapshot | Patch préparé, validation sur la machine de Nicolas attendue |
| D05b | Registre, services, processus, incidents et mises à jour de l’état | À faire |
| D05c | Graphes de classes et paquets Pyreverse full, navigation repliable | À faire |
| D05d | Échanges observés sur MasterBus, horodatage et animation activable | À faire |

Le graphe Pyreverse décrit les relations du code analysé. Le registre décrit
les éléments observés à l’exécution. Les traces MasterBus décrivent les échanges
effectivement enregistrés. La vue devra signaler les éléments inconnus et la
fraîcheur de chaque source.

L’animation sera désactivée par défaut. Quand elle est coupée, la page cessera
de demander les traces destinées à l’animation. La journalisation propre à D03
restera indépendante de cet interrupteur.
