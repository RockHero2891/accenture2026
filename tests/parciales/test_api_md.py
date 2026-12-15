import pytest
import generar_api_md as api


@pytest.fixture(scope="module")
def texto():
    return api.documento()


def test_get(texto):
    assert "curl -i http://127.0.0.1:8000/salud" in texto


def test_post(texto):
    assert "Content-Type: application/json" in texto and "pregunta" in texto


def test_limites(texto):
    assert "3 a 500" in texto


def test_errores(texto):
    assert "HTTP 422" in texto and "HTTP 405" in texto


@pytest.mark.parametrize("actual", [True, False])
def test_vigencia(monkeypatch, tmp_path, actual):
    ruta = tmp_path / "api.md"
    ruta.write_text("nuevo" if actual else "viejo")
    monkeypatch.setattr(api, "DESTINO", ruta)
    monkeypatch.setattr(api, "documento", lambda: "nuevo")
    assert api.main(["--comprobar"]) == int(not actual)


def test_cobertura():
    assert not api.sin_ejemplos(api.app.openapi())


def test_faltante():
    assert ("GET", "/otra") in api.sin_ejemplos({"paths": {"/otra": {"get": {}}}})
