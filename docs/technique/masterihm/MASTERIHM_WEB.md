---
id: "masterihm_web"
title: "IHM web de supervision MasterLib"
description: "Serveur web local, registre, UML, traces, modélisation, permissions et cadrage du diagnostic général."
category: "technique"
role: "reference_technique"
shared: false
component: "masterihm"
---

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

La page observe l’instance ; seules les actions dédiées UML (D05e) et contrôle global de trace (D05f.3) sont autorisées. Elle ne pilote pas les services en général.

## D05b — registre et actualisation

Le serveur web s’abonne une fois aux changements et aux métriques de ServiceIhm.
Il charge un snapshot initial, applique les révisions avec `SnapshotSync` et
recharge l’état après un écart ou une reconnexion. Les onglets lisent ce cache.
Une interruption laisse le dernier état visible avec un avertissement de
fraîcheur. Les mesures de processus proviennent de ServiceIhm.

La page présente l’arbre du registre, les PID, TID, PPID, états, relations,
mesures CPU/RAM et incidents. Les branches peuvent être repliées.
P0025 : un seul lecteur HTTP partagé par les rubriques visibles interroge le
snapshot toutes les cinq secondes, avec retour progressif à 30 secondes après
échec. Le registre a sa propre actualisation automatique ou manuelle ; les
autres vues ouvertes restent indépendantes. Une réponse conditionnelle 304
redistribue le dernier cache confirmé aux vues demandeuses. Voir D05f.4a.
Le navigateur ne reçoit aucun jeton MasterBus. Les actions HTTP UML et trace sont restreintes et demandent au noyau (voir ci-dessous).

## Étapes et périmètre

| Étape | Affichage | État |
| --- | --- | --- |
| D05a | Serveur local supervisé et résumé du snapshot | Validé et publié dans 94c0e6f |
| D05b | Registre, services, processus, incidents et mises à jour de l’état | Validé et publié dans 7a3aca0 |
| D05c | Graphes de classes et paquets Pyreverse full, navigation repliable | Validé et publié dans cd5a235 |
| D05d | Échanges observés sur MasterBus, horodatage et animation activable | Publié et validé sur le périmètre observé |
| D05e | Actualisation UML par demande de job | P0020 publié et validé terrain |
| D05f.1–2 | Inventaire structurel, registre et flux sur la carte | P0021–22 publiés et validés terrain |
| D05f.3 | Contrôle source du journal et réglages | P0023 publié et validé terrain |
| D05f.4a | Organisation de l’IHM et actualisation locale | P0025 publié, terrain observé |
| D05f.4b | Contextes versionnés | P0026 publié, job supervisé et CLI/app_core |
| D05f.4c | Diagnostic commun | Après D19c, D18 complément et D23, non implémenté |

Le graphe Pyreverse décrit les relations du code analysé. Le registre décrit
les éléments observés à l’exécution. Les traces MasterBus décrivent les échanges
effectivement enregistrés. La vue devra signaler les éléments inconnus et la
fraîcheur de chaque source.

Le traçage global démarre OFF (P0023). Lorsque le panneau est replié ou l'onglet masqué, seules les lectures et animations locales sont suspendues. Le choix global est distinct de cette pause locale.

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

Dans D05d historique, cocher « Animer les échanges » démarrait la lecture locale du journal D03 ; depuis D05f.3 le contrôle est global (voir contrat ci-dessous).
Chaque onglet part de la séquence courante puis lit les événements suivants.
Une impulsion représente une mise en boîte observée. Le retrait de la boîte
ne confirme pas l’exécution du gestionnaire. Les états de traitement viennent
des composants instrumentés. Les messages et leurs destinataires sont
consultables dans le tableau. En OFF le broker n'enregistre plus d'événements et la page ne lit que l'état global lors de contrôles espacés. Un onglet masqué met ses demandes en pause.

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
peut perdre des événements par éviction ; les transitions globales ON/OFF changent la génération.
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

