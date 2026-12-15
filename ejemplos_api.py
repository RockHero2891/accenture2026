"""Ejemplos reproducibles sin credenciales."""

EJEMPLOS = [
    ("GET", "/salud", None, 200),
    ("POST", "/consultas", {"pregunta": "¿Quiénes son Luma y Litre?"}, 200),
    ("POST", "/consultas", {"pregunta": "¿Cuándo es el próximo concierto de Bototum?"}, 200),
    ("POST", "/consultas", {"pregunta": "a"}, 422),
    ("POST", "/consultas", {"question": "Bototum"}, 422),
    ("POST", "/consultas", {"pregunta": "¿En qué año se formó Bototum?"}, 200),
    ("GET", "/consultas", None, 405),
]
