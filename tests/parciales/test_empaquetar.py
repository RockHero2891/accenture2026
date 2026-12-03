from langchain_core.documents import Document

from servicio.cadena import empaquetar_respuesta


def docs():
    return [
        Document(page_content="a", metadata={"fuente": "web oficial"}),
        Document(page_content="b", metadata={"fuente": "web oficial"}),
    ]


def test_empaqueta_cita_y_fuente():
    texto, fuentes, citas, abstencion = empaquetar_respuesta("respuesta", False, [1], docs(), "sin contexto")
    assert "Fuentes:" in texto and fuentes == ["web oficial"] and citas[0]["indice"] == 1 and not abstencion


def test_no_repite_fuente_en_varias_citas():
    _, fuentes, citas, _ = empaquetar_respuesta("respuesta", False, [1, 2], docs(), "sin contexto")
    assert len(citas) == 2 and fuentes == ["web oficial"]


def test_sin_cita_abstiene_y_no_inventa_fuentes():
    texto, fuentes, citas, abstencion = empaquetar_respuesta("respuesta", False, [], docs(), "sin contexto")
    assert texto == "sin contexto" and fuentes == citas == [] and abstencion


def test_contrato_devuelve_texto_fuentes_citas_y_estado():
    salida = empaquetar_respuesta("respuesta", True, [], docs(), "sin contexto")
    assert isinstance(salida[0], str) and isinstance(salida[1], list) and isinstance(salida[2], list) and isinstance(salida[3], bool)
