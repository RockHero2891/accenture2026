# Gate 3 · Bototum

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
| ia | 37/37 | `python -m pytest -q test_gate2.py tests/parciales/test_recuperar.py tests/parciales/test_modelo.py tests/parciales/test_bosque.py` |
| api_md | 1/1 | `python generar_api_md.py --comprobar` |
| pytest | 163/163 | `python -m pytest -q` |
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
