"""Defectos acotados que el autoverificador inyecta en copias temporales."""

DEFECTOS = {
    "Configuración": ("servicio/config.py", "if not clave:", "if False:", "tests/parciales/test_config.py"),
    "Carga del corpus": ("src/indexar_corpus.py", "if not registros:", "if registros is None:", "tests/parciales/test_corpus.py"),
    "Recuperación": (
        "servicio/cadena.py", 'todos = vectorstore.get(include=["documents", "metadatas"])',
        'todos = vectorstore.get(include=["metadatas"])', "tests/parciales/test_recuperar.py",
    ),
    "Contexto y prompt": (
        "servicio/cadena.py", 'f"[{indice}] Fuente:', 'f"Fuente:', "tests/parciales/test_contexto.py",
    ),
    "Filtro documental": (
        "servicio_rag.py",
        "if any(re.search(patron, texto, re.IGNORECASE) for patron in PATRONES_SOSPECHOSOS):",
        "if False and any(re.search(patron, texto, re.IGNORECASE) for patron in PATRONES_SOSPECHOSOS):",
        "tests/parciales/test_documentos.py",
    ),
    "Interpretación del modelo": (
        "servicio/cadena.py",
        "indices = sorted({indice for indice in indices if 1 <= indice <= cantidad_documentos})",
        "indices = []", "tests/parciales/test_modelo.py",
    ),
    "Empaquetado y abstención": (
        "servicio/cadena.py", "if not abstencion and not indices:", "if False:",
        "tests/parciales/test_empaquetar.py",
    ),
    "Regla simulada sin respaldo": (
        "servicio/logica.py",
        'return "año" in normalizada and any(verbo in normalizada for verbo in verbos)',
        "return False", "tests/parciales/test_logica.py",
    ),
    "Contratos": (
        "servicio/contratos.py", 'extra="forbid"', 'extra="ignore"',
        "tests/parciales/test_contratos.py",
    ),
}
