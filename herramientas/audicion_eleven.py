#!/usr/bin/env python3
"""Audición de voces de ElevenLabs como RESPALDO de los personajes (04/12/2026, orden del dueño: gastar el saldo del ciclo del 14 al 14).

SOLO AUDICIÓN: no activa nada en los episodios. Rosa, Felipe, Sindy y el Pintas siguen con sus voces de Gemini hasta que el dueño elija de oído.
  1. Lista las voces de la cuenta (/v1/voices) y de la biblioteca compartida (/v1/shared-voices) y se queda con las de español de España.
  2. Elige 3 candidatas por personaje (rosa, felipe, sindy, jambo) puntuando su ficha frente a la descripción de equipo/serie_jambo.md §5 y equipo/voz_gemini.json.
  3. (05/12/2026: también Concha) Genera con cada candidata LA MISMA réplica de prueba del personaje (réplicas reales de cola/562 y cola/569). Para el Pintas se aplica el mismo
     tratamiento de texto que el repo (ceceo y alargue de voces_gemini.py, solo en el texto del TTS).
  4. Escribe los mp3 (rosa_1_<voz>.mp3 …) y audicion.json en la carpeta de salida; el workflow los sube a la release «audicion-eleven».
  5. Apunta el gasto en el contador (render/eleven_gasto.mjs sumar audicion N). Tope duro: 1.500 caracteres.
Uso: audicion_eleven.py <salida> [--seco]     (--seco: solo lista y elige, sin generar ni gastar; necesita ELEVENLABS_API_KEY)
"""
import json, os, re, subprocess, sys, unicodedata, urllib.error, urllib.parse, urllib.request

HERR = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(HERR)
API = "https://api.elevenlabs.io"
TOPE_CARACTERES = 1500
MODELO = "eleven_multilingual_v2"
AJUSTES = {"stability": 0.4, "similarity_boost": 0.75, "style": 0.35, "use_speaker_boost": True}   # los mismos que Neo (render/estudio/scripts/eleven_neo.mjs)

