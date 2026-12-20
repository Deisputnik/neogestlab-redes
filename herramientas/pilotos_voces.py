#!/usr/bin/env python3
"""Voces de los pilotos del padre de Rosa (10/12/2026). NO es para publicar: lo ejecuta .github/workflows/render_pilotos.yml.

Uso: ELEVEN_KEY_A=... [ELEVEN_KEY_B=...] python3 herramientas/pilotos_voces.py <carpeta de salida>

1. PREFLIGHT (no gasta nada): para cada clave candidata lee el saldo (/user/subscription) y comprueba que existen en esa cuenta las voces de
   equipo/voz_gemini.json -> eleven_principal (Rosa, Felipe, Sindy, Concha), Jambo, Neo (Johnny) y Gaspar (el padre). Si el saldo es < SALDO_MIN
   o falta cualquier voz (salvo Gaspar, que se intenta añadir desde la biblioteca compartida), ABORTA sin generar nada.
2. Cuenta las réplicas únicas de los dos pilotos y aborta si superan TOPE_CHARS caracteres (tope duro del dueño: 2.000).
3. Genera cada réplica UNA vez (voz + estilo por emoción de herramientas/reparto_eleven.py; /with-timestamps) y deja en la carpeta de salida
   `<n>_<i>.mp3` y `<n>_voces.json` (formato VOCES_PREFAB de gen_episodios.py, con palabras de la alineación y el guion como texto visible).
   Ante cualquier error de la API se PARA (no hay reintentos que gasten dos veces).
No toca cola/, equipo/control/ ni ningún otro fichero del repo; el gasto va al resumen del job (GITHUB_STEP_SUMMARY) y a <salida>/resumen.json."""
import base64, shutil, hashlib, json, os, re, sys, urllib.error, urllib.parse, urllib.request

HERR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERR)
import reparto_eleven as RE

API = "https://api.elevenlabs.io/v1"
SALDO_MIN = 3000
TOPE_CHARS = 4000
PADRE_ID = "nMvZRihyU408YNgNXHuX"          # Gaspar · Raspy Grumpy Spanish Man (padre de Rosa)
JAMBO_ID = "xHfmrlMkHQXHx8NGLGLE"          # voz del Pintas elegida por el dueño el 10/12/2026
EPISODIOS = [("901", os.path.join(HERR, "pilotos", "A_eps.json")), ("902", os.path.join(HERR, "pilotos", "B_eps.json")), ("903", os.path.join(HERR, "pilotos", "C_eps.json"))]
NEO_AJUSTES = {"stability": 0.45, "style": 0.45, "speed": 1.0}   # los mismos que Neo en gen_episodios.py
MODELO = RE.MODELO

resumen_md = []
def md(linea):
    print(linea); resumen_md.append(linea)

def fin(codigo):
    ruta = os.environ.get("GITHUB_STEP_SUMMARY")
    if ruta:
        with open(ruta, "a", encoding="utf-8") as f:
            f.write("\n".join(resumen_md) + "\n")
    sys.exit(codigo)

