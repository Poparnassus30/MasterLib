---
id: "regles_app_core"
title: "Règles du contrat app_core"
description: "Contrat public du socle pour les applications métier, frontières et règles de consommation."
category: "methode"
role: "regle"
shared: false
---

# Règles du contrat app_core

2026-12-19 — P0008-r2 : règles publiques de toute application utilisant MasterLib. MasterLib en est propriétaire ; chaque application définit ses règles métier dans son dépôt. Lire les règles générales et [le guide d'intégration](../technique/masterlib/UTILISER_MASTERLIB.md). Le contrat cible D09 n'est pas encore implémenté dans tous ses modes.

- **Cycle de vie** : `app_core` est lancé, suivi et arrêté par MasterKernel. Respecter les identités, signaux, délais et les gestionnaires publics ; pas de second noyau, broker ou runtime de module dans l'application. Prévoir arrêt propre et nettoyage des ressources dont l'application est responsable.
- **Communication et traitements** : utiliser les interfaces publiques MasterBus/MasterService/MasterModule, droits minimaux, origine et réponses corrélées ; isoler réception et traitement, éviter le polling et la concurrence sur un client de réception bloquant. Demander les traitements intégrés autorisés, suivre UUID/états, résultats/erreurs et consultation terminale. Ne pas lancer ou superviser directement un module intégré ; le Kernel peut également demander un traitement pour un besoin système.
- **Frontière métier** : l'application possède sa logique, sa configuration métier, son IHM et ses données ; le socle possède les services génériques, les modules et leurs contrats. Référencer les interfaces et la version de MasterLib réellement utilisées ; ne pas recopier ses règles internes, diagnostics ou suivi.
- **Qualité et sécurité** : préserver compatibilité, permissions, cycle de vie, preuves et erreurs ; pas d'activation implicite, d'extension de droits ou de modification du code permise par la lecture d'un document.

## Contexte technique app_core (horizon D19)

MasterContext pourra composer un contexte de consommation à partir d'une version identifiée de MasterLib : règles générales, ce contrat, interfaces et catalogue accessibles selon les droits, services et règles/état métier du dépôt consommateur. Définir ensuite un mécanisme de récupération programmatique compatible avec installation et runtime, sans exiger une copie complète du dépôt. D19 est différé après D09 ; aucune récupération runtime nouvelle n'est fournie par P0008-r2. Les règles Markdown et le contexte généré informent ; seuls les contrôles exécutoires du système accordent et vérifient les permissions.
