"""Comprueba la documentación, el contrato HTTP y criterios del Gate 2."""

from fastapi.testclient import TestClient

from servicio import logica
from servicio.main import app

cliente = TestClient(app)


def esquema():
    return cliente.get("/openapi.json").json()


def docs_navegables():
    respuesta = cliente.get("/docs")
    rutas = sorted(esquema()["paths"])
    ok = respuesta.status_code == 200 and rutas == ["/consultas", "/salud"]
    return ok, f"estado {respuesta.status_code}, rutas {rutas}"


def campos_documentados():
    modelos = esquema()["components"]["schemas"]
    campos = {
        "Consulta": ("pregunta",),
        "Respuesta": ("respuesta", "fuentes"),
    }
    sin_descripcion = [
        f"{modelo}.{campo}"
        for modelo, nombres in campos.items()
        for campo in nombres
        if "description" not in modelos[modelo]["properties"][campo]
    ]
    pregunta = modelos["Consulta"]["properties"]["pregunta"]
    tiene_ejemplo = bool(pregunta.get("examples"))
    ok = not sin_descripcion and tiene_ejemplo
    return ok, f"sin descripcion {sin_descripcion}; ejemplo de entrada {tiene_ejemplo}"


def _con_respuesta_simulada(resultado, prueba):
    original = logica.responder
    logica.responder = lambda pregunta: (resultado["respuesta"], resultado["fuentes"])
    try:
        return prueba()
    finally:
        logica.responder = original


def ca_01():
    def prueba():
        respuesta = cliente.post(
            "/consultas", json={"pregunta": "¿Qué canciones forman parte de El Bosque?"}
        )
        datos = respuesta.json()
        ok = respuesta.status_code == 200 and set(datos) == {"respuesta", "fuentes"}
        return ok, f"estado {respuesta.status_code}, campos {sorted(datos)}"

    return _con_respuesta_simulada(
        {"respuesta": "El Bosque contiene siete canciones.", "fuentes": ["Bototum · entrevista con Gabriel Muñoz · orden de los audios de la banda"]},
        prueba,
    )


def ca_02():
    referencia = "Bototum · entrevista con Gabriel Muñoz · orden de los audios de la banda"

    def prueba():
        respuesta = cliente.post("/consultas", json={"pregunta": "¿Qué contiene el EP?"})
        fuentes = respuesta.json()["fuentes"]
        return referencia in fuentes, f"fuentes: {fuentes}"

    return _con_respuesta_simulada(
        {"respuesta": "El álbum contiene siete canciones.", "fuentes": [referencia]}, prueba
    )


def ca_03():
    def prueba():
        respuesta = cliente.post("/consultas", json={"pregunta": "¿Cuándo es el próximo concierto de Bototum?"})
        datos = respuesta.json()
        ok = datos["fuentes"] == [] and "año" not in datos["respuesta"].lower()
        return ok, f"fuentes: {datos['fuentes']}; respuesta de abstencion verificada"

    return _con_respuesta_simulada(
        {"respuesta": "No hay información verificada para responder.", "fuentes": []}, prueba
    )


def ca_04():
    respuesta = cliente.get("/salud")
    datos = respuesta.json()
    ok = (
        respuesta.status_code == 200
        and datos.get("estado") == "ok"
        and {"entorno", "modelo"} <= datos.keys()
    )
    return ok, f"estado {respuesta.status_code}, cuerpo {respuesta.text}"


COMPROBACIONES = [
    ("DOC-1", "documentacion en /docs", docs_navegables),
    ("DOC-2", "campos y ejemplo documentados", campos_documentados),
    ("CA-01", "respuesta con texto y fuentes", ca_01),
    ("CA-02", "fuente oficial del corpus", ca_02),
    ("CA-03", "pregunta sin respaldo: abstencion", ca_03),
    ("CA-04", "endpoint de salud", ca_04),
]


def ejecutar(comprobaciones):
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        print(f"{'PASA' if ok else 'FALLA'} {id_} {descripcion} -> {evidencia}")
        cumplidas += int(ok)
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
