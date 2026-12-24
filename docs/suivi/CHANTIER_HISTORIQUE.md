
### Note de mise à jour du 24/12/2026, ici on publie les modifications liés au patch et au réference de chantier
## les fichiers "HISTORIQUE" contienne que des info de versionning de patch par chantier
## Ils ne sont donc pas utilisé pour généré des contexts , ou alors on definit un niveau de context.


## Historique P0006 — information remplacée
> ["

> | D17 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterlib/MASTERLIB.md) | `src/masterbus/broker.py`, `src/masterbus/trace.py`, `src/masterbus/client.py`, `src/masterihm/service_ihm.py`, `src/masterihm/web/snapshot_feed.py`, `src/masterihm/web/trace_feed.py`, `src/masterihm/web/server.py`, `src/masterihm/web/app.js`, `src/masterihm/web/trace.js`, `src/masterihm/web/uml.py`, `src/masterihm/web/uml.js`, `src/mastermodule/controller.py`, `src/mastermodule/module/module_pyreverse/main.py`, `RR:src/app.py` | `tests/test_masterbus_trace.py`, `tests/test_web_trace.py`, `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`. Mesurer avant de modifier ; tests existants ne sont pas un benchmark. Voir cadrage D17 dans le carnet. |

> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. Contrat générique à concevoir ; compatibilité Pyreverse. |

> "]



## Historique P0007 — texte remplacé par P0008



