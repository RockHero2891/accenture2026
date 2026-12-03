"""Genera la evidencia automática de una ejecución completa y repetible."""

import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import ejecutar_escenarios as ee

REGISTRO = Path("docs/registro_ejecucion.md")
INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"


def comando(*args):
    return subprocess.run(args, capture_output=True, text=True)


def estado_git():
    r = comando("git", "status", "--porcelain", "--untracked-files=all")
    lineas = [linea for linea in r.stdout.splitlines() if linea[3:].replace("\\", "/") != "docs/registro_ejecucion.md"]
    return r.returncode == 0 and not lineas, lineas


def salud_compose():
    r = comando("docker", "compose", "ps", "--format", "json")
    if r.returncode:
        return False, []
    import json
    salida = r.stdout.strip()
    try:
        contenedores = json.loads(salida)
        if isinstance(contenedores, dict):
            contenedores = [contenedores]
    except ValueError:
        contenedores = [json.loads(linea) for linea in salida.splitlines() if linea.strip()]
    sanos = len(contenedores) == 2 and all("healthy" in item.get("Health", "") for item in contenedores)
    return sanos, contenedores


def modo_simulado():
    r = comando(
        "docker", "compose", "exec", "-T", "api", "python", "-c",
        "import os; print(os.getenv('BOTOTUM_MODO_SIMULADO', '0'))",
    )
    if r.returncode:
        raise RuntimeError("no se pudo leer el modo de ejecución de la API")
    return r.stdout.strip().lower() in {"1", "true", "si", "sí"}


def pruebas():
    r = comando(sys.executable, "-m", "pytest", "-q")
    texto = r.stdout + "\n" + r.stderr
    resumen = re.search(r"(\d+) passed(?:, (\d+) failed)?", texto)
    if r.returncode or not resumen:
        raise RuntimeError("la suite pytest no terminó correctamente")
    return int(resumen.group(1)), int(resumen.group(2) or 0)


def escenarios():
    primera = ee.correr("interfaz")
    segunda = ee.correr("interfaz")
    return primera, ee.firma(primera) == ee.firma(segunda)


def zona_automatica(commit, pruebas_ok, pruebas_fallidas, resultados, repetible, simulado, contenedores):
    total = len(resultados)
    cumplidos = sum(resultado["ok"] for resultado in resultados)
    fecha = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    filas = "\n".join(
        f"| {r['id']} | {r['categoria']} | {'pasa' if r['ok'] else 'falla'} | {r['estado'] or 'sin respuesta'} |"
        for r in resultados
    )
    componentes = "\n".join(
        [
            "| API | Docker Compose | saludable en local |",
            "| Interfaz | Docker Compose | saludable en local |",
            f"| Recuperación | {'simulado' if simulado else 'real'} | {'índice local de prueba' if simulado else 'Gemini configurado'} |",
            f"| Modelo | {'simulado' if simulado else 'real'} | {'respuesta controlada sin llamada al proveedor' if simulado else 'Gemini'} |",
        ]
    )
    nombres = ", ".join(sorted(item.get("Service", "") for item in contenedores))
    return f"""{INICIO}
## Evidencia automática

- Fecha local: {fecha}.
- Commit de código: `{commit}` (sin cambios).
- Composición saludable: {len(contenedores)} servicios ({nombres}).
- Pruebas: {pruebas_ok} passed, {pruebas_fallidas} failed.
- Escenarios end-to-end: {cumplidos} de {total} por la interfaz.
- Repetibilidad: {'dos corridas con los mismos resultados' if repetible else 'resultados distintos en dos corridas'}.
- Modo de recuperación y modelo: {'simulado; sin llamadas a Gemini' if simulado else 'real; usa la configuración Gemini de ejecución'}.

### Componentes usados

| Componente | Modo | Evidencia |
|---|---|---|
{componentes}

### Resultado por escenario

| ID | Categoría | Resultado | HTTP |
|---|---|---|---|
{filas}
{FIN}"""


def escribir(automatica):
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    if REGISTRO.exists():
        texto = REGISTRO.read_text(encoding="utf-8")
        if INICIO not in texto or FIN not in texto:
            raise RuntimeError("el registro existente no tiene las marcas AUTO")
        texto = re.sub(re.escape(INICIO) + r".*?" + re.escape(FIN), automatica, texto, count=1, flags=re.DOTALL)
    else:
        texto = automatica + """

## Qué se observó

[COMPLETAR]

## Qué no se probó

[COMPLETAR]

## Siguiente paso

[COMPLETAR]
"""
    REGISTRO.write_text(texto, encoding="utf-8")


def main():
    limpio, cambios = estado_git()
    if not limpio:
        print(f"ERROR hay cambios fuera del registro: {cambios}")
        return 1
    sano, contenedores = salud_compose()
    if not sano:
        print("ERROR la API y la interfaz deben estar saludables antes de registrar")
        return 1
    commit = comando("git", "rev-parse", "--short", "HEAD").stdout.strip()
    pruebas_ok, pruebas_fallidas = pruebas()
    resultados, repetible = escenarios()
    simulado = modo_simulado()
    automatica = zona_automatica(commit, pruebas_ok, pruebas_fallidas, resultados, repetible, simulado, contenedores)
    escribir(automatica)
    cumplidos = sum(resultado["ok"] for resultado in resultados)
    print(f"Registro actualizado: {REGISTRO}")
    print(f"Código {commit}; {pruebas_ok} pruebas pasan; {cumplidos} de {len(resultados)} escenarios; repetible={repetible}; modo={'simulado' if simulado else 'real'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
