---
id: "benchmark"
title: "Module Benchmark — D17"
description: "Contrat et modes d’utilisation du Benchmark, protocole de mesure, campagnes terrain, résultats et limites."
category: "technique"
role: "reference_technique"
shared: false
component: "mastermodule"
---

# Module Benchmark — D17

2026-12-19 — P0007 introduit l’instrument autonome dans `src/mastermodule/module/module_benchmark/`. P0010 a publié son admission comme job déclaré via le contrat D09a publié en P0009. Une seule implémentation de la collecte Linux ; aucun package MasterTools. Le profil MasterLib reste facultatif et ServiceIhm reste la source des métriques internes.

## Contrat et utilisation

Dépendances : Python >=3.10, psutil ; le profil facultatif MasterLib utilise le validateur existant de coordonnées web. À partir du clone, sans installer MasterLib :

```bash
cd ~/github/MasterLib/src/mastermodule/module/module_benchmark
python3 main.py --pid 1234 --phase repos --duration 30 --interval 1   --output /tmp/benchmark-repos.json
```

Remplacer 1234 par le PID d'un processus de test ; `--pid` répétable pour plusieurs racines (par exemple Rich externe). L'outil ne démarre ni n'arrête, ne signale ni ne modifie les cibles. Il suit les PID et leurs heures de création, observe les descendants déjà vus, exclut son propre PID et échantillonne les CPU, RSS, threads, ressources hôte et coût du collecteur. Le premier delta CPU est inconnu ; 100 % correspond à un cœur ; RSS additionnée peut compter plusieurs fois la mémoire partagée. Les descendants très courts peuvent échapper à l'échantillonnage, les accès refusés et relevés manquants sont signalés. Les agrégats complets excluent les relevés incomplets ; p50/p95 sont au rang supérieur, aucune signification statistique garantie avec peu de mesures.

`--repo /racine/git` répétable : SHA et état local ; ne pas comparer sans bases, charge et environnement identifiés. Durée bornée à 600 s, intervalle 0,25–60 s, au maximum 2400 relevés ; indiquer un fichier JSON nouveau dans un dossier existant, non écrasé, droits privés. Aucun rapport n'est suivi automatiquement ; relire avant partage.

## Profil MasterLib (optionnel)

Avec une instance **temporaire dédiée**, relever le PID du Kernel (`master status`), et localiser son fichier `*.bus.endpoint.json.web.json` dans son répertoire runtime privé. Ajouter :

```bash
python3 main.py --pid 1234 --phase snapshot_http --duration 30 --interval 1   --web-endpoint /chemin/prive/projet.bus.endpoint.json.web.json   --repo ~/github/MasterLib --repo ~/github/reinerouge   --output /tmp/benchmark-snapshot.json
```

Le profil lit l'endpoint avec le validateur existant, vérifie que le PID web appartient aux processus observés, puis effectue uniquement GET /api/snapshot sur loopback authentifié (sans redirection ni proxy). Il conserve statut HTTP, durée, taille de réponse, fraîcheur, séquence de métriques, révision, nombre d'entrées registre et agrégats numériques des métriques internes. Ni jeton, ni réponse brute, ni chemins ou identifiants du registre ne sont conservés. Une lecture HTTP constitue elle-même une charge ; elle n'est pas un rendu graphique et ne doit pas être activée dans la phase de repos pur. Les sauts de séquence ne sont pas assimilables à des pertes de bus.

2026-12-19 — P0014 (E0009) : le profil lit le dictionnaire `snapshot.registry.entries` du corps HTTP. `registry_entries` est sa cardinalité, 0 seulement si le dictionnaire est vide et `null` si la structure est absente ou invalide. Les mesures de disponibilité, révision, métriques et latence restent inchangées ; aucune entrée individuelle ni réponse brute enregistrée. Les rapports antérieurs à P0014 de la campagne D17.6 restent erronés sur ce compteur ; ne pas les réinterpréter. Correctif publié et validé terrain (17 tests ciblés, D17.8 HTTP réel et cardinalité indépendante ; voir P0015).

## Phases suivantes (D17)

P0007 vérifie l'instrument, pas les performances cibles. Sur environnement isolé et comparable : repos, Rich, web trace OFF/ON réelle, plusieurs clients HTTP, Pyreverse full/jobs successifs, charge/rétention contrôlée, retour au repos. Ajouter les mesures de trace (curseur, volumes/pertes), états des jobs, automatisation des phases et comparaison des rapports ; ne pas fixer de seuil ni modifier le runtime avant données. Voir [carnet](../../../suivi/CARNET_ROUTE.md#4-d17--cadrage-proposé-avant-tout-patch-de-performance) et [analyse](../../../analyse_code/ANALYSE_CODE.md).

