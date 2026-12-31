#!/usr/bin/env python3
"""VUELVE A DIBUJAR un capítulo de cola/ ya renderizado, con las MISMAS voces (0 créditos). Orden del dueño 31/12/2026 (dibujo «pulido»).

  render <id> <carpeta_salida> [--subir]   (en GitHub Actions, .github/workflows/render_dibujo.yml)
      Recupera las voces del render anterior (artefacto «listos» y release «voces-eleven», solo lectura), dibuja con la versión pedida
      (DIBUJO, por defecto «pulido»), masteriza, pasa control de audio, Calidad y el límite de 45 s y deja en la carpeta los mp4,
      fotogramas y resumen.json. Con --subir y todo aprobado sube los vídeos con NOMBRES NUEVOS (<id>_B.mp4): los anteriores no se tocan.
      No escribe nada en el repositorio.
  aplicar <carpeta_resultados> [--horas 6]   (en una copia de main; después se hace commit)
      Cambia en cola/<id>/ los capítulos aprobados. Si la pieza cambió, ya salió o sale dentro de «horas», se deja como está.

Nunca paga voz: ELEVEN_SOLO_CACHE=1 siempre (si falta una frase, el capítulo se queda con el vídeo anterior)."""
import datetime as dt, glob, io, json, os, shutil, subprocess, sys, tempfile, time, zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("GITHUB_REPOSITORY", "Deisputnik/neogestlab-redes")
MAX_S = 45.0
PARECIDO_MIN = 0.97   # el audio nuevo tiene que ser el mismo que el anterior
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import archivo_voces as AV


