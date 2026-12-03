"""Verifica estructura, coherencia y límites del registro de ejecución."""

import re
import subprocess
import sys
from pathlib import Path

from escenarios import ESCENARIOS

REGISTRO = Path("docs/registro_ejecucion.md")
INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"
SECCIONES = ("Qué se observó", "Qué no se probó", "Siguiente paso")
MINIMO_CARACTERES = 40
CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_-]{20,}")
ASIGNACION = re.compile(r"\b(?:GEMINI_\w*KEY|\w+_TOKEN|\w+_SECRET)\s*=\s*\S+", re.IGNORECASE)


def leer():
    return REGISTRO.read_text(encoding="utf-8") if REGISTRO.exists() else None


def seccion(texto, titulo):
    patron = rf"^## {re.escape(titulo)}\s*$\n(.*?)(?=^## |\Z)"
    match = re.search(patron, texto, re.MULTILINE | re.DOTALL)
    return match.group(1).strip() if match else None


def git(*args):
    respuesta = subprocess.run(["git", *args], capture_output=True, text=True)
    return respuesta.returncode, respuesta.stdout.strip()


def estructura(texto):
    if INICIO not in texto or FIN not in texto or texto.index(INICIO) > texto.index(FIN):
        return False, "faltan las marcas AUTO:INICIO / AUTO:FIN"
    faltan = [titulo for titulo in SECCIONES if seccion(texto, titulo) is None]
    return (not faltan, f"zona automática y tres secciones manuales" if not faltan else f"faltan {faltan}")


def manual_completo(texto):
    problemas = []
    for titulo in SECCIONES:
        cuerpo = seccion(texto, titulo) or ""
        if "[COMPLETAR]" in cuerpo or len(cuerpo) < MINIMO_CARACTERES:
            problemas.append(titulo)
    return not problemas, "las tres secciones están escritas" if not problemas else f"secciones por completar: {problemas}"


def commit_vigente(texto):
    match = re.search(r"Commit de código: `([0-9a-f]+)` \(sin cambios\)", texto)
    if not match:
        return False, "falta commit de código o no estaba limpio"
    hash_ = match.group(1)
    codigo, _ = git("cat-file", "-e", f"{hash_}^{{commit}}")
    if codigo:
        return False, f"no existe el commit {hash_}"
    resultado_git = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all"],
        capture_output=True,
        text=True,
    )
    pendientes = resultado_git.stdout
    codigo_pendiente = [
        linea[3:].replace("\\", "/")
        for linea in pendientes.splitlines()
        if not linea[3:].replace("\\", "/").startswith("docs/")
    ]
    if codigo_pendiente:
        return False, f"hay cambios de código sin confirmar: {codigo_pendiente[:3]}"
    _, cambiado = git("diff", "--name-only", hash_, "HEAD")
    archivos_codigo = [ruta for ruta in cambiado.splitlines() if not ruta.startswith("docs/")]
    if archivos_codigo:
        return False, f"el código cambió después de {hash_}: {archivos_codigo[:3]}"
    return True, f"{hash_} sigue vigente; solo puede variar documentación"


def cifras_coherentes(texto):
    resumen_e2e = re.search(r"Escenarios end-to-end: (\d+) de (\d+)", texto)
    resumen_tests = re.search(r"Pruebas: (\d+) passed, (\d+) failed", texto)
    filas = re.findall(r"^\| (E-\d+) \| [^|]+ \| (pasa|falla) \|", texto, re.MULTILINE)
    if not resumen_e2e or not resumen_tests:
        return False, "faltan cifras de pruebas o escenarios"
    cumplidos, total = map(int, resumen_e2e.groups())
    fallidos_tests = int(resumen_tests.group(2))
    pasan = sum(estado == "pasa" for _, estado in filas)
    problemas = []
    if total != len(ESCENARIOS) or len(filas) != total or pasan != cumplidos:
        problemas.append(f"tabla {pasan}/{len(filas)}, resumen {cumplidos}/{total}, escenarios {len(ESCENARIOS)}")
    if fallidos_tests:
        problemas.append(f"{fallidos_tests} pruebas fallaron")
    return not problemas, f"{cumplidos} de {total}; {resumen_tests.group(1)} pruebas pasan" if not problemas else "; ".join(problemas)


def respaldos_declarados(texto):
    match = re.search(r"^\| ([^|]+) \| respaldo \|", texto, re.MULTILINE | re.IGNORECASE)
    if not match:
        return True, "no se usó ningún respaldo"
    componente = match.group(1).strip()
    limites = seccion(texto, "Qué no se probó") or ""
    falta = [palabra for palabra in (componente.lower(), "respaldo") if palabra not in limites.lower()]
    return not falta, f"respaldo '{componente}' declarado" if not falta else f"la sección Qué no se probó debe nombrar {falta}"


def sin_secretos(texto):
    if CLAVE_GOOGLE.search(texto) or ASIGNACION.search(texto):
        return False, "el registro tiene forma de secreto"
    codigo, versionados = git("ls-files", "--error-unmatch", ".env")
    if codigo == 0 and versionados:
        return False, ".env está versionado"
    return True, "ningún valor con forma de secreto; .env fuera del repositorio"


COMPROBACIONES = [
    ("REG-1", "estructura del registro", estructura),
    ("REG-2", "secciones manuales escritas", manual_completo),
    ("REG-3", "commit vigente", commit_vigente),
    ("REG-4", "cifras coherentes con escenarios y pruebas", cifras_coherentes),
    ("REG-5", "respaldos declarados", respaldos_declarados),
    ("REG-6", "sin secretos", sin_secretos),
]


def ejecutar():
    texto = leer()
    if texto is None:
        print(f"FALLA REG-1 no existe {REGISTRO}")
        return False
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        try:
            ok, evidencia = prueba(texto)
        except Exception as error:
            ok, evidencia = False, f"error: {type(error).__name__}"
        print(f"{'PASA' if ok else 'FALLA'} {id_} {descripcion} -> {evidencia}")
        cumplidas += int(ok)
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
