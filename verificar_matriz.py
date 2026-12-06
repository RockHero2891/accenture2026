"""Comprueba seis reglas de integridad para la matriz y su registro."""

import argparse
import re
import sys
from pathlib import Path

from ejecutar_matriz import CLASIFICACIONES, cargar, huella

TIPOS = {"valido", "invalido", "borde"}
CAMPOS = ("id", "tipo", "escenario", "peticion", "esperado", "cubre")
FICHA = Path("docs/ficha_diseno_funcional.md")
REGISTRO = Path("docs/matriz_pruebas.md")
CODIGO = re.compile(r"\b(?:RF|RNF|CA)-\d{2}\b")
IMPRESCINDIBLE = re.compile(r"^Imprescindible: (.*)$", re.M)
HUELLA = re.compile(r"Huella de la matriz: ([0-9a-f]{12})")


def estructura(matriz):
    ids = [e.get("id") for e in matriz]
    faltan = [e.get("id", "?") for e in matriz if any(c not in e for c in CAMPOS)]
    tipos = {e.get("tipo") for e in matriz}
    ok = len(matriz) >= 4 and len(ids) == len(set(ids)) and not faltan and TIPOS <= tipos
    return ok, f"{len(matriz)} escenarios, campos e identificadores, tres tipos" if ok else f"faltan campos/tipos o hay IDs repetidos: {faltan}"


def esperado_claro(matriz):
    malos = [e.get("id", "?") for e in matriz if "estado" not in e.get("esperado", {}) or not (e["esperado"].get("contiene") or e["esperado"].get("respuesta_contiene") or "fuentes" in e["esperado"] or e["esperado"].get("fuentes_contiene"))]
    return not malos, "estado y contenido en cada esperado" if not malos else f"solo comprueba estado: {malos}"


def trazabilidad(matriz):
    texto = FICHA.read_text(encoding="utf-8")
    codigos = set(CODIGO.findall(texto))
    linea = IMPRESCINDIBLE.search(texto)
    if not linea:
        return False, "la ficha no declara los imprescindibles"
    exigidos = set(CODIGO.findall(linea.group(1)))
    usados = set()
    malos = []
    for caso in matriz:
        if not caso["cubre"]:
            malos.append(f"{caso['id']}: sin trazabilidad")
        for codigo in caso["cubre"]:
            usados.add(codigo)
            if codigo not in codigos:
                malos.append(f"{caso['id']}: {codigo} no figura en la ficha")
    sin = sorted(exigidos - usados)
    if sin:
        malos.append(f"imprescindibles sin escenario: {sin}")
    return not malos, f"{len(usados)} códigos; imprescindibles cubiertos" if not malos else "; ".join(malos)


def registro_vigente(matriz):
    if not REGISTRO.exists():
        return False, f"no existe {REGISTRO.as_posix()}"
    texto = REGISTRO.read_text(encoding="utf-8")
    coincidencia = HUELLA.search(texto)
    if not coincidencia:
        return False, "el registro no trae huella"
    actual = huella(matriz)
    if coincidencia.group(1) != actual:
        return False, f"huella {coincidencia.group(1)}, matriz actual {actual}"
    return True, f"registro vigente {actual}"


def fallas_clasificadas(matriz):
    # El verificador lee el registro ejecutado; ninguna falla abierta se acepta.
    texto = REGISTRO.read_text(encoding="utf-8") if REGISTRO.exists() else ""
    filas = [linea.split("|")[1:-1] for linea in texto.splitlines() if linea.startswith("|") and not linea.startswith("|---")]
    abiertas = []
    sin_clasificar = []
    for fila in filas:
        celdas = [celda.strip() for celda in fila]
        if len(celdas) != 9 or not celdas[0].startswith("MP-") or celdas[7] != "FALLA":
            continue
        abiertas.append(celdas[0])
        hallazgo = celdas[8]
        if not hallazgo.startswith("limitacion:") or len(hallazgo.split(":", 1)[1].strip()) < 20:
            sin_clasificar.append(celdas[0])
    if sin_clasificar:
        return False, f"fallas abiertas o sin decision: {sin_clasificar}"
    return True, "ninguna falla" if not abiertas else f"{len(abiertas)} limitacion(es) declarada(s)"


def sin_5xx(matriz):
    texto = REGISTRO.read_text(encoding="utf-8") if REGISTRO.exists() else ""
    fallos = []
    for linea in texto.splitlines():
        if not linea.startswith("|") or linea.startswith("|---"):
            continue
        celdas = [celda.strip() for celda in linea.split("|")[1:-1]]
        if len(celdas) == 9 and celdas[0].startswith("MP-"):
            estado = re.search(r"HTTP (\d{3})", celdas[5])
            if estado and estado.group(1).startswith("5"):
                fallos.append((celdas[0], estado.group(1)))
    return not fallos, "ningun escenario devolvio 5xx" if not fallos else f"respuestas 5xx: {fallos}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--matriz", default="matriz_pruebas")
    args = parser.parse_args()
    matriz = cargar(args.matriz)
    checks = [
        ("MAT-1", "estructura", estructura(matriz)),
        ("MAT-2", "esperado claro", esperado_claro(matriz)),
        ("MAT-3", "trazabilidad", trazabilidad(matriz)),
        ("MAT-4", "registro vigente", registro_vigente(matriz)),
        ("MAT-5", "fallas clasificadas", fallas_clasificadas(matriz)),
        ("MAT-6", "sin errores 5xx", sin_5xx(matriz)),
    ]
    for codigo, titulo, (ok, evidencia) in checks:
        print(f"{'PASA' if ok else 'FALLA'} {codigo} {titulo} -> {evidencia}")
    total = sum(ok for _, _, (ok, _) in checks)
    print(f"\n{total} de {len(checks)} comprobaciones cumplidas")
    return 0 if total == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
