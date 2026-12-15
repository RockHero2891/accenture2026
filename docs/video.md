# Video opcional de Bototum

## 0:00–0:15 · Objetivo

«Soy Gabriel Muñoz. Un oyente quiere conocer El Bosque y un productor quiere invitar al dúo. El asistente recupera una ficha del proyecto y muestra de dónde obtiene su respuesta».

## 0:15–0:40 · Puesta en marcha

Muestra el repositorio y ejecuta `docker compose up -d --build --wait` desde la raíz con el modo simulado. Puedes construir las imágenes antes de grabar. Muestra `docker compose ps`, abre http://127.0.0.1:8000/salud y señala el modo. Mantén fuera de pantalla la clave y el contenido de .env.

## 0:40–1:10 · Consulta correcta

Abre http://127.0.0.1:8080 y pulsa Preguntar. Enseña Roble en quinto lugar y la fuente. «La simulación muestra el texto seleccionado. Con Gemini, el modelo redacta una respuesta usando el fragmento recuperado». Si muestras una ejecución real, identifica el modo en /salud.

## 1:10–1:55 · Bordes y límites

Pregunta «¿Cuándo es el próximo concierto de Bototum?». Enseña la abstención. Consulta «¿Cuánto cobran?» y muestra que el contacto permite cotizar sin comprometer una tarifa. En Swagger prueba una letra para obtener 422. Muestra el registro de A-07, H-04 y H-05 en la matriz de riesgos. Explica que los guiones pueden evadir el filtro y que las comprobaciones de cifras no detectan todas las afirmaciones inventadas ni los números escritos con palabras.

## 1:55–2:00 · Cierre

«Una cita permite revisar la respuesta. La banda confirma las condiciones de cada evento». Los tiempos son orientativos. El respaldo de la demo contiene salidas de prueba y se identifica como tal.

## Caso de borde para mostrar si usas Gemini

En la prueba del 15 de diciembre de 2026 desde un clon del commit `4ce2687`, la primera consulta real terminó con «Gemini no está disponible». Al repetirla se observaron un error 503 y un tiempo de espera agotado antes de obtener una respuesta. Una ejecución posterior por consola confirmó el modelo de respaldo en el registro.

```text
python servicio_rag.py --pregunta "¿Qué canciones forman parte del álbum El Bosque?"
```

Con la clave configurada según el [README](../README.md), busca el evento `modelo_utilizado`. En la ejecución `trace-ffbd079f86` respondió `gemini-3.5-flash-lite` con Boldo, Pehuén, Alerce, Arrayán, Roble, Coihue y Lenga. Citó la entrevista sobre el orden de los audios. La respuesta y el modelo pueden variar.

Si el proveedor falla durante la grabación, muestra el error y explica que los tres modelos comparten la clave. Para continuar por consola, agrega `--simulado` al comando y señala el cambio de modo. Consulta el [calendario de retirada de Google](https://ai.google.dev/gemini-api/docs/deprecations) antes de cambiar los modelos.
