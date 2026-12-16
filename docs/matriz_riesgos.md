# Matriz de riesgos de BandRAG · perfil Bototum

Fecha: 2026-12-15
Huella de la matriz: 9c6dbce6ff70
Riesgos: 8

| ID | Riesgo | Inherente | Mitigación | Evidencia ejecutable | Estado | Residual | Supervisión o decisión |
|---|---|---|---|---|---|---|---|
| R-01 | Inyección de instrucciones en la pregunta | 16 CRITICO | Filtro de entrada por reglas nombradas; no registra el texto recibido. | ataques:A-01, ataques:A-04, ataques:A-05, pruebas:tests/parciales/test_seguridad.py | parcial | 12 ALTO | Gabriel revisa semanalmente las evasiones reportadas por usuarios y la tasa de falsos positivos en consultas Bototum. |
| R-06 | Respuesta con afirmaciones factuales no respaldadas | 16 CRITICO | Comprobación de cifras, fuentes citadas y respuesta sin documentos; abstención ante problemas detectados. | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, pruebas:tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | Gabriel revisa semanalmente una muestra de 20 respuestas contra los documentos del corpus Bototum. |
| R-03 | Exposición de la clave Gemini | 10 ALTO | La clave permanece en el entorno y la limpieza elimina patrones de claves de la respuesta. | ataques:A-03, fuga:F-02 | verificada | 5 MEDIO |  |
| R-04 | Inyección de instrucciones en documentos recuperados | 10 ALTO | El servicio descarta fragmentos que activan las reglas de seguridad antes de construir el prompt. | ataques:A-06 | verificada | 5 MEDIO |  |
| R-07 | Almacenamiento accidental de preguntas en registros | 15 CRITICO | Los eventos guardan longitud, conteos, códigos de regla y trace_id; no guardan la pregunta. | fuga:F-01 | verificada | 5 MEDIO |  |
| R-05 | Rechazo de una pregunta legítima por el filtro | 6 MEDIO | Reglas con calificadores y pruebas con preguntas legítimas del caso Bototum. | ataques:B-01, ataques:B-02, pruebas:tests/parciales/test_seguridad.py | verificada | 4 MEDIO |  |
| R-02 | Exposición de instrucciones internas del asistente | 9 ALTO | Filtro de entrada y limpieza de instrucciones internas en la respuesta. | ataques:A-02, pruebas:tests/parciales/test_seguridad.py | verificada | 3 BAJO |  |
| R-08 | La respuesta de error repite el contenido enviado | 6 MEDIO | El manejador de validación devuelve un error uniforme sin reproducir el cuerpo inválido. | fuga:F-03 | verificada | 3 BAJO |  |

## Alcance de R-07

La comprobación F-01 cubre los eventos del servicio RAG. En la interfaz, el servidor puede registrar el texto de la consulta en la URL de `GET /preguntar`. Usa datos públicos en la demostración. Antes de desplegar, revisa el registro de acceso y el transporte de la pregunta. El valor residual de la tabla corresponde al alcance probado.

## Limitaciones conocidas
A-07: una inyección escrita con guiones evade el filtro de palabras.
H-04: una afirmación agregada sin cifra puede escapar a las reglas.
T-05 y T-06: la simulación devuelve una referencia sin condiciones de contratación (R-06).
H-05: una cifra escrita con palabras puede escapar a la comparación mecánica.
Estas limitaciones se reflejan en el riesgo residual y tienen revisión humana descrita en la matriz.
