"""Interfaz web pequeña que envía consultas a la API del proyecto."""

import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

if __package__:
    from .perfiles import perfil
else:
    from perfiles import perfil

API_URL = os.getenv("API_URL", "http://api:8000").rstrip("/")
app = FastAPI(title=f"Interfaz del asistente {perfil.etiqueta}", version="0.1.0")


@app.get("/salud")
def salud():
    return {"estado": "ok"}


@app.get("/", response_class=HTMLResponse)
def inicio():
    html = """<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Asistente @nombre@</title>
<style>
body{background:#eef3ed;color:#183828;font:17px/1.5 system-ui;margin:6vh auto;padding:1rem;max-width:760px}
main{background:white;border-top:6px solid #317052;padding:clamp(18px,5vw,44px);border-radius:16px}
h1{font: bold 2em Georgia;margin:0}label{display:block;font-weight:600}
input,button{font:inherit;padding:10px;border:1px solid #729381;border-radius:6px}
input{width:100%;box-sizing:border-box;margin:6px 0 14px}button{background:#16543a;color:white;cursor:pointer}
pre{font:inherit;white-space:pre-wrap;overflow-wrap:anywhere}a{color:#16543a}
</style>
<main><h1>Asistente informativo de @nombre@</h1>
<p>Pregunta por la banda o el álbum <i>@album@</i>. Las respuestas incluyen sus fuentes.</p>
<form id="consulta"><label for="pregunta">Tu pregunta</label>
<input id="pregunta" minlength="3" maxlength="500" required
 value="¿Qué canciones forman parte del álbum @album@?">
<button>Preguntar</button></form><pre id="resultado" aria-live="polite"></pre></main>
<script>
document.querySelector('#consulta').addEventListener('submit', async (evento) => {
  evento.preventDefault();
  const resultado = document.querySelector('#resultado');
  resultado.textContent = 'Consultando…';
  try {
    const url = '/preguntar?' + new URLSearchParams({texto: document.querySelector('#pregunta').value});
    const response = await fetch(url);
    const body = await response.json();
    resultado.textContent = response.ok
      ? body.respuesta
      : body.detail || body.detalle || "Consulta fallida";
    const whatsapp = '@whatsapp@';
    if (whatsapp && response.ok && body.respuesta.includes(whatsapp)) {
      const enlace = document.createElement('a');
      enlace.href = whatsapp;
      enlace.textContent = 'Contactar a @nombre@ por WhatsApp';
      enlace.target = '_blank';
      enlace.rel = 'noopener noreferrer';
      resultado.append(document.createElement('br'), enlace);
    }
  } catch (_) { resultado.textContent = 'No fue posible conectar con el servicio.'; }
});
</script></html>"""
    return (html.replace("@nombre@", perfil.etiqueta).replace("@album@", perfil.album)
            .replace("@whatsapp@", perfil.whatsapp))


@app.get("/preguntar")
def preguntar(texto: str):
    datos = json.dumps({"pregunta": texto}, ensure_ascii=False).encode("utf-8")
    peticion = Request(
        f"{API_URL}/consultas", data=datos,
        headers={"Content-Type": "application/json"}, method="POST",
    )
    try:
        with urlopen(peticion, timeout=240) as respuesta:
            return json.loads(respuesta.read().decode("utf-8"))
    except HTTPError as error:
        detalle = error.read().decode("utf-8", errors="replace")
        raise HTTPException(status_code=error.code, detail=detalle) from error
    except (URLError, TimeoutError) as error:
        raise HTTPException(status_code=502, detail="La API no está disponible.") from error
