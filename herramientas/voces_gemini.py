"""Voces de El Jambo con Gemini TTS (plan gratuito): una petición por personaje y episodio.

El plan gratuito da 10 peticiones por día y por modelo, así que no se puede pedir réplica a réplica. Se hace en dos pasos:
  generar <pedido.json> <salida>   (necesita GEMINI_API_KEY y, opcional, GEMINI_API_KEY_2..10; solo biblioteca estándar)
      Por cada personaje manda TODAS sus réplicas de TODOS los episodios del pedido en una sola petición, cada frase con su intención
      (emoción de la escena + carácter del personaje). Guarda lote_<personaje>.wav y plan.json.
  empaquetar <pedido.json> <salida>  voces.tar con los mp3 y los <n>_voces.json, subido a una URL pública temporal (listo.json).
  reparar <pedido.json> <salida>   (28/11/2026) repite solo las réplicas que no pasan el control de Calidad (hasta 2 rondas)
  cortar <pedido.json> <salida>    (necesita faster-whisper, numpy y ffmpeg)
      Localiza cada palabra con Whisper, corta el audio por réplica, ajusta ritmo y volumen y escribe <n>_<i>.mp3 y
      <n>_voces.json (duración y tiempos de cada palabra, lo que necesita gen_episodios.py para los subtítulos).
Voces y estilos: equipo/voz_gemini.json. Creado el 23/11/2026 (orden del dueño: voces naturales, distintas, expresivas y gratis).
27/11/2026 (orden del dueño): Jambo habla con CECEO (s = z) y se le entiende; ver ceceo() más abajo.
"""
import base64, concurrent.futures, difflib, json, threading, os, re, struct, subprocess, sys, time, unicodedata, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini_claves as GC   # 30/11/2026: varias claves (GEMINI_API_KEY, GEMINI_API_KEY_2..10); mismas voces y modelos con cualquiera

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(RAIZ, "equipo", "voz_gemini.json"), encoding="utf-8"))
API = "https://generativelanguage.googleapis.com/v1beta"
# carácter fijo de cada personaje al decir cualquier frase (se suma a la emoción de la escena)
# 27/11/2026 (orden del dueño: «la voz del jambo no se entiende apenas»): Jambo sigue siendo el más relajado, pero articulando:
# la pachorra va en las pausas y la entonación, no en arrastrar las sílabas hasta hacerlas ininteligibles.
CARACTER = {"rosa": "bossy, theatrical", "felipe": "smug know-it-all, laid-back", "sindy": "cheeky, streetwise, fast",
            "neo": "calm, polite, composed", "conchaqueton": "whiny, wheedling",
            "jambo": "real unacted street talk, raw documentary feel, thin nasal voice, weary pestering tone of someone asking a favour, southern Andalusian working-class accent, never theatrical, never sing-song, never cartoonish, speaks slowly and clearly, the laziness lives in the pauses and the intonation, not in mumbling, every word fully pronounced, no swallowed syllables, crisp consonants, perfectly intelligible",
            "cliente": "impatient",
            # 25/12/2026: invitados (herramientas/invitados.py)
            "ojopollo": "dry, deadpan, barely moves his mouth", "anfeta": "hyper, rushed, jumpy", "ruskis": "calm, smooth street salesman",
            # 30/12/2026: la otra persona del teléfono (herramientas/telefono.py)
            "telefono_mujer": "ordinary woman on a phone call, native Castilian Spanish accent from Spain, clear",
            "telefono_hombre": "ordinary man on a phone call, native Castilian Spanish accent from Spain, clear",
            "telefono_novia": "bossy demanding girlfriend on a phone call, sharp and fed up, native Castilian Spanish accent from Spain, clear",
            "novia": "bossy, demanding, sharp, lets him get away with nothing, native Castilian Spanish accent from Spain"}
RITMO = "fast, lively sitcom pace"


class _Ritmo:
    """Limitador compartido entre hilos: como mucho `n` peticiones de TTS cada `ventana` s (el plan gratuito da 3 por minuto). Las primeras salen
    de inmediato; las siguientes esperan hueco. Los reintentos por 429/5xx también pasan por aquí."""
    def __init__(self, n=3, ventana=62.0):
        self.n, self.ventana, self.t, self.lock = n, ventana, [], threading.Lock()

    def esperar(self):
        with self.lock:
            while True:
                ahora = time.monotonic(); self.t = [x for x in self.t if ahora - x < self.ventana]
                if len(self.t) < self.n:
                    self.t.append(ahora); return
                time.sleep(max(0.2, self.ventana - (ahora - self.t[0])))


RITMO_TTS = _Ritmo(int(os.environ.get("VOCES_PETICIONES_MIN") or 3))
# Orden del dueño 23/11 22:27: «el Jambo tiene que arrastrar más las eses y hablar más lento, tipo yonqui, y un poco de
# velocidad en el resto de voces». Jambo nunca se acelera; el resto se lleva a unas 3 palabras por segundo.
# 27/11/2026 (noche, «más estiradas las vocales»): el corte aceleraba a Jambo hasta 1,78x para llegar a 2,2 palabras/s y le aplastaba las vocales;
# ahora su objetivo es 1,7 palabras/s y nunca se acelera más de 1,2x. Historial: 1,6 (23/11) -> 2,2 (27/11 tarde) -> 1,7 (27/11 noche).
# 27/11/2026: Jambo sube de 1,6 a 2,2 palabras por segundo para que se entienda (sigue siendo el más lento del reparto).
LENTOS_QUIEN = {"jambo"}
PAL_S = {None: 3.0, "jambo": 1.7, "neo": 2.8}       # palabras por segundo a las que se lleva cada réplica si sale más lenta
TEMPO_MAX = {None: 1.3, "jambo": 1.0}   # 29/11/2026: Jambo nunca se acelera (era 1,2x: aplastaba las sílabas)                 # tope de aceleración sin cambiar el tono (atempo)
PAUSA_MAX = {None: 0.35, "jambo": 0.55}               # ninguna pausa interna más larga que esto (segundos)


