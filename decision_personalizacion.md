# Decisión de personalización — asistente informativo de Bototum

## Problema

El prototipo responde preguntas factuales sobre Bototum, el EP conceptual *El Bosque*, sus canciones y cobertura periodística. Necesita recuperar información breve y verificable, citar el origen y permitir actualizar el catálogo sin reentrenar un modelo.

## Matriz de decisión aplicada al caso

| Estrategia | Puntaje | Justificación para Bototum |
|---|---:|---|
| RAG | 5 | El conocimiento es documental, pequeño y actualizable; la recuperación permite asociar cada respuesta a una fuente. |
| PEFT | 3 | Podría adaptarse el tono en una etapa futura, pero no agrega conocimiento factual ni citas y no existe un dataset de estilo revisado. |
| Fine-tuning completo | 1 | Es desproporcionado para nueve documentos factuales y no resolvería la actualización de fuentes. |

Los puntajes son la decisión cualitativa del proyecto según los criterios del laboratorio; no son una comparación universal de técnicas.

## Elección

Se elige **RAG**. Los datos del sitio oficial y nuevas referencias de prensa pueden agregarse o actualizarse en el corpus y el índice. El modelo conserva su función generativa, mientras el conocimiento específico se recupera en cada consulta y puede citarse. El índice Chroma se conserva en disco y se actualiza por ID de documento.

El dataset de `dataset_tuning.py` se mantiene como laboratorio del curso. Sus ejemplos sobre solicitudes de eventos no corresponden a Bototum y no se usan para entrenar ni evaluar este asistente.

## Corpus y límites

El corpus de Gate 2 tiene nueve registros: perfil de la banda, concepto del EP, seis fichas de canciones y una síntesis atribuida de la nota de Supersonic Press. No se incorpora el texto íntegro de la nota ni letras protegidas.

La evaluación usa cinco preguntas con IDs relevantes. Es una muestra pequeña diseñada para este proyecto; sus métricas describen esa muestra y no garantizan calidad para cualquier consulta.
