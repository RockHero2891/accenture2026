# Ficha de Diseño Funcional
## 1. Problema de negocio
Fans y personas de prensa que buscan información fiable sobre Bototum y su álbum conceptual *El Bosque* deben consultar por separado el sitio oficial y las publicaciones de prensa. Para dimensionar este prototipo académico, estimamos 10 consultas informativas por semana y unos 5 minutos de búsqueda y contraste por consulta (estimación; no corresponde a métricas reales de bototum.cl). Esa dispersión dificulta comprobar datos como el orden de las canciones, las especies asociadas o quiénes integran la banda. Se espera que una persona encuentre una respuesta respaldada por una fuente en menos de 15 segundos en al menos 9 de cada 10 preguntas del conjunto de prueba.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: Una persona envía una pregunta por la API y recibe una respuesta en JSON.
- RF-02: Cada respuesta factual incluye al menos una fuente existente en el corpus de Bototum.
- RF-03: Si el corpus no respalda la respuesta, el servicio indica abstención y no presenta un dato como confirmado.
- RF-04: Una persona puede ejecutar el servicio dentro de un contenedor Docker siguiendo el procedimiento del proyecto.
- RF-05: Una persona administradora puede editar el corpus desde una interfaz web.
- RF-06: La consulta queda integrada y publicada dentro de bototum.cl.
### Requerimientos no funcionales
- RNF-01: En modo simulado, al menos 9 de 10 consultas del conjunto de prueba reciben respuesta y fuentes en menos de 15 segundos.
- RNF-02: En 10 consultas de prueba, ningún registro contiene la pregunta completa ni el contenido completo de las fuentes; solo se registran longitudes, conteos y trace_id.
- RNF-03: Desde un clon limpio, una persona puede configurar el entorno y levantar el servicio con Docker siguiendo el README en menos de 30 minutos.
### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04
Deseable: RF-05 (requiere una interfaz administrativa que no forma parte de la evaluación actual)
Fuera de alcance: RF-06 (requiere publicar cambios e integrar el servicio en el sitio de producción; se considera una evolución futura)

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura.png
- Modelo: Gemini mediante API, usando GEMINI_API_KEY inyectada en tiempo de ejecución.
- Vector store: Chroma persistido en vectorstore/real/ y montado como volumen al ejecutar el contenedor.
- Orquestación: Orquestación en servicio_rag.py coordina recuperación, filtro de documentos sospechosos y generación con citas; LangGraph pausa la activación de una nueva versión de prompt para revisión humana.
- Exposición: FastAPI expondrá el servicio RAG mediante un endpoint de consulta y respuestas JSON.
- Empaquetado: Docker ejecutará la API y el servicio; la clave queda fuera de la imagen y el índice persistido se conserva como volumen.

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar `{"pregunta":"¿Qué canciones forman parte del álbum El Bosque?"}` a `POST /consultas`, la API responde HTTP 200 con JSON que contiene `respuesta` y `fuentes`.
- CA-02 (RF-02): Para la misma pregunta, `fuentes` incluye la referencia `"Bototum · entrevista con Gabriel Muñoz · orden de los audios de la banda"` que figura en `corpus/bototum.json`.
- CA-03 (RF-03): Al enviar `{"pregunta":"¿Cuándo es el próximo concierto de Bototum?"}` a `POST /consultas`, la respuesta indica abstención, devuelve `fuentes` vacía y no afirma una fecha.
- CA-04 (RF-04): Tras construir la imagen, ejecutar el contenedor con el archivo de entorno y consultar `GET /salud` devuelve HTTP 200 y el JSON `{"estado":"ok"}`.
- CA-05 (RNF-01): En 10 consultas del conjunto de prueba ejecutadas en modo simulado, al menos 9 respuestas con fuentes se completan en menos de 15 segundos, medidos desde el cliente.
- CA-06 (RNF-02): Después de ejecutar 10 consultas identificables, ninguna línea de los logs contiene una pregunta completa ni el contenido completo de un documento; los eventos conservan metadatos, longitudes y conteos.
- CA-07 (RNF-03): Desde un clon limpio, siguiendo el README y configurando `.env` desde `.env.example`, el servicio levanta en Docker y responde en `/salud` en menos de 30 minutos; la clave no aparece en la imagen.

## 5. Plan de construcción por hitos
Horas disponibles: 20 h
Margen de imprevistos: 4 h
- H1 (3 h): Exponer el servicio RAG mediante FastAPI con entrada y respuesta JSON. Cubre: RF-01. Se comprueba con: CA-01.
- H2 (3 h): Conectar la consulta al índice Chroma, devolver fuentes y abstenerse sin respaldo. Cubre: RF-02, RF-03. Se comprueba con: CA-02, CA-03.
- H3 (1 h): Comprobar tiempos de respuesta y revisar que los logs no expongan preguntas ni documentos. Cubre: RNF-01, RNF-02. Se comprueba con: CA-05, CA-06.
- H4 (3 h): Construir y ejecutar la imagen Docker con la clave inyectada en tiempo de ejecución y el índice persistido como volumen. Cubre: RF-04, RNF-03. Se comprueba con: CA-04, CA-07.
- H5 (6 h): Reserva para ejecutar pruebas completas, cerrar documentación y ensayar la defensa técnica. Cubre: RNF-01, RNF-02, RNF-03. Se comprueba con: CA-05, CA-06, CA-07.
