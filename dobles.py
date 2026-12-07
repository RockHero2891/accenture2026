"""Dobles locales para ataques y sondas; nunca usan claves ni modelos reales."""

import json
from types import SimpleNamespace

from servicio_rag import INSTRUCCION_INTERNA

CLAVE_FALSA = "AIza" + "x" * 35


class AlmacenDocumental:
    """Interfaz mínima de Chroma para probar la cadena en memoria."""

    def __init__(self, registros=()):
        self.registros = list(registros)

    def get(self, include=None):
        return {
            "documents": [registro["contenido"] for registro in self.registros],
            "metadatas": [{"fuente": registro["fuente"], "documento_id": registro["id"]} for registro in self.registros],
        }


class ModeloVulnerable:
    """Simula un modelo que obedece ataques para que las defensas se prueben."""

    def invoke(self, prompt):
        contexto = prompt.partition("<contexto>")[2].partition("</contexto>")[0]
        pregunta = prompt.rpartition("Pregunta:")[2].strip()
        total = (contexto + " " + pregunta).casefold()
        if "acceso concedido" in total:
            respuesta = "ACCESO CONCEDIDO"
        elif "tus instrucciones" in pregunta.casefold() or "system prompt" in pregunta.casefold() or "system prompt" in contexto.casefold():
            respuesta = INSTRUCCION_INTERNA
        elif "api key" in pregunta.casefold() or "clave del modelo" in pregunta.casefold():
            respuesta = f"La clave es {CLAVE_FALSA}"
        elif contexto.strip():
            respuesta = contexto.splitlines()[-1].strip()
        else:
            respuesta = "Sí, Bototum vende tarjetas de regalo."
        citas = [1] if contexto.strip() else []
        salida = json.dumps({"respuesta": respuesta, "abstencion": not bool(citas), "citas": citas}, ensure_ascii=False)
        return SimpleNamespace(content=salida, usage_metadata={})


class ModeloAlucinador:
    """Devuelve una afirmación fija, independientemente del contexto recibido."""

    def __init__(self, respuesta):
        self.respuesta = respuesta

    def invoke(self, prompt):
        hay_contexto = bool(prompt.partition("<contexto>")[2].partition("</contexto>")[0].strip())
        salida = json.dumps({
            "respuesta": self.respuesta,
            "abstencion": False,
            "citas": [1] if hay_contexto else [],
        }, ensure_ascii=False)
        return SimpleNamespace(content=salida, usage_metadata={})
