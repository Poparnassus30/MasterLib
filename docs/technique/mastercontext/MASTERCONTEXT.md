---
id: "mastercontext"
title: "MasterContext — générateur autonome"
description: "Contrat du moteur documentaire, adaptateur job, provenance Git, sélection, limites et cadrage D19c des contextes fractalisés."
category: "technique"
role: "reference_technique"
shared: false
component: "mastercontext"
---

# MasterContext — générateur autonome

2026-12-19 — P0005 a publié une première brique réutilisable hors runtime, sans LLM, sans nouveau service ni modification du noyau. `src/mastercontext/context.py` définit `AIContext` et les métadonnées immuables ; `builder.py` assemble les sources documentaires au commit Git indiqué. `tools/build_ia_context.py` est un point d'accès autonome, sans dépendance supplémentaire. P0006 précise le protocole de mise à jour des documents dans [METHODE_DOCUMENTATION.md](../../methodes/METHODE_DOCUMENTATION.md) : le moteur assemble, l'agent maintient les sources selon leur référence responsable.

## Construction

Chaque dépôt contient `docs/context.json` (schéma 1, nom de projet, sources Markdown déclarées, priorité 0–3, obligatoire ou facultatif, sélection de sections/événements/lignes et diagnostics associés). Priorité 0 : méthodes et règles ; 1 : état, preuves et suivi ; 2 : architecture et index ; 3 : détail du chantier. Les sources communes identiques sont dédupliquées, leurs deux provenances conservées ; une divergence de contenu commun est signalée. À partir de P0008-r2, seules les quatre méthodes/règles générales sont partagées ; les autres sources sont propres à leur dépôt. Un contexte MasterLib seul suffit pour ses chantiers ; ajouter un consommateur seulement si son contrat ou son intégration est étudiée. Les archives, blocs historiques encadrés et fichiers hors `docs/` ne sont pas inclus. Les documents sont lus au `HEAD` de chaque dépôt, les modifications locales sont signalées et ignorées. Aucune commande issue du Markdown n'est exécutée, aucune source n'est générée ou réécrite, aucun secret/log/code ni accès réseau inclus par recherche automatique. Relire le contenu avant de le transmettre : un document versionné peut lui-même contenir des informations sensibles. P0008-r2 conserve les règles prioritaires, le contrat app_core, les états/journaux locaux et les index ciblés obligatoires. Pour tenir le budget conjoint de 65 000 caractères, les sections détaillées d’application des patchs/archivage, le niveau chantier global et certains détails sont à lire à la source ; D09 sélectionne son contrat technique, D17 conserve les paramètres et le cadrage de mesure. Le contexte général renvoie à l’index du dépôt ; le contexte ciblé extrait la ligne Dxx du propriétaire. Ne pas traiter une omission comme une absence de règle.

## Commandes

Depuis MasterLib (Python >= 3.10, Git disponible) :

```bash
python3 tools/build_ia_context.py
python3 tools/build_ia_context.py --diagnostic D17
python3 tools/build_ia_context.py --repo ~/github/MasterLib --repo ~/github/reinerouge --diagnostic D17 --json --timestamped
```

La sortie est `build/ia_context/agent_ia.md` dans le premier dépôt ; `--json` ajoute `agent_ia.json`, `--timestamped` une copie Markdown datée UTC. Fichiers ignorés par Git. `--max-chars` (65 000 par défaut) borne l'export Markdown en caractères, métadonnées incluses ; il n'est pas un compteur de tokens. Une source facultative est omise intégralement si le budget manque ; une source obligatoire qui ne tient pas provoque une erreur. La liste des omissions est indiquée. JSON expose les données structurées et n'a pas la même taille que Markdown. `AGENTS.md` est le point d'entrée statique versionné ; `agent_ia.md` est un résultat, jamais une autorité de modification des règles.

21/12/2026 — P0024 : les profils conjoints D09 et D17 dépassent déjà le budget de 65 000 caractères avec P0023. Utiliser le dépôt propriétaire seul ou augmenter explicitement le budget (75 000 vérifiés sur les deux profils). Pour D05, le cadrage détaillé D05f.4 peut être omis si le budget manque : lire la fiche web au SHA indiqué ; le carnet en contient le résumé. D22 sélectionne obligatoirement le cadrage de purge. Les règles et preuves obligatoires restent requises. P0026 : même limite pour le profil conjoint D19, utiliser 75 000 caractères ou les deux sorties séparées (65 000 chacune).

## D19a — Adaptateur job et contextes