def http(metodo, ruta, clave, cuerpo=None):
    req = urllib.request.Request(API + ruta, method=metodo, headers={"xi-api-key": clave, "Content-Type": "application/json"},
                                 data=json.dumps(cuerpo).encode() if cuerpo is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try: return e.code, json.loads(e.read() or b"{}")
        except Exception: return e.code, {}
    except Exception as e:
        return 0, {"error": str(e)[:200]}

def saldo(clave):
    st, d = http("GET", "/user/subscription", clave)
    if st != 200: return None, f"/user/subscription HTTP {st}"
    return int(d["character_limit"]) - int(d["character_count"]), None

def voces_cuenta(clave):
    st, d = http("GET", "/voices", clave)
    if st != 200: return None, f"/voices HTTP {st}"
    return {v["voice_id"]: v.get("name", "") for v in d.get("voices", [])}, None

def anadir_gaspar(clave):
    st, d = http("GET", "/shared-voices?" + urllib.parse.urlencode({"search": "Gaspar", "page_size": 50}), clave)
    if st != 200: return f"shared-voices HTTP {st}"
    for v in d.get("voices", []):
        if v.get("voice_id") == PADRE_ID:
            st, d2 = http("POST", f"/voices/add/{v['public_owner_id']}/{PADRE_ID}", clave, {"new_name": "Gaspar - Raspy Grumpy Spanish Man"})
            return None if st == 200 else f"voices/add HTTP {st}: {str(d2)[:200]}"
    return "Gaspar no aparece en la biblioteca compartida (shared-voices)"

def preflight(candidatas, cfg):
    """(clave elegida | None, [motivos]). No gasta nada; solo añade Gaspar si todo lo demás está bien."""
    motivos = []
    necesarias = {p: RE.voz_de(p, cfg) for p in ("rosa", "felipe", "sindy", "conchaqueton", "jambo")}
    necesarias["neo"] = RE.NEO_ID
    if necesarias["jambo"] != JAMBO_ID:
        motivos.append(f"voz_gemini.json trae Jambo {necesarias['jambo']}, no {JAMBO_ID}")
    for nombre, clave in candidatas:
        rest, err = saldo(clave)
        md(f"- **{nombre}**: saldo restante {rest if rest is not None else '¿?'}" + (f" ({err})" if err else ""))
        if rest is None: motivos.append(f"{nombre}: {err}"); continue
        if rest < SALDO_MIN: motivos.append(f"{nombre}: saldo {rest} < {SALDO_MIN}"); continue
        vs, err = voces_cuenta(clave)
        if vs is None: motivos.append(f"{nombre}: {err}"); continue
        faltan = [f"{p} ({i})" for p, i in necesarias.items() if i not in vs]
        md(f"  - voces: {len(vs)} en la cuenta; faltan: {', '.join(faltan) or 'ninguna'}; Gaspar: {'sí' if PADRE_ID in vs else 'no (se intentará añadir)'}")
        if faltan: motivos.append(f"{nombre}: faltan voces {', '.join(faltan)}"); continue
        if PADRE_ID not in vs:
            err = anadir_gaspar(clave)
            md(f"  - añadir Gaspar desde la biblioteca: {'OK' if not err else 'FALLO: ' + err}")
            if err: md("  - se probará igualmente con Gaspar de la biblioteca (la clave no puede añadirla); sus réplicas se generan las primeras: si falla, no se gasta nada")
        return (nombre, clave), motivos
    return None, motivos

def palabras(al):
    words, cur = [], None
    en_tag = False
    for k, ch in enumerate(al["characters"]):
        if ch == "<": en_tag = True
        if en_tag:   # las etiquetas SSML (<break .../>) no son palabras
            if ch == ">": en_tag = False
            continue
        if ch.isspace():
            if cur: words.append(cur); cur = None
            continue
        if cur is None: cur = {"w": "", "s": al["character_start_times_seconds"][k], "e": al["character_end_times_seconds"][k]}
        cur["w"] += ch; cur["e"] = al["character_end_times_seconds"][k]
    if cur: words.append(cur)
    limpia = lambda t: re.sub(r"[.,;:¡!¿?«»]+", "", t)
    return [{"w": limpia(w["w"]), "s": round(w["s"], 3), "e": round(w["e"], 3)} for w in words]

def con_display(words, display):
    orig = [x for x in re.sub(r"[.,;:¡!¿?«»]+", "", display).split() if x]
    return [{**w, "w": o} for w, o in zip(words, orig)] if orig and len(orig) == len(words) else words

def planificar(cfg):
    """Lista de réplicas [{n, i, quien, voz, ajustes, texto, display}] de los dos pilotos, con la voz de cada personaje."""
    cfg = {**cfg, "voces": {**(cfg.get("voces") or {}), "padre": {"id": PADRE_ID, "nombre": "Gaspar"}}}
    out = []
    for n, ruta in EPISODIOS:
        ep = json.load(open(ruta, encoding="utf-8"))[0]
        claras = RE.claras_de(ep)
        for i, e in enumerate(ep["escenas"]):
            if not (e.get("h") and e.get("v")): continue
            if e["h"] == "neo":
                v = {"text": RE.pronunciar_marca(e["v"].replace("*", "")), "display": e["v"], "voiceId": RE.NEO_ID, "model": MODELO, **NEO_AJUSTES}
            else:
                v = RE.voice_spec(e["h"], e, cfg, claras)
            out.append({"n": n, "i": i, "quien": e["h"], "voz": v["voiceId"], "texto": v["text"], "display": v["display"],
                        "ajustes": {"stability": v["stability"], "style": v["style"], "speed": v["speed"]}})
    return out

def main():
    salida = sys.argv[1]
    os.makedirs(salida, exist_ok=True)
    cfg = RE.config()
    candidatas = [(nm, os.environ[k].strip()) for nm, k in (("secreto ELEVENLABS_API_KEY", "ELEVEN_KEY_A"), ("secreto ELEVENLABS_API_KEY_2", "ELEVEN_KEY_B")) if os.environ.get(k, "").strip()]
    md("## Pilotos del padre de Rosa · voces\n\n### Preflight (sin gasto)")
    if not candidatas:
        md("\n**ABORTA sin generar nada:** no hay ninguna clave de ElevenLabs en el entorno."); fin(2)
    elegida, motivos = preflight(candidatas, cfg)
    if not elegida:
        md("\n**ABORTA sin generar nada.** Motivos exactos:\n" + "\n".join(f"- {m}" for m in motivos)); fin(3)
    nombre, clave = elegida
    antes, _ = saldo(clave)
    plan = planificar(cfg)
    # REUSAR_DIR: voces de un run anterior (artefacto pilotos-voces). Se reutilizan TAL CUAL las réplicas sin pausa SSML (ya aprobadas por el dueño);
    # solo se vuelven a generar las que llevan <break> (10/12/2026: la pausa de «por mis hijos» no se había aplicado). Sin gasto en lo demás.
    reuso = {}
    rd = os.environ.get("REUSAR_DIR", "").strip()
    if rd:
        for n, _ruta in EPISODIOS:
            try: prev = json.load(open(os.path.join(rd, f"{n}_voces.json"), encoding="utf-8"))
            except Exception: prev = {}
            for kk, vv in prev.items():
                if os.path.exists(os.path.join(rd, vv["archivo"])): reuso[kk] = vv
    plan_gen = [r for r in plan if "<break" in r["texto"] or f"{r['n']}_{r['i']}" not in reuso]
    unicas = {}
    for r in plan_gen:
        k = hashlib.sha1(json.dumps([r["voz"], r["ajustes"], r["texto"]], ensure_ascii=False).encode()).hexdigest()
        r["k"] = k; unicas.setdefault(k, r)
    total = sum(len(r["texto"]) for r in unicas.values())
    md(f"\nCuenta usada: {nombre} · saldo antes: {antes} · réplicas: {len(plan)} ({len(unicas)} únicas) · caracteres a generar: {total} (tope {TOPE_CHARS})")
    if total > TOPE_CHARS:
        md(f"\n**ABORTA sin generar nada:** {total} caracteres > tope {TOPE_CHARS}."); fin(4)
    cache, gastado, fallo = {}, 0, None
    for r in sorted(plan_gen, key=lambda x: x["voz"] != PADRE_ID):   # Gaspar primero: si no se puede usar, se para antes de gastar nada
        if r["k"] in cache: continue
        cuerpo = {"text": r["texto"], "model_id": MODELO, "voice_settings": {**r["ajustes"], "similarity_boost": 0.8, "use_speaker_boost": True}}
        st, d = http("POST", f"/text-to-speech/{r['voz']}/with-timestamps?output_format=mp3_44100_128", clave, cuerpo)
        if st != 200 or "audio_base64" not in d:
            fallo = f"{r['n']}_{r['i']} ({r['quien']}): HTTP {st} {str(d)[:200]}"; break   # un fallo claro: se para, sin repetir
        cache[r["k"]] = d; gastado += len(r["texto"])
        print(f"  {r['n']}_{r['i']} {r['quien']:<13} {len(r['texto']):>3} car. OK", flush=True)
    voces_json = {}
    for r in plan:
        kk = f"{r['n']}_{r['i']}"
        if rd and kk in reuso and r not in plan_gen:
            shutil.copy(os.path.join(rd, reuso[kk]["archivo"]), os.path.join(salida, reuso[kk]["archivo"]))
            voces_json.setdefault(r["n"], {})[kk] = reuso[kk]; continue
        d = cache.get(r.get("k"))
        if not d: continue
        al = d["alignment"]
        with open(os.path.join(salida, f"{r['n']}_{r['i']}.mp3"), "wb") as f: f.write(base64.b64decode(d["audio_base64"]))
        voces_json.setdefault(r["n"], {})[f"{r['n']}_{r['i']}"] = {"archivo": f"{r['n']}_{r['i']}.mp3", "duration": round(al["character_end_times_seconds"][-1] + 0.15, 3),
                                                                  "words": con_display(palabras(al), r["display"])}
    for n, d in voces_json.items():
        json.dump(d, open(os.path.join(salida, f"{n}_voces.json"), "w", encoding="utf-8"), ensure_ascii=False)
    despues, _ = saldo(clave)
    res = {"cuenta": nombre, "saldo_antes": antes, "saldo_despues": despues, "gastado_caracteres_enviados": gastado, "replicas": len(plan), "unicas": len(unicas),
           "error": fallo, "por_voz": {}}
    for r in unicas.values():
        if r["k"] in cache: res["por_voz"][r["quien"]] = res["por_voz"].get(r["quien"], 0) + len(r["texto"])
    json.dump(res, open(os.path.join(salida, "resumen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    md(f"\n### Gasto\n- caracteres enviados a ElevenLabs: **{gastado}** (tope {TOPE_CHARS}); saldo {antes} → {despues} (diferencia real: {None if None in (antes, despues) else antes - despues})\n- por personaje: {res['por_voz']}")
    if fallo:
        md(f"\n**FALLO tras generar parte de las voces (no se repite nada):** {fallo}"); fin(5)
    fin(0)

if __name__ == "__main__":
    main()