# Réplicas reales de los guiones 562 y 569 (60-90 caracteres), la misma para las tres candidatas de cada personaje.
REPLICAS = {
    "rosa": {"texto": "No me consta ningún radiador. Y si existe, es una herencia recibida.", "fuente": "cola/562_jambo_termostato_grados_congelados (Rosa, enfado)"},
    "felipe": {"texto": "Lo vi en un vídeo: el frío conserva. Por eso los pobres duramos tanto.", "fuente": "cola/562_jambo_termostato_grados_congelados (Felipe, chulea)"},
    "sindy": {"texto": "Yo ya no tirito, Felipe: vibro. Me llaman al móvil y ni lo noto.", "fuente": "cola/562_jambo_termostato_grados_congelados (Sindy, ironía)"},
    "concha": {"texto": "Eso lo arreglamos la semana que viene con un buen parche caliente.", "fuente": "publicados/552_jambo_factura_agua_cisterna (Concha, cansado)"},
    "jambo": {"texto": "Vendo balizas, colega. Cuarenta tengo. Dame algo, por mis hijos.", "fuente": "cola/569_jambo_baliza_v16_coche (el Pintas, susurra)"},
}
# Perfil buscado (serie_jambo.md §5, voz_gemini.json y las órdenes del dueño): género, edades y palabras que puntúan o penalizan en la ficha de la voz.
PERFIL = {
    "rosa": {"genero": "female", "edades": ["middle_aged", "old"], "pro": ["bossy", "authoritative", "strong", "confident", "mature", "sassy", "commanding", "dramatic", "expressive", "firm", "mandona", "autoridad", "fuerte", "intense", "deep"],
             "contra": ["young", "soft", "calm", "meditation", "asmr", "sleep", "whisper", "child", "relax", "gentle"]},
    "felipe": {"genero": "male", "edades": ["middle_aged", "young"], "pro": ["arrogant", "confident", "smug", "cocky", "humorous", "funny", "comic", "character", "casual", "conversational", "chulo", "sabelotodo", "energetic", "pompous"],
               "contra": ["meditation", "asmr", "sleep", "whisper", "child", "relax", "deep calm", "gentle"]},
    "sindy": {"genero": "female", "edades": ["young", "middle_aged"], "pro": ["raspy", "sassy", "street", "casual", "energetic", "cheeky", "edgy", "direct", "attitude", "callejera", "gravelly", "streetwise", "rough", "gritty", "strong"],
              "contra": ["meditation", "asmr", "sleep", "whisper", "child", "soft", "calm", "gentle", "elegant", "polished"]},
    "concha": {"genero": "female", "edades": ["old", "middle_aged"], "pro": ["whiny", "nasal", "weak", "raspy", "old", "grandmother", "tired", "weary", "complaining", "anxious", "nervous", "trembling", "wheedling", "cracked", "thin", "worn"],
               "contra": ["meditation", "asmr", "child", "energetic", "cheerful", "polished", "professional", "announcer", "narrator", "commanding"]},
    "jambo": {"genero": "male", "edades": ["middle_aged", "old"], "pro": ["raspy", "gravelly", "hoarse", "street", "casual", "tired", "weary", "rough", "gritty", "low", "nasal", "andaluz", "andalusian", "calle", "worn", "husky"],
              "contra": ["meditation", "asmr", "polished", "narrator", "news", "announcer", "child", "energetic", "cheerful", "elegant", "professional"]},
}
ESPANA = {"castilian", "castellano", "spain", "spanish (spain)", "peninsular", "european spanish", "andalusian", "andaluz", "castilian spanish", "spanish from spain", "madrid", "catalan spanish"}
RARAS = ["elf", "fantasy", "robot", "monster", "demon", "wizard", "anime", "alien", "ghost"]   # voces de fantasía: no son gente de barrio
ANDALUZ = {"andalusian", "andaluz", "andalusi"}
LATAM = ("mexic", "argentin", "colombi", "chile", "venezuel", "peru", "latin", "cuban", "puerto", "uruguay", "bolivi", "ecuador", "paragu", "dominican", "central american", "south american", "caribbean", "rioplatense", "us ", "american")


def norm(t):
    return unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower().strip()


def pedir(metodo, ruta, clave, cuerpo=None, params=None, binario=False, tiempo=120):
    url = API + ruta + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, method=metodo, headers={"xi-api-key": clave, "content-type": "application/json", "accept": "audio/mpeg" if binario else "application/json"},
                                 data=json.dumps(cuerpo).encode() if cuerpo is not None else None)
    with urllib.request.urlopen(req, timeout=tiempo) as r:
        d = r.read()
        return d if binario else json.loads(d or b"{}")


def error_http(e):
    return f"HTTP {e.code} {e.read().decode('utf-8', 'replace')[:300]}" if isinstance(e, urllib.error.HTTPError) else f"{type(e).__name__}: {e}"[:300]


def ficha(v, origen):
    """Normaliza una voz de /v1/voices (origen «cuenta») o de /v1/shared-voices (origen «biblioteca») a un dict común."""
    lab = v.get("labels") or {}
    ver = v.get("verified_languages") or []
    texto = " ".join(str(x) for x in [v.get("name"), v.get("description"), lab.get("descriptive"), lab.get("descriptions"), v.get("descriptive"), lab.get("use_case"), v.get("use_case"), lab.get("accent"), v.get("accent")] if x)
    return {"id": v.get("voice_id"), "dueno_publico": v.get("public_owner_id"), "nombre": (v.get("name") or "voz").strip(), "origen": origen,
            "genero": norm(lab.get("gender") or v.get("gender")), "edad": norm(lab.get("age") or v.get("age")).replace(" ", "_"),
            "acento": norm(lab.get("accent") or v.get("accent")), "locale": norm(v.get("locale") or lab.get("locale")), "idioma": norm(v.get("language") or lab.get("language")),
            "uso": norm(lab.get("use_case") or v.get("use_case")), "texto": norm(texto), "preview": v.get("preview_url"),
            "verificados": [(norm(x.get("language")), norm(x.get("accent")), norm(x.get("locale"))) for x in ver if isinstance(x, dict)]}


