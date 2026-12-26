---
id: "masterkernel"
title: "MasterKernel"
description: "Noyau superviseur, processus, threads, registre, cycle de vie, arrêt dégradé et dépendances."
category: "technique"
role: "reference_technique"
shared: false
component: "masterkernel"
---

# MasterKernel

2026-12-19 — Responsable de la supervision du socle et du processus métier. Le runtime construit `System`, les chemins, le contexte et `Kernel`, sans importer le traitement métier dans le noyau. Le noyau orchestre démarrage, vérification, relance bornée et arrêt des composants ; Rich reste un observateur externe inscrit. Le registre est l'état observé, non un ordonnanceur.

| Source | Rôle |
| --- | --- |
| `src/masterkernel/runtime.py`, `src/masterkernel/paths.py` | Résolution du projet, runtime et chemins. |
| `src/masterkernel/kernel/masterkernel.py` | `Kernel`, cycle de vie, supervision, broker IPC, app_core, services, arrêt. |
| `src/masterkernel/kernel/kernel_bus.py`, `src/masterservice/transport/ipc/transport_ipc.py` | Contrôle local du noyau, transport distinct de MasterBus. |
| `src/masterkernel/system/system.py` | `System` assemble les gestionnaires, l'identité, les erreurs, le registre et la configuration. |
| `src/masterkernel/system/system_registre.py`, `src/masterkernel/system/system_subprocess.py`, `src/masterkernel/system/system_thread.py` | `ManagerRegistre`, `ManagerSubprocess`, `ManagerThread` : identités, liens, état, processus/threads, notifications. |
| `src/masterkernel/system/system_config.py` | `ManagerConfig`, détection et relecture ; reste à traiter D10. |
| `src/masterservice/errors/` | Codes, exceptions normalisées et ErrorManager. |

D01 : P0017 publié et validé sur périmètre terrain (19/19, 8,67 s) ; E0013 endpoint résiduel intermittent relevé après D02. D02 P0018 publié et validé (19/19, 1,68 s). D18 P0019 publié (27/27 terrain) ; D08/D10 ouverts. Le ModuleScanner historique n'est pas le chemin de job actif.

## D01 — arrêt dégradé

20/12/2026 — Base P0016 `f2fdfe7c098aae99309675fc83206bcc46c80093`. Vrais essais sur projets temporaires : arrêt pendant Benchmark (2,15 s) puis Pyreverse full (2,24 s) avec processus Pylint observé. Registre final cancelled, aucun processus observé encore actif. À la répétition avec un app_core et son enfant ignorant SIGTERM, le registre du service masterkernel.modules reste STOPPING malgré sa sortie : E0010. Le routeur présente la même course dans le code, confirmée par test déterministe.

P0017 : exclusivement ordre et sérialisation des transitions d'arrêt des deux services. Publier état désiré puis STOPPING avant de signaler/réveiller ; le consommateur finalise sous le même verrou, aucun IPC sous le verrou. Arrêt répété sans régression de l'état terminal ; préserver ERROR/CRASHED déjà constatés ; service non démarré STOPPED sans attente fictive. Aucune nouvelle commande ni politique d'arrêt.

Validation : `test_shutdown_registry.py` (8 tests dont scénario réel). Quatre exécutions du scénario réel après correction : Benchmark actif, app_core et enfant réfractaires, 6 processus suivis, 8,73–9,25 s, SIGKILL par le gestionnaire, sans secours CLI, enfant récolté, aucun processus suivi actif, PID et endpoints supprimés, registre final arrêté (hors config/system), job cancelled. Rejeu Pyreverse full : 2,18 s, 5 processus suivis, aucun actif, registre terminal correct. D18/E0011 : client perd la notification d'annulation lors de l'arrêt global ; pas de changement dans P0017.

Critères bornés au scénario observé, pas une preuve pour tous les descendants créés pendant l'arrêt, processus échappés, refus OS ou délai global dépassé. Test terrain ThinkPad attendu ; si scénario différent, relever preuve plutôt qu'affirmer l'arrêt réussi.

