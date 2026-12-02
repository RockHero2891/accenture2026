"""Verifica de punta a punta los dos servicios del Compose local."""

import os
import json
import subprocess
import sys
import time

import httpx2

from casos import CASOS, ejecutar_caso

BASE = "http://127.0.0.1:8000"
UI = "http://127.0.0.1:8080"
ENTORNO_PRUEBA = {**os.environ, "BOTOTUM_MODO_SIMULADO": "1"}


def compose(*args):
    return subprocess.run(
        ["docker", "compose", *args], capture_output=True, text=True,
        env=ENTORNO_PRUEBA,
    )


def configuracion():
    r = compose("config", "--quiet")
    return r.returncode == 0, "docker compose config --quiet terminó correctamente" if not r.returncode else r.stderr.strip()


def levantar():
    r = compose("up", "-d", "--build", "--wait")
    return r.returncode == 0, "servicios iniciados y sanos" if not r.returncode else r.stderr.strip()


def servicios_sanos():
    r = compose("ps", "--format", "json")
    if r.returncode:
        return False, r.stderr.strip()
    try:
        salida = r.stdout.strip()
        try:
            servicios = json.loads(salida)
            if isinstance(servicios, dict):
                servicios = [servicios]
        except ValueError:
            servicios = [json.loads(linea) for linea in salida.splitlines() if linea.strip()]
        sanos = len(servicios) == 2 and all("healthy" in item.get("Health", "") for item in servicios)
    except (ValueError, TypeError):
        sanos = False
    return sanos, f"{len(servicios) if 'servicios' in locals() else 0} servicios; salud healthy"


def api_sana():
    r = httpx2.get(BASE + "/salud", timeout=5)
    ok = r.status_code == 200 and r.json().get("estado") == "ok"
    return ok, f"API /salud respondió HTTP {r.status_code}"


def interfaz_a_api():
    r = httpx2.get(UI + "/preguntar", params={"texto": "¿Qué canciones forman parte del EP El Bosque?"}, timeout=60)
    datos = r.json()
    ok = r.status_code == 200 and datos.get("respuesta") and datos.get("fuentes")
    return bool(ok), f"UI llamó a la API; HTTP {r.status_code}, fuentes={len(datos.get('fuentes', []))}"


def casos_pasan():
    with httpx2.Client(base_url=BASE, timeout=30) as cliente:
        resultados = [ejecutar_caso(cliente, caso) for caso in CASOS]
    bien = sum(int(ok) for ok, _, _ in resultados)
    return bien == len(CASOS), f"{bien} de {len(CASOS)} casos"


def detener():
    r = compose("down", "--remove-orphans")
    ps = compose("ps", "-q")
    ok = r.returncode == 0 and not ps.stdout.strip()
    return ok, "stack detenido y sin contenedores" if ok else (r.stderr or ps.stdout).strip()


def ejecutar():
    pasos = [
        ("STACK-1", "configuración Compose válida", configuracion),
        ("STACK-2", "arranque con --wait", levantar),
        ("STACK-3", "ambos servicios sanos", servicios_sanos),
        ("STACK-4", "API disponible", api_sana),
        ("STACK-5", "interfaz consulta la API", interfaz_a_api),
        ("STACK-6", "casos del servicio", casos_pasan),
    ]
    bien = 0
    try:
        for id_, nombre, funcion in pasos:
            try:
                ok, evidencia = funcion()
            except Exception as error:
                ok, evidencia = False, f"{type(error).__name__}: {error}"
            print(f"{'PASA' if ok else 'FALLA'} {id_} {nombre} -> {evidencia}")
            bien += int(ok)
            if not ok and id_ == "STACK-2":
                break
            if ok and id_ == "STACK-2":
                time.sleep(2)
    finally:
        try:
            ok, evidencia = detener()
        except Exception as error:
            ok, evidencia = False, f"{type(error).__name__}: {error}"
        print(f"{'PASA' if ok else 'FALLA'} STACK-7 stack detenido -> {evidencia}")
        bien += int(ok)
    print(f"\n{bien} de 7 comprobaciones cumplidas")
    return bien == 7


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
