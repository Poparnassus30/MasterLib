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