## Historique avant P0017

> ["
>
> D01/D02/D18 restent partiels pour les scénarios dégradés, D08/D10 ouverts. Le `ModuleScanner` historique (`src/masterkernel/kernel/kernel_module.py`) n'est pas le chemin de job actif. Préserver les tests de registre, reboot, visibilité Rich, santé et les invariants de [REGLES_MASTERLIB.md](../../methodes/REGLES_MASTERLIB.md).
>
> "]

20/12/2026 — D02/E0012 : ManagerThread.run retire le désir d'activité de l'ancien handle terminé avant son remplacement, préserve sa preuve d'échec. [Validation vraie reprise ServiceIhm](../masterihm/MASTERIHM.md#20122026--d02--perte-contrôlée-dun-worker-réel). E0013 : endpoint broker résiduel distinct de processus orphelin, à arbitrer avant alpha-5.

## Historique avant P0018

> ["
>
> D01 : P0017 testé isolément, validation terrain attendue ; D02/D18 restent partiels, D08/D10 ouverts. Le ModuleScanner historique n'est pas le chemin de job actif.
>
> "]

20/12/2026 — D18/P0019 : après arrêt de l'IHM web, Kernel demande la finalisation des jobs avant de fermer MasterService, ServiceIhm, ModuleController puis les processus. Le contrôleur ferme l'admission et réveille les jobs ; attente des slots jusqu'à échéance de 8 s, appels IPC de réveil bornés (2 s par client de job). En cas de délai, avertissement et poursuite de l'arrêt géré ; pas d'attente infinie ni nouveau processus de supervision. La borne d'attente des slots n'est pas un SLA d'arrêt global. [Résultats et limites](../mastermodule/MASTERMODULE.md#d18--annulation-et-résultat-terminal). E0013 non corrigé dans ce lot.

## Historique avant P0019

> ["
>
> D01 : P0017 publié et validé sur périmètre terrain (19/19, 8,67 s) ; E0013 endpoint résiduel intermittent relevé après D02. D02 P0018 proposé ; D18, D08 et D10 ouverts. Le ModuleScanner historique n'est pas le chemin de job actif.
>
> "]

20/12/2026 — P0020/D05e : le gestionnaire retire aussi les jetons web trace/UML éventuellement hérités avant injection explicite aux seuls processus prévus. Admission de l'action par ModuleController ; aucune modification de l'ordonnancement du noyau.

## Historique avant P0020

> ["
>
> D01 : P0017 publié et validé sur périmètre terrain (19/19, 8,67 s) ; E0013 endpoint résiduel intermittent relevé après D02. D02 P0018 publié et validé (19/19, 1,68 s). D18 P0019 proposé ; D08/D10 ouverts. Le ModuleScanner historique n'est pas le chemin de job actif.
>
> "]

## 20/12/2026 — D05f.2 / P0022 : identification de l'app_core

Lors de `run_script` de l'application métier, le noyau renseigne le rôle
`app_core` dans les métadonnées d'entrée de son gestionnaire de processus
avant le lancement. ServiceIhm peut associer cette entrée à la racine métier,
même si le lancement échoue après création de l'entrée. Aucun changement de
l'admission, de l'ordre de démarrage, de l'autorité du registre ou des états.
La carte de supervision n'est pas un ordonnanceur.

## 21/12/2026 — D05f.3 / P0023

Le Kernel décide des demandes locales de traçage (MasterService), refuse si arrêt ou broker indisponible, applique via identité de contrôle dédiée et mémorise le dernier choix confirmé. La création du broker et la commande de trace sont sérialisées ; la relance du broker reprend ce choix, un nouveau Kernel initialise OFF. Aucun nouveau thread permanent ni nouvel état du registre, aucun accès générique d'écriture. Le gestionnaire retire aussi le jeton web de contrôle de trace avant injection explicite ; voir [bus](../masterbus/MASTERBUS_TRACE.md).
