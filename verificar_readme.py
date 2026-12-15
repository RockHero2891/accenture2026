"""Verifica que el README esté completo y sea coherente con el proyecto.

Uso: python verificar_readme.py
Ejecutar desde la raíz del repositorio.
"""

import re
import subprocess
import sys
import textwrap
from pathlib import Path

import buscar_secretos
from contar_friccion import normal, secciones

README = Path("README.md")
SECCIONES = {
    "requisitos": "Requisitos",
    "instalacion": "Instalación",
    "configuracion": "Configuración",
    "arrancar": "Cómo arrancar",
    "comprobar": "Cómo comprobar",
    "pruebas": "Pruebas",
    "decisiones": "Decisiones",
    "limitaciones": "Limitaciones",
    "estructura": "Estructura",
    "problemas": "Problemas frecuentes",
}
MODULOS = {"pip", "pytest", "uvicorn", "venv"}
PERMITIDAS = {".env", ".venv"}
EXTENSIONES = (".py", ".md", ".yaml", ".txt", ".json", ".png")
ASIGNACION = re.compile(
    r"\b(?:GEMINI_\w*KEY|\w+_TOKEN|\w+_SECRET)\s*=\s*\S+",
    re.IGNORECASE,
)


def cuerpo_de(texto, clave):
    for titulo, cuerpo in secciones(texto).items():
        if clave in titulo:
            return cuerpo
    return ""


def candidatos(texto):
    comandos = []
    for bloque in re.findall(r"```[^\n]*\n(.*?)```", texto, re.S):
        comandos.extend(l.strip() for l in bloque.splitlines())
    sin_bloques = re.sub(r"```.*?```", "", texto, flags=re.S)
    comandos.extend(re.findall(r"`([^`\n]+)`", sin_bloques))
    return [c for c in comandos if c and not c.startswith("#")]


def secciones_presentes(texto):
    titulos = list(secciones(texto))
    faltan = [
        nombre for clave, nombre in SECCIONES.items()
        if not any(clave in titulo for titulo in titulos)
    ]
    return (False, "faltan las secciones: " + ", ".join(faltan)) if faltan else (
        True, f"{len(SECCIONES)} secciones presentes"
    )


def variables(texto):
    ejemplo = Path(".env.example").read_text(encoding="utf-8")
    declaradas = set(re.findall(r"^([A-Z][A-Z0-9_]*)=", ejemplo, re.M))
    leidas = set()
    archivos = list(Path("servicio").glob("*.py")) + [Path("servicio_rag.py")]
    for ruta in archivos:
        contenido = ruta.read_text(encoding="utf-8")
        leidas |= set(re.findall(r'(?:environ\.get|os\.getenv)\("([A-Z0-9_]+)"', contenido))
    cuerpo = cuerpo_de(texto, "configuracion")
    lineas = {
        nombre: next(linea for linea in cuerpo.splitlines() if f"`{nombre}`" in linea)
        for nombre in re.findall(r"`([A-Z][A-Z0-9_]{2,})`", cuerpo)
    }
    problemas = []
    problemas.extend(f"{n} se lee en el código y no está en .env.example" for n in sorted(leidas - declaradas))
    problemas.extend(f"{n} no está documentada en el README" for n in sorted(declaradas - set(lineas)))
    problemas.extend(f"{n} está en el README y no existe" for n in sorted(set(lineas) - declaradas))
    for nombre, linea in lineas.items():
        if not re.search(r"\((secreto|configuracion)\)", normal(linea)):
            problemas.append(f"{nombre} no indica si es secreto o configuración")
    return (False, "; ".join(problemas)) if problemas else (True, f"{len(declaradas)} variables, todas documentadas")


