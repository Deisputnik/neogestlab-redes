"""Genera los spec.json de Neogest Studio para episodios de El Jambo que sabe (reparto Rosa/Felipe/Sindy/
Concha Quetón/Neo). v5.1 (20/11/2026 noche, orden del dueño tras ver el piloto v1):
  - [DEROGADO el 27/11/2026 noche: ahora hay apertura en frío; la casa va tras la primera escena, sin texto, y no se repite al cierre]
    Bucle "Cosas de Casa": apertura y cierre usaban el MISMO objeto de escena. Se usa en TODOS los episodios,
    no varía por hora/noche ni depende de "flow" (eso se reserva para b-roll real dentro del episodio si
    algún día hace falta). Mientras no haya un vídeo real de fachada de barrio, usa el set vectorial "casa".
  - Etiqueta de nombre y apellido: la dibuja engine.js en espacio de pantalla, fuera del zoom de cámara
    (antes se recortaba en los primeros planos; corregido 20/11 noche).
  - Más expresividad de voz: modulación de velocidad/tono por emoción de la escena (EXPR_MOD), sobre la
    base de cada personaje (VOZ).
  - Risas de sitcom: marca "risas: true" en una escena de gag para añadir el sfx "risas" al final de la
    réplica (biblioteca ya incluida en Neogest Studio, src/studio/library.js).
v5.2 (21/11/2026 madrugada, orden del dueño):
  - [DEROGADO 27/11/2026: ya no hay créditos ni bucle de cierre, biblia §6] Créditos finales: tras el bucle de cierre, una escena "REPARTO" con el nombre y apellido de cada
    personaje que ha salido en el episodio (por si la etiqueta al entrar pasa desapercibida).
  - Ropa de ir por casa para Rosa/Felipe/Sindy (sin corbata ni traje de oficina), acorde al set "salón"
    — ver src/studio/characters.js en el app de Neogest Studio.
  - Lenguaje más paleto y vulgar en los diálogos (biblia y guionista_gemini.py actualizados a la vez).
Uso (29/11/2026: en GitHub Actions, sin Base44; lo llama render/orquestar_episodios.mjs desde render_episodios.yml):
  pip install edge-tts; python3 herramientas/estudio/gen_episodios.py cola/<id>/eps.json /tmp/jb
  node render/estudio/scripts/render.mjs /tmp/jb/<n>.json /tmp/jb/<n>.mp4 --final   (--final = Neo con ElevenLabs; hace falta ELEVENLABS_API_KEY)
eps.json: [{"slug","set","hora","moraleja","escenas":[{"e":gancho|gag|remate|cierre,"h":personaje,"v":voz,
"t":texto,"p":[personajes],"a":{personaje:accion},"emo":emoción de la voz (ver EMO_VOZ),"plano":auto|medio|primerplano|general (opcional),"set":otra estancia para esa escena y las siguientes (opcional),"sello","risas"}], "merch":[personajes con camiseta de marca] (opcional), "musica":{...} (opcional)}]
Humor negro real (biblia v5, guionista_gemini.py): tono frío, nunca sobre pobreza/enfermedad/muerte reales;
los personajes se llaman por su nombre entre ellos (registro de barrio con réplica inteligente).
"""
import json, asyncio, random, sys, re, os, shutil, subprocess
try:
    import edge_tts
except ImportError:   # con voces ya hechas (VOCES_PREFAB) no hace falta edge-tts
    edge_tts = None
# Voces ya generadas fuera (Gemini TTS, herramientas/voces_gemini.py): VOCES_PREFAB=<n>_voces.json con, por escena
# "<n>_<i>": {"archivo", "duration", "words"}; los mp3 se dejan en la carpeta de salida con ese nombre de archivo.
# Neo con ElevenLabs Johnny (orden del dueño 28/11/2026, DIRECTIVA §6 punto 2): cambio de golpe y para siempre, nunca a medias.
# Render con `node scripts/render.mjs <spec> <mp4> --final` (genera la voz con el secreto de la app y controla el saldo).
# NEO_VOZ=gemini solo como respaldo si ElevenLabs no tiene saldo (se anota en post.json y en el tablón); por defecto, ElevenLabs.
NEO_VOICE_ID = "HMCmDsbKeaSZp5LMOYKR"   # Johnny (desde el 28/11/2026 SOLO Neo; el narrador de promos es Martin Osborne en gen_promos.py ELEVEN["narr"])
NEO_ELEVEN = os.environ.get("NEO_VOZ", "elevenlabs") == "elevenlabs"; ELEVEN_CHARS = 0
PREFAB = json.load(open(os.environ["VOCES_PREFAB"], encoding="utf-8")) if os.environ.get("VOCES_PREFAB") else {}
# 04/12/2026 (orden del dueño: «pasamos todo a Eleven durante un mes»): REPARTO_VOZ=eleven -> TODO el reparto (no solo Neo) con ElevenLabs, voces de
# equipo/voz_gemini.json -> eleven_principal (herramientas/reparto_eleven.py). El capítulo va entero con un solo reparto: nunca se mezcla con VOCES_PREFAB.
REPARTO_ELEVEN = os.environ.get("REPARTO_VOZ") == "eleven"
if REPARTO_ELEVEN:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    import reparto_eleven as RE
    RE_CFG = RE.config()
EPS = json.load(open(sys.argv[1])); OUT = sys.argv[2]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from trama_nene import nivel_de as ASPECTO_NENE   # 23/12/2026: aspecto del Nene según el capítulo (por defecto 0)
import decorados_reales as DR   # 25/12/2026: decorados de foto en los capítulos nuevos (con respaldo de dibujo)
import invitados as INV   # 25/12/2026: personajes invitados
def _dibujo():   # 30/12/2026: interruptor del dibujo definitivo. equipo/control/dibujo.json {"version":"clasico"} vuelve al anterior
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "equipo", "control", "dibujo.json"), encoding="utf-8") as f:
            v = json.load(f).get("version")
            return v if v in ("clasico", "pulido", "animado") else "nuevo"   # pulido/animado: en prueba (31/12/2026)
    except (OSError, ValueError, AttributeError):
        return "nuevo"
DIBUJO = _dibujo()
def _fotos():   # 31/12/2026: con el dibujo pulido los decorados son de línea (sets3.js); {"decorados":"foto"} en dibujo.json vuelve a las fotos
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "equipo", "control", "dibujo.json"), encoding="utf-8") as f:
            return json.load(f).get("decorados") == "foto"
    except (OSError, ValueError, AttributeError):
        return False
