---
id: "masterlib"
title: "MasterLib"
description: "Description du socle générique, cartographie des composants et critères de validation propres à MasterLib."
category: "technique"
role: "reference_technique"
shared: false
component: "masterlib"
---

# MasterLib

2026-12-18 — Bibliothèque et socle technique générique des applications métier. Le [guide d’intégration](UTILISER_MASTERLIB.md) décrit les responsabilités actuellement documentées et les points d’entrée de l’application.

## Composants documentés

- [MasterBus](../masterbus/MASTERBUS.md).
- [MasterIhm](../masterihm/MASTERIHM.md).

Les futurs dossiers par composant seront créés quand des documents réellement utiles seront disponibles.

## 2026-12-19 — Cartographie des composants

Le [niveau global](../../analyse_code/ARCHITECTURE.md) décrit les frontières et le [niveau chantier](../../analyse_code/INDEX_CHANTIERS.md) pointe vers les sources et tests utiles. Nouveaux dossiers de navigation : [MasterBoot](../masterboot/MASTERBOOT.md), [MasterKernel](../masterkernel/MASTERKERNEL.md), [MasterService](../masterservice/MASTERSERVICE.md), [MasterModule](../mastermodule/MASTERMODULE.md), [MasterStruct](../masterstruct/MASTERSTRUCT.md). [MasterDoc](../mastermodule/MASTERDOC.md) est une extension future, pas une fonction active. Les contrats spécialisés existants de MasterBus et MasterIhm restent les références.

2026-12-21 — [MasterContext](../mastercontext/MASTERCONTEXT.md) : moteur documentaire autonome publié avec P0005 ; adaptateur déclaratif P0026/D19a publié, sans nouveau service.

2026-12-19 — [Benchmark](../mastermodule/benchmark/BENCHMARK.md) : instrument autonome D17 publié ; admission job publiée et validée dans P0010 via D09a, sans retouche centrale.

## 2026-12-19 — Validation spécifique MasterLib

Les critères ci-dessous sont repris de la méthode commune antérieure à P0008-r2. Les preuves existantes sont conservées ; les nouvelles vérifications sont propres à MasterLib. ReineRouge est un consommateur réel de test, non une condition de modification de son dépôt.

### Matrice de non-régression MasterLib

Sélectionner les parcours touchés et leurs consommateurs ; relever la référence avant puis rejouer les mêmes conditions après. La suite versionnée constitue une base, pas un substitut à des essais de cycle de vie réel.

| Périmètre | Parcours à vérifier selon le changement |
| --- | --- |
| Kernel, boot et supervision | `master start`, `status`, `stop`, `reboot` ; PID/PPID, absence de processus orphelins, états terminaux, reprise de worker ; D01/D02 en conditions dégradées. |
| MasterBus | Requêtes/réponses corrélées, publication, destinataires isolés, refus de droit, réception/réveil, boîte pleine, perte visible, redémarrage du broker. |
| Module / job | Admission/refus, UUID, quick/full Pyreverse avec les dépendances présentes, quatre artefacts full et provenance, fin/erreur/annulation, consultation après perte de notification ; D18. |
| ServiceIhm / Rich / web | Snapshot initial, changements, génération/révision, métriques séparées, reprise D07, Rich lecture seule et refus web hors action UML D05e, navigation UML et trace D05d ; essais réels du rendu si l'interface change. |
| Configuration / paquet | Relecture réussie et invalide, ajout/retrait de clés, maintien du dernier état valide (D10 à réaliser) ; roue installée hors dépôt, ressources et points d'entrée, compatibilité déclarée. |
| ReineRouge | Véritable `src/app.py` sous Kernel, inscription au bus, arrêt réel, compatibilité des commandes/contrats utilisés. |
| Performance | D17 : même charge et même environnement, CPU/RAM, volumes, latences, pertes, état des jobs et retour au repos. Faire les mesures avant de définir des seuils ou modifier le fonctionnement. |

### Exécution et preuves

- Vérifier le SHA de MasterLib et des consommateurs utilisés en test, l'interpréteur Python, versions et chemin d'import de MasterLib (`python -c 'import masterbus; print(masterbus.__file__)'`). Éviter de tester sans le savoir la version installée ailleurs.
- Dans le dépôt MasterLib, dans un environnement de test approprié : `python -m unittest discover -s tests -v`. Pour un clone non installé utiliser `PYTHONPATH="$PWD/src"`. Le test full optionnel est activé avec `MASTERLIB_TEST_PYREVERSE_FULL=1` lorsque Pylint/Pyreverse et Graphviz sont présents. Vérifier les versions réellement utilisées. Séparer tests recensés, exécutés, réussis, échecs et exclusions ; ne pas annoncer la réussite de la suite complète si une partie est exclue.
- Lancer arrêts, pannes, saturations, essais d'installation et benchmarks sur un projet temporaire distinct, avec identité et répertoires runtime propres ; nettoyage garanti. Ne pas toucher une instance perso en service ni désinstaller l'environnement de développement. Ne pas remplacer un composant réel par un nouveau simulacre pour réussir un test d'intégration.
- Conserver les résultats nettoyés, les commandes, les critères démontrés et non démontrés dans [SUIVI_PATCHS.md](../../suivi/SUIVI_PATCHS.md), les [erreurs](../../analyse_erreur/ANALYSE_ERREUR.md) et le [carnet](../../suivi/CARNET_ROUTE.md) lorsque pertinent. Les limites de la revue du 18 décembre restent décrites dans [ANALYSE_CODE.md](../../analyse_code/ANALYSE_CODE.md) ; aucun nouveau test effectué par P0003.

## Historique avant P0010 (non actif)

> ["
> 2026-12-19 — [Benchmark](../mastermodule/benchmark/BENCHMARK.md) : instrument autonome D17 destiné à MasterModule après D09, sans inscription au catalogue.
> "]

## Historique avant P0011 (non actif)

> ["
> 2026-12-19 — [Benchmark](../mastermodule/benchmark/BENCHMARK.md) : instrument autonome D17 publié ; admission job proposée dans P0010 via D09a, sans retouche centrale.
> "]

## Historique avant P0020

> ["
>
> | ServiceIhm / Rich / web | Snapshot initial, changements, génération/révision, métriques séparées, reprise D07, lecture seule et refus web, navigation UML et trace D05d ; essais réels du rendu si l'interface change. |
>
> "]

## Historique avant P0026 (21/12/2026 — non actif)

> ["
> 2026-12-19 — [MasterContext](../mastercontext/MASTERCONTEXT.md) : bibliothèque autonome de contexte technique proposée par P0005, hors runtime ; D19 pour l’adaptateur job.
> "]