Le cadrage initial ci-dessous est complété et précisé par D05f.1–3 ; l'inventaire ne se limite plus au registre.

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

### D05f.1 / P0021 — inventaire statique et navigation (20/12/2026)

Décision Nicolas : ne pas limiter cette carte au registre ou aux messages récents. Explorer toutes les briques codées, y compris les modules historiques, squelettes et composants inactifs, puis les sous-composants, fichiers, classes et méthodes. Les modules métier restent une catégorie distincte des sous-composants internes. Aucun nouvel état d'exécution ni deuxième registre.

- `GET /api/model` est une lecture authentifiée par le droit local existant `supervision.read`, Host/Origin inchangés, sans aucun paramètre ni chemin client. MasterKernel fixe le nom et la racine app_core au lancement du processus web. L'autre racine est la MasterLib **effectivement importée** : arbre src du clone ou paquets de la distribution installée ; jamais l'ensemble de site-packages. Les paquets non présents dans Pyreverse (notamment MasterContext) sont recensés indépendamment. Dans app_core, inclure notamment main.py et src, pas un seul paquet.
- `model.py` inventorie dossiers contenant du code, modules et présence simple de manifest.json, fichiers source et symboles Python par AST (fonctions, méthodes, classes et définitions imbriquées, même en branche conditionnelle). Les autres langages apparaissent au niveau fichier, pas de parseur de classes universel. Aucun import/exécution des fichiers analysés, aucune lecture des valeurs de configuration, des manifestes ni du corps renvoyé ; chemins relatifs et lignes seulement (les noms peuvent eux-mêmes être sensibles). Le manifeste présent n'est pas une validation du catalogue. Les symboles sont des déclarations lexicales, non des instances.
- Périmètre : packages MasterLib actifs et code app_core local, y compris modifications non commitées ; pas tests/docs/config/data/logs/reports/cache de premier niveau du projet, dossiers cachés, environnements/dépendances, build/dist, caches Python, liens symboliques ni fichiers spéciaux. Les scripts de développement hors src de MasterLib ne sont pas les composants du runtime. L'installation peut ne pas contenir tous les fichiers historiques du clone : ne pas inventer les absents. Aucune lecture des contenus non-Python ; nom de fichier/extension seulement. Liste d'extensions et exclusions dans model.py. Parcours par descripteurs POSIX et sans suivi de liens, budget souple 2,5 s, 20 000 entrées, environ 12 000 noeuds (parents conservés), 16 Mio lus / 512 Kio par source Python, profondeur 24, chemins relatifs bornés. Toute omission détectée est signalée ; aucune prétention à l'exhaustivité hors de ce périmètre ni photographie atomique du clone. Une syntaxe invalide reste visible comme fichier.
- Carte hiérarchique stable au repos, deux racines, branches cliquables et fil d'Ariane, recherche/pagination sans plafond arbitraire de composants visibles au sein de l'inventaire, légende de **composition structurelle seulement**. Actualisation manuelle, pas d'analyse périodique ni de job Pyreverse nécessaire ; le dernier inventaire est conservé si la demande échoue. Titre réel app_core reçu par HTTP, identité du snapshot en repli avant réception. Panneaux distincts repliables avec sélections conservées ; fermeture suspend la lecture/animation de la trace existante, reprise par curseur. L'analyse UML et ses droits sont inchangés. La vue circulaire de trace actuelle reste séparée sous la carte à titre transitoire.
- Tests : `test_web_model.py`, HTTP réel dans `test_web_ihm_local.py`, fixture JS `test_web_model_ui.cjs`. Nouveau module sans exécution, symboles imbriqués, sources historiques, symlinks, limites, refus HTTP, navigation/tri/pagination, conservation et pause sur repli. Terrain visuel attendu.

### D05f.2 / P0022 — registre et flux sur la carte unique (20/12/2026)

P0021 validé sur ThinkPad (14/14 Python, captures navigation et titre). P0022 propose la superposition sans autre registre ni mécanique d'état. Le snapshot partagé reste l'autorité ; la trace ne change aucun état de supervision.

