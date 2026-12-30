#!/usr/bin/env python3
"""Guionista de El Jambo que sabe vía API de Gemini (orden del dueño, 17/11/2026).

Motivo: el dueño ha visto lo publicado y los guiones no engachan ("no tiene sentido").
Hasta ahora el Creador escribía el guion él mismo (Sonnet) dentro de su pasada. Este script
pide los guiones a Gemini como un paso aparte, ANTES de cada pasada del Creador (09:51 y
15:51 Madrid), apoyándose en la biblia de la serie, los motivos de rechazo de Calidad y los
patrones de reels virales ya estudiados, para que lleguen con más gancho y lógica.

No sustituye al Creador: deja borradores en equipo/guiones_gemini/pendientes/ y es el
Creador quien elige, ajusta (decorado, hora, clip de la Biblioteca) y pone en cola/. Si
Gemini falla o no hay clave, no rompe nada: el Creador sigue pudiendo escribir el guion él
mismo como hasta ahora.

Variable de entorno: GEMINI_API_KEY (secreto del repo; cuenta darbish, capa gratis de
Google AI Studio) y, opcional, GEMINI_API_KEY_2..10 (rotan al dar 429; herramientas/gemini_claves.py). Uso: python3 herramientas/guionista_gemini.py [n_guiones]
"""
import datetime
import glob
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini_claves as GC   # 30/11/2026: varias claves de Gemini (GEMINI_API_KEY, GEMINI_API_KEY_2..10)
import hilo_guion as HG     # 11/12/2026 (v9): gancho y hilo, comprobaciones mecánicas compartidas con la autocrítica
import guino_pais as GP     # 11/12/2026 (v9): guiños a la audiencia latinoamericana (determinista por capítulo) y personas reales prohibidas
import protagonista as PR   # 14/12/2026: protagonista rotatorio, todos en escena y continuidad (orden del dueño)
import trama_nene as TN   # 25/12/2026: trato del Nene y juego con Rosa y el padre
import telefono as TEL   # 30/12/2026: llamadas por teléfono
import invitados as INV   # 25/12/2026: personajes invitados
import formato_serie as FS   # 10/12/2026: final nuevo (Jambo + «Sin créditos de uso.»), padre de Rosa, cabra y «¿Sabías que?» (lógica pura compartida)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIBLIA = os.path.join(RAIZ, "equipo", "serie_jambo.md")
LECCIONES = os.path.join(RAIZ, "equipo", "lecciones_calidad.md")
VIRALES = os.path.join(RAIZ, "equipo", "virales_semana.md")
TABLON = os.path.join(RAIZ, "equipo", "tablon.md")
BRIEFING = os.path.join(RAIZ, "equipo", "briefing_dia.md")   # 05/12/2026: lo escribe el Estratega cada mañana (DIRECTIVA §0.9); opcional
MANUAL_HUMOR = os.path.join(RAIZ, "equipo", "manual_humor.md")   # 04/12/2026 (v8): oficio de comedia; va entero en el prompt
NOTICIAS = os.path.join(RAIZ, "equipo", "noticias_semana.md")   # lo mantiene el Cazador (27/11/2026); opcional
ESTADISTICAS = os.path.join(RAIZ, "estadisticas.json")
COLA = os.path.join(RAIZ, "cola")
PENDIENTES = os.path.join(RAIZ, "equipo", "guiones_gemini", "pendientes")

# Lista de modelos a probar en orden (el primero que responda gana). gemini-2.0-flash dejó
# de estar disponible el 17/11/2026; comprobado ese día con herramientas/gemini_modelos.py
# qué acepta generateContent la clave real. gemini-3.8-flash y gemini-flash-latest dieron 503
# (saturados) y gemini-2.5-flash/gemini-2.5-flash-lite dieron 404 "no disponible para cuentas
# nuevas" con esta clave: se dejan de últimos por si cambia. Lista larga a propósito para
# aguantar baches de saturación sin dejar de producir guiones.
# 27/11/2026 (orden del dueño: «los mejores que permita mi plan»): la clave es de nivel gratuito; sondeados todos
# los modelos: gemini-pro-latest, 3.1-pro, 4-argon, 4-carbon, 4-neon y omni dan 429 «limit: 0» (sin cuota gratis).
# gemini-4-hydrogen sí responde y va primero; si Google da cuota a los pro en el plan gratuito, añadirlos aquí.
MODELOS = [
    "gemini-4-hydrogen",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-flash-latest",
    "gemini-3.1-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-3.5-flash",
    "gemini-2.5-flash",
    "gemini-3-flash-preview",
]
N_POR_DEFECTO = 4   # 2 pasadas al día x 4 = hasta 8 borradores para cubrir 5 episodios diarios tras el filtro del validador
# 21/11/2026 (orden del dueño): Jambo Reseco vuelve al reparto del formato de barrio/salon
# (tio chungo, de poca confianza, mal hablado) - ver equipo/serie_jambo.md.
PERSONAJES_VALIDOS = {"rosa", "felipe", "sindy", "neo", "cliente", "conchaqueton", "jambo", "padre", "inspector", "ojopollo", "anfeta", "ruskis", "nino", "novia"}   # 30/12: + novia de Felipe   # 25/12: invitados (reglas en invitados.py)   # 19/12/2026: + vecino inspector
#   # 10/12/2026: el padre de Rosa (voz Gaspar; 1-2 réplicas; formato_serie.py)
ESTILOS_VALIDOS = {"gancho", "gag", "remate", "cierre"}
# 19/11/2026: rechazo mecánico de lo que más se parece a "declaración de postura" en vez de
# una frase hablada con golpe cómico (el fallo real que el dueño señaló). No es perfecto
# (no distingue una frase larga pero graciosa), pero descarta el patrón más repetido.
PATRON_ARGUMENTO = re.compile(
    r"\b(no debería|debería|no tiene por qué|no tendría que|tendría que|no debe|"
    r"es (un|una) (derecho|obligación|falta de respeto)|eso (no )?es justo)\b",
    re.IGNORECASE,
)
MAX_PALABRAS_GAG = 14   # 26/11/2026 (orden del dueño, opción b): 18 → 14; réplicas largas = más fallos de dicción de la voz diseñada
MAX_PALABRAS_REMATE, MAX_PALABRAS_JAMBO = 20, 14   # 08/12/2026: Jambo de 10 a 14 (el tope de un golpe) para caber la muletilla de calle + la coletilla fija
# 26/11/2026: palabras que la voz diseñada (Gemini TTS) dice mal y que Calidad rechaza por control_audio (equipo/voz_palabras_dificiles.json)
try:
    _VPD = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "equipo", "voz_palabras_dificiles.json"), encoding="utf-8"))
    PALABRAS_DIFICILES = list((_VPD.get("palabras") or {}).keys())
except Exception:
    PALABRAS_DIFICILES = []
# 23/11/2026 (orden del dueño: «haz que mejore el guionista y las expresiones de voz»). El guion pedía 3 golpes de 14
# palabras (unas 70 palabras: 30 s) para un episodio de 45-70 s, y el validador exigía «exactamente 3» mientras el prompt
# permitía 4: el Creador tenía que reescribir cada guion para alargarlo y muchos se rechazaban por contradicción.
# Formato vigente (v11): gancho + 5-8 golpes + remate de Neo + cierre, 120-185 palabras de voz, con Jambo en escena y
# una emoción de voz por réplica ("emo"), que gen_episodios.py convierte en entonación.
MIN_GAGS, MAX_GAGS = 5, 8
MIN_PALABRAS_VOZ, MAX_PALABRAS_VOZ = 80, 116   # 30/11/2026 (v7): el cuerpo baja de 170 a 112 palabras para que, con la pregunta final del Jambo y la respuesta de Neo (≈ 6-8 s), el episodio no pase de 70 s (referencia: 105 palabras ≈ 55-57 s en 539/541)
# Estancias para guiones NUEVOS: los cuatro decorados con profundidad del 27/11/2026 (salon2, cocina2, portal, terraza) y los que no tienen
# sustituto (dormitorio, bar, calle). «salon» y «cocina» (antiguos) solo siguen valiendo en gen_episodios.py para los guiones ya escritos.
ESTANCIAS = {"salon2", "cocina2", "portal", "terraza", "dormitorio", "bar", "calle", "salon3d", "cocina3d", "dormitorio3d", "bano3d", "pasillo3d"}   # 30/11/2026: decorados 3D activos (PR #56); el render pone día/noche por la hora del episodio
REPARTO_FIJO = ("rosa", "felipe", "sindy", "jambo", "neo")   # 27/11/2026: todos aportan algo en cada episodio (apartado K)
AMBITOS = {"casa", "familia", "compras", "salud_y_citas", "dinero_de_casa", "ocio_y_viajes", "barrio", "trabajo"}   # apartado J (27/11/2026)
ACCIONES = {"habla", "desespera", "delega", "presume", "fria"}   # gen_episodios.py ACCION_A_EMO / EXPR
EMOCIONES = {"normal", "grita", "enfado", "sorpresa", "ironia", "chulea", "cansado", "susurra", "miedo", "llora", "rie", "seco", "pregunta"}


def _leer(ruta, lineas=None):
    if not os.path.exists(ruta):
        return ""
    with open(ruta, encoding="utf-8") as f:
        txt = f.read()
    if lineas:
        return "\n".join(txt.splitlines()[-lineas:])
    return txt


def _temas_recientes():
    """Slugs/temas ya en cola o publicados recientemente, para que Gemini no repita
    situación (ahorra una ronda de rechazo por duplicado)."""
    temas = []
    for carpeta in ("cola", "publicados", "revision"):
        ruta = os.path.join(RAIZ, carpeta)
        if os.path.isdir(ruta):
            temas.extend(sorted(os.listdir(ruta))[-15:])
    return temas


def _coletillas_recientes(max_por_carpeta=15, tope=40):
    """27/11/2026: coletillas que ya han usado los episodios recientes (campo «coletillas_nuevas» de cada guion en pendientes/, usados/,
    cola/ y publicados/), para que Gemini no las repita. Sin ninguna todavía devuelve texto vacío y no pasa nada."""
    vistas = []
    carpetas = [(PENDIENTES, None), (os.path.join(os.path.dirname(PENDIENTES), "usados"), None),
                (COLA, "guion.json"), (os.path.join(RAIZ, "publicados"), "guion.json")]
    for base, nombre in carpetas:
        if not os.path.isdir(base):
            continue
        rutas = []
        for x in sorted(os.listdir(base))[-max_por_carpeta:]:
            ruta = os.path.join(base, x)
            if nombre and os.path.isdir(ruta):
                ruta = os.path.join(ruta, nombre)
            if ruta.endswith(".json") and os.path.isfile(ruta):
                rutas.append(ruta)
        for ruta in rutas:
            try:
                _g = json.load(open(ruta, encoding="utf-8")); col = _g.get("coletillas") if isinstance(_g.get("coletillas"), dict) else _g.get("coletillas_nuevas")
            except Exception:
                continue
            if isinstance(col, dict):
                for quien, frase in col.items():
                    if isinstance(frase, str) and frase.strip():
                        item = f"{quien}: «{frase.strip()}»"
                        if item not in vistas:
                            vistas.append(item)
    return "; ".join(vistas[-tope:]) or "(ninguna todavía: esta es la primera tanda, todas valen)"


def _memoria(max_n=14):
    """27/11/2026 (orden del dueño: «tienen memoria en los episodios de lo que les pasó en veces anteriores»): qué pasó en los últimos
    episodios de El Jambo (publicados/ y cola/), para que los personajes lo recuerden. Sale de los propios guion.json."""
    lineas = []
    for base in (os.path.join(RAIZ, "publicados"), COLA):
        if not os.path.isdir(base):
            continue
        for x in sorted(os.listdir(base)):
            if "jambo" not in x:
                continue
            try:
                g = json.load(open(os.path.join(base, x, "guion.json"), encoding="utf-8"))
            except Exception:
                continue
            que = g.get("resumen") or " → ".join(str(g.get(k)) for k in ("promesa", "giro") if g.get(k))
            if not que:
                continue
            quienes = sorted({e.get("h") for e in (g.get("escenas") or []) if isinstance(e, dict) and e.get("h")})
            lineas.append(f"- {x[:3]} · {que} · quedó claro que: {g.get('moraleja') or '—'} · salían: {', '.join(quienes) or '—'}")
    return "\n".join(lineas[-max_n:]) or "(todavía no hay episodios anteriores que recordar)"


def _rendimiento(max_n=5):
    """27/11/2026 (orden del dueño: «sabiendo antes qué ha funcionado y el porqué»): mejores y peores vídeos propios según estadisticas.json."""
    try:
        posts = json.load(open(ESTADISTICAS, encoding="utf-8")).get("posts") or []
    except Exception:
        return "(sin datos propios todavía)"
    filas = []
    for p in posts:
        m = p.get("metricas") or {}
        if not m.get("views"):
            continue
        filas.append((m.get("views", 0), round((m.get("ig_reels_avg_watch_time") or 0) / 1000, 1), m.get("shares", 0), m.get("saved", 0),
                      " ".join(str(p.get("caption") or "").split())[:90]))
    if len(filas) < 4:
        return "(sin datos propios suficientes todavía)"
    def fmt(f):
        return f"  · {f[0]} vistas, {f[1]} s vistos de media, {f[2]} compartidos, {f[3]} guardados · «{f[4]}»"
    por_vistas = sorted(filas, reverse=True); por_tiempo = sorted(filas, key=lambda f: -f[1])
    return ("LOS QUE MÁS SE VIERON:\n" + "\n".join(fmt(f) for f in por_vistas[:max_n]) +
            "\nLOS QUE MÁS RATO SE QUEDÓ LA GENTE:\n" + "\n".join(fmt(f) for f in por_tiempo[:3]) +
            "\nLOS QUE MENOS FUNCIONARON:\n" + "\n".join(fmt(f) for f in por_vistas[-3:]))


_NOTICIAS_CACHE = []


def _noticias():
    """27/11/2026 (orden del dueño: «que el guionista busque noticias»): titulares de vida cotidiana para adaptar. Dos fuentes, las dos
    opcionales: equipo/noticias_semana.md (lo mantiene el Cazador) y una búsqueda de Gemini con Google Search. Si algo falla, texto vacío:
    este paso nunca bloquea al Guionista."""
    if _NOTICIAS_CACHE:
        return _NOTICIAS_CACHE[0]
    partes = []
    arch = _leer(NOTICIAS, lineas=30)
    if arch.strip():
        partes.append(arch.strip())
    if _ROTOR.hay_claves():
        body = {"contents": [{"parts": [{"text": (
                    "Busca noticias de ESPAÑA de los últimos 7 días sobre la vida cotidiana de la gente corriente (precios de la compra, luz, "
                    "alquiler, citas médicas, colegios, transporte, móviles, estafas por mensaje, trámites, inteligencia artificial en casa, "
                    "vecinos, vacaciones). Nada de política de partidos, sucesos, tragedias ni famosos. Devuelve 8 líneas, una por noticia: "
                    "«fecha · qué ha pasado en una frase · por qué le toca a cualquiera en su casa». Solo hechos que hayas encontrado.")}]}],
                "tools": [{"google_search": {}}], "generationConfig": {"temperature": 1.0}}
        for modelo in MODELOS[:2]:
            try:
                data = _llamar_un_modelo_rotando(modelo, body)
                txt = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"]).strip()
                if txt:
                    partes.append(txt[:1800]); print(f"Noticias buscadas con {modelo} ({len(txt)} caracteres)"); break
            except Exception as e:   # sin búsqueda en el plan gratuito, modelo sin la herramienta, red…: se sigue sin noticias
                print(f"Noticias: {modelo} no ha podido buscar ({type(e).__name__}: {str(e)[:120]})")
    _NOTICIAS_CACHE.append("\n".join(partes) or "(sin noticias esta vez: tira de situaciones cotidianas de siempre)")
    return _NOTICIAS_CACHE[0]


# ===================================================================================================================
# BIBLIA v7 (orden del dueño 30/11/2026): capítulos y continuidad, caso real, pregunta existencial de Sindy, coletillas,
# favorito, prueba de la explicación y risas marcadas. Todo lo anterior sigue vigente.
# ===================================================================================================================
CASOS = os.path.join(RAIZ, "equipo", "casos_reales.md")
PREGUNTAS = os.path.join(RAIZ, "equipo", "preguntas_existenciales.json")
ARCO = os.path.join(RAIZ, "equipo", "arco_diciembre.md")
MEMORIA_SERIE = os.path.join(RAIZ, "equipo", "memoria_serie.json")
GUIONES_DIR = os.path.dirname(PENDIENTES)
MAX_PALABRAS_PREGUNTA, MAX_PALABRAS_RESPUESTA_NEO, MAX_TOTAL_PALABRAS = 28, 8, 135   # total = voz del episodio + pregunta + respuesta (≈ 70 s)
MAX_PALABRAS_VOZ_V10, MAX_TOTAL_PALABRAS_V10 = 108, 126   # 19/12/2026: guiones v10 con el reparto de ElevenLabs: 115 palabras duraron 72,2 s (cap. 198)
PATRON_RESPUESTA_NEO = re.compile(r"(sin datos|datos insuficientes|no hay datos|no dispongo|no tengo datos|no tengo (la )?respuesta|esa no|no la resuelvo|no lo resuelvo|no puedo resolver|no (se )?puede resolver|indeterminad)", re.I)
PATRON_PREGUNTA_VETADA = FS.PATRON_VETADO   # una sola definición (formato_serie.py)
COLETILLAS_FIJAS = ("jambo", "conchaqueton", "felipe", "rosa")   # 10/12/2026: coletillas fijas por orden del dueño (Felipe «Lo vi en Tok Tok», Rosa «¡Cómeme los huevos!»): repetirlas no es un fallo
PATRON_PARTIDOS = re.compile(r"(\b(PSOE|PP|ERC|PNV|CUP)\b|\b(vox|podemos|sumar|junts|bildu|ciudadanos)\b|partido (pol[ií]tico|popular|socialista)|partidos pol[ií]ticos|diputad[oa]s?|elecciones)", re.I)
PATRON_SUSTANCIAS = re.compile(r"\b(droga|drogas|drogata|drogadicto|yonqui|porro|porros|canuto|coca[ií]na|hero[ií]na|hach[ií]s|marihuana|jeringuillas?|camello|chute|sobredosis)\b", re.I)
PATRON_VEINTE_DUROS = re.compile(r"veinte\s+dur|durillos|20\s+dur", re.I)
PATRON_ORGANIZACIONES = re.compile(r"\b(OCU|FACUA|INCIBE|AEPD|DGT|CNMC)\b")
PATRON_DEPENDE_DE_LA_SERIE = re.compile(r"(cap[ií]tulo|episodio|temporada) (anterior|pasado|uno|dos|\d+)|como (en|dijo|vimos)|ya sabemos|el que (ha )?visto|si has visto|quien (ha )?visto la serie|toda la serie|en la serie", re.I)
COLETILLA_JAMBO = "dame algo por mis hijos"
# 08/12/2026 (orden del dueño): el Pintas REPITE mucho su expresión de calle «¡Qué pasa, loco!» y «¡Pero qué dices, loco!» (biblia §5 y §18).
PATRON_MULETILLA_JAMBO = re.compile(r"\b(?:que pasa|pasa) loco\b")   # 19/12/2026: la entrada del Pintas; «¡Pero qué dices, loco!» queda como extra (máx. 1)
PATRON_DICES_JAMBO = re.compile(r"\bpero que dices loco\b")
MIN_MULETILLAS_JAMBO = 2   # «¡Qué pasa, loco!» mínimo por episodio en sus réplicas (antes 3 entre las dos expresiones)
MAX_DICES_JAMBO = 1
# v8 (04/12/2026, orden del dueño: «no me parecen graciosos ni con enganche»): la lista de casillas dejaba el guion sin un solo chiste.
MAX_COLETILLAS = 3   # como mucho la del Pintas y dos más, y solo si SON el chiste (manual_humor.md §2.8)
PATRON_FOLLETO = re.compile(r"\b(evita|evitan|asegura|aseguran|garantiza|garantizan|previene|ahorra disgustos|es fundamental|es importante)\b", re.I)
PATRON_RELLENO_NEO = re.compile(r"^\W*(dato (comprobado|verificado)|base de datos|procedo con calma|lo he comprobado|queda resuelto|lo apunto,? pero)", re.I)
PATRON_SOLO_RESUELVA = re.compile(r"^\W*(que lo (resuelva|arregle)|que venga|que intervenga)\b[^.!?]*[.!?]*\W*$", re.I)
PERSONAJES_COLETILLA = ("rosa", "felipe", "sindy", "jambo", "neo")
ORGANOS_ORIGEN_HASTA = 6   # capítulos 1-6: presentación de cada personaje, con `origen_revelado` obligatorio


def _norm(s):
    import unicodedata
    s = "".join(c for c in unicodedata.normalize("NFD", str(s).lower()) if unicodedata.category(c) != "Mn")
    return " ".join(re.sub(r"[^a-z0-9ñ ]+", " ", s).split())


def _guiones_existentes():
    """Todos los guion de la serie ya escritos (pendientes, usados, procesados, revisar, cola, publicados), como dicts."""
    rutas = []
    for sub in ("pendientes", "usados", "procesados", "revisar"):
        d = os.path.join(GUIONES_DIR, sub)
        if os.path.isdir(d):
            rutas += [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith(".json")]
    for base in (COLA, os.path.join(RAIZ, "publicados")):
        if os.path.isdir(base):
            rutas += [os.path.join(base, x, "guion.json") for x in sorted(os.listdir(base)) if any(k in x for k in ("jambo", "piloto", "sabias_que"))]   # 10/12/2026: también los pilotos y los «¿Sabías que?» (preguntas y títulos ya usados)
    for r in rutas:
        try:
            g = json.load(open(r, encoding="utf-8"))
        except Exception:
            continue
        if isinstance(g, dict):
            yield g


def _capitulos_usados():
    return {g["capitulo"] for g in _guiones_existentes() if isinstance(g.get("capitulo"), int) and not isinstance(g.get("capitulo"), bool)}


def _siguiente_capitulo():
    return max(_capitulos_usados() or {0}) + 1


def _cargar_preguntas():
    try:
        d = json.load(open(PREGUNTAS, encoding="utf-8"))
        return d if isinstance(d.get("preguntas"), list) else {"preguntas": []}
    except Exception:
        return {"preguntas": []}


def _preguntas_usadas():
    """Textos normalizados de preguntas ya usadas: marcadas en el banco y dichas en cualquier guion ya escrito."""
    usadas = {_norm(p.get("texto")) for p in _cargar_preguntas()["preguntas"] if p.get("usada")}
    for g in _guiones_existentes():
        pe = FS.final_de(g) or g.get("pregunta_existencial")   # 10/12/2026: el final nuevo (pregunta_final) y el antiguo cuentan como usados
        if isinstance(pe, dict) and pe.get("texto"):
            usadas.add(_norm(pe["texto"]))
    return usadas


def _preguntas_libres(k=14):
    """Selección de k preguntas libres para el prompt: una por tema antes de repetir tema; la rotación depende del día."""
    usadas = _preguntas_usadas()
    libres = [p for p in _cargar_preguntas()["preguntas"] if not p.get("usada") and _norm(p.get("texto")) not in usadas]
    semilla = datetime.date.today().toordinal()
    libres.sort(key=lambda p: (hash_estable(p.get("id", "")) + semilla) % 9973)
    por_tema, elegidas = {}, []
    for p in libres:
        por_tema.setdefault(p.get("tema"), []).append(p)
    while len(elegidas) < k and any(por_tema.values()):
        for t in list(por_tema):
            if por_tema[t] and len(elegidas) < k:
                elegidas.append(por_tema[t].pop(0))
    return elegidas


