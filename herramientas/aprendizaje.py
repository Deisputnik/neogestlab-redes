#!/usr/bin/env python3
"""APRENDIZAJE (30/11/2026, orden del dueño: «saber lo que funciona en cada red y por qué, estar constantemente con ganas de mejorar»).

Cada día junta las métricas de cada pieza publicada en cada red, las une con sus rasgos (guion.json / post.json de publicados/<pieza>/)
y escribe equipo/aprendizaje_semana.md (≤ 150 líneas) y datos/aprendizaje.json. Solo biblioteca estándar. No usa ANTHROPIC_API_KEY;
usa Gemini texto (gratis, UNA llamada) solo para redactar el «por qué»; si falla, o si inventa cifras, queda solo la estadística.

FUENTES (cada una es opcional: si falta el secreto o falla, se anota en `fuentes` y el resto sigue):
- Instagram: estadisticas.json (lo refresca el ciclo): vistas, alcance, me gusta, comentarios, guardados, compartidos, tiempo medio visto.
- YouTube: Data API v3 con YOUTUBE_API_KEY (vistas, me gusta, comentarios, duración). YouTube Analytics API con el refresh token
  (YOUTUBE_CLIENT_ID/SECRET/REFRESH_TOKEN): retención media y % visto. Se comprueba con tokeninfo si el token trae el alcance
  https://www.googleapis.com/auth/yt-analytics.readonly; si no, se anota EXACTAMENTE qué falta y el resto sigue funcionando.
- Facebook: Graph API con FACEBOOK_PAGE_TOKEN (reacciones, comentarios, compartidos y, si el permiso lo deja, vistas y tiempo medio).
- TikTok (y otras que se añadan): Zernio GET /v1/analytics?platform=tiktok con ZERNIO_API_KEY (vistas, me gusta, comentarios,
  compartidos, guardados, tiempo medio visto, % completado, curva de retención). Se une por zernio_id (equipo/zernio/estado.json)
  o por la primera línea del texto.

Métrica clave: vistas por hora = vistas / horas desde la publicación (piezas con menos de MIN_EDAD_H horas no cuentan).
Con N pequeño todo es orientativo: cada grupo lleva su N y una etiqueta de fiabilidad. Prohibido inventar cifras.
Uso: python3 herramientas/aprendizaje.py [--sin-red] [--sin-llm]
"""
import datetime as dt
import json
import os
import re
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLICADOS = os.path.join(RAIZ, "publicados")
ESTADISTICAS = os.path.join(RAIZ, "estadisticas.json")
ZERNIO_ESTADO = os.path.join(RAIZ, "equipo", "zernio", "estado.json")
SALIDA_MD = os.path.join(RAIZ, "equipo", "aprendizaje_semana.md")
SALIDA_JSON = os.path.join(RAIZ, "datos", "aprendizaje.json")
UTC = dt.timezone.utc
REDES = ("instagram", "youtube", "facebook", "tiktok")
MIN_EDAD_H = 6          # una pieza con menos horas desde que salió aún no ha dado de sí
VENTANA_DIAS = 60       # piezas publicadas en los últimos 60 días
MAX_LINEAS_MD = 150
MODELOS_GEMINI = ["gemini-flash-latest", "gemini-3.7-flash", "gemini-3.5-flash", "gemini-flash-lite-latest"]
SCOPE_ANALYTICS = "https://www.googleapis.com/auth/yt-analytics.readonly"


