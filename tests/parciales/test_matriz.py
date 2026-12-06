"""Pruebas del ejecutor y el registro de la Matriz de Pruebas."""

from fastapi.testclient import TestClient

from ejecutar_matriz import evaluar, ejecutar, huella
from matriz_pruebas import MATRIZ
from servicio.main import app


def test_matriz_cubre_tres_tipos_y_todos_los_rf_imprescindibles():
    assert {caso["tipo"] for caso in MATRIZ} == {"valido", "invalido", "borde"}
    cubre = {codigo for caso in MATRIZ for codigo in caso["cubre"]}
    assert {"RF-01", "RF-02", "RF-03", "RF-04"} <= cubre


def test_ejecutor_observa_los_escenarios_reales_en_memoria():
    with TestClient(app, raise_server_exceptions=False) as cliente:
        resultados = ejecutar(cliente, MATRIZ)
    assert len(resultados) == len(MATRIZ)
    assert all(resultado["resultado"] == "PASA" for resultado in resultados)


def test_evaluador_detecta_el_defecto_de_limite_501():
    class Respuesta:
        status_code = 200
        text = '{"respuesta":"ok","fuentes":[]}'

        def json(self):
            return {"respuesta": "ok", "fuentes": []}

    caso = next(c for c in MATRIZ if c["id"] == "MP-03")
    ok, problemas = evaluar(caso, Respuesta())
    assert not ok
    assert any("se esperaba 422" in problema for problema in problemas)


def test_evaluador_detecta_que_cinco_espacios_se_aceptaron():
    class Respuesta:
        status_code = 200
        text = '{"respuesta":"ok","fuentes":[]}'

        def json(self):
            return {"respuesta": "ok", "fuentes": []}

    caso = next(c for c in MATRIZ if c["id"] == "MP-06")
    ok, problemas = evaluar(caso, Respuesta())
    assert not ok
    assert any("se esperaba 422" in problema for problema in problemas)


def test_huella_es_estable_y_cambia_si_cambia_la_matriz():
    assert huella(MATRIZ) == huella(MATRIZ)
    assert huella(MATRIZ) != huella(MATRIZ[:-1])
