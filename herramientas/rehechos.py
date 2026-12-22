#!/usr/bin/env python3
"""REHECHOS (12/12/2026, orden del dueño): «los vídeos que no funcionan se rehacen con nueva fórmula, se aprovecha todo lo posible del vídeo original,
se publican unos 5 más al día sin cortar el flujo de lo ya establecido, hasta encontrar lo que funciona de verdad y aplicarlo a todo el proyecto».

Qué hace (SIN Gemini y SIN ElevenLabs: solo ffmpeg y Whisper local, gratis; reutiliza `recortes.py` / `recortes_video.py`):
  1. Elige los episodios publicados que NO retuvieron (datos/retencion.json: «% que se queda viendo» de YouTube Studio por debajo de la mediana del
     canal, con vistas suficientes) y cuyo mp4 sigue en la release «render». El peor primero. Un episodio se rehace UNA vez.
  2. Les aplica una FÓRMULA NUEVA (equipo/control/rehechos.json → formulas), alternando para poder compararlas:
       · golpe_primero  — abre con el golpe del giro (2-6 s, título fijo en pantalla) y sigue con el episodio ÍNTEGRO. Solo si su hilo pasa la
                          comprobación mecánica (`hilo_guion.comprobar_hilo`): una historia sin coherencia no se vuelve a emitir entera.
       · expres_directo — versión exprés de 15-25 s (gancho → golpe → remate).
  3. Crea cola/rec<NNN>_<f>…/ (post.json tipo «recorte» con la clave `rehecho`; recorte.json; guion.json y eps.json del original para que Calidad
     juzgue la coherencia) con su `cuando` repartido por el calendario de recortes (huecos entre los capítulos; tope_dia y redes_max_dia propios).
     Es una pieza EXTRA: no ocupa ni mueve ningún hueco de la parrilla ni cuenta en el máximo de 6 por canal (relevo/reprogramar ya ignoran los recortes).
  4. `veredicto`: compara cada fórmula con la mediana del canal y con los episodios originales (datos/retencion.json); cuando una fórmula supera a las
     demás en `margen_pts` con al menos `min_piezas_por_formula` piezas, escribe equipo/rehechos/veredicto.md para aplicarla al guion de todo el proyecto.

Interruptor: equipo/control/rehechos.json → activo (false = no se generan; los ya creados se quedan en cola sin salir).
Uso:
  python3 herramientas/rehechos.py generar [--max N] [--simular]
  python3 herramientas/rehechos.py estado
  python3 herramientas/rehechos.py veredicto
"""
import datetime as dt
import glob
import hashlib
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cierre_nuevo as CN  # noqa: E402
import recortes as R  # noqa: E402
import retirada_frase as RF  # noqa: E402

RAIZ = R.RAIZ
REGISTRO = os.path.join(RAIZ, "equipo", "rehechos", "registro.json")
VEREDICTO = os.path.join(RAIZ, "equipo", "rehechos", "veredicto.md")
RETENCION = os.path.join(RAIZ, "datos", "retencion.json")
SIN_VISTAS = os.path.join(RAIZ, "datos", "sin_vistas.json")   # episodios con 0 o pocas vistas (Zernio/TikTok); lo refresca el equipo
TIKTOK_PROMOCIONADO = "7715900567536569633"   # vídeo con publicidad de pago: fuera de todo análisis (regla del dueño)
FORMULAS = ("golpe_primero", "expres_directo")
TEASER_MIN_S, TEASER_MAX_S = 1.5, 7.0
ABREV = {"golpe_primero": "gp", "expres_directo": "ex"}


def log(m):
    print(m, flush=True)


def cargar_cfg():
    return R.cargar_config(ruta=R.REHECHOS_CTL)


def cargar_registro():
    r = R.leer_json(REGISTRO, {})
    return r if isinstance(r, dict) and isinstance(r.get("hechos"), dict) else {"hechos": {}}


def formulas_activas(cfg):
    f = cfg.get("formulas") if isinstance(cfg.get("formulas"), dict) else {}
    return [n for n in FORMULAS if n in f] or list(FORMULAS)