def leer(p, defecto=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto


def escribir(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
        f.write("\n")


def correr(args, env=None, **kw):
    r = subprocess.run(args, capture_output=True, text=True, cwd=RAIZ, env={**os.environ, **(env or {})}, **kw)
    limpio = "\n".join(l for l in (r.stdout or "").splitlines() if "::add-mask::" not in l)   # la clave no se repite nunca en el registro
    print(limpio[-3000:]); sys.stderr.write((r.stderr or "")[-3000:]); sys.stdout.flush()
    return r


def duracion(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout)


def envolvente(f):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = np.abs(np.frombuffer(raw, dtype=np.int16).astype(np.float32))
    n = len(a) // 400
    return a[: n * 400].reshape(n, 400).mean(axis=1)


def parecido(a, b):
    import numpy as np
    x, y = envolvente(a), envolvente(b)
    n = min(len(x), len(y))
    return float(np.corrcoef(x[:n], y[:n])[0, 1])


def voces_anteriores(pid, voces, cache):
    """Voces del render anterior: primero el archivo PERMANENTE (release «voces-piezas»: teléfono e invitados) y, si no está, el artefacto «listos»
    más reciente que traiga el capítulo (dura 2 días), que de paso se archiva. La caché de ElevenLabs ya viene de «voces-eleven»."""
    if AV.bajar_pieza(pid, voces):
        return True
    if os.environ.get("SIN_ARTEFACTOS") == "1":   # para comprobar que dentro de meses se podrá volver a dibujar
        return False
    r = subprocess.run(["gh", "api", f"repos/{REPO}/actions/artifacts?name=listos&per_page=100"], capture_output=True, text=True)
    if r.returncode:
        print("aviso: no se pueden listar los artefactos:", r.stderr[-300:]); return False
    arts = sorted((a for a in json.loads(r.stdout)["artifacts"] if not a["expired"]), key=lambda a: a["created_at"], reverse=True)
    for a in arts:
        z = subprocess.run(["gh", "api", f"repos/{REPO}/actions/artifacts/{a['id']}/zip"], capture_output=True)
        if z.returncode:
            continue
        with zipfile.ZipFile(io.BytesIO(z.stdout)) as f:
            suyos = [n for n in f.namelist() if n.startswith(pid + "/") and not n.endswith("/")]
            if not suyos:
                continue
            for n in suyos:
                partes = n.split("/")
                destino = voces if partes[1] == "voces" else cache if partes[1] == "eleven-cache" else None
                if destino and len(partes) == 3 and partes[2] not in ("", ".", ".."):
                    with open(os.path.join(destino, partes[2]), "wb") as o:
                        o.write(f.read(n))
        print(f"voces del render anterior: artefacto {a['id']} del {a['created_at']}")
        AV.guardar_pieza(pid, voces)
        return True
    return False


def entornos_eleven():
    """Entorno de cada cuenta de ElevenLabs (clave + mapa de voces), con herramientas/elegir_eleven.py cuenta a cuenta. Solo se listan voces (gratis)."""
    claves = [n for n in ("ELEVEN_KEY_A", "ELEVEN_KEY_B", "ELEVEN_KEY_C") if os.environ.get(n, "").strip()]
    for combinacion in [claves] + [[c] for c in claves]:
        with tempfile.NamedTemporaryFile("w+", delete=False) as f:
            ruta = f.name
        env = {n: (os.environ[n] if n in combinacion else "") for n in claves}
        correr([sys.executable, "herramientas/elegir_eleven.py"], {**env, "GITHUB_ENV": ruta})
        with open(ruta) as f:
            d = dict(l.split("=", 1) for l in f.read().splitlines() if "=" in l)
        os.remove(ruta)
        if d.get("ELEVENLABS_API_KEY"):
            yield d


def dibujar(pid, trabajo, cache):
    """gen_episodios + render.mjs (solo caché). Devuelve (mp4, corto|None, motivo|None)."""
    n = pid[:3]
    motivo = "sin claves de ElevenLabs"
    for eleven in entornos_eleven():
        out = os.path.join(trabajo, "out")
        shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
        for d in glob.glob(os.path.join(RAIZ, "cola", pid, "voces", "*")) + glob.glob(os.path.join(RAIZ, "cola", pid, "telefono", "*")):
            shutil.copy(d, out)
        env = {**eleven, "NEO_VOZ": "elevenlabs", "ELEVEN_TIPO": "episodios", "REPARTO_VOZ": "eleven", "ELEVEN_SOLO_CACHE": "1", "ELEVEN_CACHE": cache}
        g = correr([sys.executable, "herramientas/estudio/gen_episodios.py", f"cola/{pid}/eps.json", out], env)
        if g.returncode:
            motivo = "gen_episodios falló: " + g.stderr.strip()[-200:]; continue
        hechos = {}
        for nombre, spec in (("video", n), ("corto", f"{n}_corto")):
            if not os.path.exists(os.path.join(out, f"{spec}.json")):
                continue
            mp4 = os.path.join(trabajo, f"{pid}_B.mp4" if nombre == "video" else f"{pid}_B_corto.mp4")
            r = correr(["node", "render/estudio/scripts/render.mjs", os.path.join(out, f"{spec}.json"), mp4, "--final"], env)
            if r.returncode or not os.path.exists(mp4):
                motivo = f"render.mjs ({spec}) código {r.returncode}: " + (r.stdout + r.stderr).strip()[-250:]
                break
            hechos[nombre] = mp4
        else:
            if "video" in hechos:
                return hechos["video"], hechos.get("corto"), None
    return None, None, motivo


def render(pid, salida, subir):
    os.makedirs(salida, exist_ok=True)
    res = {"pid": pid, "ok": False, "subido": False, "motivos": [], "segundos": {}}
    try:
        _render(pid, os.path.abspath(salida), subir, res)
    except Exception as e:
        res["motivos"].append(f"error: {type(e).__name__}: {str(e)[-300:]}")
    escribir(os.path.join(salida, "resumen.json"), res)
    print(json.dumps({k: v for k, v in res.items() if k not in ("calidad", "control_audio")}, ensure_ascii=False, indent=1))


def _render(pid, salida, subir, res):
    pdir = os.path.join(RAIZ, "cola", pid)
    post = leer(os.path.join(pdir, "post.json"))
    anterior = str((post or {}).get("_video_externo_usado") or "")
    if not post or not os.path.exists(os.path.join(pdir, "eps.json")) or not anterior or post.get("video_externo"):
        raise RuntimeError("la pieza no es un capítulo ya renderizado y masterizado")
    if post.get("_reparto_voz") != "eleven":
        raise RuntimeError("las voces no están archivadas (reparto distinto de ElevenLabs): no se regraba")
    res["renderizado_anterior"] = post.get("renderizado")
    control_antes = leer(os.path.join(pdir, "control_audio.json")) or {}
    version = os.environ.get("DIBUJO", "pulido")
    escribir(os.path.join(RAIZ, "equipo", "control", "dibujo.json"), {"version": version})   # solo en esta copia; no se sube

    voces, cache = os.path.join(pdir, "voces"), "/tmp/neogest-render/eleven-cache"
    os.makedirs(voces, exist_ok=True); os.makedirs(cache, exist_ok=True)
    correr([sys.executable, "herramientas/archivo_voces.py", "bajar", cache])
    if not voces_anteriores(pid, voces, cache):
        res["motivos"].append("aviso: sin voces de teléfono/invitados del render anterior (si el capítulo las lleva, se queda el vídeo que había)")

    trabajo = tempfile.mkdtemp(prefix=f"dib_{pid}_")
    t = time.time()
    mp4, corto, motivo = dibujar(pid, trabajo, cache)
    res["segundos"]["dibujar"] = round(time.time() - t)
    if not mp4:
        raise RuntimeError(motivo)
    if (post.get("tiktok") or {}).get("video_corto") and not corto:
        raise RuntimeError("no salió la versión corta de TikTok")

    t = time.time()
    sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]
    import publicar_gh as P
    antes_master = P.masterizar_externo(mp4)
    res["audio_master"] = antes_master
    P.controlar_audio(mp4, [], [], {}, trabajo, guion=os.path.join(pdir, "guion.json"))
    control = dict(P.CONTROL_AUDIO)
    lufs, pico = P._lufs_pico(mp4)
    control.update(lufs=lufs, pico_dbfs=pico)
    res["control_audio"] = control
    res["duracion_s"] = round(duracion(mp4), 2)

    viejo = os.path.join(trabajo, "anterior.mp4")
    subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", viejo, anterior], check=True)
    res["duracion_anterior_s"] = round(duracion(viejo), 2)
    res["parecido_audio"] = round(parecido(mp4, viejo), 4)
    for i, frac in enumerate((0.01, 0.18, 0.36, 0.54, 0.72, 0.88)):
        for nombre, f, d in (("nuevo", mp4, res["duracion_s"]), ("antes", viejo, res["duracion_anterior_s"])):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{d * frac:.2f}", "-i", f, "-frames:v", "1", "-vf", "scale=540:-1",
                            os.path.join(salida, f"{nombre}_{i}.jpg")], check=False)
    for f in (mp4, corto):
        if f:
            shutil.copy(f, salida)

    # Calidad sobre el vídeo nuevo, igual que tras un render normal (en esta copia; no se sube nada al repo)
    ahora = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    prueba = {k: v for k, v in post.items() if k != "_video_externo_usado"}
    prueba.update(video_externo="file://" + mp4, renderizado=ahora)
    escribir(os.path.join(pdir, "post.json"), prueba)
    escribir(os.path.join(pdir, "control_audio.json"), control)
    if os.path.exists(os.path.join(pdir, "calidad.json")):
        os.remove(os.path.join(pdir, "calidad.json"))
    import calidad_api as CA
    modo = CA._modo_respaldo()
    clave = os.environ.get("ANTHROPIC_API_KEY")
    directo = modo == "forzar" or (modo == "auto" and not clave)
    cliente = sistema = None
    if not directo:
        import anthropic
        cliente, sistema = anthropic.Anthropic(api_key=clave, max_retries=0, timeout=240.0), CA._sistema()
    for intento in range(3):   # sin veredicto (cuota, red) se reintenta; un rechazo no
        if intento:
            time.sleep(90)
        res["calidad_resultado"] = CA.evaluar_lote(cliente, sistema, [pid], modo, directo)
        if os.path.exists(os.path.join(pdir, "calidad.json")):
            break
    calidad = leer(os.path.join(pdir, "calidad.json"))
    res["calidad"] = calidad
    res["segundos"]["control_y_calidad"] = round(time.time() - t)

    if not calidad or calidad.get("aprobado") is not True or float(calidad.get("nota") or 0) < 90:
        res["motivos"].append("Calidad no lo aprueba: " + ("; ".join((calidad or {}).get("motivos") or []) or "sin veredicto")[:600])
    if res["duracion_s"] > MAX_S:
        res["motivos"].append(f"dura {res['duracion_s']} s (máximo {MAX_S:.0f})")
    if control_antes.get("aprobado") is True and control.get("aprobado") is not True:
        res["motivos"].append("control de audio peor que antes: " + "; ".join(control.get("bloqueos") or ["sin resultado"])[:300])
    if res["parecido_audio"] < PARECIDO_MIN or abs(res["duracion_s"] - res["duracion_anterior_s"]) > 0.5:
        res["motivos"].append(f"el audio no es el del vídeo anterior (parecido {res['parecido_audio']})")
    res["ok"] = not [m for m in res["motivos"] if not m.startswith("aviso")]

    qc = leer(mp4 + ".qc.json") or {}
    base = f"https://github.com/{REPO}/releases/download/render/"
    res["post"] = {"renderizado": ahora, "asset": f"{pid}_B.mp4", "_video_externo_usado": base + f"{pid}_B.mp4", "_duracion_s": round(res["duracion_s"], 1),
                   "video_corto": base + f"{pid}_B_corto.mp4" if corto else None, "ab_pausa": qc.get("ab_pausa"), "ab_hueco_s": qc.get("ab_hueco_s"), "_dibujo": version}
    if subir and res["ok"]:
        for tag, f in (("render", mp4), ("render", corto), ("cola", mp4)):
            if f:
                subprocess.run(["gh", "release", "upload", tag, f, "--clobber", "-R", REPO], check=True)
        res["subido"] = True


