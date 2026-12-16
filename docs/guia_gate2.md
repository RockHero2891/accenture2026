# Servicio RAG informativo de Bototum — Gate 2

> Guía histórica. Las referencias al EP, al corpus inicial y a los requisitos de esa etapa describen el Gate 2. El [README de BandRAG](../README.md) contiene la instalación actual, el álbum de siete canciones y la demostración con Marea Cobre.

Este proyecto responde preguntas sobre Bototum y el EP conceptual *El Bosque*. Recupera información de un corpus propio, filtra documentos sospechosos, genera una respuesta con Gemini y devuelve las fuentes, la traza, los tokens, la latencia y una estimación de costo. Si el corpus confiable no alcanza, se abstiene.

El flujo RAG se puede ejecutar en consola con `servicio_rag.py` o exponer mediante una API FastAPI (`servicio/`). La API es un hito del Módulo 3; todavía no está integrada con BototumWeb.

## Inicio limpio

Requisitos: Python 3.10 o superior, Git y una API key de Gemini para la corrida real.

```powershell
git clone https://github.com/RockHero2891/accenture2026.git
cd accenture2026
python -m venv venv
```

Si ya tienes un entorno virtual llamado `venv`, puedes activarlo directamente. Si aún no existe, créalo como arriba. Actívalo en Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

En macOS/Linux, crea y activa el entorno así:

```bash
python3 -m venv venv
source venv/bin/activate
```

Instala dependencias y crea `.env` a partir del ejemplo:

```bash
python -m pip install -r requirements.txt
```

Copia `.env.example` como `.env`; agrega tu `GEMINI_API_KEY`. La clave no debe compartirse ni subirse a Git. Los precios configurables del ejemplo sirven para estimar costo; confirma las tarifas actuales de tu cuenta antes de reportarlo.

## Indexar y ejecutar la consulta real

Desde la raíz del repositorio, con el entorno activo:

```bash
python -m src.indexar_corpus
python servicio_rag.py
```

El indexador crea `vectorstore/real/` la primera vez. En ejecuciones siguientes compara IDs y contenido, incorpora documentos nuevos, actualiza los modificados y quita IDs que ya no están en el corpus. Ejecutar otra vez no duplica los registros. El servicio también verifica y actualiza el índice al abrirlo.

Al iniciar `servicio_rag.py`, escribe una pregunta y presiona Enter. Usa `/ejemplos` para sugerencias y `/salir` para terminar. También se puede hacer una consulta de una sola ejecución:

```bash
python servicio_rag.py --pregunta "¿Qué especie inspira la canción Pehuén?"
```

La primera indexación y cada consulta real requieren conexión con los servicios Gemini. El índice persistido es local y no se sube al repositorio.

## Preguntas sugeridas para la evaluación

- ¿Qué canciones forman parte del EP *El Bosque*?
- ¿Qué especie inspira la canción “Pehuén”?
- ¿Quiénes integran Bototum?
- ¿Qué publicó Supersonic Press sobre el EP?
- ¿En qué año se formó Bototum? (debe abstenerse si no encuentra respaldo)

## API FastAPI (Bloque 35)

Desde la raíz del repositorio y con el entorno virtual activo, inicia el servicio:

```powershell
python -m uvicorn servicio.main:app --reload
```

La documentación interactiva queda en <http://127.0.0.1:8000/docs> y el estado del servicio en <http://127.0.0.1:8000/salud>. Para consultar el RAG real, envía una petición a `POST /consultas`:

```json
{
  "pregunta": "¿Qué canciones forman parte del EP El Bosque?"
}
```

El endpoint responde con `respuesta` y `fuentes`. Arrancar la API y abrir su documentación no requiere una clave Gemini; una consulta real sí requiere `GEMINI_API_KEY` en `.env` y conexión con Gemini. La API llama al flujo existente del Módulo 2 de forma diferida, al recibir una consulta.

Comprueba los criterios de la ficha y la documentación con:

```powershell
python verificar_fastapi.py
python verificar_servicio.py
```

El verificador usa respuestas controladas para comprobar el contrato HTTP sin hacer llamadas pagadas al modelo. No reemplaza la prueba de una consulta real.

### Validación y pruebas (Bloque 36)

