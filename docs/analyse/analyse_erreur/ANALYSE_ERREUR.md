---
id: "analyse_erreur"
title: "Analyse des erreurs — MasterLib"
description: "Registre des anomalies Exxxx, symptômes, reproductions, causes, corrections, preuves et limites."
category: "analyse"
role: "diagnostic_erreur"
shared: false
---

# Analyse des erreurs — MasterLib

2026-12-19 — P0008-r2 : document propre à MasterLib. Les observations et références croisées antérieures restent des preuves datées ; les évolutions métier relèvent du dépôt ReineRouge.

2026-12-19 — Première consolidation du registre des anomalies observées, à partir de l’[audit alpha-4](../archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md#4-diagnostic-et-points-à-valider), du [carnet de supervision](../suivi/CARNET_ROUTE_SUPERVISION_WEB.md) et de la [revue du code](../analyse_code/ANALYSE_CODE.md). La date d’attribution E0001 à E0007 est le 19 décembre ; les événements sources sont antérieurs. Cette liste n’est pas un inventaire de tous les incidents historiques. Aucun défaut n’est déclaré reproduit à nouveau par P0002.

| Erreur | Composant / chantier | Symptôme et cause documentés | Preuve / état actuel |
| --- | --- | --- | --- |
| E0001 | MasterKernel, registre / D01 | Après un arrêt, `kernel.main` reste STOPPING et `masterbus.transport.ipc` RUNNING dans le registre sauvegardé alors que le broker est terminé. Sauvegarde avant fin effective du thread noyau et réconciliation incomplète. | Reproduit en essai isolé alpha-4. Correction `5ad687f` ; arrêt normal validé. D01/P0017 : job actif, SIGKILL, état final vérifiés isolément (E0010 distinct) ; validation terrain attendue. |
| E0002 | ServiceIhm / D02 | `is_running()` pouvait rester vrai lorsqu’un seul des trois workers vivait ; une panne partielle était masquée. | Correction `a656dd9`, P0018 publié : panne contrôlée du vrai worker métriques, reprise 1,68 s, maximum 3 workers, 19/19 terrain. Panne persistante/multiple non démontrée. |
| E0003 | MasterBus / D03 | Un observateur des seules publications ne recevait pas les messages ciblés : les requêtes/réponses utilisaient les boîtes de leurs destinataires. Déficit d’observation, pas une perte démontrée du message métier. | Reproduit alpha-4. Trace explicite `580622a`, essais réels et validation Nicolas. Corrigé pour le parcours local ; D17.9 : 500 événements nouveaux sans trou dans la fenêtre suivie ; curseur ancien signale gap après éviction (4096 retenus). Coût du journal seul non isolé ; pas de garantie de rejeu durable. |
| E0004 | ModuleController / D18 | Un job annulé avant démarrage pouvait obtenir CANCELLED sans événement final ; un demandeur pouvait attendre jusqu’au timeout. | Correction `adaf433` ; P0019 publié, 27/27 terrain : avant démarrage, annulation réelle en attente et active, course avec réponse normale simulée, consultation terminale. |
| E0005 | ManagerConfig / D10 | Une clé supprimée persistait après relecture dans le même `ConfigParser` ; le mtime avancé avant validation peut empêcher une nouvelle lecture après erreur sans nouvelle modification. | Clé persistante reproduite alpha-4, risque mtime relevé dans le code. Ouvert : nouvelle configuration validée avant remplacement, conserver la précédente si invalide. |
| E0006 | Packaging / D11 | Roue non editable dépourvue du manifeste Pyreverse et de `prepare_workspace.sh` ; catalogue et démarrage hors dépôt incomplets. | Reproduit sur roue locale alpha-4. Correction `28f6efd`, roue installée hors dépôt, démarrage/job full/arrêt vérifiés historiquement. Corrigé pour le périmètre validé ; retester si packaging modifié. |
| E0007 | Code Python / à qualifier | Avertissements préexistants sur `datetime.utcnow()` relevés pendant les tests D04. Aucun échec fonctionnel associé n’est démontré par cette indication. | [Suivi D04](../suivi/CARNET_ROUTE_SUPERVISION_WEB.md#d04--droits-locaux-de-masterbus). Avertissement à localiser et qualifier séparément ; aucun Dxx ou correctif supplémentaire attribué ici. |
| E0008 | UML web / D05c | 20/12/2026 : HTTP 404 reproduit sur la base P0015-r2 (identifiant DOT non pris en charge). Rapport full réel RR+ML : `.ndarray` et quatre déclarations distinctes `__astroid_synthetic.mmap`. | P0016 publié, 16/16 réussis sur ThinkPad (Python Pipx) : accepter type sans module, dédupliquer répétitions exactes, variantes synthétiques séparées et ambiguïté explicite ; autres conflits refusés. Lecture protégée conservée. Tests et validation terrain : [journal](../suivi/SUIVI_PATCHS.md). |
| E0009 | Benchmark, profil HTTP / D17 | 2026-12-19 : D17.6 rapporte `registry_entries=0` sur 240 snapshots HTTP 200 frais, alors que le registre est présent. Cause confirmée au SHA P0011 : `masterlib_profile.py:summarize_snapshot` lit `data.get('registry', {}).get('entries', {})` ; le serveur livre `data['snapshot']['registry']['entries']` (cf. `web/app.js`, `tests/test_web_ihm_local.py`). Le test unitaire `tests/test_benchmark.py` utilise une projection non enveloppée, ne couvre pas ce contrat réel. | P0014 publié et validé terrain, correctif testé isolément : lecture de `snapshot.registry.entries`, 0 uniquement pour un dictionnaire vide, null si absent/invalide ; reproduit sur HTTP réel (0 au lieu de 21) avant correctif ; tests unitaires et HTTP réel réussis après. 17/17 tests ciblés sur ThinkPad ; D17.8 : 480/480 HTTP 200 frais, registre 22→37 et contrôle indépendant final 37. Commit signé vérifié `b13bd6ac0a6dc6547fc1052142351009ae89bcf8`. Les 240 anciennes valeurs restent invalides ; les autres métriques, statuts et latences restent exploitables. Aucun changement serveur. Voir [preuves D17](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026). |
| E0010 | MasterModule / MasterService, D01 | 20/12 : vrai arrêt avec Benchmark et application réfractaire ; service masterkernel.modules STOPPING au registre final malgré sortie réelle. Course : stop() écrit STOPPING après signal/réveil ; le consommateur peut avoir déjà écrit STOPPED. Même ordre dans le routeur, reproduit par test déterministe. | P0017 : sérialiser demande/fin, publier STOPPING avant signal, conserver terminaux déjà établis ; 2 tests déterministes (7 sous-cas échouaient avant) et arrêt réel répété réussis. P0017 publié, 19/19 terrain, arrêt 8,67 s sans processus actif restant. |
| E0011 | D18 / client de job | 20/12 : CLI d'un job Benchmark/Pyreverse accepté retourne code 1 (session IPC fermée), registre final cancelled. Reproduit sur P0018 : le consommateur ferme le client de publication avant la finalisation. | P0019 publié, 27/27 terrain ; deux clients CANCELLED, COMPLETED et artefacts conservés, arrêt 9,21 s. Résultat inconnu si non confirmé ; livraison durable D21 distincte. |
| E0012 | D02 / ManagerThread | 20/12 : vrai worker métriques CRASHED, relance du service réussie ; ancienne génération conserve desired_state=RUNNING malgré remplacement. Cause : run() crée une nouvelle entrée sans retirer l'état désiré de l'ancien handle terminé. | P0018 publié : retire le désir RUNNING sous verrou du gestionnaire avant remplacement, conserve état/erreur historiques. Reproduction réelle et deux sous-cas déterministes ; 19/19 ThinkPad. |
| E0013 | D01 / endpoint du broker | 20/12 : après reprise D02, arrêt global réel : fichier .bus.endpoint.json résiduel intermittent, aucun processus suivi actif. Reproduction avec escalade SIGKILL dans journal ; cause du délai à confirmer. | Ouvert, séparé du succès D02 ; vérifier nettoyage de l'endpoint de la session arrêtée sans supprimer celui d'une autre instance, et délai broker. À traiter/arbitrer avant alpha-5. |

## Signaux à ne pas confondre avec une régression

- `MAILBOX_FULL` : alerte volontairement provoquée par l’essai de saturation D04. Elle atteste le signalement de la limite ; ce n’est pas la preuve d’une panne inattendue. D17 mesurera les conditions réelles de saturation. D17.12 confirme la limite réelle par défaut sur broker IPC indépendant : 1000 acceptés, refus explicite du 1001e, reprise après lecture ; les 1001 acceptés au total sont reçus dans l’ordre.
- D17 : campagne nominale mesurée ; un thread broker résiduel après les jobs, hausse RSS sur ≈30 min sans preuve de fuite ; Rich ajoute un thread. Rétention, saturation et durée longue restent à mesurer. Ne pas attribuer une erreur non démontrée. Voir [preuves D17](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026).
- Les erreurs d’anciennes sessions de développement non retrouvées dans les sources de preuve ci-dessus seront ajoutées après récupération de leurs logs ou commits. Ne pas inventer leur cause ou leur résolution.

## Règles de suivi

Chaque nouvelle fiche comporte date, symptôme, conditions, preuve nettoyée, hypothèses distinctes de la cause confirmée, source, Dxx/Pxxxx si attribués, état, validation et limites. Conserver les identifiants jusqu’à archivage, puis ne jamais les réutiliser. L’archive de publication doit être vérifiée avant de retirer du registre actif un problème entièrement résolu. Aucun secret ou journal brut sensible ne doit être publié.

## Historique de l’ouverture du document

> ["
>
> 2026-12-18 — Registre des problèmes observés et diagnostiqués. Une erreur `Exxxx` est distincte d’un chantier `Dxx` et d’un patch `Pxxxx`. Les identifiants seront attribués lors de la reprise des erreurs réellement documentées ; aucun nouvel identifiant fictif.
>
> Pour chaque erreur : date, symptôme, conditions, preuves nettoyées, hypothèses, cause confirmée ou non, composants, chantier et patch éventuels, validation et limites. Les erreurs non résolues restent actives ; les résolues sont résumées puis retirées du registre actif seulement après archive vérifiée d’une version.
>
> Sources de reprise : [carnet de supervision](../suivi/CARNET_ROUTE_SUPERVISION_WEB.md), [analyse du code](../analyse_code/ANALYSE_CODE.md).
>
> "]

## Historique antérieur à P0008-r2 (non actif)

> ["
> # Analyse des erreurs
> "]


## Historique avant P0012 (non actif)

> ["
> - D17 : les files, la sérialisation, le registre et les coûts web sont des risques fondés sur le code et à mesurer. Aucun résultat de performance n’est déduit des tests de référence.
> "]

## Historique avant P0014 (non actif)

> ["
> | E0009 | Benchmark, profil HTTP / D17 | 2026-12-19 : D17.6 rapporte `registry_entries=0` sur 240 snapshots HTTP 200 frais, alors que le registre est présent. Cause confirmée au SHA P0011 : `masterlib_profile.py:summarize_snapshot` lit `data.get('registry', {}).get('entries', {})` ; le serveur livre `data['snapshot']['registry']['entries']` (cf. `web/app.js`, `tests/test_web_ihm_local.py`). Le test unitaire `tests/test_benchmark.py` utilise une projection non enveloppée, ne couvre pas ce contrat réel. | Ouvert ; compteur invalide, non assimilable à un registre vide. Les autres métriques, statuts et latences restent exploitables. Corriger la projection dans Benchmark, tester le véritable format et donnée absente/invalide sans faux zéro, rejouer sonde réelle. Aucun changement de contrat serveur. Voir [preuves D17](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026). |
> "]

## Historique avant P0015 (non actif)

> ["
> | E0009 | Benchmark, profil HTTP / D17 | 2026-12-19 : D17.6 rapporte `registry_entries=0` sur 240 snapshots HTTP 200 frais, alors que le registre est présent. Cause confirmée au SHA P0011 : `masterlib_profile.py:summarize_snapshot` lit `data.get('registry', {}).get('entries', {})` ; le serveur livre `data['snapshot']['registry']['entries']` (cf. `web/app.js`, `tests/test_web_ihm_local.py`). Le test unitaire `tests/test_benchmark.py` utilise une projection non enveloppée, ne couvre pas ce contrat réel. | P0014 proposé, correctif testé isolément : lecture de `snapshot.registry.entries`, 0 uniquement pour un dictionnaire vide, null si absent/invalide ; reproduit sur HTTP réel (0 au lieu de 21) avant correctif ; tests unitaires et HTTP réel réussis après. Validation terrain et publication Nicolas attendues. Les 240 anciennes valeurs restent invalides ; les autres métriques, statuts et latences restent exploitables. Aucun changement serveur. Voir [preuves D17](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026). |
>
> | E0003 | MasterBus / D03 | Un observateur des seules publications ne recevait pas les messages ciblés : les requêtes/réponses utilisaient les boîtes de leurs destinataires. Déficit d’observation, pas une perte démontrée du message métier. | Reproduit alpha-4. Trace explicite `580622a`, essais réels et validation Nicolas. Corrigé pour le parcours local ; coût et pertes de rétention à mesurer D17. |
>
> - `MAILBOX_FULL` : alerte volontairement provoquée par l’essai de saturation D04. Elle atteste le signalement de la limite ; ce n’est pas la preuve d’une panne inattendue. D17 mesurera les conditions réelles de saturation.
> "]


## Historique avant P0016

> ["
>
> | E0008 | IHM web UML / D05c, compatibilité Pyreverse | 2026-12-19 : le test réel `test_full_job_and_report_protection` reçoit HTTP 404 « Nœud DOT Pyreverse invalide » après un job full COMPLETED. Reproduit avant et après P0009 dans le même environnement Python 3.12.16 / Pylint 4.2.0 / Graphviz. | Défaut préexistant dans cet environnement, non attribué au changement de routage. Lire `src/masterihm/web/uml.py`, vérifier les nœuds/shape du DOT de la version utilisée. Cause observée sur un rapport full reproduit depuis la base : deux nœuds de classe du même identifiant `__astroid_synthetic.mmap` générés par Pyreverse ; le lecteur rejette les noms dupliqués (`uml.py`, condition `name in nodes`). Le test complet ne poursuit pas ses vérifications après le refus. Ouvrir un correctif dédié après décision ; ne pas relâcher les protections de lecture. |
>
> "]

## Historique avant P0017

> ["
>
> | E0001 | MasterKernel, registre / D01 | Après un arrêt, `kernel.main` reste STOPPING et `masterbus.transport.ipc` RUNNING dans le registre sauvegardé alors que le broker est terminé. Sauvegarde avant fin effective du thread noyau et réconciliation incomplète. | Reproduit en essai isolé alpha-4. Correction `5ad687f` ; arrêt normal validé. Arrêt avec job actif, délai dépassé et absence d’orphelin à vérifier. Partiel. |
>
> | E0008 | UML web / D05c | 20/12/2026 : HTTP 404 reproduit sur la base P0015-r2 (identifiant DOT non pris en charge). Rapport full réel RR+ML : `.ndarray` et quatre déclarations distinctes `__astroid_synthetic.mmap`. | P0016 proposé : accepter type sans module, dédupliquer répétitions exactes, variantes synthétiques séparées et ambiguïté explicite ; autres conflits refusés. Lecture protégée conservée. Tests et validation terrain : [journal](../suivi/SUIVI_PATCHS.md). |
>
> | E0009 | Benchmark, profil HTTP / D17 | 2026-12-19 : D17.6 rapporte `registry_entries=0` sur 240 snapshots HTTP 200 frais, alors que le registre est présent. Cause confirmée au SHA P0011 : `masterlib_profile.py:summarize_snapshot` lit `data.get('registry', {}).get('entries', {})` ; le serveur livre `data['snapshot']['registry']['entries']` (cf. `web/app.js`, `tests/test_web_ihm_local.py`). Le test unitaire `tests/test_benchmark.py` utilise une projection non enveloppée, ne couvre pas ce contrat réel. | P0014 publié et validé terrain, correctif testé isolément : lecture de `snapshot.registry.entries`, 0 uniquement pour un dictionnaire vide, null si absent/invalide ; reproduit sur HTTP réel (0 au lieu de 21) avant correctif ; tests unitaires et HTTP réel réussis après. 17/17 tests ciblés sur ThinkPad ; D17.8 : 480/480 HTTP 200 frais, registre 22→37 et contrôle indépendant final 37. Commit signé vérifié `b13bd6ac0a6dc6547fc1052142351009ae89bcf8`. Les 240 anciennes valeurs restent invalides ; les autres métriques, statuts et latences restent exploitables. Aucun changement serveur. Voir [preuves D17](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026). |
>
> "]

## Historique avant P0018

> ["
>
> | E0002 | ServiceIhm / D02 | `is_running()` pouvait rester vrai lorsqu’un seul des trois workers vivait ; une panne partielle était masquée. | Reproduit en scénario simulé alpha-4. Correction `a656dd9` et cinq tests ciblés ; état normal validé. Panne réelle et reprise sans doublon non validées. Partiel. |
>
> | E0010 | MasterModule / MasterService, D01 | 20/12 : vrai arrêt avec Benchmark et application réfractaire ; service masterkernel.modules STOPPING au registre final malgré sortie réelle. Course : stop() écrit STOPPING après signal/réveil ; le consommateur peut avoir déjà écrit STOPPED. Même ordre dans le routeur, reproduit par test déterministe. | P0017 : sérialiser demande/fin, publier STOPPING avant signal, conserver terminaux déjà établis ; 2 tests déterministes (7 sous-cas échouaient avant) et arrêt réel répété réussis. Terrain attendu. |
>
> | E0011 | D18 / client de job | 20/12 : CLI d'un job Benchmark/Pyreverse accepté retourne code 1 (session IPC fermée), registre final cancelled. Le contrôleur/routeur et le broker s'arrêtent, événement final indisponible ; pas une preuve de perte du job lui-même. | À traiter D18 : notification/consultation lors de l'arrêt global, distinguer interruption de communication et échec du job ; ne pas inventer résultat. Aucun changement de contrat dans P0017. |
>
> "]

## Historique avant P0019

> ["
>
> | E0002 | ServiceIhm / D02 | `is_running()` pouvait rester vrai lorsqu’un seul des trois workers vivait ; une panne partielle était masquée. | Reproduit en scénario simulé alpha-4. Correction `a656dd9` et cinq tests ciblés ; état normal validé. P0018 : panne contrôlée du vrai worker métriques et reprise observées ; E0012 distinct corrigé isolément ; validation terrain attendue. |
>
> | E0004 | ModuleController / D18 | Un job annulé avant démarrage, lorsque le signal d’arrêt était déjà présent à l’acquisition du verrou pouvait obtenir CANCELLED sans événement final ; un demandeur pouvait attendre jusqu’au timeout. | Annulation ciblée reproduite alpha-4. Correction `adaf433`, cinq tests dont annulation avant démarrage simulée ; consultation et fin normale confirmées. Annulation en cours et course avec fin à tester. Partiel. |
>
> | E0011 | D18 / client de job | 20/12 : CLI d'un job Benchmark/Pyreverse accepté retourne code 1 (session IPC fermée), registre final cancelled. Le contrôleur/routeur et le broker s'arrêtent, événement final indisponible ; pas une preuve de perte du job lui-même. | À traiter D18 : notification/consultation lors de l'arrêt global, distinguer interruption de communication et échec du job ; ne pas inventer résultat. Aucun changement de contrat dans P0017. |
>
> | E0012 | D02 / ManagerThread | 20/12 : vrai worker métriques CRASHED, relance du service réussie ; ancienne génération conserve desired_state=RUNNING malgré remplacement. Cause : run() crée une nouvelle entrée sans retirer l'état désiré de l'ancien handle terminé. | P0018 : retire le désir RUNNING sous verrou du gestionnaire avant remplacement, conserve état/erreur historiques. Reproduction réelle et deux sous-cas déterministes ; validation ThinkPad attendue. |
>
> "]

## Historique avant P0020

> ["
>
> | E0004 | ModuleController / D18 | Un job annulé avant démarrage pouvait obtenir CANCELLED sans événement final ; un demandeur pouvait attendre jusqu’au timeout. | Correction `adaf433` ; P0019 : test avant démarrage, annulation réelle en attente et active, course avec réponse normale simulée, consultation terminale. Validation terrain attendue. |
>
> | E0011 | D18 / client de job | 20/12 : CLI d'un job Benchmark/Pyreverse accepté retourne code 1 (session IPC fermée), registre final cancelled. Reproduit sur P0018 : le consommateur ferme le client de publication avant la finalisation. | P0019 : fermer admission, réveiller/attendre les jobs avec routeur et broker disponibles ; consulter après rupture ; état inconnu si non confirmé. Scénario réel actif+attente : les deux CLI reçoivent CANCELLED ; résultat précédent COMPLETED préservé. Terrain attendu ; livraison durable D21 distincte. |
>
> "]
