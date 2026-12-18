"""Coordonnées privées du serveur web local, limitées au compte courant."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import stat
import tempfile


def endpoint_path(bus_endpoint: str | Path) -> Path:
    return Path(str(bus_endpoint) + ".web.json")


def write_endpoint(path: Path, *, port: int, token: str, pid: int) -> None:
    """Publie atomiquement les coordonnées, avec des droits privés."""
    directory = path.parent.stat()
    if os.name == "posix" and (
        directory.st_uid != os.getuid() or directory.st_mode & 0o022
    ):
        raise PermissionError("Le dossier des sockets doit appartenir au compte et être protégé en écriture.")
    fd, temporary = tempfile.mkstemp(prefix=".masterihm-web-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump({"version": 1, "port": port, "token": token, "pid": pid}, stream)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def read_endpoint(path: Path) -> dict:
    """Refuse les fichiers publics, les liens symboliques et les données invalides."""
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, encoding="utf-8") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise PermissionError("Les coordonnées web doivent être un fichier ordinaire.")
        if os.name == "posix" and (info.st_uid != os.getuid() or info.st_mode & 0o077):
            raise PermissionError("Les coordonnées web ne sont pas privées.")
        raw = stream.read(4097)
    if len(raw) > 4096:
        raise ValueError("Coordonnées web trop longues.")
    data = json.loads(raw)
    if (not isinstance(data, dict) or data.get("version") != 1
            or type(data.get("port")) is not int or not 1 <= data["port"] <= 65535
            or type(data.get("pid")) is not int or data["pid"] <= 0
            or not isinstance(data.get("token"), str)
            or not re.fullmatch(r"[0-9a-f]{64}", data["token"])):
        raise ValueError("Coordonnées web invalides.")
    return data


def remove_endpoint(path: Path, pid: int) -> None:
    """Un ancien serveur ne doit pas supprimer les coordonnées de son successeur."""
    try:
        if read_endpoint(path)["pid"] == pid:
            path.unlink(missing_ok=True)
    except (OSError, ValueError):
        pass