La API recorta espacios y acepta preguntas entre 3 y 500 caracteres. Los errores de entrada, HTTP e internos usan un JSON común (`codigo`, `mensaje` y, si corresponde, `campos`); los errores 500 no devuelven el detalle de la excepción. Las respuestas posibles están descritas en `/docs`.

La tabla adaptada al proyecto contiene casos válidos e inválidos. Para ejecutar las pruebas dentro de la aplicación:

```powershell
python -m pytest -q
```

Para ejecutar la misma tabla por HTTP real sin consumir Gemini, activa el modo simulado en la terminal del servidor y levántalo:

```powershell
$env:BOTOTUM_MODO_SIMULADO = "1"
python -m uvicorn servicio.main:app --reload
```

En otra terminal, desde la raíz del repositorio:

```powershell
python cliente_externo.py
python registrar_pruebas.py
```

El último comando genera `docs/registro_pruebas.md`; el registro debe mostrar todos los casos como `PASA`. El modo simulado es solo para pruebas reproducibles. Para usar Gemini, cambia `BOTOTUM_MODO_SIMULADO` a `0` y configura una clave válida en `.env`.

La salida presenta eventos JSON con el mismo `trace_id`, seguidos del resultado del servicio:

```json
{
  "trace_id": "trace-...",
  "respuesta": "...\nFuentes: [1] Sitio oficial de Bototum...",
  "fuentes": ["Sitio oficial de Bototum..."],
  "citas": [{"indice": 1, "fuente": "Sitio oficial de Bototum..."}],
  "abstencion": false,
  "version_prompt": "huella_sha256",
  "modelo": "gemini-3.6-flash",
  "simulado": false,
  "tokens": {"entrada": 0, "salida": 0, "total": 0},
  "latencia_ms": 0.0,
  "costo_usd_estimado": 0.0
}
```

