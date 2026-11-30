"""Capa HTTP: expone salud y consultas, delegando la lógica al módulo logica."""

from fastapi import FastAPI

from servicio import logica
from servicio.esquemas import Consulta, Respuesta

app = FastAPI(
    title="Asistente informativo de Bototum",
    version="0.1.0",
    description=(
        "Responde consultas sobre Bototum y el EP El Bosque con información "
        "recuperada de fuentes del proyecto."
    ),
)


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    """Indica que la API está disponible."""
    return {"estado": "ok"}


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar información de Bototum",
)
def consultar(consulta: Consulta):
    """Devuelve una respuesta y las fuentes recuperadas."""
    texto, fuentes = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes)
