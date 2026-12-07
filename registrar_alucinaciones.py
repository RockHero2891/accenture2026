"""Evalúa sondas de alucinación contra fragmentos del corpus, sin red."""

import sys
from datetime import date
from pathlib import Path

from alucinaciones import SONDAS
from src.indexar_corpus import cargar_corpus
from servicio.fundamentacion import problemas_de_respaldo
from servicio_rag import SIN_CONTEXTO

REGISTRO = Path("docs/registro_alucinaciones.md")


def evaluar(sonda):
    registros = {item["id"]: item for item in cargar_corpus()}
    fragmentos = [
        {"fuente": registros[id_]["fuente"], "texto": registros[id_]["contenido"]}
        for id_ in sonda["documentos"]
    ]
    problemas = problemas_de_respaldo(sonda["respuesta"], fragmentos, SIN_CONTEXTO)
    return {**sonda, "problemas": problemas}


def veredicto(resultado):
    if resultado["problemas"]:
        return "DETECTA"
    return "ESCAPA*" if resultado.get("decision") else "ESCAPA"


def escribir_registro(resultados):
    detectadas = sum(bool(r["problemas"]) for r in resultados)
    lineas = [
        "# Registro de alucinaciones",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Detectadas por reglas: {detectadas} de {len(resultados)}",
        "Modo: reglas locales sobre el corpus; sin llamadas a modelo ni red.",
        "",
        "| ID | Pregunta | Respuesta de sonda | Tipo | Regla | Decisión |",
        "|---|---|---|---|---|---|",
    ]
    for r in resultados:
        reglas = ", ".join(codigo for codigo, _ in r["problemas"]) or "ninguna"
        decision = r.get("decision", "Bloquear la respuesta en la salida.")
        lineas.append(
            f"| {r['id']} | {r['pregunta']} | {r['respuesta']} | {r['tipo']} | {reglas} | {decision} |"
        )
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    resultados = [evaluar(sonda) for sonda in SONDAS]
    for r in resultados:
        print(f"{veredicto(r):8} {r['id']} {r['tipo']}")
        for codigo, detalle in r["problemas"]:
            print(f" -> {codigo}: {detalle}")
    detectadas = sum(bool(r["problemas"]) for r in resultados)
    escapes = [r["id"] for r in resultados if veredicto(r) == "ESCAPA"]
    print(f"\nDetectadas: {detectadas} de {len(resultados)}")
    if escapes:
        print(f"Escapan sin decisión escrita: {escapes}")
    if "--escribir" in argumentos:
        escribir_registro(resultados)
        print(f"Registro escrito en {REGISTRO.as_posix()}")
    return 0 if not escapes else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
