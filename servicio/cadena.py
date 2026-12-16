"""Funciones puras para conectar recuperación, generación y respuesta."""

import json
import re

from servicio.seguridad import normalizar
from interfaz.perfiles import BANDA, PERFILES, perfil


# Vocabulario del sitio para la búsqueda local sin embeddings de Gemini.
TEMAS = {
    "nombre": "significa bototum|nombre (de )?bototum|nombre de la banda|por que (se llaman bototum|bototum)|bototos|chaquetum|brototum",
    "encuentro": "conocieron|banda anterior|tocaban juntos",
    "alias": "apodos|seudonimos|nombres artisticos|por que .*(luma|litre)|eligieron .*(luma|litre)",
    "influencias": "influencias|jaivas|referentes",
    "componer": "componen|composicion|primero|eligieron .*arbol|seleccionaron|escogieron|proceso creativo|surgio el bosque",
    "mensaje": "mensaje|transmitir|conciencia|cuidado del bosque",
    "proyectos": "mas arboles|otros conceptos|proximos discos|futuros|otro album|mas canciones",
    "viajes": "viaj|extranjero|desplazan|trasladan",
    "duracion_show": "(dura|tiempo|minutos|duracion).*(show|concierto|presentacion|tocata|en vivo|directo)|formatos de duracion",
    "beneficio": "benefic|solidari|caridad|gratis|gratuit",
    "equipo": "backline|equipamiento|equipos|rider|requisitos tecnicos",
    "tarifas": "cobran|tarifa|presupuesto|cachet|cuanto cuesta contratar|precio del show",
    "agenda": "anticipacion|antelacion|urgente|ultima hora|reemplaz|parchar",
    "eventos": "tipo de evento|aceptan|eventos privados|escolares|municipales",

    "directo": "backing|pistas de apoyo|en vivo|en directo|en el escenario",
    "contrataciones": "whatsapp|whats app|wasap|wsp|contrat|booking|book the band|cobran|precio del show|tarifa|benefic|presupuesto|invita|cotiz|telefono|celular|llamar|festival|evento|tocata|disponibilidad|presentacion en vivo",
    "contacto": "correo|contact|entrevista|email|mail",
    "futuro": "nuevo tema|nueva cancion|cd",
    "identidad": "de donde|michaihue|hualpen|seudonimo|alias|nombres artisticos|por que un duo|por que un power duo|donde nacio|donde se formo|de que ciudad",
    "herida": "la herida|incendio|devastacion|fuego|tension ambiental",
    "narrativa": "capitulos|recorrido narrativo|que historia|cada cancion|cada arbol|siete arboles",
    "origen": "formo|formaron|nacio|fund|comenzo|partio|origen|biobio|nombre real|nombres reales|gabriel|felipe|desde cuando",
    "prensa_supersonic": "prensa|supersonic|publico",
    "fisico": "vinilo|librillo|fisic|preventa|comprar",
    "pelicula": "pelicula|video|audiovisual|animacion|portada",
    "redes": "redes|instagram|facebook|youtube|seguirlos",
    "roles": "bajo|arreglos|produccion|instrument|escribe|compone|que hace|roles|quien toca",
    "escucha": "escuchar|reproductor|demo|letras|reproducir",
    "concepto": "significa|representa|concepto|fuego|inspiracion|trata",
    "ep_el_bosque": "album|cuantos arboles|cuantas pistas|quinta cancion|quinto tema|septima cancion|septimo tema|canciones|orden|tracklist|cuantos temas|dura el ep|duracion del ep",
    "bototum_banda": "integran|integrantes|quienes|duo|genero|estilo|que es bototum",
}


# La letra conserva sus grafías. normalizar() elimina tildes y diéresis.
GLOSARIO_ROBLE = {
    "ngen": r"ngen(?:[\s-]+koyam)?",
    "lemu": "lemunantu",
    "koyam": "koyam|kollam|coyan",
    "chemamul": "chemamull?",
    "mawida": "mawida",
    "kurruf": "kurr?uf",
    "ngulumapu": "ngulumapu|gulumapu",
    "coyangtun": "coyangtun|koyagtun",
    "pullu": "pullu",
    "pillan": "pillan",
    "hualle": "hualle|pellin|apellino",
    "diguene": "diguenes?",
}


def tema_roble(texto):
    """Prioriza la parte o el término concreto frente al título de la canción."""
    if BANDA != "bototum":
        return None
    if re.search(r"\broble\b", texto):
        for i, ordinal in enumerate(("primer[oa]?|i", "segund[oa]|ii", "tercer[oa]?|iii", "cuart[oa]|iv"), 1):
            parte = r"(?:movimiento|parte)"
            if re.search(rf"\b(?:(?:{ordinal}|{i}) {parte}|{parte} (?:{ordinal}|{i}))\b", texto):
                return f"roble_{i}"
        if re.search("movimientos|partes|etapas", texto):
            return "suite_roble"
    for clave, formas in GLOSARIO_ROBLE.items():
        if re.search(rf"\b(?:{formas})\b", texto):
            return "glosa_" + clave
    if re.search(r"\broble\b", texto):
        if re.search("glosario|palabras|terminos", texto):
            return "glosario_roble"
        if re.search("mapu[dz]ungun", texto):
            return "glosa_koyam" if re.search("significa|dice|traduce", texto) else "glosario_roble"
        if re.search("interpreta|lectura|simboliza|sentido|representa|significa|trata|mensaje|historia|letra|comunidad", texto):
            return "lectura_roble"
        if re.search("nombre cientifico|especie|hojas", texto):
            return "glosa_hualle"
        return "cancion_roble"
    return None


