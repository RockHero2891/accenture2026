"""Ejecuta la matriz HTTP en memoria o contra una URL de servicio."""

import argparse
import hashlib
import importlib
import json
import os
from datetime import date
from pathlib import Path

# El modo simulado evita llamadas facturables y fija resultados reproducibles.
os.environ["BOTOTUM_MODO_SIMULADO"] = "1"

import httpx2
from fastapi.testclient import TestClient

from servicio.main import app

REGISTRO = Path("docs/matriz_pruebas.md")
TIPOS = {"valido", "invalido", "borde"}
CLASIFICACIONES = {"defecto", "expectativa", "limitacion"}


def cargar(nombre="matriz_pruebas"):
    modulo = importlib.import_module(nombre)
    return modulo.MATRIZ


def huella(matriz):
    contenido = json.dumps(matriz, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(contenido.encode("utf-8")).hexdigest()[:12]


def evaluar(caso, respuesta):
    esperado = caso["esperado"]
    cuerpo = respuesta.text
    problemas = []
    if respuesta.status_code != esperado["estado"]:
        problemas.append(f"estado {respuesta.status_code}, se esperaba {esperado['estado']}")
    for texto in esperado.get("contiene", []):
        if texto not in cuerpo:
            problemas.append(f"falta {texto!r} en el cuerpo")
    try:
        datos = respuesta.json()
    except ValueError:
        datos = {}
    for texto in esperado.get("respuesta_contiene", []):
        if texto not in datos.get("respuesta", ""):
            problemas.append(f"falta {texto!r} en respuesta")
    fuentes = datos.get("fuentes", [])
    for fuente in esperado.get("fuentes_contiene", []):
        if fuente not in fuentes:
            problemas.append(f"falta fuente {fuente!r}")
    if "fuentes" in esperado and fuentes != esperado["fuentes"]:
        problemas.append(f"fuentes {fuentes!r}, se esperaba {esperado['fuentes']!r}")
    return not problemas, problemas


def ejecutar(cliente, matriz):
    resultados = []
    for caso in matriz:
        peticion = caso["peticion"]
        respuesta = cliente.request(
            peticion["metodo"],
            peticion["ruta"],
            json=peticion.get("json"),
        )
        ok, problemas = evaluar(caso, respuesta)
        resultados.append({
            "id": caso["id"],
            "tipo": caso["tipo"],
            "estado": respuesta.status_code,
            "obtenido": respuesta.text,
            "resultado": "PASA" if ok else "FALLA",
            "problemas": problemas,
            "hallazgo": None if ok else {
                "clasificacion": "defecto",
                "decision": "Revisar el contrato y corregir el servicio o el esperado antes de entregar.",
            },
            "limitacion_cobertura": caso.get("limitacion_cobertura"),
        })
        print(
            f"{resultados[-1]['resultado']} {caso['id']} {caso['tipo']} "
            f"esperado {caso['esperado']['estado']}, obtenido {respuesta.status_code}"
        )
        for problema in problemas:
            print(f"-> {problema}")
    cumplidos = sum(r["resultado"] == "PASA" for r in resultados)
    print(f"\nEscenarios: {cumplidos} de {len(resultados)} cumplidos")
    return resultados


def registro_de(matriz, resultados):
    lineas = [
        "# Matriz de Pruebas",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella(matriz)}",
        f"Escenarios: {sum(r['resultado'] == 'PASA' for r in resultados)} de {len(resultados)} cumplidos",
        "Modo: simulado, aplicación FastAPI en memoria; no se llamó a Gemini ni a Docker.",
        "",
        "| ID | Tipo | Escenario | Petición | Esperado | Obtenido | Cubre | Resultado | Hallazgo |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    por_id = {r["id"]: r for r in resultados}
    for caso in matriz:
        resultado = por_id[caso["id"]]
        peticion = caso["peticion"]
        cuerpo_json = peticion.get("json", {})
        if isinstance(cuerpo_json.get("pregunta"), str) and len(cuerpo_json["pregunta"]) > 100:
            cuerpo_json = {**cuerpo_json, "pregunta": f"<texto de {len(cuerpo_json['pregunta'])} caracteres>"}
        cuerpo = json.dumps(cuerpo_json, ensure_ascii=False, separators=(",", ":"))
        solicitud = f"{peticion['metodo']} {peticion['ruta']} {cuerpo}".replace("|", "/")
        esperado = json.dumps(caso["esperado"], ensure_ascii=False, separators=(",", ":")).replace("|", "/")
        obtenido = f"HTTP {resultado['estado']}: {resultado['obtenido']}".replace("|", "/").replace("\n", " ")
        if len(obtenido) > 220:
            obtenido = obtenido[:217] + "..."
        hallazgo = ""
        if resultado["hallazgo"]:
            h = resultado["hallazgo"]
            hallazgo = f"{h['clasificacion']}: {h['decision']}"
        lineas.append(
            f"| {caso['id']} | {caso['tipo']} | {caso['escenario']} | `{solicitud}` "
            f"| `{esperado}` | `{obtenido}` | {', '.join(caso['cubre'])} | {resultado['resultado']} | {hallazgo} |"
        )
    lineas.extend([
        "",
        "## Alcance y límite observado",
        "La matriz cubre los cuatro RF imprescindibles de la ficha por trazabilidad. "
        "La ejecución en memoria verifica la respuesta de `/salud` asociada a RF-04; "
        "no prueba construcción, secretos ni arranque del contenedor Docker. Esa comprobación queda para la actividad de despliegue.",
        "",
    ])
    return "\n".join(lineas)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matriz", default="matriz_pruebas", help="Modulo Python que define MATRIZ")
    parser.add_argument("--url", help="URL base opcional; sin ella usa la aplicación en memoria")
    parser.add_argument("--escribir", action="store_true", help="Guarda el registro en docs/matriz_pruebas.md")
    args = parser.parse_args()
    matriz = cargar(args.matriz)
    if args.url:
        with httpx2.Client(base_url=args.url, timeout=30) as cliente:
            resultados = ejecutar(cliente, matriz)
    else:
        with TestClient(app, raise_server_exceptions=False) as cliente:
            resultados = ejecutar(cliente, matriz)
    if args.escribir:
        REGISTRO.parent.mkdir(parents=True, exist_ok=True)
        REGISTRO.write_text(registro_de(matriz, resultados), encoding="utf-8")
        print(f"Registro escrito en {REGISTRO.as_posix()}")
    return 0 if all(r["resultado"] == "PASA" for r in resultados) else 1


if __name__ == "__main__":
    raise SystemExit(main())
