# Suivi du lot 1 depuis v0.1.0-alpha-4

Version de départ — `v0.1.0-alpha-4`. Cible de publication — `v0.1.0-alpha-5`.
Le diagnostic d'origine est reproduit plus bas et conservé dans son fichier initial.
Les états ci-dessous concernent cette branche de travail. Une correction devient
validée après les essais sur la machine de développement. Reporter ensuite les
dates, preuves et SHA dans ce suivi, puis synchroniser le carnet dans les deux dépôts.

## Suivi des quatre corrections

### D01 — Cohérence du registre à l'arrêt

État — CORRIGÉ À VÉRIFIER
Réalisation — finalisation du registre après le thread principal, retrait des threads distants terminés et conservation des échecs d'arrêt.
Essais isolés — 5 tests ciblés de registre et de processus réussis.
Date de validation locale — à renseigner.
Commit de validation — à renseigner.

### D02 — Santé des threads de ServiceIhm

État — CORRIGÉ À VÉRIFIER
Réalisation — contrôle des trois workers, arrêt de la génération dégradée avant reprise et reconnexion au bus.
Essais isolés — 5 tests ciblés de santé et de reprise réussis.
Date de validation locale — à renseigner.
Commit de validation — à renseigner.

### D06 — Projection du registre pour l'IHM

État — CORRIGÉ À VÉRIFIER
Réalisation — snapshot v5 avec politique de service, identifiants de job, origine et noms d'artefacts filtrés, sans métadonnées ni chemins internes.
Essais isolés — 3 tests de projection et de filtrage réussis.
Date de validation locale — à renseigner.
Commit de validation — à renseigner.

### D18 — Issue terminale des jobs annulés

État — CORRIGÉ À VÉRIFIER
Réalisation — publication d'un état terminal lors de l'annulation, gestion des échecs de démarrage et consultation du statut par MasterService si l'événement final a été manqué. La consultation porte sur le registre de l'instance en cours.
Essais isolés — 5 tests ciblés d'annulation et de consultation réussis.
Date de validation locale — à renseigner.
Commit de validation — à renseigner.

## Vérifications isolées du lot

- Suite de 26 tests réussie dans deux environnements de dépendances Pyreverse.
- Essai isolé avec le Kernel, MasterBus, ServiceIhm et ReineRouge démarrés.
- Pyreverse full soumis par le bus puis par la CLI, production SVG et DOT, copie CLI présente.
- Consultation du job terminé et arrêt propre vérifiés. Le registre sauvegardé indique STOPPED pour le noyau, son thread principal et le broker.
- Les essais sur la machine de développement et les scénarios d'arrêt dégradé restent à valider avant publication.

## Validation avant le tag alpha-5

- [ ] D01 validé sur la machine de développement.
- [ ] D02 validé sur la machine de développement.
- [ ] D06 validé sur la machine de développement.
- [ ] D18 validé sur la machine de développement.
- [ ] Parcours master start, status, monitor, Pyreverse full et stop vérifié.
- [ ] Carnet final et commits associés reportés dans les deux dépôts.

Références des commits de la version cible — à renseigner dans les messages
des deux tags signés, puis dans le carnet de la version suivante.

---

# MasterLib et ReineRouge — Diagnostic et carnet de route de la supervision web

## Règle de suivi des versions

Ce carnet est conservé dans les deux dépôts sous le même nom. Chaque publication associe les deux dépôts par un tag portant exactement le même nom. Les commits restent propres à chaque dépôt.

- Tag précédent vérifié sur GitHub — `v0.1.0-alpha.3`.
- Tag préparé par ce carnet — `v0.1.0-alpha-4`. Cette publication documente le diagnostic et la feuille de route. Les corrections prévues restent à valider.
- Emplacement dans chaque dépôt — `docs/DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md`.

À chaque version

1. Mettre à jour ce carnet avant de créer les tags. Pour chaque point traité, noter sa date de résolution, les changements réalisés, les tests et leurs résultats, les commits concernés et les limites restantes. Conserver les identifiants D01 à D18 et l'historique.
2. Distinguer les états à faire, en cours, corrigé à vérifier, validé et reporté. Cocher un critère uniquement après validation et préciser la preuve.
3. Copier la même version du carnet dans les deux dépôts. Vérifier les commits de chaque dépôt, puis créer les deux tags signés portant le même nom. Dans le message de chaque tag, indiquer le SHA du commit de l'autre dépôt.
4. Reporter dans le journal les références des deux versions et les résultats des validations. Les SHA des commits contenant le carnet peuvent être consignés dans les messages de tags puis dans la révision suivante du carnet. Cela évite de devoir inscrire le SHA d'un commit dans son propre contenu.
5. Pour la version suivante, reprendre ce journal et les critères ouverts. Ne pas déplacer un tag déjà publié. Corriger le contenu dans un nouveau commit et, si nécessaire, publier un nouveau tag.

### Références de publication