def es_de_espana(f):
    """True solo si la propia voz tiene acento de España (peninsular, castellano, andaluz) o, sin acento declarado, locale es-ES. El acento de la VOZ manda:
    una voz «latin american», «british» o «standard» que solo está «verificada» en es-ES habla español con acento ajeno y no vale (1.ª audición, 04/12/2026)."""
    if not (f["idioma"].startswith("es") or f["idioma"].startswith("spanish") or f["locale"].startswith("es")
            or any(i.startswith("es") for i, _, _ in f["verificados"]) or "spanish" in f["texto"] or "espanol" in f["texto"]):
        return False
    if f["acento"]:
        return f["acento"] in ESPANA or "castilian" in f["acento"] or "andalus" in f["acento"] or "peninsular" in f["acento"]
    return f["locale"] == "es-es"


def puntua(personaje, f):
    p = PERFIL[personaje]
    if f["genero"] and f["genero"] != p["genero"]:
        return None
    s = 3 if f["genero"] == p["genero"] else 0
    s += 2 if f["edad"] in p["edades"] else 0
    s += sum(1 for k in p["pro"] if k in f["texto"]) - 2 * sum(1 for k in p["contra"] + RARAS if k in f["texto"])
    if personaje == "jambo" and (f["acento"] in ANDALUZ or any(a in ANDALUZ for _, a, _ in f["verificados"])):
        s += 4
    s += 2 if f["uso"] in ("characters_animation", "characters", "character") else 1 if f["uso"] in ("conversational", "social_media", "entertainment_tv") else 0
    s += 1 if f["origen"] == "cuenta" else 0   # una voz ya en la cuenta no gasta hueco de la biblioteca
    return s


def elegir(fichas, n=3):
    """3 candidatas por personaje, sin repetir voz entre personajes. Devuelve {personaje: [(puntuacion, ficha), ...]}."""
    usadas, salida = set(), {}
    for pj in ("jambo", "rosa", "concha", "sindy", "felipe"):   # el más difícil primero (el Pintas costó cuatro rondas)
        pun = sorted(((puntua(pj, f), f) for f in fichas if f["id"] and f["id"] not in usadas and es_de_espana(f)), key=lambda x: (x[0] is None, -(x[0] or 0), x[1]["nombre"]))
        elegidas = [(s, f) for s, f in pun if s is not None][:n]
        for _, f in elegidas:
            usadas.add(f["id"])
        salida[pj] = elegidas
    return salida


def voces_cuenta(clave):
    try:
        return [ficha(v, "cuenta") for v in pedir("GET", "/v1/voices", clave).get("voices", [])]
    except Exception as e:
        print("AVISO: no se pudieron listar las voces de la cuenta:", error_http(e)); return []


def voces_biblioteca(clave):
    """Consultas a /v1/shared-voices con español y varias combinaciones por personaje; se juntan sin duplicar. Los fallos de una consulta no tiran el resto."""
    vistas, salida = set(), []
    consultas = []
    for acc in ("peninsular", "andalusian"):   # acentos de España tal como los etiqueta la biblioteca (el acento de la voz manda, ver es_de_espana)
        for gen in ("female", "male"):
            for pag in (0, 1, 2):
                consultas.append({"page_size": 100, "language": "es", "accent": acc, "gender": gen, "page": pag})
    for gen, bus in [("male", "raspy"), ("female", "raspy"), ("female", "sassy"), ("male", "confident"), ("female", "authoritative"), ("male", "street"), ("female", "street"), ("female", "nasal"), ("female", "whiny")]:
        consultas.append({"page_size": 100, "language": "es", "accent": "peninsular", "gender": gen, "search": bus})
    for gen in ("female", "male"):
        consultas.append({"page_size": 100, "language": "es", "locale": "es-ES", "gender": gen})
    for q in consultas:
        try:
            for v in pedir("GET", "/v1/shared-voices", clave, params=q).get("voices", []):
                if v.get("voice_id") not in vistas:
                    vistas.add(v.get("voice_id")); salida.append(ficha(v, "biblioteca"))
        except Exception as e:
            print("AVISO consulta biblioteca", q, "->", error_http(e))
    return salida


