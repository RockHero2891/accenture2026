import transferencia as t
from registrar_transferencia import huella
from verificar_transferencia import reglas


def test_meta():
    assert t.cumple(dict(respuesta=True, segundos=1800, preguntas=0))
    assert not t.cumple(dict(respuesta=True, segundos=1801, preguntas=0))


def test_preguntas():
    assert reglas()["preguntas"]


def test_pregunta_extra(monkeypatch):
    monkeypatch.setattr(t, "PASADAS", [dict(t.PASADAS[0], preguntas=1)])
    assert not reglas()["preguntas"]


def test_producto(monkeypatch):
    monkeypatch.setattr(t, "LIMITACIONES", {})
    assert not reglas()["producto"]


def test_huella(monkeypatch):
    antes = huella()
    monkeypatch.setattr(t, "OBSERVACIONES", [])
    assert huella() != antes
