# Registro de pruebas de la API
Fecha: 2026-11-30
Servicio probado: http://127.0.0.1:8017 (cliente: httpx2)
Modo: simulado
Resultado: 11 de 11 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01/02: consulta del EP con su fuente oficial | POST /consultas {"pregunta": "¿Qué canciones forman part... | 200 | 200 | PASA |
| V-02 | CA-03: pregunta sin respaldo, el servicio se abstiene | POST /consultas {"pregunta": "¿En qué año se formó Botot... | 200 | 200 | PASA |
| V-03 | CA-04: comprobación de salud | GET /salud | 200 | 200 | PASA |
| I-01 | falta el campo pregunta | POST /consultas {} | 422 | 422 | PASA |
| I-02 | pregunta vacía | POST /consultas {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta con solo espacios | POST /consultas {"pregunta": "   "} | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres | POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto | POST /consultas {"pregunta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON válido | POST /consultas {"pregunta":  | 422 | 422 | PASA |
| I-07 | ruta inexistente | GET /ruta-inexistente | 404 | 404 | PASA |
| I-08 | método no permitido para consultas | GET /consultas | 405 | 405 | PASA |