> ["

> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. Contrat générique à concevoir ; compatibilité Pyreverse.  Double exécution depuis les sources et en mode intégré ; admission Benchmark à valider. |

> "]



## Historique antérieur à P0008-r2 (non actif)



> ["

> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/masterboot/cli.py`, `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. D09a : découverte déclarative, aide/commande `master`, autonomie et admission générique ; tests Pyreverse et nouveau module. D09b : déclenchement automatique autorisé/politique ; contrat à concevoir. |

>

> | D16 | [ReineRouge](https://github.com/Poparnassus30/reinerouge/blob/dev/docs/technique/reinerouge/REINEROUGE.md) | `RR:src/app.py`, `RR:main.py`, `src/masterbus/client.py`, `src/masterservice/masterservice.py` | Définir les contrats métier et l’instrumentation ; smoke test historique, pas de suite métier versionnée. |

> "]



## Historique avant P0009 (non actif)



> ["

> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/masterboot/cli.py`, `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. D09a : découverte déclarative, aide/commande `master`, soumission programmatique, autonomie et admission générique ; tests Pyreverse et nouveau module. D09b : déclenchement automatique autorisé/politique ; contrat à concevoir. |

> "]



## Historique avant P0010 (non actif)



> ["

> | D09 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/masterboot/cli.py`, `src/mastermodule/catalog.py`, `src/mastermodule/manifest.py`, `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/masterservice/masterservice.py` | `tests/test_module_commands.py`, `tests/test_job_terminal.py`, `tests/test_pyreverse_modes.py`. D09a / P0009 : découverte déclarative, aide/commande `master`, soumission programmatique, autonomie et admission générique ; tests Pyreverse et nouveau module. D09b : déclenchement automatique autorisé/politique ; contrat à concevoir. |

> "]



## Historique avant P0013 (non actif)



> ["

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_web_trace.py`. D05a–d : registre, UML, trace, lecture seule. |

> "]





## Historique avant P0016



> ["

>

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_web_trace.py`. D05a–d : registre, UML, trace, lecture seule. Pour D05e : lire aussi `src/masterservice/masterservice.py`, `src/mastermodule/controller.py`, les profils de droits et les tests d’admission, avant de définir le contrat. |

>

> "]



## Historique avant P0017



> ["

>

> | D01 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterkernel/MASTERKERNEL.md) | `src/masterkernel/kernel/masterkernel.py`, `src/masterkernel/system/system_subprocess.py`, `src/masterkernel/system/system_thread.py`, `src/masterkernel/system/system_registre.py`, `src/masterboot/controller.py` | `tests/test_shutdown_registry.py`, `tests/test_reboot_cli.py`. Arrêt avec job actif, délais, état final réel. |

>

> "]



## Historique avant P0018



> ["

>

> | D02 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM.md) | `src/masterihm/service_ihm.py`, `src/masterkernel/kernel/masterkernel.py`, `src/masterkernel/system/system_thread.py` | `tests/test_ihm_health.py`, `tests/test_ihm_publish_retry.py`. Panne réelle et reprise sans duplication. |

>

> "]



## Historique avant P0019



> ["

>

> | D18 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastermodule/MASTERMODULE.md) | `src/mastermodule/controller.py`, `src/mastermodule/runtime.py`, `src/mastermodule/client.py`, `src/masterservice/masterservice.py`, `src/masterkernel/kernel/masterkernel.py` | `tests/test_job_terminal.py`, `tests/test_shutdown_registry.py`. Annulation en cours et course avec fin, résultat terminal consultable. |

>

> "]



## Historique avant P0020



> ["

>

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_web_trace.py`. D05a–d : registre, UML, trace, lecture seule ; E0008 lecteur DOT. D05f proposé : registre + trace, identité app_core, carte et panneaux. Pour D05e : lire aussi `src/masterservice/masterservice.py`, `src/mastermodule/controller.py`, les profils de droits et les tests d’admission, avant de définir le contrat. |

>

> "]



## Historique avant P0021



> ["

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterbus/security.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`. D05a–e : registre, UML, trace, action dédiée ; D05f carte runtime et panneaux. |

> "]



## Historique avant P0022



> ["

>

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterbus/security.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2/3 registre, flux, contrôle. |

>

> "]



## Historique avant P0023



> ["

>

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterihm/model_links.py`, `src/masterbus/security.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`, `tests/test_ihm_projection.py`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2 projection registre et flux (model_links.py/model_projection.js) ; D05f.3 contrôle à la source et mesure. |

>

> "]



## Historique avant P0024 (21/12/2026 — non actif)



> ["

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterihm/model_links.py`, `src/masterbus/security.py`, `src/masterbus/trace.py`, `src/masterbus/broker.py`, `src/masterbus/client.py`, `src/masterkernel/kernel/masterkernel.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`, `tests/test_ihm_projection.py`, `tests/test_masterbus_trace.py`, `tests/test_benchmark.py`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2 projection registre et flux (model_links.py/model_projection.js) ; D05f.3 P0023 contrôle global OFF/ON à la source (génération, autorisation, relance), réglages et mesure. |

> "]



> ["

> | D19 | [MasterContext](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/mastercontext/MASTERCONTEXT.md) | `src/mastercontext/`, `src/mastermodule/controller.py`, `src/mastermodule/catalog.py` | Différé après D09 : adapter le moteur autonome en job générique, droits, entrée/sortie, annulation et tests dédiés ; aucun module actif ajouté. |

> "]



## Historique avant P0025 (21/12/2026 — non actif)



> ["

> | D05 | [Fiche](https://github.com/Poparnassus30/MasterLib/blob/dev/docs/technique/masterihm/MASTERIHM_WEB.md) | `src/masterihm/web/`, `src/masterihm/service_ihm.py`, `src/masterihm/model_links.py`, `src/masterbus/security.py`, `src/masterbus/trace.py`, `src/masterbus/broker.py`, `src/masterbus/client.py`, `src/masterkernel/kernel/masterkernel.py`, `src/masterservice/masterservice.py`, `src/mastermodule/controller.py` | `tests/test_web_ihm_local.py`, `tests/test_web_uml.py`, `tests/test_uml_refresh.py`, `tests/test_web_uml_ui.cjs`, `tests/test_bus_security.py`, `tests/test_web_trace.py`, `tests/test_web_model.py`, `tests/test_web_model_ui.cjs`, `tests/test_ihm_projection.py`, `tests/test_masterbus_trace.py`, `tests/test_benchmark.py`. D05a–e : registre, UML, trace, action dédiée ; D05f.1 inventaire model.py/model.js ; D05f.2 projection registre et flux (model_links.py/model_projection.js) ; D05f.3 P0023 contrôle global OFF/ON à la source (génération, autorisation, relance), réglages et mesure. D05f.4 : panneaux, adaptateur contexte D19a, diagnostic commun et nouveaux tests d'intégration/annulation/exports. |

> "]



## Historique avant P0026 (21/12/2026 — non actif)



> ["

> | D19 | [MasterContext](../technique/mastercontext/MASTERCONTEXT.md) | `src/mastercontext/`, `tools/build_ia_context.py`, `src/mastermodule/controller.py`, `src/mastermodule/catalog.py`, `src/masterservice/masterservice.py`, `src/masterboot/cli.py` | `tests/test_ai_context.py`, `tests/test_module_commands.py`. D19a avancé en D05f.4b : job générique et deux MD ; D19b différé après D09. Tests réels à créer. |

> "]
