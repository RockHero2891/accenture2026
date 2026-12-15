"""Contrasta el registro de arquitectura con las evidencias de Bototum."""

import re
from pathlib import Path
import riesgos
import transferencia
from ataques import ATAQUES
from alucinaciones import SONDAS

ID_D = re.compile(r"\bD-\d{2}\b")
CAMPOS = {"Estado", "Contexto", "Decisión", "Alternativas descartadas", "Costo"}


def leer_decisiones():
    texto = Path("docs/decisiones.md").read_text("utf8")
    partes = re.split(r"^## (D-\d+)\b", texto, flags=re.M)
    return {k: dict(re.findall(r"^- \*\*(.+?):\*\* (.+)$", v, re.M))
            for k, v in zip(partes[1::2], partes[2::2])}


def leer_limitaciones():
    filas = {}
    for linea in Path("docs/limitaciones.md").read_text("utf8").splitlines():
        if linea.startswith("| LIM-"):
            clave, *datos = [c.strip() for c in linea.strip("|").split("|")]
            filas[clave] = dict(zip(("limite", "origen", "riesgo", "efecto", "decision"), datos, strict=True))
    return filas


def origenes():
    return ({'ataques:' + a['id'] for a in ATAQUES if a.get('hallazgo', {}).get('clasificacion') == 'limitacion'}
            | {'alucinaciones:' + h['id'] for h in SONDAS if h.get('decision')}
            | {'transferencia:' + k for k in transferencia.SONDAS})


def comprobaciones(d, filas, texto):
    mapa = {r["id"]: r.get("limites", []) for r in riesgos.RIESGOS}
    registrados = {o.strip() for f in filas.values() for o in f["origen"].split(",")}
    campos = [f"{k} falta {c}" for k, v in d.items() for c in CAMPOS if not v.get(c, "").strip()]
    if len(d) < 5:
        campos.append("faltan decisiones")
    costos = [f"{k} {c}" for k, v in d.items() for c in ("Costo", "Alternativas descartadas")
              if len(v.get(c, "").strip()) < 25]
    citas = set(ID_D.findall(texto)) ^ set(d)
    citas.update(r for r in ("docs/decisiones.md", "docs/limitaciones.md") if f"({r})" not in texto)
    problemas = []
    for k, f in filas.items():
        r = f["riesgo"]
        if r not in mapa or any(len(f[c]) < 15 for c in ("efecto", "decision", "limite")):
            problemas.append(f"{k} revisar campos y riesgo {r}")
        for origen in f["origen"].split(","):
            if origen.strip().split(":")[-1] not in mapa.get(r, []):
                problemas.append(f"{k} {r} no lista {origen}")
    transferencia_pendiente = [k for k in transferencia.SONDAS
                               if "transferencia:" + k not in filas.get(transferencia.LIMITACIONES.get(k), {}).get("origen", "")]
    return {"decisiones": campos, "alternativas y costos": costos, "referencias README": citas,
            "orígenes": registrados ^ origenes(), "efecto, decisión y riesgo": problemas,
            "límites README": set(re.findall(r"\bLIM-\d+\b", texto)) ^ set(filas),
            "transferencia": transferencia_pendiente}


def main():
    checks = comprobaciones(leer_decisiones(), leer_limitaciones(), Path("README.md").read_text("utf8"))
    for i, (nombre, errores) in enumerate(checks.items(), 1):
        print("FALLA" if errores else "PASA", f"DEC-{i}", nombre, ", ".join(sorted(errores)))
    total = sum(not e for e in checks.values())
    print(total, "de 7 comprobaciones cumplidas")
    return int(total != 7)


if __name__ == "__main__":
    raise SystemExit(main())
