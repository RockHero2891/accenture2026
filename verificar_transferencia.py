from pathlib import Path
import transferencia as t
import registrar_transferencia as registro


def reglas():
    ids = [o[0] for o in t.OBSERVACIONES] + list(t.SONDAS)
    return {
        "estructura": len(set(ids)) == len(ids) >= 6 and all(all(o) for o in t.OBSERVACIONES),
        "meta automática": bool(t.PASADAS) and t.cumple(t.PASADAS[-1]),
        "preguntas": bool(t.PASADAS) and all(p["preguntas"] == len(p["consultas"]) for p in t.PASADAS),
        "arreglos": all(Path(r).exists() and marca in Path(r).read_text("utf8") for _, r, _, marca in t.OBSERVACIONES),
        "producto": all(t.LIMITACIONES.get(i) for i in t.SONDAS),
        "registro": registro.RUTA.exists() and registro.RUTA.read_text("utf8") == registro.documento(),
    }


if __name__ == "__main__":
    checks = reglas()
    for i, (nombre, ok) in enumerate(checks.items(), 1):
        print("PASA" if ok else "FALLA", f"TRA-{i}", nombre)
    print(sum(checks.values()), "de 6 comprobaciones cumplidas")
    raise SystemExit(int(not all(checks.values())))
