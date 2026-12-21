"""Identités et droits locaux signés par le Kernel pour MasterBus."""

from __future__ import annotations

import base64
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import stat
import tempfile


def _permissions(*, send=(), publish=(), subscribe=(), reply=False, trace=False, trace_control=False, observers=False):
    return {
        "send": list(send), "publish": list(publish), "subscribe": list(subscribe),
        "reply": reply, "trace": trace, "trace_control": trace_control, "observers": observers,
    }


_SERVICE = "masterkernel.service.manager.bus"
_CONTROLLER = "masterkernel.modules"
_SUBMISSIONS = (
    ("masterservice.module.job.submit", _SERVICE),
    ("masterservice.module.job.status", _SERVICE),
)
_EVENTS = ("module.job.completed", "module.job.failed")
_UML_REFRESH = ("masterservice.uml.refresh", _SERVICE)
_TRACE_SET = ("masterservice.trace.set", _SERVICE)

# Les sujets et destinations autorisés sont définis par MasterLib.
# Le broker ne déduit jamais les droits du nom déclaré par un client.
PROFILES = {
    "service": _permissions(subscribe=(topic for topic, _ in (*_SUBMISSIONS, _UML_REFRESH, _TRACE_SET)), reply=True),
    "forwarder": _permissions(send=(("module.job.submit", _CONTROLLER),
                                    ("module.job.status", _CONTROLLER),
                                    ("module.uml.refresh", _CONTROLLER))),
    "controller": _permissions(subscribe=("module.runtime.ready",), publish=_EVENTS, reply=True),
    "job": _permissions(send=(("module.job.execute", "*.module.*"),)),
    "module": _permissions(publish=("module.runtime.ready",), reply=True),
    "ihm": _permissions(publish=("ihm.snapshot.changed",), reply=True),
    "metrics": _permissions(publish=("ihm.metrics",)),
    "observer": _permissions(observers=True),
    "app": _permissions(send=_SUBMISSIONS, subscribe=_EVENTS, reply=True),
    "cli": _permissions(send=_SUBMISSIONS, subscribe=_EVENTS),
    "web": _permissions(send=(("ihm.snapshot", "masterihm.service"),),
                        subscribe=("ihm.snapshot.changed", "ihm.metrics")),
    "web_trace": _permissions(trace=True),
    "web_trace_control": _permissions(send=(_TRACE_SET,)),
    "kernel_trace": _permissions(trace_control=True),
    "web_uml": _permissions(send=(_UML_REFRESH,)),
    "rich": _permissions(send=(("ihm.snapshot", "masterihm.service"),),
                         subscribe=("ihm.snapshot.changed", "ihm.metrics")),
    "diagnostic": _permissions(send=(("ihm.snapshot", "masterihm.service"),
                                      *_SUBMISSIONS),
                               subscribe=(*_EVENTS, "ihm.snapshot.changed", "ihm.metrics"),
                               trace=True, observers=True),
}

# Seuls ces modèles sont distribués aux clients locaux indépendants.
_LOCAL_SUBJECTS = {
    "cli": "masterboot.cli.module.{pid}.{nonce}",
    "rich": "masterihm.rich.{pid}",
    "diagnostic": "masterboot.diagnostic.{pid}",
}


def _encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _decode(value: str) -> bytes:
    return base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True)


def access_file(endpoint: str | Path) -> Path:
    return Path(str(endpoint) + ".access.json")


class BusAuthority:
    """Détient la clé de signature d'une session du Kernel et du broker."""

    def __init__(self, node_id: str, key: str | None = None):
        self.node_id = str(node_id)
        self.key = key if key is not None else secrets.token_hex(32)
        if not self.node_id or not re.fullmatch(r"[0-9a-f]{64}", self.key):
            raise ValueError("Clé ou nœud MasterBus invalide.")
        self._secret = bytes.fromhex(self.key)

    def issue(self, subject: str, profile: str, *, local_template: bool = False) -> str:
        """Émet un jeton signé pour une identité et un profil définis par le Kernel."""
        if profile not in PROFILES or not subject:
            raise ValueError("Profil ou identité MasterBus invalide.")
        if local_template and _LOCAL_SUBJECTS.get(profile) != subject:
            raise ValueError("Modèle d'identité locale invalide.")
        payload = json.dumps({
            "v": 1, "node": self.node_id, "subject": subject,
            "profile": profile, "template": local_template,
        }, sort_keys=True, separators=(",", ":")).encode()
        return _encode(payload) + "." + _encode(hmac.digest(self._secret, payload, "sha256"))

    def verify(self, token: str, subject: str, pid: int) -> str | None:
        """Retourne le profil signé si le jeton correspond à l'identité demandée."""
        if not isinstance(token, str) or len(token) > 2048 or not isinstance(subject, str):
            return None
        try:
            body, signature = token.split(".")
            payload = _decode(body)
            if not hmac.compare_digest(_decode(signature), hmac.digest(self._secret, payload, "sha256")):
                return None
            claims = json.loads(payload)
            if claims["v"] != 1 or claims["node"] != self.node_id or claims["profile"] not in PROFILES:
                return None
            if claims["template"] is True:
                template = _LOCAL_SUBJECTS.get(claims["profile"])
                if not template or claims["subject"] != template or type(pid) is not int or pid <= 0:
                    return None
                pattern = re.escape(template).replace(r"\{pid\}", str(pid)).replace(r"\{nonce\}", r"[0-9a-f]{32}")
                if not re.fullmatch(pattern, subject):
                    return None
            elif claims["subject"] != subject:
                return None
            return claims["profile"]
        except (ValueError, KeyError, TypeError, UnicodeError):
            return None

    def write_local_access(self, endpoint: str | Path) -> None:
        """Publie uniquement les jetons limités des clients locaux indépendants."""
        path = access_file(endpoint)
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        data = {"version": 1, "node_id": self.node_id, "tickets": {
            profile: self.issue(subject, profile, local_template=True)
            for profile, subject in _LOCAL_SUBJECTS.items()
        }}
        fd, temporary = tempfile.mkstemp(prefix=".masterbus-access-", dir=path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(data, stream)
            os.replace(temporary, path)
        finally:
            Path(temporary).unlink(missing_ok=True)

    def remove_local_access(self, endpoint: str | Path) -> None:
        """Retire le fichier uniquement s'il appartient encore à cette session."""
        path = access_file(endpoint)
        try:
            data = _read_access(path)
            expected = self.issue(_LOCAL_SUBJECTS["rich"], "rich", local_template=True)
            if hmac.compare_digest(data["tickets"]["rich"], expected):
                path.unlink(missing_ok=True)
        except (OSError, ValueError, KeyError, TypeError):
            pass


def _read_access(path: Path) -> dict:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags)
    with os.fdopen(fd, "r", encoding="utf-8") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Le fichier d'accès MasterBus n'est pas un fichier ordinaire.")
        if os.name == "posix" and (info.st_uid != os.getuid() or info.st_mode & 0o077):
            raise PermissionError("Permissions du fichier d'accès MasterBus invalides.")
        data = json.load(stream)
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Fichier d'accès MasterBus invalide.")
    return data


def load_local_credential(endpoint: str | Path, profile: str) -> str:
    """Lit un jeton local limité, sans jamais exposer la clé du Kernel."""
    if profile not in _LOCAL_SUBJECTS:
        raise ValueError("Profil local MasterBus inconnu.")
    token = _read_access(access_file(endpoint))["tickets"][profile]
    if not isinstance(token, str) or not token:
        raise ValueError("Jeton local MasterBus invalide.")
    return token
