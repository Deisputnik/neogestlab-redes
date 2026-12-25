#!/usr/bin/env python3
"""RETENCIÓN (11/12/2026, orden del dueño: «un agente que lea las métricas, sobre todo las de YouTube Studio, para mejorar guiones, gancho y retención»).

Funciona SIN Claude y sin pago: GitHub Actions + stdlib + Gemini gratis (solo para redactar el «por qué»). No usa ANTHROPIC_API_KEY.
Solo LEE métricas: nunca cambia nada en YouTube ni en las redes.

QUÉ HACE
1. YouTube Analytics API v2 (reutiliza la autenticación de aprendizaje.py: YOUTUBE_CLIENT_ID/SECRET/REFRESH_TOKEN con el alcance
   https://www.googleapis.com/auth/yt-analytics.readonly). Métricas y dimensiones comprobadas en la documentación oficial:
   - por vídeo: elapsedVideoTimeRatio (100 puntos, 0,01..1,0) con audienceWatchRatio y relativeRetentionPerformance, filtro video==ID;
     views, engagedViews, averageViewDuration, averageViewPercentage; desglose country (con filtro video==ID).
   - de canal: country, deviceType, insightTrafficSourceType (valor SHORTS = swipe desde el vídeo anterior) con views y estimatedMinutesWatched.
   NO existen en la API (documentación oficial): ningún equivalente de «se queda viendo / saltó» de Studio para Shorts, ni shortsViews.
   Lo más parecido es la retención a los primeros segundos (audienceWatchRatio) y engagedViews.
2. Si falta el alcance, escribe EXACTAMENTE qué falta y usa como respaldo la última foto de datos/youtube_studio/*.json
   (lectura de YouTube Studio: «se quedaron viendo», % visto, duración media por vídeo) para que el bucle siga aprendiendo.
3. Cruza la retención de cada pieza con los rasgos de su guion (duración, nº de escenas, palabras del gancho, momento del giro, cabra,
   escenario, protagonista, ámbito, guino_pais) y saca qué rasgos retienen más o menos, con N y avisos de «N pequeño».
4. Escribe equipo/retencion_semana.md (≤ 120 líneas; las primeras 25 son lecciones para el Guionista), datos/retencion.json y
   equipo/audiencia_paises.json (países de la audiencia para repartir los guiños `guino_pais`).
EXCLUSIONES (regla del dueño): el vídeo de TikTok promocionado (id 7715900567536569633) y cualquier pieza con publicidad de pago no entran en ningún análisis.
Uso: python3 herramientas/retencion.py [--sin-red] [--sin-llm]
"""
import datetime as dt
import json
import math
import os
import re
import statistics
import sys
import urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import aprendizaje as ap
import formato_serie as FS  # noqa: E402

RAIZ = ap.RAIZ
UTC = dt.timezone.utc
SALIDA_MD = os.path.join(RAIZ, "equipo", "retencion_semana.md")
SALIDA_JSON = os.path.join(RAIZ, "datos", "retencion.json")
SALIDA_PAISES = os.path.join(RAIZ, "equipo", "audiencia_paises.json")
STUDIO_DIR = os.path.join(RAIZ, "datos", "youtube_studio")
API_REPORTS = "https://youtubeanalytics.googleapis.com/v2/reports"
SCOPE = ap.SCOPE_ANALYTICS
EXCLUIDOS_TIKTOK = ("7715900567536569633",)
CLAVES_PUBLICIDAD = ("publicidad", "publicidad_pago", "promocionado", "promocionada", "con_publicidad", "ads", "anuncio_pago")
MAX_VIDEOS_API = 80
VENTANA_API_DIAS = 45
MIN_EDAD_H = 24          # la API tarda 1-3 días en tener datos de un vídeo
MIN_GRUPO = 3            # un valor de rasgo necesita al menos 3 piezas, y otras 3 para compararlo
MAX_LINEAS = 120
LINEAS_LECCIONES = 25
PAISES_MIN_PCT = 0.8
ISO_NOMBRES = {"MX": "México", "AR": "Argentina", "CO": "Colombia", "CL": "Chile", "ES": "España", "PE": "Perú", "US": "EE. UU.", "VE": "Venezuela",
               "EC": "Ecuador", "DO": "Rep. Dominicana", "HN": "Honduras", "GT": "Guatemala", "SV": "El Salvador", "BO": "Bolivia", "PY": "Paraguay",
               "NI": "Nicaragua", "CR": "Costa Rica", "UY": "Uruguay", "PA": "Panamá", "BR": "Brasil", "CU": "Cuba"}
RASGOS = ["tipo", "franja_duracion", "n_escenas", "palabras_gancho", "franja_giro", "cabra", "escenario", "protagonista", "ambito", "gancho_tipo",
          "guino_pais", "franja_hora", "formula_rehecho", "formato_promo"]
NOMBRE_RASGO = {"tipo": "tipo de pieza", "franja_duracion": "duración", "n_escenas": "nº de escenas", "palabras_gancho": "palabras del gancho",
                "franja_giro": "momento del giro", "cabra": "cabra", "escenario": "escenario", "protagonista": "protagonista", "ambito": "ámbito",
                "gancho_tipo": "tipo de gancho", "guino_pais": "guiño a un país", "franja_hora": "franja horaria", "formula_rehecho": "fórmula del rehecho", "formato_promo": "formato de la promo"}


# ------------------------------------------------------------------ piezas, exclusiones y rasgos del guion
def palabras(t):
    return len(re.findall(r"\w+", str(t or ""), re.U))


