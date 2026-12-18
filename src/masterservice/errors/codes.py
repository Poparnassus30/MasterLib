"""Catalogue central des codes d'erreur stables de MasterLib.

Un code identifie une situation fonctionnelle, pas une classe d'exception Python.
Le message et le contexte apportent les détails propres à l'occurrence.
"""


class ErrorCodes:
    """Codes publics utilisés par les composants du noyau MasterLib."""

    INTERNAL_UNHANDLED_EXCEPTION = "MLIB.INTERNAL.UNHANDLED_EXCEPTION"
    APPLICATION_OPERATION_FAILED = "MLIB.APPLICATION.OPERATION.FAILED"

    BOOT_PID_FILE_INVALID = "MLIB.BOOT.PID_FILE.INVALID"
    BOOT_KERNEL_NOT_READY = "MLIB.BOOT.KERNEL.NOT_READY"
    BOOT_KERNEL_START_FAILED = "MLIB.BOOT.KERNEL.START_FAILED"
    BOOT_KERNEL_STOP_FAILED = "MLIB.BOOT.KERNEL.STOP_FAILED"
    BOOT_WORKSPACE_PREPARE_FAILED = "MLIB.BOOT.WORKSPACE.PREPARE_FAILED"
    BOOT_COMMAND_FAILED = "MLIB.BOOT.COMMAND.FAILED"

    KERNEL_CONTEXT_INVALID = "MLIB.KERNEL.CONTEXT.INVALID"
    KERNEL_REGISTRY_ENTRY_MISSING = "MLIB.KERNEL.REGISTRY.ENTRY_MISSING"
    KERNEL_REGISTRY_INITIALIZATION_FAILED = "MLIB.KERNEL.REGISTRY.INITIALIZATION_FAILED"
    KERNEL_STARTUP_FAILED = "MLIB.KERNEL.STARTUP.FAILED"
    KERNEL_MAIN_UNEXPECTED_EXIT = "MLIB.KERNEL.MAIN.UNEXPECTED_EXIT"
    KERNEL_SHUTDOWN_PROCESS_STOP_FAILED = "MLIB.KERNEL.SHUTDOWN.PROCESS_STOP_FAILED"
    KERNEL_SHUTDOWN_THREAD_JOIN_FAILED = "MLIB.KERNEL.SHUTDOWN.THREAD_JOIN_FAILED"
    KERNEL_SHUTDOWN_REGISTRY_SAVE_FAILED = "MLIB.KERNEL.SHUTDOWN.REGISTRY_SAVE_FAILED"

    KERNEL_THREAD_UNHANDLED_EXCEPTION = "MLIB.KERNEL.THREAD.UNHANDLED_EXCEPTION"
    KERNEL_THREAD_START_FAILED = "MLIB.KERNEL.THREAD.START_FAILED"
    KERNEL_THREAD_NAME_CONFLICT = "MLIB.KERNEL.THREAD.NAME_CONFLICT"

    KERNEL_PROCESS_SCRIPT_NOT_FOUND = "MLIB.KERNEL.PROCESS.SCRIPT_NOT_FOUND"
    KERNEL_PROCESS_START_FAILED = "MLIB.KERNEL.PROCESS.START_FAILED"
    KERNEL_PROCESS_STARTUP_UNCONFIRMED = "MLIB.KERNEL.PROCESS.STARTUP_UNCONFIRMED"
    KERNEL_PROCESS_STOP_FAILED = "MLIB.KERNEL.PROCESS.STOP_FAILED"
    KERNEL_PROCESS_UNEXPECTED_EXIT = "MLIB.KERNEL.PROCESS.UNEXPECTED_EXIT"
    KERNEL_SUPERVISION_RESTART_LIMIT_REACHED = "MLIB.KERNEL.SUPERVISION.RESTART_LIMIT_REACHED"

    KERNEL_BUS_TRANSPORT_START_FAILED = "MLIB.KERNEL.BUS.TRANSPORT_START_FAILED"
    KERNEL_BUS_TRANSPORT_STOP_FAILED = "MLIB.KERNEL.BUS.TRANSPORT_STOP_FAILED"
    KERNEL_BUS_HANDLER_FAILED = "MLIB.KERNEL.BUS.HANDLER_FAILED"
    KERNEL_BUS_MESSAGE_INVALID = "MLIB.KERNEL.BUS.MESSAGE_INVALID"
    KERNEL_BUS_HANDLER_UNAVAILABLE = "MLIB.KERNEL.BUS.HANDLER_UNAVAILABLE"
    KERNEL_BUS_CLIENT_CONFIGURATION_INVALID = "MLIB.KERNEL.BUS.CLIENT_CONFIGURATION_INVALID"
    KERNEL_BUS_PERMISSION_DENIED = "MLIB.KERNEL.BUS.PERMISSION_DENIED"
    KERNEL_BUS_CLIENT_ID_CONFLICT = "MLIB.KERNEL.BUS.CLIENT_ID_CONFLICT"
    KERNEL_BUS_CLIENT_NOT_REGISTERED = "MLIB.KERNEL.BUS.CLIENT_NOT_REGISTERED"
    KERNEL_BUS_DESTINATION_UNAVAILABLE = "MLIB.KERNEL.BUS.DESTINATION_UNAVAILABLE"
    KERNEL_BUS_ENVELOPE_INVALID = "MLIB.KERNEL.BUS.ENVELOPE_INVALID"
    KERNEL_BUS_MAILBOX_FULL = "MLIB.KERNEL.BUS.MAILBOX_FULL"
    KERNEL_BUS_REQUEST_TIMEOUT = "MLIB.KERNEL.BUS.REQUEST_TIMEOUT"
    KERNEL_BUS_BROKER_START_FAILED = "MLIB.KERNEL.BUS.BROKER_START_FAILED"
    KERNEL_BUS_SUPERVISION_RESTART_LIMIT_REACHED = "MLIB.KERNEL.BUS.SUPERVISION_RESTART_LIMIT_REACHED"
    KERNEL_BUS_BROKER_UNRESPONSIVE = "MLIB.KERNEL.BUS.BROKER_UNRESPONSIVE"

    KERNEL_IPC_ENDPOINT_INVALID = "MLIB.KERNEL.IPC.ENDPOINT_INVALID"
    KERNEL_IPC_LISTENER_ALREADY_RUNNING = "MLIB.KERNEL.IPC.LISTENER_ALREADY_RUNNING"
    KERNEL_IPC_START_FAILED = "MLIB.KERNEL.IPC.START_FAILED"
    KERNEL_IPC_SERVE_FAILED = "MLIB.KERNEL.IPC.SERVE_FAILED"
    KERNEL_IPC_MESSAGE_INVALID = "MLIB.KERNEL.IPC.MESSAGE_INVALID"
    KERNEL_IPC_MESSAGE_TOO_LARGE = "MLIB.KERNEL.IPC.MESSAGE_TOO_LARGE"
    KERNEL_IPC_AUTH_REJECTED = "MLIB.KERNEL.IPC.AUTH_REJECTED"
    KERNEL_IPC_HANDLER_UNAVAILABLE = "MLIB.KERNEL.IPC.HANDLER_UNAVAILABLE"
    KERNEL_IPC_HANDLER_FAILED = "MLIB.KERNEL.IPC.HANDLER_FAILED"
    KERNEL_IPC_RESPONSE_INVALID = "MLIB.KERNEL.IPC.RESPONSE_INVALID"
    KERNEL_IPC_CONNECTION_FAILED = "MLIB.KERNEL.IPC.CONNECTION_FAILED"
    KERNEL_IPC_PERMISSIONS_FAILED = "MLIB.KERNEL.IPC.PERMISSIONS_FAILED"

    KERNEL_CONFIG_RELOAD_FAILED = "MLIB.KERNEL.CONFIG.RELOAD_FAILED"
    KERNEL_CONFIG_INITIALIZATION_FAILED = "MLIB.KERNEL.CONFIG.INITIALIZATION_FAILED"
    KERNEL_CONFIG_READ_FAILED = "MLIB.KERNEL.CONFIG.READ_FAILED"
    KERNEL_CONFIG_SAVE_FAILED = "MLIB.KERNEL.CONFIG.SAVE_FAILED"
    KERNEL_CONFIG_STATUS_MIRROR_FAILED = "MLIB.KERNEL.CONFIG.STATUS_MIRROR_FAILED"
    KERNEL_REGISTRY_ENTRY_SERIALIZATION_FAILED = "MLIB.KERNEL.REGISTRY.ENTRY_SERIALIZATION_FAILED"
    KERNEL_REGISTRY_SERIALIZATION_FAILED = "MLIB.KERNEL.REGISTRY.SERIALIZATION_FAILED"
    KERNEL_REGISTRY_SAVE_FAILED = "MLIB.KERNEL.REGISTRY.SAVE_FAILED"
    KERNEL_REGISTRY_IDENTITY_LOAD_FAILED = "MLIB.KERNEL.REGISTRY.IDENTITY_LOAD_FAILED"
    KERNEL_REGISTRY_IDENTITY_SAVE_FAILED = "MLIB.KERNEL.REGISTRY.IDENTITY_SAVE_FAILED"

    KERNEL_MODULE_SCAN_FAILED = "MLIB.KERNEL.MODULE_SCAN.FAILED"
    KERNEL_MODULE_ENTRY_NOT_FOUND = "MLIB.KERNEL.MODULE.ENTRY_NOT_FOUND"
    KERNEL_IHM_SNAPSHOT_UNAVAILABLE = "MLIB.KERNEL.IHM.SNAPSHOT_UNAVAILABLE"
    KERNEL_IHM_SERVICE_START_FAILED = "MLIB.KERNEL.IHM.SERVICE_START_FAILED"
    FRAMEWORK_LOOP_FAILED = "MLIB.FRAMEWORK.LOOP_FAILED"
    FRAMEWORK_SOCKET_FAILED = "MLIB.FRAMEWORK.SOCKET_FAILED"
    SYSTEM_KEYBOARD_UNAVAILABLE = "MLIB.SYSTEM.KEYBOARD_UNAVAILABLE"
    SYSTEM_TTY_LISTENER_FAILED = "MLIB.SYSTEM.TTY_LISTENER_FAILED"
    SYSTEM_DEPENDENCY_INSTALL_FAILED = "MLIB.SYSTEM.DEPENDENCY_INSTALL_FAILED"
    SYSTEM_DEPENDENCY_SCAN_FAILED = "MLIB.SYSTEM.DEPENDENCY_SCAN_FAILED"

    DESCRIPTIONS = {
        INTERNAL_UNHANDLED_EXCEPTION: "Exception inattendue non classée dans MasterLib.",
        APPLICATION_OPERATION_FAILED: "Une opération de l'application métier a échoué.",
        BOOT_PID_FILE_INVALID: "Le fichier PID de l'instance est invalide.",
        BOOT_KERNEL_NOT_READY: "Le noyau n'a pas répondu au contrôle de disponibilité.",
        BOOT_KERNEL_START_FAILED: "Le processus noyau n'a pas pu démarrer.",
        BOOT_KERNEL_STOP_FAILED: "Le processus noyau n'a pas pu s'arrêter correctement.",
        BOOT_WORKSPACE_PREPARE_FAILED: "La préparation du workspace a échoué.",
        BOOT_COMMAND_FAILED: "Une commande masterboot a échoué.",
        KERNEL_CONTEXT_INVALID: "Le contexte d'exécution du noyau est incomplet.",
        KERNEL_REGISTRY_ENTRY_MISSING: "L'entrée du noyau est absente du registre.",
        KERNEL_REGISTRY_INITIALIZATION_FAILED: "L'initialisation du registre du système a échoué.",
        KERNEL_STARTUP_FAILED: "Le démarrage du noyau a échoué.",
        KERNEL_MAIN_UNEXPECTED_EXIT: "La boucle principale du noyau s'est terminée anormalement.",
        KERNEL_SHUTDOWN_PROCESS_STOP_FAILED: "L'arrêt des processus enfants a échoué.",
        KERNEL_SHUTDOWN_THREAD_JOIN_FAILED: "L'attente des threads pendant l'arrêt a échoué.",
        KERNEL_SHUTDOWN_REGISTRY_SAVE_FAILED: "La sauvegarde du registre pendant l'arrêt a échoué.",
        KERNEL_THREAD_UNHANDLED_EXCEPTION: "Une exception non interceptée a arrêté un thread géré.",
        KERNEL_THREAD_START_FAILED: "Le démarrage d'un thread géré a échoué.",
        KERNEL_THREAD_NAME_CONFLICT: "Un thread actif utilise déjà ce nom dans le même périmètre.",
        KERNEL_PROCESS_SCRIPT_NOT_FOUND: "Le script demandé pour un sous-processus est introuvable.",
        KERNEL_PROCESS_START_FAILED: "Le lancement d'un sous-processus a échoué.",
        KERNEL_PROCESS_STARTUP_UNCONFIRMED: "Le sous-processus n'a pas confirmé sa disponibilité.",
        KERNEL_PROCESS_STOP_FAILED: "L'arrêt d'un sous-processus a échoué.",
        KERNEL_PROCESS_UNEXPECTED_EXIT: "Un sous-processus s'est terminé de façon inattendue.",
        KERNEL_SUPERVISION_RESTART_LIMIT_REACHED: "La limite de redémarrages est atteinte.",
        KERNEL_BUS_TRANSPORT_START_FAILED: "Le démarrage d'un transport du KernelBus a échoué.",
        KERNEL_BUS_TRANSPORT_STOP_FAILED: "L'arrêt d'un transport du KernelBus a échoué.",
        KERNEL_BUS_HANDLER_FAILED: "Un handler du KernelBus a échoué.",
        KERNEL_BUS_MESSAGE_INVALID: "Le message reçu par le KernelBus est invalide.",
        KERNEL_BUS_HANDLER_UNAVAILABLE: "Aucun handler n'est enregistré pour ce sujet.",
        KERNEL_BUS_CLIENT_CONFIGURATION_INVALID: "La configuration du client MasterBus est absente ou invalide.",
        KERNEL_BUS_PERMISSION_DENIED: "Identité ou permission MasterBus refusée.",
        KERNEL_BUS_CLIENT_ID_CONFLICT: "Un processus actif utilise déjà cet identifiant de composant MasterBus.",
        KERNEL_BUS_CLIENT_NOT_REGISTERED: "Le composant n'est pas enregistré auprès du MasterBus.",
        KERNEL_BUS_DESTINATION_UNAVAILABLE: "Le composant destinataire n'est pas connecté au MasterBus.",
        KERNEL_BUS_ENVELOPE_INVALID: "L'enveloppe du message MasterBus est invalide.",
        KERNEL_BUS_MAILBOX_FULL: "La boîte de réception MasterBus du composant est pleine.",
        KERNEL_BUS_REQUEST_TIMEOUT: "Le destinataire MasterBus n'a pas répondu dans le délai imparti.",
        KERNEL_BUS_BROKER_START_FAILED: "Le broker MasterBus n'a pas pu démarrer ou devenir disponible.",
        KERNEL_BUS_SUPERVISION_RESTART_LIMIT_REACHED: "La limite de redémarrages du broker MasterBus est atteinte.",
        KERNEL_BUS_BROKER_UNRESPONSIVE: "Le broker MasterBus ne répond plus aux contrôles de santé.",
        KERNEL_IPC_ENDPOINT_INVALID: "Le fichier endpoint IPC est invalide ou non sécurisé.",
        KERNEL_IPC_LISTENER_ALREADY_RUNNING: "Un listener IPC utilise déjà l'endpoint demandé.",
        KERNEL_IPC_START_FAILED: "Le transport IPC n'a pas pu démarrer.",
        KERNEL_IPC_SERVE_FAILED: "La boucle serveur IPC s'est interrompue anormalement.",
        KERNEL_IPC_MESSAGE_INVALID: "Le message IPC n'est pas un JSON valide ou conforme.",
        KERNEL_IPC_MESSAGE_TOO_LARGE: "Le message IPC dépasse la taille maximale autorisée.",
        KERNEL_IPC_AUTH_REJECTED: "L'authentification du message IPC a été refusée.",
        KERNEL_IPC_HANDLER_UNAVAILABLE: "Le handler IPC n'est pas initialisé.",
        KERNEL_IPC_HANDLER_FAILED: "Le traitement de la requête IPC a échoué.",
        KERNEL_IPC_RESPONSE_INVALID: "La réponse IPC est invalide.",
        KERNEL_IPC_CONNECTION_FAILED: "La communication avec l'endpoint IPC a échoué.",
        KERNEL_IPC_PERMISSIONS_FAILED: "Les permissions de sécurité de l'endpoint IPC n'ont pas pu être appliquées.",
        KERNEL_CONFIG_RELOAD_FAILED: "Le rechargement de la configuration a échoué.",
        KERNEL_CONFIG_INITIALIZATION_FAILED: "L'initialisation de la configuration a échoué.",
        KERNEL_CONFIG_READ_FAILED: "La configuration existante n'a pas pu être lue.",
        KERNEL_CONFIG_SAVE_FAILED: "La sauvegarde de la configuration a échoué.",
        KERNEL_CONFIG_STATUS_MIRROR_FAILED: "L'état de configuration n'a pas pu être reflété dans le registre.",
        KERNEL_REGISTRY_ENTRY_SERIALIZATION_FAILED: "Une entrée du registre n'a pas pu être sérialisée.",
        KERNEL_REGISTRY_SERIALIZATION_FAILED: "Le registre n'a pas pu être converti en JSON.",
        KERNEL_REGISTRY_SAVE_FAILED: "Le registre n'a pas pu être sauvegardé.",
        KERNEL_REGISTRY_IDENTITY_LOAD_FAILED: "L'identité de l'instance n'a pas pu être chargée depuis le registre.",
        KERNEL_REGISTRY_IDENTITY_SAVE_FAILED: "L'identité de l'instance n'a pas pu être sauvegardée dans le registre.",
        KERNEL_MODULE_SCAN_FAILED: "L'analyse ou le chargement d'un module a échoué.",
        KERNEL_MODULE_ENTRY_NOT_FOUND: "Le fichier d'entrée configuré du module est introuvable.",
        KERNEL_IHM_SNAPSHOT_UNAVAILABLE: "Le snapshot de supervision est indisponible.",
        KERNEL_IHM_SERVICE_START_FAILED: "Le service IHM n'a pas pu se connecter au MasterBus.",
        FRAMEWORK_LOOP_FAILED: "La boucle principale du Framework a échoué.",
        FRAMEWORK_SOCKET_FAILED: "Le serveur socket du Framework a échoué.",
        SYSTEM_KEYBOARD_UNAVAILABLE: "Aucun mécanisme d'écoute clavier n'est disponible.",
        SYSTEM_TTY_LISTENER_FAILED: "L'écoute clavier TTY a échoué.",
        SYSTEM_DEPENDENCY_INSTALL_FAILED: "L'installation d'une dépendance a échoué.",
        SYSTEM_DEPENDENCY_SCAN_FAILED: "L'analyse des dépendances a échoué.",
    }

    @classmethod
    def describe(cls, code: str) -> str:
        """Retourne la description du catalogue, ou une description générique."""
        return cls.DESCRIPTIONS.get(code, "Erreur MasterLib non documentée.")
