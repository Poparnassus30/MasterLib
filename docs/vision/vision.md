---
id: "vision"
title: "Vision de MasterLib"
description: "Objectifs, philosophie de fractalisation, séparation des responsabilités et présentation générale du socle."
category: "vision"
role: "vision"
shared: false
---

# 0) Documentation — MasterLib
2026-12-19 — P0008-r2 : documentation propriétaire du dépôt. Quatre méthodes/règles générales communes ; règles spécifiques, analyses, chantiers, patchs et versions indépendants. Voir [METHODE_DOCUMENTATION.md](methodes/METHODE_DOCUMENTATION.md).

# Suivi via google sheet 
https://docs.google.com/spreadsheets/d/1RCpjGtjUotAySsDallPWl_LjnSyD9LeUlsy5nK8X2mk/edit?gid=0#gid=0

Dans ce documents on presente la vision de masterlib, avec des exemple, on ne parle pas technique,, ou on reste globale.

# 1) PRESENTATION :

## 1.1) Objectif :

MasterLib est un dépôt global fournissant un châssis logiciel unifié pour les applications Poparnassus.
Il regroupe :
- un lanceur d’instance (masterboot)
- un noyau superviseur (masterkernel)
- un bus interprocessus local (masterbus)
- des interfaces système (masterihm)
- une structure contractuelle fixe (masterstruct)
- des services partagés (masterservice)
- des outils génériques (masterlib)
- des modules métiers encapsulables (mastermodule)
- METTRE A JOUR

L’objectif n’est pas de créer une “grosse app monolithique”, mais un système fractalisé :
- chaque application peut être autonome, tout en pouvant être pilotée, observée et étendue par un MasterKernel.

## 1.2) Philosophie (important à lire) :

Pas de cascade d’exécution :
- Les modules ne s’appellent pas les uns les autres de manière incontrôlée.

Fractalisation :
- Un masterkernel peut exécuter des modules codés avec masterkernel sans s’imbriquer récursivement.

Unification :
- Le KernelBus route les requêtes internes au processus Kernel.
- MasterBus transporte les messages entre processus locaux.

Séparation stricte :
- Structure
- Kernel
- Services
- Modules
- Application métier
chacun a son rôle, ses responsabilités, et ses frontières.





# 2) UTILISATION :

## 1. Reprendre le projet
1. Vérifier la branche et le SHA courant ; lire [AGENTS.md](../AGENTS.md) et les règles du dépôt.
2. Lire le [carnet de route](suivi/CARNET_ROUTE.md) pour savoir quoi faire et le [journal des patchs](suivi/SUIVI_PATCHS.md) pour savoir ce qui est publié.
3. Utiliser [l'index des chantiers](analyse_code/INDEX_CHANTIERS.md) pour sélectionner code, tests et contrats. Pour un contexte IA compact, suivre le [guide MasterContext](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastercontext/MASTERCONTEXT.md). Vérifier les SHA et omissions du contexte ; les documents sources restent la référence.
4. Avant toute modification, lire [METHODE_PATCHING.md](methodes/METHODE_PATCHING.md) et [METHODE_DOCUMENTATION.md](methodes/METHODE_DOCUMENTATION.md).

## 2. Où écrire une information ?
| Besoin | Destination |
| --- | --- |
| Définir une règle ou une méthode | `methodes/` (après accord) |
| Noter un fait observé ou un diagnostic d'erreur | `analyse_code/` ou `analyse_erreur/` |
| Planifier ou suivre un chantier | [CARNET_ROUTE.md](suivi/CARNET_ROUTE.md) |
| Consigner un patch, des preuves ou une publication de commit | [SUIVI_PATCHS.md](suivi/SUIVI_PATCHS.md) |
| Décrire un composant et ses contrats | `technique/<composant>/` |
| Publier une version ou archiver un cycle | [SUIVI_VERSIONS.md](suivi/SUIVI_VERSIONS.md) et `archives/<tag>/` |

2026-12-19 — Appliquer la [matrice des références](methodes/METHODE_DOCUMENTATION.md#2-affecter-chaque-information-à-sa-référence) pour choisir les fichiers et justifier chaque modification. Dater, relier aux identifiants E/D/P et conserver toute ancienne preuve. Inscrire le bilan documentaire dans chaque patch ; ne pas mettre à jour les documents sans déclencheur.


## 4. Suivi des versions de masterlib :
- [`v0.1.0-alpha-4` — diagnostic initial](v0.1.0-alpha-4/TAG_v0.1.0-alpha-4_DIAGNOSTIC_CARNET_ROUTE_SUPERVISION_WEB.md) : fichier déplacé sans modification de contenu depuis son ancien emplacement de `dev`.
Pour chaque futur tag, suivre la [méthode documentaire](../methodes/METHODE_DOCUMENTATION.md).