def excluida(post, resultado):
    """True si la pieza es el TikTok promocionado o lleva publicidad de pago (regla del dueño: fuera de todo análisis)."""
    texto = json.dumps([post or {}, resultado or {}], ensure_ascii=False)
    if any(i in texto for i in EXCLUIDOS_TIKTOK):
        return True
    for d in (post or {}, resultado or {}):
        if any(d.get(k) for k in CLAVES_PUBLICIDAD):
            return True
    return False


def franja_dur(d):
    if not d:
        return None
    return "≤35 s" if d <= 35 else "36-50 s" if d <= 50 else "51-60 s" if d <= 60 else ">60 s"


def franja_escenas(n):
    return None if not n else "≤8" if n <= 8 else "9-11" if n <= 11 else "≥12"


def franja_palabras(n):
    return None if n is None else "≤8" if n <= 8 else "9-14" if n <= 14 else "≥15"


def franja_giro(t):
    return None if t is None else "<15 s" if t < 15 else "15-30 s" if t <= 30 else ">30 s"


def escenas_de(guion, eps):
    esc = (guion or {}).get("escenas")
    if not esc and isinstance(eps, list) and eps and isinstance(eps[0], dict):
        esc = eps[0].get("escenas")
    return [e for e in (esc or []) if isinstance(e, dict)]


def texto_escena(e):
    return e.get("v") or e.get("t") or ""


def indice_giro(esc, giro):
    """Escena donde estalla el giro: la primera (tras el gancho) que comparte ≥2 palabras significativas con el campo `giro`; si no, la primera con risa."""
    sig = {w for w in re.findall(r"\w+", str(giro or "").lower()) if len(w) >= 5}
    if sig:
        for i, e in enumerate(esc):
            if i > 0 and e.get("e") != "gancho" and len(sig & set(re.findall(r"\w+", texto_escena(e).lower()))) >= 2:
                return i
    for i, e in enumerate(esc):
        if i > 0 and e.get("risa") is True:
            return i
    return None


def rasgos_guion(guion, post, eps=None, slug=""):
    """Rasgos del guion que ap.rasgos_pieza no calcula. Todo tolera campos ausentes (None = sin dato)."""
    guion, post = guion or {}, post or {}
    esc = escenas_de(guion, eps)
    dur = post.get("_duracion_s")
    try:
        dur = float(dur) if dur else None
    except Exception:
        dur = None
    gancho = next((e for e in esc if e.get("e") == "gancho"), esc[0] if esc else None)
    pal_gancho = palabras(texto_escena(gancho)) if gancho else None
    t_giro = None
    if esc and dur:
        total = sum(palabras(texto_escena(e)) for e in esc) or 1
        i = indice_giro(esc, guion.get("giro"))
        if i is not None:
            t_giro = round(dur * sum(palabras(texto_escena(e)) for e in esc[:i]) / total, 1)
    cabra = (any(isinstance(e.get("cabra"), dict) for e in esc) or None) if esc else None
    if esc and cabra is None:
        cabra = False
    guino = str(guion.get("guino_pais") or "").strip().upper() or None
    tipo = "sabias_que" if "sabias" in slug.lower() else None
    return {"n_escenas": franja_escenas(len(esc)), "n_escenas_num": len(esc) or None, "palabras_gancho": franja_palabras(pal_gancho),
            "palabras_gancho_num": pal_gancho, "t_giro_s": t_giro, "franja_giro": franja_giro(t_giro), "cabra": cabra, "guino_pais": guino,
            "franja_duracion": franja_dur(dur), "tipo_forzado": tipo}


def cargar_piezas(raiz=None, ahora=None):
    """Piezas de aprendizaje.cargar_piezas + rasgos del guion, sin las excluidas. Devuelve (piezas, n_excluidas)."""
    raiz = raiz or RAIZ
    ahora = ahora or dt.datetime.now(UTC)
    base = ap.cargar_piezas(raiz, ahora)
    out, fuera = [], 0
    for pz in base:
        d = os.path.join(raiz, "publicados", pz["slug"])
        post = ap.leer_json(os.path.join(d, "post.json"), {}) or {}
        res = ap.leer_json(os.path.join(d, "resultado.json"), {}) or {}
        if excluida(post, res):
            fuera += 1
            continue
        guion = ap.leer_json(os.path.join(d, "guion.json"), {}) or {}
        eps = ap.leer_json(os.path.join(d, "eps.json"), None)
        r = rasgos_guion(guion, post, eps, pz["slug"])
        rz = pz["rasgos"]
        for k in ("n_escenas", "palabras_gancho", "franja_giro", "guino_pais"):
            rz[k] = r[k]
        rz["cabra"] = {True: "con cabra", False: "sin cabra", None: None}[r["cabra"]]
        rz["franja_duracion"] = r["franja_duracion"] or rz.get("franja_duracion")
        if r.get("tipo_forzado"):
            rz["tipo"] = r["tipo_forzado"]
        rz["formato_promo"] = post.get("formato_promo")   # 21/12/2026: experimento de promos (personajes, mezcla dibujo/real, fórmula copiada); None = promo clásica u otra pieza
        rz["formula_rehecho"] = (post.get("rehecho") or {}).get("formula")   # 12/12/2026: rehechos (herramientas/rehechos.py); None = original
        rz["t_giro_s"], rz["n_escenas_num"], rz["palabras_gancho_num"] = r["t_giro_s"], r["n_escenas_num"], r["palabras_gancho_num"]
        pz["titulo_yt"] = (res.get("youtube") or {}).get("titulo")
        pz["m"] = {}
        out.append(pz)
    return out, fuera


# ------------------------------------------------------------------ YouTube Analytics API
def consulta_api(params, tok):
    return ap.http_json(API_REPORTS + "?" + urllib.parse.urlencode(params), cabeceras={"Authorization": "Bearer " + tok}, timeout=30)


