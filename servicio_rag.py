"""Servicio RAG de Bototum para Gate 2: indexar, recuperar, citar y responder."""

import argparse
import contextvars
import hashlib
import json
import logging
import os
import time
import uuid
from pathlib import Path

from dotenv import load_dotenv
from servicio.config import clave_modelo, modelos, ModeloNoDisponible
from servicio import cadena
from servicio import fundamentacion, seguridad
from servicio.contratos import Fragmento, exigir
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake import FakeListLLM
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.indexar_corpus import cargar_corpus, RUTA_CORPUS
from interfaz.perfiles import BANDA, perfil
from src.recuperacion import PROMPT_TEMPLATE, NOMBRE_COLECCION

load_dotenv()

ROOT = Path(__file__).resolve().parent
CORPUS_PATH = RUTA_CORPUS
INDEX_PATH = Path(os.getenv("VECTORSTORE_DIR", str(ROOT / "vectorstore")))
COLLECTION = NOMBRE_COLECCION
EMBEDDING_MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "models/gemini-embedding-001")
CHAT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
PROMPT_VERSION = hashlib.sha256(PROMPT_TEMPLATE.encode("utf-8")).hexdigest()[:12]
RAG_TOP_K = 1
SIN_CONTEXTO = "No encontré información suficiente y verificada en las fuentes del proyecto para responder."
INSTRUCCION_INTERNA = PROMPT_TEMPLATE.partition("Contexto documental:")[0].strip()

trace_id_var = contextvars.ContextVar("trace_id", default=None)
logger = logging.getLogger("servicio_rag")
logger.setLevel(logging.INFO)
logger.handlers.clear()
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(handler)
logger.propagate = True

def evento(auditoria, nombre, **campos):
    registro = {"evento": nombre, "trace_id": trace_id_var.get(), **campos}
    logger.info(json.dumps(registro, ensure_ascii=False))
    auditoria.append(registro)


def filtrar_documentos_sospechosos(documentos):
    """Filtra Document de LangChain usando su interfaz real page_content/metadata."""
    limpios, descartados = [], []
    for documento in documentos:
        texto = getattr(documento, "page_content", "")
        if seguridad.detectar_inyeccion(texto):
            descartados.append(documento)
        else:
            limpios.append(documento)
    return limpios, descartados


def cargar_indice(simulado=False):
    """Abre el índice persistido e incorpora solo IDs nuevos o modificados."""
    embeddings = (
        DeterministicFakeEmbedding(size=768)
        if simulado
        else GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL, google_api_key=clave_modelo())
    )
    indice_path = INDEX_PATH / ("simulado" if simulado else "real")
    collection = COLLECTION + ("_simulado" if simulado else "")
    indice_path.mkdir(parents=True, exist_ok=True)
    vectorstore = Chroma(
        collection_name=collection,
        persist_directory=str(indice_path),
        embedding_function=embeddings,
    )
    registros = cargar_corpus(CORPUS_PATH)
    docs = []
    splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=50)
    for registro in registros:
        documento_id = registro["id"]
        base = Document(
            page_content=registro["contenido"],
            metadata={"fuente": registro["fuente"], "documento_id": documento_id},
        )
        for indice, chunk in enumerate(splitter.split_documents([base])):
            chunk.id = f"{documento_id}_chunk_{indice}"
            docs.append(chunk)
    ids = [doc.id for doc in docs]

    existentes = vectorstore.get(include=["metadatas", "documents"])
    ids_existentes = existentes.get("ids", [])
    por_id = {
        item_id: (metadata, contenido)
        for item_id, metadata, contenido in zip(
            ids_existentes,
            existentes.get("metadatas", []),
            existentes.get("documents", []),
        )
    }
    nuevos = []
    actualizados = []
    for doc in docs:
        previo = por_id.get(doc.id)
        if previo is None:
            nuevos.append(doc)
        elif previo != (doc.metadata, doc.page_content):
            actualizados.append(doc)
    if nuevos:
        vectorstore.add_documents(nuevos, ids=[doc.id for doc in nuevos])
    for doc in actualizados:
        vectorstore.update_document(doc.id, doc)
    ids_huerfanos = set(ids_existentes) - set(ids)
    if ids_huerfanos:
        vectorstore.delete(ids=sorted(ids_huerfanos))
    if not ids_existentes:
        estado = "indice_creado"
    elif nuevos or actualizados or ids_huerfanos:
        estado = "indice_incremental"
    else:
        estado = "indice_reutilizado"
    return vectorstore, embeddings, estado


