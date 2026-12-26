---
id: "a1"
title: "Carnet de route — MasterLib"
description: "Objectifs actuels et futurs, priorités, dépendances, périmètres des versions et critères de passage."
category: "suivi"
role: "planification"
shared: false
---

# Carnet de route — MasterLib

**Rôle :** A1 fixe la feuille de route actuelle et future de MasterLib : objectifs, priorités, dépendances, périmètres des versions et critères de passage. Les faits datés, anciennes décisions, preuves, résultats et publications sont conservés dans [B3 — Historique](B3-CHANTIER_HISTORIQUE.md) ; les événements et états des sous-chantiers dans [B2 — Suivi](B2-CHANTIER_EN_COURS.md) ; les identifiants, fiches, sources et tests dans [B1 — Index](B1-CHANTIER_INDEX.md). Une ancienne décision remplacée est transférée à B3 avec sa provenance, pas effacée.

| Référence | Valeur |
| --- | --- |
| Mise à jour du carnet | 26/12/2026 — P0031 (consolidation documentaire proposée) |
| Publication de départ | `v0.1.0-alpha-4` (historique dans B3 et Git) |
| Tag cible courant | `v0.1.0-alpha-5` — supervision web opérationnelle et socle local stabilisé ; publication conditionnée aux critères §6 |
| Chantier prioritaire | **D19c — qualité et fractalisation de MasterContext** (révision documentaire, puis conception et validation du contexte). |
| Méthode et navigation | [Méthode](../methodes/METHODE_PATCHING.md) · [Analyse du code](../analyse/analyse_code/ANALYSE_CODE.md) · [B1](B1-CHANTIER_INDEX.md) · [B2](B2-CHANTIER_EN_COURS.md) · [B3](B3-CHANTIER_HISTORIQUE.md) |

Carnet propriétaire des Dxx MasterLib ; les chantiers métier (notamment D16) relèvent du [carnet ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/dev/docs/suivi/CARNET_ROUTE.md). Les preuves historiques d’intégration sont conservées dans B3 et Git.

## 1. Cap du projet

Stabiliser d'abord MasterLib comme socle générique : cycle de vie, communication, configuration, modules, observation, tests et installation. ReineRouge reste son application métier de référence. La suite doit permettre de développer les traitements métier, puis les instances distribuées, sans casser les contrats déjà validés. La première alpha de supervision web n'est pas une distribution v1.0.0 ni une architecture multi-nœuds achevée.

## 2. État et planification par tag — tableau de référence

L'objectif alpha-5 est la supervision web opérationnelle et le socle local stabilisé. D05e entre dans le périmètre. MasterData précède le premier essai LLM intégré. Les numéros alpha-6/7 et leur périmètre restent des prévisions, non des publications ni un contrat technique approuvé.

Tag cible ≠ tag publié ; alpha-5/6/7 abrègent `v0.1.0-alpha-5`, `v0.1.0-alpha-6`, `v0.1.0-alpha-7` (MasterLib). « Acquis » = à préserver en régression, pas à refaire intégralement. Les références datées et preuves détaillées relèvent de B2/B3 ; ce tableau exprime le périmètre, l'ordre de reprise et les conditions de passage. Les priorités 1–8 correspondent à l'ordre de B2, sans changement de décision. D16 relève de ReineRouge.