def hash_estable(s):
    return sum((i + 1) * ord(c) for i, c in enumerate(str(s)))


def _marcar_pregunta(ep, slug):
    """Marca la pregunta del guion como usada en el banco (y añade las inventadas). No bloquea si falla."""
    try:
        pe = FS.final_de(ep) or ep.get("pregunta_existencial") or {}
        if not str(pe.get("texto") or "").strip():
            return
        d = _cargar_preguntas()
        n = _norm(pe.get("texto"))
        hoy = datetime.date.today().isoformat()
        for p in d["preguntas"]:
            if p.get("id") == pe.get("id") or _norm(p.get("texto")) == n:
                p["usada"], p["usada_en"], p["fecha_uso"] = True, slug, hoy
                break
        else:
            nuevo_id = "q%03d" % (len(d["preguntas"]) + 1)
            d["preguntas"].append({"id": nuevo_id, "tema": str(pe.get("tema") or "libre"), "texto": str(pe.get("texto")).strip(), "usada": True, "usada_en": slug, "fecha_uso": hoy, "inventada": True})
        full = json.load(open(PREGUNTAS, encoding="utf-8"))
        full["preguntas"] = d["preguntas"]
        with open(PREGUNTAS, "w", encoding="utf-8") as f:
            json.dump(full, f, ensure_ascii=False, indent=1)
            f.write("\n")
    except Exception as e:
        print(f"Aviso: no se ha podido marcar la pregunta existencial ({type(e).__name__}: {e})")


def _casos_reales():
    """[(id, bloque de texto)] de equipo/casos_reales.md."""
    txt = _leer(CASOS)
    return [(m.group(1), m.group(0).strip()) for m in re.finditer(r"### (cr\d+) ·.*?(?=\n### cr|\Z)", txt, re.S)]


def _casos_para_prompt():
    filas = []
    for cid, bloque in _casos_reales():
        bloque = re.sub(r"\n- Fuente:[^\n]*", "", bloque)      # las URL no hacen falta para escribir
        bloque = re.sub(r"https?://\S+", "", bloque)
        filas.append(bloque.replace("\n- ", "\n  - "))
    return "\n".join(filas) or "(sin casos: usa un caso real conocido de la vida diaria en España, anonimizado)"


def _arco(n0, n):
    """Filas del arco (equipo/arco_diciembre.md) para los capítulos n0..n0+n-1."""
    filas = {}
    for linea in _leer(ARCO).splitlines():
        if re.match(r"\|\s*\d+\s*\|", linea):
            c = [x.strip() for x in linea.strip().strip("|").split("|")]
            if len(c) >= 7:
                filas[int(c[0])] = {"capitulo": int(c[0]), "titulo": c[1], "caso": c[2], "pregunta": c[3], "trama": c[4], "origen": c[5], "avance": c[6]}
    return [filas[i] for i in range(n0, n0 + n) if i in filas]


def _arco_para_prompt(n0, n):
    filas = _arco(n0, n)
    if not filas:
        return (f"(el arco de diciembre ya está cumplido o no cubre estos números: sigue con el calendario real del apartado 13.3/15 de la biblia; "
                f"esta tanda empieza en el capítulo {n0} y los siguientes, numerados seguidos)")
    return "\n".join(f"- Capítulo {f['capitulo']} «{f['titulo']}» · caso {f['caso']} · pregunta candidata {f['pregunta']} · trama: {f['trama']} · origen que se revela: {f['origen']} · avance: {f['avance']}" for f in filas)


def _memoria_serie(max_n=30):
    try:
        items = json.load(open(MEMORIA_SERIE, encoding="utf-8")).get("items") or []
    except Exception:
        items = []
    return "\n".join(f"- (cap. {i.get('capitulo')}) {i.get('tipo')}: {i.get('texto')}" for i in items[-max_n:]) or "(todavía sin deudas, rencores ni objetos anotados: sembrad los primeros)"


def _resumen_capitulos(max_n=14):
    filas = sorted(({"c": g["capitulo"], "t": g.get("titulo_capitulo") or g.get("slug"), "r": g.get("resumen"), "a": g.get("avance_siguiente")}
                    for g in _guiones_existentes() if isinstance(g.get("capitulo"), int)), key=lambda x: x["c"])
    return "\n".join(f"- Capítulo {f['c']} «{f['t']}»: {f['r']} · avance: {f['a']}" for f in filas[-max_n:])