# ---------------------------------------------------------------- selección de flops (pura)


def elegir_flops(piezas, cfg, hechos, assets):
    """Piezas de episodio que no retuvieron, de peor a mejor: [(slug, se_queda_pct, vistas)]. Requisitos: tipo jambo (no recortes ni rehechos), métrica de
    Studio, vistas ≥ `min_vistas`, % que se queda < `umbral_se_queda_pct`, mp4 en la release y sin rehecho previo. El vídeo promocionado queda fuera."""
    umbral = float(cfg.get("umbral_se_queda_pct", 36.7))
    min_vistas = int(cfg.get("min_vistas", 300))
    out = []
    for p in piezas or []:
        slug = str(p.get("slug") or "")
        m = p.get("m") or {}
        if not re.match(r"\d{3}_jambo_", slug) or slug in hechos or (slug + ".mp4") not in assets:
            continue
        if TIKTOK_PROMOCIONADO in json.dumps(p.get("ids") or {}):
            continue
        se, vistas = m.get("se_queda_pct"), m.get("vistas")
        if se is None or vistas is None or float(vistas) < min_vistas or float(se) >= umbral:
            continue
        out.append((slug, float(se), int(vistas)))
    out.sort(key=lambda x: (x[1], -x[2]))
    return out


def elegir_segunda_vuelta(hechos, cfg, assets, ahora):
    """[(slug, (slug, None, 0))] de episodios ya rehechos UNA vez con fórmula hace ≥ `dias_segunda_vuelta` días (por defecto 7) y sin segunda vuelta:
    se rehacen con la otra fórmula y otra variante (orden del dueño 20/12/2026: 5 rehechos al día aunque no queden flops nuevos). Los más antiguos primero."""
    dias = float(cfg.get("dias_segunda_vuelta", 7))
    out = []
    for slug, h in (hechos or {}).items():
        if not isinstance(h, dict) or not h.get("formula") or h.get("segunda") or not re.match(r"\d{3}_jambo_", slug) or (slug + ".mp4") not in assets:
            continue
        try:
            f = dt.datetime.fromisoformat(str(h.get("generado") or h.get("fecha")))
        except ValueError:
            continue
        if f.tzinfo is None:
            f = f.replace(tzinfo=R.UTC)
        if (ahora - f).total_seconds() >= dias * 86400:
            out.append((f, slug))
    out.sort()
    return [(slug, (slug, None, 0)) for _, slug in out]


def elegir_sin_vistas(datos, cfg, hechos, assets):
    """Episodios con CERO o POCAS vistas (orden del dueño 19/12/2026: «los vídeos con pocas vistas o cero se rehacen»), de menos a más vistas:
    [(slug, None, vistas)]. Requisitos: tipo jambo, mp4 en la release, sin rehecho previo, `max_vistas` o menos y publicado hace ≥ `min_dias`."""
    c = cfg.get("sin_vistas") if isinstance(cfg.get("sin_vistas"), dict) else {}
    if not c.get("activo", True):
        return []
    maximo = int(c.get("max_vistas", 50))
    out, vistos = [], set()
    for p in (datos or {}).get("piezas") or []:
        slug = str(p.get("slug") or "")
        v = p.get("vistas")
        if slug in vistos or not re.match(r"\d{3}_jambo_", slug) or slug in hechos or (slug + ".mp4") not in assets:
            continue
        if v is None or int(v) > maximo:
            continue
        vistos.add(slug)
        out.append((slug, None, int(v)))
    out.sort(key=lambda x: (x[2], x[0]))
    return out


