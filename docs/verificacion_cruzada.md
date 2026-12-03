# Verificación cruzada — Core Bloque 38

## Procedimiento

El material de Skillnest permite autorrevisión diferida como alternativa cuando no se consigue una pareja. Se realizó después de esperar más de un día y desde un clon limpio del repositorio. La autora/autor revisó el resultado siguiendo el README y registró explícitamente que fue autorrevisión con asistencia técnica; no se presenta como revisión de otra persona.

| ID | Comprobación siguiendo README | Resultado | Hallazgo |
|---|---|---|---|
| VC-1 | Clonar el repositorio y revisar requisitos | PASA | Una persona nueva puede identificar Docker y Compose como requisitos. |
| VC-2 | Crear configuración local desde `.env.example` | PASA | El modo simulado permite iniciar sin credencial Gemini. |
| VC-3 | Iniciar los dos servicios con el comando documentado | PASA | Compose espera que la API esté saludable antes de iniciar la interfaz. |
| VC-4 | Abrir la interfaz y enviar una pregunta de ejemplo | PASA | La interfaz recibe respuesta y fuentes de la API. |
| VC-5 | Ejecutar casos y comprobación de secretos | PASA | El stack simulado no requiere llamada pagada; los verificadores no imprimen credenciales. |
| VC-6 | Detener y volver a iniciar el stack | PASA | `docker compose down` detiene los servicios; el índice persiste en volumen local. |

## Hallazgos y decisiones

Sin hallazgos pendientes. La revisión funcional se ejecutó con modo simulado para que el procedimiento sea reproducible sin una API key. La ejecución con Gemini requiere que quien evalúa configure su propia clave.

## Revisoría

Autorrevisión diferida de Gabriel Muñoz, con asistencia técnica, realizada el 2 de diciembre de 2026. Se informa la modalidad de revisión para que el evaluador distinga autorrevisión de una revisión por pares.

# Verificación cruzada — Bloque 40

## Procedimiento

Se descargó el commit `a28ee6d` en un clon temporal limpio, se creó `.env` solo desde `.env.example` y se ejecutó Compose con el modo simulado, sin copiar credenciales locales. Se siguió el README y se ejecutaron los escenarios dos veces por la interfaz y el verificador de extremo a extremo. La revisión fue autorrevisión diferida con asistencia técnica; no se presenta como revisión de una tercera persona.

| ID | Comprobación desde el clon | Resultado | Hallazgo |
|---|---|---|---|
| VC-1 | Construcción de las imágenes con configuración de ejemplo | PASA | API e interfaz quedan saludables. |
| VC-2 | Escenarios por la interfaz | PASA | 14 de 14; segunda corrida idéntica. |
| VC-3 | Escenarios por API directa | PASA | 14 de 14; segunda corrida idéntica. |
| VC-4 | Verificador E2E | PASA | 5 de 5; bitácora coherente con 14 de 14. |
| VC-5 | Uso de credenciales locales | PASA | No se necesitó `.env` real ni llamada a Gemini. |
| VC-6 | Limpieza final | PASA | Los contenedores temporales se detuvieron al terminar. |

## Hallazgos y decisiones

Sin hallazgos pendientes en la instalación ni en la repetibilidad de escenarios. La prueba usa el modo simulado y valida contratos y recorrido de interfaz/API; no evalúa la calidad de respuestas de Gemini real.

## Revisoría

Autorrevisión diferida de Gabriel Muñoz, con asistencia técnica, realizada el 3 de diciembre de 2026.

# Verificación cruzada — Core Bloque 41

## Procedimiento

Se clonó el repositorio publicado en `98a33db`, se creó `.env` desde `.env.example` y se siguió el README con modo simulado. En el clon se ejecutaron `verificar_ejecucion.py` y `verificar_registro.py`; al terminar se detuvo Compose. La revisión fue autorrevisión diferida con asistencia técnica, no una revisión atribuida a otra persona.

| Verificador | Resultado en clon limpio |
|---|---|
| E2E | 5 de 5; 14 de 14 escenarios, corridas repetibles. |
| Registro | 6 de 6; commit, cifras y manuales coherentes. |

## Hallazgos y decisiones

Sin hallazgos pendientes en el procedimiento de clon, ejecución simulada ni lectura del registro. El registro identifica la recuperación y el modelo como simulados; la revisión no afirma que se haya probado Gemini real.

## Revisoría

Autorrevisión diferida de Gabriel Muñoz, con asistencia técnica, realizada el 3 de diciembre de 2026.
