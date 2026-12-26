---
id: "methode_patching"
title: "Méthode de patching"
description: "Procédure de préparation, vérification, application, validation et publication signée des patchs."
category: "methode"
role: "methode"
shared: true
---

# Méthode de patching

2026-12-19 — P0008-r2 : méthode générale commune, P0003/P0006 publiés. Nicolas valide le périmètre, les résultats terrain, les commits signés, pushs et tags.

## 1. Identifiants et état de référence

- `Exxxx` : anomalie ou problème documenté, avec preuve et cause confirmée ou hypothèse explicitement séparée ; `Dxx` : diagnostic/chantier, jamais un numéro de commit ; `Pxxxx` : lot de patchs concret, qui peut porter sur un Dxx ou plusieurs Dxx explicitement liés dans un même périmètre cohérent, ou être documentaire. `r2`, etc. : correction d'une proposition non publiée. Un patch suivant conserve les identifiants de chantier et d'erreur, mais reçoit un nouvel identifiant Pxxxx. Ne jamais réutiliser les anciens identifiants, même après archivage.
- Un chantier peut être ouvert, à mesurer, en cours, partiel, validé sur son périmètre ou différé. La validation d'une partie ne clôt pas les scénarios restants. Un patch est proposé, vérifié/testé isolément, validé par Nicolas, puis publié et contrôlé (ou remplacé/rejeté avec raison). Voir [méthode de validation](METHODE_VALIDATION.md).
- La version est un tag Git publié, pas un patch ni la tête `dev`. Un commit documentaire ne modifie pas à lui seul une version du logiciel.

## 2. Avant de coder ou reprendre une conversation

