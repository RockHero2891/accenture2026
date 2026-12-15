"""Manejadores HTTP con formato común y sin repetir entradas inválidas."""

import logging

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from servicio.contratos import ContratoIncumplido

logger = logging.getLogger("servicio")
CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}


def error(estado: int, codigo: str, mensaje: str, **extra):
    contenido = {"codigo": codigo, "mensaje": mensaje, **extra}
    return JSONResponse(status_code=estado, content=contenido)


async def entrada_invalida(request, exc: RequestValidationError):
    campos = []
    for detalle in exc.errors():
        partes = [parte for parte in detalle["loc"][1:] if isinstance(parte, str)]
        campos.append(
            {
                "campo": ".".join(partes) or "cuerpo",
                "problema": detalle["msg"],
            }
        )
    return error(
        422,
        "entrada_invalida",
        "La petición no cumple el formato esperado.",
        campos=campos,
    )


async def error_http(request, exc: StarletteHTTPException):
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    mensaje = str(exc.detail)
    if exc.status_code >= 500:
        return error(500, "error_interno", "Ocurrió un error inesperado.")
    return error(exc.status_code, codigo, mensaje)


async def error_interno(request, exc: Exception):
    detalle = str(exc) if isinstance(exc, ContratoIncumplido) else type(exc).__name__
    logger.error(
        "error interno en %s %s: %s",
        request.method,
        request.url.path,
        detalle,
    )
    return error(500, "error_interno", "Ocurrió un error inesperado.")


async def sin_modelo(request, exc):
    return error(503, "modelo_no_disponible", "Revisa la clave, la cuota y la conexión con Gemini.")


def registrar(app):
    from servicio.config import ConfiguracionIncompleta, ModeloNoDisponible
    app.add_exception_handler(ConfiguracionIncompleta, sin_modelo)
    app.add_exception_handler(ModeloNoDisponible, sin_modelo)
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(Exception, error_interno)
