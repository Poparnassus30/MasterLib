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
| D05b | Registre, services, processus, incidents et mises à jour de l’état | Validé et publié dans 7a3aca0 |
| D05c | Graphes de classes et paquets Pyreverse full, navigation repliable | Validé et publié dans cd5a235 |
| D05d | Échanges observés sur MasterBus, horodatage et animation activable | Patch préparé, validation locale attendue |

Le graphe Pyreverse décrit les relations du code analysé. Le registre décrit
les éléments observés à l’exécution. Les traces MasterBus décrivent les échanges
effectivement enregistrés. La vue devra signaler les éléments inconnus et la
fraîcheur de chaque source.

L’animation sera désactivée par défaut. Quand elle est coupée, la page cessera
de demander les traces destinées à l’animation. La journalisation propre à D03
restera indépendante de cet interrupteur.

## D05c — navigation UML

Après un job réel `pyreverse.analyze --mode full`, choisir son identifiant dans
« UML du code », puis afficher le graphe. Le serveur lit les deux DOT annoncés
par le job terminé et vérifie leur manifeste v2. Il ne lance aucune analyse.
Les fichiers sont ouverts sous `data/reports/pyreverse/<job_id>/`, sans suivre
les liens symboliques. Le jeton HTTP local reste requis.

Les bulles ouvrent les niveaux de paquets et les classes. Le sélecteur permet
d’afficher les relations de classes ou les imports de paquets. Cliquer sur une
classe affiche ses membres et ses relations déclarées par Pyreverse. Les
relations vers d’autres niveaux restent accessibles depuis ce détail.
Les grandes vues sont paginées. Les liens entre pages ne sont pas dessinés
dans la vue courante. Les types sans paquet identifié ont leur propre groupe.

Les flèches suivent le sens du DOT. Pour une composition ou une agrégation,
le losange se trouve à l’extrémité indiquée par Pyreverse. Les relations sont
des estimations statiques issues du code. Les objets en mémoire et les
messages échangés ne sont pas déduits de ces graphes. Le registre D05b fournit
les observations d’exécution. D05d fournit la visualisation des traces.

La liste est limitée aux jobs présents dans le registre du noyau courant.
Après un redémarrage, un ancien rapport peut rester sur disque sans apparaître
dans la liste. Relancer Pyreverse full pour obtenir un nouveau job visible.
L’interface affiche les révisions et empreintes disponibles dans le manifeste.
Les fichiers locaux restent modifiables par le compte système.

La lecture des DOT est bornée à 8 MiB par fichier, 12 000 nœuds et 60 000
relations par graphe. Les formes DOT non reconnues sont refusées. La lecture
sans liens symboliques requiert les primitives POSIX utilisées sous Linux.
Les coûts de charge et la persistance des anciens jobs restent à étudier en D17.

## D05d — échanges MasterBus

Cocher « Animer les échanges » démarre la lecture locale du journal D03.
Chaque onglet part de la séquence courante puis lit les événements suivants.
Une impulsion représente une mise en boîte observée. Le retrait de la boîte
ne confirme pas l’exécution du gestionnaire. Les états de traitement viennent
des composants instrumentés. Les messages et leurs destinataires sont
consultables dans le tableau. Décocher l’option arrête les demandes de trace.
Un onglet masqué met également ses demandes en pause.

Le filtre de supervision masque par défaut les sujets de snapshot et de
métriques. « Dernier état par destinataire » regroupe les étapes d’un message.
Décocher cette option ou cliquer sur un identifiant de trace permet de voir
les étapes conservées. Cliquer sur un composant filtre le graphe et le tableau.
L’affichage limite le graphe aux 16 composants récents, la mémoire de l’onglet
à 600 événements et le tableau aux 120 dernières lignes correspondantes.
Les événements antérieurs à l’activation ne sont pas chargés.

Le serveur utilise un jeton `web_trace` distinct du jeton `web`. Ce profil
autorise la lecture du journal uniquement. Le client de trace est fermé après
cinq secondes sans demande. Un redémarrage du broker ou une perte signalée par le journal
indique un écart. Le navigateur reprend avec le curseur disponible. Le journal
peut perdre des événements par éviction et reste indépendant de l’interrupteur.
La lecture est effectuée à la demande de chaque onglet visible. La charge
avec plusieurs onglets et un bus très actif reste à mesurer en D17.
Aucune exposition distante n’est activée.
