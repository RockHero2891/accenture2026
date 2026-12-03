import json

import pytest

from src.indexar_corpus import cargar_corpus


def test_carga_registros_validos(tmp_path):
    ruta = tmp_path / "corpus.json"
    ruta.write_text(json.dumps([{"id": "x", "fuente": "f", "contenido": "texto"}]), encoding="utf-8")
    assert cargar_corpus(ruta)[0]["id"] == "x"


def test_rechaza_corpus_vacio(tmp_path):
    ruta = tmp_path / "corpus.json"
    ruta.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="vacío"):
        cargar_corpus(ruta)


def test_rechaza_documento_sin_fuente(tmp_path):
    ruta = tmp_path / "corpus.json"
    ruta.write_text(json.dumps([{"id": "x", "contenido": "texto"}]), encoding="utf-8")
    with pytest.raises(ValueError, match="id, fuente y contenido"):
        cargar_corpus(ruta)


def test_contrato_cada_documento_tiene_id_fuente_y_contenido():
    registros = cargar_corpus()
    assert registros
    assert all({"id", "fuente", "contenido"} <= registro.keys() for registro in registros)