- Vue d'ensemble permanente : MasterLib, branches MasterBoot (utilisateur/CLI), MasterIHM (interfaces) et APP_CORE nommé en parallèle, MasterBus au centre, autres paquets inventoriés en dessous. Navigation, recherche, pagination et UML Pyreverse indépendant conservés. Les libellés utilisateur désignent les points d'entrée techniques, pas l'identité authentifiée d'une personne.
- ServiceIhm projette des références relatives `model_ref` (scope + chemin) dans les entrées existantes. Identités réservées connues par type et nom ; rôle app_core renseigné par MasterKernel/ManagerSubprocess ; dossier issu du catalogue réellement chargé par ModuleController, hérité par le job et son processus si parent et module_id concordent. Un nouveau module conforme n'exige pas de règle dédiée. Pas de métadonnée complète, chemin absolu, token ni nouvelle permission. Une référence absente/ambiguë reste non associée.
- `model_projection.js` associe uniquement des chemins présents dans l'inventaire ; les classes/méthodes ne reçoivent pas l'état du processus par supposition. Les badges comptent les états exacts du registre par branche ; la fiche donne les états et états souhaités individuels, le parent de supervision, UUID du job, métriques par entrée si disponibles (aucune somme CPU/RAM entre processus/threads). Dernière projection conservée et signalée si connexion interrompue ; données datées, ni fraîcheur continue ni état dérivé d'un message.
- Le lecteur trace existant fournit les événements récents (30 s, 250 maximum) et conserve le journal consultable (600 événements côté navigateur, 120 lignes affichées). Identités bus vérifiées : routeur `masterkernel.service.manager.bus`, forwarder, services IHM, contrôleur, CLI, Rich, app_core, lecteurs web et sessions de job par UUID complet issu du registre. Pas de rapprochement lexical d'un ID inconnu ; autres nœuds/non associés/hors branche signalés. Projection sur le plus proche ancêtre visible, avec MasterBus comme passage pour les échanges vus par le broker. Au plus 40 flux distincts, dernier événement par paire, 30 impulsions fraîches de mise en boîte (halo animé et déplacement, désactivés avec préférence de mouvement réduit) ; agrégation et limites affichées. Rouge pointillé pour erreurs/refus/retraits : ne signifie pas livraison. Si deux extrémités sont dans la même branche, activité agrégée, pas de fausse flèche interne. Journal et filtres trace_id/identité/corrélation restent accessibles. Ni événements de classe arbitraires ni retransmission historique animée garantie.
- Le contrôle d'observation P0022 suspendait seulement le lecteur et l'animation. P0023 remplace ce comportement par l'action globale D05f.3 ci-dessous ; la fermeture du panneau reste une pause locale. Aucune modification des boîtes, des règles d'admission, de Pyreverse ou de ReineRouge.
- Tests : projections Python, scripts JS réels en fixture DOM, HTTP réel avec CLI et app_core autorisé (deux jobs Pyreverse full, correspondance module/job/processus et identités du bus), tests de régression. Le navigateur graphique n'est pas disponible dans l'environnement de préparation : placement des traits, lisibilité et fluidité à vérifier sur ThinkPad.

### D05f.3 — P0023 : contrôle global et réglages (21/12/2026)

P0022 publié et validé terrain (19/19 Python ; job CLI COMPLETED, captures de la carte, associations et activité). Captures : 158 fichiers, 101 classes, 698 fonctions/méthodes ; deux entrées non associées après le job, détails fermés. Une cause vérifiée dans le code : ManagerThread choisit le créateur réel, ici masterkernel.modules.bus, et garde sa relation au service contrôleur. P0023 rattache le thread de job à controller.py seulement si parent et relation concordent. Les inconnus restants ne sont pas devinés.