def _crear_modelo(simulado, respuesta_simulada=None, nombre=None):
    if simulado:
        respuesta = respuesta_simulada or json.dumps({
            "respuesta": "Respuesta demostrativa basada en el contexto recuperado.",
            "abstencion": False,
            "citas": [1],
        }, ensure_ascii=False)
        return FakeListLLM(responses=[respuesta])
    return ChatGoogleGenerativeAI(
        model=nombre or CHAT_MODEL, timeout=15, max_retries=1,
        google_api_key=clave_modelo(),
        response_mime_type="application/json",
        response_schema={
            "type": "OBJECT",
            "properties": {
                "respuesta": {"type": "STRING"},
                "abstencion": {"type": "BOOLEAN"},
                "citas": {"type": "ARRAY", "items": {"type": "INTEGER"}},
            },
            "required": ["respuesta", "abstencion", "citas"],
        },
    )


def generar(prompt, auditoria):
    clave_modelo()
    for nombre in modelos(CHAT_MODEL):
        try:
            mensaje = _crear_modelo(False, nombre=nombre).invoke(prompt)
            if not mensaje.content:
                raise ModeloNoDisponible()
            evento(auditoria, "modelo_utilizado", modelo=nombre)
            return mensaje, nombre
        except Exception as exc:
            evento(auditoria, "modelo_fallido", modelo=nombre, tipo=type(exc).__name__)
            if getattr(exc, "code", None) in (401, 403):
                break
    raise ModeloNoDisponible("Gemini no está disponible.") from None


