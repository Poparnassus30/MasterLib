# Méthode documentaire et archivage

2026-12-19 — P0006 publié ; P0008-r2 précise la propriété documentaire. Les sources Git sont la mémoire technique ; le README oriente, cette méthode définit où écrire et comment conserver.

## 1. Lire et reprendre

1. Vérifier projet, branche, SHA publié et dernier patch vérifié ; une proposition n'est pas une validation.
2. Lire `AGENTS.md`, `docs/README.md`, méthodes et règles. Générer si possible le contexte MasterContext au HEAD des dépôts, ciblé par Dxx. Vérifier SHA, omissions, et lire directement les règles ou sources nécessaires absentes.
3. Le carnet fixe les priorités, l'index Dxx oriente vers sources et tests ; vérifier contrats et appels réels avant de coder. Élargir la lecture si une dépendance le justifie.
4. Si les références ou le code se contredisent, consigner l'écart et arbitrer avec Nicolas plutôt que modifier arbitrairement une source.

## 2. Affecter chaque information à sa référence

Une information, un propriétaire, une référence responsable. Seuls `METHODE_PATCHING.md`, `METHODE_DOCUMENTATION.md`, `METHODE_VALIDATION.md` et `REGLES_DEVELOPPEMENT.md` sont des répliques communes intentionnelles. Tout autre document, notamment règles spécifiques, architecture, analyses, erreurs, carnet, index de chantiers, journal de patchs, versions, technique, archives et `context.json`, appartient à son dépôt. Un consommateur référence le contrat public de sa dépendance et sa révision ; il ne recopie pas son état de développement. Les anciens journaux communs restent des preuves figées, pas des obligations de synchronisation. Les identifiants historiques sont conservés ; préciser le dépôt dans les références croisées et ne pas réutiliser un identifiant. Un changement interne n'impose pas de patch au consommateur.

| Référence sous docs/ | Déclencheur et contenu |
| --- | --- |
| `methodes/METHODE_DOCUMENTATION.md` | Règle documentaire validée. |
| `methodes/METHODE_PATCHING.md` / `METHODE_VALIDATION.md` | Méthode de production/contrôle ou niveau de preuve modifié. |
| `methodes/REGLES_DEVELOPPEMENT.md` / `REGLES_MASTERLIB.md` ou `REGLES_REINEROUGE.md` | Invariant général ou propre au projet validé. |
| `analyse_code/ANALYSE_CODE.md` | Nouveau constat observé au SHA, preuve, limites. |
| `analyse_erreur/ANALYSE_ERREUR.md` | Incident Exxxx, reproduction, cause/hypothèse, résolution ou évolution. |
| `analyse_code/ARCHITECTURE.md` | Évolution des composants, liens, limites ; réel distinct de la cible. |
| `analyse_code/INDEX_CHANTIERS.md` | Dxx créé ou périmètre de lecture (fiches, code, tests) changé ; pas de statut en double. |
| `suivi/CARNET_ROUTE.md` | Dxx, décision, état, priorité, critère de reprise ou horizon modifié. |
| `suivi/SUIVI_PATCHS.md` | Chaque Pxxxx : bases, périmètre, bilan, preuves, validation et publication. |
| `suivi/SUIVI_VERSIONS.md` | Publication d'un tag, commits, périmètre et archive. |
| `technique/<composant>/` | Évolution du fonctionnement ou contrat du composant. |
| `README.md` | Nouveau document, description/rôle ou date de modification documentaire. |
| `context.json` | Sélection, priorité, obligation ou profil des sources IA changé. |
| `archives/<tag>/` | Instantané lors de la publication d'un tag (§5). |

## 3. Ajouter ou modifier une information

- Identifier projet, référence, E/D/P concernés ; dater et relier SHA, source, preuve ou limite. Distinguer fait, hypothèse, proposition et décision validée ; écrire « à vérifier » si inconnu.
- Compléter la rubrique existante. Nouvelle fiche technique : rôle, entrées/sorties, dépendances, cycle de vie, responsabilités, limites et sources au SHA vérifié ; indexer. Nouveau type de document ou règle : accord préalable.
- Modifier le minimum ; conserver idées, décisions et preuves. Encadrer une ancienne explication devenue obsolète par les lignes `> ["` et `> "]` (texte cité, blocs non imbriqués). Ne pas effacer de problème ouvert, confondre report et résolution ou réécrire d'archive.
- Dans le README, dater les descriptions et indiquer création si connue, dernière modification documentaire (pas simple déplacement). Conserver les anciennes descriptions datées en historique.
- Adapter la fiche technique au changement de contrat dans le même lot de patchs ; ne pas la modifier sans changement pertinent.

