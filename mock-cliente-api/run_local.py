"""Servidor HTTP local (stdlib) para probar el mock sin Azure Functions."""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from cliente_mock import consultar_cliente, parsear_entrada

HOST = os.environ.get("MOCK_HOST", "127.0.0.1")
PORT = int(os.environ.get("MOCK_PORT", "8080"))
ROOT = Path(__file__).resolve().parent


class ClienteMockHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args) -> None:
        print("[%s] %s" % (self.log_date_time_string(), fmt % args))

    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, body: dict, status: int = 200) -> None:
        payload = json.dumps(body, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self._cors()
        self.end_headers()
        self.wfile.write(payload)

    def _send_file(self, path: Path, content_type: str) -> None:
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self._cors()
        self.end_headers()
        self.wfile.write(data)

    def _query(self) -> dict[str, str]:
        parsed = urlparse(self.path)
        return {k: v[-1] for k, v in parse_qs(parsed.query).items()}

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        if not raw:
            return {}
        try:
            data = json.loads(raw.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return {}
        return data if isinstance(data, dict) else {}

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path in ("/api/health", "/health"):
            self._send_json({"estatus": "ok", "servicio": "mock-cliente-api"})
            return
        if path in ("/openapi.yaml", "/api/openapi.yaml"):
            spec = ROOT / "openapi.yaml"
            self._send_file(spec, "application/yaml; charset=utf-8")
            return
        if path in ("/api/cliente", "/cliente"):
            contrato, rfccliente = parsear_entrada(query=self._query())
            self._send_json(consultar_cliente(contrato, rfccliente))
            return
        self._send_json({"error": "No encontrado", "ruta": path}, 404)

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path not in ("/api/cliente", "/cliente"):
            self._send_json({"error": "No encontrado", "ruta": path}, 404)
            return
        contrato, rfccliente = parsear_entrada(payload=self._body(), query=self._query())
        self._send_json(consultar_cliente(contrato, rfccliente))


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), ClienteMockHandler)
    print(f"Mock cliente API en http://{HOST}:{PORT}/api/cliente")
    print("POST {{ contrato?, rfccliente? }}  |  GET /api/health")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDeteniendo servidor")
        server.shutdown()


if __name__ == "__main__":
    main()