| Version | MasterLib | ReineRouge | État |
| --- | --- | --- | --- |
| `v0.1.0-alpha.3` | [f10cd831dbe8800ba73bfd86cb3905dc3eb0e606](https://github.com/Poparnassus30/MasterLib/commit/f10cd831dbe8800ba73bfd86cb3905dc3eb0e606) | [3a8ffcf275634268eef35d92e07b452064dfcfbe](https://github.com/Poparnassus30/reinerouge/commit/3a8ffcf275634268eef35d92e07b452064dfcfbe) | Tags annotés signés vérifiés sur GitHub |
| `v0.1.0-alpha-4` | À renseigner dans le message du tag associé | À renseigner dans le message du tag associé | Publication à confirmer |

### Suivi des corrections par version

| Point | État | Date de validation | Réalisation et preuve | Commit |
| --- | --- | --- | --- | --- |
| D01 à D18 | Voir le diagnostic ci-dessous | À renseigner lors des validations | Audit initial, corrections à suivre par point | Voir les références de l'audit |

## État de référence du diagnostic

État de référence de l'audit du 17 décembre 2026

## 1. Objet du carnet

Ce document conserve l'état vérifié des deux projets et le parcours proposé jusqu'au prochain tag. Il sert de contexte de reprise à chaque étape. Les décisions proposées restent à valider avec Nicolas avant leur implémentation.

L'objectif suivant est une première page de supervision web de l'instance MasterLib qui exécute ReineRouge. Elle doit afficher la structure du code en mode Pyreverse full, permettre de déplier les composants comme dans Mindomo, et montrer l'activité observée pendant l'exécution, avec des échanges animés façon simulateur réseau lorsque ces échanges ont été effectivement captés.

MasterLib reste une bibliothèque réutilisable par plusieurs applications. Chaque app_core possède sa propre instance de MasterLib et son propre contexte d'exécution. ReineRouge ajoute ses décisions et ses données métier. Une autre application peut utiliser MasterLib sans IA. La première page concerne la supervision générique de MasterLib. Les pages métier pourront être ajoutées par chaque app_core.

## 2. Références de l'audit

| Élément | Référence vérifiée |
| --- | --- |
| MasterLib, branche dev | [71c4722de34c73976e8c72de1953fae1d0782b8b](https://github.com/Poparnassus30/MasterLib/commit/71c4722de34c73976e8c72de1953fae1d0782b8b) |
| ReineRouge, branche dev | [c9996a22770db0a1a0d169e10aaeba62491053f7](https://github.com/Poparnassus30/reinerouge/commit/c9996a22770db0a1a0d169e10aaeba62491053f7) |
| Job Pyreverse poussé | [29fe8070-37c6-4812-885e-ed047f9dbc49](https://github.com/Poparnassus30/reinerouge/tree/c9996a22770db0a1a0d169e10aaeba62491053f7/data/reports/pyreverse/29fe8070-37c6-4812-885e-ed047f9dbc49) |
| Manifeste du job | [job_manifest.json](https://github.com/Poparnassus30/reinerouge/blob/c9996a22770db0a1a0d169e10aaeba62491053f7/data/reports/pyreverse/29fe8070-37c6-4812-885e-ed047f9dbc49/job_manifest.json) |
| Graphe des classes | [classes_reinerouge-full.dot](https://github.com/Poparnassus30/reinerouge/blob/c9996a22770db0a1a0d169e10aaeba62491053f7/data/reports/pyreverse/29fe8070-37c6-4812-885e-ed047f9dbc49/classes_reinerouge-full.dot) |
| Graphe des paquets | [packages_reinerouge-full.dot](https://github.com/Poparnassus30/reinerouge/blob/c9996a22770db0a1a0d169e10aaeba62491053f7/data/reports/pyreverse/29fe8070-37c6-4812-885e-ed047f9dbc49/packages_reinerouge-full.dot) |

Les SVG associés se trouvent dans le même dossier que les DOT. Le manifeste ne contient pas les SHA Git des sources analysées. Les références ci-dessus indiquent les versions utilisées pour cet audit, elles ne prouvent pas à elles seules la provenance exacte du job initial.

### Vérifications effectuées

- Consultation des branches dev et lecture des sources récupérées à ces deux commits.
- Analyse syntaxique réussie pour les 121 fichiers Python de MasterLib sous src et le fichier Python sous src de ReineRouge. Cela ne valide pas tous les imports ni l'exécution des modules historiques.
- Les huit tests existants de Pyreverse passent dans deux environnements Python 3.12, avec Pylint 4.2.0 et 3.0.4. La plupart simulent l'exécution de Pyreverse. Un test utilise Graphviz.
- Relance isolée de Pyreverse full sur les sources récupérées avec Pylint 4.2.0 et Graphviz. Quatre fichiers ont été produits. Les ensembles de noms de nœuds et d'arêtes, avec leurs libellés et têtes de flèche, correspondent aux DOT poussés.
- Essai isolé de bout en bout avec le Kernel, MasterBus, ServiceIhm et un app_core temporaire utilisant src/app.py. Le snapshot a répondu, un job full a été accepté puis terminé avec quatre artefacts, et le Kernel s'est arrêté avec le code 0.
- Essais ciblés sur les états de ServiceIhm, le filtrage du registre, le rechargement de configuration et la réception des messages par un abonné global.
- Construction locale d'une roue Python sans accès réseau. Son contenu a été inspecté pour vérifier la présence du manifeste Pyreverse et du script de préparation.

Ces essais ont été réalisés sur des copies isolées. La machine de production, ses processus actuels et son installation pipx n'ont pas été inspectés. Aucun dépôt GitHub n'a été modifié pendant cet audit.

## 3. Fonctionnement actuel

### Démarrage et supervision

~~~mermaid
flowchart TD
    Boot["MasterBoot / CLI master"] --> Kernel["Kernel"]
    Kernel --> Bus["Processus MasterBus"]
    Kernel --> Services["ServiceIhm et MasterService"]
    Kernel --> Controller["ModuleController"]
    Kernel --> App["app_core"]
    App <--> Bus
    Services <--> Bus
    Controller <--> Bus
~~~

Kernel démarre le transport KernelBus local, lance le broker MasterBus, vérifie sa disponibilité puis lance les services et l'application métier. Il supervise le broker et le processus app_core. ServiceIhm publie une vue du registre et des mesures. Le moniteur Rich l'utilise comme lecteur.

Le broker MasterBus est un processus enfant distinct. Le KernelBus possède un canal IPC local pour les opérations du noyau. Les deux canaux ont des rôles différents. La boucle du Kernel se trouve dans Kernel.run.

Sources utiles

- [Kernel et supervision](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterkernel/kernel/masterkernel.py)
- [Runtime du Kernel](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterkernel/runtime.py)
- [Broker MasterBus](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterbus/broker.py)
- [Application métier](https://github.com/Poparnassus30/reinerouge/blob/c9996a22770db0a1a0d169e10aaeba62491053f7/src/app.py)

### Demande de job

~~~mermaid
flowchart TD
    CLI["CLI master"] --> Bus["MasterBus"]
    Bus --> Service["MasterService"]
    Service --> Bus
    Bus --> Controller["ModuleController"]
    Controller --> Job["Processus du module"]
    Job --> Bus
    Controller --> Event["Événement de fin via MasterBus"]
~~~

Le schéma simplifie les accusés et les échanges du processus module avec le contrôleur. MasterService transmet les demandes au ModuleController. Le contrôleur valide, lance un processus dédié, envoie la commande et publie le résultat. Kernel supervise les processus. La commande master est la voie de développement et de test. L'app_core peut à terme soumettre des demandes par le même contrat.

Dans ReineRouge, le consommateur MasterBus existe. Le traitement métier de _handle_instruction répond encore not_implemented aux requêtes. Les décisions IA et la soumission autonome de jobs par cette boucle restent à implémenter.

Sources utiles

- [MasterService](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterservice/masterservice.py)
- [ModuleController](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/mastermodule/controller.py)
- [Runtime des modules](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/mastermodule/runtime.py)

### Pyreverse

La commande de développement actuelle fonctionne sous la forme suivante depuis le projet démarré.

~~~bash
master pyreverse pyreverse.analyze \
  --source "$HOME/github/reinerouge" \
  --mode full \
  --format svg
~~~

Le mode quick analyse la source demandée. Le mode full ajoute les paquets MasterLib connus du module et produit DOT et SVG ensemble. Lorsque la source possède un répertoire src, celui-ci est privilégié. Les scripts à la racine peuvent donc être hors périmètre. L'analyse travaille sur une copie temporaire des fichiers Python. Les SVG sont rendus depuis les DOT avec Graphviz. Les artefacts de référence sont rangés dans data/reports/pyreverse/ID_JOB. Le CLI copie aussi le résultat manuel sous tmp/module/pyreverse/ID_JOB. Chaque job doit garder son propre dossier.

| Résultat reproduit | Nœuds | Arêtes |
| --- | ---: | ---: |
| Classes | 87 | 54 |
| Paquets et modules | 131 | 115 |

Ces nombres décrivent le résultat de cette version et de cet environnement. Les nœuds peuvent inclure des types externes ou déduits. Des classes sans lien détecté restent visibles. Le graphe peut contenir du code historique jamais exécuté. Une arête UML décrit une relation déduite du code, sans garantir qu'un objet existe ou qu'un message circule.

Sources utiles

- [Exécution Pyreverse](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/mastermodule/module/module_pyreverse/main.py)
- [Tests Pyreverse](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/tests/test_pyreverse_modes.py)
- [CLI master](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterboot/cli.py)

## 4. Diagnostic et points à valider

Les identifiants ci-dessous servent à retrouver chaque sujet pendant les commits. Une anomalie reproduite est distinguée d'un risque identifié par lecture du code. Les priorités concernent l'objectif web.

### Priorité haute

**D01 — États finaux incohérents dans le registre — reproduit**

Après l'arrêt propre de l'essai isolé, le JSON sauvegardé indique Kernel STOPPED, kernel.main STOPPING, masterbus STOPPED et masterbus.transport.ipc RUNNING. Le snapshot poussé présentait déjà cette divergence. Le thread du broker appartient à un processus terminé. La sauvegarde intervient avant la fin effective de kernel.main. Un fichier de registre arrêté ne constitue pas un état vivant.

À faire — revoir l'ordre de finalisation et réconcilier les entrées du broker après son arrêt. Sauvegarder un état final cohérent, en distinguant les échecs de fermeture. Ne pas déclarer un thread arrêté s'il existe encore réellement.

Validation — après master stop et après redémarrage, aucun enfant d'un processus terminé ne reste RUNNING dans l'état final. Tester aussi un arrêt avec un job actif et une fermeture qui dépasse son délai.

Sources — [Kernel.stop et sauvegarde](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterkernel/kernel/masterkernel.py#L658-L729), [Kernel.run](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterkernel/kernel/masterkernel.py#L604-L645).

**D02 — Santé partielle de ServiceIhm masquée — reproduit**

ServiceIhm.is_running renvoie vrai si au moins un des trois threads est vivant. Avec le lecteur bus et les métriques simulés arrêtés, le notifier vivant suffit. Le Kernel peut alors considérer le service comme actif et ne pas le relancer.

À faire — définir les composants obligatoires, exposer leur santé séparément et prévoir une remise en état sûre. Une indication dégradée peut être un attribut de santé, sans modifier immédiatement toutes les valeurs de EntryState.

Validation — arrêter séparément chaque worker dans un test contrôlé. La santé indique le composant défaillant et la reprise ne crée pas de doublon.

Sources — [ServiceIhm](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterihm/service_ihm.py#L67-L108), [surveillance du Kernel](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterkernel/kernel/masterkernel.py#L175-L200).

**D03 — Messages ciblés invisibles pour un observateur global — reproduit**

Le broker diffuse les événements aux abonnés. Les requêtes et réponses ciblées passent par la boîte du destinataire. Un client abonné à toutes les publications a reçu l'événement de test et n'a pas reçu la requête adressée à un autre client. Une animation branchée sur les seules publications manquerait les étapes de la demande de job.

À faire — définir une observation explicite des opérations de routage réussies et de leurs échecs, avec métadonnées limitées. Corréler message_id, correlation_id, source, destination, topic, type, horodatage et résultat du routage. Préciser qu'une mise en boîte ne garantit pas encore un traitement par le destinataire. Prévoir un tampon borné et un compteur de pertes.

Validation — une demande et sa réponse apparaissent sur leurs vrais trajets, avec leur corrélation. Une destination absente ou une boîte pleine est identifiable. Le fonctionnement du broker reste possible si l'observateur est lent ou arrêté.

Sources — [Enveloppe](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterbus/envelope.py), [routage et publication](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterbus/broker.py#L292-L338).

**D04 — Identités locales déclaratives et autorisation limitée — reproduit et risque**

L'IPC utilise un jeton partagé dans le fichier endpoint, protégé par des permissions locales lorsque leur mise en place réussit. Le broker accepte un identifiant de composant déclaré par le client. Un enregistrement avec un nom choisi dans un test isolé a réussi. Le champ request_context peut annoncer system.ai ou un actor_id fourni par le demandeur. Ces champs ne constituent pas une preuve d'identité.

À faire — définir les frontières de confiance, les droits de lecture et les droits de commande. Pour la première page locale, limiter l'écoute à loopback et n'exposer que la lecture. Protéger les endpoints, contrôler les permissions et ne pas diffuser les payloads ou jetons. Avant une ouverture distante ou des nœuds multiples, prévoir authentification, autorisation et transport protégé adaptés.

Validation — refus d'un accès non autorisé, absence de secrets dans les événements web, et aucune commande de contrôle disponible depuis la page de lecture. Tester aussi un composant qui déclare une origine trompeuse.

Sources — [Transport IPC](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterservice/transport/ipc/transport_ipc.py#L254-L283), [enregistrement du broker](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterbus/broker.py#L207-L238), [contexte de demande](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/mastermodule/controller.py#L220-L254).

**D05 — Aucun serveur web actif — confirmé dans le code**

Le répertoire masterihm/web contient un emplacement réservé. Le service existant publie des snapshots et des métriques pour Rich. Aucun serveur HTTP, flux navigateur ou graphe interactif n'est implémenté dans cet emplacement.

À faire — ajouter un serveur supervisé par le Kernel, avec un contrat de lecture fondé sur ServiceIhm et les événements de trace. Définir son démarrage et son arrêt. Préserver la console Rich et le parcours CLI.

Validation — démarrage et arrêt propres, page accessible localement, et fonctionnement du Kernel si le serveur web est indisponible.

Sources — [IHM web](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterihm/web/__init__.py), [ServiceIhm](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterihm/service_ihm.py).

**D18 — Annulation sans notification finale — reproduit**

Lorsque le signal d'arrêt est déjà présent au moment où _run_job obtient le verrou du module, le contrôleur marque le job cancelled puis retourne sans publier d'événement final. Un essai ciblé a obtenu zéro événement final. Un demandeur qui attend completed ou failed peut attendre jusqu'à son délai.

À faire — garantir une issue terminale pour chaque job accepté, y compris les annulations avant démarrage. Définir comment consulter l'état final par identifiant après une perte de notification.

Validation — un job annulé avant démarrage et un job arrêté en cours obtiennent chacun un état terminal consultable. Tester les courses entre arrêt et fin.

Sources — [Annulation](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/mastermodule/controller.py#L301-L320), [publication finale](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/mastermodule/controller.py#L470-L478).

### Priorité importante

**D06 — Vue IHM incomplète pour relier les objets — confirmé**

Le registre contient service_mode, les métadonnées de job et le résultat. La projection REGISTRY_FIELDS de ServiceIhm omet notamment service_mode, meta et result. Le nom de job abrège son UUID. Le snapshot ne permet donc pas à lui seul de reconstruire systématiquement le job complet et son artefact.

À faire — définir une projection publique minimale avec identifiants de job complets, type de composant, parent, liens typés, état, état souhaité, politique de service et références d'artefacts autorisées. Ne pas exporter tout meta sans sélection. Associer une classe à une instance seulement lorsque cette correspondance est enregistrée.

Validation — un job affiché est relié sans ambiguïté au module, au processus, au résultat et à son origine lorsque ces données sont disponibles. Rich conserve son fonctionnement.

Sources — [Projection IHM](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterihm/service_ihm.py#L28-L34), [entrées du registre](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterkernel/system/system_registre.py#L178-L222).

**D07 — Reconnexion et perte d'événements à traiter — risque identifié**

ServiceIhm publie ihm.snapshot.changed avec un snapshot complet et une révision. Les métriques sont publiées séparément. Le lecteur obtient un snapshot initial. La publication peut échouer après effacement du signal de changement et les files du broker sont bornées. Il n'existe pas ici de journal durable permettant de rejouer tous les événements. Un abonné peut manquer un état.

À faire — définir une identité de session de publication, une révision et une heure d'observation. À la connexion ou après un trou, récupérer un snapshot frais. Reprendre après reconnexion avec temporisation, signaler les données périmées et séparer la fraîcheur des métriques. Tester la reprise de publication après échec.

Validation — un navigateur déconnecté pendant un job retrouve l'état réel après reconnexion. Une perte de trace est signalée comme telle. Aucun ancien snapshot ne remplace un état plus récent.

Sources — [Notifications IHM](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterihm/service_ihm.py#L140-L166), [révisions et snapshots](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterihm/service_ihm.py#L356-L419).

**D08 — Politiques de service déclarées mais non appliquées globalement — confirmé**

ServiceMode définit AUTO, MANUAL et OFF. ServiceEntry sait mémoriser ce mode. Le Kernel démarre directement plusieurs services par ses méthodes _ensure et ne consulte pas systématiquement ce mode. ServiceIhm ne l'expose pas. MasterService route actuellement les demandes de jobs. Une politique de maintenance commune et distribuée n'est pas encore présente.

À faire — distinguer politique souhaitée et état réel. Définir les services essentiels et les services optionnels. Pour OFF, spécifier le refus des nouvelles demandes et le traitement des jobs déjà engagés. Pour MANUAL, préciser l'action de démarrage autorisée. Pour AUTO, préciser les conditions de dépendance et de reprise. Concevoir ensuite la propagation de politique entre nœuds avec version, identité et état d'application.

Validation — tests de démarrage, d'arrêt, de refus de demande et de reprise pour chaque mode sur un nœud. Les règles entre nœuds seront validées dans un lot distinct si elles entrent dans le périmètre du tag.

**D09 — Catalogue et contrôleur limités à Pyreverse — confirmé**

ModuleCatalog découvre les manifestes au démarrage. Seul Pyreverse possède un manifeste dans l'arbre actuel. _accept_job accepte explicitement pyreverse.analyze et valide ses paramètres dans le contrôleur. Les autres fichiers de modules historiques ne sont pas automatiquement des services disponibles. La découverte n'est pas relancée par le watcher de configuration.

À faire — conserver Pyreverse comme référence et définir un contrat de commandes, de paramètres et de capacités avant d'intégrer un deuxième module. Prévoir une erreur localisée pour un manifeste invalide ou dupliqué. Décider si le rafraîchissement du catalogue doit être possible à chaud.

Validation — un module de test déclaré peut être découvert et soumis selon son contrat sans modifier le contrôleur pour son nom. Un module invalide donne un diagnostic exploitable.

Sources — [Catalogue](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/mastermodule/catalog.py), [validation de job](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/mastermodule/controller.py#L182-L210).

**D10 — Rechargement de config partiel — reproduit**

ManagerConfig.recharger_config relit le fichier dans le ConfigParser existant. Une clé supprimée du fichier reste présente dans le test. Le watcher actualise le statut de configuration. Il ne réconcilie pas une politique de démarrage des services. Il actualise le mtime avant la lecture, ce qui peut empêcher une nouvelle tentative après une lecture invalide sans nouvelle modification du fichier.

À faire — lire dans un nouvel objet, valider puis remplacer l'état actif de manière atomique. Conserver la dernière configuration valide en cas d'erreur. Définir ensuite les changements applicables à chaud et ceux demandant un redémarrage.

Validation — ajout, modification, suppression, fichier invalide et correction sont couverts. Une erreur ne laisse pas une configuration partiellement appliquée.

Source — [Configuration](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterkernel/system/system_config.py#L197-L278).

**D11 — Installation non editable incomplète — reproduit pour une roue locale**

Le script d'installation actuel privilégie pipx avec editable. Une roue construite avec le pyproject actuel contient le code Python de Pyreverse mais pas son manifest.json, ni le script prepare_workspace.sh. Le catalogue installé depuis cette roue ne peut donc pas découvrir Pyreverse comme dans le dépôt source. La présence d'un dépôt editable sur le poste peut masquer ce problème.

À faire — déclarer et vérifier les ressources de paquet nécessaires et décider des modes d'installation officiellement supportés. Tester une installation propre dans un environnement temporaire, hors du dépôt source. Ne pas désinstaller l'installation de développement pour ce test.

Validation — avec la roue installée dans un environnement neuf, le catalogue trouve Pyreverse, les scripts nécessaires sont présents et un job quick puis full fonctionne si les dépendances système sont installées.

Sources — [pyproject.toml](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/pyproject.toml), [installation editable](https://github.com/Poparnassus30/MasterLib/blob/71c4722de34c73976e8c72de1953fae1d0782b8b/src/masterboot/scripts/install_master.sh).

**D12 — Couverture des tests à élargir — confirmé pour les tests versionnés**

Le dépôt contient les tests Pyreverse recensés. Les essais isolés de cet audit ne remplacent pas une suite de non-régression versionnée. Les pannes partielles, l'arrêt sous charge, la reconnexion, les politiques et les droits ont besoin de tests dédiés.

À faire — ajouter des tests ciblés au fur et à mesure des lots, puis un parcours d'intégration isolé. Vérifier la compatibilité avec les versions Python et Pylint officiellement supportées.

Validation — les tests sont reproductibles sans toucher à une instance existante. Les échecs sont visibles dans le résultat des tests et les délais sont bornés.

### À suivre après les fondations

**D13 — UML statique et instances vivantes — limite de méthode**

Pyreverse analyse les sources sans inspecter les objets vivants. Les classes de ReineRouge et du Kernel se trouvent dans des processus séparés. Les objets internes, callbacks, appels directs et relations créées à l'exécution ne sont pas tous représentés par le DOT. Les imports de code historique et les types externes peuvent encombrer le graphe.

À faire — conserver une vue code et une vue exécution. Ajouter, aux points utiles, un enregistrement explicite des instances avec identifiant, classe qualifiée, processus, nœud, durée de vie et relations typées. Instrumenter l'app_core au fil du développement. Ne pas parcourir toute la mémoire ou sérialiser les objets à chaque rafraîchissement.

Validation — une classe peut être affichée sans instance active. Plusieurs instances d'une classe restent distinctes. Les liens non observés sont indiqués comme tels.

**D14 — Provenance et reproductibilité des graphes — lacune confirmée**

Le manifeste contient les chemins, le mode, les formats et l'heure. Il ne conserve pas les commits des deux sources, leur état modifié ou propre, une empreinte des sources ni les versions des outils. Le mode full utilise une liste fixe de sept paquets MasterLib. Un nouveau paquet de premier niveau peut être oublié.

À faire — définir un manifeste versionné avec identité des sources, commit si disponible, état modifié, empreinte et versions Python, Pylint et Graphviz. Signaler les exclusions et la portée analysée. Vérifier la liste des paquets lors des tests et lors de l'ajout d'une brique.

Validation — un résultat peut être relié à ses sources exactes ou signalé comme non vérifiable. Un nouveau paquet attendu apparaît dans full ou provoque un diagnostic explicite.

**D15 — Fichiers générés et historique — constat de dépôt**

Le dépôt ReineRouge contient des résultats en double dans data/reports et tmp, des journaux, un registre et plusieurs anciens jobs. Ces fichiers augmentent le bruit des commits et peuvent contenir des chemins locaux. Une sélection de résultats de référence reste utile pour le diagnostic.

À faire — définir quels artefacts sont archivés et versionnés avec leur manifeste, lesquels restent locaux, et une durée de rétention des jobs. Examiner les fichiers sensibles avant tout push. Ne supprimer aucun historique existant sans décision explicite.

Validation — un nouveau job reste consultable localement et le commit de référence contient seulement les éléments retenus.

**D16 — Code historique et application métier — confirmé**

La racine main.py de ReineRouge est un prototype conservé. Le Kernel sélectionne src/app.py s'il existe. Le prototype importe notamment un ancien module system_paths absent des sources actuelles de MasterLib. Les classes historiques visibles dans full ne prouvent donc pas que ces composants fonctionnent. Dans src/app.py, la décision métier est encore un point d'extension.

À faire — marquer les composants actifs, déclarés, historiques ou inconnus dans la navigation. Conserver la source historique tant que son sort n'est pas décidé. Ajouter les contrats métier de ReineRouge séparément de la première page de supervision.

Validation — le lecteur distingue le point d'entrée actif des prototypes. Un futur job demandé par ReineRouge conserve son origine et sa corrélation.

**D17 — Charge et durée de vie des observations — risque à mesurer**

Le service IHM reconstruit des snapshots complets lors de changements et publie des métriques périodiques. Les graphes full et les historiques de jobs peuvent grandir. Les événements de trace ajouteront de la charge. Le contrôleur limite le nombre de jobs en cours d'admission et sérialise ceux d'un même module avec un verrou.

À faire — mesurer sur un jeu représentatif le coût des snapshots, du rendu et des traces. Fixer des limites de file, rétention, fréquence et taille. Exposer les pertes et une fraîcheur de données. Découpler le rendu web de l'exécution des jobs.

Validation — sous une rafale de messages et plusieurs jobs, le Kernel reste réactif, les limites sont visibles et la supervision peut se reconnecter.

## 5. Modèle de la première page

### Structure et activité

~~~mermaid
flowchart TD
    Page["Supervision globale"]
    Page --> Code["Structure du code"]
    Page --> Live["Activité observée"]
    Code --> Classes["Paquets, modules, classes"]
    Live --> Instances["Services, processus, jobs"]
    Live --> Messages["Échanges corrélés"]
    Classes -. "correspondance connue" .-> Instances
~~~

La vue structure utilise les DOT du dernier job full validé. Elle indique la date et la provenance du graphe. Le backend peut convertir le DOT en données de navigation structurées. Une bibliothèque de visualisation peut être choisie pendant le prototype. Le SVG reste disponible pour consulter le rendu statique.

La vue activité utilise le snapshot du registre, les événements IHM, les métriques et les traces explicites du broker. Les identifiants du registre, des messages et des instances ont des rôles différents. Les relations observées doivent rester distinctes des relations déduites par Pyreverse.

### Navigation

- Au premier affichage, montrer les groupes principaux et leur état connu.
- Un clic déplie un groupe en composants, puis une classe ou une instance lorsque la correspondance existe.
- Une fiche latérale présente le nom qualifié, le rôle, l'état, les relations et les événements récents.
- Les liens traversant les groupes restent accessibles en sélectionnant un nœud.
- La position des groupes ouverts reste stable pendant les mises à jour.
- Les points animés représentent un événement de routage observé. Un événement perdu ne doit pas produire un trajet inventé.
- Afficher séparément l'état inconnu, arrêté, dégradé et les données périmées. Une classe sans instance connue ne reçoit pas automatiquement un état STOPPED.
- Prévoir filtres par paquet, processus, service, job et type de relation. Masquer les bibliothèques externes et le code historique par défaut dans la vue opérationnelle.

### Contrat de données proposé

| Flux | Contenu minimal | Origine |
| --- | --- | --- |
| Structure | Version du schéma, empreinte des sources, nœuds qualifiés, liens typés, références DOT et SVG | Job Pyreverse full |
| État | Identité du nœud et de session, révision, composants et liens de supervision, heure de mesure | ServiceIhm et registre |
| Mesures | Horodatage, ressources système et processus disponibles | ihm.metrics |
| Trace | Identifiant du message, corrélation, source, destination, sujet, type, heure, résultat du routage | Observation MasterBus |
| Instances | Identifiant d'instance, classe qualifiée, processus, durée de vie, liens déclarés | Instrumentation ciblée ultérieure |

Le format exact et sa version restent à définir. Aucun payload métier complet ni jeton IPC ne doit être transmis par défaut.

Le navigateur peut recevoir les mises à jour via SSE pour une première version en lecture seule. Une connexion WebSocket pourra être évaluée si le besoin bidirectionnel apparaît. Le backend doit récupérer le snapshot initial, puis suivre les événements et assurer la resynchronisation. Les endpoints proposés sont des contrats à concevoir, sans engagement sur leur nom exact.

Le serveur web doit lire un résultat identifié et contrôlé. Il ne doit pas accepter un chemin arbitraire depuis le navigateur. Les artefacts accessibles sont limités aux dossiers autorisés, après résolution des chemins. Les contenus affichés sont échappés. Les SVG ne sont pas injectés comme HTML non vérifié.

## 6. Carnet de route jusqu'au prochain tag

Les lots sont proposés dans cet ordre. Chaque lot reçoit un commit après validation sur la machine de développement. Un lot peut être scindé si ses tests deviennent trop lourds.

### Lot 1 — Fiabiliser la supervision existante

- [ ] Corriger la cohérence d'arrêt du registre et conserver les échecs réels.
- [ ] Vérifier la santé de chaque worker ServiceIhm et tester une panne partielle.
- [ ] Ajouter les champs publics utiles à la projection IHM, avec version de schéma.
- [ ] Tester le cycle démarrage, job, arrêt, redémarrage et l'arrêt pendant un job.
- [ ] Garantir une issue terminale pour les jobs annulés avant démarrage ou en cours.
- [ ] Vérifier que Rich reçoit toujours son snapshot et ses métriques.

Critère de sortie — le registre ne présente plus d'enfant actif après la fin confirmée de son processus, et une panne de worker est visible.

### Lot 2 — Sécuriser le graphe de référence

- [ ] Définir le schéma structuré de la vue code et les types de liens issus de DOT.
- [ ] Enrichir le manifeste avec la provenance disponible, versions des outils et exclusions.
- [ ] Vérifier la couverture des paquets MasterLib et l'identité des classes.
- [ ] Tester la lecture des DOT réellement produits et le rendu des deux SVG.
- [ ] Contrôler le contenu de la roue et les ressources nécessaires à une installation propre.

Critère de sortie — la vue code est reproductible ou clairement marquée comme non vérifiable. Un job full reste compatible avec la commande actuelle.

### Lot 3 — Observer les échanges

- [ ] Ajouter une observation légère et optionnelle du routage MasterBus.
- [ ] Corréler demande, réponse et événement de fin de job.
- [ ] Définir les limites de rétention et le signalement des pertes.
- [ ] Tester les requêtes ciblées, événements, erreurs et abonnés lents.
- [ ] Tester la reconnexion après redémarrage du broker.

Critère de sortie — le parcours réel d'un job est visible avec des métadonnées suffisantes, sans exposer le contenu métier.

### Lot 4 — Première IHM web en lecture seule

- [ ] Ajouter le serveur à la supervision du Kernel et définir son arrêt.
- [ ] Écouter localement par défaut et vérifier les accès avant toute ouverture distante.
- [ ] Fournir un snapshot initial et un flux de mise à jour avec resynchronisation.
- [ ] Afficher la structure full, la navigation repliable et les fiches de composants.
- [ ] Afficher l'activité, les états, les métriques et les trajets observés.
- [ ] Tester le navigateur déconnecté, le job en cours et l'arrêt du Kernel.
- [ ] Vérifier que la CLI et le moniteur Rich restent utilisables.

Critère de sortie — une page montre la structure et l'activité d'une instance active. Un clic développe un groupe et un job Pyreverse réel produit des trajets observables. Une connexion perdue est clairement signalée.

### Lot 5 — Politiques et durcissement avant le tag

- [ ] Corriger le rechargement de configuration et définir les changements appliqués à chaud.
- [ ] Appliquer les modes AUTO, MANUAL et OFF aux services éligibles, avec refus et arrêt définis.
- [ ] Vérifier le traitement d'un job déjà engagé lors d'une demande de maintenance.
- [ ] Valider le parcours d'installation retenu et les dépendances externes de Pyreverse.
- [ ] Mesurer la charge et vérifier les limites, la rétention et les droits d'accès.
- [ ] Rassembler les résultats, commits et éventuelles limitations restantes.

Critère de sortie — chaque mode annoncé fonctionne sur un nœud de test et les limites sont documentées. Le périmètre exact de ce lot peut être reporté après le premier prototype web si le prochain tag reste consacré à la lecture seule.

### Évolutions à planifier séparément

- Instrumentation ciblée des objets métier vivants et liens entre instances.
- Soumission autonome des jobs depuis ReineRouge.
- Gestion complète des politiques entre nœuds, identité et confiance distribuées.
- Généralisation du contrat des modules et intégration d'autres outils.
- Historique durable et recherche des traces au-delà du tampon de supervision.

Ces fonctions restent à concevoir. Elles ne doivent pas apparaître comme déjà disponibles dans l'IHM.

## 7. Validation et préparation du tag

Pour chaque lot, conserver le SHA MasterLib, le SHA ReineRouge utilisé en test, les commandes exécutées, les résultats et les incidents restants. Vérifier les changements avant le commit. Les tags sont propres à chaque dépôt. Si les deux dépôts sont tagués, noter explicitement les deux références associées.

Pour préparer `v0.1.0-alpha-4`

- [ ] Vérifier que les références de l'audit et le carnet sont à jour dans les deux dépôts.
- [ ] Relire le carnet et confirmer que les corrections restent ouvertes.
- [ ] Publier les commits et les tags associés, puis vérifier leur présence sur GitHub.

Pour le tag suivant la réalisation des lots

- [ ] Confirmer les lots retenus et les éventuels reports avec Nicolas.
- [ ] Exécuter les tests automatisés et le parcours réel sur la machine de développement.
- [ ] Vérifier master start, master status, master monitor, un job full et master stop.
- [ ] Vérifier les quatre artefacts et leurs provenances.
- [ ] Vérifier la page web, la reconnexion et les droits locaux.
- [ ] Examiner les fichiers générés avant le push.
- [ ] Consigner les résultats et les limitations connues avant de créer le tag.

## 8. Journal de suivi

État initial au 17 décembre 2026 — audit terminé, aucun correctif des lots ci-dessus appliqué par cet audit. Les huit tests Pyreverse et l'essai d'intégration isolé ont réussi. Les anomalies de registre, de santé, de projection, de configuration et de packaging décrites ci-dessus restent à traiter. Le tag de préparation est `v0.1.0-alpha-4`. Le périmètre du tag qui suivra les lots reste à décider.

| Date | Dépôt et commit | Lot | Vérification | État |
| --- | --- | --- | --- | --- |
| 2026-12-17 | Références de la section 2 | Audit initial | Tests et reproduction isolée | Référence |
