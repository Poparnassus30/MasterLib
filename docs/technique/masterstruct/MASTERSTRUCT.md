---
id: "masterstruct"
title: "MasterStruct"
description: "Inventaire des structures, schémas et énumérations ; repères à analyser sans présumer leur activation."
category: "technique"
role: "reference_technique"
shared: false
component: "masterstruct"
---

# MasterStruct

2026-12-19 — Package de structures présent dans le dépôt. L'inventaire montre `src/masterstruct/core/` (intent, prompt, result), `src/masterstruct/enums/` et `src/masterstruct/schemas/` (errors, events, knowledge, policy), ainsi que `src/masterstruct/version.py`. Les noms de fichiers constituent des repères de lecture, pas une spécification de contrats métier exécutés.

L'usage exact des structures, leurs dépendances et leur compatibilité seront analysés lorsque le chantier les concernera. Ne pas déduire d'un schéma présent que la mémoire canonique, la politique distribuée ou le raisonnement ReineRouge sont déjà opérationnels. Les flux du runtime local sont décrits dans [ARCHITECTURE.md](../../analyse_code/ARCHITECTURE.md).
