# Evidencia de ejecución Gate 2

Fecha: 30 de noviembre de 2026 (hora local de Chile).

- Ejecución real con `gemini-3.6-flash`; no fue simulada.
- Consulta de referencia: qué canciones forman parte del EP *El Bosque*.
- Resultado: respuesta correcta con cita al sitio oficial de Bototum.
- Recuperación: 1 documento pertinente (top-k=1).
- Tokens informados por Gemini: 301 de entrada, 367 de salida, 668 total.
- Latencia total observada: 5771,55 ms (recuperación 1121,83 ms; generación 3730,99 ms; el resto corresponde al flujo).
- Costo estimado: USD 0,00100945. La estimación usa los tokens de generación reportados y ~11 tokens de embedding aproximados por caracteres; no equivale a un cargo facturado.
- Evaluación sobre cinco preguntas diseñadas para este corpus: precisión@1 = 1,00 y recall@1 = 1,00. Muestra pequeña del prototipo, no una garantía estadística.
- Índice persistente e incremental: indexación repetida confirmó nueve documentos sin duplicarlos.
- Supervisión: el grafo se interrumpió y reanudó con una decisión humana en la misma ejecución.

La salida de esta prueba se registró con `trace_id=trace-9d95662ff5`. No se guardó el texto de la consulta en los logs. La repetición en otra máquina puede producir latencias y costos distintos.
