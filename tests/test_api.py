"""Pruebas desde dentro: ejecuta todos los casos definidos en casos.py."""

import os

# Los casos son reproducibles y no consumen Gemini; el modo real sigue siendo el predeterminado.
os.environ["BOTOTUM_MODO_SIMULADO"] = "1"

import pytest
from fastapi.testclient import TestClient

from casos import CASOS, ejecutar_caso
from servicio import logica
from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[caso["id"] for caso in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:120]}"
    )


def test_500_no_expone_el_mensaje_de_la_excepcion(monkeypatch):
    def fallar(pregunta):
        raise RuntimeError("secreto-falso-para-comprobar-el-manejador")

    monkeypatch.setattr(logica, "responder", fallar)
    respuesta = cliente.post("/consultas", json={"pregunta": "Consulta válida"})

    assert respuesta.status_code == 500
    assert respuesta.json() == {
        "codigo": "error_interno",
        "mensaje": "Ocurrió un error inesperado.",
    }
    assert "secreto-falso-para-comprobar-el-manejador" not in respuesta.text


def test_openapi_documenta_errores_de_consulta():
    esquema = cliente.get("/openapi.json").json()
    respuestas = esquema["paths"]["/consultas"]["post"]["responses"]

    assert {"200", "405", "422", "500"}.issubset(respuestas)
    error_schema = esquema["components"]["schemas"]["ErrorRespuesta"]["properties"]
    assert {"codigo", "mensaje", "campos"}.issubset(error_schema)