| Priorité / position | Chantier | Description | État de planification | Tag cible | Objectif du tag | Critère de validation / reste à faire |
| --- | --- | --- | --- | --- | --- | --- |
| Acquis | D05a–D05d | Supervision web, registre, UML, trace MasterBus | Validés sur périmètre | alpha-5 | Socle local | Conserver serveur local, registre, UML, trace et Rich. |
| Acquis | D09a | Contrat générique des modules | Validé sur périmètre | alpha-5 | Socle local | Préserver Pyreverse et Benchmark autonomes/manuels, pilotage programmatique isolé et aide dynamique. |
| Acquis | E0009 | Comptage du registre par Benchmark | Corrigé et validé | alpha-5 | Socle local | Préserver le compteur conforme au registre réel ; ne pas exploiter les anciens compteurs D17.6 invalides. |
| Acquis | D17 | Campagne de performance | Validé sur le périmètre mesuré | alpha-5 | Socle local | Préserver le protocole et les limites mesurées D17.1–12 ([Benchmark](../technique/mastermodule/benchmark/BENCHMARK.md#p0015--compléments-terrain-d178-à-d1712)). Limites §4 ; pas de correctif runtime justifié. |
| Acquis | E0008 | Anomalie de lecture UML | Corrigé et validé | alpha-5 | Socle local | Préserver le lecteur DOT et ses protections. |
| Acquis + arbitrage | D01 | Arrêt et nettoyage | Arrêt normal/dégradé validé sur périmètre ; E0013 distinct ouvert | alpha-5 | Socle local | Préserver le registre terminal et le nettoyage réel ; traiter ou arbitrer l'endpoint broker résiduel intermittent sans processus vivant (E0013) avant le tag. |
| Acquis | D02 | Reprise sur incident | Validé sur le périmètre observé | alpha-5 | Socle local | Préserver reprise réelle sans duplication des trois workers, broker et serveur web. Les limites des scénarios dégradés restent à arbitrer §6. |
| Acquis + complément | D18 | Cycle de vie des jobs | Arrêt global validé sur périmètre ; annulation individuelle et rétention encore ouvertes | alpha-5 | Socle local | Préserver l'état terminal et les rapports ; annuler par UUID sans toucher aux autres jobs ni APP_CORE ; rétention à cadrer avant alpha-5, livraison durable D21 distincte. |
| Acquis | D05e | Actualiser l’UML depuis l’IHM web | Validé sur périmètre | alpha-5 | Socle local | Préserver `master web` unique, action `uml.refresh` bornée, job full supervisé, anti-doublon, état réel et conservation du graphe. |
| Acquis | D05f.1–3 | Modélisation de l’application | Validé sur périmètre | alpha-5 | Carte du programme | Préserver inventaire code, registre, flux, trace source OFF/ON et réglages. Limites graphiques et instrumentation D13 conservées. |
| Acquis | D05f.4a–b / D19a | Organisation IHM et contextes | Terrain observé sur périmètre | alpha-5 | Diagnostic exploitable par humain et IA | Préserver IHM compacte, `master context` deux MD versionnés, catalogue et registre Rich. Les scénarios détaillés de repli/reprise restent distincts des captures ; D19b reste différé. |
| 1 | D19c | Qualité et fractalisation de MasterContext | Prioritaire — consolidation documentaire en cours ; conception et validation à réaliser | alpha-5 | Contexte fiable et exploitable | Reproduire les constats du rapport Gemini du 21/12/2026, distinguer générateur/profils/documentation, étudier un contexte hiérarchique ciblé, vérifier provenance, exclusions, références et budgets ; [cadrage](../technique/mastercontext/MASTERCONTEXT.md#d19c--qualité-et-fractalisation-des-contextes). |
| 2 | D18 (complément) | Annulation individuelle des jobs | À réaliser après D19c | alpha-5 | Isolation des exécutions | Demande autorisée par UUID, annulation d’un job actif ou en attente, terminal unique, libération des ressources ; autres jobs et APP_CORE continuent. |
| 3 | D23 | Progression générique des jobs | Cadrage approuvé 21/12/2026 ; non implémenté | alpha-5 | Observation des exécutions | Contrat unique par UUID, progression réelle/indéterminée, fraîcheur, projection registre et CLI/Rich/Web/app_core ; Benchmark, Pyreverse, MasterContext ; [contrat cible](../technique/mastermodule/MASTERMODULE.md#d23--progression-générique-des-jobs). |
| 4–5 | D05f.4c | Diagnostic général commun | À réaliser après D18 complément et D23 | alpha-5 | Diagnostic exploitable par humain et IA | `master diag` (2 MD + 1 ZIP), registre/UML/structure/trace/incidents/Benchmark, progression et annulation ciblée, ON temporaire puis restauration, droits noyau ; [contrat cible](../technique/masterihm/MASTERIHM_WEB.md#d05f4--diagnostic-général-et-contextes). |
| 6 | D08 | Modes AUTO / MANUAL / OFF | Ouvert | alpha-5 | Socle local | Services éligibles, refus, transitions et sort des jobs actifs ; distinguer mode service/job. |
| 7 | D09b | Pilotage automatique des modules | À réaliser — après D08 | alpha-5 | Socle local | Déclenchements autorisés après D08 ; politique et états, pas de démarrage implicite ; D09 clos après a+b. |
| 8 | D10 | Rechargement transactionnel de la configuration | Ouvert | alpha-5 | Socle local | Nouvelle config validée avant remplacement ; ajout/retrait, erreur et correction. |
| Transversal | D12 | Essais d’intégration et non-régression | Partiel — transversal | alpha-5 | Socle local | Tests pannes, droits, annulation et charge ; preuves D17/D01/D02/D18. |
| Régression | D03 | Trace locale | Validé sur trace locale | alpha-5 | Socle local | Causalité, étapes, pertes et bornes de trace ; coût D17 et instrumentation métier séparée. |
| Régression | D04 | Droits locaux | Validé en local ; distant différé | alpha-5 | Socle local | Droits locaux, refus, profils isolés et corrélation ; distant différé. |
| Régression | D06 | Projection des jobs | Validé sur le parcours observé | alpha-5 | Socle local | Projection job, provenance, artefacts filtrés, UUID commun job/processus. |
| Régression | D07 | Reconnexion locale | Validé sur la reconnexion locale | alpha-5 | Socle local | Révisions/générations, reprise rupture/saut, métriques séparées ; pas de rejeu durable garanti. |
| Régression | D11 | Installation et packaging | Correctif publié, essai isolé réussi | alpha-5 | Socle local | Roue installée hors dépôt, démarrage et job full ; vérifier packaging lors des changements. |
| Régression | D14 | Provenance du job full | Job full publié vérifié | alpha-5 | Socle local | Manifeste v2, deux sources, empreintes, Git et versions ; vérifier si Pyreverse change. |
| Régression | D15 | Exclusions et identité persistante | Exclusions publiées, job validé | alpha-5 | Socle local | Exclusions RR ; historique Git conservé, données sensibles et identité à contrôler ; préserver et sauvegarder l’identité par nœud avant changement de clone ; pas de purge automatique. |
| Horizon 1 | D20 | MasterData — stockage générique | Proposé — conception non engagée | alpha-6 (prévision) | Stockage générique fiable | Contrat générique, recherche, persistance, provenance/version, transactions/concurrence, droits, sauvegarde/restauration ; backend à choisir. Pas de politique mémoire métier. |
| Horizon 2 | LLM générique (ID à définir) | Premier moteur LLM testable | Proposé — après D20 | alpha-7 (prévision) | Premier LLM avec mémoire | Moteur générique ; autonomie/manuel/programmatique si job ; supervision et droits. Après D20 : choix moteur ; analyse code/UML + registre + traces corrélées, faits/hypothèses, sans pilotage implicite. |
| Horizon 3 | D16 (ReineRouge) | App core et politique de mémoire | Renvoi — métier ReineRouge | alpha-7 (prévision, MasterLib) | Première intelligence intégrée ; tag ReineRouge distinct à définir | [Propriétaire ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/dev/docs/suivi/CARNET_ROUTE.md). Mémoire métier, contexte, provenance et validation avant canonisation. |
| Différé | D19b | Gestion des contextes | D19a avancé en D05f.4b ; suite différée après D09 | À arbitrer après D09 | Contextes IA réutilisables | Contexte public filtré, cache/gestionnaire continu si besoin démontré ; [MasterContext](../technique/mastercontext/MASTERCONTEXT.md). |
| Différé | D13 | Observation runtime ciblée | Ouvert, différé | Non affecté | Observation dynamique ciblée | Identité, durée de vie et liens runtime ; DOT statique distinct du runtime. |
| Différé | D04 distant | Authentification et communication distante | Différé | Non affecté | Sécurité inter-nœuds | Identité, authentification, chiffrement et filtrage ; lot séparé. |
| Différé | D21 | MasterBus — fiabilité de livraison | À concevoir | Avant multi-nœuds ; tag à arbitrer | Livraison maîtrisée | [Politique par type](../technique/masterbus/MASTERBUS.md#d21--étude-de-fiabilité-et-de-livraison-proposée), saturation, reprise, idempotence. |
| Différé | D22 | `master purge` — maintenance des fichiers générés | Nouveau chantier à cadrer | À arbitrer (avant ou après alpha-5) | Nettoyage local maîtrisé | Éliminer logs, tmp et autres artefacts générés identifiés, préserver données métier/config/identité/Git. Rétention D18, exclusions D15 et E0013 liés mais distincts ; [cadrage](../technique/masterboot/MASTERBOOT.md#d22--purge-locale-proposée). |
| Horizon | À identifier | Maintenance, nœuds, MasterChaine, cortex | Orientations — non engagées | Non affecté | Distribution et orchestration | Maintenance, identité maître/esclave, mémoire distribuée et orchestration multi-LLM ; lots à définir. |

Pour les preuves et limites, consulter [B2 — suivi des sous-chantiers](B2-CHANTIER_EN_COURS.md), [B3 — patchs et versions](B3-CHANTIER_HISTORIQUE.md), [A2 — supervision web historique](A2-CARNET_ROUTE_SUPERVISION_WEB.md#journal-des-commits) et le [registre des anomalies](../analyse/analyse_erreur/ANALYSE_ERREUR.md). Les preuves alpha-4 sont référencées dans B3 et Git.

## 3. Ordre de travail retenu pour la reprise

- **Priorité 1 : D19c.** Valider la consolidation documentaire, puis analyser et concevoir MasterContext. La priorité est issue de l’arbitrage Nicolas du 21/12/2026 ; les décisions anciennes et leurs preuves sont dans B3. Pas de nouveau code tant que le cadrage documentaire et les contrats de contexte ne sont pas validés.
- Ordre de reprise restant : D19c → D18 (annulation individuelle, 2) → D23 (progression générique, 3) → D05f.4c (coordinateur, 4, puis intégration CLI/Rich/Web, 5) → D08 (6) → D09b (7) → D10 (8). D12 transversal. L'annulation du diagnostic ne doit pas bloquer APP_CORE ; la progression générique fait partie d'alpha-5.
- La publication alpha-5 exige validation ou arbitrage explicite des limites §6, régression des acquis, puis archive et tag signé par Nicolas. Aucun chantier simplement différé n'est considéré résolu ; toute modification du tag cible ou de l'ordre doit être datée et motivée avec Nicolas.
- Ensuite : D20 MasterData, puis moteur LLM et D16 ReineRouge ; aucun LLM intégré avant stockage validé. D19b après D09. D22, rétention D18 et E0013 à arbitrer séparément ; rétention et E0013 avant tag alpha-5.
- À chaque reprise : consulter le tag cible, son objectif, le tableau §2 et le point §7 ; relever l'état détaillé et les preuves dans B2/B3. A1 est actualisé quand l'orientation, la priorité, une condition de passage ou le périmètre change ; une ancienne décision est conservée dans B3 avec sa provenance, sans tenir un deuxième journal dans A1.

## 4. D17 — référence locale et décision proposée

D17 a une référence locale mesurée ([procédures, mesures et limites](../technique/mastermodule/benchmark/BENCHMARK.md)). Aucun correctif runtime n'est justifié par les mesures disponibles, et elles ne définissent ni SLO ni garantie d'absence de fuite. La rétention du registre et des artefacts sera cadrée avec D18 ; conserver provenance et états terminaux. Charge métier maximale, endurance multi-jours, coût isolé navigateur/journal et saturation des files non bornées non mesurés. Progression CLI à cadrer dans D23. Ne pas réutiliser l'ancien compteur D17.6 invalide ni extrapoler la validation au-delà du périmètre observé.

Pour toute nouvelle optimisation, reproduire le protocole sur instance temporaire dédiée et composants réels, isoler la pression, consigner version/environnement, CPU/RSS/processus/threads/descendants, latences/volumes/états/pertes/retour au repos ; comparer à conditions constantes. Distinguer consultation HTTP et rendu navigateur, historique et messages métier ; ne publier ni secrets ni traces brutes. Définir les seuils avec Nicolas avant correctif ; ne pas modifier simultanément scheduler, droits ou schémas sans preuve. Les mesures et leurs preuves sont conservées dans la fiche Benchmark et B3.

## 5. Horizon après stabilisation locale — non engagé

- **D19b — Gestion des contextes** : après D09, étudier contexte public, cycle de vie/cache/service éventuel si besoin démontré ; préserver l'adaptateur job D19a déjà acquis. [Fiche](../technique/mastercontext/MASTERCONTEXT.md).

- **D21 — Fiabilité des messages MasterBus** : chantier issu de D17.12 et de la demande de Nicolas. Cadrer après stabilisation locale, avant flux IA critiques et déploiement multi-nœuds ; tag à arbitrer avec lui (D20 si stockage durable nécessaire). Voir [étude proposée](../technique/masterbus/MASTERBUS.md#d21--étude-de-fiabilité-et-de-livraison-proposée). Pas de changement de l’ordre alpha-5.

- D05f.4c : suite du diagnostic général §8. LLM d’analyse ultérieur, D20 prérequis, D13 instrumentation ciblée, aucune commande implicite.
- D04 distant, D13 (instrumentation ciblée), D16 (contrats métier/instrumentation de l'app) : planification séparée avec leurs limites initiales. Authentification future : YubiKey opérateur, identités nœuds, droits et attribution maître distincts ; [cadrage D04 distant](../technique/masterbus/MASTERBUS_SECURITE.md#horizon-authentification-et-identités).
- Fondations à architecturer après le socle local : exploitation hors environnement de développement, packaging/versionnement et mise à jour contrôlée (`master update`/`upgrade` restent des points d'entrée non implémentés), identité et communication inter-nœuds, politique maître/esclave avec clef d'identité, puis MasterChaine et orchestration LLM/cortex. Ce sont des orientations du projet, pas des fonctions actuelles ni des Dxx déjà attribués. MasterLib doit rester générique ; décider et diagnostiquer chaque lot avant de lui affecter de nouveaux identifiants.
- Les idées non retenues dans la prochaine alpha restent dans les documents spécialisés, B3 pour les décisions passées et cette section pour l'horizon actif. Ne pas effacer l'horizon pour réduire un lot.

## 6. Conditions avant prochaine publication

Les validations antérieures déjà acquises sont référencées dans B2 et B3 ; elles restent des prérequis de non-régression. Les anciennes cases cochées de cette liste ont été transférées avec leur état d'origine dans B3 (P0031), et ne constituent pas une nouvelle validation.

- [ ] Compléter ou accepter explicitement les limites des scénarios dégradés D01/D02/D18 avec D12.
- [ ] Traiter ou arbitrer explicitement E0013 et la rétention D18 avant le tag alpha-5 ; documenter les preuves et les limites dans B2/B3.
- [ ] D19c : reproduire les constats sur le contexte P0026, cadrer puis valider les corrections nécessaires (sélection/omissions, historique, cohérence, budgets et navigation/contextes hiérarchiques) ; préserver provenance et autonomie, aucune modification de règles sans accord.
- [ ] D18 complément : annulation autorisée d’un job par UUID, actif/en attente ; terminal unique, arrêt ciblé, autres exécutions et APP_CORE intactes.
- [ ] D23 : progression générique réelle, indéterminée si non mesurable, mise à jour bornée et projection cohérente CLI/Rich/Web/app_core ; trois modules réels.
- [ ] D05f.4c : `master diag`, même mécanisme web/CLI/app_core, trois fichiers, progression globale et annulation ciblée, restauration et erreurs explicites.
- [ ] Valider D08, D09b et D10 ; consolider les preuves D12. Toute exclusion du périmètre alpha-5 nécessite un report daté et accepté par Nicolas.
- [ ] Vérifier les contrats et la supervision validés, l'installation, les droits locaux, les artefacts et fichiers générés à publier.
- [ ] Contrôler les deux têtes `dev`, les documents communs et leurs liens, figer les archives de publication et renseigner les messages des tags signés croisés.

## 7. Point de reprise

26/12/2026 — P0030 publié et vérifié ; P0031 documentaire proposé (séparation du carnet actif et de l’historique). Priorité : poursuivre la révision des documents avant la conception puis la validation de D19c. La séquence fonctionnelle restante et les conditions de passage sont définies aux §2, §3 et §6. D22 reste à cadrer ; MasterData précède le moteur LLM. Les états datés et publications sont dans B2/B3.

## 8. D05f.4 — découpage prévisionnel (21/12/2026)

- Préserver les acquis D05f.4a (ergonomie et lecture locale indépendante) et D05f.4b/D19a (job générique context.build, deux MD par dépôt, moteur autonome).
- Après D19c, quatre lots fonctionnels distincts, dans l’ordre : (a) D18 annulation individuelle, (b) D23 progression générique, (c) D05f.4c coordinateur unique supervisé sans slot module propre, (d) D05f.4c CLI/Rich/Web et validation complète. `master diag` / IHM / demande métier autorisée ; registre, inventaire, UML, traces, incidents, Benchmark, contextes et rapport compilé (2 MD + ZIP). Enregistrement temporairement ON, restauration du choix antérieur. [Contrat détaillé](../technique/masterihm/MASTERIHM_WEB.md#d05f4--diagnostic-général-et-contextes).
- Ensuite D08, D09b, D10 et autres selon analyse ; numéros de patch attribués uniquement lors de la production. D22 ne déclenche aucune suppression et n’est pas ajouté aux critères alpha-5 sans arbitrage explicite. Pour chaque lot : analyse et périmètre, test ciblé et régression, publication signée Nicolas.
