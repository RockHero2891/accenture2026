import re
from pathlib import Path
from ensayo_demo import PASOS
from verificar_readme import sin_secretos


def medir(texto):
    bloques = re.findall(r"^## \d\. (.+?) \((\d+) min\)\n(.*?)(?=^## |\Z)", texto, re.M | re.S)
    nombres = ["Problema", "Arquitectura", "Riesgos y límites", "Demo", "Cierre"]
    demo = next((c for n, _, c in bloques if n == "Demo"), "")
    matriz = Path("docs/matriz_riesgos.md").read_text("utf8")
    riesgos = re.findall(r"^\| (R-\d+) .*?\| (\d+) \w+ \| [^|]*\|$", matriz, re.M)
    maximo = max((int(v) for _, v in riesgos), default=0)
    refs = "\n".join(p.read_text("utf8") for p in Path("docs").glob("*.md")
                     if p.name in {"decisiones.md", "limitaciones.md", "matriz_riesgos.md"})
    indice = re.findall(r"\b(?:D|R|LIM|A|H)-\d+\b", texto)
    slides = re.findall(r"^\| \d+ \| (.+?) \|", texto, re.M)
    codigo = Path("servicio_rag.py").read_text("utf8") + Path("servicio/main.py").read_text("utf8")
    return {
        "secciones": [n for n, _, _ in bloques] == nombres and sum(int(m) for _, m, _ in bloques) <= 8,
        "palabras": bool(bloques) and all(0 < len(c.split()) <= int(m)*130 for _, m, c in bloques),
        "identificadores": bool(indice) and all(x in refs for x in indice),
        "riesgos": bool(riesgos) and all(k in texto for k, v in riesgos if int(v) == maximo),
        "cifras": f"{len(riesgos)} riesgos" in texto,
        "tecnologías": all(x in texto and x in codigo for x in ("Chroma", "FastAPI", "Gemini")),
        "diapositivas": len(slides) <= 8 and set(slides) == set(nombres),
        "secretos": sin_secretos(texto)[0] and "TODO" not in texto,
        "demo": re.findall(r"^\d+\. (.*?) —", demo, re.M) == [p[0] for p in PASOS],
    }


if __name__ == "__main__":
    checks = medir(Path("docs/defensa.md").read_text("utf8"))
    for i, (nombre, ok) in enumerate(checks.items(), 1):
        print("PASA" if ok else "FALLA", f"GUION-{i}", nombre)
    print(sum(checks.values()), "de 9 comprobaciones cumplidas")
    raise SystemExit(int(not all(checks.values())))
