"""Adaptador entre la API HTTP y el servicio RAG del Gate 2."""


def responder(pregunta: str) -> tuple[str, list[str]]:
    """Invoca el RAG solo al recibir una consulta, no al importar la API."""
    from servicio_rag import responder as responder_rag

    resultado = responder_rag(pregunta)
    return resultado["respuesta"], resultado["fuentes"]
