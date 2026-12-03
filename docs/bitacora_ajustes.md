# Bitácora de ajustes

Línea base medida por la interfaz local, con `BOTOTUM_MODO_SIMULADO=1`: 70 pruebas automáticas pasaban y 12 de 14 escenarios cumplían. Fallaban E-10 y E-14, ambas preguntas fuera de alcance sobre fechas que el corpus no documenta. La primera corrida completa tardó aproximadamente 2,7 segundos; la inicialización del índice simulado explica la mayor parte de ese tiempo.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-10 y E-14: preguntas de año con “comenzó” y “partió” no se abstienen | configuración del modo simulado | reconocer ambas variantes como preguntas sin respaldo | 12 de 14 | 14 de 14 | conservar |
| 2 | Las preguntas factuales que nombran Bototum también se abstuvieron | configuración del modo simulado | tentativa descartada: abstener ante cualquier mención de “Bototum” | 14 de 14 | 10 de 14 | descartar |
