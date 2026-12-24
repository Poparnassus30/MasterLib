# Suivi des versions — MasterLib

2026-12-19 — P0008-r2 : document propre à MasterLib. Les observations et références croisées antérieures restent des preuves datées ; les évolutions métier relèvent du dépôt ReineRouge.

2026-12-19 — Inventaire vérifié sur GitHub des tags annotés existants. Tous les tags listés ont une signature vérifiée par GitHub. Les noms sont repris exactement, y compris les différences de ponctuation. Les dates de publication ci-dessous proviennent des taggers (UTC) ; elles correspondent au même jour en Europe/Paris. Ne jamais déduire une fonctionnalité validée du seul nom d’un tag.

| Tag | Date | MasterLib — commit ciblé | ReineRouge — commit ciblé | Périmètre / preuve |
| --- | --- | --- | --- | --- |
| `v0.1.0-alpha.1` | 2026-11-19 | [`3bd2dc2`](https://github.com/Poparnassus30/MasterLib/commit/3bd2dc2d09ddfde22e28f4b526550a27a4b52953) | Aucun tag de ce nom | Message : état après intégration des historiques des modules. |
| `v0.1.0-alpha.2` | 2026-11-20 | [`ffefd08`](https://github.com/Poparnassus30/MasterLib/commit/ffefd08bc6c87b76ed7283a639b98427c76d23b5) | Aucun tag de ce nom | Message de version uniquement ; périmètre fonctionnel à documenter si nécessaire. |
| `v0.1.0-alpha.3` | 2026-12-12 | [`f10cd83`](https://github.com/Poparnassus30/MasterLib/commit/f10cd831dbe8800ba73bfd86cb3905dc3eb0e606) | [`3a8ffcf`](https://github.com/Poparnassus30/reinerouge/commit/3a8ffcf275634268eef35d92e07b452064dfcfbe) | Tags signés ; voir réserve de référence croisée ci-dessous. |
| `v0.1.0-alpha-4` | 2026-12-17 | [`17418d4`](https://github.com/Poparnassus30/MasterLib/commit/17418d4ab019c3f33fa8cb07c5d90848a29def84) | [`e071dd4`](https://github.com/Poparnassus30/reinerouge/commit/e071dd4a28016ff60d6531cfcc33dde92c8654ea) | Références croisées exactes dans les messages signés ; [diagnostic figé](../archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md). |

Pour alpha.3, le message du tag ReineRouge indique une validation avec MasterLib `71358bb`, alors que le tag MasterLib `v0.1.0-alpha.3` vise `f10cd83`. Noter l’écart de références sans conclure à une incompatibilité ni modifier les tags. La validation exacte de cette ancienne paire n’est pas réétablie par cet inventaire.

## État de développement depuis alpha-4

- P0001 est publié sur `dev` : MasterLib `6b4ab4969ab692b2af8aea437c12705a3577edb7`, ReineRouge `80d12270d3b5b9ac608ed4afad08d558da3e1e8d`. Réorganisation documentaire uniquement ; voir [suivi des patchs](SUIVI_PATCHS.md).
- `v0.1.0-alpha-5` n’existe dans aucun des deux dépôts à la date de vérification. La cible reste à confirmer selon le [carnet de route](CARNET_ROUTE.md). Aucune nouvelle version ne résulte de P0002.

## Publication suivante

Avant un nouveau tag MasterLib : fixer le périmètre, vérifier les tests et limites, préparer et vérifier l’archive locale, consigner le tag signé et les SHA/versions des consommateurs réellement testés. Un tag ReineRouge distinct n’est nécessaire que si son cycle de publication le justifie. Après archive vérifiée, alléger selon la [méthode documentaire](../methodes/METHODE_DOCUMENTATION.md).

## Historique de l’ouverture du document

> ["
>
> 2026-12-18 — Point de départ : `v0.1.0-alpha-4` ; la cible alpha suivante n’est pas publiée par P0001-r2. Les preuves et références de la version de départ sont dans le [diagnostic archivé](../archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md) et le [carnet de supervision](CARNET_ROUTE_SUPERVISION_WEB.md).
>
> À consolider : inventaire des tags vérifiés, commits associés des deux dépôts, périmètres, résultats, limites et liens d’archives. À chaque nouveau tag, archiver avant d’alléger les documents actifs conformément à la [méthode documentaire](../methodes/METHODE_DOCUMENTATION.md).
>
> "]

## Historique antérieur à P0008-r2 (non actif)

> ["
> # Suivi des versions
> "]

> ["
> Avant tout nouveau tag : fixer le périmètre, vérifier les tests et les limites, préparer et vérifier l’archive du cycle, contrôler les deux révisions associées, puis consigner les messages croisés signés et leurs références. Après archivage vérifié, alléger les documents actifs selon la [méthode documentaire](../methodes/METHODE_DOCUMENTATION.md). Mettre à jour ce registre avec les SHA et preuves vérifiés après publication.
> "]