2026-12-19 — Test autonome ThinkPad transmis par Nicolas : `sleep 10`, durée demandée 5 s, intervalle 1 s, 5 relevés complets, 0 erreur/intervalle manqué, CPU cible 0 %, RSS 2 498 560 octets, 1 thread ; observateur RSS 16 424 960 octets, CPU médian 1 % d'un cœur. Python 3.12.3, psutil 6.1.0, 12 CPU logiques. La collecte démarre à t=0 et finit après le cinquième relevé (t≈4,008 s) : clarifier durée de campagne vs étendue échantillonnée avant comparaisons D17. Le rapport n'inclut pas les SHA (`--repo` omis) ; ce n'est pas une référence de performance du runtime.

## Mode intégré — P0010 (publié et validé sur ThinkPad)

Le manifeste v1 déclare `benchmark.measure` comme commande par défaut, avec `--pid` et `--repo` répétables, `--phase`, `--duration`, `--interval`, `--web-endpoint` facultatif et délai commun `--timeout-seconds`. Après installation et redémarrage de l'instance :

```bash
master help benchmark
sleep 30 &
PID=$!
master benchmark --pid "$PID" --phase essai_integre --duration 5 --interval 1
```

Le CLI demande un job supervisé par le Kernel ; aucun démarrage automatique du module. Le même moteur `_measure` / `run_campaign` / `write_report` est utilisé par le point d'entrée direct et l'adaptateur `execute(payload, logger=...)`. Depuis un client public déjà connecté et autorisé : `client.submit_job("benchmark", "benchmark.measure", {"pid": [PID], "phase": "essai", "duration": 5, "interval": 1})` puis `client.wait_job(job_id)` (utiliser l'identifiant retourné par l'admission). La découverte ne confère aucun droit.

En mode intégré, sortie imposée `data/reports/benchmark/<job_id>/benchmark.json` avec copie utilisateur CLI `tmp/module/benchmark/<job_id>/benchmark.json` ; pas d'option `--output` (elle reste propre au mode direct). Le JSON conserve les champs v1 et ajoute `job_context` (UUID, module, commande, origine et acteur) uniquement en mode intégré. MasterBus reçoit la synthèse numérique et la référence de l'artefact, pas les relevés bruts. Le rapport et sa copie sont privés (0600 sous Linux). La durée doit dépasser ou égaler l'intervalle et rester sous le délai de job ; prévoir une marge pour préparation, dépôts Git, HTTP et collecte (par exemple durée 600, délai 660). Les paramètres non déclarés sont refusés ; les contraintes croisées et les erreurs de collecte donnent un état FAILED, sans message brut d'endpoint. Le profil utilise toujours le validateur privé existant sur le fichier résolu et GET loopback ; aucun jeton ni réponse brute dans le résultat.

Pour D17, conserver les campagnes **autonomes externes** comme référence au repos : un job intégré ajoute le coût du processus job, du contrôleur et du bus. Son propre PID est exclu des processus cibles ; ses mesures de coût observateur ne suffisent pas à soustraire la charge globale de ce mode. Comparer à mode, environnement et paramètres constants ; ne pas assimiler l'essai d'intégration à une mesure de référence. Durée effective et automatisation de campagne restent à cadrer.

## Campagne de référence du 19 décembre 2026

