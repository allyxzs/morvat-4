"""Loopback-only web dashboard served with Python's standard library."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import sqlite3
from urllib.parse import urlparse
from morvat.agent import MorvatAgent
from morvat.config import config
from morvat.memory import EpisodicCrypt

WEB_ROOT = Path(__file__).with_name("web")
ASSET_ROOT = WEB_ROOT.parent.parent / "assets"
STATIC = {
    "/": (WEB_ROOT / "index.html", "text/html; charset=utf-8"),
    "/style.css": (WEB_ROOT / "style.css", "text/css; charset=utf-8"),
    "/app.js": (WEB_ROOT / "app.js", "text/javascript; charset=utf-8"),
    "/assets/morvat-logo.png": (ASSET_ROOT / "morvat-logo.png", "image/png"),
    "/assets/morvat-preview.png": (ASSET_ROOT / "morvat-preview.png", "image/png"),
    "/assets/morvat-demo.gif": (ASSET_ROOT / "morvat-demo.gif", "image/gif"),
}


class MorvatHandler(BaseHTTPRequestHandler):
    server_version = "MorvatLocal/2"

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: object) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send(status, body, "application/json; charset=utf-8")

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/history":
            memory = EpisodicCrypt(config.memory_path)
            return self._json(200, {"items": memory.recent()})
        item = STATIC.get(path)
        if not item:
            return self._json(404, {"error": "Rota não encontrada."})
        file_path, content_type = item
        try:
            return self._send(200, file_path.read_bytes(), content_type)
        except OSError:
            return self._json(404, {"error": "Recurso visual não encontrado."})

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/audit":
            return self._json(404, {"error": "Rota não encontrada."})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > config.max_source_bytes + 16_384:
                return self._json(413, {"error": "Envie uma amostra Python de até 1 MB."})
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(payload, dict):
                return self._json(400, {"error": "Envie um objeto JSON com source e target."})
            source = payload.get("source", "")
            target = payload.get("target", "amostra.py")
            if not isinstance(source, str):
                return self._json(400, {"error": "O conteúdo precisa ser texto UTF-8."})
            if not isinstance(target, str):
                target = "amostra.py"
            target = Path(target.replace("\\", "/")).name[:120] or "amostra.py"
            agent = MorvatAgent(EpisodicCrypt(config.memory_path))
            report = agent.audit_source(target, source)
            return self._json(200, report)
        except (UnicodeDecodeError, json.JSONDecodeError):
            return self._json(400, {"error": "A requisição precisa conter JSON UTF-8 válido."})
        except ValueError as exc:
            return self._json(400, {"error": str(exc)})
        except (OSError, sqlite3.Error) as exc:
            return self._json(500, {"error": f"Não foi possível concluir a análise local: {exc}"})

    def log_message(self, format: str, *args: object) -> None:
        print(f"[morvat] {self.address_string()} — {format % args}")


def serve(host: str | None = None, port: int | None = None) -> None:
    host = host or config.host
    port = port or config.port
    server = ThreadingHTTPServer((host, port), MorvatHandler)
    print(f"Morvat 2.0 local em http://{host}:{port}")
    print("O código analisado não é executado nem enviado para serviços externos.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nMorvat encerrou a vigília.")
    finally:
        server.server_close()
