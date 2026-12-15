"""Sigue el README sobre un clon limpio del repositorio y consulta la API."""

import json
import os
import socket
import subprocess
import sys
import tempfile
import textwrap
import shutil
import time
import urllib.request
from pathlib import Path

from verificar_readme import cuerpo_de

PUERTO = 8000
PREGUNTA = "¿Qué canciones forman parte del álbum El Bosque?"


def lineas_de_codigo(texto, clave, contiene=None):
    cuerpo = cuerpo_de(texto, clave)
    for bloque in cuerpo.split("```")[1::2]:
        lineas = [linea.strip() for linea in bloque.splitlines()[1:]]
        lineas = [linea for linea in lineas if linea and not linea.startswith("#")]
        if contiene is None or any(contiene in linea for linea in lineas):
            return lineas
    return []


def orden(comando, carpeta):
    partes = comando.split()
    if partes[0] != "python":
        raise ValueError("Se esperaba una orden de Python")
    interprete = carpeta / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    partes[0] = sys.executable if partes[1:3] == ["-m", "venv"] else str(interprete)
    return partes


def ejecutar(comando, carpeta, entorno):
    resultado = subprocess.run(
        orden(comando, carpeta), shell=False, cwd=carpeta, env=entorno,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    lineas = [linea for linea in (resultado.stdout + resultado.stderr).splitlines() if linea.strip()]
    return resultado.returncode, lineas[-1][:150] if lineas else "sin salida"


def puerto_libre():
    with socket.socket() as sock:
        return sock.connect_ex(("127.0.0.1", PUERTO)) != 0


def pedir(ruta, cuerpo=None):
    datos = json.dumps(cuerpo, ensure_ascii=False).encode("utf-8") if cuerpo else None
    request = urllib.request.Request(
        f"http://127.0.0.1:{PUERTO}{ruta}", data=datos,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=60) as respuesta:
        return json.load(respuesta)


def esperar_salud():
    for _ in range(60):
        try:
            return pedir("/salud")
        except (OSError, TimeoutError):
            time.sleep(0.5)
    return None


def informar(resultados, identificador, nombre, ok, evidencia):
    resultados.append(bool(ok))
    print(textwrap.fill(f"{'PASA' if ok else 'FALLA'} {identificador} {nombre} -> {evidencia}", 76, subsequent_indent="  "))


def detener(proceso):
    if proceso.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proceso.pid)], capture_output=True)
        proceso.wait(timeout=10)
    else:
        proceso.terminate()
        proceso.wait(timeout=60)


def recorrido():
    resultados = []
    raiz = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="bototum-frio-") as temporal:
        temporal = Path(temporal)
        clon = temporal / "proyecto"
        copia = subprocess.run(
            ["git", "clone", "--quiet", str(raiz), str(clon)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        archivos = subprocess.run(
            ["git", "ls-files"], cwd=clon if copia.returncode == 0 else raiz,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        ).stdout.splitlines()
        clonado = copia.returncode == 0 and bool(archivos)
        informar(resultados, "FRIO-1", "clon limpio", clonado, f"{len(archivos)} archivos versionados")
        if not clonado:
            print(copia.stderr[-300:])
            return resultados

        texto = (clon / "README.md").read_text(encoding="utf-8")
        entorno = dict(os.environ)
        scripts = clon / "venv" / ("Scripts" if os.name == "nt" else "bin")
        entorno["PATH"] = str(scripts) + os.pathsep + entorno.get("PATH", "")
        entorno.pop("PYTHONPATH", None)
        entorno.pop("VIRTUAL_ENV", None)
        entorno.pop("GEMINI_API_KEY", None)
        entorno["PYTHONUTF8"] = "1"
        entorno.pop("BOTOTUM_MODO_SIMULADO", None)
        entorno["VECTORSTORE_DIR"] = str(temporal / "vectorstore")

        shutil.copyfile(clon / ".env.example", clon / ".env")
        comandos = lineas_de_codigo(texto, "instalacion")
        if not comandos:
            informar(resultados, "FRIO-2", "instalación", False, "README sin comandos de instalación")
            return resultados
        for comando in comandos:
            if comando.endswith("Activate.ps1"):
                continue  # PATH ya apunta al entorno del clon.
            codigo, ultima = ejecutar(comando, clon, entorno)
            if codigo:
                informar(resultados, "FRIO-2", "instalación", False, f"{comando!r}: {ultima}")
                return resultados
        informar(resultados, "FRIO-2", "instalación", True, f"{len(comandos) - 1} comandos de Python completados")

        consola = lineas_de_codigo(texto, "instalacion", "servicio_rag.py")
        import shlex
        if not consola or "--simulado" not in consola[0]:
            informar(resultados, "FRIO-3", "consola", False, "Falta la consulta sin clave")
            return resultados
        args = shlex.split(consola[0])
        cli = subprocess.run([orden("python", clon)[0], *args[1:]], cwd=clon, env=entorno,
                             capture_output=True, encoding="utf8", timeout=90)
        if cli.returncode or "Roble" not in cli.stdout:
            informar(resultados, "FRIO-3", "consola", False, "La CLI no devolvió Roble")
            return resultados
        print("Consola simulada del README correcta")
        pruebas = lineas_de_codigo(texto, "pruebas", "pytest")
        if not pruebas:
            informar(resultados, "FRIO-3", "pruebas", False, "Falta pytest en el README")
            return resultados
        codigo, ultima = ejecutar(pruebas[0], clon, entorno)
        informar(resultados, "FRIO-3", "pruebas", codigo == 0, ultima)
        if codigo:
            return resultados
        if not puerto_libre():
            informar(resultados, "FRIO-4", "arranque", False, f"el puerto {PUERTO} ya está ocupado")
            return resultados

        arranque = lineas_de_codigo(texto, "arrancar", "uvicorn")
        if not arranque:
            informar(resultados, "FRIO-4", "arranque", False, "README sin comando local de Uvicorn")
            return resultados
        servidor = subprocess.Popen(
            orden(arranque[0], clon), shell=False, cwd=clon, env=entorno,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        try:
            salud = esperar_salud()
            informar(resultados, "FRIO-4", "arranque", salud is not None, f"GET /salud: {salud}" if salud else "la API no respondió en 30 segundos")
            if salud is None:
                return resultados
            respuesta = pedir("/consultas", {"pregunta": PREGUNTA})
            fuentes = respuesta.get("fuentes", [])
            informar(resultados, "FRIO-5", "consulta", bool(respuesta.get("respuesta")) and "Roble" in respuesta["respuesta"] and any("orden de los audios" in fuente for fuente in fuentes), f"respuesta recibida; {len(fuentes)} fuente(s)")
        except Exception as error:
            informar(resultados, "FRIO-5", "consulta", False, f"{type(error).__name__}: {error}")
        finally:
            detener(servidor)
    return resultados


def main():
    resultados = recorrido()
    cumplidos = sum(resultados)
    print(f"\n{cumplidos} de {len(resultados)} pasos cumplidos")
    return 0 if len(resultados) == 5 and cumplidos == 5 else 1


if __name__ == "__main__":
    raise SystemExit(main())
