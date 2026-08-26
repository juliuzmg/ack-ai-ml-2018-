from cliente_mock import (
    VENDEDOR_CORREO,
    consultar_cliente,
    parsear_entrada,
)


def test_vendedor_siempre_es_julio_morales():
    respuesta = consultar_cliente()
    assert respuesta["vendedor"]["correo"] == "julio.morales@gcg.com.mx"
    assert respuesta["vendedor"]["correo"] == VENDEDOR_CORREO
    assert respuesta["vendedor"]["nombre"] == "Julio Morales"


def test_sin_criterios_devuelve_cliente_ficticio():
    respuesta = consultar_cliente()
    assert respuesta["esMock"] is True
    assert respuesta["criterioBusqueda"]["contrato"] is None
    assert respuesta["criterioBusqueda"]["rfccliente"] is None
    assert respuesta["cliente"]["nombre"]
    assert respuesta["cliente"]["rfc"] == "IVM850315K69"
    assert respuesta["cliente"]["contrato"] == "CT-2026-000184"


def test_refleja_contrato_y_rfc_cuando_se_envian():
    respuesta = consultar_cliente(contrato="CT-999", rfccliente="XAXX010101000")
    assert respuesta["cliente"]["contrato"] == "CT-999"
    assert respuesta["cliente"]["rfc"] == "XAXX010101000"
    assert respuesta["criterioBusqueda"]["contrato"] == "CT-999"
    assert respuesta["criterioBusqueda"]["rfccliente"] == "XAXX010101000"


def test_parsear_entrada_acepta_rfccliente_y_aliases():
    contrato, rfc = parsear_entrada({"contrato": "A-1", "rfccliente": "RFC1"})
    assert contrato == "A-1"
    assert rfc == "RFC1"

    _, rfc_camel = parsear_entrada({"rfcCliente": "RFC2"})
    assert rfc_camel == "RFC2"

    _, rfc_snake = parsear_entrada({"rfc_cliente": "RFC3"})
    assert rfc_snake == "RFC3"

    _, rfc_corto = parsear_entrada({"rfc": "RFC4"})
    assert rfc_corto == "RFC4"


def test_query_string_y_body_body_gana():
    contrato, rfc = parsear_entrada(
        payload={"contrato": "DEL-BODY"},
        query={"contrato": "DE-QUERY", "rfccliente": "RFC-Q"},
    )
    assert contrato == "DEL-BODY"
    assert rfc == "RFC-Q"


def test_valores_vacios_se_tratan_como_ausentes():
    contrato, rfc = parsear_entrada({"contrato": "  ", "rfccliente": None})
    assert contrato is None
    assert rfc is None
