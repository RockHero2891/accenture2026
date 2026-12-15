"""Perfil de arranque compartido por las dos imágenes, sin dependencias externas."""
import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Perfil:
    nombre: str
    album: str
    whatsapp: str = ""
    ficticia: bool = False
    temas: dict[str, str] = field(default_factory=dict)

    @property
    def etiqueta(self):
        return self.nombre + (" (banda ficticia)" if self.ficticia else "")

    @property
    def pregunta(self):
        return f"¿Qué canciones forman parte del álbum {self.album}?"


PERFILES = {
    "bototum": Perfil("Bototum", "El Bosque", "https://wa.me/56976543406"),
    "mareacobre": Perfil("Marea Cobre", "Faros de Sal", ficticia=True, temas={
        "contacto": "contrat|invitar|contacto|precio|whatsapp|cobran",
        "canciones": "album|faros de sal|cancion|temas|pistas|disco|orden",
        "integrantes": "integran|quienes|estilo|genero|que es marea cobre",
    }),
}
BANDA = os.getenv("BANDA", "bototum").strip().lower()
if BANDA not in PERFILES:
    raise ValueError("BANDA debe ser una de estas opciones: " + ", ".join(PERFILES))
perfil = PERFILES[BANDA]