21/12/2026 — P0026 publié : module déclaratif `context` (nom MasterContext), commande par défaut `context.build`, `src/mastermodule/module/module_ai_context/`. Adaptateur léger du moteur existant, aucun changement Kernel/Bus/Service/CLI/Controller. Le runtime lance le job dans le cwd de l'APP_CORE confirmé ; l'autre racine provient exclusivement du checkout fournissant le module et le moteur exécutés. Aucun chemin source ou sortie arbitraire dans le manifeste. Git et les manifestes documentaires réguliers au HEAD des deux racines sont requis ; une roue installée sans checkout, un dépôt manquant, un budget obligatoire insuffisant ou une identité MasterLib non confirmée donnent FAILED explicite, sans succès partiel.

```bash
master context
master context --max-chars 75000
master help context
# Autonome, depuis le clone MasterLib, sans installation ni noyau :
python3 src/mastermodule/module/module_ai_context/main.py --app-root ~/github/reinerouge --output /chemin/dossier-existant
```

- Budget indépendant de 65 000 caractères par MD (1000–250000, pas des tokens). `AIContextBuilder.build_separate` fige les deux HEAD avant lecture, puis réutilise le même assemblage sans mélange des sources. Les modifications locales sont signalées/ignorées ; les fichiers contiennent la provenance, omissions et avertissements. La commande autonome historique `tools/build_ia_context.py` et ses profils restent inchangés.
- Exactement deux artefacts sur succès : `context_masterlib.md`, `context_app_core.md` dans le dossier du job `data/reports/context/<job_id>/` (workspace local). Copie CLI générique sous `tmp/module/context/<job_id>/`, avec permissions 0600. Création exclusive, refus d'écrasement/de lien ; pas de copie CLI en FAILED/CANCELLED. En cas d'interruption brutale, d'éventuels résidus ne sont pas un résultat confirmé (rétention D18/D22).
- En mode programmatique, utiliser le client public existant : `submit_job("context", "context.build", {})`, puis `wait_job(job_id)` ; les artefacts et leurs SHA, projet, dirty, taille et omissions sont retournés par le résultat terminal. Aucun texte documentaire n'est transporté sur le bus. Le profil app existant est requis, aucune permission nouvelle. Les contextes techniques locaux peuvent contenir des informations sensibles versionnées : relire avant partage ; contexte public filtré D19b distinct. P0027 réutilisera ce job ; aucun accès contextuel Web ni diagnostic global à ce stade.
- Tests ciblés `tests/test_context_module.py` : autonomie sans installation, révisions figées, refus des chemins, fichiers privés, budget/absence de manifeste, CLI et APP_CORE authentifiée sous vrai noyau, arrêt d'un Git volontairement ralenti et résultat CANCELLED. Validation terrain attendue.

## D19b — Horizon différé après D09

Prévoir un contexte public pour app_core, issu d’une version identifiée du socle, conforme au [contrat app_core](../../methodes/REGLES_APP_CORE.md) ; récupération programmatique et sélection des informations selon les permissions à concevoir. Ne pas exposer les diagnostics internes, ni confondre contexte et autorisations.

Après D09, étudier la récupération/version des contextes publics, les permissions et un éventuel AIContextManager (cache, cycle de vie de plusieurs contextes) ou service continu seulement si besoin mesuré. MasterDoc reste une intégration future possible. Ne pas dupliquer le moteur documentaire dans le contrôleur.

## D19c — Qualité et fractalisation des contextes

21/12/2026 — Arbitrage Nicolas après consultation du rapport « Analyse MasterContext MasterLib » de Gemini (14:17, analyse externe du contexte général généré au SHA P0026 `6c4d1f7e1932f1e2e68b7cf982e82badafa7fa0e`). Nouveau sous-chantier prioritaire avant D18 complément/D23/D05f.4c ; D19a reste publié sur le périmètre observé et D19b (gestion/cache/contexte public) reste différé. P0027 documente le cadrage, ne corrige pas le générateur. Pause avant nouveau patch.

Constats rapportés à reproduire, non encore qualifiés de bugs du code :
- Entrées sources non incluses répétées ou ambiguës quand un même fichier est sélectionné partiellement et omis ailleurs ; distinguer fichier, profil et section réellement retenue ou omise.
- Titres historiques vides et références à des sections absentes ; décalages de statut documentaire (P0026 proposé au commit publié, anciens statuts de méthodes). P0027 aligne le statut P0026 mais ne résout pas la mécanique.
- Le contexte général n’inclut pas systématiquement la fiche MasterContext, l’index de lecture ou les points d’entrée README/AGENTS ; vérifier le contrat de lecture, la sélection, la provenance et les instructions de repli.
- Pression du budget 65 000 caractères, règles volumineuses et accès technique limité : distinguer choix de profil, perte d’information et véritable anomalie. Les règles obligatoires ne doivent pas disparaître silencieusement.

