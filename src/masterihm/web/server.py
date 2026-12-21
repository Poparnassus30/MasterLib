"""Serveur HTTP local : supervision et actions explicitement autorisées via MasterBus."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import signal
import threading
from urllib.parse import parse_qs, urlsplit

from masterihm.web.actions import WebTraceActions, WebUmlActions
from masterihm.web.authorization import LocalWebAuthorization
from masterihm.web.endpoint import endpoint_path, remove_endpoint, write_endpoint
from masterihm.web.model import build_model
from masterihm.web.snapshot_feed import WebSnapshotFeed
from masterihm.web.trace_feed import WebTraceReader
from masterihm.web.uml import UmlUnavailable, load_uml, valid_job_id

_ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/uml.js": ("uml.js", "text/javascript; charset=utf-8"),
    "/model_projection.js": ("model_projection.js", "text/javascript; charset=utf-8"),
    "/model.js": ("model.js", "text/javascript; charset=utf-8"),
    "/trace.js": ("trace.js", "text/javascript; charset=utf-8"),
}
_CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; "
        "connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")


class WebServer(HTTPServer):
    """Le serveur écoute uniquement sur IPv4 loopback."""

    def __init__(self, feed: WebSnapshotFeed, token: str, data_dir: Path, trace: WebTraceReader,
                 actions: WebUmlActions, app_root: Path, app_name: str, trace_actions: WebTraceActions):
        self.feed = feed
        self.authorization = LocalWebAuthorization(token)
        self.actions = actions
        self.trace_actions = trace_actions
        self.data_dir = data_dir
        self.trace = trace
        self.app_root = app_root
        self.app_name = app_name
        super().__init__(("127.0.0.1", 0), WebHandler)
        self.timeout = 0.25


class WebHandler(BaseHTTPRequestHandler):
    server: WebServer

    def setup(self):
        super().setup()
        self.connection.settimeout(3)

    def log_message(self, _format, *args):
        # Les URLs et les en-têtes peuvent contenir des secrets.
        pass

    def _respond(self, status: int, body: bytes, content_type: str, *, etag: str | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        if status != 304:
            self.send_header("Content-Length", str(len(body)))
        if etag is not None:
            self.send_header("ETag", etag)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", _CSP)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, data: dict) -> None:
        self._respond(status, json.dumps(data, ensure_ascii=False).encode("utf-8"),
                      "application/json; charset=utf-8")

    def do_POST(self):
        # Actions bornées, aucune API de soumission générique.
        trace_action = self.path == "/api/trace/set"
        if self.path != "/api/uml/refresh" and not trace_action:
            self._json(405, {"error": "Action non autorisée."})
            return
        host = f"127.0.0.1:{self.server.server_port}"
        if (self.headers.get("Host") != host
                or self.headers.get("Origin") != f"http://{host}"
                or self.headers.get("Sec-Fetch-Site") == "cross-site"):
            self._json(403, {"error": "Origine refusée."})
            return
        if not self.server.authorization.permits(self.headers.get("Authorization", ""), "trace.set" if trace_action else "uml.refresh"):
            self._json(401, {"error": "Authentification locale requise."})
            return
        lengths = self.headers.get_all("Content-Length", [])
        if (self.headers.get("Transfer-Encoding") is not None
                or self.headers.get_content_type() != "application/json"
                or len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,3}", lengths[0])
                or not 2 <= int(lengths[0]) <= 64):
            self._json(400, {"error": "Objet JSON borné requis."})
            return
        try:
            payload = json.loads(self.rfile.read(int(lengths[0])))
        except (ValueError, UnicodeError, OSError):
            self._json(400, {"error": "Requête invalide."})
            return
        if trace_action:
            if not isinstance(payload, dict) or set(payload) != {"enabled"} or type(payload["enabled"]) is not bool:
                self._json(400, {"error": "Un booléen enabled est requis."})
                return
            try:
                result = self.server.trace_actions.set_enabled(payload["enabled"])
                if result.get("uncertain"):
                    raise RuntimeError
                if not result.get("accepted"):
                    self._json(409, {"error": "Action trace refusée par le noyau."})
                    return
                if (result.get("enabled") is not payload["enabled"]
                        or not WebTraceReader._valid_cursor(0, result.get("session_id"))):
                    raise RuntimeError
            except Exception:
                self._json(503, {"error": "État non confirmé ; consulter le journal."})
                return
            self._json(200, {"accepted": True, "enabled": result["enabled"],
                             "session_id": result["session_id"]})
            return
        if payload != {}:
            self._json(400, {"error": "Aucun paramètre d'exécution n'est accepté."})
            return
        try:
            result = self.server.actions.refresh()
            if result.get("uncertain"):
                raise RuntimeError("Admission non confirmée.")
            if result.get("accepted") and not valid_job_id(result.get("job_id")):
                raise RuntimeError("Accusé UML invalide.")
        except Exception:
            self._json(503, {"error": "Admission UML non confirmée ; consulter le registre."})
            return
        if not result.get("accepted"):
            # Ne pas exposer les diagnostics internes, chemins ou credentials.
            self._json(409, {"error": "Actualisation refusée par le contrôleur."})
            return
        self._json(202, {"accepted": True, "job_id": result["job_id"],
                         "reused": result.get("reused") is True})

    def do_GET(self):
        host = f"127.0.0.1:{self.server.server_port}"
        origin = self.headers.get("Origin")
        try:
            target = urlsplit(self.path)
        except ValueError:
            self._json(400, {"error": "Requête invalide."})
            return
        if (self.headers.get("Host") != host
                or (origin is not None and origin != f"http://{host}")
                or (target.path.startswith("/api/") and self.headers.get("Sec-Fetch-Site") == "cross-site")):
            self._json(403, {"error": "Origine refusée."})
            return
        if self.path in _ASSETS:
            name, content_type = _ASSETS[self.path]
            self._respond(200, (Path(__file__).parent / name).read_bytes(), content_type)
            return
        if self.path != "/api/snapshot" and target.path not in ("/api/uml", "/api/trace", "/api/model"):
            self._json(404, {"error": "Ressource inconnue."})
            return
        supplied = self.headers.get("Authorization", "")
        if not self.server.authorization.permits(supplied, "supervision.read"):
            self._json(401, {"error": "Authentification locale requise."})
            return
        if target.path == "/api/model":
            # Aucun chemin, paramètre ni commande transmis par le navigateur.
            if self.path != "/api/model":
                self._json(400, {"error": "Inventaire sans paramètre."})
                return
            try:
                model = build_model(self.server.app_root, Path(__file__).resolve().parents[2],
                                    self.server.app_name)
                # Échapper aussi les noms de fichiers non UTF-8 (surrogateescape).
                self._respond(200, json.dumps(model, ensure_ascii=True).encode("ascii"),
                              "application/json; charset=utf-8")
            except (OSError, ValueError, RecursionError, NotImplementedError):
                self._json(503, {"error": "Inventaire indisponible."})
            return
        if target.path == "/api/trace":
            after = session_id = None
            if target.query:
                try:
                    query = parse_qs(target.query, strict_parsing=True, max_num_fields=2)
                    if (set(query) != {"after", "session"} or len(query["after"]) != 1
                            or len(query["session"]) != 1
                            or not re.fullmatch(r"[0-9]{1,16}", query["after"][0])):
                        raise ValueError()
                    after, session_id = int(query["after"][0]), query["session"][0]
                    if not self.server.trace._valid_cursor(after, session_id):
                        raise ValueError()
                except ValueError:
                    self._json(400, {"error": "Curseur de trace invalide."})
                    return
            try:
                page = self.server.trace.read(after, session_id)
            except Exception:
                self._json(503, {"error": "Trace MasterBus indisponible."})
                return
            self._json(200, page)
            return
        snapshot, etag = self.server.feed.current()
        if snapshot is None:
            self._json(503, {"error": "ServiceIhm indisponible."})
            return
        if target.path == "/api/uml":
            try:
                query = parse_qs(target.query, strict_parsing=True, max_num_fields=1)
                if set(query) != {"job_id"} or len(query["job_id"]) != 1:
                    raise ValueError()
            except ValueError:
                self._json(400, {"error": "Un identifiant de job est requis."})
                return
            try:
                graph = load_uml(self.server.data_dir, snapshot["snapshot"], query["job_id"][0])
            except UmlUnavailable as exc:
                self._json(404, {"error": str(exc)})
                return
            self._json(200, graph)
            return
        if self.headers.get("If-None-Match") == etag:
            self._respond(304, b"", "application/json; charset=utf-8", etag=etag)
            return
        self._respond(200, json.dumps(snapshot, ensure_ascii=False).encode("utf-8"),
                      "application/json; charset=utf-8", etag=etag)


def main() -> int:
    path = endpoint_path(os.environ["MASTERLIB_BUS_ENDPOINT_FILE"])
    feed = WebSnapshotFeed()
    trace = WebTraceReader(
        os.environ["MASTERLIB_BUS_ENDPOINT_FILE"],
        os.environ["MASTERLIB_COMPONENT_ID"] + ".trace",
        os.environ.pop("MASTERLIB_WEB_TRACE_CREDENTIAL"),
    )
    actions = WebUmlActions(
        os.environ["MASTERLIB_BUS_ENDPOINT_FILE"],
        os.environ["MASTERLIB_COMPONENT_ID"] + ".uml",
        os.environ.pop("MASTERLIB_WEB_UML_CREDENTIAL"),
    )
    trace_actions = WebTraceActions(
        os.environ["MASTERLIB_BUS_ENDPOINT_FILE"],
        os.environ["MASTERLIB_COMPONENT_ID"] + ".trace.control",
        os.environ.pop("MASTERLIB_WEB_TRACE_CONTROL_CREDENTIAL"),
    )
    parent_pid = int(os.environ["MASTERLIB_WEB_PARENT_PID"])
    stop = threading.Event()
    def request_stop(_signum, _frame):
        stop.set()

    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    server = None
    try:
        if os.name == "posix" and os.getppid() != parent_pid:
            return 1
        feed.start()
        token = secrets.token_hex(32)
        server = WebServer(feed, token, Path(os.environ["MASTERLIB_WEB_DATA_DIR"]), trace, actions,
                           Path(os.environ["MASTERLIB_WEB_APP_ROOT"]).resolve(),
                           os.environ["MASTERLIB_WEB_APP_NAME"], trace_actions)
        write_endpoint(path, port=server.server_port, token=token, pid=os.getpid())
        while not stop.is_set():
            if os.name == "posix" and os.getppid() != parent_pid:
                break
            try:
                server.handle_request()
            except (BrokenPipeError, ConnectionResetError, TimeoutError):
                continue
            finally:
                trace.expire()
    finally:
        remove_endpoint(path, os.getpid())
        if server is not None:
            server.server_close()
        trace.close()
        feed.stop()
    return 0
