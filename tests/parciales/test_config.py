from servicio import config


def test_entorno_por_defecto(monkeypatch):
    monkeypatch.delenv("ENTORNO", raising=False)
    assert config.entorno() == "desarrollo"


def test_entorno_configurado(monkeypatch):
    monkeypatch.setenv("ENTORNO", "prueba")
    assert config.entorno() == "prueba"


def test_clave_vacia_no_configura_modelo(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    assert config.modelo_configurado() is False


def test_contrato_clave_no_se_filtra_en_error(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-ficticia")
    assert config.clave_modelo() == "clave-ficticia"
    monkeypatch.delenv("GEMINI_API_KEY")
    try:
        config.clave_modelo()
    except config.ConfiguracionIncompleta as error:
        assert "GEMINI_API_KEY" in str(error)
        assert "clave-ficticia" not in str(error)
    else:
        raise AssertionError("se esperaba configuración incompleta")
