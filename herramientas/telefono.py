#!/usr/bin/env python3
"""LLAMADAS POR TELÉFONO (orden del dueño 30/12/2026: «parece que está loco, habla solo. Ponle un teléfono, o que se oiga una voz»).

Campos de una escena del guion:
  "telefono": true            quien habla (h) tiene el móvil en la oreja mientras dice su frase (también vale el nombre de otro de «p»);
  "responde": "frase corta"   lo que contesta la persona del otro lado: se OYE con efecto de teléfono, con subtítulo y ondas en el móvil;
  "responde_voz": "mujer" | "hombre" | "novia"   (por defecto «mujer»).

La voz del otro lado es de Google (Gemini TTS, plan gratuito), del catálogo en castellano de España, distinta de las del reparto. Si no se
puede generar, el capítulo sale igual sin la respuesta (la frase de quien llama y su móvil se mantienen).
"""
import json, os, re, shutil, subprocess, sys, tarfile, time, urllib.parse, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import invitados as INV

CARPETA = "telefono"   # cola/<id>/telefono/ (ignorada por git); en el artefacto «listos» viaja dentro de voces/
VOCES = ("mujer", "hombre", "novia")
MAX_RESPUESTAS, MAX_PALABRAS = 3, 9
MAX_INTENTOS = 2
# Voces preconstruidas de Google que NO usa nadie del reparto; van detrás de las del catálogo «es-ES» (ver candidatas()).
RESERVA = {"mujer": ["Kore", "Aoede"], "hombre": ["Charon", "Iapetus"], "novia": ["Leda", "Autonoe"]}
GENERO = {"mujer": "female", "hombre": "male", "novia": "female"}
# Efecto telefónico: banda estrecha (300-3400 Hz), compresión y algo de ganancia. Se sigue entendiendo (lo comprueba el control de audio).
FILTRO = "highpass=f=320,highpass=f=320,lowpass=f=3300,lowpass=f=3300,acompressor=threshold=-20dB:ratio=4:attack=5:release=80,volume=2.2,alimiter=limit=0.92"

# Frases que por sí solas son una llamada en directo (sin «telefono» marcado = rechazo) y frases que solo lo sugieren (aviso).
SEGURAS = re.compile(r"(¿\s*d[ií]game\b|¿\s*diga\b|qui[eé]n\s+llama\s*\?|\b(te|le|os)\s+estoy\s+llamando\b|¿\s*me\s+oyes\b|\bno\s+(me\s+)?cuelgues?\b|"
                     r"^\W*¿\s*mam[aá]\s*\?|\bte\s+cuelgo\b|\bal\s+aparato\b|\b(estoy|sigo|est[aá])\s+al\s+tel[eé]fono\b)", re.I)
DUDOSAS = re.compile(r"(\bte\s+llamo\b|\bal\s+tel[eé]fono\b|¿\s*me\s+escuchas\b|\bse\s+corta\b|\bcuelgo\b)", re.I)


def marcado(e):
    return bool(e.get("telefono"))


def _sin_marca(escenas, patron):
    return [i for i, e in enumerate(escenas or []) if isinstance(e, dict) and e.get("h") != "neo" and patron.search(str(e.get("v") or e.get("t") or "")) and not marcado(e)]


def validar(escenas):
    """Motivos de rechazo (lista vacía = bien)."""
    m = [f"escena {i}: por el texto es una llamada («{escenas[i].get('v') or escenas[i].get('t')}») y no lleva «telefono»: true (se vería hablando solo)"
         for i in _sin_marca(escenas, SEGURAS)]
    n = 0
    for i, e in enumerate(escenas or []):
        if not isinstance(e, dict):
            continue
        t = e.get("telefono")
        if t not in (None, False, True) and t not in (e.get("p") or []):
            m.append(f"escena {i}: «telefono» debe ser true o un personaje de «p»")
        r = e.get("responde")
        if r in (None, ""):
            continue
        n += 1
        if not marcado(e):
            m.append(f"escena {i}: «responde» sin «telefono»: true")
        if not isinstance(r, str) or len(r.split()) > MAX_PALABRAS:
            m.append(f"escena {i}: «responde» es una frase de {MAX_PALABRAS} palabras como mucho")
        if e.get("responde_voz", "mujer") not in VOCES:
            m.append(f"escena {i}: «responde_voz» debe ser uno de {', '.join(VOCES)}")
    if n > MAX_RESPUESTAS:
        m.append(f"{n} respuestas por teléfono (máximo {MAX_RESPUESTAS})")
    return m


