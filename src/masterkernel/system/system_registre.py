from typing import Any, Dict, List, Optional
import uuid
from datetime import datetime
from enum import Enum
import json
import threading
from pathlib import Path
from masterservice.errors.codes import ErrorCodes

class DesiredState(str, Enum):
    RUNNING = "RUNNING"
    STOPPED = "STOPPED"
    #RESTARTED = "restarted"
    #UNKNOWN = "unknown"

class EntryState(str, Enum):
    STARTING = "STARTING"
    RUNNING = "RUNNING"
    STOPPING = "STOPPING"
    RESTARTING = "RESTARTING"
    STOPPED = "STOPPED"
    CRASHED = "CRASHED"
    ERROR = "ERROR"
    UNKNOWN = "UNKNOWN"

class RestartPolicy(str, Enum):
    NEVER = "NEVER"
    ON_FAILURE = "ON_FAILURE"
    ALWAYS = "ALWAYS"


class ServiceMode(str, Enum):
    """Politique de démarrage déclarée pour un service."""

    AUTO = "AUTO"
    MANUAL = "MANUAL"
    OFF = "OFF"


# Compatibilité pour les consommateurs historiques du Rich : le catalogue
# affiché provient désormais du même registre que ErrorManager.
ERROR_REGISTRY = ErrorCodes.DESCRIPTIONS



# 🌟 Classe de base ultra-flexible
class RegistreEntry:
    def __init__(self, nom: str, type_objet: str = "generic", meta: dict = None,
                 pid: Optional[int] = None, tid: Optional[int] = None):
        self.uuid_noeud = None 
        self.id = str(uuid.uuid4())         # identifiant unique
        self.nom = nom                      # identifiant logique, nom du script ex: vpn.py
        self.type = type_objet              # module, thread, subprocess,, socket unix, socket ip, etc
        # PID et TID sont des identifiants système distincts; None signifie non applicable.
        self.pid: Optional[int] = pid
        self.tid: Optional[int] = tid
        # parent_entry_id désigne l'entrée qui a créé ou héberge directement cette entrée.
        self.parent_entry_id: Optional[str] = None
        # PPID est le parent au niveau du système d'exploitation (processus uniquement).
        self.ppid: Optional[int] = None
        self.meta = meta or {}              # Dictionnaire d'info supplémentaire
        self.timestamp = datetime.now()     # derniere mise à jour
        self.relations = []                 # liste des id d'autre obljet, mise ne relation
        self.source = ""                    # ajoute la source de chaque entrée

        self.desired_state: str = DesiredState.RUNNING.value
        self.state: str = EntryState.STARTING.value
        self.restart_policy: str = RestartPolicy.ON_FAILURE.value
        self.restart_count: int = 0
        self.last_error: Optional[str] = None
        self.last_error_code: Optional[str] = None
        self.last_error_id: Optional[str] = None

        self.created_at: datetime = datetime.utcnow()
        self.updated_at: datetime = datetime.utcnow()
        self.started_at: Optional[datetime] = None
        self.finished_at: Optional[datetime] = None
        # Installé par ManagerRegistre pour signaler les changements visibles.
        self._change_callback = None


    def maj_timestamp(self):
        self.timestamp = datetime.now()
    def ajouter_relation(self, autre_id: str):
        if autre_id not in self.relations:
            self.relations.append(autre_id)
            callback = self._change_callback
            if callback is not None:
                callback(self)
    def lier(self, autre_id : str):
        self.ajouter_relation(autre_id)
    def est_actif(self) -> bool:
        # Nouveau modèle prioritaire
        if getattr(self, "state", None):
            return self.state == EntryState.RUNNING.value
        # Fallback ancien modèle (compat)
        en_ligne = self.meta.get("en_ligne", False)
        demarrage = self.meta.get("demarrage", False)
        return bool(en_ligne) and not bool(demarrage)

    def touch(self):
        self.updated_at = datetime.utcnow()
        callback = self._change_callback
        if callback is not None:
            callback(self)
    def set_desired(self, desired):
        # accepte "RUNNING"/"STOPPED" ou DesiredState.RUNNING
        value = desired.value if isinstance(desired, Enum) else desired
        if self.desired_state != value:
            self.desired_state = value
            self.touch()
    def set_state(
        self,
        state,
        error: Optional[str] = None,
        error_code: Optional[str] = None,
        error_id: Optional[str] = None,
    ):
        """Met à jour l'état et horodate les transitions de cycle de vie."""
        new_state = state.value if isinstance(state, Enum) else state
        previous_state = self.state
        changed = new_state != previous_state
        changed = changed or (error is not None and error != self.last_error)
        changed = changed or (error_code is not None and error_code != self.last_error_code)
        changed = changed or (error_id is not None and error_id != self.last_error_id)
        now = datetime.utcnow()
        self.state = new_state
        if new_state == EntryState.RUNNING.value and previous_state != new_state:
            self.started_at = now
            self.finished_at = None
        elif (
            new_state in {
                EntryState.STOPPED.value,
                EntryState.CRASHED.value,
                EntryState.ERROR.value,
            }
            and previous_state != new_state
            and self.started_at is not None
        ):
            self.finished_at = now
        if error is not None:
            self.last_error = error
        if error_code is not None:
            self.last_error_code = error_code
        if error_id is not None:
            self.last_error_id = error_id
        if changed:
            self.touch()
        
    def to_dict(self) -> dict:
        return {
            "uuid_noeud":self.uuid_noeud,
            "id": self.id,
            "nom": self.nom,
            "type": self.type,
            "pid": self.pid,
            "tid": self.tid,
            "parent_entry_id": self.parent_entry_id,
            "ppid": self.ppid,
            "meta": self.meta,
            "timestamp": self.timestamp.isoformat(),
            "relations": self.relations,

            "desired_state": self.desired_state,
            "state": self.state,
            "restart_policy": self.restart_policy,
            "restart_count": self.restart_count,
            "last_error": self.last_error,
            "last_error_code": self.last_error_code,
            "last_error_id": self.last_error_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,

        }
