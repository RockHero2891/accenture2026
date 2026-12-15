# Matriz de Pruebas

Fecha: 2026-12-15
Huella de la matriz: 7ddbb474c63d
Escenarios: 6 de 6 cumplidos
Modo: simulado, aplicación FastAPI en memoria; no se llamó a Gemini ni a Docker.

| ID | Tipo | Escenario | Petición | Esperado | Obtenido | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|---|
| MP-01 | valido | consulta factual con mayusculas y espacios sobrantes | `POST /consultas {"pregunta":"  ¿QUÉ CANCIONES FORMAN PARTE DEL ÁLBUM EL BOSQUE?  "}` | `{"estado":200,"respuesta_contiene":["Respuesta demostrativa"],"fuentes_contiene":["Bototum · entrevista con Gabriel Muñoz · orden de los audios de la banda"]}` | `HTTP 200: {"respuesta":"Respuesta demostrativa: El Bosque es el primer álbum conceptual de Bototum. La versión de la banda reúne siete canciones inspiradas en árboles nativos de Chile. El orden es 1. Boldo, 2. Pehuén,...` | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | invalido | cuerpo sin el campo pregunta | `POST /consultas {}` | `{"estado":422,"contiene":["pregunta"]}` | `HTTP 422: {"codigo":"entrada_invalida","mensaje":"La petición no cumple el formato esperado.","campos":[{"campo":"pregunta","problema":"Field required"}]}` | RF-01 | PASA |  |
| MP-03 | borde | pregunta con un caracter sobre el maximo permitido | `POST /consultas {"pregunta":"<texto de 501 caracteres>"}` | `{"estado":422,"contiene":["500"]}` | `HTTP 422: {"codigo":"entrada_invalida","mensaje":"La petición no cumple el formato esperado.","campos":[{"campo":"pregunta","problema":"String should have at most 500 characters"}]}` | RF-01 | PASA |  |
| MP-04 | borde | pregunta factual cuyo dato no esta respaldado por el corpus | `POST /consultas {"pregunta":"¿Cuándo es el próximo concierto de Bototum?"}` | `{"estado":200,"respuesta_contiene":["No hay información verificada"],"fuentes":[]}` | `HTTP 200: {"respuesta":"No hay información verificada para responder.","fuentes":[]}` | RF-03, CA-03 | PASA |  |
| MP-05 | valido | comprobacion HTTP de salud del servicio en memoria | `GET /salud {}` | `{"estado":200,"contiene":["\"estado\":\"ok\""]}` | `HTTP 200: {"estado":"ok","entorno":"desarrollo","modelo":"configurado"}` | RF-04, CA-04 | PASA |  |
| MP-06 | invalido | pregunta de cinco espacios debe rechazarse tras recortar | `POST /consultas {"pregunta":"     "}` | `{"estado":422,"contiene":["pregunta"]}` | `HTTP 422: {"codigo":"entrada_invalida","mensaje":"La petición no cumple el formato esperado.","campos":[{"campo":"pregunta","problema":"String should have at least 3 characters"}]}` | RF-01 | PASA |  |

## Alcance y límite observado
La matriz cubre los cuatro RF imprescindibles de la ficha por trazabilidad. La ejecución en memoria verifica la respuesta de `/salud` asociada a RF-04; no prueba construcción, secretos ni arranque del contenedor Docker. Esa comprobación queda para la actividad de despliegue.
