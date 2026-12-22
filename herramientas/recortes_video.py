#!/usr/bin/env python3
"""Parte de E/S de los recortes (ffmpeg, Whisper local, gh): ver herramientas/recortes.py para la lógica pura y el contexto.

Sin coste: solo ffmpeg y Whisper (faster-whisper, CPU, gratis) sobre el mp4 final del episodio que sigue en la release «render».
Nunca llama a Gemini ni a ElevenLabs y no toca ninguna voz.
"""
import datetime as dt
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recortes as R  # noqa: E402
import formato_serie as FS  # noqa: E402  10/12/2026: final nuevo (pregunta_final)

RAIZ = R.RAIZ
FUENTES = os.path.join(RAIZ, "herramientas", "fonts", "Montserrat-VF.ttf")
LOGO = os.path.join(RAIZ, "equipo", "perfil_kit", "logo_neogest_lab_oficial.png")
W, H = 1080, 1920
FONDO = (7, 18, 38)          # #071226 (paleta 2026)
TURQUESA, VERDE = (18, 184, 200), (141, 198, 63)
LUFS_OBJ, PICO_MAX = -14.0, -1.0


def log(m):
    print(m, flush=True)


def ejecutar(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError("%s falló: %s" % (cmd[0], (r.stderr or r.stdout)[-400:]))
    return r


def gh(*args, check=True):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError("gh %s: %s" % (" ".join(args[:3]), r.stderr.strip()[-300:]))
    return r


# ---------------------------------------------------------------- medidas


def duracion(ruta):
    r = ejecutar(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", ruta])
    return float(r.stdout.strip())


def medir(ruta):
    """{'lufs', 'pico_dbfs', 'duracion_s', 'ancho', 'alto'} del mp4 o wav (ebur128 con pico real)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", ruta, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    li = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    out = {"lufs": float(li[-1]) if li else None, "pico_dbfs": float(pk[-1]) if pk else None, "duracion_s": round(duracion(ruta), 2)}
    if ruta.endswith(".mp4"):
        p = ejecutar(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", ruta])
        a, b = p.stdout.strip().split(",")[:2]
        out["ancho"], out["alto"] = int(a), int(b)
    return out


def audio_ok(m):
    return m["lufs"] is not None and -14.7 <= m["lufs"] <= -13.3 and m["pico_dbfs"] is not None and m["pico_dbfs"] <= PICO_MAX


# ---------------------------------------------------------------- Whisper (gratis, local)


def transcribir(video):
    """[(palabra, inicio, fin)] con marcas por palabra. Se pasa el audio ya decodificado (evita depender de la versión de PyAV)."""
    import numpy as np
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    modelo = WhisperModel(os.environ.get("RECORTES_WHISPER", "small"), device="cpu", compute_type="int8")
    segs, _ = modelo.transcribe(audio, language="es", word_timestamps=True, beam_size=1, condition_on_previous_text=False)
    return [(w.word.strip(), float(w.start), float(w.end)) for s in segs for w in (s.words or [])]


# ---------------------------------------------------------------- imágenes (PIL): tarjeta de marca y gancho en pantalla


def _fuente(tam, peso="Bold"):
    from PIL import ImageFont
    f = ImageFont.truetype(FUENTES, tam)
    try:
        f.set_variation_by_name(peso)
    except Exception:
        pass
    return f


CAJA_LOGO = (119, 578, 962, 1037)     # recuadro del logo en la promo final de los episodios (1080x1920)


def _logo_de_la_promo(fotograma):
    """Recorta de la promo final del propio episodio el recuadro del logo oficial 2026 (el mismo que ven los espectadores, nítido). None si no coincide."""
    from PIL import Image
    try:
        im = Image.open(fotograma).convert("RGB")
        caja = im.crop(CAJA_LOGO)
        interior = caja.getpixel((caja.width // 2, caja.height - 40))
        esquina = caja.getpixel((30, caja.height // 2))
        if im.size == (W, H) and max(interior) < 45 and max(esquina) < 45:
            return caja
    except Exception:
        pass
    return None


def tarjeta_png(ruta, fotograma_promo=None):
    """Tarjeta de cierre MÍNIMA (1,6 s por defecto: el recorte acaba en el remate): logo oficial 2026, «Todo un mundo de apps, hecho para ti.» y la llamada a ver el episodio completo en el perfil (sin URL en pantalla).
    El logo se toma de la promo final del episodio (nítido y exacto); si no se puede, del kit del repo."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    img = Image.new("RGB", (W, H), FONDO)
    brillo = Image.new("RGB", (W, H), (0, 0, 0))
    ImageDraw.Draw(brillo).ellipse((W // 2 - 560, 470, W // 2 + 560, 1150), fill=(10, 70, 96))
    img = ImageChops.add(img, brillo.filter(ImageFilter.GaussianBlur(120)))
    caja = _logo_de_la_promo(fotograma_promo) if fotograma_promo else None
    if caja is not None:
        mascara = Image.new("L", caja.size, 0)
        ImageDraw.Draw(mascara).rounded_rectangle((0, 0, caja.width - 1, caja.height - 1), radius=48, fill=255)
        img.paste(caja, (CAJA_LOGO[0], 560), mascara)
    else:
        logo = Image.open(LOGO).convert("RGB")
        ancho = 900
        logo = logo.resize((ancho, int(logo.height * ancho / logo.width)), Image.LANCZOS)
        capa = Image.new("RGB", (W, H), (0, 0, 0))
        capa.paste(logo, ((W - ancho) // 2, 470))
        img = ImageChops.screen(img, capa)
    d = ImageDraw.Draw(img)
    for x in range(W):                           # barra superior turquesa → verde, como en los vídeos del canal
        t = x / (W - 1)
        d.line([(x, 0), (x, 7)], fill=tuple(int(a + (b - a) * t) for a, b in zip(TURQUESA, VERDE)))
    f1 = _fuente(52, "SemiBold")   # 22/12/2026: cierre vigente, sin «By Neogest Lab»
    for i, t1 in enumerate(("Todo un mundo de apps,", "hecho para ti.")):
        d.text(((W - d.textlength(t1, font=f1)) / 2, 1060 + i * 68), t1, font=f1, fill=(255, 255, 255))
    bx0, by0, bx1, by1 = 110, 1220, W - 110, 1480
    boton = Image.new("RGB", (bx1 - bx0, by1 - by0))
    bd = ImageDraw.Draw(boton)
    for x in range(boton.width):
        t = x / (boton.width - 1)
        bd.line([(x, 0), (x, boton.height)], fill=tuple(int(a + (b - a) * t) for a, b in zip(TURQUESA, VERDE)))
    mascara = Image.new("L", boton.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0, 0, boton.width - 1, boton.height - 1), radius=46, fill=255)
    img.paste(boton, (bx0, by0), mascara)
    d = ImageDraw.Draw(img)
    f2 = _fuente(66, "ExtraBold")
    for i, linea in enumerate(("Episodio completo", "en el perfil")):
        d.text(((W - d.textlength(linea, font=f2)) / 2, by0 + 38 + i * 100), linea, font=f2, fill=FONDO)
    f3 = _fuente(46, "SemiBold")
    t3 = "@neogestlab"
    d.text(((W - d.textlength(t3, font=f3)) / 2, 1560), t3, font=f3, fill=(190, 215, 225))
    img.save(ruta)
    return ruta


def _partir(texto, fuente, ancho_max, d):
    lineas, actual = [], ""
    for pal in texto.split():
        prueba = (actual + " " + pal).strip()
        if d.textlength(prueba, font=fuente) <= ancho_max or not actual:
            actual = prueba
        else:
            lineas.append(actual)
            actual = pal
    if actual:
        lineas.append(actual)
    return lineas


def hook_png(texto, ruta):
    """Gancho en pantalla de los primeros segundos: caja oscura con texto blanco en mayúsculas arriba, como el título fijo de los capítulos."""
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for tam in (84, 76, 68, 60, 54, 48, 42):
        f = _fuente(tam, "ExtraBold")
        lineas = _partir(texto, f, 860, d)
        if len(lineas) <= 4:
            break
    alto_l = int(tam * 1.22)
    alto = alto_l * len(lineas) + 70
    y0 = 215
    d.rounded_rectangle((70, y0, W - 70, y0 + alto), radius=34, fill=(8, 12, 22, 215))
    for i, l in enumerate(lineas):
        d.text(((W - d.textlength(l, font=f)) / 2, y0 + 35 + i * alto_l), l, font=f, fill=(255, 255, 255, 255))
    img.save(ruta)
    return ruta


# ---------------------------------------------------------------- render del recorte


def _loudnorm_json(wav, tp):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af",
                        "loudnorm=I=%s:TP=%s:LRA=11:print_format=json" % (LUFS_OBJ, tp), "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        raise RuntimeError("loudnorm no devolvió medidas")
    return json.loads(m.group(0))


def masterizar_audio(raw, salida, tp=-1.5):
    """Dos pasadas de loudnorm lineal a −14 LUFS con pico real ≤ tp (−1,5 deja margen para el AAC)."""
    j = _loudnorm_json(raw, tp)
    af = ("loudnorm=I=%s:TP=%s:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true,"
          "aresample=48000,alimiter=limit=0.84:level=false") % (LUFS_OBJ, tp, j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"])
    ejecutar(["ffmpeg", "-hide_banner", "-y", "-i", raw, "-af", af, "-ar", "48000", "-ac", "2", salida])
    return salida


def tramos_de(v, fps=30):
    """[(ini, fin)] de los tramos a pegar, ajustados a fotograma entero (así audio y vídeo de cada tramo miden lo mismo y no se desincronizan)."""
    segs = v.get("segmentos") or [[v["ini"], v["fin"]]]
    return [(round(round(float(a) * fps) / fps, 4), round(round(float(b) * fps) / fps, 4)) for a, b in segs]


def filtros_union(segs, tarjeta_s, t0_promo, apertura_s=0.3):
    """(filtro_audio, filtro_video, contenido_s) para pegar los tramos `segs` del episodio y la tarjeta final. Función pura (se prueba sin ffmpeg).
    Audio: cada tramo entra y sale con un fundido corto (R.FUNDIDO_UNION_S a cada lado de una unión: sin chasquido ni palabra cortada en seco);
    el primero entra en 20 ms y el último sale en 0,22 s hacia la música de la tarjeta (cola de la promo del episodio).
    Vídeo: cortes secos; si el primer tramo empieza en el fotograma 0 del episodio, se salta el fundido de entrada del título fijo
    (`apertura_s`) repitiendo el primer fotograma con el título ya entero: título en pantalla desde el fotograma 0."""
    fa, fv, n = [], [], len(segs)
    u = R.FUNDIDO_UNION_S
    for k, (a, b) in enumerate(segs):
        d = b - a
        ent = 0.02 if k == 0 else u
        sal = 0.22 if k == n - 1 else u
        fa.append("[0:a]atrim=start=%.4f:end=%.4f,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=%.2f,afade=t=out:st=%.4f:d=%.2f[a%d]"
                  % (a, b, ent, max(0.0, d - sal), sal, k))
        vs = max(a, apertura_s) if k == 0 and a < apertura_s else a
        pad = vs - a
        fv.append("[0:v]trim=start=%.4f:end=%.4f,setpts=PTS-STARTPTS,fps=30,scale=%d:%d,setsar=1,format=yuv420p%s[v%d]"
                  % (vs, b, W, H, (",tpad=start_duration=%.4f:start_mode=clone" % pad) if pad > 0.005 else "", k))
    fa.append("[0:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.12,afade=t=out:st=%.3f:d=%.2f[ac]"
              % (t0_promo, t0_promo + tarjeta_s, max(0.0, tarjeta_s - 0.55), min(0.55, tarjeta_s)))
    fa.append("%s[ac]concat=n=%d:v=0:a=1[a]" % ("".join("[a%d]" % k for k in range(n)), n + 1))
    fv.append("%sconcat=n=%d:v=1:a=0[vc]" % ("".join("[v%d]" % k for k in range(n)), n) if n > 1 else "[v0]null[vc]")
    return ";".join(fa), fv, round(sum(b - a for a, b in segs), 3)


# 21/12/2026 (orden del dueño «quita la música de todos, no quiero líos»): YouTube Content ID reclamó la música Pixabay de los episodios
# (comedia:2, :3 y :4). Los rehechos reutilizan el mp4 original, que la lleva mezclada: antes de cortar se separa la voz con Demucs (gratis, CPU)
# y se le pone debajo una pista de Kevin MacLeod (CC BY 4.0, carpeta musica/) con su crédito en el post. Si la separación falla, la pieza se
# DESCARTA: nunca se publica un rehecho con la música original.
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUSICA_LIBRE = [("fluffing_a_duck.mp3", "Fluffing a Duck"), ("monkeys_spinning_monkeys.mp3", "Monkeys Spinning Monkeys"),
                ("sneaky_snitch.mp3", "Sneaky Snitch"), ("life_of_riley.mp3", "Life of Riley")]


def pista_libre(slug):
    """(archivo, título) de Kevin MacLeod para el episodio: la misma rotación que gen_episodios.py (número del episodio % 4)."""
    try:
        i = int(str(slug)[:3]) % len(MUSICA_LIBRE)
    except ValueError:
        i = 0
    return MUSICA_LIBRE[i]


def credito_libre(slug):
    t = pista_libre(slug)[1]
    return {"titulo": t, "autor": "Kevin MacLeod", "licencia": "CC BY 4.0", "url": "https://incompetech.com",
            "atribucion": 'Música: "%s" de Kevin MacLeod (incompetech.com), licencia CC BY 4.0' % t}


def limpiar_musica(video, slug, tmp, volumen=0.10):
    """Devuelve un mp4 con el mismo vídeo y el audio = solo voz (Demucs, 2 pistas) + música libre de Kevin MacLeod en bucle, baja.
    Lanza RuntimeError si no se puede (la pieza se descarta)."""
    d = os.path.join(tmp, "sin_musica")
    os.makedirs(d, exist_ok=True)
    wav = os.path.join(d, "orig.wav")
    ejecutar(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", video, "-vn", "-ac", "2", "-ar", "44100", wav])
    r = subprocess.run([sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-d", "cpu", "-o", d, wav],
                       capture_output=True, text=True)
    voz = os.path.join(d, "htdemucs", "orig", "vocals.wav")
    if r.returncode or not os.path.exists(voz):
        raise RuntimeError("no se pudo quitar la música original (Demucs): " + (r.stderr or r.stdout)[-300:])
    archivo, _ = pista_libre(slug)
    pista = os.path.join(RAIZ, "musica", archivo)
    if not os.path.exists(pista):
        raise RuntimeError("falta la pista libre " + pista)
    salida = os.path.join(d, os.path.basename(video))
    ejecutar(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", video, "-i", voz, "-stream_loop", "-1", "-i", pista,
              "-filter_complex", "[2:a]volume=%.2f[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]" % volumen,
              "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", salida])
    log("  %s: música original quitada (Demucs) y puesta «%s» de Kevin MacLeod" % (slug, pista_libre(slug)[1]))
    return salida


def renderizar_recorte(src, v, hook, salida, cfg, tmp):
    """Pega los tramos de `v` (versión exprés: gancho + golpe + remate…; o un solo tramo [v.ini, v.fin]), añade la tarjeta de marca mínima y
    masteriza el audio. `hook`: texto extra en pantalla (la versión exprés no lleva: el gancho ya trae el título fijo). Devuelve las medidas."""
    total = duracion(src)
    tarjeta_s = float(cfg["tarjeta_s"])
    segs = tramos_de(v)
    ultimo = os.path.join(tmp, "promo.png")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", "%.2f" % max(0.0, total - 0.4), "-i", src, "-frames:v", "1", ultimo])
    card = tarjeta_png(os.path.join(tmp, "tarjeta.png"), ultimo)
    hook_s = 2.8
    # --- audio: voz y música de los tramos + cola de música de la promo del episodio como fondo de la tarjeta
    t0 = max(0.0, total - R.PROMO_FINAL_S + 0.15)
    fa, fv, dur = filtros_union(segs, tarjeta_s, t0)
    raw = os.path.join(tmp, "audio_raw.wav")
    ejecutar(["ffmpeg", "-hide_banner", "-y", "-i", src, "-filter_complex", fa, "-map", "[a]", "-ar", "48000", "-ac", "2", raw])
    maestro = os.path.join(tmp, "audio_maestro.wav")
    medidas = None
    for tp in (-1.5, -2.0, -2.5):
        masterizar_audio(raw, maestro, tp)
        # --- vídeo
        vf = list(fv)
        entradas = ["-i", src, "-loop", "1", "-framerate", "30", "-t", "%.2f" % tarjeta_s, "-i", card]
        base = "[vc]"
        if hook:
            hook_img = hook_png(hook, os.path.join(tmp, "hook.png"))
            entradas += ["-loop", "1", "-framerate", "30", "-t", "%.2f" % hook_s, "-i", hook_img]
            vf.append("[2:v]format=rgba,fade=t=out:st=%.2f:d=0.35:alpha=1[hk]" % (hook_s - 0.35))
            vf.append("[vc][hk]overlay=0:0:eof_action=pass,format=yuv420p[vh]")
            base = "[vh]"
        vf.append("[1:v]format=yuv420p,setsar=1,fade=t=in:st=0:d=0.15[cd]")
        vf.append("%s[cd]concat=n=2:v=1:a=0[v]" % base)
        cmd = ["ffmpeg", "-hide_banner", "-y"] + entradas + ["-i", maestro, "-filter_complex", ";".join(vf),
               "-map", "[v]", "-map", "%d:a" % (3 if hook else 2), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
               "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", salida]
        ejecutar(cmd)
        medidas = medir(salida)
        if audio_ok(medidas):
            break
        log("  audio fuera de rango (%s); se repite con más margen de pico" % medidas)
    medidas["contenido_s"] = dur
    return medidas


# ---------------------------------------------------------------- análisis de un episodio


def info_episodio(carpeta):
    """Datos reales del episodio (eps.json, guion.json, post.json) o None si faltan."""
    eps = R.leer_json(os.path.join(carpeta, "eps.json"))
    if not (isinstance(eps, list) and eps and isinstance(eps[0], dict) and eps[0].get("escenas")):
        return None
    ep = eps[0]
    guion = R.leer_json(os.path.join(carpeta, "guion.json"), {}) or {}
    post = R.leer_json(os.path.join(carpeta, "post.json"), {}) or {}
    pe = FS.final_de(guion) or (guion.get("pregunta_existencial") if isinstance(guion.get("pregunta_existencial"), dict) else {})   # 10/12/2026: final nuevo o antiguo
    # el golpe del giro (`giro: true` en la escena, manual de humor v8): si eps.json no lo trae, se toma de guion.json por el texto de la réplica
    giros = {R.norm(g.get("v") or g.get("t") or "") for g in (guion.get("escenas") or []) if isinstance(g, dict) and g.get("giro") is True}
    giros.discard("")
    for e in ep["escenas"]:
        if isinstance(e, dict) and not e.get("giro") and R.norm(e.get("v") or e.get("t") or "") in giros:
            e["giro"] = True
    return {"ep": ep, "guion": guion, "post": post, "titulo_fijo": ep.get("titulo_fijo") or guion.get("titulo_fijo") or "",
            "promesa": guion.get("promesa") or "", "pregunta": pe.get("texto") or ""}


def analizar_episodio(slug, carpeta, video, cfg, registro):
    """Transcribe, alinea escenas y devuelve (info, esc, total_s, tramos). Lanza si no se puede alinear con garantías."""
    info = info_episodio(carpeta)
    if not info:
        raise RuntimeError("sin eps.json con escenas")
    escenas = info["ep"]["escenas"]
    palabras = transcribir(video)
    al = R.alinear_escenas([e.get("v") or e.get("t") or "" for e in escenas], palabras)
    if al is None:
        raise RuntimeError("no se pudieron alinear las escenas con la voz (se omite: no se corta a ciegas)")
    esc = R.escenas_con_tiempos(escenas, al)
    total = duracion(video)
    claves, ocupadas = R.hechos_y_ocupadas(registro, slug)
    tramos = R.elegir_tramos(esc, total, cfg, hechos=claves, ocupadas=ocupadas, slug=slug)
    return info, esc, total, tramos


def info_tramo(info, esc, tr):
    """Datos para los textos del recorte: solo lo que dice el episodio."""
    d = {"titulo_fijo": info["titulo_fijo"], "promesa": info["promesa"], "pregunta": info["pregunta"]}
    pre = [e for e in esc if e["e"] == "pregunta"]
    if not d["pregunta"] and pre:
        d["pregunta"] = pre[0]["texto"]
    cierre = [e for e in esc if e["e"] == "cierre"]
    d["ensenanza"] = cierre[0]["texto"] if cierre else ""
    d["cita"] = esc[tr.get("ancla", tr["lo"])]["texto"]
    return d


# ---------------------------------------------------------------- generar (workflow)


def capitulos_reales():
    """Horas de los capítulos: los publicados (su hora real) y los de cola/ (su `cuando`). Los recortes no cuentan."""
    out = []
    for f in glob.glob(os.path.join(R.PUBLICADOS, "*", "resultado.json")):
        r = R.leer_json(f, {})
        p = R.leer_json(os.path.join(os.path.dirname(f), "post.json"), {})
        t = R.fecha((r or {}).get("publicado"))
        if t and isinstance(p, dict) and p.get("tipo", "reel") == "reel":
            out.append(t)
    for f in glob.glob(os.path.join(R.COLA, "*", "post.json")):
        p = R.leer_json(f, {})
        t = R.fecha((p or {}).get("cuando"))
        if t and isinstance(p, dict) and p.get("tipo", "reel") == "reel":
            out.append(t)
    return out


def recortes_existentes():
    """Horas de recortes ya en cola o publicados (para repartir sin pisarlos) y redes ya asignadas por día."""
    horas, redes = [], {}
    for pid, p, t in R.recortes_en_cola():
        if t:
            horas.append(t)
            dia = t.astimezone(R.MADRID).date()
            for red in ("youtube", "facebook", "tiktok"):
                if not (p.get(red) or {}).get("omitir"):
                    redes.setdefault(dia, {}).setdefault(red, 0)
                    redes[dia][red] += 1
    for f in glob.glob(os.path.join(R.PUBLICADOS, "*", "resultado.json")):
        p = R.leer_json(os.path.join(os.path.dirname(f), "post.json"), {})
        if R.es_recorte(p):
            t = R.fecha((R.leer_json(f, {}) or {}).get("publicado"))
            if t:
                horas.append(t)
    return horas, redes


def assets_release(detalle=False):
    """Nombres de los ficheros de la release «render» (REST, con paginación: la API GraphQL de `gh release view` no siempre está disponible).
    detalle=True devuelve {nombre: fecha_de_subida}."""
    rel = json.loads(gh("api", "repos/%s/releases/tags/%s" % (R.REPO, R.RELEASE_VIDEO)).stdout)
    r = gh("api", "--paginate", "repos/%s/releases/%s/assets?per_page=100" % (R.REPO, rel["id"]), "--jq", r'.[] | "\(.name)\t\(.created_at)"')
    out = {}
    for l in r.stdout.splitlines():
        if "\t" in l:
            n, c = l.strip().split("\t", 1)
            out[n] = c
    return out if detalle else set(out)


def limpiar_assets(ahora, dias=4):
    """Borra de la release «render» los mp4 de recortes que ya no hacen falta (el vídeo no se guarda, DIRECTIVA §7): publicados hace más de
    `dias` días (TikTok ya los espejó) y los huérfanos (rechazados, expirados o movidos a errores) con más de 12 h."""
    todos = {n: c for n, c in assets_release(True).items() if n.startswith(R.PREFIJO)}
    en_cola = {os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(R.COLA, R.PREFIJO + "*", "post.json"))}
    publicados = {}
    for f in glob.glob(os.path.join(R.PUBLICADOS, R.PREFIJO + "*", "resultado.json")):
        publicados[os.path.basename(os.path.dirname(f))] = R.fecha((R.leer_json(f, {}) or {}).get("publicado"))
    borrados = 0
    for nombre, creado in todos.items():
        pid = nombre[:-4] if nombre.endswith(".mp4") else nombre
        if pid in en_cola:
            continue
        t = publicados.get(pid)
        c = R.fecha(creado)
        viejo = (t and ahora - t > dt.timedelta(days=dias)) or (t is None and c and ahora - c > dt.timedelta(hours=12))
        if viejo and gh("release", "delete-asset", R.RELEASE_VIDEO, nombre, "-y", check=False).returncode == 0:
            borrados += 1
    return borrados


def listar_fuentes(cfg, ahora):
    """Episodios publicados hace ≥ min_horas con su mp4 aún en la release «render»: [(slug, carpeta, asset, publicado)] del más nuevo al más viejo."""
    assets = assets_release()
    out = []
    minimo = ahora - dt.timedelta(hours=float(cfg["min_horas_tras_capitulo"]))
    for f in glob.glob(os.path.join(R.PUBLICADOS, "*jambo*", "resultado.json")):
        carpeta = os.path.dirname(f)
        slug = os.path.basename(carpeta)
        res = R.leer_json(f, {}) or {}
        post = R.leer_json(os.path.join(carpeta, "post.json"), {}) or {}
        pub = R.fecha(res.get("publicado"))
        if not (pub and res.get("media_id") and post.get("tipo", "reel") == "reel" and os.path.exists(os.path.join(carpeta, "eps.json"))):
            continue
        if pub > minimo or str(post.get("renderizado") or "")[:10] < str(cfg["desde_render"]):
            continue
        asset = slug + ".mp4"
        if asset in assets:
            out.append((slug, carpeta, asset, pub))
    out.sort(key=lambda x: x[3], reverse=True)
    return out


def construir_post(slug, info, esc, tr, cfg, cuando, redes, url, ident):
    base = info["post"]
    ti = info_tramo(info, esc, tr)
    tx = R.textos_recorte(tr["tramo"], ti, base)
    yt, fb = dict(tx["youtube"]), dict(tx["facebook"])
    if not redes.get("youtube"):
        yt["omitir"] = True
    if not redes.get("facebook"):
        fb["omitir"] = True
    post = {
        "tipo": "recorte",
        "compartir_en_feed": True,
        "prueba_no_seguidores": False,
        "formato": base.get("formato", "Serie El Jambo"),
        "publico": base.get("publico", "barrio"),
        "portada_ms": 500,                 # el gancho con el título fijo ya entero
        "monetizacion": (base.get("monetizacion") if "prueba gratuita" not in str(base.get("monetizacion")).lower() else None) or {"objetivo": "visita_perfil", "oferta": "catálogo en neogestlab.com (texto del post)",
                                                     "paso_embudo": "alcance → visita al perfil → web"},
        "musica": credito_libre(slug),
        "musica_atribucion_requerida": True,
        "motor": "recorte-ffmpeg",
        "motor_voz": base.get("motor_voz", "voz_disenada"),
        "texto": tx["texto"],
        "cuando": cuando.isoformat(timespec="seconds"),
        "formula": "Versión exprés de El Jambo que sabe (gancho + golpe del giro + remate)",
        "_fuentes": [],
        "_comprobado": "Recorte de un episodio ya publicado y aprobado; sin cifras nuevas ni funciones de apps.",
        "comentario_fijado": tx["comentario_fijado"],
        "youtube": yt,
        "facebook": fb,
        "tiktok": {"video_corto": url, **({} if redes.get("tiktok") else {"omitir": True})},
        "recorte": {"episodio": slug, "tramo": tr["tramo"], "clave": tr["clave"], "escenas": list(tr.get("escenas") or [tr["lo"], tr["hi"]])},
        "_nota_creador": "Generado por herramientas/recortes.py (ffmpeg sobre el vídeo ya publicado; sin Gemini ni ElevenLabs).",
        "video_externo": url,
        "renderizado": False,
    }
    lineas = [l for l in post["texto"].split("\n") if not l.strip().startswith("Música:")]
    while lineas and not lineas[-1].strip():
        lineas.pop()
    post["texto"] = "\n".join(lineas + ["", credito_libre(slug)["atribucion"]])
    post, cambios = R.corregir_post(post)      # autocorrección determinista (título sin emoji ≤ 45, hashtags, cierre, aviso...)
    if cambios:
        log("  %s: texto autocorregido (%s)" % (ident, "; ".join(cambios)[:300]))
    problemas = R.problemas_texto(post)
    if problemas:   # lo que no se puede arreglar solo: la pieza se DESCARTA antes de subir el vídeo y de entrar en cola
        raise RuntimeError("texto del recorte no válido: " + "; ".join(problemas))
    return post


def generar(max_n, simular):
    cfg = R.cargar_config()
    ahora = dt.datetime.now(R.UTC)
    if not R.publicacion_permitida(cfg):
        log("Recortes apagados (equipo/control/recortes.json → activo: false). No se hace nada.")
        return 0
    if not R.dentro_de_fechas(cfg, ahora):
        log("Pasada la fecha_fin (%s): no se generan más recortes." % cfg.get("fecha_fin"))
        return 0
    registro = R.cargar_registro()
    pesos = R.pesos_franja(open(R.APRENDIZAJE, encoding="utf-8").read() if os.path.exists(R.APRENDIZAJE) else "")
    existentes, ya_redes = recortes_existentes()
    huecos = R.calendario(ahora, cfg, capitulos_reales(), existentes, pesos)
    n_obj = min(len(huecos), int(max_n or cfg["max_por_ejecucion"]), int(cfg["max_por_ejecucion"]))
    log("Huecos libres: %d · se generarán hasta %d recortes" % (len(huecos), n_obj))
    if n_obj <= 0:
        return 0
    agotados = registro.setdefault("agotados", {})
    fuentes = [f for f in listar_fuentes(cfg, ahora) if not R.agotado_vigente(agotados.get(f[0]))]
    log("Episodios con vídeo disponible y tramos por sacar: %s" % ", ".join(f[0] for f in fuentes))
    if simular:
        for h, k, n in huecos[:n_obj]:
            log("  hueco %s (%d/%d)" % (h.isoformat(timespec="minutes"), k + 1, n))
        return 0
    trabajo = tempfile.mkdtemp(prefix="recortes_")
    try:
        candidatos, fuentes_ok = [], {}
        analizados = 0
        for slug, carpeta, asset, pub in fuentes:
            if (len(candidatos) >= n_obj and len(fuentes_ok) >= 3) or analizados >= 8:
                break
            analizados += 1
            try:
                gh("release", "download", R.RELEASE_VIDEO, "-p", asset, "-D", trabajo, "--clobber")
                video = limpiar_musica(os.path.join(trabajo, asset), slug, trabajo)
                info, esc, total, tramos = analizar_episodio(slug, carpeta, video, cfg, registro)
            except Exception as e:   # un episodio que falla no frena a los demás ni a los capítulos
                log("  %s: omitido (%s)" % (slug, str(e)[:200]))
                if "alinear" in str(e) or "eps.json" in str(e):
                    agotados[slug] = {"motivo": str(e)[:160], "fecha": ahora.isoformat(timespec="seconds")}   # no se reintenta cada vez
                continue
            if not tramos:
                agotados[slug] = {"motivo": R.MOTIVO_SIN_EXPRES, "fecha": ahora.isoformat(timespec="seconds")}
                os.remove(video)
                continue
            log("  %s: versión exprés de %.1f s (escenas %s, tramos %s)" % (slug, tramos[0]["dur"], tramos[0]["escenas"], tramos[0]["segmentos"]))
            fuentes_ok[slug] = (carpeta, video, info, esc)
            candidatos.append([(slug, t) for t in tramos])
        elegidos = R.intercalar(candidatos)[:n_obj]
        hechos = 0
        for (slug, tr), (hora, k, n) in zip(elegidos, huecos):
            carpeta, video, info, esc = fuentes_ok[slug]
            ident = R.id_recorte(slug, tr["tramo"], tr.get("ancla", tr["lo"]))
            try:
                destino = os.path.join(R.COLA, ident)
                if os.path.exists(destino):
                    continue
                ti = info_tramo(info, esc, tr)
                salida = os.path.join(trabajo, ident + ".mp4")
                t_ini = time.time()
                medidas = renderizar_recorte(video, tr, R.hook_en_pantalla(tr["tramo"], ti), salida, cfg, trabajo)
                if not (cfg["duracion_total_s"][0] <= medidas["duracion_s"] <= cfg["duracion_total_s"][1] and audio_ok(medidas)
                        and (medidas.get("ancho"), medidas.get("alto")) == (1080, 1920)):
                    raise RuntimeError("medidas fuera de norma: %s" % medidas)
                dia = hora.astimezone(R.MADRID).date()
                redes = R.redes_del_hueco(k, n, cfg, ya_redes.get(dia))
                url = "https://github.com/%s/releases/download/%s/%s.mp4" % (R.REPO, R.RELEASE_VIDEO, ident)
                post = construir_post(slug, info, esc, tr, cfg, hora, redes, url, ident)
                gh("release", "upload", R.RELEASE_VIDEO, salida, "--clobber")
                os.makedirs(destino)
                R.escribir_json(os.path.join(destino, "post.json"), post)
                R.escribir_json(os.path.join(destino, "recorte.json"), {
                    "episodio": slug, "tramo": tr["tramo"], "clave": tr["clave"], "lo": tr["lo"], "hi": tr["hi"], "ini_s": tr["ini"], "fin_s": tr["fin"],
                    "estructura": "gancho + golpe del giro + remate (+ enseñanza si cabe); acaba en el remate, sin casa, sin pregunta existencial y sin promo",
                    "golpe": tr.get("ancla"), "escenas_idx": tr.get("escenas"), "segmentos_s": tr.get("segmentos"),
                    "union": "cortes en el silencio entre réplicas; fundido de audio de %d ms a cada lado de cada unión" % round(R.FUNDIDO_UNION_S * 1000),
                    "hook": R.hook_en_pantalla(tr["tramo"], ti), "medidas": medidas, "generado": ahora.isoformat(timespec="seconds"),
                    "escenas": [{"idx": e["idx"], "h": e["h"], "e": e["e"], "texto": e["texto"], "risa": e["risa"], "t0": round(e["t0"], 2), "t1": round(e["t1"], 2)}
                                for e in (esc[i] for i in (tr.get("escenas") or range(tr["lo"], tr["hi"] + 1)))]})
                registro["hechos"][tr["clave"]] = {"id": ident, "lo": tr["lo"], "hi": tr["hi"], "tramo": tr["tramo"], "cuando": post["cuando"],
                                                   "generado": ahora.isoformat(timespec="seconds")}
                R.escribir_json(R.REGISTRO, registro)
                for red in ("youtube", "facebook", "tiktok"):
                    if redes.get(red):
                        ya_redes.setdefault(dia, {}).setdefault(red, 0)
                        ya_redes[dia][red] += 1
                hechos += 1
                log("  RECORTE %s · %s · %.1f s · LUFS %.1f · pico %.1f · sale %s (%.0f s de proceso)" % (
                    ident, tr["tramo"], medidas["duracion_s"], medidas["lufs"], medidas["pico_dbfs"], post["cuando"], time.time() - t_ini))
            except Exception as e:   # un recorte que falla no frena a los demás
                log("  %s: no se crea (%s)" % (ident, str(e)[:300]))
        R.escribir_json(R.REGISTRO, registro)
        log("Recortes creados: %d" % hechos)
        try:
            log("Vídeos de recortes antiguos borrados de la release: %d" % limpiar_assets(ahora))
        except Exception as e:
            log("limpieza de la release omitida (%s)" % str(e)[:120])
    finally:
        shutil.rmtree(trabajo, ignore_errors=True)
    return 0


# ---------------------------------------------------------------- muestras locales (sin cola ni release)


def muestras(video, carpeta_ep, salida, n):
    cfg = R.cargar_config()
    os.makedirs(salida, exist_ok=True)
    slug = os.path.basename(os.path.normpath(carpeta_ep))
    t0 = time.time()
    info, esc, total, tramos = analizar_episodio(slug, carpeta_ep, video, cfg, {"hechos": {}})
    log("Alineación + selección: %.1f s · tramos posibles: %s" % (time.time() - t0, [(t["tramo"], t["ini"], t["fin"], t["dur"]) for t in tramos]))
    informe = {"episodio": slug, "escenas": [{k: (round(v, 2) if isinstance(v, float) else v) for k, v in e.items()} for e in esc], "tramos": tramos, "recortes": []}
    for tr in tramos[:n]:
        ident = R.id_recorte(slug, tr["tramo"], tr.get("ancla", tr["lo"]))
        ti = info_tramo(info, esc, tr)
        out = os.path.join(salida, ident + ".mp4")
        t1 = time.time()
        m = renderizar_recorte(video, tr, R.hook_en_pantalla(tr["tramo"], ti), out, cfg, tempfile.mkdtemp(prefix="rec_m_"))
        m["proceso_s"] = round(time.time() - t1, 1)
        tx = R.textos_recorte(tr["tramo"], ti, info["post"])
        informe["recortes"].append({"id": ident, "tramo": tr["tramo"], "escenas": tr.get("escenas") or [tr["lo"], tr["hi"]], "segmentos_s": tr.get("segmentos"), "medidas": m,
                                    "texto_instagram": tx["texto"], "titulo_youtube": tx["youtube"]["titulo"], "texto_facebook": tx["facebook"]["texto"]})
        log("%s: %.1f s · LUFS %s · pico %s dBFS · %s s de proceso" % (ident, m["duracion_s"], m["lufs"], m["pico_dbfs"], m["proceso_s"]))
    R.escribir_json(os.path.join(salida, "informe_%s.json" % slug), informe)
    return 0


def calendario_cmd(dias):
    cfg = R.cargar_config()
    ahora = dt.datetime.now(R.UTC)
    pesos = R.pesos_franja(open(R.APRENDIZAJE, encoding="utf-8").read() if os.path.exists(R.APRENDIZAJE) else "")
    existentes, ya = recortes_existentes()
    for h, k, n in R.calendario(ahora, cfg, capitulos_reales(), existentes, pesos, dias=dias):
        r = R.redes_del_hueco(k, n, cfg, ya.get(h.astimezone(R.MADRID).date()))
        print("%s  hueco %d/%d  redes: instagram%s" % (h.strftime("%Y-%m-%d %H:%M"), k + 1, n, "".join(", " + x for x, v in r.items() if v)))
    return 0


def main(argv):
    cmd = argv[0]
    args, flags, i = [], {}, 1
    while i < len(argv):
        a = argv[i]
        if a.startswith("--"):
            if "=" in a:
                flags[a.split("=")[0]] = a.split("=", 1)[1]
            elif i + 1 < len(argv) and re.fullmatch(r"\d+", argv[i + 1]):
                flags[a] = argv[i + 1]
                i += 1
            else:
                flags[a] = True
        else:
            args.append(a)
        i += 1
    if cmd == "generar":
        return generar(int(flags.get("--max", 0) or 0), bool(flags.get("--simular")))
    if cmd == "muestras":
        return muestras(args[0], args[1], args[2], int(flags.get("--n", 2)))
    if cmd == "calendario":
        return calendario_cmd(int(flags.get("--dias", 3)))
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
