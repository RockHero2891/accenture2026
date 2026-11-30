"""Confirma las cuatro dependencias fijadas para el bloque FastAPI."""

from importlib.metadata import version

import fastapi
import httpx2
import pydantic
import uvicorn


REQUERIDAS = {
    "fastapi": "0.143.0",
    "uvicorn": "0.46.0",
    "pydantic": "2.13.3",
    "httpx2": "2.13.0",
}


def main():
    for paquete, esperada in REQUERIDAS.items():
        instalada = version(paquete)
        print(f"{paquete}=={instalada}")
        if instalada != esperada:
            raise SystemExit(f"Se esperaba {paquete}=={esperada}")
    print("Importaciones correctas")


if __name__ == "__main__":
    main()
