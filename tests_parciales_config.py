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
        "if seguridad.detectar_inyeccion(texto):",
        "if False and seguridad.detectar_inyeccion(texto):",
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
        'return any(x in texto for x in ("proximo concierto", "proxima fecha", "proximo show", "cuando tocan"))',
        "return False", "tests/parciales/test_logica.py",
    ),
    "Contratos": (
        "servicio/contratos.py", 'extra="forbid"', 'extra="ignore"',
        "tests/parciales/test_contratos.py",
    ),
}
