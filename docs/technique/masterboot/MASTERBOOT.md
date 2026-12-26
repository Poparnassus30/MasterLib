---
id: "masterboot"
title: "MasterBoot"
description: "Démarrage et arrêt des instances, commandes CLI, catalogue des modules et étude de purge."
category: "technique"
role: "reference_technique"
shared: false
component: "masterboot"
---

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


## 2026-12-19 — P0011 : présentation du catalogue CLI

`master help` et `master --help` rendent le catalogue des manifestes en tableau Rich statique (dépendance existante). Les lignes, triées par identifiant, présentent identifiant, nom distinct éventuel, version, mode job/service, admission **déclarative** du job, commandes routées avec repère de la commande par défaut, et description. Sous 76 colonnes, l'affichage passe à deux colonnes (module et détails), sans supprimer de donnée. Le texte des manifestes n'est pas interprété comme du balisage Rich ; la sortie ne contient pas de séquence de couleur ANSI. Un catalogue vide et les erreurs de manifestes restent explicitement signalés. `master help <module_id>` et les arguments des commandes ne changent pas.

Ce tableau ne consulte pas l'instance active : « disponible » signifie que le manifeste satisfait le contrat job, non qu'un processus est en cours, qu'un utilisateur est autorisé ou qu'une politique permet l'exécution. Les services non admis et modules historiques déclarés non admis restent distingués ; aucune commande de service ou démarrage automatique n'est ajouté. Les futurs états AUTO/MANUAL/OFF et états runtime restent du ressort de D08/D09b et des interfaces de supervision, pas de valeurs inventées dans l'aide. Tests ciblés : `tests/test_module_commands.py` (largeurs, commande par défaut, états, manifestes refusés, catalogue vide et alias) ; validation visuelle ThinkPad attendue.

20/12/2026 — D18/P0019 : après un job accepté, une rupture de réception déclenche la consultation de statut existante via MasterService. Le CLI distingue refus de demande, résultat confirmé COMPLETED/FAILED/CANCELLED, et résultat final non confirmé ; le code de sortie non nul ne prouve pas l'échec métier. Copie utilisateur uniquement sur COMPLETED avec artefacts valides ; aucune nouvelle commande. [Preuves D18](../mastermodule/MASTERMODULE.md#d18--annulation-et-résultat-terminal).

20/12/2026 — D05e/P0020 : `master web` reste l'unique point d'entrée ; le lien privé local donne accès à la supervision et à la seule action UML autorisée. CLI, Rich et copie utilisateur des jobs manuels inchangés.

## D22 — Purge locale proposée

21/12/2026 — Nicolas souhaite une future commande simple `master purge` pour nettoyer tous les fichiers générés par MasterLib sur l'instance ciblée. Cadrage proposé, ni commande disponible ni purge effectuée. D22 lié à D18 (rétention), D15 (exclusions) et E0013 (résidus d'arrêt), mais ne les clôt pas.

- Inventorier et classifier les chemins effectivement produits par le socle : logs, répertoires tmp, rapports de modules (UML, Benchmark), contextes, ZIP de diagnostic, caches et résidus runtime appartenant à l'instance. Définir une liste explicite de familles/chemins autorisés et leur provenance ; aucune suppression globale aveugle de `data/`, ni hypothèse qu'un fichier ignoré par Git est supprimable.
- Préserver systématiquement source, Git, docs/archives versionnées, configuration/secrets, identité locale et clefs, dépendances/venv, données métier/persistantes et fichiers d'origine ambiguë. Une purge d'artefacts diagnostiques peut supprimer des preuves : annoncer les chemins, nombres et volumes et demander confirmation explicite ; possibilité de prévisualisation à définir.
- CLI manuel local sur projet explicitement résolu. Proposition initiale : instance arrêtée et état vérifié ; refuser instance active ou indéterminée, verrouiller la concurrence avec start. Ne pas suivre les symlinks, traverser les limites de chemins/montages ni toucher à un autre projet ; permissions minimales. Pas de purge automatique, pas de pouvoir destructif web/app_core/LLM par défaut. Les résidus runtime ne doivent pas masquer E0013.
- Tester sur instance jetable : nettoyage exhaustif des seules familles approuvées, préservation de données/config/identité/Git, refus actif et chemins hostiles, idempotence, interruption et erreurs partielles explicites, redémarrage fonctionnel. Choix de rétention, exclusions, confirmation et emplacement dans le calendrier à valider avant code.

21/12/2026 — P0026 publie `master context` via le catalogue installé, sans cas CLI particulier ; redémarrer le noyau après ajout du manifeste. Deux fichiers MD, voir [MasterContext](../mastercontext/MASTERCONTEXT.md#d19a--adaptateur-job-et-contextes). `master diag` reste prévu P0027 ; voir [diagnostic commun](../masterihm/MASTERIHM_WEB.md#d05f4--diagnostic-général-et-contextes).

## Historique avant P0026 (21/12/2026 — non actif)

> ["
> Autres commandes prévues (D05f.4) : `master context` et `master diag` ; demande des fonctions supervisées plutôt qu'exécution métier par le CLI. Voir [diagnostic commun](../masterihm/MASTERIHM_WEB.md#d05f4--diagnostic-général-et-contextes).
> "]
