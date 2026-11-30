"""Modelos de entrada y salida documentados para la API."""

from pydantic import BaseModel, Field


class Consulta(BaseModel):
    pregunta: str = Field(
        description="Pregunta en lenguaje natural sobre Bototum y el EP El Bosque.",
        examples=["¿Qué canciones forman parte del EP El Bosque?"],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(description="Respuesta generada por el servicio RAG.")
    fuentes: list[str] = Field(
        description="Fuentes recuperadas que respaldan la respuesta; vacía si no hay."
    )
