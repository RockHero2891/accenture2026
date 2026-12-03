"""Ejecuta la cadena RAG simulada paso a paso y muestra la forma de cada salida."""

import json
import sys

from servicio import cadena
from servicio.contratos import Fragmento, exigir
from servicio_rag import SIN_CONTEXTO, _crear_modelo, cargar_indice, filtrar_documentos_sospechosos
from src.recuperacion import PROMPT_TEMPLATE


def forma(valor):
    if isinstance(valor, list):
        if valor and isinstance(valor[0], Fragmento):
            return f"lista de {len(valor)} fragmento(s), contrato válido"
        return f"lista de {len(valor)} elemento(s)"
    if isinstance(valor, str):
        return f"texto de {len(valor)} caracteres"
    return type(valor).__name__


def paso(nombre, funcion, *args):
    try:
        resultado = funcion(*args)
    except Exception as error:
        print(f"FALLA {nombre} -> {type(error).__name__}: {error}")
        raise SystemExit(1) from None
    print(f"ok {nombre} -> {forma(resultado)}")
    return resultado


def main(pregunta):
    indice, _, estado = paso("cargar índice local simulado", cargar_indice, True)
    print(f"ok índice -> {estado}")
    documentos = paso("recuperar", cadena.recuperar_documentos, indice, pregunta, True)
    exigir(list[Fragmento], documentos, "recuperar")
    seguros, _ = paso("filtrar", filtrar_documentos_sospechosos, documentos)
    contexto = paso("construir contexto", cadena.construir_contexto, seguros)
    prompt = paso("construir prompt", cadena.construir_prompt, contexto, pregunta, PROMPT_TEMPLATE)
    simulado = json.dumps({"respuesta": "Respuesta demostrativa basada en el contexto recuperado.", "abstencion": False, "citas": [1]}, ensure_ascii=False)
    modelo = paso("crear modelo simulado", _crear_modelo, True, simulado)
    contenido = paso("generar respuesta simulada", modelo.invoke, prompt)
    respuesta, abstencion, citas = paso("interpretar salida", cadena.interpretar_salida, contenido, len(seguros))
    paso("empaquetar", cadena.empaquetar_respuesta, respuesta, abstencion, citas, seguros, SIN_CONTEXTO)


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "¿Qué canciones forman parte del EP El Bosque?")