def _actualizar_memoria(ep):
    try:
        nuevos = [m for m in (ep.get("memoria_nueva") or []) if isinstance(m, dict) and m.get("texto")]
        if not nuevos:
            return
        try:
            d = json.load(open(MEMORIA_SERIE, encoding="utf-8"))
        except Exception:
            d = {"_nota": "Memoria viva de la serie (deudas, rencores, normas, objetos). La escribe el Guionista con el campo memoria_nueva de cada guion (herramientas/guionista_gemini.py). Máx. 40 más recientes.", "items": []}
        for m in nuevos[:3]:
            d["items"].append({"capitulo": ep.get("capitulo"), "tipo": str(m.get("tipo") or "objeto"), "texto": str(m["texto"]).strip()})
        d["items"] = d["items"][-40:]
        with open(MEMORIA_SERIE, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
            f.write("\n")
    except Exception as e:
        print(f"Aviso: no se ha podido actualizar la memoria de la serie ({type(e).__name__}: {e})")


def _biblia_para_guion():
    """La biblia sin los estudios por red (§11) ni el bucle de monetización (§12): no hacen falta para escribir y ahorran miles de tokens."""
    txt = _leer(BIBLIA)
    return re.sub(r"\n## 1[12]\. .*?(?=\n## \d+\.|\Z)", "\n", txt, flags=re.S)


def _coletillas_recientes_por_personaje(max_n=10):
    """{personaje: {frases normalizadas}} de los últimos guiones (campo coletillas v7 o coletillas_nuevas)."""
    gs = list(_guiones_existentes())[-max_n:]
    out = {}
    for g in gs:
        col = g.get("coletillas") if isinstance(g.get("coletillas"), dict) else g.get("coletillas_nuevas")
        if isinstance(col, dict):
            for q, f in col.items():
                if isinstance(f, str):
                    out.setdefault(q, set()).add(_norm(f))
    return out


def _aparece(frase, textos):
    f = _norm(frase)
    return bool(f) and any(f in _norm(t) for t in textos)


def _palabras(t):
    return len(re.findall(r"[\wáéíóúüñÁÉÍÓÚÜÑ]+", str(t)))


def _validar_v7(ep, escenas, gags, remate, final_antiguo_ok=False):
    """Comprobaciones de la biblia v7. Devuelve motivos de rechazo."""
    m = []
    # --- capítulo, título, avance, origen
    cap = ep.get("capitulo")
    if not (isinstance(cap, int) and not isinstance(cap, bool) and cap >= 1):
        m.append('falta "capitulo" (número entero ≥ 1, el siguiente al último usado: biblia §15)')
    elif cap in _capitulos_usados():
        m.append(f"el capítulo {cap} ya está usado por otro guion: usa el número que te toca (biblia §15)")
    tc = ep.get("titulo_capitulo")
    if not isinstance(tc, str) or not 1 <= len(tc.split()) <= 6:
        m.append('falta "titulo_capitulo" (≤ 6 palabras, gracioso, tipo título de sitcom: «Rosa manda aquí»)')
    av = ep.get("avance_siguiente")
    if not isinstance(av, str) or not 4 <= _palabras(av) <= 16:
        m.append('falta "avance_siguiente" (6-14 palabras: el trozo del próximo capítulo que deja con ganas, cliffhanger suave)')
    if isinstance(cap, int) and 1 <= cap <= ORGANOS_ORIGEN_HASTA and _palabras(ep.get("origen_revelado")) < 4:
        m.append(f'falta "origen_revelado": el capítulo {cap} presenta a un personaje y suelta un trozo de su origen (equipo/personajes/)')
    # --- caso real
    cr = ep.get("caso_real")
    if not isinstance(cr, dict):
        m.append('falta "caso_real": {"tipo_fuente", "resumen"} anonimizado (equipo/casos_reales.md)')
    else:
        if not 2 <= _palabras(cr.get("tipo_fuente")) <= 14:
            m.append('caso_real sin "tipo_fuente" (p. ej. «nota de prensa de una asociación de consumidores»)')
        if not 8 <= _palabras(cr.get("resumen")) <= 35:
            m.append('caso_real sin "resumen" de una frase (8-35 palabras)')
        if cr.get("caso_id") and cr["caso_id"] not in {c for c, _ in _casos_reales()}:
            m.append(f"caso_real.caso_id desconocido: {cr['caso_id']!r}")
        if PATRON_ORGANIZACIONES.search(f"{cr.get('tipo_fuente')} {cr.get('resumen')}"):
            m.append("caso_real nombra una organización: va anonimizado («una asociación de consumidores»)")
    # --- FINAL (orden del dueño 10/12/2026): el Jambo hace una pregunta absurda pero original y Neo responde «Sin créditos de uso.»
    pf = FS.final_de(ep)
    pe = ep.get("pregunta_existencial")
    if pf is not None:
        m.extend(FS.validar_final(pf, _preguntas_usadas()))
        pe = pf
    elif isinstance(pe, dict) and final_antiguo_ok:
        # SOLO piezas ya montadas con el final antiguo (rescate de guion): se mantienen compatibles; un guion nuevo no entra por aquí
        txt, rsp = str(pe.get("texto") or ""), str(pe.get("respuesta_neo") or "")
        if not (6 <= _palabras(txt) <= MAX_PALABRAS_PREGUNTA) or "¿" not in txt or "?" not in txt:
            m.append(f"pregunta_existencial: texto de 6-{MAX_PALABRAS_PREGUNTA} palabras entre ¿? (tiene {_palabras(txt)})")
        elif PATRON_PREGUNTA_VETADA.search(txt):
            m.append("pregunta_existencial toca un tema vetado (muerte, religión, política, enfermedad o colectivos)")
        elif _norm(txt) in _preguntas_usadas():
            m.append("pregunta_existencial REPETIDA: ya se usó en otro guion o está marcada como usada; elige otra libre")
        if not rsp or _palabras(rsp) > MAX_PALABRAS_RESPUESTA_NEO or not PATRON_RESPUESTA_NEO.search(rsp):
            m.append("pregunta_existencial.respuesta_neo: Neo contesta en seco que no la resuelve («Sin datos suficientes.» y variantes, ≤ 8 palabras)")
    elif isinstance(pe, dict):
        m.append('final antiguo de Sindy («pregunta_existencial» + «Sin datos suficientes»): ya no vale en episodios nuevos; usa "pregunta_final": el Jambo pregunta y Neo responde «Sin créditos de uso.» (biblia §6 punto 7)')
        pe = None
    else:
        m.append('falta "pregunta_final": {"id", "tema", "texto", "respuesta_neo"}: tras el remate y la enseñanza el Jambo hace una pregunta absurda pero original y Neo responde «Sin créditos de uso.» (biblia §6 punto 7)')
        pe = None
    # --- padre de Rosa (voz Gaspar, 1-2 réplicas, seseo solo suyo) y cabra (la pone el código; nadie la comenta)
    m.extend(FS.validar_padre(escenas, PR.tope_replicas_padre(ep)))
    m.extend(FS.validar_cabra(escenas))
    # --- voz total con la pregunta (≤ 70 s)
    voz = sum(_palabras(e.get("t")) for e in escenas)
    extra = _palabras((pe or {}).get("texto")) + _palabras((pe or {}).get("respuesta_neo")) if isinstance(pe, dict) else 0
    tope_total = MAX_TOTAL_PALABRAS_V10 if ep.get("_guion_v10") else MAX_TOTAL_PALABRAS
    if voz + extra > tope_total:
        m.append(f"{voz + extra} palabras de voz con la pregunta final (máx {tope_total} para no pasar de 70 s): recorta golpes")
    # --- coletillas por personaje
    col = ep.get("coletillas")
    por_quien = {q: [str(e.get("t", "")) for e in escenas if e.get("h") == q] for q in PERSONAJES_COLETILLA}
    if not isinstance(col, dict) or not col:
        m.append('falta "coletillas": {"jambo": "Dame algo, por mis hijos"} y, como mucho, dos más que SEAN el chiste de su réplica (manual_humor.md §2.8)')
    else:
        recientes = _coletillas_recientes_por_personaje()
        if len(col) > MAX_COLETILLAS:
            m.append(f"{len(col)} coletillas: como mucho {MAX_COLETILLAS} por episodio (la del Pintas y dos más); una coletilla que no es el chiste es relleno")
        for q, f in col.items():
            if q not in PERSONAJES_VALIDOS:
                m.append(f"coletillas.{q}: personaje desconocido")
            elif not isinstance(f, str) or not 2 <= _palabras(f) <= 9:
                m.append(f'coletillas.{q}: no tiene 2-9 palabras')
            elif not _aparece(f, [str(e.get("t", "")) for e in escenas if e.get("h") == q]):
                m.append(f"coletillas.{q} no sale en ninguna réplica de ese personaje: {f!r}")
            elif q not in COLETILLAS_FIJAS and _norm(f) in recientes.get(q, set()):
                m.append(f"coletillas.{q} repetida de un episodio reciente: {f!r}; usa otra o ninguna")
    n_mul = sum(len(PATRON_MULETILLA_JAMBO.findall(_norm(t_))) for t_ in por_quien["jambo"])
    if n_mul < MIN_MULETILLAS_JAMBO:
        m.append(f"el Pintas dice {n_mul} veces «¡Qué pasa, loco!» y es su entrada de calle (≥ {MIN_MULETILLAS_JAMBO}) en sus réplicas (biblia §5 y §18)")
    if sum(len(PATRON_DICES_JAMBO.findall(_norm(t_))) for t_ in por_quien["jambo"]) > MAX_DICES_JAMBO:
        m.append(f"«¡Pero qué dices, loco!» como mucho {MAX_DICES_JAMBO} vez por episodio (la muletilla es «¡Qué pasa, loco!»; el resto de su texto, chistes propios)")
    if sum(_norm(t_).count("comeme los huevos") for t_ in por_quien.get("rosa", [])) > 2:
        m.append("Rosa dice «¡Cómeme los huevos!» más de 2 veces: solo cuando se le escapa del padre o está nerviosa por Jambo (máx. 2 por episodio)")
    if not _aparece("Dame algo, por mis hijos", por_quien["jambo"]):
        m.append("Jambo no dice su coletilla fija «Dame algo, por mis hijos» (remate de sus peticiones; biblia §5 y §13)")
    # --- v8: prueba de la risa, la parte que se puede comprobar sin leer (manual_humor.md §4)
    for i, e in enumerate(escenas, 1):
        t_ = str(e.get("t", ""))
        if e.get("h") == "jambo" and COLETILLA_JAMBO in _norm(t_) and _palabras(t_) - 5 < 3:
            m.append(f"escena {i}: el Pintas solo dice la coletilla; va detrás de una petición o una frase que salga del lío de ESTE episodio (≥ 3 palabras más)")
        if e.get("e") == "gag" and PATRON_SOLO_RESUELVA.match(t_) and _palabras(t_) <= 7:
            m.append(f"escena {i}: la réplica es solo «Que lo resuelva el Neo»; va pegada a un golpe, nunca sola")
    if remate is not None and PATRON_RELLENO_NEO.match(str(remate.get("t", ""))):
        m.append("el remate de Neo empieza con una muletilla de relleno: como mucho «Dato:» y directo al dato que deja a alguien en evidencia")
    if PATRON_FOLLETO.search(str(ep.get("moraleja") or "")):
        m.append("la enseñanza suena a folleto («… evita/asegura/garantiza …»): escríbela como refrán de bar con mala leche (manual_humor.md §2.7)")
    # --- favorito
    gf = ep.get("gancho_favorito")
    if not isinstance(gf, str) or not 5 <= _palabras(gf) <= 30 or "?" not in gf or re.search(r"\bcomenta\b.*\bte (env[ií]o|mando)", gf, re.I):
        m.append('falta "gancho_favorito": pregunta de 6-30 palabras para que cada espectador elija su personaje preferido (sin «comenta X y te envío»)')
    # --- golpes de humor negro y giro sembrado (gracia)
    gh = ep.get("golpes_humor_negro")
    buenos = set()
    if not isinstance(gh, list):
        m.append('falta "golpes_humor_negro": al menos 2 {"escena", "frase", "por_que_incomoda"}')
    else:
        for g in gh:
            i = g.get("escena") if isinstance(g, dict) else None
            ok = (isinstance(i, int) and 1 <= i <= len(escenas) and escenas[i - 1].get("e") in ("gag", "remate")
                  and _norm(g.get("frase")) and _norm(g.get("frase")) in _norm(escenas[i - 1].get("t")) and _palabras(g.get("por_que_incomoda")) >= 5)
            if ok:
                buenos.add(i)
        if len(buenos) < 2:
            m.append("humor negro flojo: hacen falta al menos 2 golpes distintos en golpes/remate, con la frase tal cual en esa escena y «por_que_incomoda» (lo que queda al quitarle la gracia)")
    sie = ep.get("siembra")
    palabra = sie.get("palabra") if isinstance(sie, dict) else None
    giro_sc = next((e for e in gags if e.get("giro") in (True, "true", "True", 1)), None)
    if not palabra or not _raices(palabra):
        m.append('falta "siembra": {"palabra"}: la cosa del gancho o de los dos primeros golpes que vuelve en el golpe del giro')
    elif giro_sc is not None:
        antes = " ".join(str(e.get("t", "")) for e in escenas[: min(3, len(escenas))])
        if not (_raices(palabra) & _raices(antes)) or not (_raices(palabra) & _raices(giro_sc.get("t"))):
            m.append(f"giro sin sembrar: «{palabra}» debe salir en el gancho o en los dos primeros golpes Y en el golpe del giro")
    # --- prueba de la explicación y risas marcadas
    for i, e in enumerate(escenas, 1):
        if e.get("e") not in ("gag", "remate"):
            continue
        pq = e.get("por_que_hace_gracia")
        if not isinstance(pq, str) or _palabras(pq) < 5:
            m.append(f'escena {i}: falta "por_que_hace_gracia" (1 frase de 5-25 palabras que explica el chiste)')
        elif _palabras(pq) > 25:
            m.append(f"escena {i}: el chiste necesita una explicación de {_palabras(pq)} palabras (máx 25): se entiende solo o se cambia")
        elif PATRON_DEPENDE_DE_LA_SERIE.search(pq):
            m.append(f"escena {i}: el chiste depende de saber capítulos anteriores o la serie entera: prueba de la explicación (biblia §17)")
    giro_i = next((i for i, e in enumerate(escenas, 1) if e is giro_sc), None)
    remate_i = next((i for i, e in enumerate(escenas, 1) if e is remate), None)
    permitidas = buenos | {x for x in (giro_i, remate_i) if x}
    risas = [i for i, e in enumerate(escenas, 1) if e.get("risa") in (True, "true", "True", 1)]
    for e in escenas:
        e.pop("risas", None)   # el campo antiguo «risas» ya no vale: solo «risa» marcada en el golpe que remata (se normaliza, no tumba)
    if not 1 <= len(risas) <= 3:
        m.append(f"{len(risas)} golpes con risa:true (deben ser entre 1 y 3, solo en golpes de gracia marcados)")
    for i in risas:
        if escenas[i - 1].get("e") not in ("gag", "remate") or i not in permitidas:
            m.append(f"escena {i}: risa:true solo en el golpe del giro, en un golpe de humor negro o en el remate, nunca tras una réplica informativa")
    # --- líneas rojas de los campos y textos nuevos
    todo = " ".join([str(e.get("t", "")) for e in escenas] + [str(ep.get(k) or "") for k in ("titulo_capitulo", "avance_siguiente", "gancho_favorito", "resumen", "chiste_base")]
                    + [json.dumps(FS.final_de(ep) or ep.get("pregunta_existencial") or {}, ensure_ascii=False), json.dumps(ep.get("caso_real") or {}, ensure_ascii=False)])
    if PATRON_VEINTE_DUROS.search(todo):
        m.append("aparece la coletilla antigua de los duros: la coletilla de Jambo es «Dame algo, por mis hijos»")
    if PATRON_PARTIDOS.search(todo):
        m.append("nombra un partido político o política de partidos (línea roja §4)")
    if PATRON_SUSTANCIAS.search(todo):
        m.append("nombra una sustancia o consumo (línea roja de Jambo: nadie las nombra)")
    if re.search(r"\bmoralej", todo, re.I):
        m.append("aparece «moraleja» en un campo nuevo (título, avance, favorito, pregunta…)")
    if not m:   # coletillas_nuevas se rellena sola desde coletillas (la usa _coletillas_recientes)
        ep["coletillas_nuevas"] = {q: f for q, f in (col or {}).items() if isinstance(f, str)}
        mem = ep.get("memoria_nueva")
        ep["memoria_nueva"] = [x for x in mem if isinstance(x, dict) and x.get("texto")][:3] if isinstance(mem, list) else []
    return m


def _validar_v9(ep, escenas, gags):
    """Comprobaciones nuevas de los guiones v9 (11/12/2026): premisa en una frase, gancho, hilo, giro = risa, primer golpe de risa pronto,
    guiño de país y personas reales. Solo se aplican a guiones con `_guion_v9` (los escritos antes no se tocan) y solo AÑADEN motivos."""
    m = []
    pr = ep.get("premisa_una_frase")
    if not isinstance(pr, str) or not MIN_PALABRAS_PREMISA <= _palabras(pr) <= MAX_PALABRAS_PREMISA:
        m.append(f'falta "premisa_una_frase" ({MIN_PALABRAS_PREMISA}-{MAX_PALABRAS_PREMISA} palabras: quién quiere o le cobran qué, qué se lo impide y de qué trata TODO el episodio; R2.1)')
    elif not HG.raices(pr) & (HG.raices(ep.get("titulo_fijo")) | HG.raices(escenas[0].get("t") if escenas else "") | HG.raices(ep.get("promesa"))):
        m.append("HILO: la premisa_una_frase no comparte ninguna palabra con el titulo_fijo, el gancho ni la promesa: la premisa es de lo que trata el episodio entero")
    giro_sc = next((e for e in gags if e.get("giro") in (True, "true", "True", 1)), None)
    if giro_sc is not None and giro_sc.get("risa") not in (True, "true", "True", 1):
        m.append('el golpe del giro no lleva "risa": true: en v9 el giro es la risa más fuerte (en los más vistos giro y risa son el mismo golpe; R2.6)')
    # primer golpe de risa real antes de ~30 palabras (segundo 15): una escena marcada con risa o de humor negro dentro de las primeras 36 palabras
    buenos = set()
    for g in ep.get("golpes_humor_negro") or []:
        i = g.get("escena") if isinstance(g, dict) else None
        if isinstance(i, int) and 1 <= i <= len(escenas):
            buenos.add(i)
    acum, pronto = 0, False
    for i, e in enumerate(escenas, 1):
        if e.get("e") in ("gag", "remate") and (e.get("risa") in (True, "true", "True", 1) or i in buenos) and acum < PALABRAS_PRIMER_GOLPE:
            pronto = True
            break
        acum += _palabras(e.get("t"))
        if acum >= PALABRAS_PRIMER_GOLPE:
            break
    if escenas and not pronto:
        m.append(f"no hay un golpe de risa real (risa:true o humor negro) antes de las {PALABRAS_PRIMER_GOLPE} palabras de voz (≈ segundo 15): sube el primer chiste a la escena 2, 3 o 4 (R2.5)")
    m.extend(HG.comprobar(ep))
    m.extend(GP.comprobar(ep))
    m.extend(FS.comprobar_padre_capitulo(ep, escenas))   # 13/12/2026: el padre lo decide el código por capítulo
    m.extend(PR.comprobar(ep, escenas))   # 14/12/2026: protagonista rotatorio, todos en escena y continuidad (solo guiones _guion_v10)
    return m


def _bloque_v7(cap0, n):
    t = """P) BIBLIA v7 · ORDEN DEL DUEÑO 30/11/2026 (MANDA SOBRE TODO LO ANTERIOR si se contradice; detalle en la biblia §13-§17):
«Los guiones se pueden mejorar, no son muy graciosos los giros ni las coletillas. Démosles personalidades, que uno adopte las preguntas existenciales sin
respuesta, que los personajes empaticen con el espectador, capítulos con continuidad, actualidad y casos reales de la vida diaria.»
(Desde el 10/12/2026 la pregunta final ya no la dice Sindy: ver P3.)
P1. CAPÍTULOS Y CONTINUIDAD. Esta tanda empieza en el CAPÍTULO @CAP@ y los guiones llevan números seguidos. Cada guion trae "capitulo" (entero),
    "titulo_capitulo" (≤ 6 palabras, gracioso, de sitcom) y "avance_siguiente" (6-14 palabras que dejen con ganas del siguiente). Plan del arco de la
    temporada (síguelo en orden; con fila, usa su caso, su trama, su pregunta candidata y su título como punto de partida y mejóralos):
@ARCO@
    Capítulos ya escritos (no los repitas; encadena con ellos y con las «Partes 2»):
@CAPS@
    Memoria viva (deudas, rencores, normas, objetos): usa una con un detalle concreto en "recuerdo" y deja hasta 3 nuevas en "memoria_nueva":
@MEMSERIE@
    Los capítulos 1-6 PRESENTAN al reparto en orden (1 Rosa, 2 Felipe, 3 Sindy, 4 el Pintas, 5 Concha, 6 Neo y la casa): quien llegue por el 1 tiene que
    engancharse sin saber nada. Cada uno suelta un trozo de su origen (equipo/personajes/) en una réplica o un flashback de 3-5 s: "origen_revelado".
P2. CASO REAL. Cada guion adapta UN caso real de la vida diaria en España, anonimizado, en "caso_real" {caso_id, tipo_fuente, resumen}: sin nombres de
    personas, empresas, organizaciones ni partidos, sin tragedias y sin datos que no estén aquí. La situación real pasa a ser un lío de la casa y Neo lo
    resuelve con algo que una IA hace de verdad (ordenar, comparar, redactar, resumir, calcular, recordar). Casos disponibles:
@CASOS@
P3. FINAL NUEVO (orden del dueño 10/12/2026, pilotos aprobados; SUSTITUYE a la pregunta existencial de Sindy, que ya no vale). TRAS el remate de Neo y la
    enseñanza, el JAMBO (el Pintas) hace una pregunta absurda pero ORIGINAL (nada de chistes de manual), con lógica aparente y enlazada con el tema del
    episodio; Neo responde SIEMPRE, en seco, «Sin créditos de uso.» (como una IA que se queda sin sesión). Va fuera de "escenas", en "pregunta_final"
    (el montaje añade las dos escenas finales). 5-14 palabras entre ¿? (el Pintas habla despacio); sin muerte, religión, política, enfermedad ni colectivos;
    jamás una ya usada; nadie dice «Jambo». Ejemplos aprobados: «¿Una multa de nadie se paga con dinero de nadie?» · «Si me trago un código de barras, ¿me cobran al salir?».
    Si una de estas preguntas libres del banco te sirve, puedes adaptarla a la voz del Pintas (pon su "id"); si no, inventa una nueva (id vacío):
@PREGUNTAS@
P4. PERSONALIDADES Y COLETILLAS (biblia §13, v8). Cada personaje reacciona a su manera ante el mismo problema y solo él diría su réplica. COLETILLAS:
    solo si SON el chiste de esa réplica; como mucho la del Pintas y dos más por episodio. En "coletillas" apunta las que uses (personaje: frase tal cual).
    Meter una coletilla por personaje para cumplir es lo que dejaba los guiones sin gracia: PROHIBIDO. JAMBO: coletilla FIJA «Dame algo, por mis hijos»,
    SIEMPRE detrás de una petición o de una frase que salga del lío de ese episodio (nunca sola), en ortografía normal; el chiste es su morro, nunca su
    situación; los hijos nunca se ven ni corren riesgo. PROHIBIDA la coletilla antigua de los duros. "gancho_favorito":
    una pregunta que haga elegir personaje favorito («¿Eres más de Rosa que manda o de Concha que debe?»).
    MULETILLA DE CALLE DEL PINTAS (orden del dueño 08/12/2026): el Pintas REPITE MUCHO «¡Qué pasa, loco!» y «¡Pero qué dices, loco!» (≥ 2 veces en sus
    réplicas, como reacción a lo que oye y como arranque de sus peticiones; tal cual, ortografía normal). Habla como quien ha pasado una mala vida: frases
    cortas, de calle, con su jerga. Es independiente de «coletillas» (no cuenta en el máximo de tres ni se rechaza por repetida) y no sustituye a «Dame algo, por mis hijos».
P5. GRACIA (la prueba que decide si el guion pasa): (a) CADA golpe y el remate llevan "por_que_hace_gracia": 1 frase de 5-25 palabras que explica el
    chiste a quien NO conoce la serie; si necesitas más o necesitas saber de capítulos anteriores, el chiste se reescribe; (b) "golpes_humor_negro": al
    menos 2 golpes de humor negro REAL (tratar algo importante con frialdad de trámite, aceptar como normal lo injusto), con la frase tal cual y lo que
    incomoda al quitarle la gracia; sarcasmo blanco no cuenta; (c) giro SEMBRADO: la cosa u objeto de "siembra" sale en el gancho o en los dos primeros
    golpes y es la que da la vuelta en el golpe del giro; (d) RISAS: solo "risa": true en el golpe del giro, en un golpe de humor negro o en el remate (1 a
    3 por episodio), nunca en réplicas informativas ni en el gancho; (e) lee cada golpe en voz alta con cara de póker: si al quitarle la gracia solo queda una
    queja, sube el golpe; si solo lo entiende quien ha visto toda la serie, fuera. Recursos que funcionan: la consecuencia absurda llevada un paso más allá,
    el literalismo de Neo, la ironía de Sindy que llega dos segundos tarde, Felipe sentenciando lo contrario de lo que pasa, Rosa descontándole algo a alguien.
P6. LONGITUD: el cuerpo del episodio (todas las escenas) entre @MINV@ y @MAXV@ palabras: golpes de 12 palabras de media y nunca más de 14; con la pregunta final del
    Jambo y la respuesta de Neo, @TOT@ palabras como máximo (≈ 70 s). Recorta golpes antes que alargar.
P8. REPARTO NUEVO (10/12/2026, pilotos aprobados; fichas en equipo/personajes/):
    - EL PADRE DE ROSA ("h": "padre"; opcional, no sale en todos): 1 réplica por episodio (2 si protagoniza Rosa, 3-4 si protagoniza él, apartado R8; sale, pero NO manda), en golpes de
      la escalada (nunca el gancho, el remate ni el cierre). Unos 60 años, MUY CAPRICHOSO (compra cosas que no usa o que usa tres días), aficionado al dinero, no predica
      con el ejemplo. ANTE CUALQUIER PROBLEMA AJENO, aunque sea de dinero, diagnostica «eso es del corasón» («Eso es del corasón, hijo.»): NUNCA dice «mi corasón»
      ni habla de su propio corazón. SESEO ESCRITO solo en sus réplicas: «s» donde
      iría «z» o «c» suave (resibía, corasón, vesino, vergüensa); el resto del reparto escribe normal. Rosa habla ESCONDIDA detrás de él (si él está en escena,
      la pareja va junta: el código la dibuja asomando por su hombro). Sin coletilla propia y sin nombre.
    - FELIPE: coletilla «Lo vi en Tok Tok» (sustituye a «de buena tinta»; solo cuando sea el chiste, como las demás).
      PERSONALIDAD DE FELIPE (orden del dueño 13/12/2026; sale en el chiste cuando encaje, no en cada réplica): es buenísima persona y NO SABE DECIR QUE NO: a todo
      responde «sí» («Claro, sí, sí, ahora mismo») y así se mete en los líos de los demás. Siempre le toman el pelo y él no se entera o lo perdona. Tiene una NOVIA
      asiática que le GRITA delante de la gente (puede salir solo mencionada, «mi novia me ha gritado en el súper», o como voz que se oye, o ella en persona con «h»: «novia»; TELÉFONO: nadie habla solo, toda llamada lleva «telefono»: true y lo que contesta el otro va en «responde»; ternura, nunca burla de su
      origen, su acento ni su aspecto: el ridículo es de Felipe por no plantarse, no de ella). Tiene barba, usa bermudas, va despeinado y es un desastre con la tecnología (lo que toca se rompe). Cuando se disculpa dice «Te pido disculpas» (una coletilla por episodio). Los GASES son solo de apoyo, 1 de cada 3 episodios (chiste de olor: los demás se apartan, Neo lo mide;
      nada explícito ni asqueroso, sin onomatopeyas). Encuentra en la BASURA cosas que no sirven para nada, pero para él sí sirven (un enchufe roto, un zapato suelto, medio
      paraguas): tiene algo de Diógenes y lo guarda todo «por si acaso». Conserva su coletilla y su aire de enterado: sentencia con seguridad, pero luego dice que sí a lo contrario.
    - CONCHA QUETÓN es una MUJER (femenino en todo lo que digan de ella y ella de sí misma; voz de señora mayor).
    - LA CABRA cruza el fondo sola: NO la escribas ni la nombres en ninguna réplica; nadie la comenta ni reacciona (la reparte el código, 1-3 cruces).
P7. ESTANCIAS 3D: salon3d, cocina3d, dormitorio3d, bano3d y pasillo3d existen; úsalos en al menos uno de cada dos guiones (como "set" inicial o en el cambio de
    estancia). Día o noche lo decide el render por la hora ("hora")."""
    t = (t.replace("@CAP@", str(cap0)).replace("@ARCO@", _arco_para_prompt(cap0, n)).replace("@CAPS@", _resumen_capitulos() or "(ninguno todavía: esta tanda abre la temporada)")
          .replace("@MEMSERIE@", _memoria_serie()).replace("@CASOS@", _casos_para_prompt())
          .replace("@PREGUNTAS@", "\n".join(f"    - {p['id']} [{p.get('tema')}] {p['texto']}" for p in _preguntas_libres()) or "    (ninguna libre: inventa una nueva)")
          .replace("@MINV@", str(MIN_PALABRAS_VOZ)).replace("@MAXV@", str(MAX_PALABRAS_VOZ)).replace("@TOT@", str(MAX_TOTAL_PALABRAS)))
    return t


# ---------------------------------------------------------------------------------------------------------------------
# GUIONES v9 (orden del dueño 11/12/2026): gancho en el segundo cero, hilo coherente de principio a fin y humor para humanos.
# Solo AÑADE exigencia: el prompt v9 se suma al de siempre (nada se relaja) y los guiones que salen de él llevan `_guion_v9: true`,
# que activa las comprobaciones nuevas (hilo_guion.py, guino_pais.py y `premisa_una_frase`). Para volver atrás: PROMPT_V9 = False.
# ---------------------------------------------------------------------------------------------------------------------
PROMPT_V9 = True
RETENCION_SEMANA = os.path.join(RAIZ, "equipo", "retencion_semana.md")   # lo escribe el agente de métricas; opcional (si falta, no pasa nada)
MIN_PALABRAS_PREMISA, MAX_PALABRAS_PREMISA = 8, 35
PALABRAS_PRIMER_GOLPE = 36   # primer golpe de risa real dentro de las primeras ~30 palabras (segundo 15) con 6 de margen

EJEMPLOS_V9 = """    EJEMPLO 1 · piloto «La multa de nadie» (aprobado por el dueño, cola 901). Título: CUANDO TE LLEGA UNA MULTA Y NADIE LA RECONOCE.
      Sindy: «¡Ciento cincuenta euros de multa! ¿De quién?» · Felipe: «Prescriben al mes. Lo vi en Tok Tok.» · el padre: «Yo nunca he resibido multas. La gente no sabe aparcar.» ·
      Rosa: «¡Eso! Quien sea, ¡cómeme los huevos!» · el Pintas: «¡Qué pasa, loco! Sé de quién es. Veinte pelas y te lo digo.» · Felipe: «Toma veinte. ¿De quién?» ·
      el Pintas: «¡Pero qué dices, loco! Otro me pagó treinta por callar.» (GIRO + RISA) · Sindy: «Un secreto de segunda mano, Felipe Lotas.» ·
      Neo: «Dato: la multa es del padre de Rosa. Felipe pagó veinte por saberlo; el padre, treinta por callar. Jambo, cincuenta.»
      LECCIÓN: la acusación con cifra abre el lío en 7 palabras; el dinero sube en escalera (20 → 30 → 50) y el remate la suma en tres tiempos; el culpable es el que más sermonea (cambia el culpable).
    EJEMPLO 2 · piloto «La derrama» (aprobado, cola 902). Título: CUANDO LA COMUNIDAD PIDE DERRAMA PARA EL PORTAL.
      Felipe: «¡Trescientos euros de derrama! ¿Quién la votó?» · … · Sindy: «El acta dice que la votaste tú, Felipe Lotas.» (GIRO + RISA) · Felipe: «¡Solo levanté la mano para pedir un boli!» ·
      Neo: «Dato: siete votos. Uno fue la mano de Felipe pidiendo un boli.»
      LECCIÓN: la pregunta del gancho («¿quién la votó?») se contesta en el giro con un detalle cotidiano e inocente (levantar la mano) que el remate recupera (callback); nadie explica el chiste.
    EJEMPLO 3 · piloto «¿Sabías que?» (aprobado, cola 903). Felipe: «Yo escaneé mi nómina y salió «producto no encontrado».» · Sindy: «Hasta el láser se rinde con tu sueldo.» · Neo: «Dato: hoy se escanean miles de millones de códigos al día. El de tu nómina, ninguno.»
      LECCIÓN: el dato real y frío de Neo y una comparación imposible y cotidiana (la nómina) que sube un escalón; el remate retoma la nómina del chiste.
    EJEMPLO 4 · publicado, el más visto de YouTube (62,5 vistas/h). Título: CUANDO INTENTAS DARTE DE BAJA DEL GIMNASIO.
      Felipe: «¡Cincuenta pavos! ¡Si pedí la baja en mayo!» · Sindy: «Para darte de baja tienes que devolver el carné.» · el Pintas: «Tengo tu carné del gimnasio. Dame algo, por mis hijos.» ·
      Felipe: «Le alquilé el carné y la taquilla al Pintas para amortizar.» (GIRO + RISA) · Sindy: «¡El Reseco duerme en la sauna!» · Neo: «Dato: cobran la mensualidad porque no hubo baja. Felipe Lotas firmó permanencia para revender el carné.»
      LECCIÓN: la palabra sembrada («carné») sale en el 2.º golpe, en el 3.º y en el giro, y el remate la cierra; el culpable resulta ser quien se queja.
    EJEMPLO 5 · publicado (59,1 vistas/h). Título: CUANDO TE COBRAN UNA SUSCRIPCIÓN QUE NADIE CONTRATÓ.
      Rosa: «¡Cincuenta euros por yoga! ¿Quién autorizó esto?» · Felipe: «La clase de prueba de meditación es gratis. Está estudiado.» · Sindy: «Rosa Melano, aquí el único mantra es llegar a fin de mes.» ·
      Felipe: «¡Coño! La clase de prueba la activó la jefa desde el baño.» (GIRO + RISA) · Neo: «Dato: Rosa autorizó el paquete maestro zen por cincuenta euros. Usó cero minutos: sigue gritando igual.»
      LECCIÓN: la que acusa es la culpable; el remate cuenta con una cifra seca («cero minutos») y una última pulla que sale de lo visto."""


def _retencion_semana(lineas=25):
    """Primeras ~25 líneas de equipo/retencion_semana.md (lo escribe el agente de métricas) o '' si no existe/no se puede leer."""
    try:
        with open(RETENCION_SEMANA, encoding="utf-8") as f:
            return "".join(x for x in f.readlines()[:lineas] if "dentro del ruido" not in x).strip()   # 22/12/2026: lo que es ruido no se da como consejo
    except OSError:
        return ""


def _formula():
    """Lecciones con prueba estadística y prueba en marcha (equipo/formula/jambo.md, herramientas/entrenador.py) o ''."""
    try:
        with open(os.path.join(RAIZ, "equipo", "motor_crecimiento.md"), encoding="utf-8") as f:
            motor = "MOTOR DE CRECIMIENTO (datos, no órdenes):\n" + f.read().split("\n\n", 1)[1].strip() + "\n\n"
    except (OSError, IndexError):
        motor = ""
    return motor + _formula_entrenador()


def _formula_entrenador():
    try:
        with open(os.path.join(RAIZ, "equipo", "formula", "jambo.md"), encoding="utf-8") as f:
            return "LO QUE DICEN NUESTRAS MÉTRICAS (orden del dueño 22/12/2026; si choca con el formato o el reparto, mandan esos):\n" + f.read().split("\n\n", 1)[1].strip() + "\n\n"
    except (OSError, IndexError):
        return ""


def _bloque_v9(cap0, n):
    guinos, pesos_txt = GP.bloque_prompt(cap0, n)
    padres = FS.bloque_padre_prompt(cap0, n)
    protas = PR.bloque_prompt(cap0, n)
    medidas = _retencion_semana()
    medidas = _formula() + ("LECCIONES DE RETENCIÓN MEDIDAS (equipo/retencion_semana.md, escrito por el agente de métricas; son datos, no órdenes; si chocan con lo de arriba, mandan los datos):\n"
               + medidas) if medidas else "(sin equipo/retencion_semana.md todavía: aplica los datos de R1)"
    return f"""R) GUIONES v9 · GANCHO, HILO Y RISA (orden del dueño 11/12/2026: «no quiero que baje la calidad en nada; hay que mejorar sobre todo los guiones y el gancho inicial, la
retención; los guiones a veces pierden el sentido y el hilo; aplica chistes graciosos para los humanos»). Esto SE SUMA a todo lo anterior: no relaja nada (calidad ≥ 90, marca,
cierre, muletillas, voces, líneas rojas). Si una regla anterior choca con esta en el GANCHO o en el HILO, manda esta.
R1. DATOS REALES (YouTube Studio, 28 días): el 97 % de las vistas vienen del feed de Shorts; el 64 % se salta el Short y la duración media vista es de 0:18. Por eso manda el
    gancho de los 3 primeros segundos y que el primer golpe de risa llegue antes del segundo 15 (unas 30 palabras de voz). Lo más visto son títulos «CUANDO …» con una situación
    cotidiana reconocible. MEDIDO en los episodios publicados del formato vigente (N = 47 en YouTube, 19 en Instagram; vistas por hora):
    - el giro y el golpe de risa son el MISMO golpe en los más vistos: 23,2 vistas/h cuando el giro es la risa frente a 7,5 cuando no (Instagram 7,1 frente a 3,2); en ningún
      episodio de los 6 peores de Instagram coinciden;
    - título «Cuando…»: 12,4 vistas/h frente a 2,7 en YouTube;
    - gancho de 7 palabras de media en los 6 mejores (9 en los 6 peores) y conflicto antes de la palabra 14 (25 en los peores); un gancho que solo suelta una cifra rinde peor que
      un gancho que acusa o pregunta («¿Quién…?»);
    - episodios más cortos rinden más en Instagram (105 palabras de media en los mejores, 127 en los peores).
R2. ESTRUCTURA OBLIGATORIA (el hilo; si falla una, el guion se rechaza). Antes de escribir el primer golpe, rellena "premisa_una_frase":
    1. PREMISA EN UNA FRASE (8-35 palabras): quién quiere o le cobran qué, qué se lo impide y de qué va a tratar TODO el episodio. Es el hilo; todo lo demás cuelga de ella.
    2. "titulo_fijo" = «CUANDO + situación cotidiana que se reconoce» con sujeto y situación (≥ 4 palabras), p. ej. «CUANDO TE COBRAN UNA SUSCRIPCIÓN QUE NADIE CONTRATÓ»; su palabra
       clave (la cosa o el lío: «suscripción», «derrama», «carné») es la PALABRA CLAVE de todo el episodio.
    3. SEGUNDO 0: la primera réplica tiene de 3 a 8 palabras (mejor 6-7), arranca ya en el conflicto concreto (una acusación con cifra o una pregunta de culpa, «¿Quién…?», un cobro,
       un plazo, una cosa que ha pasado) y NUNCA empieza con saludo, «hoy…», «a ver…», «resulta que…» ni explica antes de enseñar. Se entiende sin sonido.
    4. CADA RÉPLICA RESPONDE O ESCALA LA ANTERIOR: contesta lo que acaba de decirse, lo contradice, lo lleva un paso más allá o lo descubre; retoma una palabra de la réplica
       anterior. Prohibida la frase ingeniosa suelta que podría estar en otro episodio y el golpe que abre otro tema. Entre dos escenas contiguas nunca se salta de tema.
    5. PRIMER GOLPE DE RISA REAL antes de las 30 palabras de voz (escena 2, 3 o 4 como mucho): un chiste con mecanismo, no solo el gancho.
    6. EL GIRO SALE DE LA PREMISA Y ES LA RISA MÁS FUERTE: el golpe con "giro": true lleva también "risa": true, cambia el culpable o de qué iba el lío y usa el objeto o la
       palabra clave sembrada en el gancho o en los dos primeros golpes (dila LITERALMENTE en el giro). Nunca un giro que traiga algo que no se había visto.
    7. EL REMATE DE NEO CIERRA ESE HILO: repite la palabra clave (o el objeto del gancho), contesta a la pregunta del gancho y deja a alguien en evidencia con el golpe al final
       (dato en tres tiempos, corto). Sin explicar el chiste.
    8. ÚLTIMO TERCIO SIN NOVEDADES: ningún personaje que no haya hablado antes, ningún tema, objeto ni sustantivo clave nuevo desde el giro; los golpes de después del giro
       explotan lo ya sembrado.
    9. TEST DEL HILO antes de responder: resume tu guion en la premisa y comprueba escena por escena que cada una la hace avanzar (responde, escala, descubre o cierra). Si una
       escena se puede quitar sin que se note, reescríbela o quítala. Si el giro no se deduce de la premisa, reescribe el guion.
R3. OFICIO DE CHISTE (humor para humanos, no para validadores): el que lo oiga por primera vez tiene que reírse sin saber nada de la serie.
    - DETALLE ESPECÍFICO MEJOR QUE GENÉRICO: «cuarenta balizas a nombre de Felipe», «el carné y la taquilla», «levantó la mano para pedir un boli»; no «muchas cosas», «un problema».
    - REGLA DE TRES CON ESCALADA: dos cosas normales y la tercera rompe o sube (20 → 30 → 50 euros; «sin techo, sin puerta, sin vergüenza»).
    - DESPISTE (misdirection) Y GIRO: se hace creer una cosa (que el culpable es otro, que el problema es el dinero) y se destapa otra con un detalle sembrado.
    - CALLBACK: algo dicho al principio vuelve en el remate con otro sentido (el boli, el carné, el yoga).
    - OBSERVACIÓN COTIDIANA RECONOCIBLE: lo que cualquiera ha vivido (la baja del gimnasio, la derrama, el cobro que no contrataste); el espectador piensa «esto soy yo».
    - NO EXPLICAR EL CHISTE: ni los personajes («es que…») ni Neo lo comentan; la palabra que hace reír va al final de la frase.
    - REMATE CORTO: la frase de Neo acaba en el golpe; 12-20 palabras, nada después.
    Para cada golpe y el remate, "por_que_hace_gracia" dice el mecanismo en una frase.
    EJEMPLOS DE ESTILO (aprobados por el dueño o los más vistos; NO los copies, copia su oficio):
{EJEMPLOS_V9}
R4. {medidas}
R5. GUIÑO A LA AUDIENCIA LATINOAMERICANA (orden del dueño 11/12/2026). El español de España y la jerga NO cambian. Aprox. 1 de cada 4 episodios (decidido por el código según el
    número de capítulo, no por ti) lleva UN guiño a gente de allí o a su país, integrado en la trama o en el chiste (nunca como anuncio pegado): un saludo («un abrazo a los de
    …»), un viaje, un primo, amigo o vecino de allí, una anécdota cotidiana. Países y pesos de la audiencia: {pesos_txt}. Esta tanda:
{guinos}
    Reglas del guiño: va en un golpe de la escalada (nunca en el titulo_fijo, en el remate de Neo, en el cierre ni en la pregunta final del Jambo); no rompe el hilo (el test del hilo
    sigue mandando: el guiño sirve a la premisa o es un chiste breve dentro de ella); cariñoso y respetuoso, SIN estereotipos, burla, caricatura de acento ni jerga ajena (los
    personajes siguen hablando español de España), sin política y CERO hechos inventados: nada sobre comidas, lugares o costumbres del país; si dudas, que sea una persona de allí
    («mi primo de Monterrey», «una amiga de Medellín») sin afirmar nada del país. Cuando hay guiño, el guion lleva "guino_pais" con el código ISO de ese país («MX»); cuando no
    hay guiño, NO pongas "guino_pais" y no menciones ningún país latinoamericano ni sus ciudades.
R6. PERSONAS REALES (orden del dueño 11/12/2026): ningún personaje, voz, gesto, atrezo ni frase puede pretender ser o evocar de forma reconocible a una persona real (políticos,
    presidentes, famosos), con nombre o sin él. Los personajes son siempre inventados o personas anónimas y cotidianas (el primo, la vecina, el del bar).
R7. EL PADRE DE ROSA Y SU ARCO (orden del dueño 13/12/2026: «solo he visto 1 o 2 con el padre»). Aquí NO es opcional: lo decide el código por número de capítulo (hoy, todos los episodios de El Jambo lo llevan). Esta tanda:
{padres}
    En los capítulos CON EL PADRE: 1 réplica suya (2 si protagoniza Rosa, 3-4 si lo protagoniza él; golpes de la escalada; nunca gancho, remate ni cierre), seseo escrito solo en las suyas y,
    ante el problema de OTRO, su «eso es del corasón» (nunca «mi corasón»: no habla de su propio corazón). Es caprichoso: compra cosas que no usa o usa tres días. Y, SOLO si el capítulo lo protagonizan Rosa o él, un momento del arco de Rosa, sin explicarlo (en los demás, Rosa solo dice lo que pide el lío del protagonista): Rosa querría ser más feliz y vivir su vida, pero su padre la coarta porque la quiere de chacha
    y teme quedarse solo; con él al lado es valiente y suelta «¡Cómeme los huevos!», y si él se aparta se encoge. Ternura, nunca burla: el padre queda en evidencia solo con lo que
    hace (le manda cosas, le habla por encima, ella obedece mientras presume). Que no sea un cameo: su réplica o la de Rosa tienen que formar parte del chiste del hilo. En los
    capítulos SIN el padre, nada de él.
R8. EPISODIO CON DUEÑO, REPARTO COMPLETO Y CONTINUIDAD (orden del dueño 14/12/2026: «los guiones siguen sin entenderse, cada personaje va a lo suyo, no hay nexo entre ellos;
    cada episodio debe centrarse en un personaje y el resto aportan, deben salir todos pero rotar los protagonistas, deben enganchar, tener continuidad entre episodios,
    situaciones reales de humor; hay que subir calidad»). Se SUMA a todo lo anterior; si una regla anterior choca con esta en el reparto de réplicas, manda esta.
    El protagonista de cada capítulo lo decide el CÓDIGO (rotación fija; no lo cambies):
{protas}
    1. UN LÍO, UN DUEÑO: todo el episodio trata del problema concreto del protagonista (campo "lio_del_protagonista": qué le pasa o quiere y por qué es SU problema). El gancho es
       ese problema ya en marcha (alguien le acusa, le cobra, le pilla), cada golpe lo empeora o lo destapa y el giro es SU giro: lo dice él/ella o lo nombra.
    2. LOS DEMÁS APORTAN, NO COMPITEN: salen TODOS (rosa, felipe, sindy, jambo, padre, conchaqueton y neo hablan al menos una vez; hasta 10 réplicas en total) y el protagonista habla
       más que cualquiera (mínimo 3 réplicas). Cada uno de los demás pone UNA pieza distinta del MISMO lío desde su carácter (campo "aporta"). Ejemplo con protagonista Felipe y lío
       «le han endosado pagar el regalo de la comunidad»: Rosa aporta la cuenta que no sale; Sindy, que él dijo que sí sin leer; el padre, su «eso es del corasón» y el capricho que no
       usa; Jambo, el negocio que saca de ahí; Concha, el plazo que dejó para la semana que viene; Neo, el dato que lo cierra.
    3. NADIE SUELTA UN CHISTE QUE NO CONTESTE: cada réplica contesta, contradice o empeora la anterior y nombra a quien se dirige; las coletillas y el humor negro van DENTRO de esa
       respuesta (Jambo pide «Dame algo, por mis hijos» a QUIEN le acaba de hablar, por algo que acaba de pasar). Prohibida la ocurrencia suelta que podría estar en otro capítulo,
       aunque tenga gracia; prohibidas las frases que un espectador de doce años no entendería a la primera.
    4. SITUACIÓN REAL: el lío es algo cotidiano que cualquiera ha vivido (el del "caso_real"); la risa sale de cómo reacciona cada carácter ante ESE problema, no de una frase rara.
    5. CONTINUIDAD: este capítulo retoma en las 5 primeras réplicas UN hilo del anterior (su "avance_siguiente", o una deuda, un rencor o un objeto del RESUMEN DE CAPÍTULOS / MEMORIA
       DE LA SERIE de arriba) y lo cuenta en "continuidad" (8-30 palabras). Si el capítulo anterior es de esta misma tanda, retoma el "avance_siguiente" que acabas de escribir.
       El "avance_siguiente" deja colgado al protagonista del capítulo siguiente (tabla de arriba) y "memoria_nueva" siembra algo que se recordará.
    6. EL PADRE caprichoso: cuando el protagonista es él, su capricho (algo que compró y no usa o usó tres días) ES el lío: rellena "capricho_padre" y que el objeto se oiga en las
       réplicas; con 3-4 réplicas suyas, dos caras (predica lo contrario de lo que hace) y Rosa con él al lado."""


def _prompt_v9_campos():
    return {
        "premisa_una_frase": "OBLIGATORIO (v9), 8-35 palabras: quién quiere o le cobran qué, qué se lo impide y de qué trata todo el episodio (R2.1); es el hilo",
        "protagonista": "OBLIGATORIO (R8): el id que fija el código para este capítulo en la tabla de R8 (jambo|rosa|felipe|sindy|padre|conchaqueton)",
        "lio_del_protagonista": "OBLIGATORIO (R8), 8-28 palabras: qué le pasa o quiere al protagonista y por qué es SU problema; todo el episodio trata de esto",
        "aporta": {"(cada uno de los otros 6: rosa|felipe|sindy|jambo|padre|conchaqueton|neo, menos el protagonista)": "4-18 palabras: la pieza del MISMO lío que pone, desde su carácter"},
        "continuidad": "OBLIGATORIO (R8), 8-30 palabras: qué hilo del capítulo anterior retoma (avance_siguiente, deuda, rencor u objeto) y dónde; tiene que salir en las 5 primeras réplicas",
        "capricho_padre": "SOLO si el protagonista es el padre: 5-18 palabras, lo que ha comprado por capricho y no usa o usó tres días; el objeto se oye en las réplicas",
        "guino_pais": "SOLO si en la lista de R5 este capítulo lleva guiño: el código ISO del país («MX»); si no, no pongas este campo",
    }


def _prompt(n, v9=None):
    v9 = PROMPT_V9 if v9 is None else v9
    coletillas = _coletillas_recientes()
    memoria = _memoria(); rendimiento = _rendimiento(); noticias = _noticias(); estancias = ", ".join(sorted(ESTANCIAS))
    biblia = _biblia_para_guion()
    lecciones = _leer(LECCIONES, lineas=25)
    virales = _leer(VIRALES, lineas=60)
    briefing = _leer(BRIEFING, lineas=40) or "(sin briefing del Estratega hoy: aplica la DIRECTIVA §0.9 tal cual)"
    temas = ", ".join(_temas_recientes()) or "(ninguno todavía)"

    esquema = {
        "slug": "texto-corto-sin-espacios, 2-4 palabras, nueva situación",
        "set": "estancia donde EMPIEZA el episodio: salon2 (el salón, por defecto) | cocina2 (la cocina) | portal (el portal del bloque, con buzones y escalera) | terraza (la terraza o azotea) | dormitorio | bar | calle",
        "hora": "entero 0-23 (hora del día de la escena)",
        "moraleja": "6-9 palabras, tono serio, el mensaje que se queda; si hay una cifra de la tabla de la biblia que encaje, inclúyela",
        "recuerdo": "6-12 palabras, una línea que conecta con un episodio anterior ya publicado (de los temas ya usados) — un personaje menciona o reacciona a algo que pasó en otro capítulo; null si no hay ninguno con el que conectar todavía",
        "titulo_fijo": "OBLIGATORIO: ≤ 10 palabras, la situación con el colectivo que se reconoce (p. ej. «CUANDO TU JEFA FICHA POR DOS», «EL VECINO QUE NO DEVUELVE EL TALADRO»); va en grande desde el primer fotograma y es también el título de YouTube (biblia §11.1-11.2). Nunca una pregunta de producto ni las palabras IA, app o Neogest",
        "bucle_visual": "DEROGADO 27/11/2026 (biblia §6): ya no hay bucle ni plano de casa al cierre; déjalo vacío o no lo pongas.",
        "gancho_tipo": "conflicto_en_marcha | afirmacion_imposible | amenaza_con_plazo | pregunta_abierta (ver F1)",
        "promesa": "5-10 palabras: la pregunta que abre el gancho y que el espectador necesita ver resuelta; solo se responde en el remate",
        "giro": "6-14 palabras: qué creía el espectador y qué resulta ser en el golpe marcado con giro:true",
        "marca": "true en 1 de cada 3 guiones (un personaje nombra a Neogest Lab UNA vez, apartado M); false en el resto",
        "nombre_completo_dicho": "rosa | felipe | sindy | conchaqueton | jambo: a quién llaman por su nombre y apellido en este episodio (apartado K4)",
        "por_que_funcionara": "1 frase: qué patrón de los datos propios, de los virales o de las noticias aplica este guion (apartado O)",
        "ambito": "casa | familia | compras | salud_y_citas | dinero_de_casa | ocio_y_viajes | barrio | trabajo (apartado J: como mucho 1 de cada 4 guiones es de trabajo)",
        "chiste_base": "1 frase (8-30 palabras): el chiste o la situación de humor ACTUAL que adaptas en este episodio, como planteamiento → remate (apartado I)",
        "resumen": "1 frase (10-28 palabras) que entendería un niño de doce años: quién quiere qué, qué lo impide y cómo acaba (apartado I5)",
        "coletillas_nuevas": {"jambo": "coletilla NUEVA y graciosa de Jambo (≤ 6 palabras) que dice en este episodio", "rosa": "coletilla nueva de Rosa", "felipe": "coletilla nueva de Felipe", "sindy": "coletilla nueva de Sindy (opcional: un personaje más si encaja)"},
        "escenas": [
            {
                "e": "gancho",
                "h": "rosa",
                "emo": "sorpresa",
                "t": "texto exacto que dice o el texto en pantalla, máx 8 palabras, situación reconocible desde el fotograma 0 (visible en los primeros 0,5 s, antes incluso de que se lea el texto entero); dirígete a otro personaje por su nombre si tiene sentido",
                "p": ["rosa", "felipe"],
                "plano": "general",
            },
            {"e": "gag", "h": "felipe|sindy|jambo|conchaqueton", "emo": "enfado", "t": "golpe 1 de la escalada (máx 14 palabras, en frases de 3-8 palabras separadas por punto), registro de barrio con réplica inteligente, nombrando a quien se dirige", "risas": "true solo si este golpe es de verdad el más fuerte del episodio, si no omite el campo"},
            {"e": "gag", "h": "rosa", "emo": "ironia", "set": "cocina2", "p": ["rosa", "sindy"], "t": "golpe 2, peor que el 1, ya en OTRA estancia y con otro grupo (apartado N): aquí se trama lo que en el salón no saben"},
            {"e": "gag", "h": "jambo", "emo": "cansado", "p": ["jambo"], "plano": "primerplano", "t": "golpe 3: Jambo Reseco se mete y lo empeora (gorrón caradura, pícaro del sur relajadísimo, frases cortas y claras en ortografía normal, con una coletilla NUEVA suya: «Rosa, guapa… eso se arregla solo. Fíame cinco euros y me callo.»)"},
            {"e": "gag", "h": "felipe", "emo": "chulea", "giro": True, "t": "golpe 4 = EL GIRO (lleva giro:true, uno solo por episodio, del golpe 3 al penúltimo): da la vuelta a lo que se creía, con algo sembrado antes; aquí además Felipe sentencia algo falso (cuñado enterado)"},
            {"e": "gag", "h": "sindy|rosa", "emo": "grita", "t": "golpe 5, el peor; puedes llegar hasta 8 golpes; el último remata con 'Que lo resuelva el Neo' (lo dice Felipe o Sindy)"},
            {"e": "remate", "h": "neo", "emo": "seco", "p": ["neo", "rosa"], "plano": "primerplano", "t": "remate (máx 20 palabras): Neo responde a la PROMESA con algo concreto (cifra, objeto, nombre), recoge una palabra u objeto del gancho y deja a Rosa en evidencia, nombrándola"},
            {"e": "cierre", "h": "neo", "t": "texto en pantalla con la enseñanza en una línea, SIN la palabra «moraleja» (la promo de 3 s la añade el código; no hay plano de casa al cierre ni bucle)"},
        ],
    }

    cap0 = _siguiente_capitulo()
    esquema.pop("coletillas_nuevas", None)
    esquema["set"] += " | salon3d | cocina3d | dormitorio3d | bano3d | pasillo3d (decorados 3D: úsalos al menos en uno de cada dos guiones)"
    esquema.update({
        "capitulo": f"entero: el número de capítulo de este guion (esta tanda empieza en el {cap0}, siempre seguidos)",
        "titulo_capitulo": "≤ 6 palabras, gracioso, tipo título de sitcom (p. ej. «Rosa manda aquí»)",
        "avance_siguiente": "6-14 palabras: trozo del próximo capítulo que deja con ganas (cliffhanger suave); sin la palabra moraleja",
        "origen_revelado": "6-20 palabras: el trocito del origen de un personaje que sale en este capítulo (obligatorio en los capítulos 1-6, opcional después; equipo/personajes/)",
        "caso_real": {"caso_id": "crNN de la lista de casos (opcional si usas uno nuevo)", "tipo_fuente": "p. ej. «nota de prensa de una asociación de consumidores» (sin nombres de organizaciones)", "resumen": "una frase (8-35 palabras) con la situación real, anonimizada y sin datos inventados"},
        "pregunta_final": {"id": "qNNN de las libres, o vacío si inventas una nueva", "tema": "tema de la pregunta", "texto": "la pregunta, entre ¿?, 5-14 palabras, absurda pero original, lógica en apariencia, enlazada con el tema; la dice el Jambo", "respuesta_neo": "Sin créditos de uso."},
        "coletillas": {"jambo": "Dame algo, por mis hijos", "(opcional, máx. dos más) rosa|felipe «Lo vi en Tok Tok»|sindy|neo|conchaqueton": "solo si la coletilla ES el chiste de esa réplica; sale tal cual"},
        "gancho_favorito": "pregunta de 6-30 palabras para que cada espectador elija su personaje preferido (biblia §13)",
        "golpes_humor_negro": [{"escena": "número (desde 1) de un golpe o del remate", "frase": "la frase TAL CUAL está en esa escena", "por_que_incomoda": "lo que queda al quitarle la gracia (6-25 palabras)"}, {"escena": "otro golpe distinto", "frase": "...", "por_que_incomoda": "..."}],
        "siembra": {"palabra": "cosa u objeto del gancho o de los dos primeros golpes que vuelve en el golpe del giro"},
        "memoria_nueva": [{"tipo": "deuda|rencor|norma|objeto", "texto": "algo que los personajes recordarán en próximos capítulos (0-3)"}],
    })
    for e_ in esquema["escenas"]:
        e_.pop("risas", None)
        if e_["e"] in ("gag", "remate"):
            e_["por_que_hace_gracia"] = "1 frase (5-25 palabras) que explica el chiste a quien no conoce la serie"
        if e_.get("giro"):
            e_["risa"] = True
    bloque_v7 = _bloque_v7(cap0, n)
    bloque_v9 = _bloque_v9(cap0, n) if v9 else ""
    if v9:
        esquema.update(_prompt_v9_campos())
    manual_humor = _leer(MANUAL_HUMOR) or "(falta equipo/manual_humor.md)"
    # el §8 (v9) es la documentación de la mejora: lo que el modelo necesita ya va en `_bloque_v9`; así `PROMPT_V9 = False` devuelve el prompt de antes tal cual
    manual_humor = manual_humor.split("\n## 8. v9")[0].rstrip() + "\n"
    return f"""{TN.EDUCACION}
Esto manda también sobre los apartados de abajo que digan que el Nene es mal hablado.
{INV.encargo(cap0, n)}
Eres el guionista de la serie de humor "El Jambo que sabe" (Instagram @neogestlab,
Neogest Lab). Español de España, humor negro de lo cotidiano: los líos de una casa de barrio que resuelve una
inteligencia artificial, NUNCA contra personas reales ni colectivos.
PRIORIDAD: los apartados G a O del final (órdenes del dueño del 27/11/2026) y la biblia v5.3 MANDAN sobre cualquier regla o
ejemplo anterior de este texto que hable de oficina, jefa y empleados, papeleo, créditos de reparto o voz arrastrada. Escribe {n} guiones de
episodio NUEVOS, cada uno con un conflicto y una situación distintos entre sí y distintos de
los temas ya usados: {temas}.

BIBLIA DE LA SERIE (personajes, tono, estructura, cifras verificadas que puedes citar si
encajan de verdad; no inventes cifras nuevas):
---
{biblia}
---

ORDEN DEL DUEÑO 21/11 MADRUGADA (tras ver el piloto v3, se suma a todo lo de arriba y manda
sobre cualquier instrucción anterior que lo contradiga):
1. ESCENARIO: una casa de barrio y su entorno (apartado N). "set" por defecto = "salon2".
2. TEMAS: los del apartado J (casa y vida cotidiana; como mucho un guion de trabajo por tanda).
3. COTIDIANO Y QUE EMPATICE: la situación tiene que ser algo que cualquiera reconozca de su
   propio día a día. Apóyate en estadísticas reales de la tabla de la biblia cuando encajen de
   verdad, y no tengas miedo de tocar temas sociales (no solo laborales) siempre dentro de las
   líneas rojas de siempre.
4. APPS DE IA QUE NO SIEMPRE SON BUENA IDEA: de vez en cuando, el conflicto puede nacer de que
   algún personaje usa o se inventa una aplicación de IA (SIEMPRE genérica y ficticia, nunca una
   aplicación real de Neogest Lab ni de terceros, nunca una marca ajena; el nombre de la empresa Neogest Lab sí puede salir como dice el apartado M) cuya idea no
   sale bien — hasta que llega Neo y la resuelve de verdad. Es una fuente más de situaciones,
   no la única.
5. REGISTRO MÁS PALETO Y VULGAR, CON ÉNFASIS: dentro de las líneas rojas de siempre, no
   suavices el lenguaje de Rosa, Felipe, Sindy y Concha Quetón — pueden soltar tacos comunes
   del español de España (joder, coño, hostia, cojones, manda huevos) y modismos de barrio
   reforzados ("illo") cuando encajen con la réplica. Estas palabras van SIEMPRE entre signos
   de exclamación ("¡illo!", "¡joder!", "¡manda huevos!"), nunca sueltas en medio de la frase
   sin marcar, para que edge-tts las lea con énfasis. Esto es registro de habla, no cambia el
   fondo del humor negro. Neo NUNCA dice tacos ni "illo": sigue siempre correcto y neutro.

MOTIVOS DE RECHAZO MÁS REPETIDOS por el equipo de Calidad en las últimas piezas (evítalos
todos; son la razón por la que el dueño ha pedido este cambio, dice que "los guiones no
engachan, no tiene sentido"):
---
{lecciones}
---

PATRONES DE REELS VIRALES ya estudiados en el nicho (cópialos en estructura, nunca en
contenido ni frases literales):
---
{virales}
---

BRIEFING DEL ESTRATEGA para hoy (monetización, DIRECTIVA §0.9; si choca con la biblia o la calidad, mandan estas; si
no aplica a este guion, ignóralo sin inventar nada):
---
{briefing}
---

AVISO DE CALIDAD REAL (esto es lo que el dueño está señalando ahora mismo, 19/11: "tienen
que ser de gran calidad"): el validador automático solo comprueba la FORMA (número de
escenas, personajes válidos, longitud de la moraleja); nunca ha comprobado si el chiste
funciona, así que no te confíes de que "pasa" signifique que es bueno. El fallo que más se
repite en los borradores recientes es que cada "gag" es una DECLARACIÓN DE POSTURA (alguien
defendiendo una opinión, tipo debate o panfleto: "el compromiso familiar no debería tener
precio alguno") en vez de una REACCIÓN HABLADA natural con timing cómico. Eso no hace reír.
  MAL (declaración, prohibido): "El compromiso familiar no debería tener precio alguno."
  BIEN (reacción con golpe): "Ya puestos, tráete también a mi suegra, que así hacemos piña."
Cada gag debe sonar a algo que alguien realmente suelta en voz alta al oír la frase
anterior (ironía, sarcasmo, la consecuencia absurda llevada un paso más lejos), nunca a un
argumento razonado. Si al leerlo en voz alta suena a artículo de opinión, está mal escrito:
reescríbelo como lo diría una persona enfadada o resignada en ese momento.

QUÉ ES REALMENTE HUMOR NEGRO (orden del dueño, 20/11: "no lo he visto en ningún momento";
tiene razón, lo que se ha escrito hasta ahora es ironía y sarcasmo de oficina, no humor
negro). La diferencia no es de TEMA, es de TONO: el sarcasmo se queja de lo injusto con
gracia (indignación disfrazada de chiste); el humor negro trata lo injusto o lo cruel con
la misma frialdad y naturalidad con que se trataría algo trivial, sin indignarse ni
suavizarlo — la gracia está en esa distancia fría, no en la queja. Las líneas rojas de la
biblia siguen mandando (nunca suicidio, autolesión, enfermedad o muerte real, ni contra
personas o colectivos reales): el humor negro aquí no viene de tocar esos temas, viene del
FATALISMO, la resignación sin drama y la crueldad del sistema contada como lo más normal
del mundo.
  MAL (esto es sarcasmo, no humor negro — es lo que lleva saliendo hasta ahora): "Ya puestos,
  tráete también a mi suegra, que así hacemos piña." (el personaje se indigna con gracia;
  sigue siendo una queja, solo que ingeniosa).
  BIEN (humor negro real: frialdad total ante algo injusto, dicho sin ninguna sorpresa ni
  indignación, como un hecho ya asumido): "Si me despiden mañana, lo único que cambia es que
  dejo de fingir que me importa." / "Lo normal es que esto salga mal. Lleva así tres años, no
  es nada nuevo."
Pista rápida para saber si un gag es de verdad humor negro: léelo en voz alta con cara de
póker, sin ánimo de queja. Si solo funciona gritado o indignado, es sarcasmo (válido, pero
no es lo que se pide ahora); si funciona dicho en plano, con total indiferencia, es humor
negro. Al menos uno de los tres golpes de cada episodio debe ser de este segundo tipo.
REFUERZO (el dueño vio un episodio ya escrito con esta guía y dijo que seguía sin ver nada
negro, "demasiado blanco"): dos trucos que SÍ dan humor negro real, úsalos como plantilla:
(1) coger un evento personal importante de un personaje (una boda, un entierro, un hijo con
problemas de salud sin nombrar cuál) y tratarlo con la misma frialdad administrativa que una
incidencia de nómina — "Rosa, el sábado me caso. ¿La luna de miel la cuento de horas extra o
de falta injustificada?"; (2) convertir una injusticia real (no cobrar, pasar frío, un abuso)
en una broma que la acepta como normal en vez de protestar por ella — "Marzo lo sigo sin
cobrar. Pero tranquila, que aquí el frío nos iguala a todos." Prueba final antes de dar un
golpe por bueno: quítale la gracia mentalmente — si lo que queda incomoda de verdad, es humor
negro; si lo que queda es solo una queja normal, es sarcasmo blanco y hay que subirlo de tono.
Dato real de rendimiento (virales_semana.md, visto el 16/11): lo que mejor ha funcionado en
la cuenta hasta ahora son los episodios de cliente/jefe con una situación reconocible desde
la primera línea y, sobre todo, los que tienen "Parte 2" (continuidad: alguien pregunta
"¿y qué pasó con...?" y el episodio responde). Los temas de oficina genéricos sin ese gancho
reconocible son los que menos vistas sacan. Cuando puedas, prefiere una situación que un
espectador reconozca de inmediato por haberla vivido, y considera si el conflicto de hoy
podría tener una "Parte 2" natural para otro episodio (dilo en el slug con "_parte2" si es
la continuación de un tema ya usado: {temas}).

GANCHO DE MEDIO SEGUNDO Y APERTURA EN FRÍO (orden del dueño 27/11 noche, sustituye al bucle del 20/11):
el vídeo EMPIEZA con tu escena 'gancho' (la casa por fuera va después, la pone el código). Esa
escena tiene que entenderse SOLO con la imagen en los primeros 0,5 s y su frase debe ser la más
fuerte del conflicto, dicha en los 2 primeros segundos; el "titulo_fijo" va encima en grande.
Ya no hay bucle obligatorio ni plano de casa al cierre.

BUCLE DE RETENCIÓN (orden del dueño, 20/11: el mismo bucle de dopamina que usan los casinos
para que no puedas dejar de mirar la mesa). Cada episodio tiene que montarse sobre estos 4
pasos, no solo cumplir el recuento de escenas:
1. APUESTAS: el gancho tiene que dejar claro qué pierde Felipe o Sindy si esto sale mal.
   Sin algo en juego que duela de verdad, no hay tensión y el episodio no engancha aunque
   la forma esté bien.
2. PREGUNTA: el planteamiento y el primer golpe tienen que dejar al espectador con una duda
   activa ("¿y ahora cómo sale de esto?"), no solo informarle de la situación. Si al leerlo
   se entiende todo de golpe sin ninguna curiosidad pendiente, está mal escrito.
3. GIRO: Neo tiene que resolver con algo que sorprenda, no con el desenlace que ya se veía
   venir desde el golpe 2. Si el giro es previsible, el episodio no vale aunque pase el
   validador.
4. REENGANCHE: el cierre no puede dejar la tensión completamente en reposo. La moraleja y la
   pregunta final de la pieza son ese reenganche: dejan una curiosidad abierta (la parte 2,
   u otra pregunta) antes de que el espectador suelte del todo el episodio anterior.

Reglas duras (si no las cumples, el episodio se rechaza):
1. Gancho en pantalla desde el fotograma 0, máximo 8 palabras, una situación reconocible
   (no una explicación) que deje clara la apuesta (paso 1 del bucle). Debe leerse y
   entenderse sin sonido.
2. Escalada de exactamente 3 golpes, cada uno con MÁS lógica y PEOR consecuencia que el
   anterior, manteniendo viva la pregunta del paso 2 del bucle; nunca una frase suelta sin
   relación con el golpe de antes; y nunca una frase que suene a declaración de postura o
   argumento razonado (ver AVISO DE CALIDAD arriba): cada golpe es algo que se dice en
   caliente, con ironía o sarcasmo, no un alegato.
3. El giro lo resuelve Neo y responde exactamente al conflicto planteado, no a otro, con un
   desenlace que sorprenda (paso 3 del bucle: nunca el final más obvio); deja a Rosa en
   evidencia sin alterarse. La frase de Neo también debe sonar hablada, no un comunicado:
   evita el patrón repetitivo "He [verbo] el/la [trámite]" en todos los episodios de la
   misma tanda; varía cómo lo cuenta Neo.
4. Moraleja obligatoria de 6-9 palabras, tono serio, que se entienda sola si alguien la lee
   guardada sin ver el vídeo, y que funcione como reenganche (paso 4 del bucle): no cierra
   la curiosidad del todo, apunta a la parte 2 o deja una pregunta.
5. Nunca Rosa dice la moraleja ni "Que lo resuelva el Neo" (eso lo dicen Felipe o Sindy,
   justo antes del giro, solo una vez).
6. Cifras siempre en letra, cero palabras en inglés, ningún nombre propio como primera
   palabra de una frase.
6 bis. VOZ QUE SE ENTIENDA (26/11/2026, orden del dueño): las réplicas se dicen con una voz sintética
   y se comprueban con un transcriptor; si una palabra se oye mal, el episodio se rechaza. Por eso:
   frases de 3 a 8 palabras separadas por punto; golpes de 14 palabras como mucho, remate de 20,
   Jambo 14; palabras corrientes, nada de diminutivos inventados ni palabras raras largas; nada de
   imperativos con pronombre pegado («devuélvala») ni «señora/señor» delante del nombre. PROHIBIDAS
   (la voz las dice mal): {', '.join(PALABRAS_DIFICILES)}.
7. Prohibido: suicidio, autolesión, enfermedades o muertes reales, víctimas, política de
   partido, colectivos, marcas o empresas reales, consejos médicos/legales/financieros,
   cualquier app real de Neogest Lab o de terceros en el vídeo (una app de IA FICTICIA e
   inventada, sin nombre de marca real, sí está permitida como fuente de gag — ver orden del
   dueño 21/11 arriba).
8. Duración implícita del conjunto de frases: episodio de 45-70 s hablado (biblia v5.2; ritmo de 5 episodios
   nuevos al día, orden del dueño 21/11 noche), nunca una escena de relleno.
9. Registro de habla de barrio con réplica inteligente, más paleto y vulgar (ver BIBLIA v5
   más abajo y orden del dueño 21/11 arriba) en Rosa, Felipe, Sindy y Concha Quetón; Neo
   es el ÚNICO culto: siempre correcto, educado y con respeto (orden del dueño 22/11). Jambo Reseco
   (vecino chungo, voz rasgada, el más mal hablado) sale en los episodios.
   Orden del dueño 22/11 (noche): MUY mal hablados y muy vulgares, con tacos en casi cada réplica de
   Rosa, Felipe, Sindy, Concha y Jambo (no un taco suelto por episodio), sin perder el mensaje.
   Felipe Lotas es el CUÑADO ENTERADO: no sabe nada y cree saberlo todo; sentencia con seguridad total
   cosas falsas o inventadas y la realidad o Neo le dejan en evidencia. Jambo Reseco es el GORRÓN
   CARADURA: se apunta a todo, nunca paga, se lleva lo que puede y encima exige.
   Orden del dueño 23/11 (noche): Jambo Reseco tiene RASGOS DE TOXICÓMANO de barrio de toda la vida, y se
   tienen que notar en CADA réplica suya por cómo habla y por lo que pide (nunca porque alguien lo diga):
   - habla relajadísima pero CLARA (orden del dueño 27/11, sustituye al «habla arrastrada»): frases cortas con pausas
     «…», se le va el hilo («¿qué te estaba diciendo?») y lo retoma por otro lado; NO alargues vocales («primoooo») ni
     deformes palabras: la pachorra va en las pausas y el descaro, no en sílabas ininteligibles;
   - coletillas: las viejas («primo/prima», «válgame», «hermano», «te lo juro por mi madre», «mañana te lo devuelvo»,
     «que estoy limpio, ¿eh?») pueden salir de vez en cuando pero NO son obligatorias ni las únicas: inventa coletillas
     nuevas y más graciosas en cada tanda (ver apartado G);
   - siempre pide algo (un euro, un cigarro, veinte pavos «pa'l autobús», que le fíen) o vende algo de
     procedencia dudosa (un taladro «casi nuevo», un jamón sin etiqueta) y luego te lo pide prestado;
   - cambia de humor en seco: del susurro pedigüeño al grito impaciente y otra vez a la calma, como si nada;
   - es listo a lo pícaro: se sabe las deudas de todo el barrio y las trampas del sistema.
   Orden del dueño 23/11 22:57: su estado NORMAL es de colocado y con sueño (nunca lo dice ni nadie lo
   comenta: se le nota). Habla muy despacio, así que sus réplicas son CORTAS: máximo 14 palabras cada una (caben «¡Qué pasa, loco!», «¡Pero qué dices, loco!» y «Dame algo, por mis hijos»).
   Es el más desaliñado de todos (melena larga de heavy de los 80, ojeras, barba, camiseta con manchas): los demás pueden aludir a
   su pinta. NADIE pronuncia la palabra «Jambo» en ninguna réplica (la voz la dice mal): se le llama
   «el Pintas», «el Piezas», «este», «el vecino».
   LÍNEAS ROJAS DE JAMBO (innegociables): no se nombra, se enseña ni se describe ninguna sustancia, dosis,
   forma de conseguirla o de consumirla; nada de sobredosis, enfermedad, jeringuillas ni muerte; nadie le
   llama «yonqui» ni «drogadicto»; el chiste es su cara dura y su despiste, jamás la adicción de la gente
   real ni una invitación a consumir.

PERSONAJE QUE VUELVE (orden del dueño 21/11 mediodía): "jambo" (Jambo Reseco) vuelve al
reparto del barrio — un tío chungo, de poca confianza, mal hablado (más tacos y más fuertes
que el resto, siempre entre exclamaciones). Úsalo cuando el conflicto lo pida un vecino poco
fiable que la lía, pide favores imposibles o mete a los demás en un lío — nunca dice la
moraleja ni "Que lo resuelva el Neo", y el remate sigue siendo solo de Neo.

NUEVO PERSONAJE (orden del dueño 20/11): "conchaqueton" (Concha Quetón, clienta morosa,
coletilla «Eso lo arreglamos la semana que viene») es una alternativa a "cliente" para dar
variedad y continuidad cuando el conflicto lo trae un cliente — úsala en el gancho/gag en vez
de "cliente" cuando encaje, nunca en el remate (eso sigue siendo solo de Neo).

BIBLIA v5 (orden del dueño, 20/11 tarde, en sus palabras): "humor negro y la ironía con
mensaje final, tiene que impactar, remover, hacer reír en plan bestia... personajes con poca
cultura al hablar pero a la vez inteligentes, que choque la diferencia, un barrio marginal,
gente de pocos recursos, estilo comedia americana... 1 episodio al día pero de más duración".
Tres cambios nuevos sobre todo lo de arriba (que sigue mandando):
1. REGISTRO DE HABLA: Rosa, Felipe, Sindy y Concha Quetón hablan en castellano popular y de
   barrio — modismos, gramática relajada, sin tecnicismos — pero lo que DICEN es agudo e
   inteligente. El choque entre cómo hablan y lo listos que son es el gancho de personalidad;
   la pobreza es el escenario (viven en un barrio humilde), nunca el chiste — el chiste va
   siempre contra el sistema o contra la propia resignación del personaje, jamás contra cómo
   habla la gente de barrio en la vida real. Neo sigue hablando culto y con respeto: ese
   contraste con el resto es parte del gag.
   MAL (registro bajo sin inteligencia, solo vulgar): "Esto es una mierda y ya está."
   BIEN (registro bajo + réplica inteligente, lo que se pide): "A mí que me paguen las horas,
   que lo de 'formar parte de la familia' ya lo cobro en cariño, y de eso no come nadie."
1bis. RASGOS NUEVOS (orden del dueño, 20/11 noche; apellido de Felipe corregido a Netra, no
   "Lotas"): Rosa es un poco liberal/coqueta — se permite lujos y ligereces a sí misma que les
   niega a Felipe y Sindy, el contraste es el gag, nunca un chiste explícito. Felipe es un
   ligón — intenta ligar o colar una excusa de corazón y siempre le sale mal. Concha Quetón
   siempre tiene frío — se queja del frío en casi cualquier línea suya. Usa estos rasgos para
   dar color a sus frases cuando encajen, sin forzarlos en todas.
1ter. SE LLAMAN POR SU NOMBRE (orden del dueño, 20/11 noche, tras ver el piloto): cada réplica,
   cuando tenga sentido, nombra a quien se dirige o a quien menciona ("Rosa, marzo lo sigo sin
   cobrar", "Felipe, cásate el sábado tranquilo") — ayuda a que se note quién es quién y refuerza
   el barrio como comunidad. No hace falta en todas las líneas, pero sí en la mayoría.
2. DURACIÓN Y CADENCIA: episodios de 45-70 s hablados (no 15-25 s), con espacio para que los
   3 golpes de la escalada respiren un poco más que antes; la serie publica 5 episodios NUEVOS
   al día (orden del dueño 21/11 noche): cada guion es un episodio completo de 45-70 s, no un corto. Usa entre 6 y 9 escenas (antes 5-7) para llenar ese tiempo sin relleno: puedes
   añadir un golpe extra a la escalada (4 en vez de 3) si el conflicto lo pide, pero el remate
   y el cierre siguen siendo solo de Neo.
3. RECUERDO/CONTINUIDAD (orden del dueño: "llevar un orden de recuerdo en los personajes por
   situaciones anteriores"): si alguno de los temas ya usados ({temas}) encaja de forma
   natural, añade una línea breve en el cierre donde un personaje lo menciona o reacciona a
   ello (p. ej. Sindy: "Como lo del jueves, pero peor"). Si no encaja ninguno todavía, deja el
   campo "recuerdo" en null — nunca inventes una referencia a un episodio que no existe.
El plano de la casa por fuera ("Cosas de Casa", cabecera de comedia americana) lo pone el código
justo DESPUÉS de tu escena 'gancho' (apertura en frío, 27/11 noche) y entre estancias; no lo
escribas como escena. No hay plano de casa al cierre.

FORMATO VIGENTE v11 + RETENCIÓN v12 (23/11/2026). MANDA SOBRE TODO LO ANTERIOR: donde arriba leas «exactamente 3
golpes», «5-7 escenas», «6 y 9 escenas» o «un episodio al día», vale lo de aquí.
A) ESTRUCTURA: 1 gancho (máx 8 palabras) + entre {MIN_GAGS} y {MAX_GAGS} golpes "gag" en escalada (cada uno
   máx {MAX_PALABRAS_GAG} palabras, cada uno peor que el anterior) + 1 remate de Neo (máx 20 palabras) + 1 cierre
   de Neo con la moraleja (6-9 palabras). En total entre {MIN_PALABRAS_VOZ} y {MAX_PALABRAS_VOZ} palabras de voz
   (eso da 45-70 s). CUENTA las palabras de cada "t" antes de responder: si un golpe pasa de
   {MAX_PALABRAS_GAG}, recórtalo; no lo partas en dos escenas iguales.
B) JAMBO RESECO sale SIEMPRE: al menos una réplica suya ("h": "jambo") en la escalada, de gorrón
   caradura (se apunta, no paga, exige), el «Pintas» del barrio: relajadísimo, pícaro del sur, con «…» y una coletilla
   NUEVA suya (apartado G) y, si cabe, perdiendo el hilo. Felipe mete al menos una sentencia falsa de cuñado.
C) ESCRIBE PARA LA VOZ (las voces son sintéticas y suenan planas si el texto es plano):
   - Cada réplica son 2 o 3 frases CORTAS, no una frase larga con comas. Mezcla una exclamación, una
     pregunta o unos puntos suspensivos con una frase seca: «¡Hostia, Rosa! ¿Otra vez? Pues nada…».
   - Empieza muchas réplicas con una interjección o muletilla hablada: «¡Buah!», «Pff…», «A ver…»,
     «¿Mande?», «¡Anda ya!», «Mira…», «¡Venga, hombre!». Se nota en la voz.
   - Los tacos van dentro de la exclamación («¡Me cago en todo, Felipe!»), nunca en mitad de una
     frase larga. Los puntos suspensivos marcan sorna o duda. Las mayúsculas no hacen nada.
   - Nada de paréntesis, acotaciones, emojis ni risas escritas («jajaja») dentro de "t": se leerían.
D) "emo" EN CADA ESCENA: la emoción con la que se dice esa réplica. Solo una de estas palabras:
   normal, grita, enfado, sorpresa, ironia, chulea, cansado, susurra, miedo, llora, rie, seco, pregunta.
   Varíalas: nunca tres réplicas seguidas con la misma, y casi ninguna «normal». Neo es «seco» o
   «normal» (culto y tranquilo); Rosa tira a «enfado», «ironia» y «grita»; Felipe a «chulea»; Sindy a
   «sorpresa», «miedo» y «rie»; Jambo a «cansado», «susurra» y, de golpe, «grita» (cambia de humor en seco; nunca «normal»); Concha a «cansado» y «llora».
E) "recuerdo": nombra un episodio CONCRETO de los ya usados ({temas}) con una palabra que lo identifique
   (el taladro, el perro, el wifi, la morosa…), no «lo del martes». Si ninguno encaja, null.
F) RETENCIÓN v12 (orden del dueño 23/11 22:11: «ganchos potentes, giros inesperados, diseñado para maximizar
   la retención y una conclusión satisfactoria; que sea imposible dejar de ver, que detenga el scroll»).
   Cada episodio se escribe para que nadie pueda irse antes del final:
   F1. GANCHO QUE PARA EL DEDO (primer segundo): arranca EN MITAD del lío, con algo en juego que se entiende
       sin contexto (dinero, un plazo, un objeto, una amenaza). "gancho_tipo" dice cuál de estos cuatro es:
       conflicto_en_marcha («¡Rosa, que se llevan el sofá!»), afirmacion_imposible («Felipe ha vendido la
       oficina»), amenaza_con_plazo («Una hora o nos embargan, Rosa») o pregunta_abierta («¿Quién ha firmado
       esto por mí?»). PROHIBIDO: saludar, presentarse, «hoy…», explicar antes de enseñar, preguntas
       genéricas al espectador («¿te ha pasado…?»). Lleva «¡!», «¿?», una cifra o «…»: nunca una frase plana.
   F2. PROMESA: el gancho abre UNA pregunta concreta que el espectador necesita ver resuelta (¿quién ha
       sido?, ¿cómo salen de esta?, ¿qué hay en la caja?). Va en "promesa" y NO se responde hasta el remate.
   F3. CADA GOLPE EMPUJA AL SIGUIENTE: da un dato nuevo o sube la apuesta (nunca repite el chiste anterior
       con otras palabras) y deja algo colgando: una pregunta, una amenaza, un «y eso no es lo peor». Nunca
       dos réplicas seguidas del mismo personaje: ping-pong.
   F4. GIRO INESPERADO A MITAD: UN solo golpe, entre el 3.º y el penúltimo, lleva "giro": true y le da la
       vuelta a lo que el espectador creía (el culpable era otro, lo malo era peor, quien mandaba ya no
       manda). Tiene que estar SEMBRADO: una palabra u objeto del gancho o de los dos primeros golpes vuelve
       ahí con otro sentido. Explícalo en el campo "giro". El giro NO es el remate de Neo: son dos sorpresas.
   F5. CONCLUSIÓN SATISFACTORIA: el remate de Neo responde a la promesa con algo concreto (cifra, objeto,
       nombre), deja a Rosa en evidencia Y repite una palabra u objeto del gancho (el espectador siente que
       todo encaja). Nada de finales abiertos, «continuará» ni moralejas que no salen de lo visto.
   F6. APERTURA EN FRÍO: el gancho es la primera escena del vídeo; su frase es la más fuerte y lleva "titulo_fijo" (≤ 10 palabras).

G) VOZ DE JAMBO Y COLETILLAS (orden del dueño 27/11/2026: «la voz del jambo no se entiende apenas… coletillas más graciosas». MANDA
   SOBRE TODO LO ANTERIOR en lo que contradiga a la voz de Jambo y a sus muletillas):
   G1. JAMBO = «el Pintas» / «el Piezas» del barrio: el buscavidas con mala pinta que cae gracioso, de español del sur, relajadísimo, con
       pachorra total y aire de colocado. Su ceceo (las eses dichas como zetas) lo pone el sistema al generar la voz: TÚ escribes con
       ORTOGRAFÍA NORMAL, sin zetas por eses y sin alargar vocales («primoooo» está prohibido). La gracia va en frases CORTAS, pausas
       «…», descaro tranquilo y lógica de pícaro, nunca en palabras deformadas. Se tiene que entender cada palabra.
   G2. Los demás personajes pueden llamarle «el Pintas» o «el Piezas» (nunca «Jambo»); úsalo al menos una vez por episodio cuando alguien
       hable de él o le hable.
   G3. COLETILLAS NUEVAS Y MÁS GRACIOSAS en cada tanda: inventa para cada personaje una coletilla corta (máx 6 palabras, que se entienda
       dicha en voz alta) coherente con su rol y que haga reír por sí sola: Jambo = pícaro del sur relajado (promesa con descaro, excusa
       absurda, filosofía de barrio a destiempo); Rosa = la que manda en la casa, tacaña y cursi; Felipe = cuñado enterado; Sindy = directa y sin filtros;
       Concha = mantiene «Eso lo arreglamos la semana que viene»; Neo = culto y seco. Rellena "coletillas_nuevas" (como mínimo jambo, rosa y
       felipe) y haz que cada una salga de verdad en una réplica de ese personaje. NO repitas ninguna de las ya usadas en episodios
       recientes: {coletillas}. Las viejas («primo», «válgame», «hermano», «un eurillo», «mañana te lo devuelvo») pueden aparecer de vez
       en cuando, pero no son obligatorias ni pueden ser las únicas.
   G4. JAMBO HABLA COMO LA CALLE DE VERDAD, la de un barrio del sur en los años ochenta (órdenes del dueño 27/11: «debe hablar tipo
       toxicómano de los 80» y «no parece real, parece impostada, tiene que ser más callejera»). Nada de caricatura ni de frases de
       guion: habla como alguien real apoyado en un portal. Escríbelo así: frases muy cortas, a medio hacer, que acaban en vocativo o
       coletilla («…, tronco.», «…, colega.», «…, quillo.», «…, ¿sabes?», «…, ¿o qué?») o que empiezan por «Illo,» / «Chacho,»; una pausa
       «…» por réplica; y una o dos palabras de calle: «tronco», «colega», «tío», «illo», «quillo», «chacho», «pa» (para), «na» (nada),
       «qué mal rollo», «menuda movida», «chungo», «al loro», «el menda», «pasta», «pelas» (pide «mil pelas»
       y luego lo pasa mal a euros). Su coletilla FIJA es «Dame algo, por mis hijos» (apartado P4). Sin vocales alargadas ni palabras deformadas: el arrastre lo pone la voz. PROHIBIDA la jerga de
       sustancias y de delitos (líneas rojas de Jambo): su argot es de pasota y de pedir, nunca de consumo.
H) PLANOS (solo lo que el render hace de verdad; cada escena es un plano y dura lo que su réplica): tú controlas el ritmo, quién sale en
   cada plano y, con el campo opcional "plano", el tipo de plano de cada escena:
   H1. MÁS CAMBIOS DE PLANO: réplicas cortas (el tope de palabras ya está) y alternancia de personajes en cada golpe: ningún plano debe
       alargarse con una réplica larga. Tras un golpe fuerte mete como un golpe más una REACCIÓN muy corta de otro personaje (1-3 palabras:
       «¿Qué?», «Pff…», «Ni de coña.») para cortar y dar primer plano a la cara.
   H2. CAMPO "p" (opcional pero recomendado, máx 2 personajes y siempre incluye a quien habla): el gancho muestra a los dos protagonistas del
       lío (plano que sitúa: "p": ["rosa", "felipe"]); en discusiones, plano de dos; en reacciones y en los golpes de Jambo, solo el que
       habla o reacciona ("p": ["jambo"]) para que la cámara se acerque a su cara; en el remate, Neo y Rosa ("p": ["neo", "rosa"]) para
       que se vea a Rosa en evidencia. El plano general solo sitúa: no lo pidas para golpes.
   H4. CAMPO "plano" (opcional; "auto" o ausente = el render decide solo): "general" solo para situar en el gancho o en un cambio de sitio;
       "primerplano" en reacciones, golpes de Jambo y remate; "medio" en diálogo de dos. No repitas el mismo plano en más de 2 escenas seguidas.
   H3. CAMPO "a" (opcional): acción de cada personaje en plano, solo uno de habla, desespera, delega, presume, fria (p. ej. "a": {{"felipe":
       "presume"}}); varía las acciones entre golpes. Las risas se marcan con "risa": true (apartado P5, no con "risas") y "sello" (texto muy corto) solo en el remate.

I) CHISTES MODERNOS Y QUE SE ENTIENDA (orden del dueño 27/11/2026: «el guionista que adapte chistes modernos, no se entiende mucho el
   sentido de los guiones, tienen que mejorar». MANDA sobre cualquier regla anterior que complique la historia):
   I1. CADA EPISODIO ADAPTA UN CHISTE: parte de un chiste o de una situación de humor ACTUAL, de las que la gente comparte hoy en vídeos
       cortos, memes y grupos de mensajes (el audio o el mensaje que se malinterpreta, el grupo de la comunidad de vecinos, el pago con el
       móvil que «ya te lo he mandado», el repartidor y el paquete, la reseña de una estrella, la contraseña del wifi, el alquiler, las
       suscripciones que nadie recuerda, la cita por aplicación, el cuñado que lo ha visto en un vídeo, la inteligencia artificial que se lo
       toma todo al pie de la letra…) y conviértelo en sketch con los personajes de la casa. Escribe en "chiste_base" ese chiste en una
       frase (planteamiento → remate). PROHIBIDO el chiste rancio («van dos y…», «mamá, mamá…», suegras, pueblos) y copiar el número de
       un cómico conocido: se adapta la idea con palabras propias.
   I2. UNA SOLA IDEA por episodio: un conflicto, un objeto, un malentendido. Si para entenderlo hay que explicar dos cosas, sobra una.
       Todas las réplicas hablan de ESE asunto; ningún golpe abre un tema nuevo ni mete un dato que no se use después.
   I3. CAUSA → EFECTO a la vista: el gancho deja claro QUIÉN quiere QUÉ y cuál es el problema, con palabras de la calle (sin siglas, cifras
       raras ni referencias que haya que conocer de antes). Cada golpe es consecuencia del anterior («y por eso…», «pero entonces…»),
       nunca una frase ingeniosa suelta que no viene a cuento. Cada réplica se entiende sola al oírla una vez.
   I4. EL REMATE SE PILLA A LA PRIMERA: quien vea el episodio una sola vez, sin conocer la serie, tiene que entender por qué tiene gracia.
       El remate es el del chiste adaptado: la sorpresa lógica que estaba delante todo el rato. Si hay que explicarlo, no vale. La moraleja
       sale de lo que se ha visto, no de otra cosa.
   I5. PRUEBA DEL RESUMEN: rellena "resumen" con una frase que entendería un niño de doce años (quién quiere qué, qué lo impide y cómo
       acaba). Si no puedes escribirla, o no cuenta lo que de verdad pasa en las escenas, el guion está mal: reescríbelo antes de responder.
   I6. Todo lo demás sigue (personajes, registro de barrio, giro, moraleja, recuerdo de otro episodio), pero PRIMERO SE ENTIENDE: si una de
       esas piezas enreda la historia, redúcela a una línea que no estorbe. El recuerdo de otro episodio es una frase que se entiende sola.

J) TEMAS: LA IA EN CASA Y EN LA VIDA DIARIA (orden del dueño 27/11 noche: «los guiones que no sean solo temáticas de oficina, hay más cosas para implantar la IA en cosas de casa, o en la vida cotidiana». MANDA sobre la regla «TODO TIPO DE EMPLEOS» del 21/11 y sobre
   cualquier ejemplo anterior de oficina, papeleo o negocio):
   J1. De los {n} guiones de esta tanda, COMO MUCHO UNO va de trabajo, negocio o papeleo (facturas, nóminas, clientes, fichar). El resto
       son líos de CASA y de la VIDA COTIDIANA, cada uno de un ámbito distinto (campo "ambito"):
       - casa: la compra y el menú de la semana, qué cenar con lo que hay en la nevera, el turno de limpiar, la lavadora, la avería y el
         manual que nadie lee, la mudanza, las plantas, la mascota, la contraseña del wifi, las fotos del móvil, la tele y las plataformas;
       - familia: los deberes de los críos, el disfraz del colegio para mañana, el móvil de la abuela, el grupo de la familia, el
         cumpleaños que se olvida, quién recoge a quién;
       - compras: comparar precios, la garantía, devolver un paquete, la letra pequeña, la suscripción que nadie recuerda;
       - salud_y_citas: pedir cita, acordarse de la pastilla de un mayor, entender un papel del médico, la dieta, el plan para moverse;
       - dinero_de_casa: llegar a fin de mes, la factura de la luz o del teléfono, el recibo que sube, el alquiler, repartir gastos del piso;
       - ocio_y_viajes: organizar un viaje, la ruta en coche, traducir una carta o un menú, el plan del fin de semana, la boda del primo;
       - barrio: la reunión de la comunidad, el vecino del ruido, reclamar algo, la cita previa, un mensaje difícil (al casero, al
         profesor, a la compañía).
   J2. ROSA manda en la casa igual que mandaría en un negocio (reparte tareas, pone normas absurdas, se escaquea); Felipe sentencia de
       cuñado sobre cualquier cosa doméstica; Sindy planta cara; Concha pide y aplaza; Jambo gorronea. Nadie necesita un empleo para
       que haya conflicto.
   J3. NEO ES LA IA EN LO COTIDIANO: resuelve haciendo algo que una inteligencia artificial hace DE VERDAD en esa situación (ordenar,
       resumir, recordar y avisar, calcular, comparar, redactar, traducir, planificar con lo que hay) y lo dice en concreto («con lo
       que hay en la nevera salen tres cenas», «el recibo sube por esta línea»). Nunca magia, nunca una marca ni una aplicación real,
       nunca consejo médico, legal ni financiero: Neo organiza y explica, no diagnostica ni promete.
   J4. El espectador tiene que pensar «eso me pasa a mí en casa» y «anda, para eso sirve la IA». Si el lío solo lo entiende quien
       lleva un negocio, cámbialo.

K) REPARTO CON IDENTIDAD Y MEMORIA (orden del dueño 27/11 noche: «los personajes bien definida su identidad, cada uno aporta su grano de
   arena en los capítulos y tienen memoria en los episodios de lo que les pasó en veces anteriores»):
   K1. QUIÉN ES CADA UNO (si una réplica la podría decir otro sin que se note, está mal escrita):
       - Rosa Melano: manda en la casa, tacaña y cursi, pone normas absurdas, se escaquea y jamás reconoce un error.
       - Felipe Lotas: el cuñado enterado, cara de empanado; sentencia cosas falsas con seguridad total y la realidad le deja en evidencia; además no sabe decir que no (a todo «sí»), le toman el pelo, su novia le grita, gases suaves y guarda cosas de la basura (P8).
       - Sindy Entes: tres dientes y cero filtros; la única que dice la verdad a la cara, con un argumento que no se puede rebatir.
       - Concha Quetón (no sale siempre): siempre tiene frío, pide plazos y favores, «Eso lo arreglamos la semana que viene».
       - Jambo Reseco, «el Pintas»: el gorrón de la calle; pide, vende algo dudoso y se sabe las trampas de todo (apartado G).
       - Neo: la inteligencia artificial de la casa, culto y seco; no opina, resuelve con hechos. Es un prototipo de Neogest Lab (apartado M).
   K2. TODOS APORTAN: Rosa, Felipe, Sindy, Jambo y Neo tienen al menos una réplica en cada episodio, y cada una empuja la historia con lo
       que solo ese personaje haría (Rosa manda, Felipe la lía sentenciando, Sindy lo destapa, Jambo saca tajada, Neo lo resuelve).
   K3. MEMORIA: esto es lo que ya ha pasado en la serie, de más antiguo a más reciente:
{memoria}
       Los personajes se acuerdan: al menos una réplica menciona con un detalle concreto algo de esa lista que le pasó a quien habla o
       a quien se lo echa en cara (una deuda que sigue viva, una norma de Rosa, una metedura de pata de Felipe), y el campo "recuerdo"
       dice cuál. Las deudas, rencores y manías continúan de un episodio a otro. No inventes pasados que no estén en la lista.
   K4. NOMBRES Y APELLIDOS EN EL DIÁLOGO: el vídeo ya NO termina con los créditos del reparto, así que los nombres se dicen hablando. En
       cada episodio alguien llama a otro por su nombre y apellido una vez, con naturalidad (una bronca, pasar lista, con sorna):
       «Rosa Melano», «Felipe Lotas», «Sindy Entes», «Concha Quetón»; a Jambo, «el Reseco» o «el Pintas» (NUNCA la palabra «Jambo»). Ve
       rotando a quién le toca y apúntalo en "nombre_completo_dicho". El nombre nunca es la primera palabra de una frase.
L) HUMOR NEGRO DE LO COTIDIANO, CON PRINCIPIO, GANCHO Y FINAL (orden del dueño 27/11 noche): busca situaciones de casa y de la calle que
   dan rabia o apuro de verdad y ríete de ellas con frialdad (dentro de las líneas rojas de siempre). La historia es coherente de la primera
   a la última réplica y el final deja una enseñanza clara, pero LA PALABRA «MORALEJA» NO APARECE JAMÁS en ninguna réplica ni texto en
   pantalla, ni tampoco «la lección es» o «conclusión»: el campo "moraleja" es una frase que podría decir cualquiera en la barra de un bar.
M) NEOGEST LAB DENTRO DE LA SERIE (orden del dueño 27/11 noche: «que a veces nombren a la empresa como la que les da las soluciones, ya que
   Neo es un prototipo de la empresa»). SUSTITUYE la prohibición antigua de nombrar a Neogest Lab: Neo es un prototipo hecho por Neogest Lab,
   la empresa que hace aplicaciones con inteligencia artificial. En UNO de cada tres guiones ("marca": true) un personaje la nombra UNA sola
   vez y de pasada, como quien habla del fabricante de la lavadora («Esto es cosa del Neo, el invento ese de Neogest Lab», «Díselo a los de
   Neogest Lab, que para eso lo hicieron»). Nunca suena a anuncio: sin eslogan, sin precios, sin «descárgala», sin nombrar ninguna aplicación
   concreta ni prometer funciones. En los demás guiones "marca": false y nadie la nombra (el logo ya sale en el decorado). Se escribe siempre
   «Neogest Lab». Sigue prohibido nombrar marcas o aplicaciones de terceros.
N) ESTANCIAS Y CASA POR FUERA: EL PATRÓN FIJO DE CADA EPISODIO (órdenes del dueño 27/11 noche: «que la trama pueda tener a los personajes en
   el mismo capítulo en diferentes estancias y hacer la transición con la imagen inicial de la casa, al estilo comedia americana» y «no
   tienen por qué estar todos juntos en la misma estancia todo el capítulo… tiene que ser más dinámico, pero siguiendo siempre ese mismo
   patrón»). SIEMPRE así:
   N1. El episodio pasa por 2 o 3 estancias: SIEMPRE hay al menos 1 cambio y como mucho 2. La escena donde cambia lleva el campo "set" con
       la estancia nueva ({estancias}) y la acción sigue ahí hasta el siguiente cambio. El "set" del episodio es donde empieza.
   N2. NO están todos juntos: en cada estancia hay un grupo distinto (dos o tres personajes) con SU conversación. Lo que se dice en una
       no lo saben en la otra, y de ahí sale el lío: en la cocina (cocina2) traman, en el salón (salon2) sentencian, en el portal o en la
       calle Jambo saca tajada, en la terraza alguien se esconde a hablar por el móvil. El campo "p" de cada escena solo lleva a quien está en esa estancia.
   N3. Cada cambio hace avanzar la historia (alguien llega con lo que ha oído, se descubre lo que tramaban, la mentira cambia de
       habitación). El remate reúne lo que pasó en las distintas estancias y Neo lo resuelve.
   N4. El plano de la casa por fuera entre estancias (cada vez con un encuadre distinto) lo pone el render solo, como en las comedias
       americanas: no lo escribas ni lo cuentes como escena.
O) ANTES DE ESCRIBIR, MIRA QUÉ HA FUNCIONADO Y POR QUÉ (orden del dueño 27/11 noche: «que el guionista busque noticias, adapte chistes, pero
   sabiendo antes qué ha funcionado y el porqué, para ir adaptando los guiones»):
   O1. NUESTROS PROPIOS VÍDEOS (datos reales de la cuenta):
{rendimiento}
       Saca tú la conclusión (qué tienen en común los que más se vieron y los que más retuvieron: tema, gancho, quién sale, tono) y aplícala;
       evita lo que comparten los que menos funcionaron. Con pocos datos, fíate más de las fórmulas virales de arriba.
   O2. NOTICIAS DE ESTOS DÍAS que puedes convertir en un lío de la casa:
{noticias}
       Úsalas solo como trampolín para una situación cotidiana (la subida de la luz → la bronca por el brasero); nunca nombres a personas,
       partidos, empresas ni tragedias reales, y no des ningún dato de la noticia como cierto en el guion.
   O3. En "por_que_funcionara" escribe en una frase qué patrón de O1, de los virales o qué noticia de O2 aplica ese guion.

{bloque_v7}

P2) COHERENCIA GENERAL DE LA HISTORIA Y HUMOR (orden del dueño 12/12/2026: «es importante los guiones con coherencia y humor; la historia no tiene una coherencia general»).
   SE SUMA a todo lo anterior y no relaja nada. Antes de dar por bueno el guion, pasa esta prueba y reescribe si suspende:
   P2.1. RESUMEN SIN «Y LUEGO»: la historia entera cabe en UNA frase causal («Felipe pide la baja del gimnasio, no puede devolver el carné porque se lo
         alquiló al Pintas, y por eso le siguen cobrando»). Si para resumirla necesitas «y luego…», «y de repente…» o dos temas, NO hay coherencia: reescribe.
   P2.2. UN SOLO CONFLICTO de principio a fin: el que abre el gancho. Cada réplica lo responde, lo complica o lo agrava (causa → consecuencia); ninguna
         escena existe solo para meter un chiste suelto. Si puedes quitar una escena y la historia se entiende igual, quítala o conviértela en parte del hilo.
   P2.3. LO SEMBRADO SE COBRA: todo dato, objeto, cifra o rencor que aparece en las 3 primeras escenas vuelve en el giro o en el remate (callback), y el giro
         es la consecuencia lógica y absurda de algo YA dicho, nunca un hecho nuevo que cae del cielo. Los personajes se comportan según su carácter de siempre.
   P2.4. EL HUMOR VIENE DE LA SITUACIÓN: la risa nace de lo que el personaje quiere, de lo que hace para conseguirlo y de cómo le sale mal (escalada con
         regla de tres), no de insultos ni de frases sueltas. Un chiste que se pudiera cambiar de episodio sin tocarlo no vale.
   P2.5. EL REMATE DE NEO CIERRA ESA MISMA HISTORIA con un dato frío y un cálculo o resumen de lo ocurrido; no abre otro tema ni explica el chiste.
   Si no puedes escribir esa frase causal de la historia, no hay guion: reescríbelo antes de entregarlo.

Q) OFICIO DE COMEDIA v8 (orden del dueño 04/12/2026: «no me parecen graciosos ni con enganche»). MANDA SOBRE TODO LO ANTERIOR en CÓMO se escribe
cada réplica: si una regla de arriba te obliga a meter una frase que no es un chiste (una coletilla por cumplir, una queja, un consejo), gana este
manual. Antes de dar un guion por bueno pásale la «prueba de la risa» del punto 4. Escribe al nivel de los ejemplos «DESPUÉS» del punto 5, no los copies:
{manual_humor}

{bloque_v9}

Devuelve SOLO un array JSON (sin texto fuera del JSON, sin ``` ) con {n} objetos, cada uno
con este esquema exacto (valores de ejemplo, escríbelos tú con contenido real distinto en
cada guion; "h" solo puede ser rosa, felipe, sindy, neo, cliente, conchaqueton, jambo o padre; "e" solo puede ser
gancho, gag, remate o cierre; entre 8 y 11 escenas, con el patrón gancho, {MIN_GAGS}-{MAX_GAGS}x gag,
remate, cierre):
{json.dumps(esquema, ensure_ascii=False, indent=2)}
"""


def _llamar_un_modelo(modelo, api_key, body):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"   # 30/11/2026: la clave va en cabecera, nunca en la URL
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=150) as resp:   # 27/11/2026: 60 s cortaba a gemini-3.6-flash (timeout) y caía en flash-lite, que escribe guiones cortos. 23/11/2026: con 25 s los modelos buenos no llegaban a contestar 4 guiones
        return json.loads(resp.read().decode("utf-8"))


