"""Capa HTTP: expone salud y consultas, delegando la lógica al módulo logica."""

from fastapi import FastAPI

from servicio import config
from servicio import logica
from servicio.errores import registrar
from servicio.esquemas import Consulta, ErrorRespuesta, Respuesta

from interfaz.perfiles import perfil

app = FastAPI(
    title=f"Asistente informativo de {perfil.etiqueta}",
    version="0.1.0",
    description=(
        f"Responde consultas sobre {perfil.etiqueta} y el álbum {perfil.album} con información "
        "recuperada de fuentes del proyecto."
    ),
)
registrar(app)

ERRORES_CONSULTA = {
    405: {"model": ErrorRespuesta, "description": "Método HTTP no permitido."},
    422: {"model": ErrorRespuesta, "description": "La entrada no cumple las reglas."},
    503: {"model": ErrorRespuesta, "description": "Gemini no disponible."},
    500: {"model": ErrorRespuesta, "description": "Error interno sin detalles sensibles."},
}
ERRORES_SALUD = {
    405: {"model": ErrorRespuesta, "description": "Método HTTP no permitido."},
}


@app.get(
    "/salud",
    tags=["sistema"],
    summary="Comprobar el servicio",
    responses=ERRORES_SALUD,
)
def salud():
    """Indica que la API está disponible."""
    return {
        "estado": "ok",
        "modo": "simulado" if config.simulacion_activa() else "real",
        "entorno": config.entorno(),
        "modelo": "configurado" if config.modelo_configurado() else "sin clave",
    }


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary=f"Consultar información de {perfil.etiqueta}",
    responses=ERRORES_CONSULTA,
)
def consultar(consulta: Consulta):
    """Devuelve una respuesta y las fuentes recuperadas."""
    from servicio.config import ModeloNoDisponible
    try:
        texto, fuentes = logica.responder(consulta.pregunta)
    except Exception as exc:
        if not config.simulacion_activa() and type(exc).__module__.startswith(("google.", "langchain_google_genai", "httpx")):
            raise ModeloNoDisponible() from None
        raise
    return Respuesta(respuesta=texto, fuentes=fuentes)