- Interrupteur unique « Traçage MasterBus (ON/OFF global) » : OFF par défaut sur nouveau noyau, état réel via GET /api/trace ; POST /api/trace/set authentifié (même origine, seul booléen enabled). MasterService demande au noyau ; le noyau décide, seul le broker modifie le journal. Confirmation obligatoire, contrôle désactivé pendant demande ; refus ou incertitude signalés, réconciliation par lecture. Les autres onglets voient l'état réel au prochain relevé. Ne jamais fermer ni purger les boîtes de messages.
- Toute transition réinitialise le journal et le curseur (nouvelle génération), pas les états réels du registre. Recliquer le même état est idempotent. Aucun historique de OFF, et pas de garantie de conserver toutes les étapes à la frontière. Réinscription non nécessaire pour les clients courants ; dernière décision confirmée conservée lors d'un redémarrage du broker uniquement. Voir [trace](../masterbus/MASTERBUS_TRACE.md).
- Réglages locaux proposés : actualisation trace 1/2/5 s (1 par défaut), fenêtre visible 10/30/60 s (30), déplacement des impulsions 250/500/800 ms (800). Niveaux par navigation déjà en place, filtre supervision et dernier état par destinataire conservés. Limites 600 événements, 250 récents, 120 lignes et 40 flux toujours applicables. OFF : vérification d'état espacée à 5 s si panneau ouvert, pas de flux d'événements. Repli ou masquage : pause locale, jamais de commande globale implicite. Les flèches entre cartes de même rang contournent les cartes intermédiaires ; lisibilité réelle à valider sur ThinkPad.
- Tests IPC/HTTP et DOM : autorisations, OFF/ON/OFF sans reconnexion des clients, deux relances broker, journal vide, file pleine inchangée, générations et réglages. Benchmark comparatif distinct du débit/rendu navigateur. Terrain attendu : activer, lancer un job, couper, vérifier le registre et UML opérationnels puis ouvrir un second onglet ; vérifier OFF/ON et réglages, tester repli et reprise. Voir [Benchmark](../mastermodule/benchmark/BENCHMARK.md).
- Nouveau module conforme : le runtime MasterModule enveloppe déjà execute par bus.processing, et le broker trace le routage pour tous les destinataires. Le résultat réel et les états de job restent dans le registre/résultats. Les méthodes internes, KernelBus et les traitements app_core non instrumentés ne sont pas automatiquement observés : D13 instrumentation ciblée, activable et mesurée plutôt que code de trace dupliqué dans chaque classe. À terme, analyse LLM après D20, à partir de la structure complète, du code versionné, états, traces, incidents et Benchmark ; aucune action non autorisée. Outils à la demande : Pyreverse, Benchmark, contexte et futurs modules, via admission existante ; pas de nouvelle commande générique depuis cette carte.

21/12/2026 — P0023 publié : captures ThinkPad, trace ON avec filtre supervision, fenêtres et cadence, jobs CLI/UML effectifs ; 158 fichiers, 102 classes, 705 fonctions/méthodes, aucune entrée non associée sur les captures et aucun incident récent dans Rich. Certaines flèches restent visuellement masquées par les cartes ; ne pas assimiler une absence de flèche à une absence de message.

## D05f.4 — Diagnostic général et contextes

21/12/2026 — Accord sur un mécanisme commun, cadrage à développer en trois patchs. Pas de fonctionnalité nouvelle apportée par P0024.

### D05f.4a — organisation IHM (P0025 publié)

Titre de l'application active conservé. En tête : commandes globales, puis « Diagnostic général » (OFF : une ligne ; ON : panneau de progression). Le registre local devient une rubrique repliable avec ses propres contrôles d'actualisation manuelle et automatique, synthèse instance compacte en grille de plusieurs colonnes sans perte d'information (application, noyau, PID, nœud, processus actifs, moniteurs Rich, CPU, RAM utilisée/totale, révision, fraîcheur) au-dessus de l'arbre détaillé. Rubriques repliables par famille : registre, modélisation, UML, incidents, performances, contextes/rapports à mesure de leur disponibilité. Modélisation avant UML. Repli = pause de lecture locale, pas arrêt du diagnostic. Ne pas présenter de commande inactive comme opérationnelle ; préserver sécurité, fonctions existantes et Rich. Vérifier DOM, états/provenance, navigation et rendu ThinkPad.