# ------------------------------------------------------------------ utilidades
def leer_json(ruta, defecto=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def fecha(s):
    try:
        d = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00").replace("+0000", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=UTC)
    except Exception:
        return None


def http_json(url, datos=None, cabeceras=None, metodo=None, timeout=40):
    req = urllib.request.Request(url, data=datos, headers=cabeceras or {}, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            cuerpo = r.read()
            return json.loads(cuerpo) if cuerpo else {}
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {limpiar(e.read().decode('utf-8', 'replace'))[:300]}") from None


def limpiar(txt):
    """Quita secretos conocidos de cualquier texto antes de guardarlo (repo público)."""
    t = str(txt)
    for k in ("YOUTUBE_API_KEY", "FACEBOOK_PAGE_TOKEN", "ZERNIO_API_KEY", "GEMINI_API_KEY", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN"):
        v = os.environ.get(k)
        if v:
            t = t.replace(v, "***")
    return re.sub(r"(key|access_token|token)=[^&\s\"']+", r"\1=***", t)


def norm(s):
    return re.sub(r"[^a-z0-9áéíóúñ ]+", "", re.sub(r"\s+", " ", str(s or "").lower())).strip()


def iso_dur(s):
    """PT1M2S -> segundos."""
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?", s or "")
    if not m:
        return None
    h, mi, se = (float(x or 0) for x in m.groups())
    return h * 3600 + mi * 60 + se


# ------------------------------------------------------------------ piezas y rasgos
def bloque_hora(h):
    if h is None:
        return None
    return "madrugada(0-7)" if h < 8 else "mañana(8-12)" if h < 13 else "tarde(13-17)" if h < 18 else "noche(18-23)"


def bloque_duracion(d):
    if not d:
        return None
    return "<45s" if d < 45 else "45-60s" if d < 60 else ">60s"


def truthy(v):
    """True si el campo existe y dice algo; None si el campo no existe (se tolera: aún no lo escribe el Guionista)."""
    if v is None:
        return None
    if isinstance(v, str):
        return bool(v.strip()) and v.strip().lower() not in ("no", "false", "ninguno", "ninguna", "-", "—")
    return bool(v)


def protagonista(guion):
    """Personaje que más réplicas tiene (campo `protagonista` si el Guionista ya lo escribe); Neo se ignora: remata siempre."""
    if guion.get("protagonista"):
        return str(guion["protagonista"]).lower()
    cuenta = {}
    for e in guion.get("escenas") or []:
        h = e.get("h") if isinstance(e, dict) else None
        if h and h != "neo":
            cuenta[h] = cuenta.get(h, 0) + 1
    return max(cuenta, key=cuenta.get) if cuenta else None


def rasgos_pieza(slug, guion, post, resultado, tz=None):
    """Rasgos de una pieza. Todo tolera campos ausentes (valor None = sin dato)."""
    guion, post, resultado = guion or {}, post or {}, resultado or {}
    pub = fecha(resultado.get("publicado"))
    hora = None
    if pub:
        try:
            from zoneinfo import ZoneInfo
            hora = pub.astimezone(tz or ZoneInfo("Europe/Madrid")).hour
        except Exception:
            hora = pub.hour
    dur = post.get("_duracion_s")
    try:
        dur = float(dur) if dur else None
    except Exception:
        dur = None
    es_jambo = "jambo" in slug.lower() or "jambo" in str(post.get("formato", "")).lower()
    coletillas = guion.get("coletillas_nuevas")
    return {
        "tipo": "jambo" if es_jambo else "promo_o_otro",
        "capitulo": guion.get("capitulo") or guion.get("parte"),
        "ab_pausa": post.get("ab_pausa"),   # 25/12/2026: variante A/B del hueco tras la primera frase (equipo/ab_retencion_2026-12-25.md)
        "protagonista": protagonista(guion),
        "ambito": guion.get("ambito"),
        "gancho_tipo": guion.get("gancho_tipo"),
        "escenario": guion.get("set"),
        "hora_publicacion": hora,
        "franja_hora": bloque_hora(hora),
        "duracion_s": dur,
        "franja_duracion": bloque_duracion(dur),
        "pregunta_existencial": truthy(guion.get("pregunta_final") or guion.get("pregunta_existencial")),   # 10/12/2026: final nuevo o antiguo (mismo rasgo histórico)
        "caso_real": truthy(guion.get("caso_real") if "caso_real" in guion else guion.get("actualidad")),
        "coletilla": truthy(coletillas) if "coletillas_nuevas" in guion else None,
        "nombre_completo_dicho": guion.get("nombre_completo_dicho") if es_jambo and "nombre_completo_dicho" in guion else None,
    }


# Rasgos categóricos que se comparan (los que valen None en todas las piezas simplemente no salen)
RASGOS_ANALISIS = ["tipo", "protagonista", "ambito", "gancho_tipo", "escenario", "franja_hora", "franja_duracion",
                   "pregunta_existencial", "caso_real", "coletilla", "nombre_completo_dicho", "capitulo"]


def cargar_piezas(raiz=None, ahora=None):
    """Lista de piezas publicadas con resultado.json y sus rasgos."""
    base = os.path.join(raiz or RAIZ, "publicados")
    ahora = ahora or dt.datetime.now(UTC)
    piezas = []
    if not os.path.isdir(base):
        return piezas
    for slug in sorted(os.listdir(base)):
        d = os.path.join(base, slug)
        res = leer_json(os.path.join(d, "resultado.json"))
        if not isinstance(res, dict):
            continue
        pub = fecha(res.get("publicado"))
        if not pub or ahora - pub > dt.timedelta(days=VENTANA_DIAS):
            continue
        guion = leer_json(os.path.join(d, "guion.json"), {})
        post = leer_json(os.path.join(d, "post.json"), {})
        texto = (post or {}).get("texto") or ""
        piezas.append({
            "slug": slug,
            "publicado": res.get("publicado"),
            "titulo": ((guion or {}).get("titulo_fijo") or texto.split("\n")[0])[:90],
            "primera_linea": texto.split("\n")[0].strip(),
            "ids": {"instagram": res.get("media_id"),
                    "youtube": (res.get("youtube") or {}).get("video_id"),
                    "facebook": (res.get("facebook") or {}).get("video_id")},
            "rasgos": rasgos_pieza(slug, guion, post, res),
            "metricas": {},
        })
    return piezas


# ------------------------------------------------------------------ métricas por red
def edad_h(pub, ahora):
    p = fecha(pub)
    return max((ahora - p).total_seconds() / 3600, 0) if p else None


def base_metricas(vistas=None, likes=None, comentarios=None, compartidos=None, guardados=None, ver_medio_s=None, duracion_s=None,
                  pct_visto=None, extra=None):
    m = {"vistas": vistas, "me_gusta": likes, "comentarios": comentarios, "compartidos": compartidos, "guardados": guardados,
         "ver_medio_s": ver_medio_s, "duracion_s": duracion_s, "pct_visto": pct_visto}
    if m["pct_visto"] is None and ver_medio_s and duracion_s:
        m["pct_visto"] = round(min(ver_medio_s / duracion_s, 1.0) * 100, 1)
    if extra:
        m.update(extra)
    return m


def metricas_instagram(piezas, fuentes, ruta=ESTADISTICAS):
    datos = leer_json(ruta, {}) or {}
    por_id = {str(p.get("id")): p for p in datos.get("posts") or []}
    if not por_id:
        fuentes["instagram"] = "sin estadisticas.json"
        return
    n = 0
    for pz in piezas:
        p = por_id.get(str(pz["ids"].get("instagram")))
        if not p:
            continue
        m = p.get("metricas") or {}
        avg = m.get("ig_reels_avg_watch_time")
        pz["metricas"]["instagram"] = base_metricas(
            m.get("views"), m.get("likes", p.get("like_count")), m.get("comments", p.get("comments_count")), m.get("shares"),
            m.get("saved"), (avg / 1000.0) if avg else None, pz["rasgos"].get("duracion_s"), extra={"alcance": m.get("reach")})
        n += 1
    fuentes["instagram"] = f"ok ({n} piezas, estadisticas.json de {datos.get('actualizado', '?')})"


def token_youtube():
    """Access token con el refresh token; devuelve (token, scopes_texto)."""
    cuerpo = urllib.parse.urlencode({"client_id": os.environ["YOUTUBE_CLIENT_ID"], "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
                                     "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    r = http_json("https://oauth2.googleapis.com/token", cuerpo, {"Content-Type": "application/x-www-form-urlencoded"}, "POST")
    tok = r["access_token"]
    scopes = r.get("scope") or ""
    if not scopes:
        try:
            scopes = http_json("https://oauth2.googleapis.com/tokeninfo?access_token=" + urllib.parse.quote(tok)).get("scope", "")
        except Exception:
            scopes = ""
    return tok, scopes


def metricas_youtube(piezas, fuentes):
    ids = {pz["ids"]["youtube"]: pz for pz in piezas if pz["ids"].get("youtube")}
    if not ids:
        fuentes["youtube"] = "sin vídeos de YouTube en publicados/"
        return
    clave = os.environ.get("YOUTUBE_API_KEY")
    if not clave:
        fuentes["youtube"] = "falta YOUTUBE_API_KEY"
    else:
        try:
            lista = list(ids)
            for i in range(0, len(lista), 50):
                q = urllib.parse.urlencode({"part": "statistics,contentDetails", "id": ",".join(lista[i:i + 50]), "key": clave})
                for v in http_json("https://www.googleapis.com/youtube/v3/videos?" + q).get("items", []):
                    s, pz = v.get("statistics", {}), ids.get(v.get("id"))
                    if pz:
                        f = lambda k: int(s[k]) if s.get(k) is not None else None  # noqa: E731
                        pz["metricas"]["youtube"] = base_metricas(f("viewCount"), f("likeCount"), f("commentCount"), None, None, None,
                                                                  iso_dur(v.get("contentDetails", {}).get("duration")))
            fuentes["youtube"] = f"ok Data API ({sum(1 for p in ids.values() if 'youtube' in p['metricas'])} vídeos)"
        except Exception as e:
            fuentes["youtube"] = "error Data API: " + limpiar(e)[:160]
    # Analytics: retención
    if not all(os.environ.get(k) for k in ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN")):
        fuentes["youtube_analytics"] = "faltan YOUTUBE_CLIENT_ID/SECRET/REFRESH_TOKEN"
        return
    try:
        tok, scopes = token_youtube()
    except Exception as e:
        fuentes["youtube_analytics"] = "no se pudo renovar el token: " + limpiar(e)[:160]
        return
    if SCOPE_ANALYTICS not in scopes.split():
        fuentes["youtube_analytics"] = (f"FALTA el alcance {SCOPE_ANALYTICS} en YOUTUBE_REFRESH_TOKEN (alcances actuales: "
                                        f"{scopes or 'no visibles'}); sin él no hay retención ni % visto de YouTube")
        return
    try:
        hoy = dt.date.today()
        lista = list(ids)
        hechos = 0
        for i in range(0, len(lista), 100):
            q = urllib.parse.urlencode({"ids": "channel==MINE", "startDate": (hoy - dt.timedelta(days=VENTANA_DIAS + 1)).isoformat(),
                                        "endDate": hoy.isoformat(), "dimensions": "video", "maxResults": 200, "sort": "-views",
                                        "metrics": "views,averageViewDuration,averageViewPercentage",
                                        "filters": "video==" + ",".join(lista[i:i + 100])})
            r = http_json("https://youtubeanalytics.googleapis.com/v2/reports?" + q, cabeceras={"Authorization": "Bearer " + tok})
            cols = [c["name"] for c in r.get("columnHeaders", [])]
            for fila in r.get("rows", []):
                d = dict(zip(cols, fila))
                pz = ids.get(d.get("video"))
                if pz and "youtube" in pz["metricas"]:
                    pz["metricas"]["youtube"]["ver_medio_s"] = d.get("averageViewDuration")
                    pz["metricas"]["youtube"]["pct_visto"] = round(d["averageViewPercentage"], 1) if d.get("averageViewPercentage") is not None else None
                    hechos += 1
        fuentes["youtube_analytics"] = f"ok ({hechos} vídeos con retención)"
    except Exception as e:
        fuentes["youtube_analytics"] = "error Analytics API: " + limpiar(e)[:200]


def metricas_facebook(piezas, fuentes):
    ids = {pz["ids"]["facebook"]: pz for pz in piezas if pz["ids"].get("facebook")}
    if not ids:
        fuentes["facebook"] = "sin vídeos de Facebook en publicados/"
        return
    if not os.environ.get("FACEBOOK_PAGE_TOKEN"):
        fuentes["facebook"] = "falta FACEBOOK_PAGE_TOKEN"
        return
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import facebook as fb
    except Exception as e:
        fuentes["facebook"] = "no se pudo importar facebook.py: " + str(e)[:100]
        return
    ok, errores, metricas_ok = 0, [], set()
    # Métricas de Reels/vídeo de página; las que el token o la versión de la API no den se saltan una a una
    intentos = ["blue_reels_play_count", "post_video_avg_time_watched", "total_video_views", "total_video_avg_time_watched"]
    for vid, pz in ids.items():
        d, ultimo_error = None, None
        # Meta retiró campos en nodos de vídeo/Reel: probar de más a menos hasta que uno responda
        for campos in ("length,likes.summary(true).limit(0),comments.summary(true).limit(0)",
                       "length,comments.summary(true).limit(0)", "length"):
            try:
                d = fb.graph(vid, fields=campos)
                break
            except Exception as e:
                ultimo_error = e
        if d is None:
            errores.append(limpiar(ultimo_error)[:140])
            continue
        if not d.get("reactions"):
            d["reactions"] = d.get("likes")
        vistas = ver_medio = None
        for met in intentos:
            try:
                for it in fb.graph(f"{vid}/video_insights", metric=met).get("data", []):
                    v = (it.get("values") or [{}])[0].get("value")
                    if isinstance(v, (int, float)):
                        metricas_ok.add(it.get("name"))
                        if "avg_time" in it.get("name", ""):
                            ver_medio = v / 1000.0 if v > 1000 else v   # la API lo da en ms
                        elif vistas is None:
                            vistas = v
            except Exception:
                continue
        pz["metricas"]["facebook"] = base_metricas(
            vistas, (d.get("reactions") or {}).get("summary", {}).get("total_count"),
            (d.get("comments") or {}).get("summary", {}).get("total_count"), (d.get("shares") or {}).get("count"), None,
            ver_medio, d.get("length") or pz["rasgos"].get("duracion_s"))
        ok += 1
    nota = f"ok ({ok} vídeos)"
    if not metricas_ok:
        nota += ": SIN vistas ni tiempo medio (el token no tiene pages_read_engagement/read_insights o Meta retiró esas métricas)"
    if errores:
        nota += " · errores: " + errores[0]
    fuentes["facebook"] = nota


def metricas_zernio(piezas, fuentes, plataforma="tiktok"):
    clave = os.environ.get("ZERNIO_API_KEY")
    if not clave:
        fuentes[plataforma] = "falta ZERNIO_API_KEY"
        return
    enviados = (leer_json(ZERNIO_ESTADO, {}) or {}).get("enviados", {})
    por_zid = {}
    for slug, v in enviados.items():
        if isinstance(v, dict) and v.get("zernio_id"):
            por_zid[v["zernio_id"]] = slug
    por_slug = {pz["slug"]: pz for pz in piezas}
    por_texto = {norm(pz["primera_linea"]): pz for pz in piezas if pz["primera_linea"]}
    desde = (dt.date.today() - dt.timedelta(days=VENTANA_DIAS)).isoformat()
    unidas, total, pagina = 0, 0, 1
    try:
        while pagina <= 10:
            q = urllib.parse.urlencode({"platform": plataforma, "limit": 100, "page": pagina, "fromDate": desde, "view": "summary"})
            r = http_json("https://zernio.com/api/v1/analytics?" + q, cabeceras={"Authorization": "Bearer " + clave})
            posts = r.get("posts", [])
            for p in posts:
                total += 1
                pz = por_slug.get(por_zid.get(p.get("_id")) or por_zid.get(p.get("latePostId")) or "")
                if not pz:
                    c = norm(p.get("content", ""))
                    for k, cand in por_texto.items():
                        if k and c.startswith(k):
                            pz = cand
                            break
                a = p.get("analytics") or {}
                if not pz or not a:
                    continue
                avg = a.get("igReelsAvgWatchTime")
                comp = a.get("completionRate")
                pz["metricas"][plataforma] = base_metricas(
                    a.get("views"), a.get("likes"), a.get("comments"), a.get("shares"), a.get("saves"),
                    (avg / 1000.0) if avg else None, a.get("videoDurationSeconds") or pz["rasgos"].get("duracion_s"),
                    pct_visto=(round(comp * 100, 1) if comp is not None else None),
                    extra={"retencion_curva": a.get("retentionCurve")})
                unidas += 1
            pag = r.get("pagination") or {}
            if not posts or pagina >= (pag.get("pages") or 1):
                break
            pagina += 1
        fuentes[plataforma] = f"ok Zernio ({unidas} de {total} posts unidos a piezas)"
    except Exception as e:
        fuentes[plataforma] = "error Zernio: " + limpiar(e)[:200]


# ------------------------------------------------------------------ análisis
def vph(m, edad):
    if not m or m.get("vistas") is None or edad is None or edad < MIN_EDAD_H:
        return None
    return m["vistas"] / edad


def filas_red(piezas, red, ahora):
    filas = []
    for pz in piezas:
        m = pz["metricas"].get(red)
        e = edad_h(pz["publicado"], ahora)
        v = vph(m, e)
        if v is None:
            continue
        filas.append({"slug": pz["slug"], "titulo": pz["titulo"], "rasgos": pz["rasgos"], "edad_h": round(e, 1), "vph": v,
                      "vistas": m["vistas"], "pct_visto": m.get("pct_visto"), "comentarios": m.get("comentarios") or 0,
                      "compartidos": m.get("compartidos"), "me_gusta": m.get("me_gusta")})
    return filas


def media(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def fiabilidad(n):
    return "muy poco fiable (N<3)" if n < 3 else "N pequeño (<8)" if n < 8 else "N aceptable"


def grupos(filas, rasgos=RASGOS_ANALISIS):
    """Por rasgo y valor: N, vistas/hora, % visto y comentarios medios, y relación con la media de la red."""
    glob_v = media([f["vph"] for f in filas])
    out = []
    for r in rasgos:
        cubos = {}
        for f in filas:
            v = f["rasgos"].get(r)
            if v is None or v == "":
                continue
            cubos.setdefault(str(v), []).append(f)
        if len(cubos) < 2:     # un rasgo con un solo valor no compara nada
            continue
        for val, fs in cubos.items():
            mv = media([f["vph"] for f in fs])
            out.append({"rasgo": r, "valor": val, "n": len(fs), "vph": round(mv, 2), "pct_visto": _r(media([f["pct_visto"] for f in fs])),
                        "comentarios": _r(media([f["comentarios"] for f in fs]), 2),
                        "relacion_vph": round(mv / glob_v, 2) if glob_v else None, "fiabilidad": fiabilidad(len(fs))})
    return out, glob_v


def _r(x, d=1):
    return None if x is None else round(x, d)


def analizar(piezas, ahora=None):
    ahora = ahora or dt.datetime.now(UTC)
    res = {}
    for red in REDES:
        filas = filas_red(piezas, red, ahora)
        if not filas:
            res[red] = {"n": 0}
            continue
        gs, glob_v = grupos(filas)
        utiles = sorted([g for g in gs if g["n"] >= 2 and g["relacion_vph"] is not None], key=lambda g: -g["relacion_vph"])
        orden = sorted(filas, key=lambda f: -f["vph"])
        res[red] = {"n": len(filas), "vph_medio": round(glob_v, 2), "vistas_medias": _r(media([f["vistas"] for f in filas])),
                    "pct_visto_medio": _r(media([f["pct_visto"] for f in filas])),
                    "comentarios_medios": _r(media([f["comentarios"] for f in filas]), 2),
                    "grupos": gs, "ganadores": utiles[:4], "perdedores": utiles[::-1][:4] if len(utiles) > 4 else [],
                    "mejores": [_pieza(f) for f in orden[:3]], "peores": [_pieza(f) for f in orden[-3:][::-1]] if len(orden) > 5 else []}
    return res


def _pieza(f):
    return {"slug": f["slug"], "titulo": f["titulo"], "vph": round(f["vph"], 2), "vistas": f["vistas"], "pct_visto": f["pct_visto"],
            "comentarios": f["comentarios"],
            "rasgos": {k: v for k, v in f["rasgos"].items() if k in ("ambito", "gancho_tipo", "protagonista", "franja_hora", "franja_duracion") and v}}


# ------------------------------------------------------------------ redacción
def recomendaciones_estadisticas(an):
    """5 recomendaciones SIN LLM, solo con lo que dicen los números; si hay menos de 5 con datos, se devuelven menos (no se rellena)."""
    recs = []
    for red in REDES:
        a = an.get(red, {})
        for g in a.get("ganadores", [])[:2]:
            recs.append(f"En {red}, más «{g['rasgo']} = {g['valor']}»: {g['vph']} vistas/hora, {g['relacion_vph']}× la media de la red ({g['fiabilidad']}, N={g['n']}).")
        for g in a.get("perdedores", [])[:2]:
            recs.append(f"En {red}, menos «{g['rasgo']} = {g['valor']}»: {g['vph']} vistas/hora, {g['relacion_vph']}× la media ({g['fiabilidad']}, N={g['n']}).")
    for red in REDES:
        a = an.get(red, {})
        if a.get("mejores"):
            p = a["mejores"][0]
            recs.append(f"En {red}, la mejor pieza es «{p['titulo'][:50]}» ({p['vph']} vistas/hora): conviene analizar su gancho y su escena de arranque y repetirlos.")
    # reparto equilibrado: primero lo de más fiabilidad
    recs.sort(key=lambda r: ("muy poco fiable" in r, "N pequeño" in r))
    return recs[:5]


NUM = re.compile(r"\d+(?:[.,]\d+)?")


def cifras_inventadas(texto, base):
    """Cifras del texto del LLM que no aparecen en los datos que se le dieron (1-10 se toleran: «5 recomendaciones»)."""
    permitidas = set(NUM.findall(base)) | {str(i) for i in range(0, 11)}
    permitidas |= {x.replace(".", ",") for x in permitidas} | {x.replace(",", ".") for x in permitidas}
    return [n for n in NUM.findall(texto) if n not in permitidas]


def llamar_gemini(prompt):
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise RuntimeError("sin GEMINI_API_KEY")
    cuerpo = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.4}}).encode()
    ultimo = None
    for modelo in MODELOS_GEMINI[:3]:
        try:
            r = http_json(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={clave}",
                          cuerpo, {"Content-Type": "application/json"}, "POST", timeout=90)
            txt = "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"]).strip()
            if txt:
                return txt, modelo
        except Exception as e:
            ultimo = limpiar(e)[:150]
    raise RuntimeError(ultimo or "sin respuesta")


def por_que_llm(an, fuentes):
    """Una sola llamada a Gemini texto con los números reales. Devuelve (texto, nota). Si inventa cifras, se descarta."""
    resumen = {red: {k: a[k] for k in ("n", "vph_medio", "pct_visto_medio", "ganadores", "perdedores", "mejores", "peores") if k in a}
               for red, a in an.items() if a.get("n")}
    base = json.dumps(resumen, ensure_ascii=False)
    prompt = ("Eres analista de una serie de humor de barrio en vídeos cortos (El Jambo que sabe). Con ESTOS números reales por red, escribe en español de España:\n"
              "POR QUÉ (máx. 6 viñetas): la causa probable de lo que gana y lo que pierde en cada red. Di siempre que es hipótesis y el N.\n"
              "RECOMENDACIONES: exactamente 5, numeradas, concretas y accionables para el Guionista (qué escribir más, menos o cambiar).\n"
              "Reglas: no inventes ninguna cifra; solo cita números que aparezcan abajo; con N<3 di «muy poco fiable»; sin nombres de personas reales.\n"
              f"DATOS:\n{base[:9000]}")
    try:
        txt, modelo = llamar_gemini(prompt)
    except Exception as e:
        return None, f"sin LLM ({limpiar(e)[:100]}): solo estadística"
    malas = cifras_inventadas(txt, base)
    if malas:
        return None, f"texto de Gemini descartado: cifras que no están en los datos ({', '.join(malas[:5])}); solo estadística"
    return txt, f"redactado por {modelo} con los números reales"


def fila_grupo(g):
    return (f"- {g['rasgo']} = {g['valor']}: N={g['n']}, {g['vph']} vistas/h ({g['relacion_vph']}× la media)"
            + (f", {g['pct_visto']} % visto" if g.get("pct_visto") is not None else "")
            + f", {g['comentarios']} comentarios de media · {g['fiabilidad']}")


def escribir_md(an, fuentes, texto_llm, nota_llm, n_piezas, ahora, ruta=None):
    L = ["# Aprendizaje de la semana (qué funciona en cada red y por qué)",
         f"Generado: {ahora.strftime('%d/%m/%Y %H:%M')} UTC · {n_piezas} piezas publicadas (últimos {VENTANA_DIAS} días) · lo escribe `herramientas/aprendizaje.py`.",
         f"Métrica: vistas por hora desde la publicación (piezas de menos de {MIN_EDAD_H} h no cuentan; favorece a las recientes porque el alcance se concentra al principio). Con N pequeño es orientativo, nunca una regla.",
         "Fuentes: " + " · ".join(f"{k}: {v}" for k, v in fuentes.items()), ""]
    for red in REDES:
        a = an.get(red, {})
        if not a.get("n"):
            L += [f"## {red.capitalize()}", "Sin piezas con métricas suficientes todavía.", ""]
            continue
        L += [f"## {red.capitalize()} · N={a['n']} · media {a['vph_medio']} vistas/h"
              + (f" · {a['pct_visto_medio']} % visto de media" if a.get("pct_visto_medio") is not None else ""), "Ganadores (rasgo → vistas/h):"]
        L += [fila_grupo(g) for g in a["ganadores"][:3]] or ["- (ningún rasgo con N≥2 para comparar)"]
        if a["perdedores"]:
            L += ["Perdedores:"] + [fila_grupo(g) for g in a["perdedores"][:3]]
        L += ["Mejores piezas: " + " · ".join(f"«{p['titulo'][:40]}» {p['vph']}/h" for p in a["mejores"][:2])]
        if a["peores"]:
            L += ["Peores piezas: " + " · ".join(f"«{p['titulo'][:40]}» {p['vph']}/h" for p in a["peores"][:2])]
        L.append("")
    L += [f"## Por qué y recomendaciones para el Guionista ({nota_llm})"]
    if texto_llm:
        L += [x for x in texto_llm.splitlines() if x.strip()]
    else:
        L += ["Por qué (solo estadística, sin hipótesis de causa): lo anterior es asociación, no causa."]
        recs = recomendaciones_estadisticas(an)
        L += [f"{i}. {r}" for i, r in enumerate(recs, 1)] or ["1. Aún no hay datos suficientes para recomendar: seguir publicando y medir."]
    if len(L) > MAX_LINEAS_MD:
        L = L[:MAX_LINEAS_MD - 1] + ["(recortado a 150 líneas; el detalle completo está en datos/aprendizaje.json)"]
    ruta = ruta or SALIDA_MD
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return L


def main():
    sin_red, sin_llm = "--sin-red" in sys.argv, "--sin-llm" in sys.argv
    ahora = dt.datetime.now(UTC)
    piezas = cargar_piezas(ahora=ahora)
    fuentes = {}
    metricas_instagram(piezas, fuentes)
    if sin_red:
        for r in ("youtube", "facebook", "tiktok"):
            fuentes[r] = "omitida (--sin-red)"
    else:
        for fn in (metricas_youtube, metricas_facebook, metricas_zernio):
            try:
                fn(piezas, fuentes)
            except Exception as e:   # una red caída nunca para a las demás
                fuentes[fn.__name__] = "error inesperado: " + limpiar(e)[:120]
    for k, v in fuentes.items():
        print(f"  {k}: {v}")
    an = analizar(piezas, ahora)
    texto, nota = (None, "--sin-llm: solo estadística") if (sin_llm or sin_red) else por_que_llm(an, fuentes)
    if not any(a.get("n") for a in an.values()):
        texto, nota = None, "sin datos suficientes"
    print("LLM:", nota)
    L = escribir_md(an, fuentes, texto, nota, len(piezas), ahora)
    os.makedirs(os.path.dirname(SALIDA_JSON), exist_ok=True)
    with open(SALIDA_JSON, "w", encoding="utf-8") as f:
        json.dump({"generado": ahora.isoformat(timespec="seconds"), "ventana_dias": VENTANA_DIAS, "min_edad_h": MIN_EDAD_H, "fuentes": fuentes,
                   "nota_llm": nota, "analisis": {r: {k: v for k, v in a.items()} for r, a in an.items()},
                   "piezas": [{k: v for k, v in pz.items() if k != "primera_linea"} for pz in piezas]},
                  f, ensure_ascii=False, indent=1)
    print(f"aprendizaje_semana.md: {len(L)} líneas · datos/aprendizaje.json: {len(piezas)} piezas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