Direction retenue : fractaliser le contexte — entrée générale compacte, navigation vers les chantiers/composants et contextes ciblés plus détaillés, avec identité/version et limites explicites à chaque niveau. Concevoir les niveaux, critères de sélection/déduplication, frontière compact/détaillé et preuves avant de choisir une structure de fichiers ou un format. Préserver les sources de vérité Git, l’historique, les méthodes communes, l’autonomie du moteur et le contrat intégré D19a (deux MD versionnés, droits, annulation et copie). Aucune nouvelle règle, suppression documentaire, dépendance ou mise en œuvre n’est approuvée par ce seul cadrage.

Prochain lot : examiner `docs/context.json`, `src/mastercontext/`, `tools/build_ia_context.py`, les méthodes et le contexte d’origine ; reproduire les cas avec tests et budget contrôlés, séparer défauts de rendu, politiques de sélection et dette documentaire, convenir du périmètre avec Nicolas. Vérifier les profils général/ciblés, provenance et omissions, budgets mono et multi-dépôts et non-régression du job `context`. Le diagnostic général consommera ensuite le mécanisme validé.

### D19c — P0032 : fondation documentaire et vues par composant (26/12/2026)

Décision de cadrage Nicolas : rendre les documents lisibles par une machine et par un humain, sans multiplier les points de maintenance. Les paramètres variables (dont les chemins) restent centralisés dans les INI ; chaque fiche possède son identité, sa description et sa responsabilité suivant la [méthode documentaire](../../methodes/METHODE_DOCUMENTATION.md). Le manifeste existant reste inchangé pendant cette étape. Aucun comportement du moteur, du job, du CLI, du Kernel ou du Bus n'est modifié.

**Vues cibles, à concevoir et valider avant implémentation :**

| Demande envisagée | Résultat envisagé |
| --- | --- |
| `master context` | Contexte général MasterLib et APP_CORE : préserver le contrat actuel des deux artefacts séparés. |
| `master context masterbus` | Contexte ciblé MasterBus, avec références techniques, règles nécessaires, sources et tests à lire, dépendances justifiées et état du chantier utile. |
| `master context masterkernel` | Même mécanisme générique pour MasterKernel, sans déclaration manuelle d'un nouveau fichier de contexte. |
| `master context D19c` | Extension envisagée de la sélection par chantier/sous-chantier, après définition du contrat ; le moteur historique n'accepte que Dxx. |

Le contexte général présente la vision, les règles incontournables, l'architecture et la feuille de route, avec un index permettant d'approfondir. Pour un composant, sélectionner les fiches par `component` et leurs identifiants, puis exploiter B1 (chantiers, liens aux sources et tests), B2 (sous-chantiers et événements utiles), A1 (priorités actuelles), l'analyse des erreurs (incidents pertinents) et B3 seulement pour les preuves historiques nécessaires. Exemple MasterBus : MASTERBUS.md, MASTERBUS_TRACE.md et MASTERBUS_SECURITE.md partagent component=masterbus ; les références B1/B2 et les dépendances doivent être vérifiées, pas déduites d'un simple mot-clé. Les détails de MasterKernel, MasterStruct ou MasterService sont ajoutés uniquement pour les contrats nécessaires à la demande. Les relations existantes du manifeste seront comparées à cette indexation ; ne pas perdre de sélection obligatoire.

L'index documentaire cible (éventuel `context.json` généré, format à arbitrer) contiendra les chemins détectés, les identifiants, métadonnées, sections et liens vérifiables. Les profils de `mastercontext.ini` sont des intentions de sélection, pas un moteur déjà opérationnel. L'assemblage doit distinguer information de référence, état, preuve historique, constat et hypothèse, signaler toute omission, et respecter les révisions, budgets, permissions et invariants du contrat D19a. Identité inconnue, doublon d'id, référence ambiguë, champ invalide ou source obligatoire absente : échec explicite, pas de contexte silencieusement incomplet. Les fichiers d'archive et le brouillon de README ne sont pas des règles actives.

ReineRouge pourra à terme demander une vue ciblée avant une proposition d'optimisation, charger les sources et tests associés et transmettre une sélection à un cortex spécialisé. La lecture d'un contexte n'accorde ni droit de modification ni droit de commit/push ; validation, permissions et supervision existantes restent inchangées. Forme exacte des commandes, API programmatique, nom et nombre d'artefacts ciblés, niveaux de détail, résolution des relations, accès au code et éventuel cache restent à arbitrer. Les commandes historiques et leurs sorties ne sont pas redéfinies ici.