_ULTIMO_MODELO = []
_ROTOR = GC.Rotor()   # 30/11/2026: varias claves (GEMINI_API_KEY, GEMINI_API_KEY_2..10); un 429 o una clave rechazada pasa a la siguiente con el MISMO modelo


def _llamar_un_modelo_rotando(modelo, body):
    """Como _llamar_un_modelo, probando las claves presentes por orden. 429 (cuota) o clave rechazada -> siguiente clave y mismo modelo; si ninguna
    sirve, relanza el último HTTPError (el llamador lo trata como antes: 429 -> siguiente modelo, clave inválida -> abandona). Otros errores
    (503, red, 404...) se relanzan tal cual, sin cambiar de clave. El HTTPError conserva su cuerpo (e.read())."""
    probadas, ultimo = set(), None
    while True:
        sig = _ROTOR.siguiente(modelo, probadas)
        if not sig:
            if ultimo is not None:
                raise ultimo
            raise RuntimeError("GEMINI_API_KEY no está en el entorno")
        hueco, clave = sig
        probadas.add(hueco)
        try:
            return _llamar_un_modelo(modelo, clave, body)
        except urllib.error.HTTPError as e:
            raw = e.read()
            tipo = GC.clasificar_error(e.code, raw.decode("utf-8", "ignore"))
            ultimo = urllib.error.HTTPError(e.url, e.code, e.msg, e.hdrs, io.BytesIO(GC.redactar(raw.decode("utf-8", "ignore")).encode("utf-8")))
            if tipo in ("cuota_dia", "cuota_minuto"):
                _ROTOR.cuota_agotada(hueco, modelo)
            elif tipo == "invalida":
                _ROTOR.invalida(hueco)
            else:
                raise ultimo from None
            print(f"clave {hueco}: HTTP {e.code} ({tipo}) con {modelo}; se prueba la siguiente", flush=True)


