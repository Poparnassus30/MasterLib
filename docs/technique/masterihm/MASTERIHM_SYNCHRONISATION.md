---
id: "masterihm_synchronisation"
title: "Synchronisation de la supervision"
description: "Snapshots, révisions et générations, resynchronisation, continuité et limites des lecteurs de supervision."
category: "technique"
role: "reference_technique"
shared: false
component: "masterihm"
---

# Synchronisation de la supervision

ServiceIhm projette l'état du registre, du noyau, du transport et des incidents. Les mesures CPU et mémoire circulent séparément. Le contrat concerne le MasterBus local. Les identités restent déclaratives en attendant D04.

## Contrat

| Sujet | Contenu |
| --- | --- |
| `ihm.snapshot` | Réponse avec `ok`, `stream_id`, `revision`, `snapshot` et `metrics` |
| `ihm.snapshot.changed` | Événement avec `stream_id`, `revision` et `snapshot` |
| `ihm.metrics` | Relevé avec `sampled_at`, `metrics_sequence`, `system`, `processes`, `state_stream_id` et `state_revision` |

Une nouvelle génération de ServiceIhm reçoit un nouvel identifiant de flux. Dans ce flux, les révisions commencent à 1 et progressent lorsque la projection change. Une révision désigne une copie stable de la projection. `generated_at` seul ne crée pas de révision.

La diffusion conserve la dernière révision à publier après un échec. Un nouvel état peut remplacer une révision en attente. En cas de diffusion partielle, un lecteur peut recevoir des doublons ou constater un saut.

## Lecture

1. S'inscrire aux événements avant de demander le snapshot initial.
2. Installer le snapshot et conserver le flux et la révision.
3. Appliquer la révision suivante du même flux. Ignorer les doublons et les révisions anciennes.
4. Si le flux change ou si une révision manque, se réinscrire et demander un nouveau snapshot.
5. Les métriques portent la dernière révision connue du service. Elles permettent de détecter la perte de la dernière notification, même sans autre changement.
6. Si la connexion est renouvelée ou si les métriques cessent d'arriver pendant cinq secondes, signaler la déconnexion et reprendre avec un snapshot. Rich réessaie avec un délai progressif.

Les métriques possèdent leur propre compteur croissant par génération. Leur ordre ne dépend pas de l’horloge système.

Le client expose `connection_generation`, incrémenté après chaque inscription réussie. Rich utilise cette valeur pour détecter aussi une réinscription automatique au broker.

## Limites

MasterBus ne conserve pas un historique durable de ces snapshots. La reprise récupère l'état courant et ne restitue pas toutes les transitions perdues. La réception des métriques peut être retardée par une file saturée. La cohérence porte sur la copie projetée, sans transaction globale entre tous les composants. La validation des identités et des droits reste suivie dans D04.

Le futur adaptateur web pourra réutiliser `SnapshotSync`. Le serveur web et l'affichage interactif restent à développer dans D05.
