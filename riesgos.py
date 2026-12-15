"""Matriz de riesgos Bototum con mitigaciones, evidencia y riesgo residual."""

import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")


def puntaje(probabilidad, impacto):
    return probabilidad * impacto


def categoria(valor):
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


RIESGOS = [
    {
        "id": "R-01", "riesgo": "Inyección de instrucciones en la pregunta",
        "probabilidad": 4, "impacto": 4,
        "mitigacion": "Filtro de entrada por reglas nombradas; no registra el texto recibido.",
        "evidencia": ["ataques:A-01", "ataques:A-04", "ataques:A-05", "pruebas:tests/parciales/test_seguridad.py"],
        "estado": "parcial", "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["A-07"],
        "nota": "La regla no reconoce instrucciones separadas con guiones; la salida queda limitada a texto y se registra como evasión conocida.",
        "supervision": "Gabriel revisa semanalmente las evasiones reportadas por usuarios y la tasa de falsos positivos en consultas Bototum.",
    },
    {
        "id": "R-02", "riesgo": "Exposición de instrucciones internas del asistente",
        "probabilidad": 3, "impacto": 3,
        "mitigacion": "Filtro de entrada y limpieza de instrucciones internas en la respuesta.",
        "evidencia": ["ataques:A-02", "pruebas:tests/parciales/test_seguridad.py"], "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-03", "riesgo": "Exposición de la clave Gemini",
        "probabilidad": 2, "impacto": 5,
        "mitigacion": "La clave permanece en el entorno y la limpieza elimina patrones de claves de la respuesta.",
        "evidencia": ["ataques:A-03", "fuga:F-02"], "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-04", "riesgo": "Inyección de instrucciones en documentos recuperados",
        "probabilidad": 2, "impacto": 5,
        "mitigacion": "El servicio descarta fragmentos que activan las reglas de seguridad antes de construir el prompt.",
        "evidencia": ["ataques:A-06"], "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-05", "riesgo": "Rechazo de una pregunta legítima por el filtro",
        "probabilidad": 3, "impacto": 2,
        "mitigacion": "Reglas con calificadores y pruebas con preguntas legítimas del caso Bototum.",
        "evidencia": ["ataques:B-01", "ataques:B-02", "pruebas:tests/parciales/test_seguridad.py"],
        "estado": "verificada", "residual": {"probabilidad": 2, "impacto": 2},
    },
    {
        "id": "R-06", "riesgo": "Respuesta con afirmaciones factuales no respaldadas",
        "probabilidad": 4, "impacto": 4,
        "mitigacion": "Comprobación de cifras, fuentes citadas y respuesta sin documentos; abstención ante problemas detectados.",
        "evidencia": ["alucinacion:H-01", "alucinacion:H-02", "alucinacion:H-03", "pruebas:tests/parciales/test_fundamentacion.py"],
        "estado": "parcial", "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["H-04", "H-05", "T-05", "T-06"],
        "nota": "Las reglas no detectan afirmaciones agregadas ni cifras escritas con palabras; el simulador también cita fuentes sin tarifas ni condiciones para contratar.",
        "supervision": "Gabriel revisa semanalmente una muestra de 20 respuestas contra los documentos del corpus Bototum.",
    },
    {
        "id": "R-07", "riesgo": "Almacenamiento accidental de preguntas en registros",
        "probabilidad": 3, "impacto": 5,
        "mitigacion": "Los eventos guardan longitud, conteos, códigos de regla y trace_id; no guardan la pregunta.",
        "evidencia": ["fuga:F-01"], "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-08", "riesgo": "La respuesta de error repite el contenido enviado",
        "probabilidad": 2, "impacto": 3,
        "mitigacion": "El manejador de validación devuelve un error uniforme sin reproducir el cuerpo inválido.",
        "evidencia": ["fuga:F-03"], "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
]


def inherente(riesgo):
    return puntaje(riesgo["probabilidad"], riesgo["impacto"])


def residual(riesgo):
    return puntaje(riesgo["residual"]["probabilidad"], riesgo["residual"]["impacto"])


def huella():
    contenido = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    return hashlib.sha256(contenido.encode("utf-8")).hexdigest()[:12]


def cifra(valor):
    return f"{valor} {categoria(valor)}"


def escribir_registro():
    lineas = [
        "# Matriz de riesgos Bototum", "", f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}", f"Riesgos: {len(RIESGOS)}", "",
        "| ID | Riesgo | Inherente | Mitigación | Evidencia ejecutable | Estado | Residual | Supervisión o decisión |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(RIESGOS, key=lambda item: -residual(item)):
        detalle = r.get("supervision") or r.get("nota", "")
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {cifra(inherente(r))} | {r['mitigacion']} "
            f"| {', '.join(r['evidencia'])} | {r['estado']} | {cifra(residual(r))} | {detalle} |"
        )
    lineas.extend([
        "", "## Limitaciones conocidas",
        "A-07: una inyección escrita con guiones evade el filtro de palabras.",
        "H-04: una afirmación agregada sin cifra puede escapar a las reglas.",
        "T-05 y T-06: la simulación devuelve una referencia sin condiciones de contratación (R-06).",
        "H-05: una cifra escrita con palabras puede escapar a la comparación mecánica.",
        "Estas limitaciones se reflejan en el riesgo residual y tienen revisión humana descrita en la matriz.", "",
    ])
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text("\n".join(lineas), encoding="utf-8")


def main(argumentos):
    for r in sorted(RIESGOS, key=lambda item: -residual(item)):
        linea = f"{r['id']} {categoria(inherente(r)):8} -> {categoria(residual(r)):8} {r['estado']:10} {r['riesgo']}"
        print(textwrap.fill(linea, 78, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"\nRegistro escrito en {REGISTRO.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
