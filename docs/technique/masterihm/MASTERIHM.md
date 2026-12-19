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
| `src/masterihm/web/supervisor.py`, `src/masterihm/web/runtime.py`, `src/masterihm/web/server.py` | Processus web local supervisé, serveur HTTP, profils de lecture. |
| `src/masterihm/web/snapshot_feed.py`, `src/masterihm/web/trace_feed.py`, `src/masterihm/web/uml.py` | Abonnement partagé, lecture de trace par curseur, rapports UML contrôlés. |
| `src/masterihm/web/app.js`, `src/masterihm/web/trace.js`, `src/masterihm/web/uml.js` | Rendu et navigation ; distinction entre trace observée et UML statique. |

Le détail des protocoles reste dans [synchronisation](MASTERIHM_SYNCHRONISATION.md) et [web](MASTERIHM_WEB.md). Le flux `ihm.metrics` est distinct de `ihm.snapshot` et `ihm.snapshot.changed`. D02, D05, D06, D07, D13 et D17 ; tests via [INDEX_CHANTIERS.md](../../analyse_code/INDEX_CHANTIERS.md).
