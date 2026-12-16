# Gate 3 · BandRAG con Bototum como perfil de referencia

Autoevaluación técnica en simulación. La nota oficial corresponde al evaluador.

| Fuente | Resultado | Reproducción |
|---|---|---|
| decisiones | 7/7 | `python verificar_decisiones.py` |
| mitigaciones | 17/17 | `python verificar_mitigaciones.py` |
| servicio | 6/6 | `python verificar_servicio.py` |
| dockerfile | 1/1 | `python verificar_dockerfile.py` |
| matriz | 6/6 | `python verificar_matriz.py` |
| parciales | 5/5 | `python verificar_parciales.py` |
| riesgos | 6/6 | `python verificar_riesgos.py` |
| readme | 8/8 | `python verificar_readme.py` |
| transferencia | 6/6 | `python verificar_transferencia.py` |
| ficha | 1/1 | `python verificar_ficha_completa.py` |
| frio | 5/5 | `python probar_en_frio.py` |
| demo | 8/8 | `python ensayo_demo.py` |
| respaldo | 8/8 | `python ensayo_demo.py --comprobar` |
| ia | 58/58 | `python -m pytest -q test_gate2.py tests/parciales/test_recuperar.py tests/parciales/test_modelo.py tests/parciales/test_bosque.py` |
| api_md | 1/1 | `python generar_api_md.py --comprobar` |
| pytest | 186/186 | `python -m pytest -q` |
| guion | 9/9 | `python medir_guion.py` |
| stack | 7/7 | `python verificar_stack.py` |
| compose | 7/7 | `python verificar_entrega.py` |
| secretos | 5/5 | `python buscar_secretos.py` |
| ejecucion | 5/5 | `python verificar_ejecucion.py` |
| registro | 6/6 | `python verificar_registro.py` |

## Rúbrica

| Criterio | Puntos | Máximo |
|---|---:|---:|
| C1 Problema, requerimientos y arquitectura | 10.00 | 10 |
| C2 Funcionamiento de extremo a extremo | 25.00 | 25 |
| C3 IA, orquestación y RAG | 15.00 | 15 |
| C4 FastAPI y Docker | 15.00 | 15 |
| C5 Calidad y pruebas | 10.00 | 10 |
| C6 Seguridad, riesgos y trazabilidad | 10.00 | 10 |
| C7 Documentación técnica | 5.00 | 5 |
| C8 Demostración técnica | 10.00 | 10 |

APRUEBA · 100.00/100 · nota automática 7.0/7

Docker incluido

Bloqueos técnicos o archivos ausentes — ninguno

EVALÚA NC-3 · El docente confirma la modalidad de demostración. El video es opcional según la actualización comunicada por la banda.

EVALÚA NC-4 · Los datos son reales, públicos o facilitados por Bototum para difusión. La simulación afecta al modelo. El docente debe confirmar la admisibilidad del corpus.

El resultado no acredita disponibilidad de Gemini, precisión universal, transferencia a otra persona ni compatibilidad con todos los equipos.

## Alcance de la revisión

El [diagrama](../README.md#arquitectura) cubre ambos perfiles. Las pruebas de seguridad revisan los eventos internos del RAG. Como detalla la [ficha funcional](ficha_diseno_funcional.md), la interfaz puede dejar la pregunta en el registro HTTP de acceso. La puntuación automática no comprueba la privacidad de ese canal.

## Comprobaciones adicionales de BandRAG

La evaluación automática anterior usa Bototum como perfil de referencia. Marea Cobre es una banda inventada para la demostración. Las siguientes consultas reales se realizaron por separado, sin guardar claves. La disponibilidad del proveedor puede cambiar.

| Perfil | Modelo que respondió | Evidencia |
|---|---|---|
| Bototum | gemini-3.8-flash | `trace-04967c72ee` · Siete canciones de El Bosque, con Roble en quinto lugar y cita de la entrevista. |
| Marea Cobre | gemini-3.5-flash-lite | `trace-64fcdfcaa3` · Muelle Azul, Radio de Niebla y Última Boya, con cita del libreto ficticio. |

En Docker se hicieron cuatro consultas por turno al cambiar de Bototum a Marea Cobre y volver a Bototum con los mismos volúmenes. El repertorio, los integrantes y las condiciones de contratación correspondieron al perfil activo. Al preguntar por el álbum del otro perfil el servicio se abstuvo en los tres turnos. El enlace de WhatsApp solo estuvo disponible en Bototum.

Para repetir la comparación consulta el [README](../README.md#dos-bandas-con-el-mismo-servicio). Las pruebas de regresión se ejecutan con `python -m pytest tests/test_bandas.py -q`.

### Pruebas de Roble

El corpus de Bototum contiene 74 fichas. La suite, sus cuatro movimientos, la interpretación y el glosario se prueban en [test_bosque.py](../tests/parciales/test_bosque.py). Se añadieron 21 casos con consultas en español, términos de la letra y variantes de escritura.

En una prueba independiente con Gemini, el modelo 3.6 Flash respondió sobre Püllü, los movimientos y la tercera parte con sus fuentes. La pregunta sobre el simbolismo tuvo fallos de disponibilidad y una abstención. Tras explicitar la interpretación en el corpus, se repitió la consulta con 3.5 Flash Lite como primera opción y respondió con la lectura propuesta de la vida en comunidad después del fuego. La disponibilidad y el texto generado pueden variar.
