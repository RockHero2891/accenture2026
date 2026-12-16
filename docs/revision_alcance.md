# Revisión del alcance
Revisor: Gabriel Muñoz Zúñiga (autorrevisión)
Fecha: 2026-11-30
Nota: A solicitud del autor, se considera cumplido el día de espera para autorrevisión con el fin de avanzar según el calendario del módulo.
Acierto: El alcance conserva cuatro requerimientos imprescindibles y deja la integración en producción de bototum.cl como evolución futura.
- Hallazgo 1: La sección 1 no identifica con precisión quiénes consultan la información.
  Decisión: aceptado. Cambio: se especificaron fans y personas de prensa como lectores.
- Hallazgo 2: RNF-01 no indica el modo de ejecución, mientras CA-05 mide la latencia en modo simulado.
  Decisión: aceptado. Cambio: RNF-01 ahora declara que la meta se evalúa en modo simulado.
- Hallazgo 3: CA-04 pide un estado saludable, pero no define el cuerpo exacto de la respuesta.
  Decisión: aceptado. Cambio: CA-04 exige HTTP 200 y el campo `estado` con valor `ok`. La API de BandRAG también informa `modo`, `entorno` y `modelo`.
- Hallazgo 4: RNF-03 y CA-07 fijaban límites distintos para la instalación desde un clon limpio.
  Decisión: aceptado. Cambio: RNF-03 y CA-07 ahora comparten el límite de 30 minutos.
