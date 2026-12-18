# Règles propres à MasterLib

2026-12-18 — Index de préparation des règles d’architecture MasterLib. Le principe établi est que MasterKernel supervise le fonctionnement des composants opérationnels, avec les exceptions explicitement validées comme la console Rich indépendante. MasterBus constitue le canal de communication interne entre composants ; le socle doit rester générique et distinct du métier ReineRouge.

Ces points ne constituent pas une spécification exhaustive. Les invariants, exceptions, conventions de code et interfaces publiques seront détaillés après vérification des contrats existants : [MasterLib](../technique/masterlib/MASTERLIB.md), [MasterBus](../technique/masterbus/MASTERBUS.md), [MasterIhm](../technique/masterihm/MASTERIHM.md).
