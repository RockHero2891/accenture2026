from servicio.logica import pregunta_sin_respaldo


def test_detecta_pregunta_por_fecha_de_formacion():
    assert not pregunta_sin_respaldo("¿En qué año se formó Bototum?")


def test_detecta_variante_de_nacimiento():
    assert not pregunta_sin_respaldo("¿En qué año nació Bototum?")


def test_detecta_variante_de_inicio():
    assert not pregunta_sin_respaldo("¿En qué año comenzó Bototum?")


def test_detecta_variante_de_partida():
    assert not pregunta_sin_respaldo("¿Qué año partió Bototum?")


def test_no_marca_consulta_factual_como_sin_respaldo():
    assert not pregunta_sin_respaldo("¿Qué canciones forman parte del EP El Bosque?")


def test_no_abstiene_consulta_factual_que_nombra_bototum():
    assert not pregunta_sin_respaldo("¿Quiénes integran Bototum?")


def test_contrato_resultado_es_booleano():
    assert isinstance(pregunta_sin_respaldo("¿En qué año se formó la banda?"), bool)


def test_abstiene_consulta_por_concierto_sin_fecha_publicada():
    assert pregunta_sin_respaldo("¿Cuándo es el próximo concierto de Bototum?")
