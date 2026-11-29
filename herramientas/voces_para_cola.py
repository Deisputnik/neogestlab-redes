#!/usr/bin/env python3
"""Voces Gemini del reparto no-Neo para los episodios de cola/ que va a renderizar la pasada (29/11/2026).

REGLA DEL DUEÑO: las voces no cambian de motor. Rosa, Felipe, Sindy, Jambo y Conchaquetón = voces Gemini diseñadas; edge-tts NO es respaldo.
Si no hay clave o cuota, el episodio ESPERA: post.json -> _espera_voz = "gemini sin cuota" (+ _espera_voz_desde), sin gastar _intentos_render.

Para cada cola/<id>/ con eps.json y post.json, sin video_externo y sin cola/<id>/voces/ (orden por hora de salida `cuando`, los que salen antes
primero, hasta MAX_PIEZAS, o solo PIEZA) construye UN pedido conjunto (/tmp/voces_pedido.json: cada personaje gasta UNA petición por pasada) y
encadena voces_gemini.py preparar -> generar -> cortar -> reparar. Los mp3 y <NNN>_voces.json van a cola/<id>/voces/ (en .gitignore).

Ahorro de cuota:
- Caché por episodio: release «voces» del repo, asset voces_<id>_<hash del eps.json>.tgz. Si el render falla o se repite, se bajan de ahí y no se
  vuelve a pedir nada a Gemini; solo se regenera si cambia el guion (otro hash). El orquestador borra el asset al publicar el vídeo.
- Contador diario equipo/control/gemini_gasto.json (día de Pacífico, el de la cuota): 10 peticiones/día por modelo x 2 modelos = 20. Un lote cuesta
  una petición por personaje distinto (<= 5). Sin cuota para el lote, no se gasta nada y los episodios esperan.
- Si Neo no tiene ElevenLabs disponible (clave, tope mensual o saldo) no se gasta cuota Gemini en voces que no se podrán usar todavía.
Nunca tumba el render: sale siempre con código 0.
"""
import datetime, glob, hashlib, json, os, shutil, subprocess, sys, tarfile

RAIZ = os.getcwd()
HERR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voces_gemini.py")
PEDIDO = "/tmp/voces_pedido.json"
SALIDA = "/tmp/voces_cola"
GASTO = os.environ.get("GEMINI_GASTO_FILE", "equipo/control/gemini_gasto.json")
REPO = os.environ.get("GITHUB_REPOSITORY", "Deisputnik/neogestlab-redes")
CUOTA_DIA = 20   # 10 peticiones/día por modelo x 2 modelos (plan gratuito)


def ahora():
    return datetime.datetime.now(datetime.timezone.utc)


