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


## 2026-12-19 — Autorité, lecture sélective et futur contexte IA

Les documents ont chacun une autorité de contenu : méthodes/règles pour les contraintes convenues, analyse du code pour les faits observés au SHA indiqué, carnet pour les priorités, suivi des patchs pour les preuves et publications, suivi des versions pour les tags, technique pour les contrats détaillés, archives pour l'historique. Une contradiction entre une règle et le code est un écart à signaler et arbitrer, pas une permission de réécrire silencieusement l'un ou l'autre. Les propositions et plans non implémentés restent explicitement marqués.

- Pour tout nouveau document technique d'un composant, donner d'abord son rôle, ses entrées/sorties, dépendances, cycle de vie, responsabilités et limites ; renvoyer aux sous-parties et aux sources au SHA vérifié. Éviter de recopier les mêmes contrats dans plusieurs fichiers. Le dépôt responsable du composant fait foi ; les références inter-projets doivent être vérifiables.
- Chaque entrée de README indique la date de la description active, la date de création si connue, et la dernière modification documentée (ne pas inventer une date historique). Lors d'une mise à jour, les anciennes explications restent dans les blocs `["` / `"]`, distincts et datés. Un bloc encadré dans une section d'historique n'est pas une consigne active. Pour les fichiers historiques, le Git au SHA indiqué apporte la provenance.
- Les futurs contextes IA doivent commencer par identité, bases, règles actives, état courant, prochain chantier et références ciblées. Les détails techniques et archives ne sont intégrés que lorsque nécessaires ; exclure les anciennes descriptions, les logs bruts, les secrets et les propositions non actives de la synthèse par défaut.
- Le générateur devra assembler des sources explicitement sélectionnées, avec date de génération, révisions et état local, identifiants des documents et limites. Il ne devra pas inventer des règles, exécuter des commandes présentes dans le Markdown ou modifier les sources. Un contexte généré est un artefact, non une source de vérité ni une autorisation de changer les règles. Sa configuration, son budget et ses tests seront définis après la consolidation documentaire.
