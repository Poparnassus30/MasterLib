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

La page observe l’instance ; D05e ajoute exclusivement l’action UML autorisée. Elle ne pilote pas les services en général.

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
Le navigateur ne reçoit aucun jeton MasterBus. L'action HTTP UML D05e est restreinte et demande au noyau (voir ci-dessous).

## Étapes et périmètre

| Étape | Affichage | État |
| --- | --- | --- |
| D05a | Serveur local supervisé et résumé du snapshot | Validé et publié dans 94c0e6f |
| D05b | Registre, services, processus, incidents et mises à jour de l’état | Validé et publié dans 7a3aca0 |
| D05c | Graphes de classes et paquets Pyreverse full, navigation repliable | Validé et publié dans cd5a235 |
| D05d | Échanges observés sur MasterBus, horodatage et animation activable | Publié et validé sur le périmètre observé |
| D05e | Actualisation UML par demande de job | P0020 proposé, validation terrain attendue |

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
par le job terminé et vérifie leur manifeste v2. Cette route GET ne lance aucune analyse.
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
dans la liste. Le bouton Actualiser (D05e) demande un nouveau job full ; le parcours manuel reste disponible.
L’interface affiche les révisions et empreintes disponibles dans le manifeste.
Les fichiers locaux restent modifiables par le compte système.

La lecture des DOT est bornée à 8 MiB par fichier, 12 000 nœuds et 60 000
relations par graphe. Les formes DOT non reconnues sont refusées.
20/12/2026 — E0008/P0016 : une déclaration exacte répétée est dédupliquée.
Les déclarations contradictoires ordinaires restent refusées. Pour les seuls
types de classe `__astroid_synthetic.*`, conserver jusqu'à 32 variantes de
déclaration distinctes, sans fusionner les membres ni attribuer les relations
à une variante : le DOT ne les distingue pas. Le détail signale l'ambiguïté.
Les identifiants de classe sans module de forme `.ndarray` gardent leur nom
exact ; pas de paquet inventé. Le plafond de 12 000 inclut les déclarations
répétées. Protections d'accès et de chemin inchangées. La lecture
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


## D05e — actualisation UML proposée (20/12/2026)

20/12/2026 — Contrat validé par Nicolas, P0020 proposé. Une seule commande `master web` et une seule interface évolutive. Le lien privé actuel authentifie l'opérateur du compte local (pas son identité humaine). `LocalWebAuthorization` vérifie les droits explicites `supervision.read` et `uml.refresh` ; aucune autorisation vide. Pas de compte distant ni nouvelle commande CLI.

- `POST /api/uml/refresh` : Bearer local, Host et Origin exacts, refus inter-origines, JSON vide borné, aucun chemin/module/commande/argument fourni. HTTP 202 avec UUID accepté (ou réutilisé), 409 refus, 503 admission non confirmée. GET de graphe et rapports protégés inchangés.
- Le serveur utilise un client `web_uml` distinct, avec la route unique `masterservice.uml.refresh`. MasterService vérifie la source et relaie `module.uml.refresh` ; le contrôleur vérifie le relais et l'acteur, fixe source = racine app_core, mode full, commande Pyreverse, puis utilise l'admission générale et les slots. Pyreverse full ajoute la MasterLib active. Aucun lancement direct par HTTP. Aucun droit générique ajouté au profil web.
- Le consommateur du contrôleur sérialise les demandes ; un job `uml.refresh` admis non terminal est réutilisé (UUID commun), y compris après relance du serveur web. Les jobs manuels restent distincts et le verrou de module reste applicable. Un job terminal n'empêche pas une nouvelle demande. Pas de garantie d'idempotence durable après fin/arrêt du noyau (D21).
- Le tag d'action contrôlé est projeté par ServiceIhm ; suivi du même snapshot partagé, y compris si l'actualisation générale est désactivée pendant un job visible. Aucun pourcentage estimé. Chargement du dernier rapport terminé à l'ouverture, sélection automatique du nouveau job full terminé, historique manuel ; l'ancien graphe reste visible si l'analyse ou la lecture suivante échoue. Erreur/bus indisponible : pas de résultat inventé ni relance POST automatique. Web relancé : nouveau lien, registre du noyau encore présent. Pas de récupération de rapports absents du registre après redémarrage du noyau.
- Preuve : test HTTP réel (refus sans authentification/origine correcte, payload libre, double demande même UUID, relance serveur web, deux sources, échec réel et ancien rapport protégé), test des profils sur broker réel, tests du routeur et contrôleur, quatre tests du script JavaScript dans une fixture DOM. Chromium exécutable absent dans l'environnement isolé : validation visuelle ThinkPad nécessaire. `node --test tests/test_web_uml_ui.cjs` facultatif, sans dépendance npm ; aucune dépendance runtime ajoutée.

