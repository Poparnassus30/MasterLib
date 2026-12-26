---
id: "masterbus_trace"
title: "Trace de MasterBus"
description: "Enveloppes, corrélation, causalité, états observables, journal borné, coût et lecture de la trace."
category: "technique"
role: "reference_technique"
shared: false
component: "masterbus"
---

# Trace de MasterBus

Le broker local peut conserver les dernières étapes de routage en mémoire. La capacité par défaut est de 4 096 événements, distincte des boîtes de messages. Depuis P0023 (21/12/2026), le journal est **OFF par défaut au démarrage d'une instance**. Une nouvelle génération commence au redémarrage du broker et à chaque changement effectif ON/OFF. Les opérations IPC internes de contrôle et lecture ne sont pas tracées ; la demande web de contrôle emprunte MasterService et peut apparaître pendant ON. KernelBus et les échanges hors MasterBus restent hors périmètre.

## Enveloppe et causalité

| Champ | Sens |
| --- | --- |
| `message_id` | Identifiant du message courant |
| `trace_id` | Identifiant commun à une chaîne, créé à la racine |
| `causation_id` | Identifiant du message parent lorsqu’il est transmis |
| `correlation_id` | Identifiant de la requête à laquelle une réponse répond |
| `job_id` | UUID de job lorsqu’il est présent dans le message |

Les réponses héritent du parent. MasterService transmet le parent au contrôleur, qui le transmet au job et à son événement final. Le signal de disponibilité du processus module peut avoir une trace distincte et se retrouver grâce au `job_id`. Un composant qui crée un message lié à un autre doit fournir `parent=message` à `send`, `request` ou `publish`.

## États observables

| État | Signification |
| --- | --- |
| `queued` | Le broker a placé le message dans la boîte du destinataire |
| `dequeued` | Le broker a retiré le message de cette boîte pour le renvoyer au client |
| `processing` | Le composant a signalé l’entrée dans son gestionnaire |
| `handled` | Le gestionnaire instrumenté est revenu normalement |
| `failed` | Une exception est sortie du gestionnaire instrumenté |
| `ignored` | Le composant a signalé qu’il ne traite pas ce message |
| `rejected` | Le routage vers ce destinataire a échoué, avec un code si disponible |
| `discarded` | Un message encore en boîte a été retiré lors de la désinscription ou de la disparition détectée du destinataire |
| `no_subscribers` | Un événement n’a trouvé aucun abonné actif |

Un événement publié peut avoir plusieurs destinataires et plusieurs résultats. `handled` décrit le retour du gestionnaire, y compris lorsqu’il répond par un refus métier. La réussite du job se lit dans son état et son résultat propres. `dequeued` ne prouve pas que le client a reçu ou exécuté le message.

MasterService, ModuleController, le runtime des modules, ServiceIhm et Rich signalent les étapes de traitement de leurs gestionnaires. Pour une application cliente comme ReineRouge, le traitement reste inconnu tant que son gestionnaire n’utilise pas `with client.processing(message):`. Le client peut appeler `client.ignore(message)` pour un message sans gestionnaire. Les réponses retournées par `request` restent observées jusqu’à `dequeued` sans indication du traitement ultérieur par l’appelant.

Lorsque le message dépilé porte une génération de trace (métadonnée locale, hors enveloppe transportée), le signalement du traitement est effectué au mieux par un court appel IPC. En OFF, un message dépilé sans génération ne provoque aucun de ces appels. Une progression déjà en vol peut parvenir après OFF/ON ; elle est ignorée si la génération a changé. Une panne, une expiration ou l’éviction du journal peut laisser une étape inconnue. Une boîte dont le processus disparaît peut rester marquée en attente jusqu’à ce que sa disparition soit détectée. Aucune garantie de livraison ou d’exécution n’est ajoutée.

## Lecture locale

```python
import os
from masterbus import MasterBusClient

client = MasterBusClient(
    endpoint_file, f"masterboot.diagnostic.{os.getpid()}",
    credential_profile="diagnostic",
)
client.connect()
try:
    page = client.read_trace(limit=200)
    while True:
        for event in page["events"]:
            print(event["sequence"], event["state"], event["topic"],
                  event["source"], event["recipient"], event["trace_id"])
        if not page["has_more"]:
            break
        page = client.read_trace(
            after=page["next_cursor"], session_id=page["session_id"], limit=200
        )
finally:
    client.close()
```

