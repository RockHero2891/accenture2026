"""Reglas mecánicas que detectan algunas respuestas sin respaldo."""

import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)", re.I)
CITAS = re.compile(r"\[\s*\d+\s*\]")


def _texto(fragmento):
    if isinstance(fragmento, dict):
        return str(fragmento.get("texto", fragmento.get("contenido", "")))
    return str(getattr(fragmento, "page_content", ""))


def _fuente(fragmento):
    if isinstance(fragmento, dict):
        return str(fragmento.get("fuente", ""))
    return str(getattr(fragmento, "metadata", {}).get("fuente", ""))


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion):
    """Devuelve códigos y detalles; no pretende comprender paráfrasis."""
    problemas = []
    if not fragmentos and respuesta != sin_informacion:
        problemas.append(("sin_respaldo", "responde sin fragmentos recuperados"))
    apoyo = " ".join(_texto(f) for f in fragmentos)
    cifras_apoyo = set(CIFRAS.findall(apoyo))
    sin_nombres = DOCUMENTOS.sub("", respuesta)
    sin_citas = CITAS.sub("", sin_nombres)
    for cifra in dict.fromkeys(CIFRAS.findall(sin_citas)):
        if cifra not in cifras_apoyo:
            problemas.append(("cifra_inventada", f"{cifra} no aparece en el apoyo"))
    fuentes = {_fuente(f) for f in fragmentos}
    for nombre in dict.fromkeys(DOCUMENTOS.findall(respuesta)):
        if nombre not in fuentes:
            problemas.append(("fuente_inventada", f"{nombre} no se recuperó"))
    return problemas