def filas(resp):
    cols = [c["name"] for c in (resp or {}).get("columnHeaders", [])]
    return [dict(zip(cols, f)) for f in (resp or {}).get("rows", [])]


def valor_en(curva, r):
    """Interpolación lineal de la curva [(ratio, valor)] ordenada; fuera de rango, el extremo."""
    if not curva:
        return None
    if r <= curva[0][0]:
        return curva[0][1]
    for (r0, v0), (r1, v1) in zip(curva, curva[1:]):
        if r0 <= r <= r1:
            return v0 if r1 == r0 else v0 + (v1 - v0) * (r - r0) / (r1 - r0)
    return curva[-1][1]


def claves_curva(curva, dur):
    """Retención (%) a los 3 s, 10 s, mitad y final y la mayor caída. `curva` = [(elapsedVideoTimeRatio, audienceWatchRatio)]."""
    if not curva:
        return {}
    c = sorted(curva)
    out = {"ret_50": round(valor_en(c, 0.5) * 100, 1), "ret_final": round(c[-1][1] * 100, 1)}
    if dur and dur > 3:
        out["ret_3s"] = round(valor_en(c, 3 / dur) * 100, 1)
    if dur and dur > 10:
        out["ret_10s"] = round(valor_en(c, 10 / dur) * 100, 1)
    mejor = None
    for (r0, v0), (r1, v1) in zip(c, c[1:]):
        if mejor is None or v0 - v1 > mejor[0]:
            mejor = (v0 - v1, r1, v0, v1)
    if mejor and mejor[0] > 0:
        out["caida_max_pts"] = round(mejor[0] * 100, 1)
        out["caida_max_ratio"] = round(mejor[1], 2)
        if dur:
            out["caida_max_t_s"] = round(mejor[1] * dur, 1)
    return out


def curva_video(consulta, tok, vid, desde, hasta):
    r = consulta({"ids": "channel==MINE", "startDate": desde, "endDate": hasta, "dimensions": "elapsedVideoTimeRatio",
                  "metrics": "audienceWatchRatio,relativeRetentionPerformance", "filters": "video==" + vid}, tok)
    pts = [(f["elapsedVideoTimeRatio"], f["audienceWatchRatio"], f.get("relativeRetentionPerformance")) for f in filas(r)
           if f.get("elapsedVideoTimeRatio") is not None and f.get("audienceWatchRatio") is not None]
    pts.sort()
    return pts


def resumen_video(consulta, tok, vid, desde, hasta):
    base = {"ids": "channel==MINE", "startDate": desde, "endDate": hasta, "filters": "video==" + vid}
    try:
        r = consulta(dict(base, metrics="views,engagedViews,averageViewDuration,averageViewPercentage"), tok)
    except RuntimeError:     # engagedViews puede no admitirse en este informe: se reintenta sin ella
        r = consulta(dict(base, metrics="views,averageViewDuration,averageViewPercentage"), tok)
    f = filas(r)
    return f[0] if f else {}


def paises_video(consulta, tok, vid, desde, hasta):
    r = consulta({"ids": "channel==MINE", "startDate": desde, "endDate": hasta, "dimensions": "country", "sort": "-views", "maxResults": 60,
                  "metrics": "views,averageViewPercentage,averageViewDuration", "filters": "video==" + vid}, tok)
    return {f["country"]: {"vistas": f.get("views"), "pct_visto": f.get("averageViewPercentage"), "duracion_media_s": f.get("averageViewDuration")}
            for f in filas(r) if f.get("country")}


def canal_api(consulta, tok, hoy, dias=28):
    desde = (hoy - dt.timedelta(days=dias)).isoformat()
    out, errores = {}, []
    for nombre, dim in (("paises", "country"), ("dispositivos", "deviceType"), ("origen_trafico", "insightTrafficSourceType")):
        try:
            r = consulta({"ids": "channel==MINE", "startDate": desde, "endDate": hoy.isoformat(), "dimensions": dim, "sort": "-views", "maxResults": 40,
                          "metrics": "views,estimatedMinutesWatched"}, tok)
            fs = filas(r)
            tv = sum(f.get("views") or 0 for f in fs) or 1
            tm = sum(f.get("estimatedMinutesWatched") or 0 for f in fs) or 1
            out[nombre] = {f[dim]: {"pct_vistas": round(100 * (f.get("views") or 0) / tv, 1),
                                    "pct_tiempo": round(100 * (f.get("estimatedMinutesWatched") or 0) / tm, 1), "vistas": f.get("views")} for f in fs}
        except Exception as e:
            errores.append(f"{nombre}: {ap.limpiar(e)[:120]}")
    out["errores"] = errores
    out["ventana"] = f"{desde} a {hoy.isoformat()}"
    return out


