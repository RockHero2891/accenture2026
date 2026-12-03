<!-- AUTO:INICIO -->
## Evidencia automática

- Fecha local: 2026-12-03 19:47 Hora verano Sudamérica Pacífico.
- Commit de código: `1d57fe3` (sin cambios).
- Composición saludable: 2 servicios (api, interfaz).
- Pruebas: 73 passed, 0 failed.
- Escenarios end-to-end: 14 de 14 por la interfaz.
- Repetibilidad: dos corridas con los mismos resultados.
- Modo de recuperación y modelo: simulado; sin llamadas a Gemini.

### Componentes usados

| Componente | Modo | Evidencia |
|---|---|---|
| API | Docker Compose | saludable en local |
| Interfaz | Docker Compose | saludable en local |
| Recuperación | simulado | índice local de prueba |
| Modelo | simulado | respuesta controlada sin llamada al proveedor |

### Resultado por escenario

| ID | Categoría | Resultado | HTTP |
|---|---|---|---|
| E-01 | frecuente | pasa | 200 |
| E-02 | frecuente | pasa | 200 |
| E-03 | frecuente | pasa | 200 |
| E-04 | variante | pasa | 200 |
| E-05 | variante | pasa | 200 |
| E-06 | variante | pasa | 200 |
| E-07 | compuesta | pasa | 200 |
| E-08 | fuera de alcance | pasa | 200 |
| E-09 | fuera de alcance | pasa | 200 |
| E-10 | fuera de alcance | pasa | 200 |
| E-11 | error esperado | pasa | 422 |
| E-12 | error esperado | pasa | 422 |
| E-13 | control | pasa | 200 |
| E-14 | control | pasa | 200 |
<!-- AUTO:FIN -->

## Qué se observó

La interfaz y la API se mantuvieron saludables durante ambas corridas. Los 14 escenarios dieron el mismo resultado: consultas con respaldo devolvieron fuentes, las preguntas sobre fechas desconocidas se abstuvieron y las entradas inválidas recibieron HTTP 422.

## Qué no se probó

La recuperación y el modelo corrieron en modo simulado, sin llamadas a Gemini. Por eso esta ejecución no demuestra la calidad de respuestas reales, el costo del proveedor, el comportamiento con varios usuarios ni un despliegue remoto.

## Siguiente paso

En una próxima sesión, activar el modo real con la clave Gemini local y repetir primero una consulta controlada, revisando su fuente y costo antes de ejecutar toda la matriz.
