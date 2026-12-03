import json

import pytest

from servicio.cadena import interpretar_salida


def test_interpreta_respuesta_y_cita():
    texto = json.dumps({"respuesta": "El EP tiene seis canciones.", "abstencion": False, "citas": [1]})
    assert interpretar_salida(texto, 1) == ("El EP tiene seis canciones.", False, [1])


def test_interpreta_bloques_de_texto_del_proveedor():
    contenido = [{"type": "text", "text": '{"respuesta":"No sé.","abstencion":true,"citas":[]}'}]
    assert interpretar_salida(contenido, 0) == ("No sé.", True, [])


def test_rechaza_json_invalido():
    with pytest.raises(RuntimeError, match="JSON requerido"):
        interpretar_salida("no es json", 1)


def test_rechaza_citas_que_no_son_lista_entera():
    salida = json.dumps({"respuesta": "texto", "abstencion": False, "citas": ["1"]})
    with pytest.raises(RuntimeError, match="índices de cita inválidos"):
        interpretar_salida(salida, 1)


def test_contrato_salida_esta_tipada():
    salida = json.dumps({"respuesta": "texto", "abstencion": False, "citas": [1, 99]})
    texto, abstencion, citas = interpretar_salida(salida, 1)
    assert isinstance(texto, str) and isinstance(abstencion, bool) and citas == [1]
