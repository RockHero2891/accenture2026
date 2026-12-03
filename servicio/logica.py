"""Adaptador entre la API HTTP y el servicio RAG del Gate 2."""

import json
from servicio import config

from dotenv import load_dotenv

load_dotenv()


def pregunta_sin_respaldo(pregunta: str) -> bool:
    """Reconoce preguntas sobre fechas de formación que el corpus no cubre."""
    normalizada = pregunta.casefold()
    verbos = (
        "formó", "formo", "nació", "nacio", "fundó", "fundo",
        "comenzó", "comenzo", "partió", "partio",
    )
    return "año" in normalizada and any(verbo in normalizada for verbo in verbos)


def responder(pregunta: str) -> tuple[str, list[str]]:
    """Invoca el RAG solo al recibir una consulta, no al importar la API."""
    from servicio_rag import responder as responder_rag

    if config.simulacion_activa():
        sin_respaldo = pregunta_sin_respaldo(pregunta)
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
