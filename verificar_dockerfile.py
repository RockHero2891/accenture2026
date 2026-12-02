"""Comprueba reglas básicas de seguridad y caché para un Dockerfile."""

import re
import sys
from pathlib import Path

SECRETOS = re.compile(r"KEY|TOKEN|SECRET|PASSWORD", re.IGNORECASE)
IGNORAR_MINIMO = (".env", ".git", ".venv")
RUTA_DOCKERIGNORE = Path(".dockerignore")


def leer(ruta):
    try:
        return Path(ruta).read_text(encoding="utf-8")
    except FileNotFoundError:
        return None


def instrucciones(texto):
    unido = texto.replace("\\\n", " ")
    resultado = []
    for linea in unido.splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#"):
            nombre, _, resto = linea.partition(" ")
            resultado.append((nombre.upper(), resto.strip()))
    return resultado


def base_fija(ins):
    desde = [resto for nombre, resto in ins if nombre == "FROM"]
    if not desde:
        return False, "no hay instrucción FROM"
    imagen = desde[0].split()[0]
    etiqueta = imagen.partition(":")[2]
    if not etiqueta or etiqueta == "latest":
        return False, f"{imagen} no fija una versión"
    return True, f"imagen base {imagen}"


def dependencias_antes(ins):
    pos = {"req": None, "pip": None, "codigo": None}
    for indice, (nombre, resto) in enumerate(ins):
        if nombre == "COPY" and "requirements" in resto:
            clave = "req"
        elif nombre == "RUN" and "pip install" in resto:
            clave = "pip"
        elif nombre == "COPY":
            clave = "codigo"
        else:
            continue
        if pos[clave] is None:
            pos[clave] = indice
    if pos["pip"] is None:
        return False, "no hay RUN pip install"
    if pos["codigo"] is not None and pos["codigo"] < pos["pip"]:
        return False, "se copia el código antes de instalar librerías"
    if pos["req"] is None or pos["req"] > pos["pip"]:
        return False, "requirements.txt no se copia antes de pip"
    return True, "requirements, pip install y después el código"


def escucha_afuera(ins):
    if any(nombre in ("CMD", "ENTRYPOINT") and "0.0.0.0" in resto for nombre, resto in ins):
        return True, "el comando escucha en 0.0.0.0"
    return False, "ningún CMD escucha en 0.0.0.0"


def usuario_comun(ins):
    usuarios = [resto.split()[0] for nombre, resto in ins if nombre == "USER"]
    if not usuarios:
        return False, "no hay USER: corre como root"
    if usuarios[-1] in ("root", "0"):
        return False, "el último USER es root"
    return True, f"corre como {usuarios[-1]}"


def sin_secretos(ins):
    nombres = []
    for nombre, resto in ins:
        if nombre in ("ENV", "ARG"):
            clave = re.split(r"[= ]", resto, maxsplit=1)[0]
            if SECRETOS.search(clave):
                nombres.append(clave)
    if nombres:
        return False, f"nombres sospechosos: {nombres}"
    return True, "ningún ENV ni ARG con nombre de secreto"


def ignora_lo_sensible(_):
    texto = leer(RUTA_DOCKERIGNORE)
    if texto is None:
        return False, f"no existe {RUTA_DOCKERIGNORE}"
    lineas = {linea.strip() for linea in texto.splitlines()}
    faltan = [patron for patron in IGNORAR_MINIMO if patron not in lineas]
    if faltan:
        return False, f"el .dockerignore no excluye {faltan}"
    return True, "excluye .env, .git y .venv"


def con_salud(ins):
    ok = any(nombre == "HEALTHCHECK" for nombre, _ in ins)
    return ok, "HEALTHCHECK declarado" if ok else "falta HEALTHCHECK"


COMPROBACIONES = [
    ("DF-1", "imagen base con versión fija", base_fija),
    ("DF-2", "dependencias antes del código", dependencias_antes),
    ("DF-3", "el servicio escucha hacia afuera", escucha_afuera),
    ("DF-4", "usuario sin privilegios", usuario_comun),
    ("DF-5", "sin secretos en la imagen", sin_secretos),
    ("DF-6", ".dockerignore con lo sensible", ignora_lo_sensible),
    ("DF-7", "comprobación de salud", con_salud),
]


def ejecutar(ruta):
    global RUTA_DOCKERIGNORE
    ruta = Path(ruta)
    texto = leer(ruta)
    if texto is None:
        print(f"No se encontró {ruta}.")
        return False
    RUTA_DOCKERIGNORE = ruta.parent / ".dockerignore"
    ins = instrucciones(texto)
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        ok, evidencia = prueba(ins)
        print(f"{'PASA' if ok else 'FALLA'} {id_} {descripcion} -> {evidencia}")
        cumplidas += int(ok)
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} reglas cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar(sys.argv[1] if len(sys.argv) > 1 else "Dockerfile") else 1)