def aplicar(carpeta, horas=6, ahora=None):
    ahora = ahora or dt.datetime.now(dt.timezone.utc)
    cambiados, igual = [], {}
    for f in sorted(glob.glob(os.path.join(carpeta, "**", "resumen.json"), recursive=True)):
        r = leer(f) or {}
        pid = r.get("pid")
        if not pid:
            continue
        pdir = os.path.join(RAIZ, "cola", pid)
        post = leer(os.path.join(pdir, "post.json"))
        motivo = None
        if not (r.get("ok") and r.get("subido")):
            motivo = "; ".join(r.get("motivos") or ["no aprobado o no subido"])
        elif not post or os.path.exists(os.path.join(RAIZ, "publicados", pid)):
            motivo = "ya no está en la cola"
        elif post.get("renderizado") != r.get("renderizado_anterior") or post.get("asset") != f"{pid}.mp4":
            motivo = "la pieza cambió en main mientras se dibujaba"
        elif dt.datetime.fromisoformat(post["cuando"]) - ahora < dt.timedelta(hours=horas):
            motivo = f"sale en menos de {horas} h"
        if motivo:
            igual[pid] = motivo
            continue
        n = dict(r["post"])
        corto = n.pop("video_corto", None)
        ab = {k: n.pop(k, None) for k in ("ab_pausa", "ab_hueco_s")}
        post.update(n)
        for k, v in ab.items():
            post.pop(k, None) if v is None else post.__setitem__(k, v)
        if corto:
            post["tiktok"] = {**(post.get("tiktok") or {}), "video_corto": corto}
        post.pop("_master_ciclo", None)
        escribir(os.path.join(pdir, "post.json"), post)
        escribir(os.path.join(pdir, "calidad.json"), r["calidad"])
        escribir(os.path.join(pdir, "control_audio.json"), r["control_audio"])
        cambiados.append(pid)
    print(json.dumps({"cambiados": cambiados, "se_quedan_como_estaban": igual}, ensure_ascii=False, indent=1))
    return cambiados, igual


if __name__ == "__main__":
    if sys.argv[1] == "render":
        render(sys.argv[2], sys.argv[3], "--subir" in sys.argv)
    elif sys.argv[1] == "aplicar":
        aplicar(sys.argv[2], int(sys.argv[sys.argv.index("--horas") + 1]) if "--horas" in sys.argv else 6)
    else:
        sys.exit(__doc__)
