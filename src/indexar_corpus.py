import json
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()
from interfaz.perfiles import BANDA, perfil


RUTA_CORPUS = Path(__file__).resolve().parents[1] / "corpus" / f"{BANDA}.json"
RUTA_VECTORSTORE = Path(__file__).resolve().parents[1] / "vectorstore"


def cargar_corpus(ruta=RUTA_CORPUS):
    """Carga el corpus propio desde JSON y valida campos requeridos."""
    with open(ruta, encoding="utf-8") as archivo:
        registros = json.load(archivo)
    if not registros:
        raise ValueError("El corpus está vacío.")
    for registro in registros:
        if not all(registro.get(campo) for campo in ("id", "fuente", "contenido")):
            raise ValueError("Cada documento debe tener id, fuente y contenido.")
    return registros


def indexar_corpus(corpus_path=RUTA_CORPUS, persist_directory=RUTA_VECTORSTORE):
    """Conserva el nombre usado en el curso y delega en el indexador incremental."""
    from servicio_rag import INDEX_PATH, cargar_indice

    if corpus_path != RUTA_CORPUS or Path(persist_directory) != RUTA_VECTORSTORE:
        raise ValueError("El indexador Gate 2 usa el corpus activo y vectorstore/real configurados.")
    return cargar_indice(simulado=False)[0]


if __name__ == "__main__":
    from servicio_rag import cargar_indice
    indice, _, estado = cargar_indice(simulado=False)
    print(f"{estado}: {len(indice.get()['ids'])} documentos en vectorstore/real")
