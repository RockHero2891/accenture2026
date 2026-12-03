"""Verifica forma, resultados y repetibilidad de la ejecución end-to-end."""

import re
import sys
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee
from escenarios import ESCENARIOS

BITACORA = Path("docs/bitacora_ajustes.md")
COLUMNAS = ("Iteración", "Qué falló", "Palanca", "Cambio", "Antes", "Después", "Decisión")
OBLIGATORIAS = {"fuera de alcance", "error esperado", "control"}


def escenarios_completos():
    ids = [e.get("id") for e in ESCENARIOS]
    categorias = {e.get("categoria") for e in ESCENARIOS}
    faltan = sorted(OBLIGATORIAS - categorias)
    ok = len(ESCENARIOS) >= 10 and len(set(ids)) == len(ids) and len(categorias) >= 4 and not faltan
    return ok, f"{len(ESCENARIOS)} escenarios en {len(categorias)} categorías; faltan {faltan}"


def filas_bitacora():
    if not BITACORA.exists():
        return None
    filas = []
    for linea in BITACORA.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [celda.strip() for celda in linea.strip().strip("|").split("|")]
        if celdas[0] == COLUMNAS[0] or set(celdas[0]) <= set("-: "):
            continue
        if len(celdas) == len(COLUMNAS):
            filas.append(dict(zip(COLUMNAS, celdas)))
    return filas


def bitacora_completa():
    filas = filas_bitacora()
    if filas is None:
        return False, f"no existe {BITACORA}"
    problemas = []
    mejora = False
    for numero, fila in enumerate(filas, start=1):
        if any(not fila[col] for col in COLUMNAS):
            problemas.append(f"iteración {numero}: celdas vacías")
            continue
        antes = re.fullmatch(r"(\d+) de (\d+)", fila["Antes"])
        despues = re.fullmatch(r"(\d+) de (\d+)", fila["Después"])
        if not antes or not despues:
            problemas.append(f"iteración {numero}: formato de cifra inválido")
            continue
        if antes.group(2) != despues.group(2) or int(despues.group(2)) != len(ESCENARIOS):
            problemas.append(f"iteración {numero}: total distinto del conjunto actual")
        if fila["Decisión"] not in {"conservar", "descartar"}:
            problemas.append(f"iteración {numero}: decisión inválida")
        if fila["Decisión"] == "conservar" and int(despues.group(1)) > int(antes.group(1)):
            mejora = True
    ok = len(filas) >= 2 and mejora and not problemas
    return ok, f"{len(filas)} iteraciones; mejora conservada={mejora}; problemas={problemas}"


def solucion_responde():
    fallas = []
    for nombre, url in (("interfaz", ee.DESTINOS["interfaz"] + "/salud"), ("API", ee.DESTINOS["api"] + "/salud")):
        try:
            r = httpx2.get(url, timeout=5)
            if r.status_code != 200 or r.json().get("estado") != "ok":
                fallas.append(f"{nombre}: HTTP {r.status_code}")
        except (httpx2.HTTPError, ValueError) as error:
            fallas.append(f"{nombre}: {type(error).__name__}")
    return not fallas, "interfaz y API responden /salud" if not fallas else "; ".join(fallas)


def escenarios_cumplen():
    resultados = ee.correr("interfaz")
    bien = sum(resultado["ok"] for resultado in resultados)
    fallan = [resultado["id"] for resultado in resultados if not resultado["ok"]]
    return bien == len(ESCENARIOS), f"{bien} de {len(ESCENARIOS)}; fallan {fallan}"


def repetible_y_coherente():
    primera = ee.correr("interfaz")
    segunda = ee.correr("interfaz")
    bien = sum(resultado["ok"] for resultado in segunda)
    filas = filas_bitacora() or []
    conservadas = [fila for fila in filas if fila["Decisión"] == "conservar"]
    if not conservadas:
        return False, "la bitácora no tiene una iteración conservada"
    ultima = re.fullmatch(r"(\d+) de (\d+)", conservadas[-1]["Después"])
    iguales = ee.firma(primera) == ee.firma(segunda)
    coherente = bool(ultima and int(ultima.group(1)) == bien and int(ultima.group(2)) == len(ESCENARIOS))
    return iguales and coherente and bien == len(ESCENARIOS), f"dos corridas iguales={iguales}; {bien} de {len(ESCENARIOS)}; bitácora coherente={coherente}"


def ejecutar():
    checks = [
        ("EJE-1", "escenarios completos", escenarios_completos),
        ("EJE-2", "bitácora de ajustes", bitacora_completa),
        ("EJE-3", "la solución responde", solucion_responde),
        ("EJE-4", "los escenarios se cumplen", escenarios_cumplen),
        ("EJE-5", "repetible y coherente con la bitácora", repetible_y_coherente),
    ]
    bien = 0
    for id_, nombre, funcion in checks:
        try:
            ok, evidencia = funcion()
        except Exception as error:
            ok, evidencia = False, f"{type(error).__name__}: {error}"
        print(f"{'PASA' if ok else 'FALLA'} {id_} {nombre} -> {evidencia}")
        bien += int(ok)
        if id_ == "EJE-3" and not ok:
            break
    print(f"\n{bien} de 5 comprobaciones cumplidas")
    return bien == 5


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
