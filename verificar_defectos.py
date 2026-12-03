"""Introduce un cambio temporal y comprueba si una prueba lo detecta.

Uso: python verificar_defectos.py ARCHIVO TEXTO_ACTUAL TEXTO_NUEVO PRUEBA
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IGNORAR = shutil.ignore_patterns(
    ".git", "venv", ".venv", "vectorstore", "__pycache__", ".pytest_cache"
)


def main(archivo, viejo, nuevo, prueba):
    origen = Path(archivo)
    if not origen.exists() or not Path(prueba).exists():
        print("ERROR no existe el archivo o la prueba indicada")
        return 2
    texto = origen.read_text(encoding="utf-8")
    veces = texto.count(viejo)
    if veces != 1:
        print(f"ERROR el texto aparece {veces} veces en {archivo}; usa un texto único")
        return 2
    with tempfile.TemporaryDirectory(prefix="bototum-defecto-") as temporal:
        copia = Path(temporal) / "proyecto"
        shutil.copytree(".", copia, ignore=IGNORAR)
        destino = copia / archivo
        destino.write_text(texto.replace(viejo, nuevo), encoding="utf-8")
        resultado = subprocess.run(
            [sys.executable, "-m", "pytest", prueba, "-q", "--tb=no"],
            cwd=copia, capture_output=True, text=True,
        )
    fallan = re.findall(r"^FAILED (\S+)", resultado.stdout, re.MULTILINE)
    print(f"defecto en {archivo}: cambio controlado")
    if fallan:
        print(f"DETECTADO: {len(fallan)} prueba(s) de {prueba}")
        return 0
    print(f"NO DETECTADO: las pruebas de {prueba} siguen pasando")
    if resultado.returncode not in (0, 1):
        print(resultado.stderr[-1000:])
    return 1


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(*sys.argv[1:]))
