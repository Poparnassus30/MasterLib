---
id: "a2"
title: "Carnet de route — Supervision web"
description: "Carnet historique de la supervision jusqu’à D05d : décisions, diagnostics et preuves d’époque ; ne définit pas la feuille de route actuelle."
category: "suivi"
role: "historique"
shared: false
---

# Carnet de route vivant — Supervision web

2026-12-19 — Carnet historique conservé jusqu’à D05d. À compter de P0002 publié, l’état actif des chantiers se trouve dans [CARNET_ROUTE.md](CARNET_ROUTE.md) et les nouveaux patchs dans [SUIVI_PATCHS.md](SUIVI_PATCHS.md). Le journal et les preuves ci-dessous restent intacts.

| Référence | Valeur |
| --- | --- |
| Départ | `v0.1.0-alpha-4` |
| Cible de travail | `v0.1.0-alpha-5`, périmètre à confirmer avant publication |
| Dernière revue | 18 décembre 2026 |
| Dernier état de développement vérifié | [MasterLib 39f7408](https://github.com/Poparnassus30/MasterLib/commit/39f74087437f2bbacfda026ccba851e836ae2d18) et [ReineRouge b5da00b](https://github.com/Poparnassus30/reinerouge/commit/b5da00bb9399c52aad3d3ce11849d13ce8205f9b) |
| MasterLib revu | [29c965f](https://github.com/Poparnassus30/MasterLib/commit/29c965fb59eba778b3766c4d18b7e00aee8c8489) |
| ReineRouge revu | [7107b68](https://github.com/Poparnassus30/reinerouge/commit/7107b6870a1020ce51dfa6f98e385afa255b8e98) |
| Diagnostic initial figé | [Archive alpha-4](../archives/v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md) |

## Règles de suivi

- Ce carnet est le fichier de travail commun aux deux dépôts. Le mettre à jour avec chaque correction ou décision significative.
- Conserver les identifiants D01 à D18, la date, les commits concernés, les preuves et les limites restantes. Distinguer une validation sur la machine de développement, un test simulé et une vérification encore ouverte.
- À chaque commit, ajouter la réalisation au journal. Le SHA du commit qui contient le carnet est renseigné dans une révision ultérieure ou dans le message du tag.
- Pousser les mises à jour utiles sur `dev` pour permettre la reprise du contexte, même sans créer de tag.
- Lors d’une publication, figer une copie du carnet sous un nom portant le nouveau tag, puis synchroniser les deux dépôts. Créer les tags signés seulement après validation du périmètre et indiquer dans chaque message le SHA du commit associé de l’autre dépôt.
- Le [carnet de travail précédent](https://github.com/Poparnassus30/MasterLib/blob/adaf433958d0c852fbbd7766c83d9b7d003524c9/docs/TAG_v0.1.0-alpha-4_MAJ_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md) conserve le suivi tel qu’il était après D18. Son historique reste accessible dans Git.
- Une archive et un tag publiés restent figés. Une correction ultérieure se fait dans un nouveau commit. Le renommage de l’archive dans `dev` ne déplace pas le tag alpha-4.

## Objectif et architecture

La première page de supervision web doit montrer la structure statique obtenue par Pyreverse full et l’activité réellement observée. La navigation déplie les groupes comme dans Mindomo. Les échanges animés doivent provenir de traces réelles et signaler les pertes.

Chaque app_core utilise sa propre instance de MasterLib. MasterKernel supervise les processus et services. MasterBus transporte les messages entre composants. MasterService transmet les demandes de jobs au ModuleController. ServiceIhm expose les vues et métriques utilisées par Rich. La future page web reste en lecture seule et conserve Rich et la CLI de développement.

Pyreverse décrit les relations déduites des sources. Le registre décrit les éléments supervisés. La correspondance avec des objets vivants doit être explicite. Le registre ne recense pas tous les objets en mémoire.

## Lot 1 — Corrections intégrées

| Point | État | Réalisation et preuve | Commit MasterLib |
| --- | --- | --- | --- |
| D01 | Arrêt normal validé, compléments ouverts | 5 tests ciblés. Après `master stop`, les états `kernel`, `kernel.main`, `masterbus` et `masterbus.transport.ipc` sont STOPPED. Vérifier encore l’arrêt avec job actif et les dépassements de délai sur une instance isolée. | [5ad687f](https://github.com/Poparnassus30/MasterLib/commit/5ad687ff848a740523529647d43d061570b7d3e7) |
| D02 | Fonctionnement normal validé, panne réelle à tester | 5 tests ciblés avec simulations. Rich affiche les trois threads ServiceIhm RUNNING sans incident récent. Vérifier la reprise après perte d’un worker sur une instance isolée. | [a656dd9](https://github.com/Poparnassus30/MasterLib/commit/a656dd9d71bffd3c89cd8c4ed63efe9feda642f4) |
| D06 | Validé sur le parcours observé | 3 tests de projection. Le snapshot v5 expose le mode de service, les identifiants, l’origine autorisée et les noms et formats d’artefacts filtrés. En essai réel, le job et son processus portent le même UUID. | [7f4e34e](https://github.com/Poparnassus30/MasterLib/commit/7f4e34e08a461f0e099dacae5c26339b1c9a3dfc) |
| D18 | Consultation et fin normale validées, annulation en cours à tester | 5 tests ciblés, dont l’annulation avant démarrage simulée. La consultation via MasterService retrouve le job terminé et ses quatre artefacts. La consultation dépend du registre de l’instance active. Tester encore l’arrêt en cours et la course avec la fin du job. | [adaf433](https://github.com/Poparnassus30/MasterLib/commit/adaf433958d0c852fbbd7766c83d9b7d003524c9) |

Les essais de développement consignés le 17 décembre 2026 montrent aussi un job Pyreverse full terminé et la copie CLI disponible. Le job [852210b3](https://github.com/Poparnassus30/reinerouge/tree/4ee0d431b437cd26b306a8668d1782cba29e986c/data/reports/pyreverse/852210b3-e9ec-4cb7-869f-19ce88b60c54) fournit les DOT et SVG de classes et paquets. La lecture D18 a retourné `found=True`, `COMPLETED` et les quatre noms. D06 a été observé avec le job `d0b90767-6d12-4ea6-9514-b93ba0eb0be9` dans le snapshot v5.

La suite complète de 26 tests a également réussi sur une copie isolée du code vérifié, avec Python 3.12 et Pylint 4.2.0 puis 3.0.4. Un essai isolé a démarré le noyau, soumis Pyreverse full par le bus puis la CLI, consulté le résultat et arrêté proprement le noyau. Ces essais ne couvrent pas les pannes en charge.

## Journal des commits

Dates des commits GitHub en UTC. Les validations de terrain ci-dessus proviennent des sorties de terminal communiquées pendant la session du 17 décembre 2026.

| Date | Dépôt | Commit | Modification |
| --- | --- | --- | --- |
| 2026-12-17 | MasterLib | [17418d4](https://github.com/Poparnassus30/MasterLib/commit/17418d4ab019c3f33fa8cb07c5d90848a29def84) | Audit initial, tag alpha-4 |
| 2026-12-17 | ReineRouge | [e071dd4](https://github.com/Poparnassus30/reinerouge/commit/e071dd4a28016ff60d6531cfcc33dde92c8654ea) | Audit initial partagé, tag alpha-4 |
| 2026-12-17 | MasterLib | [5ad687f](https://github.com/Poparnassus30/MasterLib/commit/5ad687ff848a740523529647d43d061570b7d3e7) | D01, finalisation du registre et tests |
| 2026-12-17 | MasterLib | [a656dd9](https://github.com/Poparnassus30/MasterLib/commit/a656dd9d71bffd3c89cd8c4ed63efe9feda642f4) | D02, santé des workers et tests |
| 2026-12-17 | ReineRouge | [f157267](https://github.com/Poparnassus30/reinerouge/commit/f1572671fb71c4ffb849018c8519ad4370a86055) | Essais D02, journaux de développement |
| 2026-12-17 | MasterLib | [7f4e34e](https://github.com/Poparnassus30/MasterLib/commit/7f4e34e08a461f0e099dacae5c26339b1c9a3dfc) | D06, projection v5 et tests |
| 2026-12-17 | ReineRouge | [e4674a1](https://github.com/Poparnassus30/reinerouge/commit/e4674a1f08fd07b4f40b61d54e28b91b2db60893) | Essais D06, job quick |
| 2026-12-17 | MasterLib | [adaf433](https://github.com/Poparnassus30/MasterLib/commit/adaf433958d0c852fbbd7766c83d9b7d003524c9) | D18, annulation et consultation du statut |
| 2026-12-17 | ReineRouge | [4ee0d43](https://github.com/Poparnassus30/reinerouge/commit/4ee0d431b437cd26b306a8668d1782cba29e986c) | Essai full et artefacts générés |
| 2026-12-17 | MasterLib | [096ab72](https://github.com/Poparnassus30/MasterLib/commit/096ab72ee3d3c62924904773d331d75ba36f56c2) | Archivage du diagnostic alpha-4 et carnet de travail commun |
| 2026-12-17 | ReineRouge | [025f168](https://github.com/Poparnassus30/reinerouge/commit/025f168f570996906707c1c0a8a039c1637c6b06) | Même archivage et carnet de travail |
| 2026-12-18 | MasterLib | [4db0f11](https://github.com/Poparnassus30/MasterLib/commit/4db0f11133168d98160883255a18f06b5d0fea49) | Préparation de la reprise D14 |
| 2026-12-18 | ReineRouge | [5fe8006](https://github.com/Poparnassus30/reinerouge/commit/5fe8006c96b5f4ff27e952a7b888ef47161fbe85) | Même carnet de reprise |
| 2026-12-18 | MasterLib | [310e8bb](https://github.com/Poparnassus30/MasterLib/commit/310e8bb73d40bccdd3657576cd66f5758dab3a08) | D14, provenance Pyreverse v2 et tests réels |
| 2026-12-18 | ReineRouge | [8a44e6f](https://github.com/Poparnassus30/reinerouge/commit/8a44e6f2a82e73b606a948384e2e4f6fde76d446) | Job full D14 et fichiers générés de développement |
| 2026-12-18 | MasterLib | [96af7d5](https://github.com/Poparnassus30/MasterLib/commit/96af7d50c030e1e167be90bbb770d31d2e0352c1) | D15, synchronisation du carnet |
| 2026-12-18 | ReineRouge | [ceb321d](https://github.com/Poparnassus30/reinerouge/commit/ceb321dfa6c4b7d4a47b49c73599115850645c04) | D15, exclusions des données locales et synchronisation du carnet |
| 2026-12-18 | MasterLib | [28f6efd](https://github.com/Poparnassus30/MasterLib/commit/28f6efd91f3d25cf52e7e9ad67cad0f440092b56) | D11, ressources du paquet Python |
| 2026-12-18 | ReineRouge | [7107b68](https://github.com/Poparnassus30/reinerouge/commit/7107b6870a1020ce51dfa6f98e385afa255b8e98) | D11, synchronisation du carnet |
| 2026-12-18 | MasterLib | [4f6c1c8](https://github.com/Poparnassus30/MasterLib/commit/4f6c1c87cf34c10c6c09087e249a3beefb52cd3e) | Reboot, sans ouverture automatique de Rich |
| 2026-12-18 | MasterLib | [a0b5b9b](https://github.com/Poparnassus30/MasterLib/commit/a0b5b9b395389db507eed2d5adbb2d82496c751e) | Visibilité des PID Rich |
| 2026-12-18 | MasterLib | [580622a](https://github.com/Poparnassus30/MasterLib/commit/580622a47c385eb324af60845d9a7a7ad0837a52) | D03, trace locale des messages et traitements, validation confirmée par Nicolas |
| 2026-12-18 | MasterLib | [3fc5885](https://github.com/Poparnassus30/MasterLib/commit/3fc58857d45513c254d06f222d90634bdb07d485) | D07, resynchronisation IHM publiée et validée |
| 2026-12-18 | MasterLib | [29c965f](https://github.com/Poparnassus30/MasterLib/commit/29c965fb59eba778b3766c4d18b7e00aee8c8489) | D04, droits locaux validés par Nicolas |
| 2026-12-18 | MasterLib | [94c0e6f](https://github.com/Poparnassus30/MasterLib/commit/94c0e6f87175a075ba4d9c297f774924b0ae0fec) | D05a, serveur web local |
| 2026-12-18 | ReineRouge | [542109f](https://github.com/Poparnassus30/reinerouge/commit/542109fd801645eb372e1c6adb53c77575265cc9) | Synchronisation D04 |
| 2026-12-18 | MasterLib | [7a3aca0](https://github.com/Poparnassus30/MasterLib/commit/7a3aca0b42f0403c421d0c098c44567441fc18e0) | D05b, registre dynamique |
| 2026-12-18 | ReineRouge | [b5da00b](https://github.com/Poparnassus30/reinerouge/commit/b5da00bb9399c52aad3d3ce11849d13ce8205f9b) | Synchronisation D05b |
| 2026-12-18 | MasterLib | [cd5a235](https://github.com/Poparnassus30/MasterLib/commit/cd5a23590738a945154bde5efa3e0f97a9ecd6ec) | D05c, navigation UML |
| 2026-12-18 | MasterLib | [39f7408](https://github.com/Poparnassus30/MasterLib/commit/39f74087437f2bbacfda026ccba851e836ae2d18) | D05d, visualisation des échanges MasterBus |

## Diagnostic restant

Les descriptions détaillées et les preuves de l’audit initial restent dans l’archive. Les constats ci-dessous ont été relus à partir des sources aux commits de référence en tête du carnet. Les risques de charge restent à mesurer.

| Point | État actuel | Travail et critère de validation |
| --- | --- | --- |
| D03 | Publié et validé par Nicolas | Journal mémoire borné, étapes de routage et signalements explicites des gestionnaires. Les clients non instrumentés restent sans état de traitement confirmé. |
| D04 | Droits locaux publiés et validés, distant ouvert | Jetons signés par session, profils de routage, réponses corrélées et lecture seule de Rich. L’authentification distante, le transport chiffré et le filtrage des données restent ouverts. |
| D05 | D05a à D05d publiés et validés visuellement | Serveur local, registre dynamique, navigation UML et échanges observés. Améliorations de l’interface à planifier. |
| D07 | Publié et validé par Nicolas | Flux par génération, révisions stables, reprise sur écart, reconnexion ou absence de métriques. Voir le protocole et les essais ci-dessous. |
| D08 | Ouvert | AUTO, MANUAL et OFF sont déclarés et projetés. Le noyau démarre encore des services via ses méthodes de supervision. Définir et appliquer la politique des services éligibles, les refus et le sort des jobs actifs. Traiter la politique entre nœuds séparément. |
| D09 | Ouvert | Le catalogue lit les manifestes, mais le contrôleur accepte explicitement Pyreverse. Définir un contrat générique de commandes et paramètres avant un deuxième module. Isoler les erreurs de manifeste et les doublons. |
| D10 | Ouvert | La relecture de configuration conserve des clés supprimées et avance le mtime avant validation. Lire et valider dans un nouvel objet, conserver la dernière version valide et tester ajout, suppression, erreur et correction. |
| D11 | Correctif publié, essai isolé réussi | Les manifestes, scripts et ressources ciblées sont inclus dans la roue. Le démarrage résout le script depuis le paquet installé. Les commits sont publiés. |
| D12 | Partiel | La suite est passée de 8 à 26 tests avec le lot 1. Ajouter des essais d’intégration reproductibles pour les pannes, la reconnexion, les droits et la charge. Les tests de workers actuels utilisent notamment des simulations. |
| D13 | Ouvert | Le DOT décrit les sources. Ajouter plus tard une instrumentation ciblée des instances et liens vivants, avec identifiants et durée de vie. Afficher les liens inconnus comme tels. |
| D14 | Job full publié vérifié | Le manifeste du job 4b90dc43 expose les deux sources, leurs empreintes et les versions des outils. Les sources étaient modifiées au moment du job, avant le commit D14. |
| D15 | Exclusions publiées et job validé | ReineRouge ne suit plus les fichiers générés ciblés. Le job full 18b1273b a abouti après les exclusions. Les données déjà publiées restent dans l’historique. Examiner les données sensibles et sauvegarder l’identité de chaque nœud avant la mise à jour des autres clones. |
| D16 | Ouvert | `src/app.py` est le point d’entrée actuel de ReineRouge et son traitement métier comporte `not_implemented`. Distinguer code actif et historique dans la navigation, puis ajouter les contrats métier séparément. |
| D17 | À mesurer | Les snapshots, graphes et futures traces ont un coût. Mesurer fréquence, volume, latence et mémoire sous charge. Borner les files et la rétention, rendre les pertes visibles. |

### Sources relues

- [Supervision du noyau](https://github.com/Poparnassus30/MasterLib/blob/adaf433958d0c852fbbd7766c83d9b7d003524c9/src/masterkernel/kernel/masterkernel.py) et [registre](https://github.com/Poparnassus30/MasterLib/blob/adaf433958d0c852fbbd7766c83d9b7d003524c9/src/masterkernel/system/system_registre.py)
- [ServiceIhm](https://github.com/Poparnassus30/MasterLib/blob/adaf433958d0c852fbbd7766c83d9b7d003524c9/src/masterihm/service_ihm.py) et [routage du broker](https://github.com/Poparnassus30/MasterLib/blob/adaf433958d0c852fbbd7766c83d9b7d003524c9/src/masterbus/broker.py)
- [Contrôleur](https://github.com/Poparnassus30/MasterLib/blob/adaf433958d0c852fbbd7766c83d9b7d003524c9/src/mastermodule/controller.py) et [Pyreverse](https://github.com/Poparnassus30/MasterLib/blob/adaf433958d0c852fbbd7766c83d9b7d003524c9/src/mastermodule/module/module_pyreverse/main.py)
- [Application ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/4ee0d431b437cd26b306a8668d1782cba29e986c/src/app.py)

## Ordre proposé pour la suite

1. Compléter les scénarios dégradés D01, D02 et D18 dans une instance de test. Conserver les résultats avec les commits concernés.
2. Lot suivant, D14, D15 et D11. Fiabiliser les sources du graphe, la sélection des fichiers publiés et l’installation. Définir le schéma de navigation DOT et vérifier les SVG.
3. Préparer l’observation des échanges avec D03, D07 et D04. Tester le routage, la corrélation, les pertes, la reconnexion et les droits locaux.
4. Construire la page web en lecture seule avec D05. Charger un snapshot initial, suivre les changements, afficher les graphes repliables et les trajets observés. Vérifier arrêt, reprise et maintien de Rich.
5. Mesurer D17 et décider du périmètre de D08, D09 et D10 pour la publication. Planifier D13 et D16 avec les évolutions métier. La politique distribuée demande un lot spécifique.

## Avant publication

- [ ] Confirmer le périmètre exact de `v0.1.0-alpha-5` et les reports.
- [ ] Compléter ou accepter explicitement les limites des scénarios dégradés.
- [ ] Valider le lot web retenu, les droits locaux et la reconnexion.
- [ ] Vérifier les artefacts et les fichiers générés à publier.
- [ ] Reporter les références finales dans les messages des deux tags signés.

## Reprise au prochain contexte — 18 décembre 2026

### État vérifié en ligne

- Base MasterLib `dev` vérifiée avant D14 [4db0f11133168d98160883255a18f06b5d0fea49](https://github.com/Poparnassus30/MasterLib/commit/4db0f11133168d98160883255a18f06b5d0fea49).
- Base ReineRouge `dev` vérifiée avant D14 [5fe8006c96b5f4ff27e952a7b888ef47161fbe85](https://github.com/Poparnassus30/reinerouge/commit/5fe8006c96b5f4ff27e952a7b888ef47161fbe85).
- Les commits de documentation de ces deux dépôts archivent le diagnostic alpha-4 et ajoutent le carnet actif. Les deux fichiers actifs sont identiques, tout comme les deux archives.
- Le tag `v0.1.0-alpha-4` reste la référence publiée. Aucun tag `v0.1.0-alpha-5` n’a été trouvé lors de cette vérification.
- Les SHA ci-dessus sont les bases de la revue. Vérifier les nouvelles têtes `dev` avant tout prochain patch. Le contenu du code est celui des commits liés dans le journal précédent.

### D14 — provenance Pyreverse

Le manifeste v2 conserve les champs du manifeste v1. Le bloc `provenance` distingue les sources originales et l’empreinte de l’arbre fourni à Pyreverse. En mode full, cet arbre comprend les marqueurs `__init__.py` ajoutés à la copie temporaire. Les empreintes portent sur les noms relatifs et les octets des fichiers Python sélectionnés.

Les états Git décrivent le dépôt entier. Les révisions sont absentes si le dépôt ne peut pas être identifié. Les fichiers non suivis ignorés par Git peuvent néanmoins entrer dans l’empreinte. Une comparaison avant et après signale les changements observés, sans garantir la détection d’une modification aussitôt annulée. Les versions indisponibles restent à null. Les chemins locaux restent présents dans le manifeste et doivent être examinés avant publication.

Le 18 décembre, cinq tests réels ont réussi avec Pylint 4.2.0 et 3.0.4. Ils couvrent les empreintes, un dépôt Git temporaire propre puis modifié, une source hors Git et les jobs quick/full via le chargeur de module. Un essai isolé avec la CLI, MasterKernel et MasterBus a produit les DOT et SVG en full. Les anciens tests utilisant des simulations n’ont pas été exécutés pour cette passe. Aucun nouveau simulateur n’a été ajouté.

Le commit MasterLib 310e8bb contient D14. Le manifeste v2 du job ReineRouge 4b90dc43 a été vérifié en ligne. Le manifeste indique des sources modifiées au moment de la génération. Ses références Git précèdent les commits D14 et les empreintes décrivent les fichiers du job.

### D15 — fichiers générés

Le suivi Git de ReineRouge contient 3 journaux, 2 fichiers de registre, 22 fichiers de rapports, 2 fichiers de scan et 30 copies sous `tmp/module/pyreverse`. Les exclusions proposées ciblent les répertoires générés. Les sources, la configuration suivie et la documentation restent versionnées.

La commande `git rm --cached` retire les chemins de l’index en conservant les fichiers du clone courant. Une mise à jour des autres clones peut retirer leurs anciennes copies suivies. Sauvegarder `data/registry`, en particulier `instance.json`, avant leur mise à jour et restaurer l’identité propre à chaque nœud si nécessaire. Vérifier les droits et l’identité avant de relancer le noyau.

Les anciens commits et tags conservent les fichiers déjà publiés. Examiner les chemins et secrets éventuellement présents dans cet historique. Toute rotation de secret ou réécriture de l’historique demande une intervention distincte. Aucune purge automatique des rapports ou journaux locaux n’est ajoutée. Les exemples à versionner pourront être sélectionnés et nettoyés dans `docs/examples/`.

Valider avec `git check-ignore`, `git ls-files` et un nouveau job Pyreverse. Les SHA D15 sont consignés dans le journal. Le job full du 18 décembre a produit les quatre artefacts et Git ignore les chemins ciblés.

### D11 — ressources du paquet installé

Le paquet déclare les manifestes de modules, les scripts de démarrage, les scripts d’audit réseau et le contrat textuel. Le démarrage résout le script de préparation relativement au paquet Python. Le script d’installation reste disponible comme ressource et conserve ses hypothèses sur le dépôt source.

Le 18 décembre, une roue a été construite puis installée avec ses dépendances dans une venv temporaire hors dépôt. `pip check` et deux tests de ressources ont réussi. Avec cette installation, `master start`, Pyreverse full et `master stop` ont réussi sur un projet temporaire. Le manifeste v2 contenait les sources application et MasterLib ainsi que les formats DOT et SVG. Aucun test simulé n’a été ajouté ou exécuté pour D11.

L’installation pipx de développement n’a pas été modifiée. Le test couvre Linux avec Graphviz disponible. Les dépendances propres aux anciens modules restent à examiner lors de leur activation. Les SHA D11 figurent au journal.

### Exploitation — reboot et moniteurs Rich

Le correctif ajoute `master reboot`. La séquence arrête le projet, appelle update, appelle upgrade si `--upgrade` est fourni puis démarre le projet. La commande revient au terminal après le démarrage. Ouvrir `master monitor` séparément si nécessaire. Un échec d’arrêt ou de démarrage interrompt la séquence. Un échec d’une future opération de maintenance laisse le projet arrêté.

Les points d’entrée update et upgrade annoncent leur absence d’implémentation et ne modifient aucun logiciel. Appelés directement, ils renvoient le code 2. Pendant reboot, ces étapes sont signalées puis ignorées. Aucune mise à jour n’est effectuée.

Chaque moniteur utilise un identifiant par PID et une boîte MasterBus distincte. Les abonnements augmentent le trafic IPC et le coût mémoire et processeur. Les boîtes sont bornées et une boîte saturée peut perdre des événements. `master stop` ferme les moniteurs enregistrés du projet. Ctrl+C ferme seulement le moniteur courant.

Le 18 décembre, un essai isolé a démarré un vrai noyau et cinq moniteurs. Reboot a fermé les cinq moniteurs et redémarré le noyau sans ouvrir Rich. Les commandes update et upgrade ont renvoyé 2. Deux tests de CLI ont réussi sans simulation ajoutée. Validation sur la machine de développement et commits à renseigner.

### Visibilité des processus et moniteurs Rich

Le correctif ajoute une entrée `[observer] ihm.rich` par moniteur inscrit au MasterBus. Le broker vérifie le PID et son heure de création. Le Kernel projette les moniteurs dans le registre et retire les inscriptions disparues. Il conserve le PPID réel, qui peut être le shell. Ces processus externes ne deviennent pas des enfants du Kernel. MasterBoot conserve la fermeture des moniteurs à l’arrêt.

ServiceIhm expose le snapshot v6 et le nombre de PID actifs connus, dédupliqués par PID, ainsi que le nombre de moniteurs Rich. Rich affiche les deux nombres dans son en-tête et chaque moniteur dans le tableau. La découverte est rafraîchie environ chaque seconde. Si l’observation est indisponible, le compteur Rich indique « indéterminé » et les entrées précédentes passent à UNKNOWN. La liste couvre les processus enregistrés et les moniteurs inscrits, sans inventaire des autres processus de la machine ou de tous leurs descendants.

Les PID sont déclarés à l’inscription MasterBus et contrôlés localement par heure de création. Cette vérification protège contre la réutilisation d’un PID. Elle ne constitue pas une authentification des clients.

Le 18 décembre, un essai isolé avec cinq vrais moniteurs a vérifié leur présence, le retrait après fermeture normale et brutale, puis le redémarrage. Un test d’intégration reproductible avec un vrai Kernel, un broker et trois moniteurs a été ajouté. Nicolas a confirmé le fonctionnement et la publication de reboot et de la visibilité des PID. Les SHA figurent au journal MasterLib. Synchroniser ce carnet avec ReineRouge.

### D03 — trace locale de MasterBus

Le correctif introduit un journal mémoire borné à 4 096 événements par défaut. Il distingue la mise en boîte, le retrait, le traitement signalé, le retour du gestionnaire, les échecs et les refus de routage. Les messages liés portent un identifiant de trace et un identifiant de cause. Le détail du contrat et la lecture locale figurent dans [MASTERBUS_TRACE.md](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterbus/MASTERBUS_TRACE.md).

MasterService, ModuleController, le runtime des modules, ServiceIhm et Rich signalent leur traitement. ReineRouge devra instrumenter ses propres gestionnaires. Les réponses et les clients non instrumentés restent sans confirmation de traitement. Le journal ne contient pas le corps des messages. Les identifiants et sujets restent potentiellement sensibles.

Le 18 décembre, quatre nouveaux essais IPC réels ont réussi, dont boîte pleine, diffusion, exception, curseur perdu et chaîne de requêtes. La suite a réussi avec 40 tests, dont l’essai optionnel Pyreverse full activé. Certains tests historiques utilisent des simulations, adaptées aux signatures sans ajout de simulation. Un job Pyreverse full réel a ensuite réussi sur un projet temporaire, avec une trace commune de la demande à l’événement final. Aucun nouveau composant simulé n’a été ajouté.

Nicolas a confirmé la validation et la publication du correctif MasterLib 580622a. Mesurer ultérieurement le coût des appels de progression et la rétention dans D17. Les pertes de journal ou de signalement sont possibles. Les droits locaux ont ensuite été validés dans D04.

### D07 — reprise des snapshots

Le 18 décembre, le correctif publié dans 3fc5885 associe chaque révision à une copie stable et attribue un identifiant à chaque génération de ServiceIhm. La publication en échec conserve le dernier état à diffuser. Rich reprend un snapshot après une rupture de flux, un saut de révision, une réinscription ou la perte des métriques. Le contrat figure dans [MASTERIHM_SYNCHRONISATION.md](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_SYNCHRONISATION.md).

Les essais isolés ont réussi avec de vrais processus et des échanges IPC. Ils couvrent une notification volontairement omise, un saut de révision, un redémarrage du noyau, la réinscription de Rich après arrêt du broker et la reprise après saturation d’une boîte. Un redémarrage réel de ServiceIhm confirme le changement de flux. Les tests de trace et de visibilité des moniteurs ont aussi réussi. Aucun nouveau composant simulé n’est ajouté.

Nicolas a confirmé la validation et la publication de D07. Le rejeu durable et la restitution de toutes les transitions perdues restent hors périmètre. Le carnet commun est synchronisé avec ReineRouge lors de la publication de cette révision.

### D04 — droits locaux de MasterBus

Le 18 décembre, le correctif publié dans 29c965f ajoute une autorité de session, des jetons signés par composant, des profils de routage et la vérification des réponses corrélées. Rich conserve la lecture seule. Les clients locaux chargent un jeton limité depuis un fichier protégé par les permissions du compte. Les refus sont testés par un broker IPC réel. Le parcours isolé de démarrage, Pyreverse full, consultation de trace et arrêt a réussi. Le contrat figure dans [MASTERBUS_SECURITE.md](https://github.com/Poparnassus30/MasterLib/blob/29c965fb59eba778b3766c4d18b7e00aee8c8489/docs/MASTERBUS_SECURITE.md).

Nicolas a confirmé les 13 tests ciblés réussis et un job Pyreverse full terminé avec quatre artefacts DOT et SVG après démarrage réel. Le test de saturation produit volontairement une alerte MAILBOX_FULL. Des avertissements préexistants sur datetime.utcnow() restent à traiter séparément. Le job 9bff217a-3795-4618-8aff-421f2b481a69 indique l’acteur CLI dans actor_id. requester_component_id désigne le forwarder immédiat, distinction à conserver dans la future vue.

Les jetons sont des secrets au porteur. Des processus sous le même compte ou root peuvent accéder aux secrets selon les protections de l’OS. L’identité des nœuds, le chiffrement et le filtrage pour une exposition distante restent ouverts. Aucun accès distant n’est activé.

### D05 — IHM web MasterLib, suivi du 18 décembre 2026

D05a publié dans [94c0e6f](https://github.com/Poparnassus30/MasterLib/commit/94c0e6f87175a075ba4d9c297f774924b0ae0fec).
Nicolas a confirmé l’affichage du serveur web et de son PID dans Rich ainsi que
l’ouverture de la page. Base ReineRouge publiée
[542109f](https://github.com/Poparnassus30/reinerouge/commit/542109fd801645eb372e1c6adb53c77575265cc9).

- D05b publié dans [7a3aca0](https://github.com/Poparnassus30/MasterLib/commit/7a3aca0b42f0403c421d0c098c44567441fc18e0).
  Nicolas a validé les trois tests web, les cinq tests de sécurité MasterBus,
  le registre dynamique et le serveur web supervisé. Le carnet est synchronisé
  dans ReineRouge [b5da00b](https://github.com/Poparnassus30/reinerouge/commit/b5da00bb9399c52aad3d3ce11849d13ce8205f9b).
- D05c publié dans [cd5a235](https://github.com/Poparnassus30/MasterLib/commit/cd5a23590738a945154bde5efa3e0f97a9ecd6ec).
  Nicolas a confirmé le fonctionnement et la publication. Le carnet de
  ReineRouge reste sur D05b au commit b5da00b et sera synchronisé avec le carnet actualisé.
- D05d publié dans [39f7408](https://github.com/Poparnassus30/MasterLib/commit/39f74087437f2bbacfda026ccba851e836ae2d18). Il fournit
  la lecture à la demande de la trace D03 avec un profil web
  dédié en lecture seule. La page affiche les échanges et leurs étapes.
  L’animation est désactivée par défaut. Les pertes de journal et les
  redémarrages de broker sont signalés. Nicolas a confirmé l’affichage et le filtrage.
- L’IHM métier de chaque `app_core` reste sous sa responsabilité. Son serveur
  éventuel sera indépendant et hors D05. L’accès distant reste lié à D04.

Voir [MASTERIHM_WEB.md](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) pour le fonctionnement et les limites.

### D05c — préparation du 18 décembre 2026

Le serveur web charge sur demande les DOT classes et paquets d’un job
Pyreverse full terminé dans le registre courant. Il vérifie le manifeste v2,
borne la lecture et refuse les liens symboliques. Le navigateur propose des
niveaux de navigation, les relations de classes ou les imports de paquets,
les membres, la provenance et la pagination. Les liens entre pages restent
consultables dans le détail des classes.

Les tests d’intégration locaux ont réussi avec Pylint 3.0.4 et 4.2.0 sur de
vrais processus et un job full. Ils vérifient les relations, la provenance,
les droits HTTP et le refus des rapports incohérents ou liés symboliquement.
Le parseur a aussi lu les DOT générés sur les sources MasterLib.
La syntaxe JavaScript a été vérifiée. Nicolas a confirmé le rendu dans son navigateur. Aucun simulateur de production ajouté.
Aucune dépendance Python ou JavaScript supplémentaire.

D05c est publié dans cd5a235. D05d est publié dans 39f7408. Les mesures de charge D17 restent ouvertes.
Les graphes décrivent le code statique, les instances et les échanges nécessitent
leurs sources d’observation respectives. Voir [MASTERIHM_WEB.md](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md).

### D05d — suivi du 18 décembre 2026

Le serveur web lit le journal MasterBus sur demande HTTP authentifiée avec
un jeton dédié `web_trace`. L’onglet démarre au dernier événement disponible,
puis avance par curseur. L’interrupteur coupe les demandes de trace et les
onglets masqués les suspendent. Le graphe anime uniquement les mises en boîte
réellement observées. Le tableau permet de consulter les états et les chaînes
de trace. Les limites d’affichage et les pertes éventuelles sont indiquées
dans [MASTERIHM_WEB.md](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md).

Un test d’intégration sur un vrai noyau et un vrai broker a vérifié la trace
d’une requête, la protection HTTP et la reprise après redémarrage du broker.
Les tests de droits MasterBus couvrent le profil en lecture seule. La syntaxe
JavaScript a été vérifiée. Les coûts sous charge restent à mesurer. Aucun simulateur de production ni dépendance supplémentaire ajouté.

Nicolas a confirmé l’affichage et le filtrage sur sa machine. D05d est publié
dans 39f7408. Mesurer en D17 le coût de plusieurs onglets et la rétention
sous forte activité.

### Améliorations futures de l’IHM web

#### Actualiser le graphe UML depuis la page

Idée relevée le 18 décembre 2026. À étudier après D05d.

Aujourd’hui, la page récupère les identifiants des jobs Pyreverse full terminés
dans le registre du noyau courant. La liste est triée par date de fin décroissante.
Le choix d’un job déjà sélectionné est conservé. « Afficher le graphe » charge
les rapports existants de ce job. Il ne lance aucun job.

Évolution souhaitée

- Ajouter un bouton « Actualiser UML » pour lancer explicitement une nouvelle
  analyse Pyreverse full depuis l’IHM.
- Définir les sources à analyser et afficher leur périmètre avant le lancement.
  Prévoir ReineRouge et MasterLib ensemble lorsque cette source est configurée.
- Faire passer la demande autorisée par MasterService et le mécanisme de jobs.
  La page reste en lecture seule tant que ce contrat de commande et ses droits
  spécifiques ne sont pas définis.
- Afficher l’identifiant, l’état et l’échec éventuel du job. Éviter les demandes
  en double pendant une analyse. Charger les nouveaux rapports DOT après succès.
- Conserver la possibilité de consulter les anciens jobs du registre.
  Prévoir aussi un simple rechargement des résultats existants sans relancer
  l’analyse. Évaluer le coût du job et les limites de fréquence avec D17.

Aucun bouton de lancement ni droit supplémentaire n’est ajouté à ce stade.

### Travaux suivants

| Ordre | Point | Résultat attendu |
| --- | --- | --- |
| 1 | Exploitation | Reboot et visibilité des PID validés sur la machine de développement et publiés dans MasterLib. |
| 2 | D03, D07, D04 | Trace, resynchronisation et droits locaux publiés et validés. Les accès distants restent ouverts. |
| 3 | D05 | Première page web locale publiée et validée visuellement, avec registre, UML repliable et échanges observés. Conserver Rich. Les améliorations futures sont listées plus haut. |
| 4 | D17 | Mesurer CPU, mémoire, latence, volume et pertes sur un job réel, animation coupée puis activée, avec un puis plusieurs onglets. Relever les limites avant d’ajuster le code. |
| 5 | D01, D02, D18, D12 | Compléter les essais sur instance isolée pour l’arrêt avec job actif, la panne réelle, la reconnexion et l’annulation concurrente avec la fin du job. |
| 6 | D08, D09, D10 | Traiter ensuite la politique AUTO/MANUAL/OFF, le contrat générique des modules puis la relecture fiable de la configuration. |

Les essais de panne réelle, de charge et d’annulation pendant un job restent ouverts. D04 distant, D13 et D16 gardent leur statut dans le diagnostic. Confirmer le périmètre de la prochaine alpha après validation des lots.

### Consigne pour une nouvelle conversation

Lire ce carnet et l’archive alpha-4 dans les deux dépôts. Vérifier les têtes
`dev` et les différences en ligne. D05d est publié dans 39f7408 et validé
visuellement. La demande de lancement UML depuis la page figure dans les
améliorations futures. Vérifier que les deux carnets sont synchronisés.

La prochaine étape proposée est D17, une mesure de charge sur une instance
isolée. Les compléments de tests D01, D02, D18 et D12 restent ouverts. Mettre à
jour seulement les lignes concernées du carnet à chaque commit, ajouter la date
et les preuves au journal, puis synchroniser les deux dépôts. Nicolas réalise
les commits signés et les push. Vérifier ensuite en ligne. Aucun nouveau tag
avant validation du périmètre.
