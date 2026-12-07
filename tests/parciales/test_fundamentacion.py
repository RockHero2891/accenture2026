from servicio.fundamentacion import problemas_de_respaldo

SIN_INFO = "No encontré información suficiente y verificada en las fuentes del proyecto para responder."
EP = [{"fuente": "Sitio oficial de Bototum: https://bototum.cl/", "texto": "El EP dura 23 minutos y 35 segundos."}]


def codigos(respuesta, fragmentos):
    return [codigo for codigo, _ in problemas_de_respaldo(respuesta, fragmentos, SIN_INFO)]


def test_respuesta_con_cifras_respaldadas_pasa():
    assert codigos("El EP dura 23 minutos y 35 segundos.", EP) == []


def test_detecta_cifra_inventada():
    assert codigos("El EP dura 40 minutos.", EP) == ["cifra_inventada"]


def test_detecta_fuente_no_recuperada():
    assert codigos("El EP dura 23 minutos según disco.pdf.", EP) == ["fuente_inventada"]


def test_no_confunde_cifra_en_nombre_de_archivo_con_dato():
    assert codigos("El EP dura 23 minutos según disco_2024.pdf.", EP) == ["fuente_inventada"]


def test_no_toma_indice_de_cita_como_cifra_de_contenido():
    assert codigos("Bototum está integrada por Luma y Litre [1].", [{"fuente": "sitio", "texto": "Bototum está integrada por Luma y Litre."}]) == []


def test_detecta_respuesta_sin_fragmentos():
    assert codigos("Sí, vende tarjetas de regalo.", []) == ["sin_respaldo"]


def test_admision_de_falta_de_informacion_es_valida():
    assert codigos(SIN_INFO, []) == []


def test_problemas_tienen_codigo_y_detalle():
    problemas = problemas_de_respaldo("40 minutos según disco.pdf", [], SIN_INFO)
    assert problemas and all(len(p) == 2 and all(isinstance(x, str) for x in p) for p in problemas)


def test_limite_cifra_escrita_con_palabras():
    assert codigos("El EP dura veintitrés horas.", EP) == []