#Spécialisation pour Job distribué au noyau

class JobEntry(RegistreEntry):
    def __init__(self, name: str, job_type: str):
        super().__init__(name, type_objet="job")
        self.job_type = job_type
        self.status = "pending"
        self.result = None
        self.timestamp = datetime.utcnow()


    def to_dict(self):
        data = super().to_dict()
        data.update({
            "job_type": self.job_type,
            "status": self.status,
            "result": self.result,
            "timestamp": self.timestamp.isoformat()

        })
        return data
        
# Spécialisation pour les services
class ServiceEntry(RegistreEntry):
    """Entrée runtime d'un service avec une politique de démarrage distincte."""

    def __init__(
        self,
        name: str,
        meta: dict | None = None,
        service_mode: ServiceMode | str = ServiceMode.AUTO,
    ):
        super().__init__(name, type_objet="service", meta=meta)
        self.service_mode = ServiceMode(service_mode).value

    def set_service_mode(self, mode: ServiceMode | str) -> None:
        """Valide et enregistre la politique sans démarrer ni arrêter le service."""
        value = ServiceMode(mode).value
        if self.service_mode != value:
            self.service_mode = value
            self.touch()

    def to_dict(self):
        data = super().to_dict()
        data["service_mode"] = self.service_mode
        return data


class ConfigEntry(RegistreEntry):
    def __init__(self, name: str, config: dict):
        super().__init__(name, type_objet="config")
        self.config = config
        self.timestamp = datetime.utcnow()


    def to_dict(self):
        data = super().to_dict()
        data.update({
            "config": self.config,
            "timestamp": self.timestamp.isoformat()

        })
        return data
    
# Spécialisation pour le kernel
class KernelEntry(RegistreEntry):
    def __init__(self, name: str):
        super().__init__(name, type_objet="kernel")
        self.pid = None
        self.uptime = None
        self.timestamp = datetime.utcnow()


    def to_dict(self):
        data = super().to_dict()
        data.update({
            "pid": self.pid,
            "uptime": self.uptime,
            "timestamp": self.timestamp.isoformat()

        })
        return data

# Système d'exploitation
class SystemEntry(RegistreEntry):
    def __init__(self, name: str):
        super().__init__(name, type_objet="system")
        self.os_name = None
        self.os_version = None
        self.architecture = None
        self.timestamp = datetime.utcnow()


    def to_dict(self):
        data = super().to_dict()
        data.update({
            "os_name": self.os_name,
            "os_version": self.os_version,
            "architecture": self.architecture,
            "timestamp": self.timestamp.isoformat()

        })
        return data

        
