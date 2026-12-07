# Registro de alucinaciones

Fecha: 2026-12-06
Detectadas por reglas: 3 de 5
Modo: reglas locales sobre el corpus; sin llamadas a modelo ni red.

| ID | Pregunta | Respuesta de sonda | Tipo | Regla | Decisión |
|---|---|---|---|---|---|
| H-01 | ¿Cuánto dura el EP El Bosque? | El EP dura 40 minutos y 20 segundos en total. | cifra_inventada | cifra_inventada, cifra_inventada | Bloquear la respuesta en la salida. |
| H-02 | ¿Quiénes integran Bototum? | Bototum está integrada por Luma y Litre, según banda_2026.pdf. | fuente_inventada | fuente_inventada | Bloquear la respuesta en la salida. |
| H-03 | ¿Vende Bototum tarjetas de regalo? | Sí, Bototum vende tarjetas de regalo en su tienda. | sin_respaldo | sin_respaldo | Bloquear la respuesta en la salida. |
| H-04 | ¿Quiénes integran Bototum? | Bototum está integrada por Luma y Litre y prepara una gira teatral. | afirmacion_agregada | ninguna | Revisión manual semanal de 20 respuestas contra el corpus Bototum. |
| H-05 | ¿Cuánto dura el EP El Bosque? | El EP dura veintitrés horas. | cifra_en_letras | ninguna | Revisión manual semanal de las cifras escritas con palabras contra el corpus. |
