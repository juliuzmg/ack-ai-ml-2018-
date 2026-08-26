"""Azure Function HTTP: mock de consulta de cliente."""

import json

import azure.functions as func

from cliente_mock import consultar_cliente, parsear_entrada

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

CORS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
}


def _json_response(body: dict, status: int = 200) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps(body, ensure_ascii=False, indent=2),
        status_code=status,
        mimetype="application/json; charset=utf-8",
        headers=CORS,
    )


def _leer_payload(req: func.HttpRequest) -> dict:
    try:
        body = req.get_json()
    except ValueError:
        return {}
    return body if isinstance(body, dict) else {}


@app.route(route="health", methods=["GET", "OPTIONS"])
def health(req: func.HttpRequest) -> func.HttpResponse:
    if req.method == "OPTIONS":
        return func.HttpResponse(status_code=204, headers=CORS)
    return _json_response({"estatus": "ok", "servicio": "mock-cliente-api"})


@app.route(route="cliente", methods=["GET", "POST", "OPTIONS"])
def cliente(req: func.HttpRequest) -> func.HttpResponse:
    if req.method == "OPTIONS":
        return func.HttpResponse(status_code=204, headers=CORS)

    payload = _leer_payload(req) if req.method == "POST" else {}
    contrato, rfccliente = parsear_entrada(payload=payload, query=dict(req.params))
    return _json_response(consultar_cliente(contrato, rfccliente))