DECORADOS = {"decorados": "foto"} if _fotos() else {}
import telefono as TEL   # 30/12/2026: móvil en la oreja y voz del otro lado
import formato_serie as FS   # 10/12/2026: cabra automática (respaldo de montar_episodio.py) y padre de Rosa
# Vídeo real para "Cosas de Casa" (pedido en equipo/cola_gemini.md el 20/11: Gemini/Flow o,
# a mano, ChatGPT/Sora). En cuanto exista la URL pública, ponla aquí UNA vez y todos los
# episodios (presentes y futuros) pasan a usarla automáticamente; hasta entonces None = set
# vectorial "casa". No repetir el pedido por episodio.
COSAS_DE_CASA_VIDEO = "https://media.base44.com/videos/public/6af862101565c330cf06389f/4ae3afde4_cosas-de-casa-intro.mp4"
# voz base por personaje: (voz, rate% base, pitch Hz base)
VOZ = {"rosa": ("es-ES-ElviraNeural", 0, -4), "felipe": ("es-ES-AlvaroNeural", -4, -2), "sindy": ("es-ES-XimenaNeural", 8, 4),
       "neo": ("es-ES-AlvaroNeural", 0, 0), "cliente": ("es-ES-AlvaroNeural", -4, -10),
       "conchaqueton": ("es-ES-ElviraNeural", -6, 2), "jambo": ("es-ES-AlvaroNeural", -18, -12), "novia": ("es-ES-XimenaNeural", 4, 0), None: ("es-ES-ElviraNeural", 0, 0)}
# modulacion por emocion de la escena (orden del dueño 20/11 noche: mas expresividad)
EXPR_MOD = {"habla": (0, 0), "desespera": (18, 10), "delega": (-12, -8), "presume": (10, 6), "fria": (-8, -10)}
EXPR = {"habla": "neutral", "desespera": "enfadado", "delega": "cansado", "presume": "chulo", "fria": "neutral"}
EMO = ["😤", "🤯", "😱", "💸", "🙄", "😳"]
uid = lambda: "%08x" % random.getrandbits(32)
PLANOS = ("medio", "primerplano", "general")   # valores válidos del campo opcional "plano" de escena
# nombre y apellido completos, para los créditos finales (orden del dueño 21/11 madrugada:
# además de la etiqueta en pantalla al entrar cada personaje, que a veces pasa desapercibida,
# el reparto completo se repite siempre al final como créditos de cine).
NOMBRES = {"rosa": "Rosa Melano", "felipe": "Felipe Lotas", "sindy": "Sindy Entes", "neo": "Neo",
           "novia": "Vanesa Cabó", "conchaqueton": "Concha Quetón", "bit": "Bit", "cliente": "Cliente", "jambo": "Jambo Reseco", "padre": "Padre de Rosa", "inspector": "El Inspector",
           "ojopollo": "El Ojo Pollo", "anfeta": "El Anfeta", "ruskis": "El Ruskis", "nino": "El niño del bloque"}

# ---------------------------------------------------------------------------------------------------------
# EXPRESIVIDAD DE VOZ v6 (23/11/2026, orden del dueño: «haz que mejoren las expresiones de voz»).
# edge-tts solo deja mover velocidad, tono y volumen, y antes se fijaban UNA vez por réplica: toda la frase
# sonaba igual de plana. Ahora cada réplica se parte en frases y cada frase lleva su propia entonación:
#   1) la emoción que marca el guion en la escena (campo "emo": grita, enfado, sorpresa, ironia, chulea,
#      cansado, susurra, miedo, llora, rie, seco, pregunta, normal); si no viene, se deduce de la acción "a";
#   2) lo que pide la propia frase: una exclamación con taco se grita, una pregunta sube, unos puntos
#      suspensivos se arrastran con sorna, un golpe de dos o tres palabras se dice seco;
#   3) una pausa entre frases según el signo (más larga tras «…»), para que respire y no suene leído.
# Las frases se sintetizan por separado y se unen con ffmpeg (hace falta ffmpeg en el sandbox, ver LEEME);
# sin ffmpeg se vuelve a una sola pasada por réplica con la emoción de la escena.
# (velocidad %, tono en SEMITONOS, volumen %). El tono se pasa a Hz según la voz (F0_BASE) para que un grito suba lo
# mismo en una voz grave que en una aguda. MEDIDO el 23/11 con la misma réplica de Rosa: con los valores tímidos de
# la primera versión la entonación no cambiaba (2,5 → 2,6 semitonos de desviación); con estos sube a 3,3 semitonos y
# el rango pasa de 8,5 a 11 semitonos. ElevenLabs (promos de app) da 4,6: edge-tts no llega más lejos.
EMO_VOZ = {"normal": (0, 0, 0), "grita": (20, 2.5, 35), "enfado": (12, 1.5, 22), "sorpresa": (8, 3.0, 12),
           "ironia": (-14, -1.5, 0), "chulea": (7, 1.0, 10), "cansado": (-18, -2.0, -15), "susurra": (-10, -1.0, -45),
           "miedo": (16, 2.5, -5), "llora": (-12, 2.0, -10), "rie": (12, 2.0, 12), "seco": (-9, -2.0, 6), "pregunta": (3, 1.5, 0)}
F0_BASE = {"es-ES-ElviraNeural": 200, "es-ES-XimenaNeural": 215, "es-ES-AlvaroNeural": 120}
ACCION_A_EMO = {"habla": "normal", "desespera": "enfado", "delega": "cansado", "presume": "chulea", "fria": "seco"}
TACOS = re.compile(r"joder|hostia|co[ñn]o|cojon|mierda|put[ao]|cag[oaü]|leche|carajo|huevos|gilipoll|cabr[oó]n", re.I)
PAUSA = {"…": 0.30, "?": 0.18, "!": 0.10, ".": 0.14}
SR = 24000
FFMPEG = shutil.which("ffmpeg")
if not FFMPEG:
    try:
        import imageio_ffmpeg; FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        FFMPEG = None

def _frases(text):
    t = text.replace("*", "").replace("...", "…").strip()
    partes = [x.strip() for x in re.findall(r"[^.!?…]+[.!?…]+(?:[»\"')]+)?|[^.!?…]+$", t) if x.strip()]
    return partes or [t]

def _emo_de_frase(frase, emo_escena):
    """Emoción de UNA frase: manda lo que pide su puntuación; si no pide nada, la emoción de la escena."""
    limpia = frase.strip()
    if "¡" in limpia or limpia.endswith("!"):
        return "grita" if TACOS.search(limpia) else ("enfado" if emo_escena in ("normal", "seco", "cansado") else emo_escena)
    if limpia.endswith("…"):
        return "ironia"
    if "¿" in limpia or limpia.endswith("?"):
        return emo_escena if emo_escena in ("enfado", "grita", "sorpresa", "miedo", "chulea", "ironia") else "pregunta"
    if len(limpia.split()) <= 3 and emo_escena == "normal":
        return "seco"
    return emo_escena

