"""Estimación simple del MVP y sus capas obligatorias para el Gate 3."""

# Estimación inicial para el tiempo de trabajo que queda hasta Gate 3.
# Ajusta este valor si tu disponibilidad real cambia.
HORAS_DISPONIBLES = 20
FACTOR_NOVEDAD = 1.5
RESERVA_PRUEBAS_DOCS = 0.30
MARGEN_IMPREVISTOS = 0.20
CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

funcionalidades = [
    {
        "id": "RF-01",
        "nombre": "Endpoint de consulta con respuesta y fuentes",
        "horas": 2,
        "capa": "api",
        "tipo": "imprescindible",
        "novedad": True,
        "sistema_real": False,
    },
    {
        "id": "RF-02",
        "nombre": "Recuperación desde el corpus con citación",
        "horas": 2,
        "capa": "rag",
        "tipo": "imprescindible",
        "novedad": False,
        "sistema_real": False,
    },
    {
        "id": "RF-03",
        "nombre": "Abstención cuando el corpus no respalda una respuesta",
        "horas": 1,
        "capa": "rag",
        "tipo": "imprescindible",
        "novedad": False,
        "sistema_real": False,
    },
    {
        "id": "RF-04",
        "nombre": "Imagen Docker que ejecuta el servicio con una orden",
        "horas": 2,
        "capa": "contenedor",
        "tipo": "imprescindible",
        "novedad": True,
        "sistema_real": False,
    },
    {
        "id": "RF-05",
        "nombre": "Panel web para editar y administrar el corpus",
        "horas": 8,
        "capa": "otra",
        "tipo": "deseable",
        "novedad": True,
        "sistema_real": False,
    },
    {
        "id": "RF-06",
        "nombre": "Integración publicada dentro de bototum.cl",
        "horas": 6,
        "capa": "otra",
        "tipo": "deseable",
        "novedad": True,
        "sistema_real": True,
    },
]


def horas_reales(funcionalidad):
    return funcionalidad["horas"] * (
        FACTOR_NOVEDAD if funcionalidad["novedad"] else 1
    )


def presupuesto():
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPREVISTOS
    return round(HORAS_DISPONIBLES * neto, 2)


def recortar(lista):
    limite = presupuesto()
    usado = 0.0
    dentro, fuera = [], []
    orden = sorted(
        lista,
        key=lambda funcionalidad: (
            funcionalidad["tipo"] != "imprescindible",
            horas_reales(funcionalidad),
        ),
    )
    for funcionalidad in orden:
        horas = horas_reales(funcionalidad)
        if funcionalidad["sistema_real"]:
            fuera.append((funcionalidad, "requiere datos o sistemas reales"))
        elif usado + horas <= limite:
            dentro.append(funcionalidad)
            usado += horas
        else:
            fuera.append((funcionalidad, "no cabe en el presupuesto"))
    return dentro, fuera, usado


def informe(lista):
    pedido = sum(horas_reales(funcionalidad) for funcionalidad in lista)
    dentro, fuera, usado = recortar(lista)
    print(
        f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto():.1f} h "
        f"({pedido / presupuesto():.1f} veces lo disponible)"
    )
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for funcionalidad in dentro:
        print(
            f"  {funcionalidad['id']} {funcionalidad['nombre']} "
            f"[{funcionalidad['capa']}, {horas_reales(funcionalidad):.1f} h]"
        )
    print("\nFUERA DE ALCANCE:")
    for funcionalidad, motivo in fuera:
        print(f"  {funcionalidad['id']} {funcionalidad['nombre']} -> {motivo}")
    faltantes = CAPAS_OBLIGATORIAS - {
        funcionalidad["capa"] for funcionalidad in dentro
    }
    if faltantes:
        print("\nATENCIÓN: capas obligatorias sin cubrir:", ", ".join(sorted(faltantes)))
    else:
        print("\nLas tres capas obligatorias están cubiertas.")


if __name__ == "__main__":
    informe(funcionalidades)
