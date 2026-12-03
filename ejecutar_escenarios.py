"""Ejecuta escenarios end-to-end por la interfaz o la API."""

import argparse
import time

import httpx2

from escenarios import ESCENARIOS

DESTINOS = {"interfaz": "http://127.0.0.1:8080", "api": "http://127.0.0.1:8000"}


def enviar(cliente, base, destino, escenario):
    if destino == "interfaz":
        return cliente.get(base + "/preguntar", params={"texto": escenario["pregunta"]})
    return cliente.post(base + "/consultas", json={"pregunta": escenario["pregunta"]})


def correr(destino="interfaz"):
    if destino not in DESTINOS:
        raise ValueError("destino debe ser interfaz o api")
    base = DESTINOS[destino]
    resultados = []
    with httpx2.Client(timeout=60) as cliente:
        for escenario in ESCENARIOS:
            inicio = time.perf_counter()
            try:
                respuesta = enviar(cliente, base, destino, escenario)
                milisegundos = round((time.perf_counter() - inicio) * 1000)
                try:
                    datos = respuesta.json()
                except ValueError:
                    datos = {}
                texto = datos.get("respuesta", "") if isinstance(datos, dict) else ""
                cuerpo = respuesta.text
                esperado = escenario["estado"]
                razones = []
                if respuesta.status_code != esperado:
                    razones.append(f"HTTP {respuesta.status_code}, esperado {esperado}")
                if esperado == 200:
                    razones.extend(f"falta {trozo!r}" for trozo in escenario["contiene"] if trozo.casefold() not in texto.casefold())
                    fuentes = datos.get("fuentes") if isinstance(datos, dict) else None
                    if escenario["fuentes"] == "alguna" and not fuentes:
                        razones.append("se esperaba al menos una fuente")
                    if escenario["fuentes"] == "ninguna" and fuentes != []:
                        razones.append(f"se esperaba abstención; fuentes={fuentes}")
                resultado = {
                    "id": escenario["id"], "categoria": escenario["categoria"],
                    "ok": not razones, "estado": respuesta.status_code,
                    "milisegundos": milisegundos, "razones": razones,
                }
            except httpx2.HTTPError as error:
                resultado = {
                    "id": escenario["id"], "categoria": escenario["categoria"],
                    "ok": False, "estado": None, "milisegundos": None,
                    "razones": [f"sin respuesta ({type(error).__name__})"],
                }
            resultados.append(resultado)
    return resultados


def firma(resultados):
    return [(r["id"], r["ok"], r["estado"], tuple(r["razones"])) for r in resultados]


def imprimir(resultados):
    for r in resultados:
        estado = "PASA" if r["ok"] else "FALLA"
        tiempo = "-" if r["milisegundos"] is None else f"{r['milisegundos']} ms"
        print(f"{estado} {r['id']} {r['categoria']} HTTP {r['estado']} {tiempo}")
        for razon in r["razones"]:
            print(f"  -> {razon}")
    bien = sum(r["ok"] for r in resultados)
    print(f"{bien} de {len(resultados)} escenarios cumplidos")
    return bien


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", choices=DESTINOS, default="interfaz")
    parser.add_argument("--dos-veces", action="store_true")
    args = parser.parse_args()
    primera = correr(args.destino)
    bien = imprimir(primera)
    if args.dos_veces:
        segunda = correr(args.destino)
        if firma(primera) == firma(segunda):
            print("Segunda corrida: mismos resultados")
        else:
            print("Segunda corrida: resultados distintos")
            bien = -1
        imprimir(segunda)
    return 0 if bien == len(ESCENARIOS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