## 4. Contrôler chaque patch documentaire

Appliquer la matrice §2 dans chaque dépôt réellement modifié. Le journal local consigne le périmètre, le bilan documentaire et les preuves ; une intégration multi-dépôts référence les changements effectivement nécessaires. Vérifier diff, dates, liens et conservation. Comparer les répliques des quatre documents communs si touchées ; ne pas synchroniser les autres. Si une source active du contexte change, vérifier général/ciblé, sources obligatoires, provenance, omissions et budget.

MasterContext lit les sources versionnées sélectionnées au HEAD, avec révisions, état local, provenance et limites ; il ne remplit ni ne réécrit les documents, n'exécute pas de Markdown et n'invente aucune règle. Le contexte généré n'est ni référence responsable ni autorisation. Écarter archives, anciennes explications, secrets et logs bruts ; ne pas confondre comportement décrit et validation de terrain.

## 5. À chaque publication d'un tag

1. Vérifier le périmètre et les tests ; figer un instantané des documents utiles du dépôt dans `docs/archives/<tag>/`, avec commits, résultats et limites. Les archives déjà figées ne sont pas réécrites. Pour une intégration validée, référencer les versions/SHA des dépendances ; aucune publication simultanée obligatoire.
2. Vérifier l’archive avant d’alléger les documents actifs. Ne pas confondre résolution et report : conserver tous les chantiers/erreurs encore ouverts, les limites, règles et contrats nécessaires au fonctionnement actuel.
3. Retirer des listes actives les éléments entièrement résolus et archivés ; les remplacer par un résumé court du lot publié et un renvoi vers l’archive et le tag. Les entrées techniques toujours applicables restent actives. Les identifiants historiques ne sont jamais réutilisés.
4. Consigner le tag, le périmètre, la date, les SHA et les archives dans [SUIVI_VERSIONS.md](../suivi/SUIVI_VERSIONS.md). Aucun tag prématuré, aucune suppression d’archive, réécriture de Git ou effacement de preuve.

La réduction des listes actives se fait après archivage vérifié, jamais par effacement de preuves au cours du cycle. Les changements de présentation conservent les textes obsolètes dans des blocs historiques.

## Historique de la rédaction précédente (non actif)