def _prosodia(who, emo, i=0):
    voz, br, bp = VOZ[who]; mr, st, mv = EMO_VOZ.get(emo, EMO_VOZ["normal"])
    vaiven = (3, -2, 2, -3)[i % 4]   # ninguna frase suena exactamente igual que la anterior
    hz = F0_BASE.get(voz, 160) * (2 ** (st / 12) - 1)
    r = max(-40, min(50, br + mr + vaiven)); p = int(round(max(-45, min(70, bp + hz)))); v = max(-50, min(50, mv))
    return f"{r:+d}%", f"{p:+d}Hz", f"{v:+d}%"

async def _edge(text, voz, rate, pitch, volume, path):
    c = edge_tts.Communicate(text, voz, rate=rate, pitch=pitch, volume=volume, boundary="WordBoundary"); words = []
    with open(path, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7; words.append({"w": ch["text"].strip(".,;:¡!¿?…«»"), "s": round(s, 3), "e": round(s + ch["duration"] / 1e7, 3)})
    return words

async def tts(text, who, path, accion="habla", emo=None):
    if edge_tts is None:
        raise RuntimeError("falta edge-tts (pip install edge-tts) y no hay voz ya hecha (VOCES_PREFAB) para la réplica de «%s»" % who)
    voz = VOZ[who][0]
    emo_escena = emo if emo in EMO_VOZ else ACCION_A_EMO.get(accion, "normal")
    frases = _frases(text)
    if not FFMPEG or len(frases) == 1:
        r, p, v = _prosodia(who, _emo_de_frase(frases[0], emo_escena) if len(frases) == 1 else emo_escena)
        return await _edge(text.replace("*", ""), voz, r, p, v, path)
    pcm = bytearray(); words = []; t0 = 0.0
    for i, fr in enumerate(frases):
        r, p, v = _prosodia(who, _emo_de_frase(fr, emo_escena), i)
        tmp = f"{path}.{i}.mp3"; w = await _edge(fr, voz, r, p, v, tmp)
        raw = subprocess.run([FFMPEG, "-v", "error", "-i", tmp, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
        os.remove(tmp)
        fin = (w[-1]["e"] + 0.09) if w else len(raw) / 2 / SR
        raw = raw[: int(min(fin, len(raw) / 2 / SR) * SR) * 2]
        for x in w: words.append({"w": x["w"], "s": round(x["s"] + t0, 3), "e": round(x["e"] + t0, 3)})
        pcm += raw; t0 += len(raw) / 2 / SR
        if i < len(frases) - 1:
            pausa = PAUSA.get(fr.rstrip("»\"')")[-1:], 0.12)
            pcm += b"\x00" * (int(pausa * SR) * 2); t0 += pausa
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-i", "-", "-c:a", "libmp3lame", "-b:a", "96k", path], input=bytes(pcm), check=True)
    return words

# Gancho de enganche sobre el plano de la casa (orden del dueño 21/11: SÍ overlay de texto en la
# apertura, pensado para la retención en los primeros 2s; sustituye la decisión anterior del 20/11
# noche de "nunca texto en pantalla". Solo en la apertura, nunca en el cierre, para no repetirlo).
HOOK_CASA = "Esta casa del barrio tiene truco 👀"

def bookend(hook=False, texto=None, dur=None):
    dur = dur or CASA_DUR
    # [DEROGADO 27/11/2026: ya no se usa al cierre; solo tras el gancho y entre estancias] Misma tarjeta EXACTA en apertura y cierre (bucle imperceptible); solo
    # cambia el overlay de texto, que va únicamente en la apertura (hook=True).
    # Empuje de cámara hacia el porche/puerta iluminada (orden del dueño 26/11: "ampliar partes de la
    # casa" y que tenga profundidad, gratis). Son keyframes [{t,x,y,zoom}] del motor (engine.js
    # camAt/drawFocus) sobre el mismo vídeo real ya generado: no es una nueva pieza ni gasta más
    # créditos, solo recorta y escala el fotograma existente. x,y en fracción del fotograma
    # (comprobado visualmente: el porche/puerta queda en torno a x≈0.39, y≈0.60). Al ir de t=0 a
    # t=1.6 con move=1.6 se anima el empuje durante TODO el plano, no solo al final.
    bg = {"type": "video", "url": COSAS_DE_CASA_VIDEO, "start": 0.0, "camera": [
        {"t": 0.0, "x": 0.5, "y": 0.52, "zoom": 1.0},
        {"t": 1.6, "x": 0.39, "y": 0.60, "zoom": 1.38, "move": 1.6},
    ]} if COSAS_DE_CASA_VIDEO else {"type": "set", "set": "casa", "hour": 19, "night": False}
    texts = [{"id": uid(), "text": texto or HOOK_CASA, "style": "hook", "anim": "pop", "start": 0.1, "y": 0.18}] if hook else []
    if dur and COSAS_DE_CASA_VIDEO: bg["camera"] = [{**kf, "t": round(kf["t"] * float(dur) / 1.6, 3), **({"move": round(kf["move"] * float(dur) / 1.6, 3)} if "move" in kf else {})} for kf in bg["camera"]]
    return {"id": uid(), "duration": float(dur) if dur else 1.6, "transition": "none", "voice": None, "background": bg, "texts": texts}

# 10/12/2026 (orden del dueño: «recortamos el tiempo de transición con la casa a más corto, con todos los vídeos»): TODO plano de casa dura 0,7 s
# por defecto (antes 1,6 s tras el gancho y 1,2 s entre estancias). "casa_dur" del episodio puede cambiarlo.
CASA_DUR = 0.7
# 27/11/2026 (orden del dueño: «que vayan intercalando diferentes planos de la casa exterior, la de la intro, para cambiar de estancia y
# conversación… hacer la transición de plano con la imagen inicial de la casa, al estilo comedia americana»). Una escena del episodio puede
# llevar "set" propio; al cambiar de estancia se mete un plano corto de la casa por fuera, cada vez con un encuadre distinto del mismo
# vídeo de la intro (sin texto ni voz; la música sigue sonando, así que no cuenta como silencio en el control de audio).
# Decorados del estudio (src/studio/characters.js y sets2.js). Los cuatro últimos son los NUEVOS del 27/11/2026, con profundidad y un objeto
# discreto con el logo 2026 (calendario, imán de nevera, folleto del tablón, bolsa de tela); los guiones nuevos usan esos.
ESTANCIAS = {"salon", "cocina", "dormitorio", "bar", "calle", "salon2", "cocina2", "portal", "terraza", "salon3d", "cocina3d", "dormitorio3d", "bano3d", "pasillo3d"}
MAX_CAMBIOS_ESTANCIA = 2
ENCUADRES_CASA = [
    [{"t": 0.0, "x": 0.39, "y": 0.60, "zoom": 1.38}, {"t": 1.2, "x": 0.5, "y": 0.52, "zoom": 1.0, "move": 1.2}],    # de la puerta a la casa entera
    [{"t": 0.0, "x": 0.36, "y": 0.52, "zoom": 1.25}, {"t": 1.2, "x": 0.64, "y": 0.52, "zoom": 1.25, "move": 1.2}],  # barrido de izquierda a derecha
    [{"t": 0.0, "x": 0.5, "y": 0.5, "zoom": 1.0}, {"t": 1.2, "x": 0.5, "y": 0.46, "zoom": 1.2, "move": 1.2}],      # empuje suave al centro
]

# Cara dibujada según la emoción del guion (solo si la escena no trae acción `a` para ese personaje). Neo no cambia: siempre impasible.
EMO_CARA = {"grita": "enfadado", "enfado": "enfadado", "sorpresa": "sorprendido", "miedo": "sorprendido", "chulea": "chulo", "ironia": "chulo", "cansado": "cansado", "llora": "triste", "rie": "feliz"}
EMO_CARA_OYE = {"grita": "sorprendido", "enfado": "sorprendido", "sorpresa": "sorprendido", "miedo": "sorprendido", "chulea": "cansado", "ironia": "cansado", "llora": "sorprendido"}

def _es_plano_casa(sc):
    """Plano de la casa por fuera: sin voz ni personajes y con el vídeo de la intro o el set «casa» (misma regla que chapterOf en engine.js)."""
    bg = sc.get("background") or {}
    return (not sc.get("voice")) and (not sc.get("characters")) and (bg.get("type") == "video" or bg.get("set") == "casa")

def transicion_casa(k, dur=None):
    dur = dur or CASA_DUR
    # 28/11/2026: CASA_VECTORIAL=1 usa el set dibujado «casa» en los planos entre estancias (Calidad rechazó 537 por un plano
    # que parecía fotorrealista a mitad de episodio). Sin la variable, igual que antes (vídeo de la intro).
    vect = os.environ.get("CASA_VECTORIAL") == "1"
    cam = ENCUADRES_CASA[k % len(ENCUADRES_CASA)]
    if dur:   # 10/12/2026 (orden del dueño: la transición a la casa más corta, la gente abandona ahí): "casa_dur" del episodio comprime el encuadre al plano corto
        f = float(dur) / 1.2; cam = [{**kf, **({"t": round(kf["t"] * f, 3)}), **({"move": round(kf["move"] * f, 3)} if "move" in kf else {})} for kf in cam]
    bg = ({"type": "video", "url": COSAS_DE_CASA_VIDEO, "start": 0.0, "camera": cam} if COSAS_DE_CASA_VIDEO and not vect
          else {"type": "set", "set": "casa", "hour": 19, "night": False})
    return {"id": uid(), "duration": float(dur) if dur else 1.2, "transition": "fade", "voice": None, "background": bg, "texts": []}

# Música (orden del dueño 23/11 22:42: «falta música»): antes iba a 0,16 y bajaba a 0,3 bajo la voz, y medida quedaba a
# -30 dB en los huecos y casi inaudible bajo las voces. Ahora 0,34 y 0,45 bajo la voz. "musica" en el episodio lo cambia.
MUSICA = {"volume": 0.34, "duck": True, "duckLevel": 0.45}
# 27/11/2026: la música rota por número de episodio para que dos seguidos no la compartan.
# 21/12/2026 (orden del dueño «quita la música de todos, no quiero líos»): YouTube Content ID reclamó TODAS las pistas de comedia de la
# biblioteca Pixabay del estudio: comedia:4 («Funny Music», Birthday PAPA), comedia:2 («Backyard Bonanza», The_Mountain) y comedia:3
# («Too Fancy to Be Serious», STAROSTIN). Desde hoy los episodios solo llevan pistas de Kevin MacLeod (incompetech.com, CC BY 4.0),
# servidas desde render/estudio/public/musica/ (copia de musica/), con su crédito obligatorio en el texto del post (montar_episodio.py).
LIBRES = [
    ("fluffing_a_duck.mp3", "Fluffing a Duck"),
    ("monkeys_spinning_monkeys.mp3", "Monkeys Spinning Monkeys"),
    ("sneaky_snitch.mp3", "Sneaky Snitch"),
    ("life_of_riley.mp3", "Life of Riley"),
]
PISTAS = ["kmacleod:" + a for a, _ in LIBRES]

# PISTAS PROHIBIDAS (Content ID): nunca se usan, ni por rotación ni por "musica" del episodio. Toda la biblioteca Pixabay queda fuera.
PISTAS_PROHIBIDAS = {"comedia:1", "comedia:2", "comedia:3", "comedia:4"}

def _pista(track):
    a = track.split(":", 1)[1]
    return {"track": track, "url": "/musica/" + a}

def musica_de(n):
    try:
        i = int(n) % len(PISTAS)
    except ValueError:
        i = 0
    return {**MUSICA, **_pista(PISTAS[i])}

def titulo_musica(n):
    try:
        i = int(n) % len(LIBRES)
    except ValueError:
        i = 0
    return LIBRES[i][1]

def musica_final(n, ep):
    """Música de rotación; el episodio solo puede cambiar volumen o atenuación, nunca la pista (todas las ajenas a LIBRES quedan fuera)."""
    base = musica_de(n)
    pedida = {k: v for k, v in (ep.get("musica") or {}).items() if k in ("volume", "duck", "duckLevel")}
    pista = (ep.get("musica") or {}).get("track")
    m = {**base, **pedida}
    if pista in PISTAS:
        m.update(_pista(pista))
    return m

def promo_empresa():
    # 3 s de promo de la empresa y sus aplicaciones entre los créditos y el plano final de la casa (orden del dueño
    # 23/11 22:44). Tarjeta del logo 2026 + firma (la dibuja el estudio con kind "outro") y el cierre de la directiva.
    return {"id": uid(), "kind": "outro", "duration": 3.0, "transition": "fade", "voice": None, "background": {"type": "gradient"}, "characters": [], "texts": [
        {"id": uid(), "text": "Apps con IA para tu negocio", "style": "hook", "anim": "pop", "start": 0.25, "y": 0.17},
        {"id": uid(), "text": "Todo un mundo de apps, hecho para ti.", "style": "hook", "anim": "pop", "start": 0.7, "y": 0.68}]}

def creditos(elenco):
    # Reparto completo como créditos de cine al final de cada episodio (orden del dueño 21/11
    # madrugada), sobre el mismo set de salón pero de noche para diferenciarlo de la escena.
    textos = [{"id": uid(), "text": "REPARTO", "style": "badge", "anim": "pop", "start": 0.0, "y": 0.1, "sfx": "impacto"}]
    for i, who in enumerate(elenco):
        textos.append({"id": uid(), "text": NOMBRES.get(who, who), "style": "hook", "anim": "pop", "start": 0.3 + i * 0.35, "y": 0.24 + i * 0.12})
    fin = 0.3 + len(elenco) * 0.35
    textos.append({"id": uid(), "text": "By Neogest Lab", "style": "badge", "anim": "pop", "start": fin + 0.2, "y": 0.24 + len(elenco) * 0.12 + 0.14})
    dur = fin + 1.8
    bg = {"type": "set", "set": "salon", "hour": 22, "night": True}
    return {"id": uid(), "duration": dur, "transition": "fade", "voice": None, "background": bg, "characters": [], "texts": textos}

async def main():
    global ELEVEN_CHARS
    for ep in EPS:
        bucle = bool(ep.get("bucle"))   # 31/12/2026 (órdenes del dueño): estructura de bucle (herramientas/bucle45.py)
        if not bucle:
            FS.normalizar_padre(ep["escenas"])   # 10/12/2026: idempotente; montar_episodio.py ya lo aplica al montar (las piezas viejas no tienen padre)
        if ep.get("sin_casa"):   # 19/12/2026: formato sketch: cuando habla Rosa se la ve (no asoma tapada por el padre)
            for _e in ep["escenas"]:
                if isinstance(_e, dict) and _e.get("h") == "rosa":
                    _e.pop("cast", None)
        if not bucle: FS.cabra_auto(ep["slug"], ep["escenas"])   # 10/12/2026: la cabra cruza sola (1-3 veces, determinista por id); idempotente y sin tocar los pilotos, que ya traen la suya
        n = ep["slug"][:3]; bg = {"type": "set", "set": ep["set"], "hour": ep["hora"], "night": ep["hora"] >= 21}; scenes = []
        # Prenda con marca: uno de cada tres episodios, Felipe lleva la camiseta de «NEOGEST LAB» (publicidad discreta); "merch" en el episodio manda.
        merch = ep["merch"] if isinstance(ep.get("merch"), list) else (["felipe"] if n.isdigit() and int(n) % 3 == 0 else [])
        bg0 = bg; estancia = ep["set"]; cambios = 0   # 27/11/2026: una escena puede traer su propio "set" (otra estancia de la casa)
        giros = []   # 30/12/2026: escenas marcadas como giro; la versión corta no puede perderlo
        tipo = {}   # 29/11/2026: id de escena -> tipo del guion (gancho/gag/remate/cierre), para montar la versión corta de TikTok
        # 25/12/2026: invitados. Con su voz lista (invitado.json junto a las demás) hablan ellos; si no, dice la frase otro y no salen.
        inv = INV.leer_audio(OUT, n)
        ep["escenas"] = INV.efectivo(ep, set(inv))["escenas"]
        tel_audio = TEL.leer_audio(OUT, n)
        vistos = {}  # dict en vez de set para conservar el orden de aparición (créditos finales)
        for i, e in enumerate(ep["escenas"]):
            est = e.get("set") if e.get("set") in ESTANCIAS else estancia   # sin "set" de escena (o desconocido) se sigue en la estancia actual
            if est != estancia and cambios < MAX_CAMBIOS_ESTANCIA:
                if os.environ.get("CASA_VECTORIAL") != "2": scenes.append(transicion_casa(cambios, ep.get("casa_dur")))   # CASA_VECTORIAL=2: sin plano de casa entre estancias (el set «casa» dibujado sale como puerta suelta; Calidad rechazó 537 v3, 55)
                cambios += 1; estancia = est   # plano de la casa por fuera entre estancias, como en las comedias americanas
            bg = bg0 if estancia == ep["set"] else {**bg0, "set": estancia}
            accion = e["a"].get(e["h"], "habla") if e.get("a") else "habla"
            path = f"{OUT}/{n}_{i}.mp3"; hecho = PREFAB.get(f"{n}_{i}")
            invitado = e["h"] in INV.INVITADOS   # tras `efectivo`, solo quedan los que tienen audio
            if invitado: hecho = inv[i]; path = f"{OUT}/{hecho['archivo']}"
            neo_eleven = e["h"] == "neo" and NEO_ELEVEN   # 28/11/2026 (DIRECTIVA §6 punto 2): Neo SIEMPRE con ElevenLabs Johnny
            reparto_el = REPARTO_ELEVEN and not invitado and e["h"] != "neo" and RE.voz_de(e["h"], RE_CFG) is not None
            if REPARTO_ELEVEN and not invitado and e["h"] != "neo" and not reparto_el:
                raise SystemExit("reparto ElevenLabs: «%s» no tiene voz elegida (el capítulo no se mezcla con otro motor)" % e["h"])
            if reparto_el:
                # Sin audio local: eleven_neo.mjs (pregenerar_neo.mjs / render.mjs --final) genera la voz con caché por hash y pone la duración real (durationAuto).
                neo_eleven = True   # mismo tratamiento de duración que Neo
                if "_claras" not in ep: ep["_claras"] = RE.claras_de(ep)
                voice = RE.voice_spec(e["h"], e, RE_CFG, ep["_claras"], RE.con_rosa(ep, i)); txt = voice["text"]; dur = len(txt) / 15 + 0.05; words = []; ELEVEN_CHARS += len(txt)
            elif neo_eleven:
                # Sin audio local: render.mjs --final genera la voz con el secreto de la app y pone la duración real (durationAuto).
                txt = e["v"].replace("*", ""); dur = len(txt) / 15 + 0.05; words = []; ELEVEN_CHARS += len(txt)
                voice = {"text": RE.pronunciar_marca(e["v"]), "provider": "elevenlabs", "voiceId": NEO_VOICE_ID, "model": "eleven_multilingual_v2",
                         "stability": 0.45, "style": 0.45, "speed": 1.0, "speaker": "neo", "offset": 0.05, "tail": 0.12}
            else:
                if hecho:
                    words = hecho["words"]; dur = hecho["duration"]
                else:
                    words = await tts(e["v"], e["h"], path, accion, e.get("emo")); dur = (words[-1]["e"] if words else 1.0) + 0.05
                voice = {"text": e["v"], "provider": "edge", "speaker": e["h"] or "narrador", "url": path, "duration": dur, "words": words, "offset": 0.05, "tail": 0.12}
            # 27/12/2026: campo «atrezo» del guion, solo en la estancia del capítulo; la primera escena lo estrena (p. ej. la cortina se abre)
            atrezo = {"atrezo": {"tipo": ep["atrezo"], "abre": i == 0}} if ep.get("atrezo") and estancia == ep["set"] else {}
            if e["e"] == "cierre":
                _hab = [x.get("h") for x in ep["escenas"] if x.get("h") not in (None, "neo") and x.get("e") != "pregunta"]   # 19/12/2026: el cierre con el protagonista del capítulo (antes Felipe fijo, aunque no saliera)
                _prota = max(set(_hab), key=_hab.count) if _hab else "felipe"
                cierre_cast = [{"who": _prota, "x": 0.3, "expr": "cansado"}, {"who": "neo", "x": 0.72, "expr": "feliz"}]
                for cc in cierre_cast:
                    if cc["who"] not in vistos: cc["intro"] = True; vistos[cc["who"]] = True
                scenes.append({"id": uid(), "duration": dur + 0.6, **({"durationAuto": True, "pad": 0.6} if neo_eleven else {}), "transition": "zoom", "background": bg, **atrezo, "characters": cierre_cast, "shot": "general", "voice": voice,
                               "texts": [{"id": uid(), "text": ep["moraleja"], "style": "badge", "anim": "pop", "y": 0.12, "sfx": "impacto"}] + ([] if re.sub(r"\W+", " ", e["t"]).strip().lower() == re.sub(r"\W+", " ", ep["moraleja"]).strip().lower() else [{"id": uid(), "text": e["t"], "style": "hook", "anim": "pop", "start": 0.5, "y": 0.26}])}); tipo[scenes[-1]["id"]] = "cierre"; continue  # 29/11: sin caja central si repite la moraleja (rechazo de 537: tres rótulos con la misma frase)
            p = e["p"] or [e["h"]]; xs = {}
            if "felipe" in p: xs["felipe"] = 0.3
            for w in p:
                if w not in xs: xs[w] = 0.72 if 0.72 not in xs.values() else 0.3
            cast = []
            for w in p[:2]:
                ex = EXPR.get((e.get("a") or {}).get(w, "habla"), "neutral")
                # 04/12/2026 (orden del dueño: «dibujos más graciosos»): los guiones nuevos no traen `a` y todo el reparto salía con cara
                # neutra. Sin acción propia, la cara sale de la emoción de la escena: la de quien habla y la reacción de quien escucha.
                if ex == "neutral" and not (e.get("a") or {}).get(w):
                    ex = "neutral" if w == "neo" else (EMO_CARA if w == e["h"] else EMO_CARA_OYE).get(str(e.get("emo") or "").lower(), "neutral")
                if e["e"] == "remate": ex = "chulo" if w == e["h"] else "sorprendido"
                entry = {"who": w, "x": xs[w], "expr": ex}
                # 10/12/2026 (pilotos del padre de Rosa): `cast` opcional por escena = {personaje: {x, flip, scale, detras, anim:{t0,t1,x1}}}. Rosa asoma por el
                # hombro del padre (`detras`: se dibuja antes, detrás) y el padre puede alejarse (`anim`). Sin `cast` todo es idéntico a antes.
                for k_, v_ in ((e.get("cast") or {}).get(w) or {}).items():
                    if k_ in ("x", "flip", "scale", "detras", "anim", "expr", "enter"): entry[k_] = v_
                if w in merch: entry["merch"] = True   # 27/11/2026: camiseta con «NEOGEST LAB» (opcional; el estudio la dibuja solo en humanos)
                # 31/12/2026: gestos del guion (equipo/control/gestos.json) → render/estudio (dibujo3.js)
                suyos = [g for g in (e.get("gesto") if isinstance(e.get("gesto"), list) else [e.get("gesto")]) if isinstance(g, dict) and g.get("quien") == w]
                if suyos:
                    entry["gestos"] = [{"que": g["que"], **({"desde": g["desde"]} if g.get("desde") else {})} for g in suyos if g["que"] != "telefono"]
                    if any(g["que"] == "telefono" for g in suyos): entry["telefono"] = True
                if w not in vistos: entry["intro"] = True; vistos[w] = True
                cast.append(entry)
            # 30/12/2026: llamada: quien habla (o quien diga «telefono») lleva el móvil en la oreja mientras dura la frase
            llama = e.get("telefono")
            if llama:
                quien_llama = llama if isinstance(llama, str) else e["h"]
                for c_ in cast:
                    if c_["who"] == quien_llama: c_["telefono"] = True
                    elif c_["who"] != e["h"]: c_["expr"] = "neutral"   # quien escucha no gesticula delante del móvil
            # BUG corregido 20/11 noche (4.ª pasada): la duración estaba fijada a 0.4s sin importar el audio real,
            # así que la escena cambiaba antes de que acabara el audio Y antes de que la etiqueta de nombre
            # (fade de 1.1s en engine.js) llegara a mostrarse. Ahora dura lo que dura el audio + margen.
            sc = {"id": uid(), "duration": dur + 0.35, "transition": "slide" if i else "none", "background": bg, **atrezo, "characters": cast, "voice": voice, "shot": ["auto", "medio", "primerplano", "auto", "general"][i % 5], "texts": []}
            if i >= 1 and e["e"] == "gag" and e["h"] != "neo":
                sc["overlays"] = [{"id": uid(), "type": "emoji", "text": EMO[i % len(EMO)], "x": 0.82 if xs.get(e["h"], 0.3) < 0.5 else 0.18, "y": 0.32 if len(cast) == 1 else 0.19, "start": 0.25, "size": 0.12}]
            if neo_eleven: sc["durationAuto"] = True; sc["pad"] = 0.35   # la duración real la fija render.mjs con el audio de ElevenLabs
            if e["e"] == "remate": sc["shot"] = "primerplano"; sc["transition"] = "flash"
            # Campo opcional "plano" por escena (27/11): medio | primerplano | general; "auto", ausente o desconocido = el
            # automático de arriba, idéntico a antes. Se ignora (sin error) si quien habla no está en plano.
            pl = e.get("plano")
            if pl in PLANOS and (e["h"] is None or e["h"] in [c["who"] for c in cast]):
                sc["shot"] = pl
                sc["plano"] = pl   # pedido por el guion: el dibujo pulido lo respeta (planos.js)
            if e.get("sello"): sc["texts"].append({"id": uid(), "text": e["sello"], "style": "badge", "anim": "pop", "start": 0.4, "y": 0.3, "sfx": "impacto"})
            if e.get("risa") is True: e = {**e, "risas": True}   # 30/11/2026 (v7): `risa:true` marca el golpe que de verdad remata; el motor solo suena en las escenas marcadas
            sc["golpe"] = e["e"]   # 04/12/2026: tipo de golpe → intensidad de la risa (remate > giro > resto) y reacción dibujada
            if e.get("emo"): sc["emo"] = str(e["emo"]).lower()   # la emoción del guion gobierna la reacción exagerada (animacion.js reaccion)
            if any("risa" in x for x in ep["escenas"]): sc["risa"] = e.get("risa") is True   # con `risa` en alguna escena el motor solo suena en las marcadas (render/estudio engine.js)
            if e.get("risas"):   # 28/11/2026: la risa entra al TERMINAR la réplica (antes al 55 % y tapaba el remate: «el Neo» no se oía en 530/535)
                sc["texts"].append({"id": uid(), "text": "😂", "style": "badge", "anim": "pop", "start": dur + 0.05, "y": 0.08, "sfx": "risas"})
                # 04/12/2026: la risa necesita sitio para sonar a público (entra 150-300 ms tras la última palabra y se apaga al llegar la voz siguiente):
                # antes 0,9 s para todo; ahora más cuanto más fuerte es el golpe. En las escenas de Neo (durationAuto) el hueco va en `pad`.
                cola_risa = {"remate": 1.7, "giro": 1.4}.get(e["e"], 1.25)
                sc["duration"] = max(sc["duration"], dur + cola_risa)
                if sc.get("durationAuto"): sc["pad"] = max(sc.get("pad", 0.3), cola_risa)
            if e.get("cola"): sc["duration"] = round(sc["duration"] + float(e["cola"]), 2)   # 10/12/2026: segundos extra al final de la escena (p. ej. Rosa sola en plano)
            for c_ in sc["characters"]:   # `anim` con fracciones de la réplica: {f0, f1, x1} -> {t0, t1, x1} en segundos de la escena
                a_ = c_.get("anim")
                if isinstance(a_, dict) and "f0" in a_: c_["anim"] = {"t0": round(0.05 + a_["f0"] * dur, 2), "t1": round(0.05 + a_["f1"] * dur, 2), "x1": a_["x1"]}
            if isinstance(e.get("cabra"), dict):   # 10/12/2026: la cabra cruza el fondo (engine.js drawStage); solo imagen, sin voz ni subtítulo. f0/f1 = fracciones de la escena
                cb = e["cabra"]; d_ = sc["duration"]
                t0_, dur_ = FS.cabra_tiempos(cb, d_)   # 11/12/2026: pase fugaz de FS.CABRA_DUR (0,5 s; antes ≤ 1,5 s), centrado en la ventana f0-f1
                sc["cabra"] = {"t0": t0_, "dur": dur_, "dir": cb.get("dir", 1)}
                if cb.get("adorno"): sc["cabra"]["adorno"] = cb["adorno"]
            scenes.append(sc); tipo[sc["id"]] = e["e"]
            if e.get("giro"): giros.append(sc)
            # 30/12/2026: lo que contesta la otra persona: plano aparte, voz con efecto de teléfono, subtítulo y ondas en el móvil. Nadie mueve la boca.
            otro = tel_audio.get(i) if llama and e.get("responde") else None
            if otro:
                quienes = [{**{k_: v_ for k_, v_ in c_.items() if k_ not in ("intro", "anim")}, "enter": False, **({"ondas": True} if c_.get("telefono") else {})} for c_ in cast]
                voz_otro = {"text": e["responde"], "provider": "edge", "speaker": "telefono", "url": f"{OUT}/{otro['archivo']}", "duration": otro["duration"], "words": otro["words"], "offset": 0.05, "tail": 0.12}
                rsc = {"id": uid(), "duration": otro["duration"] + 0.35, "transition": "none", "background": bg, **atrezo, "characters": quienes, "voice": voz_otro,
                       "shot": "general" if len(quienes) > 1 else "medio", "texts": [], "respuesta_a": sc["id"]}
                scenes.append(rsc); tipo[rsc["id"]] = "respuesta"
        # v5.3 (22/11): los créditos van ANTES del plano de cierre; el ÚLTIMO plano del vídeo es la tarjeta
        # «Cosas de Casa» idéntica a la de apertura (Calidad rechazó 351/353 por acabar en créditos).
        # 27/11/2026 noche (orden del dueño, datos de Instagram: con la casa al abrir se va el 57-100 % en los primeros segundos;
        # abriendo en el lío, el 22-30 %): APERTURA EN FRÍO. La primera escena es la del gancho con el título fijo encima desde el
        # fotograma 0; la casa por fuera va DESPUÉS, sin texto, como cabecera de comedia americana. Ya no hay plano de casa al cierre.
        if ep.get("sin_casa") and ep.get("moraleja") and not any(tipo.get(sc["id"]) == "cierre" for sc in scenes):   # 19/12/2026: sketch sin cierre hablado: la moraleja, solo rótulo sobre el remate
            _rem = ([sc for sc in scenes if tipo.get(sc["id"]) == "moraleja"] or [sc for sc in scenes if tipo.get(sc["id"]) == "remate"])[-1:]   # 19/12/2026: rótulo sobre la moraleja de Neo
            for sc in _rem:
                sc.setdefault("texts", []).append({"id": uid(), "text": ep["moraleja"], "style": "badge", "anim": "pop", "start": 0.8, "y": 0.12})
                sc["duration"] = sc.get("duration", 2) + 0.8
        if bucle:
            # 31/12/2026: sin título en pantalla, sin casa, sin tarjeta de cierre, sin barra de progreso ni versión corta. El último plano acaba
            # con la última palabra (sin cola de risa) y repite el encuadre del primero, para que la repetición no se note.
            primero, ultimo = scenes[0], scenes[-1]
            primero["transition"] = "none"; ultimo["transition"] = "none"
            ultimo["texts"] = [t for t in ultimo.get("texts", []) if t.get("sfx") != "risas"]
            ultimo["duration"] = round((ultimo.get("voice") or {}).get("duration", ultimo["duration"] - 0.35) + 0.12, 2)
            if ultimo.get("durationAuto"): ultimo["pad"] = 0.05
            if [c["who"] for c in ultimo["characters"]] == [c["who"] for c in primero["characters"]]:
                ultimo["characters"] = [{**c, **{k: a[k] for k in ("x", "flip", "scale") if k in a}} for c, a in zip(ultimo["characters"], primero["characters"])]
                ultimo["shot"] = primero["shot"]; ultimo["background"] = primero["background"]
                if primero.get("plano"): ultimo["plano"] = primero["plano"]
            spec = {"version": 1, "format": "9:16", "fps": 30, "bucle": True, "music": musica_final(n, ep),
                    "subtitles": {"enabled": True, "words": 3, "style": "amarillo", "emojis": True, "size": 0.07},
                    "brand": {"watermark": True, "watermarkPos": "right", "progress": False}, "sfx": {"enabled": True, "volume": 0.6}, "scenes": scenes,
                    "dibujo": DIBUJO, **DECORADOS, "aspecto_nene": ASPECTO_NENE(ep)}
            json.dump(spec, open(f"{OUT}/{n}.json", "w"), ensure_ascii=False); print(n, len(scenes), "escenas (bucle)", f"· ElevenLabs: {ELEVEN_CHARS} caracteres")
            continue
        titulo = ep.get("titulo_fijo") or ep.get("gancho_casa")   # sin título no se pinta el viejo «Esta casa del barrio tiene truco» (derogado)
        if scenes:
            scenes[0]["transition"] = "none"
            if titulo:
                scenes[0].setdefault("texts", []).insert(0, {"id": uid(), "text": titulo, "style": "hook", "anim": "pop", "start": 0.0, "y": 0.13, "scale": 0.85, "inmediato": True})   # inmediato: legible ya en el fotograma 0 (segundo cero)
            if ep.get("noticia_titular"):   # 19/12/2026 (orden del dueño: que se entienda de qué va desde el segundo cero): el titular real de la noticia
                scenes[0].setdefault("texts", []).append({"id": uid(), "text": "NOTICIA: " + str(ep["noticia_titular"]), "style": "badge", "anim": "pop", "start": 3.0, "y": 0.76, "maxWidth": 0.8})
            # 04/12/2026 (datos de Instagram/TikTok: el tiempo medio visto se clava en ~6 s en todos los episodios, justo cuando acaba el plano
            # mudo de la casa que entraba a los 3,5 s): la casa por fuera (con el título del capítulo, engine.js chapterOf) va DESPUÉS del
            # primer golpe, no justo tras el gancho. Si la escena 2 ya cambia de estancia, su transición de casa hace de cabecera.
            pos = int(ep.get("casa_pos", 2)) if len(scenes) > int(ep.get("casa_pos", 2)) else 1   # 10/12/2026: "casa_pos": 1 = la casa justo tras el primer golpe (¿Sabías que?)
            if not ep.get("sin_casa") and not any(_es_plano_casa(s) for s in scenes[1:pos + 1]):   # 19/12/2026: "sin_casa" (formato sketch) = sin plano de casa a mitad; 10/12/2026: incluye la posición de inserción
                if pos < len(scenes) and scenes[pos].get("respuesta_a"): pos += 1   # la casa nunca parte una llamada
                scenes.insert(pos, bookend(dur=ep.get("casa_dur")))
        else:
            scenes.insert(0, bookend(hook=True, texto=titulo))
        # 27/11/2026 (orden del dueño: «quita el final donde salen los nombres de los personajes, para hacer el efecto bucle»): ya NO hay
        # créditos de reparto; los nombres y apellidos se dicen en el diálogo (Guionista, apartado K) y siguen saliendo en la etiqueta de entrada.
        # 29/11/2026 (orden del dueño, biblia §11.4): versión corta ≤ 25 s para TikTok/YouTube Shorts (`tiktok.video_corto`): gancho con
        # su titulo_fijo + 2-3 golpes + remate de Neo (+ moraleja si cabe), SIN casa, SIN transiciones de estancia y SIN promo de 3 s. Mismo
        # guion y mismas voces: se renderiza igual (`render.mjs <n>_corto.json <mp4> --final`). El largo no cambia.
        DR.aplicar(ep, scenes)   # antes de la versión corta, que copia estas escenas
        import copy
        # 25/12/2026: A/B del hueco tras la primera frase. Aquí solo se ETIQUETA el spec; el recorte lo hace render.mjs (ab_pausa.mjs) con el audio real.
        _cfg_ab = FS.ab_pausa_config(); _var = FS.ab_pausa(ep["slug"], ep.get("capitulo"), _cfg_ab)
        ab = {"ab_pausa": _var, "ab_hueco_s": float(_cfg_ab.get("hueco_b_s", 0.2))} if _var else {}
        LIM_CORTO = float(os.environ.get("CORTO_MAX", "24.5"))
        gs = [sc for sc in scenes if tipo.get(sc["id"]) == "gancho"][:1]; rem = [sc for sc in scenes if tipo.get(sc["id"]) == "remate"][-1:]
        cie = [sc for sc in scenes if tipo.get(sc["id"]) == "cierre"][-1:]; gol = [sc for sc in scenes if tipo.get(sc["id"]) not in (None, "gancho", "remate", "cierre", "pregunta", "moraleja", "absurdo")]   # la pregunta existencial (v7) nunca es un «golpe» del corto
        if gs and rem:
            del_otro = lambda sc: [r for r in scenes if r.get("respuesta_a") == sc["id"]]
            dsc = lambda sc: float(sc.get("duration", 0)) + sum(float(r["duration"]) for r in del_otro(sc))
            base = sum(map(dsc, gs + rem))
            elegidas = FS.golpes_corto(gol, giros, dsc, LIM_CORTO - base)   # el giro y lo que va pegado al remate
            base += sum(map(dsc, elegidas))
            if cie and base + dsc(cie[0]) <= LIM_CORTO: base += dsc(cie[0])
            else: cie = []
            corto_sc = copy.deepcopy([x for sc in gs + elegidas + rem + cie for x in [sc, *del_otro(sc)]])
            for k, sc in enumerate(corto_sc): sc["transition"] = "none" if k == 0 else ("flash" if sc.get("transition") == "flash" else "none")
            spec_c = {"version": 1, "format": "9:16", "fps": 30, "music": musica_final(n, ep), "subtitles": {"enabled": True, "words": 3, "style": "amarillo", "emojis": True, "size": 0.07},
                      "brand": {"watermark": True, "watermarkPos": "right", "progress": True}, "sfx": {"enabled": True, "volume": 0.6}, "scenes": corto_sc, "aspecto_nene": ASPECTO_NENE(ep), "dibujo": DIBUJO, **DECORADOS, **ab}
            json.dump(spec_c, open(f"{OUT}/{n}_corto.json", "w"), ensure_ascii=False)
            print(n, "corto:", len(corto_sc), "escenas, ~%.1f s (límite %.1f; con --final la duración real la fija el audio)" % (base, LIM_CORTO))
        else:
            print(n, "corto: NO generado (falta gancho o remate en el guion)")
        scenes.append(promo_empresa())   # último plano: la promo (sin casa de cierre desde el 27/11 noche)
        spec = {"version": 1, "format": "9:16", "fps": 30, "music": musica_final(n, ep), "subtitles": {"enabled": True, "words": 3, "style": "amarillo", "emojis": True, "size": 0.07},
                "brand": {"watermark": True, "watermarkPos": "right", "progress": True}, "sfx": {"enabled": True, "volume": 0.6}, "scenes": scenes,
                **({"capitulo": ep["capitulo"], "titulo_capitulo": ep["titulo_capitulo"]} if ep.get("capitulo") is not None and str(ep.get("titulo_capitulo") or "").strip() else {})}   # 30/11/2026: título de capítulo (engine.js chapterOf)
        spec.update(ab)
        spec["dibujo"] = DIBUJO
        spec.update(DECORADOS)
        spec["aspecto_nene"] = ASPECTO_NENE(ep)   # 23/12/2026: el Nene se arregla poco a poco por Rosa
        json.dump(spec, open(f"{OUT}/{n}.json", "w"), ensure_ascii=False); print(n, len(scenes), "escenas", f"· Neo ElevenLabs: {ELEVEN_CHARS} caracteres (renderizar con --final)" if NEO_ELEVEN else "· Neo con voz de respaldo (NEO_VOZ)")

asyncio.run(main())