def elegir_por_retencion(piezas, publicados, cfg, hechos, assets, ahora):
    """Respaldo (22/12/2026): si YouTube Studio no da «% que se queda», se eligen por retención a mitad de vídeo (ret_50) y, sin ella, por menos
    vistas. Solo capítulos publicados hace ≥ `respaldo_min_dias` y nunca rehechos. publicados: {slug: fecha}. [(slug, None, vistas)], peor primero."""
    dias, m = float(cfg.get("respaldo_min_dias", 4)), {str(p.get("slug")): p.get("m") or {} for p in piezas or []}
    out = []
    for slug, fecha in publicados.items():
        if not re.match(r"\d{3}_jambo_", slug) or slug.endswith("_yt") or slug in hechos or (slug + ".mp4") not in assets:
            continue
        if (ahora - fecha).total_seconds() < dias * 86400:
            continue
        r, v = m.get(slug, {}).get("ret_50"), m.get(slug, {}).get("vistas")
        out.append(((0, float(r)) if r is not None else (1, float(v)) if v is not None else (2, 0.0), slug, int(v or 0)))
    out.sort()
    return [(slug, None, v) for _, slug, v in out]


def fechas_publicadas():
    salida = {}
    for f in glob.glob(os.path.join(R.PUBLICADOS, "*_jambo_*", "resultado.json")):
        try:
            t = dt.datetime.fromisoformat(str((R.leer_json(f, {}) or {}).get("publicado")))
            salida[os.path.basename(os.path.dirname(f))] = t if t.tzinfo else t.replace(tzinfo=R.UTC)
        except ValueError:
            continue
    return salida


def variante(slug):
    """Parámetros de la VARIANTE anti-duplicado de un rehecho (deterministas por episodio): las redes comparan huella visual y de audio, así que el
    rehecho nunca sale idéntico al original: zoom 3,5-6,4 % con recorte desplazado, color distinto y ritmo 2-4 % más rápido (el audio igual)."""
    h = int(hashlib.sha256(slug.encode("utf-8")).hexdigest(), 16)
    return {"zoom": round(1.035 + (h % 30) / 1000.0, 3), "dx": ((h >> 8) % 3) - 1, "dy": ((h >> 12) % 3) - 1,
            "saturacion": round(1.04 + ((h >> 16) % 7) / 100.0, 2), "brillo": round(((h >> 20) % 5 - 2) / 100.0, 2),
            "tempo": round(1.02 + ((h >> 24) % 3) / 100.0, 2)}


