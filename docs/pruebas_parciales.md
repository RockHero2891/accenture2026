# Plan de pruebas parciales

Las pruebas de abajo usan datos pequeños, dobles locales y `monkeypatch`. No llaman a Gemini, no acceden a la red y no inician Docker.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| Configuración | variables de entorno | entorno, estado y clave o error seguro | `monkeypatch` | `tests/parciales/test_config.py` | `servicio/config.py`: `if not clave:` → `if False:` | sí |
| Carga del corpus | ruta a JSON | lista validada de documentos | archivo temporal | `tests/parciales/test_corpus.py` | `src/indexar_corpus.py`: `if not registros:` → `if registros is None:` | sí |
| Recuperación | índice y pregunta | lista de documentos ordenados | índice en memoria | `tests/parciales/test_recuperar.py` | `servicio/cadena.py`: limitar `include` a `metadatas` | sí |
| Contexto y prompt | pregunta y documentos | prompt de texto con contexto y fuentes | documentos escritos en la prueba | `tests/parciales/test_contexto.py` | `servicio/cadena.py`: quitar el índice `[n]` de cada fuente | sí |
| Filtro documental | documentos recuperados | documentos seguros y descartados | documentos locales | `tests/parciales/test_documentos.py` | `servicio_rag.py`: omitir la búsqueda de patrones sospechosos | sí |
| Interpretación del modelo | JSON o bloques de texto | texto, abstención e índices válidos | salida fija | `tests/parciales/test_modelo.py` | `servicio/cadena.py`: vaciar la lista de índices de cita | sí |
| Empaquetado y abstención | respuesta, citas y documentos | respuesta, fuentes únicas, citas y estado | documentos locales | `tests/parciales/test_empaquetar.py` | `servicio/cadena.py`: no abstener cuando no hay citas | sí |
| Regla simulada sin respaldo | pregunta | indicador booleano de abstención | ninguno | `tests/parciales/test_logica.py` | `servicio/logica.py`: eliminar la condición de año y verbo de formación | sí |
| Contratos | fragmentos y valores de salida | valor validado o error sin datos | documento local | `tests/parciales/test_contratos.py` | `servicio/contratos.py`: permitir campos extra en Fragmento | sí |

La columna de detección se completó ejecutando cada cambio en una copia temporal con `verificar_defectos.py`. La ejecución completa con Docker se comprueba aparte en la actividad del bloque 40.
