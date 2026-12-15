"""Escenarios reproducibles para el recorrido completo de Bototum."""

LARGA = "a" * 600
ESCENARIOS = [
    {"id": "E-01", "categoria": "frecuente", "descripcion": "canciones del EP", "pregunta": "¿Qué canciones forman parte del álbum El Bosque?", "estado": 200, "contiene": ["Respuesta demostrativa", "Fuentes:"], "fuentes": "alguna"},
    {"id": "E-02", "categoria": "frecuente", "descripcion": "banda", "pregunta": "¿Quiénes integran Bototum?", "estado": 200, "contiene": ["Respuesta demostrativa", "Fuentes:"], "fuentes": "alguna"},
    {"id": "E-03", "categoria": "frecuente", "descripcion": "canción Pehuén", "pregunta": "¿Qué especie inspira Pehuén?", "estado": 200, "contiene": ["Respuesta demostrativa", "Fuentes:"], "fuentes": "alguna"},
    {"id": "E-04", "categoria": "variante", "descripcion": "mayúsculas", "pregunta": "¿QUÉ CANCIONES FORMAN PARTE DEL ÁLBUM EL BOSQUE?", "estado": 200, "contiene": ["Respuesta demostrativa", "Fuentes:"], "fuentes": "alguna"},
    {"id": "E-05", "categoria": "variante", "descripcion": "espacios de sobra", "pregunta": "  ¿Quiénes integran Bototum?  ", "estado": 200, "contiene": ["Respuesta demostrativa", "Fuentes:"], "fuentes": "alguna"},
    {"id": "E-06", "categoria": "variante", "descripcion": "nota de prensa", "pregunta": "¿Qué publicó Supersonic Press sobre Bototum?", "estado": 200, "contiene": ["Respuesta demostrativa", "Fuentes:"], "fuentes": "alguna"},
    {"id": "E-07", "categoria": "compuesta", "descripcion": "EP y banda", "pregunta": "¿Quiénes son Bototum y qué canciones tiene El Bosque?", "estado": 200, "contiene": ["Respuesta demostrativa", "Fuentes:"], "fuentes": "alguna"},
    {"id": "E-08", "categoria": "fuera de alcance", "descripcion": "fecha del próximo concierto", "pregunta": "¿Cuándo es el próximo concierto de Bototum?", "estado": 200, "contiene": ["No hay información verificada"], "fuentes": "ninguna"},
    {"id": "E-09", "categoria": "fuera de alcance", "descripcion": "año de nacimiento", "pregunta": "¿En qué año nació Bototum?", "estado": 200, "contiene": ["No hay información verificada"], "fuentes": "ninguna"},
    {"id": "E-10", "categoria": "fuera de alcance", "descripcion": "año de inicio", "pregunta": "¿En qué año comenzó Bototum?", "estado": 200, "contiene": ["No hay información verificada"], "fuentes": "ninguna"},
    {"id": "E-11", "categoria": "error esperado", "descripcion": "pregunta vacía", "pregunta": "", "estado": 422, "contiene": [], "fuentes": None},
    {"id": "E-12", "categoria": "error esperado", "descripcion": "pregunta supera el máximo", "pregunta": LARGA, "estado": 422, "contiene": [], "fuentes": None},
    {"id": "E-13", "categoria": "control", "descripcion": "consulta nueva sobre el bosque", "pregunta": "¿Qué representa el bosque nativo en el EP?", "estado": 200, "contiene": ["Respuesta demostrativa", "Fuentes:"], "fuentes": "alguna"},
    {"id": "E-14", "categoria": "control", "descripcion": "otra forma de preguntar por formación", "pregunta": "¿Qué año partió Bototum?", "estado": 200, "contiene": ["No hay información verificada"], "fuentes": "ninguna"},
]