def ceceo(texto, claras=()):
    """CECEO de Jambo (27/11/2026): s -> z en el texto que va al TTS (solo réplicas de Jambo). El texto del guion («v») no se toca:
    subtítulos y control de audio siguen usando el original. «eso es una señora cosa» -> «ezo ez una zeñora coza»."""
    partes = re.split(r"(<[^>]*>)", texto)   # las marcas del TTS (<long pause>...) no se tocan
    def zz(t):   # 28/11/2026: las palabras CLARAS (nombres, palabra clave del episodio) no se cecean: «lentejas» salía «lenteas»
        return re.sub(r"\w+", lambda m: m.group(0) if _clara(m.group(0), claras) else m.group(0).replace("s", "z").replace("S", "Z"), t)
    return "".join(p if p.startswith("<") else zz(p) for p in partes)


# 28/11/2026 (orden del dueño «que no pase más»): 535 y 530 bloqueados porque «¡Que lo resuelva el Neo!» se oía «el mes» /
# «que lo insuva» y «lentejas» salía «lenteas». Las palabras CLARAS se protegen en todo el proceso: sin ceceo ni alargue, con
# una pausa antes del nombre al final de un grito, con orden expresa de articularlas despacio y, al cortar, se comprueba que
# Whisper las oye; si no, la réplica sale en informe.json/listo.json como «repetir» ANTES de mezclar el vídeo.
CLARAS_FIJAS = ["Neo", "Rosa", "Felipe", "Sindy", "Jambo", "Concha", "Neogest"]


def _clara(w, claras):
    return bool(claras) and _norm(w) in {_norm(c) for c in claras}


def claras_de(ep, pedido=None):
    """Palabras que tienen que oírse sí o sí: fijas + voz_gemini.json «claras» + pedido/episodio «claras» + palabras largas de la moraleja."""
    c = list(CLARAS_FIJAS) + list(CFG.get("claras") or []) + list((pedido or {}).get("claras") or []) + list(ep.get("claras") or [])
    c += [w for w in re.findall(r"\w+", ep.get("moraleja") or "") if len(w) >= 7]
    return list(dict.fromkeys(c))


def claras_en(frase, claras):
    return [w for w in re.findall(r"\w+", frase) if _clara(w, claras)]


def despejar(frase, claras):
    """Pausa (coma) antes de un nombre CLARO al final de una frase gritada: «resuelva el Neo!» -> «resuelva, el Neo!». Solo texto del TTS."""
    m = re.search(r"(\w)(\s+)((?:el|la|al|del)\s+)?(\w+)([.!?…]*)\s*$", frase)
    if m and _clara(m.group(4), claras) and "," not in frase[max(0, m.start() - 2):m.start(2) + 1]:
        return frase[:m.start(2)] + "," + frase[m.start(2):]
    return frase


# 29/11/2026: sin «half-voiced»/«murmur»/«low» a secas: empujaban a mascullar (run 46308674049: Whisper oía «Alouro Colantena, Fiamé Dospavo», 9/35 palabras)
EMO_JAMBO = {"normal": "casual, offhand, unhurried but clearly spoken", "seco": "deadpan, quiet, final, each word clear", "cansado": "tired, long sigh between phrases, words still clear",
             "ironia": "dry street sarcasm, slow, clearly articulated", "chulea": "cocky, streetwise, taking his time, clear diction", "susurra": "quiet conspiratorial voice, every word still clear"}
ARTICULA_JAMBO = "articulate every word completely and slowly, each word separated, no run-together words, no swallowed syllables"


ALARGUE, ALARGUE_COMA = 2, 0   # letras de la última vocal de cada frase de Jambo y de la vocal anterior a una coma (0 = no)


def alargar(texto, claras=()):
    """Jambo estira la última vocal de CADA frase (y, si ALARGUE_COMA, la de la palabra anterior a cada coma). Solo en el texto del TTS."""
    def una(f):
        if ALARGUE_COMA:
            f = re.sub(r"([aeiouáéíóú])([^aeiouáéíóú\s,]*),", lambda m: m.group(1) * ALARGUE_COMA + m.group(2) + ",", f, flags=re.I)
        m = re.search(r"([aeiouáéíóú])([^aeiouáéíóú\s]*)([.!?…]*)\s*$", f, re.I)
        ult = re.findall(r"\w+", f)
        if ult and _clara(ult[-1], claras):   # 28/11/2026: nunca se estira una palabra CLARA
            return f
        return f if not m else f[:m.start()] + m.group(1) * ALARGUE + m.group(2) + m.group(3)
    return " ".join(una(f) for f in frases(texto))


def frases(texto):
    return [f.strip() for f in re.findall(r"[^.!?…]+(?:[.!?…]+|$)", texto) if f.strip()]


def estilo(quien, emo, frase, claras=()):
    base = CFG["estilo_por_emo"].get(emo or "normal", CFG["estilo_por_emo"]["normal"])
    if frase.endswith("?") and emo not in ("pregunta", "sorpresa"):
        base = "questioning, " + base
    elif frase.count("!") and emo in ("normal", "seco", "cansado", "susurra") and quien != "neo":
        base = "sudden loud burst, " + base
    if quien in LENTOS_QUIEN:   # nunca «fast» para Jambo: se altera, pero sigue arrastrando
        base = base.replace(", fast", ", agitated but still drawling").replace("hurried", "agitated")
    if quien == "jambo":   # Jambo nunca suena plano: cada emoción con su cante (27/11/2026)
        base = EMO_JAMBO.get(emo or "normal", base)
    car = CARACTER.get(quien, "")
    if claras:   # nada de «fast» en la frase que lleva la palabra clara
        base = re.sub(r",?\s*\bfast\b", "", base).strip(", "); car = re.sub(r",?\s*\bfast\b", "", car).strip(", ")
    partes = [car, base]
    if claras:   # 28/11/2026: frase con nombre o palabra clave = sin prisa y vocalizándola
        partes.append("say " + " and ".join(f"'{w}'" for w in claras) + " slowly, loud and crystal clear, fully articulated, never swallowed")
    elif quien not in LENTOS_QUIEN:
        partes.append(RITMO)
    if quien == "jambo":   # 29/11/2026: articulación pedida SIEMPRE (primer intento y reintentos), sin cambiar la voz ni el personaje
        partes.append(ARTICULA_JAMBO)
    return ", ".join(p for p in partes if p)


