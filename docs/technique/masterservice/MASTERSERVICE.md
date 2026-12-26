---
id: "masterservice"
title: "MasterService"
description: "Routage local des demandes autorisées, corrélation, forwarding, cycle de vie et mécanismes de transport et d’erreurs."
category: "technique"
role: "reference_technique"
shared: false
component: "masterservice"
---

# MasterService

2026-12-19 — Routeur local des demandes publiques autorisées. Le service consomme les demandes puis les transmet via MasterBus à la brique responsable ; le parcours actif de jobs cible ModuleController. Le routeur corrèle la réponse et distingue source initiale/acteur et relais (forwarder). Il n'exécute pas le code métier du module.

- `src/masterservice/masterservice.py` : `MasterService`, clients distincts consommateur et forwarder, cycle de vie sous gestion du noyau ; routes `masterservice.module.job.submit` / `masterservice.module.job.status`.
- `src/mastermodule/controller.py` : récepteur des demandes transmises `module.job.submit` / `module.job.status`.
- `src/masterservice/errors/` et `src/masterservice/transport/ipc/transport_ipc.py` : mécanismes réutilisés pour erreurs et transport ; distinguer la couche transport du routeur.
- `src/masterservice/bus/` : ancien chemin public de compatibilité vers MasterBus, ne pas introduire un deuxième broker par confusion.

Les dossiers historiques `network`, `node`, `storage`, `service` et `framework` ne prouvent pas que leurs fonctions sont activées par ce routeur. Voir [MasterBus](../masterbus/MASTERBUS.md) et [MasterModule](../mastermodule/MASTERMODULE.md). D04/D09/D18 : droits, contrat générique, état terminal et consultation.

20/12/2026 — D01/E0010 : P0017 sérialise demande/fin d'arrêt et publie STOPPING avant réveil ; le consommateur fixe l'état terminal. Voir [preuves D01](../masterkernel/MASTERKERNEL.md#d01--arrêt-dégradé). Contrat de routage inchangé. D18/E0011 reste ouvert.

20/12/2026 — D18/P0019 : le noyau conserve le routeur disponible durant la phase de finalisation des jobs, pour permettre la consultation des états jusqu'à l'arrêt du service. Routes, forwarding, profils de droits et schéma de réponse inchangés. [D18](../mastermodule/MASTERMODULE.md#d18--annulation-et-résultat-terminal).

20/12/2026 — D05e/P0020 : `masterservice.uml.refresh` accepte seulement un objet vide de l'identité web UML de l'instance ; transmet `module.uml.refresh` avec acteur authentifié par le transport. Le contrôleur fixe le traitement et vérifie le relais. Une transmission interrompue est non confirmée. Pas de changement aux routes générales submit/status.

21/12/2026 — D05f.3/P0023 : seul `masterservice.trace.set` depuis l'identité web de contrôle de l'instance, objet contenant enabled booléen strict. Appel du callback Kernel lié au routeur lors de sa création, pas de transfert au contrôleur de modules. Réponse confirmée, refus ou résultat non confirmé ; le broker possède le journal. Aucune commande générique.