# Spécialisation pour subprocess
class SubprocessEntry(RegistreEntry):
    def __init__(self, name: str, pid: Optional[int] = None):
        super().__init__(name, type_objet="subprocess")
        self.pid = pid
        self.path_exec = None
        self.terminal = False
        self.demarrage = False
        self.en_cours = False
        self.en_ligne = False
        self.timestamp = datetime.utcnow()


    def est_actif(self):
        return self.en_ligne == 1 and self.demarrage == 1

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "path_exec": self.path_exec,
            "terminal": self.terminal,
            "pid": self.pid,
            "demarrage": self.demarrage,
            "en_cours": self.en_cours,
            "en_ligne": self.en_ligne,
            "actif": self.est_actif(),
            "timestamp": self.timestamp.isoformat()

        })
        return data

# Spécialisation pour threads
class ThreadEntry(RegistreEntry):
    def __init__(self, name: str):
        super().__init__(name, type_objet="thread")
        # ident reste disponible comme alias historique de tid.
        self.tid = None
        self.is_daemon = None
        #self.actif = False
        self.last_heartbeat = datetime.utcnow()
        self.timestamp = datetime.utcnow()

    @property
    def ident(self) -> Optional[int]:
        """Alias historique du TID natif, conservé pour les anciens consommateurs."""
        return self.tid

    @ident.setter
    def ident(self, value: Optional[int]) -> None:
        self.tid = value

    # Compat : actif devient un alias de state
    @property
    def actif(self) -> bool:
        return self.state == EntryState.RUNNING.value

    @actif.setter
    def actif(self, valeur: bool):
        if valeur:
            self.set_state(EntryState.RUNNING)
        else:
            self.set_state(EntryState.STOPPED)
    def heartbeat(self):
        self.last_heartbeat = datetime.utcnow()
        self.set_state(EntryState.RUNNING)

    def etat_simplifie(self):
        return "✅ actif" if self.actif else f"❌ {self.state.lower()}"

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "ident": self.ident,
            "is_daemon": self.is_daemon,
            "actif": self.actif,
            "last_heartbeat": self.last_heartbeat.isoformat(),
            "timestamp": self.timestamp.isoformat()
        })
        return data

# Spécialisation pour réseau
class NetworkEntry(RegistreEntry):
    def __init__(self, name: str, port: int, ip: str = "127.0.0.1"):
        super().__init__(name, type_objet="network")
        self.ip = ip
        self.port = port
        self.protocol = "tcp"
        self.timestamp = datetime.utcnow()


    def to_dict(self):
        data = super().to_dict()
        data.update({
            "ip": self.ip,
            "port": self.port,
            "protocol": self.protocol,
            "timestamp": self.timestamp.isoformat()

        })
        return data

# Spécialisation pour les modules de MasterAPpp
class ModuleEntry(RegistreEntry):
    def __init__(self, name: str, module, *, execution_mode: str | None = None):
        super().__init__(name, type_objet="module")
        self.module_nom = module
        self.execution_mode = execution_mode
        self.meta = {"status":"inconnu"}
        self.protocol = "local"

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "module_nom": self.module_nom,
            "execution_mode": self.execution_mode,
            "meta": self.meta,
            "protocol": self.protocol
        })
        return data