def anadir_a_cuenta(clave, f, personaje):
    """Una voz de la biblioteca hay que añadirla a la cuenta para poder usarla (no gasta créditos). Devuelve el voice_id utilizable o lanza."""
    r = pedir("POST", f"/v1/voices/add/{f['dueno_publico']}/{f['id']}", clave, {"new_name": f"audicion-{personaje}-{f['nombre']}"[:60]})
    return r.get("voice_id") or f["id"]


def sintetizar(clave, vid, texto):
    """Plan nuevo (04/12/2026): mp3 a 192 kbps si la API lo admite con este plan; si no (400/402/403/422 por output_format), 128 kbps. Devuelve (audio, formato)."""
    for fmt in ("mp3_44100_192", "mp3_44100_128"):
        try:
            return pedir("POST", f"/v1/text-to-speech/{vid}", clave, {"text": texto, "model_id": MODELO, "voice_settings": AJUSTES}, params={"output_format": fmt}, binario=True, tiempo=180), fmt
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode("utf-8", "replace")
            if fmt == "mp3_44100_192" and e.code in (400, 402, 403, 422) and "output_format" in cuerpo.lower() + str(e.url).lower():
                print("192 kbps no disponible con este plan, se usa 128:", cuerpo[:160]); continue
            raise RuntimeError(f"HTTP {e.code} {cuerpo[:300]}")


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", norm(t)).strip("-")[:30] or "voz"


def texto_tts(personaje, texto):
    if personaje != "jambo":
        return texto
    sys.path.insert(0, HERR)
    import voces_gemini as VG   # mismo tratamiento que el repo: ceceo y alargue solo en el texto del TTS
    return VG.alargar(VG.ceceo(texto, VG.CLARAS_FIJAS), VG.CLARAS_FIJAS)


def contador(cmd, *args):
    r = subprocess.run(["node", os.path.join(RAIZ, "render", "eleven_gasto.mjs"), cmd, *args], capture_output=True, text=True, timeout=60)
    return r.returncode, (r.stdout or r.stderr).strip()