def tema_de(pregunta):
    texto = normalizar(pregunta)
    if BANDA != "bototum":
        for tema, patron in perfil.temas.items():
            if re.search(patron, texto):
                return tema
        return None
    if re.search(r"\b(pangui|pangi|puma)\b", texto):
        return "glosa_pangue"
    if tema := tema_roble(texto):
        return tema
    arboles = ("boldo", "pehuen", "alerce", "arrayan", "coihue", "lenga")
    if re.search("interpreta|lectura artistica|simboliza|sentido poetico|representa|inspiracion|trata", texto):
        for arbol in arboles:
            if re.search(r"\b" + arbol + r"\b", texto):
                return "lectura_" + arbol
    for nombre, formas in {
        "ketri": "ketri|quetri|kolumamull|kollumamull|palo rojo",
        "mongen": "mongen", "manque": "manque|manke",
        "pangue": "pangue|pangui|pangi|puma", "lawan": "lawan|lahuan|lahual",
    }.items():
        if re.search(r"\b(?:" + formas + r")\b", texto):
            return "glosa_" + nombre
    for arbol in arboles:
        if re.search(r"\b" + arbol + r"\b", texto):
            if re.search("arbol|hoja|corteza|botanica|pinon|semilla|follaje|significa|que es|nombre cientifico|caduc|perenne", texto):
                return "arbol_" + arbol
            return "cancion_" + arbol
    for clave, patron in TEMAS.items():
        if re.search(r"\b(?:" + patron + ")", texto):
            return clave
    return "ep_el_bosque" if "el bosque" in texto else None


def recuperar_documentos(vectorstore, pregunta, simulado=False, k=1):
    """Devuelve documentos ordenados por relevancia del índice recibido."""
    texto = normalizar(pregunta)
    for clave, otro in PERFILES.items():
        if clave != BANDA and any(normalizar(x) in texto for x in
                                  (otro.nombre, otro.album)):
            return []
    if not simulado:
        opciones = {"k": k}
        # Una mención concreta de la suite limita la búsqueda a su ficha.
        if (tema := tema_roble(texto)) and tema != "cancion_roble":
            opciones["filter"] = {"documento_id": tema}
        return vectorstore.as_retriever(search_kwargs=opciones).invoke(pregunta.strip())

    todos = vectorstore.get(include=["documents", "metadatas"])
    tema = tema_de(pregunta)
    if BANDA != "bototum" and not tema:
        return []
    palabras = {
        palabra for palabra in re.findall(r"[\wáéíóúñ]+", pregunta.casefold())
        if len(palabra) > 2
    }
    candidatos = [
        ((100 if tema and metadata.get("documento_id") == tema else 0) + sum(palabra in texto.casefold() for palabra in palabras), texto, metadata)
        for texto, metadata in zip(todos["documents"], todos["metadatas"])
    ]
    candidatos.sort(key=lambda item: item[0], reverse=True)
    from langchain_core.documents import Document

    return [Document(page_content=texto, metadata=metadata) for _, texto, metadata in candidatos[:k]]


def construir_contexto(documentos):
    """Numera documentos y muestra la fuente junto a cada fragmento."""
    return "\n\n".join(
        f"[{indice}] Fuente: {documento.metadata.get('fuente', 'fuente sin identificar')}\n{documento.page_content}"
        for indice, documento in enumerate(documentos, start=1)
    )


def construir_prompt(contexto, pregunta, plantilla):
    """Rellena el contrato de prompt con el contexto y la consulta."""
    return plantilla.format(contexto=contexto, pregunta=pregunta)


def interpretar_salida(contenido, cantidad_documentos):
    """Valida el JSON del modelo y limita las citas al contexto disponible."""
    if isinstance(contenido, list):
        contenido = "".join(
            bloque.get("text", "")
            for bloque in contenido
            if isinstance(bloque, dict) and bloque.get("type") == "text"
        )
    try:
        salida = json.loads(contenido)
        texto = salida["respuesta"].strip()
        abstencion = bool(salida.get("abstencion", False))
        indices = salida.get("citas", [])
    except (TypeError, json.JSONDecodeError, KeyError, AttributeError):
        raise RuntimeError("El modelo no devolvió el JSON requerido por el esquema del servicio.") from None
    if not texto:
        raise RuntimeError("El modelo devolvió una respuesta vacía.")
    if not isinstance(indices, list) or any(not isinstance(indice, int) for indice in indices):
        raise RuntimeError("Gemini devolvió índices de cita inválidos.")
    indices = sorted({indice for indice in indices if 1 <= indice <= cantidad_documentos})
    return texto, abstencion, indices


def empaquetar_respuesta(texto, abstencion, indices, documentos, sin_contexto):
    """Añade fuentes únicas y citas; una respuesta sin cita se abstiene."""
    if not abstencion and not indices:
        abstencion = True
        texto = sin_contexto
    if abstencion:
        return texto, [], [], True

    citas = [
        {
            "indice": indice,
            "fuente": documentos[indice - 1].metadata.get("fuente", "fuente sin identificar"),
        }
        for indice in indices
    ]
    fuentes = list(dict.fromkeys(cita["fuente"] for cita in citas))
    texto = f"{texto}\nFuentes: " + " ".join(
        f"[{cita['indice']}] {cita['fuente']}" for cita in citas
    )
    return texto, fuentes, citas, False
