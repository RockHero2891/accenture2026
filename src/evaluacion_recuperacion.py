"""Precisión y exhaustividad de recuperación sobre el corpus Bototum propio."""

from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from servicio_rag import COLLECTION, EMBEDDING_MODEL, INDEX_PATH

load_dotenv()

K = 1
CASOS = [
    {"pregunta": "¿Qué canciones forman parte de El Bosque?", "relevantes": {"ep_el_bosque"}},
    {"pregunta": "¿Qué especie inspira Pehuén?", "relevantes": {"cancion_pehuen"}},
    {"pregunta": "¿Quiénes integran Bototum?", "relevantes": {"bototum_banda"}},
    {"pregunta": "¿Qué publicó Supersonic Press sobre el EP?", "relevantes": {"prensa_supersonic"}},
    {"pregunta": "¿Qué especie inspira la canción Lenga?", "relevantes": {"cancion_lenga"}},
]


def precision_at_k(ids, relevantes):
    return sum(item in relevantes for item in ids) / len(ids) if ids else 0.0


def recall_at_k(ids, relevantes):
    return sum(item in relevantes for item in ids) / len(relevantes) if relevantes else 0.0


def evaluar(retriever, casos=CASOS, k=K):
    resultados = []
    for caso in casos:
        documentos = retriever.invoke(caso["pregunta"])[:k]
        ids = [doc.metadata.get("documento_id") for doc in documentos]
        resultados.append({
            "pregunta": caso["pregunta"],
            "ids_recuperados": ids,
            "ids_relevantes": sorted(caso["relevantes"]),
            "precision_at_k": precision_at_k(ids, caso["relevantes"]),
            "recall_at_k": recall_at_k(ids, caso["relevantes"]),
        })
    return resultados


def main():
    indice = INDEX_PATH / "real"
    if not indice.exists():
        raise RuntimeError("Falta el índice real. Ejecuta python -m src.indexar_corpus primero.")
    vectorstore = Chroma(
        collection_name=COLLECTION,
        persist_directory=str(indice),
        embedding_function=GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL),
    )
    resultados = evaluar(vectorstore.as_retriever(search_kwargs={"k": K}))
    precision = sum(r["precision_at_k"] for r in resultados) / len(resultados)
    recall = sum(r["recall_at_k"] for r in resultados) / len(resultados)
    salida = [
        f"Fecha: {date.today()}",
        "Corpus: corpus/bototum.json",
        f"Configuración: k={K}",
        "Nota: métricas sobre cinco consultas diseñadas; muestra pequeña.",
        "",
    ]
    for r in resultados:
        salida.append(
            f"P@{K}={r['precision_at_k']:.2f} R@{K}={r['recall_at_k']:.2f} "
            f"recuperados={r['ids_recuperados']} pregunta={r['pregunta']}"
        )
    salida.append(f"Promedio -> precision@{K}: {precision:.3f}; recall@{K}: {recall:.3f}")
    texto = "\n".join(salida)
    print(texto)
    ruta = Path(__file__).resolve().parents[1] / "resultados_evaluacion.txt"
    ruta.write_text(texto + "\n", encoding="utf-8")
    print(f"\nGuardado en {ruta.name}")


if __name__ == "__main__":
    main()