P0012 — terrain Nicolas, ThinkPad P15 Gen1, dépôt MasterLib `7b5f2b0c1f2fae6ea10d9050006042c2791fcdec`, ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df`, deux dépôts propres selon les rapports. Linux 7.0.0-44-generic x86_64, Python 3.12.3, psutil 7.2.1, 12 CPU logiques, RAM 16 478 629 888 octets. Instance temporaire issue de `git archive HEAD` ReineRouge avec configuration locale, runtime XDG isolé, Kernel réel, broker, ServiceIhm et app_core ; Benchmark autonome sur le Python pipx de MasterLib. Préparation et stabilisation de 15 s pour les états au repos. Aucune modification du framework pendant les essais. Les SHA rapportés concernent les clones ; la campagne ne prouve pas à elle seule chaque fichier effectivement importé de l'installation.

### Résultats agrégés

| D17 phase | Relevés / intervalle s | Étendue réelle s | CPU moyen / P95 / max (% d'un cœur) | RSS P50 / max (Mio) | Pic processus / threads |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 Repos | 60 / 1 | 59.008 | 0.627 / 2.000 / 2.001 | 89.98 / 90.07 | 4 / 20 |
| 2 Rich inclus | 60 / 1 | 59.014 | 2.610 / 4.001 / 4.005 | 117.09 / 117.28 | 5 / 22 |
| 3 Web | 60 / 1 | 59.008 | 0.644 / 2.001 / 3.002 | 90.00 / 90.11 | 4 / 21 |
| 4 Trace | 60 / 1 | 59.007 | 0.695 / 2.000 / 3.000 | 89.98 / 90.09 | 4 / 20 |
| 5 Full | 400 / 0.5 | 199.509 | 3.814 / 4.001 / 102.020 | 90.96 / 286.94 | 6 / 27 |
| 6 Charge + HTTP | 240 / 0.5 | 119.508 | 17.155 / 101.956 / 104.179 | 91.86 / 309.84 | 7 / 33 |
| 7 Rich actif, hors périmètre | 60 / 1 | 59.007 | 0.797 / 2.001 / 4.001 | 94.20 / 94.31 | 4 / 22 |
| 7b Sans Rich | 60 / 1 | 59.008 | 0.661 / 2.001 / 3.006 | 96.87 / 96.89 | 4 / 21 |

1000 relevés, 0 intervalle manqué, 0 incomplet et 0 erreur de lecture. CPU = somme des deltas connus pour tous les processus sur chaque relevé utilisable, premier relevé et premières apparitions sans delta exclus ; RSS P50/P95 selon le rapport (rang supérieur), mémoire partagée potentiellement comptée plusieurs fois. Une durée demandée de 60 s donne t=0…59 s, 200 s à 0,5 s donne t=0…199,5 s. Observateur exclu du périmètre (sauf le job Benchmark intégré de D17.6), navigateur et CLI demandeurs hors arbre kernel ; observer CPU et RSS séparément. Écart de cadence 0,5/1 s à prendre en compte, pas de seuil comparatif définitif.

- D17.1 : quatre processus, 20 threads. D17.2 : seconde racine Rich explicitement mesurée, 26,56 Mio (médiane) et 1,85 % CPU moyen propres ; famille kernel 0,76 % CPU, 90,53 Mio (médiane). D17.3/4 : seule famille kernel ; consultation web/trace demandées, pas de sonde HTTP, aucune preuve enregistrée de l'animation active, du nombre de requêtes navigateur ou des pertes de séquence. La trace désactivée dans l'IHM n'éteint pas le journal du broker.
- D17.5 : un job Pyreverse full COMPLETED, retour CLI 0, ≈7 s mesurées entre horodatages à la seconde, quatre artefacts DOT/SVG. Deux descendants temporaires vus t=5,5…12 s ; pic 286,94 Mio et 102,02 % CPU, quatre processus t=12,5 s. Dernière minute 91,15 Mio médiane, 0,60 % CPU moyen, 21 threads au lieu de 20. Les descendants très courts (Graphviz notamment) peuvent manquer. Le succès de génération ne valide pas la lecture UML web (E0008).
- D17.6 : nouvelle instance, deux clients CLI simultanés (Benchmark intégré mesure d'un `sleep` indépendant pendant 30 s ; trois jobs Pyreverse full successifs, tous COMPLETED, ≈7 s chacun) et 2 lectures snapshot/s par le collecteur externe. Les deux modules distincts se chevauchent ; aucun test de quatre admissions ni saturation. 240/240 HTTP 200, 240 déclarés frais selon disponibilité du snapshot (pas 240 révisions distinctes), médiane 0,946 ms, P95 1,098 ms, max 1,984 ms ; tailles 15 296–25 341 octets, révision 7→33 ; compteur registre toujours 0 **invalide** (E0009). Les quatre jobs et leurs threads/processus passent STOPPED dans Rich, artefacts produits selon les journaux. Le retour après disparition des descendants t=34,5 s : quatre processus, 21 threads, dernière minute RSS médiane 91,86 Mio, CPU moyen 0,68 %.
- D17.7 et 7b : mêmes quatre identités PID+date de création que D17.6. D17.7 capturé avec Rich encore actif, non inclus dans les racines (captures avant/pendant/après) : 22 threads, RSS famille kernel 94,20 Mio. D17.7b sans Rich ≈30 min après début D17.6 : 21 threads, CPU moyen 0,66 %, RSS totale P50 96,87 Mio, variation 32 Kio pendant la minute. Broker 7 threads initialement, 8 après quatre jobs, 9 avec Rich, 8 sans Rich ; RSS broker ≈21,96 Mio initial, 23,31 fin D17.6, 25,54 médiane D17.7, 28,21 médiane 7b. Écart ~6,24 Mio sur la durée, cause non établie (rétention/allocation possibles). Aucune accumulation de threads par job démontrée ni preuve d'absence de fuite mémoire. Tester davantage de cycles, une longue période sans observateur, rétention et nettoyage avec D17/D01/D18.

### Suites et limites

Référence nominale acquise ; compléments D17.8–D17.12 terrain consignés ci-dessous. E0009 corrigé et publié ; pas de modification du runtime justifiée. Proposer la clôture de la campagne sur le périmètre mesuré, sous réserve d’acceptation explicite des limites par Nicolas. Demande de convivialité maintenue : indicateur de progression autonome (relevés effectués, durée estimée/restante, fin/erreur), sans modifier le résultat JSON ni multiplier les événements du bus ; à cadrer séparément. Voir [carnet](../../../suivi/CARNET_ROUTE.md) et [analyse du code](../../../analyse_code/ANALYSE_CODE.md).

### P0014 — contrôle isolé E0009

2026-12-19 — Base MasterLib P0013 `60437a081d3c0a7c14b99311d63ea8e242e261dd` ; Linux x86_64, Python 3.12.16, psutil 7.2.2, Rich 15.0.0, Pylint 4.2.0. Avant correction : les deux tests unitaires adaptés/ajoutés échouent sur la projection réelle et les absences/types invalides ; `test_benchmark_registry_projection_real_http` reproduit le défaut sur instance temporaire dédiée (HTTP 200, 0 au lieu de 21 entrées). Après correction, test de la cardinalité sur la vraie réponse, sonde authentifiée et nettoyage de l'endpoint après arrêt.

- `PYTHONPATH="$PWD/src" python -m unittest discover -s tests -p test_benchmark.py -v` : 7/7 (y compris les modes autonome, manuel, programmatique).
- Même commande avec `-p test_web_ihm_local.py -v` : 4/4 (sonde, droits/refus, redémarrages réels et arrêt) ; `-p test_ai_context.py -v` : 6/6.
- Essai CLI autonome, instance temporaire distincte, sans PYTHONPATH : `main.py --pid <PID Kernel> --phase E0009 --duration 5 --interval 1 --web-endpoint <endpoint privé> --output <nouveau JSON>`. 5/5 HTTP 200, 21 entrées à chaque relevé, concordance avec les réponses réelles (révisions 5 et 6), 0 intervalle manqué et relevé incomplet, jeton absent du rapport, arrêt confirmé. Pas de nouvelle mesure de performance comparable D17.6.
- Validation Nicolas : contrôler base/propreté, appliquer P0014, rejouer les tests dont la sonde HTTP réelle isolée sur ThinkPad ; transmettre les compteurs sans jeton ni réponse brute. La suite intégrale, E0008, le métier ReineRouge, trace multi-navigateurs, saturation/rétention, endurance et progression CLI ne sont pas rejoués/traités. Aucun seuil validé, D17 reste partiel.

### P0015 — compléments terrain D17.8 à D17.12

2026-12-19 — MasterLib `b13bd6ac0a6dc6547fc1052142351009ae89bcf8`, ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` ; arbres Git propres dans les rapports Benchmark. ThinkPad Linux 7.0.0-44-generic x86_64, Python 3.12.3, psutil 7.2.1, 12 CPU logiques, RAM 16 478 629 888 octets (15,35 Gio). Instance temporaire distincte : archive du HEAD ReineRouge, configuration locale du projet, XDG_RUNTIME_DIR privé, MASTERSTRUCT_WORKSPACE=local, PYTHONPATH MasterLib/src ; le Python pipx de master lance le benchmark externe. Même famille de quatre processus permanents (PID + date de création) D17.8, D17.10 et D17.11 ; D17.9 sur la même instance selon protocole. Aucun identifiant runtime ou jeton publié. D17.12 est un broker IPC réel indépendant avec clients de test, pas le Kernel en cours. Les intervalles entre campagnes ne constituent pas une mesure continue.

