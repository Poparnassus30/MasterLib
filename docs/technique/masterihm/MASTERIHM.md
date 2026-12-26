---
id: "masterihm"
title: "MasterIhm"
description: "Service de supervision, registre, projection des états, workers, dépendances, récupération et observateurs."
category: "technique"
role: "reference_technique"
shared: false
component: "masterihm"
---

# MasterIhm

2026-12-18 — ServiceIhm produit un snapshot commun du noyau, du registre, du transport et des incidents. Les interfaces de supervision Rich et web consomment les informations exposées ; la supervision ne constitue pas le pilotage métier.

## Sous-parties documentées

- [Synchronisation et reprise](MASTERIHM_SYNCHRONISATION.md).
- [Supervision web](MASTERIHM_WEB.md).

Description issue du [guide d’intégration](../masterlib/UTILISER_MASTERLIB.md) et des contrats existants ; les compléments techniques feront l’objet d’un travail dédié.

## 2026-12-19 — Repères de code et dépendances

| Source | Rôle |
| --- | --- |
| `src/masterihm/service_ihm.py` | `ServiceIhm`, trois workers : bus, notify, metrics ; snapshots, notifications, mesures séparées. |
| `src/masterihm/synchronization.py` | Reprise de génération/révision et reconnexion. |
| `src/masterihm/console/kernel_ihm.py` | Client Rich externe, `master monitor`. |
| `src/masterihm/web/supervisor.py`, `runtime.py`, `server.py`, `authorization.py`, `actions.py` | Processus web local supervisé, serveur HTTP, session locale, actions UML et trace dédiées ; pas de pilotage direct. |
| `src/masterihm/web/snapshot_feed.py`, `src/masterihm/web/trace_feed.py`, `src/masterihm/web/uml.py` | Abonnement partagé, lecture de trace par curseur, rapports UML contrôlés. |
| `src/masterihm/web/app.js`, `src/masterihm/web/trace.js`, `src/masterihm/web/uml.js` | Rendu et navigation ; distinction entre trace observée et UML statique. |

Le détail des protocoles reste dans [synchronisation](MASTERIHM_SYNCHRONISATION.md) et [web](MASTERIHM_WEB.md). Le flux `ihm.metrics` est distinct de `ihm.snapshot` et `ihm.snapshot.changed`. D02, D05, D06, D07, D13 et D17 ; tests via [INDEX_CHANTIERS.md](../../analyse_code/INDEX_CHANTIERS.md).

## 20/12/2026 — D02 : perte contrôlée d'un worker réel

Base P0017 publiée. Le test `tests/test_ihm_worker_recovery.py` lance le vrai
Kernel dans un projet temporaire, avec MasterBus et serveur web réels. Seule
injection : exception unique dans l'attente du vrai worker métriques (Event
réel avec faute déclenchée par fichier de test, aucune API de panne en production).
La santé KernelBus est observée, le worker quitte réellement ; le noyau détecte
la génération partielle, retire les listeners, attend la fin des anciens workers
et démarre une nouvelle génération. Le serveur web se resynchronise.

Avant P0018 : reprise réussie, mais l'ancienne entrée CRASHED conserve
desired_state RUNNING (E0012). Correction sous verrou de ManagerThread.run :
lors du remplacement d'un handle déjà terminé, retirer son état désiré RUNNING
sans altérer CRASHED/ERROR, l'erreur ou l'identité historique. Pas de modification
du protocole, de la logique de relance ou de son budget.

Après : nouvelle génération fraîche en ~1,5–1,7 s sur les répétitions mesurées ;
6 entrées historiques au total (3 anciennes terminées, 3 nouvelles RUNNING),
au maximum 3 workers natifs observés par échantillonnage, disponibilité dégradée
observée, compte de relance +1 et métriques nouvelles. Noyau, broker, PID et
endpoint web inchangés durant reprise ; ancien flux et nouvelle génération
distincts. Les snapshots projetés conservent les états terminaux des anciens.
Contrôles supplémentaires : saturation/retry, resynchronisation, projection,
santé et arrêt. La panne persistante et l'échec simultané de plusieurs workers ne
sont pas démontrés ; le test injecte une faute unique, ne définit pas de politique
de relance en boucle. Terrain ThinkPad attendu.

Après reprise, l'arrêt global a parfois laissé le seul fichier endpoint du
broker malgré aucun processus suivi actif (E0013, D01) ; le test l'indique
explicitement, ne le transforme pas en succès de nettoyage universel.

20/12/2026 — P0018 publié et vérifié : validation ThinkPad 19/19, reprise métriques en 1,68 s, 3 workers actifs maximum, même broker et web. Régression D01 8,68 s, aucun processus suivi actif restant. E0013 reste ouvert séparément.

20/12/2026 — D05e/P0020 : projection publique ajoutée de l'indicateur d'action `uml.refresh` uniquement pour un job marqué par le contrôleur ; aucun argument ni acteur/secret ajouté. Les mesures et flux de supervision restent inchangés. [Contrat web](MASTERIHM_WEB.md#d05e--actualisation-uml-proposée-20122026).

## Historique avant P0020

> ["
>
> | `src/masterihm/web/supervisor.py`, `src/masterihm/web/runtime.py`, `src/masterihm/web/server.py` | Processus web local supervisé, serveur HTTP, profils de lecture. |
>
> "]

## 20/12/2026 — D05f.2 / P0022 : référence structurelle

ServiceIhm enrichit la projection existante du registre par `model_ref`
(scope + chemin relatif) pour les seules entrées associables aux identités
réservées ou au catalogue/rôle renseignés par leurs gestionnaires.
`model_links.py` n'expose ni le dictionnaire meta, ni la localisation absolue,
ni un état supplémentaire. Rich et les métriques continuent de consommer
la même source de vérité ; la projection web agrège les valeurs, pas les états.
Voir [contrat et limites D05f.2](MASTERIHM_WEB.md#d05f2--p0022--registre-et-flux-sur-la-carte-unique-20122026).

## 21/12/2026 — D05f.3 / P0023

Le contrôle global du journal est OFF par défaut ; le registre et les métriques continuent d'être publiés via MasterBus. Fermer le panneau ne commande pas le broker. Repli, états existants, inventaire et UML restent indépendants de la décision de trace. Voir [web](MASTERIHM_WEB.md).

## Historique avant P0023

> ["
>
> session locale, action UML dédiée ; pas de pilotage direct.
>
> "]
