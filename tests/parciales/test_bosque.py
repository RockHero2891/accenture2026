import pytest
from servicio.logica import responder


@pytest.mark.parametrize("pregunta, dato, fuente", [
    ("¿Cuándo se formó Bototum?", "diciembre de 2025", "supersonicpress.cl"),
    ("¿Qué significa mongen en Pehuén?", "vida", "bibliotecanacional.gob.cl"),
    ("¿Qué significa kolumamüll?", "palo colorado", "umce.cl"),
    ("¿Qué significa Manque?", "cóndor", "mapudungun.cl"),
    ("¿Qué significa pangue?", "nalca", "mma.gob.cl"),
    ("¿Quién es Lawán?", "Alerce", "infor.cl"),
    ("¿Cómo es la corteza del arrayán?", "rojiza", "infor.cl"),
    ("¿Qué simboliza Arrayán?", "Lectura artística propuesta", "docs/bosque.md"),
    ("¿Cuánto dura Arrayán?", "42 segundos", "bototum.cl"),
    ("¿Tienen WhatsApp?", "https://wa.me/56976543406", "facilitado por Bototum"),
    ("¿Cómo los contrato?", "+56 9 7654 3406", "facilitado por Bototum"),
    ("¿Tocan a beneficio?", "requiere confirmación", "entrevista"),
    ("¿Por qué se llaman Luma y Litre?", "personalidad", "entrevista"),
    ("¿Qué canciones forman parte del álbum?", "5. Roble, 6. Coihue y 7. Lenga", "entrevista"),
    ("¿Qué significa Bototum?", "bototos", "entrevista"),
    ("¿Qué significa pangui en Pehuén?", "puma", "entrevista"),
    ("¿Qué simboliza Roble?", "Roble simboliza la continuidad", "docs/bosque.md"),
    ("¿Cuáles son los movimientos de Roble?", "Pellín, anciano protector", "docs/bosque.md"),
    ("¿Qué cuenta la parte I de Roble?", "micelio", "docs/bosque.md"),
    ("¿De qué trata el segundo movimiento de Roble?", "palabra empeñada", "docs/bosque.md"),
    ("¿Qué representa la parte 3 de Roble?", "siguiente generación", "docs/bosque.md"),
    ("¿Qué ocurre en la cuarta parte de Roble?", "duramen", "docs/bosque.md"),
    ("¿Qué palabras en mapudungun hay en Roble?", "Coyangtun", "docs/bosque.md"),
    ("¿Qué es Lemünantü en Roble?", "sol del monte", "mapuche.info"),
    ("¿Qué significa Kollam?", "Koyám", "bibliotecanacional"),
    ("¿Qué significa Koyám en Roble?", "roble chileno", "bibliotecanacional"),
    ("¿Qué es un Chemamüll?", "madera", "chilepatrimonios"),
    ("¿Qué significa Mawida?", "montaña", "mapudungun.cl"),
    ("¿Qué significa Kürruf en Roble?", "viento", "mapudungun.cl"),
    ("¿Qué significa kuruf?", "viento", "mapudungun.cl"),
    ("¿Quién es Ngen-Koyám?", "protege", "mapudungun.cl"),
    ("¿Dónde queda Ngulumapu?", "oeste", "uchile.cl"),
    ("¿Qué significa Coyangtun?", "parlamento", "bibliotecanacional"),
    ("¿Qué significa Püllü en Roble?", "espíritu", "mapudungun.cl"),
    ("¿Qué significa Pillán?", "antepasado", "uchile.cl"),
    ("¿En qué se diferencian hualle y pellín?", "roble joven", "uchile.cl"),
    ("¿Qué es el digüeñe?", "hongos", "infor.cl"),
    ("¿Por qué dura tanto Roble?", "cuatro movimientos", "entrevista"),
    ("¿Cuánto dura el show en vivo?", "30 a 40 minutos", "entrevista"),
    ("¿Cuánto cobran?", "no publica una tarifa", "entrevista"),
    ("¿Cómo tocan en vivo?", "pistas de acompañamiento", "entrevista"),
    ("¿Dónde se conocieron?", "2024", "entrevista"),
    ("¿Cuál es el correo?", "bototumoficial@gmail.com", "bototum.cl"),
    ("¿Está en preventa el vinilo?", "No hay preventa", "bototum.cl"),
])
def test_consulta_publica(monkeypatch, pregunta, dato, fuente):
    monkeypatch.setenv("BOTOTUM_MODO_SIMULADO", "1")
    texto, fuentes = responder(pregunta)
    assert dato in texto and fuente in fuentes[0]
