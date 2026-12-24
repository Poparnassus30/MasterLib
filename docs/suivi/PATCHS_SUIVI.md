# Suivi des patchs

2026-12-18 — Ouverture du journal Pxxxx. L’historique antérieur reste intégralement disponible dans le [journal des commits du carnet de supervision](CARNET_ROUTE_SUPERVISION_WEB.md#journal-des-commits).

| Patch | Révision | Objet | État |
| --- | --- | --- | --- |
| P0001 | r2 | Reclassement de `docs/` et création des index ; remplace la proposition r1 non publiée. | Proposé ; application et retour à la base contrôlés sur copies isolées. Validation et publication par Nicolas à confirmer. |

Bases de P0001-r2 : MasterLib `fab22ac741981bbe7f901b5c06582b1c41d57378`, ReineRouge `994cd1f851f2c49c8379cd8319c3cc60525ac667`. Aucun changement fonctionnel. La première proposition P0001 (r1) contenait une analyse détaillée à reprendre au prochain chantier documentaire ; ne pas appliquer les deux révisions.

À compléter au prochain patch : journal détaillé, état des Dxx, preuves et commits de publication de cette réorganisation, puis évolution selon la [méthode de patching](../methodes/METHODE_PATCHING.md).

## 2026-12-19 — P0001-r2 publié et vérifié

La proposition du 18 décembre ci-dessus est conservée. Le contrôle GitHub du 19 décembre établit les signatures, parents et arbres ci-dessous :

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`6b4ab49`](https://github.com/Poparnassus30/MasterLib/commit/6b4ab4969ab692b2af8aea437c12705a3577edb7) | `fab22ac741981bbe7f901b5c06582b1c41d57378` | `ba638be9f06b432844010e99bf03f219c1901c8e` | 2026-12-18 23:00:38 |
| ReineRouge | [`80d1227`](https://github.com/Poparnassus30/reinerouge/commit/80d12270d3b5b9ac608ed4afad08d558da3e1e8d) | `994cd1f851f2c49c8379cd8319c3cc60525ac667` | `5f2e3f3b4fe48c8137d0ad0f078c9827bf5f27e4` | 2026-12-18 23:00:16 |

Les arbres publiés correspondent exactement aux arbres reconstruits par application de P0001-r2. Les signatures sont vérifiées dans GitHub ; les 14 documents communs, l’archive et les fichiers techniques conservés correspondent aux patchs testés. Nicolas a publié les deux commits. P0001 est donc publié et contrôlé ; aucune modification de code ni nouveau tag. Les arbres exacts constituent la base P0002.

## 2026-12-19 — P0002 / DOC, consolidation de l’état courant

| Étape | État / preuve |
| --- | --- |
| Préparation | Intégration de l’analyse vérifiée du 18 décembre, consolidation de D01–D18, premier registre E0001–E0007, inventaire des tags signés, mise à jour des descriptions et de l’autorité du carnet général. |
| Bases | MasterLib `6b4ab4969ab692b2af8aea437c12705a3577edb7` ; ReineRouge `80d12270d3b5b9ac608ed4afad08d558da3e1e8d`. |
| Périmètre | Uniquement six documents et l’index `docs/README.md`. Préserver l’ancien carnet complet (seul un renvoi daté est ajouté), les archives et toutes les sources. |
| Vérification isolée | Application, vérification des arbres, diff, liens documentaires, synchronisation des documents communs et réversion du patch sur copie de la base exacte. Aucun nouveau test runtime : le code n’a pas changé. |
| Validation / publication | À confirmer par Nicolas ; vérifier les commits signés sur GitHub après push et consigner le résultat ultérieurement. |
| Suite | Consolider les méthodes et règles, cartographie et documents spécialisés prioritaires, puis générateur de contexte et validation de la reprise avant D17. |

Les 52 tests réussis, trois non exécutés et l’essai réel de ReineRouge correspondent à la revue du 18 décembre ; consulter [ANALYSE_CODE.md](../analyse_code/ANALYSE_CODE.md) pour les limites. Aucun chantier fonctionnel n’est clos par P0002.

## Modèle de journal à compléter pour les prochains patchs

Un événement daté par étape : proposition, vérification isolée, résultat utilisateur, publication. Indiquer Pxxxx/révision/Dxx, bases exactes, objet et fichiers, tests exécutés ou exclus, preuves, limites, commits signés des deux dépôts, relation aux erreurs et version cible, puis suite. Les anciens événements restent lisibles jusqu’au tag ; après archive vérifiée, une synthèse remplace les détails résolus sans réutiliser les identifiants.

## 2026-12-19 — P0002 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`851bfba`](https://github.com/Poparnassus30/MasterLib/commit/851bfba8bdd8b9c00ba4237ec90a1d3fa995275a) | `6b4ab4969ab692b2af8aea437c12705a3577edb7` | `63052bad6f8477fd52a88fe3460ec164b2f1acd7` | 2026-12-18 23:35:09 |
| ReineRouge | [`b842ba1`](https://github.com/Poparnassus30/reinerouge/commit/b842ba1b68a2108543c4b6b2f8b5583b3e17cc0e) | `80d12270d3b5b9ac608ed4afad08d558da3e1e8d` | `7366207935e4fa9a710469bff84eed02f49466c8` | 2026-12-18 23:34:58 |

Les signatures GitHub sont vérifiées et les arbres publiés correspondent exactement aux patchs testés. Nicolas a confirmé le push. P0002 est publié et contrôlé : sept documents par dépôt, aucune source ou archive modifiée, aucun nouveau tag ni diagnostic fonctionnel clos. Cette preuve complète les entrées précédentes sans les effacer.

## 2026-12-19 — P0003 / DOC, méthodes et règles

| Étape | État / preuve |
| --- | --- |
| Préparation | Consolider les méthodes générales de patch, documentation et validation, les règles de développement et les règles propres à chaque projet, puis l'index et le point de reprise. |
| Bases | MasterLib `851bfba8bdd8b9c00ba4237ec90a1d3fa995275a` ; ReineRouge `b842ba1b68a2108543c4b6b2f8b5583b3e17cc0e`. |
| Périmètre | Cinq fichiers dans `docs/methodes/` par dépôt, `docs/README.md`, `docs/suivi/CARNET_ROUTE.md`, `docs/suivi/SUIVI_PATCHS.md` ; aucune modification de sources, configuration, tests ou archives. |
| Contrôles | Diff, application et réversion sur base reconstruite exacte, vérification des liens et synchronisation des documents communs. Aucun nouveau test runtime pour ce patch documentaire. |
| Validation / publication | À confirmer par Nicolas. Après push, vérifier les commits signés et leurs arbres. |
| Suite | Cartographie et index techniques ciblés, puis définition et réalisation du générateur de contexte IA, avant D17. |

## 2026-12-19 — P0003 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`cb34262`](https://github.com/Poparnassus30/MasterLib/commit/cb3426290cbc546e040a052584b844bce22c5581) | `851bfba8bdd8b9c00ba4237ec90a1d3fa995275a` | `dfe923ef479c58e7d88d72d0d67ba33726311778` | 2026-12-18 23:50:23 |
| ReineRouge | [`212abc0`](https://github.com/Poparnassus30/reinerouge/commit/212abc005c96f26c5093aebe11ab636e2b9e5af4) | `b842ba1b68a2108543c4b6b2f8b5583b3e17cc0e` | `2ce8897dfba484e313bc3223bff0a7defda70ec5` | 2026-12-18 23:50:19 |

Nicolas a confirmé le push ; signatures vérifiées, arbres identiques aux patchs testés. Huit documents par dépôt ; aucun Dxx fonctionnel clos. P0003 est publié et vérifié.

## 2026-12-19 — P0004 / DOC, cartographie et index technique

| Étape | État / preuve |
| --- | --- |
| Préparation | Architecture globale, index D01–D18 vers sources et tests, fiches de composants et actualisation des descriptions obsolètes du guide d'intégration. |
| Bases | MasterLib `cb3426290cbc546e040a052584b844bce22c5581` ; ReineRouge `212abc005c96f26c5093aebe11ab636e2b9e5af4`. |
| Périmètre | `docs/analyse_code/ARCHITECTURE.md`, nouvel `INDEX_CHANTIERS.md`, fiches dans `docs/technique/`, index et suivi. Le guide existant reçoit uniquement des corrections/nuances datées ; les contrats détaillés D03/D04/D05/D07 ne changent pas. |
| Contrôles | Chemins sources/tests vérifiés dans les arbres, liens documentaires, application et réversion sur copies exactes, synchronisation des documents communs, absence de changement de code et d'état Dxx. Aucun nouveau test runtime. |
| Validation / publication | À confirmer par Nicolas ; vérifier commits et arbres après push. |
| Suite | Définir les profils de contexte et les priorités, implémenter puis valider le générateur et point d'entrée IA ; ensuite D17. |

## 2026-12-19 — P0004 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`0a359d6`](https://github.com/Poparnassus30/MasterLib/commit/0a359d644d1e0efc7e269681f224a0a2b52f592d) | `cb3426290cbc546e040a052584b844bce22c5581` | `910f1e0fb5d8e80ac068c8c93d438557c0b592fd` | 2026-12-19 00:00:48 |
| ReineRouge | [`6ee7af3`](https://github.com/Poparnassus30/reinerouge/commit/6ee7af314593111345a6681217cafdf305a9a40a) | `212abc005c96f26c5093aebe11ab636e2b9e5af4` | `82a83befc7275d44439567a92171e1433db986f0` | 2026-12-19 00:00:44 |

Signatures vérifiées et arbres identiques aux patchs testés. Nicolas a confirmé le push : P0004 publié.

## 2026-12-19 — P0005 / CTX, générateur autonome

| Étape | État / preuve |
| --- | --- |
| Objet | Moteur MasterContext indépendant, configuration explicite, export Markdown/JSON et entrée AGENTS.md ; inscription du module futur D19 après D09, sans réordonner les travaux. |
| Bases | MasterLib `0a359d644d1e0efc7e269681f224a0a2b52f592d` ; ReineRouge `6ee7af314593111345a6681217cafdf305a9a40a`. |
| Périmètre | MasterLib : nouveau package `src/mastercontext/`, script et tests ciblés, manifestes, documentation ; ReineRouge : manifeste, entrée AGENTS.md, exclusion de la sortie et suivi. Aucun changement de code runtime existant ni de configuration métier. |
| Validation locale | Six tests unitaires avec dépôts Git temporaires réussis ; génération combinée générale, D17 et D19, exports JSON/Markdown, sortie non suivie et budget contrôlés sur copies isolées. Aucun test runtime supplémentaire. |
| Publication | À confirmer par Nicolas ; vérifier les commits signés et la reprise vierge après push. |
| Suite | Vérifier le contexte généré, améliorer la documentation ciblée si nécessaire, D17. D19 différé. |


## 2026-12-19 — P0005 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`47eeff7`](https://github.com/Poparnassus30/MasterLib/commit/47eeff7f0e1f0fa9bdcaf1ca5b95bdcf50705b0c) | `0a359d644d1e0efc7e269681f224a0a2b52f592d` | `c8e65ffb77bd2a0e7b1f7478ffa3947f81352e26` | 2026-12-19 10:39:57 |
| ReineRouge | [`26eae8d`](https://github.com/Poparnassus30/reinerouge/commit/26eae8d1c633359f687b63f8a0e37aac659a9f7f) | `6ee7af314593111345a6681217cafdf305a9a40a` | `842cfe034c5f4b18e94b9a9032d0f772688d27f2` | 2026-12-19 10:40:14 |

Signatures GitHub valides ; arbres identiques aux copies testées. MasterLib : 14 fichiers (+753/-11) ; ReineRouge : 7 (+186/-11). Publication confirmée ; la reprise vierge reste à valider.

## 2026-12-19 — P0006 / DOC, protocole documentaire

| Étape | État / preuve |
| --- | --- |
| Objet | Référence unique par type d'information, opérations documentaires, guide lisible et bilan documentaire obligatoire ; conserver les contenus historiques datés. |
| Bases | MasterLib `47eeff7f0e1f0fa9bdcaf1ca5b95bdcf50705b0c` ; ReineRouge `26eae8d1c633359f687b63f8a0e37aac659a9f7f`. |
| Validation locale | Application/réversion sur copies exactes, liens, inventaire et conservation des descriptions, répliques communes, D01–D19 inchangés ; six tests MasterContext et génération des profils dans le budget standard. Aucun test runtime supplémentaire. |
| Publication | À confirmer par Nicolas ; vérifier les commits signés et la reprise vierge. |
| Suite | D17 après validation de la reprise ; D19 différé, ordre Dxx inchangé. |

### Bilan documentaire P0006

| Document(s) | Action | Raison |
| --- | --- | --- |
| `AGENTS.md`, `docs/README.md` | Modification, deux dépôts | Points d'entrée, orientation ; historiques du README conservés dans le même fichier. |
| `METHODE_DOCUMENTATION.md`, `METHODE_PATCHING.md` | Modification, deux dépôts | Protocole et matrice, bilan obligatoire et lecture sélective. |
| `CARNET_ROUTE.md`, `SUIVI_PATCHS.md` | Modification, deux dépôts | P0005 vérifié, P0006 proposé ; états Dxx préservés. |
| `ARCHITECTURE.md` | Modification, deux dépôts | Situer MasterContext hors runtime et distinguer le futur MasterDoc, sans changement fonctionnel. |
| `technique/mastercontext/MASTERCONTEXT.md`, `technique/mastermodule/MASTERDOC.md` | Modification, MasterLib | Moteur publié, séparation mémoire/contexte, horizon MasterDoc. |
| Règles de développement, validation, analyse du code et erreurs, index Dxx, autres fiches techniques, versions, archives | Inchangé | Aucun nouveau constat, changement de contrat, règle de développement ou tag. |
| `context.json` | Modification, deux dépôts | Conserver règles obligatoires et cartographie globale ; rendre le tableau des composants facultatif pour préserver le budget des diagnostics. |


## 2026-12-19 — P0006 publié et vérifié ; reprise inter-LLM

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`e690b5a`](https://github.com/Poparnassus30/MasterLib/commit/e690b5a9c474785031b14a9a4c5d50571fa3e1b3) | `47eeff7f0e1f0fa9bdcaf1ca5b95bdcf50705b0c` | `1338f4e90c5668bc91c41f2a79f6a5d7e5c3409b` | 2026-12-19 11:03:46 |
| ReineRouge | [`e3a5ffb`](https://github.com/Poparnassus30/reinerouge/commit/e3a5ffba0129e92aceac2fad626f0a3b57931eb7) | `26eae8d1c633359f687b63f8a0e37aac659a9f7f` | `da6cc8c6ccd43e6b38e76d10841fdb95f34635e1` | 2026-12-19 11:03:54 |

Signatures vérifiées ; arbres Git identiques aux copies de vérification du patch P0007. Gemini a reçu le contexte D17 du 19/12 11:07:12 UTC et le prompt de reprise : architecture, priorités, méthode, sources et écart de SHA correctement identifiés. Imprécisions : D19 ≠ MasterDoc ; Pyreverse opérationnel ≠ constamment actif ; traitement métier de ReineRouge encore non implémenté. Reprise documentaire validée par l'échange avec Nicolas, pas la fiabilité des patchs produits par Gemini.

## 2026-12-19 — P0007 / D17, instrument autonome Benchmark

| Étape | État / preuve |
| --- | --- |
| Objet | Classification outils/modules versus services ; Benchmark autonome dans son emplacement final, aucun manifeste avant D09. Instrument passif PID/descendants, rapport JSON, lecture facultative du snapshot existant ; aucune optimisation. |
| Bases | MasterLib `e690b5a9c474785031b14a9a4c5d50571fa3e1b3` ; ReineRouge `e3a5ffba0129e92aceac2fad626f0a3b57931eb7`. |
| Contrôles | Cinq tests Benchmark (processus réels, CLI source, projection, sortie, absence du catalogue) ; six tests MasterContext ; essai réel isolé de 4 relevés, 4 GET snapshot réussis, arrêt propre ; aucun benchmark de charge validé. |
| Suite | Campagne D17 sur instance isolée : repos, Rich, web trace OFF/ON, clients, jobs, charge/retour repos ; mesures internes/externes, conditions et résultats. |
| Publication | À confirmer par Nicolas ; pas de tag ni de validation fonctionnelle D17 déclarés. |

### Bilan documentaire P0007

| Document(s) | Action | Raison |
| --- | --- | --- |
| `REGLES_MASTERLIB.md`, `MASTERMODULE.md`, `MASTERLIB.md` | Modification MasterLib | Classification, double mode et référence de l'instrument. |
| `context.json` | Modification deux dépôts | D17 : paramètres obligatoires, preuves historiques détaillées facultatives au budget ; fiche Benchmark ajoutée côté MasterLib. |
| `technique/mastermodule/benchmark/BENCHMARK.md` | Ajout MasterLib | Contrat autonome, utilisation, limites et phases D17. |
| `ARCHITECTURE.md`, `INDEX_CHANTIERS.md`, `CARNET_ROUTE.md`, `SUIVI_PATCHS.md`, `README.md` | Modification deux dépôts | Situer Benchmark, indexer sources/tests, consigner P0006/reprise/P0007 et D09. |
| Analyses de code et erreurs, autres fiches/règles/méthodes, versions, archives | Inchangé | Aucun nouveau défaut runtime ni contrat actif, mesure de référence ou tag ; seules règles MasterLib et préparation D17 évoluent. |

## 2026-12-19 — P0007 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`ed3c413`](https://github.com/Poparnassus30/MasterLib/commit/ed3c413efe73b32f70a7e18753591423773b81f9) | `e690b5a9c474785031b14a9a4c5d50571fa3e1b3` | `2bb92bcd6942cc7b86719736f1f42237c4067735` | 2026-12-19 12:31:39 |
| ReineRouge | [`6564868`](https://github.com/Poparnassus30/reinerouge/commit/65648681c58a2b6e6fa1c99ef5cf9637000c03fc) | `e3a5ffba0129e92aceac2fad626f0a3b57931eb7` | `a90d3b72108835cb164e60e88a72a8fc0c4d3033` | 2026-12-19 12:32:09 |

Signatures vérifiées ; arbres Git identiques aux copies de vérification du patch P0007. Nicolas a transmis le rapport autonome ThinkPad : 5 relevés complets, 0 erreur ; durée observée 4,008 s pour 5 s demandées (échantillonnage à t=0). Voir [fiche Benchmark](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/benchmark/BENCHMARK.md). D17 reste ouvert.

## 2026-12-19 — P0008-r2 / DOC, propriété documentaire et contrat app_core/modules

P0008 initial suspendu avant application ; P0008-r2 le remplace. Bases exactes P0007 : MasterLib `ed3c413efe73b32f70a7e18753591423773b81f9` ; ReineRouge `65648681c58a2b6e6fa1c99ef5cf9637000c03fc`. Aucun changement de code ni activation. Désormais journal propriétaire MasterLib ; les références communes P0001–P0007 sont conservées et le [journal ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/dev/docs/suivi/SUIVI_PATCHS.md) devient indépendant.

- Règles : autonomie, usage manuel/programmatique (Kernel/app_core/autre client autorisé), catalogue/aide déclaratifs, même moteur, supervision et droits. Contrat public app_core créé ; récupération de contexte différée D19, non implémentée.
- Suite : D09a avant la campagne D17 ; D01/D02/D18 puis D08/D09b/D10 ; D19 après D09 complet.
- Contrôles : Diff limité à docs, aucune archive de tag modifiée ; quatre méthodes/règles communes identiques. Application/réversion sur arbres P0007 ; six tests MasterContext et génération des contextes général/diagnostics ciblés sur copies isolées. Les signatures et têtes P0007 ont été vérifiées ; aucun essai runtime ni publication P0008-r2.
- Publication : à confirmer par Nicolas, aucun tag.

### Bilan documentaire

- `METHODE_PATCHING`, `METHODE_DOCUMENTATION`, `METHODE_VALIDATION` : généralisation et responsabilité locale, communes ; `REGLES_DEVELOPPEMENT` inchangé.
- `REGLES_MASTERLIB`, nouveau `REGLES_APP_CORE`, fiches `MASTERMODULE`, `BENCHMARK`, `MASTERCONTEXT`, `MASTERLIB`, `UTILISER_MASTERLIB` : règles et contrats du socle, preuve terrain, validation spécifique, contexte consommateur futur.
- `CARNET_ROUTE`, `INDEX_CHANTIERS`, `ANALYSE_CODE`, `ARCHITECTURE`, `ANALYSE_ERREUR`, `SUIVI_VERSIONS`, `SUIVI_PATCHS`, `README`, `context.json` : propriété locale, planning et navigation ; preuves historiques conservées, configuration de sélection distincte.
- Anciennes archives/carnets de supervision, autres fiches, code, tests et packaging inchangés ; pas de nouvelle implémentation ou publication de version.

## 2026-12-19 — P0008-r2 publié et vérifié

MasterLib `f0d537b085f205d1342f8c1b6a1fe12b1efe2146` (parent `ed3c413efe73b32f70a7e18753591423773b81f9`, arbre `096d6362d2cad3ef19c78b5305d8201ac3d0f838`). ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` (parent `65648681c58a2b6e6fa1c99ef5cf9637000c03fc`, arbre `59c3b4ca490e0e1464b705437434e60bf9ce026b`). Signatures valides et arbres identiques aux copies vérifiées. Séparation documentaire actée ; aucune mise à jour de ReineRouge pour P0009.

## 2026-12-19 — P0009 / D09a, socle déclaratif

Base MasterLib `f0d537b085f205d1342f8c1b6a1fe12b1efe2146`. Schéma v1, catalogue isolant les invalides, aide et routage manuels, validation programmatique indépendante à l’admission/runtime, chemins génériques, Pyreverse autonome. Aucun nouveau module livré/activé ; Benchmark sera admis après validation terrain. D08/D09b/D18 inchangés.

Contrôles : 66 tests avant (65 réussis, E0008), 74 après (73 réussis, même E0008, nœud DOT synthétique `__astroid_synthetic.mmap` dupliqué sur rapport full de la base), Python 3.12.16 / Pylint 4.2.0 / psutil 7.2.2 / Graphviz ; 8 nouveaux tests dont job Kernel réel CLI/client public et Pyreverse autonome. Roue installée hors dépôt, aide, vrai job et copie réussis. Vérification diff/réversion et contexte ciblé effectué sur copie isolée. Aucun nouveau tag ni validation ThinkPad ; publication par Nicolas.

### Bilan documentaire

- `MASTERMODULE`, `MASTERBOOT`, `UTILISER_MASTERLIB`, `BENCHMARK` : contrat et étapes réelles ; `ANALYSE_CODE`, `ARCHITECTURE`, `INDEX_CHANTIERS`, `ANALYSE_ERREUR` : constats au SHA et E0008. `CARNET_ROUTE`, `SUIVI_PATCHS`, `README` : état et preuves.
- Règles/méthodes, context.json, versions, archives et autres fiches : inchangés ; aucun contrat de sécurité/cycle de vie modifié. ReineRouge inchangé.

## 2026-12-19 — P0009 publié et vérifié

MasterLib [`bcbe6e8`](https://github.com/Poparnassus30/MasterLib/commit/bcbe6e8c22e18ef5551b70e2bf5178ecb1139f9f), parent `f0d537b085f205d1342f8c1b6a1fe12b1efe2146`, arbre `1bdef02a09b975cc0375bf3328a0f83b09aaaeb0`, 14:04:51 UTC. Signature GitHub valide, arbre identique au patch vérifié. Nicolas a confirmé le push et transmis les essais réels ThinkPad : aide source et installée, Pyreverse autonome avec l'interpréteur qui dispose de Pylint 4.2.0 (Python système sans Pylint : échec de dépendance, pas du contrat), diagramme DOT créé, puis `master pyreverse --source "$PWD" --format dot` : job `78397e50-50ce-4512-a7ed-7cee59b379f2` COMPLETED, origine user.manual, acteur CLI et relais Kernel, artefact et copie utilisateur. La provenance du mode autonome (job_id null, origin system.manual, actor_id unknown) utilise les valeurs historiques par défaut, pas une identification réelle ; amélioration à cadrer séparément. D09a : socle publié, preuve programmatique isolée ; validation terrain du second module dans P0010. ReineRouge inchangé ; aucun tag.

## 2026-12-19 — P0010 / D17 et D09a, admission de Benchmark

Base MasterLib `bcbe6e8c22e18ef5551b70e2bf5178ecb1139f9f`. Manifeste v1 et adaptateur `execute` dans le module existant ; moteur de collecte/écriture partagé avec la CLI autonome, JSON privé et synthèse sur le bus. Le rapport intégré ajoute job_context et utilise le dossier de résultats imposé par le contrôleur. Aucun changement de MasterBoot, MasterKernel, MasterBus, MasterService, du framework MasterModule, des dépendances, de Pyreverse ou de ReineRouge. Le profil snapshot existant reste facultatif et authentifié ; aucun déclenchement automatique. Le mode intégré n'est pas la référence externe au repos.

Tests : six tests Benchmark réussis (collecte réelle, autonome sans PYTHONPATH, absence d'écrasement, projection nettoyée, paramètres, vrai Kernel CLI et client public, refus et échec, conservation du PID cible et copie privée). Suite complète avec full activé : base P0009 73/74, P0010 74/75 ; unique échec E0008 identique (lecture UML DOT full HTTP 404). Même Python 3.12.16 / Pylint 4.2.0 / psutil 7.2.2 / Graphviz. Roue installée hors dépôt : découverte automatique des deux modules, job Benchmark avec profil web réel (4/4 réponses HTTP réussies), rapport et copie, absence de jeton/chemin de l'endpoint dans les résultats ; fichier public refusé. Essais fonctionnels, pas mesures de référence du runtime ni validation d'annulation D18.

### Bilan documentaire

- `BENCHMARK`, `MASTERMODULE`, `MASTERLIB`, `UTILISER_MASTERLIB` : contrat et disponibilité ; `REGLES_MASTERLIB` : renvoi à la fiche active à la place du constat transitoire « Pyreverse seul », aucun changement d'invariant. `ANALYSE_CODE`, `ARCHITECTURE`, `INDEX_CHANTIERS` : constat, carte, sources/tests. `CARNET_ROUTE`, `SUIVI_PATCHS`, `README` : états, preuves et descriptions datées. Historiques conservés.
- Méthodes générales communes, règles générales et app_core, context.json, autres fiches, registre des erreurs (E0008 inchangé), suivi des versions et archives : inchangés, pas de nouveau déclencheur. Aucun document ReineRouge modifié.
- Validation terrain : tester le mode autonome puis installé/manuel, vérifier rapport complet, copie et conservation du processus cible ; Nicolas signera et publiera après accord. Suite D17 : définir puis exécuter la campagne reproductible sur instance temporaire dédiée avant optimisation, puis D01/D02/D18.
- Contrôles de livraison : contexte général/D09/D17 (MasterLib seul et conjoint avec ReineRouge) généré au HEAD dans le budget 65 000 caractères ; sources obligatoires présentes, fiche Benchmark facultative omise par budget dans le profil D17 : la lire directement. Diff, application indexée et réversion contrôlés sur copie isolée de l'arbre publié P0009 ; aucun fichier supprimé.

## 2026-12-19 — P0010 publié et vérifié

MasterLib [`3952eb0`](https://github.com/Poparnassus30/MasterLib/commit/3952eb09910732663601140d26f041a835c184fa), parent `bcbe6e8c22e18ef5551b70e2bf5178ecb1139f9f`, arbre `c16c2ba0a08ab59f749dec50320e2bc408c41cae`, 14:23:38 UTC. Signature GitHub valide, arbre identique au patch vérifié. Nicolas a transmis les essais ThinkPad : découverte et aide Benchmark/Pyreverse ; instance temporaire d17test, job `d6c44d6c-2d7a-4cc8-955c-b01abbd445f5` COMPLETED, origine user.manual, cinq relevés complets, 0 incomplet, durée demandée 5 s, étendue effective 4,0067 s, RSS 2 494 464 octets, CPU médian cible 0 %, CPU médian observateur environ 1 % d'un cœur, processus cible toujours actif, copie identique par cmp, arrêt propre du Kernel. Mode autonome après patch (`env -u PYTHONPATH python3 main.py`) : cinq relevés, rapport créé. P0010 validé et publié ; seuils et campagne de mesure restent ouverts dans D17. Aucun nouveau tag ni modification de ReineRouge.

## 2026-12-19 — P0011 / D09a, présentation du catalogue CLI

Base MasterLib `3952eb09910732663601140d26f041a835c184fa`. Demande Nicolas : remplacer la liste peu lisible des modules par un tableau. Seul changement fonctionnel de présentation dans `src/masterboot/cli.py` : épilogue argparse produit par Rich (dépendance existante), 4 colonnes ou 2 sous 76 caractères, version, mode, admission déclarative, commandes et défaut, description, erreurs conservées. Pas de modification des commandes individuelles, du catalogue, du manifeste, des droits, du runtime, de MasterKernel, MasterBus, MasterService, modules ou packaging. Aucun statut runtime ou AUTO/MANUAL/OFF inventé ; D08/D09b inchangés.

### Bilan documentaire

- `MASTERBOOT` : contrat de présentation et limites ; `MASTERMODULE`, `BENCHMARK`, `MASTERLIB`, `UTILISER_MASTERLIB`, `ARCHITECTURE` : disponibilité P0010 publiée, renvois ; `CARNET_ROUTE`, `SUIVI_PATCHS`, `README` : publication P0010, P0011 et suite D17. Anciennes explications conservées.
- Méthodes/règles, analyses de code et erreurs, index des chantiers, context.json, autres fiches, versions et archives inchangés : aucun nouveau contrat, incident, changement de portée Dxx ou tag. Aucun fichier ReineRouge modifié.
- Validation terrain : Nicolas compare `master help`, `master --help` et aide détaillée dans différentes largeurs de terminal puis publie le patch signé. Après P0011, campagne D17, sans changement de priorité.
- Contrôles isolés : 20 tests ciblés réussis (10 contrat/catalogue dont module réel et Pyreverse autonome, 6 Benchmark dont Kernel manuel/client programmatique, 2 CLI reboot/maintenance, 2 ressources). Aide réelle contrôlée à 94 et 65 colonnes. La suite intégrale n'a pas été rejouée pour cette modification de présentation ; dernier résultat P0010 : 74/75, E0008 préexistant toujours ouvert. Contexte général/D09/D17, seul et conjoint, généré dans le budget 65 000 caractères ; les omissions facultatives sont indiquées. Application indexée, arbre et réversion contrôlés sur copie isolée de P0010 ; aucun tag.


## 2026-12-19 — P0011 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`7b5f2b0`](https://github.com/Poparnassus30/MasterLib/commit/7b5f2b0c1f2fae6ea10d9050006042c2791fcdec) | `3952eb09910732663601140d26f041a835c184fa` | `940839389df409ab1f9eb9094ea99ecab8eb67f0` | 2026-12-19 15:43:11 |

Signature GitHub et arbre de P0011 vérifiés après push ; Nicolas confirme l'affichage tabulaire de `master help` aux deux largeurs. Aucun nouveau code dans ReineRouge (`43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df`). Au contrôle avant P0012 les deux branches dev restent à ces SHA.

## 2026-12-19 — P0012 / D17, consolidation documentaire

- Base MasterLib `7b5f2b0c1f2fae6ea10d9050006042c2791fcdec` ; ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé. Aucun code ni contrat modifié.
- Terrain : 8 rapports, 1000 relevés complets, 5 jobs COMPLETED, 240/240 HTTP, retour 7b même instance sans Rich. [BENCHMARK](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026) conserve mesures, empreintes et limites ; ANALYSE_CODE constats, ANALYSE_ERREUR E0009, CARNET_ROUTE statut partiel/suite, SUIVI_PATCHS journal, README index daté et ancien texte conservé. Autres références inchangées (index D17 existant, context.json, méthodes, règles, architecture, versions/archives).
- Contrôles isolés : application/réversion, diff, liens, contexte général et D17 seul/conjoint dans le budget 65 000 caractères avec omissions facultatives explicites. Pas de tests runtime rejoués (documentation seule). E0008 inchangé.
- Suite à arbitrer : E0009, progression et compléments D17 ; ordre D01/D02/D18 puis D08/D09b/D10 maintenu. Validation, commit signé et push Nicolas à confirmer ; aucun tag.

## 2026-12-19 — P0012 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`54bf71f`](https://github.com/Poparnassus30/MasterLib/commit/54bf71fb92c5b7a14436de9f238a4d8a710e91a7) | `7b5f2b0c1f2fae6ea10d9050006042c2791fcdec` | `766ed7a5361e1a5a7bd511d841f54006cca4e63a` | 2026-12-19 17:10:55 |

Signature et arbre comparés au patch P0012 lors de la vérification GitHub ; tête dev à nouveau confirmée avant P0013. La campagne nominale est consignée, pas l'intégralité de D17 validée.

## 2026-12-19 — P0013 / DOC, planification par tag

- Base MasterLib `54bf71fb92c5b7a14436de9f238a4d8a710e91a7`. Demande Nicolas : suivre les chantiers par état, ordre, tag et objectif, disponibles au changement de contexte ; supervision web opérationnelle pour alpha-5, MasterData avant l'essai LLM intégré.
- Périmètre : `CARNET_ROUTE` tableau de référence et conditions de publication, D05e et D20, E0008/E0009, projection alpha-6/7 (prévision), D19 à arbitrer ; `INDEX_CHANTIERS` navigation D05/D20, `context.json` profil D20, `README` descriptions datées, `SUIVI_PATCHS` preuves. Séquence proposée : D05e après D18 pour limiter les risques de cycle de vie ; confirmation avant implémentation. Aucune clôture de chantier ni décision backend/LLM.
- Méthodes/règles communes, suivi des versions (aucun nouveau tag), analyses, fiches techniques existantes, archives et code inchangés ; aucun patch ReineRouge, D16 reste chez son propriétaire. Les états et textes remplacés sont conservés en historique.
- Contrôles isolés : diff, application indexée et réversion sur arbre P0012 ; contextes général/D17/D05/D20 seul et conjoint, budget 65 000 caractères, tableau et point de reprise présents, omissions facultatives explicites. Aucun test runtime rejoué, documentation uniquement. Validation, commit signé et push Nicolas à confirmer. Prochain patch fonctionnel E0009/D17.

## 2026-12-19 — P0013 publié et vérifié

MasterLib `60437a081d3c0a7c14b99311d63ea8e242e261dd`, parent `54bf71fb92c5b7a14436de9f238a4d8a710e91a7`, arbre `f75c5f90994154339c7aecf8467826f1ef9279e5`, 17:42:19 UTC. Signature valide, patch livré réversé/réappliqué : arbres P0012/P0013 identiques. Aucun tag.

## 2026-12-19 — P0014 / E0009-D17

- Base : MasterLib P0013 ci-dessus ; ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` signé/vérifié, inchangé. Arbres exacts reconstruits ; état local Nicolas à contrôler.
- `masterlib_profile.py` : compter `snapshot.registry.entries`, null si absent/invalide, 0 si vide ; deux fichiers de tests. Avant : HTTP réel 0/21 ; après : 7/7 Benchmark, 4/4 web, 6/6 MasterContext, CLI sonde 5/5 HTTP 200, 21/21 entrées. [Détail des preuves](../technique/mastermodule/benchmark/BENCHMARK.md#p0014--contrôle-isolé-e0009).
- Bilan : BENCHMARK contrat/preuves ; ANALYSE_ERREUR cause/état, ANALYSE_CODE constat, CARNET_ROUTE reprise, README index/historiques, SUIVI_PATCHS publication/bilan. Méthodes/règles, architecture/index, context.json, autres fiches, versions/archives inchangés (aucun déclencheur), aucun document ajouté ni patch ReineRouge.
- Diff, liens, application/réversion, contextes général/D17 seul/conjoint contrôlés. Aucun changement de serveur, droits, métriques ni schéma. Validation ThinkPad et publication Nicolas attendues ; D17 partiel, E0008 et compléments non traités.

## 2026-12-19 — P0014 publié et vérifié

MasterLib `b13bd6ac0a6dc6547fc1052142351009ae89bcf8`, parent `60437a081d3c0a7c14b99311d63ea8e242e261dd`, arbre `d1aa83a88d6617cc4483b6ee62195c6fe3cf6773`, 18:11:40 UTC. Signature GitHub valide, arbre identique à la copie testée. Nicolas a transmis 7/7 Benchmark, 4/4 web, 6/6 MasterContext réussis sur ThinkPad et confirmé le push. ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` signé/vérifié, inchangé. D17.8 terrain confirme 480/480 HTTP 200 avec cardinalité valide et 37 entrées au contrôle final indépendant : E0009 validé.

## 2026-12-19 — P0015-r2 / DOC, D17 et D21

- Remplace P0015 non appliqué (Nicolas), même base P0014 vérifiée ; ReineRouge inchangé. 8 jobs COMPLETED, 1560/1560 HTTP snapshot frais, 90/90 lectures trace ; registre 46 ; D17.12 IPC indépendant validé. [BENCHMARK](../technique/mastermodule/benchmark/BENCHMARK.md#p0015--compléments-terrain-d178-à-d1712) : protocoles, dix fichiers privés SHA-256, résultats/limites.
- Nicolas souhaite préparer le traitement différencié des refus à saturation : D21, étude de fiabilité avant multi-nœuds (tag à arbitrer), sans changement fonctionnel. Bilan : BENCHMARK preuves ; ANALYSE_CODE constats ; ANALYSE_ERREUR E0009, rejet/trace ; CARNET_ROUTE D17/D21 ; MASTERBUS étude ; INDEX_CHANTIERS et context.json navigation D21 ; README historique ; SUIVI_PATCHS preuves. Méthodes/règles, architecture, autres fiches, versions/archives inchangés. Ni code, ni tests, ni dépôt ReineRouge modifiés.
- Application/réversion, diff/liens, contextes général/D17/D21 seuls et conjoints dans 65 000 caractères ; omissions facultatives explicites. Pas de nouveau test runtime. Validation : accepter limites D17 (§4 carnet), clôture sans optimisation ; D01/D02/D18/D12 ouverts, progression CLI distincte. Commit signé/push Nicolas attendus ; E0008 ensuite, aucun tag.

## 2026-12-20 — P0015-r2 publié et vérifié

MasterLib `8d763a5ec61caeb2b25bb45437fac694e17a1524`, parent `b13bd6ac0a6dc6547fc1052142351009ae89bcf8`, arbre `750617ff14ad34d138fc02519feb9fc96ced9f5d`, 19/12 21:31:35 UTC. Signature GitHub valide ; ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` signé, inchangé. D17 : lot mesuré consolidé, limites conservées.

## 2026-12-20 — P0016 / E0008

- Base : P0015-r2 ci-dessus. Avant : vrai test HTTP UML 404. Après : 5/5 UML (dont job réel, variantes, bornes et refus HTTP), 4/4 web, 1/1 trace, 6/6 contexte ; contrôle syntaxique JS. Rapport full autonome RR+ML : 156 types/161 liens, 148 paquets/142 imports lus ; 4 variantes mmap, .ndarray sans module. Python 3.12.16, Pylint 4.2.0, Astroid 4.4.1, Graphviz 2.42.4.
- Lecteur DOT et détail JS seuls modifiés ; tests UML étendus. ANALYSE_CODE/ERREUR, INDEX_CHANTIERS, MASTERIHM_WEB, CARNET_ROUTE, README : E0008, D05e/f et idée LLM différée ; historique conservé. Méthodes/règles, context.json, architecture, autres fiches, versions/archives inchangés. Aucun document nouveau, aucun patch ReineRouge.
- Contrôles isolés : application/réversion, diff, contexte général/D05/D17/D21 seul et conjoint (65 000 caractères, omissions explicites). Validation terrain et publication signée Nicolas attendues ; pas de nouveau droit web, ni nouvelle modélisation, ni LLM, ni tag.

## 2026-12-20 — P0016 publié et vérifié

MasterLib `f2fdfe7c098aae99309675fc83206bcc46c80093`, parent `8d763a5ec61caeb2b25bb45437fac694e17a1524`, arbre `0638b2cf9e2cc2f5ba87f6fd56ca67bd7b8f6bee`, 13:08:44 UTC, signature GitHub valide. Nicolas : 16/16 tests ciblés via Python Pipx/Pylint 4.2.0 (Python système sans Pylint : échec environnement, pas de régression). ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé.

## 2026-12-20 — P0017 / D01-E0010

- Base P0016 ; course réelle STOPPING après sortie de ModuleController, reproduite déterministement dans les deux services (7 sous-cas en échec avant). Corriger ordre et sérialisation des transitions uniquement ; aucun changement de protocole, droits, scheduler ou arrêt des processus.
- Après : 47/47 tests ciblés (8 arrêt, 2 CLI, 5 jobs, 4 web, 5 santé, 7 Benchmark, 6 contexte, 10 commandes). 4 vrais arrêts dégradés, 6 processus suivis, 8,73–9,25 s ; preuve SIGKILL, registre et nettoyage. Rejeu Pyreverse full réel 2,18 s. [D01 et limites](../technique/masterkernel/MASTERKERNEL.md#d01--arrêt-dégradé). E0011 résultat client interrompu, distinct, à D18.
- Bilan : deux consommateurs, tests arrêt ; MASTERKERNEL preuve, MASTERSERVICE/MASTERMODULE contrat interne et limites, ANALYSE_CODE/ERREUR, INDEX_CHANTIERS, CARNET_ROUTE, README, journal. Aucun fichier nouveau, méthodes/règles, context.json, architecture, autres fiches, versions/archives inchangés ; aucun patch ReineRouge.
- Contrôles application/réversion, diff, contexte général/D01/D17/D18/D21 seul et conjoint 65 000 caractères, omissions explicites. Validation ThinkPad et publication signée attendues ; aucun tag.

## 2026-12-20 — P0017 publié et vérifié

MasterLib `2bc23ecff5f1a98682e68634c30ee84b54b35d17`, parent `f2fdfe7c098aae99309675fc83206bcc46c80093`, arbre `775e0058343e4df55c1c6363373540f60d971b18`, 13:22:06 UTC, signature GitHub valide. ThinkPad 19/19, 6 processus suivis, 8,67 s, job cancelled, zéro processus actif résiduel ; E0007 avertissement préexistant. RR `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé.

## 2026-12-20 — P0018 / D02-E0012

- Base P0017. Faute contrôlée dans attente du vrai worker métriques : reprise réelle mais ancien CRASHED désiré RUNNING ; deux sous-cas ManagerThread reproduits (CRASHED/ERROR). Correctif : retirer l'état désiré de l'ancien handle terminé avant remplacement, sans écrasement terminal. Aucun changement de relance, bus, droits ou schéma.
- 33/33 tests ciblés (2 reprise/manager, 5 santé, 1 retry, 3 resynchronisation, 3 projection, 8 arrêt, 4 web, 1 trace, 6 contexte) ; répétitions reprise fraîche ~1,5–1,7 s, 3 workers natifs maximum observés. [Preuves et limites](../technique/masterihm/MASTERIHM.md#20122026--d02--perte-contrôlée-dun-worker-réel). Deux fois endpoint broker résiduel après arrêt (E0013), dont une escalade SIGKILL confirmée au journal ; aucune activité résiduelle suivie. Écart de nettoyage à traiter séparément avant alpha-5.
- Bilan : ManagerThread + nouveau test, MASTERIHM preuve, MASTERKERNEL, ANALYSE_CODE/ERREUR, INDEX_CHANTIERS, CARNET_ROUTE, README, journal. Méthodes/règles, context.json, architecture, autres fiches, versions/archives inchangés ; aucun patch ReineRouge.
- Contrôles application/réversion, diff, contexte général/D02/D17/D18/D21 seul et conjoint 65 000 caractères, omissions explicites. Validation ThinkPad/publication Nicolas attendues ; aucun tag.

## 2026-12-20 — P0018 publié et vérifié

MasterLib `bfca6f4060bb268fd2c17efa9ebea29471105925`, parent `2bc23ecff5f1a98682e68634c30ee84b54b35d17`, arbre `98e231b6fc4fe4d5a9f33cdda71c93bd7db7b5fb`, 13:48:06 UTC, signature GitHub valide. ThinkPad 19/19 ; reprise 1,68 s, maximum 3 workers, même broker et web, D01 8,68 s et aucun actif restant. ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé.

## 2026-12-20 — P0019 / D18-E0011

- Base P0018. Reproduction avec test réel enrichi : CLI accepté puis IPC fermé, aucun JSON. Correctif ciblé : phase de finalisation avant fermeture du routeur/broker, admission fermée, réveil READY/IPC, attente bornée des slots ; réception perdue → consultation, pas de résultat inventé ; réponse acquise préservée malgré erreur de fermeture.
- Preuve : test réel D01/D18, deux clients locaux CANCELLED (actif et en attente), un COMPLETED et artefacts conservés, registre final concordant, aucun processus actif suivi. [Preuves et limites](../technique/mastermodule/MASTERMODULE.md#d18--annulation-et-résultat-terminal).
- Bilan : code ModuleController, Kernel, CLI et client public ; tests jobs/arrêt. Fiches MASTERKERNEL, MASTERMODULE, MASTERBOOT, MASTERSERVICE (cycle de vie), MASTERIHM (preuve terrain P0018), analyse/erreurs/index, carnet, README et journal actualisés. Méthodes/règles, context.json, architecture logique, autres fiches, versions/archives inchangés. Aucun patch ReineRouge. E0013 et rétention à arbitrer avant alpha-5, D21 séparé. Aucun changement de droits, topics, schéma, module ou commande publique.
- Validation ThinkPad et publication signée Nicolas attendues ; aucun tag.
- Régressions isolées : 46/46 (8 jobs, 8 arrêt, 7 Benchmark, 10 commandes, 4 web, 2 reprise, 2 reboot, 5 UML) ; contrôle documentaire et réapplication/réversion sur copie exacte, contextes général et profils D18/D02/D17/D21 avec budget 65 000 caractères.

## 2026-12-20 — P0019 publié et vérifié

MasterLib `f54b0a73110c6cbae6ead5e9a9ca4c772b0b5dae`, parent `bfca6f4060bb268fd2c17efa9ebea29471105925`, arbre `3a0c1af05766981bed4a466bf6d7a4c627ae0853`, 14:00:13 UTC, signature GitHub valide. ThinkPad 27/27 : arrêt 9,21 s, 6 processus suivis, aucun actif, deux CANCELLED et un COMPLETED avec artefacts. ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé.

## 2026-12-20 — P0020 / D05e

- Base P0019. Contrat validé : `master web` unique ; action locale UML seule, autorisée et décidée au noyau, aucune soumission libre. [Contrat, preuve et limites](../technique/masterihm/MASTERIHM_WEB.md#d05e--actualisation-uml-proposée-20122026).
- 55/55 Python ciblés et 4/4 tests du script JS en fixture DOM ; HTTP réel (job full, double demande, relance web, refus, erreur conserve le rapport). Chromium indisponible ici, rendu terrain à valider.
- Bilan : profils, routeur, contrôleur, projection, serveur et UI, gestion des secrets, tests dédiés ; règles spécifiques validées, fiches sécurité/web/IHM/module/service/kernel/boot/lib/utilisation, architecture/analyse/index/erreurs, carnet, README et journal actualisés. Méthodes communes, context.json, versions/archives, ReineRouge inchangés. YubiKey/identités documentés, pas implémentés. D05f reste suivant ; publication signée Nicolas attendue.
- Contextes général/D05/D04/D17/D18/D21, MasterLib seul et conjoint ReineRouge, 65 000 caractères, omissions explicites ; diff, application et réversion contrôlés sur copie exacte.

## 2026-12-20 — P0020 publié et vérifié

Nicolas : 20/20 tests Python terrain (UML refresh, sécurité, UML, web, trace) et captures réelles : job terminé avec graphe, seconde demande avec bouton désactivé et graphe précédent conservé. Push dev vérifié [2be1fbb562744564505f5570e9106e73f1289b21](https://github.com/Poparnassus30/MasterLib/commit/2be1fbb562744564505f5570e9106e73f1289b21), comparaison à P0019 : un commit, 34 fichiers, application du diff publié sur la base donne l'arbre testé 8d4fa23dad1a781a8cd481b8b2c0a86a57a06ae2. La signature n'est pas exposée par le connecteur utilisé ici. ReineRouge inchangée 43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df.

## 2026-12-20 — P0021 / D05f.1

- Périmètre accepté Nicolas : inventaire du code y compris briques hors exécution, sous-composants internes, fichiers et symboles ; titre app_core, navigation et panneaux. P0022 états du registre/flux, P0023 ON/OFF à la source et benchmark ; D13 et LLM différés. Aucun changement de droits, registre, MasterBus, moteur Pyreverse ni de ReineRouge.
- Bilan : model.py/model.js, serveur et superviseur web, transmission racine/nom par noyau, HTML/CSS, pause du lecteur trace, tests dédiés et HTTP. Fiche web, analyse/index, carnet, README et journal modifiés pour la preuve et la planification. Règles, méthodes communes, autres fiches, contexte.json, versions/archives inchangés (aucun nouveau contrat noyau/bus/modules ni tag).
- Preuves : inventaire isolé MasterLib + ReineRouge : 8 paquets, 10 dossiers de modules, 156 fichiers, 101 classes, 152 fonctions et 545 méthodes, 2 manifestes ; aucune omission sur cette source au moment du relevé. Mesure ponctuelle environ 0,16 s (pas un benchmark terrain).
- Vérifications de livraison : 37/37 Python (modèle 3, web local 5, UML 5, trace 1, sécurité 7, arrêt 8, ressources 2, contexte 6), 8/8 JS (modèle/trace 4, UML 4). Contextes général et D05 testés en MasterLib seul et conjoint ReineRouge, budget 65 000 caractères, omissions signalées (dont la fiche web détaillée dans le contexte conjoint : lire la source directement). Terrain visuel attendu ; navigateur Chromium exécutable absent.

## 2026-12-20 — P0021 publié et vérifié

Nicolas : 14/14 Python terrain (modèle 3, web 5, UML 5, trace 1) ; captures réelles de la carte, navigation MasterLib → masterboot et titre reinerouge. Push dev vérifié [8d6adb7a001ddf469fcf03192f3b76ef41b48611](https://github.com/Poparnassus30/MasterLib/commit/8d6adb7a001ddf469fcf03192f3b76ef41b48611), parent 2be1fbb562744564505f5570e9106e73f1289b21, 17 fichiers ; application du diff publié sur la base donne l'arbre testé 0c50049ec1386ee57631a4c06b5236ad4f7570a9. La signature n'est pas exposée par le connecteur utilisé ici.

## 2026-12-20 — P0022 / D05f.2

- Base P0021 publiée. Carte unique : inventaire permanent, références structurelles du registre/snapshot commun, projection des identités du bus et flux observés agrégés par branche. Nouvelles entrées catalogue automatiquement associées, pas de rapprochement à une classe sans preuve ; inconnus visibles séparément. Panneau UML indépendant. L'interrupteur coupe toujours seulement la lecture et l'animation web ; D05f.3/P0023 prévoit l'arrêt à la source, réglages et Benchmark.
- Bilan : ServiceIhm et projection model_links.py, metadata rôle app_core et dossier catalogue, model_projection.js/model.js, index/styles/trace.js, serveur asset, tests HTTP et JS ; fiches IHM/web/kernel/module, analyse/index, carnet, README et journal. Méthodes/règles, context.json, archives, ReineRouge, sécurité, admission et MasterBus inchangés. Aucun tag.
- Preuve : 54/54 Python ciblés (projection 4, modèle 3, web 6, trace 1, UML 5, commandes 10, sécurité 7, reprise worker 2, contexte 6, ressources 2, arrêt 8) ; 9/9 JS (modèle/trace 5, UML 4). Vrais jobs Pyreverse full CLI et app_core autorisé, états réels et associations job/processus/module, identités source/destinataire observées. Un premier scénario app_core avait mal nommé le paramètre (source au lieu de source_path) ; scénario corrigé, test isolé et suite web complètes réussis, aucune correction de l'admission. Chromium exécutable absent : rendu, lisibilité et fluidité à valider sur ThinkPad.
- Contrôles de livraison : contexte général/D05 seul et conjoint 65 000 caractères, omissions explicites ; application et réversion sur copie exacte, diff vérifié. Validation terrain et publication signée Nicolas attendues.

## 2026-12-21 — P0022 publié et vérifié

- Commit MasterLib `9a0b4fff33931e293a45b31bb68118bbf2858769` sur dev (09:18:09 UTC), parent `8d6adb7a001ddf469fcf03192f3b76ef41b48611`. Les 23 fichiers modifiés et leurs empreintes de blobs correspondent à la copie testée (arbre reconstruit `2fc292175bfff3a5c2aac369244131c2ab6bc367`). L'interface de consultation GitHub ne rend pas visible le statut de signature : pas de nouvelle affirmation de vérification cryptographique. Publication annoncée par Nicolas.
- Terrain : 19/19 tests Python (projection 4, modèle 3, HTTP local 6, trace 1, UML 5). Job CLI réel Pyreverse full `6321eca4-c28b-4c74-b6c7-8904e65fd4e9` COMPLETED, 2 DOT + 2 SVG, copie disponible ; captures modèle et activité MasterBus/CLI/Module, 158 fichiers, 101 classes, 698 fonctions/méthodes. Deux entrées non associées après le job, détails fermés ; limites de la projection maintenues. D05f.2 validé.

## 2026-12-21 — P0023 / D05f.3 proposé : contrôle du journal à la source

- Base exacte MasterLib dev `9a0b4fff33931e293a45b31bb68118bbf2858769`, aucun patch ReineRouge, aucun tag. Nicolas choisit **OFF par défaut**. Dernier état confirmé conservé uniquement lors de la reprise du broker sous le même noyau. Demande authentifiée web, MasterService et callback noyau, privilège de contrôle signé réservé au noyau, confirmation du broker. Pas de nouveau registre ni de commande générique.
- Code : runtime/broker/trace/client/envelope/security, kernel et gestionnaire subprocess, routeur, web (actions, authorization, server, supervisor, trace/model/projection/index) ; réglages de fenêtre et cadence, tracés de même rang contournant les cartes intermédiaires. Journal effacé et génération changée à toute vraie transition. Métadonnée par réception pour ne pas générer d'IPC de progression en OFF ; anciennes progressions ignorées. Aucune modification du flux, de la taille des boîtes, de l'exécution des modules, des résultats ou de Pyreverse.
- Projection : le parent réel des threads job est le worker bus (ManagerThread), avec relation au contrôleur ; rattachement corrigé si la relation correspond. Les entrées non attestées restent inconnues. Tests liaison réelle CLI/app_core.
- Benchmark : 60/60 HTTP et échantillons, 3 phases 10 s OFF/ON/OFF, séquence 0→0 / 10→50 / 0→0 ; médianes CPU 0/2/0 % d'un cœur et RSS 57,57/57,62/57,71 Mio, dispersion et absence de navigateur/charge représentative : aucune économie chiffrée établie. [Protocole et résultats](../technique/mastermodule/benchmark/BENCHMARK.md#21122026--p0023--d05f3--coût-du-journal-onoff).
- Bilan documentaire : README, analyse/index, carnet et suivi, règle MasterLib (choix Nicolas), fiches bus/trace/sécurité, IHM/web, kernel/service et Benchmark ; informations remplacées conservées. Méthodes communes, context.json, archives, versions, ReineRouge, D21 et LLM inchangés. Aucun autre chantier déclenché.
- Contrôles : voir résultats ci-dessous. Le premier test de relance broker tentait le contrôle avant confirmation de disponibilité par le noyau ; le refus était normal, le test attend désormais un snapshot de la nouvelle génération RUNNING. Aucun faux acquittement ni contournement de la supervision. Rendu graphique non contrôlé (exécutable Chromium absent derrière le script lanceur), validation visuelle ThinkPad nécessaire.
- Résultats isolés : 78/78 Python ciblés (trace broker 5, sécurité 8, trace web 1, web local 6 rejoués après rattachement, UML 5, refresh UML 3, arrêt 8, résultat job 8, Benchmark 7, reprise worker 2, contexte 6, packaging 2, projection 5, inventaire 3, retry 1, santé 5, resynchronisation 3), 10/10 JS (modèle/trace et UML). Contexte général/D05 seul et conjoint sous budget 65 000 caractères, omissions explicites. Application/réversion contrôlées sur copie de la base exacte. Validation de terrain et commit signé Nicolas attendus.

## 2026-12-21 — P0023 publié et vérifié

- MasterLib dev `526b568a2d291fbfc5410d6798c2fa13cd4acea4`, parent `9a0b4fff33931e293a45b31bb68118bbf2858769` ; 38/38 blobs modifiés concordent avec la copie testée (arbre reconstruit `65e4f470715fab4c8281b9ba5a7367dc4ac2db4b`). Publication annoncée par Nicolas ; statut de signature non accessible par l'interface de consultation.
- Terrain : tests ciblés rapportés 30/30, captures trace ON, filtres et réglages, jobs CLI/web, 158 fichiers, 102 classes, 705 fonctions/méthodes ; zéro entrée non associée sur captures, aucun incident récent Rich. Lisibilité des liens entre cartes encore perfectible. D05f.3 validé sur le périmètre observé.

## 2026-12-21 — P0024 / DOC, diagnostic et purge (proposé)

- Base exacte `526b568a2d291fbfc5410d6798c2fa13cd4acea4`. Décisions Nicolas : diagnostic complet commun, contexte module et deux sorties distinctes, IHM regroupée ; purge future. Numérotation prévisionnelle P0025–27 ; D22 nouveau, tag à arbitrer. Contrats et mesures futures à valider avant code.
- Bilan : carnet et index (ordre, D05f.4/D19a/D22), fiches web/context/boot (cadrages), README (navigation), journal (preuves et périmètre), context.json (sélections D05/D22). Méthodes/règles communes, analyse factuelle existante, archives, versions, code, tests et ReineRouge inchangés. Aucun nouveau tag ni exécution destructive.
- Vérification documentaire : 6/6 tests du générateur ; profils général, D04/D05/D18/D19/D21/D22 seul et conjoint à 65 000 caractères, D09/D17 seuls à 65 000 ; D09/D17 conjoints à 75 000 (limite 65 000 déjà insuffisante avant P0024). Omissions explicites, aucune source obligatoire retirée. Application/réversion et liens contrôlés ; validation et signature Nicolas attendues.

## 2026-12-21 — P0024 publié et vérifié

- MasterLib dev `346bfe248e7ade11e8c4600046d040732429710c`, parent `526b568a2d291fbfc5410d6798c2fa13cd4acea4`, arbre `3b7dffc08625cea4844e7b1f170efb4c9e58c438` identique au résultat documentaire testé. Signature GitHub vérifiée (`verified: true`, `reason: valid`). ReineRouge dev `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df`, signature GitHub valide, inchangé. Pas de nouveau test runtime pour P0024.

## 2026-12-21 — P0025 / D05f.4a proposé : organisation IHM

- Base MasterLib dev exacte `346bfe248e7ade11e8c4600046d040732429710c`, ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` (référence, aucun patch). Périmètre convenu P0024 : titre, commandes globales, diagnostic indisponible sur une ligne, registre compact et actualisation locale, modèle avant UML, incidents et performances repliables. Contextes et orchestration/exports P0026–27 non implémentés. Pas de commande ni droit nouveau.
- Code : `src/masterihm/web/{index.html,style.css,app.js,trace.js,uml.js}`. Un seul snapshot, rendu local conditionnel et reprise sur cache confirmé, mode manuel propre au registre ; métriques hôte existantes, pas de Benchmark lancé. Repli UML conserve l'action déjà soumise et suspend uniquement la lecture du DOT ; repli modèle désactive l'accès au contrôle global en en-tête jusqu'à réouverture, sans changement du choix ON/OFF. Registre/modèle/UML ouverts par défaut ; incidents et performances fermés. Aucun changement backend, protocole, ServiceIhm, Kernel, MasterBus, Rich, module, CLI ou dépendance.
- Tests : avant modification sur clone exact, 6/6 HTTP réel (dont jobs CLI/app_core) et 10/10 JS. Après : 15/15 `test_web_*.py` (HTTP local 6, modèle 3, trace 1, UML 5) ; 24/24 ciblés (refresh UML 3, sécurité bus 8, projection 5, santé 5, visibilité Rich 1, ressources packagées 2). Environnement Python 3.12.16, psutil 7.2.2, Pylint 4.2.0, Node 24.24.0, imports depuis `src/`, Graphviz présent, projets temporaires isolés. DOM simulé 17/17 : `node --test tests/test_web_registry_ui.cjs tests/test_web_model_ui.cjs tests/test_web_uml_ui.cjs` ; nouveaux cas repli, gel manuel, cache 304, panne/fraîcheur, reprise DOT et action ON pendant repli. Tests HTTP/noyau réels distincts du DOM simulé. Rendu graphique non contrôlé : lanceur Chromium présent mais binaire absent ; pas de benchmark de performance ni suite intégrale annoncés. Terrain : vérifier nouvelle grille, repli/reprise de chaque famille, mode manuel et automatique indépendant, ON/OFF trace, job UML pendant repli, Rich et affichage ThinkPad.
- Bilan documentaire : README (descriptions), analyse code (observation du rendu antérieur), index D05 (test UI), carnet (état et base), fiche web (contrat de consultation et organisation), journal (publications et preuves). Conserver les anciens textes ; méthodes/règles communes/spécifiques, contexte.json (sélections inchangées), autres fiches, archives, versions, ReineRouge inchangés. Aucun tag. Contexte 6/6 tests, profils général et D05 seuls et conjoints sous 65 000 caractères, omissions explicites. Application/réversion contrôlées sur copie exacte, arbres concordants ; validation et commit signé Nicolas attendus.

## 2026-12-21 — P0025 publié et vérifié

- MasterLib dev `dd3c03b48a5ce8921d39b4ddcca19bab1000d6aa`, parent `346bfe248e7ade11e8c4600046d040732429710c`, arbre `65cad6f9735a2e517938e87b3b933c45fca2e7a4` identique au patch P0025 isolé (15 fichiers). Commit avec signature SSH présente ; validation cryptographique locale non réalisée faute de fichier allowed signers. ReineRouge dev `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé.
- Nicolas confirme la publication et accepte P0026 ; captures ThinkPad : registre compact, processus et threads, Rich, modèle et trace ON. Aucun incident récent dans Rich sur capture ; ce n'est pas une preuve de tous les scénarios repli/reprise.

## 2026-12-21 — P0026 / D05f.4b-D19a proposé : MasterContext

- Base exacte MasterLib `dd3c03b48a5ce8921d39b4ddcca19bab1000d6aa`. Module déclaré `context`, commande par défaut `context.build`, même moteur autonome, job intégré et interface client public. Gel des révisions avant lecture séparée, deux MD par job, budget par fichier, entrées sans chemin arbitraire, artefacts privés et exclusifs. Pas de changement de noyau, CLI, MasterService, MasterBus, contrôleur, politique, dépendance, IHM ni consommateur. Pas de diagnostic commun, d'export Web ni de contexte public D19b.
- Avant : 6/6 tests du moteur et 10/10 contrat/module sur la base exacte avec dépendances déclarées (première exécution Python système incomplète faute de Rich/Pylint, rejouée avec le venv existant). Après : 111/112 tests Python réussis, 1 optionnel Pyreverse non activé, dont 8 nouveaux cas D19a et vraie annulation en cours ; 3/3 tests packagés rejoués dont un nouveau, 17/17 DOM Node. Python 3.12.16, psutil 7.2.2, Pylint 4.2.0, Node 24.24.0 ; imports depuis src, noyau et application de test réels ; perturbation Git contrôlée sur instance temporaire. Pas d'essai terrain ni de benchmark, avertissements datetime.utcnow préexistants.
- La roue a été construite et installée à part : manifeste/point d'entrée découverts ; l'absence de checkout est refusée explicitement. Les deux vrais dépôts au SHA de base ont fourni 63 272 et 31 840 caractères séparément, via le script module direct (pas de lancement de la vraie application métier). Aucune sauvegarde de ces documents hors de l'espace de vérification ; pas d'authentification distante.
- Bilan documentaire : README (descriptions), analyse et architecture (constats et composants), index D19 (sources/tests), carnet et journal (base, périmètre, preuves), fiches MasterContext, MasterModule, MasterBoot, MasterDoc, MasterLib et Web (contrats et statut), historiques conservés. Méthodes/règles et contrat app_core public D19b, context.json (sélections inchangées), erreurs, archives, versions et dépôt ReineRouge inchangés. Contexte candidat : général et D05 seuls/conjoints, D19 seul sous 65 000 ; D19 conjoint nécessite désormais 75 000 (D09/D17 conjoints également). Deux sorties séparées sous 65 000 chacune, aucune source obligatoire retirée. Application/réversion sur copie de la base exacte vérifiées, arbre concordant ; contrôle du registre projeté rejoué (8/8 D19a). Validation terrain et publication signée Nicolas attendues, aucun tag.

## 2026-12-21 — P0026 publié / D05f.4b-D19a

- Commit signé déclaré poussé par Nicolas : `6c4d1f7e1932f1e2e68b7cf982e82badafa7fa0e`, parent `dd3c03b48a5ce8921d39b4ddcca19bab1000d6aa`, arbre `e7048ebd0a03cf67ed6389181f2741595596b0d3` concordant avec le patch testé, ref locale origin/dev identique et signature SSH présente dans l’objet (vérification cryptographique locale non disponible faute de signataire configuré). ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé.
- Terrain ThinkPad communiqué : `master help context`, `master context` COMPLETED, deux MD (63 271 et 31 840 caractères, budgets respectés, MasterLib dirty à la génération antérieure au push), copie utilisateur ; après redémarrage, catalogue `context` et Rich module/job/subprocess visibles (STOPPED après exécution). Nicolas valide la poursuite. Pas de nouvelle mesure ni nouvelle campagne de tests terrain revendiquée.

## 2026-12-21 — P0027 / DOC-D18-D23-D05f.4c proposé

- Base P0026 publiée ci-dessus. Décision Nicolas : annulation du seul diagnostic et de ses jobs sans bloquer APP_CORE, progression générique, Rich affiche `RUNNING 65 %` dans État sur chaque job mesurable sans nouvelle colonne, barres CLI/Web. Second arbitrage Nicolas du 21/12/2026 suite au rapport externe « Analyse MasterContext MasterLib » (Gemini, 14:17, contexte P0026) : priorité D19c, qualité et fractalisation du contexte, constats à reproduire et cadrer ; pause après documentation. Ensuite seulement : annulation individuelle D18, progression D23, coordinateur D05f.4c puis intégration et validation interfaces. P0027 est documentaire ; numéros fonctionnels à partir de P0028 attribués à la production, alpha-5 reste cible.
- Bilan : carnet et index (états, ordre et critères, D19c/D23), analyse (constat ciblé D18), architecture et fiches MasterContext/MasterBoot/MasterLib/MasterDoc (publication factuelle), MasterContext, MasterModule/Web (cadrage cible), README (navigation), journal (preuves), context.json (sélection D23 obligatoire ciblée). Méthodes/règles et contrat app_core actuels, erreurs, versions, archives, code/tests, dépôt ReineRouge inchangés. Aucun nouveau contrat runtime mis en œuvre et aucun tag.
- Contrôles documentaires : 6/6 tests du générateur avec PYTHONPATH=src (premier appel sans chemin d’import non concluant, rejoué) ; contextes général, D05, D18, D19, D23, D22, D09, D17 seuls à 65 000 caractères, mêmes profils conjoints à 65 000 sauf D19/D09/D17 à 75 000 (limites préexistantes) ; sections D19c et D23 présentes dans leurs profils ciblés, omissions explicites, aucune source obligatoire retirée. Diff/liens et application/réversion sur copie exacte contrôlés. Pas de nouvelle validation runtime ; signature et publication Nicolas attendues.