**P0014 terrain :** `python3 -m unittest discover -s tests -p test_benchmark.py -v` 7/7 (9,117 s), `test_web_ihm_local.py` 4/4 (9,610 s), `test_ai_context.py` 6/6 (0,221 s), PYTHONPATH=src. Signature, parent et arbre de P0014 publiés vérifiés ; E0009 validé sur le périmètre testé. Les 240 anciennes valeurs registry_entries=0 restent invalides.

| Phase | Protocole | Résultat et limites |
| --- | --- | --- |
| D17.8 | 240 s / 0,5 s ; 20 s repos, 5 vrais Pyreverse full successifs (source RR), pause 10 s entre jobs, retour au repos. | 480/480 HTTP 200 frais, 0 incomplet/intervalle manqué ; 5 COMPLETED, 4 artefacts par job. Registre 22→25→28→31→34→37 ; +3/job, 5 jobs, 5 threads, 5 subprocess STOPPED en fin de campagne. Contrôle indépendant /api/snapshot : 37. Trace 3662/4096 retenus (89,4 %). |
| D17.9 | 90 s, lecture /api/trace chaque seconde avec curseur/session ; 3 jobs full, puis curseur 0. | 90/90 lectures réussies, 3 COMPLETED, 500 événements nouveaux (4038→4538), gap=false, continuité et session stable, has_more=false. Ancien curseur 0 : oldest 447/latest 4542, gap=true, changement de session faux ; 4096 retenus, 446 évincés. La perte d’historique signalée ne prouve pas une perte de message métier. |
| D17.10a–d | 4 × 60 s / 0,5 s, sonde snapshot identique, pas de job ; A sans IHM, B une sans trace, C une avec trace, D trois visibles avec trace (configurations demandées ; nombre réel de connexions navigateur non enregistré). | 480/480 HTTP 200 frais ; 4 processus mêmes identités, registre 46, 21 threads (un relevé à 22 en C), RSS médiane identique 99,2617 Mio. |
| D17.11 | 600 s / 1 s, IHM fermées, pas de job, sonde snapshot authentifiée. | 600/600 HTTP 200 frais, 0 intervalle manqué ou incomplet, mêmes 4 processus, 46 entrées. RSS début/médiane/fin 99,2617 Mio ; 1 relevé +4 Kio et +1 thread, retour à la normale. CPU moyen 0,698 % d’un cœur, P95 2,00 %, max 4,00 %. Latence P50 1,140 ms, P95 1,259 ms, max 2,263 ms. |
| D17.12 | Nouveau broker réel temporaire, capacité mailbox par défaut 1000, trace 4096 ; émetteur cli, destinataire service de test sans consommation initiale, observateur diagnostic. | 1000 envois acceptés en 0,347 s ; le 1001e rejeté MLIB.KERNEL.BUS.MAILBOX_FULL. Réception d’un message, nouvel envoi accepté ; 1001 reçus au total dans l’ordre des message_id (vidage des restants 0,091 s), file vide, trace paginée sans gap : queued=1001, dequeued=1001, rejected=1. Arrêt broker vérifié. Rapport console sans provenance Git embarquée ; protocole lancé depuis les mêmes sources, non une mesure de saturation du Kernel supervisé. |