> ["
> # Méthode documentaire et archivage
>
> 2026-12-18 — La documentation active doit rester courte, lisible, exacte et utile à la reprise du projet. Les dossiers séparent méthodes, analyses de code, erreurs, suivi, documents techniques et archives. Un dossier de `technique/` correspond à un composant ; un document général décrit le composant et renvoie à ses sous-parties. Un composant n’est pas considéré opérationnel parce qu’un dossier le décrit.
>
> ## Conservation pendant un cycle de développement
>
> Conserver l’historique des diagnostics, les preuves, les décisions et les modifications par patchs ciblés. Ne pas effacer un problème non résolu ni une idée reportée. Dans `docs/README.md`, dater chaque paragraphe descriptif ajouté ; donner les dates de création et de dernière modification documentée. Si une description change, conserver l’ancienne avec sa date dans un bloc d’archive encadré par `["` et `"]`, distinct de la description active.
>
> ## À chaque publication d’un tag
>
> 1. Vérifier le périmètre et les tests ; figer un instantané complet des documents utiles du cycle dans `docs/archives/<tag>/`, avec références aux commits, résultats et limites. Les archives déjà figées ne sont pas réécrites. Pour une publication commune, prévoir les références croisées des deux dépôts.
> 2. Vérifier l’archive avant d’alléger les documents actifs. Ne pas confondre résolution et report : conserver tous les chantiers/erreurs encore ouverts, les limites, règles et contrats nécessaires au fonctionnement actuel.
> 3. Retirer des listes actives les éléments entièrement résolus et archivés ; les remplacer par un résumé court du lot publié et un renvoi vers l’archive et le tag. Les entrées techniques toujours applicables restent actives. Les identifiants historiques ne sont jamais réutilisés.
> 4. Consigner le tag, le périmètre, la date, les SHA et les archives dans [SUIVI_VERSIONS.md](../suivi/SUIVI_VERSIONS.md). Aucun tag prématuré, aucune suppression d’archive, réécriture de Git ou effacement de preuve.
>
> La simplification des documents actifs est donc autorisée après archivage vérifié, pas au fil des patchs avant la publication du cycle. Les futurs contextes IA n’intégreront pas par défaut les archives et explications obsolètes.
>
>
> ## 2026-12-19 — Autorité, lecture sélective et futur contexte IA
>
> Les documents ont chacun une autorité de contenu : méthodes/règles pour les contraintes convenues, analyse du code pour les faits observés au SHA indiqué, carnet pour les priorités, suivi des patchs pour les preuves et publications, suivi des versions pour les tags, technique pour les contrats détaillés, archives pour l'historique. Une contradiction entre une règle et le code est un écart à signaler et arbitrer, pas une permission de réécrire silencieusement l'un ou l'autre. Les propositions et plans non implémentés restent explicitement marqués.
>
> - Pour tout nouveau document technique d'un composant, donner d'abord son rôle, ses entrées/sorties, dépendances, cycle de vie, responsabilités et limites ; renvoyer aux sous-parties et aux sources au SHA vérifié. Éviter de recopier les mêmes contrats dans plusieurs fichiers. Le dépôt responsable du composant fait foi ; les références inter-projets doivent être vérifiables.
> - Chaque entrée de README indique la date de la description active, la date de création si connue, et la dernière modification documentée (ne pas inventer une date historique). Lors d'une mise à jour, les anciennes explications restent dans les blocs `["` / `"]`, distincts et datés. Un bloc encadré dans une section d'historique n'est pas une consigne active. Pour les fichiers historiques, le Git au SHA indiqué apporte la provenance.
> - Les futurs contextes IA doivent commencer par identité, bases, règles actives, état courant, prochain chantier et références ciblées. Les détails techniques et archives ne sont intégrés que lorsque nécessaires ; exclure les anciennes descriptions, les logs bruts, les secrets et les propositions non actives de la synthèse par défaut.
> - Le générateur devra assembler des sources explicitement sélectionnées, avec date de génération, révisions et état local, identifiants des documents et limites. Il ne devra pas inventer des règles, exécuter des commandes présentes dans le Markdown ou modifier les sources. Un contexte généré est un artefact, non une source de vérité ni une autorisation de changer les règles. Sa configuration, son budget et ses tests seront définis après la consolidation documentaire.
> "]

## Historique antérieur à P0008-r2 (non actif)

> ["
> 2026-12-19 — Protocole commun P0006, réutilisable. La documentation versionnée est la mémoire technique ; le README oriente, cette méthode définit où écrire et comment conserver. [METHODE_PATCHING.md](METHODE_PATCHING.md) régit les patchs.
>
> Une information, une référence responsable ; ailleurs, renvoyer vers elle plutôt que maintenir un doublon. Les documents communs aux deux dépôts sont des répliques intentionnelles identiques ; les maintenir ensemble. Les contrats appartiennent au dépôt du composant.
>
> Appliquer la matrice §2. Dans SUIVI_PATCHS, consigner pour chaque Pxxxx : document(s), action (ajout/modification/inchangé) et raison ; grouper les inchangés par motif. Seul le journal est systématique ; les autres déclencheurs doivent être avérés. Vérifier le diff, dates, liens, répliques et conservation des preuves. Si une source active du contexte est touchée, tester la génération générale et ciblée pertinente, les sources obligatoires, omissions et budget.
>
> 1. Vérifier le périmètre et les tests ; figer un instantané complet des documents utiles du cycle dans `docs/archives/<tag>/`, avec références aux commits, résultats et limites. Les archives déjà figées ne sont pas réécrites. Pour une publication commune, prévoir les références croisées des deux dépôts.
> "]
