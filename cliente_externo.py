"""Ejecuta la tabla de casos contra un servicio HTTP en marcha."""

import sys

import httpx2

from casos import CASOS, ejecutar_caso


def main(base_url):
    with httpx2.Client(base_url=base_url, timeout=5) as comprobacion:
        respuesta = comprobacion.get("/salud")
    if respuesta.status_code != 200:
        print(f"El servicio respondió con estado {respuesta.status_code} en /salud.")
        return False

    cumplidos = 0
    with httpx2.Client(base_url=base_url, timeout=30) as cliente:
        for caso in CASOS:
            ok, estado, _ = ejecutar_caso(cliente, caso)
            print(
                f"{'PASA' if ok else 'FALLA'} {caso['id']} "
                f"{caso['metodo']} {caso['ruta']} -> "
                f"esperado {caso['estado']}, obtenido {estado}"
            )
            cumplidos += int(ok)
    print(f"\n{cumplidos} de {len(CASOS)} casos cumplidos")
    return cumplidos == len(CASOS)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    try:
        resultado = main(base)
    except httpx2.ConnectError:
        sys.exit(f"No se pudo conectar a {base}. Arranca el servicio.")
    except httpx2.TimeoutException:
        sys.exit(f"El servicio en {base} no respondió dentro del tiempo esperado.")
    sys.exit(0 if resultado else 1)