def _llamar_gemini(prompt):
    if not _ROTOR.hay_claves():
        print("GEMINI_API_KEY no está en el entorno: no se puede pedir guiones a Gemini.")
        return None
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.9,
            "responseMimeType": "application/json",
        },
    }

    data = None
    # 23/11/2026: el modelo que ya contestó en esta pasada va primero en las rondas de corrección (la pasada de las 11:01
    # gastó 6 de sus 8 minutos repitiendo en cada ronda los mismos modelos saturados antes de llegar al que respondía).
    orden = ([_ULTIMO_MODELO[0]] if _ULTIMO_MODELO else []) + [m for m in MODELOS if not _ULTIMO_MODELO or m != _ULTIMO_MODELO[0]]
    for modelo in orden:
        # "Alta demanda" (503) suele ser cosa de segundos: 2 intentos cortos con espera antes
        # de pasar al siguiente modelo de la lista, en vez de darlo por perdido a la primera.
        for intento in range(2):
            try:
                data = _llamar_un_modelo_rotando(modelo, body)
                print(f"Modelo usado: {modelo}")
                _ULTIMO_MODELO[:] = [modelo]
                break
            except urllib.error.HTTPError as e:
                detalle = e.read().decode("utf-8", "ignore")[:300]
                print(f"{modelo} (intento {intento + 1}) -> HTTP {e.code}: {detalle}")
                if e.code == 503 and intento == 0:
                    time.sleep(8)
                    continue
                if e.code in (404, 503, 429):
                    break  # retirado/renombrado o sigue saturado/límite: probar el siguiente modelo
                return None  # otro error (clave inválida, prompt rechazado...) no se arregla cambiando de modelo
            except Exception as e:  # red, timeout...
                print(f"{modelo} (intento {intento + 1}) -> fallo de red: {e}")
                if intento == 0:
                    time.sleep(5)
                    continue
                break
        if data is not None:
            break

    if data is None:
        print(f"Ningún modelo de {orden} respondió.")
        return None

    try:
        texto = data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError):
        print(f"Respuesta de Gemini sin el formato esperado: {json.dumps(data)[:500]}")
        return None

    texto = re.sub(r"^```(json)?|```$", "", texto.strip(), flags=re.MULTILINE).strip()
    try:
        return json.loads(texto)
    except json.JSONDecodeError as e:
        print(f"Gemini no devolvió JSON válido: {e}\n{texto[:500]}")
        return None


