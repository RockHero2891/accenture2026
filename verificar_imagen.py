"""Construye la confianza mínima en una imagen ejecutándola como contenedor."""

import subprocess
import sys
import time

import httpx2

from casos import CASOS, ejecutar_caso

IMAGEN = sys.argv[1] if len(sys.argv) > 1 else "bototum-rag/api:0.3"
NOMBRE = "verificacion-imagen"
PUERTO = 8099
BASE = f"http://127.0.0.1:{PUERTO}"


def docker(*args):
    respuesta = subprocess.run(["docker", *args], capture_output=True, text=True)
    return respuesta.returncode, (respuesta.stdout + respuesta.stderr).strip()


def arrancar():
    publicar = f"{PUERTO}:8000"
    docker(
        "run", "-d", "--name", NOMBRE, "-p", publicar,
        "-e", "BOTOTUM_MODO_SIMULADO=1", IMAGEN,
    )


def esperar(url, segundos=20):
    limite = time.time() + segundos
    while time.time() < limite:
        try:
            if httpx2.get(url, timeout=2).status_code == 200:
                return True
        except httpx2.HTTPError:
            pass
        time.sleep(0.5)
    return False


def existe_imagen():
    codigo, _ = docker("image", "inspect", IMAGEN)
    return (codigo == 0, f"imagen {IMAGEN}" if codigo == 0 else f"no existe la imagen {IMAGEN}")


def responde_salud():
    ok = esperar(BASE + "/salud")
    return ok, f"GET /salud en el puerto {PUERTO}"


def usuario_comun():
    _, uid = docker("exec", NOMBRE, "id", "-u")
    return uid != "0", f"uid del proceso: {uid}"


def sin_claves():
    _, listado = docker("exec", NOMBRE, "ls", "-a", "/app")
    archivos = listado.split()
    ok = ".env" not in archivos and ".git" not in archivos
    return ok, f"contenido de /app: {archivos}"


def casos_pasan():
    with httpx2.Client(base_url=BASE, timeout=30) as cliente:
        resultados = [ejecutar_caso(cliente, caso) for caso in CASOS]
    bien = sum(int(ok) for ok, _, _ in resultados)
    return bien == len(CASOS), f"{bien} de {len(CASOS)} casos"


def con_salud():
    plantilla = "{{if .State.Health}}{{.State.Health.Status}}{{else}}sin healthcheck{{end}}"
    estado = ""
    for _ in range(20):
        _, estado = docker("inspect", "-f", plantilla, NOMBRE)
        if estado in ("healthy", "sin healthcheck"):
            break
        time.sleep(1)
    return estado == "healthy", f"estado de salud: {estado}"


COMPROBACIONES = [
    ("IMG-1", "la imagen existe", existe_imagen),
    ("IMG-2", "el contenedor responde en /salud", responde_salud),
    ("IMG-3", "no corre como administrador", usuario_comun),
    ("IMG-4", "sin claves ni git dentro", sin_claves),
    ("IMG-5", "la tabla de casos pasa", casos_pasan),
    ("IMG-6", "el contenedor se declara sano", con_salud),
]


def ejecutar():
    cumplidas = 0
    try:
        docker("rm", "-f", NOMBRE)
        for indice, (id_, descripcion, prueba) in enumerate(COMPROBACIONES):
            if indice == 1:
                arrancar()
            try:
                ok, evidencia = prueba()
            except Exception as error:
                ok, evidencia = False, f"error: {error!r}"
            print(f"{'PASA' if ok else 'FALLA'} {id_} {descripcion} -> {evidencia}")
            cumplidas += int(ok)
            if indice == 0 and not ok:
                break
    finally:
        docker("rm", "-f", NOMBRE)
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