D17.8 : pic 288,38 Mio RSS, 6 processus, 28 threads ; retour à 4 identités permanentes et 21 threads (20 au départ). RSS médiane des 20 premières secondes 89,93 Mio, dernière minute 92,13 Mio (+2,20 Mio). CPU moyen au repos initial ≈0,76 %, final ≈0,73 %. Snapshot 15 296→28 512 octets (+86,4 %), latence P50 1,05, P95 1,21, max 2,29 ms. Registre stable à 37 durant environ 142 s après dernier job. D17.9 : 256 491 octets de réponses trace cumulés, moyenne 2849,9 octets, max 17 849 ; latence P50 1,67, P95 1,92, max 2,03 ms ; au repos environ 4 événements/s, fenêtres de charge 12 s environ 8/s. À la fin des trois jobs supplémentaires, le registre compte 46 (D17.10–11).

| D17.10 | CPU moyen famille Kernel (% d’un cœur) | RSS médiane (Mio) | Latence snapshot P50 / P95 / max (ms) | HTTP 200 |
| --- | ---: | ---: | ---: | ---: |
| A | 0,773 | 99,2617 | 1,153 / 1,348 / 2,396 | 120/120 |
| B | 0,756 | 99,2617 | 1,177 / 1,297 / 2,291 | 120/120 |
| C | 0,941 | 99,2617 | 1,144 / 1,409 / 2,462 | 120/120 |
| D | 1,210 | 99,2617 | 1,145 / 1,293 / 2,294 | 120/120 |

