"""Cuenta las fricciones del diario y contrasta sus secciones con el README."""

import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

DIARIO = Path("docs/diario_de_friccion.md")


def normal(texto):
    base = unicodedata.normalize("NFKD", texto).casefold()
    return "".join(c for c in base if not unicodedata.combining(c))


def secciones(texto):
    partes = re.split(r"^(#{1,3}) +(.+)$", texto, flags=re.M)
    return {
        normal(partes[i + 1]): partes[i + 2]
        for i in range(1, len(partes), 3)
    }


def leer_diario(ruta=DIARIO):
    filas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        celdas = [celda.strip() for celda in linea.strip().strip("|").split("|")]
        if len(celdas) == 4 and celdas[0].isdigit():
            filas.append((int(celdas[0]), celdas[3]))
    return filas


def main():
    filas = leer_diario()
    conteo = Counter(seccion for _, seccion in filas)
    for seccion, cantidad in sorted(conteo.items(), key=lambda par: normal(par[0])):
        print(f"{seccion} {cantidad}")
    print(f"\n{len(filas)} fricciones en {len(conteo)} secciones")
    if len(filas) != 12:
        return 1
    if len(sys.argv) > 1 and sys.argv[1] == "--readme":
        presentes = secciones(Path(sys.argv[2] if len(sys.argv) > 2 else "README.md").read_text(encoding="utf-8"))
        faltan = [nombre for nombre in conteo
                  if not any(normal(nombre) in titulo for titulo in presentes)]
        if not faltan:
            print(f"El README tiene las {len(conteo)} secciones del diario")
        for titulo in dict.fromkeys(faltan):
            print(f"FALTA la sección {titulo}")
        return int(bool(faltan))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