def avisos(escenas):
    return [f"escena {i}: «{escenas[i].get('v') or escenas[i].get('t')}» parece una llamada y no lleva «telefono»" for i in _sin_marca(escenas, DUDOSAS)
            if i not in set(_sin_marca(escenas, SEGURAS))]


def respuestas(ep):
    """[(índice de escena, texto, voz)] de las respuestas del otro lado."""
    return [(i, str(e["responde"]).strip(), e.get("responde_voz") if e.get("responde_voz") in VOCES else "mujer")
            for i, e in enumerate(ep.get("escenas") or []) if isinstance(e, dict) and marcado(e) and str(e.get("responde") or "").strip()]


# ------------------------------------------------------------------------------------------------ voces
def _catalogo(genero, clave, abrir=urllib.request.urlopen):
    """Ids de voces «es-ES» del catálogo de Google. Cualquier fallo = [] (quedan las de reserva)."""
    try:
        q = urllib.parse.urlencode({"language_code": "es-ES", "gender": genero, "page_size": 50})
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/voices?{q}", headers={"x-goog-api-key": clave})
        with abrir(req, timeout=30) as r:
            d = json.load(r)
        ids = [str(v.get("id") or v.get("voice_id") or v.get("name") or "").split("/")[-1] for v in d.get("voices") or []]
        return sorted(i for i in ids if i.lower().startswith("es-es-"))
    except Exception:
        return []


def candidatas(voz, catalogo=None):
    """Voces a probar para «mujer», «hombre» o «novia», nunca una del reparto. La novia toma otra distinta de la de «mujer»."""
    try:
        reparto = set((json.load(open(os.path.join(AQUI, "..", "equipo", "voz_gemini.json"), encoding="utf-8")).get("voces") or {}).values())
    except Exception:
        reparto = set()
    if catalogo is None:
        import gemini_claves as GC
        claves = GC.leer_claves()
        catalogo = _catalogo(GENERO[voz], claves[-1][1]) if claves else []
    libres = [v for v in catalogo if v not in reparto]
    libres = libres[1:3] if voz == "novia" else libres[:1]
    return libres + RESERVA[voz]


def filtrar(origen, destino):
    subprocess.run([os.environ.get("FFMPEG", "ffmpeg"), "-v", "error", "-y", "-i", origen, "-af", FILTRO, "-ar", "24000", "-ac", "1", "-b:a", "96k", destino], check=True)


def leer_audio(carpeta, n3):
    """{índice de escena: entrada} de las respuestas listas en `carpeta` (telefono.json + mp3). Cualquier fallo = {}."""
    try:
        d = json.load(open(os.path.join(carpeta, "telefono.json"), encoding="utf-8"))
        return {int(k.split("_")[1]): v for k, v in d.get("replicas", {}).items()
                if k.startswith(n3 + "_") and os.path.isfile(os.path.join(carpeta, v["archivo"]))}
    except Exception:
        return {}


def copiar(n, destino):
    d = f"cola/{n}/{CARPETA}"
    if os.path.isdir(d):
        os.makedirs(destino, exist_ok=True)
        for f in os.listdir(d):
            if f == "telefono.json" or f.startswith("tel_"):
                shutil.copy(f"{d}/{f}", f"{destino}/{f}")


