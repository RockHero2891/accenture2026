"""Adaptador entre la API HTTP y el servicio RAG del Gate 2."""

from servicio import config

from dotenv import load_dotenv

load_dotenv()


def pregunta_sin_respaldo(pregunta: str) -> bool:
    """Las fechas de conciertos aún no están publicadas en el corpus."""
    from servicio.seguridad import normalizar

    texto = normalizar(pregunta)
    return any(x in texto for x in ("proximo concierto", "proxima fecha", "proximo show", "cuando tocan"))


def responder(pregunta: str) -> tuple[str, list[str]]:
    """Invoca el RAG solo al recibir una consulta, no al importar la API."""
    from servicio_rag import responder as responder_rag

    if config.simulacion_activa():
        resultado = responder_rag(pregunta, simulado=True)
    else:
        resultado = responder_rag(pregunta)
    return resultado["respuesta"], resultado["fuentes"]
