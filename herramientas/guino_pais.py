#!/usr/bin/env python3
"""Guiños a la audiencia latinoamericana en El Jambo que sabe (orden del dueño 11/12/2026). Sin API: todo determinista y mecánico.

REGLAS (las fija el dueño; este módulo solo las aplica, sin relajar nada de lo que ya existía):
  - NO cambia el español de España ni la jerga de los personajes. De vez en cuando se menciona a gente de allí o su país: un saludo,
    un viaje, un primo/amigo/vecino de allí, una anécdota cotidiana, integrado en la trama o el chiste (nunca un anuncio pegado).
  - Frecuencia: ~1 de cada 4 episodios de El Jambo (no «¿Sabías que?» ni promos), como mucho UN guiño por episodio y nunca el mismo país que
    el guiño anterior. Se decide POR CÓDIGO según el número de capítulo (como `cabra_auto`), no por el azar del modelo.
  - Países y pesos: `equipo/audiencia_paises.json` (lo escribe el agente de métricas a partir de Studio) o, si no existe, México 20,7,
    Argentina 10, Chile 6,5 y Colombia 6,4 (YouTube Studio, 28 días, 11/12/2026). El guiño se reparte en proporción a esos pesos.
  - El guion lleva `guino_pais` (código ISO, «MX») cuando lo hay, para medir luego si retiene mejor en ese país.
  - El guiño NO ocupa el titulo_fijo, el remate de Neo, el cierre ni la pregunta final del Jambo («Sin créditos de uso.»).
  - Cero estereotipos ni burla, cero caricatura de acento o jerga ajena, cero política, cero hechos sobre el país (solo personas: «mi primo de
    Monterrey», «un abrazo a los de Medellín»; nada de «en México se come…»).
  - PROHIBIDO (en cualquier episodio, con guiño o sin él) un personaje, voz, gesto, atrezo o frase que pretenda ser o evocar de forma reconocible
    a una persona real (políticos, presidentes, famosos), con nombre o sin él: lista de nombres y rasgos en PATRON_PERSONAS_REALES.
"""
import hashlib
import json
import os
import re
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIENCIA = os.path.join(RAIZ, "equipo", "audiencia_paises.json")
PESOS_DEFECTO = {"MX": 20.7, "AR": 10.0, "CL": 6.5, "CO": 6.4}   # Studio, 28 días (11/12/2026)
FRECUENCIA = 4          # 1 de cada 4 episodios
MAX_GUINOS = 1          # como mucho un guiño por episodio

# código ISO → (nombre para el prompt, patrón de país, gentilicios, ciudades/lugares inequívocos). España no entra: es la audiencia de siempre.
PAISES = {
    "MX": ("México", r"m[eé]xico|mexican[oa]s?|monterrey|guadalajara|ciudad de m[eé]xico|cdmx|tijuana|canc[uú]n|oaxaca|yucat[aá]n"),
    "AR": ("Argentina", r"argentin[oa]s?|buenos aires|bariloche|mar del plata|tucum[aá]n"),
    "CL": ("Chile", r"\bchile\b|chilen[oa]s?|valpara[ií]so|vi[nñ]a del mar|santiago de chile|antofagasta|temuco"),
    "CO": ("Colombia", r"colombia\w*|bogot[aá]|medell[ií]n|barranquilla|cartagena de indias|bucaramanga"),
    "PE": ("Perú", r"per[uú]\b|peruan[oa]s?|cusco|arequipa|trujillo"),
    "VE": ("Venezuela", r"venezuel\w+|caracas|maracaibo|valencia de venezuela|barquisimeto"),
    "EC": ("Ecuador", r"ecuador|ecuatorian[oa]s?|guayaquil|cuenca de ecuador"),
    "UY": ("Uruguay", r"uruguay\w*|montevideo|punta del este"),
    "BO": ("Bolivia", r"bolivia\w*|la paz de bolivia|santa cruz de la sierra|cochabamba"),
    "GT": ("Guatemala", r"guatemal\w+"),
    "CR": ("Costa Rica", r"costa rica\w*|tic[oa]s?\b|san jos[eé] de costa rica"),
    "HN": ("Honduras", r"hondure[nñ]\w+|honduras|tegucigalpa|san pedro sula"),
    "SV": ("El Salvador", r"el salvador|salvadore[nñ]\w+|san salvador"),
    "PY": ("Paraguay", r"paraguay\w*|asunci[oó]n de paraguay|ciudad del este"),
    "NI": ("Nicaragua", r"nicaragua\w*|nicarag[uü]ense|managua"),
    "DO": ("República Dominicana", r"dominican[oa]s?|rep[uú]blica dominicana|santo domingo|punta cana"),
}
NOMBRES_PAIS = {"mexico": "MX", "méxico": "MX", "argentina": "AR", "chile": "CL", "colombia": "CO", "peru": "PE", "perú": "PE", "venezuela": "VE",
                "ecuador": "EC", "uruguay": "UY", "bolivia": "BO", "guatemala": "GT", "costa rica": "CR", "republica dominicana": "DO",
                "república dominicana": "DO", "honduras": "HN", "el salvador": "SV", "paraguay": "PY", "nicaragua": "NI"}