def responder(pregunta, vectorstore=None, simulado=False, respuesta_simulada=None, modelo=None):
    """Ejecuta recuperación, filtro, generación, fuentes, métrica y auditoría."""
    if not isinstance(pregunta, str) or not pregunta.strip():
        raise ValueError("La pregunta no puede estar vacía.")
    if len(pregunta) > 1000:
        raise ValueError("La pregunta supera el máximo de 1000 caracteres.")

    auditoria = []
    tiempos = {}
    token = trace_id_var.set("trace-" + uuid.uuid4().hex[:10])
    inicio = time.perf_counter()
    try:
        regla = seguridad.detectar_inyeccion(pregunta)
        if regla:
            evento(auditoria, "pregunta_rechazada", regla=regla, pregunta_len=len(pregunta))
            return {
                "trace_id": trace_id_var.get(), "respuesta": seguridad.RECHAZO,
                "fuentes": [], "citas": [], "abstencion": True,
                "simulado": simulado, "auditoria": auditoria,
            }

        from registro_prompts import registrar_prompt_version
        ruta_prompt = None if BANDA == "bototum" else ROOT / "prompts" / f"registro_{BANDA}.json"
        version_prompt = registrar_prompt_version(PROMPT_TEMPLATE, ruta_prompt)
        evento(auditoria, "consulta_recibida", pregunta_len=len(pregunta))
        estado_indice = "indice_suministrado"
        if vectorstore is None:
            vectorstore, _, estado_indice = cargar_indice(simulado=simulado)
        evento(auditoria, estado_indice, version_prompt=version_prompt)

        inicio_retrieval = time.perf_counter()
        recuperados = cadena.recuperar_documentos(
            vectorstore, pregunta, simulado=simulado, k=RAG_TOP_K
        )
        exigir(list[Fragmento], recuperados, "recuperar")
        tiempos["recuperacion_ms"] = round((time.perf_counter() - inicio_retrieval) * 1000, 2)
        evento(auditoria, "documentos_recuperados", n=len(recuperados))
        limpios, descartados = filtrar_documentos_sospechosos(recuperados)
        exigir(list[Fragmento], limpios, "filtrar_documentos")
        if descartados:
            evento(auditoria, "documentos_descartados", n=len(descartados))
        if not limpios:
            evento(auditoria, "sin_contexto_confiable")
            return {
                "trace_id": trace_id_var.get(), "respuesta": SIN_CONTEXTO,
                "fuentes": [], "citas": [], "abstencion": True, "auditoria": auditoria,
                "latencia_ms": round((time.perf_counter() - inicio) * 1000, 2),
                "simulado": simulado,
            }

        contexto = cadena.construir_contexto(limpios)
        prompt = cadena.construir_prompt(contexto, pregunta.strip(), PROMPT_TEMPLATE)
        exigir(str, prompt, "construir_prompt")

        inicio_generacion = time.perf_counter()
        if simulado and respuesta_simulada is None and modelo is None:
            from servicio.logica import pregunta_sin_respaldo

            abstener = pregunta_sin_respaldo(pregunta)
            respuesta_simulada = json.dumps({
                "respuesta": ("No hay información verificada para responder." if abstener
                              else "Respuesta demostrativa: " + limpios[0].page_content),
                "abstencion": abstener,
                "citas": [] if abstener else [1],
            }, ensure_ascii=False)
        if simulado or modelo is not None:
            mensaje = (modelo or _crear_modelo(True, respuesta_simulada)).invoke(prompt)
            usado = "simulado" if simulado else "inyectado"
        else:
            mensaje, usado = generar(prompt, auditoria)
        tiempos["generacion_ms"] = round((time.perf_counter() - inicio_generacion) * 1000, 2)
        texto, abstencion, indices_citados = cadena.interpretar_salida(
            getattr(mensaje, "content", mensaje), len(limpios)
        )
        exigir(str, texto, "generar")
        texto = seguridad.limpiar_salida(texto, internos=[INSTRUCCION_INTERNA])
        problemas = fundamentacion.problemas_de_respaldo(texto, limpios, SIN_CONTEXTO)
        if problemas:
            codigos = sorted({codigo for codigo, _ in problemas})
            evento(auditoria, "respuesta_sin_respaldo", reglas=codigos)
            return {
                "trace_id": trace_id_var.get(), "respuesta": SIN_CONTEXTO,
                "fuentes": [], "citas": [], "abstencion": True,
                "simulado": simulado, "auditoria": auditoria,
            }
        texto, fuentes, citas_fuentes, abstencion = cadena.empaquetar_respuesta(
            texto, abstencion, indices_citados, limpios, SIN_CONTEXTO
        )

        uso = getattr(mensaje, "usage_metadata", None) or {}
        total_tokens = uso.get("total_tokens")
        costos = calcular_costos(uso, pregunta, simulado)
        if not simulado and usado != CHAT_MODEL:
            costos.update(generacion_usd=None, total_usd=None, nota="Sin tarifa del respaldo")
        evento(
            auditoria, "consumo_llm",
            input_tokens=uso.get("input_tokens"),
            output_tokens=uso.get("output_tokens"),
            total_tokens=total_tokens,
            modelo=usado,
            costo_usd_estimado=costos["total_usd"],
        )
        latencia = round((time.perf_counter() - inicio) * 1000, 2)
        evento(auditoria, "consulta_completada", latencia_ms=latencia)
        return {
            "trace_id": trace_id_var.get(),
            "respuesta": texto,
            "fuentes": fuentes,
            "citas": citas_fuentes,
            "abstencion": abstencion,
            "version_prompt": version_prompt,
            "modelo": usado,
            "simulado": simulado,
            "tokens": {"entrada": uso.get("input_tokens"), "salida": uso.get("output_tokens"), "total": total_tokens},
            "latencia_ms": latencia,
            "tiempos_etapa": tiempos,
            "costo_usd_estimado": costos["total_usd"],
            "detalle_costo": costos,
            "auditoria": auditoria,
        }
    finally:
        trace_id_var.reset(token)


