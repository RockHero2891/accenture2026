"""Lee la ficha funcional y expone sus datos estructurados para revisión."""

import re

from verificar_ficha import RUTA, leer_secciones

NUMERO = r"(\d+(?:[.,]\d+)?)"


def a_numero(texto):
    return float(texto.replace(",", "."))


def cargar(ruta=RUTA):
    with open(ruta, encoding="utf-8") as archivo:
        secciones = leer_secciones(archivo.read())

    requerimientos = secciones[2][1]
    cuerpo4 = secciones.get(4, ("", ""))[1]
    cuerpo5 = secciones.get(5, ("", ""))[1]
    ficha = {
        "rf": dict(re.findall(r"(?m)^- (RF-\d{2}): (.+)$", requerimientos)),
        "rnf": dict(re.findall(r"(?m)^- (RNF-\d{2}): (.+)$", requerimientos)),
        "cajones": {},
        "criterios": [],
        "hitos": [],
        "texto4": cuerpo4,
        "texto5": cuerpo5,
    }

    for nombre in ("Imprescindible", "Deseable", "Fuera de alcance"):
        coincidencia = re.search(rf"(?m)^{nombre}:\s*(.*)$", requerimientos)
        ficha["cajones"][nombre] = (
            re.findall(r"RF-\d{2}", coincidencia.group(1))
            if coincidencia
            else []
        )

    # El patrón de la lección estaba incompleto; esta forma captura el
    # identificador dentro de paréntesis que exige el formato de la actividad.
    patron_criterio = r"(?m)^- (CA-\d{2}) \(([^)]+)\): (.+)$"
    for id_criterio, cubre, texto in re.findall(patron_criterio, cuerpo4):
        ficha["criterios"].append(
            {
                "id": id_criterio,
                "cubre": re.findall(r"RNF?\-\d{2}|RF-\d{2}", cubre),
                "texto": texto,
            }
        )

    for clave, etiqueta in (
        ("disponibles", "Horas disponibles"),
        ("margen", "Margen de imprevistos"),
    ):
        coincidencia = re.search(rf"(?m)^{etiqueta}:\s*{NUMERO} h", cuerpo5)
        ficha[clave] = a_numero(coincidencia.group(1)) if coincidencia else None

    patron_hito = rf"(?m)^- (H\d+) \({NUMERO} h\): (.+)$"
    for id_hito, horas, resto in re.findall(patron_hito, cuerpo5):
        coincidencia = re.search(r"Cubre:(.*?)Se comprueba con:(.*)$", resto)
        ficha["hitos"].append(
            {
                "id": id_hito,
                "horas": a_numero(horas),
                "cubre": re.findall(r"RNF?\-\d{2}|RF-\d{2}", coincidencia.group(1))
                if coincidencia
                else [],
                "criterios": re.findall(r"CA-\d{2}", coincidencia.group(2))
                if coincidencia
                else [],
            }
        )
    return ficha
