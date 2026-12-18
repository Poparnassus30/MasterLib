# Méthode de patching

2026-12-18 — Cadre commun validé pour le développement MasterLib / ReineRouge : réfléchir, analyser, cadrer, produire, tester, appliquer, valider, publier et suivre. La méthode sera complétée par un patch spécifique après le reclassement.

1. Vérifier les branches et SHA publiés, puis l’état local ; identifier les fichiers et contrats concernés.
2. Analyser le code actif et fixer le diagnostic `Dxx`, le périmètre et les critères de validation avant de modifier.
3. Préparer un patch `Pxxxx` ciblé sur copie isolée ; relever ses bases Git, fichiers, tests, limites et ordre d’application. Ne pas mélanger de refonte hors périmètre.
4. Vérifier le diff, `git apply --check` et l’application réelle sur la base ; tests de non-régression adaptés au changement. Un patch documentaire nécessite des vérifications documentaires, pas une prétendue nouvelle validation du runtime.
5. Nicolas applique, teste, valide, réalise les commits signés et les pushs. En cas d’écart de base ou de conflit, arrêter et réanalyser ; aucune application forcée.
6. Contrôler les publications GitHub et mettre à jour le [carnet](../suivi/CARNET_ROUTE.md), le [journal des patchs](../suivi/SUIVI_PATCHS.md) et les documents spécialisés par diff ciblé. Une livraison ou un test isolé ne vaut pas validation de terrain.

En cas de nouvelle conversation, lire d’abord l’[index documentaire](../README.md), puis les méthodes, le carnet et les documents du chantier. Le générateur de contexte sera réalisé seulement après consolidation de ces informations.

Voir [méthode de documentation](METHODE_DOCUMENTATION.md) et [méthode de validation](METHODE_VALIDATION.md).