def fusionar(pedido):
    """Todos los episodios del pedido como uno solo: así cada personaje gasta UNA petición por pedido (no por episodio)."""
    escenas = []
    for ep in pedido["episodios"]:
        for i, e in enumerate(ep["escenas"]):
            escenas.append({**e, "_n": ep["slug"][:3], "_i": i, "_claras": claras_de(ep, pedido)})
    return {"slug": "lote", "escenas": escenas}


# 29/11/2026 (DIRECTIVA §6 punto 2): Neo va con ElevenLabs Johnny (render --final en el estudio); no se le pide audio a Gemini
# (gastaba cuota gratuita y se descartaba). NEO_VOZ=gemini lo devuelve al comportamiento anterior (mismo interruptor que gen_episodios.py).
NEO_ELEVEN = os.environ.get("NEO_VOZ", "elevenlabs") == "elevenlabs"


def lineas_de(ep, quien):
    return [(i, e) for i, e in enumerate(ep["escenas"]) if e.get("h") == quien and e.get("v")]


def _pedir(pool, hueco, clave, voz, modelo, cuerpo, n_frases, out, n, quien):
    """Una petición de TTS con la clave `hueco`. Devuelve info (con «clave»: número de hueco, nunca la clave). Si info trae «rotar», esa clave
    no sirve (cuota, inválida o no ve la voz) y toca probar la siguiente. Reintenta los 5xx y el límite por minuto como antes."""
    info = None
    for intento in range(2):
        req = urllib.request.Request(f"{API}/models/{modelo}:generateContent", data=json.dumps(cuerpo).encode(), method="POST",
                                     headers={"x-goog-api-key": clave, "Content-Type": "application/json"})
        try:
            RITMO_TTS.esperar()
            with urllib.request.urlopen(req, timeout=240) as r:
                resp = json.loads(r.read())
            ps = (((resp.get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
            datos = [p.get("inlineData") or p.get("inline_data") for p in ps]; datos = [d["data"] for d in datos if d and d.get("data")]
            pool.gastar(hueco)
            if not datos:
                return {"modelo": modelo, "clave": hueco, "error": "respuesta sin audio: " + GC.redactar(json.dumps(resp)[:300], pool.presentes)}
            pcm = b""
            for d in datos:
                raw = base64.b64decode(d); pcm += raw[44:] if raw[:4] == b"RIFF" else raw
            wav = (b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 24000, 48000, 2, 16) + b"data" + struct.pack("<I", len(pcm)) + pcm)
            open(f"{out}/{n}_{quien}.wav", "wb").write(wav)
            return {"modelo": modelo, "voz": voz, "clave": hueco, "archivo": f"{n}_{quien}.wav", "segundos": round(len(pcm) / 48000, 2), "frases": n_frases}
        except urllib.error.HTTPError as e:
            msg = GC.redactar(e.read().decode("utf-8", "replace")[:500], pool.presentes); tipo = GC.clasificar_error(e.code, msg)
            info = {"modelo": modelo, "voz": voz, "clave": hueco, "http": e.code, "error": msg}
            if tipo == "temporal" and intento == 0:
                time.sleep(15); continue
            if tipo == "cuota_minuto" and intento == 0:
                # 28/11/2026: el plan gratuito también limita a 3 peticiones por MINUTO; Neo se quedó sin voz por esto
                time.sleep(65); info = None; continue
            if tipo in ("cuota_dia", "cuota_minuto"):
                pool.cuota_agotada(hueco, modelo); info["rotar"] = True
            elif tipo == "invalida":
                pool.invalida(hueco); info["rotar"] = True
            elif tipo == "voz":
                pool.voz_no_disponible(hueco, voz); info["rotar"] = True
            elif e.code in (400, 403, 404):
                info["rotar"] = True   # error de petición que podría ser de esa clave/proyecto: se prueba la siguiente (no cuesta cuota)
            print(f"clave {hueco}: HTTP {e.code} ({tipo}) con {modelo}", flush=True)
            return info
        except Exception as e:
            return {"modelo": modelo, "clave": hueco, "error": GC.redactar(f"{type(e).__name__}: {e}", pool.presentes)[:300]}
    return info or {"modelo": modelo, "clave": hueco, "error": "sin respuesta"}


def generar(pedido, out):
    modelos = pedido.get("modelos") or CFG["modelos"]; todo_bien = True
    pool = GC.Pool(modelos)
    if not pool.hay_claves():
        print("generar: sin GEMINI_API_KEY (ni GEMINI_API_KEY_2..10) en el entorno", flush=True); return 1
    _hueco0, clave = pool.primera()   # diseñar voces no gasta cuota de peticiones: basta una clave
    # "muestras": [{clave, genero, descripcion}] = solo diseñar voces candidatas y guardar la muestra que devuelve el
    # diseño (no gasta la cuota diaria de voz). Con "sin_generar": true no se pide ninguna réplica.
    if pedido.get("muestras"):
        hechas = {}
        for m in pedido["muestras"]:
            cuerpo_v = {"store": True, "voice": {"model": "gemini-3.8-flash-tts", "type": "prompted", "display_name": "Jambo-serie · " + m["clave"],
                                                 "gender": m["genero"], "language_code": "es-ES", "prompted": {"input": m["descripcion"]}}}
            req = urllib.request.Request(f"{API}/voices", data=json.dumps(cuerpo_v).encode(), method="POST", headers={"x-goog-api-key": clave, "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=240) as r:
                    rv = json.loads(r.read())
                au = rv.get("sample_audio") or rv.get("sampleAudio") or {}
                if au.get("data"):
                    open(f"{out}/muestra_{m['clave']}.wav", "wb").write(base64.b64decode(au["data"]))
                hechas[m["clave"]] = rv.get("id")
            except urllib.error.HTTPError as e:
                hechas[m["clave"]] = "ERROR " + e.read().decode("utf-8", "replace")[:300]
            except Exception as e:
                hechas[m["clave"]] = f"ERROR {type(e).__name__}: {e}"[:300]
            print("muestra", m["clave"], hechas[m["clave"]], flush=True); time.sleep(3)
        json.dump(hechas, open(f"{out}/muestras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if pedido.get("sin_generar"):
        return 0
    for ep in [fusionar(pedido)]:
        n = "lote"; plan = {"slug": ep["slug"], "personajes": {}}
        quienes = [q for q in dict.fromkeys(e["h"] for e in ep["escenas"] if e.get("h"))]

        def una(quien):
            """Una petición TTS de un personaje (todas sus réplicas). Devuelve None si no toca pedirla, o info (dict) del resultado."""
            if pedido.get("solo") and quien not in pedido["solo"]:
                return None
            if quien == "neo" and NEO_ELEVEN:
                return None
            if not lineas_de(ep, quien):   # 28/11/2026: sin réplicas (p. ej. en una reparación) no se gasta petición
                return None
            candidatas = list((pedido.get("voces") or {}).get(quien) or [])
            d = (pedido.get("disenar") or {}).get(quien)
            if d:   # voz nueva a partir de una descripción (no gasta la cuota de peticiones de voz)
                cuerpo_v = {"store": True, "voice": {"model": "gemini-3.8-flash-tts", "type": "prompted", "display_name": d.get("nombre") or f"Jambo-serie · {quien} v2",
                                                     "gender": d["genero"], "language_code": "es-ES", "prompted": {"input": d["descripcion"]}}}
                req = urllib.request.Request(f"{API}/voices", data=json.dumps(cuerpo_v).encode(), method="POST", headers={"x-goog-api-key": clave, "Content-Type": "application/json"})
                try:
                    with urllib.request.urlopen(req, timeout=240) as r:
                        rv = json.loads(r.read())
                    m = rv.get("sample_audio") or rv.get("sampleAudio") or {}
                    if m.get("data"):
                        open(f"{out}/{n}_diseno_{quien}.wav", "wb").write(base64.b64decode(m["data"]))
                    plan.setdefault("disenadas", {})[quien] = rv.get("id"); candidatas.insert(d.get("orden", 0), rv.get("id"))
                except urllib.error.HTTPError as e:
                    plan.setdefault("disenadas", {})[quien] = "ERROR " + e.read().decode("utf-8", "replace")[:300]
                except Exception as e:
                    plan.setdefault("disenadas", {})[quien] = f"ERROR {type(e).__name__}: {e}"[:300]
            candidatas = [c for c in candidatas if c] + [CFG["voces"].get(quien)]
            voz = candidatas[0]
            if not voz:
                plan["personajes"][quien] = {"error": "sin voz diseñada"}; return plan["personajes"][quien]
            partes = []; estricto = quien in set(pedido.get("estricto") or [])
            for k, (i, e) in enumerate(lineas_de(ep, quien)):
                texto = e.get("voz_tts") or e["v"]; cl = e.get("_claras") or CLARAS_FIJAS
                if quien == "jambo":   # 27/11/2026: ceceo solo en el texto que va al TTS; «v» (subtítulos, control) queda intacto
                    texto = ceceo(texto, cl)
                    texto = alargar(texto, cl)
                for j, f in enumerate(frases(texto)):
                    f = despejar(f, cl)
                    st = estilo(quien, e.get("emo"), f, claras_en(f, cl))
                    if estricto:   # 29/11/2026: SOLO en reintentos de réplicas que ya fallaron el control: dice el texto tal cual, palabra por palabra
                        st += ", read exactly the written text word by word, do not add, skip or change any word, articulate every word"
                        if quien == "jambo":
                            st += ", speak even slower than before, pronounce each syllable of each word distinctly"
                    partes.append({"text": ("<long pause> " if k and j == 0 else "") + f, "speech_metadata": {"style": st}})
            cuerpo = {"contents": [{"role": "user", "parts": partes}],
                      "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": voz}}}}
            info = None
            # 30/11/2026: las claves rotan DENTRO de cada (voz, modelo): mismo modelo y misma voz con cualquier clave (el timbre no cambia).
            # Cuota agotada / clave inválida / clave que no ve la voz -> se pasa a la siguiente clave; nunca a otra voz de otro motor.
            for voz, modelo in [(v_, m_) for v_ in dict.fromkeys(candidatas) for m_ in modelos]:
                cuerpo["generationConfig"]["speechConfig"]["voiceConfig"]["voice"] = voz
                probadas = set()
                while True:
                    sig = pool.siguiente(voz, modelo, probadas)
                    if not sig:
                        break
                    probadas.add(sig[0])
                    info = _pedir(pool, sig[0], sig[1], voz, modelo, cuerpo, len(partes), out, n, quien)
                    if info.get("archivo") or not info.pop("rotar", False):
                        break
                if info and info.get("archivo"):
                    break
            if info is None and pool.hay_claves() and not GC.hay_cuota(pool.estado, pool.presentes):
                info = {"http": 429, "error": "todas las claves de Gemini sin cuota hoy"}
            info = info or {"error": "sin respuesta"}
            print(quien, json.dumps(info, ensure_ascii=False)[:400], flush=True)
            return info

        # 29/11/2026 (acelerar sin gastar más): los personajes se piden A LA VEZ (máx. 5 hilos). El ritmo lo marca RITMO_TTS (3 peticiones/min del
        # plan gratuito: las 3 primeras salen ya, las demás esperan hueco), el contador por clave (gemini_gasto.json) lo escribe generar() al terminar (GC.Pool; 1 petición por personaje)
        # y cada hilo escribe solo su lote_<quien>.wav. Mismo texto, voces y modelos; el resultado se une en el orden de siempre.
        hilos = max(1, min(int(os.environ.get("VOCES_HILOS_TTS") or 5), len(quienes) or 1))
        if hilos == 1:
            res = [una(q) for q in quienes]
        else:
            with concurrent.futures.ThreadPoolExecutor(max_workers=hilos) as ex:
                res = list(ex.map(una, quienes))
        for q, info in zip(quienes, res):
            if info is None:
                continue
            plan["personajes"][q] = info; todo_bien = todo_bien and bool(info.get("archivo"))
        plan["claves"] = pool.resumen()   # solo números de hueco, nunca claves
        json.dump(plan, open(f"{out}/plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    pool.guardar()   # contador por clave (equipo/control/gemini_gasto.json): único sitio que lo escribe
    return 0 if todo_bien else 1


# ----------------------------------------------------------------------------------------------- cortar
def _norm(w):
    w = unicodedata.normalize("NFD", w.lower()); w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9ñ]", "", w)


def _norm_ceceo(w):
    """Como _norm pero sin distinguir s/z/c(e,i): Whisper oye «ezo» donde el guion dice «eso» (ceceo de Jambo, 27/11/2026)."""
    return re.sub(r"c(?=[ei])", "s", _norm(w)).replace("z", "s")


def _palabras(texto):
    texto = re.sub(r"<[^>]+>", " ", texto)
    return [w for w in texto.split() if _norm(w)]


def _kw_whisper(wm):
    """Mismo contexto que el control final (control_audio.transcribir): SOLO nombres de personaje y de apps (lexico_control.json
    «contexto_whisper»), nunca el guion. Sin él Whisper oye «Cindy» por «Sindy» y «Concha Quetón» como cualquier cosa (29/11/2026)."""
    try:
        import inspect
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import control_audio as ca0
        ctx = str(ca0.LEXICO.get("contexto_whisper") or "").strip()
        if not ctx:
            return {}
        return {"hotwords": ctx} if "hotwords" in inspect.signature(wm.transcribe).parameters else {"initial_prompt": ctx}
    except Exception:
        return {}


def _hilos_whisper(n_personajes):
    """Hilos de corte/verificación a la vez: min(personajes, núcleos, memoria). Memoria: los modelos se comparten entre hilos, cada hilo extra solo
    añade ~0,5 GB de activaciones/audio; se deja un mínimo de 3 GB para los modelos y el sistema. Env VOCES_HILOS_WHISPER fuerza el valor."""
    v = os.environ.get("VOCES_HILOS_WHISPER")
    if v:
        return max(1, int(v))
    try:
        libre = next(int(l.split()[1]) for l in open("/proc/meminfo") if l.startswith("MemAvailable")) / 1048576
    except Exception:
        libre = 8.0
    return max(1, min(n_personajes, os.cpu_count() or 1, int((libre - 3) / 0.5)))


def cortar(pedido, out, modelo_whisper=None):
    import numpy as np
    from faster_whisper import WhisperModel
    modelo_whisper = modelo_whisper or os.environ.get("VOCES_WHISPER", "small")
    # 29/11/2026 (acelerar sin cambiar decisiones): los personajes se cortan y verifican A LA VEZ en hilos. faster-whisper/ctranslate2 suelta el GIL
    # al transcribir y UN solo modelo cargado atiende varios hilos (num_workers; los pesos se comparten, no se duplican: small ~0,5 GB + medium ~1,5 GB
    # aunque haya 4 hilos). Los cpu_threads se reparten entre los hilos (4 núcleos en ubuntu-latest público). Cada personaje tiene su propio
    # wav, sus mp3 y su informe; se unen luego en el MISMO orden que en secuencial. VOCES_HILOS_WHISPER=1 = secuencial exacto de antes.
    ep0 = fusionar(pedido); quienes = [q for q in dict.fromkeys(e["h"] for e in ep0["escenas"] if e.get("h") and e.get("v")) if not (q == "neo" and NEO_ELEVEN)]
    hilos = _hilos_whisper(len(quienes))
    kwm = {"device": "cpu", "compute_type": "int8"}
    if hilos > 1:
        kwm.update(cpu_threads=max(1, (os.cpu_count() or 4) // hilos), num_workers=hilos)
    ff = os.environ.get("FFMPEG", "ffmpeg"); wm = WhisperModel(modelo_whisper, **kwm); ok = True; kw_w = _kw_whisper(wm)
    # 29/11/2026: la COMPROBACIÓN (¿dice el guion?) usa el mismo modelo que el control final (control_audio.transcribir, medium); la primera pasada
    # sobre el lote solo sirve para localizar y cortar (small basta y es ~3x más rápido).
    mc = os.environ.get("VOCES_WHISPER_CHECK", os.environ.get("CONTROL_WHISPER", "medium"))
    wc = wm if mc == modelo_whisper else WhisperModel(mc, **kwm); kw_c = _kw_whisper(wc)
    for ep in [fusionar(pedido)]:
        n = "lote"; manifiesto = {}; informe = {}
        def proc(quien):
            informe = {}; manifiesto = {}; ok = True
            if quien == "neo" and NEO_ELEVEN:
                return None   # su voz sale de ElevenLabs en el render
            wav = f"{out}/{n}_{quien}.wav"; ls = lineas_de(ep, quien)
            nz = _norm_ceceo if quien == "jambo" else _norm   # Jambo cecea: se alinea sin distinguir s/z/c(e,i)
            if not os.path.exists(wav):
                informe[quien] = "falta el audio"; ok = False; return informe, manifiesto, ok
            raw = subprocess.run([ff, "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
            x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768; total = len(x) / 16000
            segs, _ = wm.transcribe(x, language="es", word_timestamps=True, **kw_w)
            rec = [(w.word, w.start, w.end) for s in segs for w in s.words if _norm(w.word)]
            esp = [(k, w) for k, (_, e) in enumerate(ls) for w in _palabras(e["v"])]
            sm = difflib.SequenceMatcher(None, [nz(w) for _, w in esp], [nz(w) for w, _, _ in rec], autojunk=False)
            t = [None] * len(esp)
            for a, b, size in sm.get_matching_blocks():
                for d in range(size):
                    t[a + d] = (rec[b + d][1], rec[b + d][2])
            casadas = sum(1 for v in t if v); informe[quien] = {"palabras": len(esp), "casadas": casadas, "oido": " ".join(w.strip() for w, _, _ in rec)}
            # límites de cada réplica: del primer al último tiempo conocido; los cortes van en mitad del hueco entre réplicas
            lim = []
            for k in range(len(ls)):
                ts = [v for (kk, _), v in zip(esp, t) if kk == k and v]
                lim.append((min(a for a, _ in ts), max(b for _, b in ts)) if ts else None)
            # 29/11/2026: una réplica que no aparece en el audio se marca «repetir» y NO tira las demás del personaje (se guardan por separado)
            loc = [k for k in range(len(ls)) if lim[k] is not None]
            for k in range(len(ls)):
                if lim[k] is None:
                    e = ls[k][1]; ok = False
                    informe.setdefault("repetir", []).append({"replica": f"{e['_n']}_{e['_i']}", "quien": quien, "frase": e["v"], "no_se_oye": _palabras(e["v"]), "sobra": [],
                                                             "oido": "", "motivo": "réplica no localizada en el audio"})
                    print("REPETIR", e["_n"], e["_i"], quien, "no localizada", flush=True)
            if not loc:
                informe[quien]["error"] = "ninguna réplica se ha localizado en el audio"; return informe, manifiesto, ok
            cortes = [0.0] + [(lim[loc[j]][1] + lim[loc[j + 1]][0]) / 2 for j in range(len(loc) - 1)] + [total]
            env = np.sqrt(np.convolve(x ** 2, np.ones(320) / 320, mode="same")); umbral = max(env.max() * 0.03, 1e-4)
            for jj, k in enumerate(loc):
                i, e = ls[k]
                a, b = int(cortes[jj] * 16000), int(cortes[jj + 1] * 16000); activos = np.nonzero(env[a:b] > umbral)[0]
                ini = max(cortes[jj], (a + activos[0]) / 16000 - 0.06) if len(activos) else lim[k][0]
                fin = min(cortes[jj + 1], (a + activos[-1]) / 16000 + 0.12) if len(activos) else lim[k][1]
                ini = min(ini, lim[k][0]); fin = max(fin, lim[k][1])
                pal = [(w, v) for (kk, w), v in zip(esp, t) if kk == k]
                seg = x[int(ini * 16000):int(fin * 16000)].copy(); quitar = []
                # "quitar": [[a, b], ...] = palabras (índices, ambos incluidos) que se eliminan del audio ya grabado
                for qa, qb in sorted(e.get("quitar") or [], reverse=True):
                    ta = max(v[1] for _, v in pal[:qa] if v) + 0.08 if qa and any(v for _, v in pal[:qa]) else ini
                    tb = min(v[0] for _, v in pal[qb + 1:] if v) - 0.06 if any(v for _, v in pal[qb + 1:]) else fin
                    quitar.append((ta, tb)); pal = pal[:qa] + pal[qb + 1:]
                for ta, tb in quitar:   # de atrás hacia delante: los índices anteriores no se mueven
                    seg = np.concatenate([seg[:max(0, int((ta - ini) * 16000))], seg[max(0, int((tb - ini) * 16000)):]])
                # pausas internas: ninguna pasa de PAUSA_MAX (retención)
                ev = np.sqrt(np.convolve(seg ** 2, np.ones(320) / 320, mode="same")); callado = ev < max(ev.max() * 0.025, 1e-4)
                trozos = []; q0 = 0; maxm = int(PAUSA_MAX.get(quien, PAUSA_MAX[None]) * 16000)
                while q0 < len(seg):
                    q1 = q0
                    while q1 < len(seg) and callado[q1] == callado[q0]:
                        q1 += 1
                    trozos.append(seg[q0:q1] if not callado[q0] or q1 - q0 <= maxm else np.concatenate([seg[q0:q0 + maxm // 2], seg[q1 - maxm // 2:q1]])); q0 = q1
                seg = np.concatenate(trozos); dur = len(seg) / 16000
                objetivo = PAL_S.get(quien, PAL_S[None]); pps = len(pal) / max(dur, 0.1)
                tempo = 1.0 if pps >= objetivo else min(TEMPO_MAX.get(quien, TEMPO_MAX[None]), objetivo / pps)
                # el corte se hace sobre el wav original (24 kHz) con los mismos instantes, para no perder calidad
                mp3 = f"{out}/{e['_n']}_{e['_i']}.mp3"
                alta = np.frombuffer(subprocess.run([ff, "-v", "error", "-ss", f"{ini:.3f}", "-t", f"{fin - ini:.3f}", "-i", wav, "-ac", "1", "-ar", "48000", "-f", "s16le", "-"],
                                                    capture_output=True).stdout, np.int16).astype(np.float32) / 32768
                for ta, tb in quitar:
                    alta = np.concatenate([alta[:max(0, int((ta - ini) * 48000))], alta[max(0, int((tb - ini) * 48000)):]])
                ea = np.sqrt(np.convolve(alta ** 2, np.ones(960) / 960, mode="same")); ca = ea < max(ea.max() * 0.025, 1e-4); tz = []; q0 = 0; mm = maxm * 3
                while q0 < len(alta):
                    q1 = q0
                    while q1 < len(alta) and ca[q1] == ca[q0]:
                        q1 += 1
                    tz.append(alta[q0:q1] if not ca[q0] or q1 - q0 <= mm else np.concatenate([alta[q0:q0 + mm // 2], alta[q1 - mm // 2:q1]])); q0 = q1
                alta = np.concatenate(tz)
                subprocess.run([ff, "-v", "error", "-y", "-f", "s16le", "-ar", "48000", "-ac", "1", "-i", "-", "-af",
                                f"afade=t=in:d=0.02,atempo={tempo:.3f},loudnorm=I=-17:TP=-2:LRA=11", "-ac", "1", "-ar", "44100", "-b:a", "128k", mp3],
                               input=(np.clip(alta, -1, 1) * 32767).astype(np.int16).tobytes(), check=True)
                # tiempos de palabra medidos sobre el mp3 FINAL (segunda pasada de Whisper, solo esa réplica)
                fin_raw = subprocess.run([ff, "-v", "error", "-i", mp3, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
                y = np.frombuffer(fin_raw, np.int16).astype(np.float32) / 32768; real = len(y) / 16000
                s2, _ = wc.transcribe(y, language="es", word_timestamps=True, **kw_c); r2 = [(w.word, w.start, w.end) for sg in s2 for w in sg.words if _norm(w.word)]
                m2 = difflib.SequenceMatcher(None, [nz(w) for w, _ in pal], [nz(w) for w, _, _ in r2], autojunk=False); tiempos = [None] * len(pal)
                for a_, b_, size in m2.get_matching_blocks():
                    for d in range(size):
                        tiempos[a_ + d] = (r2[b_ + d][1], r2[b_ + d][2])
                j = 0
                while j < len(tiempos):
                    if tiempos[j] is None:
                        h = j
                        while h < len(tiempos) and tiempos[h] is None:
                            h += 1
                        t0 = tiempos[j - 1][1] if j else 0.03; t1 = tiempos[h][0] if h < len(tiempos) else real - 0.05; paso = max(t1 - t0, 0.05) / (h - j)
                        for q in range(j, h):
                            tiempos[q] = (t0 + paso * (q - j), t0 + paso * (q - j + 1))
                        j = h
                    else:
                        j += 1
                words = [{"w": w.strip(".,;:¡!¿?…«»"), "s": round(max(0, s_), 3), "e": round(min(max(en, s_ + 0.05), real), 3)} for (w, _), (s_, en) in zip(pal, tiempos)]
                oido = " ".join(w.strip() for w, _, _ in r2); oidas = {nz(w) for w, _, _ in r2}
                try:   # claras: coincidencia exacta, pero «Sindy»/«Cindy» suenan igual (misma clave fonética, sin distancia)
                    import control_audio as ca0; fon = ca0._fon
                except Exception:
                    fon = lambda w: w
                oidas_f = {fon(o) for o in oidas}
                faltan = [w for w in claras_en(e["v"], e.get("_claras") or CLARAS_FIJAS) if nz(w) not in oidas and fon(nz(w)) not in oidas_f]
                try:   # 28/11/2026: el MISMO comparador que usa Calidad (control_audio.py), réplica a réplica, antes de mezclar
                    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import control_audio as ca_
                    f_, s_ = ca_.verificar_replica(" ".join(w for w, _ in pal), oido, es_jambo=(quien == "jambo"))
                except Exception as ex_:
                    f_, s_ = [], []; print("aviso: control_audio no disponible:", ex_)
                s_ = [w for w in s_ if _norm(w) not in INTERJ]
                try:   # «Handa» por «Manda»: a una letra de una palabra de la réplica = error de Whisper, no de la voz
                    s_ = [w for w in s_ if not any(ca_._distancia(ca_._fon(_norm(w)), ca_._fon(_norm(x))) <= 1 for x, _ in pal)]
                except Exception:
                    pass   # una interjección suelta de más («¡Ah!», «vale») no es un fallo
                if faltan or f_ or s_:   # 28/11/2026: no se oye bien -> esta réplica se repite (reparar) antes de mezclar
                    informe.setdefault("repetir", []).append({"replica": f"{e['_n']}_{e['_i']}", "quien": quien, "frase": e["v"],
                                                             "no_se_oye": list(dict.fromkeys(faltan + f_)), "sobra": s_, "oido": oido})
                    print("REPETIR", e["_n"], e["_i"], quien, faltan + f_, s_, flush=True)
                manifiesto.setdefault(e["_n"], {})[f"{e['_n']}_{e['_i']}"] = {"quien": quien, "archivo": os.path.basename(mp3), "duration": round(real, 3), "words": words, "tempo": round(tempo, 3),
                                          "pal_s": round(len(pal) / real, 2), "texto": " ".join(w for w, _ in pal), "oido": " ".join(w.strip() for w, _, _ in r2)}
            return informe, manifiesto, ok

        if hilos == 1:
            res = [proc(q) for q in quienes]
        else:
            with concurrent.futures.ThreadPoolExecutor(max_workers=hilos) as ex:
                res = list(ex.map(proc, quienes))
        for r_ in res:   # unión en el orden de personajes de siempre (mismo informe.json y mismos manifiestos que en secuencial)
            if r_ is None:
                continue
            inf_l, man_l, ok_l = r_; ok = ok and ok_l
            for k_, v_ in inf_l.items():
                if k_ == "repetir":
                    informe.setdefault("repetir", []).extend(v_)
                else:
                    informe[k_] = v_
            for nn_, mm_ in man_l.items():
                manifiesto.setdefault(nn_, {}).update(mm_)
        for nn, mm in manifiesto.items():
            json.dump(mm, open(f"{out}/{nn}_voces.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(informe, open(f"{out}/informe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for q, v in informe.items():
            print(q, json.dumps(v, ensure_ascii=False)[:500])
    return 0 if ok else 1


INTERJ = set()   # 28/11/2026: Calidad cuenta también «¡Ah!» de más; no se perdona ninguna palabra sobrante


def preparar(pedido, out):
    """28/11/2026: pedido con «reparar»: {"base": <URL de un voces.tar anterior>, "replicas": ["530_6", ...]} = no se genera el lote
    entero: se baja el tar, se marcan esas réplicas para repetir y solo se piden ellas (una petición por personaje afectado)."""
    rep = pedido.get("reparar")
    if not rep:
        return 0
    import tarfile
    urllib.request.urlretrieve(rep["base"], f"{out}/base.tar")
    with tarfile.open(f"{out}/base.tar") as t:
        t.extractall(out)
    json.dump({"repetir": [{"replica": r} for r in rep["replicas"]]}, open(f"{out}/informe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(f"{out}/solo_reparar", "w").write("1"); print("preparar: base", rep["base"], "réplicas", rep["replicas"])
    return 0


def reparar(pedido, out, rondas=2):
    """28/11/2026 (orden del dueño «que no pase más»): repite SOLO las réplicas de informe.json → «repetir» y las de los personajes sin
    audio (p. ej. un 429), hasta 2 rondas. Cada ronda gasta una petición por personaje afectado. Las réplicas nuevas sustituyen a las
    viejas en <n>_voces.json; si una sigue mal, queda en «repetir» y el episodio NO se mezcla (LEEME del estudio)."""
    import shutil
    for r in range(1, rondas + 1):
        inf = json.load(open(f"{out}/informe.json", encoding="utf-8"))
        malas = {x["replica"] for x in inf.get("repetir") or []}
        sin_audio = {q for q, v in inf.items() if q != "repetir" and (isinstance(v, str) or (isinstance(v, dict) and v.get("error")))}
        if not malas and not sin_audio:
            print("reparar: nada que repetir"); return 0
        print(f"reparar ronda {r}: réplicas {sorted(malas)} · personajes sin audio {sorted(sin_audio)}", flush=True)
        sub = json.loads(json.dumps(pedido)); sub.pop("solo", None); sub.pop("disenar", None); sub.pop("muestras", None)
        for ep in sub["episodios"]:
            for i, e in enumerate(ep["escenas"]):
                if f"{ep['slug'][:3]}_{i}" not in malas and e.get("h") not in sin_audio:
                    e.pop("v", None)   # sin «v» la réplica ni se pide ni se corta; el índice de escena se conserva
        d = f"{out}/ronda{r}"; os.makedirs(d, exist_ok=True)
        generar(sub, d)
        try:
            cortar(sub, d)
        except Exception as ex:
            print("reparar: corte fallido", ex); continue
        inf2 = json.load(open(f"{d}/informe.json", encoding="utf-8")); malas2 = {x["replica"] for x in inf2.get("repetir") or []}
        hechas = set()
        for nn in sorted({ep["slug"][:3] for ep in pedido["episodios"]}):
            if not os.path.exists(f"{d}/{nn}_voces.json"):
                continue
            nuevo = json.load(open(f"{d}/{nn}_voces.json", encoding="utf-8")); bp = f"{out}/{nn}_voces.json"
            base = json.load(open(bp, encoding="utf-8")) if os.path.exists(bp) else {}
            for k, v in nuevo.items():
                if k in malas2 and k in base:
                    continue   # la nueva sigue mal y había una vieja: se queda la vieja y sigue en «repetir»
                shutil.copy(f"{d}/{v['archivo']}", f"{out}/{v['archivo']}"); base[k] = v; hechas.add(k)
            json.dump(base, open(bp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for q, v in inf2.items():
            if q != "repetir" and isinstance(v, dict) and not v.get("error"):
                inf[q] = v
        inf["repetir"] = [x for x in inf.get("repetir") or [] if x["replica"] not in hechas] + [x for x in inf2.get("repetir") or [] if x["replica"] in hechas]
        inf.setdefault("rondas", []).append({"ronda": r, "repetidas": sorted(malas), "sin_audio": sorted(sin_audio), "siguen_mal": sorted(malas2)})
        json.dump(inf, open(f"{out}/informe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    inf = json.load(open(f"{out}/informe.json", encoding="utf-8"))
    return 0 if not inf.get("repetir") else 1


def empaquetar(pedido, out):
    """Mete los mp3 y los <n>_voces.json en voces.tar y, si hay ZERNIO_API_KEY, lo sube a una URL pública temporal para
    que el sandbox del estudio lo baje con curl (el repo es privado). Escribe listo.json con la URL."""
    import tarfile, glob
    ns = sorted({ep["slug"][:3] for ep in pedido["episodios"]}); ruta = f"{out}/voces.tar"; listo = {"episodios": ns, "url": None}
    with tarfile.open(ruta, "w") as tar:
        for nn in ns:
            for f in sorted(glob.glob(f"{out}/{nn}_[0-9]*.mp3")) + glob.glob(f"{out}/{nn}_voces.json"):
                tar.add(f, arcname=os.path.basename(f))
    listo["archivos"] = len(tarfile.open(ruta).getnames())
    try:   # 28/11/2026: si alguna palabra clara no se oyó, queda a la vista en el resumen del workflow
        listo["repetir"] = json.load(open(f"{out}/informe.json", encoding="utf-8")).get("repetir") or []
    except Exception:
        pass
    clave = os.environ.get("ZERNIO_API_KEY")
    if clave and listo["archivos"]:
        try:
            req = urllib.request.Request("https://zernio.com/api/v1/media/presign", data=json.dumps({"filename": f"voces_{'_'.join(ns)}.mp3", "contentType": "audio/mpeg"}).encode(),
                                         method="POST", headers={"Authorization": "Bearer " + clave, "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                pre = json.loads(r.read())
            put = urllib.request.Request(pre["uploadUrl"], data=open(ruta, "rb").read(), method="PUT", headers={"Content-Type": "audio/mpeg"})
            with urllib.request.urlopen(put, timeout=300):
                pass
            listo["url"] = pre["publicUrl"]
        except Exception as e:
            listo["error"] = f"{type(e).__name__}: {e}"[:300]
    json.dump(listo, open(f"{out}/listo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(json.dumps(listo, ensure_ascii=False))
    return 0 if listo["archivos"] else 1


if __name__ == "__main__":
    modo, ruta, salida = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(salida, exist_ok=True)
    ped = json.load(open(ruta, encoding="utf-8"))
    sys.exit({"preparar": preparar, "generar": generar, "cortar": cortar, "reparar": reparar, "empaquetar": empaquetar}[modo](ped, salida))