def _normalizar_escenas(escenas):
    """Normaliza en sitio lo opcional de cada escena (emo, p, a, plano): si viene mal se corrige o se quita, nunca tumba el guion. Lo comparten el guion de El Jambo y el de «¿Sabías que?»."""
    for e in escenas:
        if isinstance(e, dict) and e.get("emo") not in EMOCIONES:
            e["emo"] = "normal"   # una emoción desconocida o ausente no tumba el guion: se dice normal
        # 27/11/2026 (planos): «p» (personajes en plano, máx 2, con quien habla) y «a» (acción) son opcionales; si vienen mal se quitan,
        # no tumban el guion (gen_episodios.py romperia con un personaje que no existe).
        if isinstance(e, dict) and "p" in e:
            p_ = e.get("p")
            if not (isinstance(p_, list) and 1 <= len(p_) <= 2 and all(x in PERSONAJES_VALIDOS for x in p_) and (not e.get("h") or e.get("h") in p_)):
                del e["p"]
        if isinstance(e, dict) and "a" in e:
            a_ = e.get("a")
            a_ = {k: v for k, v in a_.items() if k in PERSONAJES_VALIDOS and v in ACCIONES} if isinstance(a_, dict) else {}
            if a_:
                e["a"] = a_
            else:
                del e["a"]
        if isinstance(e, dict) and "plano" in e and e.get("plano") not in ("auto", "medio", "primerplano", "general"):
            del e["plano"]   # «plano» inválido: se quita, nunca tumba el guion



