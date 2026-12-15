import hashlib
from pathlib import Path
import transferencia as t

RUTA = Path("docs/prueba_transferencia.md")


def huella():
    datos = (t.LECTOR, t.OBSERVACIONES, t.SONDAS, t.LIMITACIONES, t.PASADAS)
    return hashlib.sha256(repr(datos).encode()).hexdigest()[:12]


def documento():
    lineas = ["# Prueba de transferencia", "", t.LECTOR, "",
              "Sin compañero disponible. Se registró una cota superior de la ejecución automática completa de python probar_en_frio.py. Cero preguntas significa que no hubo intervención durante esa ejecución. La comprensión de un lector nuevo queda sin evaluar.", "",
              "La primera instalación terminó con respuesta pero usó Python global. Se descartó como evidencia de aislamiento. La pasada corregida utilizó el intérprete del entorno temporal.", ""]
    for p in t.PASADAS:
        lineas.append(f"- {p['segundos']} s como máximo (13:52:33 a 13:53:57, redondeo hacia arriba), {p['preguntas']} preguntas. Meta automática cumplida: {t.cumple(p)}.")
    lineas += ["", "| ID | Observación | Corrección o límite |", "|---|---|---|"]
    for clave, ruta, problema, marca in t.OBSERVACIONES:
        lineas.append(f"| {clave} | {problema} | {ruta} · `{marca}` |")
    for clave, pregunta in t.SONDAS.items():
        lineas.append(f"| {clave} | {pregunta} | {t.LIMITACIONES.get(clave, 'pendiente')} · La fuente recuperada no acredita condiciones de contratación. |")
    return "\n".join(lineas + ["", "Huella " + huella(), ""])


if __name__ == "__main__":
    RUTA.write_text(documento(), "utf8")
