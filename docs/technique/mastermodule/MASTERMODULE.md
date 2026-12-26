---
id: "mastermodule"
title: "MasterModule"
description: "Framework déclaratif des modules, découverte, commandes, soumission, exécution, états, annulation et progression des jobs."
category: "technique"
role: "reference_technique"
shared: false
component: "mastermodule"
---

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

2026-12-19 — Pyreverse est accepté depuis P0009 publié ; P0010 a publié Benchmark. 21/12/2026 — P0026 a publié un troisième module déclaré, MasterContext, voir [D19a](../mastercontext/MASTERCONTEXT.md#d19a--adaptateur-job-et-contextes). Aucun module historique activé. D08/D09b/D18 restent ouverts ; D14 couvre la provenance publiée. Tests : `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`, `tests/test_pyreverse_provenance.py`, `tests/test_packaged_resources.py`, `tests/test_benchmark.py`, `tests/test_context_module.py`. Voir [MasterService](../masterservice/MASTERSERVICE.md).

## 2026-12-19 — D09, contrat cible et réalisation partielle P0009

Un module est un outil autonome, avec trois modes d'utilisation du même moteur :

| Mode | Entrée | Exécution |
| --- | --- | --- |
| Autonome | `python3 main.py` depuis le clone, sans installation de MasterLib | Directe, dépendances propres, sans runtime requis. |
| Manuel | `master <module> [commande] [options]` | CLI → demande autorisée via bus → MasterService → ModuleController → processus supervisé. |
| Programmatique | MasterKernel, app_core ou autre composant autorisé ; éventuellement événement, séquence, planification ou IA | Même admission et exécution supervisée que le manuel ; origine explicite, sans appel direct au moteur intégré. |

Job/service décrit la durée de vie du module, pas l'origine du déclenchement. AUTO/MANUAL/OFF est une politique distincte de l'état réel et du catalogue. Un module non autorisé/non activable ne démarre pas, même s'il est découvert.

### D09a — P0009 et P0010 publiés, présentation CLI P0011

Dans P0009, `ModuleCatalog.installed().discover()` lit les manifestes installés sans exécuter les modules. Les entrées invalides/dupliquées/réservées sont exclues et signalées ; les modules service et manifestes historiques sans schéma de commande restent non admis. Le catalogue est lu au démarrage du contrôleur et par le CLI : redémarrer l’instance après actualisation de l’installation ; pas de rechargement à chaud. La découverte locale ne garantit pas les droits ou l’état du runtime. P0009 est publié et vérifié, avec Pyreverse validé sur ThinkPad. P0010 a ajouté [Benchmark](benchmark/BENCHMARK.md) avec son manifeste et adaptateur, sans modifier CLI, catalogue, contrôleur, runtime, Kernel ou bus. Tests manuels et programmatiques sur noyau isolé ; la validation terrain autonome et manuelle de Benchmark est acquise. P0011 présente le catalogue en tableau (voir [MasterBoot](../masterboot/MASTERBOOT.md)), sans modifier l’admission.

**Schéma 1** (`manifest.json`) : `schema_version`, `module_id`, `name`, `version`, `execution_mode`, `entrypoint` Python interne au dossier, `description`, `capabilities`, `commands`, `default_command` facultative. Chaque commande déclare `name`, `description`, `arguments` et `copy_artifacts` facultatif. Argument : `name`, `type` (`string`, `integer`, `number`, `boolean`, `directory`, `file`), `help`, `flags` facultatives, `required`, `repeatable`, `default`, `choices`, `minimum`, `maximum`, `pattern` ou `lowercase` selon le type. Pas de code/shell dans le manifeste. Contrôles de type JSON stricts, paramètres inconnus refusés ; `timeout_seconds` est réservé au framework (entier 1–1800, défaut 300). Les chemins existants sont résolus ; les arguments internes (job_id, module_id, output_directory, etc.) sont réservés et construits par le contrôleur. Le runtime revalide le contrat déclaré, sans élargir les profils MasterBus.

`master help` / `master help pyreverse` génèrent l’aide depuis les déclarations, sans noyau actif ; `master pyreverse pyreverse.analyze --source DOSSIER` reste compatible (alias `--source-path`, quick/full, svg/dot, délai et projet). Le défaut permet `master pyreverse --source DOSSIER`. En autonome, depuis `module_pyreverse`, `python3 main.py --source DOSSIER --output DOSSIER_VIDE --format dot` utilise le même `execute` sans installer MasterLib (dépendances Pyreverse et, pour SVG/full, Graphviz). Côté programme, `MasterModuleClient.submit_job(module_id, command, arguments)` puis `wait_job(job_id)` conservés. Une réponse acceptée ne prouve pas une fin de traitement.

Sorties intégrées dans `data/reports/<module_id>/<job_id>` ; si `copy_artifacts: true`, CLI copie les noms de fichiers du résultat et `job_manifest.json` si présent vers `tmp/module/<module_id>/<job_id>`, sans écraser un job existant. Pyreverse conserve les mêmes chemins, les quatre artefacts full, la provenance v2 et la copie manuelle. Les modules service et déclenchements automatiques ne sont pas activés. D18 reste ouvert ; E0008 lecteur DOT corrigé et validé par P0016. Voir [journal](../../suivi/SUIVI_PATCHS.md).

### D09b — déclenchement automatique

La soumission programmatique par le client public est distincte du déclenchement automatique. Après D08, définir les sources de déclenchement, politiques, permissions et configuration explicites, idempotence/absence de doublons et état terminal/arrêt. MasterKernel, app_core, une séquence ou une IA soumet la même demande autorisée que le manuel, sans dépendre de la CLI ; MasterKernel supervise le processus mais n'exécute pas la logique métier à sa place. Tester lancement autorisé/refusé, politique OFF, arrêt et erreurs. D09 n'est complet qu'après les deux sous-lots. D19a avancé en P0026 sur D09a, D19b différé après D09.

## Historique P0007 — texte remplacé par P0008

> ["
> ## 2026-12-19 — Double mode d'exécution (exigence D09)
>
> Un module est un outil autonome : `python3 main.py` depuis sa copie des sources, sans installation ni runtime MasterLib (dépendances propres possibles). Le mode intégré utilise le même traitement via le contrat déclaré et MasterModule ; MasterKernel supervise alors l'exécution. Une méthode interne n'est pas un module ; ne pas créer de doublon MasterTools. Pyreverse fournit actuellement `execute(payload, logger=...)`, mais la CLI directe n'est pas garantie (absence de `__main__`, imports absolus) : vérifier et corriger en D09. Le nouveau [Benchmark](benchmark/BENCHMARK.md) dispose d'une CLI autonome, **sans manifeste ni intégration** avant D09.
> "]

## Historique avant P0009 (non actif)

> ["
> ### D09a — découverte, manuel et interface programmatique génériques
>
> Le catalogue actuel lit `*/manifest.json`, mais l'aide CLI repose également sur `_ROUTED_MODULE_COMMANDS` et `ModuleController._accept_job` impose `pyreverse/pyreverse.analyze`. Les paramètres et artefacts sont encore propres à Pyreverse. Benchmark P0007 est autonome, sans manifeste ; son absence de `master help` est donc normale dans cet état. Pyreverse fournit `execute(payload, logger=...)`, mais sa CLI directe n'est pas garantie (absence de `__main__`, imports absolus).
>
> Le client public `MasterModuleClient.submit_job(module_id, command, arguments)` et `wait_job(job_id)` existe déjà (`src/mastermodule/client.py`) ; D09 doit généraliser l’admission et la découverte, pas introduire un deuxième circuit. Le client et ses consommateurs conservent la provenance et les permissions, y compris si le Kernel est demandeur. Voir [contrat app_core](../../methodes/REGLES_APP_CORE.md).
>
> Contrat cible à concevoir et valider avant admission :
> - Manifeste déclaratif versionné : identité, description, mode job/service, point d'entrée local, commandes et aide, arguments typés, obligatoires/facultatifs, défauts, valeurs/plages autorisées et commande par défaut si non ambiguë. Aucun code ni commande shell arbitraire dans le manifeste.
> - Découvrir automatiquement chaque nouveau manifeste valide ; `master help` liste les modules disponibles et leur état d'admission, `master help <module>` génère l'aide sans noyau actif ; `master <module> ...` route la commande via l’interface intégrée. Pas d'ajout manuel de noms, paramètres ou branches spécifiques dans CLI/contrôleur. Les modules non admis ne sont pas annoncés exécutables. Après installation ou actualisation explicite du catalogue, une nouvelle déclaration doit apparaître dans l’aide sans retouche centrale ; la cohérence du catalogue CLI/runtime est à tester. Ce contrat ne promet pas un rechargement à chaud. En cas de doublon, commande réservée ou manifeste invalide, refuser l'entrée concernée et signaler l'erreur sans activer de code.
> - Réutiliser la validation des paramètres côté CLI et la vérifier indépendamment côté admission (les demandes non CLI sont possibles). Conserver droits, origine/acteur, UUID, états terminaux, journaux, annulation et artefacts contrôlés. Préserver la commande Pyreverse existante ; une commande par défaut peut permettre `master benchmark --pid ...`, sans imposer de syntaxe ambiguë aux modules multi-commandes.
> - Tests : ajouter un module de test déclaré dans une copie isolée sans modifier le routeur ; aide/découverte/commande dynamiques, paramètres/refus, droits, job réel supervisé et issue terminale ; vérifier la soumission par un client autorisé autre que le CLI, sans nouveau routeur ni lancement direct. Vérifier Pyreverse autonome et intégré, compatibilité des commandes, installation et ressources ; puis admettre Benchmark. Aucun module historique activé implicitement.
> "]

## Historique avant P0009 (non actif)

> ["
> ## 2026-12-19 — Contrat cible D09 (non implémenté)
> "]

## Historique avant P0010 (non actif)

> ["
> Pyreverse est le module actuellement accepté ; présence des autres modules historiques ne signifie pas disponibilité du contrat générique. D08/D09/D18 restent ouverts ou partiels ; D14 couvre la provenance publiée. Tests : `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`, `tests/test_pyreverse_provenance.py`, `tests/test_packaged_resources.py`. Voir aussi [MasterService](../masterservice/MASTERSERVICE.md).
>
> ### D09a — P0009 : contrat déclaratif proposé, admission Benchmark différée
>
> Dans P0009, `ModuleCatalog.installed().discover()` lit les manifestes installés sans exécuter les modules. Les entrées invalides/dupliquées/réservées sont exclues et signalées ; les modules service et manifestes historiques sans schéma de commande restent non admis. Le catalogue est lu au démarrage du contrôleur et par le CLI : redémarrer l’instance après actualisation de l'installation ; pas de rechargement à chaud. La découverte locale ne garantit pas les droits ou l’état du runtime. Pyreverse est le seul module déclaré dans la livraison ; un module supplémentaire a été réellement testé dans une copie isolée.
> "]

## Historique avant P0011 (non actif)

> ["
> 2026-12-19 — Pyreverse est accepté depuis P0009 publié ; P0010 propose Benchmark comme second module déclaré. Les modules historiques ne deviennent pas disponibles implicitement. D08/D09b/D18 restent ouverts ; D14 couvre la provenance publiée. Tests : `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`, `tests/test_pyreverse_provenance.py`, `tests/test_packaged_resources.py`, `tests/test_benchmark.py`. Voir [MasterService](../masterservice/MASTERSERVICE.md).
>
> ### D09a — P0009 publié ; admission Benchmark P0010 proposée
>
> Dans P0009, `ModuleCatalog.installed().discover()` lit les manifestes installés sans exécuter les modules. Les entrées invalides/dupliquées/réservées sont exclues et signalées ; les modules service et manifestes historiques sans schéma de commande restent non admis. Le catalogue est lu au démarrage du contrôleur et par le CLI : redémarrer l’instance après actualisation de l’installation ; pas de rechargement à chaud. La découverte locale ne garantit pas les droits ou l’état du runtime. P0009 est publié et vérifié, avec Pyreverse validé sur ThinkPad. P0010 ajoute [Benchmark](benchmark/BENCHMARK.md) avec son manifeste et adaptateur, sans modifier CLI, catalogue, contrôleur, runtime, Kernel ou bus. Tests manuels et programmatiques sur noyau isolé ; la validation terrain de Benchmark reste attendue.
> "]

20/12/2026 — D01/E0010 : P0017 traite la course STOPPING/STOPPED sur le consommateur ModuleController, pas la politique d'annulation du job. [Preuves D01](../masterkernel/MASTERKERNEL.md#d01--arrêt-dégradé) ; D18/E0011 : registre cancelled et CLI interrompu lors de l'arrêt global. Aucun changement du contrat de job, ni des artefacts.

## Historique avant P0017

> ["
>
> Sorties intégrées dans `data/reports/<module_id>/<job_id>` ; si `copy_artifacts: true`, CLI copie les noms de fichiers du résultat et `job_manifest.json` si présent vers `tmp/module/<module_id>/<job_id>`, sans écraser un job existant. Pyreverse conserve les mêmes chemins, les quatre artefacts full, la provenance v2 et la copie manuelle. Les modules service et déclenchements automatiques ne sont pas activés. D18 reste ouvert ; le test UML web E0008 échoue déjà sur la base avec Pylint 4.2 (lecteur DOT), hors périmètre de P0009. Voir [journal](../../suivi/SUIVI_PATCHS.md).
>
> "]

## D18 — Annulation et résultat terminal

20/12/2026 — P0019 proposé, base P0018. L'arrêt normal du noyau ferme d'abord l'admission des jobs sous verrou et demande leur annulation. Le contrôleur reste inscrit au bus pour publier les résultats ; le routeur permet encore de consulter l'état. Les jobs en attente de verrou de module ne démarrent pas après demande d'arrêt ; les attentes READY et IPC sont réveillées, y compris si l'inscription se termine pendant l'arrêt (contrôle après inscription). Les quatre slots existants suivent les jobs admis et sont libérés après fin/nettoyage ; attente bornée lors de l'arrêt. En cas de dépassement, l'arrêt supervisé continue, avec avertissement. Pas de nouveau canal ni profil de droits.

Un job dont la réponse a été obtenue conserve COMPLETED/FAILED et son résultat même si la fermeture de son client échoue. Une annulation observée publie CANCELLED sur le topic existant `module.job.failed`, avec le même UUID/contexte, erreur Cancelled et répertoire de sortie si créé ; pas de résultat ni copie utilisateur inventés. Le client public et le CLI tentent la consultation existante si réception interrompue ; en l'absence de preuve ils indiquent résultat indisponible/non confirmé, pas un état métier supposé. L'accès au registre passe toujours par les routes existantes, pas par lecture directe d'un fichier du noyau.

Preuve isolée : le test réel `test_active_job_and_stubborn_app_tree` enrichi échoue sur P0018 (CLI accepté puis IPC fermé sans JSON). Sur P0019, une mesure Benchmark courte termine avec rapport et copie conservés ; un Benchmark actif et un autre admis en attente renvoient chacun CANCELLED, aucun subprocess pour le job en attente, registre final cohérent, aucun processus suivi actif, arrêt D01 en 8,18 s (premier essai). Tests déterministes : réponse obtenue + arrêt + erreur de fermeture ne produisent qu'un COMPLETED ; délai de finalisation, réveil READY, refus d'admission, libération de slots ; récupération après rupture et état non confirmé si consultation impossible.

Limites : pas de commande d'annulation unitaire nouvelle, pas de garantie de réception si panne brutale, boîte pleine, délai de finalisation ou fermeture du broker avant lecture ; D21 étudiera la livraison durable. Aucune purge d'artefact partiel ou de registre, politique de rétention à définir avec Nicolas ; la présence physique d'un fichier ne vaut pas résultat COMPLETED. Validation terrain attendue.

20/12/2026 — D18 P0019 publié, 27/27 ThinkPad ; arrêt 9,21 s, deux clients CANCELLED et un COMPLETED, rapports préservés. E0011 corrigé localement ; rétention et D21 restent ouverts.

21/12/2026 — Complément D18 approuvé, à réaliser avant D23 : à la différence de l’arrêt global, demander l’annulation d’un UUID de job précis par le contrat public autorisé MasterService/MasterBus ; MasterKernel/ModuleController décide et supervise. Un job admis en attente ne doit jamais démarrer après annulation ; un job actif doit arrêter uniquement son propre arbre de processus/attentes, sans fermer l’admission globale, sans arrêter le broker, les autres jobs ni l’APP_CORE. Protéger les droits (demandeur légitime, autorisations explicites ; aucun accès direct ni injection d’identité), les courses annulation/fin et répétition ; un résultat déjà obtenu reste terminal, publication et libération du slot uniques, artefacts partiels préservés sans succès inventé. Le futur coordinateur de diagnostic annule uniquement les jobs qu’il a créés et rétablit ses réglages ; ne pas annuler un job indépendant. Tester annulation en attente, active, terminale/inconnue/refusée, activité concurrente, réponse terminale et arrêt global. Les routes, schémas et délais devront être arrêtés après analyse du code ; aucune commande unitaire n’existe encore.

D05e/P0020 : adaptateur de commande fixe `module.uml.refresh` réservé au relais et à l'acteur web UML de l'instance. Le contrôleur réutilise un job d'actualisation actif, sinon fixe le job Pyreverse full avec racine app_core et applique l'admission générale. Aucun changement de manifeste ou moteur. [Contrat web](../masterihm/MASTERIHM_WEB.md#d05e--actualisation-uml-proposée-20122026).

## 20/12/2026 — D05f.2 / P0022 : association automatique à la carte

ModuleController conserve le nom du dossier effectivement admis par le
catalogue dans `model_module_dir`, métadonnée de l'entrée module existante.
ServiceIhm en projette la référence relative ; job et processus sont associés
si leur module_id correspond au parent module. Ainsi un nouveau module
conforme n'a pas à ajouter une fonction de traçage pour apparaître dans les
échanges MasterBus. Une référence non résolue (code absent, ambiguïté) est
signalée ; le manifeste seul ne confirme ni admission ni exécution.
Aucun changement des commandes, du runtime de job ou du contrôle de droits.

21/12/2026 — P0026/D19a : `module_ai_context` ajoute le manifeste `context`, commande par défaut `context.build`. Aucun changement au framework ni aux droits ; cycle de vie, copie manuelle et annulation génériques amortis sur ce troisième module. [Contrat](../mastercontext/MASTERCONTEXT.md#d19a--adaptateur-job-et-contextes).

## D23 — Progression générique des jobs

21/12/2026 — Cadrage approuvé par Nicolas, non implémenté. Après D19c puis D18 annulation individuelle, avant diagnostic D05f.4c. Une exécution ponctuelle peut publier un avancement corrélé à son UUID de job ; le framework relaie par les canaux existants et MasterKernel via ModuleController valide et projette dans le registre. Aucun module ne pilote directement l’IHM ni ne décide d’un état terminal. Conserver l’autonomie des moteurs et la compatibilité des anciens modules.

- Contrat cible : avancement mesurable (quantité traitée et total ou pourcentage réel, borné 0–100), ou indéterminé, phase/activité et dernière mise à jour ; pas de compteur synthétique ni de 100 %/succès supposé. Un progrès signalé ne prouve pas une fin de job. Périodicité/limites, modèle de données et contrôle d’identité à fixer après analyse ; isoler UUID et producteur autorisé, rejeter événements périmés, hors domaine ou après terminal, limiter le trafic même en cas de tracé ON.
- Source unique : le registre supervise l’exécution, les projections existantes diffusent l’information sans machine d’états parallèle. Les observateurs reçoivent le snapshot initial puis les changements ; reprise après rupture sans inventer des événements. Le client public app_core peut suivre la même progression autorisée. Une absence prolongée de progression observable est un indice, pas une preuve de blocage ; aucun arrêt automatique sur ce seul signal.
- Rich : colonne existante État / diagnostic, sur la ligne [job] uniquement : `RUNNING 65 %`, ou `RUNNING` si indéterminé. Aucun pourcentage sur les services, threads ou processus permanents ; conserver les états terminaux. Web : même colonne et barre dans le panneau d’exécution ; CLI interactive : barre pendant l’attente, conserver le résultat terminal JSON exploitable et les usages non interactifs. Pas de nouvelle colonne Rich.
- Intégrer Benchmark (unités/temps de mesure prévu), MasterContext (étapes mesurées) et Pyreverse (étapes mesurables ou indéterminées). Définir les unités réelles par outil ; pas d’estimation fictive de durée restante. Le coordinateur du diagnostic agrégera ses étapes réelles sans prétendre mesurer les phases inconnues.
- Validation : cas actif, attente, progrès déterminé/indéterminé, messages forgés/tardifs, deux jobs indépendants, annulation, erreur, fin et reconnexion, CLI non interactive, cohérence Rich/Web, autonomie des outils et impact borné. D21 livraison durable demeure distinct ; ce cadrage ne modifie aucun contrat runtime existant.

## Historique avant P0026 (21/12/2026 — non actif)

> ["
> 2026-12-19 — Pyreverse est accepté depuis P0009 publié ; P0010 a publié Benchmark comme second module déclaré. Les modules historiques ne deviennent pas disponibles implicitement. D08/D09b/D18 restent ouverts ; D14 couvre la provenance publiée. Tests : `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`, `tests/test_pyreverse_provenance.py`, `tests/test_packaged_resources.py`, `tests/test_benchmark.py`. Voir [MasterService](../masterservice/MASTERSERVICE.md).
> "]

> ["
> D09 n'est complet qu'après les deux sous-lots. D19 reste différé après D09.
> "]
