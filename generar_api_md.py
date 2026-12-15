"""Genera docs/api.md desde OpenAPI y respuestas simuladas de FastAPI."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from ejemplos_api import EJEMPLOS
from servicio.main import app

DESTINO = Path("docs/api.md")


def sin_ejemplos(spec):
    cubiertas = {(m, r) for m, r, _, _ in EJEMPLOS}
    return {(m.upper(), r) for r, ops in spec["paths"].items()
            for m in ops if m in {"get", "post", "put", "patch", "delete"}} - cubiertas


def documento():
    spec = app.openapi()
    if faltan := sin_ejemplos(spec):
        raise ValueError(f"Faltan ejemplos para {faltan}")
    lineas = ["# API de Bototum", "", "Inicia la API según el README. Los ejemplos usan simulación, entorno desarrollo y clave vacía. En PowerShell o Bash puedes copiar la línea de Python con el entorno activo. Los comandos curl usan Bash.", ""]
    with patch.dict("os.environ", BOTOTUM_MODO_SIMULADO="1", ENTORNO="desarrollo", GEMINI_API_KEY=""), TestClient(app) as cliente:
        for i, (metodo, ruta, datos, estado) in enumerate(EJEMPLOS, 1):
            op = spec["paths"][ruta].get(metodo.lower(), {})
            url = "http://127.0.0.1:8000" + ruta
            res = cliente.request(metodo, ruta, json=datos)
            if res.status_code != estado:
                raise ValueError(f"E-{i:02} devolvió {res.status_code}")
            cuerpo = json.dumps(datos, ensure_ascii=False)
            curl = f"curl -i {url}"
            args = ""
            if datos:
                curl += f" -H 'Content-Type: application/json' -d '{cuerpo}'"
                args = f", json={datos!r}"
            orden = f"""python -c "import httpx; print(httpx.{metodo.lower()}('{url}'{args}, timeout=60).json())" """
            lineas += [f"## E-{i:02} · {metodo} {ruta} · HTTP {estado}", "",
                       op.get("summary", "Método no permitido"), ""]
            if datos:
                campo = spec["components"]["schemas"]["Consulta"]["properties"]["pregunta"]
                lineas += [f"JSON obligatorio con pregunta de {campo['minLength']} a {campo['maxLength']} caracteres.", ""]
            lineas += ["```bash", curl, orden.strip(), "```", "", "```json",
                       json.dumps(res.json(), ensure_ascii=False, indent=2), "```", ""]
    lineas += ["## Errores", "", "405 indica método incorrecto. Con 422 revisa campos y corrige la entrada. Un 500 indica un fallo interno. Revisa los registros del servidor sin compartir credenciales.", ""]
    return "\n".join(lineas)


def main(args):
    contenido = documento()
    if "--comprobar" in args:
        if not DESTINO.exists() or DESTINO.read_text("utf8") != contenido:
            print("Referencia desactualizada. Ejecuta python generar_api_md.py --escribir")
            return 1
        print("docs/api.md está al día con el servicio")
    elif "--escribir" in args:
        DESTINO.write_text(contenido, "utf8")
        print(f"{len(EJEMPLOS)} ejemplos escritos en {DESTINO}")
    else:
        print(contenido)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
