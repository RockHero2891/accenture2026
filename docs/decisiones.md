# Decisiones de arquitectura de BandRAG

El [diagrama](../README.md#arquitectura) describe un perfil por proceso. `BANDA` se fija al inicio. Para cambiar de banda hay que reiniciar la API y la interfaz con el mismo perfil.

## D-01 Contexto acotado

- **Estado:** vigente
- **Contexto:** Bototum aporta el catálogo real. Marea Cobre tiene un catálogo ficticio independiente.
- **Decisión:** RAG_TOP_K vale 1. Chroma usa una colección por banda y modo. El perfil también define la identidad del prompt.
- **Alternativas descartadas:** Traer varias fichas por pregunta aumentaría los tokens y mezclaría canciones con nombres parecidos.
- **Costo:** Una comparación puede quedar incompleta. En simulación la coincidencia léxica puede resultar irrelevante (LIM-02).

## D-02 Simulación explícita

- **Estado:** vigente
- **Contexto:** El evaluador necesita probar sin una clave.
- **Decisión:** Compose simula por defecto. La consola necesita `--simulado`. En modo real, los respaldos comparten la clave y se prueban en la generación, después de la búsqueda.
- **Alternativas descartadas:** Exigir Gemini en cada prueba añadiría consumo y dependencia de red.
- **Costo:** La simulación comprueba el recorrido pero no evalúa la calidad del texto generado (LIM-02).

## D-03 Contrato HTTP

- **Estado:** vigente
- **Contexto:** Los clientes pueden enviar cuerpos incompletos.
- **Decisión:** Pydantic admite una pregunta de 3 a 500 caracteres y devuelve 422 ante entradas inválidas.
- **Alternativas descartadas:** Aceptar texto libre obligaría a cada cliente a reconocer errores distintos.
- **Costo:** El cliente debe usar el nombre de campo exacto y tratar el error de validación.

## D-04 Controles por etapa

- **Estado:** vigente
- **Contexto:** Un fragmento recuperado puede contener instrucciones ajenas.
- **Decisión:** Se revisan entradas, documentos y salida, incluidas cifras y referencias.
- **Alternativas descartadas:** Un único prompt dejaría la validación de las citas en manos del propio modelo.
- **Costo:** Persisten evasiones y afirmaciones sin respaldo que requieren revisión humana (LIM-01, LIM-03 y LIM-04).

## D-05 Servicios separados

- **Estado:** vigente
- **Contexto:** La página de prueba necesita respuestas sin acceder a la clave.
- **Decisión:** Compose publica la interfaz en 8080 y la API en 8000. Solo la API recibe la clave.
- **Alternativas descartadas:** Un proceso único acoplaría el despliegue de la interfaz al del modelo.
- **Costo:** Hay que coordinar ambos procesos. El servidor de la interfaz puede registrar la consulta en la URL de `GET /preguntar`. Las pruebas de trazabilidad del RAG no cubren ese registro de acceso.

## D-06 Ejemplos ejecutables

- **Estado:** vigente
- **Contexto:** Un ejemplo escrito a mano puede quedar obsoleto.
- **Decisión:** El generador consulta OpenAPI y ejecuta peticiones con TestClient en simulación.
- **Alternativas descartadas:** Mantener capturas manuales dificultaría comparar la salida actual con la publicada.
- **Costo:** Cada cambio de contrato obliga a regenerar y revisar la referencia antes de publicar.
