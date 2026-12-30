#!/usr/bin/env python3
"""Fin del job `voces` de render_episodios.yml (29/11/2026): decide qué episodios están LISTOS para renderizar en paralelo y pre-genera a Neo.

Listo = pendiente de vídeo (eps.json + post.json, sin video_externo, < 3 intentos o PIEZA) + voces Gemini del reparto COMPLETAS en cola/<id>/voces/
(las dejó voces_para_cola.py, desde la caché o recién generadas) + frases de Neo (ElevenLabs Johnny) ya en caché. Neo se paga AQUÍ, una sola vez y
en serie, con la misma lógica de presupuesto/contador/caché que render.mjs (render/estudio/scripts/eleven_neo.mjs): los jobs de render en paralelo
solo leen la caché (ELEVEN_SOLO_CACHE) y no pagan ni tocan el contador. Sin cuota de Neo el episodio espera (post.json -> _espera_voz «neo ...»).

Entrega, por episodio listo: /tmp/listos/<id>/voces/ y /tmp/listos/<id>/eleven-cache/ (se sube como artefacto «listos»), y la lista /tmp/listos/listos.json.
Con GITHUB_OUTPUT escribe ids=<JSON con los ids, hasta MAX_PIEZAS por hora de salida> (matriz del job `render`).
Entorno: MAX_PIEZAS (4), PIEZA, ELEVENLABS_API_KEY, ELEVEN_CACHE. Pruebas: GEN_EPISODIOS, PREGEN_NEO (rutas alternativas). Sale siempre con 0.
"""
import datetime as dt, json, os, re, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import invitados as INV
import telefono as TEL

RAIZ = os.getcwd()
DEST = os.environ.get("LISTOS_DIR", "/tmp/listos")
GEN = os.environ.get("GEN_EPISODIOS", "herramientas/estudio/gen_episodios.py")
PREGEN = os.environ.get("PREGEN_NEO", "render/estudio/scripts/pregenerar_neo.mjs")
CACHE = os.environ.get("ELEVEN_CACHE", "/tmp/neogest-render/eleven-cache")


def leer(p):
    return json.load(open(p, encoding="utf-8"))


