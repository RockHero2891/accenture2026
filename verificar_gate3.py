"""Reúne evidencias del Gate 3 desde la raíz de un clon confirmado."""
import os
import re
import subprocess
import sys
from pathlib import Path
from rubrica_gate3 import CRITERIOS, ENTREGABLES, NO_COMPENSABLES, UMBRAL

FUENTES = {k: f"verificar_{k}.py" for k in
           "decisiones mitigaciones servicio dockerfile matriz parciales riesgos registro readme transferencia stack ejecucion".split()}
FUENTES.update(ficha="verificar_ficha_completa.py", frio="probar_en_frio.py",
               demo="ensayo_demo.py", respaldo="ensayo_demo.py --comprobar",
               ia="-m pytest -q test_gate2.py tests/parciales/test_recuperar.py tests/parciales/test_modelo.py tests/parciales/test_bosque.py",
               api_md="generar_api_md.py --comprobar", compose="verificar_entrega.py",
               pytest="-m pytest -q", secretos="buscar_secretos.py", guion="medir_guion.py")
DOCKER = ["stack", "compose", "secretos", "ejecucion", "registro"]


def puntuar(resultados):
    filas = []
    for nombre, peso, claves in CRITERIOS:
        usadas = [k for k in claves.split() if k in resultados]
        fracciones = [resultados[k][0] / resultados[k][1] for k in usadas]
        filas.append((nombre, peso, peso * sum(fracciones) / max(1, len(usadas))))
    return filas


def decidir(resultados, omitidas=()):
    puntos = sum(f[2] for f in puntuar(resultados))
    fallan = [nc for nc, claves in NO_COMPENSABLES.items()
              if any(a != b for k in claves.split() if k not in omitidas
                     for a, b in [resultados.get(k, (0, 1))])]
    estado = "NO APRUEBA" if fallan or puntos < UMBRAL else "PROVISIONAL" if omitidas else "APRUEBA"
    return estado, puntos, fallan


def nota(p):
    return 1 + p / 20 if p < 60 else 4 + (p - 60) * 3 / 40


def correr(k):
    try:
        r = subprocess.run([sys.executable, *FUENTES[k].split()], capture_output=True,
                           timeout=420, encoding="utf8", errors="replace")
    except subprocess.TimeoutExpired:
        return (0, 1), "Tiempo agotado"
    texto = r.stdout
    pares = re.findall(r"(?m)^(\d+) de (\d+) (?:comprobaciones|pasos)", texto)
    a, b = map(int, pares[-1]) if pares else (int(r.returncode == 0), 1)
    if "pytest" in FUENTES[k]:
        n = lambda palabra: sum(map(int, re.findall(r"(\d+) " + palabra, texto)))
        a = n("passed")
        b = max(1, a + n("failed") + n("error"))
    if r.returncode and a == b:
        a = 0
    detalle = next((l for l in texto.splitlines() if l.startswith(("FALLA", "FAILED"))), "")
    return (a, b), detalle[:140]


def main():
    completo = "--con-docker" in sys.argv
    os.environ.update(PYTHONUTF8="1", BOTOTUM_MODO_SIMULADO="1", GEMINI_API_KEY="",
                      COMPOSE_PROJECT_NAME="bototum-gate3")
    resultados = {}
    lineas = ["# Gate 3 · Bototum", "", "Autoevaluación técnica en simulación. La nota oficial corresponde al evaluador.", "",
              "| Fuente | Resultado | Reproducción |", "|---|---|---|"]
    orden = [k for k in FUENTES if k not in DOCKER] + (DOCKER if completo else [])
    iniciado = False
    try:
        for k in orden:
            if k == "ejecucion":
                iniciado = True
                subprocess.run(["docker", "compose", "up", "-d", "--wait"], check=True)
            (a, b), detalle = correr(k)
            resultados[k] = (a, b)
            print("PASA" if a == b else "FALLA", k, f"{a}/{b}", detalle, flush=True)
            lineas.append(f"| {k} | {a}/{b} | `python {FUENTES[k]}` |")
    finally:
        if iniciado:
            subprocess.run(["docker", "compose", "down"], check=True)
    faltan = [x for x in ENTREGABLES if not Path(x).is_file()]
    estado, p, fallan = decidir(resultados, [] if completo else DOCKER)
    if faltan:
        estado = "INCOMPLETO"
    lineas += ["", "## Rúbrica", "", "| Criterio | Puntos | Máximo |", "|---|---:|---:|"]
    for i, (nombre, peso, puntos) in enumerate(puntuar(resultados), 1):
        lineas.append(f"| C{i} {nombre} | {puntos:.2f} | {peso} |")
    cierre = [f"{estado} · {p:.2f}/100 · nota automática {nota(p):.1f}/7",
              "Docker incluido" if completo else "Docker omitido",
              "Bloqueos técnicos o archivos ausentes — " + (", ".join(fallan + faltan) or "ninguno"),
              "EVALÚA NC-3 · El docente confirma la modalidad de demostración. El video es opcional según la actualización comunicada por la banda.",
              "EVALÚA NC-4 · Los datos son reales, públicos o facilitados por Bototum para difusión. La simulación afecta al modelo. El docente debe confirmar la admisibilidad del corpus.",
              "El resultado no acredita disponibilidad de Gemini, precisión universal, transferencia a otra persona ni compatibilidad con todos los equipos."]
    print("\n".join(cierre))
    if "--escribir" in sys.argv:
        Path("docs/gate3.md").write_text("\n".join(lineas) + "\n\n" + "\n\n".join(cierre) + "\n", "utf8")
    return int(estado not in ("APRUEBA", "PROVISIONAL"))


if __name__ == "__main__":
    sys.exit(main())
