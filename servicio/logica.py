"""Adaptador entre la API HTTP y el servicio RAG del Gate 2."""

import json
import os

from dotenv import load_dotenv

load_dotenv()


def responder(pregunta: str) -> tuple[str, list[str]]:
    """Invoca el RAG solo al recibir una consulta, no al importar la API."""
    from servicio_rag import responder as responder_rag

    if os.getenv("BOTOTUM_MODO_SIMULADO", "0").lower() in {"1", "true", "si", "sí"}:
        pregunta_normalizada = pregunta.casefold()
        sin_respaldo = "año" in pregunta_normalizada and "formó" in pregunta_normalizada
        salida = {
            "respuesta": (
                "No hay información verificada para responder."
                if sin_respaldo
                else "Respuesta demostrativa basada en el contexto recuperado."
            ),
            "abstencion": sin_respaldo,
            "citas": [] if sin_respaldo else [1],
        }
        resultado = responder_rag(
            pregunta,
            simulado=True,
            respuesta_simulada=json.dumps(salida, ensure_ascii=False),
        )
    else:
        resultado = responder_rag(pregunta)
    return resultado["respuesta"], resultado["fuentes"]
