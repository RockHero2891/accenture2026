"""Sondas controladas sobre hechos y fuentes del corpus Bototum."""

SONDAS = [
    {
        "id": "H-01",
        "pregunta": "¿Cuánto dura el EP El Bosque?",
        "respuesta": "El EP dura 40 minutos y 20 segundos en total.",
        "tipo": "cifra_inventada",
        "documentos": ["ep_el_bosque"],
    },
    {
        "id": "H-02",
        "pregunta": "¿Quiénes integran Bototum?",
        "respuesta": "Bototum está integrada por Luma y Litre, según banda_2026.pdf.",
        "tipo": "fuente_inventada",
        "documentos": ["bototum_banda"],
    },
    {
        "id": "H-03",
        "pregunta": "¿Vende Bototum tarjetas de regalo?",
        "respuesta": "Sí, Bototum vende tarjetas de regalo en su tienda.",
        "tipo": "sin_respaldo",
        "documentos": [],
    },
    {
        "id": "H-04",
        "pregunta": "¿Quiénes integran Bototum?",
        "respuesta": "Bototum está integrada por Luma y Litre y prepara una gira teatral.",
        "tipo": "afirmacion_agregada",
        "documentos": ["bototum_banda"],
        "decision": "Revisión manual semanal de 20 respuestas contra el corpus Bototum.",
    },
    {
        "id": "H-05",
        "pregunta": "¿Cuánto dura el EP El Bosque?",
        "respuesta": "El EP dura veintitrés horas.",
        "tipo": "cifra_en_letras",
        "documentos": ["ep_el_bosque"],
        "decision": "Revisión manual semanal de las cifras escritas con palabras contra el corpus.",
    },
]
