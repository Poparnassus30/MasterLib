---
id: "architecture"
title: "Architecture — MasterLib"
description: "Cartographie globale, composants, responsabilités, dépendances et orientation vers les chantiers."
category: "analyse"
role: "architecture"
shared: false
---

# Architecture — MasterLib

2026-12-19 — P0008-r2 : document propre à MasterLib. Les observations et références croisées antérieures restent des preuves datées ; les évolutions métier relèvent du dépôt ReineRouge.

2026-12-19 — Cartographie de navigation P0004. Bases documentaires vérifiées : MasterLib `cb3426290cbc546e040a052584b844bce22c5581`, ReineRouge `212abc005c96f26c5093aebe11ab636e2b9e5af4`. Les sources et tests n'ont pas changé depuis la [revue du 18 décembre](ANALYSE_CODE.md) ; aucun nouveau test runtime. La cartographie indique les responsabilités, les points d'entrée et les frontières, pas un UML exhaustif ni une garantie de fonctionnement en tous scénarios.

## Niveau global : deux dépôts, un runtime local par projet

MasterLib fournit le boot, le noyau, les gestionnaires, les communications, les services, le framework de modules et la supervision. ReineRouge fournit `app_core`, chargé dans un processus enfant distinct, et ses futurs traitements métier. Le code de MasterLib ne dépend pas du métier de ReineRouge. Chaque projet utilise son propre contexte runtime et son identité locale ; la distribution entre nœuds n'est pas implémentée comme architecture opérationnelle.

Le [schéma des processus et échanges](ANALYSE_CODE.md#1-cartographie-du-fonctionnement-actif) et les [flux principaux](ANALYSE_CODE.md#2-contrats-déchange-et-de-cycle-de-vie-à-protéger) restent la référence de la revue. Les deux circuits sont distincts : KernelBus pour le contrôle local du noyau ; MasterBus pour les échanges entre composants. L'IHM de supervision observe, elle ne pilote pas le métier.

## Niveau composants — index des responsabilités

| Composant | Rôle et frontière | Fiche responsable |
| --- | --- | --- |
| MasterBoot | CLI, préparation du projet, contrôle du démarrage/arrêt, installation ; ne porte pas le traitement métier. | [MasterBoot](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterboot/MASTERBOOT.md) |
| MasterKernel / System | Cycle de vie des processus et threads, supervision, registre, configuration, identité locale, incidents ; KernelBus. | [MasterKernel](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterkernel/MASTERKERNEL.md) |
| MasterBus | Broker IPC local, clients, enveloppes, routage, trace et sécurité. | [MasterBus](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterbus/MASTERBUS.md) |
| MasterService | Routeur de demandes autorisées vers ModuleController ; l'ancien package bus est une compatibilité. | [MasterService](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterservice/MASTERSERVICE.md) |
| MasterModule | Catalogue, manifestes déclaratifs v1 (P0009 publié), aide et admission génériques, contrôle de jobs, runtime isolé et journaux ; Pyreverse opérationnel ; Benchmark autonome et intégré, P0010 publié ; adaptateur MasterContext P0026 publié. | [MasterModule](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) |
| MasterIhm | Service d'état et de métriques, Rich externe, web supervisé, observation et action UML dédiée. | [MasterIhm](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM.md) |
| ReineRouge | Application métier supervisée, consommateur bus ; traitements métier non implémentés. | [ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/dev/docs/technique/reinerouge/REINEROUGE.md) |
| MasterStruct | Package de structures et schémas présents ; intégration exacte à qualifier, pas un moteur cognitif validé. | [MasterStruct](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterstruct/MASTERSTRUCT.md) |
| MasterDoc | Squelette de documentation standardisée ; futur livre technique et intégration à décider. | [MasterDoc](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERDOC.md) |
| MasterContext | Moteur documentaire autonome P0005 ; job context déclaré P0026/D19a publié, D19b différé. | [MasterContext](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastercontext/MASTERCONTEXT.md) |

## Niveau chantier — lecture ciblée

Ouvrir [INDEX_CHANTIERS.md](INDEX_CHANTIERS.md) pour passer du diagnostic Dxx aux fichiers d'entrée, composants et tests pertinents. Le [carnet](../suivi/CARNET_ROUTE.md) reste l'autorité de l'état et des priorités. En partant d'un chantier, lire ses documents techniques et ses fichiers ciblés, suivre les appels et dépendances utiles ; ne pas relire tous les anciens modules sans raison.

Les paquets et fichiers historiques restent conservés. Une présence dans Git ou un graphe statique n'est pas une preuve d'exécution. En particulier, les modules historiques, les fonctionnalités réseau/nœuds, le stockage blockchain, les services anciens et les structures cognitives ne sont pas déclarés opérationnels par cet index. La description d'une architecture future ne doit pas être mélangée à un schéma runtime validé.

## Historique de l’ouverture (2026-12-18)


> ["
> 2026-12-18 — Emplacement de la cartographie globale : composants actifs, processus, interfaces, liens entre les composants et rôle de l’application métier. À construire à partir de l’analyse du code et des documents techniques existants. Ne pas confondre architecture cible et architecture implémentée.
>
> Voir [analyse du code](ANALYSE_CODE.md) et l’[index des documents](../README.md).
> "]

## Historique P0004 — description remplacée

> ["
> | MasterDoc | Squelette de documentation standardisée ; futur livre technique et générateur de contexte à concevoir. | [MasterDoc](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERDOC.md) |
> "]


## Historique P0006 — information remplacée

> ["
> | MasterModule | Catalogue, manifestes, contrôle de jobs, runtime isolé et journaux ; Pyreverse opérationnel dans le périmètre validé. | [MasterModule](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) |
> "]

## Historique antérieur à P0008-r2 (non actif)

> ["
> # Architecture — MasterLib / ReineRouge
> "]

## Historique avant P0009 (non actif)

> ["
> | MasterModule | Catalogue, manifestes, contrôle de jobs, runtime isolé et journaux ; Pyreverse opérationnel ; Benchmark autonome en préparation (hors catalogue avant D09). | [MasterModule](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) |
> "]

## Historique avant P0010 (non actif)

> ["
> | MasterModule | Catalogue, manifestes déclaratifs v1 (P0009 proposé), aide et admission génériques, contrôle de jobs, runtime isolé et journaux ; Pyreverse opérationnel ; Benchmark autonome en préparation (hors catalogue avant D09). | [MasterModule](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) |
> "]

## Historique avant P0011 (non actif)

> ["
> | MasterModule | Catalogue, manifestes déclaratifs v1 (P0009 publié), aide et admission génériques, contrôle de jobs, runtime isolé et journaux ; Pyreverse opérationnel ; Benchmark autonome et proposé en job déclaré P0010. | [MasterModule](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) |
> "]

## Historique avant P0020

> ["
>
> | MasterIhm | Service d'état et de métriques, Rich externe, web supervisé et lecture seule. | [MasterIhm](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM.md) |
>
> "]

## Historique avant P0026 (21/12/2026 — non actif)

> ["
> | MasterModule | Catalogue, manifestes déclaratifs v1 (P0009 publié), aide et admission génériques, contrôle de jobs, runtime isolé et journaux ; Pyreverse opérationnel ; Benchmark autonome et intégré, P0010 publié. | [MasterModule](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) |
> "]

> ["
> | MasterContext | Générateur documentaire autonome publié P0005, hors runtime ; job D19 différé. | [MasterContext](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastercontext/MASTERCONTEXT.md) |
> "]
