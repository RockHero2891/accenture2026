"""Pesos y criterios de Skillnest, U3.7. La evaluación humana queda pendiente."""
UMBRAL = 60
CRITERIOS = [
    ("Problema, requerimientos y arquitectura", 10, "ficha decisiones"),
    ("Funcionamiento de extremo a extremo", 25, "frio demo stack ejecucion"),
    ("IA, orquestación y RAG", 15, "mitigaciones ia"),
    ("FastAPI y Docker", 15, "servicio api_md dockerfile compose"),
    ("Calidad y pruebas", 10, "pytest matriz parciales"),
    ("Seguridad, riesgos y trazabilidad", 10, "riesgos secretos registro"),
    ("Documentación técnica", 5, "readme transferencia"),
    ("Demostración técnica", 10, "guion demo respaldo"),
]
NO_COMPENSABLES = {"NC-1": "frio demo stack ejecucion", "NC-2": "servicio", "NC-4": "secretos"}
ENTREGABLES = """Dockerfile compose.yaml servicio/main.py interfaz/main.py README.md
docs/matriz_pruebas.md docs/matriz_riesgos.md ensayo_demo.py docs/demo_respaldo.md
docs/defensa.md docs/video.md""".split()
