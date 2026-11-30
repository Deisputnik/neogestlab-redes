#!/usr/bin/env python3
"""Varias claves de Gemini (1-10) para multiplicar la cuota diaria gratuita (30/11/2026, orden del dueño).

Secretos de Actions: GEMINI_API_KEY, GEMINI_API_KEY_2, ..., GEMINI_API_KEY_10. Las que no existan llegan vacías y se ignoran sin error.
Cada clave es de otro proyecto de Google y tiene su propia cuota (10 peticiones/día por modelo x 2 modelos = 20 de voz).

REGLAS (repo público):
- Una clave NUNCA se imprime ni se guarda. Se identifica por su número de hueco (1 = GEMINI_API_KEY, 2 = GEMINI_API_KEY_2, ...) y, para detectar
  que el dueño cambió la clave de un hueco, por una huella de 6 caracteres hex (sha256 truncado a 24 bits: no se puede revertir a la clave).
- Las VOCES no cambian con la clave: este módulo solo decide qué clave usar, nunca qué modelo ni qué voz.

Contador equipo/control/gemini_gasto.json (día de Pacífico, el de la cuota). Formato nuevo, compatible con el antiguo:
  {"fecha": "2026-11-30", "peticiones": <suma>, "agotado": <ninguna clave puede dar más hoy>, "agotado_en": "...",
   "claves": {"1": {"peticiones": 20, "agotada": true, "agotada_en": "...", "huella": "ab12cd"}, "2": {...}}}
El formato antiguo (sin «claves») se lee como el hueco 1. `agotada`, `invalida` y `sin_voz` valen solo para el día en curso.
"""
import datetime, hashlib, json, os, re

MAX_CLAVES = 10
NOMBRES = ["GEMINI_API_KEY"] + [f"GEMINI_API_KEY_{i}" for i in range(2, MAX_CLAVES + 1)]
CUOTA_DIA = 20   # 10 peticiones/día por modelo x 2 modelos (plan gratuito), por clave
GASTO = os.environ.get("GEMINI_GASTO_FILE", "equipo/control/gemini_gasto.json")


# ---------------------------------------------------------------------------------------------------- claves
def leer_claves(env=None):
    """[(hueco, clave)] de las claves presentes, en orden de hueco. Vacías, en blanco y repetidas (misma clave en dos huecos = mismo proyecto,
    misma cuota) se ignoran."""
    env = os.environ if env is None else env
    out, vistas = [], set()
    for hueco, nombre in enumerate(NOMBRES, 1):
        v = (env.get(nombre) or "").strip()
        if v and v not in vistas:
            vistas.add(v); out.append((hueco, v))
    return out


def huella(clave):
    return hashlib.sha256(("neogest-gemini:" + clave).encode()).hexdigest()[:6]


def redactar(texto, presentes=None):
    """Quita cualquier clave (las presentes y todo lo que parezca una clave de Google) de un texto antes de imprimirlo o guardarlo."""
    t = str(texto)
    for _, c in (presentes if presentes is not None else leer_claves()):
        t = t.replace(c, "***")
    t = re.sub(r"AIza[0-9A-Za-z_\-]{20,}", "***", t)
    return re.sub(r"(key|access_token|token)=[^&\s\"']+", r"\1=***", t)


# ---------------------------------------------------------------------------------------------------- día de cuota
def _ahora(ahora=None):
    return ahora or datetime.datetime.now(datetime.timezone.utc)