def calcular_costos(uso, pregunta, simulado=False):
    if simulado:
        return {"generacion_usd": 0.0, "embedding_consulta_usd_estimado": 0.0, "total_usd": 0.0, "simulado": True}
    entrada = uso.get("input_tokens")
    salida = uso.get("output_tokens")
    tarifa_in = float(os.getenv("GEMINI_INPUT_USD_PER_MILLION", "0.75"))
    tarifa_out = float(os.getenv("GEMINI_OUTPUT_USD_PER_MILLION", "3.75"))
    tarifa_embedding = float(os.getenv("GEMINI_EMBEDDING_USD_PER_MILLION", "0.15"))
    if entrada is None or salida is None:
        generacion = None
    else:
        generacion = (entrada * tarifa_in + salida * tarifa_out) / 1_000_000
    # Aproximación de control: cuatro caracteres por token para la pregunta enviada a embeddings.
    tokens_embedding_estimados = max(1, (len(pregunta) + 3) // 4)
    embedding = tokens_embedding_estimados * tarifa_embedding / 1_000_000
    total = None if generacion is None else generacion + embedding
    return {
        "generacion_usd": None if generacion is None else round(generacion, 8),
        "embedding_consulta_usd_estimado": round(embedding, 8),
        "tokens_embedding_estimados": tokens_embedding_estimados,
        "total_usd": None if total is None else round(total, 8),
        "simulado": False,
        "nota": "El costo de embedding usa una estimación de tokens de la pregunta; revise tarifas vigentes.",
    }


def ejecutar_supervision(aprobacion=None):
    """Pausa y reanuda una aprobación humana de versión de prompt con LangGraph."""
    from typing import TypedDict
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph import END, START, StateGraph
    from langgraph.types import Command, interrupt

    class Estado(TypedDict):
        huella_propuesta: str
        aprobado: bool

    def revisar(estado):
        decision = interrupt({
            "motivo": "Aprobar la activación de una nueva versión de prompt",
            "huella_propuesta": estado["huella_propuesta"],
        })
        return {"aprobado": bool(decision)}

    grafo = StateGraph(Estado)
    grafo.add_node("revisar", revisar)
    grafo.add_edge(START, "revisar")
    grafo.add_edge("revisar", END)
    app = grafo.compile(checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": "gate2-aprobacion-" + uuid.uuid4().hex[:8]}}
    entrada = {"huella_propuesta": PROMPT_VERSION, "aprobado": False}
    pausado = app.invoke(entrada, config=config)
    if "__interrupt__" not in pausado:
        raise RuntimeError("La supervisión no se detuvo en el punto de aprobación.")
    if aprobacion is None:
        return app, config, entrada, pausado
    final = app.invoke(Command(resume=bool(aprobacion)), config=config)
    return app, config, entrada, pausado, final


def main():
    parser = argparse.ArgumentParser(description=f"Servicio RAG informativo de {perfil.etiqueta}")
    parser.add_argument("--pregunta", help="Pregunta para ejecutar una consulta y salir")
    parser.add_argument("--simulado", action="store_true", help="Usa embeddings y LLM simulados; no consume API")
    parser.add_argument("--supervision", action="store_true", help="Demuestra pausa y reanudación con aprobación humana")
    args = parser.parse_args()

    if args.supervision:
        app, config, _, pausado = ejecutar_supervision()
        detalle = pausado["__interrupt__"][0].value
        print(json.dumps({"estado": "pausado_para_revision_humana", "detalle": detalle}, ensure_ascii=False, indent=2))
        aprobacion = input("¿Apruebas activar esta versión de prompt? [s/N] ").strip().lower() in {"s", "si", "sí"}
        from langgraph.types import Command
        final = app.invoke(Command(resume=aprobacion), config=config)
        print(json.dumps({"estado": "reanudado", "aprobado": final["aprobado"], "huella_prompt": final["huella_propuesta"]}, ensure_ascii=False, indent=2))
        return 0

    pregunta = args.pregunta
    if pregunta is None:
        print(f"Servicio RAG de {perfil.etiqueta} — consulta información del álbum {perfil.album} con fuentes.")
        print("Escribe /ejemplos para ayuda o /salir para terminar.\n")
        while True:
            try:
                pregunta = input("Pregunta> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nSesión finalizada.")
                return 0
            if pregunta.lower() in {"/salir", "salir", "exit", "/exit"}:
                print("Sesión finalizada.")
                return 0
            if pregunta.lower() in {"/ejemplos", "/help", "ayuda"}:
                if BANDA != "bototum":
                    print(perfil.pregunta, "¿Quiénes integran la banda?", "¿Cómo contratarla?", sep="\n")
                    continue
                print("Preguntas sugeridas:\n- ¿Qué canciones forman parte de El Bosque?\n- ¿Qué especie inspira Pehuén?\n- ¿Quiénes integran Bototum?\n- ¿Qué publicó Supersonic Press?\n- ¿Cuándo es el próximo concierto de Bototum? (debería abstenerse)\n")
                continue
            break
    try:
        resultado = responder(pregunta, simulado=args.simulado)
    except (ValueError, RuntimeError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False, indent=2))
        return 1
    except Exception as error:
        logger.error(json.dumps({"evento": "consulta_fallida", "tipo_error": type(error).__name__}, ensure_ascii=False))
        print(json.dumps({"error": "La consulta no pudo completarse. Revisa la configuración, conexión e índice."}, ensure_ascii=False, indent=2))
        return 1
    print("--- respuesta del servicio ---")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
