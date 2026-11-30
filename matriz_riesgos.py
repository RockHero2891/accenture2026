def puntaje_riesgo(
    probabilidad,
    impacto,
):
    return (
        probabilidad
        * impacto
    )


def categoria_riesgo(
    puntaje,
):
    if puntaje >= 15:
        return "CRITICO"

    if puntaje >= 9:
        return "ALTO"

    if puntaje >= 4:
        return "MEDIO"

    return "BAJO"


def esta_en_el_limite(
    probabilidad,
    impacto,
):
    categoria_actual = (
        categoria_riesgo(
            puntaje_riesgo(
                probabilidad,
                impacto,
            )
        )
    )

    vecinos = [
        (probabilidad + 1, impacto),
        (probabilidad - 1, impacto),
        (probabilidad, impacto + 1),
        (probabilidad, impacto - 1),
    ]

    for p2, i2 in vecinos:

        if not (
            1 <= p2 <= 5
            and
            1 <= i2 <= 5
        ):
            continue

        nueva = categoria_riesgo(
            puntaje_riesgo(
                p2,
                i2,
            )
        )

        if nueva != categoria_actual:
            return True

    return False


mis_riesgos = [

    {
        "riesgo":
        "Inyeccion de prompt mediante documentos recuperados",

        "probabilidad": 4,
        "impacto": 4,

        "mitigacion":
        "Filtro sobre Document.page_content antes del prompt; una versión nueva del filtro requiere aprobación humana antes de activarse (Gate de versión de prompt, Bloque 32)",
        "punto_supervision": "Aprobar o rechazar la activación de una versión revisada del prompt/filtro mediante LangGraph interrupt()"
    },

    {
        "riesgo":
        "Informacion desactualizada en el vector store",

        "probabilidad": 3,
        "impacto": 4,

        "mitigacion":
        "IDs estables, actualización incremental y revisión humana de fuentes antes de publicar cambios del corpus (Bloque 25)",
        "punto_supervision": "Revisión humana de fuente y contenido antes de aprobar el cambio documental que acompaña una versión del prompt"
    },

    {
        "riesgo":
        "Filtracion de informacion sensible mediante logs",

        "probabilidad": 2,
        "impacto": 5,

        "mitigacion":
        "Registro de huellas, longitudes y conteos; revisión humana del esquema de logs antes de activar una versión (Bloque 31)",
        "punto_supervision": "Aprobación de la versión de prompt y configuración antes de despliegue, comprobando que el logger solo registra metadatos"
    },

    {
        "riesgo":
        "Incremento excesivo de costo por consumo de tokens",

        "probabilidad": 3,
        "impacto": 3,

        "mitigacion":
        "Registro de tokens, latencia y estimación de costo (Bloque 28)",
        "punto_supervision": "Revisión humana de la configuración y de límites de uso antes de activar una nueva versión"
    },

    {
        "riesgo":
        "Cambios de prompt sin trazabilidad",

        "probabilidad": 2,
        "impacto": 3,

        "mitigacion":
        "Huella SHA-256 de la plantilla; la activación requiere aprobación humana (Bloque 32)",
        "punto_supervision": "LangGraph interrumpe el flujo y espera decisión explícita para activar el prompt"
    }

]


for r in mis_riesgos:

    r["puntaje"] = (
        puntaje_riesgo(
            r["probabilidad"],
            r["impacto"],
        )
    )

    r["categoria"] = (
        categoria_riesgo(
            r["puntaje"]
        )
    )

    r["al_limite"] = (
        esta_en_el_limite(
            r["probabilidad"],
            r["impacto"],
        )
    )


for r in sorted(
    mis_riesgos,
    key=lambda x:
    -x["puntaje"],
):

    print(
        f"{r['categoria']:8} ({r['puntaje']:2}) - {r['riesgo']}"
    )
    print(f"         Supervisión: {r['punto_supervision']}")

print()

for r in mis_riesgos:

    if r["al_limite"]:

        print(
            "revisar con otra persona:",
            r["riesgo"],
        )