La séparation des futures identités, YubiKey et autorisations est consignée dans [la fiche sécurité](../masterbus/MASTERBUS_SECURITE.md#horizon-authentification-et-identités). Le titre app_core et les panneaux relèvent de D05f.

## D05f — modélisation de l'application proposée

20/12/2026 — Nicolas souhaite une carte de l'application, distincte de l'UML du
code. Renommer « Échanges MasterBus » en « Modélisation de l'application » et
placer ce panneau avant « UML du code ». Titre de page/onglet : nom réel de
l'app_core donné par l'instance ; jamais une constante ReineRouge. Deux panneaux
verticaux indépendants, extensibles/repliables (onglets possibles ultérieurement).
Ne pas perdre les sélections au repli ; suspendre l'animation/les lectures
inutiles lorsque le panneau est fermé.

- **Structure** : carte stable de tous les composants et sous-composants connus
  du registre (kernel, transport/broker, services, threads, contrôleurs, modules,
  jobs, app_core), hiérarchisés selon liens/identifiants vérifiés, repliables,
  y compris ceux au repos. Montrer les acteurs non inscrits séparément, sans
  inventer leur identité ni des instances. Le DOT complète la description du
  code, ne prouve pas une instance ou un lien vivant (D13 si nécessaire).
- **Animation** : superposer les événements corrélés du MasterBus à la carte.
  Exemple demandé : ReineRouge ou « UTILISATEUR / CLI master » → MasterBus →
  traitement admis/supervisé → MasterModule → Pyreverse ; faire pulser noeuds et
  liens réellement observés. Distinguer origine CLI vérifiée (pas preuve d'une
  action humaine) et origine app_core vérifiée ; sinon origine inconnue. Ne pas
  simuler les sauts absents, ni confondre mise en boîte, retrait, traitement,
  démarrage de job et fin. Corréler trace_id/causalité et job_id lorsque présents.
  Afficher perte/éviction, génération et fraîcheur ; distinguer vue logique et
  processus/threads. Garder filtres et historique bornés, pas de suivi par ligne.
- **Validation** : carte présente au repos après démarrage ; rejouer un vrai job
  CLI puis, si autorisé, un vrai appel programmatique app_core, vérifier les
  parcours prouvés et l'inconnu, erreurs et arrêt/reprise. Animation activable,
  charge maîtrisée (référence D17), pas de pilotage général.

### Horizon LLM — complément d'idée, non engagé

Fournir au futur LLM/cortex spécialisé une vue croisée du code versionné et du
manifeste Pyreverse (statique), du snapshot du registre (état), des traces bornées
(échanges observés) et du contexte technique AIContext. Expliquer le comportement,
diagnostiquer et proposer des pistes instrumentées (D13) ou des patchs à valider ;
citer commit/empreinte, révision, séquence et job_id ; distinguer observations,
hypothèses et inconnues dues aux pertes. Analyse seule au départ, pas d'accès
aux secrets/payloads non autorisés ni de commandes ou patchs automatiques.
D20 avant premier LLM intégré ; D19 et choix du moteur restent des chantiers séparés.

## Historique avant P0020

> ["
>
> La page affiche les données de supervision en lecture seule. Elle ne permet pas
> encore de commander les services.
>
> Le navigateur ne reçoit aucun droit de commande.
>
> par le job terminé et vérifie leur manifeste v2. Il ne lance aucune analyse.
>
> Relancer Pyreverse full pour obtenir un nouveau job visible.
>
> ## Étapes prévues
>
> | D05d | Échanges observés sur MasterBus, horodatage et animation activable | Patch préparé, validation locale attendue |
>
> Le bouton « Actualiser » soumet un seul job Pyreverse full pour l'app_core actif
> et la MasterLib utilisée par son instance. Le périmètre est résolu côté serveur,
> jamais fourni par le navigateur sous forme de chemin ou commande libre.
> Passer par MasterService/MasterBus et l'admission supervisée MasterKernel.
> Prévoir un droit local dédié, authentifié et distinct du profil de lecture ;
> POST explicite, refus inter-origines, anti-doublon côté serveur (y compris
> plusieurs onglets), corrélation job_id et état réel. Afficher attente, exécution,
> fin ou erreur sans pourcentage inventé. Conserver le dernier graphe valide en cas
> d'échec, sélectionner automatiquement le nouveau job terminé et conserver le choix
> manuel des jobs de l'instance. D01/D02/D18 avant cette nouvelle action.
> Aucune extension de droit par P0016.
>
> "]
