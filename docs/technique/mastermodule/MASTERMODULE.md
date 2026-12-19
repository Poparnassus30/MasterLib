# MasterModule

2026-12-19 — Framework de découverte et d'exécution des modules. Un job ponctuel est distinct d'un service de longue durée. Une demande autorisée passe par MasterService puis ModuleController ; le contrôleur accepte/refuse, attribue un UUID, lance un processus géré, attend son inscription, envoie la commande et enregistre le résultat terminal. Le runtime charge le point d'entrée déclaré, exécute le traitement et renvoie le résultat. La consultation se fait via les interfaces prévues, pas par contrôle direct du processus.

| Source | Rôle |
| --- | --- |
| `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py` | `ModuleCatalog`, `ModuleManifest` : découverte et déclaration du module. |
| `src/mastermodule/controller.py` | `ModuleController`, gestion des admissions, slots, UUID, verrou, processus géré, READY, commande, résultat et terminal. |
| `src/mastermodule/runtime.py`, `src/mastermodule/module_logging.py` | Runtime du module, point d'entrée `execute(payload, logger=...)`, journal. |
| `src/mastermodule/client.py` | Interface cliente de soumission/consultation. |
| `src/mastermodule/module/module_pyreverse/manifest.json`, `src/mastermodule/module/module_pyreverse/main.py`, `src/mastermodule/module/module_pyreverse/provenance.py` | Module de référence Pyreverse, modes quick/full et provenance v2. |
| `src/mastermodule/masterdoc.py` | Squelette [MasterDoc](MASTERDOC.md), non actif dans le runtime. |

Pyreverse est le module actuellement accepté ; présence des autres modules historiques ne signifie pas disponibilité du contrat générique. D08/D09/D18 restent ouverts ou partiels ; D14 couvre la provenance publiée. Tests : `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`, `tests/test_pyreverse_provenance.py`, `tests/test_packaged_resources.py`. Voir aussi [MasterService](../masterservice/MASTERSERVICE.md).

## 2026-12-19 — Double mode d'exécution (exigence D09)

Un module est un outil autonome : `python3 main.py` depuis sa copie des sources, sans installation ni runtime MasterLib (dépendances propres possibles). Le mode intégré utilise le même traitement via le contrat déclaré et MasterModule ; MasterKernel supervise alors l'exécution. Une méthode interne n'est pas un module ; ne pas créer de doublon MasterTools. Pyreverse fournit actuellement `execute(payload, logger=...)`, mais la CLI directe n'est pas garantie (absence de `__main__`, imports absolus) : vérifier et corriger en D09. Le nouveau [Benchmark](benchmark/BENCHMARK.md) dispose d'une CLI autonome, **sans manifeste ni intégration** avant D09.