def guardar(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")


def candidatos(solo=""):
    """Pendientes por hora de salida (sin mirar esperas: voces_para_cola.py ya decidió qué se pudo completar)."""
    res = []
    for n in os.listdir("cola"):
        d = f"cola/{n}"
        if (solo and n != solo) or not (os.path.exists(f"{d}/eps.json") and os.path.exists(f"{d}/post.json")):
            continue
        try:
            p = leer(f"{d}/post.json")
        except Exception:
            continue
        if (p.get("video_externo") or p.get("_video_externo_usado")) or (not solo and (p.get("_intentos_render") or 0) >= 3):
            continue
        res.append((str(p.get("cuando") or "9"), n))
    return [n for _, n in sorted(res)]


def voces_completas(n):
    """Mismo criterio que render/orquestar_episodios.mjs: las voces cubren TODAS las réplicas que no son de Neo."""
    n3 = n[:3]
    f = f"cola/{n}/voces/{n3}_voces.json"
    if not os.path.exists(f):
        return False, "sin voces"
    vj = leer(f)
    eps = leer(f"cola/{n}/eps.json")
    ep = eps[0] if isinstance(eps, list) else eps
    obligada = INV.sin_voz_obligada(ep, INV.con_audio(n))
    if obligada:
        return False, f"falta la voz de la novia en las réplicas {obligada}"
    ep = INV.efectivo(ep, INV.con_audio(n))
    faltan = [i for i, e in enumerate(ep.get("escenas") or []) if e.get("h") and e.get("h") != "neo" and e.get("h") not in INV.INVITADOS and e.get("v") and f"{n3}_{i}" not in vj]
    return (not faltan), f"faltan las réplicas {faltan}" if faltan else ""


def reparto_de(n):
    """«eleven» si voces_para_cola.py decidió el reparto de ElevenLabs para este capítulo (post.json `_reparto_voz`) y sigue vigente; si no, «gemini»."""
    try:
        post = leer(f"cola/{n}/post.json")
    except Exception:
        return "gemini"
    if post.get("_reparto_voz") != "eleven" or os.path.isdir(f"cola/{n}/voces"):
        return "gemini"
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import reparto_eleven as RE
        return "eleven" if RE.activo() else "gemini"
    except Exception:
        return "gemini"


def volver_a_gemini(n, motivo):
    """ElevenLabs no pudo pagar el capítulo entero (todo o nada: no se gastó ni un carácter de él): pasa a Gemini entero. El motivo queda en post.json."""
    pj = f"cola/{n}/post.json"
    p = leer(pj)
    p["_reparto_voz"] = "gemini"; p["_reparto_voz_motivo"] = f"ElevenLabs sin saldo al pre-generar ({motivo}): respaldo Gemini"[:200]
    for c in ("_espera_voz", "_espera_voz_desde"):
        p.pop(c, None)
    guardar(pj, p)
    print(f"preparar_listos: {n}: pasa a Gemini entero ({motivo})", flush=True)


def sin_gemini(n):
    """10/12/2026: capítulo con el padre de Rosa (solo voz de ElevenLabs): sin saldo espera, no vuelve a Gemini."""
    try:
        import reparto_eleven as RE
        eps = leer(f"cola/{n}/eps.json")
        return RE.solo_eleven(eps[0] if isinstance(eps, list) else eps)
    except Exception:
        return False


def espera_neo(n, motivo):
    pj = f"cola/{n}/post.json"
    p = leer(pj)
    texto = f"neo sin cuota de ElevenLabs: {motivo}"[:300]
    if p.get("_espera_voz") == texto:
        return
    p["_espera_voz"] = texto
    p["_espera_voz_desde"] = dt.datetime.now(dt.timezone.utc).isoformat()
    guardar(pj, p)
    print(f"preparar_listos: ESPERA voz {n}: {texto}", flush=True)


def preparar(solo="", maximo=4):
    shutil.rmtree(DEST, ignore_errors=True)
    os.makedirs(DEST)
    listos = []
    sin_neo = ""
    for n in candidatos(solo):
        if len(listos) >= maximo:
            break
        rep = reparto_de(n)
        ok, why = (True, "") if rep == "eleven" else voces_completas(n)
        if not ok:
            print(f"preparar_listos: {n} no está listo: {why}", flush=True)
            continue
        if sin_neo:
            espera_neo(n, sin_neo)
            continue
        n3 = n[:3]
        out = f"/tmp/pre/{n}/out"
        shutil.rmtree(f"/tmp/pre/{n}", ignore_errors=True)
        os.makedirs(out)
        env = {**os.environ, "NEO_VOZ": "elevenlabs", "ELEVEN_TIPO": "episodios"}
        INV.copiar(n, out)
        TEL.copiar(n, out)
        if rep == "eleven":   # reparto entero con ElevenLabs: sin voces de Gemini ni VOCES_PREFAB
            env["REPARTO_VOZ"] = "eleven"
        else:
            for f in os.listdir(f"cola/{n}/voces"):
                shutil.copy(f"cola/{n}/voces/{f}", f"{out}/{f}")
            env["VOCES_PREFAB"] = f"{out}/{n3}_voces.json"
        g = subprocess.run([sys.executable, GEN, f"cola/{n}/eps.json", out], env=env, text=True, capture_output=True)
        if g.returncode:
            print(f"preparar_listos: {n}: gen_episodios.py falló: {(g.stdout + g.stderr)[-300:]}", flush=True)
            continue   # lo reintenta (y cuenta el fallo) el job de render si algún día llega a estar listo; aquí no se avanza
        specs = [f"{out}/{n3}.json"] + ([f"{out}/{n3}_corto.json"] if os.path.exists(f"{out}/{n3}_corto.json") else [])
        r = subprocess.run(["node", PREGEN, f"{DEST}/{n}/eleven-cache", *specs], env={**env, "ELEVEN_CACHE": CACHE}, text=True, capture_output=True)
        print((r.stdout or "")[-1500:], (r.stderr or "")[-500:], flush=True)
        if rep == "eleven" and r.returncode == 3 and not sin_gemini(n):   # sin saldo para el capítulo entero: nada pagado, el capítulo se hace con Gemini
            m = re.search(r"ELEVEN_MOTIVO=(.*)", r.stdout or "")
            shutil.rmtree(f"{DEST}/{n}", ignore_errors=True)
            volver_a_gemini(n, (m.group(1).strip() if m else "presupuesto agotado")[:120])
            continue
        if r.returncode in (3, 4, 6):
            m = re.search(r"ELEVEN_MOTIVO=(.*)", r.stdout or "")
            sin_neo = (m.group(1).strip() if m else {3: "presupuesto de ElevenLabs agotado", 6: "sin ELEVENLABS_API_KEY"}.get(r.returncode, "ElevenLabs devolvió error"))
            shutil.rmtree(f"{DEST}/{n}", ignore_errors=True)
            espera_neo(n, sin_neo)
            continue
        if r.returncode:
            print(f"preparar_listos: {n}: pregenerar_neo salió con {r.returncode}; no se renderiza ahora", flush=True)
            shutil.rmtree(f"{DEST}/{n}", ignore_errors=True)
            continue
        os.makedirs(f"{DEST}/{n}/eleven-cache", exist_ok=True)
        if rep == "eleven":   # marcador: el artefacto «listos» no conserva carpetas vacías y el render comprueba que exista voces/
            os.makedirs(f"{DEST}/{n}/voces", exist_ok=True)
            open(f"{DEST}/{n}/voces/reparto_eleven.txt", "w").write("eleven\n")
        else:
            shutil.copytree(f"cola/{n}/voces", f"{DEST}/{n}/voces")
        INV.copiar(n, f"{DEST}/{n}/voces")
        TEL.copiar(n, f"{DEST}/{n}/voces")
        open(f"{DEST}/{n}/reparto.txt", "w").write(rep + "\n")
        listos.append(n)
    json.dump(listos, open(f"{DEST}/listos.json", "w"))
    return listos


if __name__ == "__main__":
    try:
        ids = preparar(os.environ.get("PIEZA", "").strip(), int(os.environ.get("MAX_PIEZAS") or 4))
    except Exception as e:   # nunca tumba el job: sin ids listos no hay render
        print(f"preparar_listos: error {type(e).__name__}: {e}", flush=True)
        ids = []
    print("preparar_listos: listos para render:", ids or "ninguno")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"ids={json.dumps(ids)}\n")
    sys.exit(0)