def dia_cuota():
    """La cuota diaria de Gemini se reinicia a medianoche de Pacífico (09:00 de Madrid)."""
    try:
        from zoneinfo import ZoneInfo
        return ahora().astimezone(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d")
    except Exception:
        return (ahora() - datetime.timedelta(hours=8)).strftime("%Y-%m-%d")


def gasto_hoy():
    try:
        d = json.load(open(GASTO, encoding="utf-8"))
    except Exception:
        d = {}
    return d if d.get("fecha") == dia_cuota() else {"fecha": dia_cuota(), "peticiones": 0, "agotado": False}


def apuntar(peticiones, agotado):
    d = gasto_hoy(); d["peticiones"] += peticiones; d["agotado"] = bool(d.get("agotado") or agotado)
    os.makedirs(os.path.dirname(GASTO), exist_ok=True)
    json.dump(d, open(GASTO, "w", encoding="utf-8"), indent=1); open(GASTO, "a").write("\n")


def espera(n, motivo):
    """Marca el episodio en espera (sin gastar intento de render). Solo reescribe post.json si cambia el motivo."""
    pj = f"cola/{n}/post.json"
    try:
        post = json.load(open(pj, encoding="utf-8"))
        if post.get("_espera_voz") == motivo:
            return
        post["_espera_voz"] = motivo; post["_espera_voz_desde"] = ahora().isoformat(timespec="seconds")
        json.dump(post, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=2); open(pj, "a").write("\n")
    except Exception as e:
        print(f"voces_para_cola: no se pudo marcar la espera de {n}: {e}")
    print(f"voces_para_cola: ESPERA {n}: {motivo}", flush=True)


def pendientes():
    """Episodios sin vídeo y sin voces, por hora de salida (los que salen antes, primero), hasta MAX_PIEZAS."""
    solo = os.environ.get("PIEZA", "").strip()
    maximo = int(os.environ.get("MAX_PIEZAS") or 4)
    res = []
    for n in os.listdir("cola"):
        if solo and n != solo:
            continue
        d = f"cola/{n}"
        if not (os.path.exists(f"{d}/eps.json") and os.path.exists(f"{d}/post.json")) or os.path.isdir(f"{d}/voces"):
            continue
        try:
            post = json.load(open(f"{d}/post.json", encoding="utf-8"))
        except Exception:
            continue
        if post.get("video_externo") or (not solo and (post.get("_intentos_render") or 0) >= 3):
            continue
        res.append((str(post.get("cuando") or "9"), n))
    return [n for _, n in sorted(res)][:maximo]


def hash_guion(n):
    return hashlib.sha1(open(f"cola/{n}/eps.json", "rb").read()).hexdigest()[:16]


def gh(*args):
    return subprocess.run(["gh", *args, "-R", REPO], text=True, capture_output=True)


def cache_bajar(n):
    """Voces ya generadas de este episodio y este guion (release «voces»). True si se restauraron."""
    nombre = f"voces_{n}_{hash_guion(n)}.tgz"; tmp = f"/tmp/vc_{n}"
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    try:
        if gh("release", "download", "voces", "-p", nombre, "-D", tmp).returncode or not os.path.exists(f"{tmp}/{nombre}"):
            return False
        dst = f"cola/{n}/voces"; os.makedirs(dst, exist_ok=True)
        with tarfile.open(f"{tmp}/{nombre}") as t:
            t.extractall(dst, filter="data") if sys.version_info >= (3, 12) else t.extractall(dst)
        return os.path.exists(f"{dst}/{n[:3]}_voces.json")
    except Exception as e:
        print(f"voces_para_cola: caché de {n} ilegible ({e})"); shutil.rmtree(f"cola/{n}/voces", ignore_errors=True); return False


def cache_subir(n):
    nombre = f"voces_{n}_{hash_guion(n)}.tgz"; ruta = f"/tmp/{nombre}"
    try:
        with tarfile.open(ruta, "w:gz") as t:
            for f in os.listdir(f"cola/{n}/voces"):
                t.add(f"cola/{n}/voces/{f}", arcname=f)
        if gh("release", "view", "voces").returncode:
            gh("release", "create", "voces", "-t", "voces", "-n", "Voces Gemini por episodio y guion (caché; el orquestador las borra al publicar)")
        gh("release", "upload", "voces", ruta, "--clobber")
    except Exception as e:
        print(f"voces_para_cola: no se pudo guardar la caché de {n}: {e}")


def correr(*args):
    p = subprocess.run([sys.executable, HERR, *args], text=True, capture_output=True)
    print(p.stdout[-1500:], p.stderr[-800:], flush=True)
    return p.returncode


def neo_disponible():
    """False si Neo no puede renderizar ahora (sin clave, tope mensual o saldo): no se gasta cuota Gemini en voces que esperarían."""
    if not os.environ.get("ELEVENLABS_API_KEY"):
        return False
    try:
        r = subprocess.run(["node", os.path.join(os.path.dirname(HERR), "..", "render", "eleven_gasto.mjs"), "puede", "episodios", "300"], text=True, capture_output=True, timeout=60)
        return r.returncode == 0
    except Exception:
        return True   # sin node o sin red no se bloquea: manda el orquestador


def main():
    ids = pendientes()
    if not ids:
        print("voces_para_cola: ningún episodio pendiente sin voces."); return
    # 1) lo ya generado para este guion no vuelve a gastar cuota
    ids = [n for n in ids if not cache_bajar(n)]
    if not ids:
        print("voces_para_cola: todas las voces salieron de la caché (0 peticiones a Gemini)."); return
    if not neo_disponible():
        print("voces_para_cola: Neo no tiene ElevenLabs disponible ahora; no se gasta cuota Gemini todavía."); return
    if not os.environ.get("GEMINI_API_KEY"):
        for n in ids:
            espera(n, "gemini sin cuota: falta GEMINI_API_KEY")
        return
    base = json.load(open("equipo/voces_gemini/pedido.json", encoding="utf-8"))
    episodios = []
    for n in ids:
        eps = json.load(open(f"cola/{n}/eps.json", encoding="utf-8"))
        ep = dict(eps[0] if isinstance(eps, list) else eps)
        ep["slug"] = n   # el orquestador busca <NNN>_ = n[:3]; voces_gemini.py nombra por slug[:3]
        episodios.append(ep)
    # 2) cuota diaria: una petición por personaje distinto del lote (Neo va con ElevenLabs)
    quienes = {e["h"] for ep in episodios for e in ep["escenas"] if e.get("h") and e["h"] != "neo" and e.get("v")}
    g = gasto_hoy()
    if g.get("agotado") or g["peticiones"] + len(quienes) > CUOTA_DIA:
        for n in ids:
            espera(n, f"gemini sin cuota (hoy {g['peticiones']}/{CUOTA_DIA} peticiones; el lote necesita {len(quienes)}; se reinicia a las 09:00 de Madrid)")
        return
    json.dump({"modelos": base.get("modelos"), "episodios": episodios}, open(PEDIDO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    shutil.rmtree(SALIDA, ignore_errors=True); os.makedirs(SALIDA)
    print("voces_para_cola: generando voces para", ", ".join(ids), "·", len(quienes), "personajes =", len(quienes), "peticiones", flush=True)
    if correr("preparar", PEDIDO, SALIDA) or correr("generar", PEDIDO, SALIDA) not in (0, 1):
        print("voces_para_cola: generar falló; se sigue con lo que haya.")
    # 3) ¿429 por cuota? (el 429 por minuto ya lo reintenta voces_gemini.py)
    try:
        plan = json.load(open(f"{SALIDA}/plan.json", encoding="utf-8")).get("personajes") or {}
    except Exception:
        plan = {}
    hubo_429 = any(isinstance(v, dict) and v.get("http") == 429 for v in plan.values())
    gastadas = max(len(plan), 0) if plan else len(quienes)
    if not glob.glob(f"{SALIDA}/lote_*.wav"):
        apuntar(gastadas, hubo_429)
        motivo = "gemini sin cuota (429/agotado)" if hubo_429 or not plan else "gemini sin audio (error de la API)"
        for n in ids:
            espera(n, motivo)
        return
    if correr("cortar", PEDIDO, SALIDA):
        print("voces_para_cola: cortar dejó réplicas por repetir; reparar...")
    try:
        previo = json.load(open(f"{SALIDA}/informe.json", encoding="utf-8"))
    except Exception:
        previo = {}
    extra = len({x.get("quien") for x in previo.get("repetir") or []})   # reparar gasta una petición por personaje afectado
    if correr("reparar", PEDIDO, SALIDA):
        print("voces_para_cola: quedan réplicas sin reparar.")
    apuntar(gastadas + extra, hubo_429)
    try:
        inf = json.load(open(f"{SALIDA}/informe.json", encoding="utf-8"))
    except Exception:
        inf = {}
    malas = {x["replica"] for x in inf.get("repetir") or []}
    sin_audio = {q for q, v in inf.items() if q != "repetir" and (isinstance(v, str) or (isinstance(v, dict) and v.get("error")))}
    for n in ids:
        p = n[:3]
        if not os.path.exists(f"{SALIDA}/{p}_voces.json"):
            espera(n, "gemini sin cuota o sin audio: falta " + p + "_voces.json"); continue
        if sin_audio or any(m.startswith(p + "_") for m in malas):
            espera(n, f"gemini: voces incompletas (repetir {sorted(m for m in malas if m.startswith(p + '_'))}, sin audio {sorted(sin_audio)}); se reintenta"); continue
        dst = f"cola/{n}/voces"; os.makedirs(dst, exist_ok=True)
        for f in glob.glob(f"{SALIDA}/{p}_[0-9]*.mp3") + [f"{SALIDA}/{p}_voces.json"]:
            shutil.copy(f, dst)
        cache_subir(n)
        print(f"voces_para_cola: {n}: voces Gemini listas en {dst} (guardadas en la caché de voces)")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:   # nunca tumba el render
        print(f"voces_para_cola: error {type(e).__name__}: {e}; los episodios sin voces esperan (sin edge-tts).")
    sys.exit(0)