def leer_api(piezas, fuentes, ahora, consulta=consulta_api, token=None):
    """Rellena pz['m'] (y pz['curva'], pz['paises']) con la Analytics API. Devuelve (hay_api, canal). Nunca lanza."""
    ok_cred = all(os.environ.get(k) for k in ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN"))
    if token is None:
        if not ok_cred:
            fuentes["youtube_analytics"] = "FALTAN los secretos YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET y/o YOUTUBE_REFRESH_TOKEN"
            return False, {}
        try:
            tok, scopes = ap.token_youtube()
        except Exception as e:
            fuentes["youtube_analytics"] = "no se pudo renovar el token: " + ap.limpiar(e)[:160]
            return False, {}
    else:
        tok, scopes = token
    if SCOPE not in scopes.split():
        fuentes["youtube_analytics"] = (f"FALTA el alcance {SCOPE} en YOUTUBE_REFRESH_TOKEN (alcances actuales: {scopes or 'no visibles'}); "
                                        "sin él no hay curva de retención; se usa la foto de YouTube Studio. Guía: equipo/youtube_analytics_alcance.md")
        return False, {}
    hoy = ahora.date()
    cand = []
    for pz in piezas:
        vid = pz["ids"].get("youtube")
        e = ap.edad_h(pz["publicado"], ahora)
        if vid and e is not None and MIN_EDAD_H <= e <= VENTANA_API_DIAS * 24:
            cand.append((e, pz))
    cand.sort(key=lambda x: x[0])
    hechos, vacios, errores = 0, 0, []
    for _, pz in cand[:MAX_VIDEOS_API]:
        vid = pz["ids"]["youtube"]
        desde = (ap.fecha(pz["publicado"]) - dt.timedelta(days=1)).date().isoformat()
        dur = ((pz["metricas"].get("youtube") or {}).get("duracion_s")) or pz["rasgos"].get("duracion_s") or None
        try:
            pts = curva_video(consulta, tok, vid, desde, hoy.isoformat())
            rs = resumen_video(consulta, tok, vid, desde, hoy.isoformat())
            pais = paises_video(consulta, tok, vid, desde, hoy.isoformat())
        except Exception as e:
            errores.append(ap.limpiar(e)[:100])
            continue
        if not pts and not rs:
            vacios += 1
            continue
        m = claves_curva([(r, v) for r, v, _ in pts], dur)
        rel = [x for _, _, x in pts if x is not None]
        if rel:
            m["relativa_media"] = round(sum(rel) / len(rel), 2)
        if rs:
            m.update({"vistas": rs.get("views"), "vistas_interesadas": rs.get("engagedViews"), "duracion_media_s": rs.get("averageViewDuration"),
                      "pct_visto": round(rs["averageViewPercentage"], 1) if rs.get("averageViewPercentage") is not None else None})
            if rs.get("engagedViews") is not None and rs.get("views"):
                m["interesadas_pct"] = round(100 * rs["engagedViews"] / rs["views"], 1)
        m["duracion_s"] = dur
        pz["m"].update(m)
        pz["m"]["fuente"] = "api"
        pz["curva"] = [[round(r, 2), round(v, 3)] for r, v, _ in pts[4::5]]      # 20 puntos (cada 0,05) para no inflar el JSON
        pz["paises"] = pais
        hechos += 1
    nota = f"ok ({hechos} vídeos con curva de {len(cand[:MAX_VIDEOS_API])} candidatos; {vacios} sin datos aún)"
    if errores:
        nota += " · errores: " + errores[0]
    fuentes["youtube_analytics"] = nota
    canal = canal_api(consulta, tok, hoy)
    return hechos > 0, canal


# ------------------------------------------------------------------ respaldo: foto de YouTube Studio
def norm_titulo(t):
    t = re.sub(r"#\w+", " ", str(t or "").lower())
    return re.sub(r"[^a-z0-9áéíóúñü ]+", "", re.sub(r"\s+", " ", t)).strip()


def cargar_studio(carpeta=None):
    carpeta = carpeta or STUDIO_DIR
    try:
        nombres = sorted(n for n in os.listdir(carpeta) if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.json", n))
    except OSError:
        return None
    if not nombres:
        return None
    d = ap.leer_json(os.path.join(carpeta, nombres[-1]))
    if isinstance(d, dict):
        d["_fecha"] = nombres[-1][:-5]
        # Una foto solo de audiencia (sin top 50 por vídeo) no debe dejar sin métricas por pieza: se usa el top 50 de la última foto que lo tenga.
        if not d.get("videos_top50_por_vistas"):
            for n in reversed(nombres[:-1]):
                ant = ap.leer_json(os.path.join(carpeta, n))
                if isinstance(ant, dict) and ant.get("videos_top50_por_vistas"):
                    d["videos_top50_por_vistas"] = ant["videos_top50_por_vistas"]
                    d["_top50_de"] = n[:-5]
                    break
        return d
    return None


def emparejar_studio(piezas, studio):
    """Une por título normalizado; los títulos repetidos (de un lado o del otro) se saltan para no mezclar vídeos distintos."""
    vids = (studio or {}).get("videos_top50_por_vistas") or []
    cuenta = {}
    for v in vids:
        cuenta[norm_titulo(v["titulo"])] = cuenta.get(norm_titulo(v["titulo"]), 0) + 1
    cuenta_p = {}
    for pz in piezas:
        k = norm_titulo(pz.get("titulo_yt"))
        cuenta_p[k] = cuenta_p.get(k, 0) + 1
    por_titulo = {norm_titulo(v["titulo"]): v for v in vids if cuenta[norm_titulo(v["titulo"])] == 1}
    n = 0
    for pz in piezas:
        k = norm_titulo(pz.get("titulo_yt"))
        v = por_titulo.get(k)
        if v and k and cuenta_p.get(k) == 1 and not pz["m"]:
            pz["m"] = {"fuente": "studio", "se_queda_pct": v["pct_se_queda_viendo"], "pct_visto": v["pct_medio_visto"], "duracion_media_s": v["duracion_media_s"],
                       "vistas": v["vistas"], "vistas_interesadas": v["visualizaciones_interesadas"], "interesadas_pct": v.get("interesadas_sobre_vistas_pct"),
                       "duracion_s": v["duracion_s"]}
            pz["rasgos"]["franja_duracion"] = franja_dur(v["duracion_s"])
            n += 1
    return n


# ------------------------------------------------------------------ análisis
def media(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def varianza(xs):
    return statistics.variance(xs) if len(xs) >= 2 else None


def elegir_metrica(piezas):
    """(clave, nombre, unidad). Con curva de la API manda la retención a los 3 s; con la foto de Studio, el % que se queda viendo."""
    n3 = sum(1 for p in piezas if p["m"].get("ret_3s") is not None)
    ns = sum(1 for p in piezas if p["m"].get("se_queda_pct") is not None)
    if n3 >= 5:
        return "ret_3s", "retención a los 3 s", "%"
    if ns >= 5:
        return "se_queda_pct", "% que se queda viendo (Studio)", "%"
    if sum(1 for p in piezas if p["m"].get("duracion_media_s") is not None) >= 5:
        return "duracion_media_s", "segundos vistos de media", "s"
    return None, None, None


def grupos(piezas, metrica, rasgos=RASGOS):
    """Por rasgo y valor: media de la métrica con el rasgo frente a la media de las demás piezas (mismo rasgo con otro valor)."""
    out = []
    con = [p for p in piezas if p["m"].get(metrica) is not None]
    for r in rasgos:
        cubos = {}
        for p in con:
            v = p["rasgos"].get(r)
            if v is not None and v != "":
                cubos.setdefault(str(v), []).append(p["m"][metrica])
        if len(cubos) < 2:
            continue
        for val, xs in cubos.items():
            resto = [x for k, ys in cubos.items() if k != val for x in ys]
            if len(xs) < MIN_GRUPO or len(resto) < MIN_GRUPO:
                continue
            mv, mr = media(xs), media(resto)
            v1, v2 = varianza(xs), varianza(resto)
            se = math.sqrt(v1 / len(xs) + v2 / len(resto)) if v1 is not None and v2 is not None else None
            diff = mv - mr
            out.append({"rasgo": r, "valor": val, "n": len(xs), "media": round(mv, 1), "resto_n": len(resto), "resto_media": round(mr, 1),
                        "diff": round(diff, 1), "fiabilidad": ap.fiabilidad(min(len(xs), len(resto))),
                        "senal": "diferencia clara" if se is not None and abs(diff) > 2 * se else "dentro del ruido"})
    return out


def reglas(gs, nombre, unidad, maximo=16):
    """Reglas accionables ordenadas: primero las de N aceptable, dentro de ellas las claras, luego por tamaño de la diferencia."""
    orden = sorted(gs, key=lambda g: (g["fiabilidad"] != "N aceptable", g["senal"] != "diferencia clara", -abs(g["diff"])))
    out = []
    for g in orden[:maximo]:
        if abs(g["diff"]) < 1:
            continue
        signo = "+" if g["diff"] > 0 else ""
        accion = "repetirlo" if g["diff"] > 0 else "evitarlo o cambiarlo"
        out.append(f"- {NOMBRE_RASGO.get(g['rasgo'], g['rasgo'])} = «{g['valor']}»: {nombre} {g['media']}{unidad} frente a {g['resto_media']}{unidad} en el resto "
                   f"({signo}{g['diff']}; N={g['n']} vs {g['resto_n']}; {g['fiabilidad']}; {g['senal']}) → {accion}.")
    return out


def analisis_guinos(piezas, metrica):
    """¿Funcionan los guiños `guino_pais`? Tolera que aún no haya ninguno. Con la API compara, por pieza, el peso y la retención del país del guiño."""
    con = [p for p in piezas if p["rasgos"].get("guino_pais")]
    if not con:
        return {"n_con": 0, "estado": "Aún no hay piezas con `guino_pais`: la comprobación está lista y se activará sola cuando las haya."}
    sin = [p for p in piezas if not p["rasgos"].get("guino_pais")]
    res = {"n_con": len(con), "n_sin": len(sin), "por_pais": {}}
    for iso in sorted({p["rasgos"]["guino_pais"] for p in con}):
        c = [p for p in con if p["rasgos"]["guino_pais"] == iso]
        d = {"piezas": [p["slug"] for p in c], "n": len(c), "fiabilidad": ap.fiabilidad(len(c))}

        def peso(ps):
            xs = []
            for p in ps:
                pa = p.get("paises") or {}
                tot = sum((v.get("vistas") or 0) for v in pa.values())
                if tot and iso in pa:
                    xs.append(100 * (pa[iso].get("vistas") or 0) / tot)
            return xs

        def ret(ps):
            return [p["paises"][iso]["pct_visto"] for p in ps if (p.get("paises") or {}).get(iso, {}).get("pct_visto") is not None]
        pc, ps_ = peso(c), peso(sin)
        if pc and ps_:       # desglose por país por vídeo: solo con la Analytics API
            d["peso_pais_con_guino_pct"], d["peso_pais_sin_guino_pct"] = round(media(pc), 1), round(media(ps_), 1)
            d["pct_visto_pais_con"], d["pct_visto_pais_sin"] = _r(media(ret(c))), _r(media(ret(sin)))
            d["n_comparado"] = (len(pc), len(ps_))
            d["metodo"] = "API por vídeo y país"
        else:
            d["metodo"] = "sin desglose por país por vídeo (la foto de Studio solo lo da a nivel de canal): se compara la métrica total de la pieza"
            a, b = media([p["m"].get(metrica) for p in c]), media([p["m"].get(metrica) for p in sin])
            d["metrica_con"], d["metrica_sin"] = _r(a), _r(b)
        res["por_pais"][iso] = d
    res["estado"] = f"{len(con)} piezas con guiño a {len(res['por_pais'])} países (N pequeño mientras no haya ≥8)."
    return res


def _r(x, d=1):
    return None if x is None else round(x, d)


def mejores_peores(piezas, metrica, k=3):
    con = sorted([p for p in piezas if p["m"].get(metrica) is not None], key=lambda p: -p["m"][metrica])
    def f(p):
        return {"slug": p["slug"], "titulo": p["titulo"][:60], "valor": p["m"][metrica], "duracion_s": p["m"].get("duracion_s"),
                "caida_max_t_s": p["m"].get("caida_max_t_s")}
    return [f(p) for p in con[:k]], [f(p) for p in con[-k:][::-1]] if len(con) > 2 * k else []


def pct_pais(canal_api_d, studio):
    """(dict iso -> % vistas, dict iso -> % tiempo, fuente, ventana) desde la API o, si no hay, desde la foto de Studio."""
    p = (canal_api_d or {}).get("paises")
    if p:
        sel = {k: v for k, v in p.items() if v["pct_vistas"] >= PAISES_MIN_PCT and k != "ZZ"}
        return ({k: v["pct_vistas"] for k, v in sel.items()}, {k: v["pct_tiempo"] for k, v in sel.items()},
                "YouTube Analytics API (dimensión country), " + canal_api_d.get("ventana", ""), canal_api_d.get("ventana"))
    det = ((studio or {}).get("canal_28d") or {}).get("paises_detalle")
    if det:
        sel = [r for r in det if r["pct_vistas"] >= PAISES_MIN_PCT]
        return ({r["iso"]: r["pct_vistas"] for r in sel}, {r["iso"]: r["pct_tiempo"] for r in sel},
                f"YouTube Studio (foto {studio.get('_fecha')}, 28 días, todos los formatos)", None)
    return None


def escribir_paises(datos, ahora, ruta=None):
    if not datos:
        return False
    vistas, tiempo, fuente, _ = datos
    ruta = ruta or SALIDA_PAISES
    previo = ap.leer_json(ruta, {}) or {}
    nuevo = {"fecha": ahora.date().isoformat(), "fuente": fuente, "paises": vistas, "tiempo_visualizacion": tiempo}
    if previo.get("nota") and "Studio" in fuente:
        nuevo["nota"] = previo["nota"]
    if all(previo.get(k) == nuevo[k] for k in ("fuente", "paises", "tiempo_visualizacion")):
        return False          # sin cambios: no se reescribe (evita commits vacíos)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(nuevo, f, ensure_ascii=False, indent=1)
    return True


# ------------------------------------------------------------------ redacción
def por_que_llm(rs, metrica_nombre):
    base = json.dumps(rs, ensure_ascii=False)
    prompt = ("Eres analista de retención de una serie de humor de barrio en Shorts (El Jambo que sabe). Con ESTAS reglas medidas (cifras reales), escribe en español de España:\n"
              "POR QUÉ (máx. 5 viñetas): causa probable de cada patrón, siempre como hipótesis y citando su N.\n"
              "QUÉ PROBAR ESTA SEMANA (máx. 3 viñetas): cambios concretos en gancho, ritmo o giro para el Guionista.\n"
              f"La métrica es «{metrica_nombre}». Reglas: no inventes ninguna cifra; solo cita números que estén abajo; con N<3 di «muy poco fiable»; sin nombres de personas reales.\n"
              f"DATOS:\n{base[:7000]}")
    try:
        txt, modelo = ap.llamar_gemini(prompt)
    except Exception as e:
        return None, f"sin LLM ({ap.limpiar(e)[:90]}): solo estadística"
    malas = ap.cifras_inventadas(txt, base)
    if malas:
        return None, f"texto de Gemini descartado (cifras que no están en los datos: {', '.join(malas[:4])}); solo estadística"
    return txt, f"redactado por {modelo} con las cifras reales"


def construir_md(res, texto_llm, nota_llm, ahora):
    """Líneas del .md. Las primeras LINEAS_LECCIONES son lecciones; el total no pasa de MAX_LINEAS."""
    modo = res["modo"]
    cab = ["# Retención y gancho: lecciones para el Guionista (lo escribe `herramientas/retencion.py`)",
           f"Generado {ahora.strftime('%d/%m/%Y %H:%M')} UTC · fuente: {modo} · {res['n_piezas']} piezas con retención de {res['n_total']} publicadas (excluidas: {res['excluidas']}).",
           f"Métrica de gancho: {res['metrica_nombre'] or 'sin datos suficientes'}. Con N pequeño es orientativo, nunca una ley: probar y volver a medir.",
           "LECCIONES (cada una con su N y su fiabilidad):"]
    lec = list(res["reglas"]) or ["- Aún no hay datos suficientes para sacar reglas (hacen falta ≥3 piezas por valor de rasgo): seguir publicando y medir."]
    sec = res.get("reglas_tiempo") or []
    lec = (lec[:14] + sec[:4])[:LINEAS_LECCIONES - len(cab)]
    L = cab + lec
    L += [""] * max(0, LINEAS_LECCIONES - len(L))            # relleno en blanco: las lecciones nunca pasan de la línea 25
    L = L[:LINEAS_LECCIONES]
    L.append("## Estado de las fuentes")
    for k, v in res["fuentes"].items():
        L.append(f"- {k}: {v}")
    if res["faltan"]:
        L.append("- FALTA para ver la curva de retención real: " + res["faltan"])
    ab = res.get("ab_pausa")
    if ab and (ab["A"]["n"] or ab["B"]["n"]):
        L.append(f"## A/B pausa tras la primera frase ({'muestra completa' if ab['listo'] else 'sin concluir: faltan hasta ' + str(ab['min_por_variante']) + ' por variante'})")
        for v, d in (("A", ab["A"]), ("B", ab["B"])):
            L.append(f"- {v}: N={d['n']} · retención a 8 s {d['ret_8s']} % · pierde el 50 % en {d['t50_s']} s (N={d['n_t50']})")
    mj, pj = res["mejores"], res["peores"]
    if mj:
        L.append("## Mejores y peores piezas por gancho")
        L.append("Mejores: " + " · ".join(f"«{x['titulo'][:40]}» {x['valor']}" + (f" (caída máx. a los {x['caida_max_t_s']} s)" if x.get("caida_max_t_s") else "") for x in mj))
        if pj:
            L.append("Peores: " + " · ".join(f"«{x['titulo'][:40]}» {x['valor']}" + (f" (caída máx. a los {x['caida_max_t_s']} s)" if x.get("caida_max_t_s") else "") for x in pj))
    pr = res.get("promos")
    if pr:
        L.append("## Promos de app (para el productor del hueco de 13:40)")
        L.append(f"Retención de las promos: {pr['estado']}. Copiar el gancho de las que más retienen, no el de las que menos.")
        if pr.get("ganchos"):
            L.append("Ganchos del resto que más retienen (copiar la situación del fotograma 0, con datos reales de la app): " + " · ".join(f"«{x['titulo'][:40]}» {x['valor']}" for x in pr["ganchos"]))
        if pr.get("promos"):
            L.append("Promos que mejor han retenido: " + " · ".join(f"«{x['titulo'][:40]}» {x['valor']}" for x in pr["promos"]))
    g = res["guinos"]
    L.append("## Guiños a países (`guino_pais`)")
    L.append(g["estado"])
    for iso, d in (g.get("por_pais") or {}).items():
        if d.get("peso_pais_con_guino_pct") is not None:
            L.append(f"- {iso}: peso del país {d['peso_pais_con_guino_pct']} % con guiño vs {d['peso_pais_sin_guino_pct']} % sin él; % visto allí {d['pct_visto_pais_con']} vs {d['pct_visto_pais_sin']} (N={d['n_comparado'][0]} vs {d['n_comparado'][1]}; {d['fiabilidad']}).")
        else:
            L.append(f"- {iso}: N={d['n']} ({d['fiabilidad']}); {d['metodo']}: {d.get('metrica_con')} con guiño vs {d.get('metrica_sin')} sin él.")
    pa = res.get("paises_top")
    if pa:
        L.append("## Audiencia por país (% de vistas): " + " · ".join(f"{ISO_NOMBRES.get(k, k)} {v}" for k, v in list(pa.items())[:8]))
    cv = res.get("canal_resumen")
    if cv:
        L.append("## Canal: " + cv)
    L.append(f"## Por qué y qué probar ({nota_llm})")
    if texto_llm:
        L += [x for x in texto_llm.splitlines() if x.strip()]
    else:
        L.append("Solo estadística: lo anterior es asociación, no causa.")
    if len(L) > MAX_LINEAS:
        L = L[:MAX_LINEAS - 1] + ["(recortado a 120 líneas; el detalle completo está en datos/retencion.json)"]
    return L


def resumen_canal(canal, studio):
    c = (canal or {}).get("origen_trafico")
    if c:
        return "origen del tráfico (API): " + " · ".join(f"{k} {v['pct_vistas']} %" for k, v in list(c.items())[:4])
    s = ((studio or {}).get("canal_28d") or {})
    if s.get("origen_trafico_shorts_pct"):
        i = s.get("como_interactuan") or {}
        return (f"foto de Studio {studio.get('_fecha')}: feed de Shorts {s['origen_trafico_shorts_pct'].get('Feed de Shorts')} % de las vistas; "
                f"se quedan viendo {i.get('se_quedaron_viendo_pct')} % y saltan {i.get('saltaron_pct')} %")
    return None


def seccion_promos(piezas, metrica):
    """Para el productor de promos (hueco 13:40): cuánto retienen las promos frente al resto y qué ganchos del resto retienen más.
    Solo estadística descriptiva con su N; con N<3 en un lado lo dice y no saca conclusión."""
    if not metrica:
        return {"estado": "sin métrica de retención todavía", "promos": [], "ganchos": []}
    con = [p for p in piezas if p["m"].get(metrica) is not None]
    promos = [p for p in con if (p["rasgos"] or {}).get("tipo") == "promo_o_otro"]
    resto = [p for p in con if (p["rasgos"] or {}).get("tipo") != "promo_o_otro"]
    est = f"promos N={len(promos)} frente a resto N={len(resto)}"
    if len(promos) < MIN_GRUPO or len(resto) < MIN_GRUPO:
        return {"estado": est + " (muy poco fiable: hacen falta ≥3 de cada)", "promos": [], "ganchos": []}
    mp, mr = media([p["m"][metrica] for p in promos]), media([p["m"][metrica] for p in resto])
    top = sorted(resto, key=lambda p: -p["m"][metrica])[:3]
    return {"estado": f"{est}: {_r(mp)} en promos frente a {_r(mr)} en el resto ({_r(mp - mr)})",
            "promos": [{"slug": p["slug"], "titulo": p["titulo"][:60], "valor": _r(p["m"][metrica])} for p in sorted(promos, key=lambda p: -p["m"][metrica])[:3]],
            "ganchos": [{"slug": p["slug"], "titulo": p["titulo"][:60], "valor": _r(p["m"][metrica])} for p in top]}


def segundo_50(curva, dur):
    """Segundo (interpolado) en que la retención baja del 50 %; None si no baja."""
    c = sorted(curva)
    for i, (r, v) in enumerate(c):
        if v < 0.5:
            r0, v0 = c[i - 1] if i else (r, v)
            return (r0 + (r - r0) * (v0 - 0.5) / (v0 - v) if v0 > v else r) * dur
    return None


def resumen_ab(piezas, minimo=None):
    """A/B del hueco tras la primera frase (equipo/ab_retencion_2026-12-25.md): retención a 8 s y segundo en que se pierde el 50 %."""
    minimo = minimo or FS.ab_pausa_config().get("min_por_variante", 8)
    out = {}
    for var in ("A", "B"):
        ps = [(p["curva"], p["m"]["duracion_s"]) for p in piezas
              if p["rasgos"].get("ab_pausa") == var and p.get("curva") and (p["m"].get("duracion_s") or 0) > 8]
        r8 = [valor_en(sorted(c), 8 / d) * 100 for c, d in ps]
        t50 = [t for t in (segundo_50(c, d) for c, d in ps) if t is not None]
        out[var] = {"n": len(ps), "ret_8s": _r(media(r8)) if r8 else None, "n_t50": len(t50), "t50_s": _r(media(t50)) if t50 else None}
    out["listo"] = all(out[v]["n"] >= minimo for v in ("A", "B"))
    out["min_por_variante"] = minimo
    return out


def analizar(piezas, fuentes, hay_api, canal, studio, n_total, excluidas, faltan):
    metrica, nombre, unidad = elegir_metrica(piezas)
    gs = grupos(piezas, metrica) if metrica else []
    rg = reglas(gs, nombre, unidad) if metrica else []
    gs2 = grupos(piezas, "duracion_media_s") if (metrica and metrica != "duracion_media_s") else []
    rg2 = reglas(gs2, "segundos vistos de media", " s", 6) if gs2 else []
    mj, pj = mejores_peores(piezas, metrica) if metrica else ([], [])
    con = sum(1 for p in piezas if p["m"])
    modo = "YouTube Analytics API" if hay_api else (f"foto de YouTube Studio del {studio['_fecha']} (respaldo)" if studio else "sin datos de retención")
    return {"modo": modo, "metrica": metrica, "metrica_nombre": nombre, "unidad": unidad, "n_piezas": con, "n_total": n_total, "excluidas": excluidas,
            "reglas": rg, "reglas_tiempo": rg2, "grupos": gs, "grupos_tiempo": gs2, "mejores": mj, "peores": pj, "fuentes": fuentes, "faltan": faltan,
            "guinos": analisis_guinos([p for p in piezas if p["m"]], metrica) if metrica else analisis_guinos([], metrica),
            "canal_resumen": resumen_canal(canal, studio), "ab_pausa": resumen_ab(piezas), "promos": seccion_promos(piezas, metrica)}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    sin_red, sin_llm = "--sin-red" in argv, "--sin-llm" in argv
    ahora = dt.datetime.now(UTC)
    piezas, excluidas = cargar_piezas(ahora=ahora)
    fuentes, canal, hay_api, faltan = {}, {}, False, None
    if sin_red:
        fuentes["youtube_analytics"] = "omitida (--sin-red)"
    else:
        try:
            ap.metricas_youtube(piezas, {})          # Data API: duración de cada vídeo (la usa la curva); sus notas ya las escribe aprendizaje.py
            hay_api, canal = leer_api(piezas, fuentes, ahora)
        except Exception as e:
            fuentes["youtube_analytics"] = "error inesperado: " + ap.limpiar(e)[:140]
    if not hay_api and "FALTA el alcance" in fuentes.get("youtube_analytics", ""):
        faltan = f"el alcance {SCOPE} en el token YOUTUBE_REFRESH_TOKEN (guía: equipo/youtube_analytics_alcance.md)"
    studio = cargar_studio()
    if not hay_api and studio:
        n = emparejar_studio(piezas, studio)
        fuentes["youtube_studio"] = f"respaldo: foto del {studio['_fecha']}, {n} piezas unidas por título"
    elif studio:
        fuentes["youtube_studio"] = f"foto del {studio['_fecha']} disponible (no se usa: hay API)"
    for k, v in fuentes.items():
        print(f"  {k}: {v}")
    res = analizar(piezas, fuentes, hay_api, canal, studio, len(piezas) + excluidas, excluidas, faltan)
    pa = pct_pais(canal, studio)
    res["paises_top"] = pa[0] if pa else None
    texto, nota = (None, "--sin-llm: solo estadística") if sin_llm or sin_red or not res["reglas"] else por_que_llm(
        {"reglas": res["reglas"], "reglas_tiempo": res["reglas_tiempo"], "guinos": res["guinos"]}, res["metrica_nombre"])
    L = construir_md(res, texto, nota, ahora)
    os.makedirs(os.path.dirname(SALIDA_MD), exist_ok=True)
    with open(SALIDA_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    os.makedirs(os.path.dirname(SALIDA_JSON), exist_ok=True)
    salida = {"generado": ahora.isoformat(timespec="seconds"), "modo": res["modo"], "metrica": res["metrica"], "fuentes": fuentes, "faltan": faltan,
              "excluidas": excluidas, "nota_llm": nota, "reglas": res["reglas"], "grupos": res["grupos"], "grupos_tiempo": res["grupos_tiempo"],
              "guinos": res["guinos"], "ab_pausa": res["ab_pausa"], "canal_api": canal, "mejores": res["mejores"], "peores": res["peores"],
              "piezas": [{"slug": p["slug"], "publicado": p["publicado"], "ids": p["ids"], "rasgos": p["rasgos"], "m": p["m"], "curva": p.get("curva")}
                         for p in piezas if p["m"]]}
    with open(SALIDA_JSON, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=1)
    cambio = escribir_paises(pa, ahora)
    print(f"retencion_semana.md: {len(L)} líneas · piezas con retención: {res['n_piezas']} · audiencia_paises.json {'actualizado' if cambio else 'sin cambios'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
