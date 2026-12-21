#!/usr/bin/env python3
"""RECORTES de El Jambo que sabe (30/11/2026, orden del dueño: presencia activa en redes 5-7 días ADEMÁS de los capítulos).

Desde el 04/12/2026 (orden del dueño: «que impacte, que tenga retención en el segundo cero») cada recorte es una VERSIÓN EXPRÉS autosuficiente
del episodio (15-25 s por defecto, vertical 9:16) que ACABA EN EL REMATE: gancho (primera frase, con su título fijo en pantalla desde el
fotograma 0) → el golpe del giro → remate de Neo → la enseñanza solo si cabe. Sin plano de la casa, sin pregunta existencial y sin promo;
cierre = tarjeta de marca mínima. Ya no se generan los «Así empieza: …» (principio sin final: 0,24-0,5 veces lo normal y 4,6-7,5 s vistos en
Instagram) ni los tramos sueltos «El golpe»/«La pregunta»/«La respuesta de Neo». Motivo: equipo/manual_humor.md §1 (lo que se comparte dura
6-33 s, tiene UNA idea y acaba en el remate). Uno por episodio. SIN coste de Gemini ni de ElevenLabs: solo ffmpeg (y Whisper local, gratis)
sobre el vídeo final masterizado y los datos de escenas (`eps.json`, `guion.json`) del episodio.

Cómo encaja (cambio mínimo; reutiliza el publicador actual):
  1. `render_recortes.yml` (lo lanza el Controlador, regla R11, o a mano) ejecuta `python3 herramientas/recortes.py generar`:
     elige episodios publicados con su mp4 todavía en la release «render», alinea sus escenas con la voz (Whisper), monta la versión exprés
     (gancho + golpe del giro + remate [+ enseñanza]) cortando en los silencios entre réplicas y uniendo los tramos con fundidos de audio de
     40 ms, añade la tarjeta de marca mínima («By Neogest Lab» + «Episodio completo en el perfil»), masteriza a −14 LUFS /
     pico ≤ −1 dBFS, sube el mp4 a la release «render» y crea `cola/rec<NNN>_<tramo>_<slug>/` con `post.json` (tipo «recorte»,
     `video_externo`, `cuando` ya repartido por el calendario) y `recorte.json` (qué tramo es). Anota el tramo en `equipo/recortes/registro.json`.
  2. A partir de ahí es una pieza más: el ciclo descarga y masteriza (`video_externo`), Calidad la evalúa (≥ 90; con el apartado de recortes
     de `calidad_api.py`) y `publicar_gh.py` la publica en su `cuando` en Instagram, YouTube y Facebook; TikTok la espeja `redes_zernio.py`.
  3. Interruptor: `equipo/control/recortes.json` → `activo` (false = no se genera, no se descarga, no se publica), `tope_dia`, `fecha_fin`...

Aislamiento: un fallo de un recorte nunca frena un capítulo (el ciclo publica primero los capítulos; un recorte que falla no corta la pasada;
YouTube/Facebook respetan sus topes dejando sitio a los capítulos que aún faltan hoy).

Uso:
  python3 herramientas/recortes.py generar [--max N] [--simular]    # lo que hace el workflow
  python3 herramientas/recortes.py muestras <episodio.mp4> <ep_dir> <salida_dir> [--n 2]   # recortes de muestra, sin cola ni release
  python3 herramientas/recortes.py calendario [--dias 3]            # reparto previsto, sin escribir nada
  python3 herramientas/recortes.py rescatar [--aplicar]             # corrige el texto de recortes rechazados solo por texto y los deja para reevaluar
  python3 herramientas/recortes.py estado
"""
import datetime as dt
import difflib
import glob
import json
import os
import re
import sys
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UTC = dt.timezone.utc
try:
    from zoneinfo import ZoneInfo
    MADRID = ZoneInfo("Europe/Madrid")
except Exception:  # pragma: no cover
    MADRID = dt.timezone(dt.timedelta(hours=1))

CONTROL = os.path.join(RAIZ, "equipo", "control", "recortes.json")
ESTADO_JSON = os.path.join(RAIZ, "equipo", "control", "estado.json")
REGISTRO = os.path.join(RAIZ, "equipo", "recortes", "registro.json")
APRENDIZAJE = os.path.join(RAIZ, "equipo", "aprendizaje_semana.md")
PLAN = os.path.join(RAIZ, "equipo", "plan.json")
COLA = os.path.join(RAIZ, "cola")
PUBLICADOS = os.path.join(RAIZ, "publicados")
RELEASE_VIDEO = "render"
REPO = os.environ.get("GITHUB_REPOSITORY", "Deisputnik/neogestlab-redes")
PREFIJO = "rec"                      # los ids de cola/ empiezan por «rec»: nunca contienen «jambo» (el Controlador cuenta así los episodios de Neo, R6)
PROMO_FINAL_S = 3.1                  # el episodio acaba con una promo de 3 s de empresa: el recorte nunca la incluye
EXPRES = "expres"                    # único tipo de recorte que se genera desde el 04/12/2026
PRIORIDAD = (EXPRES,)
HUECO_MIN_S = 0.10                   # silencio mínimo entre réplicas para cortar ahí sin comerse una palabra
FUNDIDO_UNION_S = 0.04               # fundido de audio a cada lado de una unión entre tramos (30-60 ms: sin chasquidos)

CFG_DEFECTO = {
    "activo": True,
    "tope_dia": 5,                       # recortes al día, además de los capítulos
    "fecha_fin": None,                   # AAAA-MM-DD (incluida): pasada esa fecha no se generan más
    "separacion_min": 120,               # entre recortes
    "separacion_capitulo_min": 40,       # entre un recorte y cualquier capítulo (el hueco de un capítulo nunca se comparte)
    "hora_inicio": "09:30",
    "hora_fin": "21:50",
    "horizonte_dias": 2,                 # cuántos días por delante se reparten
    "antelacion_min": 75,                # un recorte nuevo no sale antes de ahora + esto (da tiempo a ciclo y Calidad)
    "min_horas_tras_capitulo": 3,        # no se recorta un episodio hasta que lleva 3 h publicado
    "desde_render": "2026-11-28",        # solo episodios con apertura en frío
    "por_episodio_max": 3,
    "max_por_ejecucion": 6,
    "duracion_total_s": [15.0, 25.0],
    "tarjeta_s": 1.6,                    # cierre de marca mínimo: el recorte acaba en el remate
    "cola_risa_s": 1.3,
    "redes_max_dia": {"youtube": 2, "facebook": 2, "tiktok": 4},   # 0 = esa red no recibe recortes (Instagram siempre)
    "huecos_capitulos": ["08:30", "11:30", "16:30", "19:40", "21:30"],   # horas (Madrid) de episodios (parrilla 10/12/2026: 4 Jambo = montar_episodio.HUECOS + el «¿Sabías que?» de las 11:30); el 13:40 de las promos llega por la parrilla de plan.json
}

