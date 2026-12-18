# MasterBus

2026-12-18 — MasterBus transporte les messages entre composants locaux. Le client et le broker constituent le circuit de communication inter-processus ; le broker IPC est lancé et supervisé comme processus enfant du Kernel. Il se distingue du KernelBus interne au processus noyau. Voir le [guide d’intégration](../masterlib/UTILISER_MASTERLIB.md).

## Sous-parties documentées

- [Trace et corrélation](MASTERBUS_TRACE.md).
- [Sécurité et droits](MASTERBUS_SECURITE.md).

## À compléter

Cartographie précise des classes, enveloppes, transports, files, cycle de vie et contrats, à partir de l’analyse du code et des preuves existantes. Ne pas traiter les mécanismes non étudiés comme validés.
