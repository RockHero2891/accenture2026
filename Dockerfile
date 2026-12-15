FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY servicio/ servicio/
COPY interfaz/perfiles.py ./interfaz/perfiles.py
COPY corpus/mareacobre.json ./corpus/mareacobre.json
COPY servicio_rag.py registro_prompts.py ./
COPY src/indexar_corpus.py src/recuperacion.py ./src/
COPY corpus/bototum.json ./corpus/bototum.json

RUN useradd --create-home --uid 10001 app \
    && mkdir -p /app/vectorstore /app/prompts \
    && chown -R app:app /app/vectorstore /app/prompts
USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
    CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
