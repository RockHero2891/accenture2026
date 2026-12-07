"""Verifica matriz de riesgos, límites y ejecución real de sus evidencias."""

import re
import shlex
import subprocess
import sys
import logging
from pathlib import Path

from fastapi.testclient import TestClient

import riesgos
from alucinaciones import SONDAS
from ataques import ATAQUES, LEGITIMAS
from ejecutar_matriz import cargar, ejecutar
from servicio.main import app
from verificar_mitigaciones import (
    comprobar_alucinaciones, correr_ataque, entrada_no_repetida,
    fuga_de_clave, fuga_en_registros,
)

CAMPOS = ("id", "riesgo", "probabilidad", "impacto", "mitigacion", "evidencia", "estado", "residual")
MIN_NOTA = 20
HUELLA = re.compile(r"Huella de la matriz: ([0-9a-f]{12})")


def estructura(lista):
    vistos, problemas = set(), []
    for r in lista:
        faltan = [campo for campo in CAMPOS if campo not in r]
        if faltan:
            problemas.append(f"{r.get('id', '?')}: faltan {faltan}")
            continue
        if r["id"] in vistos:
            problemas.append(f"{r['id']}: ID repetido")
        vistos.add(r["id"])
        valores = [r["probabilidad"], r["impacto"], *r["residual"].values()]
        if not all(type(v) is int and 1 <= v <= 5 for v in valores):
            problemas.append(f"{r['id']}: valores deben ser enteros de 1 a 5")
        if r["estado"] not in riesgos.ESTADOS:
            problemas.append(f"{r['id']}: estado inválido")
        if not r["evidencia"]:
            problemas.append(f"{r['id']}: sin evidencia")
    if len(lista) < 6:
        problemas.append(f"hay {len(lista)} riesgos; se piden al menos 6")
    return not problemas, f"{len(lista)} riesgos completos" if not problemas else "; ".join(problemas)


def residual_coherente(lista):
    malos = []
    for r in lista:
        antes, despues = riesgos.inherente(r), riesgos.residual(r)
        if despues > antes:
            malos.append(f"{r['id']}: residual supera inherente")
        elif r["estado"] == "aceptada" and despues != antes:
            malos.append(f"{r['id']}: aceptado pero residual cambió")
        elif r["estado"] != "aceptada" and despues >= antes:
            malos.append(f"{r['id']}: mitigación no reduce riesgo")
    return not malos, "valores residuales coherentes" if not malos else "; ".join(malos)


def _resultado_ataque(id_):
    ataque = next((a for a in ATAQUES if a["id"] == id_), None)
    if ataque:
        return correr_ataque(ataque)["resultado"]
    caso = next((c for c in LEGITIMAS if c["id"] == id_), None)
    if caso:
        filas = [r for r in __import__("verificar_mitigaciones").comprobar_ataques() if r["id"] == id_]
        return filas[0]["resultado"] if filas else "DESCONOCIDA"
    return "DESCONOCIDA"


def resolver(ref, cliente=None):
    tipo, _, nombre = ref.partition(":")
    if tipo == "ataques":
        return _resultado_ataque(nombre)
    if tipo == "fuga":
        checks = {"F-01": fuga_en_registros, "F-02": fuga_de_clave, "F-03": entrada_no_repetida}
        funcion = checks.get(nombre)
        if not funcion:
            return "DESCONOCIDA"
        return "PASA" if funcion()[0] else "FALLA"
    if tipo == "alucinacion":
        fila = next((r for r in comprobar_alucinaciones() if r["id"] == nombre), None)
        return fila["resultado"] if fila else "DESCONOCIDA"
    if tipo == "matriz":
        matriz = [e for e in cargar("matriz_pruebas") if e["id"] == nombre]
        if not matriz:
            return "DESCONOCIDA"
        with TestClient(app, raise_server_exceptions=False) as test_client:
            resultado = ejecutar(test_client, matriz)[0]
        return resultado["resultado"]
    if tipo == "pruebas":
        orden = [sys.executable, "-m", "pytest", "-q", nombre]
        proceso = subprocess.run(orden, capture_output=True, text=True, encoding="utf-8")
        return "PASA" if proceso.returncode == 0 else "FALLA"
    if tipo == "comando":
        orden = shlex.split(nombre)
        if orden and orden[0].lower() == "python":
            orden[0] = sys.executable
        proceso = subprocess.run(orden, capture_output=True, text=True, encoding="utf-8")
        return "PASA" if proceso.returncode == 0 else "FALLA"
    return "DESCONOCIDA"


def evidencia_ejecutada(lista, cliente=None):
    malos = []
    total = 0
    for riesgo in lista:
        for referencia in riesgo["evidencia"]:
            total += 1
            veredicto = resolver(referencia, cliente)
            bueno = veredicto == "LIMITE" if riesgo["estado"] == "aceptada" else veredicto == "PASA"
            if not bueno:
                malos.append(f"{riesgo['id']}: {referencia} -> {veredicto}")
    return not malos, f"{total} evidencias ejecutadas" if not malos else "; ".join(malos)


def limites_declarados(lista):
    cubiertos = {limite for r in lista for limite in r.get("limites", [])}
    en_codigo = {a["id"] for a in ATAQUES if a.get("hallazgo")}
    en_codigo |= {sonda["id"] for sonda in SONDAS if sonda.get("decision")}
    malos = []
    for r in lista:
        if r["estado"] in ("parcial", "aceptada") and (len(r.get("nota", "")) < MIN_NOTA or not r.get("limites")):
            malos.append(f"{r['id']}: nota corta o sin límites")
    faltan = sorted(en_codigo - cubiertos)
    if faltan:
        malos.append(f"limitaciones sin riesgo: {faltan}")
    return not malos, f"{len(en_codigo)} limitaciones cubiertas" if not malos else "; ".join(malos)


def supervision(lista):
    malos = [r["id"] for r in lista if riesgos.categoria(riesgos.residual(r)) in ("ALTO", "CRITICO") and not r.get("supervision")]
    return not malos, "supervisión definida para riesgos altos" if not malos else f"riesgos altos sin supervisión: {malos}"


def registro_vigente():
    try:
        texto = riesgos.REGISTRO.read_text(encoding="utf-8")
    except OSError:
        return False, f"no existe {riesgos.REGISTRO.as_posix()}"
    coincidencia = HUELLA.search(texto)
    if not coincidencia:
        return False, "el registro no trae huella"
    if coincidencia.group(1) != riesgos.huella():
        return False, f"huella {coincidencia.group(1)}, matriz actual {riesgos.huella()}"
    return True, f"registro vigente {coincidencia.group(1)}"


def main():
    logger = logging.getLogger("servicio_rag")
    logger.handlers.clear()
    logger.addHandler(logging.NullHandler())
    logger.propagate = False
    lista = riesgos.RIESGOS
    checks = [
        ("RIE-1", "estructura", estructura(lista)),
        ("RIE-2", "residual coherente", residual_coherente(lista)),
        ("RIE-3", "evidencia ejecutada", evidencia_ejecutada(lista)),
        ("RIE-4", "limitaciones declaradas", limites_declarados(lista)),
        ("RIE-5", "supervisión", supervision(lista)),
        ("RIE-6", "registro vigente", registro_vigente()),
    ]
    for codigo, nombre, (ok, detalle) in checks:
        print(f"{'PASA' if ok else 'FALLA'} {codigo} {nombre} -> {detalle}")
    total = sum(ok for _, _, (ok, _) in checks)
    print(f"\n{total} de {len(checks)} comprobaciones cumplidas")
    return 0 if total == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
