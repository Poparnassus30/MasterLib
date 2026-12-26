# Carnet de route — MasterLib

| Référence | Valeur |
| --- | --- |
| Ouverture du carnet général | 21 décembre 2026 — P0001 à P0026 publiés ; P0027 documentaire proposé |
| Publication de départ | `v0.1.0-alpha-4` (archive figée) |
| Tag cible courant | `v0.1.0-alpha-5` — supervision web opérationnelle et socle local stabilisé ; publication conditionnée aux critères §6 |
| Base MasterLib vérifiée | [6c4d1f7e1932f1e2e68b7cf982e82badafa7fa0e](https://github.com/Poparnassus30/MasterLib/commit/6c4d1f7e1932f1e2e68b7cf982e82badafa7fa0e) |
| Référence ReineRouge (intégration historique) | [43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df](https://github.com/Poparnassus30/reinerouge/commit/43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df) |
| Chantier fonctionnel suivant | **D19c — qualité et fractalisation de MasterContext** (priorité du prochain patch), puis D18 annulation individuelle, D23 progression générique et D05f.4c. P0027 documentaire uniquement ; pause avant tout code. |
| Méthode et preuves | [Méthode](../methodes/METHODE_PATCHING.md) · [Analyse du code](../analyse_code/ANALYSE_CODE.md) · [Suivi des patchs](SUIVI_PATCHS.md) |

2026-12-19 — Carnet propriétaire des Dxx MasterLib ; les états historiques d’intégration sont conservés. Depuis P0008-r2, les chantiers métier (notamment D16) relèvent du [carnet ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/dev/docs/suivi/CARNET_ROUTE.md). Les preuves historiques et l’archive alpha-4 restent inchangées.

## 1. Cap du projet

Stabiliser d'abord MasterLib comme socle générique : cycle de vie, communication, configuration, modules, observation, tests et installation. ReineRouge reste son application métier de référence. La suite doit permettre de développer les traitements métier, puis les instances distribuées, sans casser les contrats déjà validés. La première alpha de supervision web n'est pas une distribution v1.0.0 ni une architecture multi-nœuds achevée.

## 2. État et planification par tag — tableau de référence

2026-12-19 — Décision de planification : l'objectif alpha-5 est la supervision web opérationnelle et le socle local stabilisé. D05e entre dans le périmètre. MasterData précède le premier essai LLM intégré. Les numéros alpha-6/7 et leur périmètre sont des prévisions, non des publications ni un contrat technique approuvé.

Tag cible ≠ tag publié ; alpha-5/6/7 abrègent `v0.1.0-alpha-5`, `v0.1.0-alpha-6`, `v0.1.0-alpha-7` (MasterLib). Acquis = régression, pas reprise intégrale. Le carnet est la référence active ; SUIVI_VERSIONS recense les tags publiés. D16 relève de ReineRouge.

| Ordre | Chantier | Description | État | Tag cible | Objectif du tag | Critère de validation / reste à faire |
| --- | --- | --- | --- | --- | --- | --- |
| Acquis | D05a–D05d | Supervision web, registre, UML, trace MasterBus | Validés et publiés | alpha-5 | Socle local | Serveur local, registre, UML, trace validés ; conserver Rich. |
| Acquis | D09a | Contrat générique des modules | Validé et publié | alpha-5 | Socle local | P0009–P0011 : Pyreverse et Benchmark autonomes/manuels ; pilotage programmatique isolé ; aide dynamique validée. |
| 1 | E0009 | Comptage du registre par Benchmark | Corrigé, validé terrain et publié (P0014) | alpha-5 | Socle local | 17/17 tests ThinkPad ; D17.8 concorde avec le registre réel (37 entrées finales). Les anciens compteurs D17.6 restent invalides. |
| 2 | D17 | Campagne de performance | Validé sur le périmètre mesuré ; consolidation P0015-r2 publiée | alpha-5 | Socle local | D17.1–12 : repos, jobs, registre, trace, 3 IHM, endurance 10 min, boîte IPC pleine/reprise. [Preuves et limites](../technique/mastermodule/benchmark/BENCHMARK.md#p0015--compléments-terrain-d178-à-d1712). Limites §4 ; pas de correctif runtime justifié. |
| 3 | E0008 | Anomalie de lecture UML | Corrigé, validé terrain et publié (P0016) | alpha-5 | Socle local | 16/16 tests avec Python Pipx ; lecteur DOT et protections validés. |
| 4 | D01 | Arrêt et nettoyage | Validé terrain (19/19, P0017 publié) ; E0013 distinct ouvert | alpha-5 | Socle local | 6 processus arrêtés en 8,67 s ; E0010 corrigé. Après D02, endpoint broker résiduel intermittent sans processus vivant : à traiter/arbitrer. |
| 5 | D02 | Reprise sur incident | Validé terrain (19/19, P0018 publié) | alpha-5 | Socle local | Reprise métriques en 1,68 s ; 3 workers actifs maximum, même broker et web ; E0012 corrigé. |
| 6 | D18 | Cycle de vie des jobs | P0019 publié, validé 27/27 terrain ; annulation individuelle à réaliser | alpha-5 | Socle local | Arrêt global : 9,21 s, 2 CANCELLED, 1 COMPLETED, rapports préservés. Annuler par UUID sans toucher aux autres jobs ni APP_CORE ; rétention à cadrer, livraison durable D21 distincte. |
| 7 | D05e | Actualiser l’UML depuis l’IHM web | Validé terrain ; P0020 publié | alpha-5 | Socle local | `master web` unique, action `uml.refresh` bornée, job full supervisé, anti-doublon, état réel, conservation du graphe ; validation terrain/visuelle réussie. |
| 7b | D05f.1–3 | Modélisation de l’application | P0021–23 publiés, validés terrain | alpha-5 | Carte du programme | Inventaire code, registre, flux, trace source OFF/ON et réglages. Limites graphiques et instrumentation D13 conservées. |
| 7c | D05f.4a–b / D19a | Organisation IHM et contextes | P0025 et P0026 publiés ; terrain observé | alpha-5 | Diagnostic exploitable par humain et IA | IHM compacte, `master context` deux MD versionnés, catalogue et registre Rich observés. D19b reste différé. |
| 7d | D19c | Qualité et fractalisation de MasterContext | Prioritaire — analyse et cadrage avant le prochain patch | alpha-5 | Contexte fiable et exploitable | Reproduire les constats du rapport Gemini du 21/12/2026, distinguer générateur/profils/documentation, étudier un contexte hiérarchique ciblé, vérifier provenance, exclusions, références et budgets ; [cadrage](../technique/mastercontext/MASTERCONTEXT.md#d19c--qualité-et-fractalisation-des-contextes). |
| 7e | D18 (complément) | Annulation individuelle des jobs | À réaliser après D19c | alpha-5 | Isolation des exécutions | Demande autorisée par UUID, annulation d’un job actif ou en attente, terminal unique, libération des ressources ; autres jobs et APP_CORE continuent. |
| 7f | D23 | Progression générique des jobs | Cadrage approuvé 21/12/2026 ; non implémenté | alpha-5 | Observation des exécutions | Contrat unique par UUID, progression réelle/indéterminée, fraîcheur, projection registre et CLI/Rich/Web/app_core ; Benchmark, Pyreverse, MasterContext ; [contrat cible](../technique/mastermodule/MASTERMODULE.md#d23--progression-générique-des-jobs). |
| 7g | D05f.4c | Diagnostic général commun | À réaliser après D18 complément et D23 | alpha-5 | Diagnostic exploitable par humain et IA | `master diag` (2 MD + 1 ZIP), registre/UML/structure/trace/incidents/Benchmark, progression et annulation ciblée, ON temporaire puis restauration, droits noyau ; [contrat cible](../technique/masterihm/MASTERIHM_WEB.md#d05f4--diagnostic-général-et-contextes). |
| 8 | D08 | Modes AUTO / MANUAL / OFF | Ouvert | alpha-5 | Socle local | Services éligibles, refus, transitions et sort des jobs actifs ; distinguer mode service/job. |
| 9 | D09b | Pilotage automatique des modules | À réaliser — après D08 | alpha-5 | Socle local | Déclenchements autorisés après D08 ; politique et états, pas de démarrage implicite ; D09 clos après a+b. |
| 10 | D10 | Rechargement transactionnel de la configuration | Ouvert | alpha-5 | Socle local | Nouvelle config validée avant remplacement ; ajout/retrait, erreur et correction. |
| Transversal | D12 | Essais d’intégration et non-régression | Partiel — transversal | alpha-5 | Socle local | Tests pannes, droits, annulation et charge ; preuves D17/D01/D02/D18. |
| Régression | D03 | Trace locale | Validé sur trace locale | alpha-5 | Socle local | Causalité, étapes, pertes et bornes de trace ; coût D17 et instrumentation métier séparée. |
| Régression | D04 | Droits locaux | Validé en local ; distant différé | alpha-5 | Socle local | Droits locaux, refus, profils isolés et corrélation ; distant différé. |
| Régression | D06 | Projection des jobs | Validé sur le parcours observé | alpha-5 | Socle local | Projection job, provenance, artefacts filtrés, UUID commun job/processus. |
| Régression | D07 | Reconnexion locale | Validé sur la reconnexion locale | alpha-5 | Socle local | Révisions/générations, reprise rupture/saut, métriques séparées ; pas de rejeu durable garanti. |
| Régression | D11 | Installation et packaging | Correctif publié, essai isolé réussi | alpha-5 | Socle local | Roue installée hors dépôt, démarrage et job full ; vérifier packaging lors des changements. |
| Régression | D14 | Provenance du job full | Job full publié vérifié | alpha-5 | Socle local | Manifeste v2, deux sources, empreintes, Git et versions ; vérifier si Pyreverse change. |
| Régression | D15 | Exclusions et identité persistante | Exclusions publiées, job validé | alpha-5 | Socle local | Exclusions RR ; historique Git conservé, données sensibles et identité à contrôler ; pas de purge automatique. |
| 11 | D20 | MasterData — stockage générique | Proposé — conception non engagée | alpha-6 (prévision) | Stockage générique fiable | Contrat générique, recherche, persistance, provenance/version, transactions/concurrence, droits, sauvegarde/restauration ; backend à choisir. Pas de politique mémoire métier. |
| 12 | LLM générique (ID à définir) | Premier moteur LLM testable | Proposé — après D20 | alpha-7 (prévision) | Premier LLM avec mémoire | Moteur générique ; autonomie/manuel/programmatique si job ; supervision et droits. Après D20 : choix moteur ; analyse code/UML + registre + traces corrélées, faits/hypothèses, sans pilotage implicite. |
| 13 | D16 (ReineRouge) | App core et politique de mémoire | Renvoi — métier ReineRouge | alpha-7 (prévision, MasterLib) | Première intelligence intégrée ; tag ReineRouge distinct à définir | [Propriétaire ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/dev/docs/suivi/CARNET_ROUTE.md). Mémoire métier, contexte, provenance et validation avant canonisation. |
| Différé | D19b | Gestion des contextes | D19a avancé en D05f.4b ; suite différée après D09 | À arbitrer après D09 | Contextes IA réutilisables | Contexte public filtré, cache/gestionnaire continu si besoin démontré ; [MasterContext](../technique/mastercontext/MASTERCONTEXT.md). |
| Différé | D13 | Observation runtime ciblée | Ouvert, différé | Non affecté | Observation dynamique ciblée | Identité, durée de vie et liens runtime ; DOT statique distinct du runtime. |
| Différé | D04 distant | Authentification et communication distante | Différé | Non affecté | Sécurité inter-nœuds | Identité, authentification, chiffrement et filtrage ; lot séparé. |
| Différé | D21 | MasterBus — fiabilité de livraison | À concevoir | Avant multi-nœuds ; tag à arbitrer | Livraison maîtrisée | [Politique par type](../technique/masterbus/MASTERBUS.md#d21--étude-de-fiabilité-et-de-livraison-proposée), saturation, reprise, idempotence. |
| Différé | D22 | `master purge` — maintenance des fichiers générés | Nouveau chantier à cadrer | À arbitrer (avant ou après alpha-5) | Nettoyage local maîtrisé | Éliminer logs, tmp et autres artefacts générés identifiés, préserver données métier/config/identité/Git. Rétention D18, exclusions D15 et E0013 liés mais distincts ; [cadrage](../technique/masterboot/MASTERBOOT.md#d22--purge-locale-proposée). |
| Horizon | À identifier | Maintenance, nœuds, MasterChaine, cortex | Orientations — non engagées | Non affecté | Distribution et orchestration | Maintenance, identité maître/esclave, mémoire distribuée et orchestration multi-LLM ; lots à définir. |

Pour les preuves et limites, consulter [carnet de supervision](CARNET_ROUTE_SUPERVISION_WEB.md#journal-des-commits), [archive alpha-4](../archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md#4-diagnostic-et-points-à-valider), [suivi des patchs](SUIVI_PATCHS.md), [erreurs](../analyse_erreur/ANALYSE_ERREUR.md) et [versions](SUIVI_VERSIONS.md).

## 3. Ordre de travail retenu pour la reprise

- **P0023 / D05f.3 publié :** contrôle source, OFF au démarrage, réglages et carte validés sur le périmètre observé. P0024 publié (cadrage) ; P0025 publié et captures ThinkPad acceptées ; P0026 publié, exécution terrain et Rich observés.
- Ordre : E0009 → D17 (périmètre mesuré) → E0008 → D01 → D02 → D18 (arrêt global) → D05e → D05f.1–3 → D05f.4a → D05f.4b/D19a (acquis sur périmètre validé) → D19c (MasterContext, priorité après P0027) → D18 (annulation individuelle) → D23 → D05f.4c (coordinateur puis intégration CLI/Rich/Web) → D08 → D09b → D10. D12 transversal. Décision Nicolas du 21/12/2026 : l’annulation du diagnostic ne doit pas bloquer l’APP_CORE ; progression générique dans alpha-5. Second arbitrage du 21/12/2026 : après lecture du diagnostic Gemini, priorité à la qualité de MasterContext et à l’étude de la fractalisation ; pause après le patch documentaire avant analyse et correction de D19c.
- La publication alpha-5 exige validation ou arbitrage explicite des limites §6, régression des acquis, puis archive et tag signé par Nicolas. Aucun chantier simplement différé n'est considéré résolu ; toute modification du tag cible ou de l'ordre doit être datée et motivée avec Nicolas.
- Ensuite : D20 MasterData, puis moteur LLM et D16 ReineRouge ; aucun LLM intégré avant stockage validé. D19b après D09. D22, rétention D18 et E0013 à arbitrer séparément ; rétention et E0013 avant tag alpha-5.
- À chaque nouveau contexte IA : reprendre le tag cible, son objectif, le tableau §2 et le point §7 avant de choisir un patch. Actualiser le tableau au fil des validations ; ne déplacer ou alléger les éléments entièrement résolus qu'après archive vérifiée. Le journal Pxxxx consigne preuves et publications, pas une deuxième feuille de route.

## 4. D17 — référence locale et décision proposée

2026-12-19 — E0009 corrigé/validé, P0014 publié ; [D17.1–12, procédures, mesures et limites](../technique/mastermodule/benchmark/BENCHMARK.md). Le lot mesuré est terminé : registre, Pyreverse full, observation Rich/web, trace bornée, trois IHM, endurance 10 min, boîte IPC indépendante pleine et reprise. Aucun correctif runtime justifié. P0015-r2 publié ; lot mesuré terminé, sans SLO ni garantie d'absence de fuite. La rétention du registre et des artefacts sera cadrée avec D18 ; conserver provenance et états terminaux. Charge métier maximale, endurance multi-jours, coût isolé navigateur/journal et saturation des files non bornées non mesurés. Progression CLI à cadrer séparément.

Pour toute nouvelle optimisation, reproduire le protocole sur instance temporaire dédiée et composants réels, isoler la pression, consigner version/environnement, CPU/RSS/processus/threads/descendants, latences/volumes/états/pertes/retour au repos ; comparer à conditions constantes. Distinguer consultation HTTP et rendu navigateur, historique et messages métier ; ne publier ni secrets ni traces brutes. Définir les seuils avec Nicolas avant correctif ; ne pas modifier simultanément scheduler, droits ou schémas sans preuve. Les détails du cadrage initial restent en historique.

## 5. Horizon après stabilisation locale — non engagé

- **D19 — Module AIContext** : D19a avancé en D05f.4b, adaptateur du moteur existant au contrat job déclaré ; D19b après D09 (contexte public, cycle de vie/cache/service éventuel). [Fiche](../technique/mastercontext/MASTERCONTEXT.md).

- **D21 — Fiabilité des messages MasterBus** : chantier issu de D17.12 et de la demande de Nicolas. Cadrer après stabilisation locale, avant flux IA critiques et déploiement multi-nœuds ; tag à arbitrer avec lui (D20 si stockage durable nécessaire). Voir [étude proposée](../technique/masterbus/MASTERBUS.md#d21--étude-de-fiabilité-et-de-livraison-proposée). Pas de changement de l’ordre alpha-5.

- D05e/D05f : acquis UML, structure, registre et trace ; suite D05f.4 ci-dessous. LLM d’analyse ultérieur, D20 prérequis, D13 instrumentation ciblée, aucune commande implicite.
- D04 distant, D13 (instrumentation ciblée), D16 (contrats métier/instrumentation de l'app) : planification séparée avec leurs limites initiales. Authentification future : YubiKey opérateur, identités nœuds, droits et attribution maître distincts ; [cadrage D04 distant](../technique/masterbus/MASTERBUS_SECURITE.md#horizon-authentification-et-identités).
- Fondations à architecturer après le socle local : exploitation hors environnement de développement, packaging/versionnement et mise à jour contrôlée (`master update`/`upgrade` restent des points d'entrée non implémentés), identité et communication inter-nœuds, politique maître/esclave avec clef d'identité, puis MasterChaine et orchestration LLM/cortex. Ce sont des orientations du projet, pas des fonctions actuelles ni des Dxx déjà attribués. MasterLib doit rester générique ; décider et diagnostiquer chaque lot avant de lui affecter de nouveaux identifiants.
- Les idées non retenues dans la prochaine alpha restent dans les documents spécialisés, le carnet historique et cette section. Ne pas effacer l'horizon pour réduire un lot.

## 6. Conditions avant prochaine publication

- [x] Vérifier la réorganisation documentaire P0001 et ses commits signés.
- [x] Vérifier la publication de P0002.
- [x] Vérifier la publication de P0003.
- [x] Vérifier la publication de P0004.
- [x] Vérifier la publication de P0005.
- [x] Vérifier P0006 et valider la reprise depuis un contexte IA généré (Gemini, compréhension documentaire).
- [x] Vérifier P0007 et le test autonome Benchmark sur ThinkPad.
- [x] Valider le socle D09a (catalogue, aide et commande manuelle Pyreverse), P0009 publié.
- [x] Valider le second module réel Benchmark, P0010, avant la campagne D17.
- [x] Mesurer la référence nominale D17.1–D17.7b.
- [x] Corriger E0009, valider au ThinkPad et publier P0014.
- [x] Réaliser les compléments mesurés D17.8–D17.12 ; résultats terrain consignés.
- [x] Consigner les limites D17 et publier P0015-r2 ; pas de garantie au-delà du périmètre mesuré.
- [ ] Compléter ou accepter explicitement les limites des scénarios dégradés D01/D02/D18 avec D12.
- [x] Corriger E0008 (P0016 publié, 16/16 terrain).
- [x] Valider D05e : UML actualisable, accès restreint, jobs et erreurs cohérents, consultation et Rich non régressifs.
- [x] Valider D05f.1 : carte stable, code même non intégré, titre, navigation, légendes et panneaux (P0021).
- [x] Valider D05f.2 : registre existant sans états inventés, flux observés sur la même carte (P0022).
- [x] Valider D05f.3 : activation à la source sans perte de fonctionnement normal, réglages et mesure sur périmètre observé (P0023 publié).
- [x] D05f.4a : P0025 publié — organisation du registre, modèle et trace observée sur ThinkPad ; Nicolas accepte la poursuite. Les scénarios détaillés de repli/reprise restent distincts des captures.
- [x] D05f.4b/D19a : P0026 publié — `master context` COMPLETED, deux MD versionnés, catalogue et module/job/subprocess visibles dans Rich (ThinkPad) ; tests isolés consignés au journal.
- [ ] D19c : reproduire les constats sur le contexte P0026, cadrer puis valider les corrections nécessaires (sélection/omissions, historique, cohérence, budgets et navigation/contextes hiérarchiques) ; préserver provenance et autonomie, aucune modification de règles sans accord.
- [ ] D18 complément : annulation autorisée d’un job par UUID, actif/en attente ; terminal unique, arrêt ciblé, autres exécutions et APP_CORE intactes.
- [ ] D23 : progression générique réelle, indéterminée si non mesurable, mise à jour bornée et projection cohérente CLI/Rich/Web/app_core ; trois modules réels.
- [ ] D05f.4c : `master diag`, même mécanisme web/CLI/app_core, trois fichiers, progression globale et annulation ciblée, restauration et erreurs explicites.
- [ ] Valider D08, D09b et D10 ; consolider les preuves D12. Toute exclusion du périmètre alpha-5 nécessite un report daté et accepté par Nicolas.
- [ ] Vérifier les contrats et la supervision validés, l'installation, les droits locaux, les artefacts et fichiers générés à publier.
- [ ] Contrôler les deux têtes `dev`, les documents communs et leurs liens, figer les archives de publication et renseigner les messages des tags signés croisés.

## 7. Point de reprise

21 décembre 2026 — P0026 publié/vérifié ; P0027 documentaire proposé. Prochain code : D19c MasterContext (diagnostic détaillé puis cadrage) → D18 annulation individuelle → D23 progression générique → D05f.4c coordinateur puis intégration → D08 → D09b → D10 ; D12 transversal. D22 purge à cadrer, rétention D18 et E0013 à arbitrer avant alpha-5. LLM après D20.

## 8. D05f.4 — découpage prévisionnel (21/12/2026)

- P0025 / .4a publié : ergonomie et lecture locale indépendante, aucune commande nouvelle.
- P0026 / .4b (D19a) publié : job générique context.build, deux MD par dépôt ; moteur autonome conservé.
- P0027 documentaire : décision du 21/12/2026, actualisation du carnet et ajout de D23. Priorité D19c MasterContext (analyse des anomalies et fractalisation à cadrer) ; puis quatre lots fonctionnels distincts, dans l’ordre : (a) D18 annulation individuelle, (b) D23 progression générique, (c) D05f.4c coordinateur unique supervisé sans slot module propre, (d) D05f.4c CLI/Rich/Web et validation complète. `master diag` / IHM / demande métier autorisée ; registre, inventaire, UML, traces, incidents, Benchmark, contextes et rapport compilé (2 MD + ZIP). Enregistrement temporairement ON, restauration du choix antérieur. [Contrat détaillé](../technique/masterihm/MASTERIHM_WEB.md#d05f4--diagnostic-général-et-contextes).
- P0028 et suivants : D19c en priorité, puis lots fonctionnels ci-dessus puis D08, D09b, D10 et autres selon analyse ; numéros attribués uniquement lors de la production. D22 ne déclenche aucune suppression et n’est pas ajouté aux critères alpha-5 sans arbitrage explicite. Pour chaque lot : analyse et périmètre, test ciblé et régression, publication signée Nicolas.

## Historique de l’ouverture du document

> ["
>
> 2026-12-18 — Nouvel emplacement du carnet général. Pendant le reclassement P0001-r2, le [carnet de supervision web](CARNET_ROUTE_SUPERVISION_WEB.md) demeure la référence détaillée des chantiers et de leurs validations jusqu’à D05d ; aucun état n’est révisé ici.
>
> Ordre de reprise convenu : terminer l’organisation et la reprise documentaire, puis D17 → D01 → D02 → D18 → D08 → D09 → D10. D12 reste transversal, sans clôture implicite. L’état détaillé des Dxx sera consolidé au prochain patch documentaire, avant les changements fonctionnels.
>
> "]


## Historique P0005 — état de reprise remplacé par P0006

> ["
> 2026-12-19 — Le carnet général reprend les D01 à D18 après le reclassement P0001 publié. Il devient la référence des états et priorités à compter de la publication de P0002. Aucun diagnostic fonctionnel n’est clos par cette consolidation. Les méthodes, règles détaillées et contexte IA restent à consolider avant de reprendre D17. Le [carnet de supervision web](CARNET_ROUTE_SUPERVISION_WEB.md) est conservé avec ses preuves et son journal historique jusqu'à D05d. Le [diagnostic alpha-4](../archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md) reste figé. Les identifiants D01 à D18 sont hérités de ces deux documents ; aucun diagnostic ni idée n'a été supprimé.
>
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0004 publiés, P0005 proposé |
>
> | Base MasterLib vérifiée | [0a359d644d1e0efc7e269681f224a0a2b52f592d](https://github.com/Poparnassus30/MasterLib/commit/0a359d644d1e0efc7e269681f224a0a2b52f592d) |
>
> | Base ReineRouge vérifiée | [6ee7af314593111345a6681217cafdf305a9a40a](https://github.com/Poparnassus30/reinerouge/commit/6ee7af314593111345a6681217cafdf305a9a40a) |
>
> | 0e | P0005 — contexte IA | Moteur autonome et point d’entrée IA proposés ; publier et valider la reprise avant D17. |
>
> - [ ] Valider P0005 et la reprise depuis un contexte IA généré.
>
> 19 décembre 2026 — D05d validé et les carnets précédents synchronisés. Dernières têtes vérifiées : `0a359d6` / `6ee7af3`. P0001 à P0004 sont publiés et vérifiés ; P0005 propose le moteur autonome et l’ajout de D19 au [listing](../analyse_code/INDEX_CHANTIERS.md). Après publication de P0005, générer et valider le contexte IA en reprise vierge ; seulement ensuite reprendre D17. Suivre [METHODE_PATCHING.md](../methodes/METHODE_PATCHING.md) pour chaque patch. Les résultats d'exécution de D17, les nouveaux SHA ou tout changement d'ordre doivent être consignés par modification ciblée et ajout au [journal](SUIVI_PATCHS.md).
> "]


## Historique P0006 — information remplacée

> ["
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0005 publiés, P0006 proposé |
>
> | Base MasterLib vérifiée | [47eeff7f0e1f0fa9bdcaf1ca5b95bdcf50705b0c](https://github.com/Poparnassus30/MasterLib/commit/47eeff7f0e1f0fa9bdcaf1ca5b95bdcf50705b0c) |
>
> | Base ReineRouge vérifiée | [26eae8d1c633359f687b63f8a0e37aac659a9f7f](https://github.com/Poparnassus30/reinerouge/commit/26eae8d1c633359f687b63f8a0e37aac659a9f7f) |
>
> | 0e | P0005 — contexte IA | Publié et vérifié ; validation de reprise vierge encore à réaliser. |
>
> | 0f | P0006 — protocole documentaire | Clarifier la navigation et la mise à jour des documents ; publication et essai de reprise avant D17. |
>
> | 1 | **D17** | Référence de charge reproductible, rapport des limites, décision sur les optimisations réellement nécessaires. |
>
> - [ ] Vérifier P0006 et valider la reprise depuis un contexte IA généré.
>
> 19 décembre 2026 — D05d validé. Dernières têtes vérifiées : `47eeff7` / `26eae8d`. P0001 à P0005 publiés et vérifiés ; P0006 formalise les règles de lecture/écriture et le bilan documentaire. Après publication de P0006, valider la reprise vierge avec le contexte généré ; ensuite D17. Aucun état Dxx ni ordre fonctionnel modifié. Consigner les résultats des mesures et les nouveaux SHA dans le [journal](SUIVI_PATCHS.md) selon la [méthode](../methodes/METHODE_PATCHING.md).
>
> | D09 | Ouvert | Définir le contrat générique de commandes et paramètres, validation/erreurs de manifestes et doublons ; conserver Pyreverse comme premier module réellement pris en charge. |
>
> | D17 | À mesurer — prochain travail | Mesurer ressources, latence, volumes, rétention, saturation et pertes sur des parcours réels ; établir la référence avant toute optimisation. |
>
> | 6 | D09 | Contrat générique documenté et tests de compatibilité, erreurs et Pyreverse ; ne pas activer les anciens modules implicitement. |
> "]

## Historique P0007 — texte remplacé par P0008

> ["
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0006 publiés, P0007 proposé |
>
> | Base MasterLib vérifiée | [e690b5a9c474785031b14a9a4c5d50571fa3e1b3](https://github.com/Poparnassus30/MasterLib/commit/e690b5a9c474785031b14a9a4c5d50571fa3e1b3) |
>
> | Base ReineRouge vérifiée | [e3a5ffba0129e92aceac2fad626f0a3b57931eb7](https://github.com/Poparnassus30/reinerouge/commit/e3a5ffba0129e92aceac2fad626f0a3b57931eb7) |
>
> | Chantier fonctionnel suivant | **D17 — mesures de charge et de performance, après consolidation documentaire** |
>
> | D09 | Ouvert | Définir le contrat générique de commandes et paramètres, validation/erreurs de manifestes et doublons ; conserver Pyreverse comme référence ; double exécution autonome/intégrée et admission Benchmark uniquement après validation du contrat. |
>
> | D17 | En cours — instrument proposé | Mesurer ressources, latence, volumes, rétention, saturation et pertes sur des parcours réels ; P0007 : collecteur autonome, puis campagne de référence avant optimisation. |
>
> | 1 | **D17** | P0007 propose le collecteur autonome Benchmark ; mesurer ensuite charge et limites avant décision. |
>
> | 6 | D09 | Contrat générique documenté et tests de compatibilité, erreurs et Pyreverse ; double mode, refuser les admissions non validées. |
>
> L'ordre D17 → D01 → D02 → D18 → D08 → D09 → D10 est celui convenu pour la reprise. D12 est une exigence transversale, pas une raison de refaire inutilement les tests déjà présents. Si le diagnostic révèle une dépendance bloquante (par exemple une validation de configuration nécessaire avant D08), documenter l'écart et décider avec Nicolas avant de modifier cet ordre.
>
> 19 décembre 2026 — D05d validé. Têtes vérifiées : `e690b5a` / `e3a5ffba`. P0001–P0006 publiés ; reprise inter-LLM validée. P0007 ouvre D17 avec un collecteur autonome Benchmark, sans activation runtime ; la campagne de référence et les seuils restent à réaliser. D09 intègre le double mode des modules. Conserver l’ordre fonctionnel convenu ; consigner mesures et publications dans le [journal](SUIVI_PATCHS.md).
> "]

## Historique antérieur à P0008-r2 (non actif)

> ["
> # Carnet de route commun — MasterLib / ReineRouge
>
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0007 publiés, P0008 proposé |
>
> 2026-12-19 — Ce carnet reste la référence des états D01–D19. Le [carnet de supervision](CARNET_ROUTE_SUPERVISION_WEB.md) conserve les preuves jusqu'à D05d ; le [diagnostic alpha-4](../archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md) reste figé. Aucun diagnostic ou idée supprimé.
>
> | D09 | Ouvert, subdivisé | D09a : découverte/aide/commande manuelle génériques depuis manifeste, autonomie et compatibilité Pyreverse, admission Benchmark. D09b : déclenchements automatiques autorisés/politiques après D08 ; voir fiche MasterModule. |
>
> | D16 | Ouvert, différé | Distinguer `src/app.py` actif du prototype historique ; définir ensuite les contrats métier et l'instrumentation des traitements. L'app actuelle répond encore `not_implemented` aux requêtes métier. |
>
> | D19 | Ouvert, différé après D09 | Intégrer le moteur autonome AIContext en job MasterModule sur le contrat générique validé ; déterminer ensuite si un gestionnaire ou service continu est nécessaire. |
>
> | 0g | P0007/P0008 | Instrument D17 autonome publié ; P0008 formalise le contrat et le réordonnancement. |
>
> | 0h | **D09a** | Contrat déclaratif générique, trois modes distingués, aide et commande manuelle découvertes automatiquement ; tests avant admission Benchmark. |
>
> 19 décembre 2026 — D05d validé ; P0001–P0007 publiés, reprise inter-LLM et Benchmark autonome validés. Têtes vérifiées : `ed3c413` / `6564868`. P0008 documentaire fixe les exigences D09a/b, pas leur implémentation ; ensuite D09a, puis campagne D17. Les mesures de référence et seuils restent ouverts. Consigner preuves dans le [journal](SUIVI_PATCHS.md).
> "]

## Historique avant P0009 (non actif)

> ["
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0007 publiés, P0008-r2 proposé |
>
> | Base MasterLib vérifiée | [ed3c413efe73b32f70a7e18753591423773b81f9](https://github.com/Poparnassus30/MasterLib/commit/ed3c413efe73b32f70a7e18753591423773b81f9) |
>
> | Base ReineRouge vérifiée | [65648681c58a2b6e6fa1c99ef5cf9637000c03fc](https://github.com/Poparnassus30/reinerouge/commit/65648681c58a2b6e6fa1c99ef5cf9637000c03fc) |
>
> | Chantier fonctionnel suivant | **D09a — contrat générique et commandes manuelles**, prérequis de l'intégration Benchmark ; D17 reste ouvert. |
>
> | D09 | Ouvert, subdivisé | D09a : découverte/aide/manuel et soumission programmatique génériques ; autonomie, compatibilité Pyreverse et admission Benchmark. D09b : déclenchements automatiques autorisés après D08. |
>
> | 0g | P0007/P0008-r2 | Instrument D17 autonome publié ; séparation documentaire et contrat app_core/modules. |
>
> | 0h | **D09a** | Contrat déclaratif générique, autonomie, aide/manuel et interface programmatique, tests avant admission Benchmark. |
>
> 19 décembre 2026 — D05d validé ; P0001–P0007 publiés. P0008-r2 documentaire fixe la frontière des dépôts, le contrat app_core et D09a/b. Ensuite D09a, puis campagne D17. Les mesures de référence et seuils restent ouverts. [Journal MasterLib](SUIVI_PATCHS.md).
> "]

## Historique avant P0010 (non actif)

> ["
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0008-r2 publiés ; P0009 proposé |
>
> | Base MasterLib vérifiée | [f0d537b085f205d1342f8c1b6a1fe12b1efe2146](https://github.com/Poparnassus30/MasterLib/commit/f0d537b085f205d1342f8c1b6a1fe12b1efe2146) |
>
> | Chantier fonctionnel suivant | **D09a / P0009** : socle déclaratif et Pyreverse ; valider sur ThinkPad puis intégrer Benchmark dans un patch distinct. |
>
> | D09 | En cours — P0009 proposé | D09a : catalogue/manuel/programmatique génériques et Pyreverse testés isolément ; validation terrain puis admission Benchmark. D09b : déclenchements automatiques après D08. |
>
> | D17 | En cours — instrument autonome validé | P0007 publié et essai ThinkPad réussi. Campagne de référence, trace, charge/jobs, durée de mesure à clarifier ; reprendre après D09a sans optimisation préalable. |
>
> | 0h | **D09a** | P0009 : contrat générique et Pyreverse ; après validation terrain, patch d’admission Benchmark. |
>
> - [ ] Valider D09a (catalogue, aide et commande manuelle génériques) avant la campagne D17.
>
> 19 décembre 2026 — P0008-r2 publié et vérifié. P0009 propose D09a (catalogue/CLI/admission génériques, Pyreverse autonome et intégré). Benchmark reste autonome jusqu’au patch suivant ; D17 attend la campagne. E0008 : lecture UML web en échec déjà sur la base, à diagnostiquer/corriger séparément.
> "]

## Historique avant P0011 (non actif)

> ["
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0009 publiés ; P0010 proposé |
>
> | Base MasterLib vérifiée | [bcbe6e8c22e18ef5551b70e2bf5178ecb1139f9f](https://github.com/Poparnassus30/MasterLib/commit/bcbe6e8c22e18ef5551b70e2bf5178ecb1139f9f) |
>
> | Chantier fonctionnel suivant | **D17 / P0010** : admission Benchmark via D09a, valider sur ThinkPad puis campagne de référence. |
>
> | D09 | D09a socle validé et publié ; Benchmark P0010 à valider | P0009 : Pyreverse autonome et manuel ThinkPad, programmatique testé isolément. P0010 : second module réel sans retouche centrale. D09b : déclenchements automatiques après D08. |
>
> | D17 | En cours — instrument autonome validé, admission P0010 proposée | P0007 publié ; P0010 ajoute le mode intégré, à valider sur ThinkPad. Puis campagne de référence, trace, charge/jobs et durée de mesure ; aucune optimisation préalable. |
>
> | 0h | **D09a** | P0009 publié et vérifié ; P0010 applique le contrat à Benchmark sans changement central. |
>
> - [ ] Valider le second module réel Benchmark, P0010, avant la campagne D17.
>
> 19 décembre 2026 — P0009 publié et vérifié, tests Pyreverse ThinkPad réussis. P0010 propose Benchmark intégré en job et conserve le mode autonome ; terrain à valider. D17 : préparer ensuite la campagne sur instance dédiée, en privilégiant la mesure externe pour le repos pur. E0008 reste à traiter séparément ; D09b après D08.
> "]


## Historique avant P0012 (non actif)

> ["
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0010 publiés ; P0011 proposé |
> | Base MasterLib vérifiée | [3952eb09910732663601140d26f041a835c184fa](https://github.com/Poparnassus30/MasterLib/commit/3952eb09910732663601140d26f041a835c184fa) |
> | Chantier fonctionnel suivant | **D17** : campagne de référence après P0010 validé ; P0011 améliore uniquement la présentation de l’aide. |
> | D09 | D09a validé et publié | Pyreverse (P0009) et Benchmark (P0010) autonomes/manuels sur ThinkPad ; programmatique testé isolément. P0011 : tableau CLI à valider visuellement. D09b : déclenchements automatiques après D08. |
> | D17 | En cours — instrument autonome et intégré validé | P0010 publié. Campagne de référence, trace, charge/jobs et durée de mesure ; aucune optimisation préalable. |
> | 0h | **D09a** | P0009 et P0010 publiés et vérifiés ; deux modules réels. P0011 : présentation du catalogue uniquement. |
> | 1 | D17 | Campagne de référence reproductible et décision sur les optimisations après D09a. |
> - [ ] Mesurer D17 et décider du périmètre de ses éventuels correctifs.
> 19 décembre 2026 — P0010 publié et vérifié ; modes autonome et manuel Benchmark validés ThinkPad, copie identique, arrêt propre de l’instance de test. P0011 rend le catalogue CLI lisible, sans modifier le pilotage. Prochain chantier de fond : campagne D17 sur instance dédiée, mesure externe pour le repos pur. E0008 reste ouvert, D09b après D08.
> "]

## Historique avant P0013 — planification remplacée (non actif)

> ["
> | Référence | Valeur |
> | --- | --- |
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0011 publiés ; P0012 documentaire proposé |
> | Publication de départ | `v0.1.0-alpha-4` (archive figée) |
> | Cible en discussion | `v0.1.0-alpha-5` ; périmètre à confirmer après les essais |
> | Base MasterLib vérifiée | [7b5f2b0c1f2fae6ea10d9050006042c2791fcdec](https://github.com/Poparnassus30/MasterLib/commit/7b5f2b0c1f2fae6ea10d9050006042c2791fcdec) |
> | Référence ReineRouge (intégration historique) | [43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df](https://github.com/Poparnassus30/reinerouge/commit/43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df) |
> | Chantier fonctionnel suivant | **D17** : référence nominale mesurée ; corriger E0009 et décider des compléments avant D01. |
> | Méthode et preuves | [Méthode](../methodes/METHODE_PATCHING.md) · [Analyse du code](../analyse_code/ANALYSE_CODE.md) · [Suivi des patchs](SUIVI_PATCHS.md) |
>
> ## 2. État de référence — D01 à D19
>
> Les statuts et preuves historiques sont repris du carnet de supervision et de la revue du 18 décembre 2026. « Validé » ne signifie que le périmètre indiqué ; les scénarios encore ouverts restent visibles.
>
> | Point | État actuel | Reste à faire / critère de validation |
> | --- | --- | --- |
> | D01 | Partiel — arrêt normal validé | Tester arrêt avec job actif, dépassements des délais et nettoyage réel ; état terminal exact du noyau, des threads et des enfants. Base code `5ad687f`. |
> | D02 | Partiel — fonctionnement normal validé | Provoquer la perte d'un worker sur instance isolée et vérifier la reprise sans double génération ; distinguer simulations historiques et panne réelle. Base `a656dd9`. |
> | D03 | Validé sur trace locale | Conserver causalité, étapes de traitement, signalement des pertes et limites de lecture. ReineRouge reste non instrumentée pour le traitement métier. Base `580622a`. Coût à mesurer en D17. |
> | D04 | Validé en local ; distant différé | Préserver droits locaux, refus, isolation des profils et corrélation (`29c965f`). L'authentification distante, le transport chiffré, l'identité des nœuds et le filtrage nécessitent un lot dédié. |
> | D05 | D05a à D05d validés visuellement et publiés | Serveur local `94c0e6f`, registre `7a3aca0`, UML `cd5a235`, trace `39f7408`. Conserver Rich. Mesurer D17 ; les améliorations futures ne font pas partie de cette validation. |
> | D06 | Validé sur le parcours observé | Projection du job, modes, identifiants, provenance d'origine et artefacts filtrés ; UUID commun au job et à son processus (`7f4e34e`). Retester lors d'un changement du modèle ou du runtime. |
> | D07 | Validé sur la reconnexion locale | Générations, révisions stables, reprise sur rupture/saut et métriques séparées (`3fc5885`). Aucun rejeu durable garanti. |
> | D08 | Ouvert | Définir et appliquer AUTO/MANUAL/OFF aux services éligibles, refus, transitions et sort des jobs actifs. Ne pas confondre modes de service et exécution job/service ; politique distribuée séparée. |
> | D09 | D09a validé et publié | Pyreverse (P0009) et Benchmark (P0010) autonomes/manuels sur ThinkPad ; programmatique testé isolément. P0011 : tableau CLI validé visuellement par Nicolas et publié. D09b : déclenchements automatiques après D08. |
> | D10 | Ouvert | Relire et valider dans un nouvel objet de configuration, appliquer/remplacer la dernière version valide de façon cohérente ; tester ajout, suppression, erreur et correction. |
> | D11 | Correctif publié, essai isolé réussi | Ressources du paquet, roue installée hors dépôt, démarrage et job full validés historiquement (`28f6efd`). Vérifier lors de changements d'emballage ; dépendances de modules historiques à examiner lors de leur activation. |
> | D12 | Partiel — transversal | Intégration reproductible des pannes, reconnexions, droits, annulation et charge ; capitaliser les tests D17/D01/D02/D18. La revue a recensé 55 tests, 52 exécutés et réussis, trois non exécutés faute de Pylint. |
> | D13 | Ouvert, différé | Observation ciblée d'instances et liens vivants, identifiants, durée de vie et représentation explicite de l'inconnu. Ne pas faire passer un DOT statique pour une vue runtime. |
> | D14 | Job full publié vérifié | Manifeste v2, deux sources, empreintes, état Git et versions (`310e8bb`). Provenance historique des sources modifiées au moment du job ; retester lors de changements Pyreverse. |
> | D15 | Exclusions publiées, job validé | Les fichiers générés ciblés ne sont plus suivis dans ReineRouge (`ceb321d`, carnet MasterLib `96af7d5`). Les anciennes données restent dans Git ; examiner les données sensibles, sauvegarder l'identité par nœud avant changement de clone. Aucune purge automatique décidée. |
> | D16 | Renvoi — métier ReineRouge | Propriétaire : [carnet ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/dev/docs/suivi/CARNET_ROUTE.md). MasterLib préserve les interfaces et traces du socle. |
> | D17 | Partiel — référence nominale mesurée | D17.1–D17.7b : 1000 relevés, 5 jobs COMPLETED, 240/240 HTTP. [preuves D17](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026). E0009 ouvert ; trace/registre, multi-navigateurs, saturation et suivi long à compléter ou reporter explicitement. Aucun correctif runtime justifié à ce stade. |
> | D18 | Partiel — consultation et fin normale validées | Tester arrêt/annulation en cours et course avec fin de job, état terminal et libération des ressources ; consultation sur registre de l'instance active (`adaf433`). |
> | D19 | Ouvert, différé après D09 | Intégrer AIContext en job ; définir récupération programmatique du contexte app_core selon version et droits. Gestionnaire/service seulement si besoin établi. |
>
> Pour le détail des commits, preuves déjà transmises, exceptions, parcours, limites et idées historiques, consulter le [carnet de supervision](CARNET_ROUTE_SUPERVISION_WEB.md#journal-des-commits) et son [diagnostic initial](../archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md#4-diagnostic-et-points-à-valider). Le [suivi des patchs](SUIVI_PATCHS.md) enregistre les changements depuis P0001 ; le [registre des erreurs](../analyse_erreur/ANALYSE_ERREUR.md) distingue les anomalies observées des risques, et le [suivi des versions](SUIVI_VERSIONS.md) recense les tags vérifiés.
>
> ## 3. Ordre de travail retenu pour la reprise
>
> | Ordre | Chantier | Résultat attendu avant de passer au suivant |
> | --- | --- | --- |
> | 0a | P0001 — organisation | Publié et vérifié dans les deux dépôts ; documents historiques préservés. |
> | 0b | P0002 — consolidation | Publié et vérifié : état des Dxx, erreurs, analyse, journal et tags. |
> | 0c | P0003 — méthodes | Publié et vérifié : consolidation des règles et méthodes. |
> | 0d | P0004 — architecture | Publié et vérifié : cartographie et index technique D01–D18. |
> | 0e | P0005 — contexte IA | Publié et vérifié ; reprise inter-LLM validée avec Gemini. |
> | 0f | P0006 — protocole documentaire | Publié et vérifié ; reprise vierge sur contexte D17 réussie. |
> | 0g | P0007/P0008-r2 | Instrument D17 autonome, séparation documentaire et contrat app_core/modules publiés et vérifiés. |
> | 0h | **D09a** | P0009–P0011 publiés et vérifiés ; deux modules réels et catalogue CLI validé sur ThinkPad. |
> | 1 | D17 | Campagne nominale consignée par P0012 ; E0009 et compléments à arbitrer avant D01. Ne pas traiter une hausse RSS comme une fuite démontrée. |
> | 2 | D01 | Arrêt dégradé et registre terminal vérifiés avec un job actif, sans processus orphelin et avec délais constatés. |
> | 3 | D02 | Panne réelle d'un worker ServiceIhm et reprise vérifiées ; absence de duplication ou état trompeur. |
> | 4 | D18 | Annulation pendant un job et course avec fin normale ; résultat/état terminal cohérent et ressources libérées. |
> | Transversal | D12 | Ajouter les essais d'intégration pendant D17/D01/D02/D18, consolider les preuves avant D08. |
> | 5 | D08 | Politique de services AUTO/MANUAL/OFF explicitement définie et validée localement. |
> | 6 | D09b | Déclenchement automatique autorisé ; politique et états, pas de démarrage implicite ; D09 clos seulement après a et b. |
> | 7 | D10 | Rechargement de configuration transactionnel et fiable, état précédent conservé en cas d'erreur, changement et retrait de clés vérifiés. |
> | Différé | D19 | Intégration du générateur AIContext en job MasterModule après validation de D09 ; à planifier sans modifier l’ordre actuel. |
>
> 2026-12-19 — Nicolas accepte de cadrer D09a en amont : D09a → D17 → D01 → D02 → D18 → D08 → D09b → D10. D12 reste transversal, D19 après D09 complet. D09a/b sont des sous-lots de D09 ; générer le contexte avec `--diagnostic D09`. Aucun autre déplacement sans accord.
>
>
> - Améliorer la supervision web, notamment « Actualiser UML » depuis la page : conserver la consultation des rapports antérieurs, afficher le périmètre de l'analyse, soumettre un job explicitement autorisé via MasterService, empêcher les doublons, afficher état et erreurs, et charger les nouveaux DOT. Aucun droit de commande web n'est encore défini ; voir l'[idée détaillée du carnet précédent](CARNET_ROUTE_SUPERVISION_WEB.md#actualiser-le-graphe-uml-depuis-la-page). Évaluer le coût avec D17.
>
> - [ ] Confirmer le périmètre exact de l'alpha suivante, notamment D08 à D10 et les reports.
>
> 19 décembre 2026 — P0011 publié/vérifié. P0012 proposé : référence nominale D17.1–7b mesurée ; E0009 ouvert, progression CLI à cadrer, compléments à arbitrer avant D01. E0008 reste ouvert, D09b après D08.
> "]

## Historique avant P0014 (non actif)

> ["
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0012 publiés et vérifiés ; P0013 documentaire proposé |
>
> | Base MasterLib vérifiée | [54bf71fb92c5b7a14436de9f238a4d8a710e91a7](https://github.com/Poparnassus30/MasterLib/commit/54bf71fb92c5b7a14436de9f238a4d8a710e91a7) |
>
> | Chantier fonctionnel suivant | **E0009 / D17** : correctif de mesure Benchmark, puis arbitrage des compléments D17. Voir ordre §2–3. |
>
> | 1 | E0009 | Comptage du registre par Benchmark | Ouvert — à corriger | alpha-5 | Web opérationnel / socle stable | Lire snapshot.registry ; vérifier sur réponse réelle et par tests. |
>
> - **Prochain patch fonctionnel : E0009 / D17.** Terminer ou arbitrer explicitement les compléments de mesure D17 ; aucune fuite ou optimisation non démontrée.
>
> [Mesures et preuves](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026) : référence nominale acquise. E0009 à corriger dans Benchmark et progression CLI à cadrer séparément. Vérifier trace/registre, multi-navigateurs, saturation/rétention, durée longue ; pas d'optimisation runtime sans preuve. Arbitrage Nicolas avant D01 ; E0008 indépendant.
>
> 19 décembre 2026 — P0012 publié/vérifié. P0013 documentaire proposé : tableau par tag et horizon D20 avant LLM ; aucun changement fonctionnel. Reprendre E0009 / D17, puis la séquence alpha-5 du §3 ; E0008 et D05e ouverts. Les étapes alpha-6/7 sont prévisionnelles.
> "]

## Historique avant P0015 (non actif)

> ["
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0013 publiés et vérifiés ; P0014 proposé |
>
> | Base MasterLib vérifiée | [60437a081d3c0a7c14b99311d63ea8e242e261dd](https://github.com/Poparnassus30/MasterLib/commit/60437a081d3c0a7c14b99311d63ea8e242e261dd) |
>
> | Chantier fonctionnel suivant | **E0009 / D17** : validation terrain de P0014, puis compléments D17 à mesurer/arbitrer. Voir ordre §2–3. |
>
> | 1 | E0009 | Comptage du registre par Benchmark | P0014 testé isolément — validation Nicolas attendue | alpha-5 | Web opérationnel / socle stable | Sonde HTTP réelle : cardinalité exacte de snapshot.registry.entries, absence distincte de 0 ; essai ThinkPad et publication. |
>
> | 2 | D17 | Campagne de performance | Partiel — référence nominale mesurée | alpha-5 | Web opérationnel / socle stable | 1000 relevés, 5 jobs COMPLETED, 240/240 HTTP. [Preuves](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026). Trace/registre, multi-navigateurs, saturation, durée longue à compléter/arbitrer. |
>
> - **P0014 / E0009 : valider sur le terrain et publier.** Terminer ou arbitrer explicitement les compléments de mesure D17 ; aucune fuite ou optimisation non démontrée.
>
> [Mesures et preuves](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026) : référence nominale acquise. P0014 corrige E0009 dans Benchmark sur copie isolée ; validation terrain attendue. Progression CLI à cadrer séparément. Vérifier trace/registre, multi-navigateurs, saturation/rétention, durée longue ; pas d'optimisation runtime sans preuve. Arbitrage Nicolas avant D01 ; E0008 indépendant.
>
> - [ ] Corriger E0009 et réaliser ou accepter explicitement les limites des compléments D17 ; décider du périmètre des correctifs après mesures.
>
> 19 décembre 2026 — P0013 publié/vérifié, planification alpha-5 inchangée. P0014 proposé et testé isolément : E0009 à valider sur ThinkPad et publier, puis compléter/arbitrer D17 avant E0008 et les autres chantiers alpha-5. Les étapes alpha-6/7 restent prévisionnelles.
>
> - Ordre de référence proposé pour alpha-5 : E0009 → D17 (compléments) → E0008 → D01 → D02 → D18 → D05e → D08 → D09b → D10. D12 transversal. D05e après D18 pour disposer d'un cycle de vie fiable avant d'exposer une nouvelle action ; ce placement précis est à confirmer avant l'implémentation. D09a et D05a–d acquis ; ne pas les refaire.
>
> ## 4. D17 — cadrage proposé, avant tout patch de performance
>
> ### Phase de mesure
>
> - Préparer un outil de benchmark hors runtime de production et une instance temporaire dédiée, avec le vrai Kernel, broker, ServiceIhm et `app_core`. Utiliser les profils de sécurité existants ; aucune simulation des composants mesurés. Relever la version du code, Python, dépendances, OS, CPU, RAM et paramètres.
> - Comparer une phase au repos, Rich actif, IHM web visible avec trace désactivée, trace activée, puis plusieurs clients. Distinguer l'effet des lectures HTTP de celui du rendu réel dans un navigateur. Les onglets masqués suspendent les demandes de trace ; ne pas assimiler des clients HTTP à des navigateurs.
> - Exécuter un vrai job Pyreverse full et des jobs successifs, enregistrer les résultats et les états terminaux, puis tester une charge contrôlée jusqu'aux limites de rétention ou de traitement. Conserver le cas nominal séparé des essais de saturation.
> - Mesurer la CPU/RAM et le nombre de processus/threads, le temps de requête (dont médiane et percentiles adaptés), les octets et fréquences de snapshots/trace, les pertes/écarts de séquence, les réponses HTTP, la progression des jobs, la taille/évolution du registre et les temps de retour au repos. Mesurer les descendants du runtime Pyreverse et Graphviz, pas seulement les processus enregistrés. La trace désactivée dans l'IHM n'éteint pas le journal du broker.
> - Comparer les résultats à environnement constant ; ne pas imposer de seuil ou prétendre mesurer un coût isolé sans protocole adapté. Indiquer les tests non réalisables, notamment si Pylint, Graphviz ou un navigateur manquent. Ne publier ni jetons, ni traces brutes sensibles, ni données d'instance.
>
> ### Décision après mesure
>
> Évaluer les points de pression relevés dans [ANALYSE_CODE.md](../analyse_code/ANALYSE_CODE.md). Définir les objectifs et seuils acceptés avec Nicolas, puis isoler les éventuels correctifs D17 (files, rétention, sérialisation, HTTP, latence) dans des patchs ciblés. Ne pas modifier simultanément le scheduler, les droits ou les schémas de messages pour « optimiser » sans preuve. Rejouer le même protocole après chaque optimisation retenue. Un résultat acceptable peut conduire à ne pas modifier le runtime.
>
> ### 2026-12-19 — Référence terrain P0012
>
> [Mesures et preuves](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026) : référence nominale acquise. P0014 corrige E0009 dans Benchmark sur copie isolée ; validation terrain attendue. Progression CLI à cadrer séparément. Vérifier trace/registre, multi-navigateurs, saturation/rétention, durée longue ; pas d'optimisation runtime sans preuve. Arbitrage Nicolas avant D01 ; E0008 indépendant.
> "]


## Historique avant P0016

> ["
>
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0014 publiés et vérifiés ; P0015-r2 documentaire proposé |
>
> | Base MasterLib vérifiée | [b13bd6ac0a6dc6547fc1052142351009ae89bcf8](https://github.com/Poparnassus30/MasterLib/commit/b13bd6ac0a6dc6547fc1052142351009ae89bcf8) |
>
> | Chantier fonctionnel suivant | **E0008 — lecteur UML web**, après validation/publication documentaire P0015 et acceptation des limites D17 ; voir §2–4 et §7. |
>
> | 2 | D17 | Campagne de performance | Validé sur le périmètre mesuré ; clôture du lot proposée avec limites explicites | alpha-5 | Web opérationnel / socle stable | D17.1–D17.12 : référence nominale, jobs, registre, trace bornée, 3 IHM avec trace, endurance 10 min, boîte IPC pleine et reprise. [Preuves et limites](../technique/mastermodule/benchmark/BENCHMARK.md#p0015--compléments-terrain-d178-à-d1712). Pas de correctif runtime justifié ; arbitrage Nicolas au P0015. |
>
> | 3 | E0008 | Anomalie de lecture UML | Ouvert — à corriger | alpha-5 | Web opérationnel / socle stable | Corriger lecteur DOT ; contrôler vrai job full et non-régression UML. |
>
> | 7 | D05e | Actualiser l’UML depuis l’IHM web | À réaliser — contrat à valider | alpha-5 | Web opérationnel / socle stable | Bouton : soumission autorisée via MasterService/Bus/Kernel, périmètre serveur, anti-doublon, état/erreur, ancien graphe conservé. Lecture seule par défaut ; pas de pilotage général. |
>
> - **P0015 : consolider D17, accepter ses limites puis publier. Prochain correctif fonctionnel : E0008.** E0009 est déjà validé et publié ; ne pas le reprendre. Aucun correctif de performance justifié sur les mesures actuelles.
>
> - Ordre de référence proposé pour alpha-5 : E0009 (acquis) → D17 (mesures acquises, limites à accepter) → E0008 → D01 → D02 → D18 → D05e → D08 → D09b → D10. D12 transversal. D05e après D18 pour disposer d'un cycle de vie fiable avant d'exposer une nouvelle action ; ce placement précis est à confirmer avant l'implémentation. D09a et D05a–d acquis ; ne pas les refaire.
>
> 2026-12-19 — E0009 corrigé/validé, P0014 publié ; [D17.1–12, procédures, mesures et limites](../technique/mastermodule/benchmark/BENCHMARK.md). Le lot mesuré est terminé : registre, Pyreverse full, observation Rich/web, trace bornée, trois IHM, endurance 10 min, boîte IPC indépendante pleine et reprise. Aucun correctif runtime justifié. Clôture à accepter par Nicolas, sans SLO ni garantie d'absence de fuite. La rétention du registre et des artefacts sera cadrée avec D18 ; conserver provenance et états terminaux. Charge métier maximale, endurance multi-jours, coût isolé navigateur/journal et saturation des files non bornées non mesurés. Progression CLI à cadrer séparément.
>
> - D05e relève désormais du tableau §2 (alpha-5) ; le cadrage historique reste accessible. Aucun nouveau droit web n’est implémenté par P0013.
>
> - [ ] Accepter explicitement les limites D17 et la clôture du lot sans correctif runtime (validation P0015) ; les scénarios non couverts restent identifiés.
>
> - [ ] Corriger E0008 et valider D05e : UML actualisable, accès restreint, jobs et erreurs cohérents, consultation et Rich non régressifs.
>
> 19 décembre 2026 — P0014 publié/vérifié et E0009 validé ; compléments D17.8–D17.12 documentés dans P0015. Prochaine action : validation de la consolidation et acceptation des limites D17 par Nicolas, puis E0008 (lecteur DOT, sans affaiblir les protections). D01 → D02 → D18 → D05e → D08 → D09b → D10 ; D12 transversal. Alpha-5 inchangé, alpha-6/7 prévisionnels.
>
> "]

> ["
>
> | 12 | LLM générique (ID à définir) | Premier moteur LLM testable | Proposé — après D20 | alpha-7 (prévision) | Premier LLM avec mémoire | Moteur générique ; autonomie/manuel/programmatique si job ; supervision et droits. Modèle/runtime à décider après D20. |
>
> "]

## Historique avant P0017

> ["
>
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0015-r2 publiés ; P0016 proposé |
>
> | Base MasterLib vérifiée | [8d763a5ec61caeb2b25bb45437fac694e17a1524](https://github.com/Poparnassus30/MasterLib/commit/8d763a5ec61caeb2b25bb45437fac694e17a1524) |
>
> | Chantier fonctionnel suivant | **E0008 / P0016** — validation terrain du lecteur UML ; ensuite D01. |
>
> | 3 | E0008 | Anomalie de lecture UML | P0016 proposé — validation terrain attendue | alpha-5 | Web opérationnel / socle stable | DOT réel et tests ciblés sur copie isolée ; contrôler job full ThinkPad. |
>
> | 4 | D01 | Arrêt et nettoyage | Partiel — arrêt normal validé | alpha-5 | Web opérationnel / socle stable | Arrêt avec job actif, délais, threads/enfants, zéro orphelin et registre terminal exact. |
>
> | 6 | D18 | Cycle de vie des jobs | Partiel — consultation et fin normale validées | alpha-5 | Web opérationnel / socle stable | Annulation et course avec fin normale ; état terminal, artefacts et ressources. |
>
> - **P0016 / E0008 : valider sur ThinkPad puis publier.** E0009 et lot mesuré D17 acquis ; aucune optimisation runtime justifiée.
>
> - [ ] Corriger E0008 et valider D05e : UML actualisable, accès restreint, jobs et erreurs cohérents, consultation et Rich non régressifs.
>
> 20 décembre 2026 — P0015-r2 publié/vérifié. P0016 corrige E0008 sur copie isolée ; validation terrain UML puis publication signée. D01 → D02 → D18 → D05e → D05f (proposé) → D08 → D09b → D10 ; D12 transversal. LLM différé après D20.
>
> "]

## Historique avant P0018

> ["
>
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0016 publiés ; P0017 proposé |
>
> | Base MasterLib vérifiée | [f2fdfe7c098aae99309675fc83206bcc46c80093](https://github.com/Poparnassus30/MasterLib/commit/f2fdfe7c098aae99309675fc83206bcc46c80093) |
>
> | Chantier fonctionnel suivant | **D01 / P0017** — validation terrain de l’arrêt dégradé ; ensuite D02. |
>
> | 4 | D01 | Arrêt et nettoyage | P0017 proposé, essais isolés réussis | alpha-5 | Web opérationnel / socle stable | Job actif, SIGKILL, processus suivis et registre final ; E0010 corrigé isolément ; [preuves](../technique/masterkernel/MASTERKERNEL.md#d01--arrêt-dégradé). |
>
> | 5 | D02 | Reprise sur incident | Partiel — fonctionnement normal validé | alpha-5 | Web opérationnel / socle stable | Panne réelle du worker ServiceIhm et reprise sans double génération ni état trompeur. |
>
> - **P0017 / D01 : valider sur ThinkPad puis publier.** E0008 et E0009 validés, D17 mesuré ; D02 ensuite.
>
> 20 décembre 2026 — P0016 publié/vérifié. P0017 corrige E0010 et teste D01 sur copie isolée ; validation terrain attendue. Puis D02 → D18 (E0011) → D05e → D05f (proposé) → D08 → D09b → D10 ; D12 transversal. LLM après D20.
>
> "]

## Historique avant P0019

> ["
>
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0017 publiés ; P0018 proposé |
>
> | Base MasterLib vérifiée | [2bc23ecff5f1a98682e68634c30ee84b54b35d17](https://github.com/Poparnassus30/MasterLib/commit/2bc23ecff5f1a98682e68634c30ee84b54b35d17) |
>
> | Chantier fonctionnel suivant | **D02 / P0018** — validation terrain de la reprise du worker ; ensuite D18. E0013 à arbitrer avant alpha-5. |
>
> | 5 | D02 | Reprise sur incident | P0018 proposé, essais réels isolés réussis | alpha-5 | Web opérationnel / socle stable | Worker métriques perdu, génération renouvelée, maximum 3 actifs observés, E0012 corrigé ; validation ThinkPad. |
>
> | 6 | D18 | Cycle de vie des jobs | Partiel — consultation et fin normale validées | alpha-5 | Web opérationnel / socle stable | Annulation/fin concurrente, état et artefacts ; E0011 : résultat client perdu lors de l’arrêt global malgré registre cancelled. |
>
> - **P0018 / D02 : valider sur ThinkPad puis publier.** D01 validé sur périmètre mesuré ; E0013 (endpoint résiduel) à arbitrer avant alpha-5 ; D18 ensuite.
>
> 20 décembre 2026 — P0017 publié/vérifié. P0018 corrige E0012 et teste D02 ; validation terrain attendue. Puis D18 (E0011) → D05e → D05f (proposé) → D08 → D09b → D10 ; D12 transversal. E0013 à arbitrer avant tag. LLM après D20.
>
> "]

## Historique avant P0020

> ["
>
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0018 publiés ; P0019 proposé |
>
> | Base MasterLib vérifiée | [bfca6f4060bb268fd2c17efa9ebea29471105925](https://github.com/Poparnassus30/MasterLib/commit/bfca6f4060bb268fd2c17efa9ebea29471105925) |
>
> | Chantier fonctionnel suivant | **D18 / P0019** — validation terrain de l'annulation et du résultat terminal ; ensuite D05e. Rétention D18 et E0013 à arbitrer avant alpha-5. |
>
> | 6 | D18 | Cycle de vie des jobs | P0019 proposé — annulation/fin concurrente et notification en arrêt local testées isolément | alpha-5 | Web opérationnel / socle stable | E0011 : résultat CANCELLED reçu pour job actif et en attente ; COMPLETED et artefacts conservés. Terrain attendu ; politique de rétention à cadrer, pas de garantie durable (D21). |
>
> | 7 | D05e | Actualiser l’UML depuis l’IHM web | À réaliser — contrat à valider | alpha-5 | Web opérationnel / socle stable | Bouton : soumission autorisée via MasterService/Bus/Kernel, périmètre serveur, anti-doublon, état/erreur, ancien graphe conservé. Lecture seule par défaut ; pas de pilotage général. |
>
> - **P0019 / D18 : valider sur ThinkPad puis publier.** D01/D02 validés sur périmètre mesuré ; E0013 ouvert et rétention des états/artefacts à arbitrer avant alpha-5 ; D05e ensuite.
>
> 20 décembre 2026 — P0018 publié/vérifié. P0019 corrige E0011 et teste D18 ; validation terrain attendue. Puis D05e → D05f (proposé) → D08 → D09b → D10 ; D12 transversal. Rétention D18 et E0013 à arbitrer avant tag. LLM après D20.
>
> - D04 distant, D13 (instrumentation ciblée), D16 (contrats métier/instrumentation de l'app) : planification séparée avec leurs limites initiales.
>
> "]

## Historique avant P0021

> ["
>
> | Ouverture du carnet général | 19 décembre 2026 — P0001 à P0019 publiés ; P0020 proposé |
>
> | Base MasterLib vérifiée | [f54b0a73110c6cbae6ead5e9a9ca4c772b0b5dae](https://github.com/Poparnassus30/MasterLib/commit/f54b0a73110c6cbae6ead5e9a9ca4c772b0b5dae) |
>
> | Chantier fonctionnel suivant | **D05e / P0020** — valider Actualiser UML ; ensuite D05f. Rétention D18 et E0013 à arbitrer avant alpha-5. |
>
> | 7 | D05e | Actualiser l’UML depuis l’IHM web | Contrat validé ; P0020 proposé | alpha-5 | Web opérationnel / socle stable | `master web` unique, action `uml.refresh` bornée, job full supervisé, anti-doublon, état réel, conservation du graphe ; validation terrain/visuelle attendue. |
>
> | 7 | D05e | Actualiser l’UML depuis l’IHM web | Validé terrain ; P0020 publié | alpha-5 | Web opérationnel / socle stable | `master web` unique, action `uml.refresh` bornée, job full supervisé, anti-doublon, état réel, conservation du graphe ; validation terrain/visuelle attendue. |
>
> | 7b | D05f | Modélisation de l’application | Proposé le 20/12 — après UML | alpha-5 (proposition) | Carte du programme | Hiérarchie des composants, trace réelle, titre app_core et panneaux repliables ; [cadrage D05](../technique/masterihm/MASTERIHM_WEB.md#d05f--modélisation-de-lapplication-proposée). |
>
> | 7b | D05f | Modélisation de l’application | D05f.1 proposé P0021 ; D05f.2/3 ensuite | alpha-5 (proposition) | Carte du programme | Hiérarchie des composants, trace réelle, titre app_core et panneaux repliables ; [cadrage D05](../technique/masterihm/MASTERIHM_WEB.md#d05f--modélisation-de-lapplication-proposée). |
>
> - **P0020 / D05e : valider sur ThinkPad puis publier.** D01/D02/D18 acquis sur périmètre mesuré ; D05f ensuite. E0013 et rétention avant alpha-5.
>
> - Ordre : E0009 → D17 (acquis sur périmètre mesuré) → E0008 → D01 → D02 → D18 → D05e → D05f (proposé) → D08 → D09b → D10. D12 transversal. D05e après D18 pour fiabiliser le cycle de vie avant d’ajouter une commande web. D05a–d/D09a acquis.
>
> - D05e/D05f : actualisation UML puis carte runtime ; voir [fiche D05](../technique/masterihm/MASTERIHM_WEB.md). LLM d’analyse ultérieur : expliquer le comportement à partir d’UML, registre, trace et code versionné ; D20 reste prérequis, D13 instrumentation ciblée, aucune commande implicite.
>
> - [ ] Valider D05e : UML actualisable, accès restreint, jobs et erreurs cohérents, consultation et Rich non régressifs.
>
> - [ ] Arbitrer puis valider D05f : carte stable, provenance, flux observés et panneaux repliables.
>
> 20 décembre 2026 — P0019 publié/vérifié. P0020 propose D05e conformément au contrat validé ; terrain attendu. Puis D05f → D08 → D09b → D10 ; D12 transversal. Rétention D18 et E0013 à arbitrer avant tag. LLM après D20.
>
> "]

## Historique avant P0022

> ["
>
> | Ouverture du carnet général | 20 décembre 2026 — P0001 à P0020 publiés ; P0021 proposé |
>
> | Base MasterLib vérifiée | [2be1fbb562744564505f5570e9106e73f1289b21](https://github.com/Poparnassus30/MasterLib/commit/2be1fbb562744564505f5570e9106e73f1289b21) |
>
> | Chantier fonctionnel suivant | **D05f.1 / P0021** — inventaire structurel, puis registre/flux et réglages. Rétention D18 et E0013 à arbitrer avant alpha-5. |
>
> D05f.1 proposé P0021 ; D05f.2/3 ensuite
>
> - **P0020 / D05e publié : 20/20 terrain + preuve visuelle. P0021 / D05f.1 proposé.** D01/D02/D18 acquis sur périmètre mesuré ; D05f.2 et D05f.3 ensuite. E0013 et rétention avant alpha-5.
>
> - [ ] Valider D05f.1 : carte stable, code même non intégré, titre, navigation, légendes et panneaux.
>
> - [ ] Valider D05f.2/3 : registre existant sans états inventés, flux observés, activation à la source sans perte de fonctionnement normal, réglages et coût.
>
> 20 décembre 2026 — P0020 publié/vérifié, D05e validé terrain. P0021 propose D05f.1 ; puis D05f.2/P0022 et D05f.3/P0023 avant D08 → D09b → D10 ; D12 transversal. Rétention D18 et E0013 à arbitrer avant tag. LLM après D20.
>
> "]

## Historique avant P0023

> ["
>
> 20 décembre 2026 — P0001 à P0021 publiés ; P0022 proposé
>
> 8d6adb7a001ddf469fcf03192f3b76ef41b48611
>
> commit/8d6adb7a001ddf469fcf03192f3b76ef41b48611
>
> **D05f.2 / P0022** — registre et flux sur une carte unique ; puis D05f.3.
>
> D05f.1 P0021 validé terrain/publié ; D05f.2 P0022 proposé ; D05f.3 ensuite
>
> **P0021 / D05f.1 publié : 14/14 terrain + captures navigation/titre. P0022 / D05f.2 proposé.** D01/D02/D18 acquis sur périmètre mesuré ; D05f.3 ensuite.
>
> - [ ] Valider D05f.2 : registre existant sans états inventés, flux observés sur la même carte (P0022).
>
> 20 décembre 2026 — P0021 publié/vérifié, D05f.1 validé terrain. P0022 propose D05f.2 (carte structurelle, états du snapshot, flux réels) ; valider terrain puis D05f.3/P0023 avant D08 → D09b → D10 ; D12 transversal. Rétention D18 et E0013 à arbitrer avant tag. LLM après D20.
>
> "]

## Historique avant P0024 (21/12/2026 — non actif)

> ["
> 21 décembre 2026 — P0001 à P0022 publiés ; P0023 proposé
> "]

> ["
> | Base MasterLib vérifiée | [9a0b4fff33931e293a45b31bb68118bbf2858769](https://github.com/Poparnassus30/MasterLib/commit/9a0b4fff33931e293a45b31bb68118bbf2858769) |
> "]

> ["
> | Chantier fonctionnel suivant | **D05f.3 / P0023** — contrôle source OFF/ON, réglages et mesure ; puis D08. Rétention D18 et E0013 à arbitrer avant alpha-5. |
> "]

> ["
> | 7b | D05f | Modélisation de l’application | D05f.1–2 P0021–22 validés terrain/publiés ; D05f.3 P0023 proposé | alpha-5 (proposition) | Carte du programme | P0021 inventaire code (même inactifs), navigation/titre/panneaux ; P0022 registre et flux ; P0023 ON/OFF trace source et mesure ; [cadrage D05](../technique/masterihm/MASTERIHM_WEB.md#d05f--modélisation-de-lapplication-proposée). |
> "]

> ["
> | Différé | D19 | AIContext — module générique | Ouvert, différé après D09 | À arbitrer après D09 | Contextes IA techniques réutilisables | AIContext en job après D09, accès programmatique par version/droits ; gestionnaire continu seulement si besoin. |
> "]

> ["
> - **P0022 / D05f.2 publié : 19/19 terrain, job Pyreverse CLI et captures. P0023 / D05f.3 proposé : OFF au démarrage (décision Nicolas).** D01/D02/D18 acquis sur périmètre mesuré ; D08 ensuite après terrain. E0013 et rétention avant alpha-5.
> "]

> ["
> - Ordre : E0009 → D17 (acquis sur périmètre mesuré) → E0008 → D01 → D02 → D18 → D05e → D05f.1 → D05f.2 → D05f.3 → D08 → D09b → D10. D12 transversal. D05e après D18 pour fiabiliser le cycle de vie avant d’ajouter une commande web. D05a–d/D09a acquis.
> "]

> ["
> - Ensuite : D20 MasterData (cadre et stockage minimal), puis moteur LLM et intégration D16 ReineRouge ; aucun LLM intégré avant le stockage validé. D19 reste après D09, tag à arbitrer. Les autres horizons restent identifiables, non affectés.
> "]

> ["
> - **D19 — Module AIContext (nouveau chantier, différé après D09)** : adapter le moteur autonome `AIContext` / `AIContextBuilder` à un job déclaré, pilotable via `master`, MasterService et MasterBus, supervisé par MasterKernel. Définir entrées, artefacts Markdown/JSON, accès, état terminal et tests, sans cas particulier supplémentaire dans ModuleController. Le futur `AIContextManager` ou service continu sera étudié seulement si plusieurs contextes, un cache ou une actualisation permanente le justifient. Ne pas confondre ce chantier avec P0005 (générateur autonome hors runtime).
> "]

> ["
> - D05e/D05f : UML puis inventaire statique complet du périmètre, association des états existants et traces, contrôle ON/OFF ; voir [fiche D05](../technique/masterihm/MASTERIHM_WEB.md). LLM d’analyse ultérieur : expliquer le comportement à partir d’UML, registre, trace et code versionné ; D20 reste prérequis, D13 instrumentation ciblée, aucune commande implicite.
> "]

> ["
> - [ ] Valider D05f.3 : activation à la source sans perte de fonctionnement normal, réglages et coût (P0023).
> "]

> ["
> 21 décembre 2026 — P0022 publié/vérifié, D05f.2 validé terrain. P0023 propose D05f.3 : OFF par défaut, commande limitée et confirmée par le noyau, relance broker conservant le dernier choix, réglages locaux. Valider sur ThinkPad puis D08 → D09b → D10 ; D12 transversal. Rétention D18 et E0013 à arbitrer avant tag. LLM après D20.
> "]

> ["
> | Acquis | D05a–D05d | Supervision web, registre, UML, trace MasterBus | D05a à D05d validés visuellement et publiés | alpha-5 | Web opérationnel / socle stable | Serveur local, registre, UML, trace validés ; conserver Rich. |
> | Acquis | D09a | Contrat générique des modules | Validé et publié | alpha-5 | Web opérationnel / socle stable | P0009–P0011 : Pyreverse et Benchmark autonomes/manuels ; pilotage programmatique isolé ; aide dynamique validée. |
> | 1 | E0009 | Comptage du registre par Benchmark | Corrigé, validé terrain et publié (P0014) | alpha-5 | Web opérationnel / socle stable | 17/17 tests ThinkPad ; D17.8 concorde avec le registre réel (37 entrées finales). Les anciens compteurs D17.6 restent invalides. |
> | 2 | D17 | Campagne de performance | Validé sur le périmètre mesuré ; consolidation P0015-r2 publiée | alpha-5 | Web opérationnel / socle stable | D17.1–D17.12 : référence nominale, jobs, registre, trace bornée, 3 IHM avec trace, endurance 10 min, boîte IPC pleine et reprise. [Preuves et limites](../technique/mastermodule/benchmark/BENCHMARK.md#p0015--compléments-terrain-d178-à-d1712). Pas de correctif runtime justifié ; limites conservées §4. |
> | 3 | E0008 | Anomalie de lecture UML | Corrigé, validé terrain et publié (P0016) | alpha-5 | Web opérationnel / socle stable | 16/16 tests avec Python Pipx ; lecteur DOT et protections validés. |
> | 4 | D01 | Arrêt et nettoyage | Validé terrain (19/19, P0017 publié) ; E0013 distinct ouvert | alpha-5 | Web opérationnel / socle stable | 6 processus arrêtés en 8,67 s ; E0010 corrigé. Après D02, endpoint broker résiduel intermittent sans processus vivant : à traiter/arbitrer. |
> | 5 | D02 | Reprise sur incident | Validé terrain (19/19, P0018 publié) | alpha-5 | Web opérationnel / socle stable | Reprise métriques en 1,68 s ; 3 workers actifs maximum, même broker et web ; E0012 corrigé. |
> | 6 | D18 | Cycle de vie des jobs | P0019 publié, validé 27/27 terrain | alpha-5 | Web opérationnel / socle stable | 9,21 s arrêt, 2 CANCELLED, 1 COMPLETED et artefacts conservés. Rétention à cadrer, livraison durable D21 distincte. |
> | 7 | D05e | Actualiser l’UML depuis l’IHM web | Validé terrain ; P0020 publié | alpha-5 | Web opérationnel / socle stable | `master web` unique, action `uml.refresh` bornée, job full supervisé, anti-doublon, état réel, conservation du graphe ; validation terrain/visuelle réussie. |
> | 8 | D08 | Modes AUTO / MANUAL / OFF | Ouvert | alpha-5 | Web opérationnel / socle stable | Services éligibles, refus, transitions et sort des jobs actifs ; distinguer mode service/job. |
> | 9 | D09b | Pilotage automatique des modules | À réaliser — après D08 | alpha-5 | Web opérationnel / socle stable | Déclenchements autorisés après D08 ; politique et états, pas de démarrage implicite ; D09 clos après a+b. |
> | 10 | D10 | Rechargement transactionnel de la configuration | Ouvert | alpha-5 | Web opérationnel / socle stable | Nouvelle config validée avant remplacement ; ajout/retrait, erreur et correction. |
> | Transversal | D12 | Essais d’intégration et non-régression | Partiel — transversal | alpha-5 | Web opérationnel / socle stable | Tests pannes, droits, annulation et charge ; preuves D17/D01/D02/D18. |
> | Régression | D03 | Trace locale | Validé sur trace locale | alpha-5 | Web opérationnel / socle stable | Causalité, étapes, pertes et bornes de trace ; coût D17 et instrumentation métier séparée. |
> | Régression | D04 | Droits locaux | Validé en local ; distant différé | alpha-5 | Web opérationnel / socle stable | Droits locaux, refus, profils isolés et corrélation ; distant différé. |
> | Régression | D06 | Projection des jobs | Validé sur le parcours observé | alpha-5 | Web opérationnel / socle stable | Projection job, provenance, artefacts filtrés, UUID commun job/processus. |
> | Régression | D07 | Reconnexion locale | Validé sur la reconnexion locale | alpha-5 | Web opérationnel / socle stable | Révisions/générations, reprise rupture/saut, métriques séparées ; pas de rejeu durable garanti. |
> | Régression | D11 | Installation et packaging | Correctif publié, essai isolé réussi | alpha-5 | Web opérationnel / socle stable | Roue installée hors dépôt, démarrage et job full ; vérifier packaging lors des changements. |
> | Régression | D14 | Provenance du job full | Job full publié vérifié | alpha-5 | Web opérationnel / socle stable | Manifeste v2, deux sources, empreintes, Git et versions ; vérifier si Pyreverse change. |
> | Régression | D15 | Exclusions et identité persistante | Exclusions publiées, job validé | alpha-5 | Web opérationnel / socle stable | Exclusions RR ; historique Git conservé, données sensibles et identité à contrôler ; pas de purge automatique. |
> "]

## Historique avant P0025 (21/12/2026 — non actif)

> ["
> | Ouverture du carnet général | 21 décembre 2026 — P0001 à P0023 publiés ; P0024 documentaire proposé |
> | Base MasterLib vérifiée | [526b568a2d291fbfc5410d6798c2fa13cd4acea4](https://github.com/Poparnassus30/MasterLib/commit/526b568a2d291fbfc5410d6798c2fa13cd4acea4) |
> | Chantier fonctionnel suivant | **D05f.4a** — réorganisation IHM ; puis D05f.4b/D19a (contextes) et D05f.4c (diagnostic général). P0024 fixe le cadrage ; numéros suivants prévisionnels. |
> | 7c | D05f.4a–c / D19a | Diagnostic général commun et contextes | Cadrage accepté, à réaliser | alpha-5 (prévision) | Diagnostic exploitable par humain et IA | IHM compacte, `master context` (2 MD), `master diag` (2 MD + 1 ZIP), reg./UML/structure/trace/incidents/Benchmark, progression réelle, ON temporaire puis restauration, droits noyau ; [contrat proposé](../technique/masterihm/MASTERIHM_WEB.md#d05f4--diagnostic-général-et-contextes). |
> - **P0023 / D05f.3 publié :** contrôle source, OFF au démarrage, réglages et carte validés sur le périmètre observé. P0024 consolide la suite ; aucun code ni tag.
> - [ ] D05f.4a : panneaux repliables, synthèse registre compacte et actualisation locale, sans régression.
> 21 décembre 2026 — P0023 publié/vérifié. P0024 documentaire : préparer P0025 (D05f.4a IHM), P0026 (D05f.4b/D19a contextes), P0027 (D05f.4c diagnostic complet), numéros prévisionnels. Puis D08 → D09b → D10, D12 transversal ; D22 purge à cadrer, rétention D18 et E0013 à arbitrer avant alpha-5. LLM après D20.
> - P0025 / .4a : ergonomie et regroupement des informations de diagnostic ; aucune commande nouvelle.
> "]

## Historique avant P0026 (21/12/2026 — non actif)

> ["
> | Ouverture du carnet général | 21 décembre 2026 — P0001 à P0024 publiés ; P0025 proposé |
> "]

> ["
> | Base MasterLib vérifiée | [346bfe248e7ade11e8c4600046d040732429710c](https://github.com/Poparnassus30/MasterLib/commit/346bfe248e7ade11e8c4600046d040732429710c) |
> "]

> ["
> | Chantier fonctionnel suivant | **D05f.4a / P0025** — réorganisation IHM proposée, validation terrain attendue ; puis D05f.4b/D19a (contextes) et D05f.4c (diagnostic général). |
> "]

> ["
> | 7c | D05f.4a–c / D19a | Diagnostic général commun et contextes | .4a P0025 proposé, terrain attendu ; .4b–c à réaliser | alpha-5 (prévision) | Diagnostic exploitable par humain et IA | IHM compacte, `master context` (2 MD), `master diag` (2 MD + 1 ZIP), reg./UML/structure/trace/incidents/Benchmark, progression réelle, ON temporaire puis restauration, droits noyau ; [contrat proposé](../technique/masterihm/MASTERIHM_WEB.md#d05f4--diagnostic-général-et-contextes). |
> "]

> ["
> - **P0023 / D05f.3 publié :** contrôle source, OFF au démarrage, réglages et carte validés sur le périmètre observé. P0024 publié (cadrage, aucun code ni tag) ; P0025 proposé, terrain attendu.
> "]

> ["
> - [ ] D05f.4a : P0025 proposé — panneaux repliables, synthèse registre compacte et actualisation locale ; valider terrain (repli/reprise, navigation UML et trace, fraîcheur et Rich).
> "]

> ["
> - [ ] D05f.4b/D19a : `master context` et demande app_core supervisés, deux contextes versionnés.
> "]

> ["
> 21 décembre 2026 — P0024 documentaire publié/vérifié. P0025 (D05f.4a IHM) proposé ; valider sur ThinkPad puis P0026 (D05f.4b/D19a contextes), P0027 (D05f.4c diagnostic complet), numéros suivants prévisionnels. Puis D08 → D09b → D10, D12 transversal ; D22 purge à cadrer, rétention D18 et E0013 à arbitrer avant alpha-5. LLM après D20.
> "]

> ["
> - P0025 / .4a proposé : ergonomie, données de diagnostic existantes et lecture locale indépendante ; aucune commande nouvelle. Terrain avant publication.
> "]

> ["
> - P0026 / .4b (D19a) : adapter MasterContext au job générique, conserver outil autonome ; `master context` produit un MD par dépôt (MasterLib + APP_CORE).
> "]


## Historique avant P0027 (21/12/2026 — non actif)

> ["
>
> | Chantier fonctionnel suivant | **D05f.4b/D19a / P0026** — job MasterContext proposé, validation terrain ; puis D05f.4c/P0027 diagnostic général. |
>
> | 6 | D18 | Cycle de vie des jobs | P0019 publié, validé 27/27 terrain | alpha-5 | Socle local | 9,21 s arrêt, 2 CANCELLED, 1 COMPLETED et artefacts conservés. Rétention à cadrer, livraison durable D21 distincte. |
>
> | 7c | D05f.4a–c / D19a | Diagnostic général commun et contextes | .4a P0025 publié, terrain observé ; .4b P0026 proposé, .4c à réaliser | alpha-5 (prévision) | Diagnostic exploitable par humain et IA | IHM compacte, `master context` (2 MD), `master diag` (2 MD + 1 ZIP), reg./UML/structure/trace/incidents/Benchmark, progression réelle, ON temporaire puis restauration, droits noyau ; [contrat proposé](../technique/masterihm/MASTERIHM_WEB.md#d05f4--diagnostic-général-et-contextes). |
>
> - **P0023 / D05f.3 publié :** contrôle source, OFF au démarrage, réglages et carte validés sur le périmètre observé. P0024 publié (cadrage) ; P0025 publié et captures ThinkPad acceptées ; P0026 proposé.
>
> - Ordre : E0009 → D17 (périmètre mesuré) → E0008 → D01 → D02 → D18 → D05e → D05f.1–3 (acquis) → D05f.4a → D05f.4b/D19a → D05f.4c → D08 → D09b → D10. D12 transversal.
>
> - [ ] D05f.4b/D19a : P0026 proposé — job déclaré context, deux MD versionnés, tests isolés CLI/app_core/annulation ; terrain et publication attendus.
>
> - [ ] D05f.4c : `master diag`, même mécanisme web/CLI/app_core, trois fichiers, progression, restauration et erreurs explicites.
>
> 21 décembre 2026 — P0025 publié/vérifié ; P0026 proposé (D05f.4b/D19a), validation ThinkPad puis P0027 (D05f.4c diagnostic complet). Puis D08 → D09b → D10, D12 transversal ; D22 purge à cadrer, rétention D18 et E0013 à arbitrer avant alpha-5. LLM après D20.
>
> - P0026 / .4b (D19a) proposé : job générique context.build, deux MD par dépôt ; terrain avant publication. Moteur autonome conservé.
>
> - P0027 / .4c : orchestrateur unique, `master diag` / IHM / demande métier autorisée ; registre, inventaire, UML, traces, incidents, Benchmark, contextes et rapport compilé (2 MD + ZIP). Enregistrement temporairement ON, restauration du choix antérieur. [Contrat détaillé](../technique/masterihm/MASTERIHM_WEB.md#d05f4--diagnostic-général-et-contextes).
>
> - P0028 et suivants : D08, D09b, D10 et autres selon analyse ; numéros réservés uniquement lors de la production. D22 ne déclenche aucune suppression et n'est pas ajouté aux critères alpha-5 sans arbitrage explicite. Pour chaque lot : analyse et périmètre, test ciblé et régression, publication signée Nicolas.
>
> "]
