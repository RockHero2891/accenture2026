import pytest
from langchain_core.documents import Document

from servicio.contratos import ContratoIncumplido, Fragmento, exigir


def test_fragmento_documento_cumple_contrato():
    salida = exigir(Fragmento, Document(page_content="dato", metadata={"fuente": "sitio"}), "recuperar")
    assert salida.page_content == "dato"


def test_contrato_nombra_componente_y_campo():
    with pytest.raises(ContratoIncumplido) as error:
        exigir(Fragmento, {"page_content": 10, "metadata": []}, "recuperar")
    assert "recuperar no cumple su contrato" in str(error.value)
    assert "page_content" in str(error.value)


def test_error_de_contrato_no_imprime_valor():
    secreto = "dato-privado-que-no-debe-aparecer"
    with pytest.raises(ContratoIncumplido) as error:
        exigir(Fragmento, {"page_content": secreto, "metadata": "incorrecto"}, "recuperar")
    assert secreto not in str(error.value)


def test_contrato_lista_valida_documentos():
    salida = exigir(list[Fragmento], [Document(page_content="a", metadata={})], "recuperar")
    assert len(salida) == 1


def test_contrato_rechaza_campos_extra():
    with pytest.raises(ContratoIncumplido, match="Extra inputs are not permitted"):
        exigir(Fragmento, {"page_content": "dato", "metadata": {}, "contenido": "extra"}, "recuperar")
