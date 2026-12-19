# MasterLib

2026-12-18 — Bibliothèque et socle technique générique des applications métier. Le [guide d’intégration](UTILISER_MASTERLIB.md) décrit les responsabilités actuellement documentées et les points d’entrée de l’application.

## Composants documentés

- [MasterBus](../masterbus/MASTERBUS.md).
- [MasterIhm](../masterihm/MASTERIHM.md).

Les futurs dossiers par composant seront créés quand des documents réellement utiles seront disponibles.

## 2026-12-19 — Cartographie des composants

Le [niveau global](../../analyse_code/ARCHITECTURE.md) décrit les frontières et le [niveau chantier](../../analyse_code/INDEX_CHANTIERS.md) pointe vers les sources et tests utiles. Nouveaux dossiers de navigation : [MasterBoot](../masterboot/MASTERBOOT.md), [MasterKernel](../masterkernel/MASTERKERNEL.md), [MasterService](../masterservice/MASTERSERVICE.md), [MasterModule](../mastermodule/MASTERMODULE.md), [MasterStruct](../masterstruct/MASTERSTRUCT.md). [MasterDoc](../mastermodule/MASTERDOC.md) est une extension future, pas une fonction active. Les contrats spécialisés existants de MasterBus et MasterIhm restent les références.

2026-12-19 — [MasterContext](../mastercontext/MASTERCONTEXT.md) : bibliothèque autonome de contexte technique proposée par P0005, hors runtime ; D19 pour l’adaptateur job.

2026-12-19 — [Benchmark](../mastermodule/benchmark/BENCHMARK.md) : instrument autonome D17 destiné à MasterModule après D09, sans inscription au catalogue.
