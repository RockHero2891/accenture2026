"""Modelos de entrada y salida documentados para la API."""

from pydantic import BaseModel, ConfigDict, Field


from interfaz.perfiles import perfil


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description=f"Pregunta sobre {perfil.etiqueta} y el álbum {perfil.album}, entre 3 y 500 caracteres.",
        examples=[perfil.pregunta],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(description="Respuesta generada por el servicio RAG.")
    fuentes: list[str] = Field(
        description="Fuentes recuperadas que respaldan la respuesta; vacía si no hay."
    )


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo de la petición que incumple una regla.")
    problema: str = Field(description="Regla que debe corregir quien envía la petición.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Código estable para identificar el tipo de error.")
    mensaje: str = Field(description="Explicación legible del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle de campos inválidos, si aplica."
    )