def main():
    clave = os.environ.get("ELEVENLABS_API_KEY", "")
    if len(sys.argv) < 2 or not clave:
        sys.exit("uso: audicion_eleven.py <salida> [--seco]  (necesita ELEVENLABS_API_KEY)")
    salida, seco = sys.argv[1], "--seco" in sys.argv
    os.makedirs(salida, exist_ok=True)
    total = sum(len(texto_tts(p, r["texto"])) for p, r in REPLICAS.items()) * 3
    print(f"Coste previsto: {total} caracteres (tope {TOPE_CARACTERES})")
    if total > TOPE_CARACTERES:
        sys.exit("el coste previsto supera el tope de la audición")
    codigo, estado = contador("estado")
    try:
        e = json.loads(estado)
    except Exception:
        e = {}
    saldo_inicial = {"fuente": e.get("fuente"), "restante": e.get("restante"), "saldo_api": e.get("saldo"), "dias_restantes": e.get("dias_restantes"), "ciclo": e.get("ciclo"), "error_api": e.get("error_api")}
    print("Saldo antes:", json.dumps(saldo_inicial))
    codigo, p = contador("puede", "audicion", str(total))
    print("Presupuesto:", p)
    if codigo != 0:
        sys.exit("sin saldo suficiente para la audición según el contador de ciclo")

    cuenta = voces_cuenta(clave); biblio = voces_biblioteca(clave)
    todas = cuenta + [f for f in biblio if f["id"] not in {c["id"] for c in cuenta}]
    espana = [f for f in todas if es_de_espana(f)]
    print(f"Voces: {len(cuenta)} en la cuenta, {len(biblio)} en la biblioteca, {len(espana)} de español de España")
    elegidas = elegir(todas)
    informe = {"saldo_inicial": saldo_inicial, "voces_cuenta": len(cuenta), "voces_biblioteca": len(biblio), "voces_espana": len(espana), "muestras": [], "avisos": []}
    for pj, lista in elegidas.items():
        if len(lista) < 3:
            informe["avisos"].append(f"{pj}: solo {len(lista)} candidatas de español de España en cuenta y biblioteca")
    if seco:
        informe["elegidas"] = {pj: [{"voz": f["nombre"], "id": f["id"], "origen": f["origen"], "puntos": s, "acento": f["acento"], "edad": f["edad"]} for s, f in l] for pj, l in elegidas.items()}
        json.dump(informe, open(os.path.join(salida, "audicion.json"), "w"), ensure_ascii=False, indent=1); print(json.dumps(informe["elegidas"], ensure_ascii=False, indent=1)); return

    gastado = 0
    for pj, lista in elegidas.items():
        # si una candidata falla (no se puede añadir o 4xx) se pasa a la siguiente mejor del mismo personaje hasta tener 3
        n = 0
        reserva = [(s, f) for s, f in sorted(((puntua(pj, f), f) for f in espana), key=lambda x: -(x[0] or -99)) if s is not None and f["id"] not in {x[1]["id"] for l in elegidas.values() for x in l}]
        for s, f in lista + reserva:
            if n >= 3 or gastado + len(texto_tts(pj, REPLICAS[pj]["texto"])) > TOPE_CARACTERES:
                break
            vid, texto = f["id"], texto_tts(pj, REPLICAS[pj]["texto"])
            try:
                if f["origen"] == "biblioteca":
                    vid = anadir_a_cuenta(clave, f, pj)
                audio, calidad = sintetizar(clave, vid, texto)
            except Exception as ex:
                informe["avisos"].append(f"{pj}: {f['nombre']} ({f['id']}) descartada: {error_http(ex)}"); print("DESCARTADA", pj, f["nombre"], error_http(ex)); continue
            n += 1; gastado += len(texto)
            nombre = f"{pj}_{n}_{slug(f['nombre'])}.mp3"
            open(os.path.join(salida, nombre), "wb").write(audio)
            informe["muestras"].append({"personaje": pj, "n": n, "fichero": nombre, "voz": f["nombre"], "voice_id": vid, "origen": f["origen"], "acento": f["acento"], "edad": f["edad"], "genero": f["genero"], "puntos": s,
                                        "ficha": f["texto"][:160], "formato": calidad, "caracteres": len(texto), "texto_pedido": texto, "texto_guion": REPLICAS[pj]["texto"], "fuente": REPLICAS[pj]["fuente"]})
            print("OK", nombre, vid, len(texto), "caracteres")
        if n < 3:
            informe["avisos"].append(f"{pj}: solo se generaron {n} muestras")
    informe["caracteres_gastados"] = gastado
    if gastado:
        print("Contador:", contador("sumar", "audicion", str(gastado)))
    codigo, estado = contador("estado")
    try:
        e = json.loads(estado); informe["saldo_final"] = {"fuente": e.get("fuente"), "restante": e.get("restante"), "saldo_api": e.get("saldo")}
    except Exception:
        pass
    json.dump(informe, open(os.path.join(salida, "audicion.json"), "w"), ensure_ascii=False, indent=1)
    if len(informe["muestras"]) < 15:
        print(f"AVISO: {len(informe['muestras'])} muestras de 15"); sys.exit(0 if informe["muestras"] else 1)


if __name__ == "__main__":
    main()
