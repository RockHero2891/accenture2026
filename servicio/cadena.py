"""Funciones puras para conectar recuperación, generación y respuesta."""

import json
import re


def recuperar_documentos(vectorstore, pregunta, simulado=False, k=1):
    """Devuelve documentos ordenados por relevancia del índice recibido."""
    if not simulado:
        return vectorstore.as_retriever(search_kwargs={"k": k}).invoke(pregunta.strip())

    todos = vectorstore.get(include=["documents", "metadatas"])
    palabras = {
        palabra for palabra in re.findall(r"[\wáéíóúñ]+", pregunta.casefold())
        if len(palabra) > 2
    }
    candidatos = [
        (sum(palabra in texto.casefold() for palabra in palabras), texto, metadata)
        for texto, metadata in zip(todos["documents"], todos["metadatas"])
    ]
    candidatos.sort(key=lambda item: item[0], reverse=True)
    from langchain_core.documents import Document

    return [Document(page_content=texto, metadata=metadata) for _, texto, metadata in candidatos[:k]]


def construir_contexto(documentos):
    """Numera documentos y muestra la fuente junto a cada fragmento."""
    return "\n\n".join(
        f"[{indice}] Fuente: {documento.metadata.get('fuente', 'fuente sin identificar')}\n{documento.page_content}"
        for indice, documento in enumerate(documentos, start=1)
    )


def construir_prompt(contexto, pregunta, plantilla):
    """Rellena el contrato de prompt con el contexto y la consulta."""
    return plantilla.format(contexto=contexto, pregunta=pregunta)


def interpretar_salida(contenido, cantidad_documentos):
    """Valida el JSON del modelo y limita las citas al contexto disponible."""
    if isinstance(contenido, list):
        contenido = "".join(
            bloque.get("text", "")
            for bloque in contenido
            if isinstance(bloque, dict) and bloque.get("type") == "text"
        )
    try:
        salida = json.loads(contenido)
        texto = salida["respuesta"].strip()
        abstencion = bool(salida.get("abstencion", False))
        indices = salida.get("citas", [])
    except (TypeError, json.JSONDecodeError, KeyError, AttributeError):
        raise RuntimeError("El modelo no devolvió el JSON requerido por el esquema del servicio.") from None
    if not texto:
        raise RuntimeError("El modelo devolvió una respuesta vacía.")
    if not isinstance(indices, list) or any(not isinstance(indice, int) for indice in indices):
        raise RuntimeError("Gemini devolvió índices de cita inválidos.")
    indices = sorted({indice for indice in indices if 1 <= indice <= cantidad_documentos})
    return texto, abstencion, indices


def empaquetar_respuesta(texto, abstencion, indices, documentos, sin_contexto):
    """Añade fuentes únicas y citas; una respuesta sin cita se abstiene."""
    if not abstencion and not indices:
        abstencion = True
        texto = sin_contexto
    if abstencion:
        return texto, [], [], True

    citas = [
        {
            "indice": indice,
            "fuente": documentos[indice - 1].metadata.get("fuente", "fuente sin identificar"),
        }
        for indice in indices
    ]
    fuentes = list(dict.fromkeys(cita["fuente"] for cita in citas))
    texto = f"{texto}\nFuentes: " + " ".join(
        f"[{cita['indice']}] {cita['fuente']}" for cita in citas
    )
    return texto, fuentes, citas, False
