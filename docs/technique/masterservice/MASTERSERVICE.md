# MasterService

2026-12-19 — Routeur local des demandes publiques autorisées. Le service consomme les demandes puis les transmet via MasterBus à la brique responsable ; le parcours actif de jobs cible ModuleController. Le routeur corrèle la réponse et distingue source initiale/acteur et relais (forwarder). Il n'exécute pas le code métier du module.

- `src/masterservice/masterservice.py` : `MasterService`, clients distincts consommateur et forwarder, cycle de vie sous gestion du noyau ; routes `masterservice.module.job.submit` / `masterservice.module.job.status`.
- `src/mastermodule/controller.py` : récepteur des demandes transmises `module.job.submit` / `module.job.status`.
- `src/masterservice/errors/` et `src/masterservice/transport/ipc/transport_ipc.py` : mécanismes réutilisés pour erreurs et transport ; distinguer la couche transport du routeur.
- `src/masterservice/bus/` : ancien chemin public de compatibilité vers MasterBus, ne pas introduire un deuxième broker par confusion.

Les dossiers historiques `network`, `node`, `storage`, `service` et `framework` ne prouvent pas que leurs fonctions sont activées par ce routeur. Voir [MasterBus](../masterbus/MASTERBUS.md) et [MasterModule](../mastermodule/MASTERMODULE.md). D04/D09/D18 : droits, contrat générique, état terminal et consultation.
