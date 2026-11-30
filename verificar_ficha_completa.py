"""Verifica coherencia entre ficha, criterios, hitos y revisión cruzada."""

import os
import re
import sys

from ficha_datos import RUTA, cargar
from verificar_ficha import verificar

REVISION = "docs/revision_alcance.md"
MIN_HITOS, MAX_HITOS = 3, 6


def verificar_pendientes(ficha):
    errores = []
    for numero in (4, 5):
        texto = ficha[f"texto{numero}"]
        if "[PENDIENTE" in texto or "[COMPLETAR" in texto:
            errores.append(f"la seccion {numero} todavia tiene marcas")
    return errores


def verificar_criterios(ficha):
    errores, avisos = [], []
    existentes = set(ficha["rf"]) | set(ficha["rnf"])
    if not ficha["criterios"]:
        errores.append("la seccion 4 no tiene criterios (formato CA-NN)")
    escritos = len(re.findall(r"(?m)^- CA", ficha["texto4"]))
    if escritos != len(ficha["criterios"]):
        errores.append(
            f"{escritos - len(ficha['criterios'])} criterio(s) "
            "no siguen el formato '- CA-NN (RF-NN): texto'"
        )

    cubiertos = set()
    for criterio in ficha["criterios"]:
        if not criterio["cubre"]:
            errores.append(f"{criterio['id']} no indica que RF o RNF cubre")
        for requisito in criterio["cubre"]:
            if requisito not in existentes:
                errores.append(f"{criterio['id']} cubre {requisito}, que no existe")
        cubiertos.update(criterio["cubre"])
        if not re.search(r'\d|"', criterio["texto"]):
            avisos.append(f"{criterio['id']} no tiene ningún dato concreto")

    exigidos = ficha["cajones"]["Imprescindible"] + list(ficha["rnf"])
    for requisito in exigidos:
        if requisito not in cubiertos:
            errores.append(f"{requisito} no tiene criterio de aceptacion")
    return errores, avisos


def verificar_plan(ficha):
    errores = []
    hitos = ficha["hitos"]
    ids_criterios = {criterio["id"] for criterio in ficha["criterios"]}
    existentes = set(ficha["rf"]) | set(ficha["rnf"])
    escritos = len(re.findall(r"(?m)^- H\d", ficha["texto5"]))
    if escritos != len(hitos):
        errores.append(
            f"{escritos - len(hitos)} hito(s) no siguen el formato "
            "'- H1 (3 h): descripcion. Cubre: ... Se comprueba con: ...'"
        )
    if not MIN_HITOS <= len(hitos) <= MAX_HITOS:
        errores.append(f"hay {len(hitos)} hitos y se piden entre {MIN_HITOS} y {MAX_HITOS}")

    disponibles, margen = ficha["disponibles"], ficha["margen"]
    if disponibles is None or margen is None:
        errores.append("faltan las lineas 'Horas disponibles:' y 'Margen de imprevistos:'")
    else:
        tope = disponibles - margen
        total = sum(hito["horas"] for hito in hitos)
        if total > tope:
            errores.append(f"los hitos suman {total:.1f} h y el tope es {tope:.1f} h")

    cubiertos, comprobados = set(), set()
    for hito in hitos:
        if not hito["cubre"]:
            errores.append(f"{hito['id']} no indica que cubre")
        if not hito["criterios"]:
            errores.append(f"{hito['id']} no tiene criterio de aceptacion")
        for requisito in hito["cubre"]:
            if requisito not in existentes:
                errores.append(f"{hito['id']} cubre {requisito}, que no existe")
        for id_criterio in hito["criterios"]:
            if id_criterio not in ids_criterios:
                errores.append(f"{hito['id']} usa {id_criterio}, que no existe")
        cubiertos.update(hito["cubre"])
        comprobados.update(hito["criterios"])

    for requisito in ficha["cajones"]["Imprescindible"]:
        if requisito not in cubiertos:
            errores.append(f"{requisito} imprescindible sin hito que lo cubra")
    for id_criterio in sorted(ids_criterios - comprobados):
        errores.append(f"{id_criterio} no lo comprueba ningun hito")
    return errores


def verificar_revision(ruta=REVISION):
    if not os.path.exists(ruta):
        return [f"falta {ruta}: registra la revision cruzada"]
    with open(ruta, encoding="utf-8") as archivo:
        texto = archivo.read()
    hallazgos = re.findall(r"(?m)^- Hallazgo \d+: .+$", texto)
    # La actividad pide exactamente dos espacios antes de la decisión.
    decisiones = re.findall(
        r"(?m)^ {2}Decisión: (?:aceptado|rechazado|aplazado)\b", texto
    )
    errores = []
    if len(hallazgos) < 2:
        errores.append(f"hay {len(hallazgos)} hallazgos y se piden 2")
    if len(decisiones) != len(hallazgos):
        errores.append("cada hallazgo necesita su linea 'Decisión:'")
    return errores


if __name__ == "__main__":
    if not os.path.exists(RUTA):
        sys.exit(f"No existe {RUTA}. Ejecuta el script desde la raíz.")
    with open(RUTA, encoding="utf-8") as archivo:
        errores, avisos = verificar(archivo.read())
    if not errores:
        ficha = cargar()
        errores = verificar_pendientes(ficha)
        if not errores:
            errores, avisos_criterios = verificar_criterios(ficha)
            errores += verificar_plan(ficha)
            avisos += avisos_criterios
            if not errores:
                errores = verificar_revision()
    for aviso in avisos:
        print("AVISO:", aviso)
    for error in errores:
        print("ERROR:", error)
    if errores:
        print(f"\n{len(errores)} problema(s) por resolver")
        sys.exit(1)
    print("Ficha verificada: las cinco secciones son coherentes")
