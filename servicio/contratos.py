"""Contratos de datos entre los componentes de la cadena RAG."""

from typing import Any

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError


class ContratoIncumplido(Exception):
    """Un componente entregó una forma distinta de la acordada."""


class Fragmento(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)

    page_content: str
    metadata: dict[str, Any]


def exigir(tipo, valor, componente):
    """Valida el valor y reporta componente/campos sin imprimir sus datos."""
    try:
        return TypeAdapter(tipo).validate_python(valor, from_attributes=True)
    except ValidationError as error:
        problemas = "; ".join(
            f"{'.'.join(str(parte) for parte in detalle['loc']) or 'valor'}: {detalle['msg']}"
            for detalle in error.errors()
        )
        raise ContratoIncumplido(f"{componente} no cumple su contrato: {problemas}") from None
