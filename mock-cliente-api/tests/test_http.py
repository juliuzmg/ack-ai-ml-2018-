import json
import threading
from http.client import HTTPConnection

import pytest

from run_local import ClienteMockHandler, ThreadingHTTPServer


@pytest.fixture(scope="module")
def server():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), ClienteMockHandler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    host, port = httpd.server_address[:2]
    yield host, port
    httpd.shutdown()
    thread.join(timeout=5)


def _request(server, method, path, body=None):
    host, port = server
    conn = HTTPConnection(host, port, timeout=5)
    headers = {}
    payload = None
    if body is not None:
        payload = json.dumps(body)
        headers["Content-Type"] = "application/json"
    conn.request(method, path, body=payload, headers=headers)
    response = conn.getresponse()
    raw = response.read()
    conn.close()
    data = json.loads(raw.decode("utf-8")) if raw else None
    return response.status, data


def test_health(server):
    status, data = _request(server, "GET", "/api/health")
    assert status == 200
    assert data["estatus"] == "ok"


def test_post_con_contrato(server):
    status, data = _request(server, "POST", "/api/cliente", {"contrato": "CT-777"})
    assert status == 200
    assert data["cliente"]["contrato"] == "CT-777"
    assert data["vendedor"]["correo"] == "julio.morales@gcg.com.mx"


def test_post_con_rfccliente(server):
    status, data = _request(server, "POST", "/api/cliente", {"rfccliente": "GCG010101AA1"})
    assert status == 200
    assert data["cliente"]["rfc"] == "GCG010101AA1"
    assert data["criterioBusqueda"]["rfccliente"] == "GCG010101AA1"


def test_post_ambos_opcionales_vacios(server):
    status, data = _request(server, "POST", "/api/cliente", {})
    assert status == 200
    assert data["esMock"] is True
    assert data["vendedor"]["correo"] == "julio.morales@gcg.com.mx"


def test_get_con_query(server):
    status, data = _request(server, "GET", "/api/cliente?contrato=CT-GET&rfccliente=RFCGET")
    assert status == 200
    assert data["cliente"]["contrato"] == "CT-GET"
    assert data["cliente"]["rfc"] == "RFCGET"


def test_ruta_desconocida(server):
    status, data = _request(server, "GET", "/no-existe")
    assert status == 404
    assert data["error"] == "No encontrado"
