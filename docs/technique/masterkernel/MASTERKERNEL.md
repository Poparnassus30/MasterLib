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

D01/D02/D18 restent partiels pour les scénarios dégradés, D08/D10 ouverts. Le `ModuleScanner` historique (`src/masterkernel/kernel/kernel_module.py`) n'est pas le chemin de job actif. Préserver les tests de registre, reboot, visibilité Rich, santé et les invariants de [REGLES_MASTERLIB.md](../../methodes/REGLES_MASTERLIB.md).