# ---------------------------------------------------------------- E/S y configuración


def leer_json(ruta, defecto=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def escribir_json(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write("\n")


def cargar_config(ruta=None, ruta_estado=None):
    """Configuración con valores por defecto; un fichero ausente o roto deja los valores por defecto (activo = true)."""
    cfg = json.loads(json.dumps(CFG_DEFECTO))
    datos = leer_json(ruta or CONTROL, {})
    if isinstance(datos, dict):
        for k, v in datos.items():
            if k.startswith("_"):
                continue
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    # 04/12/2026 (orden del dueño: «publica cortes cuando estemos sin voces»): sin capítulos nuevos que publicar, los recortes rellenan la
    # parrilla con los topes de `sin_voces`. «Sin voces» = semáforo ROJO o 0 aprobadas en reserva (equipo/control/estado.json).
    sv = cfg.get("sin_voces")
    if isinstance(sv, dict) and sin_voces(ruta_estado):
        for k, v in sv.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            elif not k.startswith("_"):
                cfg[k] = v
    return cfg


def sin_voces(ruta=None):
    """True si el Controlador marca ROJO o la reserva aprobada está vacía. Un estado ausente o roto cuenta como «con voces»."""
    e = leer_json(ruta or ESTADO_JSON, {}) or {}
    try:
        return str(e.get("semaforo", "")).upper() == "ROJO" or int((e.get("reserva") or {}).get("aprobadas", 1)) <= 0
    except Exception:
        return False


def fecha(s):
    try:
        t = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=MADRID)
    except Exception:
        return None


REHECHOS_CTL = os.path.join(RAIZ, "equipo", "control", "rehechos.json")


def rehechos_activo():
    """12/12/2026 (orden del dueño): interruptor de los REHECHOS (equipo/control/rehechos.json → activo). Son piezas de tipo «recorte» con la clave
    `rehecho` en su post.json: viajan por el mismo camino (ciclo, Calidad, publicador, TikTok) y con su propio tope, además de los capítulos."""
    d = leer_json(REHECHOS_CTL, {})
    return bool(isinstance(d, dict) and d.get("activo", False))


def publicacion_permitida(cfg=None):
    """El interruptor del dueño: con `activo` false no se genera, no se descarga y no se publica ningún recorte. Con `cfg` explícito manda solo
    ese `activo` (la generación de la versión exprés). Sin `cfg` (descargar, evaluar y publicar piezas ya en cola) también vale que estén
    activos los rehechos, que son recortes con otra fórmula."""
    if cfg is not None:
        return bool(cfg.get("activo", True))
    return bool(cargar_config().get("activo", True)) or rehechos_activo()


def dentro_de_fechas(cfg, ahora):
    """True mientras no haya pasado `fecha_fin` (día incluido, hora de Madrid)."""
    fin = str(cfg.get("fecha_fin") or "").strip()
    if not fin:
        return True
    try:
        return ahora.astimezone(MADRID).date() <= dt.date.fromisoformat(fin)
    except ValueError:
        return True


def es_recorte(post):
    return isinstance(post, dict) and post.get("tipo") == "recorte"


# ---------------------------------------------------------------- alineación de escenas con la voz (pura)

NUMEROS = set("""cero uno una un dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete
dieciocho diecinueve veinte veintiuno veintidos veintitres veinticuatro veinticinco veintiseis veintisiete veintiocho veintinueve treinta
cuarenta cincuenta sesenta setenta ochenta noventa cien ciento doscientos trescientos cuatrocientos quinientos seiscientos
setecientos ochocientos novecientos mil millon millones medio media primero segundo tercero euros""".split())


def norm(texto):
    t = unicodedata.normalize("NFKD", str(texto or "").lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def tokens(texto):
    return re.findall(r"[a-z0-9]+", norm(texto))


def _iguales(a, b):
    if a == b:
        return True
    if a.isdigit() and b in NUMEROS or b.isdigit() and a in NUMEROS:
        return True
    if len(a) >= 4 and len(b) >= 4 and difflib.SequenceMatcher(None, a, b).ratio() >= 0.8:
        return True
    return False


def alinear_escenas(textos, palabras, cobertura_min=0.55):
    """Asigna a cada escena (texto del guion) su tramo de voz [t0, t1] dentro del vídeo.

    textos:   lista de frases del guion, una por escena, en orden.
    palabras: [(palabra, inicio_s, fin_s)] de Whisper con marcas por palabra, en orden.
    Devuelve [{"t0", "t1", "w0", "w1"}] (una por escena) o None si no se puede alinear con garantías (cobertura baja o escena sin voz):
    en ese caso NO se recorta el episodio (nunca se corta a ciegas una palabra a media frase).
    El límite entre dos escenas se pone en el MAYOR silencio entre la última palabra reconocida de una y la primera de la siguiente."""
    W = []
    for w in palabras:
        tk = "".join(tokens(w[0]))
        if tk:
            W.append((tk, float(w[1]), float(w[2])))
    S = [(i, tk) for i, t in enumerate(textos) for tk in tokens(t)]
    if not W or not S or len(textos) == 0:
        return None
    n, m = len(S), len(W)
    GAP, OK, MAL = -1, 3, -2
    pt = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        pt[i][0] = i * GAP
    for j in range(1, m + 1):
        pt[0][j] = j * GAP
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d = pt[i - 1][j - 1] + (OK if _iguales(S[i - 1][1], W[j - 1][0]) else MAL)
            pt[i][j] = max(d, pt[i - 1][j] + GAP, pt[i][j - 1] + GAP)
    i, j = n, m
    emparejadas = {}
    while i > 0 and j > 0:
        igual = _iguales(S[i - 1][1], W[j - 1][0])
        if pt[i][j] == pt[i - 1][j - 1] + (OK if igual else MAL):
            if igual:
                emparejadas.setdefault(S[i - 1][0], []).append(j - 1)
            i, j = i - 1, j - 1
        elif pt[i][j] == pt[i - 1][j] + GAP:
            i -= 1
        else:
            j -= 1
    if any(e not in emparejadas for e in range(len(textos))):
        return None
    if sum(len(v) for v in emparejadas.values()) / float(n) < cobertura_min:
        return None
    primera = [min(emparejadas[e]) for e in range(len(textos))]
    ultima = [max(emparejadas[e]) for e in range(len(textos))]
    for e in range(1, len(textos)):
        if primera[e] <= ultima[e - 1]:
            return None
    ini, fin = [0] * len(textos), [0] * len(textos)
    fin[-1] = ultima[-1]
    for e in range(1, len(textos)):
        k = max(range(ultima[e - 1], primera[e]), key=lambda k: (W[k + 1][1] - W[k][2], -k))
        fin[e - 1], ini[e] = k, k + 1
    return [{"t0": W[ini[e]][1], "t1": W[fin[e]][2], "w0": ini[e], "w1": fin[e]} for e in range(len(textos))]


def escenas_con_tiempos(escenas_eps, alineacion):
    """Une las escenas del eps.json con sus tiempos. Cada escena: idx, e, h, texto, risa, giro, t0, t1."""
    out = []
    for i, (e, a) in enumerate(zip(escenas_eps, alineacion)):
        out.append({"idx": i, "e": str(e.get("e") or ""), "h": str(e.get("h") or ""), "texto": str(e.get("v") or e.get("t") or ""),
                    "risa": bool(e.get("risa") or e.get("risas")), "giro": bool(e.get("giro")), "t0": a["t0"], "t1": a["t1"]})
    return out


# ---------------------------------------------------------------- selección de tramos (pura)


def ventana_tiempos(esc, lo, hi, total_s, cfg):
    """(inicio, fin) del corte en segundos para las escenas lo..hi: dentro del silencio entre réplicas, nunca sobre una palabra,
    con la cola de la risa si la última escena es un golpe con risa, y sin entrar en la promo final de 3 s."""
    a, b = esc[lo], esc[hi]
    if lo == 0:
        ini = max(0.0, a["t0"] - 0.25)
    else:
        hueco = a["t0"] - esc[lo - 1]["t1"]
        ini = a["t0"] - min(0.25, max(0.05, 0.6 * hueco))
    tope = max(b["t1"], total_s - PROMO_FINAL_S - 0.05)
    if hi + 1 < len(esc):
        hueco = esc[hi + 1]["t0"] - b["t1"]
        fin = b["t1"] + min(0.30, max(0.05, 0.6 * hueco))
        if b["risa"]:
            fin = b["t1"] + min(float(cfg.get("cola_risa_s", 1.3)), max(0.1, hueco - 0.2))
    else:
        fin = b["t1"] + (float(cfg.get("cola_risa_s", 1.3)) if b["risa"] else 0.30)
    return round(max(0.0, ini), 2), round(min(fin, tope, total_s - PROMO_FINAL_S), 2)


def ventana_expres(esc, lo, hi, total_s, cfg):
    """(inicio, fin) de un tramo de la versión exprés (escenas lo..hi seguidas) o None si no hay silencio suficiente para cortar limpio.
    Como los tramos se pegan con salto, el corte va MUY pegado a la réplica: entra ≤ 0,08 s antes de la primera palabra (no arrastra el plano
    anterior) y sale ≤ 0,22 s después de la última (cada escena dura su voz + 0,35 s: nunca entra el plano siguiente; tras el gancho viene
    la casa por fuera, que así queda fuera). Con risa, incluye su cola. Nunca toca la réplica vecina ni la promo final."""
    a, b = esc[lo], esc[hi]
    if lo == 0:
        ini = 0.0
    else:
        hueco = a["t0"] - esc[lo - 1]["t1"]
        if hueco < HUECO_MIN_S:
            return None
        ini = a["t0"] - min(0.08, 0.4 * hueco)
    if hi + 1 < len(esc):
        hueco = esc[hi + 1]["t0"] - b["t1"]
        if hueco < HUECO_MIN_S:
            return None
        fin = b["t1"] + min(0.22, 0.5 * hueco)
        if b["risa"]:
            fin = b["t1"] + min(float(cfg.get("cola_risa_s", 1.3)), max(0.5 * hueco, hueco - 0.2))
    else:
        fin = b["t1"] + (float(cfg.get("cola_risa_s", 1.3)) if b["risa"] else 0.22)
    fin = min(fin, total_s - PROMO_FINAL_S)
    if fin < b["t1"]:
        return None
    return round(max(0.0, ini), 2), round(fin, 2)


def segmentos_expres(esc, indices, total_s, cfg):
    """Tramos [(lo, hi, ini, fin)] de las escenas `indices` (ordenadas): las escenas seguidas van en un solo tramo sin corte, salvo el
    gancho (escena 0), que siempre va solo porque detrás lleva el plano de la casa. None si algún corte no cae en silencio."""
    grupos = []
    for i in indices:
        if grupos and i == grupos[-1][1] + 1 and grupos[-1][0] != 0:
            grupos[-1][1] = i
        else:
            grupos.append([i, i])
    out = []
    for lo, hi in grupos:
        v = ventana_expres(esc, lo, hi, total_s, cfg)
        if v is None:
            return None
        out.append((lo, hi, v[0], v[1]))
    return out


def candidatos_golpe(esc, remate):
    """Índices de la escena-golpe de la versión exprés, por preferencia: la marcada `giro: true` (guiones del manual de humor v8); en guiones
    antiguos, los golpes con `risa` (el más cercano al remate primero) y después el resto de golpes, del último al primero."""
    medio = [e for e in esc if 0 < e["idx"] < remate and e["e"] not in ("gancho", "remate", "cierre", "pregunta", "promo")]
    orden = [e["idx"] for e in medio if e.get("giro")]
    orden += [e["idx"] for e in reversed(medio) if e["risa"]]
    orden += [e["idx"] for e in reversed(medio)]
    return list(dict.fromkeys(orden))


def elegir_tramos(esc, total_s, cfg, hechos=None, ocupadas=None, slug=""):
    """La versión exprés del episodio: [] o [un tramo]. Estructura: gancho (escena 0) → golpe del giro → remate de Neo → enseñanza (solo si
    cabe). Duración total (contenido + tarjeta) dentro de `duracion_total_s`: si con la enseñanza se pasa, se quita; si se queda corta, el golpe
    lleva su preparación (hasta 2 escenas antes); si aun así no cabe, se prueba el siguiente golpe candidato.
    No se repite (`hechos`: claves «slug:tramo:escena» ya hechas) y un episodio que ya tiene `por_episodio_max` recortes no da más. `ocupadas`
    se ignora: la versión exprés reutiliza a propósito el gancho y el remate.
    Devuelve [{"tramo", "clave", "ancla", "lo", "hi", "escenas", "segmentos", "ini", "fin", "dur"}]."""
    hechos = set(hechos or ())
    clave = "%s:%s:0" % (slug, EXPRES)
    if clave in hechos or len(hechos) >= int(cfg.get("por_episodio_max", 3)):
        return []
    remates = [e["idx"] for e in esc if e["e"] == "remate"]
    if not esc or esc[0]["e"] != "gancho" or not remates:
        return []
    r = remates[0]
    cierre = r + 1 if r + 1 < len(esc) and esc[r + 1]["e"] == "cierre" else None
    dmin, dmax = (float(x) for x in cfg["duracion_total_s"])
    tarjeta = float(cfg["tarjeta_s"])
    for g in candidatos_golpe(esc, r):
        for con_cierre in ((True, False) if cierre is not None else (False,)):
            for prep in (0, 1, 2):
                if g - prep < 1:
                    break
                indices = [0] + list(range(g - prep, g + 1)) + [r] + ([cierre] if con_cierre else [])
                segs = segmentos_expres(esc, indices, total_s, cfg)
                if segs is None:
                    continue
                dur = round(sum(fin - ini for _, _, ini, fin in segs), 2)
                if dur + tarjeta > dmax:
                    break
                if dur + tarjeta >= dmin:
                    return [{"tramo": EXPRES, "clave": clave, "ancla": g, "lo": 0, "hi": indices[-1], "escenas": indices,
                             "segmentos": [[ini, fin] for _, _, ini, fin in segs], "ini": segs[0][2], "fin": segs[-1][3], "dur": dur}]
    return []


def intercalar(listas):
    """Reparte los tramos de varios episodios en rondas (el 1.º de cada episodio, luego el 2.º...) para no encadenar el mismo episodio."""
    out = []
    for r in range(max((len(l) for l in listas), default=0)):
        for l in listas:
            if r < len(l):
                out.append(l[r])
    return out


# ---------------------------------------------------------------- calendario (puro)


def pesos_franja(texto):
    """{(hora_ini, hora_fin): multiplicador} a partir de «franja_hora = noche(18-23): N=9, 1.42 vistas/h (1.76× la media)» de
    equipo/aprendizaje_semana.md. Sin datos: ligera preferencia por la noche (18-23), que es donde mejor rinde la cuenta."""
    pesos = {}
    for m in re.finditer(r"franja_hora\s*=\s*\S*?\((\d+)-(\d+)\):[^\n]*?\(([\d.]+)\s*[×x]", texto or ""):
        a, b, mult = int(m.group(1)), int(m.group(2)), float(m.group(3))
        if b >= a:
            pesos[(a, b)] = max(0.2, min(mult, 3.0))
    return pesos or {(18, 23): 1.3}


def _peso(hora_decimal, pesos):
    for (a, b), w in pesos.items():
        if a <= hora_decimal < b + 1:
            return w
    return 1.0


def _minutos(hhmm):
    h, m = str(hhmm).split(":")
    return int(h) * 60 + int(m)


def huecos_del_dia(dia, capitulos, existentes, cfg, pesos=None, paso_min=5):
    """Horas de recorte para un día (hora de Madrid): hasta `tope_dia` en total contando `existentes`, cada una a ≥ `separacion_min` de
    otro recorte y a ≥ `separacion_capitulo_min` de cualquier capítulo (nunca comparte la hora de un capítulo). Voraz por peso de franja
    y, a igualdad, por distancia al capítulo más cercano. Devuelve solo los NUEVOS, ordenados por hora.
    dia: datetime.date · capitulos/existentes: datetimes con zona."""
    pesos = pesos or pesos_franja("")
    sep, sepc = int(cfg["separacion_min"]), int(cfg["separacion_capitulo_min"])
    mc = sorted(c.astimezone(MADRID).hour * 60 + c.astimezone(MADRID).minute for c in capitulos if c.astimezone(MADRID).date() == dia)
    me = sorted(e.astimezone(MADRID).hour * 60 + e.astimezone(MADRID).minute for e in existentes if e.astimezone(MADRID).date() == dia)
    libres = max(0, int(cfg["tope_dia"]) - len(me))
    nuevos = []
    for _ in range(libres):
        mejor = None
        for t in range(_minutos(cfg["hora_inicio"]), _minutos(cfg["hora_fin"]) + 1, paso_min):
            if any(abs(t - x) < sepc for x in mc) or any(abs(t - x) < sep for x in me + nuevos):
                continue
            dist = min([abs(t - x) for x in mc] or [600])
            puntos = (_peso(t / 60.0, pesos), min(dist, 120), -t)
            if mejor is None or puntos > mejor[0]:
                mejor = (puntos, t)
        if mejor is None:
            break
        nuevos.append(mejor[1])
    return [dt.datetime(dia.year, dia.month, dia.day, tzinfo=MADRID) + dt.timedelta(minutes=t) for t in sorted(nuevos)]


def parrilla_capitulos(dia, cfg):
    """Horas de capítulo de un día sin episodios montados todavía: las de `huecos_capitulos` (las que usa montar_episodio.py) y las de la
    parrilla de equipo/plan.json (donde el relevo adelanta capítulos aprobados). Con las dos, un recorte nunca cae en un hueco de capítulo."""
    horas = list(cfg.get("huecos_capitulos") or [])
    par = (leer_json(PLAN, {}) or {}).get("parrilla_diaria") or {}
    horas += [h.get("hora") for h in par.get("huecos", []) or [] if isinstance(h, dict)]
    out = []
    for h in horas:
        try:
            hh, mm = str(h).split(":")
            out.append(dt.datetime(dia.year, dia.month, dia.day, int(hh), int(mm), tzinfo=MADRID))
        except Exception:
            continue
    return out


def capitulos_conocidos(dia, reales, cfg):
    """Capítulos de un día: los reales (publicados ese día y en cola) y, si son menos de 4, también los huecos habituales que falten
    (un hueco habitual a < 30 min de un capítulo real ya está cubierto por él)."""
    reales_dia = [c for c in reales if c.astimezone(MADRID).date() == dia]
    if len(reales_dia) >= 4:
        return reales_dia
    extra = [h for h in parrilla_capitulos(dia, cfg) if all(abs((h - c).total_seconds()) >= 30 * 60 for c in reales_dia)]
    return reales_dia + extra


def calendario(ahora, cfg, capitulos_reales, recortes_existentes, pesos=None, dias=None):
    """Huecos libres para recortes nuevos desde `ahora` hasta `horizonte_dias` (o `dias`) sin pasar de `fecha_fin`.
    Devuelve [(datetime, indice_en_el_dia, n_huecos_del_dia)] ordenados. Un hueco anterior a ahora + antelacion_min no se ofrece."""
    dias = int(dias if dias is not None else cfg.get("horizonte_dias", 2))
    minimo = ahora + dt.timedelta(minutes=int(cfg["antelacion_min"]))
    fin = str(cfg.get("fecha_fin") or "").strip()
    limite = dt.date.fromisoformat(fin) if fin else None
    hoy = ahora.astimezone(MADRID).date()
    out = []
    for d in range(dias + 1):
        dia = hoy + dt.timedelta(days=d)
        if limite and dia > limite:
            break
        todos = huecos_del_dia(dia, capitulos_conocidos(dia, capitulos_reales, cfg), recortes_existentes, cfg, pesos)
        for k, h in enumerate(todos):
            if h >= minimo:
                out.append((h, k, len(todos)))
    return out


def repartir(n, m):
    """m posiciones repartidas de forma uniforme entre n huecos (0..n-1), p. ej. repartir(5, 2) = [1, 3]."""
    m = max(0, min(m, n))
    return sorted({min(n - 1, int((i + 0.5) * n / m)) for i in range(m)}) if m else []


def redes_del_hueco(k, n, cfg, ya_asignadas=None):
    """Redes de un recorte además de Instagram: YouTube, Facebook y TikTok se reparten entre los huecos del día para no saturar.
    k: posición del hueco en el día (0..n-1) · ya_asignadas: {'youtube': n, ...} ya usadas ese día · devuelve {'youtube': bool, 'facebook': bool, 'tiktok': bool}."""
    ya = ya_asignadas or {}
    maxd = cfg.get("redes_max_dia", {})
    res = {}
    for orden, red in enumerate(("youtube", "facebook", "tiktok")):
        tope = max(0, int(maxd.get(red, 0)) - int(ya.get(red, 0)))
        pos = repartir(n, tope)
        pos = [(p + orden) % max(n, 1) for p in pos]   # cada red arranca en un hueco distinto
        res[red] = k in pos
    return res


# ---------------------------------------------------------------- topes por red en tiempo de publicación (puros)


def hay_cupo_recorte(publicadas_hoy, tope_canal, capitulos_pendientes_hoy):
    """Un recorte solo sale en YouTube/Facebook si tras él siguen cabiendo los capítulos que aún faltan hoy en ese canal."""
    return int(publicadas_hoy) + int(capitulos_pendientes_hoy) < int(tope_canal)


def recortes_tiktok_hoy(enviados, ahora):
    """Cuántos recortes se han mandado a TikTok hoy (según equipo/zernio/estado.json → enviados {nombre: {enviado: ISO}})."""
    hoy = ahora.astimezone(MADRID).date()
    n = 0
    for nombre, v in (enviados or {}).items():
        t = fecha((v or {}).get("enviado"))
        if str(nombre).startswith(PREFIJO) and t and t.astimezone(MADRID).date() == hoy:
            n += 1
    return n


def capitulos_pendientes_hoy(ahora):
    """Capítulos (tipo reel) de cola/ con hora de salida todavía por llegar hoy (Madrid)."""
    hoy = ahora.astimezone(MADRID).date()
    n = 0
    for f in glob.glob(os.path.join(COLA, "*", "post.json")):
        p = leer_json(f, {})
        t = fecha((p or {}).get("cuando"))
        if isinstance(p, dict) and p.get("tipo", "reel") == "reel" and t and t > ahora and t.astimezone(MADRID).date() == hoy:
            n += 1
    return n


# ---------------------------------------------------------------- textos (puros)

CIERRE_TEXTO = "Todo un mundo de apps, hecho para ti"
VETADAS = re.compile(r"moraleja|comenta\s+[«\"“]?\w+[»\"”]?\s+y\s+te\s+env", re.I)


def _frase(t):
    t = re.sub(r"\s+", " ", str(t or "")).strip()
    return t[:1].upper() + t[1:].lower() if t.isupper() else (t[:1].upper() + t[1:] if t else t)


def _sin_punto(t):
    return str(t or "").strip().rstrip(".!¡ ")


EMOJI = re.compile("[\U0001F000-\U0001FFFF\u2190-\u21FF\u2300-\u23FF\u2460-\u27BF\u2900-\u2BFF\uFE00-\uFE0F\u200D\u20E3]")
SUFIJO_SHORTS = " #Shorts"
# palabras que no pueden quedar al final de un título cortado (frase a medias)
COLGANTES = set("""a al ante bajo con contra de del desde e en entre hacia hasta la las lo los el o para por pero que se según sin sobre tras un una
unos unas y u ni mi tu su sus mis tus como cuando donde si no más mas muy te me nos le les""".split())


def quitar_emoji(t):
    return re.sub(r"\s+", " ", EMOJI.sub("", str(t or ""))).strip()


def _recortar_palabras(t, maximo):
    """Corta en límite de palabra (nunca a media palabra) y no deja conectores colgando («…de la»)."""
    t = str(t).strip()
    if len(t) > maximo:
        t = t[:maximo + 1]
        t = t[:t.rindex(" ")] if " " in t else t[:maximo]
    palabras = t.rstrip(" ,.;:-·«»\"¿¡").split()
    while len(palabras) > 1 and palabras[-1].lower().strip(",.;:") in COLGANTES:
        palabras.pop()
    return " ".join(palabras).rstrip(" ,.;:-·«»\"¿¡")


def acortar_titulo(t, maximo=45):
    """Título de YouTube determinista: sin emoji, sin «#Shorts», sin punto final (ni dentro de las comillas), comillas equilibradas, ≤ maximo
    caracteres (len de Python, sin el sufijo), corte limpio en palabra y sin frase a medias."""
    t = quitar_emoji(re.sub(r"\s*#shorts\s*$", "", str(t or ""), flags=re.I))
    t = re.sub(r"[.!¡ ]*([»\"”])?[.!¡ ]*$", lambda m: m.group(1) or "", t)   # «…nubes.» -> «…nubes»
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > maximo:
        t = _recortar_palabras(t, maximo)
        if t.startswith("«") and "»" not in t:
            t = t[1:]
    elif t.startswith("«") and "»" not in t:
        t = t[1:]
    return t.strip()


def titulo_valido(yt, maximo=45):
    """(ok, motivo) de un título de YouTube de recorte ya compuesto («frase #Shorts»)."""
    yt = str(yt or "")
    if not yt.endswith(SUFIJO_SHORTS):
        return False, "no termina en « #Shorts»"
    base = yt[:-len(SUFIJO_SHORTS)]
    if EMOJI.search(yt):
        return False, "lleva emoji"
    if not base.strip() or base != base.strip() or "#" in base:
        return False, "título vacío o con # extra"
    if len(base) > maximo:
        return False, "%d caracteres (máx. %d antes de #Shorts)" % (len(base), maximo)
    if re.search(r"\b(IA|app|Neogest|moraleja)\b", base, re.I):
        return False, "palabra no permitida (IA, app, Neogest, moraleja)"
    if base.count("«") != base.count("»"):
        return False, "comillas sin cerrar"
    if base.rstrip("»\"”").split()[-1].lower().strip(",.;:") in COLGANTES:
        return False, "frase a medias"
    return True, ""


def titulo_youtube(tramo, info, maximo=45):
    """≤ 45 caracteres (len de Python) + « #Shorts» (biblia §11.1); SIN emoji; sin «IA», «app», «Neogest» ni «Moraleja». La versión exprés se
    titula con el título fijo del episodio (la idea única de la pieza). Siempre devuelve un título válido: el primer candidato que cabe y,
    si ninguno, el último acortado en limpio."""
    tf = _sin_punto(_frase(info.get("titulo_fijo") or ""))
    sin_cuando = re.sub(r"(?i)^cuando\s+", "", tf)
    sin_cuando = sin_cuando[:1].upper() + sin_cuando[1:]
    for c in [tf, sin_cuando, "El lío de hoy en casa de Rosa"]:
        c = acortar_titulo(c, maximo + 999) if c else ""
        if c and len(c) <= maximo and titulo_valido(c + SUFIJO_SHORTS, maximo)[0]:
            return c + SUFIJO_SHORTS
    return acortar_titulo("El lío de hoy en casa de Rosa", maximo) + SUFIJO_SHORTS


def hook_en_pantalla(tramo, info):
    """Texto grande añadido encima del vídeo. La versión exprés no lleva: abre con la escena del gancho, que ya trae el título fijo del
    episodio en pantalla desde el fotograma 0 (el render repite el primer fotograma con el título ya entero: sin fundido de entrada)."""
    return ""


def lineas_post(texto):
    """Separa el texto de Instagram de un capítulo en sus partes: {'l2', 'hashtags', 'cierre', 'aviso', 'musica'} (las que existan)."""
    d = {}
    for l in str(texto or "").split("\n"):
        s = l.strip()
        if not s:
            continue
        if s.startswith("Mándaselo"):
            d["l2"] = s
        elif s.startswith("#"):
            d["hashtags"] = s
        elif s.lower().startswith(("todo un mundo de apps", "pide tu prueba gratuita")):
            # 22/12/2026 (orden del dueño): nada de «solicita»; un cierre antiguo se convierte al nuevo
            s = re.sub(r"(?i)pide tu prueba gratuita(: sin tarjeta, sin datos bancarios y sin compromiso)?", CIERRE_TEXTO, s)
            d["cierre"] = re.sub(r"https?://\S*/solicitar\?(?:app=[\w-]+&)?", "https://neogestlab.com/?", s)
        elif s.lower().startswith("humor negro de ficción"):
            d["aviso"] = s
        elif s.startswith("Música:"):
            d["musica"] = s
    return d


def textos_recorte(tramo, info, post_base):
    """Texto de cada red para la versión exprés, en español de España, a partir del post del capítulo (cierre, avisos y música idénticos) y
    de los datos reales del episodio: nada inventado. La pieza se vale sola: 1.ª línea = el título fijo; 2.ª = «Mándaselo a …» del ámbito
    del episodio (la que puso herramientas/montar_episodio.py); 3.ª = pregunta de «esto eres tú». «Episodio completo en el perfil» queda al
    final de la 3.ª línea (lo sigue exigiendo Calidad), ya no como reclamo. Devuelve {'texto', 'youtube', 'facebook', 'comentario_fijado'}."""
    tf = _sin_punto(_frase(info.get("titulo_fijo") or ""))
    partes = lineas_post((post_base or {}).get("texto"))
    l1 = tf
    l2 = partes.get("l2", "Mándaselo a quien lo necesite.")
    pregunta = "¿Quién es así en tu casa? Contesta con un nombre."
    l3 = "%s %s." % (pregunta, EP_COMPLETO)
    lineas = [l1, l2, l3, partes.get("hashtags", "#humornegro #serieeljambo"), partes.get("cierre", CIERRE_TEXTO)]
    if partes.get("aviso"):
        lineas.append(partes["aviso"])
    if partes.get("musica"):
        lineas += ["", partes["musica"]]
    base_yt = (post_base or {}).get("youtube") or {}
    base_fb = (post_base or {}).get("facebook") or {}
    desc_base = str(base_yt.get("descripcion") or "")
    desc = "%s\nVersión exprés del episodio. Episodio completo en el canal.\n%s" % (tf, desc_base)
    if "By Neogest Lab" not in desc:
        desc += "\nBy Neogest Lab"
    fb_l2 = [x for x in str(base_fb.get("texto") or "").split("\n") if x.startswith("Compártelo")]
    fb = "\n".join([l1, fb_l2[0] if fb_l2 else "Compártelo con quien lo necesite 😂", l3])
    return {
        "texto": "\n".join(lineas),
        "youtube": {"titulo": titulo_youtube(tramo, info), "descripcion": desc, "etiquetas": list(base_yt.get("etiquetas") or ["humornegro"])},
        "facebook": {"texto": fb, "comentario": base_fb.get("comentario") or "%s" % CIERRE_TEXTO},
        "comentario_fijado": "%s Episodio completo en el perfil de @neogestlab" % pregunta,
    }


AVISO_TEXTO = "Humor negro de ficción; los personajes son inventados. Voz y personajes generados por IA"
HASHTAGS_RELLENO = ["#humornegro", "#serieeljambo", "#eljambo", "#humor"]
EP_COMPLETO = "Episodio completo en el perfil"


def corregir_post(post):
    """Autocorrección DETERMINISTA del post de un recorte (antes de validar y de crear la pieza). Devuelve (post_nuevo, [cambios]).
    Arregla lo que Calidad suele rechazar y se puede arreglar sin inventar nada: título de YouTube (sin emoji, ≤ 45 + « #Shorts», corte limpio),
    hashtags (3-5, sin repetidos), cierre «Todo un mundo de apps, hecho para ti», aviso de ficción/IA, «Episodio completo en el perfil» (texto de Instagram,
    Facebook y descripción de YouTube) y firma «By Neogest Lab». Lo que no se pueda arreglar (moraleja, primera línea larga...) lo caza
    `problemas_texto`, y entonces la pieza se descarta."""
    p = json.loads(json.dumps(post))
    cambios = []
    yt = p["youtube"] if isinstance(p.get("youtube"), dict) else {}
    if yt.get("titulo"):
        nuevo = acortar_titulo(yt["titulo"]) + SUFIJO_SHORTS
        if nuevo != yt["titulo"]:
            cambios.append("título de YouTube: %r -> %r" % (yt["titulo"], nuevo))
            yt["titulo"] = nuevo
    lineas = [l.rstrip() for l in str(p.get("texto") or "").split("\n")]
    # hashtags: una sola línea con 3-5 únicos
    idx = [i for i, l in enumerate(lineas) if l.strip().startswith("#")]
    tags = []
    for i in idx:
        for t in re.findall(r"#\w+", lineas[i]):
            if t.lower() not in [x.lower() for x in tags]:
                tags.append(t)
    ajustados = tags[:5]
    for r in HASHTAGS_RELLENO:
        if len(ajustados) >= 3:
            break
        if r.lower() not in [x.lower() for x in ajustados]:
            ajustados.append(r)
    if ajustados != tags or len(idx) > 1:
        linea = " ".join(ajustados)
        if idx:
            lineas[idx[0]] = linea
            for i in reversed(idx[1:]):
                del lineas[i]
        else:
            lineas.append(linea)
        cambios.append("hashtags: %s" % linea)
    texto = "\n".join(lineas)
    if EP_COMPLETO not in texto and len(lineas) >= 1 and lineas[0].strip():
        fijas = [i for i, l in enumerate(lineas) if l.strip().startswith("#")]
        pos = fijas[0] if fijas else len(lineas)          # justo antes de los hashtags: nunca como reclamo de la 2.ª línea
        lineas.insert(pos, EP_COMPLETO + ".")
        cambios.append("añadido «%s»" % EP_COMPLETO)
        texto = "\n".join(lineas)
    if CIERRE_TEXTO.lower() not in texto.lower():
        pos = max([i for i, l in enumerate(lineas) if l.strip().startswith("#")] or [len(lineas) - 1]) + 1
        lineas.insert(pos, CIERRE_TEXTO)
        cambios.append("añadido el cierre fijo")
        texto = "\n".join(lineas)
    if "humor negro de ficción" not in texto.lower():
        pos = max([i for i, l in enumerate(lineas) if CIERRE_TEXTO.lower() in l.lower()] or [len(lineas) - 1]) + 1
        lineas.insert(pos, AVISO_TEXTO)
        cambios.append("añadido el aviso de ficción/IA")
        texto = "\n".join(lineas)
    if texto != str(p.get("texto") or ""):
        p["texto"] = texto
    fb = p.get("facebook")
    if isinstance(fb, dict) and fb.get("texto") and not fb.get("omitir") and EP_COMPLETO not in fb["texto"]:
        fb["texto"] = fb["texto"].rstrip() + "\n" + EP_COMPLETO + "."
        cambios.append("Facebook: añadido «%s»" % EP_COMPLETO)
    if yt.get("descripcion") and not yt.get("omitir") and "By Neogest Lab" not in yt["descripcion"]:
        yt["descripcion"] = yt["descripcion"].rstrip() + "\nBy Neogest Lab"
        cambios.append("YouTube: añadida la firma «By Neogest Lab»")
    return p, cambios


def problemas_texto(post):
    """Revisión determinista del post de un recorte antes de crear la pieza (lista de problemas; vacía = bien).
    Misma vara que Calidad (BLOQUE_RECORTE de calidad_api.py, punto 6 y 7)."""
    p = []
    t = str(post.get("texto") or "")
    yt_d = post.get("youtube") or {}
    fb_d = post.get("facebook") or {}
    if any("\\n" in str(x or "") for x in (t, yt_d.get("descripcion"), fb_d.get("texto"))):   # 05/12/2026: rec557 salió con «\n» literales y sin enlace
        p.append("lleva «\\n» literales (saltos de línea mal escapados)")
    if VETADAS.search(t + json.dumps(yt_d, ensure_ascii=False) + json.dumps(fb_d, ensure_ascii=False)):
        p.append("lleva «moraleja» o un cierre de embudo prohibido")
    if EP_COMPLETO not in t:
        p.append("falta «Episodio completo en el perfil»")
    if CIERRE_TEXTO.lower() not in t.lower():
        p.append("falta el cierre «Todo un mundo de apps, hecho para ti»")
    if "humor negro de ficción" not in t.lower():
        p.append("falta el aviso de ficción/IA")
    if post.get("musica") and "Música:" not in t:
        p.append("falta la atribución «Música: …»")
    tags = re.findall(r"#\w+", t)
    if not 3 <= len(tags) <= 5 or len({x.lower() for x in tags}) != len(tags):
        p.append("hashtags fuera de 3-5 o repetidos (%d)" % len(tags))
    yt = yt_d.get("titulo", "")
    ok, motivo = titulo_valido(yt)
    if not ok:
        p.append("título de YouTube no válido: %s [%r]" % (motivo, yt))
    if len(t.split("\n")[0]) > 140:
        p.append("primera línea demasiado larga")
    if fb_d and not fb_d.get("omitir") and EP_COMPLETO not in str(fb_d.get("texto") or ""):
        p.append("Facebook: falta «Episodio completo en el perfil»")
    if yt_d and not yt_d.get("omitir") and "By Neogest Lab" not in str(yt_d.get("descripcion") or ""):
        p.append("YouTube: falta «By Neogest Lab» en la descripción")
    return p


# ---------------------------------------------------------------- registro de lo hecho


def cargar_registro():
    r = leer_json(REGISTRO, {})
    return r if isinstance(r, dict) and isinstance(r.get("hechos"), dict) else {"hechos": {}}


def hechos_y_ocupadas(registro, slug):
    """(claves hechas, índices de escena ya usados) de un episodio. Se mira el registro y también cola/ y publicados/ por si se perdió."""
    claves, ocupadas = set(), set()
    for clave, v in registro.get("hechos", {}).items():
        if clave.split(":")[0] == slug:
            claves.add(clave)
            ocupadas.update(range(int(v.get("lo", 0)), int(v.get("hi", -1)) + 1))
    for base in (COLA, PUBLICADOS):
        for f in glob.glob(os.path.join(base, "*", "recorte.json")):
            r = leer_json(f, {})
            if isinstance(r, dict) and r.get("episodio") == slug and r.get("clave"):
                claves.add(r["clave"])
                ocupadas.update(range(int(r.get("lo", 0)), int(r.get("hi", -1)) + 1))
    return claves, ocupadas


MOTIVO_SIN_EXPRES = "sin versión exprés posible (ya hecha, tope por episodio o no cabe en la duración)"


def agotado_vigente(entrada):
    """¿Sigue descartado un episodio de `registro.agotados`? Los marcados «sin más tramos que sacar» son de antes de la versión exprés
    (04/12/2026): se vuelven a mirar una vez (si no dan versión exprés quedan marcados con el motivo nuevo y ya no se reintentan)."""
    return bool(entrada) and not str((entrada or {}).get("motivo") or "").startswith("sin más tramos")


def id_recorte(slug, tramo, lo):
    """rec541_expres7_termostato_invierno (el número es la escena del golpe): sin «jambo» (el Controlador cuenta así los episodios de Neo) y ordenable."""
    m = re.match(r"(\d+)_(.*)", slug)
    num, resto = (m.group(1), m.group(2)) if m else ("0", slug)
    resto = re.sub(r"^jambo_", "", resto)
    return ("%s%s_%s%d_%s" % (PREFIJO, num, tramo, lo, resto))[:60]


# ---------------------------------------------------------------- piezas de recorte en cola (para el Controlador y el calendario)


def recortes_en_cola():
    """[(id, post, cuando)] de recortes en cola/ (aprobados o no)."""
    out = []
    for f in sorted(glob.glob(os.path.join(COLA, "*", "post.json"))):
        p = leer_json(f, {})
        if es_recorte(p):
            out.append((os.path.basename(os.path.dirname(f)), p, fecha(p.get("cuando"))))
    return out


def toca_generar(ahora, cfg=None, en_cola=None):
    """Regla R11 del Controlador: ¿lanzar render_recortes.yml? Sí si el interruptor está activo, no se ha pasado `fecha_fin` y quedan en cola
    menos recortes futuros no rechazados que un día de `tope_dia` (así siempre hay colchón de ≥ 1 día). Devuelve (bool, motivo)."""
    cfg = cfg or cargar_config()
    if not publicacion_permitida(cfg):
        return False, "interruptor apagado (equipo/control/recortes.json → activo: false)"
    if not dentro_de_fechas(cfg, ahora):
        return False, "pasada la fecha_fin (%s)" % cfg.get("fecha_fin")
    en_cola = recortes_en_cola() if en_cola is None else en_cola
    futuros = 0
    for pid, p, t in en_cola:
        cal = leer_json(os.path.join(COLA, pid, "calidad.json"), {}) or {}
        rechazado = cal.get("aprobado") is False and not cal.get("caducado")
        if t and t > ahora and not rechazado:
            futuros += 1
    objetivo = int(cfg["tope_dia"]) * int(cfg["horizonte_dias"])
    if futuros >= max(1, objetivo - int(cfg["tope_dia"]) + 1):
        return False, "ya hay %d recortes en cola (objetivo %d)" % (futuros, objetivo)
    return True, "%d recortes en cola de un objetivo de %d" % (futuros, objetivo)


# ---------------------------------------------------------------- rescate de piezas rechazadas solo por texto

PIDE_VIDEO = re.compile(r"elegir un tramo|renderizar|re-?render|rehacer|volver a (?:hacer|cortar)|plano fijo|ritmo roto|recortar los tiempos", re.I)
FALLO_TEXTO = re.compile(r"t[ií]tulo|emoji|hashtag|cierre|aviso|m[uú]sica|texto del post|caracteres", re.I)


def rescatable(post, cal, ahora, cfg=None):
    """(bool, motivo): ¿se puede rescatar esta pieza de recorte corrigiendo solo su post.json y dejando que Calidad la reevalúe?
    Sí si: es un recorte rechazado (nota < 90, sin visto bueno del dueño), su rechazo es de texto (no pide tocar el vídeo), su `cuando` sigue en
    el futuro y el texto actual tiene algo que corregir según `corregir_post`/`problemas_texto`."""
    if not es_recorte(post):
        return False, "no es un recorte"
    if not cal or cal.get("aprobado") is not False or int(cal.get("nota") or 0) >= 90 or cal.get("aprobado_por") == "dueño":
        return False, "no está rechazada por Calidad"
    t = fecha(post.get("cuando"))
    if not t or t <= ahora:
        return False, "su `cuando` ya pasó (el controlador la reprograma o la caduca)"
    pistas = " ".join(str(x) for x in (cal.get("motivos") or [])) + " " + str(cal.get("como_arreglarlo") or "")
    arreglo = re.sub(r"(?i)\bno (?:hace falta|es necesario|hay que|necesita)[^.;]*", "", str(cal.get("como_arreglarlo") or ""))   # «no hace falta re-renderizar» no pide vídeo
    if PIDE_VIDEO.search(arreglo) or not FALLO_TEXTO.search(pistas):
        return False, "el rechazo toca el vídeo (hay que re-renderizar), no solo el texto"
    nuevo, cambios = corregir_post(post)
    if not cambios:
        return False, "el texto ya cumple: el rechazo no es de texto"
    if problemas_texto(nuevo):
        return False, "sigue con problemas sin arreglo automático: " + "; ".join(problemas_texto(nuevo))
    return True, "; ".join(cambios)


def rescatar(aplicar=False, ahora=None):
    """Recorre cola/rec*: corrige el post.json de las rescatables y borra su calidad.json (así `piezas_pendientes` de calidad_api.py y la regla R2
    del Controlador la ven «sin nota» y se reevalúa). No toca `cuando`, el vídeo ni los topes (no crea ni mueve ninguna pieza)."""
    ahora = ahora or dt.datetime.now(UTC)
    hechos = []
    for pid, post, _ in recortes_en_cola():
        ruta = os.path.join(COLA, pid)
        cal = leer_json(os.path.join(ruta, "calidad.json"), {}) or {}
        ok, motivo = rescatable(post, cal, ahora)
        print("%s: %s · %s" % (pid, "RESCATAR" if ok else "no", motivo))
        if ok and aplicar:
            nuevo, cambios = corregir_post(post)
            nuevo["_nota_creador"] = ((nuevo.get("_nota_creador") or "") + "\n" if nuevo.get("_nota_creador") else "") + \
                "%s Rescate de texto (recortes.py rescatar), calidad previa %s/100: %s" % (ahora.strftime("%Y-%m-%dT%H:%M:%SZ"), cal.get("nota"), "; ".join(cambios))
            escribir_json(os.path.join(ruta, "post.json"), nuevo)
            os.remove(os.path.join(ruta, "calidad.json"))
            hechos.append(pid)
    return hechos


def main(argv):
    cmd = argv[0] if argv else "estado"
    if cmd == "estado":
        cfg = cargar_config()
        ahora = dt.datetime.now(UTC)
        print(json.dumps(cfg, ensure_ascii=False, indent=1))
        print("toca generar:", toca_generar(ahora, cfg))
        print("en cola:", [(i, p.get("cuando")) for i, p, _ in recortes_en_cola()])
        return 0
    if cmd == "rescatar":
        rescatar(aplicar="--aplicar" in argv)
        return 0
    # el resto de órdenes necesitan ffmpeg/Whisper: viven en recortes_video.py
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import recortes_video
    return recortes_video.main(argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