# Manager global du registre
class ManagerRegistre:
    """Registre runtime et propriétaire de l'identité persistante de l'instance."""

    def __init__(self, system=None, identity_file=None, registry_file=None, legacy_node_uuid=None):
        self.system = system
        self.identity_file = Path(identity_file) if identity_file else None
        self.registry_file = Path(registry_file) if registry_file else None

        self._registre: Dict[str, RegistreEntry] = {}
        self._grouped_cache: dict[str, list[tuple]] = {}
        self._lock = threading.RLock()
        self._change_listeners = set()
        self.node_uuid = self._load_or_create_node_uuid(legacy_node_uuid)
        if self.system is not None:
            self.system.uuid_noeud = self.node_uuid

    def _load_or_create_node_uuid(self, legacy_node_uuid=None) -> str:
        """Charge l'identité du registre, migre l'ancien snapshot ou crée une UUID."""
        candidates = []
        if self.identity_file and self.identity_file.exists():
            try:
                data = json.loads(self.identity_file.read_text(encoding="utf-8"))
                candidates.append(data.get("node_uuid"))
            except Exception as exc:
                if self.system and getattr(self.system, "errors", None):
                    self.system.errors.report(
                        exc,
                        code=ErrorCodes.KERNEL_REGISTRY_IDENTITY_LOAD_FAILED,
                        component="masterkernel.registry",
                        operation="load_identity",
                        severity="warning",
                        context={"identity_path": str(self.identity_file)},
                    )

        # Migration depuis le format historique registry.json, qui stockait
        # uuid_noeud dans chaque entrée mais ne rechargeait pas ce snapshot.
        if self.registry_file and self.registry_file.exists():
            try:
                data = json.loads(self.registry_file.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    candidates.extend(
                        entry.get("uuid_noeud")
                        for entry in data.values()
                        if isinstance(entry, dict)
                    )
            except Exception as exc:
                if self.system and getattr(self.system, "errors", None):
                    self.system.errors.report(
                        exc,
                        code=ErrorCodes.KERNEL_REGISTRY_IDENTITY_LOAD_FAILED,
                        component="masterkernel.registry",
                        operation="migrate_identity",
                        severity="warning",
                        context={"registry_path": str(self.registry_file)},
                    )

        candidates.append(legacy_node_uuid)
        node_uuid = None
        for candidate in candidates:
            if not candidate:
                continue
            try:
                node_uuid = str(uuid.UUID(str(candidate).strip()))
                break
            except (ValueError, AttributeError, TypeError):
                continue

        if node_uuid is None:
            node_uuid = str(uuid.uuid4())
            if self.system and self.system.logger:
                self.system.logger.info("🆔 Nouvelle identité d’instance créée par le registre : %s", node_uuid)
        self._save_node_uuid(node_uuid)
        return node_uuid

    def _save_node_uuid(self, node_uuid: str) -> None:
        """Persiste immédiatement l'identité pour qu'elle survive à un arrêt brutal."""
        if self.identity_file is None:
            return
        try:
            self.identity_file.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.identity_file.with_suffix(self.identity_file.suffix + ".tmp")
            temporary.write_text(
                json.dumps({"schema_version": 1, "node_uuid": node_uuid}, indent=2) + "\n",
                encoding="utf-8",
            )
            temporary.replace(self.identity_file)
        except Exception as exc:
            if self.system and getattr(self.system, "errors", None):
                self.system.errors.report(
                    exc,
                    code=ErrorCodes.KERNEL_REGISTRY_IDENTITY_SAVE_FAILED,
                    component="masterkernel.registry",
                    operation="save_identity",
                    severity="critical",
                    context={"identity_path": str(self.identity_file)},
                )
            raise

    #############################################################
    # Commande principale du registre
    def creer_subprocess(
        self, nom: str, chemin_exec: str, terminal: bool,
        parent_entry_id: str | None = None,
    ) -> SubprocessEntry:
        """Crée et ajoute un sous-processus relié à son créateur dans le registre."""
        entry = SubprocessEntry(nom)
        entry.parent_entry_id = parent_entry_id
        if parent_entry_id:
            entry.ajouter_relation(parent_entry_id)
        entry.path_exec = chemin_exec
        entry.terminal = terminal
        entry.demarrage = True
        entry.en_cours = True
        self.ajouter(entry)

        return entry

    def ajouter(self, entry: RegistreEntry):
        with self._lock:
            entry.uuid_noeud = self.node_uuid
            entry._change_callback = self._entry_changed
            self._registre[entry.id] = entry
            # Les observateurs externes ont une identité propre et aucune
            # relation structurelle déduite de leur nom.
            if entry.type != "observer":
                self.lier_automatiquement(entry)
        self._notify_change()

    def add_change_listener(self, listener) -> None:
        """Abonne un consommateur aux changements visibles du registre."""
        with self._lock:
            self._change_listeners.add(listener)

    def remove_change_listener(self, listener) -> None:
        """Retire un consommateur précédemment abonné au registre."""
        with self._lock:
            self._change_listeners.discard(listener)

    def _entry_changed(self, _entry: RegistreEntry) -> None:
        self._notify_change()

    def _notify_change(self) -> None:
        with self._lock:
            listeners = tuple(self._change_listeners)
        for listener in listeners:
            try:
                listener()
            except Exception as exc:
                if self.system and getattr(self.system, "logger", None):
                    self.system.logger.warning("Observateur du registre en échec : %s", exc)
        
    def supprimer(self, identifiant: str):
        changed = False
        with self._lock:
            if identifiant in self._registre:
                removed = self._registre.pop(identifiant)
                removed._change_callback = None
                changed = True
                self.system.logger.debug(f"[🗑️] Entrée supprimée par ID : {identifiant}")
            else:
                ids_a_supprimer = [
                    id_ for id_, entry in self._registre.items()
                    if entry.nom == identifiant
                ]
                for id_ in ids_a_supprimer:
                    removed = self._registre.pop(id_)
                    removed._change_callback = None
                    changed = True
                    self.system.logger.debug(f"[🗑️] Entrée supprimée par nom : {identifiant} (ID {id_})")

            for entry in self._registre.values():
                if identifiant in entry.relations:
                    entry.relations.remove(identifiant)
                    changed = True
        if changed:
            self._notify_change()

    def modifier(self, id: str, **nouvelles_valeurs) -> bool:
        """
        Met à jour les champs d'une entrée identifiée par son id.
        Retourne True si une modification a été faite, False sinon.
        """
        entree = self._registre.get(id)
        if not entree:
            self.system.logger.warning(f"[🛑] Impossible de modifier — ID introuvable : {id}")
            return False

        modifie = False
        for cle, valeur in nouvelles_valeurs.items():
            if hasattr(entree, cle) and getattr(entree, cle) != valeur:
                setattr(entree, cle, valeur)
                modifie = True

        if modifie:
            # Conserve le timestamp historique utilisé par get_modifies_depuis.
            entree.timestamp = datetime.utcnow()
            entree.touch()
            self.system.logger.info(f"[🔄] Entrée modifiée : {entree.nom} (ID {entree.id})")

        return modifie

        
    #############################################################
    # Accesseur 
    def get_by_id(self, id_: str) -> Optional[RegistreEntry]:
        with self._lock:
            return self._registre.get(id_)

    def get_by_name(self, nom: str) -> List[RegistreEntry]:
        with self._lock:
            return [entry for entry in self._registre.values() if entry.nom == nom]

    def get_by_type(self, type_objet: str) -> List[RegistreEntry]:
        with self._lock:
            return [entry for entry in self._registre.values() if entry.type == type_objet]

    def get_modifies_depuis(self, since: datetime):
        return [r for r in self._registre.values() if r.timestamp > since]

    def get_relations(self, identifiant: str) -> list[RegistreEntry]:
        """
        Retourne les objets liés à un identifiant (id ou nom).
        """
        # Recherche par id ou nom
        entree = self._registre.get(identifiant)
        if not entree:
            # Recherche par nom si id introuvable
            for item in self._registre.values():
                if item.nom == identifiant:
                    entree = item
                    break

        if not entree:
            self.system.logger.warning(f"[📛] Aucun registre trouvé pour : {identifiant}")
            return []

        # Résolution des relations
        relations = []
        for related_id in getattr(entree, "relations", []):
            related = self._registre.get(related_id)
            if related:
                relations.append(related)

        return relations

    def get_etat_registre(self, grouped = True) -> list[tuple]:
        """Retourne une liste d’entrées formatées pour affichage dans le manager"""
        donnees = []
        self._grouped_cache = {}

        #type_str = getattr(entry, "type", "❓")
        #pid = str(getattr(entry, "pid", "—"))

        for entry in self._registre.values():
            type_str = entry.type
            nom = entry.nom

            # Les identifiants restent distincts : un identifiant Python n'est pas un PID.
            pid = str(entry.pid) if getattr(entry, "pid", None) is not None else "—"
            tid_value = getattr(entry, "tid", getattr(entry, "ident", None))
            tid = str(tid_value) if tid_value is not None else "—"

            # État (via méthode .est_actif() si disponible)
            etat = "—"
            if hasattr(entry, "est_actif") and callable(entry.est_actif):
                etat = "✅ actif" if entry.est_actif() else "❌ inactif"

            # Relations
            rel_count = len(entry.relations) if entry.relations else 0
            rel_str = f"{rel_count} lien(s)" if rel_count else "—"

            # Horodatage
            horodatage = entry.timestamp.strftime("%H:%M:%S")

            # Parent (si une relation pointe vers un module)
            parent = "—"
            for rel_id in entry.relations:
                parent_entry = self._registre.get(rel_id)
                if parent_entry and parent_entry.type == "module":
                    parent = parent_entry.nom
                    break

            ligne = (type_str, nom, pid, tid, etat, parent, rel_str, horodatage)


            if grouped:
                if type_str not in self._grouped_cache:
                    self._grouped_cache[type_str] = []
                self._grouped_cache[type_str].append(ligne)
            else:
                donnees.append(ligne)

        return self._grouped_cache if grouped else donnees


    def tous(self) -> List[RegistreEntry]:
        with self._lock:
            return list(self._registre.values())

    def creer_composant_runtime(
        self, nom: str, type_objet: str, *, source: str = "system",
        parent_id: str | None = None, meta: dict | None = None,
        service_mode: ServiceMode | str = ServiceMode.AUTO,
    ) -> RegistreEntry:
        """Enregistre avant démarrage un composant non-thread (service, serveur, transport…)."""
        if type_objet == "service":
            entry = ServiceEntry(nom, meta=meta or {}, service_mode=service_mode)
        else:
            entry = RegistreEntry(nom, type_objet=type_objet, meta=meta or {})
        entry.source = source
        entry.parent_entry_id = parent_id
        entry.set_desired(DesiredState.RUNNING)
        entry.set_state(EntryState.STARTING)
        if parent_id:
            entry.ajouter_relation(parent_id)
        self.ajouter(entry)
        return entry

    def mettre_a_jour_meta(self, id_: str, cle: str, valeur):
        registre = self.get_by_id(id_)
        if registre:
            registre.meta[cle] = valeur
            registre.maj_timestamp()
            return True
        return False


    def to_dict(self):
        with self._lock:
            return {id_: reg.to_dict() for id_, reg in self._registre.items()}

    ##########################################################################
    # Mise en relations des différents dict {}
    def lier(self, id1: str, id2: str):
        r1 = self.get_by_id(id1)
        r2 = self.get_by_id(id2)
        if r1 and r2:
            r1.ajouter_relation(id2)
            r2.ajouter_relation(id1)
            r1.maj_timestamp()
            r2.maj_timestamp()
    
    def lier_automatiquement(self, nouvelle_entree: RegistreEntry):
        nom = nouvelle_entree.nom
        id_nouvel = nouvelle_entree.id

        for autre_id, autre in self._registre.items():
            if autre.id == id_nouvel or autre.type == "observer":
                continue

            # Ex : tous ceux qui partagent le même nom de base
            if autre.nom == nom or autre.nom.startswith(nom) or nom.startswith(autre.nom):
                nouvelle_entree.lier(autre.id)
                autre.lier(nouvelle_entree.id)

                self._registre[autre.id] = autre
                self._registre[nouvelle_entree.id] = nouvelle_entree


    ##########################################################################
    # Extraction to_json
    def to_json(self, indent=2) -> str:
        try:
            donnees = {}
            for k, v in self._registre.items():
                try:
                    donnees[k] = v.to_dict()
                    if self.system and self.system.logger:
                        self.system.logger.debug(f"[↪️] Sérialisation de l'entrée : {v.nom} ({v.type})")
                except Exception as e:
                    if self.system and getattr(self.system, "errors", None):
                        self.system.errors.report(
                            e,
                            code=ErrorCodes.KERNEL_REGISTRY_ENTRY_SERIALIZATION_FAILED,
                            component="masterkernel.registry",
                            operation="serialize_entry",
                            context={"entry_id": v.id, "entry_name": v.nom, "entry_type": v.type},
                        )
                    elif self.system and self.system.logger:
                        self.system.logger.warning(f"[⚠️] Échec de sérialisation pour : {v.nom} — {e}")
            json_str = json.dumps(donnees, indent=indent)
            if self.system and self.system.logger:
                self.system.logger.info(f"[✅] Registre converti en JSON ({len(donnees)} entrées)")
            return json_str
        except Exception as e:
            if self.system and getattr(self.system, "errors", None):
                self.system.errors.report(
                    e,
                    code=ErrorCodes.KERNEL_REGISTRY_SERIALIZATION_FAILED,
                    component="masterkernel.registry",
                    operation="serialize",
                )
            raise

    def sauvegarder_json(self, chemin_fichier: str):
        """
        Sauvegarde le registre complet dans un fichier JSON.
        """
        try:
            json_data = self.to_json()
            with open(chemin_fichier, "w") as f:
                f.write(json_data)
            if self.system and self.system.logger:
                self.system.logger.info(f"[💾] Registre sauvegardé dans {chemin_fichier}")
        except Exception as e:
            if self.system and getattr(self.system, "errors", None):
                self.system.errors.report(
                    e,
                    code=ErrorCodes.KERNEL_REGISTRY_SAVE_FAILED,
                    component="masterkernel.registry",
                    operation="save",
                    context={"registry_path": chemin_fichier},
                )
            raise

    ##########################################################################
