"""Comprueba el plan, el aislamiento y la sensibilidad de las pruebas parciales."""

import re
import subprocess
import sys
from pathlib import Path

from tests_parciales_config import DEFECTOS

RAIZ = Path(__file__).resolve().parent
PLAN = RAIZ / "docs" / "pruebas_parciales.md"
COLUMNAS = ("Componente", "Entrada", "Salida", "Doble", "Archivo", "Defecto introducido", "Detectado")
PROHIBIDOS = {
    r"\brequests\b": "usa red",
    r"\bhttpx2?\b": "usa cliente HTTP",
    r"\bsubprocess\b": "inicia procesos externos",
    r"\bdocker\b": "usa Docker",
    r"TestClient": "usa el cliente HTTP de la aplicación",
    r"servicio\.main": "importa la API completa",
    r"\bos\.(?:getenv|environ)\b|dotenv": "lee el entorno real (usa monkeypatch)",
}


def filas_plan():
    if not PLAN.exists():
        return None
    filas = []
    for linea in PLAN.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [celda.strip().strip("`") for celda in linea.strip().strip("|").split("|")]
        if celdas[0] == COLUMNAS[0] or set(celdas[0]) <= set("-: "):
            continue
        if len(celdas) == len(COLUMNAS):
            filas.append(dict(zip(COLUMNAS, celdas)))
    return filas


def plan_completo():
    filas = filas_plan()
    if filas is None:
        return False, "no existe docs/pruebas_parciales.md"
    problemas = []
    for fila in filas:
        if any(not fila[col] for col in COLUMNAS[:5]):
            problemas.append(f"{fila['Componente']}: columnas vacías")
        elif not (RAIZ / fila["Archivo"]).exists():
            problemas.append(f"{fila['Componente']}: no existe {fila['Archivo']}")
    ok = len(filas) >= 4 and not problemas
    return ok, f"{len(filas)} componentes; {problemas}"


def pruebas_contrato():
    fallas = []
    for fila in filas_plan() or []:
        ruta = RAIZ / fila["Archivo"]
        texto = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
        cantidad = len(re.findall(r"^def test_", texto, re.MULTILINE))
        if cantidad < 3 or not re.search(r"^def test_contrato", texto, re.MULTILINE):
            fallas.append(ruta.name)
    return not fallas, f"{len(filas_plan() or [])} archivos con 3+ pruebas y test_contrato; fallas={fallas}"


def pruebas_aisladas():
    fallas = []
    for fila in filas_plan() or []:
        ruta = RAIZ / fila["Archivo"]
        texto = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
        for patron, motivo in PROHIBIDOS.items():
            coincidencia = re.search(patron, texto, re.IGNORECASE)
            if coincidencia:
                fallas.append(f"{ruta.name}: {motivo}")
    return not fallas, "; ".join(fallas) if fallas else "sin red, Docker, procesos ni entorno real"


def pruebas_pasan():
    r = subprocess.run([sys.executable, "-m", "pytest", "tests/parciales", "-q"], cwd=RAIZ, capture_output=True, text=True)
    resumen = next((linea.strip() for linea in (r.stdout + r.stderr).splitlines() if " passed" in linea or " failed" in linea), "sin resumen")
    return r.returncode == 0, resumen


def defectos_detectados():
    filas = filas_plan() or []
    detectados = []
    for fila in filas:
        defecto = DEFECTOS.get(fila["Componente"])
        if not defecto:
            continue
        archivo, viejo, nuevo, prueba = defecto
        r = subprocess.run(
            [sys.executable, "verificar_defectos.py", archivo, viejo, nuevo, prueba],
            cwd=RAIZ, capture_output=True, text=True,
        )
        detectados.append((fila["Componente"], r.returncode == 0 and "DETECTADO:" in r.stdout))
    fallan = [nombre for nombre, ok in detectados if not ok]
    declarados = [f["Componente"] for f in filas if f["Detectado"].lower() == "sí"]
    ok = len(detectados) == len(filas) and len(declarados) == len(filas) and not fallan
    return ok, f"{len(detectados)} defectos detectados; fallas={fallan}"


def ejecutar():
    checks = [
        ("PAR-1", "plan con componentes y archivos", plan_completo),
        ("PAR-2", "3+ pruebas y una de contrato", pruebas_contrato),
        ("PAR-3", "pruebas aisladas", pruebas_aisladas),
        ("PAR-4", "las pruebas pasan", pruebas_pasan),
        ("PAR-5", "cada defecto fue detectado", defectos_detectados),
    ]
    cumplidas = 0
    for id_, nombre, funcion in checks:
        try:
            ok, evidencia = funcion()
        except Exception as error:
            ok, evidencia = False, f"{type(error).__name__}: {error}"
        print(f"{'PASA' if ok else 'FALLA'} {id_} {nombre} -> {evidencia}")
        cumplidas += int(ok)
    print(f"\n{cumplidas} de 5 comprobaciones cumplidas")
    return cumplidas == 5


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
