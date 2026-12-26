---
id: "masterbus_securite"
title: "Sécurité locale de MasterBus"
description: "Profils, droits, clients, refus et limites de sécurité locale ; horizon de l’authentification distante."
category: "technique"
role: "reference_technique"
shared: false
component: "masterbus"
---

# Sécurité locale de MasterBus

## Périmètre du correctif D04

MasterKernel crée une clé aléatoire à chaque démarrage. Il signe des jetons HMAC liés au nœud, à une identité de composant et à un profil. Le broker vérifie le jeton à l’inscription, puis exige ce même jeton pour les opérations de la connexion. Il contrôle les abonnements, publications, destinations et sujets des requêtes. Les réponses doivent correspondre à une requête encore en attente, au destinataire et au sujet. Les refus renvoient `MLIB.KERNEL.BUS.PERMISSION_DENIED`.

La clé de signature est transmise au processus broker. Les processus applicatifs et modules reçoivent uniquement leur jeton dans leur environnement. Le gestionnaire de processus retire les secrets hérités avant d’ajouter les valeurs explicitement prévues. Les jetons ne figurent pas dans les enveloppes ni dans le journal de trace. Ils ne doivent pas être imprimés dans les logs.

## Profils

| Profil | Accès principal |
| --- | --- |
| `service` / `forwarder` | MasterService reçoit les demandes puis les transmet au contrôleur. |
| `controller` / `job` / `module` | Le contrôleur supervise les jobs. Le demandeur du job envoie la commande à son module. Le module annonce sa disponibilité et répond à la commande. |
| `ihm` / `metrics` | ServiceIhm publie les changements et répond aux demandes de snapshot. Le producteur de métriques publie les métriques. |
| `observer` | Le noyau consulte les moniteurs inscrits. |
| `app` / `cli` | L’application et la CLI soumettent des jobs et consultent leur état via MasterService. L’application peut aussi répondre à une requête qui lui est adressée. |
| `rich` / `web` | Lecture du snapshot et abonnement aux changements et métriques. Aucune soumission, publication ou lecture de trace. Le jeton web est transmis au processus supervisé. |
| `web_trace` | Lecture du journal de trace uniquement. Jeton dédié transmis au serveur web supervisé. |
| `web_trace_control` (P0023) | Uniquement `masterservice.trace.set` au routeur ; aucune écriture directe du journal. |
| `kernel_trace` (P0023) | Uniquement `bus.trace.set` pour l'identité signée `masterkernel.trace.control`. |
| `web_uml` (P0020) | Envoi de `masterservice.uml.refresh` au seul routeur. Ni soumission générique, ni trace, ni publication. Jeton dédié non distribué au navigateur. |
| `diagnostic` | Lecture du snapshot, des métriques, de la trace et des moniteurs. La soumission de jobs est également disponible pour le diagnostic local. |

Les permissions exactes figurent dans `src/masterbus/security.py`. Ajouter un nouveau contrat exige d’étendre explicitement le profil concerné et ses tests. Les commandes applicatives doivent utiliser le service de soumission existant ou définir un contrat dédié. Pour un client externe, fournir un jeton délivré par le noyau. `MasterBusClient.from_environment()` lit le jeton transmis au processus géré.

## Clients locaux indépendants

Le noyau écrit à côté de l’endpoint le fichier `<endpoint>.access.json`, réservé au propriétaire sur POSIX. Il contient des jetons limités aux profils CLI, Rich et diagnostic. Le fichier est recréé au redémarrage du broker et retiré lors de l’arrêt normal du noyau. Le client local recharge le jeton à chaque inscription avec `credential_profile="rich"`, `"cli"` ou `"diagnostic"`. Les modèles imposent le format de l’identité et le PID déclaré. Le jeton diagnostic permet notamment de soumettre un job. Il reste réservé au compte local de confiance.

## Limites et suite

Ce mécanisme protège contre une identité absente ou modifiée et limite les actions d’un client muni d’un jeton. Les jetons sont des secrets au porteur. Le PID déclaré n’est pas une preuve d’identité fournie par le système d’exploitation. Un processus exécuté sous le même compte, ou avec les privilèges root, peut accéder aux fichiers ou aux secrets d’autres processus selon les protections du système. Il peut alors réutiliser les droits obtenus. Une isolation forte exige des comptes distincts et un mécanisme d’authentification adapté.

Le transport reste limité à la boucle locale et ne chiffre pas les échanges. Aucun accès réseau distant n’est activé. Avant de publier une IHM distante ou de relier plusieurs nœuds, définir l’authentification des utilisateurs et des nœuds, le chiffrement, la révocation des accès, les règles de maintenance et le filtrage des snapshots et traces. Les droits locaux ne constituent pas une politique distribuée.

## Horizon authentification et identités

20/12/2026 — Décision Nicolas : une seule IHM `master web`, observation + actions limitées. MasterKernel décide ; le navigateur ne reçoit aucun jeton IPC. P0020 : le jeton HTTP local authentifie l'accès du compte système, pas une personne nommée. Droit `uml.refresh` explicite via profil IPC dédié ; aucun contournement de la lecture `web`. Les profils service/forwarder reçoivent uniquement les nouvelles routes fixes. Pas de tunnel ni d'accès distant.

Séparer (1) authentification humaine et session (futur FIDO2/WebAuthn avec YubiKey, origine/domaine et récupération à cadrer), (2) autorisation par action et vérification au noyau, révocation et audit, (3) identité cryptographique de chaque nœud, (4) autorité maître/esclave : preuve d'autorisation humaine et protocole d'attribution/transfert empêchant des maîtres simultanés. La présence d'une clé physique seule ne garantit pas l'unicité du maître ; l'exécution autonome des jobs ne doit pas nécessiter un geste de l'opérateur à chaque action. Aucun service d'authentification fictif, aucune implémentation FIDO2/distribuée dans P0020. À cadrer avant l'accès distant et les nœuds.

21/12/2026 — P0023 ajoute le droit HTTP local `trace.set` (POST même origine, objet JSON contenant le seul booléen enabled), séparé de `supervision.read` et `uml.refresh`. Jeton IPC dédié injecté par le noyau et retiré de l'environnement hérité des autres processus ; jamais envoyé au navigateur. Les profils CLI/app/diagnostic/lecture ne contrôlent pas le broker. Aucune exposition ni authentification YubiKey nouvelle ; mêmes limites locales qu'avant.

## Historique avant P0023

> ["
>
> | `web_trace` | Lecture du journal de trace uniquement. Jeton dédié transmis au serveur web supervisé. |
>
> "]