Snapshots D17.10–11 : 37 372 octets typiques (37 373 max). Les valeurs CPU sont les moyennes des relevés avec deltas connus ; somme RSS des processus, partage mémoire potentiellement compté plusieurs fois. Les 0,437 point de CPU supplémentaire de A à D sont une comparaison de ces phases, non un coût isolé garanti ; navigateur et sonde hors arbre. En phase A, deux requêtes/s de la sonde subsistent. La trace du broker reste active même avec l’IHM trace désactivée. Entre D17.8 et D17.10, RSS +7,14 Mio par rapport à la dernière minute D17.8 ; trois autres jobs et renouvellement de la trace, cause non établie, période non instrumentée. Aucune dérive au repos durant D17.11 ; pas de preuve générale d'absence de fuite mémoire.

**Décision proposée :** retenir cette référence locale, aucun changement runtime pour D17. Les mesures nominales et compléments sont réalisés ; clôture du lot à accepter par Nicolas au P0015. Ne pas promettre un SLO ou une capacité métier maximale, un coût navigateur isolé, une endurance multi-jours ou une absence de fuite en charge. La rétention du registre après jobs et des artefacts reste à cadrer avec D18 (préserver provenance et consultation), les files non bornées client/métier et HTTP séquentiel restent des points de pression si de nouvelles mesures les justifient. D01/D02/D18/D12 et E0008 non résolus ; progression CLI distincte. Les mesures du broker indépendant de D17.12 ne valident pas la reprise sur panne du Kernel. Le [chantier D21](../../masterbus/MASTERBUS.md#d21--étude-de-fiabilité-et-de-livraison-proposée) consigne les politiques de livraison à concevoir après la question de Nicolas sur le message 1001 ; aucune modification du broker par ce patch.

### Références des preuves conservées hors Git

Empreintes SHA-256 des fichiers transmis le 19 décembre, pour rapprochement/reproductibilité. Les rapports et journaux originaux restent privés ; aucune donnée d'instance, aucun token, aucune réponse brute publiée ici.

- `MasterLib-D17.1-repos-20261219-165130.json` : `40693cd3ab4cbacceea41f1894d73ef4faba6a2722857f43d84afa5fe50fdab3`
- `MasterLib-D17.2-rich-20261219-165640.json` : `39053547a5bda5b70728ec379c9d24dfd7cf38252f491377a8c43f1cf1997bd0`
- `MasterLib-D17.3-web-20261219-170604.json` : `2c6c56a52236717d03bd3db88e351b42677ae76618134b87c73aea31c5eb3d48`
- `MasterLib-D17.4-trace-20261219-171954.json` : `56850e66a88f138fe97c66c4ced5a7c0776cc138ee366ce58b617a4dbcc2c3b6`
- `MasterLib-D17.5-job-20261219-172450.txt` : `8150c2ed78f71f1e194febe620a0016fc8369b9cdc56a787ec9c9db857d08e76`
- `MasterLib-D17.5-pyreverse-20261219-172450.json` : `838bc598a56612e9f9660db6b7edff5263c78854da450c307e6881032a94c174`
- `MasterLib-D17.6-benchmark-20261219-173214.txt` : `d96239838234f3bb2e6db733fa79712a76593078a8778d555025956352cc75c6`
- `MasterLib-D17.6-charge-20261219-173214.json` : `bc95c20b8128e9ef5e5e991da37c66c61d7323d0d3cfe6733f3987aa1ccccf13`
- `MasterLib-D17.6-pyreverse-20261219-173214.txt` : `65c279e53634bd02e26a1728af8dfa869f638acd3cc09edcecd30eb2b7eb3d19`
- `MasterLib-D17.7-repos-20261219-174123.json` : `1c77815f082eb4be82541b0598ba7f162e30e2b83a24e0a0a59892581d779f25`
- `MasterLib-D17.7b-repos-20261219-180204.json` : `be6ba42895ec37e8e7b1d6b0bae76ea1d13f2736f50c3061e7ab5ad8cd28d83b`

Empreintes des dix nouveaux fichiers terrain D17.8–D17.12 :

- `MasterLib-D17.10a-20261219-211723.json` : `e71703d59b38419973715e20809cddc403801e7ec3c9ced7cff5166b3fe31686`
- `MasterLib-D17.10b-20261219-211859.json` : `f12c1b7d0f915e2d903afc5b3bca793422ed1f212af2bebdf13d7469cc755c1e`
- `MasterLib-D17.10c-20261219-212059.json` : `62358c786198dd9ee12da8510b366f4192651836db247651277642a02c193bb6`
- `MasterLib-D17.10d-20261219-212405.json` : `278167294bfeec58e78c573e8f8eeb562879ce4726d5fe5bb6c3cddbbb7c2cc7`
- `MasterLib-D17.11-20261219-213105.json` : `4a5c9aa993f4f36f6902e0ed41575771e2e3f193bbffc18d6c565e622b396e96`
- `MasterLib-D17.12-20261219-221331.txt` : `21160dfad382244533a2cd375b58226db36db54673add232095aaf495a975422`
- `MasterLib-D17.8-jobs-20261219-192609.txt` : `83dae02c7c963555822872775b4ff67a8399cb110bd274ea7a39ea162c4cf965`
- `MasterLib-D17.8-registre-20261219-192609.json` : `3490882d3301299d68b1b1b6b4cea3aa22fce828b064e43efe1faad9f8b915ed`
- `MasterLib-D17.9-jobs-20261219-194119.txt` : `d416d00ac293a94042b023b64dd4a85ad8fb2a9d4aa2e89492b8334eca647157`
- `MasterLib-D17.9-trace-20261219-194119.json` : `b1a3777a7d58d2766ae3ed1e51087743e429ac318456a91cf3add0f9caf8c245`

## Historique P0007 — texte remplacé par P0008

> ["
> 2026-12-19 — P0007 introduit le premier instrument de mesure, dans `src/mastermodule/module/module_benchmark/`. C'est un outil destiné à devenir un module ; aucune dépendance au runtime pour la collecte Linux, aucun manifeste ni admission par ModuleController avant D09. Une seule implémentation ; aucun package MasterTools créé. Le mode intégré et le contrat execute/payload seront définis en D09. ServiceIhm reste la source des métriques internes.
> "]

## Historique avant P0010 (non actif)

> ["
> # Module Benchmark — D17 (préparation autonome)
>
> 2026-12-19 — P0007 introduit le premier instrument de mesure, dans `src/mastermodule/module/module_benchmark/`. C'est un outil destiné à devenir un module ; aucune dépendance au runtime pour la collecte Linux, aucun manifeste ni admission par ModuleController avant D09a. Une seule implémentation ; aucun package MasterTools créé. D09a définira l’admission manuelle et l’aide découverte ; D09b les déclenchements automatiques autorisés. ServiceIhm reste la source des métriques internes.
>
> 2026-12-19 — P0009 prépare le socle générique et teste un module supplémentaire isolé, sans modifier Benchmark ni son rapport. Son manifeste et adaptateur intégré sont le prochain lot D09a après validation terrain ; `master benchmark` n’est pas encore disponible. La CLI autonome reste celle de P0007.
> "]

## Historique avant P0011 (non actif)

> ["
> 2026-12-19 — P0007 introduit l’instrument autonome dans `src/mastermodule/module/module_benchmark/`. P0010 propose son admission comme job déclaré via le contrat D09a publié en P0009. Une seule implémentation de la collecte Linux ; aucun package MasterTools. Le profil MasterLib reste facultatif et ServiceIhm reste la source des métriques internes.
>
> ## Mode intégré — P0010 (validation terrain attendue)
> "]

## Historique avant P0014 (non actif)

> ["
> 2026-12-19 — E0009 : le champ `registry_entries` est actuellement erroné sur le vrai endpoint, voir [analyse des erreurs](../../../analyse_erreur/ANALYSE_ERREUR.md). Ne pas exploiter ce compteur dans les rapports v1 de cette campagne ; les autres mesures restent utilisables. Correction à proposer.
>
> Référence nominale acquise, pas de modification du runtime justifiée par ces essais ; comparer les futurs patchs au même protocole. E0009 à corriger et rejouer le comptage réel du registre, distinguer donnée absente de zéro. Demande d'amélioration de convivialité : indicateur de progression autonome (relevés effectués, durée estimée/restante, fin/erreur), sans modifier le résultat JSON ni multiplier les événements du bus ; à cadrer séparément. Mesurer les volumes/fréquences de trace, curseur et pertes, multi-navigateurs visibles (distincts de sondes HTTP), rétention/saturation contrôlée, longue durée ; aucun seuil, report ou clôture complète D17 décidé. Voir [carnet](../../../suivi/CARNET_ROUTE.md) et [analyse du code](../../../analyse_code/ANALYSE_CODE.md).
> "]

## Historique avant P0015 (non actif)

> ["
> 2026-12-19 — P0014 (E0009) : le profil lit le dictionnaire `snapshot.registry.entries` du corps HTTP. `registry_entries` est sa cardinalité, 0 seulement si le dictionnaire est vide et `null` si la structure est absente ou invalide. Les mesures de disponibilité, révision, métriques et latence restent inchangées ; aucune entrée individuelle ni réponse brute enregistrée. Les rapports antérieurs à P0014 de la campagne D17.6 restent erronés sur ce compteur ; ne pas les réinterpréter. Correctif vérifié isolément, validation terrain attendue.
>
> Référence nominale acquise, pas de modification du runtime justifiée par ces essais ; comparer les futurs patchs au même protocole. E0009 corrigé dans la proposition P0014 et testé isolément sur HTTP réel ; rejouer la sonde sur ThinkPad pour validation terrain. Demande d'amélioration de convivialité : indicateur de progression autonome (relevés effectués, durée estimée/restante, fin/erreur), sans modifier le résultat JSON ni multiplier les événements du bus ; à cadrer séparément. Mesurer les volumes/fréquences de trace, curseur et pertes, multi-navigateurs visibles (distincts de sondes HTTP), rétention/saturation contrôlée, longue durée ; aucun seuil, report ou clôture complète D17 décidé. Voir [carnet](../../../suivi/CARNET_ROUTE.md) et [analyse du code](../../../analyse_code/ANALYSE_CODE.md).
> "]

## 21/12/2026 — P0023 / D05f.3 : coût du journal ON/OFF

Mesure exploratoire locale sur copie isolée de P0023 (base P0022 publiée `9a0b4fff33931e293a45b31bb68118bbf2858769`, modifications non commitées lors de la mesure). Projet temporaire minimal sans app métier, vrai Kernel, broker, web et ServiceIhm ; pas de navigateur, pas de job, pas d'autre charge injectée. Même PID noyau et descendants, même endpoint, 2 s de stabilisation après chaque demande réelle via HTTP au noyau, 10 s à intervalle 0,5 s par phase, un probe HTTP snapshot par relevé, lecture de la trace seulement avant/après. Linux x86_64, Python 3.12.16, psutil 7.2.2, 9 CPU logiques visibles. Aucun signal ou changement de politique par Benchmark.

| Phase | Relevés / HTTP 200 | CPU total médiane / p95 (% d'un cœur) | RSS totale médiane (Mio) | Threads médians | Séquence avant → après |
| --- | --- | --- | ---: | ---: | --- |
| OFF 1 | 20/20 | 0,00 / 16,00 | 57,57 | 17 | 0 → 0 |
| ON | 20/20 | 2,00 / 4,00 | 57,62 | 17 | 10 → 50 |
| OFF 2 | 20/20 | 0,00 / 6,00 | 57,71 | 17 | 0 → 0 |

60/60 HTTP réussies ; 19 deltas CPU disponibles par phase. OFF supprime effectivement l'historique et ses ajouts, et le trafic périodique métier/supervision continue. CPU faible/quantifiée, p95 variable, RSS incluant des pages partagées ; pas de gain chiffré robuste ni seuil de performance établi par ces courtes phases. Mémoire allouée par Python pas nécessairement rendue immédiatement au système. Aucun résultat de rendu ni mesure du débit maximal. Les rapports privés ne sont pas intégrés au dépôt.

**Terrain recommandé** : instance temporaire dédiée (ne pas couper la trace d'une instance active utilisée par d'autres). Même noyau et application pour trois phases 30–60 s ou plus, avec charge identique si répétée, sans Pyreverse ni navigateur différent au milieu. Depuis `master web`, cliquer OFF puis ON puis OFF, attendre confirmation ; pour isoler le coût de la source, replier le panneau ou fermer l'onglet après chaque confirmation (cela ne modifie pas le choix global). Relever la séquence réelle avant/après et les réponses HTTP. Pour chaque phase, utiliser le CLI Benchmark avec `--pid PID_NOYAU --phase D05f3-OFF1` (puis ON, OFF2) `--duration 60 --interval 0.5 --web-endpoint "$WEB_ENDPOINT" --repo "$ML" --output "$REPORT"` (chemin nouveau à chaque fois). Comparer p50/p95 CPU, RSS, threads, latences et compteurs. Mesurer séparément la lecture/animation avec onglet visible et les réglages de fréquence. Ne pas traiter une mesure isolée comme preuve d'un SLA ; le contrôle ON/OFF n'a aucun effet sur la capacité des files de messages.
