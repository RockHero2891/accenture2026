# API de Bototum

Inicia la API según el README. Los ejemplos usan simulación, entorno desarrollo y clave vacía. En PowerShell o Bash puedes copiar la línea de Python con el entorno activo. Los comandos curl usan Bash.

## E-01 · GET /salud · HTTP 200

Comprobar el servicio

```bash
curl -i http://127.0.0.1:8000/salud
python -c "import httpx; print(httpx.get('http://127.0.0.1:8000/salud', timeout=60).json())"
```

```json
{
  "estado": "ok",
  "modo": "simulado",
  "entorno": "desarrollo",
  "modelo": "sin clave"
}
```

## E-02 · POST /consultas · HTTP 200

Consultar información de Bototum

JSON obligatorio con pregunta de 3 a 500 caracteres.

```bash
curl -i http://127.0.0.1:8000/consultas -H 'Content-Type: application/json' -d '{"pregunta": "¿Quiénes son Luma y Litre?"}'
python -c "import httpx; print(httpx.post('http://127.0.0.1:8000/consultas', json={'pregunta': '¿Quiénes son Luma y Litre?'}, timeout=60).json())"
```

```json
{
  "respuesta": "Respuesta demostrativa: Bototum es un power dúo chileno integrado por Luma y Litre. Su propuesta combina rock progresivo con raíces folclóricas chilenas. El sitio oficial presenta la música y el universo visual de la banda.\nFuentes: [1] Sitio oficial de Bototum: https://bototum.cl/",
  "fuentes": [
    "Sitio oficial de Bototum: https://bototum.cl/"
  ]
}
```

## E-03 · POST /consultas · HTTP 200

Consultar información de Bototum

JSON obligatorio con pregunta de 3 a 500 caracteres.

```bash
curl -i http://127.0.0.1:8000/consultas -H 'Content-Type: application/json' -d '{"pregunta": "¿Cuándo es el próximo concierto de Bototum?"}'
python -c "import httpx; print(httpx.post('http://127.0.0.1:8000/consultas', json={'pregunta': '¿Cuándo es el próximo concierto de Bototum?'}, timeout=60).json())"
```

```json
{
  "respuesta": "No hay información verificada para responder.",
  "fuentes": []
}
```

## E-04 · POST /consultas · HTTP 422

Consultar información de Bototum

JSON obligatorio con pregunta de 3 a 500 caracteres.

```bash
curl -i http://127.0.0.1:8000/consultas -H 'Content-Type: application/json' -d '{"pregunta": "a"}'
python -c "import httpx; print(httpx.post('http://127.0.0.1:8000/consultas', json={'pregunta': 'a'}, timeout=60).json())"
```

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La petición no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "String should have at least 3 characters"
    }
  ]
}
```

## E-05 · POST /consultas · HTTP 422

Consultar información de Bototum

JSON obligatorio con pregunta de 3 a 500 caracteres.

```bash
curl -i http://127.0.0.1:8000/consultas -H 'Content-Type: application/json' -d '{"question": "Bototum"}'
python -c "import httpx; print(httpx.post('http://127.0.0.1:8000/consultas', json={'question': 'Bototum'}, timeout=60).json())"
```

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La petición no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "Field required"
    }
  ]
}
```

## E-06 · POST /consultas · HTTP 200

Consultar información de Bototum

JSON obligatorio con pregunta de 3 a 500 caracteres.

```bash
curl -i http://127.0.0.1:8000/consultas -H 'Content-Type: application/json' -d '{"pregunta": "¿En qué año se formó Bototum?"}'
python -c "import httpx; print(httpx.post('http://127.0.0.1:8000/consultas', json={'pregunta': '¿En qué año se formó Bototum?'}, timeout=60).json())"
```

```json
{
  "respuesta": "Respuesta demostrativa: Según Supersonic Press, Bototum se formó en diciembre de 2025. El medio sitúa la propuesta en el Biobío, Chile. Gabriel Muñoz es Luma y Felipe Pradel es Litre.\nFuentes: [1] Supersonic Press, nota sobre Bototum, publicada el 27-11-2026: https://supersonicpress.cl/nota?id=bototum-rock-progresivo-y-folclor-chileno-en-un-viaje-por-el-bosque-nativo",
  "fuentes": [
    "Supersonic Press, nota sobre Bototum, publicada el 27-11-2026: https://supersonicpress.cl/nota?id=bototum-rock-progresivo-y-folclor-chileno-en-un-viaje-por-el-bosque-nativo"
  ]
}
```

## E-07 · GET /consultas · HTTP 405

Método no permitido

```bash
curl -i http://127.0.0.1:8000/consultas
python -c "import httpx; print(httpx.get('http://127.0.0.1:8000/consultas', timeout=60).json())"
```

```json
{
  "codigo": "metodo_no_permitido",
  "mensaje": "Method Not Allowed"
}
```

## Errores

405 indica método incorrecto. Con 422 revisa campos y corrige la entrada. Un 500 indica un fallo interno. Revisa los registros del servidor sin compartir credenciales.