def dia_cuota(ahora=None):
    """La cuota diaria de Gemini se reinicia a medianoche de Pacífico (09:00 de Madrid)."""
    ahora = _ahora(ahora)
    try:
        from zoneinfo import ZoneInfo
        return ahora.astimezone(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d")
    except Exception:
        return (ahora - datetime.timedelta(hours=8)).strftime("%Y-%m-%d")


def reinicio_cuota(ahora=None):
    """Próxima medianoche de Pacífico (= 09:00 Madrid = 08:00 UTC en invierno, 07:00 UTC en verano), en UTC."""
    ahora = _ahora(ahora)
    try:
        from zoneinfo import ZoneInfo
        pac = ahora.astimezone(ZoneInfo("America/Los_Angeles"))
        sig = (pac + datetime.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        return sig.astimezone(datetime.timezone.utc)
    except Exception:
        h = ahora - datetime.timedelta(hours=8)
        return (h + datetime.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0) + datetime.timedelta(hours=8)


# ---------------------------------------------------------------------------------------------------- estado
def _entrada(e=None):
    e = e if isinstance(e, dict) else {}
    try:
        n = max(0, int(e.get("peticiones") or 0))
    except (TypeError, ValueError):
        n = 0
    out = {"peticiones": n, "agotada": bool(e.get("agotada")), "huella": str(e["huella"]) if e.get("huella") else None}
    if e.get("agotada_en"):
        out["agotada_en"] = str(e["agotada_en"])
    if e.get("invalida"):
        out["invalida"] = True
    if isinstance(e.get("sin_voz"), list) and e["sin_voz"]:
        out["sin_voz"] = sorted({str(x) for x in e["sin_voz"]})
    return out


def cargar(ruta=None, presentes=None, ahora=None):
    """Estado de HOY normalizado: {"fecha", "claves": {"1": entrada}, "agotado_en", "nuevas": [huecos]}.
    - Formato antiguo (sin «claves»): sus peticiones/agotado son las del hueco 1.
    - Otro día: se reinician peticiones, agotada, invalida y sin_voz (la huella se conserva).
    - Clave cambiada en un hueco (otra huella): ese hueco empieza de cero y consta como «nueva». Un hueco que no estaba en el fichero también.
    «nuevas» es transitorio (no se guarda): lo usa episodios_pendientes para no esperar a reintentar cuando el dueño añade o cambia una clave."""
    ruta = ruta or GASTO
    presentes = leer_claves() if presentes is None else presentes
    hoy = dia_cuota(ahora)
    try:
        d = json.load(open(ruta, encoding="utf-8"))
        d = d if isinstance(d, dict) else {}
    except Exception:
        d = {}
    mismo_dia = d.get("fecha") == hoy
    if isinstance(d.get("claves"), dict):
        previas = {str(k): _entrada(v) for k, v in d["claves"].items()}
    elif mismo_dia and ("peticiones" in d or "agotado" in d):
        previas = {"1": _entrada({"peticiones": d.get("peticiones"), "agotada": d.get("agotado"), "agotada_en": d.get("agotado_en")})}
    else:
        previas = {}
    claves = {}
    for k, e in previas.items():
        if not mismo_dia:
            e = {"peticiones": 0, "agotada": False, "huella": e.get("huella")}
        claves[k] = e
    nuevas = []
    for hueco, clave in presentes:
        k, h = str(hueco), huella(clave)
        e = claves.get(k)
        if e is None:
            claves[k] = {"peticiones": 0, "agotada": False, "huella": h}; nuevas.append(hueco)
        elif e.get("huella") and e["huella"] != h:
            claves[k] = {"peticiones": 0, "agotada": False, "huella": h}; nuevas.append(hueco)
        elif not e.get("huella"):
            e["huella"] = h   # formato antiguo: se adopta la huella sin considerarla nueva
    return {"fecha": hoy, "claves": claves, "agotado_en": d.get("agotado_en") if mismo_dia else None, "nuevas": nuevas}


def _util(e, voz=None):
    return not (e.get("agotada") or e.get("invalida") or e.get("peticiones", 0) >= CUOTA_DIA or (voz and voz in (e.get("sin_voz") or [])))


def disponibles(estado, presentes, voz=None):
    """Huecos presentes que pueden dar al menos una petición hoy (y, si se indica, tienen esa voz)."""
    return [h for h, _ in presentes if _util(estado["claves"].get(str(h), {}), voz)]


def hay_cuota(estado, presentes):
    return bool(disponibles(estado, presentes))


def todas_invalidas(estado, presentes):
    return bool(presentes) and all(estado["claves"].get(str(h), {}).get("invalida") for h, _ in presentes)


def peticiones_libres(estado, presentes):
    return sum(max(0, CUOTA_DIA - estado["claves"][str(h)]["peticiones"]) for h in disponibles(estado, presentes))


def registrar(estado, hueco, peticiones=0, agotada=False, invalida=False, sin_voz=None, ahora=None):
    e = estado["claves"].setdefault(str(hueco), {"peticiones": 0, "agotada": False, "huella": None})
    e["peticiones"] = e.get("peticiones", 0) + max(0, int(peticiones))
    if agotada and not e.get("agotada"):
        e["agotada"] = True; e["agotada_en"] = _ahora(ahora).isoformat(timespec="seconds")
    if invalida:
        e["invalida"] = True
    if sin_voz:
        e["sin_voz"] = sorted(set(e.get("sin_voz") or []) | {str(sin_voz)})
    return e


def compat(estado, presentes, ahora=None):
    """Campos del formato antiguo, calculados: `peticiones` (suma de claves) y `agotado` (ninguna clave puede dar más hoy)."""
    total = sum(e.get("peticiones", 0) for e in estado["claves"].values())
    agotado = not hay_cuota(estado, presentes)
    return {"fecha": estado["fecha"], "peticiones": total, "agotado": agotado}


def guardar(estado, presentes, ruta=None, ahora=None):
    """Escribe el contador (formato nuevo + campos antiguos). Nunca lleva claves: solo huecos y huellas."""
    ruta = ruta or GASTO
    out = compat(estado, presentes, ahora)
    if out["agotado"] and presentes:
        out["agotado_en"] = estado.get("agotado_en") or _ahora(ahora).isoformat(timespec="seconds")
    out["claves"] = {k: {x: y for x, y in e.items() if y not in (None, False, [])} | {"peticiones": e.get("peticiones", 0)}
                     for k, e in sorted(estado["claves"].items(), key=lambda kv: int(kv[0]))}
    os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    return out


def sincronizar(ruta=None, presentes=None, ahora=None):
    """Anota en el fichero las claves presentes (huellas) para que una clave recién añadida deje de constar como «nueva»."""
    presentes = leer_claves() if presentes is None else presentes
    estado = cargar(ruta, presentes, ahora)
    if presentes:
        guardar(estado, presentes, ruta, ahora)
    return estado


# ---------------------------------------------------------------------------------------------------- errores
def clasificar_error(codigo, msg=""):
    """Qué significa una respuesta de error de la API de Gemini para la rotación de claves:
    'cuota_dia' · 'cuota_minuto' (429) · 'invalida' (clave rechazada: 401/403/400 API key not valid) · 'voz' (esa clave no ve la voz pedida:
    NO se cambia de voz, se prueba otra clave) · 'temporal' (5xx) · 'otro' (no se arregla cambiando de clave)."""
    msg = str(msg or "")
    if codigo in (500, 502, 503, 504):
        return "temporal"
    if codigo == 429:
        return "cuota_minuto" if re.search(r"per ?minute", msg, re.I) else "cuota_dia"
    es_clave = bool(re.search(r"api[ _]?key (not valid|invalid|expired)|API_KEY_INVALID|key (has )?expired|leaked|api key.*(disabled|suspended)", msg, re.I))
    es_voz = bool(re.search(r"voice", msg, re.I)) and not es_clave
    if codigo == 401 or es_clave:
        return "invalida"
    if codigo == 403:
        return "voz" if es_voz else "invalida"
    if codigo in (400, 404) and es_voz:
        return "voz"
    return "otro"


# ---------------------------------------------------------------------------------------------------- rotación
class Pool:
    """Reparto de peticiones entre claves para un proceso (seguro entre hilos). Parte del contador de hoy y escribe el resultado al terminar.
    Orden: primero la clave 1, luego la 2... (se agota una antes de gastar la siguiente). `modelos` = los modelos de TTS: un hueco solo queda
    agotado cuando todos sus modelos dan 429."""
    def __init__(self, modelos, presentes=None, ruta=None, ahora=None):
        import threading
        self.presentes = leer_claves() if presentes is None else presentes
        self.claves = dict(self.presentes)
        self.modelos = list(modelos)
        self.ruta = ruta or GASTO
        self.ahora = ahora
        self.lock = threading.Lock()
        self.estado = cargar(self.ruta, self.presentes, ahora)
        self.sin_cuota_modelo = set()   # (hueco, modelo)
        self.usadas = {}                # hueco -> peticiones gastadas en este proceso

    def hay_claves(self):
        return bool(self.presentes)

    def primera(self):
        """Clave para tareas que no gastan cuota de voz (diseñar voces): la primera no inválida."""
        with self.lock:
            for h, c in self.presentes:
                if not self.estado["claves"].get(str(h), {}).get("invalida"):
                    return h, c
        return (self.presentes[0] if self.presentes else (None, None))

    def siguiente(self, voz, modelo, probadas=()):
        """(hueco, clave) de la próxima clave que puede pedir esta voz con este modelo, o None."""
        with self.lock:
            for h, c in self.presentes:
                if h in probadas or (h, modelo) in self.sin_cuota_modelo:
                    continue
                if _util(self.estado["claves"].get(str(h), {}), voz):
                    return h, c
        return None

    def gastar(self, hueco):
        with self.lock:
            registrar(self.estado, hueco, peticiones=1, ahora=self.ahora)
            self.usadas[hueco] = self.usadas.get(hueco, 0) + 1

    def cuota_agotada(self, hueco, modelo):
        with self.lock:
            self.sin_cuota_modelo.add((hueco, modelo))
            if all((hueco, m) in self.sin_cuota_modelo for m in self.modelos):
                registrar(self.estado, hueco, agotada=True, ahora=self.ahora)

    def invalida(self, hueco):
        with self.lock:
            registrar(self.estado, hueco, invalida=True, ahora=self.ahora)

    def voz_no_disponible(self, hueco, voz):
        with self.lock:
            registrar(self.estado, hueco, sin_voz=voz, ahora=self.ahora)

    def resumen(self):
        """Para plan.json (sin claves): qué huecos se usaron y cuáles quedaron agotados o inválidos."""
        with self.lock:
            e = self.estado["claves"]
            return {"usadas": {str(h): n for h, n in sorted(self.usadas.items())},
                    "agotadas": [h for h, _ in self.presentes if e.get(str(h), {}).get("agotada")],
                    "invalidas": [h for h, _ in self.presentes if e.get(str(h), {}).get("invalida")],
                    "sin_voz": {str(h): e[str(h)]["sin_voz"] for h, _ in self.presentes if e.get(str(h), {}).get("sin_voz")},
                    "presentes": [h for h, _ in self.presentes]}

    def guardar(self):
        with self.lock:
            if self.presentes:
                return guardar(self.estado, self.presentes, self.ruta, self.ahora)


class Rotor:
    """Rotación simple en memoria para llamadas de TEXTO (Guionista, noticias...): sin contador ni fichero (la cuota de texto es otra que la de voz).
    Un hueco con 429 queda descartado para ese modelo durante el proceso; uno rechazado (clave inválida), para todo el proceso."""
    def __init__(self, presentes=None):
        import threading
        self.presentes = leer_claves() if presentes is None else presentes
        self.lock = threading.Lock()
        self.sin_cuota = set()   # (hueco, modelo)
        self.malas = set()       # huecos inválidos

    def hay_claves(self):
        return bool(self.presentes)

    def siguiente(self, modelo, probadas=()):
        with self.lock:
            for h, c in self.presentes:
                if h not in probadas and h not in self.malas and (h, modelo) not in self.sin_cuota:
                    return h, c
        return None

    def cuota_agotada(self, hueco, modelo):
        with self.lock:
            self.sin_cuota.add((hueco, modelo))

    def invalida(self, hueco):
        with self.lock:
            self.malas.add(hueco)


if __name__ == "__main__":   # diagnóstico sin claves: qué huecos hay y cómo van hoy
    pr = leer_claves(); st = cargar(None, pr)
    print(json.dumps({"claves_presentes": [h for h, _ in pr], "disponibles": disponibles(st, pr), "nuevas": st["nuevas"],
                      "peticiones_libres": peticiones_libres(st, pr), "fecha": st["fecha"]}))
