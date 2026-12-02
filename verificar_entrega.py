"""Revisa los criterios de publicación documentados para el Core del Bloque 38."""

import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SECCIONES = (
    "Requisitos", "Configuración", "Cómo arrancar", "Cómo comprobar que funciona",
    "Cómo detener", "Problemas frecuentes",
)


def docker_compose():
    r = subprocess.run(["docker", "compose", "config", "--format", "json"], cwd=RAIZ, capture_output=True, text=True)
    if r.returncode:
        return False, r.stderr.strip()
    import json
    config = json.loads(r.stdout)
    servicios = config.get("services", {})
    fijos = all(service.get("image", "").split(":")[-1] != "latest" for service in servicios.values())
    api = servicios.get("api", {})
    interfaz = servicios.get("interfaz", {})
    dependencias = interfaz.get("depends_on", {}).get("api", {}).get("condition") == "service_healthy"
    ok = len(servicios) == 2 and fijos and dependencias
    return ok, f"servicios={sorted(servicios)}, etiquetas fijas={fijos}, espera saludable={dependencias}"


def secciones_readme():
    texto = (RAIZ / "README.md").read_text(encoding="utf-8")
    faltan = ["## " + seccion for seccion in SECCIONES if "## " + seccion not in texto]
    return not faltan, f"secciones faltantes: {faltan}"


def variables_documentadas():
    ejemplo = (RAIZ / ".env.example").read_text(encoding="utf-8")
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    variables = [linea.partition("=")[0] for linea in ejemplo.splitlines() if linea and not linea.lstrip().startswith("#") and "=" in linea]
    faltan = [variable for variable in variables if not re.search(rf"\b{re.escape(variable)}\b", readme)]
    return not faltan, f"variables sin explicar en README: {faltan}"


def rutas_referidas():
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    referidas = set(re.findall(r"(?:python\s+)?(?:\.\\)?([\w./-]+\.(?:py|ya?ml|txt|md))", readme))
    faltan = sorted(ruta for ruta in referidas if not (RAIZ / ruta.replace("\\", "/")).exists())
    return not faltan, f"rutas citadas inexistentes: {faltan}"


def puertos_documentados():
    texto = (RAIZ / "README.md").read_text(encoding="utf-8")
    faltan = [puerto for puerto in ("8000", "8080") if puerto not in texto]
    return not faltan, f"puertos publicados sin documentar: {faltan}"


def revision_cruzada():
    ruta = RAIZ / "docs" / "verificacion_cruzada.md"
    texto = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
    ids = [f"VC-{n}" for n in range(1, 7)]
    faltan = [id_ for id_ in ids if id_ not in texto]
    decisiones_sin_sangria = [linea for linea in texto.splitlines() if "Decisión:" in linea and not linea.startswith("  Decisión:")]
    honesta = "autorrevisión diferida" in texto.lower() and "autorrevisión" in texto.lower()
    ok = bool(texto) and not faltan and not decisiones_sin_sangria and honesta
    return ok, f"hallmarks faltantes={faltan}; decisiones con formato incorrecto={len(decisiones_sin_sangria)}; autorrevisión informada={honesta}"


def secretos():
    r = subprocess.run([sys.executable, "buscar_secretos.py", "bototum-rag/api:0.3"], cwd=RAIZ, capture_output=True, text=True)
    return r.returncode == 0, r.stdout.strip() or r.stderr.strip()


def ejecutar():
    checks = [
        ("ENT-1", "Compose con dos servicios y dependencias", docker_compose),
        ("ENT-2", "README con seis secciones", secciones_readme),
        ("ENT-3", "variables documentadas", variables_documentadas),
        ("ENT-4", "rutas referidas existentes", rutas_referidas),
        ("ENT-5", "puertos documentados", puertos_documentados),
        ("ENT-6", "verificación cruzada registrada", revision_cruzada),
        ("ENT-7", "búsqueda de secretos", secretos),
    ]
    cumplidas = 0
    for id_, nombre, funcion in checks:
        try:
            ok, evidencia = funcion()
        except Exception as error:
            ok, evidencia = False, f"{type(error).__name__}: {error}"
        print(f"{'PASA' if ok else 'FALLA'} {id_} {nombre} -> {evidencia}")
        cumplidas += int(ok)
    print(f"\n{cumplidas} de 7 comprobaciones cumplidas")
    return cumplidas == 7


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
