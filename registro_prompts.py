"""Registro persistente de huellas para las versiones del prompt RAG."""

import difflib
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def huella_prompt(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def registrar_prompt_version(texto, ruta=None):
    """Registra cada huella una sola vez; no guarda preguntas ni datos de usuario."""
    ruta = Path(ruta or Path(__file__).resolve().parent / "prompts" / "registro_versiones.json")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    versiones = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else []
    huella = huella_prompt(texto)
    if not any(item["huella"] == huella for item in versiones):
        versiones.append({
            "version": f"prompt-{huella}",
            "huella": huella,
            "registrado_utc": datetime.now(timezone.utc).isoformat(),
            "fuente": "src/recuperacion.py:PROMPT_TEMPLATE",
        })
        ruta.write_text(json.dumps(versiones, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return huella


def diff_prompts(anterior, nuevo):
    return list(difflib.unified_diff(
        anterior.splitlines(), nuevo.splitlines(),
        fromfile="version_anterior", tofile="version_nueva", lineterm="",
    ))


if __name__ == "__main__":
    from src.recuperacion import PROMPT_TEMPLATE

    huella = registrar_prompt_version(PROMPT_TEMPLATE)
    print(f"Prompt activo registrado: prompt-{huella}")