def variar_video(src, dst, slug):
    """Aplica la variante anti-duplicado con ffmpeg (1080x1920 se conserva) y quita los metadatos. Devuelve los parámetros usados."""
    import recortes_video as RV
    v = variante(slug)
    w, h = RV.W, RV.H
    zw, zh = int(round(w * v["zoom"] / 2) * 2), int(round(h * v["zoom"] / 2) * 2)
    x = max(0, min(zw - w, (zw - w) // 2 + v["dx"] * (zw - w) // 4))
    y = max(0, min(zh - h, (zh - h) // 2 + v["dy"] * (zh - h) // 4))
    fv = ("[0:v]scale=%d:%d,crop=%d:%d:%d:%d,eq=saturation=%.2f:brightness=%.2f,setpts=PTS/%.2f,setsar=1,format=yuv420p[v];"
          "[0:a]atempo=%.2f[a]") % (zw, zh, w, h, x, y, v["saturacion"], v["brillo"], v["tempo"], v["tempo"])
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    cmd = ["ffmpeg", "-hide_banner", "-y", "-i", src, "-filter_complex", fv, "-map", "[v]", "-map", "[a]", "-map_metadata", "-1",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-movflags", "+faststart", dst]
    RV.ejecutar(cmd)
    return v


def formula_para(hechos, cfg, hilo_ok):
    """La fórmula con menos piezas hechas (alterna para poder comparar). `golpe_primero` solo si el hilo del episodio es coherente."""
    activas = formulas_activas(cfg)
    cuenta = {f: 0 for f in activas}
    for v in hechos.values():
        if v.get("formula") in cuenta:
            cuenta[v["formula"]] += 1
    orden = sorted(activas, key=lambda f: (cuenta[f], FORMULAS.index(f)))
    for f in orden:
        if f == "golpe_primero" and not hilo_ok:
            continue
        return f
    return None


def teaser_golpe(esc, total_s, cfg):
    """(escena_golpe, ini, fin) del avance de `golpe_primero`: el golpe del giro (o el que haga reír) con corte limpio en el silencio entre réplicas
    y de 1,5-7 s. None si no hay ninguno. Nunca toca el gancho ni el remate."""
    remates = [e["idx"] for e in esc if e["e"] == "remate"]
    if not esc or not remates:
        return None
    for g in R.candidatos_golpe(esc, remates[0]):
        v = R.ventana_expres(esc, g, g, total_s, cfg)
        if v and TEASER_MIN_S <= v[1] - v[0] <= TEASER_MAX_S:
            return g, v[0], v[1]
    return None


def hilo_coherente(info):
    """Prefiltro mecánico de coherencia (hilo_guion.comprobar_hilo). Sin comprobación posible → False (más seguro: se hace el exprés)."""
    try:
        import hilo_guion
        ep = dict(info["ep"])
        for k in ("titulo_fijo", "promesa", "premisa_una_frase", "siembra"):
            if info["guion"].get(k) and not ep.get(k):
                ep[k] = info["guion"][k]
        return not hilo_guion.comprobar_hilo(ep)
    except Exception:
        return False


def titulo_rehecho(formula, info):
    """Título de YouTube distinto al del original (los datos de Studio se unen por título): golpe_primero «… (completo)»; expres_directo, sin «Cuando»."""
    tf = R._sin_punto(R._frase(info.get("titulo_fijo") or ""))
    cands = []
    if formula == "golpe_primero":
        cands.append(R.acortar_titulo(tf, 33) + " (completo)")
    sc = re.sub(r"(?i)^cuando\s+", "", tf)
    cands += [sc[:1].upper() + sc[1:], tf]
    for c in cands:
        if c and len(c) <= 45 and R.titulo_valido(c + R.SUFIJO_SHORTS)[0]:
            return c + R.SUFIJO_SHORTS
    return R.titulo_youtube("rehecho", info)


# ---------------------------------------------------------------- vídeo (ffmpeg)


def montar_golpe_primero(src, teaser, titulo, salida, tmp):
    """Avance del golpe (con el título fijo en pantalla) + el episodio íntegro desde el fotograma 0. Devuelve las medidas del resultado."""
    import recortes_video as RV
    g, ini, fin = teaser
    fps = 30
    a = round(round(ini * fps) / fps, 4)
    b = round(round(fin * fps) / fps, 4)
    d = b - a
    hook = RV.hook_png(titulo, os.path.join(tmp, "hook.png"))
    hook_s = min(2.8, d)
    fa = ("[0:a]atrim=start=%.4f:end=%.4f,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.02,afade=t=out:st=%.4f:d=0.06[a0];"
          "[0:a]asetpts=PTS-STARTPTS[a1];[a0][a1]concat=n=2:v=0:a=1[a]") % (a, b, max(0.0, d - 0.06))
    fv = ("[0:v]trim=start=%.4f:end=%.4f,setpts=PTS-STARTPTS,fps=30,scale=%d:%d,setsar=1,format=yuv420p[v0];"
          "[0:v]setpts=PTS-STARTPTS,fps=30,scale=%d:%d,setsar=1,format=yuv420p[v1];[v0][v1]concat=n=2:v=1:a=0[vc];"
          "[1:v]format=rgba,fade=t=out:st=%.2f:d=0.35:alpha=1[hk];[vc][hk]overlay=0:0:eof_action=pass,format=yuv420p[v]"
          % (a, b, RV.W, RV.H, RV.W, RV.H, max(0.0, hook_s - 0.35)))
    cmd = ["ffmpeg", "-hide_banner", "-y", "-i", src, "-loop", "1", "-framerate", "30", "-t", "%.2f" % hook_s, "-i", hook,
           "-filter_complex", fa + ";" + fv, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", salida]
    RV.ejecutar(cmd)
    medidas = RV.medir(salida)
    medidas["teaser_s"] = round(d, 2)
    return medidas


# ---------------------------------------------------------------- generar


def datos_pieza(piezas, slug):
    return next((p for p in piezas if p.get("slug") == slug), {})


def generar(max_n, simular):
    import recortes_video as RV
    cfg = cargar_cfg()
    ahora = dt.datetime.now(R.UTC)
    if not cfg.get("activo") or not R.dentro_de_fechas(cfg, ahora):
        log("Rehechos apagados o fuera de fechas (equipo/control/rehechos.json). No se hace nada.")
        return 0
    registro = cargar_registro()
    hechos = registro["hechos"]
    ret = R.leer_json(RETENCION, {}) or {}
    piezas = ret.get("piezas") or []
    assets = RV.assets_release()
    flops = elegir_flops(piezas, cfg, hechos, assets)
    sin = elegir_sin_vistas(R.leer_json(SIN_VISTAS, {}) or {}, cfg, hechos, assets)   # 19/12/2026: los de cero o pocas vistas van PRIMERO
    flops = sin + [f for f in flops if f[0] not in {x[0] for x in sin}]
    vetados = set((cfg.get("musica_reclamada") or {}).get("episodios") or [])   # 21/12/2026: música reclamada por Content ID → nunca se reutiliza su vídeo
    flops = [f for f in flops if f[0] not in vetados]
    if len(flops) < int(cfg["max_por_ejecucion"]):
        ya = {x[0] for x in flops} | vetados
        flops += [f for f in elegir_por_retencion(piezas, fechas_publicadas(), cfg, hechos, assets, ahora) if f[0] not in ya]
    segunda = set()
    if len(flops) < int(cfg["max_por_ejecucion"]):   # 20/12/2026 (orden del dueño: «5 rehechos al día, con nueva estrategia»): se acabaron los flops nuevos →
        for slug, sl in elegir_segunda_vuelta(hechos, cfg, assets, ahora):   # segunda vuelta con la OTRA fórmula a los ya rehechos hace ≥ 7 días
            if slug not in {x[0] for x in flops} and slug not in vetados:
                flops.append(sl)
                segunda.add(slug)
    pesos = R.pesos_franja(open(R.APRENDIZAJE, encoding="utf-8").read() if os.path.exists(R.APRENDIZAJE) else "")
    existentes, ya_redes = RV.recortes_existentes()
    huecos = R.calendario(ahora, cfg, RV.capitulos_reales(), existentes, pesos)
    n_obj = min(len(huecos), int(max_n or cfg["max_por_ejecucion"]), int(cfg["max_por_ejecucion"]))
    log("Flops con vídeo disponible: %d · huecos libres: %d · se harán hasta %d" % (len(flops), len(huecos), n_obj))
    for slug, se, vistas in flops[:10]:
        log("  %s · %s · %d vistas" % (slug, ("se queda %.1f %%" % se) if se is not None else "SIN VISTAS", vistas))
    if simular or n_obj <= 0:
        return 0
    trabajo = tempfile.mkdtemp(prefix="rehechos_")
    creados = 0
    try:
        # 22/12/2026 (plan aprobado): primero se sustituyen, por vistas, los vídeos publicados con la frase retirada
        creados = RF.generar_rehechos([h for h, _, _ in huecos[:n_obj]], trabajo)
        idx = 0
        for slug, se, vistas in flops:
            if creados >= n_obj or idx >= 10:
                break
            idx += 1
            hora, k, n = huecos[creados]
            carpeta = os.path.join(R.PUBLICADOS, slug)
            video = None
            try:
                RV.gh("release", "download", R.RELEASE_VIDEO, "-p", slug + ".mp4", "-D", trabajo, "--clobber")
                video = RV.limpiar_musica(os.path.join(trabajo, slug + ".mp4"), slug, trabajo)   # 21/12/2026: sin la música Pixabay reclamada
                info = RV.info_episodio(carpeta)
                if not info:
                    raise RuntimeError("sin eps.json con escenas")
                escenas = info["ep"]["escenas"]
                palabras = RV.transcribir(video)
                al = R.alinear_escenas([e.get("v") or e.get("t") or "" for e in escenas], palabras)
                if al is None:
                    raise RuntimeError("no se pudieron alinear las escenas con la voz")
                esc = R.escenas_con_tiempos(escenas, al)
                total = RV.duracion(video)
                teaser = teaser_golpe(esc, total, cfg)
                hilo = hilo_coherente(info)
                formula = formula_para(hechos, cfg, bool(teaser) and hilo)
                if slug in segunda:   # la otra fórmula, nunca la misma que ya se probó
                    usada = (hechos.get(slug) or {}).get("formula")
                    otras = [f for f in formulas_activas(cfg) if f != usada and (f != "golpe_primero" or (teaser and hilo))]
                    formula = otras[0] if otras else None
                    if formula is None:
                        hechos[slug]["segunda"] = {"formula": None, "fecha": ahora.isoformat(timespec="seconds")}
                        continue
                tramos = R.elegir_tramos(esc, total, cfg, hechos=set(), slug=slug)
                if formula == "expres_directo" and not tramos:
                    formula = "golpe_primero" if teaser and hilo else None
                if formula is None:
                    hechos[slug] = {"formula": None, "motivo": "ninguna fórmula posible (sin golpe limpio, sin exprés o hilo flojo)",
                                    "fecha": ahora.isoformat(timespec="seconds")}
                    log("  %s: sin fórmula posible" % slug)
                    continue
                ident = R.id_recorte(slug, ABREV[formula], 1 if slug in segunda else 0)
                destino = os.path.join(R.COLA, ident)
                if os.path.exists(destino):
                    continue
                salida = os.path.join(trabajo, ident + ".mp4")
                if formula == "expres_directo":
                    tr = tramos[0]
                    medidas = RV.renderizar_recorte(video, tr, "", salida, cfg, trabajo)
                    rango = [float(x) for x in cfg["duracion_total_s"]]
                else:
                    g, ini, fin = teaser
                    tr = {"tramo": "golpe_primero", "clave": "%s:rehecho:golpe_primero" % slug, "ancla": g, "lo": 0, "hi": len(esc) - 1,
                          "escenas": list(range(len(esc))), "segmentos": [[ini, fin], [0.0, round(total, 2)]], "ini": ini, "fin": round(total, 2),
                          "dur": round(total + fin - ini, 2)}
                    medidas = montar_golpe_primero(video, teaser, info["titulo_fijo"], salida, trabajo)
                    rango = [float(x) for x in cfg["formulas"]["golpe_primero"]["duracion_s"]]
                if formula == "golpe_primero":   # 22/12/2026: el mp4 de la release «render» acaba en la tarjeta antigua
                    con_cierre = os.path.join(trabajo, ident + "_cierre.mp4")
                    CN.poner_cierre(salida, con_cierre)
                    os.replace(con_cierre, salida)
                var = variar_video(salida, os.path.join(trabajo, "var", ident + ".mp4"), slug + ("#2" if slug in segunda else ""))   # anti-duplicado: nunca idéntico al original
                salida = os.path.join(trabajo, "var", ident + ".mp4")
                extra = {k: v for k, v in medidas.items() if k == "teaser_s"}
                medidas = RV.medir(salida)
                medidas.update(extra)
                if not (rango[0] - 0.5 <= medidas["duracion_s"] <= rango[1] + 0.5 and RV.audio_ok(medidas)
                        and (medidas.get("ancho"), medidas.get("alto")) == (1080, 1920)):
                    raise RuntimeError("medidas fuera de norma: %s" % medidas)
                dia = hora.astimezone(R.MADRID).date()
                redes = R.redes_del_hueco(k, n, cfg, ya_redes.get(dia))
                if formula == "golpe_primero":
                    redes = dict(redes, tiktok=False)   # TikTok pide ≤ 25 s: lo cubre expres_directo
                url = "https://github.com/%s/releases/download/%s/%s.mp4" % (R.REPO, R.RELEASE_VIDEO, ident)
                post = RV.construir_post(slug, info, esc, tr, cfg, hora, redes, url, ident)
                if formula == "golpe_primero":
                    post["_cierre_corregido"] = ahora.isoformat(timespec="seconds")
                post["rehecho"] = {"formula": formula, "episodio": slug, "duracion_s": rango, "se_queda_original_pct": se, "vistas_original": vistas, "variante": var,
                                   "hipotesis": cfg["formulas"][formula].get("descripcion", "")}
                post["formula"] = "Rehecho de El Jambo que sabe · " + formula
                post["_nota_creador"] = "Generado por herramientas/rehechos.py (ffmpeg sobre el vídeo ya publicado; sin Gemini ni ElevenLabs)."
                post["_duracion_s"] = round(medidas["duracion_s"], 2)
                post["youtube"]["titulo"] = titulo_rehecho(formula, {"titulo_fijo": info["titulo_fijo"]})
                if formula == "golpe_primero":
                    post["youtube"]["descripcion"] = post["youtube"]["descripcion"].replace(
                        "Versión exprés del episodio. Episodio completo en el canal.", "Episodio completo con avance del golpe del giro.")
                post, _ = R.corregir_post(post)
                prob = R.problemas_texto(post)
                if prob:
                    raise RuntimeError("texto no válido: " + "; ".join(prob))
                RV.gh("release", "upload", R.RELEASE_VIDEO, salida, "--clobber")
                os.makedirs(destino)
                R.escribir_json(os.path.join(destino, "post.json"), post)
                R.escribir_json(os.path.join(destino, "recorte.json"), {
                    "episodio": slug, "tramo": tr["tramo"], "clave": tr["clave"], "lo": tr["lo"], "hi": tr["hi"], "ini_s": tr["ini"], "fin_s": tr["fin"],
                    "rehecho": post["rehecho"], "segmentos_s": tr["segmentos"], "golpe": tr.get("ancla"), "medidas": medidas,
                    "estructura": cfg["formulas"][formula].get("descripcion", ""), "generado": ahora.isoformat(timespec="seconds"),
                    "escenas": [{"idx": e["idx"], "h": e["h"], "e": e["e"], "texto": e["texto"], "risa": e["risa"], "t0": round(e["t0"], 2),
                                 "t1": round(e["t1"], 2)} for e in esc]})
                for f in ("guion.json", "eps.json"):   # Calidad juzga la coherencia de la historia con el guion del original
                    if os.path.exists(os.path.join(carpeta, f)):
                        shutil.copy(os.path.join(carpeta, f), os.path.join(destino, f))
                nuevo = {"formula": formula, "id": ident, "cuando": post["cuando"], "se_queda_original_pct": se,
                         "generado": ahora.isoformat(timespec="seconds")}
                if slug in segunda:
                    hechos[slug]["segunda"] = nuevo
                else:
                    hechos[slug] = nuevo
                R.escribir_json(REGISTRO, registro)
                for red in ("youtube", "facebook", "tiktok"):
                    if redes.get(red):
                        ya_redes.setdefault(dia, {}).setdefault(red, 0)
                        ya_redes[dia][red] += 1
                creados += 1
                log("  REHECHO %s · %s · %.1f s · LUFS %.1f · sale %s" % (ident, formula, medidas["duracion_s"], medidas["lufs"], post["cuando"]))
            except Exception as e:
                log("  %s: no se rehace (%s)" % (slug, str(e)[:300]))
            finally:
                if video and os.path.exists(video):
                    os.remove(video)
        R.escribir_json(REGISTRO, registro)
        log("Rehechos creados: %d" % creados)
    finally:
        shutil.rmtree(trabajo, ignore_errors=True)
    return 0


# ---------------------------------------------------------------- veredicto (qué fórmula funciona)


def veredicto(escribir=True):
    """Compara las fórmulas con los datos de retención (por título de YouTube, que en los rehechos es distinto al del original). Devuelve (texto, ganadora|None)."""
    cfg = cargar_cfg()
    v = cfg.get("veredicto") or {}
    minimo, margen = int(v.get("min_piezas_por_formula", 4)), float(v.get("margen_pts", 3.0))
    ret = R.leer_json(RETENCION, {}) or {}
    registro = cargar_registro()["hechos"]
    por_formula = {f: [] for f in FORMULAS}
    base = []
    for p in ret.get("piezas") or []:
        se = (p.get("m") or {}).get("se_queda_pct")
        if se is None:
            continue
        post = R.leer_json(os.path.join(R.PUBLICADOS, p.get("slug", ""), "post.json"), {}) or {}
        f = (post.get("rehecho") or {}).get("formula")
        if f in por_formula:
            por_formula[f].append(float(se))
        elif re.match(r"\d{3}_jambo_", str(p.get("slug"))):
            base.append(float(se))
    mediana = statistics.median(base) if base else None
    lineas = ["# Veredicto de los rehechos (%s)" % dt.date.today().isoformat(), "",
              "Episodios originales con métrica: %d (mediana %% que se queda viendo: %s). Rehechos creados: %d." % (
                  len(base), "%.1f" % mediana if mediana is not None else "sin dato", len([1 for x in registro.values() if x.get("formula")]))]
    medias = {}
    for f, xs in por_formula.items():
        if xs:
            medias[f] = statistics.mean(xs)
        lineas.append("- %s: N=%d, %s" % (f, len(xs), "media %.1f %%" % statistics.mean(xs) if xs else "sin datos publicados todavía"))
    ganadora = None
    validas = {f: m for f, m in medias.items() if len(por_formula[f]) >= minimo}
    if validas and mediana is not None:
        mejor = max(validas, key=validas.get)
        otras = [m for f, m in validas.items() if f != mejor]
        if validas[mejor] >= mediana + margen and all(validas[mejor] - m >= margen for m in otras):
            ganadora = mejor
    lineas.append("")
    lineas.append("GANADORA: %s" % (ganadora or "ninguna todavía (hacen falta ≥ %d piezas por fórmula y +%.1f pts sobre la mediana y sobre las demás)" % (minimo, margen)))
    if ganadora:
        lineas.append("Aplicar al guion de todo el proyecto: %s." % cfg["formulas"][ganadora].get("descripcion", ""))
    texto = "\n".join(lineas) + "\n"
    if escribir:
        os.makedirs(os.path.dirname(VEREDICTO), exist_ok=True)
        open(VEREDICTO, "w", encoding="utf-8").write(texto)
    return texto, ganadora


def toca_generar(ahora, cfg=None, en_cola=None):
    """Regla del Controlador: ¿lanzar render_rehechos.yml? Sí si está activo y quedan en cola menos rehechos futuros que un día de `tope_dia`."""
    cfg = cfg or cargar_cfg()
    if not cfg.get("activo"):
        return False, "interruptor apagado (equipo/control/rehechos.json → activo: false)"
    if not R.dentro_de_fechas(cfg, ahora):
        return False, "pasada la fecha_fin (%s)" % cfg.get("fecha_fin")
    futuros = 0
    for pid, p, t in (R.recortes_en_cola() if en_cola is None else en_cola):
        if not p.get("rehecho"):
            continue
        cal = R.leer_json(os.path.join(R.COLA, pid, "calidad.json"), {}) or {}
        if t and t > ahora and not (cal.get("aprobado") is False and not cal.get("caducado")):
            futuros += 1
    objetivo = int(cfg["tope_dia"]) * int(cfg["horizonte_dias"])
    if futuros >= max(1, objetivo - int(cfg["tope_dia"]) + 1):
        return False, "ya hay %d rehechos en cola (objetivo %d)" % (futuros, objetivo)
    return True, "%d rehechos en cola de un objetivo de %d" % (futuros, objetivo)


def main(argv):
    cmd = argv[0] if argv else "estado"
    if cmd == "generar":
        n = next((int(a.split("=")[1]) for a in argv if a.startswith("--max=")), None)
        return generar(n, "--simular" in argv)
    if cmd == "veredicto":
        print(veredicto()[0])
        return 0
    cfg = cargar_cfg()
    print(json.dumps({k: v for k, v in cfg.items() if not k.startswith("_")}, ensure_ascii=False, indent=1))
    print("toca generar:", toca_generar(dt.datetime.now(R.UTC), cfg))
    print("hechos:", {k: v.get("formula") for k, v in cargar_registro()["hechos"].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
