# Asistente RAG informativo de Bototum

## Descripción

Proyecto académico de la Especialización IA Accenture. Responde preguntas acotadas sobre Bototum y el EP conceptual *El Bosque* con información de un corpus local, entrega las fuentes recuperadas y se abstiene cuando no hay respaldo suficiente. Incluye una API FastAPI, una interfaz web pequeña y una ejecución simulada que permite probar el flujo sin API key ni llamadas a Gemini.

El proyecto no está integrado todavía con BototumWeb. Su objetivo actual es demostrar un flujo RAG reproducible y evaluable; la integración con el sitio es una posibilidad futura.

Prueba «¿En qué año se formó Bototum?», «¿Qué significa mongen en Pehuén?», «¿Cómo es la corteza del arrayán?» o «¿Cuánto cobran por tocar?». En simulación se muestra un fragmento literal seleccionado por vocabulario y coincidencias. Una coincidencia parcial puede ser irrelevante. Gemini realiza búsqueda semántica en modo real.

Consulta la [guía de árboles y glosario](docs/bosque.md). Las referencias de prensa se atribuyen al medio. Las condiciones de contratación requieren confirmación directa.

## Requisitos

- Python 3.14, la misma versión que utiliza `Dockerfile`.
- Git para clonar el repositorio.
- Docker Desktop con Compose solo si se desea ejecutar ambos contenedores.
- Una API key de Gemini solo para usar el modelo real. El modo simulado viene activo por omisión en Compose y no necesita credenciales.

Para obtener una copia nueva usa Git.

```text
git clone https://github.com/RockHero2891/accenture2026.git
cd accenture2026
```

## Instalación

En PowerShell, desde la raíz del repositorio, crea el entorno virtual e instala las dependencias de desarrollo. Este archivo incluye `requirements.txt` y pytest.

```text
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

En macOS/Linux sustituye la segunda línea por `source venv/bin/activate`. Si ya tienes el entorno, basta con activarlo y actualizar las dependencias.

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source venv/bin/activate
```

En PowerShell, si la política impide activar scripts, ejecuta `Set-ExecutionPolicy -Scope Process RemoteSigned` en esa ventana y vuelve a activar el entorno. También puedes usar CMD.

## Configuración

La configuración local se lee desde `.env`. Si aún no existe, copia `.env.example` como `.env` y deja `BOTOTUM_MODO_SIMULADO=1` para ejecutar sin consumo de API. En PowerShell puedes usar `Copy-Item .env.example .env`; en macOS/Linux, `cp .env.example .env`.

| Variable | Tipo | Uso |
|---|---|---|
| `GEMINI_API_KEY` | (secreto) | Credencial para el modo Gemini real; vacía en modo simulado. |
| `ENTORNO` | (configuración) | Etiqueta del entorno; por omisión, `desarrollo`. |
| `GEMINI_MODEL` | (configuración) | Nombre del modelo generativo usado en modo real. |
| `GEMINI_EMBEDDING_MODEL` | (configuración) | Modelo de embeddings usado para indexar y recuperar en modo real. |
| `GEMINI_INPUT_USD_PER_MILLION` | (configuración) | Precio de referencia para estimar tokens de entrada. |
| `GEMINI_OUTPUT_USD_PER_MILLION` | (configuración) | Precio de referencia para estimar tokens de salida. |
| `GEMINI_EMBEDDING_USD_PER_MILLION` | (configuración) | Precio de referencia para estimar embeddings. |
| `BOTOTUM_MODO_SIMULADO` | (configuración) | `1` activa el flujo reproducible sin Gemini; `0` solicita el modo real. |
| `VECTORSTORE_DIR` | (configuración) | Directorio del índice persistente; por omisión, `vectorstore`. |

Los valores de precios son referencias configurables, no una cotización vigente. No compartas ni subas `.env`: contiene credenciales y está excluido por `.gitignore`.

## Cómo arrancar

Para ejecutar la API directamente, mantén `BOTOTUM_MODO_SIMULADO=1` en `.env` y ejecuta desde la raíz:

```text
python -m uvicorn servicio.main:app --host 127.0.0.1 --port 8000
```

Con Docker Desktop iniciado, la API y la interfaz web se levantan con:

```text
docker compose up --build
```

La API queda en `http://127.0.0.1:8000` y la interfaz en `http://127.0.0.1:8080`. La interfaz envía consultas a la API; el índice y los registros de prompts se conservan en volúmenes de Compose.

## Cómo comprobar

Consulta los [ejemplos de la API](docs/api.md) y el [registro de autorrevisión](docs/prueba_transferencia.md). Para actualizar ejemplos ejecuta `python generar_api_md.py --escribir` y verifica con `python generar_api_md.py --comprobar`.

Con la API en marcha, `GET /salud` debe devolver estado `ok`. La documentación interactiva está en `http://127.0.0.1:8000/docs`.

