from types import SimpleNamespace
import pytest
import servicio_rag as rag
from verificar_gate3 import FUENTES, decidir, nota, puntuar


def test_escala():
    assert [nota(x) for x in (0, 60, 100)] == [1, 4, 7]


def test_sin_evidencia():
    assert not sum(x[2] for x in puntuar({}))
    assert decidir({})[0] == "NO APRUEBA"


@pytest.mark.parametrize("fuente", ["secretos", "servicio", "stack"])
def test_no_compensable(fuente):
    copia = dict.fromkeys(FUENTES, (1, 1))
    copia[fuente] = (0, 1)
    estado, puntos, fallos = decidir(copia)
    assert puntos > 60 and fallos and estado == "NO APRUEBA"


def test_parcial():
    assert puntuar({"ficha": (1, 2), "decisiones": (1, 1)})[0][2] == 7.5


def test_respaldo(monkeypatch):
    monkeypatch.setattr(rag, "clave_modelo", lambda: "prueba")
    monkeypatch.setattr(rag, "CHAT_MODEL", "primero")
    monkeypatch.setenv("GEMINI_RESPALDOS", "primero, segundo, tercero")
    intentos = []

    def crear(simulado, nombre):
        intentos.append(nombre)
        if nombre != "tercero":
            raise TimeoutError()
        return SimpleNamespace(invoke=lambda prompt: SimpleNamespace(content="ok"))

    monkeypatch.setattr(rag, "_crear_modelo", crear)
    assert rag.generar("consulta", [])[1] == "tercero"
    assert intentos == ["primero", "segundo", "tercero"]
    monkeypatch.setenv("GEMINI_RESPALDOS", "")
    with pytest.raises(rag.ModeloNoDisponible):
        rag.generar("consulta", [])
