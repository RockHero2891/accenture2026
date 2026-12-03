from langchain_core.documents import Document

from servicio.cadena import construir_contexto, construir_prompt


def test_contexto_muestra_fuente_y_contenido():
    texto = construir_contexto([Document(page_content="Seis canciones", metadata={"fuente": "ep"})])
    assert "[1] Fuente: ep" in texto and "Seis canciones" in texto


def test_contexto_vacio_es_texto_vacio():
    assert construir_contexto([]) == ""


def test_prompt_incluye_pregunta_y_contexto():
    prompt = construir_prompt("Contexto Bototum", "¿Quiénes son?", "{contexto}\n{pregunta}")
    assert prompt == "Contexto Bototum\n¿Quiénes son?"


def test_contrato_prompt_devuelve_texto():
    assert isinstance(construir_prompt("c", "p", "{contexto} {pregunta}"), str)