21/12/2026 — P0025 (base P0024 publiée) : titre existant, contrôle global de
trace en tête, ligne de diagnostic non actionnable et explicitement indisponible
jusqu’à la réalisation de D05f.4c. Registre, modèle, UML, incidents et performances sont des
rubriques repliables. Registre/modèle/UML ouverts par défaut ; incidents et
performances initialement repliés. Les rapports/contextes seront ajoutés quand
leurs sorties existent (P0026/27). Aucun bouton de diagnostic simulé.

- `app.js` conserve un seul cache HTTP et un seul timer, protège la requête en
  vol et garde ETag/authentification, backoff et disponibilité. La synthèse du
  registre conserve les 11 champs en grille responsive ; sa copie affichée
  reste figée en mode manuel, y compris les métriques et interactions de l'arbre.
  Les autres panneaux ouverts peuvent continuer leurs lectures. L'ouverture ou
  l'actualisation manuelle reprend sur le snapshot confirmé (304 inclus), sans
  modifier le choix automatique local. Les incidents et mesures ne sont rendus
  que si ouverts ; la rubrique performances présente CPU et RAM de l'hôte via
  ServiceIhm, pas un Benchmark ni une mesure agrégée de l'instance.
- `uml.js` suspend la consultation et le chargement DOT au repli/masquage ; une
  demande déjà transmise ne s'annule pas et le vrai état de job est relu à la
  reprise. Navigation et graphe précédent conservés tant que valables. Le
  contrôle global de trace déplacé en tête conserve exactement le mécanisme de
  confirmation existant : désactivé si la modélisation est repliée, état signalé
  en pause, réouverture nécessaire pour vérifier/piloter. Aucune action ON/OFF
  implicite, même si le panneau est replié durant une demande explicite.
