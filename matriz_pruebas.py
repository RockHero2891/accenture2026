"""Matriz de Pruebas del servicio informativo de Bototum (Bloque 42).

Los resultados esperados se derivan de docs/ficha_diseno_funcional.md y del
contrato de la API. Se ejecuta en memoria, en modo simulado y sin Gemini.
"""

FUENTE_OFICIAL = "Bototum · entrevista con Gabriel Muñoz · orden de los audios de la banda"

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "consulta factual con mayusculas y espacios sobrantes",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "  ¿QUÉ CANCIONES FORMAN PARTE DEL ÁLBUM EL BOSQUE?  "},
        },
        "esperado": {
            "estado": 200,
            "respuesta_contiene": ["Respuesta demostrativa"],
            "fuentes_contiene": [FUENTE_OFICIAL],
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo pregunta",
        "peticion": {"metodo": "POST", "ruta": "/consultas", "json": {}},
        "esperado": {"estado": 422, "contiene": ["pregunta"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "pregunta con un caracter sobre el maximo permitido",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "a" * 501},
        },
        "esperado": {"estado": 422, "contiene": ["500"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-04",
        "tipo": "borde",
        "escenario": "pregunta factual cuyo dato no esta respaldado por el corpus",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Cuándo es el próximo concierto de Bototum?"},
        },
        "esperado": {
            "estado": 200,
            "respuesta_contiene": ["No hay información verificada"],
            "fuentes": [],
        },
        "cubre": ["RF-03", "CA-03"],
    },
    {
        "id": "MP-05",
        "tipo": "valido",
        "escenario": "comprobacion HTTP de salud del servicio en memoria",
        "peticion": {"metodo": "GET", "ruta": "/salud"},
        "esperado": {"estado": 200, "contiene": ['"estado":"ok"']},
        # La actividad ejecuta en memoria: esto verifica /salud, no el
        # empaquetado ni el arranque real en Docker descritos por RF-04/CA-04.
        "cubre": ["RF-04", "CA-04"],
        "limitacion_cobertura": "La ejecucion en memoria no comprueba Docker.",
    },
    {
        "id": "MP-06",
        "tipo": "invalido",
        "escenario": "pregunta de cinco espacios debe rechazarse tras recortar",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "     "},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta"]},
        "cubre": ["RF-01"],
    },
]
