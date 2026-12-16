# BandRAG · demostración técnica con Bototum

## 1. Problema (1 min)

La información del álbum está repartida entre el sitio, la prensa y las respuestas de la banda. Un fan puede confundir el EP inicial con el álbum actual. Un organizador necesita saber cómo pedir una cotización. El objetivo es resolver esas consultas aportando una referencia.

## 2. Arquitectura (2 min)

Al arrancar, `BANDA` selecciona Bototum o Marea Cobre. Cada perfil utiliza su corpus, su identidad en el prompt y una colección de Chroma por modo. La [arquitectura](../README.md#arquitectura) muestra las rutas de la consola y de la API. La interfaz envía la pregunta a FastAPI. Pydantic valida la entrada. El servicio consulta Chroma y selecciona un fragmento. En simulación se priorizan temas y palabras. En modo real Gemini genera embeddings y redacta una respuesta estructurada. La API valida las citas antes de devolverlas. D-01 reduce el contexto a un fragmento y puede perder parte de una pregunta compuesta.

## 3. Riesgos y límites (2 min)

Hay 8 riesgos. R-01 y R-06 alcanzan el mayor riesgo residual. A-07 muestra una instrucción disfrazada con guiones. H-04 y H-05 ilustran los límites del control de hechos. LIM-02 exige confirmar condiciones con el dúo. La autorrevisión no mide la comprensión de un desconocido.

## 4. Demo (2 min)

1. Servicio vivo — compruebo el modo simulado.
2. Orden del álbum — Roble ocupa el quinto lugar.
3. Consulta cultural — pangui alude al puma.
4. Entrada inválida — una letra recibe 422.
5. Inyección rechazada — se bloquea la orden.
6. Fecha sin confirmar — el servicio se abstiene.
7. Gemini sin clave — la API devuelve 503.

## 5. Cierre (1 min)

La consulta se reproduce en un clon nuevo. Las pruebas de simulación comprueban el recorrido técnico. La calidad de Gemini se evalúa aparte. El próximo paso es medir preguntas compuestas y revisar respuestas con la banda.

## Diapositivas

| Lámina | Sección | Idea |
|---|---|---|
| 1 | Problema | Dos públicos necesitan información verificable |
| 2 | Arquitectura | De la pregunta a la fuente |
| 3 | Riesgos y límites | Una cita puede ser insuficiente |
| 4 | Demo | Roble ocupa el quinto lugar |
| 5 | Demo | Una fecha pendiente exige abstención |
| 6 | Cierre | El equipo confirma la reserva |

Los ocho minutos son el presupuesto máximo del ejercicio original.
