---
id: "masterbus"
title: "MasterBus"
description: "Architecture du bus IPC local, client, broker, boîtes, routage, dépendances et étude de fiabilité de livraison."
category: "technique"
role: "reference_technique"
shared: false
component: "masterbus"
---

# MasterBus

2026-12-18 — MasterBus transporte les messages entre composants locaux. Le client et le broker constituent le circuit de communication inter-processus ; le broker IPC est lancé et supervisé comme processus enfant du Kernel. Il se distingue du KernelBus interne au processus noyau. Voir le [guide d’intégration](../masterlib/UTILISER_MASTERLIB.md).

## Sous-parties documentées

- [Trace et corrélation](MASTERBUS_TRACE.md).
- [Sécurité et droits](MASTERBUS_SECURITE.md).

## À compléter

Cartographie précise des classes, enveloppes, transports, files, cycle de vie et contrats, à partir de l’analyse du code et des preuves existantes. Ne pas traiter les mécanismes non étudiés comme validés.

## 2026-12-19 — Repères de code et dépendances

| Source | Rôle |
| --- | --- |
| `src/masterbus/runtime.py`, `src/masterbus/broker.py` | Runtime et `MasterBusBroker`, IPC, boîtes par identité, routage, réveils. |
| `src/masterbus/client.py`, `src/masterbus/envelope.py` | `MasterBusClient`, `BusEnvelope`, envoi/réception, requêtes/réponses et corrélation. |
| `src/masterbus/security.py`, `src/masterbus/trace.py` | Autorité, profils, refus, journal mémoire, causalité et pertes. |
| `src/masterkernel/kernel/masterkernel.py` | Supervision du broker, disponibilité et relance. |
| `src/masterservice/transport/ipc/transport_ipc.py` | Transport IPC réutilisé ; le circuit KernelBus reste distinct. |

Entrées/sorties à vérifier : identités locales autorisées, enveloppes, files et réponses corrélées ; une mise en boîte n'est pas un traitement. La [trace](MASTERBUS_TRACE.md) et la [sécurité](MASTERBUS_SECURITE.md) précisent les contrats ; D03, D04 et D17. Tests : `tests/test_masterbus_trace.py`, `tests/test_bus_security.py`. Les coûts et limites sont à mesurer ; ne pas inventer une garantie de zéro perte.

## D21 — étude de fiabilité et de livraison proposée

2026-12-19 — Demande Nicolas après D17.12. **Cadrage futur, non implémenté par P0015-r2** ; état et horizon dans le [carnet](../../suivi/CARNET_ROUTE.md). Au SHA `b13bd6ac0a6dc6547fc1052142351009ae89bcf8`, le broker possède une `queue.Queue(maxsize=1000)` par destinataire par défaut (messages en mémoire), envoi non bloquant. D17.12 : 1000 acceptés, 1001e rejeté `MLIB.KERNEL.BUS.MAILBOX_FULL` et tracé, nouvel envoi explicite après lecture, 1001 acceptés au total tous reçus dans l'ordre. Le refus n'est ni mis en attente par le broker ni rejoué automatiquement par ce dernier. Le journal de 4096 événements n'est pas une file durable. Le client gère déjà corrélation et retours d'erreur ; `publish` peut avoir des destinataires acceptés et d'autres en échec. ServiceIhm réessaie déjà certaines publications (`test_ihm_publish_retry.py`) : inventorier les comportements réels avant généralisation.

### Politiques candidates (à arbitrer, pas des garanties actuelles)

| Catégorie | Politique à concevoir |
| --- | --- |
| Télémétrie périodique / CPU-RAM | Dernière valeur, coalescence ou abandon explicite de l'obsolète ; compteur de pertes. |
| Événements d'état / configuration | Révision/génération, reprise bornée, snapshot/résynchronisation si saut ; ne pas confondre historique et dernier état. |
| Commandes / jobs métier | Rejet explicite ou réessai borné (délai, backoff, jitter), corrélation, clé d'idempotence, statut terminal consultable ; pas de doublon après timeout ambigu. |
| Instructions critiques | Option outbox/persistance jusqu'à acceptation ou traitement selon contrat ; reprise après panne avec déduplication et droits ; stockage générique éventuel D20, à concevoir. |
| Réponses corrélées | Délai, identité de requête, statut inconnu si réponse perdue, consultation/reprise sans réexécution aveugle. |

Distinguer admission au broker, réception par le destinataire, traitement et résultat terminal ; préciser l'accusé attendu, propriétaire du retry et délai/expiration par contrat. Un timeout n'établit pas que le destinataire n'a rien exécuté. Tester le fan-out à succès partiel sans renvoyer aveuglément aux destinataires déjà servis. N'annoncer ni « exactement une fois » ni persistance généralisée : préserver l'identité logique à travers les tentatives et étudier les effets idempotents, y compris si un processus tombe entre effet et confirmation.

Étudier priorité autorisée selon contrat (pas un privilège librement fourni par l'émetteur), réservation, équité et risque de famine, ordre FIFO par flux et réordonnancement explicite ; contre-pression et quotas/throttling sans bloquer les threads vitaux ou accroître indéfiniment les files. Examiner `MasterBusClient._pending_messages` et files côté consommateurs (dont métier ReineRouge, contrat à discuter chez son propriétaire). Rester générique, Kernel supervise, MasterBus transporte ; distinguer toute persistance d'un simple journal de trace. Définir cycle de vie, limites mémoire/disque, durée de rétention, droits, métriques de profondeur/âge/rejet/retry/doublon et trace sans contenu sensible. Aucun backend, protocole inter-nœuds, classe de priorité, taille de file ou SLA décidé.

### Critères d'étude et validation future

- Inventorier catégories actuelles d'enveloppes et producteurs/consommateurs, erreurs, retries, délais, atomiques et cas de succès partiel. Définir les contrats et responsabilités avant code.
- Sur instance isolée et composants réels : file pleine, destinataire lent, reprise après lecture, saturation multiclients, priorité sans famine, expiration, envoi répété/timeout/réponse perdue, fan-out partiel, arrêt/panne du broker et destinataire, récupération durable si retenue, droits et absence de doublon d'effet pour les commandes prévues. Prouver limites mémoire/disque, débit, latence, pertes explicites, absence de blocage en supervision ; comparer à D17.
- D21 n'est pas un correctif déclenché par une régression D17. La politique de livraison des usages futurs devra être validée avant flux IA critiques et déploiement multi-nœuds ; stockage durable éventuellement lié à D20. Tag et séquence précise à arbitrer après alpha-5. D04 distant/D12/D18 conservent leurs périmètres, pas de réouverture de la campagne nominale ni modification de runtime ici.

## 21/12/2026 — D05f.3 / P0023

Le journal de trace est désormais activable globalement, OFF par défaut dans le runtime supervisé ; les boîtes de messages ne changent pas. Voir [contrat et générations](MASTERBUS_TRACE.md#21122026--d05f3--p0023--contrôle-global-de-la-source). D21 (types de message, priorité, backpressure et garanties de livraison) reste une étude séparée.
