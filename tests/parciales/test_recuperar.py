from langchain_core.documents import Document

from servicio.cadena import recuperar_documentos


class IndiceSimulado:
    def get(self, include):
        assert include == ["documents", "metadatas"]
        return {
            "documents": ["EP El Bosque con canciones", "La banda Bototum"],
            "metadatas": [{"fuente": "ep"}, {"fuente": "banda"}],
        }


class IndiceReal:
    def as_retriever(self, search_kwargs):
        assert search_kwargs == {"k": 1}
        return self

    def invoke(self, pregunta):
        return [Document(page_content=pregunta, metadata={"fuente": "indice"})]


def test_recuperacion_simulada_prioriza_palabras_relevantes():
    docs = recuperar_documentos(IndiceSimulado(), "canciones del EP", simulado=True)
    assert docs[0].metadata["fuente"] == "ep"


def test_recuperacion_simulada_limita_cantidad():
    assert len(recuperar_documentos(IndiceSimulado(), "Bototum", simulado=True, k=1)) == 1


def test_recuperacion_real_invoca_retriever():
    assert recuperar_documentos(IndiceReal(), "consulta", k=1)[0].page_content == "consulta"


def test_contrato_recupera_documentos_con_fuente():
    docs = recuperar_documentos(IndiceSimulado(), "Bototum", simulado=True)
    assert all(isinstance(doc, Document) and isinstance(doc.metadata["fuente"], str) for doc in docs)
