# Règles propres à MasterLib

2026-12-19 — Révision proposée P0003. Invariants du socle local à préserver, issus des décisions de Nicolas, de la [revue du code](../analyse_code/ANALYSE_CODE.md) et des contrats techniques déjà documentés. Ces règles décrivent les responsabilités à respecter, non une garantie que chaque scénario dégradé est déjà validé.

## Responsabilité et cycle de vie

- MasterLib reste générique ; aucune dépendance vers ReineRouge ou sa logique métier. MasterKernel est responsable de la supervision des composants opérationnels du socle et de l'application : démarrage, suivi des processus/threads, état, relance bornée et arrêt. La console Rich est l'exception validée : observateur externe inscrit, non relancé comme enfant supervisé. Les descendants d'un job doivent être maîtrisés par le composant responsable ; le registre n'est pas l'inventaire de tous les processus de l'OS.
- Utiliser les gestionnaires existants de processus, threads, registre et erreurs ; ne pas démarrer en parallèle un composant déjà géré. Préserver la distinction état désiré / état réel, identité, PID/PPID et état observé. Un arrêt enregistré doit correspondre aux ressources réellement arrêtées ; les échecs et délais dépassés restent visibles. D01 et D02 doivent encore valider les parcours dégradés.

## Communication

- KernelBus assure le contrôle local interne au noyau ; MasterBus assure les échanges inter-composants par le broker local supervisé. Ne pas confondre ces deux circuits, accéder directement à un composant destiné au bus ou recréer un chemin de communication métier concurrent.
- Préserver la réception événementielle bloquante, les consommateurs dédiés, l'isolation des destinataires, les boîtes bornées côté broker, les réveils d'arrêt et les réponses corrélées. Pas de boucle de polling à vide de `receive()` ; les files et coûts côté clients restent à mesurer D17. Une confirmation de mise en boîte n'est pas une confirmation de traitement.
- Préserver identités et profils de routage, jetons de session, refus, distinction acteur initial/relais, causalité et signalement des pertes. Les accès distants restent à concevoir (D04 distant) ; ne pas exposer le transport local ni relâcher les droits. Voir [MasterBus](../technique/masterbus/MASTERBUS.md), [sécurité](../technique/masterbus/MASTERBUS_SECURITE.md) et [trace](../technique/masterbus/MASTERBUS_TRACE.md).

## Modules et services

2026-12-19 — Classification à décider **avant** de créer une fonction, classe, outil ou composant : une fonction/méthode/classe interne n'est pas à elle seule une unité d'exécution ; la laisser chez son composant responsable. Une fonctionnalité exécutable appartient à une seule catégorie et un seul emplacement :

- **Service système** : participe au fonctionnement du socle et dépend de son runtime ou de ses gestionnaires ; supervisé par MasterKernel. Une bibliothèque interne reste une bibliothèque, pas un service par défaut.
- **Module = outil autonome** : traitement exécutable directement depuis son `main.py` dans le clone Linux, sans installation de MasterLib ni Kernel/Bus/Service en fonctionnement (ses propres dépendances peuvent être nécessaires), et intégrable via le contrat MasterModule. Un module peut être ponctuel ou durable ; cela ne le transforme pas en service système. Un profil de mesure de MasterLib n'annule pas son autonomie.
- Choisir une seule destination : `mastermodule/module/module_<nom>/` pour un outil destiné à être un module ; pas de copie parallèle dans MasterTools. Un utilitaire interne non destiné au catalogue reste chez son responsable ; ne créer ni package ni service sans besoin. Les outils en préparation peuvent rester non déclarés jusqu'à validation du contrat, sans manifeste ni activation implicite.
- L'exécution directe CLI et intégrée partagent le même moteur ; seul l'adaptateur diffère. Pas de contournement des permissions en mode intégré. D09 doit définir et éprouver les deux modes avant admission de nouveaux modules ; les anciens modules ne sont pas déclarés conformes par cette règle.

- Les demandes de jobs autorisées passent par MasterService puis ModuleController. Le module est lancé dans un processus dédié, et son cycle est supervisé ; un job a un UUID, une issue terminale, des erreurs consultables et des journaux sous responsabilité MasterLib. Préserver les artefacts et la provenance Pyreverse et la consultation des jobs après perte de notification. Vérifier l'annulation en cours et les courses avec fin normale (D18).
- Distinguer un job ponctuel d'un service de longue durée, et la politique AUTO/MANUAL/OFF de son état effectif. D08/D09/D10 portent les évolutions de politique, contrat générique et relecture transactionnelle ; elles ne sont pas déclarées réalisées. Pyreverse est le module actuellement pris en charge ; ne pas activer implicitement les modules historiques.

## Observation et exploitation

- ServiceIhm projette le registre et les incidents par génération/révision sur changement ; la mesure CPU/RAM est séparée. Préserver snapshot initial, reprise sur rupture, saut de révision, changement de génération, absence de données et pertes. Rich et l'IHM web MasterLib sont des observateurs en lecture seule ; le pilotage local relève des commandes et services autorisés, pas d'un élargissement implicite des droits web.
- Conserver l'abonnement web partagé et la lecture de trace à la demande ; distinguer activité observée, graphes UML statiques et liens inconnus. La trace broker existe même lorsqu'un onglet n'affiche pas l'animation. Ne pas déduire une instance d'une classe. Voir [MasterIhm](../technique/masterihm/MASTERIHM.md).
- Préserver l'installation hors dépôt, les ressources packagées et les points d'entrée du logiciel. `pyproject.toml` déclare actuellement Python >=3.10 ; tout nouveau code doit respecter ce minimum ou une migration validée. Les modèles distribués, MasterChaine et la mise à jour automatique restent des chantiers futurs ; ne pas les activer implicitement.


## Historique de la première rédaction (2026-12-18, non actif)

> ["
>
> 2026-12-18 — Index de préparation des règles d’architecture MasterLib. Le principe établi est que MasterKernel supervise le fonctionnement des composants opérationnels, avec les exceptions explicitement validées comme la console Rich indépendante. MasterBus constitue le canal de communication interne entre composants ; le socle doit rester générique et distinct du métier ReineRouge.
>
> Ces points ne constituent pas une spécification exhaustive. Les invariants, exceptions, conventions de code et interfaces publiques seront détaillés après vérification des contrats existants : [MasterLib](../technique/masterlib/MASTERLIB.md), [MasterBus](../technique/masterbus/MASTERBUS.md), [MasterIhm](../technique/masterihm/MASTERIHM.md).
>
> "]
