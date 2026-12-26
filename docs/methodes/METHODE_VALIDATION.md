---
id: "methode_validation"
title: "Méthode de validation"
description: "Niveaux de preuve, stratégie de non-régression, exécution et conservation des résultats."
category: "methode"
role: "methode"
shared: true
---

# Méthode de validation

2026-12-19 — Révision proposée P0003. Un résultat est une preuve datée, pour une révision, un environnement et un périmètre précis. L'absence d'erreur apparente ou d'un test exécuté n'est pas une validation.

## Niveaux de preuve

| Étape | Preuve attendue |
| --- | --- |
| Proposition | Diagnostic, critères et patch sur bases identifiées. |
| Vérification documentaire | Diff ciblé, liens, archives, cohérence des fichiers communs, `git apply --index --check`, application/réversion sur copie exacte. Aucun nouveau résultat runtime annoncé. |
| Test isolé | Commandes, environnement, résultats avant/après, limites ; un test simulé n'est pas un test de panne réelle. |
| Validation de terrain | Résultat explicite fourni par Nicolas pour le périmètre ; distinguer ce qui reste non exécuté. |
| Publication contrôlée | SHA, parents, arbres, signatures GitHub, diff et synchronisation des dépôts. Ne pas déduire une validation fonctionnelle d'un commit signé. |

## Matrice de non-régression — méthode générale

Sélectionner les parcours touchés et leurs consommateurs : interfaces publiques, cycle de vie, erreurs et refus, concurrence, arrêt et reprise, résultats et artefacts, configuration, installation et performance. Définir les scénarios spécifiques dans le dépôt responsable, pas dans cette méthode commune. Comparer aux mêmes conditions avant/après ; une suite de tests ne remplace pas un essai réel.

## Exécution et preuves

- Vérifier les SHA concernés, l'environnement, les versions et les chemins d'import réellement utilisés. Identifier les dépendances nécessaires et exclure explicitement les tests non exécutés.
- Exécuter les essais destructifs, pannes, saturations et installations dans un environnement isolé, sans toucher une instance en service. Distinguer réel et simulation.
- Consigner commandes, résultats, critères démontrés et limites dans les références du dépôt propriétaire. En cas de consommateur testé, documenter sa révision et le résultat ; ne pas modifier son dépôt si son contrat ou code reste inchangé.


## Historique de la première rédaction (2026-12-18, non actif)

> ["
>
> 2026-12-18 — Distinguer proposition, application vérifiée sur copie isolée, résultat des tests, validation de Nicolas et publication GitHub vérifiée. Consigner les limites et exclusions ; ne pas assimiler un test non exécuté à une réussite. Les critères de non-régression dépendent du périmètre du patch.
>
> La matrice et les procédures détaillées seront consolidées après le reclassement et la reprise de l’état actuel.
>
> "]

## Historique antérieur à P0008-r2 (non actif)

> ["
> ## Matrice de non-régression — MasterLib / ReineRouge
>
> Sélectionner les parcours touchés et leurs consommateurs ; relever la référence avant puis rejouer les mêmes conditions après. La suite versionnée constitue une base, pas un substitut à des essais de cycle de vie réel.
>
> | Périmètre | Parcours à vérifier selon le changement |
> | --- | --- |
> | Kernel, boot et supervision | `master start`, `status`, `stop`, `reboot` ; PID/PPID, absence de processus orphelins, états terminaux, reprise de worker ; D01/D02 en conditions dégradées. |
> | MasterBus | Requêtes/réponses corrélées, publication, destinataires isolés, refus de droit, réception/réveil, boîte pleine, perte visible, redémarrage du broker. |
> | Module / job | Admission/refus, UUID, quick/full Pyreverse avec les dépendances présentes, quatre artefacts full et provenance, fin/erreur/annulation, consultation après perte de notification ; D18. |
> | ServiceIhm / Rich / web | Snapshot initial, changements, génération/révision, métriques séparées, reprise D07, lecture seule et refus web, navigation UML et trace D05d ; essais réels du rendu si l'interface change. |
> | Configuration / paquet | Relecture réussie et invalide, ajout/retrait de clés, maintien du dernier état valide (D10 à réaliser) ; roue installée hors dépôt, ressources et points d'entrée, compatibilité déclarée. |
> | ReineRouge | Véritable `src/app.py` sous Kernel, inscription au bus, arrêt réel, compatibilité des commandes/contrats utilisés. |
> | Performance | D17 : même charge et même environnement, CPU/RAM, volumes, latences, pertes, état des jobs et retour au repos. Faire les mesures avant de définir des seuils ou modifier le fonctionnement. |
>
> ## Exécution et preuves
>
> - Vérifier le SHA des deux bases, l'interpréteur Python, versions et chemin d'import de MasterLib (`python -c 'import masterbus; print(masterbus.__file__)'`). Éviter de tester sans le savoir la version installée ailleurs.
> - Dans le dépôt MasterLib, dans un environnement de test approprié : `python -m unittest discover -s tests -v`. Pour un clone non installé utiliser `PYTHONPATH="$PWD/src"`. Le test full optionnel est activé avec `MASTERLIB_TEST_PYREVERSE_FULL=1` lorsque Pylint/Pyreverse et Graphviz sont présents. Vérifier les versions réellement utilisées. Séparer tests recensés, exécutés, réussis, échecs et exclusions ; ne pas annoncer la réussite de la suite complète si une partie est exclue.
> - Lancer arrêts, pannes, saturations, essais d'installation et benchmarks sur un projet temporaire distinct, avec identité et répertoires runtime propres ; nettoyage garanti. Ne pas toucher une instance perso en service ni désinstaller l'environnement de développement. Ne pas remplacer un composant réel par un nouveau simulacre pour réussir un test d'intégration.
> - Conserver les résultats nettoyés, les commandes, les critères démontrés et non démontrés dans [SUIVI_PATCHS.md](../suivi/SUIVI_PATCHS.md), les [erreurs](../analyse_erreur/ANALYSE_ERREUR.md) et le [carnet](../suivi/CARNET_ROUTE.md) lorsque pertinent. Les limites de la revue du 18 décembre restent décrites dans [ANALYSE_CODE.md](../analyse_code/ANALYSE_CODE.md) ; aucun nouveau test effectué par P0003.
> "]