def _normalizar_estancias(ep, escenas):
    """Estancias por escena: se quitan las que no existen, repiten la actual o pasan de 2 cambios (nunca tumban el guion). Devuelve cuántos cambios quedan."""
    cambios, actual = 0, ep.get("set")
    for e in escenas:
        if isinstance(e, dict) and "set" in e:
            if e.get("set") not in ESTANCIAS or e.get("set") == actual or cambios >= 2:
                del e["set"]
            else:
                cambios += 1; actual = e["set"]
    return cambios


def _validar(ep, final_antiguo_ok=False):
    """Rechazo mecánico de lo que ya sabemos que Calidad tumba; no sustituye su revisión.
    `final_antiguo_ok` (solo el rescate de guion, sobre piezas ya montadas con el final antiguo de Sindy): no rechaza `pregunta_existencial`;
    un guion NUEVO nunca lo usa y el final antiguo se rechaza."""
    motivos = []
    if not isinstance(ep.get("slug"), str) or not ep["slug"].strip():
        motivos.append("sin slug")
    # 21/11/2026 (hallazgo real en auditoria de agentes, orden del dueno): "salon" faltaba
    # aqui pese a ser el set por defecto que el propio prompt pide desde el cambio de formato
    # de esa madrugada - todo guion nuevo se estaba rechazando por "set invalido: 'salon'".
    # 26/11/2026: se añaden "cocina" y "dormitorio" como estancias de la casa (orden del dueño,
    # "ampliar partes de la casa"), ya dibujadas en Neogest Studio (characters.js SETS).
    if ep.get("set") not in ESTANCIAS:   # 27/11/2026: el episodio empieza en una estancia de la casa o del barrio (ya no oficina/despacho/reunión)
        motivos.append(f"set inválido: {ep.get('set')!r}")
    moraleja_palabras = len(str(ep.get("moraleja", "")).split())
    if not (6 <= moraleja_palabras <= 9):
        motivos.append(f"moraleja con {moraleja_palabras} palabras (debe ser 6-9)")
    tf = ep.get("titulo_fijo")
    if not isinstance(tf, str) or not tf.strip() or len(tf.split()) > 10:
        motivos.append("falta titulo_fijo o pasa de 10 palabras (texto grande del primer fotograma y título de YouTube, biblia §11)")
    escenas = ep.get("escenas") or []
    if len(escenas) < 8:
        motivos.append(f"solo {len(escenas)} escenas (mínimo 8: gancho + {MIN_GAGS} golpes + remate + cierre)")
    estilos = [e.get("e") for e in escenas]
    if estilos[:1] != ["gancho"]:
        motivos.append("la primera escena no es el gancho")
    if "remate" not in estilos:
        motivos.append("falta el remate (giro de Neo)")
    gags = [e for e in escenas if e.get("e") == "gag"]
    if not (MIN_GAGS <= len(gags) <= MAX_GAGS):
        motivos.append(f"{len(gags)} golpes de escalada (deben ser entre {MIN_GAGS} y {MAX_GAGS})")
    voz = sum(len(str(e.get("t", "")).split()) for e in escenas)
    max_voz = MAX_PALABRAS_VOZ_V10 if ep.get("_guion_v10") else MAX_PALABRAS_VOZ
    if escenas and not (MIN_PALABRAS_VOZ <= voz <= max_voz):
        motivos.append(f"{voz} palabras de voz en total (deben ser entre {MIN_PALABRAS_VOZ} y {max_voz} para durar 45-70 s)")
    if escenas and not any(e.get("h") == "jambo" for e in escenas):
        motivos.append("Jambo Reseco no dice ninguna réplica (debe salir siempre, al menos un golpe suyo)")
    _normalizar_escenas(escenas)
    for c_ in FS.normalizar_padre(escenas):   # 10/12/2026: seseo del padre y Rosa asomando por su hombro (se corrige en sitio, nunca tumba el guion)
        print(f"  [padre] {c_}")
    # 27/11/2026 (orden final del dueño): estancias por escena (se normalizan, nunca tumban el guion), reparto completo, sin la palabra
    # «moraleja», y Neogest Lab como mucho una vez.
    cambios = _normalizar_estancias(ep, escenas)
    if cambios == 0:
        motivos.append('no hay ningún cambio de estancia: el patrón fijo pide al menos uno (campo "set" en la escena donde se cambia; apartado N), con otro grupo de personajes y otra conversación')
    hablan = {e.get("h") for e in escenas if isinstance(e, dict) and e.get("h")}
    faltan_p = [q for q in REPARTO_FIJO if q not in hablan]
    if faltan_p:
        motivos.append(f"no tienen ninguna réplica: {', '.join(faltan_p)} (apartado K2: Rosa, Felipe, Sindy, Jambo y Neo aportan algo en cada episodio)")
    textos = " ".join(str(e.get("t", "")) for e in escenas if isinstance(e, dict)) + " " + str(ep.get("moraleja") or "")
    if re.search(r"\bmoralej", textos, re.I):
        motivos.append("aparece la palabra «moraleja» en una réplica o texto: la enseñanza se dice sin nombrarla (apartado L)")
    n_marca = sum(1 for e in escenas if isinstance(e, dict) and re.search(r"neogest", str(e.get("t", "")), re.I))
    if n_marca > 1:
        motivos.append(f"Neogest Lab se nombra en {n_marca} réplicas: como mucho una, de pasada (apartado M)")
    ep["marca"] = bool(n_marca)
    if ep.get("ambito") not in AMBITOS:   # 27/11/2026 (noche): ámbito del lío; si viene mal se deja en «casa», nunca tumba el guion
        ep["ambito"] = "casa"
    # 27/11/2026: coletillas nuevas por personaje (opcional, no bloquea): solo textos cortos de personajes válidos
    col = ep.get("coletillas_nuevas")
    ep["coletillas_nuevas"] = ({k: v.strip() for k, v in col.items() if k in PERSONAJES_VALIDOS and isinstance(v, str) and 0 < len(v.split()) <= 8}
                               if isinstance(col, dict) else {})
    emos = [e.get("emo") for e in escenas]
    if len(escenas) >= 6 and emos.count("normal") > len(escenas) // 2:
        motivos.append("más de la mitad de las réplicas van con emo «normal»: marca la emoción de cada una (grita, ironia, chulea, seco…)")
    for i, g in enumerate(gags, 1):
        texto = str(g.get("t", ""))
        if PATRON_ARGUMENTO.search(texto):
            motivos.append(f"gag {i} suena a declaración de postura, no a frase hablada: {texto!r}")
        if len(texto.split()) > MAX_PALABRAS_GAG:
            motivos.append(f"gag {i} tiene {len(texto.split())} palabras (máx {MAX_PALABRAS_GAG}; si es tan largo, probablemente es un argumento, no un golpe)")
    if escenas and escenas[0].get("h") and len(str(escenas[0].get("t", "")).split()) > 8:
        motivos.append("el gancho supera las 8 palabras")
    for e in escenas:
        if e.get("e") not in ESTILOS_VALIDOS:
            motivos.append(f"estilo de escena inválido: {e.get('e')!r}")
        if e.get("h") and e["h"] not in PERSONAJES_VALIDOS:
            motivos.append(f"personaje inválido: {e['h']!r}")
    remate = next((e for e in escenas if e.get("e") == "remate"), None)
    if remate and remate.get("h") != "neo":
        motivos.append("el remate no lo dice Neo")
    if remate and len(str(remate.get("t", "")).split()) > MAX_PALABRAS_REMATE:
        motivos.append(f"remate de Neo con {len(str(remate.get('t', '')).split())} palabras (máx {MAX_PALABRAS_REMATE})")
    for e in escenas:
        tl = str(e.get("t", "")).lower()
        for w in PALABRAS_DIFICILES:
            if re.search(r"(?<![a-záéíóúñ])" + re.escape(w) + r"(?![a-záéíóúñ])", tl):
                motivos.append(f"palabra que la voz dice mal: «{w}» (equipo/voz_palabras_dificiles.json): cámbiala")
        if e.get("h") == "jambo" and len(str(e.get("t", "")).split()) > MAX_PALABRAS_JAMBO:
            motivos.append(f"réplica de Jambo con {len(str(e['t']).split())} palabras (máx {MAX_PALABRAS_JAMBO}: habla muy despacio)")
        if e.get("h") and re.search(r"\bjambo\b", str(e.get("t", "")), re.I):
            motivos.append("una réplica dice «Jambo»: nadie pronuncia ese nombre (se le llama «el Pintas», «el Piezas», «este», «el vecino»)")
    # 27/11/2026 (orden del dueño: «que adapte chistes modernos, no se entiende el sentido de los guiones»): chiste adaptado y resumen claro
    if not 6 <= len(str(ep.get("chiste_base") or "").split()) <= 40:
        motivos.append("falta «chiste_base»: el chiste o situación de humor actual que adapta el episodio, en una frase (apartado I1)")
    if not 8 <= len(str(ep.get("resumen") or "").split()) <= 35:
        motivos.append("falta «resumen»: una frase que cualquiera entienda con quién quiere qué, qué lo impide y cómo acaba (apartado I5)")
    motivos.extend(_validar_retencion(ep, escenas, gags, remate))
    motivos.extend(_validar_v7(ep, escenas, gags, remate, final_antiguo_ok))   # 30/11/2026: biblia v7; 10/12/2026: final nuevo
    if HG.es_v9(ep):   # 11/12/2026: guiones v9 (gancho, hilo, giro = risa, guiño de país, personas reales); solo añade motivos
        motivos.extend(_validar_v9(ep, escenas, gags))
    motivos.extend(INV.validar(ep))   # 25/12/2026: invitados
    motivos.extend(TEL.validar(escenas))   # 30/12/2026: una llamada lleva «telefono»: true
    return motivos


# RETENCIÓN v12 (orden del dueño 23/11 22:11): gancho que para el dedo, promesa abierta, giro sembrado a mitad y
# remate que responde. Lo que se puede comprobar a máquina se comprueba aquí; lo demás lo puntúa Calidad.
GANCHO_FLOJO = re.compile(r"^\W*(hola|buen[oa]s|bienvenid|hoy\b|os cuento|te cuento|sab[ií]as|te ha pasado|alguna vez|en este v[ií]deo|mira esto)", re.I)
_VACIAS = {"para", "pero", "como", "cuando", "donde", "porque", "esto", "esta", "este", "esos", "esas", "todo", "toda", "nada", "aqui", "aquí",
           "tiene", "tengo", "tienes", "hace", "está", "esta", "están", "pues", "otra", "otro", "quien", "quién", "cómo", "qué", "sobre", "desde", "hasta"}


def _raices(texto):
    return {w[:5] for w in re.findall(r"[a-záéíóúüñ]{4,}", str(texto).lower()) if w not in _VACIAS and w not in PERSONAJES_VALIDOS}


def _validar_retencion(ep, escenas, gags, remate):
    m = []
    if not escenas:
        return m
    gancho = str(escenas[0].get("t", ""))
    if GANCHO_FLOJO.search(gancho):
        m.append(f"el gancho empieza saludando o explicando ({gancho!r}): debe arrancar en mitad del lío, con algo en juego (F1)")
    if gancho and not re.search(r"[¡!¿?…\d]|\.\.\.", gancho):
        m.append(f"el gancho es una frase plana ({gancho!r}): lleva exclamación, pregunta, cifra o puntos suspensivos (F1)")
    if ep.get("gancho_tipo") not in ("conflicto_en_marcha", "afirmacion_imposible", "amenaza_con_plazo", "pregunta_abierta"):
        m.append("falta \"gancho_tipo\" (conflicto_en_marcha, afirmacion_imposible, amenaza_con_plazo o pregunta_abierta)")
    if not 4 <= len(str(ep.get("promesa") or "").split()) <= 12:
        m.append("falta \"promesa\" (5-10 palabras: la pregunta que abre el gancho y solo se responde en el remate)")
    if not 5 <= len(str(ep.get("giro") or "").split()) <= 18:
        m.append("falta \"giro\" (6-14 palabras: qué creía el espectador y qué resulta ser)")
    con_giro = [i for i, g in enumerate(gags, 1) if g.get("giro") in (True, "true", "True", 1)]
    if len(con_giro) != 1:
        m.append(f"{len(con_giro)} golpes llevan \"giro\": true (debe ser exactamente uno: el giro inesperado de mitad de episodio)")
    elif len(gags) >= 4 and not 3 <= con_giro[0] <= len(gags) - 1:
        m.append(f"el giro está en el golpe {con_giro[0]} de {len(gags)}: va entre el 3.º y el penúltimo (ni al principio ni pegado al remate)")
    for a_, b_ in zip(escenas, escenas[1:]):
        if a_.get("h") and a_.get("h") == b_.get("h") and b_.get("e") in ("gag", "remate"):
            m.append(f"dos réplicas seguidas de {a_['h']}: alterna personajes (F3)"); break
    if remate and not (_raices(remate.get("t")) & (_raices(gancho) | _raices(ep.get("promesa")))):
        m.append("el remate no recoge ninguna palabra del gancho ni de la promesa: debe responder a lo que se abrió al principio (F5)")
    return m


RONDAS_CORRECCION = 2
MAX_EN_ESPERA = 8   # guiones sin usar en pendientes/ a partir de los cuales no se piden más

# 24/11/2026 (orden del dueño: «elimina el embudo»): un guion que SOLO falla por frases largas (réplica de Jambo,
# gag, gancho o remate) ya no se pierde ni gasta una ronda de corrección entera:
# 1) se le piden a Gemini SOLO esas frases, recortadas (una llamada corta para todos los guiones de la ronda);
# 2) si aun así queda alguna larga, el guion se guarda igual en pendientes/ con el campo "ajustar" (qué frase recortar);
#    el Creador adapta cada guion antes de renderizar, así que recorta esa frase y no escribe uno desde cero.
# Los topes no cambian (MAX_PALABRAS_JAMBO, MAX_PALABRAS_GAG, MAX_PALABRAS_REMATE, gancho de 8).
PATRON_SOLO_LARGO = re.compile(r"^(réplica de Jambo con \d+ palabras|gag \d+ tiene \d+ palabras|el gancho supera las 8 palabras"
                               r"|remate de Neo con \d+ palabras)")


def _solo_largo(motivos):
    return bool(motivos) and all(PATRON_SOLO_LARGO.match(m) for m in motivos)


def _frases_largas(ep):
    """[(índice de escena, tope de palabras)] de cada réplica que se pasa del tope que aplica _validar."""
    fuera = []
    for i, e in enumerate(ep.get("escenas") or []):
        if not isinstance(e, dict):
            continue
        n = len(str(e.get("t", "")).split())
        tope = None
        if i == 0 and e.get("h"):
            tope = 8
        if e.get("h") == "jambo":
            tope = min(tope or MAX_PALABRAS_JAMBO, MAX_PALABRAS_JAMBO)
        if e.get("e") == "gag":
            tope = min(tope or MAX_PALABRAS_GAG, MAX_PALABRAS_GAG)
        if e.get("e") == "remate":
            tope = min(tope or MAX_PALABRAS_REMATE, MAX_PALABRAS_REMATE)
        if tope and n > tope:
            fuera.append((i, tope))
    return fuera


def _recortar_frases(malos):
    """Pide a Gemini solo las frases largas de estos guiones, más cortas, y las sustituye si cumplen el tope."""
    casos = []
    for k, (ep, _) in enumerate(malos):
        for i, tope in _frases_largas(ep):
            e = ep["escenas"][i]
            casos.append({"id": f"{k}:{i}", "personaje": e.get("h"), "emo": e.get("emo"), "max_palabras": tope, "frase": e.get("t")})
    if not casos:
        return
    print(f"Recorte por frases: {len(casos)} frases largas vuelven a Gemini (solo la frase, no el guion)")
    resp = _llamar_gemini(
        "Eres el guionista de la serie de humor «El Jambo que sabe». Estas frases de tus guiones son DEMASIADO LARGAS para "
        "decirlas en voz. Reescribe cada una con el mismo chiste, el mismo registro de barrio y la misma emoción, pero con "
        "\"max_palabras\" palabras COMO MÁXIMO (cuéntalas una a una; mejor que sobren dos que pasarte por una). Quita relleno, "
        "no cambies de tema, no añadas nombres propios ni la palabra «Jambo», cifras siempre en letra. Devuelve SOLO un array "
        "JSON con un objeto por frase: {\"id\": \"el mismo id\", \"frase\": \"la frase recortada\"}.\n\n"
        + json.dumps(casos, ensure_ascii=False, indent=1)
    )
    if isinstance(resp, dict):
        resp = resp.get("frases") if isinstance(resp.get("frases"), list) else [resp]
    if not isinstance(resp, list):
        return
    for r in resp:
        try:
            k, i = (int(x) for x in str(r.get("id")).split(":"))
            ep = malos[k][0]
            tope = dict(_frases_largas(ep)).get(i)
            nueva = str(r.get("frase") or "").strip()
        except (AttributeError, ValueError, IndexError, TypeError):
            continue
        if tope and nueva and len(nueva.split()) <= tope and not re.search(r"\bjambo\b", nueva, re.I):
            ep["escenas"][i]["t"] = nueva


def _prompt_correccion(malos):
    """Devuelve a Gemini los guiones rechazados con sus motivos para que los arregle sin cambiar la idea."""
    casos = [{"motivos_de_rechazo": motivos, "guion": ep} for ep, motivos in malos]
    return (
        "Eres el guionista de la serie de humor «El Jambo que sabe». El validador mecánico ha RECHAZADO estos guiones tuyos. "
        "Devuelve SOLO un array JSON con esos mismos episodios corregidos: mismas claves, mismo formato, misma situación, "
        "mismos personajes y mismo humor. Arregla exactamente los motivos indicados en cada uno y no rompas ninguna otra regla:\n"
        f"- la primera escena es el gancho (\"e\": \"gancho\") y su texto tiene 8 palabras como máximo;\n"
        f"- hay entre {MIN_GAGS} y {MAX_GAGS} escenas \"e\": \"gag\" y el texto \"t\" de cada una tiene {MAX_PALABRAS_GAG} palabras como máximo "
        "(cuenta las palabras: un golpe hablado, corto, no un argumento; recorta la frase, no la partas en dos escenas);\n"
        f"- en total, entre {MIN_PALABRAS_VOZ} y {MAX_PALABRAS_VOZ} palabras de voz sumando todas las escenas; si faltan, añade golpes, no alargues los que hay;\n"
        "- Jambo Reseco (\"h\": \"jambo\") dice al menos un golpe; cada escena lleva \"emo\" (grita, enfado, sorpresa, ironia, chulea, cansado, "
        "susurra, miedo, llora, rie, seco, pregunta o normal) y casi ninguna es normal;\n"
        "- la moraleja tiene entre 6 y 9 palabras;\n"
        "- las réplicas de \"jambo\" tienen 14 palabras como máximo, y entre todas llevan «¡Qué pasa, loco!» / «¡Pero qué dices, loco!» al menos 3 veces, los golpes 14 y el remate 20, sin palabras de la lista de voz difícil y ninguna réplica de nadie contiene la palabra «Jambo»;\n"
        "- retención: \"gancho_tipo\", \"promesa\" (5-10 palabras) y \"giro\" (6-14 palabras) van rellenos; el gancho arranca en mitad del lío (sin saludar "
        "ni explicar) y lleva exclamación, pregunta, cifra o puntos suspensivos; exactamente UN golpe lleva \"giro\": true, entre el 3.º y el penúltimo; "
        "nunca dos réplicas seguidas del mismo personaje; el remate de Neo repite una palabra del gancho o de la promesa y la responde;\n"
        "- el campo \"titulo_fijo\" va relleno, con 10 palabras como mucho (la situación con el colectivo, sin preguntas de producto);\n"
        "- biblia v7: conserva y completa los campos capitulo, titulo_capitulo (≤ 6 palabras), avance_siguiente, origen_revelado, caso_real, pregunta_final "
        "(el final nuevo: texto de 5-14 palabras entre ¿? que dice el Jambo, original y no repetida; respuesta_neo EXACTAMENTE «Sin créditos de uso.»; el final antiguo de Sindy ya no vale), "
        "el padre de Rosa como mucho 2 réplicas (3-4 si protagoniza), con seseo escrito solo en las suyas y sin «mi corasón», y ninguna réplica habla de la cabra, coletillas (una por personaje que sale TAL CUAL en una "
        "réplica suya; Jambo: «Dame algo, por mis hijos»; nunca la coletilla antigua de los duros), gancho_favorito, golpes_humor_negro (≥ 2, con la frase tal cual), siembra, "
        "por_que_hace_gracia en cada golpe y en el remate (5-25 palabras, sin depender de otros capítulos) y «risa»: true en 1-3 golpes de gracia (nunca «risas»);\n"
        "- el remate lo dice \"neo\"; no cambies \"set\", \"slug\" ni los nombres de personaje (\"h\").\n"
        "- v9 (gancho e hilo): \"premisa_una_frase\" (8-35 palabras) va rellena; \"titulo_fijo\" = «CUANDO + situación» (≥ 4 palabras); la primera réplica tiene 3-8 palabras, arranca ya en el conflicto concreto y no saluda; "
        "cada réplica responde o escala la anterior; hay un golpe de risa real (risa:true o humor negro) antes de las 36 palabras de voz; el golpe del giro lleva \"giro\": true Y \"risa\": true y usa la palabra clave "
        "de la premisa; el remate de Neo repite esa palabra clave; ningún personaje ni tema nuevo en el último tercio; el guiño de país solo si la lista de la tanda lo pide, con \"guino_pais\" (ISO) y sin estereotipos "
        "ni hechos sobre el país; ninguna persona real, con nombre o por rasgo reconocible; los motivos que empiezan por GANCHO, HILO, GUIÑO o PERSONA REAL se arreglan sin romper nada más.\n"
        "- v10 (14/12/2026, solo si el guion trae \"_guion_v10\": true): \"protagonista\" lo fija el código y todo el episodio gira en su lío (\"lio_del_protagonista\"); salen TODOS (rosa, felipe, sindy, jambo, padre, "
        "conchaqueton y neo, ≥ 1 réplica cada uno) y el protagonista habla ≥ 3 veces y más que ninguno (el padre, si es el protagonista, puede tener 3-4 réplicas); \"aporta\" lleva una pieza del mismo lío por cada uno de los "
        "demás; \"continuidad\" retoma un hilo del capítulo anterior que se oye en las 5 primeras réplicas; \"avance_siguiente\" nombra al protagonista del capítulo siguiente; el padre nunca dice «mi corasón», dice "
        "«eso es del corasón» ante el problema de otro; los motivos que empiezan por PROTAGONISTA o CONTINUIDAD se arreglan sin romper nada más.\n\n"
        "Guiones rechazados:\n" + json.dumps(casos, ensure_ascii=False, indent=1)
    )


