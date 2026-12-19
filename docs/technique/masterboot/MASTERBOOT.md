# MasterBoot

2026-12-19 — Entrée CLI de MasterLib ; prépare le workspace, résout le projet et déclenche/contrôle le runtime. Les commandes de contrôle utilisent le noyau et ses interfaces locales ; les jobs passent par les contrats de MasterService. Pas de traitement métier dans le boot.

| Source | Rôle |
| --- | --- |
| `src/masterboot/cli.py` | Point d'entrée `master` / `masterboot` (voir `pyproject.toml`) et commandes. |
| `src/masterboot/controller.py` | `ProjectController` : démarrage, attente de disponibilité, status, stop, reboot. |
| `src/masterboot/context.py`, `src/masterboot/workspace.py` | Contexte de projet et workspace ; consulter selon le chantier. |
| `src/masterboot/scripts/prepare_workspace.sh`, `src/masterboot/scripts/install_master.sh` | Ressources et scripts de préparation/installation. |
| `src/masterkernel/paths.py` | Chemins du runtime et projet. |

Le lanceur historique `src/masterboot/kernel_launcher.py` ne doit pas être confondu avec le chemin actuel. Les commandes `update` / `upgrade` ne réalisent pas de mise à jour ; `reboot` n'ouvre pas automatiquement Rich. Les scripts installés et la roue hors dépôt sont à préserver (D11). Tests : `tests/test_reboot_cli.py`, `tests/test_packaged_resources.py`, `tests/test_shutdown_registry.py`. Voir [guide](../masterlib/UTILISER_MASTERLIB.md).

## 2026-12-19 — P0009 : aide et routage déclaratifs

Le catalogue installé génère `master help`, `master help <module>` et les options de commande. Les commandes de cycle de vie restent inchangées ; aucune exécution à la découverte. Le CLI valide le manifeste/arguments puis utilise le même service de demande que les clients programmatiques ; le contrôleur revalide. Le noyau actif conserve son catalogue chargé au démarrage : redémarrer après installation d'un nouveau manifeste. Voir [MasterModule](../mastermodule/MASTERMODULE.md).
