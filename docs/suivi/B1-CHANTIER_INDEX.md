---
id: "b1"
title: "Index de lecture par chantier Dxx"
description: "Référentiel des chantiers et de leurs fiches techniques, sources, tests et points d’entrée de lecture."
category: "suivi"
role: "referentiel"
shared: false
---

# Index de lecture par chantier Dxx

2026-12-19 — Carte de navigation P0004, construite à partir de la revue du 18 décembre et de l'inventaire Git vérifié. Aucun nouveau constat de validation. Les fichiers sont des points d'entrée, pas une liste exhaustive des fichiers à modifier. Les tests cités sont ceux à consulter ou à rejouer selon le périmètre ; leur présence ne valide pas les cas encore ouverts. Les chemins sans préfixe désignent MasterLib ; `RR:` désigne ReineRouge. Le détail de l'état courant, des critères et des reports reste dans [CARNET_ROUTE.md](../suivi/CARNET_ROUTE.md). Les règles de test sont dans [METHODE_VALIDATION.md](../methodes/METHODE_VALIDATION.md).

| Diagnostic | Fiche technique | Sources à lire en premier | Tests de référence / travail restant |
| --- | --- | --- | --- |
| D01 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterkernel/MASTERKERNEL.md) | `src/masterkernel/kernel/masterkernel.py`, `src/masterkernel/system/system_subprocess.py`, `src/masterkernel/system/system_thread.py`, `src/masterkernel/system/system_registre.py`, `src/masterboot/controller.py`, `src/mastermodule/controller.py`, `src/masterservice/masterservice.py` | `tests/test_shutdown_registry.py`, `tests/test_reboot_cli.py`. Arrêt avec job actif, délais, état final réel. |
| D02 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM.md) | `src/masterihm/service_ihm.py`, `src/masterkernel/kernel/masterkernel.py`, `src/masterkernel/system/system_thread.py` | `tests/test_ihm_health.py`, `tests/test_ihm_publish_retry.py`, `tests/test_ihm_worker_recovery.py`. Panne réelle et reprise sans duplication. |
| D03 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterbus/MASTERBUS_TRACE.md) | `src/masterbus/trace.py`, `src/masterbus/broker.py`, `src/masterbus/client.py`, `src/masterservice/masterservice.py` | `tests/test_masterbus_trace.py`. Observation et causalité ; coût D17. |
| D04 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterbus/MASTERBUS_SECURITE.md) | `src/masterbus/security.py`, `src/masterbus/broker.py`, `src/masterbus/client.py`, `src/masterkernel/kernel/masterkernel.py` | `tests/test_bus_security.py`. Droits locaux ; distant séparé, non actif. |
| D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterihm/model_links.py`, `src/masterbus/security.py`, `src/masterbus/trace.py`, `src/masterbus/broker.py`, `src/masterbus/client.py`, `src/masterkernel/kernel/masterkernel.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`, `tests/test_web_registry_ui.cjs`, `tests/test_ihm_projection.py`, `tests/test_masterbus_trace.py`, `tests/test_benchmark.py`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2 projection registre et flux (model_links.py/model_projection.js) ; D05f.3 P0023 contrôle global OFF/ON à la source (génération, autorisation, relance), réglages et mesure. D05f.4a/P0025 : panneaux, lecture partagée et DOM ; D05f.4b–c : adaptateur contexte D19a, diagnostic commun et nouveaux tests d'intégration/annulation/exports. |
| D06 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM.md) | `src/masterihm/service_ihm.py`, `src/mastermodule/controller.py`, `src/masterkernel/system/system_registre.py` | `tests/test_ihm_projection.py`, `tests/test_job_terminal.py`. Identités et projection des jobs/artefacts. |
| D07 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_SYNCHRONISATION.md) | `src/masterihm/synchronization.py`, `src/masterihm/service_ihm.py`, `src/masterihm/web/snapshot_feed.py`, `src/masterihm/console/kernel_ihm.py` | `tests/test_ihm_resynchronization.py`, `tests/test_ihm_publish_retry.py`, `tests/test_web_ihm_local.py`. Génération, révision, perte, reconnexion. |
| D08 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterkernel/MASTERKERNEL.md) | `src/masterkernel/system/system_registre.py`, `src/masterkernel/kernel/masterkernel.py`, `src/masterkernel/system/system_config.py`, `src/mastermodule/controller.py` | Politique locale AUTO/MANUAL/OFF à définir ; tests dédiés à créer. |
| D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/masterboot/cli.py`, `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py`, `src/mastermodule/module/module_benchmark/main.py`, `src/mastermodule/module/module_benchmark/manifest.json` | `tests/test_module_commands.py`, `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`, `tests/test_benchmark.py`. D09a / P0009 : découverte déclarative, aide/commande `master`, soumission programmatique, autonomie et admission générique ; tests Pyreverse et module déclaré Benchmark. D09b : déclenchement automatique autorisé/politique ; contrat à concevoir. |
| D10 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterkernel/MASTERKERNEL.md) | `src/masterkernel/system/system_config.py`, `src/masterkernel/system/system.py`, `RR:config/config.ini` | Relecture transactionnelle et validation ; tests dédiés à créer. |
| D11 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterboot/MASTERBOOT.md) | `pyproject.toml`, `src/masterboot/scripts/`, `src/masterboot/controller.py`, `src/mastermodule/catalog.py`, `templates/` | `tests/test_packaged_resources.py`. Installation hors dépôt, manifestes et ressources. |
| D12 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterlib/MASTERLIB.md) | `tests/` | Transversal : reprendre la matrice de validation et ajouter les essais réels nécessaires ; ne pas supposer couverture exhaustive. |
| D13 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM.md) | `src/masterihm/service_ihm.py`, `src/masterihm/web/uml.py`, `src/masterkernel/system/system_registre.py` | `tests/test_web_uml.py`. Instrumentation ciblée future ; tests actuels ne valident pas les liens d’instances. |
| D14 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/mastermodule/module/module_pyreverse/main.py`, `src/mastermodule/module/module_pyreverse/provenance.py`, `src/mastermodule/runtime.py` | `tests/test_pyreverse_provenance.py`, `tests/test_pyreverse_modes.py`. Empreintes et provenance, quick/full. |
| D15 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterboot/MASTERBOOT.md) | `RR:.gitignore`, `src/masterkernel/paths.py` | Exclusions et identité persistante ; contrôler Git et artefacts, pas de purge automatique. |
| D16 | [Index ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/dev/docs/analyse_code/INDEX_CHANTIERS.md) | RR: `src/app.py` | Chantier métier, voir dépôt propriétaire ; conserver contrats publics MasterLib. |
| D17 | [Benchmark](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/benchmark/BENCHMARK.md) · [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterlib/MASTERLIB.md) | `src/mastermodule/module/module_benchmark/`, `src/masterbus/broker.py`, `src/masterbus/trace.py`, `src/masterbus/client.py`, `src/masterihm/service_ihm.py`, `src/masterihm/web/snapshot_feed.py`, `src/masterihm/web/trace_feed.py`, `src/masterihm/web/server.py`, `src/masterihm/web/app.js`, `src/masterihm/web/trace.js`, `src/masterihm/web/uml.py`, `src/masterihm/web/uml.js`, `src/mastermodule/controller.py`, `src/mastermodule/module/module_pyreverse/main.py`, `RR:src/app.py` | `tests/test_benchmark.py`, `tests/test_masterbus_trace.py`, `tests/test_web_trace.py`, `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`. Mesurer avant de modifier ; tests existants ne sont pas un benchmark. Voir cadrage D17 dans le carnet. |
| D18 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/mastermodule/client.py`, `src/masterboot/cli.py`, `src/masterservice/masterservice.py`, `src/masterkernel/kernel/masterkernel.py` | `tests/test_job_terminal.py`, `tests/test_shutdown_registry.py`. Annulation en cours et en attente, course avec fin, résultat terminal consultable ; rétention à cadrer ; annulation individuelle ciblée, concurrence et droits à tester. |
| D19 | [MasterContext](../technique/mastercontext/MASTERCONTEXT.md) | `src/mastercontext/`, `tools/build_ia_context.py`, `src/mastermodule/module/module_ai_context/`, `src/mastermodule/controller.py`, `src/mastermodule/catalog.py`, `src/masterservice/masterservice.py`, `src/masterboot/cli.py` | `tests/test_ai_context.py`, `tests/test_context_module.py`, `tests/test_module_commands.py`, `tests/test_packaged_resources.py`. D19a : job déclaré, deux MD et provenance, CLI/app_core/annulation ; D19b différé après D09 ; D19c qualité/fractalisation : sélection, omissions, hiérarchie et budgets à reproduire avec tests du générateur et du job. |
| D20 | [Cadrage dans le carnet](../suivi/CARNET_ROUTE.md#2-état-et-planification-par-tag--tableau-de-référence) | `src/masterkernel/paths.py`, `src/masterstruct/`, `src/masterstruct/schemas/knowledge.py` | Inventorier stockages existants et contrats ; aucun package MasterData ni test spécifique existant. Définir les preuves avant implémentation. |
| D21 | [MasterBus — étude de livraison](../technique/masterbus/MASTERBUS.md#d21--étude-de-fiabilité-et-de-livraison-proposée) | `src/masterbus/broker.py`, `client.py`, `envelope.py`, `security.py`, `trace.py` ; producteurs ServiceIhm/ModuleController et consommateurs | `tests/test_masterbus_trace.py`, `tests/test_ihm_publish_retry.py`, `tests/test_bus_security.py`, `tests/test_job_terminal.py`. Inventorier contrats/retry, saturation, fan-out, reprise, idempotence et persistance éventuelle ; nouveaux tests à définir. |
| D22 | [MasterBoot — purge](../technique/masterboot/MASTERBOOT.md#d22--purge-locale-proposée) | `src/masterboot/cli.py`, `src/masterboot/controller.py`, `src/masterboot/workspace.py`, `src/masterkernel/paths.py`, `src/masterstruct/` et producteurs d'artefacts | Inventaire de propriété/rétention, garde instance arrêtée, exclusions D15, arrêt E0013, tests de purge dédiés à créer. |
| D23 | [Progression générique](../technique/mastermodule/MASTERMODULE.md#d23--progression-générique-des-jobs) | `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/mastermodule/client.py`, `src/masterboot/cli.py`, `src/masterservice/masterservice.py`, `src/masterkernel/system/system_registre.py`, `src/masterihm/service_ihm.py`, `src/masterihm/console/kernel_ihm.py`, `src/masterihm/web/app.js`, les trois modules déclarés | `tests/test_job_terminal.py`, `tests/test_ihm_projection.py`, `tests/test_web_registry_ui.cjs`, `tests/test_benchmark.py`, `tests/test_context_module.py`, `tests/test_pyreverse_modes.py` ; nouveaux cas de progression et sécurité à créer. |

Après avoir choisi un chantier, vérifier son SHA, lire les contrats et suivre les appels réels. Si une dépendance supplémentaire apparaît, élargir l’analyse de façon justifiée et documenter le lien ; ne pas ouvrir tous les modules historiques par défaut. Le futur générateur pourra extraire la partie utile de cet index sans copier tout le code.


## Historique P0006 — information remplacée

> ["
> | D17 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterlib/MASTERLIB.md) | `src/masterbus/broker.py`, `src/masterbus/trace.py`, `src/masterbus/client.py`, `src/masterihm/service_ihm.py`, `src/masterihm/web/snapshot_feed.py`, `src/masterihm/web/trace_feed.py`, `src/masterihm/web/server.py`, `src/masterihm/web/app.js`, `src/masterihm/web/trace.js`, `src/masterihm/web/uml.py`, `src/masterihm/web/uml.js`, `src/mastermodule/controller.py`, `src/mastermodule/module/module_pyreverse/main.py`, `RR:src/app.py` | `tests/test_masterbus_trace.py`, `tests/test_web_trace.py`, `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`. Mesurer avant de modifier ; tests existants ne sont pas un benchmark. Voir cadrage D17 dans le carnet. |
> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. Contrat générique à concevoir ; compatibilité Pyreverse. |
> "]

## Historique P0007 — texte remplacé par P0008

> ["
> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. Contrat générique à concevoir ; compatibilité Pyreverse.  Double exécution depuis les sources et en mode intégré ; admission Benchmark à valider. |
> "]

## Historique antérieur à P0008-r2 (non actif)

> ["
> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/masterboot/cli.py`, `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. D09a : découverte déclarative, aide/commande `master`, autonomie et admission générique ; tests Pyreverse et nouveau module. D09b : déclenchement automatique autorisé/politique ; contrat à concevoir. |
>
> | D16 | [ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/dev/docs/technique/reinerouge/REINEROUGE.md) | `RR:src/app.py`, `RR:main.py`, `src/masterbus/client.py`, `src/masterservice/masterservice.py` | Définir les contrats métier et l’instrumentation ; smoke test historique, pas de suite métier versionnée. |
> "]

## Historique avant P0009 (non actif)

> ["
> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/masterboot/cli.py`, `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. D09a : découverte déclarative, aide/commande `master`, soumission programmatique, autonomie et admission générique ; tests Pyreverse et nouveau module. D09b : déclenchement automatique autorisé/politique ; contrat à concevoir. |
> "]

## Historique avant P0010 (non actif)

> ["
> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/masterboot/cli.py`, `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_module_commands.py`, `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. D09a / P0009 : découverte déclarative, aide/commande `master`, soumission programmatique, autonomie et admission générique ; tests Pyreverse et nouveau module. D09b : déclenchement automatique autorisé/politique ; contrat à concevoir. |
> "]

## Historique avant P0013 (non actif)

> ["
> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_web_trace.py`. D05a–d : registre, UML, trace, lecture seule. |
> "]


## Historique avant P0016

> ["
>
> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_web_trace.py`. D05a–d : registre, UML, trace, lecture seule. Pour D05e : lire aussi `src/masterservice/masterservice.py`, `src/mastermodule/controller.py`, les profils de droits et les tests d’admission, avant de définir le contrat. |
>
> "]

## Historique avant P0017

> ["
>
> | D01 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterkernel/MASTERKERNEL.md) | `src/masterkernel/kernel/masterkernel.py`, `src/masterkernel/system/system_subprocess.py`, `src/masterkernel/system/system_thread.py`, `src/masterkernel/system/system_registre.py`, `src/masterboot/controller.py` | `tests/test_shutdown_registry.py`, `tests/test_reboot_cli.py`. Arrêt avec job actif, délais, état final réel. |
>
> "]

## Historique avant P0018

> ["
>
> | D02 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM.md) | `src/masterihm/service_ihm.py`, `src/masterkernel/kernel/masterkernel.py`, `src/masterkernel/system/system_thread.py` | `tests/test_ihm_health.py`, `tests/test_ihm_publish_retry.py`. Panne réelle et reprise sans duplication. |
>
> "]

## Historique avant P0019

> ["
>
> | D18 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/mastermodule/client.py`, `src/masterservice/masterservice.py`, `src/masterkernel/kernel/masterkernel.py` | `tests/test_job_terminal.py`, `tests/test_shutdown_registry.py`. Annulation en cours et course avec fin, résultat terminal consultable. |
>
> "]

## Historique avant P0020

> ["
>
> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_web_trace.py`. D05a–d : registre, UML, trace, lecture seule ; E0008 lecteur DOT. D05f proposé : registre + trace, identité app_core, carte et panneaux. Pour D05e : lire aussi `src/masterservice/masterservice.py`, `src/mastermodule/controller.py`, les profils de droits et les tests d’admission, avant de définir le contrat. |
>
> "]

## Historique avant P0021

> ["
> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterbus/security.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`. D05a–e : registre, UML, trace, action dédiée ; D05f carte runtime et panneaux. |
> "]

## Historique avant P0022

> ["
>
> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterbus/security.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2/3 registre, flux, contrôle. |
>
> "]

## Historique avant P0023

> ["
>
> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterihm/model_links.py`, `src/masterbus/security.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`, `tests/test_ihm_projection.py`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2 projection registre et flux (model_links.py/model_projection.js) ; D05f.3 contrôle à la source et mesure. |
>
> "]

## Historique avant P0024 (21/12/2026 — non actif)

> ["
> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterihm/model_links.py`, `src/masterbus/security.py`, `src/masterbus/trace.py`, `src/masterbus/broker.py`, `src/masterbus/client.py`, `src/masterkernel/kernel/masterkernel.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`, `tests/test_ihm_projection.py`, `tests/test_masterbus_trace.py`, `tests/test_benchmark.py`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2 projection registre et flux (model_links.py/model_projection.js) ; D05f.3 P0023 contrôle global OFF/ON à la source (génération, autorisation, relance), réglages et mesure. |
> "]

> ["
> | D19 | [MasterContext](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastercontext/MASTERCONTEXT.md) | `src/mastercontext/`, `src/mastermodule/controller.py`, `src/mastermodule/catalog.py` | Différé après D09 : adapter le moteur autonome en job générique, droits, entrée/sortie, annulation et tests dédiés ; aucun module actif ajouté. |
> "]

## Historique avant P0025 (21/12/2026 — non actif)

> ["
> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterihm/model_links.py`, `src/masterbus/security.py`, `src/masterbus/trace.py`, `src/masterbus/broker.py`, `src/masterbus/client.py`, `src/masterkernel/kernel/masterkernel.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`, `tests/test_ihm_projection.py`, `tests/test_masterbus_trace.py`, `tests/test_benchmark.py`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2 projection registre et flux (model_links.py/model_projection.js) ; D05f.3 P0023 contrôle global OFF/ON à la source (génération, autorisation, relance), réglages et mesure. D05f.4 : panneaux, adaptateur contexte D19a, diagnostic commun et nouveaux tests d'intégration/annulation/exports. |
> "]

## Historique avant P0026 (21/12/2026 — non actif)

> ["
> | D19 | [MasterContext](../technique/mastercontext/MASTERCONTEXT.md) | `src/mastercontext/`, `tools/build_ia_context.py`, `src/mastermodule/controller.py`, `src/mastermodule/catalog.py`, `src/masterservice/masterservice.py`, `src/masterboot/cli.py` | `tests/test_ai_context.py`, `tests/test_module_commands.py`. D19a avancé en D05f.4b : job générique et deux MD ; D19b différé après D09. Tests réels à créer. |
> "]