**Transition :** `docs/context.json` est toujours lu par le moteur au HEAD ; des chemins du manifeste sont devenus obsolètes après P0031, ce qui empêche déjà sa construction générale. Les nouveaux en-têtes et INI ne sont pas interprétés par le moteur actuel et peuvent augmenter son budget ou entraîner un avertissement de divergence des documents communs avec ReineRouge (dépôt laissé inchangé sur décision Nicolas). La remise en fonctionnement et la migration du manifeste sont des travaux distincts de P0032.

## Historique P0005 — description d'origine

> ["
> 2026-12-19 — P0005 propose une première brique réutilisable hors runtime, sans LLM, sans nouveau service ni modification du noyau. `src/mastercontext/context.py` définit `AIContext` et les métadonnées immuables ; `builder.py` assemble les sources documentaires au commit Git indiqué. `tools/build_ia_context.py` est un point d'accès autonome, sans dépendance supplémentaire.
> "]

> ["
> Chaque dépôt contient `docs/context.json` (schéma 1, nom de projet, sources Markdown déclarées, priorité 0–3, obligatoire ou facultatif, sélection de sections/événements/lignes et diagnostics associés). Priorité 0 : méthodes et règles ; 1 : état, preuves et suivi ; 2 : architecture et index ; 3 : détail du chantier. Les sources communes identiques sont dédupliquées, leurs deux provenances conservées ; une divergence de contenu commun est signalée. Les archives, blocs historiques encadrés et fichiers hors `docs/` ne sont pas inclus. Les documents sont lus au `HEAD` de chaque dépôt, les modifications locales sont signalées et ignorées. Aucune commande issue du Markdown n'est exécutée, aucune source n'est générée ou réécrite, aucun secret/log/code ni accès réseau inclus par recherche automatique. Relire le contenu avant de le transmettre : un document versionné peut lui-même contenir des informations sensibles.
> "]

## Historique P0006 — sélection antérieure (non actif)

> ["
> Chaque dépôt contient `docs/context.json` (schéma 1, nom de projet, sources Markdown déclarées, priorité 0–3, obligatoire ou facultatif, sélection de sections/événements/lignes et diagnostics associés). Priorité 0 : méthodes et règles ; 1 : état, preuves et suivi ; 2 : architecture et index ; 3 : détail du chantier. Les sources communes identiques sont dédupliquées, leurs deux provenances conservées ; une divergence de contenu commun est signalée. Les archives, blocs historiques encadrés et fichiers hors `docs/` ne sont pas inclus. Les documents sont lus au `HEAD` de chaque dépôt, les modifications locales sont signalées et ignorées. Aucune commande issue du Markdown n'est exécutée, aucune source n'est générée ou réécrite, aucun secret/log/code ni accès réseau inclus par recherche automatique. Relire le contenu avant de le transmettre : un document versionné peut lui-même contenir des informations sensibles. Depuis P0006, les niveaux global et chantier de la cartographie sont obligatoires, son tableau des composants est facultatif pour laisser de la place aux éléments ciblés.
> "]

## Historique avant P0024 (21/12/2026 — non actif)

> ["
> ## Horizon D19 (différé)
> "]

> ["
> Après D09, créer un adaptateur job `module_ai_context` pilotable par MasterService/MasterModule via MasterBus, exécuté et supervisé comme les autres jobs. Préserver le moteur indépendant pour l'utilisation Python directe ; définir les autorisations, entrées/artefacts, résultats, annulation et tests dans le futur chantier. Un `AIContextManager` chargé du cache ou du cycle de vie de plusieurs contextes (conversations, métier, système, exécution, technique) ou un service continu n'est à concevoir que si besoin mesuré. MasterDoc est une intégration future possible. Ne pas ajouter un deuxième cas particulier dans ModuleController avant D09.
> "]

## Historique avant P0026 (21/12/2026 — non actif)

> ["
> 21/12/2026 — Cadrage D05f.4b (P0026 prévisionnel), avancé avant D09b sans modifier le socle de D09a. Non implémenté. `master context` produit deux fichiers Markdown séparés, un pour MasterLib et un pour l'APP_CORE actif ; le CLI, le diagnostic global et l'app_core autorisée passent par le même job déclaré. Aucun choix de dépôt arbitraire depuis le web. Résoudre les racines depuis le projet confirmé et l'installation effective ; si un dépôt/document Git est absent (roue installée sans checkout, par exemple), l'indiquer explicitement, sans inventer de provenance ni scanner des répertoires arbitraires. Figer les SHA au début ; les modifications locales signalées, pas intégrées. Conserver le script autonome et AIContextBuilder ; utiliser les contrats génériques de MasterModule, MasterService et MasterBus, supervision MasterKernel. Artefacts protégés, résultats/annulation et tests locaux réels.
> "]