_RE_PAIS = {k: re.compile(r"(?<![a-záéíóúñ])(" + v[1] + r")(?![a-záéíóúñ])", re.I) for k, v in PAISES.items()}

# Nunca, en ninguna forma: caricatura de acento o jerga ajena, tópicos negativos y burla (el español de los personajes no cambia)
PATRON_ESTEREOTIPO = re.compile(
    r"(narco\w*|c[aá]rtel(es)?|sicari\w+|mojad\w+|sudac\w+|panchit\w+|\b(tango|mariachi\w*|sombrero\w*|tequila|mezcal|gaucho\w*|arepa\w*|cumbia|pisco|pi[ñn]ata\w*|wey|g[uü]ey|[oó]rale|[aá]ndale|"
    r"che|boludo\w*|pibe\w*|parce\w*|weón|weon|huev[oó]n|chamo\w*|pana\b|vos sos|vos ten[eé]s|ven[ií] ac[aá])\b)", re.I)
# afirmaciones sobre el país o su gente (hechos, costumbres, generalizaciones): solo se permiten PERSONAS concretas y cotidianas
PATRON_AFIRMACION = re.compile(
    r"(\b(los|las)\s+(mexican|argentin|chilen|colombian|peruan|venezolan|ecuatorian|uruguay|bolivian|guatemalte|costarric|dominican)\w*|"
    r"\ben\s+(m[eé]xico|argentina|chile|colombia|per[uú]|venezuela|ecuador|uruguay|bolivia|guatemala|costa rica)\s+(todos?|todas?|siempre|nunca|se\b|la gente|hay\b|es\b|son\b|cuesta|cobran|comen|beben|llueve|no hay)|"
    r"\b(all[ií]|all[aá])\s+(todos?|siempre|nunca|se\b|la gente|es\b|son\b|cuesta|cobran)|\b(all[aá]|all[ií])\s+en\s+\w+\s+(todos?|siempre|nunca))", re.I)
# personas reales (políticos, presidentes, famosos): ni con nombre ni por rasgo reconocible
PATRON_PERSONAS_REALES = re.compile(
    r"(milei|l[oó]pez obrador|\bamlo\b|sheinbaum|pe[nñ]a nieto|vicente fox|felipe calder[oó]n|salinas de gortari|\bboric\b|pi[nñ]era|bachelet|pinochet|"
    r"salvador allende|gustavo petro|\bpetro\b|\buribe\b|juan manuel santos|iv[aá]n duque|maduro|hugo ch[aá]vez|\bch[aá]vez\b|per[oó]n\b|eva per[oó]n|\bevita per[oó]n|"
    r"kirchner|\bmacri\b|bolsonaro|\blula\b|fidel castro|ra[uú]l castro|bukele|noboa|rafael correa|fujimori|pedro castillo|"
    r"trump|biden|obama|putin|zelensk\w+|pedro s[aá]nchez|feij[oó]o|ayuso|abascal|rajoy|zapatero|francisco franco|el caudillo|\baznar\b|felipe gonz[aá]lez|"
    r"messi|maradona|neymar|cristiano ronaldo|shakira|bad bunny|j balvin|maluma|karol g\b|luis miguel|thal[ií]a|rosal[ií]a|"
    r"cantinflas|chespirito|el chavo|chapul[ií]n colorado|chanfle|don ram[oó]n|\bquico\b|la chilindrina|"
    r"garc[ií]a m[aá]rquez|pablo escobar|el chapo|carlos slim|elon musk|\bmusk\b|bill gates|zuckerberg|bezos|"
    r"banda presidencial|ma[nñ]anera|el peluqu[ií]n|la motosierra)", re.I)