Envía una pregunta sobre el contenido del corpus a `POST /consultas`. El cuerpo JSON usa la clave `pregunta` y admite entre 3 y 500 caracteres:

```json
{"pregunta":"¿Qué canciones forman parte del EP El Bosque?"}
```

La respuesta contiene `respuesta` y `fuentes`. En modo simulado la generación es demostrativa, pero la consulta sigue el flujo local de recuperación; no equivale a una respuesta de Gemini.

Para detener Uvicorn pulsa Ctrl+C. Para cerrar la pila usa `docker compose down`. Compose fija el directorio del índice en /app/vectorstore y solo pasa a la API la clave, el entorno y el modo junto con esa ruta.

Para la consola real del Gate 2, configura la clave y ejecuta `python servicio_rag.py`. En consola usa explícitamente `python servicio_rag.py --simulado` para evitar consumo. Consulta [la guía histórica de ejecución y evaluación](docs/guia_gate2.md) y [la evidencia del Gate 2](evidencia_gate2.md).

## Pruebas

Desde la raíz y con el entorno activo:

```text
python -m pytest -q
```

Ejecuta `python contar_friccion.py --readme README.md`, `python verificar_readme.py` y, con el puerto 8000 libre y los cambios en Git, `python probar_en_frio.py`. La última prueba instala las dependencias en un clon temporal y requiere acceso a los paquetes.

La suite es local y reproducible. Hay verificadores de entregables previos, como `verificar_readme.py`, `verificar_riesgos.py` y `verificar_matriz.py`. `verificar_stack.py` comprueba la pila Docker y requiere Docker.

## Decisiones técnicas

[Registro de decisiones](docs/decisiones.md)

- D-01. Se recupera un fragmento por pregunta para acotar el contexto.
- D-02. La simulación permite repetir la consulta sin consumo de Gemini.
- D-03. FastAPI valida la entrada antes de consultar el índice.
- D-04. Se filtran preguntas, documentos y respuestas.
- D-05. La interfaz solo se comunica con la API.
- D-06. Los ejemplos se generan con el cliente de pruebas.

El detalle de diseño y sus cambios se mantiene en `docs/decision-arquitectura.md` y `docs/ficha_diseno_funcional.md`.

## Limitaciones

[Registro de limitaciones](docs/limitaciones.md)

- LIM-01. Las órdenes con guiones pueden evitar el filtro.
- LIM-02. El simulador puede citar una fuente irrelevante al preguntar por contrataciones. No confirma tarifas ni disponibilidad.
- LIM-03. Pueden pasar afirmaciones añadidas sin cifras.
- LIM-04. Los números escritos con palabras pueden escapar al control.

- Las respuestas dependen del contenido y la cobertura del corpus `corpus/bototum.json`; una fuente ausente no puede recuperarse por el asistente.
- El modo simulado no mide la calidad de una generación real ni reemplaza una evaluación con Gemini.
- Las reglas de respaldo y seguridad son comprobaciones mecánicas; no garantizan detectar toda afirmación incorrecta o instrucción adversaria.
- La API aún no forma parte de BototumWeb y no está publicada como servicio de producción.

El seguimiento de riesgos, pruebas y hallazgos está en `docs/matriz_riesgos.md`, `docs/matriz_pruebas.md` y `docs/registro_alucinaciones.md`.

## Estructura del repositorio

| Ruta | Contenido |
|---|---|
| `servicio/` | API, esquemas, configuración, lógica y controles de respuesta. |
| `src/` | Recuperación, evaluación e integración con Gemini. |
| `corpus/bototum.json` | Información local usada por el RAG. |
| `tests/` | Pruebas de API y actividades prácticas. |
| `docs/` | Diseño, riesgos, matrices y registros del proyecto. |
| `interfaz/` | Interfaz web sencilla que llama a la API. |
| `servicio_rag.py` | Entrada del flujo RAG. |
| `main.py` | Entrada de consola del proyecto. |
| `compose.yaml` y `Dockerfile` | Servicios y configuración de la imagen API. |
| `requirements.txt` y `requirements-dev.txt` | Dependencias de ejecución y desarrollo. |

## Problemas frecuentes

| Síntoma | Qué revisar |
|---|---|
| `ModuleNotFoundError` | Sitúate en la raíz, activa `venv` e instala `requirements-dev.txt`. |
| La activación de PowerShell está bloqueada | Usa `Set-ExecutionPolicy -Scope Process RemoteSigned` en la sesión actual o activa desde CMD. |
| El puerto 8000 ya está ocupado | Cierra el proceso que usa el puerto o cambia `--port` y consulta la API en el puerto elegido. |
| El modo real indica que falta la clave | Define `GEMINI_API_KEY` en `.env`; para una prueba sin credenciales, deja `BOTOTUM_MODO_SIMULADO=1`. |
| Docker no inicia | Abre Docker Desktop y revisa `docker compose ps` y la salida de `docker compose logs`. |

---

Proyecto de Gabriel Muñoz — Especialización IA Accenture 2026.
