"""Casos HTTP del servicio informativo de Bototum para el Bloque 36."""

LARGA = "a" * 600
CASOS = [
    {
        "id": "V-01",
        "descripcion": "CA-01/02: consulta del EP con su fuente oficial",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Qué canciones forman parte del álbum El Bosque?"},
        "estado": 200,
        "contiene": "Bototum · entrevista con Gabriel Muñoz · orden de los audios de la banda",
    },
    {
        "id": "V-02",
        "descripcion": "CA-03: pregunta sin respaldo, el servicio se abstiene",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Cuándo es el próximo concierto de Bototum?"},
        "estado": 200,
        "contiene": '"fuentes":[]',
    },
    {
        "id": "V-03",
        "descripcion": "CA-04: comprobación de salud",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": '"estado":"ok"',
    },
    {
        "id": "I-01",
        "descripcion": "falta el campo pregunta",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {},
        "estado": 422,
        "contiene": '"campo":"pregunta"',
    },
    {
        "id": "I-02",
        "descripcion": "pregunta vacía",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": ""},
        "estado": 422,
        "contiene": "at least 3 characters",
    },
    {
        "id": "I-03",
        "descripcion": "pregunta con solo espacios",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "   "},
        "estado": 422,
        "contiene": "at least 3 characters",
    },
    {
        "id": "I-04",
        "descripcion": "pregunta de 600 caracteres",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": LARGA},
        "estado": 422,
        "contiene": "at most 500 characters",
    },
    {
        "id": "I-05",
        "descripcion": "pregunta con tipo incorrecto",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": 123},
        "estado": 422,
        "contiene": '"codigo":"entrada_invalida"',
    },
    {
        "id": "I-06",
        "descripcion": "cuerpo que no es JSON válido",
        "metodo": "POST",
        "ruta": "/consultas",
        "contenido": '{"pregunta": ',
        "estado": 422,
        "contiene": '"campo":"cuerpo"',
    },
    {
        "id": "I-07",
        "descripcion": "ruta inexistente",
        "metodo": "GET",
        "ruta": "/ruta-inexistente",
        "estado": 404,
        "contiene": '"codigo":"no_encontrado"',
    },
    {
        "id": "I-08",
        "descripcion": "método no permitido para consultas",
        "metodo": "GET",
        "ruta": "/consultas",
        "estado": 405,
        "contiene": '"codigo":"metodo_no_permitido"',
    },
]


def ejecutar_caso(cliente, caso):
    """Envía un caso con cualquier cliente que implemente .request()."""
    if "contenido" in caso:
        respuesta = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        respuesta = cliente.request(
            caso["metodo"], caso["ruta"], json=caso.get("json")
        )
    ok = respuesta.status_code == caso["estado"] and caso["contiene"] in respuesta.text
    return ok, respuesta.status_code, respuesta.text
