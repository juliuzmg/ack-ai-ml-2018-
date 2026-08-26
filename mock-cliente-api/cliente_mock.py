"""Lógica del mock de consulta de cliente.

Acepta contrato y/o rfccliente (ambos opcionales) y siempre
devuelve un cliente ficticio más el correo fijo del vendedor.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Tuple

VENDEDOR_CORREO = "julio.morales@gcg.com.mx"
VENDEDOR_NOMBRE = "Julio Morales"

CLIENTE_FICTICIO = {
    "id": "CLI-1001",
    "nombre": "María Fernanda Castillo Reyes",
    "razonSocial": "Industrias del Valle de México S.A. de C.V.",
    "rfc": "IVM850315K69",
    "contrato": "CT-2026-000184",
    "email": "maria.castillo@industriasvalle-demo.mx",
    "telefono": "+52 55 5123 7788",
    "estatus": "Activo",
    "segmento": "Empresarial",
    "limiteCredito": 250000.00,
    "moneda": "MXN",
    "direccion": {
        "calle": "Paseo de la Reforma 505, Piso 12",
        "colonia": "Cuauhtémoc",
        "ciudad": "Ciudad de México",
        "estado": "CDMX",
        "codigoPostal": "06500",
        "pais": "México",
    },
}


def _texto(valor: Any) -> Optional[str]:
    if valor is None:
        return None
    texto = str(valor).strip()
    return texto or None


def _normalizar_clave(clave: Any) -> str:
    return str(clave).strip().lower().replace("_", "").replace("-", "")


def parsear_entrada(
    payload: Optional[Mapping[str, Any]] = None,
    query: Optional[Mapping[str, Any]] = None,
) -> Tuple[Optional[str], Optional[str]]:
    """Extrae contrato y rfccliente de body JSON y/o query string.

    Acepta alias: rfccliente, rfcCliente, rfc_cliente, rfc.
    """
    combinado: dict[str, Any] = {}
    if query:
        combinado.update(dict(query))
    if payload:
        combinado.update(dict(payload))

    normalizado = {_normalizar_clave(k): v for k, v in combinado.items()}

    contrato = _texto(normalizado.get("contrato"))
    rfccliente = _texto(
        normalizado.get("rfccliente")
        or normalizado.get("rfc")
    )
    return contrato, rfccliente


def consultar_cliente(
    contrato: Optional[str] = None,
    rfccliente: Optional[str] = None,
) -> dict[str, Any]:
    """Arma la respuesta mock. Si llegan contrato o RFC, se reflejan en el cliente."""
    cliente = dict(CLIENTE_FICTICIO)
    cliente["direccion"] = dict(CLIENTE_FICTICIO["direccion"])

    if contrato:
        cliente["contrato"] = contrato
    if rfccliente:
        cliente["rfc"] = rfccliente

    return {
        "esMock": True,
        "criterioBusqueda": {
            "contrato": contrato,
            "rfccliente": rfccliente,
        },
        "cliente": cliente,
        "vendedor": {
            "nombre": VENDEDOR_NOMBRE,
            "correo": VENDEDOR_CORREO,
            "puesto": "Ejecutivo de cuenta",
        },
    }
