"""Pruebas de arranque con el mismo directorio persistente y sin llamadas externas."""
import os
import subprocess
import sys


def ejecutar(banda, carpeta, codigo):
    entorno = dict(os.environ, BANDA=banda, VECTORSTORE_DIR=str(carpeta),
                   GEMINI_API_KEY="", BOTOTUM_MODO_SIMULADO="1", PYTHONUTF8="1")
    return subprocess.run([sys.executable, "-c", codigo], env=entorno,
                          capture_output=True, encoding="utf8", timeout=90)


def test_perfil_desconocido_no_abre_otro_corpus(tmp_path):
    r = ejecutar("../bototum", tmp_path, "import interfaz.perfiles")
    assert r.returncode != 0 and "BANDA debe ser" in r.stderr


def test_alternar_bandas(tmp_path):
    for banda in ("bototum", "mareacobre", "bototum"):
        r = ejecutar(banda, tmp_path, """
from fastapi.testclient import TestClient
from interfaz.main import inicio
from interfaz.perfiles import BANDA, perfil
from servicio.main import app
from servicio_rag import PROMPT_TEMPLATE, cargar_indice

api = TestClient(app)
real = BANDA == "bototum"
otro = "Marea Cobre" if real else "Bototum"
for salida in (inicio(), str(app.openapi()), PROMPT_TEMPLATE):
    assert perfil.nombre in salida and otro not in salida
assert ("wa.me/" in inicio()) == real
assert perfil.pregunta in inicio()
indice, _, estado = cargar_indice(simulado=True)
assert indice.get()["ids"]
assert all(otro not in m["fuente"] for m in indice.get()["metadatas"])
def consultar(texto):
    r = api.post("/consultas", json={"pregunta": texto})
    assert r.status_code == 200, r.text
    return r.json()
album = consultar(perfil.pregunta)
assert ("Roble" if real else "Última Boya") in album["respuesta"]
assert perfil.nombre in album["fuentes"][0]
assert ("Luma" if real else "Ada Bruma") in consultar("¿Quiénes integran la banda?")["respuesta"]
assert not consultar("¿Quiénes integran " + otro + "?")["fuentes"]
print(estado)
""")
        assert r.returncode == 0, r.stderr[-1200:]
    assert "indice_reutilizado" in r.stdout
