from pathlib import Path
from medir_guion import medir


def test_guion():
    texto = Path("docs/defensa.md").read_text("utf8")
    assert all(medir(texto).values())
    assert not medir(texto.replace("R-06", "R-02"))["riesgos"]
    assert not medir(texto.replace("Servicio vivo", "Inicio"))["demo"]
    assert not medir(texto.replace("8 riesgos", "7 riesgos"))["cifras"]