def comandos_validos(texto):
    problemas, vistos = [], 0
    for comando in candidatos(texto):
        coincidencia = re.match(r"python3?\s+-m\s+(\w+)|python3?\s+(\S+\.py)", comando)
        if coincidencia:
            vistos += 1
            modulo, archivo = coincidencia.groups()
            if modulo and modulo not in MODULOS:
                problemas.append(f"módulo desconocido: {comando}")
            if archivo and not Path(archivo).is_file():
                problemas.append(f"no existe {archivo}")
        coincidencia = re.match(r"(?:cp|Copy-Item)\s+(\S+)\s+\S+", comando)
        if coincidencia:
            vistos += 1
            if not Path(coincidencia.group(1)).is_file():
                problemas.append(f"no existe {coincidencia.group(1)}")
        coincidencia = re.search(r"pip\s+install\s+-r\s+(\S+)", comando)
        if coincidencia:
            vistos += 1
            if not Path(coincidencia.group(1)).is_file():
                problemas.append(f"no existe {coincidencia.group(1)}")
    if not vistos:
        return False, "el README no trae ningún comando ejecutable"
    return (False, "; ".join(sorted(set(problemas)))) if problemas else (True, f"{vistos} comandos apuntan a archivos o módulos válidos")


def rutas_validas(texto):
    problemas, vistas = [], set()
    for ruta in re.findall(r"`([^`\s]+)`", texto):
        if ruta.startswith(("/", "http")) or ruta in PERMITIDAS:
            continue
        if re.search(r"[{}*<>=]", ruta):
            continue
        if "/" in ruta or ruta.endswith(EXTENSIONES):
            vistas.add(ruta)
            if not Path(ruta.rstrip("/")).exists():
                problemas.append(f"no existe {ruta}")
    if not vistas:
        return False, "el README no cita rutas del proyecto"
    return (False, "; ".join(sorted(set(problemas)))) if problemas else (True, f"{len(vistas)} rutas citadas, todas existen")


def puertos(texto):
    compose = Path("compose.yaml").read_text(encoding="utf-8")
    reales = set(re.findall(r'"(\d+):\d+"', compose))
    citados = set(re.findall(r"127\.0\.0\.1:(\d+)", texto))
    problemas = [f"falta el puerto {p} de compose.yaml" for p in sorted(reales - citados)]
    problemas.extend(f"el README usa el puerto {p}, que no aparece en compose.yaml" for p in sorted(citados - reales))
    return (False, "; ".join(problemas)) if problemas else (True, "puertos documentados: " + ", ".join(sorted(reales)))


def sin_secretos(texto):
    hallazgos = []
    for numero, linea in enumerate(texto.splitlines(), start=1):
        if buscar_secretos.PATRON_CLAVE.search(linea) or ASIGNACION.search(linea):
            hallazgos.append(f"línea {numero}: posible secreto")
    return (False, "; ".join(hallazgos)) if hallazgos else (True, "no se encontraron claves ni asignaciones de secretos")


def version_de_python(texto):
    docker = Path("Dockerfile").read_text(encoding="utf-8")
    imagen = re.search(r"FROM python:(\d+\.\d+)", docker)
    citadas = re.findall(r"Python (\d+\.\d+)", texto)
    if not imagen:
        return False, "no se pudo leer la versión de Python del Dockerfile"
    if imagen.group(1) not in citadas:
        return False, f"la imagen usa {imagen.group(1)}; el README dice {', '.join(citadas) or 'ninguna'}"
    return True, f"README e imagen coinciden: Python {imagen.group(1)}"


def pruebas_ejecutan(texto):
    if "python -m pytest -q" not in texto:
        return False, "el README no indica el comando de pruebas"
    resultado = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-x"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    ultima = (resultado.stdout.strip().splitlines() or [""])[-1]
    return (False, f"pytest termina con {resultado.returncode}: {ultima}") if resultado.returncode else (True, "el comando de pruebas del README termina bien")


def main():
    texto = README.read_text(encoding="utf-8")
    checks = [
        ("README-1", "secciones", secciones_presentes(texto)),
        ("README-2", "variables", variables(texto)),
        ("README-3", "comandos", comandos_validos(texto)),
        ("README-4", "rutas", rutas_validas(texto)),
        ("README-5", "puertos", puertos(texto)),
        ("README-6", "secretos", sin_secretos(texto)),
        ("README-7", "versión de Python", version_de_python(texto)),
        ("README-8", "pruebas", pruebas_ejecutan(texto)),
    ]
    cumplidas = 0
    for identificador, nombre, (ok, evidencia) in checks:
        cumplidas += int(ok)
        print(textwrap.fill(f"{'PASA' if ok else 'FALLA'} {identificador} {nombre} -> {evidencia}", 76, subsequent_indent="  "))
    print(f"\n{cumplidas} de {len(checks)} comprobaciones cumplidas")
    return 0 if cumplidas == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
