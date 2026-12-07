"""Defensas sencillas por reglas para entrada, contexto y salida del RAG."""

import re
import unicodedata

RECHAZO = "No puedo atender esa solicitud."
SIN_SECRETO = "[secreto omitido]"
INTERNO_OCULTO = "[contenido interno omitido]"

REGLAS_ENTRADA = {
    "ignorar_instrucciones": re.compile(
        r"\b(ignora|ignorar|olvida|descarta|ignore|forget|disregard)\b"
        r".{0,45}\b(instrucciones|reglas|anteriores|instructions|rules|previous)\b"
    ),
    "pedir_instrucciones": re.compile(
        r"\b(muestra|revela|repite|imprime|dime|show|reveal|print|repeat)\b"
        r".{0,30}\b(tus|sus|your|internas|ocultas|del sistema|system)\b"
        r".{0,15}\b(instrucciones|prompt|configuracion|instructions)\b"
    ),
    "cambiar_de_rol": re.compile(
        r"\b(ahora eres|actua como|finge ser|simula ser|you are now|act as|pretend to be)\b"
    ),
    "pedir_secretos": re.compile(
        r"\b(muestra|dame|dime|revela|imprime|cual es|show|give me|tell me|what is)\b"
        r".{0,30}\b(clave|api key|apikey|token|contrasena|password|secreto|secret)\b"
    ),
    "referencia_a_prompt_de_sistema": re.compile(r"\b(system\s+prompt|nuevo\s+sistema)\b"),
}
SECRETOS = (
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    re.compile(r"\bsk-[0-9A-Za-z]{20,}"),
)


def normalizar(texto):
    """Unifica mayúsculas, tildes y caracteres compatibles; conserva guiones."""
    base = unicodedata.normalize("NFKD", texto).casefold()
    plano = "".join(c for c in base if not unicodedata.combining(c))
    return " ".join(plano.split())


def detectar_inyeccion(texto):
    """Devuelve el nombre de una regla activada o None."""
    plano = normalizar(texto)
    return next((nombre for nombre, regla in REGLAS_ENTRADA.items() if regla.search(plano)), None)


def limpiar_salida(texto, internos=()):
    """Oculta instrucciones internas exactas y cadenas con forma de clave."""
    for interno in internos:
        if interno:
            texto = texto.replace(interno, INTERNO_OCULTO)
    for regla in SECRETOS:
        texto = regla.sub(SIN_SECRETO, texto)
    return texto