- Quand toutes les vues abonnées sont repliées (ou l'onglet masqué), aucune
  actualisation périodique locale supplémentaire ; une requête déjà en vol peut
  se terminer sans rendre les vues repliées. Ni le kernel, ni ServiceIhm, ni le
  broker, ni les jobs, ni la console Rich ne s'arrêtent. La fraîcheur, les valeurs
  inconnues et les erreurs restent explicites. Pas de nouveau profil, API, job,
  processus ou dépendance. Test DOM simulé et HTTP réel, rendu graphique ThinkPad
  à valider.

### D05f.4b — contexte (P0026 publié, D19a)

P0026 publie `master context` et la demande app_core autorisée via le même job déclaré `context.build`. Les deux Markdown sont des artefacts du job, consultables par les mécanismes existants ; aucune action/export web nouvelle ici. Voir [contrat et preuves](../mastercontext/MASTERCONTEXT.md#d19a--adaptateur-job-et-contextes).

### D05f.4c — diagnostic commun (après D18 complément et D23)

`master diag` lance un diagnostic complet de l'instance active ; le bouton web « Diagnostic général » demande exactement la même action et l'app_core peut la demander par contrat autorisé. L'IHM ne lance ni shell ni processus de collecte : demande dédiée authentifiée via MasterService/MasterBus, décision et supervision MasterKernel. Un coordinateur de diagnostic avec identifiant/corrélation commun orchestre les jobs déclarés (Pyreverse full, MasterContext, Benchmark et futurs outils explicitement admis) ; éviter de bloquer un créneau de job en attendant ses propres sous-jobs. Anti-doublon et délai borné. Aucun lancement arbitraire de module ni demande de chemin libre depuis le web.

- Début : instantané avant charge, identité d'instance, versions/commits, état local et sources utilisées ; démarrer toutes les familles d'observation nécessaires et la trace source ON, sans effacer le journal si déjà ON. Réserver le contrôle de trace pendant la collecte (conflits signalés). Collecter progressivement la trace corrélée (anneau 4096, générations, sauts/pertes et limites visibles), les incidents et évolutions du registre ; capturer structure et références de composants. Ne pas inventer d'observation des fonctions internes.
- Exécuter les vrais jobs déclarés : UML classes/paquets DOT pour les deux sources, manifestes et artefacts ; contextes séparés ; Benchmark réel avec mesures initiales au repos, pendant charge diagnostique et retour au repos, distinguer charge du diagnostic et fonctionnement normal. Capturer état final et erreurs. Rétablir l'état de trace et les réglages d'observation antérieurs après succès, échec ou annulation, sans passage OFF si déjà ON. Reprise broker : générations et pertes explicites ; nouveau noyau démarre OFF. Ne pas promettre récupération de données perdues lors d'un crash.
- Sorties proposées : exactement trois fichiers utilisateurs par diagnostic, `context_masterlib.md`, `context_app_core.md`, `diagnostic.zip`. ZIP : synthèse lisible, manifeste d'identité/provenance/horodatage, état initial/final du registre et métriques, incidents, inventaire structurel complet, liaisons et flux observés, traces bornées avec lacunes, résultats Benchmark et UML DOT/SVG existants ; résultats et limites de chaque étape. Inclure toutes les familles disponibles, pas tous les fichiers du disque. Écarter secrets, jetons, données métier sensibles, payloads et logs bruts ; filtrer et borner les exports, téléchargement local autorisé uniquement et conservation selon D18/D22. Signaler toute sortie manquante ou erreur, ne pas annoncer un succès complet si partiel.
- IHM : suivre le vrai diagnostic en cours, y compris lancé par CLI/app_core. Déplier le panneau quand ON, montrer étapes (attente/en cours/résultat/erreur), identifiants de jobs, durées et artefacts disponibles ; activer les observations nécessaires, afficher sans inventer de progression. OFF hors session = une ligne ; distinguer repli, demande d'annulation et état terminal confirmé par le noyau. Annulation/échec conserve résultat partiel et restaure les choix précédents ; aucun contrôle de trace concurrent ne doit être écrasé silencieusement.
- 21/12/2026 — Décision Nicolas : annulation strictement limitée à la session de diagnostic et aux jobs qu’elle a soumis, sans blocage ou arrêt de l’APP_CORE ni des jobs indépendants. D18 complément et [D23](../mastermodule/MASTERMODULE.md#d23--progression-générique-des-jobs) prérequis. Le coordinateur n’occupe pas de slot module en attendant ses sous-jobs. Progression globale selon unités/étapes réelles, état indéterminé si non mesurable ; barre CLI et panneau web, pourcentage dans État sur sa ligne d’exécution Rich et sur les lignes [job] en cours. Objectif de durée : plafond de 10 min, mesures de référence et retour (5 s), fenêtres en charge de 30 s ; paramètres à confirmer par essais et politique bornée. Aucun partage d’état concurrent de trace écrasé.
- Validation : trois points d'entrée et même contrat, un seul diagnostic concurrent, états/progression réellement issus du registre et des jobs, contrôle de trace initialement ON et OFF, interruption/reprise/arrêt, échecs partiels, sécurité/redaction, cohérence des fichiers et mesures, regression UML/Rich et consommation de ressources. Les paramètres de durée, format du manifeste, droits et rétention devront être fixés avant implémentation.

## Horizon LLM — complément d'idée, non engagé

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

## Historique avant P0022

> ["
>
> ### D05f.2 / D05f.3 — suites approuvées, non implémentées
>
> - P0022 prévu : projeter directement les états et métriques du registre existant via le snapshot partagé (comme Rich), sans inventer des états pour les composants non inscrits. Association identités explicites et relations réelles ; conserver les inconnus séparément. Acteur utilisateur/CLI, IHM et app_core nommé en parallèle communiquent via MasterBus ; le noyau supervise. Animation des messages corrélés par trace_id/job_id sur les branches, agrégation au niveau replié, légendes distinctes de structure, supervision et flux. Faire vérifier l'exemple demande CLI puis demande app_core autorisée vers Pyreverse ; aucun chemin supposé.
>
> "]

## Historique avant P0023

> ["
>
> La page observe l’instance ; D05e ajoute exclusivement l’action UML autorisée. Elle ne pilote pas les services en général.
>
> L'action HTTP UML D05e est restreinte et demande au noyau (voir ci-dessous).
>
> | D05e | Actualisation UML par demande de job | P0020 proposé, validation terrain attendue |
>
> L’animation sera désactivée par défaut. Quand elle est coupée, la page cessera
> de demander les traces destinées à l’animation. La journalisation propre à D03
> restera indépendante de cet interrupteur.
>
> Cocher « Animer les échanges » démarre la lecture locale du journal D03.
>
> Décocher l’option arrête les demandes de trace.
> Un onglet masqué met également ses demandes en pause.
>
> peut perdre des événements par éviction et reste indépendant de l’interrupteur.
>
> ### D05f.3 — suite approuvée, non implémentée
>
> - P0023 prévu : **un contrôle ON/OFF** utilisateur pour l'observation ; ambition validée de désactiver aussi l'enregistrement à la source via action dédiée arbitrée par le noyau (contrat et comportement des autres consommateurs à cadrer). Actuellement le journal borné de 4096 événements en mémoire du broker est distinct des boîtes de messages et reste actif même sans IHM. Préserver la livraison, le registre et l'observation statique ; signaler les discontinuités, ne pas inventer les traces manquantes. Vérifier la notification des clients (le profil actuel de trace est reçu à l'inscription), la reprise, les autres lecteurs et les coûts via Benchmark. Fréquence de lecture réglable, vitesse/filtres et niveaux de détail ; ne pas modifier la réception événementielle du bus pour régler le navigateur.
>
> Le contrôle d'observation suspend le lecteur et l'animation du navigateur (panneau fermé/onglet masqué : pause avec curseur conservé ; désactivation : réinitialisation de la vue). Le journal du broker reste actif : **D05f.3/P0023** traitera l'arrêt à la source et les mesures. Pas de modification des boîtes, de la sécurité, des règles d'admission, de Pyreverse ou de ReineRouge.
>
> "]

## Historique avant P0024 (21/12/2026 — non actif)

> ["
> | D05f.3 | Contrôle source du journal et réglages | P0023 proposé, validation terrain attendue |
> "]

## Historique avant P0025 (21/12/2026 — non actif)

> ["
> L’actualisation automatique interroge le serveur toutes les cinq secondes
> lorsque l’onglet est visible. La case permet de l’arrêter et le bouton conserve
> l’actualisation manuelle. Après des erreurs HTTP, le délai augmente jusqu’à
> 30 secondes. Une réponse conditionnelle évite de retransmettre un état inchangé.
> | D05f.4a–c | IHM, contextes et diagnostic commun | Cadrage P0024, non implémenté |
> ### D05f.4a — organisation IHM (P0025 prévisionnel)
> "]

## Historique avant P0026 (21/12/2026 — non actif)

> ["
> | D05f.4a | Organisation de l’IHM et actualisation locale | P0025 proposé, terrain à valider |
> "]

> ["
> | D05f.4b–c | Contextes et diagnostic commun | Cadrage P0024, non implémenté |
> "]

> ["
> ### D05f.4a — organisation IHM (P0025 proposé)
> "]

> ["
> ### D05f.4b — contexte (P0026 prévisionnel, D19a)
> "]

> ["
> `master context` et la demande app_core autorisée utilisent le même job déclaré de MasterContext ; deux fichiers Markdown distincts, sans LLM, fidèle au mécanisme existant. Voir [contrat](../mastercontext/MASTERCONTEXT.md#d19a--adaptateur-job-et-contextes). Tester vrai noyau, catalogue, CLI et app_core, périmètres, artefacts et annulation.
> "]