def generar(n, ep, correr=INV._voces_gemini, filtro=filtrar):
    """Deja en cola/<n>/telefono/ las respuestas con efecto de teléfono. True si están todas."""
    import gemini_claves as GC
    resp = respuestas(ep)
    if not resp:
        return False
    n3, d = n[:3], f"cola/{n}/{CARPETA}"
    os.makedirs(d, exist_ok=True)
    if {i for i, _, _ in resp} <= set(leer_audio(d, n3)):
        return True
    try:
        estado = json.load(open(f"{d}/telefono.json", encoding="utf-8"))
    except Exception:
        estado = {}
    if estado.get("intentos", 0) >= MAX_INTENTOS or not GC.leer_claves():
        return False
    estado = {"intentos": estado.get("intentos", 0) + 1, "replicas": {}}
    INV._guardar_json(f"{d}/telefono.json", estado)
    out = f"/tmp/telefono/{n}"; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    por_indice = {i: (t, v) for i, t, v in resp}
    solo = json.loads(json.dumps(ep)); solo["slug"] = n
    for i, e in enumerate(solo["escenas"]):
        if i in por_indice:
            e["v"], e["h"] = por_indice[i][0], f"telefono_{por_indice[i][1]}"
            e.pop("voz_tts", None)
        else:
            e.pop("v", None)
    try:
        modelos = json.load(open("equipo/voces_gemini/pedido.json", encoding="utf-8")).get("modelos")
    except Exception:
        modelos = None
    voces = {f"telefono_{v}": candidatas(v) for v in {v for _, _, v in resp}}
    INV._guardar_json(f"{out}/pedido.json", {"modelos": modelos, "episodios": [solo], "voces": voces,
                                             "estricto": list(voces) if estado["intentos"] > 1 else []})
    copia = f"{out}/gasto.json"
    if os.path.exists(GC.GASTO):
        shutil.copy(GC.GASTO, copia)
    env = dict(os.environ)
    if any(h != 1 for h, _ in GC.leer_claves()):   # la cuota de la clave 1 se reserva para las voces del reparto
        env.pop("GEMINI_API_KEY", None)
    env["GEMINI_GASTO_FILE"] = copia
    try:
        correr(f"{out}/pedido.json", out, env)
    finally:
        if os.path.exists(copia):
            INV._apuntar_gasto(copia, GC.GASTO)
    man = json.load(open(f"{out}/{n3}_voces.json", encoding="utf-8"))
    malas = {x["replica"] for x in json.load(open(f"{out}/informe.json", encoding="utf-8")).get("repetir") or []}
    for i in por_indice:
        k = f"{n3}_{i}"
        if k not in man or k in malas or not os.path.isfile(f"{out}/{man[k]['archivo']}"):
            continue
        nombre = f"tel_{k}.mp3"
        filtro(f"{out}/{man[k]['archivo']}", f"{d}/{nombre}")
        estado["replicas"][k] = {**man[k], "archivo": nombre}
    INV._guardar_json(f"{d}/telefono.json", estado)
    return set(por_indice) <= set(leer_audio(d, n3))


def preparar_voces(ids, leer_ep, hash_guion, gh, tiempo_max=420):
    """Para el job `voces`: respuestas de teléfono de cada episodio pendiente, con caché en la release «voces». Nunca lanza."""
    t0 = time.time()
    for n in ids:
        try:
            ep = leer_ep(n)
            if not respuestas(ep):
                continue
            d = f"cola/{n}/{CARPETA}"
            nombre = f"voces_{n}_telefono_{hash_guion(n)}.tgz"
            if not os.path.isdir(d):
                tmp = f"/tmp/tel_{n}"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
                if not gh("release", "download", "voces", "-p", nombre, "-D", tmp).returncode and os.path.exists(f"{tmp}/{nombre}"):
                    os.makedirs(d)
                    with tarfile.open(f"{tmp}/{nombre}") as t:
                        t.extractall(d, filter="data") if sys.version_info >= (3, 12) else t.extractall(d)
            if {i for i, _, _ in respuestas(ep)} <= set(leer_audio(d, n[:3])) or time.time() - t0 > tiempo_max:
                continue
            try:
                ok = generar(n, ep)
                print(f"telefono: {n}: voz del otro lado {'lista' if ok else 'incompleta (saldrá sin esa respuesta)'}", flush=True)
            finally:
                if os.path.isfile(f"{d}/telefono.json"):
                    ruta = f"/tmp/{nombre}"
                    with tarfile.open(ruta, "w:gz") as t:
                        for f in os.listdir(d):
                            t.add(f"{d}/{f}", arcname=f)
                    gh("release", "upload", "voces", ruta, "--clobber")
        except Exception as e:
            print(f"telefono: {n}: {type(e).__name__}: {e} (saldrá sin la respuesta)", flush=True)
