# Documentation — MasterLib

2026-12-19 — P0008-r2 : documentation propriétaire du dépôt. Quatre méthodes/règles générales communes ; règles spécifiques, analyses, chantiers, patchs et versions indépendants. Voir [METHODE_DOCUMENTATION.md](methodes/METHODE_DOCUMENTATION.md).

## 1. Reprendre le projet

1. Vérifier la branche et le SHA courant ; lire [AGENTS.md](../AGENTS.md) et les règles du dépôt.
2. Lire le [carnet de route](suivi/CARNET_ROUTE.md) pour savoir quoi faire et le [journal des patchs](suivi/SUIVI_PATCHS.md) pour savoir ce qui est publié.
3. Utiliser [l'index des chantiers](analyse_code/INDEX_CHANTIERS.md) pour sélectionner code, tests et contrats. Pour un contexte IA compact, suivre le [guide MasterContext](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastercontext/MASTERCONTEXT.md). Vérifier les SHA et omissions du contexte ; les documents sources restent la référence.
4. Avant toute modification, lire [METHODE_PATCHING.md](methodes/METHODE_PATCHING.md) et [METHODE_DOCUMENTATION.md](methodes/METHODE_DOCUMENTATION.md).

## 2. Où écrire une information ?

| Besoin | Destination |
| --- | --- |
| Définir une règle ou une méthode | `methodes/` (après accord) |
| Noter un fait observé ou un diagnostic d'erreur | `analyse_code/` ou `analyse_erreur/` |
| Planifier ou suivre un chantier | [CARNET_ROUTE.md](suivi/CARNET_ROUTE.md) |
| Consigner un patch, des preuves ou une publication de commit | [SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md) |
| Décrire un composant et ses contrats | `technique/<composant>/` |
| Publier une version ou archiver un cycle | [SUIVI_VERSIONS.md](suivi/SUIVI_VERSIONS.md) et `archives/<tag>/` |

2026-12-19 — Appliquer la [matrice des références](methodes/METHODE_DOCUMENTATION.md#2-affecter-chaque-information-à-sa-référence) pour choisir les fichiers et justifier chaque modification. Dater, relier aux identifiants E/D/P et conserver toute ancienne preuve. Inscrire le bilan documentaire dans chaque patch ; ne pas mettre à jour les documents sans déclencheur.

## 3. Index des documents

2026-12-19 — Date en tête : dernière description documentée dans cet index ; la date de première création des documents historiques n'est pas inventée. Les explications antérieures sont conservées à la fin de cette page, les archives de versions restent à leur emplacement.

### Méthodes et règles

**2026-12-19 — [methodes/METHODE_DOCUMENTATION.md](methodes/METHODE_DOCUMENTATION.md)** — Règle de propriété, références et préservation de l’historique.

**2026-12-19 — [methodes/METHODE_PATCHING.md](methodes/METHODE_PATCHING.md)** — Méthode générale, périmètre par dépôt, contrôles et publication.

**2026-12-19 — [methodes/METHODE_VALIDATION.md](methodes/METHODE_VALIDATION.md)** — Méthode générale de validation ; tests spécifiques chez leur propriétaire.

**2026-12-19 — [methodes/REGLES_DEVELOPPEMENT.md](methodes/REGLES_DEVELOPPEMENT.md)** — Règles générales d’architecture, code, sécurité, permissions et versionnement.

**2026-12-21 — [methodes/REGLES_MASTERLIB.md](methodes/REGLES_MASTERLIB.md)** — Invariants du socle ; actions web dédiées UML et traçage OFF par défaut.

**2026-12-19 — [methodes/REGLES_APP_CORE.md](methodes/REGLES_APP_CORE.md)** — Contrat public de toute application utilisant MasterLib, futur contexte app_core D19.

### Analyse du code et erreurs

**2026-12-21 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — D19a et constat D18 : annulation globale, complément individuel à concevoir.

**2026-12-21 — [analyse_code/ARCHITECTURE.md](analyse_code/ARCHITECTURE.md)** — Composants et job MasterContext P0026 publié.

**2026-12-21 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D23 ; D19c MasterContext, annulation individuelle et progression.

**2026-12-20 — [analyse_erreur/ANALYSE_ERREUR.md](analyse_erreur/ANALYSE_ERREUR.md)** — E0011 publié ; E0013 ouvert.

### Suivi

**2026-12-21 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0026 publié ; priorité D19c MasterContext, puis D18 complément, D23 et diagnostic général, ordre alpha-5.

**2026-12-19 — [suivi/CARNET_ROUTE_SUPERVISION_WEB.md](suivi/CARNET_ROUTE_SUPERVISION_WEB.md)** — Carnet historique jusqu’à D05d : preuves, décisions et journal conservés ; l’état courant est désormais dans CARNET_ROUTE.md.

**2026-12-21 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0026 ; cadrage et preuves documentaires P0027.

**2026-12-19 — [suivi/SUIVI_VERSIONS.md](suivi/SUIVI_VERSIONS.md)** — Versions du dépôt, preuves et références de compatibilité.

### Documentation technique

**2026-12-21 — [technique/mastercontext/MASTERCONTEXT.md](technique/mastercontext/MASTERCONTEXT.md)** — Moteur autonome et adaptateur job D19a publié ; qualité et fractalisation D19c à cadrer.

**2026-12-21 — [technique/masterboot/MASTERBOOT.md](technique/masterboot/MASTERBOOT.md)** — CLI déclaratif context publié ; diagnostic et purge futurs.

**2026-12-21 — [technique/masterkernel/MASTERKERNEL.md](technique/masterkernel/MASTERKERNEL.md)** — Supervision ; contrôle global et reprise broker.

**2026-12-21 — [technique/masterservice/MASTERSERVICE.md](technique/masterservice/MASTERSERVICE.md)** — Routage fixe et contrôle trace via décision noyau.

**2026-12-21 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Contrat v1, D18 complément et D23 progression générique à réaliser.

**2026-12-21 — [technique/mastermodule/benchmark/BENCHMARK.md](technique/mastermodule/benchmark/BENCHMARK.md)** — Campagnes D17 et protocole comparatif D05f.3.

**2026-12-21 — [technique/mastermodule/MASTERDOC.md](technique/mastermodule/MASTERDOC.md)** — Squelette documentaire ; adaptateur MasterContext D19a publié.

**2026-12-19 — [technique/masterstruct/MASTERSTRUCT.md](technique/masterstruct/MASTERSTRUCT.md)** — Inventaire des structures existantes et limites de leur intégration non auditée.

**2026-12-21 — [technique/masterbus/MASTERBUS.md](technique/masterbus/MASTERBUS.md)** — Repères sources, contrôle trace P0023 ; étude D21 de livraison distincte.

**2026-12-21 — [technique/masterbus/MASTERBUS_SECURITE.md](technique/masterbus/MASTERBUS_SECURITE.md)** — Profils, identité de contrôle trace dédiée P0023.

**2026-12-21 — [technique/masterbus/MASTERBUS_TRACE.md](technique/masterbus/MASTERBUS_TRACE.md)** — Contrat de trace, rétention, contrôle global OFF/ON, générations.

**2026-12-21 — [technique/masterihm/MASTERIHM.md](technique/masterihm/MASTERIHM.md)** — Snapshot et workers ; actions dédiées, trace source indépendante.

**2026-12-18 — [technique/masterihm/MASTERIHM_SYNCHRONISATION.md](technique/masterihm/MASTERIHM_SYNCHRONISATION.md)** — Contrat de synchronisation des snapshots, révisions et reprise.

**2026-12-21 — [technique/masterihm/MASTERIHM_WEB.md](technique/masterihm/MASTERIHM_WEB.md)** — P0026 publié ; diagnostic après D18 complément/D23.

**2026-12-21 — [technique/masterlib/MASTERLIB.md](technique/masterlib/MASTERLIB.md)** — Composants, validation du socle et MasterContext D19a publié.

**2026-12-20 — [technique/masterlib/UTILISER_MASTERLIB.md](technique/masterlib/UTILISER_MASTERLIB.md)** — Guide public du socle, supervision et action UML.

### Configuration, archives et compatibilité

**2026-12-21 — [context.json](context.json)** — Sélections D05/D22/D23 ; carnet obligatoire et quatre références générales partagées.

**2026-12-18 — [archives/README.md](archives/README.md)** — Index des archives par tag et règles de conservation.

**2026-12-18 — [archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md](archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md)** — Diagnostic initial D01 à D18, archive figée du cycle alpha-4 (contenu original conservé).

**2026-12-18 — [CARNET_ROUTE_SUPERVISION_WEB.md](CARNET_ROUTE_SUPERVISION_WEB.md)** — Renvoi de compatibilité pour l’ancien lien GitHub ; le contenu intégral est classé dans `suivi/`.

## Historique des descriptions et étapes (non actif)

<details>
<summary>Afficher les anciennes descriptions datées</summary>

> ["
> 2026-12-18 — Index documentaire créé lors de P0001-r2. Il sert de point d’entrée pour Nicolas et les agents IA ; la documentation reste la référence versionnée. Ce patch organise les documents sans rediagnostiquer les chantiers ni modifier le runtime. Les fiches incomplètes sont explicitement signalées.
> "]

> ["
> 2026-12-18 — Les descriptions ci-dessous sont datées de leur ajout dans cet index. Pour les fichiers historiques déplacés, la première date de création n’est pas déduite arbitrairement : elle sera relevée dans Git lors de la consolidation. La date de classement est distincte d’une modification du contenu technique.
> "]

> ["
> 2026-12-18 — Ordre des prochaines étapes : reclassement → consolidation des analyses, erreurs, chantiers, patchs et versions → amélioration des méthodes et contrats → générateur de contexte IA, configuration et point d’entrée AGENTS → D17. Les scripts de génération et le futur MasterDoc ne font pas partie de cette révision.
> "]

> ["
> 2026-12-19 — P0001 publié et vérifié, P0002 consolide l’état, sans modification de code. Les méthodes détaillées, la cartographie et le contexte IA restent les étapes suivantes.
> "]

> ["
> 2026-12-19 — P0002 publié et vérifié ; P0003 propose la consolidation des méthodes et règles. Aucun changement de code. La cartographie et le générateur de contexte restent les prochaines étapes.
> "]

> ["
> 2026-12-19 — P0003 publié et vérifié, P0004 propose une carte des composants et un index de lecture par Dxx. Le contexte IA sera la prochaine étape.
> "]

> ["
> 2026-12-19 — P0004 vérifié ; P0005 propose le générateur autonome et inscrit D19 en horizon après D09. L’entrée statique est `AGENTS.md` à la racine ; les sorties locales ne sont pas versionnées.
> "]

> ["
> **2026-12-18 — [methodes/METHODE_DOCUMENTATION.md](methodes/METHODE_DOCUMENTATION.md)** — Règles de classement, descriptions datées et allègement après archivage vérifié à chaque tag.
> "]

> ["
> **2026-12-18 — [methodes/METHODE_PATCHING.md](methodes/METHODE_PATCHING.md)** — Méthode commune de production et de reprise des patchs ; cadre initial à compléter.
> "]

> ["
> **2026-12-18 — [methodes/METHODE_VALIDATION.md](methodes/METHODE_VALIDATION.md)** — Principes de validation ; matrice détaillée à consolider.
> "]

> ["
> **2026-12-18 — [methodes/REGLES_DEVELOPPEMENT.md](methodes/REGLES_DEVELOPPEMENT.md)** — Règles générales réutilisables dans les projets ; à consolider.
> "]

> ["
> **2026-12-18 — [methodes/REGLES_MASTERLIB.md](methodes/REGLES_MASTERLIB.md)** — Règles et invariants propres au socle MasterLib ; à consolider.
> "]

> ["
> **2026-12-18 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — Analyse du code actuel et constats associés ; intégration détaillée prévue à l’étape suivante.
> "]

> ["
> **2026-12-18 — [analyse_code/ARCHITECTURE.md](analyse_code/ARCHITECTURE.md)** — Cartographie globale et distinction entre fonctionnement réel et architecture cible ; à compléter.
> "]

> ["
> **2026-12-19 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Table de navigation D01–D18 : fiche technique, chemins sources, tests et limites, sans dupliquer l’état du chantier.
> "]

> ["
> **2026-12-18 — [analyse_erreur/ANALYSE_ERREUR.md](analyse_erreur/ANALYSE_ERREUR.md)** — Registre des erreurs documentées ; consolidation des incidents à venir.
> "]

> ["
> **2026-12-18 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — Carnet général des travaux et priorités ; état détaillé à consolider avant D17.
> "]

> ["
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — Référence générale des états D01 à D18 et priorités, critères de reprise et horizon.
> "]

> ["
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — État D01–D18 inchangé ; P0002 vérifié et méthode P0003 proposée, périmètre documentaire avant D17.
> "]

> ["
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — État D01–D18 inchangé ; P0003 vérifié, P0004 proposé, puis générateur avant D17.
> "]

> ["
> **2026-12-18 — [suivi/CARNET_ROUTE_SUPERVISION_WEB.md](suivi/CARNET_ROUTE_SUPERVISION_WEB.md)** — Carnet historique détaillé de la supervision jusqu’à D05d : chantiers, preuves, journal des commits et idées. Référence pendant le reclassement.
> "]

> ["
> **2026-12-18 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Journal des patchs et de leur état de validation/publication.
> "]

> ["
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Journal P0001 publié et vérifié, proposition P0002, bases exactes et modèle de suivi.
> "]

> ["
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Journal P0001/P0002 publiés et vérifiés, P0003 proposé, bases exactes et contrôles.
> "]

> ["
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Journal P0001 à P0003 publiés et vérifiés, P0004 proposé, preuves et bases exactes.
> "]

> ["
> **2026-12-18 — [suivi/SUIVI_VERSIONS.md](suivi/SUIVI_VERSIONS.md)** — Registre des versions, commits, périmètres et archives ; à consolider.
> "]

> ["
> **2026-12-18 — [technique/masterbus/MASTERBUS.md](technique/masterbus/MASTERBUS.md)** — Description générale de MasterBus et index de ses sous-parties.
> "]

> ["
> **2026-12-18 — [technique/masterihm/MASTERIHM.md](technique/masterihm/MASTERIHM.md)** — Description générale de MasterIhm et index des sous-parties.
> "]

> ["
> **2026-12-18 — [technique/masterlib/MASTERLIB.md](technique/masterlib/MASTERLIB.md)** — Présentation du socle MasterLib et index des composants documentés.
> "]

> ["
> **2026-12-18 — [technique/masterlib/UTILISER_MASTERLIB.md](technique/masterlib/UTILISER_MASTERLIB.md)** — Guide d’intégration de MasterLib dans une application métier.
> "]

> ["
> 2026-12-18 — Dater les nouvelles descriptions ; conserver une ancienne description devenue obsolète dans un bloc encadré par `["` et `"]`. À chaque tag, après vérification de l’archive, résumer les problèmes résolus et retirer leurs détails des listes actives ; laisser les références, preuves historiques et points ouverts accessibles. Voir [METHODE_DOCUMENTATION.md](methodes/METHODE_DOCUMENTATION.md).
> "]

> ["
> **2026-12-19 — [methodes/METHODE_DOCUMENTATION.md](methodes/METHODE_DOCUMENTATION.md)** — Classement, autorité des documents, archivage par tag, descriptions datées et principes de lecture sélective pour le futur contexte IA.
> "]

> ["
> **2026-12-19 — [methodes/METHODE_PATCHING.md](methodes/METHODE_PATCHING.md)** — Méthode détaillée de reprise, préparation, livraison, application et publication ; identifiants E/D/P et étapes de validation.
> "]

> ["
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — État D01–D18 inchangé, ajout de D19 différé et P0005 avant D17.
> "]

> ["
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — P0001–P0004 vérifiés ; P0005 proposé, preuves et bases.
> "]

> ["
> **2026-12-19 — [technique/mastercontext/MASTERCONTEXT.md](technique/mastercontext/MASTERCONTEXT.md)** — Moteur autonome et export des contextes, usage et limite D19.
> "]

> ["
> **2026-12-19 — [analyse_code/ARCHITECTURE.md](analyse_code/ARCHITECTURE.md)** — Carte globale des composants actifs, frontières et références vers les fiches et le code ; distingue l’architecture future.
> "]

> ["
> **2026-12-19 — [context.json](context.json)** — Configuration des sources, priorités et sélections du contexte.
> "]

> ["
> **2026-12-19 — [technique/mastermodule/MASTERDOC.md](technique/mastermodule/MASTERDOC.md)** — Squelette documentaire et horizon de génération du contexte ; non implémenté.
> "]

> ["
> **2026-12-19 — [analyse_code/ARCHITECTURE.md](analyse_code/ARCHITECTURE.md)** — Carte globale des composants actifs, frontières et références, incluant MasterContext autonome ; distingue l’architecture future.
> "]

> ["
> **2026-12-19 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Table de navigation D01–D19, dont intégration du futur module AIContext différée.
> "]

> ["
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — État et ordre des D01–D19 ; point de reprise et critères.
> "]

> ["
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Journal des patchs, preuves, bases, bilan documentaire et état de publication.
> "]

> ["
> **2026-12-19 — [methodes/REGLES_MASTERLIB.md](methodes/REGLES_MASTERLIB.md)** — Invariants du socle : supervision, bus, modules, observation, sécurité et cycle de vie.
> "]

> ["
> **2026-12-19 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Catalogue, manifestes, contrôleur, runtime, Pyreverse et cycle des jobs.
> "]

> ["
> **2026-12-19 — [technique/masterlib/MASTERLIB.md](technique/masterlib/MASTERLIB.md)** — Index des composants MasterLib et des nouvelles fiches techniques.
> "]

> ["
> **2026-12-19 — [context.json](context.json)** — Sources et priorités du contexte ; cartographie globale obligatoire, tableau des composants facultatif.
> "]

> ["
> **2026-12-19 — [context.json](context.json)** — Sources et priorités du contexte ; profil D17 complété par la fiche Benchmark.
> "]

> ["
> **2026-12-19 — [methodes/REGLES_MASTERLIB.md](methodes/REGLES_MASTERLIB.md)** — Invariants du socle, classification service/module, autonomie et emplacement unique.
> "]

> ["
> **2026-12-19 — [methodes/METHODE_PATCHING.md](methodes/METHODE_PATCHING.md)** — Cycle des patchs, contrôles, publication, identifiants E/D/P et bilan documentaire obligatoire.
> "]

> ["
> **2026-12-19 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Table de navigation D01–D19, sources/tests D17 et double mode D09.
> "]

> ["
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — États D01–D19, reprise inter-LLM validée et D17 en cours.
> "]

> ["
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Journal P0001–P0006 vérifiés ; P0007 proposé, preuves et bilan documentaire.
> "]

> ["
> **2026-12-19 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Catalogue, contrôleur, runtime, Pyreverse et exigence double mode D09.
> "]

> ["
> **2026-12-19 — [technique/mastermodule/benchmark/BENCHMARK.md](technique/mastermodule/benchmark/BENCHMARK.md)** — Instrument autonome D17, profil MasterLib et limites avant D09.
> "]

> ["
> 2026-12-19 — Guide de lecture et d'écriture du projet (P0006). **Une information, une référence responsable.** Les règles détaillées se trouvent dans [METHODE_DOCUMENTATION.md](methodes/METHODE_DOCUMENTATION.md), pas dans une copie divergente du README.
> "]

> ["
> **2026-12-19 — [methodes/METHODE_PATCHING.md](methodes/METHODE_PATCHING.md)** — Cycle des patchs, publication et contrôles obligatoires des modules.
> "]

> ["
> **2026-12-19 — [methodes/METHODE_DOCUMENTATION.md](methodes/METHODE_DOCUMENTATION.md)** — Protocole de lecture, autorité des informations, opérations documentaires, bilan et archivage.
> "]

> ["
> **2026-12-19 — [methodes/METHODE_VALIDATION.md](methodes/METHODE_VALIDATION.md)** — Niveaux de preuve, matrice de non-régression, tests et limites.
> "]

> ["
> **2026-12-19 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — Revue du 18 décembre intégrée : parcours actifs, contrats, points de pression D17, tests et limites aux SHA vérifiés.
> "]

> ["
> **2026-12-19 — [analyse_code/ARCHITECTURE.md](analyse_code/ARCHITECTURE.md)** — Carte des composants actifs, frontières et références, incluant Benchmark autonome hors catalogue.
> "]

> ["
> **2026-12-19 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Table de navigation D01–D19, sources/tests D17 et contrat D09a/b.
> "]

> ["
> **2026-12-19 — [analyse_erreur/ANALYSE_ERREUR.md](analyse_erreur/ANALYSE_ERREUR.md)** — Premier registre des anomalies et avertissements documentés E0001–E0007, causes, preuves, correctifs et limites.
> "]

> ["
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — États D01–D19, P0007 publié, D09a avant suite D17, D09b après D08.
> "]

> ["
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Journal P0001–P0007 vérifiés ; P0008 proposé, preuves et bilan documentaire.
> "]

> ["
> **2026-12-19 — [suivi/SUIVI_VERSIONS.md](suivi/SUIVI_VERSIONS.md)** — Inventaire des tags annotés signés et commits associés vérifiés, réserve alpha.3 et prochaine version non publiée.
> "]

> ["
> **2026-12-19 — [context.json](context.json)** — Sources et priorités ; D17 conserve les paramètres, preuves historiques détaillées facultatives. Fiche Benchmark sélectionnable.
> "]

> ["
> **2026-12-19 — [methodes/REGLES_MASTERLIB.md](methodes/REGLES_MASTERLIB.md)** — Invariants du socle, classification service/module, trois modes et découverte automatique.
> "]

> ["
> **2026-12-19 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Catalogue et runtime existants, contrat cible des trois modes et découverte D09a/b.
> "]

> ["
> **2026-12-19 — [technique/mastercontext/MASTERCONTEXT.md](technique/mastercontext/MASTERCONTEXT.md)** — Moteur de contexte publié, usage, limites et futur D19.
> "]

> ["
> **2026-12-19 — [technique/masterlib/MASTERLIB.md](technique/masterlib/MASTERLIB.md)** — Index des composants MasterLib et outil Benchmark autonome.
> "]

> ["
> **2026-12-19 — [technique/masterlib/UTILISER_MASTERLIB.md](technique/masterlib/UTILISER_MASTERLIB.md)** — Guide d’intégration actualisé (web, métriques, parcours de jobs et supervision), avec descriptions historiques conservées.
> "]

> ["
> **2026-12-19 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — Analyse propre au dépôt ; constats historiques conservés.
> "]

> ["
> **2026-12-19 — [analyse_code/ARCHITECTURE.md](analyse_code/ARCHITECTURE.md)** — Architecture du dépôt et interfaces entre socle et métier.
> "]

> ["
> **2026-12-19 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation des chantiers du dépôt et renvois vers les dépendances.
> "]

> ["
> **2026-12-19 — [analyse_erreur/ANALYSE_ERREUR.md](analyse_erreur/ANALYSE_ERREUR.md)** — Registre des erreurs du dépôt ; anciennes preuves conservées.
> "]

> ["
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — Priorités et état des chantiers du dépôt.
> "]

> ["
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Journal du dépôt, historique P0001–P0007 et P0008-r2 proposé.
> "]

> ["
> **2026-12-19 — [technique/masterboot/MASTERBOOT.md](technique/masterboot/MASTERBOOT.md)** — CLI, workspace, cycle de démarrage et arrêt, ressources et installation.
> "]

> ["
> **2026-12-19 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Contrat cible D09a/b et interface publique de demande.
> "]

> ["
> **2026-12-19 — [technique/mastermodule/benchmark/BENCHMARK.md](technique/mastermodule/benchmark/BENCHMARK.md)** — Instrument autonome D17, test ThinkPad et chantier d’intégration D09.
> "]

> ["
> **2026-12-19 — [technique/masterlib/UTILISER_MASTERLIB.md](technique/masterlib/UTILISER_MASTERLIB.md)** — Guide public d’utilisation du socle et du contrat app_core.
> "]

</details>

## Historique avant P0010 (non actif)

> ["
> **2026-12-19 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — Revue datée et évolution D09a P0009.
>
> **2026-12-19 — [analyse_code/ARCHITECTURE.md](analyse_code/ARCHITECTURE.md)** — Composants et contrat déclaratif P0009 proposé.
>
> **2026-12-19 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation Dxx, sources/tests D09a.
>
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — État P0008-r2 publié, D09a P0009 puis admission Benchmark.
>
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0008-r2 et preuves P0009.
>
> **2026-12-19 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Schéma manifeste v1, triple usage, routage générique D09a.
>
> **2026-12-19 — [technique/mastermodule/benchmark/BENCHMARK.md](technique/mastermodule/benchmark/BENCHMARK.md)** — Instrument D17 autonome, admission D09a différée au lot suivant.
>
> **2026-12-19 — [technique/masterlib/MASTERLIB.md](technique/masterlib/MASTERLIB.md)** — Composants et matrice de validation spécifique MasterLib.
> "]

## Historique avant P0011 (non actif)

> ["
> **2026-12-19 — [analyse_code/ARCHITECTURE.md](analyse_code/ARCHITECTURE.md)** — Composants et contrat D09a publié, Benchmark P0010 proposé.
>
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0009 publié ; admission Benchmark puis campagne D17.
>
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0009 et preuves P0010.
>
> **2026-12-19 — [technique/masterboot/MASTERBOOT.md](technique/masterboot/MASTERBOOT.md)** — CLI, workspace, cycle de vie, aide déclarative.
>
> **2026-12-19 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Schéma manifeste v1, second module réel sans retouche centrale.
>
> **2026-12-19 — [technique/mastermodule/benchmark/BENCHMARK.md](technique/mastermodule/benchmark/BENCHMARK.md)** — Contrats autonome/intégré, campagne D17, limites.
> "]


## Historique avant P0012 (non actif)

> ["
> **2026-12-19 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — Revue datée ; constat D17/D09a sur l’admission Benchmark.
> **2026-12-19 — [analyse_erreur/ANALYSE_ERREUR.md](analyse_erreur/ANALYSE_ERREUR.md)** — Erreurs du socle, E0008 UML web préexistant.
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0010 publié ; ajustement CLI P0011 puis campagne D17.
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0010 et preuves P0011.
> **2026-12-19 — [technique/mastermodule/benchmark/BENCHMARK.md](technique/mastermodule/benchmark/BENCHMARK.md)** — Modes autonome/intégré validés sur ThinkPad ; campagne D17 et limites.
> "]

## Historique avant P0013 (non actif)

> ["
> **2026-12-19 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation Dxx, sources/tests D09a et Benchmark.
>
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0011 publié ; référence D17 mesurée, compléments et décisions avant D01.
>
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0011 et proposition documentaire P0012, preuves D17.
>
> **2026-12-19 — [context.json](context.json)** — Sélection locale ; seules quatre méthodes/règles générales dédupliquées.
> "]

## Historique avant P0014 (non actif)

> ["
> **2026-12-19 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — Revue datée ; campagne nominale D17, ressources résiduelles et E0009.
>
> **2026-12-19 — [analyse_erreur/ANALYSE_ERREUR.md](analyse_erreur/ANALYSE_ERREUR.md)** — Erreurs du socle ; E0008 UML web, E0009 compteur registre Benchmark ouvert.
>
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — Tableau de référence ordonné, état, tag cible, objectif et critère ; alpha-5 supervision, MasterData avant LLM.
>
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0012 vérifiée, proposition P0013 et bilan documentaire.
>
> **2026-12-19 — [technique/mastermodule/benchmark/BENCHMARK.md](technique/mastermodule/benchmark/BENCHMARK.md)** — Contrats autonome/intégré ; campagne D17.1–D17.7b, résultats, empreintes et limites.
> "]

## Historique avant P0015 (non actif)

> ["
> **2026-12-19 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — Revue datée ; campagne nominale D17, ressources résiduelles et reproduction/correctif isolé E0009.
>
> **2026-12-19 — [analyse_erreur/ANALYSE_ERREUR.md](analyse_erreur/ANALYSE_ERREUR.md)** — Erreurs du socle ; E0008 UML web ouvert, P0014 compteur registre testé isolément.
>
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — Tableau de référence ordonné par tag ; P0013 vérifié, P0014 à valider puis compléments D17.
>
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0013 vérifiée ; P0014 correctif, tests et bilan documentaire.
>
> **2026-12-19 — [technique/mastermodule/benchmark/BENCHMARK.md](technique/mastermodule/benchmark/BENCHMARK.md)** — Contrats autonome/intégré ; campagne D17.1–D17.7b, limites et correction E0009 P0014.
>
> **2026-12-19 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D20, D05e et points d’entrée de l’étude MasterData ; aucun statut en double.
>
> **2026-12-19 — [technique/masterbus/MASTERBUS.md](technique/masterbus/MASTERBUS.md)** — Présentation du bus, repères sources, dépendances, trace et sécurité.
>
> **2026-12-19 — [context.json](context.json)** — Sélection locale ; carnet obligatoire, navigation D20 et quatre références générales partagées.
> "]


## Historique avant P0016

> ["
>
> **2026-12-19 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — Revue datée ; campagne D17.1–D17.12, points de pression et limites de la référence.
>
> **2026-12-19 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D21 ; D21 fiabilité des messages, sans statut en double.
>
> **2026-12-19 — [analyse_erreur/ANALYSE_ERREUR.md](analyse_erreur/ANALYSE_ERREUR.md)** — Erreurs du socle ; E0009 corrigé publié/validé, E0008 UML web ouvert.
>
> **2026-12-19 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — Tableau par tag ; P0014 vérifié, P0015-r2 consolidation D17 et D21 proposé, puis E0008.
>
> **2026-12-19 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0014 vérifiée ; P0015-r2 preuves terrain et D21, bilan documentaire et limites.
>
> **2026-12-18 — [technique/masterihm/MASTERIHM_WEB.md](technique/masterihm/MASTERIHM_WEB.md)** — Supervision web : usage, architecture, navigation, UML, trace et limites.
>
> "]

## Historique avant P0017

> ["
>
> **2026-12-20 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — Revue datée, D17 et E0008 ; distinction DOT/trace runtime.
>
> **2026-12-20 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D21 ; D05e/f et E0008.
>
> **2026-12-20 — [analyse_erreur/ANALYSE_ERREUR.md](analyse_erreur/ANALYSE_ERREUR.md)** — E0009 validé, E0008 P0016 proposé.
>
> **2026-12-20 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0015-r2 publié ; E0008, actualisation UML, modélisation et horizon LLM.
>
> **2026-12-20 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0015-r2, preuves et bilan P0016.
>
> **2026-12-19 — [technique/masterkernel/MASTERKERNEL.md](technique/masterkernel/MASTERKERNEL.md)** — Noyau, System, gestionnaires, identité, contrôle local, supervision et registre.
>
> **2026-12-19 — [technique/masterservice/MASTERSERVICE.md](technique/masterservice/MASTERSERVICE.md)** — Routeur MasterService, contrats publics de jobs et compatibilité bus historique.
>
> **2026-12-19 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Contrat v1, Pyreverse et Benchmark publiés ; présentation P0011.
>
> "]

## Historique avant P0018

> ["
>
> **2026-12-20 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — D17, E0008 et course D01/E0010.
>
> **2026-12-20 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D21 ; D01 consommateurs service/module.
>
> **2026-12-20 — [analyse_erreur/ANALYSE_ERREUR.md](analyse_erreur/ANALYSE_ERREUR.md)** — E0008 publié ; E0010 arrêt et E0011 résultat client D18.
>
> **2026-12-20 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0016 publié ; D01 P0017 puis D02.
>
> **2026-12-20 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0016, preuves et bilan P0017.
>
> **2026-12-20 — [technique/masterkernel/MASTERKERNEL.md](technique/masterkernel/MASTERKERNEL.md)** — Noyau, registre et preuves D01 arrêt réel dégradé.
>
> **2026-12-19 — [technique/masterihm/MASTERIHM.md](technique/masterihm/MASTERIHM.md)** — Présentation de ServiceIhm, Rich et web ; sources, flux et tests associés.
>
> "]

## Historique avant P0019

> ["
>
> **2026-12-20 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — D17, E0008, D01/E0010, D02/E0012.
>
> **2026-12-20 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D21 ; test de reprise réelle D02.
>
> **2026-12-20 — [analyse_erreur/ANALYSE_ERREUR.md](analyse_erreur/ANALYSE_ERREUR.md)** — E0010 publié ; E0012 reprise et E0013 endpoint résiduel.
>
> **2026-12-20 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0017 publié ; D02 P0018 puis D18.
>
> **2026-12-20 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0017, preuves et bilan P0018.
>
> **2026-12-19 — [technique/masterboot/MASTERBOOT.md](technique/masterboot/MASTERBOOT.md)** — CLI, workspace, cycle de vie, catalogue déclaratif tabulaire.
>
> **2026-12-20 — [technique/masterkernel/MASTERKERNEL.md](technique/masterkernel/MASTERKERNEL.md)** — Noyau, D01 terrain, retrait génération D02.
>
> **2026-12-20 — [technique/masterservice/MASTERSERVICE.md](technique/masterservice/MASTERSERVICE.md)** — Routeur, contrat et ordre d'arrêt P0017.
>
> **2026-12-20 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Modules, contrat v1, arrêt P0017 et limite D18.
>
> **2026-12-20 — [technique/masterihm/MASTERIHM.md](technique/masterihm/MASTERIHM.md)** — ServiceIhm, trois workers et preuve D02 réelle.
>
> "]

## Historique avant P0020

> ["
>
> **2026-12-19 — [methodes/REGLES_MASTERLIB.md](methodes/REGLES_MASTERLIB.md)** — Invariants du socle ; autonomie, manuel, programmatique et catalogue dynamique.
>
> **2026-12-20 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — D18/E0011 : ordre d'annulation et résultat client.
>
> **2026-12-19 — [analyse_code/ARCHITECTURE.md](analyse_code/ARCHITECTURE.md)** — Composants et contrat D09a publié, Benchmark P0010 publié.
>
> **2026-12-20 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D21 ; CLI et tests D18.
>
> **2026-12-20 — [analyse_erreur/ANALYSE_ERREUR.md](analyse_erreur/ANALYSE_ERREUR.md)** — E0012 publié ; E0011 corrigé isolément ; E0013 ouvert.
>
> **2026-12-20 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0018 publié ; D18/P0019 puis D05e.
>
> **2026-12-20 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0018, preuves et bilan P0019.
>
> **2026-12-20 — [technique/masterboot/MASTERBOOT.md](technique/masterboot/MASTERBOOT.md)** — CLI, catalogue et résultat confirmé D18.
>
> **2026-12-20 — [technique/masterservice/MASTERSERVICE.md](technique/masterservice/MASTERSERVICE.md)** — Routeur, contrat et arrêt D18.
>
> **2026-12-20 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Modules, contrat v1, annulation et résultat D18.
>
> **2026-12-18 — [technique/masterbus/MASTERBUS_SECURITE.md](technique/masterbus/MASTERBUS_SECURITE.md)** — Profils de sécurité, droits et limites du transport local.
>
> **2026-12-20 — [technique/masterihm/MASTERIHM.md](technique/masterihm/MASTERIHM.md)** — ServiceIhm, trois workers et D02 terrain.
>
> **2026-12-20 — [technique/masterihm/MASTERIHM_WEB.md](technique/masterihm/MASTERIHM_WEB.md)** — D05c/D05d ; E0008, D05e/f proposés et horizon LLM.
>
> **2026-12-19 — [technique/masterlib/MASTERLIB.md](technique/masterlib/MASTERLIB.md)** — Composants, Benchmark et matrice de validation spécifique.
>
> **2026-12-19 — [technique/masterlib/UTILISER_MASTERLIB.md](technique/masterlib/UTILISER_MASTERLIB.md)** — Guide public du socle, découverte et demande de jobs.
>
> "]

> ["
> **2026-12-20 — [technique/masterkernel/MASTERKERNEL.md](technique/masterkernel/MASTERKERNEL.md)** — Noyau, D02 terrain, finalisation D18.
> "]

## Historique avant P0021

> ["
>
> **2026-12-20 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — D05e : action UML, admission et observation distinctes.
>
> **2026-12-20 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D21 ; sources et tests D05e.
>
> **2026-12-20 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0019 publié ; D05e/P0020 puis D05f.
>
> **2026-12-20 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0019, preuves et bilan P0020.
>
> **2026-12-20 — [technique/masterihm/MASTERIHM_WEB.md](technique/masterihm/MASTERIHM_WEB.md)** — D05e : actualisation UML, droits et preuves ; D05f proposé.
>
> "]

## Historique avant P0022

> ["
>
> **2026-12-20 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — D05f.1 : inventaire statique des briques codées.
>
> **2026-12-20 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D21 ; sources et tests D05f.1.
>
> **2026-12-20 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0020 publié ; D05f.1–3.
>
> **2026-12-20 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0020, preuves et bilan P0021.
>
> **2026-12-20 — [technique/masterihm/MASTERIHM_WEB.md](technique/masterihm/MASTERIHM_WEB.md)** — D05e validé ; D05f.1 inventaire et D05f.2/3 planifiés.
>
> **2026-12-20 — [technique/masterkernel/MASTERKERNEL.md](technique/masterkernel/MASTERKERNEL.md)** — Noyau, D18 terrain, secrets web dédiés.
>
> **2026-12-20 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Modules, contrat v1, D18 terrain et admission UML.
>
> **2026-12-20 — [technique/masterihm/MASTERIHM.md](technique/masterihm/MASTERIHM.md)** — ServiceIhm et projection action UML.
>
> "]

## Historique avant P0023

> ["
>
> **2026-12-20 — [methodes/REGLES_MASTERLIB.md](methodes/REGLES_MASTERLIB.md)** — Invariants du socle ; actions web spécifiquement autorisées D05e.
>
> **2026-12-20 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — D05f.2 : registre et flux sur la carte structurelle.
>
> **2026-12-20 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D21 ; sources et tests D05f.2.
>
> **2026-12-20 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0021 publié ; D05f.2–3.
>
> **2026-12-20 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0021, preuves et bilan P0022.
>
> **2026-12-19 — [technique/masterbus/MASTERBUS.md](technique/masterbus/MASTERBUS.md)** — Repères sources, trace et sécurité ; étude D21 de livraison et fiabilité proposée.
>
> **2026-12-20 — [technique/masterbus/MASTERBUS_SECURITE.md](technique/masterbus/MASTERBUS_SECURITE.md)** — Profils, droit UML, horizon YubiKey et identités.
>
> **2026-12-18 — [technique/masterbus/MASTERBUS_TRACE.md](technique/masterbus/MASTERBUS_TRACE.md)** — Contrat de trace des échanges et traitements, rétention, limites et sécurité.
>
> **2026-12-20 — [technique/masterihm/MASTERIHM.md](technique/masterihm/MASTERIHM.md)** — ServiceIhm, projection action UML et références structurelles.
>
> **2026-12-20 — [technique/masterihm/MASTERIHM_WEB.md](technique/masterihm/MASTERIHM_WEB.md)** — D05f.1 validé ; D05f.2 projection sur une carte unique, D05f.3 planifié.
>
> **2026-12-20 — [technique/masterkernel/MASTERKERNEL.md](technique/masterkernel/MASTERKERNEL.md)** — Noyau, D18 terrain, secrets web dédiés, rôle app_core pour la carte.
>
> **2026-12-20 — [technique/masterservice/MASTERSERVICE.md](technique/masterservice/MASTERSERVICE.md)** — Routeur, contrat et action UML dédiée.
>
> **2026-12-19 — [technique/mastermodule/benchmark/BENCHMARK.md](technique/mastermodule/benchmark/BENCHMARK.md)** — Contrats autonome/intégré ; campagne D17.1–D17.12, E0009, référence et limites.
>
> "]

## Historique avant P0024 (21/12/2026 — non actif)

> ["
> **2026-12-21 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D21 ; sources et tests D05f.3.
> "]

> ["
> **2026-12-21 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0022 publié ; D05f.3 proposé.
> "]

> ["
> **2026-12-21 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0022, preuves et bilan P0023.
> "]

> ["
> **2026-12-19 — [technique/mastercontext/MASTERCONTEXT.md](technique/mastercontext/MASTERCONTEXT.md)** — Contexte autonome, sources propres aux dépôts et horizon contexte app_core.
> "]

> ["
> **2026-12-20 — [technique/masterboot/MASTERBOOT.md](technique/masterboot/MASTERBOOT.md)** — CLI, catalogue et lien local unique.
> "]

> ["
> **2026-12-21 — [technique/masterihm/MASTERIHM_WEB.md](technique/masterihm/MASTERIHM_WEB.md)** — D05f.2 validé ; D05f.3 contrôle global et réglages.
> "]

> ["
> **2026-12-19 — [technique/mastermodule/MASTERDOC.md](technique/mastermodule/MASTERDOC.md)** — Squelette documentaire, futur livre technique ; MasterContext autonome publié, intégration différée.
> "]

> ["
> **2026-12-19 — [context.json](context.json)** — Sélection locale ; carnet obligatoire, navigation D20/D21 et quatre références générales partagées.
> "]

## Historique avant P0025 (21/12/2026 — non actif)

> ["
> **2026-12-21 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — D05f.3 : contrôle source, génération et preuve de relation du thread job.
> **2026-12-21 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D22 ; D05f.4, D19a et future purge.
> **2026-12-21 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0023 publié ; D05f.4, planning prévisionnel et D22.
> **2026-12-21 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0023, cadrage documentaire P0024.
> **2026-12-21 — [technique/masterihm/MASTERIHM_WEB.md](technique/masterihm/MASTERIHM_WEB.md)** — D05f.3 validé ; contrat proposé de diagnostic général D05f.4.
> "]

## Historique avant P0026 (21/12/2026 — non actif)

> ["
> **2026-12-21 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — D05f.4a : diagnostic de l’organisation du rendu et des lectures locales.
> "]

> ["
> **2026-12-20 — [analyse_code/ARCHITECTURE.md](analyse_code/ARCHITECTURE.md)** — Composants et action UML dédiée P0020.
> "]

> ["
> **2026-12-21 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D22 ; tests D05f.4a de l’IHM.
> "]

> ["
> **2026-12-21 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0024 publié ; P0025 proposé, terrain avant D05f.4b/D19a.
> "]

> ["
> **2026-12-21 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0024 ; P0025, preuves et bilan.
> "]

> ["
> **2026-12-21 — [technique/mastercontext/MASTERCONTEXT.md](technique/mastercontext/MASTERCONTEXT.md)** — Moteur autonome, D19a avancé et D19b différé.
> "]

> ["
> **2026-12-21 — [technique/masterboot/MASTERBOOT.md](technique/masterboot/MASTERBOOT.md)** — CLI actuel et cadrage des commandes context, diag et purge.
> "]

> ["
> **2026-12-20 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Modules, contrat v1, D18 terrain, admission UML et localisation catalogue.
> "]

> ["
> **2026-12-21 — [technique/mastermodule/MASTERDOC.md](technique/mastermodule/MASTERDOC.md)** — Squelette documentaire, futur livre technique ; MasterContext autonome, adaptateur D19a prévu.
> "]

> ["
> **2026-12-21 — [technique/masterihm/MASTERIHM_WEB.md](technique/masterihm/MASTERIHM_WEB.md)** — D05f.4a proposé ; organisation de l’IHM et mécanismes de lecture locale.
> "]

> ["
> **2026-12-20 — [technique/masterlib/MASTERLIB.md](technique/masterlib/MASTERLIB.md)** — Composants et validation du socle, D05e.
> "]


## Historique avant P0027 (21/12/2026 — non actif)

> ["
>
> **2026-12-21 — [analyse_code/ARCHITECTURE.md](analyse_code/ARCHITECTURE.md)** — Composants et job MasterContext P0026 proposé.
>
> **2026-12-21 — [analyse_code/INDEX_CHANTIERS.md](analyse_code/INDEX_CHANTIERS.md)** — Navigation D01–D22 ; source et tests D19a.
>
> **2026-12-21 — [suivi/CARNET_ROUTE.md](suivi/CARNET_ROUTE.md)** — P0025 publié, carrefour P0026 contextes avant P0027.
>
> **2026-12-21 — [suivi/SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md)** — Publication P0025 ; preuves et bilan P0026.
>
> **2026-12-21 — [technique/mastercontext/MASTERCONTEXT.md](technique/mastercontext/MASTERCONTEXT.md)** — Moteur autonome et adaptateur job D19a proposé.
>
> **2026-12-21 — [technique/masterboot/MASTERBOOT.md](technique/masterboot/MASTERBOOT.md)** — CLI déclaratif context ; diagnostic et purge futurs.
>
> **2026-12-21 — [technique/mastermodule/MASTERMODULE.md](technique/mastermodule/MASTERMODULE.md)** — Contrat v1, D18 et troisième module déclaré proposé.
>
> **2026-12-21 — [technique/masterihm/MASTERIHM_WEB.md](technique/masterihm/MASTERIHM_WEB.md)** — P0025 publié ; job de contexte P0026, diagnostic futur.
>
> **2026-12-21 — [technique/masterlib/MASTERLIB.md](technique/masterlib/MASTERLIB.md)** — Composants, validation du socle et MasterContext D19a.
>
> **2026-12-21 — [context.json](context.json)** — Sélections D05/D22 ; carnet obligatoire et quatre références générales partagées.
>
> "]

> ["
> **2026-12-21 — [analyse_code/ANALYSE_CODE.md](analyse_code/ANALYSE_CODE.md)** — D19a : analyse de l’intégration déclarative de MasterContext.
>
> **2026-12-21 — [technique/mastermodule/MASTERDOC.md](technique/mastermodule/MASTERDOC.md)** — Squelette documentaire ; adaptateur MasterContext D19a proposé.
> "]
