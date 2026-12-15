from pathlib import Path
import pytest
import verificar_decisiones as v
from servicio.logica import responder


@pytest.fixture
def datos():
    return v.leer_decisiones(), v.leer_limitaciones(), Path("README.md").read_text("utf8")


def test_decision(datos):
    assert datos[0]["D-01"]["Estado"] == "vigente"


def test_costo(datos):
    datos[0]["D-01"].pop("Costo")
    assert "D-01 falta Costo" in v.comprobaciones(*datos)["decisiones"]


def test_origen(datos):
    assert "transferencia:T-05" in datos[1]["LIM-02"]["origen"]


def test_registro(datos):
    assert not any(v.comprobaciones(*datos).values())


def test_omision(datos):
    datos[1].pop("LIM-01")
    assert "ataques:A-07" in v.comprobaciones(*datos)["orígenes"]


def test_identificador():
    assert v.ID_D.findall("PED-1001 D-03") == ["D-03"]


def test_riesgo(datos):
    datos[1]["LIM-02"]["riesgo"] = "R-99"
    assert "T-05" in str(v.comprobaciones(*datos)["efecto, decisión y riesgo"])


@pytest.mark.parametrize("pregunta", v.transferencia.SONDAS.values())
def test_limite_comercial(monkeypatch, pregunta):
    monkeypatch.setenv("BOTOTUM_MODO_SIMULADO", "1")
    texto, fuentes = responder(pregunta)
    assert fuentes and "Respuesta demostrativa" in texto