def _norm(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def _h(texto):
    return int(hashlib.sha256(str(texto).encode("utf-8")).hexdigest()[:12], 16)


# ----------------------------------------------------------------------------------------------------------------------------- pesos
def _iso_de(clave):
    k = str(clave or "").strip()
    if k.upper() in PAISES:
        return k.upper()
    return NOMBRES_PAIS.get(k.lower()) or NOMBRES_PAIS.get(_norm(k))


def pesos(ruta=None):
    """{ISO: peso} de `equipo/audiencia_paises.json` si existe y es legible (solo países de la tabla; España y desconocidos se ignoran); si no, los
    por defecto. Tolera {"MX": 20.7}, {"paises": {...}} y listas [{"pais"|"codigo"|"iso": ..., "porcentaje"|"pct"|"peso": ...}]."""
    ruta = ruta or AUDIENCIA
    try:
        with open(ruta, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return dict(PESOS_DEFECTO)
    if isinstance(d, dict):
        for k in ("paises", "países", "pesos", "audiencia"):
            if isinstance(d.get(k), (dict, list)):
                d = d[k]
                break
    pares = []
    if isinstance(d, dict):
        pares = list(d.items())
    elif isinstance(d, list):
        for x in d:
            if isinstance(x, dict):
                pares.append((x.get("iso") or x.get("codigo") or x.get("pais") or x.get("país") or x.get("nombre"),
                              x.get("porcentaje", x.get("pct", x.get("peso", x.get("vistas_pct"))))))
    out = {}
    for k, v in pares:
        iso = _iso_de(k)
        try:
            w = float(str(v).replace(",", ".").replace("%", "")) if not isinstance(v, (int, float)) else float(v)
        except (TypeError, ValueError):
            continue
        if iso and w > 0:
            out[iso] = out.get(iso, 0) + w
    return out or dict(PESOS_DEFECTO)


# ------------------------------------------------------------------------------------------------------- decisión determinista por capítulo
def toca_guino(capitulo):
    """¿Este capítulo lleva guiño? 1 de cada FRECUENCIA, por hash del número de capítulo (no por azar del modelo)."""
    try:
        c = int(capitulo)
    except (TypeError, ValueError):
        return False
    return _h(f"guino-toca:{c}") % FRECUENCIA == 0


def pais_de(capitulo, pais_previo=None, pesos_=None):
    """País del guiño del capítulo (ISO) o None si no toca. Reparte en proporción a los pesos de forma determinista (hash del capítulo) y nunca
    repite `pais_previo` (el país del guiño inmediatamente anterior): si le cae el mismo, pasa al siguiente país por orden de peso."""
    if not toca_guino(capitulo):
        return None
    w = pesos_ or pesos()
    orden = sorted(w, key=lambda k: (-w[k], k))
    if pais_previo and len(orden) > 1:
        orden = [k for k in orden if k != pais_previo] or orden
    total = sum(w[k] for k in orden)
    x = (_h(f"guino-pais:{int(capitulo)}") % 100000) / 100000 * total
    acum = 0.0
    for k in orden:
        acum += w[k]
        if x < acum:
            return k
    return orden[-1]


def _guiones_con_capitulo(raiz=RAIZ):
    """[(capitulo, guino_pais)] de los guiones que hay en pendientes/, revisar/, cola/ y publicados/ (para saber cuál fue el último guiño)."""
    out = []
    carpetas = [os.path.join(raiz, "equipo", "guiones_gemini", "pendientes"), os.path.join(raiz, "equipo", "guiones_gemini", "revisar")]
    rutas = []
    for c in carpetas:
        if os.path.isdir(c):
            rutas += [os.path.join(c, f) for f in os.listdir(c) if f.endswith(".json")]
    for base in ("cola", "publicados"):
        b = os.path.join(raiz, base)
        if os.path.isdir(b):
            rutas += [os.path.join(b, d, "guion.json") for d in os.listdir(b)]
    for r in rutas:
        try:
            with open(r, encoding="utf-8") as f:
                g = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(g, dict) and isinstance(g.get("capitulo"), int) and not isinstance(g.get("capitulo"), bool):
            out.append((g["capitulo"], str(g.get("guino_pais") or "").upper() or None))
    return out


def pais_previo(capitulo, raiz=RAIZ, conocidos=None):
    """País del guiño más reciente de un capítulo anterior (el de mayor número < capitulo con `guino_pais`), o None."""
    previos = [(c, p) for c, p in (conocidos if conocidos is not None else _guiones_con_capitulo(raiz)) if p and c < capitulo]
    return max(previos)[1] if previos else None


def plan(capitulo0, n, raiz=RAIZ, pesos_=None):
    """[(capitulo, ISO|None)] para los n capítulos consecutivos desde capitulo0; encadena el país previo dentro del lote."""
    conocidos = _guiones_con_capitulo(raiz)
    prev = pais_previo(capitulo0, raiz, conocidos)
    out = []
    for c in range(capitulo0, capitulo0 + n):
        p = pais_de(c, prev, pesos_)
        out.append((c, p))
        if p:
            prev = p
    return out


# ------------------------------------------------------------------------------------------------------------------------ comprobaciones
def paises_mencionados(texto):
    t = str(texto or "")
    return {k for k, r in _RE_PAIS.items() if r.search(t)}


def _textos(ep):
    """[(etiqueta, texto)] de todo lo que se oye o se lee en el episodio."""
    out = []
    for i, e in enumerate(ep.get("escenas") or []):
        if isinstance(e, dict):
            out.append((f"escena {i + 1} ({e.get('e')})", str(e.get("t") or e.get("texto") or "")))
    for k in ("titulo_fijo", "moraleja", "titulo_capitulo", "avance_siguiente", "gancho_favorito", "resumen", "chiste_base", "premisa_una_frase"):
        if ep.get(k):
            out.append((k, str(ep[k])))
    pf = ep.get("pregunta_final")
    if isinstance(pf, dict):
        out.append(("pregunta_final", f"{pf.get('texto') or pf.get('jambo') or ''} {pf.get('respuesta_neo') or pf.get('neo') or ''}"))
    return out


def comprobar_personas_reales(ep):
    """Ninguna persona real (políticos, presidentes, famosos) con nombre ni por rasgo reconocible. Vale para TODO episodio v9, con guiño o sin él."""
    m = []
    for etiqueta, t in _textos(ep):
        r = PATRON_PERSONAS_REALES.search(t)
        if r:
            m.append(f"PERSONA REAL: {etiqueta} nombra o evoca a una persona real o a su cargo/rasgo ({r.group(0)!r}): los personajes son siempre inventados o anónimos y cotidianos")
    return m


def comprobar_guino(ep, raiz=RAIZ, pesos_=None, conocidos=None):
    """El guiño (o su ausencia) es el que decide el código para ese capítulo, coincide con `guino_pais` y respeta las reglas del dueño. Solo v9."""
    m = []
    cap = ep.get("capitulo")
    campo = str(ep.get("guino_pais") or "").strip().upper() or None
    esperado = None
    if isinstance(cap, int) and not isinstance(cap, bool):
        previos = conocidos if conocidos is not None else _guiones_con_capitulo(raiz)
        esperado = pais_de(cap, pais_previo(cap, raiz, [(c, p) for c, p in previos if c != cap]), pesos_)
    textos = _textos(ep)
    encontrados = set()
    donde = {}
    for etiqueta, t in textos:
        for k in paises_mencionados(t):
            encontrados.add(k)
            donde.setdefault(k, []).append(etiqueta)
    if campo and campo not in PAISES:
        m.append(f"GUIÑO: guino_pais {campo!r} no es un código de la lista ({', '.join(sorted(PAISES))})")
        return m
    if encontrados and not campo:
        m.append(f"GUIÑO: aparece {', '.join(PAISES[k][0] for k in sorted(encontrados))} sin el campo guino_pais: los guiños de país se declaran (código ISO) o no se hacen")
    if campo:
        if campo not in encontrados:
            m.append(f"GUIÑO: guino_pais es {campo} pero el guion no menciona {PAISES[campo][0]} (persona, ciudad o país) en ninguna réplica")
        otros = sorted(encontrados - {campo})
        if otros:
            m.append(f"GUIÑO: menciona también {', '.join(PAISES[k][0] for k in otros)}: como mucho UN guiño por episodio y de un solo país")
        if esperado is None:
            m.append(f"GUIÑO: este capítulo ({cap}) no lleva guiño de país (1 de cada {FRECUENCIA}, decidido por código): quita guino_pais y la mención")
        elif campo != esperado:
            m.append(f"GUIÑO: a este capítulo ({cap}) le toca el guiño de {PAISES[esperado][0]} ({esperado}), no {PAISES[campo][0]}")
        prohibido = [et for et in donde.get(campo, []) if et.split(" ")[0] in ("titulo_fijo", "pregunta_final") or "(remate)" in et or "(cierre)" in et
                     or et in ("moraleja", "titulo_capitulo")]
        if prohibido:
            m.append(f"GUIÑO: el guiño de país ocupa {', '.join(prohibido)}: no puede estar en el título fijo, el remate de Neo, el cierre ni la pregunta final")
        escenas_pais = [t for et, t in textos if et in donde.get(campo, []) and et.startswith("escena")]
        for t in escenas_pais:
            if PATRON_ESTEREOTIPO.search(t):
                m.append(f"GUIÑO: la réplica del guiño usa jerga ajena, caricatura de acento o un tópico ({PATRON_ESTEREOTIPO.search(t).group(0)!r}): cariñoso y sin estereotipos; los personajes siguen hablando español de España")
            if PATRON_AFIRMACION.search(t):
                m.append(f"GUIÑO: la réplica del guiño afirma algo sobre el país o su gente ({PATRON_AFIRMACION.search(t).group(0)!r}): solo una persona concreta y cotidiana («mi primo de Monterrey»), sin datos ni generalizaciones")
    elif esperado is not None:
        m.append(f"GUIÑO: a este capítulo ({cap}) le toca un guiño de {PAISES[esperado][0]} ({esperado}) y no lo lleva: añade una mención integrada en la trama y el campo guino_pais")
    return m


def comprobar(ep, raiz=RAIZ, pesos_=None, conocidos=None):
    """Personas reales + guiño de país; solo guiones v9."""
    if not (isinstance(ep, dict) and ep.get("_guion_v9") is True):
        return []
    return comprobar_personas_reales(ep) + comprobar_guino(ep, raiz, pesos_, conocidos)


def bloque_prompt(capitulo0, n, raiz=RAIZ):
    """Texto del apartado «guiño de país» del prompt del Guionista: dice, capítulo a capítulo, a quién le toca (decidido por código)."""
    w = pesos()
    filas = []
    for c, p in plan(capitulo0, n, raiz):
        filas.append(f"    - capítulo {c}: " + (f"GUIÑO de {PAISES[p][0]} (\"guino_pais\": \"{p}\")" if p else "SIN guiño (no pongas \"guino_pais\" y no menciones ningún país latinoamericano ni sus ciudades)"))
    pesos_txt = ", ".join(f"{PAISES[k][0]} {w[k]:g} %" for k in sorted(w, key=lambda k: -w[k]))
    return "\n".join(filas), pesos_txt
