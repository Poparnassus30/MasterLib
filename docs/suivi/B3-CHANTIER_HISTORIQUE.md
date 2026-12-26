# Historique des chantiers et des patchs — MasterLib

2026-12-26 — P0028 (proposition documentaire). Fusion des deux journaux, sans perte des informations saisies auparavant. Ce fichier est le journal chronologique unique des patchs et de leurs relations aux diagnostics, chantiers, sous-chantiers et anomalies. Il est destiné à la consultation humaine, aux recherches ciblées et, ultérieurement, à une ingestion structurée par MasterData (non implémentée).

## Préambule et conventions de lecture

- Une section de niveau 2 par identifiant de patch (révision réelle incluse). Un même patch peut être associé à plusieurs Dxx, sous-chantiers et Exxxx. Les références d'index historiques et les anomalies simplement citées ne sont pas assimilées à des corrections. DOC = documentaire, hors identifiant Dxx. Le titre indexe la nature, les Dxx (identifiants communs chantier/diagnostic), les sous-chantiers, les Exxxx, la date et l'objet ; les champs détaillés suivent. Les titres historiques d'origine sont des sous-sections : leur statut décrit l'événement de l'époque, pas son état actuel.
- Un patch proposé puis publié conserve les deux étapes. Ne pas attribuer une date de déploiement à partir d'une simple date de commit. Dates de commit en UTC ; date d'application, date de validation, date de push et environnement sont consignés séparément lorsque connus. Ne pas inventer les données absentes.
- Version publiée de départ du cycle : `v0.1.0-alpha-4`. Cible du socle local : `v0.1.0-alpha-5`, non déclarée publiée par ce journal. D20, D21, D22, D19b et les horizons LLM conservent leurs cibles prévisionnelles ou à arbitrer dans les documents de référence. Une publication de commit sur dev ne crée pas un tag.
- Le référentiel stable est [CHANTIER_INDEX.md](CHANTIER_INDEX.md). Les priorités, critères et orientations restent dans [CARNET_ROUTE.md](CARNET_ROUTE.md) pour le moment ; les chantiers en cours ont leur fichier propre. Depuis P0029, les informations de version publiées et de compatibilité sont regroupées dans la section [Versions publiées — inventaire historique](#versions-publiées--inventaire-historique) de ce journal, sans confondre un tag publié avec un patch.
- Toute ancienne formulation ou preuve transférée est conservée à sa place sous le patch concerné ; les blocs « Historique avant Pxxxx » sont des états anciens non actifs. Les balises de provenance donnent le fichier, les lignes d'origine, le décalage de niveau des titres et le SHA-256 du texte avant déplacement. La base figée des sources est [6020e3dbedb705afb00baee40a75d7864dcd952d](https://github.com/Poparnassus30/MasterLib/commit/6020e3dbedb705afb00baee40a75d7864dcd952d). Les anciens noms de fichiers et renvois dans les blocs transférés sont gardés comme témoignages de leur époque.
- Le nouveau format doit permettre une extraction sélective par patch, Dxx, sous-chantier ou Exxxx. La stratégie de contexte n'est pas refondue ici. Le manifeste conserve provisoirement la sélection limitée aux deux dernières sections du journal et propose séparément l'extrait facultatif « Versions publiées — inventaire historique » ; aucune injection intégrale de cet historique n'est demandée.

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 1-6 | decalage-titres: 1 | sha256: fd68ea01fc26cb2b1bc5c9469b4522d533c1ea483148fa0ae9f727a47eda1b85 -->

#### Note de mise à jour du 24/12/2026, ici on publie les modifications liés au patch et au réference de chantier
### les fichiers "HISTORIQUE" contienne que des info de versionning de patch par chantier
### Ils ne sont donc pas utilisé pour généré des contexts , ou alors on definit un niveau de context.


<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 37-40 | decalage-titres: 1 | sha256: 35f3cc76236c95e45139ce971fde5c7d81d772656316ef92b4b21cd599ff6146 -->
### Modèle de journal à compléter pour les prochains patchs

Un événement daté par étape : proposition, vérification isolée, résultat utilisateur, publication. Indiquer Pxxxx/révision/Dxx, bases exactes, objet et fichiers, tests exécutés ou exclus, preuves, limites, commits signés des deux dépôts, relation aux erreurs et version cible, puis suite. Les anciens événements restent lisibles jusqu’au tag ; après archive vérifiée, une synthèse remplace les détails résolus sans réutiliser les identifiants.

<!-- fin-source -->

## Versions publiées — inventaire historique

2026-12-26 — P0029 (proposition documentaire). Transfert intégral de VERSIONS_SUIVI.md vers ce journal. Les tags, dates de tagger, SHA, observations de compatibilité inter-dépôts et réserves sont conservés dans le texte d'origine ci-dessous. Les quatre tags y sont recensés à la date historique de vérification du 19/12/2026 ; ce transfert ne crée ni tag ni nouvelle preuve de validation. Les futures publications sont consignées dans cette section sous leur identifiant de tag exact, sans inventer de Pxxxx ; les déploiements, si documentés, portent leur date/heure, environnement, version, description et preuve. Git reste la référence pour les tags et leurs signatures.

Le texte transféré est conservé comme preuve datée, avec ses anciens renvois. Pour les patchs publiés, consulter les sections Pxxxx de ce journal ; pour les priorités, le [carnet de route](CARNET_ROUTE.md). Les réserves de compatibilité (notamment alpha.3), les limites et les règles de publication restent consultables ; ne pas assimiler tag signé et validation fonctionnelle.

<!-- source: VERSIONS_SUIVI.md | lignes: 1-43 | decalage-titres: 2 | sha256: 48150b03f95d146dadd10a86ed009a24d43f761826cb83afea03c422d8c09d90 -->
### Suivi des versions — MasterLib

2026-12-19 — P0008-r2 : document propre à MasterLib. Les observations et références croisées antérieures restent des preuves datées ; les évolutions métier relèvent du dépôt ReineRouge.

2026-12-19 — Inventaire vérifié sur GitHub des tags annotés existants. Tous les tags listés ont une signature vérifiée par GitHub. Les noms sont repris exactement, y compris les différences de ponctuation. Les dates de publication ci-dessous proviennent des taggers (UTC) ; elles correspondent au même jour en Europe/Paris. Ne jamais déduire une fonctionnalité validée du seul nom d’un tag.

| Tag | Date | MasterLib — commit ciblé | ReineRouge — commit ciblé | Périmètre / preuve |
| --- | --- | --- | --- | --- |
| `v0.1.0-alpha.1` | 2026-11-19 | [`3bd2dc2`](https://github.com/Poparnassus30/MasterLib/commit/3bd2dc2d09ddfde22e28f4b526550a27a4b52953) | Aucun tag de ce nom | Message : état après intégration des historiques des modules. |
| `v0.1.0-alpha.2` | 2026-11-20 | [`ffefd08`](https://github.com/Poparnassus30/MasterLib/commit/ffefd08bc6c87b76ed7283a639b98427c76d23b5) | Aucun tag de ce nom | Message de version uniquement ; périmètre fonctionnel à documenter si nécessaire. |
| `v0.1.0-alpha.3` | 2026-12-12 | [`f10cd83`](https://github.com/Poparnassus30/MasterLib/commit/f10cd831dbe8800ba73bfd86cb3905dc3eb0e606) | [`3a8ffcf`](https://github.com/Poparnassus30/reinerouge/commit/3a8ffcf275634268eef35d92e07b452064dfcfbe) | Tags signés ; voir réserve de référence croisée ci-dessous. |
| `v0.1.0-alpha-4` | 2026-12-17 | [`17418d4`](https://github.com/Poparnassus30/MasterLib/commit/17418d4ab019c3f33fa8cb07c5d90848a29def84) | [`e071dd4`](https://github.com/Poparnassus30/reinerouge/commit/e071dd4a28016ff60d6531cfcc33dde92c8654ea) | Références croisées exactes dans les messages signés ; [diagnostic figé](../archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md). |

Pour alpha.3, le message du tag ReineRouge indique une validation avec MasterLib `71358bb`, alors que le tag MasterLib `v0.1.0-alpha.3` vise `f10cd83`. Noter l’écart de références sans conclure à une incompatibilité ni modifier les tags. La validation exacte de cette ancienne paire n’est pas réétablie par cet inventaire.

#### État de développement depuis alpha-4

- P0001 est publié sur `dev` : MasterLib `6b4ab4969ab692b2af8aea437c12705a3577edb7`, ReineRouge `80d12270d3b5b9ac608ed4afad08d558da3e1e8d`. Réorganisation documentaire uniquement ; voir [suivi des patchs](SUIVI_PATCHS.md).
- `v0.1.0-alpha-5` n’existe dans aucun des deux dépôts à la date de vérification. La cible reste à confirmer selon le [carnet de route](CARNET_ROUTE.md). Aucune nouvelle version ne résulte de P0002.

#### Publication suivante

Avant un nouveau tag MasterLib : fixer le périmètre, vérifier les tests et limites, préparer et vérifier l’archive locale, consigner le tag signé et les SHA/versions des consommateurs réellement testés. Un tag ReineRouge distinct n’est nécessaire que si son cycle de publication le justifie. Après archive vérifiée, alléger selon la [méthode documentaire](../methodes/METHODE_DOCUMENTATION.md).

#### Historique de l’ouverture du document

> ["
>
> 2026-12-18 — Point de départ : `v0.1.0-alpha-4` ; la cible alpha suivante n’est pas publiée par P0001-r2. Les preuves et références de la version de départ sont dans le [diagnostic archivé](../archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md) et le [carnet de supervision](CARNET_ROUTE_SUPERVISION_WEB.md).
>
> À consolider : inventaire des tags vérifiés, commits associés des deux dépôts, périmètres, résultats, limites et liens d’archives. À chaque nouveau tag, archiver avant d’alléger les documents actifs conformément à la [méthode documentaire](../methodes/METHODE_DOCUMENTATION.md).
>
> "]

#### Historique antérieur à P0008-r2 (non actif)

> ["
> # Suivi des versions
> "]

> ["
> Avant tout nouveau tag : fixer le périmètre, vérifier les tests et les limites, préparer et vérifier l’archive du cycle, contrôler les deux révisions associées, puis consigner les messages croisés signés et leurs références. Après archivage vérifié, alléger les documents actifs selon la [méthode documentaire](../methodes/METHODE_DOCUMENTATION.md). Mettre à jour ce registre avec les SHA et preuves vérifiés après publication.
> "]
<!-- fin-source -->

## P0001-r2 | DOC | D : — | Sous : — | E : — | 2026-12-18 UTC | Réorganisation documentaire et création des index

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-18 23:00:38 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [6b4ab4969ab692b2af8aea437c12705a3577edb7](https://github.com/Poparnassus30/MasterLib/commit/6b4ab4969ab692b2af8aea437c12705a3577edb7).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 1-12 | decalage-titres: 2 | sha256: c5429f057bed635ada533b1d1f201d98763d9b3fba279df0b05473e08fd7cff9 -->
### Suivi des patchs

2026-12-18 — Ouverture du journal Pxxxx. L’historique antérieur reste intégralement disponible dans le [journal des commits du carnet de supervision](CARNET_ROUTE_SUPERVISION_WEB.md#journal-des-commits).

| Patch | Révision | Objet | État |
| --- | --- | --- | --- |
| P0001 | r2 | Reclassement de `docs/` et création des index ; remplace la proposition r1 non publiée. | Proposé ; application et retour à la base contrôlés sur copies isolées. Validation et publication par Nicolas à confirmer. |

Bases de P0001-r2 : MasterLib `fab22ac741981bbe7f901b5c06582b1c41d57378`, ReineRouge `994cd1f851f2c49c8379cd8319c3cc60525ac667`. Aucun changement fonctionnel. La première proposition P0001 (r1) contenait une analyse détaillée à reprendre au prochain chantier documentaire ; ne pas appliquer les deux révisions.

À compléter au prochain patch : journal détaillé, état des Dxx, preuves et commits de publication de cette réorganisation, puis évolution selon la [méthode de patching](../methodes/METHODE_PATCHING.md).

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 13-23 | decalage-titres: 1 | sha256: 41505c14c869161938393c6cc99706cbfe8d2972d67ec405439c1aca82b14898 -->
### 2026-12-19 — P0001-r2 publié et vérifié

La proposition du 18 décembre ci-dessus est conservée. Le contrôle GitHub du 19 décembre établit les signatures, parents et arbres ci-dessous :

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`6b4ab49`](https://github.com/Poparnassus30/MasterLib/commit/6b4ab4969ab692b2af8aea437c12705a3577edb7) | `fab22ac741981bbe7f901b5c06582b1c41d57378` | `ba638be9f06b432844010e99bf03f219c1901c8e` | 2026-12-18 23:00:38 |
| ReineRouge | [`80d1227`](https://github.com/Poparnassus30/reinerouge/commit/80d12270d3b5b9ac608ed4afad08d558da3e1e8d) | `994cd1f851f2c49c8379cd8319c3cc60525ac667` | `5f2e3f3b4fe48c8137d0ad0f078c9827bf5f27e4` | 2026-12-18 23:00:16 |

Les arbres publiés correspondent exactement aux arbres reconstruits par application de P0001-r2. Les signatures sont vérifiées dans GitHub ; les 14 documents communs, l’archive et les fichiers techniques conservés correspondent aux patchs testés. Nicolas a publié les deux commits. P0001 est donc publié et contrôlé ; aucune modification de code ni nouveau tag. Les arbres exacts constituent la base P0002.

<!-- fin-source -->

## P0002 | DOC | D : D01–D18 | Sous : — | E : E0001 à E0007 (registre) | 2026-12-18 UTC | Consolidation des diagnostics, erreurs et suivi

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-18 23:35:09 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [851bfba8bdd8b9c00ba4237ec90a1d3fa995275a](https://github.com/Poparnassus30/MasterLib/commit/851bfba8bdd8b9c00ba4237ec90a1d3fa995275a).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 24-36 | decalage-titres: 1 | sha256: b9136290d8c363d36cb2a42ca3b0a94783c5560e4fb61692aad574ace6c54498 -->
### 2026-12-19 — P0002 / DOC, consolidation de l’état courant

| Étape | État / preuve |
| --- | --- |
| Préparation | Intégration de l’analyse vérifiée du 18 décembre, consolidation de D01–D18, premier registre E0001–E0007, inventaire des tags signés, mise à jour des descriptions et de l’autorité du carnet général. |
| Bases | MasterLib `6b4ab4969ab692b2af8aea437c12705a3577edb7` ; ReineRouge `80d12270d3b5b9ac608ed4afad08d558da3e1e8d`. |
| Périmètre | Uniquement six documents et l’index `docs/README.md`. Préserver l’ancien carnet complet (seul un renvoi daté est ajouté), les archives et toutes les sources. |
| Vérification isolée | Application, vérification des arbres, diff, liens documentaires, synchronisation des documents communs et réversion du patch sur copie de la base exacte. Aucun nouveau test runtime : le code n’a pas changé. |
| Validation / publication | À confirmer par Nicolas ; vérifier les commits signés sur GitHub après push et consigner le résultat ultérieurement. |
| Suite | Consolider les méthodes et règles, cartographie et documents spécialisés prioritaires, puis générateur de contexte et validation de la reprise avant D17. |

Les 52 tests réussis, trois non exécutés et l’essai réel de ReineRouge correspondent à la revue du 18 décembre ; consulter [ANALYSE_CODE.md](../analyse_code/ANALYSE_CODE.md) pour les limites. Aucun chantier fonctionnel n’est clos par P0002.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 41-49 | decalage-titres: 1 | sha256: 4a6b564a7111cde94c1ed2d5a25092b730cce62e0be410d9c2f3ebc9715fd3b7 -->
### 2026-12-19 — P0002 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`851bfba`](https://github.com/Poparnassus30/MasterLib/commit/851bfba8bdd8b9c00ba4237ec90a1d3fa995275a) | `6b4ab4969ab692b2af8aea437c12705a3577edb7` | `63052bad6f8477fd52a88fe3460ec164b2f1acd7` | 2026-12-18 23:35:09 |
| ReineRouge | [`b842ba1`](https://github.com/Poparnassus30/reinerouge/commit/b842ba1b68a2108543c4b6b2f8b5583b3e17cc0e) | `80d12270d3b5b9ac608ed4afad08d558da3e1e8d` | `7366207935e4fa9a710469bff84eed02f49466c8` | 2026-12-18 23:34:58 |

Les signatures GitHub sont vérifiées et les arbres publiés correspondent exactement aux patchs testés. Nicolas a confirmé le push. P0002 est publié et contrôlé : sept documents par dépôt, aucune source ou archive modifiée, aucun nouveau tag ni diagnostic fonctionnel clos. Cette preuve complète les entrées précédentes sans les effacer.

<!-- fin-source -->

## P0003 | DOC | D : — | Sous : — | E : — | 2026-12-18 UTC | Méthodes de patching, documentation, validation et règles

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-18 23:50:23 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [cb3426290cbc546e040a052584b844bce22c5581](https://github.com/Poparnassus30/MasterLib/commit/cb3426290cbc546e040a052584b844bce22c5581).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 50-60 | decalage-titres: 1 | sha256: ab7fd51fc383dbc4ad798dfc61b8060cb13e38d371a20ba33cd8169d687deefb -->
### 2026-12-19 — P0003 / DOC, méthodes et règles

| Étape | État / preuve |
| --- | --- |
| Préparation | Consolider les méthodes générales de patch, documentation et validation, les règles de développement et les règles propres à chaque projet, puis l'index et le point de reprise. |
| Bases | MasterLib `851bfba8bdd8b9c00ba4237ec90a1d3fa995275a` ; ReineRouge `b842ba1b68a2108543c4b6b2f8b5583b3e17cc0e`. |
| Périmètre | Cinq fichiers dans `docs/methodes/` par dépôt, `docs/README.md`, `docs/suivi/CARNET_ROUTE.md`, `docs/suivi/SUIVI_PATCHS.md` ; aucune modification de sources, configuration, tests ou archives. |
| Contrôles | Diff, application et réversion sur base reconstruite exacte, vérification des liens et synchronisation des documents communs. Aucun nouveau test runtime pour ce patch documentaire. |
| Validation / publication | À confirmer par Nicolas. Après push, vérifier les commits signés et leurs arbres. |
| Suite | Cartographie et index techniques ciblés, puis définition et réalisation du générateur de contexte IA, avant D17. |

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 61-69 | decalage-titres: 1 | sha256: 7612a898dfbbabb41dc18952ed8d38639845d4bfd0e3b0eebdf362f97558ca5d -->
### 2026-12-19 — P0003 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`cb34262`](https://github.com/Poparnassus30/MasterLib/commit/cb3426290cbc546e040a052584b844bce22c5581) | `851bfba8bdd8b9c00ba4237ec90a1d3fa995275a` | `dfe923ef479c58e7d88d72d0d67ba33726311778` | 2026-12-18 23:50:23 |
| ReineRouge | [`212abc0`](https://github.com/Poparnassus30/reinerouge/commit/212abc005c96f26c5093aebe11ab636e2b9e5af4) | `b842ba1b68a2108543c4b6b2f8b5583b3e17cc0e` | `2ce8897dfba484e313bc3223bff0a7defda70ec5` | 2026-12-18 23:50:19 |

Nicolas a confirmé le push ; signatures vérifiées, arbres identiques aux patchs testés. Huit documents par dépôt ; aucun Dxx fonctionnel clos. P0003 est publié et vérifié.

<!-- fin-source -->

## P0004 | DOC | D : D01–D18 | Sous : — | E : — | 2026-12-19 UTC | Architecture, fiches et index de lecture

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-19 00:00:48 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [0a359d644d1e0efc7e269681f224a0a2b52f592d](https://github.com/Poparnassus30/MasterLib/commit/0a359d644d1e0efc7e269681f224a0a2b52f592d).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 70-80 | decalage-titres: 1 | sha256: 1cae2bfc2fc2163f9b98a1130aa590b0a9573d3bd7773da56def70008fed2515 -->
### 2026-12-19 — P0004 / DOC, cartographie et index technique

| Étape | État / preuve |
| --- | --- |
| Préparation | Architecture globale, index D01–D18 vers sources et tests, fiches de composants et actualisation des descriptions obsolètes du guide d'intégration. |
| Bases | MasterLib `cb3426290cbc546e040a052584b844bce22c5581` ; ReineRouge `212abc005c96f26c5093aebe11ab636e2b9e5af4`. |
| Périmètre | `docs/analyse_code/ARCHITECTURE.md`, nouvel `INDEX_CHANTIERS.md`, fiches dans `docs/technique/`, index et suivi. Le guide existant reçoit uniquement des corrections/nuances datées ; les contrats détaillés D03/D04/D05/D07 ne changent pas. |
| Contrôles | Chemins sources/tests vérifiés dans les arbres, liens documentaires, application et réversion sur copies exactes, synchronisation des documents communs, absence de changement de code et d'état Dxx. Aucun nouveau test runtime. |
| Validation / publication | À confirmer par Nicolas ; vérifier commits et arbres après push. |
| Suite | Définir les profils de contexte et les priorités, implémenter puis valider le générateur et point d'entrée IA ; ensuite D17. |

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 81-89 | decalage-titres: 1 | sha256: 09c17beef05da165170005e16beb623d098f65bcfb1ab7bfa53bb2c5ca6cc542 -->
### 2026-12-19 — P0004 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`0a359d6`](https://github.com/Poparnassus30/MasterLib/commit/0a359d644d1e0efc7e269681f224a0a2b52f592d) | `cb3426290cbc546e040a052584b844bce22c5581` | `910f1e0fb5d8e80ac068c8c93d438557c0b592fd` | 2026-12-19 00:00:48 |
| ReineRouge | [`6ee7af3`](https://github.com/Poparnassus30/reinerouge/commit/6ee7af314593111345a6681217cafdf305a9a40a) | `212abc005c96f26c5093aebe11ab636e2b9e5af4` | `82a83befc7275d44439567a92171e1433db986f0` | 2026-12-19 00:00:44 |

Signatures vérifiées et arbres identiques aux patchs testés. Nicolas a confirmé le push : P0004 publié.

<!-- fin-source -->

## P0005 | CODE + DOC | D : D19 | Sous : D19.fondations | E : — | 2026-12-19 UTC | Générateur autonome MasterContext

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-19 10:39:57 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [47eeff7f0e1f0fa9bdcaf1ca5b95bdcf50705b0c](https://github.com/Poparnassus30/MasterLib/commit/47eeff7f0e1f0fa9bdcaf1ca5b95bdcf50705b0c).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 90-101 | decalage-titres: 1 | sha256: 4140677a99c42870c911040d91936ff9b3f8275c6bd7a175e2b22fa87bdb60cf -->
### 2026-12-19 — P0005 / CTX, générateur autonome

| Étape | État / preuve |
| --- | --- |
| Objet | Moteur MasterContext indépendant, configuration explicite, export Markdown/JSON et entrée AGENTS.md ; inscription du module futur D19 après D09, sans réordonner les travaux. |
| Bases | MasterLib `0a359d644d1e0efc7e269681f224a0a2b52f592d` ; ReineRouge `6ee7af314593111345a6681217cafdf305a9a40a`. |
| Périmètre | MasterLib : nouveau package `src/mastercontext/`, script et tests ciblés, manifestes, documentation ; ReineRouge : manifeste, entrée AGENTS.md, exclusion de la sortie et suivi. Aucun changement de code runtime existant ni de configuration métier. |
| Validation locale | Six tests unitaires avec dépôts Git temporaires réussis ; génération combinée générale, D17 et D19, exports JSON/Markdown, sortie non suivie et budget contrôlés sur copies isolées. Aucun test runtime supplémentaire. |
| Publication | À confirmer par Nicolas ; vérifier les commits signés et la reprise vierge après push. |
| Suite | Vérifier le contexte généré, améliorer la documentation ciblée si nécessaire, D17. D19 différé. |


<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 102-110 | decalage-titres: 1 | sha256: 9a776f3bdda1aa1a079a916fbc8de0e012d5139a9d8317116c3aa44f08041872 -->
### 2026-12-19 — P0005 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`47eeff7`](https://github.com/Poparnassus30/MasterLib/commit/47eeff7f0e1f0fa9bdcaf1ca5b95bdcf50705b0c) | `0a359d644d1e0efc7e269681f224a0a2b52f592d` | `c8e65ffb77bd2a0e7b1f7478ffa3947f81352e26` | 2026-12-19 10:39:57 |
| ReineRouge | [`26eae8d`](https://github.com/Poparnassus30/reinerouge/commit/26eae8d1c633359f687b63f8a0e37aac659a9f7f) | `6ee7af314593111345a6681217cafdf305a9a40a` | `842cfe034c5f4b18e94b9a9032d0f772688d27f2` | 2026-12-19 10:40:14 |

Signatures GitHub valides ; arbres identiques aux copies testées. MasterLib : 14 fichiers (+753/-11) ; ReineRouge : 7 (+186/-11). Publication confirmée ; la reprise vierge reste à valider.

<!-- fin-source -->

## P0006 | DOC | D : D19 | Sous : D19.fondations | E : — | Index avant/référence : D09, D17 | 2026-12-19 UTC | Protocole documentaire et optimisation de sélection IA

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-19 11:03:46 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [e690b5a9c474785031b14a9a4c5d50571fa3e1b3](https://github.com/Poparnassus30/MasterLib/commit/e690b5a9c474785031b14a9a4c5d50571fa3e1b3).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 111-133 | decalage-titres: 1 | sha256: b1273d0d0d987d4859d731ab45224614674b6595d79b823d63ceae91b0ae59cc -->
### 2026-12-19 — P0006 / DOC, protocole documentaire

| Étape | État / preuve |
| --- | --- |
| Objet | Référence unique par type d'information, opérations documentaires, guide lisible et bilan documentaire obligatoire ; conserver les contenus historiques datés. |
| Bases | MasterLib `47eeff7f0e1f0fa9bdcaf1ca5b95bdcf50705b0c` ; ReineRouge `26eae8d1c633359f687b63f8a0e37aac659a9f7f`. |
| Validation locale | Application/réversion sur copies exactes, liens, inventaire et conservation des descriptions, répliques communes, D01–D19 inchangés ; six tests MasterContext et génération des profils dans le budget standard. Aucun test runtime supplémentaire. |
| Publication | À confirmer par Nicolas ; vérifier les commits signés et la reprise vierge. |
| Suite | D17 après validation de la reprise ; D19 différé, ordre Dxx inchangé. |

#### Bilan documentaire P0006

| Document(s) | Action | Raison |
| --- | --- | --- |
| `AGENTS.md`, `docs/README.md` | Modification, deux dépôts | Points d'entrée, orientation ; historiques du README conservés dans le même fichier. |
| `METHODE_DOCUMENTATION.md`, `METHODE_PATCHING.md` | Modification, deux dépôts | Protocole et matrice, bilan obligatoire et lecture sélective. |
| `CARNET_ROUTE.md`, `SUIVI_PATCHS.md` | Modification, deux dépôts | P0005 vérifié, P0006 proposé ; états Dxx préservés. |
| `ARCHITECTURE.md` | Modification, deux dépôts | Situer MasterContext hors runtime et distinguer le futur MasterDoc, sans changement fonctionnel. |
| `technique/mastercontext/MASTERCONTEXT.md`, `technique/mastermodule/MASTERDOC.md` | Modification, MasterLib | Moteur publié, séparation mémoire/contexte, horizon MasterDoc. |
| Règles de développement, validation, analyse du code et erreurs, index Dxx, autres fiches techniques, versions, archives | Inchangé | Aucun nouveau constat, changement de contrat, règle de développement ou tag. |
| `context.json` | Modification, deux dépôts | Conserver règles obligatoires et cartographie globale ; rendre le tableau des composants facultatif pour préserver le budget des diagnostics. |


<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 134-142 | decalage-titres: 1 | sha256: ad11a8372b0b3db10350bb1d8a8871c4b5d544455f03e71d834a7c6c1bb71264 -->
### 2026-12-19 — P0006 publié et vérifié ; reprise inter-LLM

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`e690b5a`](https://github.com/Poparnassus30/MasterLib/commit/e690b5a9c474785031b14a9a4c5d50571fa3e1b3) | `47eeff7f0e1f0fa9bdcaf1ca5b95bdcf50705b0c` | `1338f4e90c5668bc91c41f2a79f6a5d7e5c3409b` | 2026-12-19 11:03:46 |
| ReineRouge | [`e3a5ffb`](https://github.com/Poparnassus30/reinerouge/commit/e3a5ffba0129e92aceac2fad626f0a3b57931eb7) | `26eae8d1c633359f687b63f8a0e37aac659a9f7f` | `da6cc8c6ccd43e6b38e76d10841fdb95f34635e1` | 2026-12-19 11:03:54 |

Signatures vérifiées ; arbres Git identiques aux copies de vérification du patch P0007. Gemini a reçu le contexte D17 du 19/12 11:07:12 UTC et le prompt de reprise : architecture, priorités, méthode, sources et écart de SHA correctement identifiés. Imprécisions : D19 ≠ MasterDoc ; Pyreverse opérationnel ≠ constamment actif ; traitement métier de ReineRouge encore non implémenté. Reprise documentaire validée par l'échange avec Nicolas, pas la fiabilité des patchs produits par Gemini.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 7-17 | decalage-titres: 1 | sha256: 2d1a89a1da9570e6d43ea1cb00b39f834340e522f32c86f99ae1ce6831f0d8ef -->
### Historique P0006 — information remplacée
> ["

> | D17 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterlib/MASTERLIB.md) | `src/masterbus/broker.py`, `src/masterbus/trace.py`, `src/masterbus/client.py`, `src/masterihm/service_ihm.py`, `src/masterihm/web/snapshot_feed.py`, `src/masterihm/web/trace_feed.py`, `src/masterihm/web/server.py`, `src/masterihm/web/app.js`, `src/masterihm/web/trace.js`, `src/masterihm/web/uml.py`, `src/masterihm/web/uml.js`, `src/mastermodule/controller.py`, `src/mastermodule/module/module_pyreverse/main.py`, `RR:src/app.py` | `tests/test_masterbus_trace.py`, `tests/test_web_trace.py`, `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`. Mesurer avant de modifier ; tests existants ne sont pas un benchmark. Voir cadrage D17 dans le carnet. |

> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. Contrat générique à concevoir ; compatibilité Pyreverse. |

> "]



<!-- fin-source -->

## P0007 | CODE + DOC | D : D17 | Sous : D17.instrument | E : — | Index avant/référence : D09 | 2026-12-19 UTC | Benchmark autonome, règles architecture et préparation D17

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-19 12:31:39 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [ed3c413efe73b32f70a7e18753591423773b81f9](https://github.com/Poparnassus30/MasterLib/commit/ed3c413efe73b32f70a7e18753591423773b81f9).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 143-162 | decalage-titres: 1 | sha256: 1de5f14c4ac93f8d4908e2ec23ecfb06984d3d3d4cd7aee432f42a75cf30d656 -->
### 2026-12-19 — P0007 / D17, instrument autonome Benchmark

| Étape | État / preuve |
| --- | --- |
| Objet | Classification outils/modules versus services ; Benchmark autonome dans son emplacement final, aucun manifeste avant D09. Instrument passif PID/descendants, rapport JSON, lecture facultative du snapshot existant ; aucune optimisation. |
| Bases | MasterLib `e690b5a9c474785031b14a9a4c5d50571fa3e1b3` ; ReineRouge `e3a5ffba0129e92aceac2fad626f0a3b57931eb7`. |
| Contrôles | Cinq tests Benchmark (processus réels, CLI source, projection, sortie, absence du catalogue) ; six tests MasterContext ; essai réel isolé de 4 relevés, 4 GET snapshot réussis, arrêt propre ; aucun benchmark de charge validé. |
| Suite | Campagne D17 sur instance isolée : repos, Rich, web trace OFF/ON, clients, jobs, charge/retour repos ; mesures internes/externes, conditions et résultats. |
| Publication | À confirmer par Nicolas ; pas de tag ni de validation fonctionnelle D17 déclarés. |

#### Bilan documentaire P0007

| Document(s) | Action | Raison |
| --- | --- | --- |
| `REGLES_MASTERLIB.md`, `MASTERMODULE.md`, `MASTERLIB.md` | Modification MasterLib | Classification, double mode et référence de l'instrument. |
| `context.json` | Modification deux dépôts | D17 : paramètres obligatoires, preuves historiques détaillées facultatives au budget ; fiche Benchmark ajoutée côté MasterLib. |
| `technique/mastermodule/benchmark/BENCHMARK.md` | Ajout MasterLib | Contrat autonome, utilisation, limites et phases D17. |
| `ARCHITECTURE.md`, `INDEX_CHANTIERS.md`, `CARNET_ROUTE.md`, `SUIVI_PATCHS.md`, `README.md` | Modification deux dépôts | Situer Benchmark, indexer sources/tests, consigner P0006/reprise/P0007 et D09. |
| Analyses de code et erreurs, autres fiches/règles/méthodes, versions, archives | Inchangé | Aucun nouveau défaut runtime ni contrat actif, mesure de référence ou tag ; seules règles MasterLib et préparation D17 évoluent. |

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 163-171 | decalage-titres: 1 | sha256: 0d6cdc5ea5a59adcb499d6c5ebcbc00ece4ebaff575657004a435e037e376ec7 -->
### 2026-12-19 — P0007 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`ed3c413`](https://github.com/Poparnassus30/MasterLib/commit/ed3c413efe73b32f70a7e18753591423773b81f9) | `e690b5a9c474785031b14a9a4c5d50571fa3e1b3` | `2bb92bcd6942cc7b86719736f1f42237c4067735` | 2026-12-19 12:31:39 |
| ReineRouge | [`6564868`](https://github.com/Poparnassus30/reinerouge/commit/65648681c58a2b6e6fa1c99ef5cf9637000c03fc) | `e3a5ffba0129e92aceac2fad626f0a3b57931eb7` | `a90d3b72108835cb164e60e88a72a8fc0c4d3033` | 2026-12-19 12:32:09 |

Signatures vérifiées ; arbres Git identiques aux copies de vérification du patch P0007. Nicolas a transmis le rapport autonome ThinkPad : 5 relevés complets, 0 erreur ; durée observée 4,008 s pour 5 s demandées (échantillonnage à t=0). Voir [fiche Benchmark](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/benchmark/BENCHMARK.md). D17 reste ouvert.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 18-29 | decalage-titres: 1 | sha256: 6eef98808b662113c1f8cf49b774eaf2c3623afdfce1575318b676e7382dc227 -->
### Historique P0007 — texte remplacé par P0008



> ["

> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. Contrat générique à concevoir ; compatibilité Pyreverse.  Double exécution depuis les sources et en mode intégré ; admission Benchmark à valider. |

> "]



<!-- fin-source -->

## P0008-r2 | DOC | D : D09 | Sous : D09a, D09b (cadrage) | E : — | Index avant/référence : D09, D16 | 2026-12-19 UTC | Contrat app_core/modules et séparation des documents propriétaires

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-19 13:41:08 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [f0d537b085f205d1342f8c1b6a1fe12b1efe2146](https://github.com/Poparnassus30/MasterLib/commit/f0d537b085f205d1342f8c1b6a1fe12b1efe2146).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 172-187 | decalage-titres: 1 | sha256: c26526785ab02d580f4562328fb2189eca29850f471eb2f8c467753fa45843ca -->
### 2026-12-19 — P0008-r2 / DOC, propriété documentaire et contrat app_core/modules

P0008 initial suspendu avant application ; P0008-r2 le remplace. Bases exactes P0007 : MasterLib `ed3c413efe73b32f70a7e18753591423773b81f9` ; ReineRouge `65648681c58a2b6e6fa1c99ef5cf9637000c03fc`. Aucun changement de code ni activation. Désormais journal propriétaire MasterLib ; les références communes P0001–P0007 sont conservées et le [journal ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/dev/docs/suivi/SUIVI_PATCHS.md) devient indépendant.

- Règles : autonomie, usage manuel/programmatique (Kernel/app_core/autre client autorisé), catalogue/aide déclaratifs, même moteur, supervision et droits. Contrat public app_core créé ; récupération de contexte différée D19, non implémentée.
- Suite : D09a avant la campagne D17 ; D01/D02/D18 puis D08/D09b/D10 ; D19 après D09 complet.
- Contrôles : Diff limité à docs, aucune archive de tag modifiée ; quatre méthodes/règles communes identiques. Application/réversion sur arbres P0007 ; six tests MasterContext et génération des contextes général/diagnostics ciblés sur copies isolées. Les signatures et têtes P0007 ont été vérifiées ; aucun essai runtime ni publication P0008-r2.
- Publication : à confirmer par Nicolas, aucun tag.

#### Bilan documentaire

- `METHODE_PATCHING`, `METHODE_DOCUMENTATION`, `METHODE_VALIDATION` : généralisation et responsabilité locale, communes ; `REGLES_DEVELOPPEMENT` inchangé.
- `REGLES_MASTERLIB`, nouveau `REGLES_APP_CORE`, fiches `MASTERMODULE`, `BENCHMARK`, `MASTERCONTEXT`, `MASTERLIB`, `UTILISER_MASTERLIB` : règles et contrats du socle, preuve terrain, validation spécifique, contexte consommateur futur.
- `CARNET_ROUTE`, `INDEX_CHANTIERS`, `ANALYSE_CODE`, `ARCHITECTURE`, `ANALYSE_ERREUR`, `SUIVI_VERSIONS`, `SUIVI_PATCHS`, `README`, `context.json` : propriété locale, planning et navigation ; preuves historiques conservées, configuration de sélection distincte.
- Anciennes archives/carnets de supervision, autres fiches, code, tests et packaging inchangés ; pas de nouvelle implémentation ou publication de version.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 188-191 | decalage-titres: 1 | sha256: 9d79c9388aa154767d7fcdf15339f224f7d6788810746387d1cf56d4e880f10e -->
### 2026-12-19 — P0008-r2 publié et vérifié

MasterLib `f0d537b085f205d1342f8c1b6a1fe12b1efe2146` (parent `ed3c413efe73b32f70a7e18753591423773b81f9`, arbre `096d6362d2cad3ef19c78b5305d8201ac3d0f838`). ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` (parent `65648681c58a2b6e6fa1c99ef5cf9637000c03fc`, arbre `59c3b4ca490e0e1464b705437434e60bf9ce026b`). Signatures valides et arbres identiques aux copies vérifiées. Séparation documentaire actée ; aucune mise à jour de ReineRouge pour P0009.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 30-45 | decalage-titres: 1 | sha256: 526b8fc82cc74d26e846633b3f488aec5f74fb612842f3027c53506dd624b643 -->
### Historique antérieur à P0008-r2 (non actif)



> ["

> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/masterboot/cli.py`, `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. D09a : découverte déclarative, aide/commande `master`, autonomie et admission générique ; tests Pyreverse et nouveau module. D09b : déclenchement automatique autorisé/politique ; contrat à concevoir. |

>

> | D16 | [ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/dev/docs/technique/reinerouge/REINEROUGE.md) | `RR:src/app.py`, `RR:main.py`, `src/masterbus/client.py`, `src/masterservice/masterservice.py` | Définir les contrats métier et l’instrumentation ; smoke test historique, pas de suite métier versionnée. |

> "]



<!-- fin-source -->

## P0009 | CODE + DOC | D : D09 | Sous : D09a | E : E0008 (préexistant, non corrigé) | Index avant/référence : D09 | 2026-12-19 UTC | Catalogue déclaratif, admission et Pyreverse autonome

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-19 14:04:51 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [bcbe6e8c22e18ef5551b70e2bf5178ecb1139f9f](https://github.com/Poparnassus30/MasterLib/commit/bcbe6e8c22e18ef5551b70e2bf5178ecb1139f9f).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 192-202 | decalage-titres: 1 | sha256: aab39d3ae01b2c8894f59e112f5e617f17303eda4d875f984d5cc8ba50aa878e -->
### 2026-12-19 — P0009 / D09a, socle déclaratif

Base MasterLib `f0d537b085f205d1342f8c1b6a1fe12b1efe2146`. Schéma v1, catalogue isolant les invalides, aide et routage manuels, validation programmatique indépendante à l’admission/runtime, chemins génériques, Pyreverse autonome. Aucun nouveau module livré/activé ; Benchmark sera admis après validation terrain. D08/D09b/D18 inchangés.

Contrôles : 66 tests avant (65 réussis, E0008), 74 après (73 réussis, même E0008, nœud DOT synthétique `__astroid_synthetic.mmap` dupliqué sur rapport full de la base), Python 3.12.16 / Pylint 4.2.0 / psutil 7.2.2 / Graphviz ; 8 nouveaux tests dont job Kernel réel CLI/client public et Pyreverse autonome. Roue installée hors dépôt, aide, vrai job et copie réussis. Vérification diff/réversion et contexte ciblé effectué sur copie isolée. Aucun nouveau tag ni validation ThinkPad ; publication par Nicolas.

#### Bilan documentaire

- `MASTERMODULE`, `MASTERBOOT`, `UTILISER_MASTERLIB`, `BENCHMARK` : contrat et étapes réelles ; `ANALYSE_CODE`, `ARCHITECTURE`, `INDEX_CHANTIERS`, `ANALYSE_ERREUR` : constats au SHA et E0008. `CARNET_ROUTE`, `SUIVI_PATCHS`, `README` : état et preuves.
- Règles/méthodes, context.json, versions, archives et autres fiches : inchangés ; aucun contrat de sécurité/cycle de vie modifié. ReineRouge inchangé.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 203-206 | decalage-titres: 1 | sha256: 9ec6c04d52084510802bd04cc26ef829a4168f4ea44302cdc9a3ae9dd0a2d790 -->
### 2026-12-19 — P0009 publié et vérifié

MasterLib [`bcbe6e8`](https://github.com/Poparnassus30/MasterLib/commit/bcbe6e8c22e18ef5551b70e2bf5178ecb1139f9f), parent `f0d537b085f205d1342f8c1b6a1fe12b1efe2146`, arbre `1bdef02a09b975cc0375bf3328a0f83b09aaaeb0`, 14:04:51 UTC. Signature GitHub valide, arbre identique au patch vérifié. Nicolas a confirmé le push et transmis les essais réels ThinkPad : aide source et installée, Pyreverse autonome avec l'interpréteur qui dispose de Pylint 4.2.0 (Python système sans Pylint : échec de dépendance, pas du contrat), diagramme DOT créé, puis `master pyreverse --source "$PWD" --format dot` : job `78397e50-50ce-4512-a7ed-7cee59b379f2` COMPLETED, origine user.manual, acteur CLI et relais Kernel, artefact et copie utilisateur. La provenance du mode autonome (job_id null, origin system.manual, actor_id unknown) utilise les valeurs historiques par défaut, pas une identification réelle ; amélioration à cadrer séparément. D09a : socle publié, preuve programmatique isolée ; validation terrain du second module dans P0010. ReineRouge inchangé ; aucun tag.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 46-57 | decalage-titres: 1 | sha256: 1299e78eae01f154192c6f63f3db451b6ec5803474af52a2edd48a9e439c4fe7 -->
### Historique avant P0009 (non actif)



> ["

> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/masterboot/cli.py`, `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. D09a : découverte déclarative, aide/commande `master`, soumission programmatique, autonomie et admission générique ; tests Pyreverse et nouveau module. D09b : déclenchement automatique autorisé/politique ; contrat à concevoir. |

> "]



<!-- fin-source -->

## P0010 | CODE + DOC | D : D09, D17 | Sous : D09a, D17.instrument | E : E0008 (préexistant) | Index avant/référence : D09 | 2026-12-19 UTC | Intégration déclarative de Benchmark

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-19 14:23:38 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [3952eb09910732663601140d26f041a835c184fa](https://github.com/Poparnassus30/MasterLib/commit/3952eb09910732663601140d26f041a835c184fa).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 207-219 | decalage-titres: 1 | sha256: bb1200bc70a3900e8bc9add03c2b02844b823e1d94492cfaf0e8985e33b3ce25 -->
### 2026-12-19 — P0010 / D17 et D09a, admission de Benchmark

Base MasterLib `bcbe6e8c22e18ef5551b70e2bf5178ecb1139f9f`. Manifeste v1 et adaptateur `execute` dans le module existant ; moteur de collecte/écriture partagé avec la CLI autonome, JSON privé et synthèse sur le bus. Le rapport intégré ajoute job_context et utilise le dossier de résultats imposé par le contrôleur. Aucun changement de MasterBoot, MasterKernel, MasterBus, MasterService, du framework MasterModule, des dépendances, de Pyreverse ou de ReineRouge. Le profil snapshot existant reste facultatif et authentifié ; aucun déclenchement automatique. Le mode intégré n'est pas la référence externe au repos.

Tests : six tests Benchmark réussis (collecte réelle, autonome sans PYTHONPATH, absence d'écrasement, projection nettoyée, paramètres, vrai Kernel CLI et client public, refus et échec, conservation du PID cible et copie privée). Suite complète avec full activé : base P0009 73/74, P0010 74/75 ; unique échec E0008 identique (lecture UML DOT full HTTP 404). Même Python 3.12.16 / Pylint 4.2.0 / psutil 7.2.2 / Graphviz. Roue installée hors dépôt : découverte automatique des deux modules, job Benchmark avec profil web réel (4/4 réponses HTTP réussies), rapport et copie, absence de jeton/chemin de l'endpoint dans les résultats ; fichier public refusé. Essais fonctionnels, pas mesures de référence du runtime ni validation d'annulation D18.

#### Bilan documentaire

- `BENCHMARK`, `MASTERMODULE`, `MASTERLIB`, `UTILISER_MASTERLIB` : contrat et disponibilité ; `REGLES_MASTERLIB` : renvoi à la fiche active à la place du constat transitoire « Pyreverse seul », aucun changement d'invariant. `ANALYSE_CODE`, `ARCHITECTURE`, `INDEX_CHANTIERS` : constat, carte, sources/tests. `CARNET_ROUTE`, `SUIVI_PATCHS`, `README` : états, preuves et descriptions datées. Historiques conservés.
- Méthodes générales communes, règles générales et app_core, context.json, autres fiches, registre des erreurs (E0008 inchangé), suivi des versions et archives : inchangés, pas de nouveau déclencheur. Aucun document ReineRouge modifié.
- Validation terrain : tester le mode autonome puis installé/manuel, vérifier rapport complet, copie et conservation du processus cible ; Nicolas signera et publiera après accord. Suite D17 : définir puis exécuter la campagne reproductible sur instance temporaire dédiée avant optimisation, puis D01/D02/D18.
- Contrôles de livraison : contexte général/D09/D17 (MasterLib seul et conjoint avec ReineRouge) généré au HEAD dans le budget 65 000 caractères ; sources obligatoires présentes, fiche Benchmark facultative omise par budget dans le profil D17 : la lire directement. Diff, application indexée et réversion contrôlés sur copie isolée de l'arbre publié P0009 ; aucun fichier supprimé.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 220-223 | decalage-titres: 1 | sha256: 0428249dfa7f64e01704e1d734ae1ddbb91f52e9dfd05ce6a3c36c46c3388d87 -->
### 2026-12-19 — P0010 publié et vérifié

MasterLib [`3952eb0`](https://github.com/Poparnassus30/MasterLib/commit/3952eb09910732663601140d26f041a835c184fa), parent `bcbe6e8c22e18ef5551b70e2bf5178ecb1139f9f`, arbre `c16c2ba0a08ab59f749dec50320e2bc408c41cae`, 14:23:38 UTC. Signature GitHub valide, arbre identique au patch vérifié. Nicolas a transmis les essais ThinkPad : découverte et aide Benchmark/Pyreverse ; instance temporaire d17test, job `d6c44d6c-2d7a-4cc8-955c-b01abbd445f5` COMPLETED, origine user.manual, cinq relevés complets, 0 incomplet, durée demandée 5 s, étendue effective 4,0067 s, RSS 2 494 464 octets, CPU médian cible 0 %, CPU médian observateur environ 1 % d'un cœur, processus cible toujours actif, copie identique par cmp, arrêt propre du Kernel. Mode autonome après patch (`env -u PYTHONPATH python3 main.py`) : cinq relevés, rapport créé. P0010 validé et publié ; seuils et campagne de mesure restent ouverts dans D17. Aucun nouveau tag ni modification de ReineRouge.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 58-69 | decalage-titres: 1 | sha256: 99660f142df33be609e493abe40a517050c21509ea232d52404a0499bbe21693 -->
### Historique avant P0010 (non actif)



> ["

> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/masterboot/cli.py`, `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_module_commands.py`, `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. D09a / P0009 : découverte déclarative, aide/commande `master`, soumission programmatique, autonomie et admission générique ; tests Pyreverse et nouveau module. D09b : déclenchement automatique autorisé/politique ; contrat à concevoir. |

> "]



<!-- fin-source -->

## P0011 | CODE + DOC | D : D09 | Sous : D09a | E : E0008 (préexistant) | 2026-12-19 UTC | Présentation tabulaire du catalogue CLI

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-19 15:43:11 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [7b5f2b0c1f2fae6ea10d9050006042c2791fcdec](https://github.com/Poparnassus30/MasterLib/commit/7b5f2b0c1f2fae6ea10d9050006042c2791fcdec).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 224-235 | decalage-titres: 1 | sha256: 341243a2dd0a728777922616d5693c2d1dad7fcaf01d3648a19da65d1f2256b6 -->
### 2026-12-19 — P0011 / D09a, présentation du catalogue CLI

Base MasterLib `3952eb09910732663601140d26f041a835c184fa`. Demande Nicolas : remplacer la liste peu lisible des modules par un tableau. Seul changement fonctionnel de présentation dans `src/masterboot/cli.py` : épilogue argparse produit par Rich (dépendance existante), 4 colonnes ou 2 sous 76 caractères, version, mode, admission déclarative, commandes et défaut, description, erreurs conservées. Pas de modification des commandes individuelles, du catalogue, du manifeste, des droits, du runtime, de MasterKernel, MasterBus, MasterService, modules ou packaging. Aucun statut runtime ou AUTO/MANUAL/OFF inventé ; D08/D09b inchangés.

#### Bilan documentaire

- `MASTERBOOT` : contrat de présentation et limites ; `MASTERMODULE`, `BENCHMARK`, `MASTERLIB`, `UTILISER_MASTERLIB`, `ARCHITECTURE` : disponibilité P0010 publiée, renvois ; `CARNET_ROUTE`, `SUIVI_PATCHS`, `README` : publication P0010, P0011 et suite D17. Anciennes explications conservées.
- Méthodes/règles, analyses de code et erreurs, index des chantiers, context.json, autres fiches, versions et archives inchangés : aucun nouveau contrat, incident, changement de portée Dxx ou tag. Aucun fichier ReineRouge modifié.
- Validation terrain : Nicolas compare `master help`, `master --help` et aide détaillée dans différentes largeurs de terminal puis publie le patch signé. Après P0011, campagne D17, sans changement de priorité.
- Contrôles isolés : 20 tests ciblés réussis (10 contrat/catalogue dont module réel et Pyreverse autonome, 6 Benchmark dont Kernel manuel/client programmatique, 2 CLI reboot/maintenance, 2 ressources). Aide réelle contrôlée à 94 et 65 colonnes. La suite intégrale n'a pas été rejouée pour cette modification de présentation ; dernier résultat P0010 : 74/75, E0008 préexistant toujours ouvert. Contexte général/D09/D17, seul et conjoint, généré dans le budget 65 000 caractères ; les omissions facultatives sont indiquées. Application indexée, arbre et réversion contrôlés sur copie isolée de P0010 ; aucun tag.


<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 236-243 | decalage-titres: 1 | sha256: 88e87f7bf6715308ec053e7498d86c23773b0b5420844d3f5d6dce3aa70b7a8a -->
### 2026-12-19 — P0011 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`7b5f2b0`](https://github.com/Poparnassus30/MasterLib/commit/7b5f2b0c1f2fae6ea10d9050006042c2791fcdec) | `3952eb09910732663601140d26f041a835c184fa` | `940839389df409ab1f9eb9094ea99ecab8eb67f0` | 2026-12-19 15:43:11 |

Signature GitHub et arbre de P0011 vérifiés après push ; Nicolas confirme l'affichage tabulaire de `master help` aux deux largeurs. Aucun nouveau code dans ReineRouge (`43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df`). Au contrôle avant P0012 les deux branches dev restent à ces SHA.

<!-- fin-source -->

## P0012 | DOC + PREUVES | D : D17 | Sous : D17.1, D17.2, D17.3, D17.4, D17.5, D17.6, D17.7, D17.7b | E : E0009 (constat), E0008 (ouvert) | 2026-12-19 UTC | Bilan de la campagne de performance

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-19 17:10:55 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [54bf71fb92c5b7a14436de9f238a4d8a710e91a7](https://github.com/Poparnassus30/MasterLib/commit/54bf71fb92c5b7a14436de9f238a4d8a710e91a7).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 244-250 | decalage-titres: 1 | sha256: 5db07d5ab9cd67d9e17ff7a32febd9eb5f5bf5af4217cdd2e83cc1c6a4190798 -->
### 2026-12-19 — P0012 / D17, consolidation documentaire

- Base MasterLib `7b5f2b0c1f2fae6ea10d9050006042c2791fcdec` ; ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé. Aucun code ni contrat modifié.
- Terrain : 8 rapports, 1000 relevés complets, 5 jobs COMPLETED, 240/240 HTTP, retour 7b même instance sans Rich. [BENCHMARK](../technique/mastermodule/benchmark/BENCHMARK.md#campagne-de-référence-du-19-décembre-2026) conserve mesures, empreintes et limites ; ANALYSE_CODE constats, ANALYSE_ERREUR E0009, CARNET_ROUTE statut partiel/suite, SUIVI_PATCHS journal, README index daté et ancien texte conservé. Autres références inchangées (index D17 existant, context.json, méthodes, règles, architecture, versions/archives).
- Contrôles isolés : application/réversion, diff, liens, contexte général et D17 seul/conjoint dans le budget 65 000 caractères avec omissions facultatives explicites. Pas de tests runtime rejoués (documentation seule). E0008 inchangé.
- Suite à arbitrer : E0009, progression et compléments D17 ; ordre D01/D02/D18 puis D08/D09b/D10 maintenu. Validation, commit signé et push Nicolas à confirmer ; aucun tag.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 251-258 | decalage-titres: 1 | sha256: 30645d6f043ea5375b6ee0ba73da8d7c99067a373cb79fa8899c26dd21e3451b -->
### 2026-12-19 — P0012 publié et vérifié

| Dépôt | Commit publié | Parent exact | Arbre Git | Date UTC |
| --- | --- | --- | --- | --- |
| MasterLib | [`54bf71f`](https://github.com/Poparnassus30/MasterLib/commit/54bf71fb92c5b7a14436de9f238a4d8a710e91a7) | `7b5f2b0c1f2fae6ea10d9050006042c2791fcdec` | `766ed7a5361e1a5a7bd511d841f54006cca4e63a` | 2026-12-19 17:10:55 |

Signature et arbre comparés au patch P0012 lors de la vérification GitHub ; tête dev à nouveau confirmée avant P0013. La campagne nominale est consignée, pas l'intégralité de D17 validée.

<!-- fin-source -->

## P0013 | DOC | D : D05, D20 | Sous : D05e, D20.stockage (cadrage) | E : E0008, E0009 (suivi) | Index avant/référence : D05 | 2026-12-19 UTC | Planification par tag, stockage avant LLM

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-19 17:42:19 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [60437a081d3c0a7c14b99311d63ea8e242e261dd](https://github.com/Poparnassus30/MasterLib/commit/60437a081d3c0a7c14b99311d63ea8e242e261dd).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 259-265 | decalage-titres: 1 | sha256: 9df0449e3d4cf20c7cce5e9f59a53a0498c9c6ff48bc31f2830be58b8964e42f -->
### 2026-12-19 — P0013 / DOC, planification par tag

- Base MasterLib `54bf71fb92c5b7a14436de9f238a4d8a710e91a7`. Demande Nicolas : suivre les chantiers par état, ordre, tag et objectif, disponibles au changement de contexte ; supervision web opérationnelle pour alpha-5, MasterData avant l'essai LLM intégré.
- Périmètre : `CARNET_ROUTE` tableau de référence et conditions de publication, D05e et D20, E0008/E0009, projection alpha-6/7 (prévision), D19 à arbitrer ; `INDEX_CHANTIERS` navigation D05/D20, `context.json` profil D20, `README` descriptions datées, `SUIVI_PATCHS` preuves. Séquence proposée : D05e après D18 pour limiter les risques de cycle de vie ; confirmation avant implémentation. Aucune clôture de chantier ni décision backend/LLM.
- Méthodes/règles communes, suivi des versions (aucun nouveau tag), analyses, fiches techniques existantes, archives et code inchangés ; aucun patch ReineRouge, D16 reste chez son propriétaire. Les états et textes remplacés sont conservés en historique.
- Contrôles isolés : diff, application indexée et réversion sur arbre P0012 ; contextes général/D17/D05/D20 seul et conjoint, budget 65 000 caractères, tableau et point de reprise présents, omissions facultatives explicites. Aucun test runtime rejoué, documentation uniquement. Validation, commit signé et push Nicolas à confirmer. Prochain patch fonctionnel E0009/D17.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 266-269 | decalage-titres: 1 | sha256: f03b556ab22448a8c3030a940c6975acb5ad7cec83bf2c7da138e2fa55bc2390 -->
### 2026-12-19 — P0013 publié et vérifié

MasterLib `60437a081d3c0a7c14b99311d63ea8e242e261dd`, parent `54bf71fb92c5b7a14436de9f238a4d8a710e91a7`, arbre `f75c5f90994154339c7aecf8467826f1ef9279e5`, 17:42:19 UTC. Signature valide, patch livré réversé/réappliqué : arbres P0012/P0013 identiques. Aucun tag.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 70-83 | decalage-titres: 1 | sha256: 3e34cddb166aad17a2798b438d0213ed3b19cf1aeca79df813096351d3ca0027 -->
### Historique avant P0013 (non actif)



> ["

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_web_trace.py`. D05a–d : registre, UML, trace, lecture seule. |

> "]





<!-- fin-source -->

## P0014 | CODE + DOC | D : D17 | Sous : D17.8 | E : E0009 (corrigé), E0008 (distinct) | 2026-12-19 UTC | Correction du comptage du registre Benchmark

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-19 18:11:40 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [b13bd6ac0a6dc6547fc1052142351009ae89bcf8](https://github.com/Poparnassus30/MasterLib/commit/b13bd6ac0a6dc6547fc1052142351009ae89bcf8).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 270-276 | decalage-titres: 1 | sha256: f97556323e5b9696d4f16c78b27d9dbd7c00cbe8509319f512849d6e8d151c2f -->
### 2026-12-19 — P0014 / E0009-D17

- Base : MasterLib P0013 ci-dessus ; ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` signé/vérifié, inchangé. Arbres exacts reconstruits ; état local Nicolas à contrôler.
- `masterlib_profile.py` : compter `snapshot.registry.entries`, null si absent/invalide, 0 si vide ; deux fichiers de tests. Avant : HTTP réel 0/21 ; après : 7/7 Benchmark, 4/4 web, 6/6 MasterContext, CLI sonde 5/5 HTTP 200, 21/21 entrées. [Détail des preuves](../technique/mastermodule/benchmark/BENCHMARK.md#p0014--contrôle-isolé-e0009).
- Bilan : BENCHMARK contrat/preuves ; ANALYSE_ERREUR cause/état, ANALYSE_CODE constat, CARNET_ROUTE reprise, README index/historiques, SUIVI_PATCHS publication/bilan. Méthodes/règles, architecture/index, context.json, autres fiches, versions/archives inchangés (aucun déclencheur), aucun document ajouté ni patch ReineRouge.
- Diff, liens, application/réversion, contextes général/D17 seul/conjoint contrôlés. Aucun changement de serveur, droits, métriques ni schéma. Validation ThinkPad et publication Nicolas attendues ; D17 partiel, E0008 et compléments non traités.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 277-280 | decalage-titres: 1 | sha256: 676153be5e0bec089bf8bc26e817d2a2a65053c1af853678ab70505e8617cb13 -->
### 2026-12-19 — P0014 publié et vérifié

MasterLib `b13bd6ac0a6dc6547fc1052142351009ae89bcf8`, parent `60437a081d3c0a7c14b99311d63ea8e242e261dd`, arbre `d1aa83a88d6617cc4483b6ee62195c6fe3cf6773`, 18:11:40 UTC. Signature GitHub valide, arbre identique à la copie testée. Nicolas a transmis 7/7 Benchmark, 4/4 web, 6/6 MasterContext réussis sur ThinkPad et confirmé le push. ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` signé/vérifié, inchangé. D17.8 terrain confirme 480/480 HTTP 200 avec cardinalité valide et 37 entrées au contrôle final indépendant : E0009 validé.

<!-- fin-source -->

## P0015-r2 | DOC + PREUVES | D : D17, D21 | Sous : D17.8, D17.9, D17.10a, D17.10b, D17.10c, D17.10d, D17.11, D17.12, D21.livraison (cadrage) | E : E0009 (suivi), E0008 (distinct) | 2026-12-19 UTC | Consolidation D17 et cadrage fiabilité de livraison

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-19 21:31:35 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [8d763a5ec61caeb2b25bb45437fac694e17a1524](https://github.com/Poparnassus30/MasterLib/commit/8d763a5ec61caeb2b25bb45437fac694e17a1524).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 281-286 | decalage-titres: 1 | sha256: 5096fc168e1706fe0efa3d587471b4bd8f27954a413d2d337cca56491de5797c -->
### 2026-12-19 — P0015-r2 / DOC, D17 et D21

- Remplace P0015 non appliqué (Nicolas), même base P0014 vérifiée ; ReineRouge inchangé. 8 jobs COMPLETED, 1560/1560 HTTP snapshot frais, 90/90 lectures trace ; registre 46 ; D17.12 IPC indépendant validé. [BENCHMARK](../technique/mastermodule/benchmark/BENCHMARK.md#p0015--compléments-terrain-d178-à-d1712) : protocoles, dix fichiers privés SHA-256, résultats/limites.
- Nicolas souhaite préparer le traitement différencié des refus à saturation : D21, étude de fiabilité avant multi-nœuds (tag à arbitrer), sans changement fonctionnel. Bilan : BENCHMARK preuves ; ANALYSE_CODE constats ; ANALYSE_ERREUR E0009, rejet/trace ; CARNET_ROUTE D17/D21 ; MASTERBUS étude ; INDEX_CHANTIERS et context.json navigation D21 ; README historique ; SUIVI_PATCHS preuves. Méthodes/règles, architecture, autres fiches, versions/archives inchangés. Ni code, ni tests, ni dépôt ReineRouge modifiés.
- Application/réversion, diff/liens, contextes général/D17/D21 seuls et conjoints dans 65 000 caractères ; omissions facultatives explicites. Pas de nouveau test runtime. Validation : accepter limites D17 (§4 carnet), clôture sans optimisation ; D01/D02/D18/D12 ouverts, progression CLI distincte. Commit signé/push Nicolas attendus ; E0008 ensuite, aucun tag.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 287-290 | decalage-titres: 1 | sha256: e8c7a38121fdc8b78b6a30e6fd89a27414913edba86e91b6537caf69784c5ef9 -->
### 2026-12-20 — P0015-r2 publié et vérifié

MasterLib `8d763a5ec61caeb2b25bb45437fac694e17a1524`, parent `b13bd6ac0a6dc6547fc1052142351009ae89bcf8`, arbre `750617ff14ad34d138fc02519feb9fc96ced9f5d`, 19/12 21:31:35 UTC. Signature GitHub valide ; ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` signé, inchangé. D17 : lot mesuré consolidé, limites conservées.

<!-- fin-source -->

## P0016 | CODE + DOC | D : D05 | Sous : D05c | E : E0008 (corrigé) | Index avant/référence : D05 | 2026-12-20 UTC | Correction du lecteur UML DOT

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-20 13:08:44 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [f2fdfe7c098aae99309675fc83206bcc46c80093](https://github.com/Poparnassus30/MasterLib/commit/f2fdfe7c098aae99309675fc83206bcc46c80093).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 291-296 | decalage-titres: 1 | sha256: b607e5a12520d3c02ec7814939c203aaac28b201afcb37a017c735ecb588b149 -->
### 2026-12-20 — P0016 / E0008

- Base : P0015-r2 ci-dessus. Avant : vrai test HTTP UML 404. Après : 5/5 UML (dont job réel, variantes, bornes et refus HTTP), 4/4 web, 1/1 trace, 6/6 contexte ; contrôle syntaxique JS. Rapport full autonome RR+ML : 156 types/161 liens, 148 paquets/142 imports lus ; 4 variantes mmap, .ndarray sans module. Python 3.12.16, Pylint 4.2.0, Astroid 4.4.1, Graphviz 2.42.4.
- Lecteur DOT et détail JS seuls modifiés ; tests UML étendus. ANALYSE_CODE/ERREUR, INDEX_CHANTIERS, MASTERIHM_WEB, CARNET_ROUTE, README : E0008, D05e/f et idée LLM différée ; historique conservé. Méthodes/règles, context.json, architecture, autres fiches, versions/archives inchangés. Aucun document nouveau, aucun patch ReineRouge.
- Contrôles isolés : application/réversion, diff, contexte général/D05/D17/D21 seul et conjoint (65 000 caractères, omissions explicites). Validation terrain et publication signée Nicolas attendues ; pas de nouveau droit web, ni nouvelle modélisation, ni LLM, ni tag.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 297-300 | decalage-titres: 1 | sha256: 4982afe4bdf464f99ea594000c75aafbf918d3ced953f5dc49dd9e57b51a3e99 -->
### 2026-12-20 — P0016 publié et vérifié

MasterLib `f2fdfe7c098aae99309675fc83206bcc46c80093`, parent `8d763a5ec61caeb2b25bb45437fac694e17a1524`, arbre `0638b2cf9e2cc2f5ba87f6fd56ca67bd7b8f6bee`, 13:08:44 UTC, signature GitHub valide. Nicolas : 16/16 tests ciblés via Python Pipx/Pylint 4.2.0 (Python système sans Pylint : échec environnement, pas de régression). ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 84-99 | decalage-titres: 1 | sha256: 83e5a397a96688206449cd67376e31419b079bed3389407857020a37b6a6f55a -->
### Historique avant P0016



> ["

>

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_web_trace.py`. D05a–d : registre, UML, trace, lecture seule. Pour D05e : lire aussi `src/masterservice/masterservice.py`, `src/mastermodule/controller.py`, les profils de droits et les tests d’admission, avant de définir le contrat. |

>

> "]



<!-- fin-source -->

## P0017 | CODE + DOC | D : D01 | Sous : D01.dégradé | E : E0010 (corrigé), E0007 (avertissement), E0011 (distinct) | Index avant/référence : D01 | 2026-12-20 UTC | Ordre d’arrêt et nettoyage du registre

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-20 13:22:06 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [2bc23ecff5f1a98682e68634c30ee84b54b35d17](https://github.com/Poparnassus30/MasterLib/commit/2bc23ecff5f1a98682e68634c30ee84b54b35d17).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 301-307 | decalage-titres: 1 | sha256: 09635101fe7b5429565d601f8aded9cda9134fd93eb603134dc5e8cd7fa1397c -->
### 2026-12-20 — P0017 / D01-E0010

- Base P0016 ; course réelle STOPPING après sortie de ModuleController, reproduite déterministement dans les deux services (7 sous-cas en échec avant). Corriger ordre et sérialisation des transitions uniquement ; aucun changement de protocole, droits, scheduler ou arrêt des processus.
- Après : 47/47 tests ciblés (8 arrêt, 2 CLI, 5 jobs, 4 web, 5 santé, 7 Benchmark, 6 contexte, 10 commandes). 4 vrais arrêts dégradés, 6 processus suivis, 8,73–9,25 s ; preuve SIGKILL, registre et nettoyage. Rejeu Pyreverse full réel 2,18 s. [D01 et limites](../technique/masterkernel/MASTERKERNEL.md#d01--arrêt-dégradé). E0011 résultat client interrompu, distinct, à D18.
- Bilan : deux consommateurs, tests arrêt ; MASTERKERNEL preuve, MASTERSERVICE/MASTERMODULE contrat interne et limites, ANALYSE_CODE/ERREUR, INDEX_CHANTIERS, CARNET_ROUTE, README, journal. Aucun fichier nouveau, méthodes/règles, context.json, architecture, autres fiches, versions/archives inchangés ; aucun patch ReineRouge.
- Contrôles application/réversion, diff, contexte général/D01/D17/D18/D21 seul et conjoint 65 000 caractères, omissions explicites. Validation ThinkPad et publication signée attendues ; aucun tag.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 308-311 | decalage-titres: 1 | sha256: 24a119a918356f7a011485a1ffcc65d903d22aed517f3a291be77d8a8a9f9053 -->
### 2026-12-20 — P0017 publié et vérifié

MasterLib `2bc23ecff5f1a98682e68634c30ee84b54b35d17`, parent `f2fdfe7c098aae99309675fc83206bcc46c80093`, arbre `775e0058343e4df55c1c6363373540f60d971b18`, 13:22:06 UTC, signature GitHub valide. ThinkPad 19/19, 6 processus suivis, 8,67 s, job cancelled, zéro processus actif résiduel ; E0007 avertissement préexistant. RR `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 100-115 | decalage-titres: 1 | sha256: 45323be18f64136e610fbdbc8af69ca6138f53d018429d8edea37f8ea3cc3266 -->
### Historique avant P0017



> ["

>

> | D01 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterkernel/MASTERKERNEL.md) | `src/masterkernel/kernel/masterkernel.py`, `src/masterkernel/system/system_subprocess.py`, `src/masterkernel/system/system_thread.py`, `src/masterkernel/system/system_registre.py`, `src/masterboot/controller.py` | `tests/test_shutdown_registry.py`, `tests/test_reboot_cli.py`. Arrêt avec job actif, délais, état final réel. |

>

> "]



<!-- fin-source -->

## P0018 | CODE + DOC | D : D02, D01 (constat) | Sous : D02.reprise, D01/E0013 (constat) | E : E0012 (corrigé), E0013 (ouvert) | Index avant/référence : D02 | 2026-12-20 UTC | Reprise des workers après incident

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-20 13:48:06 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [bfca6f4060bb268fd2c17efa9ebea29471105925](https://github.com/Poparnassus30/MasterLib/commit/bfca6f4060bb268fd2c17efa9ebea29471105925).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 312-318 | decalage-titres: 1 | sha256: bcadc45a6957d3ac9f6b04d12997084327cfda0496b0f1681f14998a49fb7df8 -->
### 2026-12-20 — P0018 / D02-E0012

- Base P0017. Faute contrôlée dans attente du vrai worker métriques : reprise réelle mais ancien CRASHED désiré RUNNING ; deux sous-cas ManagerThread reproduits (CRASHED/ERROR). Correctif : retirer l'état désiré de l'ancien handle terminé avant remplacement, sans écrasement terminal. Aucun changement de relance, bus, droits ou schéma.
- 33/33 tests ciblés (2 reprise/manager, 5 santé, 1 retry, 3 resynchronisation, 3 projection, 8 arrêt, 4 web, 1 trace, 6 contexte) ; répétitions reprise fraîche ~1,5–1,7 s, 3 workers natifs maximum observés. [Preuves et limites](../technique/masterihm/MASTERIHM.md#20122026--d02--perte-contrôlée-dun-worker-réel). Deux fois endpoint broker résiduel après arrêt (E0013), dont une escalade SIGKILL confirmée au journal ; aucune activité résiduelle suivie. Écart de nettoyage à traiter séparément avant alpha-5.
- Bilan : ManagerThread + nouveau test, MASTERIHM preuve, MASTERKERNEL, ANALYSE_CODE/ERREUR, INDEX_CHANTIERS, CARNET_ROUTE, README, journal. Méthodes/règles, context.json, architecture, autres fiches, versions/archives inchangés ; aucun patch ReineRouge.
- Contrôles application/réversion, diff, contexte général/D02/D17/D18/D21 seul et conjoint 65 000 caractères, omissions explicites. Validation ThinkPad/publication Nicolas attendues ; aucun tag.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 319-322 | decalage-titres: 1 | sha256: b713a591a18c2f4eb122f8387e5c8bc402b8a7a4d4b971fa5f5f6c71bc61fd1e -->
### 2026-12-20 — P0018 publié et vérifié

MasterLib `bfca6f4060bb268fd2c17efa9ebea29471105925`, parent `2bc23ecff5f1a98682e68634c30ee84b54b35d17`, arbre `98e231b6fc4fe4d5a9f33cdda71c93bd7db7b5fb`, 13:48:06 UTC, signature GitHub valide. ThinkPad 19/19 ; reprise 1,68 s, maximum 3 workers, même broker et web, D01 8,68 s et aucun actif restant. ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 116-131 | decalage-titres: 1 | sha256: 5bf5b1ee91a863bfba94e4137f52f8f1f795bfe996007e4637ba529f359d6789 -->
### Historique avant P0018



> ["

>

> | D02 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM.md) | `src/masterihm/service_ihm.py`, `src/masterkernel/kernel/masterkernel.py`, `src/masterkernel/system/system_thread.py` | `tests/test_ihm_health.py`, `tests/test_ihm_publish_retry.py`. Panne réelle et reprise sans duplication. |

>

> "]



<!-- fin-source -->

## P0019 | CODE + DOC | D : D18 | Sous : D18.arrêt-global | E : E0011 (corrigé), E0013 (distinct) | Index avant/référence : D18 | 2026-12-20 UTC | Finalisation des jobs avant arrêt MasterBus

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-20 14:00:13 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [f54b0a73110c6cbae6ead5e9a9ca4c772b0b5dae](https://github.com/Poparnassus30/MasterLib/commit/f54b0a73110c6cbae6ead5e9a9ca4c772b0b5dae).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 323-330 | decalage-titres: 1 | sha256: cc32d3845eab26d10fd2c7f28ede86921a2710e5a93fd970dec9071c52fb00bd -->
### 2026-12-20 — P0019 / D18-E0011

- Base P0018. Reproduction avec test réel enrichi : CLI accepté puis IPC fermé, aucun JSON. Correctif ciblé : phase de finalisation avant fermeture du routeur/broker, admission fermée, réveil READY/IPC, attente bornée des slots ; réception perdue → consultation, pas de résultat inventé ; réponse acquise préservée malgré erreur de fermeture.
- Preuve : test réel D01/D18, deux clients locaux CANCELLED (actif et en attente), un COMPLETED et artefacts conservés, registre final concordant, aucun processus actif suivi. [Preuves et limites](../technique/mastermodule/MASTERMODULE.md#d18--annulation-et-résultat-terminal).
- Bilan : code ModuleController, Kernel, CLI et client public ; tests jobs/arrêt. Fiches MASTERKERNEL, MASTERMODULE, MASTERBOOT, MASTERSERVICE (cycle de vie), MASTERIHM (preuve terrain P0018), analyse/erreurs/index, carnet, README et journal actualisés. Méthodes/règles, context.json, architecture logique, autres fiches, versions/archives inchangés. Aucun patch ReineRouge. E0013 et rétention à arbitrer avant alpha-5, D21 séparé. Aucun changement de droits, topics, schéma, module ou commande publique.
- Validation ThinkPad et publication signée Nicolas attendues ; aucun tag.
- Régressions isolées : 46/46 (8 jobs, 8 arrêt, 7 Benchmark, 10 commandes, 4 web, 2 reprise, 2 reboot, 5 UML) ; contrôle documentaire et réapplication/réversion sur copie exacte, contextes général et profils D18/D02/D17/D21 avec budget 65 000 caractères.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 331-334 | decalage-titres: 1 | sha256: 9e60a6c8fffcd5c758fd34e792a23065ad9f1a56c76b9ba3f80bfd4170f291c9 -->
### 2026-12-20 — P0019 publié et vérifié

MasterLib `f54b0a73110c6cbae6ead5e9a9ca4c772b0b5dae`, parent `bfca6f4060bb268fd2c17efa9ebea29471105925`, arbre `3a0c1af05766981bed4a466bf6d7a4c627ae0853`, 14:00:13 UTC, signature GitHub valide. ThinkPad 27/27 : arrêt 9,21 s, 6 processus suivis, aucun actif, deux CANCELLED et un COMPLETED avec artefacts. ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 132-147 | decalage-titres: 1 | sha256: 6c1998c596e8b6126b8ecaf6994c14c52cd3d9e1fddeae8aa954dfcdd9021c47 -->
### Historique avant P0019



> ["

>

> | D18 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/mastermodule/client.py`, `src/masterservice/masterservice.py`, `src/masterkernel/kernel/masterkernel.py` | `tests/test_job_terminal.py`, `tests/test_shutdown_registry.py`. Annulation en cours et course avec fin, résultat terminal consultable. |

>

> "]



<!-- fin-source -->

## P0020 | CODE + DOC | D : D05, D04 | Sous : D05e, D04.local | E : — | Index avant/référence : D05 | 2026-12-20 UTC | Actualisation UML supervisée et droits locaux

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-20 14:32:36 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [2be1fbb562744564505f5570e9106e73f1289b21](https://github.com/Poparnassus30/MasterLib/commit/2be1fbb562744564505f5570e9106e73f1289b21).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 335-341 | decalage-titres: 1 | sha256: 85dfc6cf69325c8eb43d6fe14a519d17a9aa66a39acaf59e0b5000bd3741b703 -->
### 2026-12-20 — P0020 / D05e

- Base P0019. Contrat validé : `master web` unique ; action locale UML seule, autorisée et décidée au noyau, aucune soumission libre. [Contrat, preuve et limites](../technique/masterihm/MASTERIHM_WEB.md#d05e--actualisation-uml-proposée-20122026).
- 55/55 Python ciblés et 4/4 tests du script JS en fixture DOM ; HTTP réel (job full, double demande, relance web, refus, erreur conserve le rapport). Chromium indisponible ici, rendu terrain à valider.
- Bilan : profils, routeur, contrôleur, projection, serveur et UI, gestion des secrets, tests dédiés ; règles spécifiques validées, fiches sécurité/web/IHM/module/service/kernel/boot/lib/utilisation, architecture/analyse/index/erreurs, carnet, README et journal actualisés. Méthodes communes, context.json, versions/archives, ReineRouge inchangés. YubiKey/identités documentés, pas implémentés. D05f reste suivant ; publication signée Nicolas attendue.
- Contextes général/D05/D04/D17/D18/D21, MasterLib seul et conjoint ReineRouge, 65 000 caractères, omissions explicites ; diff, application et réversion contrôlés sur copie exacte.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 342-345 | decalage-titres: 1 | sha256: 96eb0d5725014d981be14e6531098128a86cf8bcf531da5a1a1a49378505ff2f -->
### 2026-12-20 — P0020 publié et vérifié

Nicolas : 20/20 tests Python terrain (UML refresh, sécurité, UML, web, trace) et captures réelles : job terminé avec graphe, seconde demande avec bouton désactivé et graphe précédent conservé. Push dev vérifié [2be1fbb562744564505f5570e9106e73f1289b21](https://github.com/Poparnassus30/MasterLib/commit/2be1fbb562744564505f5570e9106e73f1289b21), comparaison à P0019 : un commit, 34 fichiers, application du diff publié sur la base donne l'arbre testé 8d4fa23dad1a781a8cd481b8b2c0a86a57a06ae2. La signature n'est pas exposée par le connecteur utilisé ici. ReineRouge inchangée 43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 148-163 | decalage-titres: 1 | sha256: 746b433f5f5e393b8cadc8ac14a1ac2f66bd861e934006d9a0a2cd80cb861cb1 -->
### Historique avant P0020



> ["

>

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_web_trace.py`. D05a–d : registre, UML, trace, lecture seule ; E0008 lecteur DOT. D05f proposé : registre + trace, identité app_core, carte et panneaux. Pour D05e : lire aussi `src/masterservice/masterservice.py`, `src/mastermodule/controller.py`, les profils de droits et les tests d’admission, avant de définir le contrat. |

>

> "]



<!-- fin-source -->

## P0021 | CODE + DOC | D : D05 | Sous : D05f.1 | E : — | Index avant/référence : D05 | 2026-12-20 UTC | Inventaire statique et navigation

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-20 18:22:47 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [8d6adb7a001ddf469fcf03192f3b76ef41b48611](https://github.com/Poparnassus30/MasterLib/commit/8d6adb7a001ddf469fcf03192f3b76ef41b48611).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 346-352 | decalage-titres: 1 | sha256: 50d2e421349c77e9cf0855197b44812b0e7d92bf4f4ce53605d3c3f582d0910b -->
### 2026-12-20 — P0021 / D05f.1

- Périmètre accepté Nicolas : inventaire du code y compris briques hors exécution, sous-composants internes, fichiers et symboles ; titre app_core, navigation et panneaux. P0022 états du registre/flux, P0023 ON/OFF à la source et benchmark ; D13 et LLM différés. Aucun changement de droits, registre, MasterBus, moteur Pyreverse ni de ReineRouge.
- Bilan : model.py/model.js, serveur et superviseur web, transmission racine/nom par noyau, HTML/CSS, pause du lecteur trace, tests dédiés et HTTP. Fiche web, analyse/index, carnet, README et journal modifiés pour la preuve et la planification. Règles, méthodes communes, autres fiches, contexte.json, versions/archives inchangés (aucun nouveau contrat noyau/bus/modules ni tag).
- Preuves : inventaire isolé MasterLib + ReineRouge : 8 paquets, 10 dossiers de modules, 156 fichiers, 101 classes, 152 fonctions et 545 méthodes, 2 manifestes ; aucune omission sur cette source au moment du relevé. Mesure ponctuelle environ 0,16 s (pas un benchmark terrain).
- Vérifications de livraison : 37/37 Python (modèle 3, web local 5, UML 5, trace 1, sécurité 7, arrêt 8, ressources 2, contexte 6), 8/8 JS (modèle/trace 4, UML 4). Contextes général et D05 testés en MasterLib seul et conjoint ReineRouge, budget 65 000 caractères, omissions signalées (dont la fiche web détaillée dans le contexte conjoint : lire la source directement). Terrain visuel attendu ; navigateur Chromium exécutable absent.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 353-356 | decalage-titres: 1 | sha256: 1611013fbaeed1d548df31cdb32e216915c2e0dc9bf79a462be7a130a4c49609 -->
### 2026-12-20 — P0021 publié et vérifié

Nicolas : 14/14 Python terrain (modèle 3, web 5, UML 5, trace 1) ; captures réelles de la carte, navigation MasterLib → masterboot et titre reinerouge. Push dev vérifié [8d6adb7a001ddf469fcf03192f3b76ef41b48611](https://github.com/Poparnassus30/MasterLib/commit/8d6adb7a001ddf469fcf03192f3b76ef41b48611), parent 2be1fbb562744564505f5570e9106e73f1289b21, 17 fichiers ; application du diff publié sur la base donne l'arbre testé 0c50049ec1386ee57631a4c06b5236ad4f7570a9. La signature n'est pas exposée par le connecteur utilisé ici.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 164-175 | decalage-titres: 1 | sha256: 22687967a071fd15dc01e653515fb51a17cce0608d2a420a1ee75ebb01aad9b9 -->
### Historique avant P0021



> ["

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterbus/security.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`. D05a–e : registre, UML, trace, action dédiée ; D05f carte runtime et panneaux. |

> "]



<!-- fin-source -->

## P0022 | CODE + DOC | D : D05, D06 | Sous : D05f.2, D06.projection | E : — | Index avant/référence : D05 | 2026-12-21 UTC | Registre et flux sur une carte unique

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-21 09:18:09 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [9a0b4fff33931e293a45b31bb68118bbf2858769](https://github.com/Poparnassus30/MasterLib/commit/9a0b4fff33931e293a45b31bb68118bbf2858769).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 357-363 | decalage-titres: 1 | sha256: 86e3d9a3f1d5f0299c7a393f53c757e365dad2a2d90317c8f13d734798c31b43 -->
### 2026-12-20 — P0022 / D05f.2

- Base P0021 publiée. Carte unique : inventaire permanent, références structurelles du registre/snapshot commun, projection des identités du bus et flux observés agrégés par branche. Nouvelles entrées catalogue automatiquement associées, pas de rapprochement à une classe sans preuve ; inconnus visibles séparément. Panneau UML indépendant. L'interrupteur coupe toujours seulement la lecture et l'animation web ; D05f.3/P0023 prévoit l'arrêt à la source, réglages et Benchmark.
- Bilan : ServiceIhm et projection model_links.py, metadata rôle app_core et dossier catalogue, model_projection.js/model.js, index/styles/trace.js, serveur asset, tests HTTP et JS ; fiches IHM/web/kernel/module, analyse/index, carnet, README et journal. Méthodes/règles, context.json, archives, ReineRouge, sécurité, admission et MasterBus inchangés. Aucun tag.
- Preuve : 54/54 Python ciblés (projection 4, modèle 3, web 6, trace 1, UML 5, commandes 10, sécurité 7, reprise worker 2, contexte 6, ressources 2, arrêt 8) ; 9/9 JS (modèle/trace 5, UML 4). Vrais jobs Pyreverse full CLI et app_core autorisé, états réels et associations job/processus/module, identités source/destinataire observées. Un premier scénario app_core avait mal nommé le paramètre (source au lieu de source_path) ; scénario corrigé, test isolé et suite web complètes réussis, aucune correction de l'admission. Chromium exécutable absent : rendu, lisibilité et fluidité à valider sur ThinkPad.
- Contrôles de livraison : contexte général/D05 seul et conjoint 65 000 caractères, omissions explicites ; application et réversion sur copie exacte, diff vérifié. Validation terrain et publication signée Nicolas attendues.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 364-368 | decalage-titres: 1 | sha256: da26acecfa6f1b81e15d408262394ffc9081ee8a3e53b0507e6b9ff910854ef6 -->
### 2026-12-21 — P0022 publié et vérifié

- Commit MasterLib `9a0b4fff33931e293a45b31bb68118bbf2858769` sur dev (09:18:09 UTC), parent `8d6adb7a001ddf469fcf03192f3b76ef41b48611`. Les 23 fichiers modifiés et leurs empreintes de blobs correspondent à la copie testée (arbre reconstruit `2fc292175bfff3a5c2aac369244131c2ab6bc367`). L'interface de consultation GitHub ne rend pas visible le statut de signature : pas de nouvelle affirmation de vérification cryptographique. Publication annoncée par Nicolas.
- Terrain : 19/19 tests Python (projection 4, modèle 3, HTTP local 6, trace 1, UML 5). Job CLI réel Pyreverse full `6321eca4-c28b-4c74-b6c7-8904e65fd4e9` COMPLETED, 2 DOT + 2 SVG, copie disponible ; captures modèle et activité MasterBus/CLI/Module, 158 fichiers, 101 classes, 698 fonctions/méthodes. Deux entrées non associées après le job, détails fermés ; limites de la projection maintenues. D05f.2 validé.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 176-191 | decalage-titres: 1 | sha256: bf142b40dd1c4dce217a562af01b45929faead84b3b86b63bb0889e6fd5e16a6 -->
### Historique avant P0022



> ["

>

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterbus/security.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2/3 registre, flux, contrôle. |

>

> "]



<!-- fin-source -->

## P0023 | CODE + DOC | D : D03, D04, D05, D06, D17 | Sous : D03.local, D04.local, D05f.3, D06.projection, D17.trace-ON-OFF | E : — | Index avant/référence : D05 | 2026-12-21 UTC | Contrôle global du traçage, réglages et mesures

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-21 09:48:59 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [526b568a2d291fbfc5410d6798c2fa13cd4acea4](https://github.com/Poparnassus30/MasterLib/commit/526b568a2d291fbfc5410d6798c2fa13cd4acea4).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 369-378 | decalage-titres: 1 | sha256: 160f7d2d731fd17bfc999b841b3c4767092609a465db272cd77e2fd24d8a3e67 -->
### 2026-12-21 — P0023 / D05f.3 proposé : contrôle du journal à la source

- Base exacte MasterLib dev `9a0b4fff33931e293a45b31bb68118bbf2858769`, aucun patch ReineRouge, aucun tag. Nicolas choisit **OFF par défaut**. Dernier état confirmé conservé uniquement lors de la reprise du broker sous le même noyau. Demande authentifiée web, MasterService et callback noyau, privilège de contrôle signé réservé au noyau, confirmation du broker. Pas de nouveau registre ni de commande générique.
- Code : runtime/broker/trace/client/envelope/security, kernel et gestionnaire subprocess, routeur, web (actions, authorization, server, supervisor, trace/model/projection/index) ; réglages de fenêtre et cadence, tracés de même rang contournant les cartes intermédiaires. Journal effacé et génération changée à toute vraie transition. Métadonnée par réception pour ne pas générer d'IPC de progression en OFF ; anciennes progressions ignorées. Aucune modification du flux, de la taille des boîtes, de l'exécution des modules, des résultats ou de Pyreverse.
- Projection : le parent réel des threads job est le worker bus (ManagerThread), avec relation au contrôleur ; rattachement corrigé si la relation correspond. Les entrées non attestées restent inconnues. Tests liaison réelle CLI/app_core.
- Benchmark : 60/60 HTTP et échantillons, 3 phases 10 s OFF/ON/OFF, séquence 0→0 / 10→50 / 0→0 ; médianes CPU 0/2/0 % d'un cœur et RSS 57,57/57,62/57,71 Mio, dispersion et absence de navigateur/charge représentative : aucune économie chiffrée établie. [Protocole et résultats](../technique/mastermodule/benchmark/BENCHMARK.md#21122026--p0023--d05f3--coût-du-journal-onoff).
- Bilan documentaire : README, analyse/index, carnet et suivi, règle MasterLib (choix Nicolas), fiches bus/trace/sécurité, IHM/web, kernel/service et Benchmark ; informations remplacées conservées. Méthodes communes, context.json, archives, versions, ReineRouge, D21 et LLM inchangés. Aucun autre chantier déclenché.
- Contrôles : voir résultats ci-dessous. Le premier test de relance broker tentait le contrôle avant confirmation de disponibilité par le noyau ; le refus était normal, le test attend désormais un snapshot de la nouvelle génération RUNNING. Aucun faux acquittement ni contournement de la supervision. Rendu graphique non contrôlé (exécutable Chromium absent derrière le script lanceur), validation visuelle ThinkPad nécessaire.
- Résultats isolés : 78/78 Python ciblés (trace broker 5, sécurité 8, trace web 1, web local 6 rejoués après rattachement, UML 5, refresh UML 3, arrêt 8, résultat job 8, Benchmark 7, reprise worker 2, contexte 6, packaging 2, projection 5, inventaire 3, retry 1, santé 5, resynchronisation 3), 10/10 JS (modèle/trace et UML). Contexte général/D05 seul et conjoint sous budget 65 000 caractères, omissions explicites. Application/réversion contrôlées sur copie de la base exacte. Validation de terrain et commit signé Nicolas attendus.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 379-383 | decalage-titres: 1 | sha256: d5bca66200778d525ca537f61dcc7f40c6133ae15453932f2aabd307650a8655 -->
### 2026-12-21 — P0023 publié et vérifié

- MasterLib dev `526b568a2d291fbfc5410d6798c2fa13cd4acea4`, parent `9a0b4fff33931e293a45b31bb68118bbf2858769` ; 38/38 blobs modifiés concordent avec la copie testée (arbre reconstruit `65e4f470715fab4c8281b9ba5a7367dc4ac2db4b`). Publication annoncée par Nicolas ; statut de signature non accessible par l'interface de consultation.
- Terrain : tests ciblés rapportés 30/30, captures trace ON, filtres et réglages, jobs CLI/web, 158 fichiers, 102 classes, 705 fonctions/méthodes ; zéro entrée non associée sur captures, aucun incident récent Rich. Lisibilité des liens entre cartes encore perfectible. D05f.3 validé sur le périmètre observé.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 192-207 | decalage-titres: 1 | sha256: d38f87ac301037265d09cde1d7797ff292f8cf741bcd23c7515505e96eabd095 -->
### Historique avant P0023



> ["

>

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterihm/model_links.py`, `src/masterbus/security.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`, `tests/test_ihm_projection.py`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2 projection registre et flux (model_links.py/model_projection.js) ; D05f.3 contrôle à la source et mesure. |

>

> "]



<!-- fin-source -->

## P0024 | DOC | D : D05, D19, D22 | Sous : D05f.4c, D19a, D22.purge (cadrage) | E : — | Index avant/référence : D05, D19 | 2026-12-21 UTC | Planification diagnostic général, contextes et purge locale

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-21 10:37:44 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [346bfe248e7ade11e8c4600046d040732429710c](https://github.com/Poparnassus30/MasterLib/commit/346bfe248e7ade11e8c4600046d040732429710c).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 384-389 | decalage-titres: 1 | sha256: e752ffe99117421cd99e50efc99cc38be6822ef7e4f0bf2ed281ddf5d949fb69 -->
### 2026-12-21 — P0024 / DOC, diagnostic et purge (proposé)

- Base exacte `526b568a2d291fbfc5410d6798c2fa13cd4acea4`. Décisions Nicolas : diagnostic complet commun, contexte module et deux sorties distinctes, IHM regroupée ; purge future. Numérotation prévisionnelle P0025–27 ; D22 nouveau, tag à arbitrer. Contrats et mesures futures à valider avant code.
- Bilan : carnet et index (ordre, D05f.4/D19a/D22), fiches web/context/boot (cadrages), README (navigation), journal (preuves et périmètre), context.json (sélections D05/D22). Méthodes/règles communes, analyse factuelle existante, archives, versions, code, tests et ReineRouge inchangés. Aucun nouveau tag ni exécution destructive.
- Vérification documentaire : 6/6 tests du générateur ; profils général, D04/D05/D18/D19/D21/D22 seul et conjoint à 65 000 caractères, D09/D17 seuls à 65 000 ; D09/D17 conjoints à 75 000 (limite 65 000 déjà insuffisante avant P0024). Omissions explicites, aucune source obligatoire retirée. Application/réversion et liens contrôlés ; validation et signature Nicolas attendues.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 390-393 | decalage-titres: 1 | sha256: 420680f85a4ecec754b95dd20354c888134b8288fa82999fb6ffb5a26cbec5c3 -->
### 2026-12-21 — P0024 publié et vérifié

- MasterLib dev `346bfe248e7ade11e8c4600046d040732429710c`, parent `526b568a2d291fbfc5410d6798c2fa13cd4acea4`, arbre `3b7dffc08625cea4844e7b1f170efb4c9e58c438` identique au résultat documentaire testé. Signature GitHub vérifiée (`verified: true`, `reason: valid`). ReineRouge dev `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df`, signature GitHub valide, inchangé. Pas de nouveau test runtime pour P0024.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 208-227 | decalage-titres: 1 | sha256: 9f8f09ffa29b17baa15ba5dfbf0e060a17a02b4525df1e32ae5917d6808b57c1 -->
### Historique avant P0024 (21/12/2026 — non actif)



> ["

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterihm/model_links.py`, `src/masterbus/security.py`, `src/masterbus/trace.py`, `src/masterbus/broker.py`, `src/masterbus/client.py`, `src/masterkernel/kernel/masterkernel.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`, `tests/test_ihm_projection.py`, `tests/test_masterbus_trace.py`, `tests/test_benchmark.py`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2 projection registre et flux (model_links.py/model_projection.js) ; D05f.3 P0023 contrôle global OFF/ON à la source (génération, autorisation, relance), réglages et mesure. |

> "]



> ["

> | D19 | [MasterContext](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastercontext/MASTERCONTEXT.md) | `src/mastercontext/`, `src/mastermodule/controller.py`, `src/mastermodule/catalog.py` | Différé après D09 : adapter le moteur autonome en job générique, droits, entrée/sortie, annulation et tests dédiés ; aucun module actif ajouté. |

> "]



<!-- fin-source -->

## P0025 | CODE + DOC | D : D05 | Sous : D05f.4a | E : — | Index avant/référence : D05 | 2026-12-21 UTC | Réorganisation IHM Web et actualisation des panneaux

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-21 12:11:47 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [dd3c03b48a5ce8921d39b4ddcca19bab1000d6aa](https://github.com/Poparnassus30/MasterLib/commit/dd3c03b48a5ce8921d39b4ddcca19bab1000d6aa).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 394-400 | decalage-titres: 1 | sha256: 093df0382e43490d9b3e78ef6654ce2f8de145b36bac9498fb6285c4ecbad73c -->
### 2026-12-21 — P0025 / D05f.4a proposé : organisation IHM

- Base MasterLib dev exacte `346bfe248e7ade11e8c4600046d040732429710c`, ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` (référence, aucun patch). Périmètre convenu P0024 : titre, commandes globales, diagnostic indisponible sur une ligne, registre compact et actualisation locale, modèle avant UML, incidents et performances repliables. Contextes et orchestration/exports P0026–27 non implémentés. Pas de commande ni droit nouveau.
- Code : `src/masterihm/web/{index.html,style.css,app.js,trace.js,uml.js}`. Un seul snapshot, rendu local conditionnel et reprise sur cache confirmé, mode manuel propre au registre ; métriques hôte existantes, pas de Benchmark lancé. Repli UML conserve l'action déjà soumise et suspend uniquement la lecture du DOT ; repli modèle désactive l'accès au contrôle global en en-tête jusqu'à réouverture, sans changement du choix ON/OFF. Registre/modèle/UML ouverts par défaut ; incidents et performances fermés. Aucun changement backend, protocole, ServiceIhm, Kernel, MasterBus, Rich, module, CLI ou dépendance.
- Tests : avant modification sur clone exact, 6/6 HTTP réel (dont jobs CLI/app_core) et 10/10 JS. Après : 15/15 `test_web_*.py` (HTTP local 6, modèle 3, trace 1, UML 5) ; 24/24 ciblés (refresh UML 3, sécurité bus 8, projection 5, santé 5, visibilité Rich 1, ressources packagées 2). Environnement Python 3.12.16, psutil 7.2.2, Pylint 4.2.0, Node 24.24.0, imports depuis `src/`, Graphviz présent, projets temporaires isolés. DOM simulé 17/17 : `node --test tests/test_web_registry_ui.cjs tests/test_web_model_ui.cjs tests/test_web_uml_ui.cjs` ; nouveaux cas repli, gel manuel, cache 304, panne/fraîcheur, reprise DOT et action ON pendant repli. Tests HTTP/noyau réels distincts du DOM simulé. Rendu graphique non contrôlé : lanceur Chromium présent mais binaire absent ; pas de benchmark de performance ni suite intégrale annoncés. Terrain : vérifier nouvelle grille, repli/reprise de chaque famille, mode manuel et automatique indépendant, ON/OFF trace, job UML pendant repli, Rich et affichage ThinkPad.
- Bilan documentaire : README (descriptions), analyse code (observation du rendu antérieur), index D05 (test UI), carnet (état et base), fiche web (contrat de consultation et organisation), journal (publications et preuves). Conserver les anciens textes ; méthodes/règles communes/spécifiques, contexte.json (sélections inchangées), autres fiches, archives, versions, ReineRouge inchangés. Aucun tag. Contexte 6/6 tests, profils général et D05 seuls et conjoints sous 65 000 caractères, omissions explicites. Application/réversion contrôlées sur copie exacte, arbres concordants ; validation et commit signé Nicolas attendus.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 401-405 | decalage-titres: 1 | sha256: bbd04d671abe26ce20799b679aaf49be0171033975aeb29b5465159e7c2da8e2 -->
### 2026-12-21 — P0025 publié et vérifié

- MasterLib dev `dd3c03b48a5ce8921d39b4ddcca19bab1000d6aa`, parent `346bfe248e7ade11e8c4600046d040732429710c`, arbre `65cad6f9735a2e517938e87b3b933c45fca2e7a4` identique au patch P0025 isolé (15 fichiers). Commit avec signature SSH présente ; validation cryptographique locale non réalisée faute de fichier allowed signers. ReineRouge dev `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé.
- Nicolas confirme la publication et accepte P0026 ; captures ThinkPad : registre compact, processus et threads, Rich, modèle et trace ON. Aucun incident récent dans Rich sur capture ; ce n'est pas une preuve de tous les scénarios repli/reprise.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 228-239 | decalage-titres: 1 | sha256: 4da0904a3999826b4c65f9c2980313fe55988fba257115095340cbf5c323a69e -->
### Historique avant P0025 (21/12/2026 — non actif)



> ["

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterihm/model_links.py`, `src/masterbus/security.py`, `src/masterbus/trace.py`, `src/masterbus/broker.py`, `src/masterbus/client.py`, `src/masterkernel/kernel/masterkernel.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`, `tests/test_ihm_projection.py`, `tests/test_masterbus_trace.py`, `tests/test_benchmark.py`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2 projection registre et flux (model_links.py/model_projection.js) ; D05f.3 P0023 contrôle global OFF/ON à la source (génération, autorisation, relance), réglages et mesure. D05f.4 : panneaux, adaptateur contexte D19a, diagnostic commun et nouveaux tests d'intégration/annulation/exports. |

> "]



<!-- fin-source -->

## P0026 | CODE + DOC | D : D05, D19 | Sous : D05f.4b, D19a | E : — | Index avant/référence : D19 | 2026-12-21 UTC | MasterContext comme module supervisé

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-21 12:36:16 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [6c4d1f7e1932f1e2e68b7cf982e82badafa7fa0e](https://github.com/Poparnassus30/MasterLib/commit/6c4d1f7e1932f1e2e68b7cf982e82badafa7fa0e).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

<!-- source: PATCHS_SUIVI.md | lignes: 406-412 | decalage-titres: 1 | sha256: b9e3101dd900e92261df272c559d4da207e6d68736dc7a04986c116722eaafba -->
### 2026-12-21 — P0026 / D05f.4b-D19a proposé : MasterContext

- Base exacte MasterLib `dd3c03b48a5ce8921d39b4ddcca19bab1000d6aa`. Module déclaré `context`, commande par défaut `context.build`, même moteur autonome, job intégré et interface client public. Gel des révisions avant lecture séparée, deux MD par job, budget par fichier, entrées sans chemin arbitraire, artefacts privés et exclusifs. Pas de changement de noyau, CLI, MasterService, MasterBus, contrôleur, politique, dépendance, IHM ni consommateur. Pas de diagnostic commun, d'export Web ni de contexte public D19b.
- Avant : 6/6 tests du moteur et 10/10 contrat/module sur la base exacte avec dépendances déclarées (première exécution Python système incomplète faute de Rich/Pylint, rejouée avec le venv existant). Après : 111/112 tests Python réussis, 1 optionnel Pyreverse non activé, dont 8 nouveaux cas D19a et vraie annulation en cours ; 3/3 tests packagés rejoués dont un nouveau, 17/17 DOM Node. Python 3.12.16, psutil 7.2.2, Pylint 4.2.0, Node 24.24.0 ; imports depuis src, noyau et application de test réels ; perturbation Git contrôlée sur instance temporaire. Pas d'essai terrain ni de benchmark, avertissements datetime.utcnow préexistants.
- La roue a été construite et installée à part : manifeste/point d'entrée découverts ; l'absence de checkout est refusée explicitement. Les deux vrais dépôts au SHA de base ont fourni 63 272 et 31 840 caractères séparément, via le script module direct (pas de lancement de la vraie application métier). Aucune sauvegarde de ces documents hors de l'espace de vérification ; pas d'authentification distante.
- Bilan documentaire : README (descriptions), analyse et architecture (constats et composants), index D19 (sources/tests), carnet et journal (base, périmètre, preuves), fiches MasterContext, MasterModule, MasterBoot, MasterDoc, MasterLib et Web (contrats et statut), historiques conservés. Méthodes/règles et contrat app_core public D19b, context.json (sélections inchangées), erreurs, archives, versions et dépôt ReineRouge inchangés. Contexte candidat : général et D05 seuls/conjoints, D19 seul sous 65 000 ; D19 conjoint nécessite désormais 75 000 (D09/D17 conjoints également). Deux sorties séparées sous 65 000 chacune, aucune source obligatoire retirée. Application/réversion sur copie de la base exacte vérifiées, arbre concordant ; contrôle du registre projeté rejoué (8/8 D19a). Validation terrain et publication signée Nicolas attendues, aucun tag.

<!-- fin-source -->

<!-- source: PATCHS_SUIVI.md | lignes: 413-417 | decalage-titres: 1 | sha256: 372d69bc861ae21f0d12754027d21f6066aacc91908f7e8a45d15e6cfe67af29 -->
### 2026-12-21 — P0026 publié / D05f.4b-D19a

- Commit signé déclaré poussé par Nicolas : `6c4d1f7e1932f1e2e68b7cf982e82badafa7fa0e`, parent `dd3c03b48a5ce8921d39b4ddcca19bab1000d6aa`, arbre `e7048ebd0a03cf67ed6389181f2741595596b0d3` concordant avec le patch testé, ref locale origin/dev identique et signature SSH présente dans l’objet (vérification cryptographique locale non disponible faute de signataire configuré). ReineRouge `43b818e14ae49fd0ac32fd0d1fe2ae37a73df2df` inchangé.
- Terrain ThinkPad communiqué : `master help context`, `master context` COMPLETED, deux MD (63 271 et 31 840 caractères, budgets respectés, MasterLib dirty à la génération antérieure au push), copie utilisateur ; après redémarrage, catalogue `context` et Rich module/job/subprocess visibles (STOPPED après exécution). Nicolas valide la poursuite. Pas de nouvelle mesure ni nouvelle campagne de tests terrain revendiquée.

<!-- fin-source -->

### États antérieurs de l’index — non actifs

<!-- source: CHANTIER_HISTORIQUE.md | lignes: 240-248 | decalage-titres: 1 | sha256: 30f1bb7a81c2866fe2f9fa5a30244dc82a7b73066aab7054e9023e5d79b59030 -->
### Historique avant P0026 (21/12/2026 — non actif)



> ["

> | D19 | [MasterContext](../technique/mastercontext/MASTERCONTEXT.md) | `src/mastercontext/`, `tools/build_ia_context.py`, `src/mastermodule/controller.py`, `src/mastermodule/catalog.py`, `src/masterservice/masterservice.py`, `src/masterboot/cli.py` | `tests/test_ai_context.py`, `tests/test_module_commands.py`. D19a avancé en D05f.4b : job générique et deux MD ; D19b différé après D09. Tests réels à créer. |

> "]
<!-- fin-source -->

## P0027 | DOC | D : D05, D18, D19, D23 | Sous : D05f.4c, D18.annulation-individuelle, D19c, D23.progression (cadrage) | E : — | 2026-12-21 UTC | Priorité MasterContext, annulation et progression des jobs

- **État de publication :** commit présent dans Git (dev). Détails de proposition, contrôles et validation d’origine ci-dessous ; la publication ne vaut pas validation fonctionnelle générale.
- **Date du commit :** 2026-12-21 15:07:00 UTC. Date d’application/déploiement et validation : voir les preuves datées d’origine ; si non renseignées, ne pas les déduire.
- **Commit MasterLib :** [b53b1db8223ca2094af5ef1f565c1924233f56df](https://github.com/Poparnassus30/MasterLib/commit/b53b1db8223ca2094af5ef1f565c1924233f56df).
- **Version de référence :** cycle suivant `v0.1.0-alpha-4` ; cible du socle `v0.1.0-alpha-5` (prévision et non tag publié). Tags cibles spécifiques et reports : décisions détaillées ci-dessous.

- **Correction factuelle, 26/12/2026 :** P0027 a été publié le 21/12/2026 à 15:07:00 UTC ; commit GitHub signé et vérifié, parent `6c4d1f7e1932f1e2e68b7cf982e82badafa7fa0e`, arbre `80339400076000b3a759e603b7807227c4e5c85f`. Le texte d’origine « proposé » ci-dessous est conservé comme état historique. Aucun nouveau résultat runtime ni tag n’est déduit.

<!-- source: PATCHS_SUIVI.md | lignes: 418-422 | decalage-titres: 1 | sha256: 335799c72323b8592a2a42618d44d37a9a1fb5df1f90dd4b040704789b85a45c -->
### 2026-12-21 — P0027 / DOC-D18-D23-D05f.4c proposé

- Base P0026 publiée ci-dessus. Décision Nicolas : annulation du seul diagnostic et de ses jobs sans bloquer APP_CORE, progression générique, Rich affiche `RUNNING 65 %` dans État sur chaque job mesurable sans nouvelle colonne, barres CLI/Web. Second arbitrage Nicolas du 21/12/2026 suite au rapport externe « Analyse MasterContext MasterLib » (Gemini, 14:17, contexte P0026) : priorité D19c, qualité et fractalisation du contexte, constats à reproduire et cadrer ; pause après documentation. Ensuite seulement : annulation individuelle D18, progression D23, coordinateur D05f.4c puis intégration et validation interfaces. P0027 est documentaire ; numéros fonctionnels à partir de P0028 attribués à la production, alpha-5 reste cible.
- Bilan : carnet et index (états, ordre et critères, D19c/D23), analyse (constat ciblé D18), architecture et fiches MasterContext/MasterBoot/MasterLib/MasterDoc (publication factuelle), MasterContext, MasterModule/Web (cadrage cible), README (navigation), journal (preuves), context.json (sélection D23 obligatoire ciblée). Méthodes/règles et contrat app_core actuels, erreurs, versions, archives, code/tests, dépôt ReineRouge inchangés. Aucun nouveau contrat runtime mis en œuvre et aucun tag.
- Contrôles documentaires : 6/6 tests du générateur avec PYTHONPATH=src (premier appel sans chemin d’import non concluant, rejoué) ; contextes général, D05, D18, D19, D23, D22, D09, D17 seuls à 65 000 caractères, mêmes profils conjoints à 65 000 sauf D19/D09/D17 à 75 000 (limites préexistantes) ; sections D19c et D23 présentes dans leurs profils ciblés, omissions explicites, aucune source obligatoire retirée. Diff/liens et application/réversion sur copie exacte contrôlés. Pas de nouvelle validation runtime ; signature et publication Nicolas attendues.
<!-- fin-source -->

## P0028 | DOC | D : D19 | Sous : D19c (préparation documentaire) | E : — | 2026-12-26 (proposition) | Fusion du suivi des patchs et de l’historique des chantiers

- **État :** proposé ; publication et validation de Nicolas à venir. Date d'application, commit et push : non renseignés. Aucun changement de version logicielle.
- **Base exacte :** MasterLib dev `6020e3dbedb705afb00baee40a75d7864dcd952d`, arbre `3661c2249aa977eb8487f3b2c1df188da6aecad3`. ReineRouge non modifiée.
- **Objet :** une section indexable par patch, regroupant les deux sources existantes. Préserver intégralement propositions, révisions, preuves, validations, dates, SHA, limites, états remplacés et bilans documentaires. Les trois commits documentaires non numérotés précédant ce patch sont `c57224c` (23/12/2026), `7ae8b7f` et `6020e3d` (24/12/2026) ; aucun Pxxxx rétroactif attribué.
- **Bilan documentaire :** fusion dans `docs/suivi/CHANTIER_HISTORIQUE.md`, retrait du doublon `docs/suivi/PATCHS_SUIVI.md` ; actualisation du chemin du journal dans `docs/context.json` (sélection limitée existante maintenue) et de sa désignation dans `docs/docs.ini`. Aucun changement des deux carnets, de CHANTIER_INDEX, CHANTIER_EN_COURS, VERSIONS_SUIVI, des fiches, des méthodes communes ni du code et des tests. Les renvois obsolètes antérieurs dans les autres documents et les autres chemins périmés des configurations relèvent de la révision documentaire ultérieure.
- **Contrôles prévus pour la livraison :** comparaison de toutes les lignes transférées via leurs empreintes et reconstitution exacte des deux fichiers sources, contrôle des titres uniques, du JSON et de la configuration, application/réversion du diff Git en copie isolée sur les blobs de la base vérifiée. Le générateur de contexte et les tests runtime ne sont pas exécutés : périmètre documentaire, dossier src/ non consulté. Aucune validation de MasterContext D19c ni nouvelle fonction MasterData n'est affirmée.
- **Suite :** poursuivre la révision manuelle, valider la taxonomie et les profils de contexte avant automatisation. Ajouter à ce journal les dates et preuves de validation/publication lorsque disponibles.


### Publication P0028 — 26/12/2026

- Nicolas a effectivement poussé P0028 ; contrôle GitHub du 26/12/2026 : commit [d604021b8f987d946e5380885ee8bffd868cc27e](https://github.com/Poparnassus30/MasterLib/commit/d604021b8f987d946e5380885ee8bffd868cc27e), date du commit 11:28:23 UTC, parent `6020e3dbedb705afb00baee40a75d7864dcd952d`, arbre `1c7808a8028288a1c19ef9a94291a12166664cf3`, signature GitHub vérifiée (valid). Comparaison : un commit, quatre fichiers conformes au diff livré, arbre exactement identique à l'arbre testé. Les 27 entrées de patchs publiés antérieures et l'entrée P0028 sont présentes ; les 72 blocs transférés ont été vérifiés lors de la production du patch et les deux sources reconstituées à l'octet près. Aucune modification du code ni nouveau tag ; aucun test runtime ni validation du générateur de contextes affirmés. Heure d'application locale non renseignée.

## P0029 | DOC | D : D19 | Sous : D19c (préparation documentaire) | E : — | 2026-12-26 (proposition) | Fusion du suivi des versions dans l’historique des chantiers

- **État :** proposé ; application, validation par Nicolas, commit et push à venir. Aucun nouveau tag ni changement fonctionnel.
- **Base exacte :** MasterLib dev `d604021b8f987d946e5380885ee8bffd868cc27e`, arbre `1c7808a8028288a1c19ef9a94291a12166664cf3`. ReineRouge non modifiée.
- **Objet :** transférer intégralement VERSIONS_SUIVI.md dans la section distincte « Versions publiées — inventaire historique » de CHANTIER_HISTORIQUE.md. Préserver les quatre tags historiques, leurs dates, références Git, références croisées, réserves, règles de publication et rédactions antérieures ; pas de second journal. Git reste la source de vérité des tags. Le futur stockage MasterData n'est pas implémenté.
- **Bilan documentaire :** transfert vers `docs/suivi/CHANTIER_HISTORIQUE.md`, retrait de `docs/suivi/VERSIONS_SUIVI.md` ; actualisation de `docs/docs.ini` et de la sélection facultative de versions dans `docs/context.json` (extrait limité à la section dédiée ; sélection des deux patchs récents conservée). Les carnets, l'index, CHANTIER_EN_COURS, les fiches et méthodes communes, le code et les tests restent inchangés. Les anciens noms de fichiers et renvois obsolètes antérieurs sont à réviser ultérieurement ; les textes transférés restent des preuves datées.
- **Contrôles prévus pour la livraison :** reconstruction byte-à-byte de VERSIONS_SUIVI.md, maintien des 72 blocs antérieurs, contrôle des titres et configurations, application/réversion sur copie isolée des blobs vérifiés. Aucun test de génération de contexte ni runtime prévu ; le dossier src/ n'est pas consulté. Aucune validation D19c ni nouvelle fonction MasterData n'est affirmée.
- **Suite :** poursuivre la révision manuelle, puis enregistrer les résultats et la publication de P0029 à la prochaine intervention.


### Publication P0029 — 26/12/2026

- Nicolas a poussé P0029 ; vérification GitHub du 26/12/2026 : commit [d97d8fce4c70a16d7b8a1388144a5dee7414c050](https://github.com/Poparnassus30/MasterLib/commit/d97d8fce4c70a16d7b8a1388144a5dee7414c050), 11:38:51 UTC, parent `d604021b8f987d946e5380885ee8bffd868cc27e`, arbre `0425355b487378aa446c88bfa41e55487ac02093`, signature GitHub vérifiée (valid). Arbre identique à celui du patch testé. Date d'application locale non renseignée ; aucun nouveau tag ni validation runtime.
- Renommage documentaire ultérieur, distinct des patchs numérotés : commit [d54e463e3980c115f2e669e390fbd629f5fd515e](https://github.com/Poparnassus30/MasterLib/commit/d54e463e3980c115f2e669e390fbd629f5fd515e), 26/12/2026 11:41:17 UTC, signé et vérifié, arbre `da94a698fa6e867a183740c1f6d66730a74d8ee7`. Les cinq fichiers du dossier suivi ont été renommés A1, A2, B1, B2, B3 sans modification de leur contenu. Les renvois historiques ne sont pas réécrits.

## P0030 | DOC | D : D19 | Sous : D19c (préparation documentaire) | E : E0001–E0013 (rapprochement, aucun nouveau diagnostic) | 2026-12-26 (proposition) | Amorçage du registre B2, règles cumulatives et dates

- **État :** proposé ; application locale, validation Nicolas, commit, push et date d'application non renseignés. Pas de nouveau tag. D19c reste ouvert et prioritaire.
- **Base exacte :** MasterLib dev `d54e463e3980c115f2e669e390fbd629f5fd515e`, arbre `da94a698fa6e867a183740c1f6d66730a74d8ee7`.
- **Rapprochement :** B1 (D01–D23), B3, carnets A1/A2, analyses d'erreurs et fiches techniques versus Google B2 (gid=180111056). Les 65 lignes existantes A4:I68 n'ont ni perdu ni changé de valeur ; 21 lignes complémentaires ont été ajoutées (11 références d'anomalies dont E0007 sans D attribué, trois compléments de patchs historiques, trois commits documentaires non numérotés des 23–24/12, P0028, P0029, le renommage du 26/12 et la proposition P0030). Les 86 lignes désormais présentes dans Google B2 sont transcrites dans B2 Markdown ; la relecture du tableau confirme la concordance des 16 colonnes et la conservation des 65 lignes initiales. Aucun statut fonctionnel n'est clos par rapprochement.
- **Règle :** B2 est cumulatif ; une évolution par patch × chantier × sous-chantier/diagnostic crée une ligne liée et datée, sans effacement, écrasement ou renumérotation des lignes antérieures. Dates de preuve, commit UTC, application locale, validation/mesure terrain et rapprochement distinctes. Les dates non attestées restent vides.
- **Bilan documentaire :** initialisation de `docs/suivi/B2-CHANTIER_EN_COURS.md`, ajout des présentes entrées dans `docs/suivi/B3-CHANTIER_HISTORIQUE.md`. B1 et les carnets inchangés ; aucune nouvelle modification de code, test, configuration, ni du dépôt ReineRouge. Les chemins encore périmés suite aux renommages restent à corriger lors de la révision des liens et configurations de MasterContext. Le registre B3 antérieur est conservé intégralement.
- **Contrôles de livraison :** comparaison des blobs matérialisés avec la base Git ; concordance B2 Markdown/Google, identifiants uniques, 23 chantiers et 13 références E, dates séparées et aucune altération antérieure ; application et réversion Git en copie isolée. Aucun test runtime : `src/` non consulté. Aucune validation D19c ou implémentation MasterData n'est affirmée.
- **Suite :** Nicolas vérifie et publie le patch ; consigner ensuite cette publication (nouvelle ligne B2 et complément B3) sans modifier les faits antérieurs. Continuer la revue des sources et liens avant d'automatiser la construction des contextes.