Los valores numéricos son ilustrativos. El costo combina tokens informados por Gemini con una estimación sencilla del costo del embedding de la pregunta; esa aproximación se identifica explícitamente en la salida. Las tarifas de referencia están en la [página oficial de precios de Gemini](https://ai.google.dev/gemini-api/docs/pricing).

## Modo simulado y supervisión humana

Para recorrer el pipeline sin llamadas de API ni consumo:

```bash
python servicio_rag.py --simulado --pregunta "¿Qué canciones forman parte de El Bosque?"
```

El índice simulado se guarda separado en `vectorstore/simulado/` para no mezclar dimensiones o embeddings con el índice real. Su recuperación léxica solo ejercita el flujo: para evaluar calidad de recuperación usa el índice real con Gemini.

Para demostrar el punto de supervisión del Bloque 32:

```bash
python servicio_rag.py --supervision
```

LangGraph pausa la ejecución, muestra la huella de la versión propuesta y espera una decisión humana. Después continúa con esa misma instancia y `thread_id`, registrando aprobación o rechazo.

## Evaluación de recuperación y criterios Gate 2

Las consultas evaluativas tienen IDs relevantes propios del corpus Bototum. Tras indexar con Gemini:

```bash
python -m src.evaluacion_recuperacion
```

Guarda precisión@k y recall@k por caso y promedio en `resultados_evaluacion.txt`. Es una muestra breve diseñada para el prototipo, no una garantía general.

Ejecuta el autochequeo de los criterios no compensables:

```bash
python -m pytest test_gate2.py -v
```

Las pruebas usan Chroma temporal y componentes simulados: comprueban el flujo, citación, logs sin consulta cruda y pausa/reanudación de supervisión, sin consumir la API.

En la salida del modo real, revisa los campos `tokens`, `latencia_ms`, `tiempos_etapa` y `costo_usd_estimado`. Guarda una ejecución real con fecha en `evidencia_gate2.md` antes de entregar; una salida simulada no reemplaza esa evidencia salvo que el servicio real no se pueda llamar, y en tal caso hay que identificarla como simulada.

## Corpus y fuentes

En esa entrega, `corpus/bototum.json` contenía nueve registros breves: perfil de banda, EP, seis fichas de canciones y una síntesis atribuida a Supersonic Press. La cobertura periodística se resume y se identifica como fuente externa; no se copia la nota íntegra ni se incluyen letras.

Los documentos oficiales se basan en el contenido del sitio de Bototum; la nota externa corresponde a [Supersonic Press](https://supersonicpress.cl/nota?id=bototum-rock-progresivo-y-folclor-chileno-en-un-viaje-por-el-bosque-nativo). Si se modifica el corpus, conserva IDs estables y fuentes explícitas, y vuelve a indexar.

## Estructura principal

```text
servicio_rag.py              Servicio ejecutable de Gate 2
main.py                      Alias de entrada opcional
servicio/                    Modelos, lógica adaptadora y API FastAPI
casos.py                     Tabla reutilizable de casos HTTP válidos e inválidos
tests/test_api.py            Suite pytest de casos y errores
cliente_externo.py           Ejecución de la tabla contra Uvicorn por HTTP real
registrar_pruebas.py         Genera docs/registro_pruebas.md
verificar_servicio.py        Comprobación de documentación y criterios de la API
corpus/bototum.json           Documentos fuente con IDs estables
src/indexar_corpus.py         Carga/validación e indexación incremental
src/recuperacion.py           Prompt RAG y recuperación semántica
src/evaluacion_recuperacion.py Métricas propias del corpus Bototum
test_gate2.py                 Cuatro no compensables
grafo_supervision.py          Ejercicio de LangGraph del curso
logging_rag.py                Ejercicio del filtro/logging integrado
matriz_riesgos.py             Riesgos y controles
registro_prompts.py           Laboratorio de versionado
```

Los otros archivos del repositorio conservan ejercicios de los bloques previos. El dataset de tuning corresponde a un laboratorio del curso y no se usa para el caso Bototum.

## Decisiones y límites

- Se usa RAG porque el conocimiento es pequeño, factual, actualizable y debe citarse; la matriz del caso está en `decision_personalizacion.md`.
- Se recupera un documento por consulta (`top-k=1`): el corpus es breve y sus registros son fichas atómicas; la ficha del EP consolida su lista completa. La configuración prioriza precisión y fue contrastada con las cinco preguntas evaluativas.
- La versión del prompt se identifica con SHA-256 abreviado y aparece en cada traza.
- Cada huella del prompt se registra una vez en `prompts/registro_versiones.json` durante las consultas; también puedes crear el registro con `python registro_prompts.py`.
- Los eventos internos del RAG guardan longitudes, conteos, versión, tiempo y tokens. El registro HTTP de la interfaz puede incluir la pregunta en la URL.
- El filtro básico detecta patrones conocidos de prompt injection; no constituye una defensa universal.
- La supervisión implementada controla la activación de una versión de prompt. El prototipo no ejecuta acciones externas ni administra la web de Bototum.
- El precio informado es estimado y puede variar según modalidad, plan, región y cambios del proveedor.

## Requisitos

Para ejecutar la entrega del Bloque 38 necesitas Git, Docker Desktop con Docker Compose y conexión a Internet durante la primera construcción de las imágenes. El modo simulado se inicia sin cuenta Gemini y no genera consumo. Para respuestas reales configura una API key propia de Google AI Studio.

## Configuración

Copia `.env.example` a `.env` en la raíz del proyecto. El archivo `.env` es local y está excluido de Git.

| Variable | Uso |
|---|---|
| `GEMINI_API_KEY` | Clave privada necesaria para ejecutar el RAG real. Déjala vacía para el modo simulado. |
| `ENTORNO` | Nombre informativo del entorno que se muestra en la salud de la API. |
| `GEMINI_MODEL` | Modelo generativo configurado para respuestas reales. |
| `GEMINI_EMBEDDING_MODEL` | Modelo de embeddings para indexar y recuperar en el RAG real. |
| `GEMINI_INPUT_USD_PER_MILLION` | Precio de referencia usado en la estimación de tokens de entrada. |
| `GEMINI_OUTPUT_USD_PER_MILLION` | Precio de referencia para tokens de salida. |
| `GEMINI_EMBEDDING_USD_PER_MILLION` | Precio de referencia para embeddings. |
| `BOTOTUM_MODO_SIMULADO` | `1` ejecuta una demostración reproducible sin Gemini; `0` permite usar la clave y los modelos reales. |

El `.env.example` deja `BOTOTUM_MODO_SIMULADO=1` para que una instalación limpia funcione sin secretos.

## Cómo arrancar

Desde la raíz del repositorio, crea `.env` copiando `.env.example` y levanta la aplicación:

```powershell
Copy-Item .env.example .env
docker compose up -d --build --wait
```

La API se publica en `http://localhost:8000` y su documentación en `http://localhost:8000/docs`. La interfaz web queda en `http://localhost:8080`. En el modo simulado, el campo de pregunta ya contiene un ejemplo listo para enviar.

## Cómo comprobar que funciona

Abre `http://localhost:8080`, pregunta qué canciones forman parte del EP *El Bosque* y confirma que la respuesta muestre sus fuentes. La API también se puede revisar en `http://localhost:8000/salud` y consultar desde `http://localhost:8000/docs`.

Para ejecutar las verificaciones reproducibles desde Python 3.14 con el entorno virtual activo:

```powershell
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python verificar_imagen.py bototum-rag/api:0.3
python verificar_stack.py
python buscar_secretos.py bototum-rag/api:0.3
python verificar_entrega.py
```

`verificar_stack.py` usa el modo simulado y detiene el stack al terminar. `verificar_imagen.py` borra su contenedor temporal al finalizar.

## Cómo detener

Detén ambos servicios desde la raíz:

```powershell
docker compose down
```

Los volúmenes locales conservan el índice RAG y el registro de versiones de prompt entre reinicios. Para borrarlos también, ejecuta `docker compose down --volumes`.

## Problemas frecuentes

- **Docker no está iniciado:** abre Docker Desktop y comprueba `docker info` antes del comando Compose.
- **El puerto 8000 o 8080 ya está ocupado:** detén la aplicación que lo utiliza y vuelve a ejecutar `docker compose up -d --build --wait`.
- **La interfaz indica que la API no está disponible:** revisa `docker compose ps` y los registros con `docker compose logs api interfaz`.
- **Gemini indica configuración incompleta:** confirma que `.env` contiene una clave válida y `BOTOTUM_MODO_SIMULADO=0`; no compartas la clave en capturas ni en Git.
- **La primera construcción tarda:** Docker descarga la imagen de Python e instala las dependencias; las siguientes compilaciones reutilizan la caché.

### Estructura del despliegue controlado

`compose.yaml` arranca `api` e `interfaz` como contenedores separados. La interfaz espera a que la API supere su comprobación de salud y se comunica con ella por la red privada de Compose. Cada imagen usa una etiqueta fija, ejecuta como usuario sin privilegios y tiene un `HEALTHCHECK`.

### Pruebas parciales y contratos (Bloque 39)

Las pruebas por componente se ejecutan localmente y no requieren Docker, red ni una clave Gemini:

```powershell
python -m pytest tests/parciales -q
python diagnostico.py
python verificar_parciales.py
```

El plan está en `docs/pruebas_parciales.md`. `verificar_parciales.py` vuelve a introducir defectos controlados en copias temporales para comprobar que las pruebas los detectan.

### Ejecución end-to-end simulada (Bloque 40)

Con el entorno virtual activo y Docker iniciado, habilita el modo simulado y reconstruye la composición. El modo simulado no llama a Gemini:

```powershell
$env:BOTOTUM_MODO_SIMULADO = "1"
docker compose up -d --build --wait --wait-timeout 120
python -m pytest -q
python ejecutar_escenarios.py --dos-veces
python verificar_ejecucion.py
```

Los escenarios recorren por defecto la interfaz del puerto 8080; `python ejecutar_escenarios.py --destino api` los envía directamente a la API del puerto 8000. Las categorías incluyen consultas frecuentes, variantes, preguntas fuera de alcance, errores esperados y controles. Los ajustes medidos, incluido el experimento descartado, quedan en `docs/bitacora_ajustes.md`.

### Registro de evidencia completa (Bloque 41)

Con el stack simulado levantado y `python verificar_ejecucion.py` en 5/5, confirma primero el código y ejecuta:

```powershell
git status --short
git add -A
git commit -m "solucion lista para registrar la ejecucion"
python registrar_ejecucion.py
```

Completa en `docs/registro_ejecucion.md` las secciones “Qué se observó”, “Qué no se probó” y “Siguiente paso”; conserva intacta la zona entre `AUTO:INICIO` y `AUTO:FIN`. Verifica y guarda la evidencia:

```powershell
python verificar_ejecucion.py
python verificar_registro.py
git add docs/ registrar_ejecucion.py verificar_registro.py
git commit -m "registra la evidencia de ejecucion completa"
git push
```

## Autor

Gabriel Muñoz — Especialización en Inteligencia Artificial, Accenture 2026.