1. Appliquer le protocole de [lecture et reprise](METHODE_DOCUMENTATION.md#1-lire-et-reprendre) : lire l'index, règles et contexte MasterContext si disponible ; vérifier les omissions, puis consulter le carnet, le journal et l'index des chantiers. Lire directement les analyses, contrats et sources nécessaires avant de modifier.
2. Identifier le dépôt propriétaire de chaque changement ; vérifier les têtes complètes, publications signées et état local des dépôts concernés et les révisions des dépendances nécessaires. Ne pas patcher une dépendance ou un consommateur pour le seul motif qu'il est utilisé en test. Si les bases diffèrent, arrêter et identifier l'état.
3. Analyser uniquement le périmètre nécessaire au chantier et ses dépendances : points d'entrée réellement exécutés, appels et consommateurs, processus/threads, contrats de messages et d'états, configuration, ressources et tests. Distinguer code actif, code historique, squelette et architecture future.
4. Définir avec Nicolas le symptôme, l'objectif, les non-objectifs, la méthode de validation, les invariants et les risques. Établir la référence avant modification (environnement, résultats et exclusions). Un changement d'architecture, de sécurité, de contrat public ou de périmètre non convenu demande un cadrage explicite.

## 3. Produire le patch

- Travailler dans une copie isolée de la révision exacte. Préférer la modification minimale dans les abstractions existantes ; ne pas réimplémenter un service, ajouter une dépendance, activer un module historique ou reformater hors périmètre pour résoudre un problème local.
- Générer un vrai diff Git avec chemins `a/` et `b/` et index, incluant les créations et déplacements convenus. Vérifier le diff, le périmètre, les suppressions accidentelles et les tests. Appliquer le diff lui-même sur une seconde copie exacte ; vérifier le résultat et sa réversion sur cette copie (jamais sur un poste contenant du travail non sauvegardé).
- Livrer un diff indépendant par dépôt réellement modifié (`Projet-Pxxxx-Dxx-objet.patch` ou `Projet-Pxxxx-DOC-objet.patch`, suffixe de révision en cas de remplacement). Donner bases complètes, ordre, statistiques, tests et limites. Pas de patch de synchronisation d'un suivi propre à un autre dépôt. Comparer uniquement les quatre méthodes/règles générales communes si elles sont modifiées.

### Contrôle de la conformité au type de composant (2026-12-19)

Avant d'ajouter une unité exécutable, lire les règles spécifiques du projet ; vérifier son contrat public, ses modes d'utilisation exigés, la découverte si applicable, les permissions, le cycle d'exécution, les erreurs, les résultats et la compatibilité des consommateurs. Les critères techniques propres à MasterLib sont dans ses règles et ses fiches, pas dans cette méthode commune.

## 4. Appliquer, valider et publier

Sur le dépôt local correspondant, Nicolas vérifie d'abord la branche, le SHA intégral et la propreté du travail. Le contrôle doit réussir avant l'application ; exemple avec une base et un chemin à renseigner :

```bash
BASE='SHA_COMPLET_ANNONCE'
PATCH='/chemin/vers/patch.patch'
git status --short --branch
# Ne poursuivre que si dev, HEAD exact et travail propre.
if [ "$(git branch --show-current)" = dev ] &&
   [ "$(git rev-parse HEAD)" = "$BASE" ] &&
   [ -z "$(git status --porcelain)" ]; then
    git apply --index --check "$PATCH" && git apply --index "$PATCH"
else
    echo 'STOP : branche, base ou travail local non conforme'
fi
git diff --cached --check
git diff --cached --stat
```

Relire les fichiers effectivement modifiés et effectuer les essais convenus avant `git commit -S` et `git push origin dev`. Ne jamais pousser automatiquement, forcer, fusionner ou taguer au nom de Nicolas. Si une application échoue, analyser ; ne pas utiliser `--reject`, `--force` ou une commande destructive pour faire passer le patch. Pour revenir sur un patch non commité, uniquement si aucune modification locale supplémentaire n'existe, vérifier la réversion avec `git apply -R --index --check` avant décision. Pour un commit publié, corriger par un nouveau commit, pas par réécriture de l'historique.

## 5. Consigner et reprendre

- Avant livraison, consigner dans le journal de Pxxxx le **bilan documentaire** : documents ajoutés, modifiés et inchangés (groupables), avec raisons, selon la [matrice de référence](METHODE_DOCUMENTATION.md#2-affecter-chaque-information-à-sa-référence). Le diff, les dates, les contrôles et les preuves doivent correspondre à ce bilan ; tester le contexte si une source active est modifiée.
- Pendant le cycle, chaque événement utile est daté et relié aux Dxx/Exxxx/Pxxxx pertinents. Actualiser seulement l'état courant et les références réellement modifiées ; conserver la preuve ancienne et un historique distinct. Le [journal](../suivi/SUIVI_PATCHS.md) consigne les bases, fichiers, tests, validation et publication. L'[analyse](../analyse_code/ANALYSE_CODE.md) porte les constats ; le [carnet](../suivi/CARNET_ROUTE.md) porte les priorités ; les [versions](../suivi/SUIVI_VERSIONS.md) portent les tags, pas un duplicata de chaque commit.
- Après push, vérifier parents, SHA, signatures, périmètre, arbres et, si touchées, méthodes communes. Ne pas refaire les mêmes essais si les arbres correspondent. Consigner le SHA au prochain patch utile dans le journal du dépôt propriétaire.
- Le prochain contexte part du dernier état vérifié, jamais du dernier patch simplement proposé. Ne pas refaire une correction déjà validée sans un nouveau constat. À chaque tag, alléger uniquement les points résolus dont l'archive a été vérifiée selon la [méthode documentaire](METHODE_DOCUMENTATION.md).


## Historique de la première rédaction (2026-12-18, non actif)

> ["
>
> 2026-12-18 — Cadre commun validé pour le développement MasterLib / ReineRouge : réfléchir, analyser, cadrer, produire, tester, appliquer, valider, publier et suivre. La méthode sera complétée par un patch spécifique après le reclassement.
>
> 1. Vérifier les branches et SHA publiés, puis l’état local ; identifier les fichiers et contrats concernés.
> 2. Analyser le code actif et fixer le diagnostic `Dxx`, le périmètre et les critères de validation avant de modifier.
> 3. Préparer un patch `Pxxxx` ciblé sur copie isolée ; relever ses bases Git, fichiers, tests, limites et ordre d’application. Ne pas mélanger de refonte hors périmètre.
> 4. Vérifier le diff, `git apply --check` et l’application réelle sur la base ; tests de non-régression adaptés au changement. Un patch documentaire nécessite des vérifications documentaires, pas une prétendue nouvelle validation du runtime.
> 5. Nicolas applique, teste, valide, réalise les commits signés et les pushs. En cas d’écart de base ou de conflit, arrêter et réanalyser ; aucune application forcée.
> 6. Contrôler les publications GitHub et mettre à jour le [carnet](../suivi/CARNET_ROUTE.md), le [journal des patchs](../suivi/SUIVI_PATCHS.md) et les documents spécialisés par diff ciblé. Une livraison ou un test isolé ne vaut pas validation de terrain.
>
> En cas de nouvelle conversation, lire d’abord l’[index documentaire](../README.md), puis les méthodes, le carnet et les documents du chantier. Le générateur de contexte sera réalisé seulement après consolidation de ces informations.
>
> Voir [méthode de documentation](METHODE_DOCUMENTATION.md) et [méthode de validation](METHODE_VALIDATION.md).
>
> "]

## Historique P0003 — consigne de lecture remplacée par P0006

> ["
> 1. Lire l'[index](../README.md), les méthodes, les règles générales et règles du projet, le [carnet](../suivi/CARNET_ROUTE.md), la [revue du code](../analyse_code/ANALYSE_CODE.md) et le [journal des patchs](../suivi/SUIVI_PATCHS.md). Consulter les erreurs et documents spécialisés liés au chantier. Plus tard, le contexte IA généré servira de porte d'entrée compacte, sans remplacer ces références.
> "]

> ["
> 2026-12-19 — Révision proposée P0003 : méthode commune MasterLib / ReineRouge, réutilisable pour les futurs projets. Réfléchir, analyser et cadrer avant de produire ; ne pas élargir le chantier sans accord. Nicolas reste responsable de la validation de terrain, des commits signés, des pushs et des tags.
> "]

## Historique antérieur à P0008-r2 (non actif)

> ["
> 2026-12-19 — Méthode P0003 publiée, révision P0006 proposée : méthode commune MasterLib / ReineRouge, réutilisable pour les futurs projets. Réfléchir, analyser et cadrer avant de produire ; ne pas élargir le chantier sans accord. Nicolas reste responsable de la validation de terrain, des commits signés, des pushs et des tags.
>
> 2. Vérifier les têtes GitHub complètes des deux branches `dev` et les dernières publications signées ; figer les SHA exacts (40 caractères) et l'état local. Si un patch attendu n'est pas publié, ou si les têtes diffèrent des bases annoncées, arrêter et identifier le nouvel état avant de continuer. Ne pas reconstruire tout le dépôt pour une simple évolution documentaire si les arbres Git et les sources utiles sont déjà vérifiés.
>
> - Livrer un fichier indépendant par dépôt concerné : `MasterLib-Pxxxx-Dxx-objet.patch` / `ReineRouge-Pxxxx-Dxx-objet.patch`, ou `...-DOC-objet.patch` ; numéro de révision si remplacement d'une proposition. Donner les bases complètes, l'ordre d'application, le diff attendu, les tests, les résultats et les limites. Aucun patch vide pour un dépôt non concerné ; indiquer ce fait. Comparer les documents communs octet par octet lorsque touchés.
>
> - Après push, vérifier les parents, SHA, signatures GitHub, périmètre du diff, arbres et synchronisation des documents. Si les arbres réels correspondent aux arbres testés, ne pas refaire les mêmes vérifications coûteuses. Ajouter le SHA du commit documentaire au prochain patch utile : un commit ne peut pas contenir son propre SHA.
>
> ## 4. Appliquer, valider et publier
> "]
