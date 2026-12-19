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

## 2026-12-19 — Contrat cible D09 (non implémenté)

Un module est un outil autonome, avec trois modes d'utilisation du même moteur :

| Mode | Entrée | Exécution |
| --- | --- | --- |
| Autonome | `python3 main.py` depuis le clone, sans installation de MasterLib | Directe, dépendances propres, sans runtime requis. |
| Manuel | `master <module> [commande] [options]` | CLI → demande autorisée via bus → MasterService → ModuleController → processus supervisé. |
| Programmatique | MasterKernel, app_core ou autre composant autorisé ; éventuellement événement, séquence, planification ou IA | Même admission et exécution supervisée que le manuel ; origine explicite, sans appel direct au moteur intégré. |

Job/service décrit la durée de vie du module, pas l'origine du déclenchement. AUTO/MANUAL/OFF est une politique distincte de l'état réel et du catalogue. Un module non autorisé/non activable ne démarre pas, même s'il est découvert.

### D09a — découverte, manuel et interface programmatique génériques

Le catalogue actuel lit `*/manifest.json`, mais l'aide CLI repose également sur `_ROUTED_MODULE_COMMANDS` et `ModuleController._accept_job` impose `pyreverse/pyreverse.analyze`. Les paramètres et artefacts sont encore propres à Pyreverse. Benchmark P0007 est autonome, sans manifeste ; son absence de `master help` est donc normale dans cet état. Pyreverse fournit `execute(payload, logger=...)`, mais sa CLI directe n'est pas garantie (absence de `__main__`, imports absolus).

Le client public `MasterModuleClient.submit_job(module_id, command, arguments)` et `wait_job(job_id)` existe déjà (`src/mastermodule/client.py`) ; D09 doit généraliser l’admission et la découverte, pas introduire un deuxième circuit. Le client et ses consommateurs conservent la provenance et les permissions, y compris si le Kernel est demandeur. Voir [contrat app_core](../../methodes/REGLES_APP_CORE.md).

Contrat cible à concevoir et valider avant admission :
- Manifeste déclaratif versionné : identité, description, mode job/service, point d'entrée local, commandes et aide, arguments typés, obligatoires/facultatifs, défauts, valeurs/plages autorisées et commande par défaut si non ambiguë. Aucun code ni commande shell arbitraire dans le manifeste.
- Découvrir automatiquement chaque nouveau manifeste valide ; `master help` liste les modules disponibles et leur état d'admission, `master help <module>` génère l'aide sans noyau actif ; `master <module> ...` route la commande via l’interface intégrée. Pas d'ajout manuel de noms, paramètres ou branches spécifiques dans CLI/contrôleur. Les modules non admis ne sont pas annoncés exécutables. Après installation ou actualisation explicite du catalogue, une nouvelle déclaration doit apparaître dans l’aide sans retouche centrale ; la cohérence du catalogue CLI/runtime est à tester. Ce contrat ne promet pas un rechargement à chaud. En cas de doublon, commande réservée ou manifeste invalide, refuser l'entrée concernée et signaler l'erreur sans activer de code.
- Réutiliser la validation des paramètres côté CLI et la vérifier indépendamment côté admission (les demandes non CLI sont possibles). Conserver droits, origine/acteur, UUID, états terminaux, journaux, annulation et artefacts contrôlés. Préserver la commande Pyreverse existante ; une commande par défaut peut permettre `master benchmark --pid ...`, sans imposer de syntaxe ambiguë aux modules multi-commandes.
- Tests : ajouter un module de test déclaré dans une copie isolée sans modifier le routeur ; aide/découverte/commande dynamiques, paramètres/refus, droits, job réel supervisé et issue terminale ; vérifier la soumission par un client autorisé autre que le CLI, sans nouveau routeur ni lancement direct. Vérifier Pyreverse autonome et intégré, compatibilité des commandes, installation et ressources ; puis admettre Benchmark. Aucun module historique activé implicitement.

### D09b — déclenchement automatique

La soumission programmatique par le client public est distincte du déclenchement automatique. Après D08, définir les sources de déclenchement, politiques, permissions et configuration explicites, idempotence/absence de doublons et état terminal/arrêt. MasterKernel, app_core, une séquence ou une IA soumet la même demande autorisée que le manuel, sans dépendre de la CLI ; MasterKernel supervise le processus mais n'exécute pas la logique métier à sa place. Tester lancement autorisé/refusé, politique OFF, arrêt et erreurs. D09 n'est complet qu'après les deux sous-lots. D19 reste différé après D09.

## Historique P0007 — texte remplacé par P0008

> ["
> ## 2026-12-19 — Double mode d'exécution (exigence D09)
>
> Un module est un outil autonome : `python3 main.py` depuis sa copie des sources, sans installation ni runtime MasterLib (dépendances propres possibles). Le mode intégré utilise le même traitement via le contrat déclaré et MasterModule ; MasterKernel supervise alors l'exécution. Une méthode interne n'est pas un module ; ne pas créer de doublon MasterTools. Pyreverse fournit actuellement `execute(payload, logger=...)`, mais la CLI directe n'est pas garantie (absence de `__main__`, imports absolus) : vérifier et corriger en D09. Le nouveau [Benchmark](benchmark/BENCHMARK.md) dispose d'une CLI autonome, **sans manifeste ni intégration** avant D09.
> "]
