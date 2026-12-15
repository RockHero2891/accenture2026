"""Lectura pequeña y segura de la configuración del servicio."""

import os


class ConfiguracionIncompleta(RuntimeError):
    """La aplicación no tiene una variable necesaria para el modo solicitado."""


class ModeloNoDisponible(RuntimeError):
    """No hay un generador disponible para esta consulta."""


def modelos(principal):
    otros = os.getenv("GEMINI_RESPALDOS", "gemini-3.8-flash,gemini-3.5-flash-lite")
    return list(dict.fromkeys(x.strip() for x in [principal, *otros.split(",")] if x.strip()))


def entorno() -> str:
    return os.getenv("ENTORNO", "desarrollo")


def modelo_configurado() -> bool:
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def clave_modelo() -> str:
    clave = os.getenv("GEMINI_API_KEY", "").strip()
    if not clave:
        raise ConfiguracionIncompleta("Falta GEMINI_API_KEY para usar Gemini.")
    return clave


def simulacion_activa() -> bool:
    return os.getenv("BOTOTUM_MODO_SIMULADO", "0").lower() in {"1", "true", "si", "sí"}