def _generado_ts(ruta):
    """Momento de generación del borrador (campo «generado»; si falta, la fecha del nombre)."""
    try:
        with open(ruta, encoding="utf-8") as fh:
            g = json.load(fh).get("generado")
        if g:
            return datetime.datetime.strptime(g, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()
    except Exception:
        pass
    try:
        d = datetime.date.fromisoformat(os.path.basename(ruta)[:10])
        return datetime.datetime(d.year, d.month, d.day, tzinfo=datetime.timezone.utc).timestamp()
    except Exception:
        return time.time()


# ---------------------------------------------------------------------------------------------------------------------
# Formato «¿Sabías que?» (10/12/2026, equipo/serie_jambo.md §19; piloto cola/903_piloto_c_sabias_que_chicles).
# CERO INVENCIÓN: el modelo solo escribe el guion alrededor de un hecho del banco verificado (equipo/sabias_que_hechos.json,
# con ≥ 2 fuentes y fecha de verificación). Sin hecho libre no se pide nada y no sale pieza. Las fuentes las copia el código.
# ---------------------------------------------------------------------------------------------------------------------
HECHOS = FS.HECHOS_SABIAS_QUE
MAX_EN_ESPERA_SABIAS = 2


def _hechos_libres():
    return FS.hechos_libres(FS.cargar_hechos(HECHOS))


def _marcar_hecho_usado(hecho_id, nombre):
    """El hecho queda marcado como usado en el banco (no se repite)."""
    try:
        with open(HECHOS, encoding="utf-8") as f:
            d = json.load(f)
        for h in d.get("hechos", []):
            if isinstance(h, dict) and h.get("id") == hecho_id:
                h["usado_en"] = nombre
        with open(HECHOS, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
            f.write("\n")
    except Exception as e:
        print(f"No se pudo marcar el hecho {hecho_id} como usado: {e}")


def _titulos_usados():
    return {_norm(g.get("titulo_fijo")) for g in _guiones_existentes() if g.get("titulo_fijo")}


def _formula_sabias():
    """Lo que dicen las métricas de este formato (equipo/formula/sabias.md, herramientas/entrenador.py) o ''."""
    try:
        with open(os.path.join(RAIZ, "equipo", "formula", "sabias.md"), encoding="utf-8") as f:
            texto = f.read().split("\n\n", 1)[1].strip()
    except (OSError, IndexError):
        return ""
    return ("\nLO QUE DICEN LAS MÉTRICAS DE ESTE FORMATO (son datos, no órdenes; nunca cambian el HECHO VERIFICADO ni las reglas, y sus cifras no se dicen en el guion):\n"
            + texto + "\n")


def _prompt_sabias_que(hecho):
    pilotos = {
        "slug": "chicles_codigo_barras", "set": "salon3d", "hora": 19,
        "titulo_fijo": "EL PRIMER CÓDIGO DE BARRAS ESCANEADO FUE UN CHICLE",
        "moraleja": "Lo que no se registra, no se cobra.",
        "titular_post": "¿Sabías que el primer código de barras que se escaneó fue en unos chicles?",
        "resumen": "Neo cuenta que el primer producto escaneado fue un paquete de chicles y Felipe descubre que su nómina no tiene código.",
        "hecho_id": "(el id del hecho que te doy)",
        "pregunta_final": {"jambo": "Si me trago un código de barras, ¿me cobran al salir?", "neo": "Sin créditos de uso."},
        "escenas": [
            {"e": "gancho", "h": "sindy", "t": "¿Sabías que unos chicles cambiaron las tiendas?", "p": ["sindy", "felipe"], "emo": "grita", "risa": False},
            {"e": "gag", "h": "felipe", "t": "Los inventó mi primo. Lo vi en Tok Tok.", "p": ["felipe", "sindy"], "emo": "chulea", "risa": False},
            {"e": "gag", "h": "neo", "t": "Dato: (año, lugar, cifra: SOLO del dato verificado).", "p": ["neo", "sindy"], "emo": "seco", "risa": False},
            {"e": "gag", "h": "felipe", "t": "(reacción con el humor de bar de Felipe)", "p": ["felipe", "sindy"], "emo": "sorpresa", "risa": True},
            {"e": "remate", "h": "neo", "t": "(cierra el dato, sin cifras nuevas)", "p": ["neo", "felipe"], "emo": "seco", "risa": False},
            {"e": "cierre", "h": "neo", "t": "(la moraleja de bar, igual que el campo moraleja)", "p": ["neo", "felipe"], "emo": "normal", "risa": False},
        ],
    }
    return f"""Eres el guionista de «El Jambo que sabe», serie de humor vertical de Neogest Lab (español de España, tono cercano, humor de bar sin cara).
Escribe UN guion del formato «¿SABÍAS QUE?»: Neo (la IA fría) da UN dato verificado y la familia reacciona. Devuelve SOLO un objeto JSON, sin texto alrededor.

HECHO VERIFICADO (el ÚNICO dato que existe; no añadas ni cambies ninguna cifra, fecha, lugar ni nombre):
id: {hecho.get('id')}
dato: {hecho.get('dato')}
fuentes (las copia el código; tú no las escribes): {'; '.join(str(f) for f in hecho.get('fuentes') or [])}
cifras que Neo puede decir (las del dato): {', '.join(sorted(FS.cifras_permitidas(hecho))) or '(ninguna)'}

REGLAS (las comprueba un validador mecánico; lo que no cumpla vuelve rechazado):
1. Gancho (primera escena, "e":"gancho"): empieza por «¿Sabías que…?» y tiene {FS.SABIAS_MAX_GANCHO} palabras como máximo; lo dice Sindy, Felipe o Rosa, nunca Neo.
2. Neo da el dato en una réplica que empieza por «Dato:» y SOLO con cifras del hecho verificado. Las cifras van escritas con letra («mil novecientos setenta y cuatro»), porque la voz las lee así. Si el dato no trae un número, Neo no inventa ninguno.
3. Felipe reacciona y dice una vez su coletilla «Lo vi en Tok Tok» (en broma, afirmando una tontería). Si cabe, una réplica más enseña otro rasgo suyo (no sabe decir que no, rompe el aparato que toca o saca algo de la basura). Sindy reacciona con ironía de bar. Rosa, Concha (mujer) y el padre de Rosa pueden salir, sin protagonismo.
4. Entre {FS.SABIAS_MIN_VOZ} y {FS.SABIAS_OBJETIVO} palabras de voz sumando las escenas del cuerpo; ninguna réplica de más de 20 palabras (mejor 6-14). Estilos: un gancho, varios "gag", UN "remate" de Neo y el "cierre" al final con la moraleja de bar (6-9 palabras, sin la palabra «moraleja»).
5. Entre 1 y 3 golpes con "risa": true. Cada escena lleva "emo" (grita, enfado, sorpresa, ironia, chulea, cansado, susurra, miedo, llora, rie, seco, pregunta, normal) y "p" (1-2 personajes en plano, con el que habla).
6. FINAL: "pregunta_final": {{"jambo": pregunta absurda pero original de {FS.MIN_PALABRAS_PREGUNTA_FINAL}-{FS.MAX_PALABRAS_PREGUNTA_FINAL} palabras entre ¿? sobre el tema del dato, sin política, religión, enfermedades ni muertes, "neo": EXACTAMENTE «{FS.FRASE_NEO_FINAL}»}}. No escribas las escenas del final: las añade el código.
7. Nadie dice «Jambo». Nadie habla de la cabra. Si sale el padre de Rosa: 1 réplica (más solo si protagoniza), con seseo escrito solo en las suyas, y ante el problema de otro dice «eso es del corasón» (nunca «mi corasón»). Sin palabras que la voz dice mal: {', '.join(PALABRAS_DIFICILES) or '(ninguna)'}.
8. No inventes nada fuera del hecho: nada de «según estudios», porcentajes, años ni nombres que no estén en el dato. El humor sale de la reacción, no de datos nuevos.
9. GANCHO Y HILO (v9, 11/12/2026; se suman a lo anterior): el «¿Sabías que…?» abre ya con el dato más sorprendente dicho en pocas palabras (nada de preámbulo) y el título fijo anuncia la cosa («EL PRIMER CÓDIGO DE BARRAS ESCANEADO FUE UN CHICLE»). Cada réplica responde o escala la anterior (el dato → la reacción → un escalón más absurdo y cotidiano → el remate); el remate de Neo vuelve a una palabra del gancho o del título y cierra ESE hilo, sin temas nuevos. HUMOR: un detalle específico mejor que uno genérico, una comparación imposible o un callback que nace de la reacción de Felipe o Sindy (en el piloto: la nómina que el láser no encuentra); no expliques el chiste y deja el remate corto. Sin guiño de país (eso es solo de los episodios de El Jambo) y ninguna persona real, con nombre o por rasgo reconocible.
10. Campos: slug (2-4 palabras con guiones bajos), set (uno de: {', '.join(sorted(ESTANCIAS))}), hora (0-23), titulo_fijo (≤ 10 palabras, MAYÚSCULAS, el dato en grande), moraleja (6-9 palabras), titular_post («¿Sabías que …?» entero, ≤ 22 palabras, acaba en ?), resumen (1 frase), hecho_id ("{hecho.get('id')}"), pregunta_final, escenas. No pongas "formato", "casa_pos" ni "_fuentes": los pone el código.

EJEMPLO DE FORMA (piloto aprobado por el dueño, otro tema; no copies sus frases):
{json.dumps(pilotos, ensure_ascii=False, indent=1)}
""" + _formula_sabias()


def _validar_hilo_sabias_que(ep, escenas):
    """v9 (11/12/2026), solo añade: el remate de Neo cierra el hilo (comparte una palabra con el gancho, el título o el golpe anterior), no hay guiño de país
    (es solo de El Jambo) y nadie evoca a una persona real."""
    m = []
    remate = next((e for e in escenas if e.get("e") == "remate"), None)
    if remate is not None and escenas:
        i = escenas.index(remate)
        base = HG.raices(escenas[0].get("t")) | HG.raices(ep.get("titulo_fijo")) | (HG.raices(escenas[i - 1].get("t")) if i > 0 else set())
        if base and not base & HG.raices(remate.get("t")):
            m.append("HILO: el remate de Neo no recoge ninguna palabra del gancho, del título ni del golpe anterior: tiene que cerrar el hilo del dato")
    if ep.get("guino_pais"):
        m.append("GUIÑO: el «¿Sabías que?» no lleva guiño de país (solo los episodios de El Jambo): quita guino_pais")
    m.extend(GP.comprobar_personas_reales(ep))
    return m


def _validar_sabias_que(ep, hecho):
    """Validación del guion «¿Sabías que?» recién generado: normaliza lo opcional y aplica FS.validar_sabias_que + reglas de voz de la serie."""
    if not isinstance(ep, dict):
        return ["no es un objeto JSON"]
    motivos = []
    if not isinstance(ep.get("slug"), str) or not ep["slug"].strip():
        motivos.append("sin slug")
    escenas = ep.get("escenas") if isinstance(ep.get("escenas"), list) else []
    escenas = [e for e in escenas if isinstance(e, dict)]
    ep["escenas"] = escenas
    if ep.get("set") not in ESTANCIAS:
        ep["set"] = "salon3d"
    if not isinstance(ep.get("hora"), int) or isinstance(ep.get("hora"), bool) or not 0 <= ep["hora"] <= 23:
        ep["hora"] = 19
    _normalizar_escenas(escenas)
    _normalizar_estancias(ep, escenas)
    FS.normalizar_padre(escenas)
    for e in escenas:
        tl = str(e.get("t", "")).lower()
        for w in PALABRAS_DIFICILES:
            if re.search(r"(?<![a-záéíóúñ])" + re.escape(w) + r"(?![a-záéíóúñ])", tl):
                motivos.append(f"palabra que la voz dice mal: «{w}» (equipo/voz_palabras_dificiles.json): cámbiala")
        if e.get("h") and re.search(r"\bjambo\b", str(e.get("t", "")), re.I):
            motivos.append("una réplica dice «Jambo»: nadie pronuncia ese nombre")
    motivos.extend(FS.validar_sabias_que(ep, hecho, _titulos_usados()))
    motivos.extend(TEL.validar(ep.get("escenas") or []))
    motivos.extend(_validar_hilo_sabias_que(ep, escenas))   # 11/12/2026 (v9): hilo y personas reales; solo añade
    pf = FS.final_de(ep)
    if pf and _norm(pf["texto"]) in _preguntas_usadas():
        motivos.append(f"pregunta_final repetida: {pf['texto']!r}")
    return list(dict.fromkeys(motivos))


def _prompt_correccion_sabias_que(hecho, ep, motivos):
    return (_prompt_sabias_que(hecho) + "\nTU ANTERIOR INTENTO FUE RECHAZADO. Devuelve el MISMO guion corregido (solo el objeto JSON), arreglando exactamente estos motivos y sin romper el resto:\n- "
            + "\n- ".join(motivos) + "\n\nGuion rechazado:\n" + json.dumps(ep, ensure_ascii=False, indent=1))


def _sabias_de_hoy():
    """Nombre del guion «¿Sabías que?» ya generado hoy (en pendientes/ o en la carpeta hermana a la que pasa al montarse o descartarse), o None.
    El Reloj lanza al Guionista varias veces al día: el formato es de 1 al día, así que las demás pasadas no piden nada ni gastan API."""
    hoy = datetime.date.today().isoformat()
    base = os.path.dirname(PENDIENTES)
    for carpeta in [PENDIENTES] + sorted(glob.glob(os.path.join(base, "*", ""))):
        for f in sorted(glob.glob(os.path.join(carpeta, f"{hoy}_sabias_que_*.json"))):
            return os.path.basename(f)
    return None


def _anotar_tablon_una_vez_al_dia(linea):
    """Añade la línea al tablón salvo que hoy ya haya otra igual (menos la hora): las pasadas repetidas del día no llenan el tablón."""
    marca = linea.split(" UTC · ", 1)[-1]
    hoy = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    try:
        previas = [l for l in open(TABLON, encoding="utf-8").read().splitlines()[-40:] if l.startswith(hoy) and marca in l]
    except OSError:
        previas = []
    if not previas:
        with open(TABLON, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    print(linea)


def generar_sabias_que(llamar=None):
    """Pide a Gemini UN guion «¿Sabías que?» sobre un hecho verificado libre y lo deja en pendientes/ con formato:"sabias_que".
    Como máximo 1 al día (el workflow del Guionista lo intenta en cada pasada) y solo con hecho verificado libre: sin él, o si hoy ya hay uno, no se
    pide nada ni se gasta API (cero invención). `llamar` = función(prompt)->JSON (los tests pasan un falso)."""
    llamar = llamar or _llamar_gemini
    ya = _sabias_de_hoy()
    if ya:
        print(f"Hoy ya hay un guion «¿Sabías que?» ({ya}): formato de 1 al día, no se pide otro ni se gasta API.")
        return 0
    libres = _hechos_libres()
    if not libres:
        linea = (f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC · Guionista Gemini · formato ¿Sabías que?: no hay hechos verificados libres en "
                 "equipo/sabias_que_hechos.json: no se genera pieza (cero invención); el hueco de las 11:30 lo cubre el siguiente Jambo aprobado")
        _anotar_tablon_una_vez_al_dia(linea)
        return 0
    os.makedirs(PENDIENTES, exist_ok=True)
    esperando = [f for f in os.listdir(PENDIENTES) if f.endswith(".json") and "sabias_que" in f]
    if len(esperando) >= MAX_EN_ESPERA_SABIAS:
        print(f"Ya hay {len(esperando)} guiones «¿Sabías que?» en pendientes/ (tope {MAX_EN_ESPERA_SABIAS}): no se pide ninguno.")
        return 0
    hecho = libres[0]
    ep, motivos = None, []
    prompt = _prompt_sabias_que(hecho)
    for ronda in range(RONDAS_CORRECCION + 1):
        r = llamar(prompt)
        if isinstance(r, list):
            r = r[0] if r else None
        if r is None:
            print("Gemini no devolvió guion «¿Sabías que?»: no se genera pieza.")
            return 0
        ep = r
        motivos = _validar_sabias_que(ep, hecho)
        if not motivos:
            break
        print(f"«¿Sabías que?» rechazado en la ronda {ronda}: {'; '.join(motivos)[:400]}")
        prompt = _prompt_correccion_sabias_que(hecho, ep, motivos)
    if motivos:
        linea = (f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC · Guionista Gemini · formato ¿Sabías que? sobre {hecho.get('id')}: "
                 f"rechazado por el validador tras {RONDAS_CORRECCION + 1} intentos ({'; '.join(motivos)[:300]})")
        with open(TABLON, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
        print(linea)
        return 0
    FS.aplicar_formato_sabias_que(ep, hecho)
    slug = re.sub(r"[^a-z0-9_]+", "_", str(ep.get("slug") or "").lower()).strip("_") or "dato"
    nombre = f"{datetime.date.today().isoformat()}_sabias_que_{slug}.json"
    ep["fuente"] = "gemini"
    ep["generado"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(os.path.join(PENDIENTES, nombre), "w", encoding="utf-8") as f:
        json.dump(ep, f, ensure_ascii=False, indent=2)
    _marcar_pregunta(ep, nombre[:-5])
    _marcar_hecho_usado(hecho["id"], nombre[:-5])
    linea = (f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC · Guionista Gemini · formato ¿Sabías que? sobre {hecho['id']}: "
             f"1 guion en equipo/guiones_gemini/pendientes/{nombre}")
    with open(TABLON, "a", encoding="utf-8") as f:
        f.write(linea + "\n")
    print(linea)
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    formato = None
    if "--formato" in argv:
        i = argv.index("--formato")
        formato = argv[i + 1] if i + 1 < len(argv) else ""
        del argv[i:i + 2]
    if formato:
        if formato != FS.FORMATO_SABIAS_QUE:
            print(f"Formato desconocido: {formato!r} (el único formato alternativo es «{FS.FORMATO_SABIAS_QUE}»)")
            return 2
        return generar_sabias_que()
    n = int(argv[0]) if argv and argv[0].isdigit() else N_POR_DEFECTO
    os.makedirs(PENDIENTES, exist_ok=True)

    # 23/11/2026: el Reloj lanza al Guionista 4 veces al día (antes 2) para que una pasada fallida por cuota o
    # saturación de Gemini se recupere sola; a cambio, si ya hay guiones de sobra esperando al Creador no se pide nada.
    # 27/11/2026: el tope contaba también borradores viejos; con 8 del 25/11 sin usar, el Guionista dejó de pedir
    # guiones nuevos (biblia v5.3, chistes modernos) durante 2 días. Ahora solo cuentan los de < 36 h y los de
    # más de 72 h sin usar pasan a descartados/ para no atascar.
    ahora = time.time()
    descartados = os.path.join(os.path.dirname(PENDIENTES), "descartados")
    en_espera = []
    for f in os.listdir(PENDIENTES):
        if not f.endswith(".json"):
            continue
        edad_h = (ahora - _generado_ts(os.path.join(PENDIENTES, f))) / 3600
        if edad_h > 72:
            os.makedirs(descartados, exist_ok=True)
            os.replace(os.path.join(PENDIENTES, f), os.path.join(descartados, f))
            print(f"Archivado en descartados/ por antiguo ({edad_h:.0f} h): {f}")
        elif edad_h < 36:
            en_espera.append(f)
    if len(en_espera) >= MAX_EN_ESPERA:
        print(f"Ya hay {len(en_espera)} guiones en pendientes/ (tope {MAX_EN_ESPERA}): no se pide ninguno ni se gasta cuota.")
        return 0

    guiones = _llamar_gemini(_prompt(n))
    hoy = datetime.date.today().isoformat()

    if guiones is None:
        linea = f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC · Guionista Gemini · no se ha podido pedir guiones (ver log del workflow) · el Creador escribe el suyo como hasta ahora"
        with open(TABLON, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
        print(linea)
        return 0  # no bloquea: es un paso opcional, el Creador sigue sin él

    if not isinstance(guiones, list):
        guiones = [guiones]

    # 23/11/2026 (orden del dueño: «no quiero fallos ni embudos en producción»): en 5 de las 6 últimas pasadas el
    # validador tumbó los 4 guiones (gag de 15-21 palabras, falta bucle_visual, gancho de más de 8 palabras) y la
    # pasada terminaba con 0 guardados: el Creador se quedaba sin guiones para los 5 episodios diarios. Ahora lo
    # rechazado vuelve a Gemini con sus motivos para que lo corrija (hasta 2 rondas) antes de darlo por perdido.
    guardados, rechazados, por_ajustar = [], [], []

    def _guardar(ep, i, ronda, ajustar=False):
        slug = re.sub(r"[^a-z0-9_]+", "_", str(ep.get("slug") or "").lower()).strip("_") or f"ep{i}"
        nombre = f"{hoy}_{slug}.json"
        ep["fuente"] = "gemini"
        ep["generado"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        if ronda:
            ep["corregido_en_ronda"] = ronda
        if ajustar:
            ep["ajustar"] = ["ANTES DE RENDERIZAR recorta estas frases (el resto del guion pasa el validador):"] + [
                f"escena {n + 1} ({ep['escenas'][n].get('h')}), máximo {tope} palabras: «{ep['escenas'][n].get('t')}»"
                for n, tope in _frases_largas(ep)
            ]
        with open(os.path.join(PENDIENTES, nombre), "w", encoding="utf-8") as f:
            json.dump(ep, f, ensure_ascii=False, indent=2)
        guardados.append(nombre)
        _marcar_pregunta(ep, nombre[:-5])   # v7: la pregunta existencial elegida queda marcada como usada
        _actualizar_memoria(ep)            # v7: deudas, rencores, normas y objetos nuevos
        return nombre

    lote = guiones
    for ronda in range(RONDAS_CORRECCION + 1):
        malos = []
        for i, ep in enumerate(lote):
            if not isinstance(ep, dict):
                rechazados.append((f"#{i}", ["no es un objeto JSON"]))
                continue
            if PROMPT_V9:
                ep["_guion_v9"] = True   # lo pone el código (no el modelo): activa las comprobaciones de gancho, hilo y guiño
                if PR.PROTAGONISTA_ACTIVO:
                    ep["_guion_v10"] = True   # 14/12/2026: activa protagonista rotatorio, todos en escena y continuidad
            motivos = _validar(ep)
            if motivos:
                malos.append((ep, motivos))
                continue
            _guardar(ep, i, ronda)
        # 24/11/2026: lo que solo falla por frases largas se arregla frase a frase (ver PATRON_SOLO_LARGO), sin
        # devolver el guion entero ni gastar una ronda de corrección en él.
        largos = [(ep, m) for ep, m in malos if _solo_largo(m)]
        if largos:
            _recortar_frases(largos)
            malos = [(ep, m) for ep, m in malos if not _solo_largo(m)]
            for i, (ep, _) in enumerate(largos):
                motivos = _validar(ep)
                if not motivos:
                    _guardar(ep, i, ronda)
                elif _solo_largo(motivos):
                    por_ajustar.append(_guardar(ep, i, ronda, ajustar=True))
                else:
                    malos.append((ep, motivos))
        corregidos = None
        if malos and ronda < RONDAS_CORRECCION:
            print(f"Ronda de corrección {ronda + 1}: {len(malos)} guiones vuelven a Gemini con sus motivos")
            corregidos = _llamar_gemini(_prompt_correccion(malos))
            if isinstance(corregidos, dict):
                corregidos = [corregidos]
        if not isinstance(corregidos, list) or not corregidos:
            rechazados += [(ep.get("slug", "?"), motivos) for ep, motivos in malos]
            break
        lote = corregidos

    resumen = f"{len(guardados)} guardados, {len(rechazados)} rechazados por el validador"
    if por_ajustar:
        resumen += f" · {len(por_ajustar)} de los guardados llevan «ajustar» (Creador: recorta la frase que indica antes de renderizar)"
    if rechazados:
        detalle = "; ".join(f"{slug}: {', '.join(m)}" for slug, m in rechazados[:3])
        resumen += f" ({detalle})"
    linea = (
        f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC · Guionista Gemini · pedidos {n} "
        f"guiones para El Jambo · {resumen} · pendientes en equipo/guiones_gemini/pendientes/"
    )
    with open(TABLON, "a", encoding="utf-8") as f:
        f.write(linea + "\n")
    print(linea)
    return 0


if __name__ == "__main__":
    sys.exit(main())
