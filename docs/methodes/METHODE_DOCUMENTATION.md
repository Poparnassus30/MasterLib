# Méthode documentaire et archivage

2026-12-18 — La documentation active doit rester courte, lisible, exacte et utile à la reprise du projet. Les dossiers séparent méthodes, analyses de code, erreurs, suivi, documents techniques et archives. Un dossier de `technique/` correspond à un composant ; un document général décrit le composant et renvoie à ses sous-parties. Un composant n’est pas considéré opérationnel parce qu’un dossier le décrit.

## Conservation pendant un cycle de développement

Conserver l’historique des diagnostics, les preuves, les décisions et les modifications par patchs ciblés. Ne pas effacer un problème non résolu ni une idée reportée. Dans `docs/README.md`, dater chaque paragraphe descriptif ajouté ; donner les dates de création et de dernière modification documentée. Si une description change, conserver l’ancienne avec sa date dans un bloc d’archive encadré par `["` et `"]`, distinct de la description active.

## À chaque publication d’un tag

1. Vérifier le périmètre et les tests ; figer un instantané complet des documents utiles du cycle dans `docs/archives/<tag>/`, avec références aux commits, résultats et limites. Les archives déjà figées ne sont pas réécrites. Pour une publication commune, prévoir les références croisées des deux dépôts.
2. Vérifier l’archive avant d’alléger les documents actifs. Ne pas confondre résolution et report : conserver tous les chantiers/erreurs encore ouverts, les limites, règles et contrats nécessaires au fonctionnement actuel.
3. Retirer des listes actives les éléments entièrement résolus et archivés ; les remplacer par un résumé court du lot publié et un renvoi vers l’archive et le tag. Les entrées techniques toujours applicables restent actives. Les identifiants historiques ne sont jamais réutilisés.
4. Consigner le tag, le périmètre, la date, les SHA et les archives dans [SUIVI_VERSIONS.md](../suivi/SUIVI_VERSIONS.md). Aucun tag prématuré, aucune suppression d’archive, réécriture de Git ou effacement de preuve.

La simplification des documents actifs est donc autorisée après archivage vérifié, pas au fil des patchs avant la publication du cycle. Les futurs contextes IA n’intégreront pas par défaut les archives et explications obsolètes.
