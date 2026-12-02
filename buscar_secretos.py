"""Busca exposiciones accidentales en el repositorio y la imagen indicada."""

import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
PATRON_CLAVE = re.compile(r"AIza[0-9A-Za-z_-]{20,}|(?:sk-[A-Za-z0-9_-]{20,})")
IGNORADOS = {".git", "venv", ".venv", "vectorstore", "__pycache__", ".pytest_cache"}


def ejecutar(*args):
    return subprocess.run(args, cwd=RAIZ, capture_output=True, text=True)


def archivos_versionados_sin_claves():
    r = ejecutar("git", "ls-files", "-co", "--exclude-standard")
    encontrados = []
    for nombre in r.stdout.splitlines():
        p = Path(nombre)
        if any(parte in IGNORADOS for parte in p.parts) or p.name == ".env":
            continue
        if p.is_file():
            contenido = p.read_text(encoding="utf-8", errors="ignore")
            if PATRON_CLAVE.search(contenido):
                encontrados.append(nombre)
    return r.returncode == 0 and not encontrados, f"archivos con patrón de clave: {encontrados}"


def env_ignorado_y_no_versionado():
    gitignore = (RAIZ / ".gitignore").read_text(encoding="utf-8")
    ignorado = any(linea.strip() == ".env" for linea in gitignore.splitlines())
    r = ejecutar("git", "ls-files", "--error-unmatch", ".env")
    return ignorado and r.returncode != 0, ".env está ignorado y no está en el índice" if ignorado and r.returncode else ".env debe estar ignorado y fuera del índice"


def ejemplo_sin_claves():
    ruta = RAIZ / ".env.example"
    texto = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
    asignacion = next((linea.partition("=")[2].strip() for linea in texto.splitlines() if linea.startswith("GEMINI_API_KEY=")), "x")
    ok = bool(texto) and not asignacion and not PATRON_CLAVE.search(texto)
    return ok, ".env.example existe sin una clave real" if ok else ".env.example falta o contiene una credencial"


def imagen_sin_secreto(imagen):
    r = ejecutar("docker", "image", "inspect", imagen, "--format", "{{json .Config.Env}}")
    if r.returncode:
        return False, f"no se pudo inspeccionar {imagen}"
    variables = r.stdout
    historial = ejecutar("docker", "history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen)
    if historial.returncode:
        return False, "no se pudo inspeccionar el historial de la imagen"
    datos = variables + historial.stdout
    ok = not PATRON_CLAVE.search(datos) and "GEMINI_API_KEY=" not in datos
    return ok, "configuración e historial sin credenciales" if ok else "posible credencial en metadata de imagen"


def imagen_sin_archivos_secretos(imagen):
    r = ejecutar("docker", "run", "--rm", "--entrypoint", "python", imagen, "-c", "import os; print(' '.join(os.listdir('/app')))" )
    if r.returncode:
        return False, "no se pudo inspeccionar el contenido de la imagen"
    elementos = set(r.stdout.split())
    ok = ".env" not in elementos and ".git" not in elementos
    return ok, "imagen sin .env ni .git" if ok else "la imagen contiene archivos que deben excluirse"


def ejecutar_checks(imagen):
    checks = [
        ("SEC-1", "árbol de trabajo sin claves conocidas", archivos_versionados_sin_claves),
        ("SEC-2", ".env ignorado y no versionado", env_ignorado_y_no_versionado),
        ("SEC-3", ".env.example sin secretos", ejemplo_sin_claves),
        ("SEC-4", "metadata de imagen sin secretos", lambda: imagen_sin_secreto(imagen)),
        ("SEC-5", "archivos de imagen sin .env ni .git", lambda: imagen_sin_archivos_secretos(imagen)),
    ]
    cumplidas = 0
    for id_, nombre, funcion in checks:
        try:
            ok, evidencia = funcion()
        except Exception as error:
            ok, evidencia = False, type(error).__name__
        print(f"{'PASA' if ok else 'FALLA'} {id_} {nombre} -> {evidencia}")
        cumplidas += int(ok)
    print(f"\n{cumplidas} de 5 comprobaciones cumplidas")
    return cumplidas == 5


if __name__ == "__main__":
    sys.exit(0 if ejecutar_checks(sys.argv[1] if len(sys.argv) > 1 else "bototum-rag/api:0.3") else 1)
