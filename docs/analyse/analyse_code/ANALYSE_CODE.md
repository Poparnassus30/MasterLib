---
id: "analyse_code"
title: "Analyse du code et des contrats — MasterLib"
description: "Constats de revue du code, fonctionnement actif, contrats, points de pression et preuves datées."
category: "analyse"
role: "analyse_code"
shared: false
---

# Analyse du code et des contrats — MasterLib

2026-12-19 — P0008-r2 : document propre à MasterLib. Les observations et références croisées antérieures restent des preuves datées ; les évolutions métier relèvent du dépôt ReineRouge.

2026-12-19 — Intégration de la revue préparée le 18 décembre. Bases documentaires courantes : MasterLib `6b4ab4969ab692b2af8aea437c12705a3577edb7` et ReineRouge `80d12270d3b5b9ac608ed4afad08d558da3e1e8d` (P0001 signé et vérifié). Les arbres de ces commits correspondent exactement aux patchs de reclassement appliqués aux bases ci-dessous ; aucune source, configuration ou test n’a changé. Les constats et résultats de la revue restent ceux du 18 décembre, pas de nouveaux tests exécutés le 19. P0002 ne clôt aucun diagnostic fonctionnel.

## Revue du 18 décembre 2026 — référence avant D17

| Dépôt | Commit exact analysé | Arbre Git vérifié | Fichiers suivis |
| --- | --- | --- | ---: |
| MasterLib | [fab22ac741981bbe7f901b5c06582b1c41d57378](https://github.com/Poparnassus30/MasterLib/tree/fab22ac741981bbe7f901b5c06582b1c41d57378) | `bf2710dd5c3e05a764ac3a13c5f6d391885e8d6b` | 191 |
| ReineRouge | [994cd1f851f2c49c8379cd8319c3cc60525ac667](https://github.com/Poparnassus30/reinerouge/tree/994cd1f851f2c49c8379cd8319c3cc60525ac667) | `6aeb2f81ff442ecfe6737afbee420e512b82da4b` | 7 |

198 fichiers (sources, ressources, documentation, tests, code historique) ont été récupérés ; les empreintes des blobs et les arbres reconstitués correspondent aux deux commits. L'analyse détaillée porte sur les parcours actifs, les contrats et tests associés ; elle ne prétend pas valider exhaustivement tous les anciens modules, les futurs traitements IA ou tous les scénarios dégradés. Les chemins ci-dessous sont relatifs au dépôt indiqué, aux révisions ci-dessus.

La méthode de travail est [METHODE_PATCHING.md](../methodes/METHODE_PATCHING.md). Le diagnostic D01 à D18 et ses limites initiales restent dans l'[archive alpha-4](../archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md), l'état courant dans [CARNET_ROUTE.md](../suivi/CARNET_ROUTE.md), la preuve du parcours historique dans [CARNET_ROUTE_SUPERVISION_WEB.md](../suivi/CARNET_ROUTE_SUPERVISION_WEB.md), et les changements dans [SUIVI_PATCHS.md](../suivi/SUIVI_PATCHS.md). Les constats datés ci-dessous restent une référence historique même si le code évolue.

### 1. Cartographie du fonctionnement actif

```mermaid
flowchart TD
  CLI[MasterBoot CLI] --> KR[Kernel / runtime]
  CLI -. contrôle local .-> KB[KernelBus / transport IPC]
  subgraph K[Processus MasterKernel]
    KR
    KB --> REG[Registre système]
    SYS[System / gestionnaires] --> REG
    MS[MasterService : routeur]
    MC[ModuleController]
    SI[ServiceIhm : bus, notify, metrics]
    SI --> REG
  end
  KR --> B[Processus broker MasterBus]
  KR --> APP[Processus app_core ReineRouge]
  KR --> J[Processus job Pyreverse]
  KR --> W[Processus IHM web]
  APP <--> B
  MS <--> B
  MC <--> B
  J <--> B
  SI <--> B
  W <--> B
  R[Rich : observateur externe] <--> B
  N[Navigateur local] <--> W
```

Les liens de supervision représentent le cycle de vie, les liens avec le broker les échanges de messages. Le KernelBus n'est pas le MasterBus. Le routeur et le contrôleur utilisent le broker, pas un appel direct de ReineRouge au module. Le schéma n'est ni un UML exhaustif ni une mesure de trafic.

| Brique active | Fichier de référence MasterLib | Contrat à préserver |
| --- | --- | --- |
| CLI / boot | `src/masterboot/cli.py`, `controller.py` | `ProjectController.start/stop/status/reboot`, préparation du workspace, attente du noyau et de ses services, vérification PID et arrêt des enfants/observateurs du projet. `update` et `upgrade` non implémentés. |
| Runtime noyau | `src/masterkernel/runtime.py`, `kernel/masterkernel.py` | Charge `System`, registre et `Kernel`. Identifie `src/app.py` sans importer le métier dans le Kernel ; lance et supervise app, broker, web et gestionnaires. Boucle de supervision à 0,25 s nominale ; arrêt ordonné et journalisation. |
| KernelBus | `src/masterkernel/kernel/kernel_bus.py`, `src/masterservice/transport/ipc/transport_ipc.py` | Circuit local de contrôle : `kernel.ping`, `kernel.status`, `registry.snapshot`, `kernel.shutdown`. Le transport KernelBus est distinct de celui du broker. |
| Registre / gestionnaires | `src/masterkernel/system/system.py`, `system_registre.py`, `system_subprocess.py`, `system_thread.py` | Identité, PID/PPID et TID, état désiré/réel, relations, erreurs, notifications de changements ; création, suivi et arrêt des processus/threads. Ne pas déduire le succès d'un seul état projeté. |
| MasterBus | `src/masterbus/runtime.py`, `broker.py`, `client.py`, `envelope.py` | Broker en processus enfant ; sessions IPC de réception bloquante, boîtes par identité, publication multicast, envoi, réponse corrélée, wake/close, réinscription. Ne pas confondre réception IPC et fin du traitement. |
| Droits / trace | `src/masterbus/security.py`, `trace.py` | Jetons HMAC d'identités et profils de routage, vérification de réponse ; `trace_id`, `causation_id`, `correlation_id`, `job_id`, journal borné, curseurs/session et pertes explicites. Le journal ne contient pas le corps des messages. |
| Routeur | `src/masterservice/masterservice.py` | Deux identités clientes (consommateur et forwarder). Distingue acteur initial et relais, valide/transmet les demandes publiques via broker, corrèle et renvoie la réponse. |
| Catalogue / contrôleur | `src/mastermodule/catalog.py`, `manifest.py`, `controller.py`, `client.py` | Découverte sans exécuter les modules ; acceptation/refus, création UUID et entrée job, slots, lancement supervisé et attente READY, commande, résultat, état terminal et évènement. Consultation via MasterService. |
| Runtime module | `src/mastermodule/runtime.py`, `module_logging.py`, `module/module_pyreverse/` | Charge uniquement le point d'entrée déclaré avec `execute(payload, logger=...)`, traite le job puis répond et s'arrête. Pyreverse quick/full, provenance v2 et artefacts. Aucun deuxième module historique n'est actuellement pris en charge par le contrôleur. |
| ServiceIhm / Rich | `src/masterihm/service_ihm.py`, `synchronization.py`, `console/kernel_ihm.py` | Trois workers supervisés, notifications sur changements du registre/incidents, projection et métriques séparées. `SnapshotSync` reprend après saut, nouvelle génération ou reconnexion. Rich est un lecteur externe, enregistré par PID et heure de création. |
| IHM web | `src/masterihm/web/`, `src/masterihm/service_ihm.py` | HTTP local supervisé, lecture `web`, trace `web_trace`, action dédiée `web_uml` (P0020) ; abonnement partagé, cache ETag, lecture DOT et demande bornée par MasterService/ModuleController. |
| Configuration | `src/masterkernel/system/system_config.py` | Configuration locale, détection/changement, état du watcher et codes d'incident ; limites de relecture D10. |
| Packaging | `pyproject.toml`, `src/masterboot/scripts/`, `templates/`, `tests/test_packaged_resources.py` | Points d'entrée `master` et `masterboot`, ressources et scripts packagés, installation hors dépôt, dépendances. |

**Code métier ReineRouge :** [`src/app.py`](https://github.com/Poparnassus30/reinerouge/blob/994cd1f851f2c49c8379cd8319c3cc60525ac667/src/app.py) est le point d'entrée actif. Il lit le PID du Kernel propriétaire, se connecte au bus avec les informations injectées au lancement, consomme les messages sur un thread bloquant et les transmet à sa file d'instructions principale. Les requêtes reçues ont une réponse `not_implemented` ; aucun traitement cognitif n'est implémenté dans cette boucle. L'ancien `main.py` est un prototype conservé ; `masterboot/kernel_launcher.py` et `masterkernel/kernel/kernel_module.py` contiennent également des mécanismes historiques, distincts des parcours actifs ci-dessus. Les packages réseau, nœuds, stockage, certains services/modules importés ou squelettes ne sont pas déclarés opérationnels par leur seule présence dans l'arbre.

### 2. Contrats d'échange et de cycle de vie à protéger

| Parcours | Flux principal |
| --- | --- |
| Démarrage | CLI → ProjectController → `masterkernel.runtime` → `Kernel` → broker MasterBus prêt → ServiceIhm, ModuleController, MasterService, app_core et serveur web selon leurs conditions de disponibilité. |
| Soumission | Client autorisé → `masterservice.module.job.submit` (MasterService) → `module.job.submit` (ModuleController) → acceptation/UUID → processus module → `module.runtime.ready` → `module.job.execute` → réponse corrélée → évènement `module.job.completed` ou `module.job.failed`. |
| Consultation | Client autorisé → `masterservice.module.job.status` → `module.job.status` → état du job encore dans le registre ; une notification perdue ne vaut pas échec du job. |
| État de supervision | Registre/incidents → dirty flag → notifier réveille le lecteur ServiceIhm → projection stable → `ihm.snapshot.changed` ; `ihm.snapshot` pour l'état initial et la resynchronisation. |
| Mesures | Worker métriques autonome → `ihm.metrics`, séquence propre, références stream/révision d'état. Ne pas faire évoluer la révision applicative sur le seul passage du temps. |
| Observateurs web | WebSnapshotFeed reçoit le bus une fois pour tous les onglets ; `/api/snapshot` sert le cache et son ETag. `/api/uml?job_id=...` lit les rapports du job autorisé ; `/api/trace` suit un curseur. |
| Arrêt | `kernel.shutdown` par contrôle local → arrêt web, MasterService, ServiceIhm et ModuleController → arrêt des processus gérés, broker et transport → finalisation threads et registre. L'absence réelle de descendants et les incidents comptent autant que la ligne STOPPED. |

Contrats publics spécialisés : [sécurité](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterbus/MASTERBUS_SECURITE.md), [trace](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterbus/MASTERBUS_TRACE.md), [resynchronisation](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_SYNCHRONISATION.md), [IHM web](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md), [utiliser MasterLib](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterlib/UTILISER_MASTERLIB.md). Le code source au SHA analysé fait foi en cas d'écart avec un ancien texte. Relire le contrat au nouveau SHA avant modification.

### 3. Paramètres et points de pression relevés avant D17

| Mécanisme actuel | Paramètre constaté / référence dans le code |
| --- | --- |
| Boîte par identité | 1 000 messages par défaut, `MasterBusBroker.__init__` / `_enqueue` ; le refus est observable. |
| Journal de trace | 4 096 événements par défaut, `MasterBusBroker` / `BusTraceJournal`; journal et index des états bornés, éviction et gap. |
| Lecture trace | Journal : 1 à 500 événements, réponse bornée vers 512 Kio ; lecteur web : 100 événements/page, expiration du lecteur après 5 s d'inactivité. |
| Transport IPC | 1 Mio par message (`MAX_MESSAGE_BYTES`), borne de 64 sessions/travailleurs simultanés en transport concurrent par défaut. |
| Requêtes en attente du broker | Maximum 16 384 ; expiration après 3 600 s lors des opérations de routage, `_send`. |
| Job | Quatre jobs admis (`MAX_CONCURRENT_JOBS`), sérialisation des exécutions d'un même module par verrou dans `_run_job`. Admission et nombre de processus exécutants ne sont pas la même mesure. |
| Publication métriques | 1 s nominale ; la fraîcheur se vérifie indépendamment de la date du snapshot. |
| Actualisation web | 5 s nominales avec actualisation automatique (backoff/onglet masqué) ; trace activée : 750 ms si pages restantes, sinon 1 s après la réponse ; aucun appel trace en désactivation normale. |
| UI trace | Conservation locale des 600 derniers événements, affichage limité et 30 impulsions au maximum dans `trace.js` ; le navigateur n'est pas un historique durable. |

| Constat observable dans le code (18/12) | Risque ou question, **pas** un défaut mesuré | Rattachement |
| --- | --- | --- |
| `MasterBusClient._pending_messages` est un `deque()` sans maxlen ; `Reinerouge._instructions` est une `Queue()` sans maxsize. | Accumulation si des messages non corrélés sont différés ou si le traitement métier est plus lent que la réception. Examiner les politiques de pression et de pertes, ne pas supprimer arbitrairement des messages. | D17 / D16 |
| `receive()` et `request()` partagent `_receive_lock` ; `MasterService` dispose de deux clients. | Un futur appel sortant de ReineRouge utilisant son même client depuis un autre thread peut attendre le consommateur bloquant. Décider du pattern de client avant l'ajout de commandes métier ; conserver l'isolation et la corrélation. | D16 / D09 |
| ServiceIhm lit le registre, en construit une projection, effectue `deepcopy` et une signature JSON ; `_build_metrics_snapshot` parcourt également le registre. Aucun retrait automatique des jobs terminés n'est visible sur le chemin normal de `_run_job`. | Croissance de la projection et coût des mesures avec les jobs et entrées runtime. Mesurer le registre et les handles ; une future rétention doit préserver la consultation D18, les artefacts et la provenance. | D17 / D18 |
| `server.py` utilise `HTTPServer`, avec traitement JSON et analyse UML dans le gestionnaire HTTP. | Une lecture de graphe longue peut retarder d'autres requêtes. Mesurer la latence et la taille avant d'ajouter concurrence/cache ; préserver droits, limites de lecture et absence de fuite. | D17 / D05 |
| Le broker trace les étapes de routage même sans demande HTTP de trace ; appels de progression distincts. | La comparaison trace web off/on ne mesure que le coût supplémentaire de consultation/rendu, pas l'intégralité du coût du journal. Pour isoler le coût du journal, définir une expérimentation séparée contrôlée et signaler toute variation de configuration. | D17 / D03 |
| `_accept_job` limite explicitement à `pyreverse` / `pyreverse.analyze` ; le catalogue lève sur doublon. | Généralisation non réalisée, le catalogue et le runtime ont déjà des points d'extension. Ne pas coder des cas particuliers supplémentaires dans le noyau. | D09 |
| `config_modifiee_depuis_derniere_lecture` avance le mtime avant validation ; `recharger_config` appelle `self.config.read` dans l'objet en place. | Des clés supprimées peuvent rester et une version invalide peut être considérée comme lue. Relecture sûre et maintien de la dernière configuration valide à traiter après cadrage. | D10 |
| Les mécanismes de modes sont déclarés dans le registre, les services essentiels sont encore démarrés explicitement par les méthodes de supervision. | Les règles d'éligibilité, transitions et priorité des politiques ne sont pas complètement définies. | D08 |
| `src/app.py` contient un consommateur bus et `not_implemented`, sans instrumentation de traitement `client.processing` dans son gestionnaire. | Ne pas confondre message déposé/récupéré avec traitement métier effectif. Concevoir les contrats métiers et leur traçage plus tard. | D16 / D03 |

2026-12-19 — P0015 : [preuve D17.1–12](../technique/mastermodule/benchmark/BENCHMARK.md). P0014 signé/publié, E0009 validé (17/17 tests ThinkPad). Registre +3 entrées historiques par job full, 46 stables au repos ; ne pas assimiler aux processus vivants. Trace 4096 bornée, gap ancien signalé ; boîte IPC indépendante 1000, refus explicite et reprise FIFO. D17.10–11 : 4 processus, 21 threads habituels, RSS 99,26 Mio stable, 1080/1080 HTTP 200. Hausse RSS entre campagnes non attribuée ; aucune fuite démontrée ni exclue en charge. Aucun correctif runtime proposé ; rétention D18, files non bornées, HTTP séquentiel et E0008 restent des points de vigilance. D01/D02/D18/D12 ouverts ; limites à accepter par Nicolas. Politique de livraison future : [D21](../technique/masterbus/MASTERBUS.md#d21--étude-de-fiabilité-et-de-livraison-proposée).

### 4. Preuves de référence de la revue

| Essai | Résultat et conditions |
| --- | --- |
| Correspondance des sources et docs | 191 blobs MasterLib + 7 blobs ReineRouge, vérifiés SHA-1 Git et arbre complet ; carnet précédent identique (blob `de62d584a18ca33d4a72ab7456a0e68148be1b56` avant P0001), archive identique (`4b205221a6d0ed2081502a9118351acb4bc144a7`). |
| Suite MasterLib sélectionnée, sans nouveau simulateur | `unittest` : 55 tests recensés, 52 sélectionnés, 52 réussis en 55,750 s ; environnement isolé Linux, Python 3.12.16, psutil 7.2.2, Rich 13.9.4 disponible depuis les paquets système, Graphviz présent. Certains tests historiques utilisent des simulations. Les essais réels de droits/trace, reprises, Rich et web ont réussi. Ce temps n'est pas une mesure D17. |
| Tests non exécutés | `test_pyreverse_provenance.PyreverseProvenanceTests.test_real_quick_job`, `test_real_full_job` et `test_web_uml.WebUmlTests.test_full_job_and_report_protection` : Pylint/Pyreverse non disponible dans cet environnement (installation non réalisable). Ne pas les marquer réussis ; les rejouer avec les dépendances présentes. |
| Véritable app_core ReineRouge | Copie temporaire du vrai `src/app.py`, config/runtime dédiés : `master start` rc=0 ; inscrit à MasterBus, PID enfant du Kernel vérifié, snapshot v6 ; `master stop` rc=0 et processus app absent ensuite. Pas d'appel métier ni de job full réel dans cette vérification. |
| Syntaxe JavaScript | `node --check` sur les trois scripts web : réussi. Ce n'est pas une validation visuelle dans un navigateur. |

Les tests antérieurs de terrain, les parcours full avec Pylint 3.0.4 et 4.2.0 et les limitations de validation sont conservés dans le carnet historique. La revue ci-dessus ne les remplace pas et ne clôt aucun chantier dégradé. Les valeurs d'environnement et résultats sont déclarés pour permettre la comparaison, sans logs locaux contenant des secrets ou chemins privés. Ne pas utiliser cette revue seule pour conclure à l'absence de régression de futurs patchs.

## Évolution de l'analyse

À chaque audit significatif, ajouter une section datée et le couple de SHA analysés, avec chemins, contrats concernés, constats observables, preuve/limite, impact et rattachement Dxx. Si un constat devient obsolète, ajouter le nouveau résultat et son lien au patch ; conserver le diagnostic d'origine pendant le cycle, puis simplifier les points résolus après archivage vérifié selon la méthode documentaire. Le carnet de route ne doit résumer que l'état courant et le journal porter les décisions, validations et commits.

## Historique de l’ouverture du document

> ["
>
> 2026-12-18 — Emplacement de référence pour l’analyse du code réellement actif, les chemins source, les contrats, les dépendances, les preuves et les limites au SHA étudié. La revue préparée dans la première proposition documentaire reste à intégrer et à vérifier dans la prochaine étape ; ce fichier ne prétend pas constituer une nouvelle analyse.
>
> Sources existantes : [diagnostic alpha-4](../archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md) et [carnet de supervision](../suivi/CARNET_ROUTE_SUPERVISION_WEB.md).
>
> "]

## Historique antérieur à P0008-r2 (non actif)

> ["
> # Analyse du code et des contrats — MasterLib / ReineRouge
> "]

## 2026-12-19 — D09a : évolution proposée P0009

Base `f0d537b085f205d1342f8c1b6a1fe12b1efe2146`. Les observations de la revue datée du 18 décembre restent des preuves. Les cas spécifiques à Pyreverse dans `_ROUTED_MODULE_COMMANDS`, l’admission, le chemin reports et la copie CLI sont remplacés dans P0009 par le manifeste versionné (voir fiche MasterModule), sans modifier la supervision, les profils d'accès, ni les formats Pyreverse. Les demandes programmatiques sont revalidées à l’admission, le module exécute dans son processus dédié. D08/D09b/D18 restent ouverts. Le test UML web échoue également avant modification : E0008, à isoler de D09a. Aucun changement de code ReineRouge.

## 2026-12-19 — D17 / D09a : application du contrat à Benchmark (P0010)

Base MasterLib `bcbe6e8c22e18ef5551b70e2bf5178ecb1139f9f`, arbre vérifié `1bdef02a09b975cc0375bf3328a0f83b09aaaeb0`. L'admission P0009 sait déjà typer et répéter PID/dépôts, valider la phase et borner les durées ; `runtime._load_executor` charge le point d'entrée déclaré. P0010 ajoute le manifeste et adapte `module_benchmark/main.py` (moteur commun, rapport local, synthèse bornée, provenance intégrée). Aucun changement de collecteurs, statistiques, timings, profil web, infrastructure ou politique d'accès. Le mode intégré introduit une charge différente du mode externe : mesurer celle-ci séparément en D17. Les contraintes entre durée, intervalle et délai sont vérifiées dans le module ; le délai du contrôleur reste inchangé. La collecte réelle et la copie JSON privée sont testées sur noyau isolé ; voir journal. Aucune conclusion de performance ou de résolution D17 avant campagne.


## Historique avant P0012 (non actif)

> ["
> Les points de performance sont des hypothèses fondées sur le code et constituent le plan d'observation proposé pour D17. Les mesures réelles sont à produire et ne sont pas inventées ici. D01, D02, D18 et D12 restent ouverts sur leurs scénarios dégradés selon le carnet.
> "]

## Historique avant P0015 (non actif)

> ["
> 2026-12-19 — P0012 : [preuves D17](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026), 1000 relevés, 5 jobs COMPLETED, 240 HTTP 200. E0009 : compte registre au mauvais niveau JSON. Broker : 7→8 threads après jobs, 9 avec Rich puis 8 sans Rich ; RSS +6,24 Mio sur ≈30 min, pas de fuite démontrée. Pas de correctif runtime justifié ; rétention, durée longue, trace et saturation à tester. Les risques ci-dessus et D01/D02/D18/D12 restent ouverts.
>
> 2026-12-19 — P0014 : E0009 reproduit (HTTP 200, 0/21) et projection Benchmark corrigée isolément ; [preuves](../technique/mastermodule/benchmark/BENCHMARK.md#p0014--contrôle-isolé-e0009). Aucun changement runtime.
> "]


## 2026-12-20 — E0008 / D05

Sur P0015-r2, vrai rapport Pyreverse full RR + ML : quatre déclarations distinctes du même ID synthétique et type sans module `.ndarray`. Le lecteur refusait le graphe (HTTP 404). P0016 propose une projection bornée sans fusion des variantes ni invention de paquet. Le graphe D05d est indépendant des DOT : disposition circulaire des participants récents observés, pas une carte du registre. D05e (job sur demande) et D05f (structure stable + flux corrélés) sont cadrés dans [MASTERIHM_WEB](../technique/masterihm/MASTERIHM_WEB.md), non implémentés.

## 2026-12-20 — D01 / E0010

Sur P0016, la répétition réelle d'arrêt dégradé laisse masterkernel.modules STOPPING après sortie du consommateur. stop() signale et réveille avant de publier STOPPING ; _serve() écrit STOPPED dans finally. Même course déterministe dans MasterService. P0017 ordonne et sérialise ces transitions sans modifier le routage, la supervision ni l'admission. [Preuves D01](../technique/masterkernel/MASTERKERNEL.md#d01--arrêt-dégradé). E0011 communication du résultat pendant l'arrêt global à traiter D18, distinct du nettoyage PID/registre.

## 2026-12-20 — D02 / E0012

Le vrai worker métriques quitte sur faute injectée ; la génération repart, mais P0017 conserve l'ancien désir RUNNING. ManagerThread.run remplace l'entrée courante sans actualiser son historique. P0018 retire le désir d'activité avant remplacement en conservant état et erreur. [Preuves D02](../technique/masterihm/MASTERIHM.md#20122026--d02--perte-contrôlée-dun-worker-réel). E0013 : fichier endpoint broker résiduel intermittent après arrêt, aucun processus suivi actif ; à qualifier D01 séparément.

## 2026-12-20 — D18 / E0011

Sur P0018, un Benchmark accepté puis interrompu par `master stop` ne rend pas le JSON terminal au CLI : IPC fermé avant finalisation. ModuleController fermait son consommateur/publiant dès stop ; le routeur était déjà arrêté. La phase de finalisation P0019 conserve le canal pendant l'annulation des jobs admis, ferme l'admission sur le même verrou que l'acquisition des slots, réveille les attentes READY et de réponse et attend les slots avec échéance. Une réponse reçue ne devient pas un autre résultat à cause d'une erreur de fermeture IPC. CLI/client public consultent après rupture ; ne déduisent pas FAILED/CANCELLED sans confirmation. Voir [preuves D18](../technique/mastermodule/MASTERMODULE.md#d18--annulation-et-résultat-terminal).

## 2026-12-20 — D05e / P0020

Les sources actives établissent que Pyreverse full ajoute la MasterLib utilisée au projet demandé. D05c ne faisait que consulter les résultats terminés. D05e ajoute une demande fixe, contrôlée au noyau, sans exposer de soumission générique. [Contrat et preuves](../technique/masterihm/MASTERIHM_WEB.md#d05e--actualisation-uml-proposée-20122026).

## Historique avant P0020

> ["
>
> | IHM web | `src/masterihm/web/supervisor.py`, `runtime.py`, `server.py`, `endpoint.py`, `snapshot_feed.py`, `trace_feed.py`, `uml.py`, `app.js`, `trace.js`, `uml.js` | Serveur local supervisé, profil web lecture seule, jeton trace dédié. Un abonnement permanent de supervision partagé et lecture trace à la demande ; cache conditionnel ETag ; UML depuis les rapports full validés ; lecture et observation, pas de commande de job. |
>
> "]

## 2026-12-20 — D05f.1 / P0021

La vue trace.js précédente sélectionnait jusqu'à une quinzaine de destinataires récents ; vide au repos, elle ne décrit pas l'architecture. Le mode full Pyreverse actuel fixe sept paquets et n'inclut notamment pas MasterContext. Le nouvel inventaire model.py parcourt les sources actives indépendamment de Pyreverse, sans import des modules, y compris les historiques et les définitions lexicales. D05f.2 projettera les mêmes états que Rich, pas de nouvelle table d'états ; D05f.3 contrôlera la source du traçage, qui reste actuellement distincte de la lecture web. Voir [fiche D05](../technique/masterihm/MASTERIHM_WEB.md#d05f1--p0021--inventaire-statique-et-navigation-20122026).

## 2026-12-20 — D05f.2 / P0022

Les identités du registre et du bus sont différentes des noms des paquets : notamment le routeur MasterService se présente sur le bus comme `masterkernel.service.manager.bus`. Le catalogue réel connaît déjà la localisation du module, et les processus/jobs partagent l'UUID et le parent catalogue. P0022 projette ces références dans le snapshot existant, rapproche seulement avec des chemins présents dans l'inventaire et agrège les événements réels sur la carte (pas de déduction des appels internes). Les entrées non résolues restent visibles séparément ; les états et métriques n'ont pas de copie décisionnaire. Limites de projection et preuve terrain à compléter [dans la fiche](../technique/masterihm/MASTERIHM_WEB.md#d05f2--p0022--registre-et-flux-sur-la-carte-unique-20122026). D05f.3 reste le chantier suivant.

## 21 décembre 2026 — D05f.3 / P0023

- Base P0022 publiée `9a0b4fff33931e293a45b31bb68118bbf2858769`. Terrain : les étapes de job CLI et l'activité de la carte sont visibles ; compteur cumulatif de séquence ~186876, pas autant d'événements conservés. Deux entrées non associées dans les captures, détail non visible.
- `ManagerThread.run` privilégie le créateur réel comme parent, garde le lien de service dans relations. `ModuleController._accept_job` (voir appel run avec module.job.<UUID8>) demande le service comme parent ; le snapshot d'un job réel antérieur montre le thread bus comme parent et la relation service contrôleur. P0022 exigeait exclusivement le service parent ; projection élargie à cette combinaison attestée. Test HTTP réel et test de refus des relations manquantes, états inchangés.
- `BusTraceJournal` propriétaire du journal ; `MasterBusBroker._receive` joint la génération effective de dépilement. Client conserve cette métadonnée hors enveloppe et supprime ses appels de progression en OFF. Les transitions du journal sous verrou refusent toute progression d'une génération antérieure. Demande web bornée → MasterService → callback Kernel → commande broker signée ; pas d'API générique. Test de relance et arrêt indépendant du flux.
- Les limites de trace restent : pas de preuve de tous les appels Python ni de livraison garantie, pas de reconstitution OFF, pas d'état déduit de la présence du code. D13 instrumentation ciblée, D21 fiabilité, D20 puis LLM restent distincts. Voir [fiche D05](../technique/masterihm/MASTERIHM_WEB.md), [trace](../technique/masterbus/MASTERBUS_TRACE.md) et [Benchmark](../technique/mastermodule/benchmark/BENCHMARK.md).

## 21 décembre 2026 — D05f.4a / P0025

Constat au SHA P0024 `346bfe248e7ade11e8c4600046d040732429710c` : la page (`index.html`, `style.css`, `app.js`) rend la synthèse en liste à deux colonnes indépendante du registre, incidents non repliables ; l'unique case automatique commande la lecture globale, même pour les autres vues. Le modèle suspend déjà ses lectures de trace/inventaire au repli ; `uml.js` ne vérifie pas l'ouverture du panneau avant de charger un rapport à réception du snapshot. Les mesures d'hôte (CPU et RAM) existent déjà dans `ServiceIhm`, aucun autre producteur nécessaire. P0025 propose uniquement le regroupement, la consommation conditionnelle du snapshot unique et la reprise de consultation UML, sans modifier les contrats serveur ou registre. Voir [fiche web](../technique/masterihm/MASTERIHM_WEB.md#d05f4--diagnostic-général-et-contextes) et [journal](../suivi/SUIVI_PATCHS.md) pour les preuves et limites.

## 21/12/2026 — P0026 / D19a : intégration de MasterContext

Base `dd3c03b48a5ce8921d39b4ddcca19bab1000d6aa` : le catalogue v1 admet la commande par défaut via manifeste, et ModuleController lance déjà son runtime avec le cwd APP_CORE résolu. Le moteur lit la documentation versionnée en Git ; un adaptateur local suffit, sans injecter de chemin arbitraire ni toucher au protocole. P0026 ajoute le gel des deux révisions avant lecture séparée. Les tests app_core vérifient l'acteur initial authentifié, distinct du forwarder MasterService. ReineRouge reste inchangée. [Contrat](../technique/mastercontext/MASTERCONTEXT.md#d19a--adaptateur-job-et-contextes).

## 21/12/2026 — P0027 / complément D18

Constat au SHA P0026 `6c4d1f7e1932f1e2e68b7cf982e82badafa7fa0e` : `ModuleController._cancel_event` est commun à toutes les exécutions du contrôleur ; `_cancel_jobs()` est lié à l’arrêt global, et les vérifications dans `_run_job()` n'identifient pas un UUID à annuler. `ModuleJobClient` expose soumission et attente, pas d’annulation individuelle. Il faut donc préserver l’arrêt global et étudier une annulation par job, avant le coordinateur D05f.4c. Aucun échec runtime nouveau ni changement d’implémentation constaté ; voir [contrat cible D18/D23](../technique/mastermodule/MASTERMODULE.md#d18--annulation-et-résultat-terminal).