Le curseur `next_cursor` et le `session_id` permettent de poursuivre la lecture. `gap=true` signale un historique incomplet ou une session différente. La lecture reprend alors au plus ancien événement disponible. La réponse est bornée en nombre et en taille. `has_more` indique qu’une page supplémentaire est disponible au moment de la lecture.

La trace contient les identifiants, sujets, états, horodatages et codes, sans corps de message. Les identifiants et sujets peuvent eux-mêmes révéler des informations. L’accès reste local et utilise les contrôles existants de MasterBus. Les droits locaux sont décrits dans [la sécurité MasterBus](MASTERBUS_SECURITE.md). Le transport protégé, l’identité et le filtrage à distance restent à concevoir avant toute exposition distante. La trace n’est pas un journal d’audit durable.

## Coût et limites

En ON chaque destinataire peut produire des étapes, y compris pour les événements de supervision. Des appels IPC supplémentaires signalent le traitement instrumenté. En OFF, pas d'insertion, de construction d'événement ni d'historique de progression ; le test rapide d'activation et la transmission normale subsistent. Les métadonnées de corrélation restent dans les enveloppes. Mesurer la charge et la rétention dans D17 et D05f.3. Les traces ne recensent pas les objets Python en mémoire ni les liens que l’application n’a pas déclarés.

## Lecture par l’IHM web

Le profil `web_trace` autorise uniquement la lecture du journal. Le serveur
web ouvre son client de trace à la première demande authentifiée et le ferme
après cinq secondes sans lecture. Les opérations de lecture du journal ne
produisent pas de messages métier tracés.

Chaque onglet commence au dernier numéro de séquence connu. Il poursuit avec
son curseur et l’identifiant de session du broker. Un écart signale une perte
possible, une bascule ON/OFF ou un redémarrage. Le journal reste borné en mémoire. Les identifiants
et sujets affichés peuvent être sensibles.

## 21/12/2026 — D05f.3 / P0023 : contrôle global de la source

- Décision Nicolas : OFF à chaque nouveau démarrage du noyau ; le dernier choix confirmé est conservé si le seul broker est relancé. Pas de persistance entre deux démarrages du noyau. Le constructeur de broker isolé garde ON pour les usages de test explicites/historiques, mais le runtime supervisé démarre OFF.
- L’IHM demande `masterservice.trace.set` avec un booléen ; routeur authentifié, callback MasterKernel, opération IPC bornée `bus.trace.set` réservée à l’identifiant signé `masterkernel.trace.control`. Le broker est propriétaire de l'état réel. Refus si arrêt/indisponibilité ; timeout = résultat non confirmé, relire. Le noyau mémorise uniquement l'état confirmé.
- Transition atomique : vider événements/index de progression, repartir à séquence zéro avec un UUID nouveau. Répéter le même choix ne vide pas l'historique. OFF : latest_sequence=0 et events=[], même si les messages continuent à circuler. Aucun changement de la maille des files, aucun flush des boîtes. Lors de ON, pas de reconstitution de l'historique OFF ; un message déjà en boîte peut être dépilé dans la nouvelle génération sans trace initiale de mise en boîte. Les clients de cette version n'ont pas besoin de se réinscrire pour recevoir la bonne génération.
- Le lecteur reçoit `enabled`, `session_id` et `gap`. Le panneau fermé ou onglet masqué ne fait que suspendre son lecteur ; il ne change pas le choix global de tous les utilisateurs. Les anciens clients sans génération peuvent continuer à transporter les messages mais leurs progressions ne sont pas associées à la nouvelle génération ; la trace complète nécessite des clients MasterLib de même version. Pas d'audit durable ni de trace automatique de chaque méthode Python. Voir [D05f.3 web](../masterihm/MASTERIHM_WEB.md#d05f3--p0023--contrôle-global-et-réglages-21122026).

## Historique avant P0023

> ["
>
> Le broker local conserve les dernières étapes de routage en mémoire. La capacité par défaut est de 4 096 événements. Une nouvelle session commence au redémarrage du broker. Les commandes de contrôle du journal ne produisent pas de messages métier et ne sont pas tracées. KernelBus et les échanges hors MasterBus restent hors périmètre.
>
> Le signalement du traitement est effectué au mieux par un court appel IPC.
>
> Chaque destinataire produit des étapes, y compris pour les événements de supervision. Des appels IPC supplémentaires signalent le traitement instrumenté. Mesurer la charge et la rétention dans D17.
>
> possible ou un redémarrage. Le journal reste borné en mémoire. Les identifiants
>
> "]
