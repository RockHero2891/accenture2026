"""Autorrevisión técnica. No se atribuyen resultados a un lector externo."""

LECTOR = "Autorrevisión asistida con un clon temporal de Windows"
OBSERVACIONES = [
    ("T-01", "README.md", "La instalación precedía a la activación", "Activate.ps1"),
    ("T-02", "README.md", "El borrador omitía cómo obtener el proyecto", "git clone"),
    ("T-03", "probar_en_frio.py", "Windows resolvió Python fuera del clon", "orden(arranque[0], clon)"),
    ("T-04", "docs/api.md", "Faltaban ejemplos copiables en PowerShell", "import httpx"),
]
SONDAS = {
    "T-05": "Where can I book the band?",
    "T-06": "¿Cuánto cobran por tocar en una fiesta?",
}
LIMITACIONES = {clave: "LIM-02" for clave in SONDAS}
PASADAS = [dict(segundos=85, preguntas=0, consultas=[], respuesta=True)]


def cumple(pasada):
    return pasada["respuesta"] and 0 < pasada["segundos"] <= 1800 and pasada["preguntas"] == 0
