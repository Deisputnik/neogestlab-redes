#!/usr/bin/env python3
"""PANEL DE REDES (orden del dueño 22/12/2026): recoge las métricas de todos los canales y las envía a la app privada
«Neogest Redes» (Base44 6b2a8323ad6760d45d253af7). Lo lanza .github/workflows/panel_redes.yml cada 6 horas.

- Solo LEE de las redes; no publica nada y no toca cola/, publicados/ ni el flujo de publicación. No escribe en el repo.
- Las métricas no se guardan aquí (repo público): van directas a la app.
- Se identifica con el permiso OIDC del propio workflow: no hay ninguna clave nueva.
- Cada fuente es opcional: si falla, se anota en `fuentes`, sale un aviso en la app y el resto sigue. Nunca se inventa un dato: lo que falta va vacío.

Uso: python3 herramientas/panel_redes.py [--simular]
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aprendizaje import RAIZ, UTC, fecha, http_json, iso_dur, leer_json, limpiar as _limpiar, norm  # noqa: E402

APP = "https://neogest-redes-5d253af7.base44.app/api/public-routes/ingesta"
CENTRO = "https://centro-de-contenido-apps-2f0a3cd6.base44.app/functions/resumenRedes"
APP_7D = "https://flashy-seven-flow-pro.base44.app/functions/resumenAltas"
MADRID = ZoneInfo("Europe/Madrid")
YT = "https://www.googleapis.com/youtube/v3"
ANALYTICS = "https://youtubeanalytics.googleapis.com/v2/reports?"
TIKTOK_PROMOCIONADO = "7715900567536569633"   # con publicidad de pago: fuera de todo análisis (regla del dueño)
VENTANA_FB_DIAS = 360
CANALES_YT = {   # slug: (marca, usuario, secreto del permiso para la retención)
    "neogest-youtube": ("neogest", "neogestlab", "YOUTUBE_REFRESH_TOKEN"),
    "rosendo-youtube-es": ("rosendo", "filosofiaenloshuesos", "YOUTUBE_REFRESH_TOKEN_ROSENDO_ES"),
    "rosendo-youtube-en": ("rosendo", "philosophytothebone", "YOUTUBE_REFRESH_TOKEN_ROSENDO_EN"),
    "moneybaby-youtube": ("moneybaby", "moneybabykids", None),
}
HORAS_MAX = {"neogest-instagram": 36, "neogest-youtube": 36, "neogest-tiktok": 36, "neogest-facebook": 36,
             "rosendo-youtube-es": 36, "rosendo-youtube-en": 36, "rosendo-instagram": 36, "rosendo-tiktok": 36, "rosendo-facebook": 36,
             "moneybaby-youtube": 168}
NOMBRES = {"neogest-instagram": "Instagram de Neogest Lab", "neogest-youtube": "YouTube de Neogest Lab", "neogest-tiktok": "TikTok de Neogest Lab",
           "neogest-facebook": "Facebook de Neogest Lab", "rosendo-youtube-es": "YouTube de Rosendo (español)",
           "rosendo-youtube-en": "YouTube de Rosendo (inglés)", "rosendo-instagram": "Instagram de Rosendo", "rosendo-tiktok": "TikTok de Rosendo",
           "rosendo-facebook": "Facebook de Rosendo", "moneybaby-youtube": "YouTube de Moneybaby"}


def pieza_de(por_id, posts):
    """Une cada publicación con su carpeta de publicados/ (la usa entrenador.py; la app la ignora)."""
    for p in posts:
        p.setdefault("pieza", (por_id.get(p["id_red"]) or {}).get("slug") if p["marca"] == "neogest" else None)


def limpiar(txt):
    t = _limpiar(txt)
    for k in ("PAGE_TOKEN", "BUFFER_API_KEY_ROSENDO", "BUFFER_API_KEY_ROSENDO_2", "YOUTUBE_REFRESH_TOKEN_ROSENDO_ES", "YOUTUBE_REFRESH_TOKEN_ROSENDO_EN", "YOUTUBE_CLIENT_ID"):
        if os.environ.get(k):
            t = t.replace(os.environ[k], "***")
    return t


def ahora():
    return dt.datetime.now(UTC)


def iso(d):
    d = fecha(d) if isinstance(d, str) else d
    return d.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ") if d else None


def entero(v):
    return int(v) if v is not None and str(v) != "" else None


def formato_pieza(slug, post):
    """Formato en palabras del dueño, por el nombre y la ficha de la pieza."""
    s, post = (slug or "").lower(), post or {}
    f = str(post.get("formato") or "").lower()
    if post.get("tipo") in ("carrusel", "historia"):
        return post["tipo"].capitalize()
    if s.startswith("rec") or post.get("tipo") == "recorte":
        return "Recorte del Jambo"
    if "sabias" in s or "sabías" in f:
        return "¿Sabías que?"
    if "jambo" in s or "jambo" in f:
        return "Capítulo del Jambo"
    if post.get("app") or "promo" in s or "promo" in f or "app" in f:
        return "Promo de app"
    return "Otro"


def cargar_piezas():
    """Índices de publicados/: por id de cada red, por primera línea del texto y por id de Zernio."""
    por_id, por_texto, por_slug = {}, {}, {}
    base = os.path.join(RAIZ, "publicados")
    for slug in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        post = leer_json(os.path.join(base, slug, "post.json"), {}) or {}
        res = leer_json(os.path.join(base, slug, "resultado.json"), {}) or {}
        texto = post.get("texto") or ""
        app = post.get("app") or post.get("app_slug")
        pz = {"slug": slug, "formato": formato_pieza(slug, post), "app": app if isinstance(app, str) else None,
              "publicado": res.get("publicado"), "facebook": (res.get("facebook") or {}).get("video_id"),
              "facebook_url": (res.get("facebook") or {}).get("enlace"), "titulo": texto.split("\n")[0].strip()}
        por_slug[slug] = pz
        for i in (res.get("media_id"), (res.get("youtube") or {}).get("video_id"), pz["facebook"]):
            if i:
                por_id[str(i)] = pz
        if pz["titulo"]:
            por_texto[norm(pz["titulo"])] = pz
    return por_id, por_texto, por_slug


def buscar_pieza(texto, por_texto):
    c = norm(texto)
    mejor = max((k for k in por_texto if len(k) > 12 and c.startswith(k)), key=len, default=None)
    return por_texto.get(mejor)


# ------------------------------------------------------------------ YouTube
def acceso_youtube(secreto):
    rt = (os.environ.get(secreto or "") or "").strip()
    if not rt:
        return None
    cuerpo = urllib.parse.urlencode({"client_id": os.environ["YOUTUBE_CLIENT_ID"], "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
                                     "refresh_token": rt, "grant_type": "refresh_token"}).encode()
    return http_json("https://oauth2.googleapis.com/token", cuerpo, {"Content-Type": "application/x-www-form-urlencoded"}, "POST")["access_token"]


def informe(tok, **q):
    r = http_json(ANALYTICS + urllib.parse.urlencode(q), cabeceras={"Authorization": "Bearer " + tok})
    cols = [c["name"] for c in r.get("columnHeaders", [])]
    return [dict(zip(cols, f)) for f in r.get("rows", [])]


def youtube(slug, por_id):
    marca, usuario, secreto = CANALES_YT[slug]
    clave = os.environ["YOUTUBE_API_KEY"]

    def api(ruta, **q):
        return http_json(f"{YT}/{ruta}?" + urllib.parse.urlencode({**q, "key": clave}))

    items = api("channels", part="statistics,contentDetails", forHandle="@" + usuario).get("items", [])
    if not items:
        raise RuntimeError(f"no se encuentra el canal @{usuario}")
    c = items[0]
    est = c["statistics"]
    ids, pagina = [], None
    while len(ids) < 1000:
        q = {"part": "contentDetails", "maxResults": 50, "playlistId": c["contentDetails"]["relatedPlaylists"]["uploads"]}
        try:
            r = api("playlistItems", **q, **({"pageToken": pagina} if pagina else {}))
        except RuntimeError as e:
            if "404" in str(e):   # canal sin vídeos públicos todavía
                break
            raise
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        pagina = r.get("nextPageToken")
        if not pagina:
            break
    posts = []
    for i in range(0, len(ids), 50):
        for v in api("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", []):
            s, sn = v.get("statistics", {}), v["snippet"]
            dur = iso_dur(v.get("contentDetails", {}).get("duration"))
            pz = por_id.get(v["id"]) if marca == "neogest" else None
            posts.append({"canal": slug, "marca": marca, "red": "youtube", "id_red": v["id"], "titulo": sn["title"][:300],
                          "url": f"https://www.youtube.com/{'shorts/' if dur and dur <= 180 else 'watch?v='}{v['id']}", "publicado": iso(sn["publishedAt"]),
                          "formato": pz["formato"] if pz else ("Otro" if marca == "neogest" else "Short" if dur and dur <= 180 else "Vídeo largo"),
                          "app": pz["app"] if pz else None, "duracion_s": dur, "vistas": entero(s.get("viewCount")),
                          "me_gusta": entero(s.get("likeCount")), "comentarios": entero(s.get("commentCount"))})
    hoy = ahora().astimezone(MADRID).date()
    seguidores = None if est.get("hiddenSubscriberCount") else entero(est.get("subscriberCount"))
    lecturas = {hoy.isoformat(): {"canal": slug, "fecha": hoy.isoformat(), "seguidores": seguidores, "visitas_total": entero(est.get("viewCount")),
                                  "publicaciones_total": entero(est.get("videoCount"))}}
    nota, conexion = None, "ok"
    try:
        tok = acceso_youtube(secreto)
        if not tok:
            conexion, nota = "parcial", "Se leen los datos públicos. Falta el permiso de estadísticas para saber cuánto aguanta la gente cada vídeo."
        else:
            comun = {"ids": "channel==MINE", "endDate": hoy.isoformat()}
            for f in informe(tok, **comun, startDate=(hoy - dt.timedelta(days=35)).isoformat(), dimensions="day", metrics="views"):
                lecturas.setdefault(f["day"], {"canal": slug, "fecha": f["day"]})["visitas_dia"] = f["views"]
            por_video = {p["id_red"]: p for p in posts}
            for i in range(0, len(ids), 100):
                for f in informe(tok, **comun, startDate="2026-10-01", dimensions="video", maxResults=200, sort="-views",
                                 metrics="views,averageViewDuration,averageViewPercentage", filters="video==" + ",".join(ids[i:i + 100])):
                    p = por_video.get(f["video"])
                    if p:
                        p["ver_medio_s"], p["pct_visto"] = f.get("averageViewDuration"), round(f["averageViewPercentage"], 1)
    except Exception as e:
        conexion, nota = "parcial", "Se leen los datos públicos. El permiso de estadísticas no responde: " + limpiar(e)[:180]
    canal = {"slug": slug, "marca": marca, "red": "youtube", "seguidores": seguidores, "visitas_total": entero(est.get("viewCount")),
             "publicaciones_total": entero(est.get("videoCount")), "conexion": conexion, "nota_conexion": nota or "",
             "url_estadisticas": f"https://studio.youtube.com/channel/{c['id']}/analytics", "url_subida": f"https://studio.youtube.com/channel/{c['id']}/videos/upload?d=ud"}
    return canal, posts, list(lecturas.values())


# ------------------------------------------------------------------ Instagram y TikTok (Zernio)
def zernio(ruta, **q):
    return http_json(f"https://zernio.com/api/v1/{ruta}?" + urllib.parse.urlencode(q), cabeceras={"Authorization": "Bearer " + os.environ["ZERNIO_API_KEY"]})


def posts_zernio(plataforma, slug, por_id, por_texto, por_slug):
    enviados = (leer_json(os.path.join(RAIZ, "equipo", "zernio", "estado.json"), {}) or {}).get("enviados", {})
    por_zid = {v["zernio_id"]: s for s, v in enviados.items() if isinstance(v, dict) and v.get("zernio_id")}
    posts, pagina = {}, 1
    desde = max(dt.date(2026, 10, 1), ahora().date() - dt.timedelta(days=360)).isoformat()   # inicio fijo: con una ventana móvil el total bajaría solo
    while pagina <= 20:
        r = zernio("analytics", platform=plataforma, limit=100, page=pagina, fromDate=desde, view="summary")
        for p in r.get("posts", []):
            a = p.get("analytics") or {}
            pf = (p.get("platforms") or [{}])[0]
            idr = pf.get("platformPostId")
            if not idr or p.get("status") != "published":
                continue
            pz = por_id.get(str(idr)) or por_slug.get(por_zid.get(p.get("latePostId")) or "") or buscar_pieza(p.get("content"), por_texto)
            avg, dur = a.get("igReelsAvgWatchTime"), a.get("videoDurationSeconds")
            seg = avg / 1000 if avg else None
            titulo = (p.get("content") or "").split("\n")[0].strip()
            posts[idr] = {"pieza": pz["slug"] if pz else None, "canal": slug, "marca": "neogest", "red": plataforma, "id_red": str(idr), "titulo": (pz["titulo"] if pz else titulo)[:200],
                          "url": (p.get("platformPostUrl") or "").split("?")[0], "publicado": iso(p.get("publishedAt")),
                          "formato": pz["formato"] if pz else ("Otro" if p.get("mediaType") == "video" else "Imagen o carrusel"), "app": pz["app"] if pz else None,
                          "duracion_s": dur or None, "vistas": a.get("views"), "me_gusta": a.get("likes"), "comentarios": a.get("comments"),
                          "compartidos": a.get("shares"), "guardados": a.get("saves"), "alcance": a.get("reach") if plataforma == "instagram" else None,
                          "ver_medio_s": seg, "pct_visto": round(min(seg / dur, 1) * 100, 1) if seg and dur else None,
                          "excluido": str(idr) == TIKTOK_PROMOCIONADO or bool(p.get("isAd"))}
        if pagina >= ((r.get("pagination") or {}).get("pages") or 1) or not r.get("posts"):
            break
        pagina += 1
    return posts


def resumen_canal(slug, red, posts, seguidores, total=None, **mas):
    con = [p["vistas"] for p in posts if p.get("vistas") is not None]
    return {"slug": slug, "marca": "neogest", "red": red, "seguidores": seguidores, "visitas_total": sum(con) if con else None,
            "publicaciones_total": total if total is not None else len(posts), "conexion": "ok", "nota_conexion": "", **mas}


def instagram(por_id, por_texto, por_slug):
    est = leer_json(os.path.join(RAIZ, "estadisticas.json"), {}) or {}
    posts = posts_zernio("instagram", "neogest-instagram", por_id, por_texto, por_slug)
    for p in est.get("posts") or []:    # lectura más fresca de lo último, hecha por el ciclo
        m, q = p.get("metricas") or {}, posts.get(str(p["id"]))
        if q is None:
            pz = por_id.get(str(p["id"])) or buscar_pieza(p.get("caption"), por_texto)
            q = posts[str(p["id"])] = {"canal": "neogest-instagram", "marca": "neogest", "red": "instagram", "id_red": str(p["id"]),
                                       "titulo": (p.get("caption") or "").split("\n")[0][:200], "url": p.get("permalink"), "publicado": iso(p.get("timestamp")),
                                       "formato": pz["formato"] if pz else "Otro", "app": pz["app"] if pz else None}
        for destino, origen in (("vistas", "views"), ("alcance", "reach"), ("me_gusta", "likes"), ("comentarios", "comments"), ("compartidos", "shares"), ("guardados", "saved")):
            if m.get(origen) is not None:
                q[destino] = max(m[origen], q.get(destino) or 0)
    cuenta, historial = est.get("cuenta") or {}, est.get("historial_cuenta") or []
    seguidores = entero(cuenta.get("followers_count") or (historial[-1]["seguidores"] if historial else None))
    canal = resumen_canal("neogest-instagram", "instagram", posts.values(), seguidores, cuenta.get("media_count"))
    lecturas = {}
    for h in historial:
        d = fecha(h["fecha"])
        if d:
            f = d.astimezone(MADRID).date().isoformat()
            lecturas[f] = {"canal": "neogest-instagram", "fecha": f, "seguidores": h["seguidores"]}
    return canal, list(posts.values()), list(lecturas.values())


def tiktok(por_id, por_texto, por_slug):
    posts = posts_zernio("tiktok", "neogest-tiktok", por_id, por_texto, por_slug)
    r = zernio("accounts/follower-stats", fromDate=(ahora().date() - dt.timedelta(days=40)).isoformat())
    cta = next((c for c in r.get("accounts", []) if c.get("platform") == "tiktok" and c.get("username") == "neogestlab"), {})
    lecturas = [{"canal": "neogest-tiktok", "fecha": d["date"][:10], "seguidores": entero(d.get("followers"))} for d in (r.get("stats") or {}).get(cta.get("_id"), [])]
    canal = resumen_canal("neogest-tiktok", "tiktok", posts.values(), entero(cta.get("currentFollowers")), entero((cta.get("accountStats") or {}).get("videoCount")))
    return canal, list(posts.values()), lecturas


# ------------------------------------------------------------------ Facebook
def facebook(por_slug):
    import facebook as fb
    pag = fb.graph(fb.PAGINA, fields="followers_count,fan_count")
    corte = ahora() - dt.timedelta(days=VENTANA_FB_DIAS)
    piezas = [p for p in por_slug.values() if p["facebook"] and fecha(p["publicado"]) and fecha(p["publicado"]) >= corte]
    posts, sin_vistas, error = [], 0, ""
    for p in piezas:
        vid, d, vistas, seg = p["facebook"], None, None, None
        for campos in ("length,permalink_url,likes.summary(true).limit(0),comments.summary(true).limit(0)", "length,comments.summary(true).limit(0)", "length"):
            try:
                d = fb.graph(vid, fields=campos)
                break
            except Exception as e:
                error = limpiar(e)[:160]
        if d is None:
            continue
        for met in ("blue_reels_play_count", "fb_reels_total_plays", "post_video_avg_time_watched"):
            if met == "fb_reels_total_plays" and vistas is not None:
                continue
            try:
                for it in fb.graph(f"{vid}/video_insights", metric=met).get("data", []):
                    v = (it.get("values") or [{}])[0].get("value")
                    if isinstance(v, (int, float)):
                        if "avg_time" in met:
                            seg = v / 1000
                        else:
                            vistas = v
            except Exception as e:
                error = limpiar(e)[:160]
        sin_vistas += vistas is None
        dur = d.get("length")
        posts.append({"canal": "neogest-facebook", "marca": "neogest", "red": "facebook", "id_red": str(vid), "titulo": p["titulo"][:200],
                      "url": p["facebook_url"] or f"https://www.facebook.com/reel/{vid}", "publicado": iso(p["publicado"]), "formato": p["formato"], "app": p["app"],
                      "duracion_s": dur, "vistas": vistas, "me_gusta": ((d.get("likes") or {}).get("summary") or {}).get("total_count"),
                      "comentarios": ((d.get("comments") or {}).get("summary") or {}).get("total_count"),
                      "ver_medio_s": seg, "pct_visto": round(min(seg / dur, 1) * 100, 1) if seg and dur else None})
    canal = resumen_canal("neogest-facebook", "facebook", posts, entero(pag.get("followers_count") or pag.get("fan_count")), len(posts))
    if posts and sin_vistas == len(posts):
        canal.update(conexion="parcial", nota_conexion="Facebook da seguidores, me gusta y comentarios, pero no las visitas. " + error)
    elif not posts and piezas:
        raise RuntimeError("ningún vídeo legible: " + error)
    return canal, posts, []


# ------------------------------------------------------------------ Rosendo: Instagram, Facebook y TikTok (22/12/2026, todo gratis)
IG_NEOGEST = "17841400403112257"
GRAPH = "https://graph.facebook.com/v27.0/"


def graph(ruta, token, **q):
    return http_json(GRAPH + ruta + "?" + urllib.parse.urlencode({**q, "access_token": token}))


def total(d, campo):
    return ((d.get(campo) or {}).get("summary") or {}).get("total_count")


def pendiente(slug, nota):
    """Canal sin permiso todavía: no es un error ni genera aviso."""
    marca, red = slug.split("-")[:2]
    return {"slug": slug, "marca": marca, "red": red, "conexion": "pendiente", "nota_conexion": nota, "seguidores": None, "visitas_total": None, "publicaciones_total": None}, [], []


def rosendo_instagram():
    """Business Discovery: datos públicos de una cuenta profesional leídos con el permiso de Neogest Lab. No necesita permiso de Rosendo."""
    campos = "id,caption,timestamp,media_type,media_product_type,like_count,comments_count,view_count,permalink"
    posts, cursor, cuenta = [], "", {}
    for _ in range(10):
        r = graph(IG_NEOGEST, os.environ["PAGE_TOKEN"], fields=f"business_discovery.username(filosofiaenloshuesos){{followers_count,media_count,media.limit(50){cursor}{{{campos}}}}}")
        cuenta = r["business_discovery"]
        m = cuenta.get("media") or {}
        for p in m.get("data", []):
            posts.append({"canal": "rosendo-instagram", "marca": "rosendo", "red": "instagram", "id_red": p["id"], "titulo": (p.get("caption") or "").split("\n")[0][:200],
                          "url": p.get("permalink"), "publicado": iso(p.get("timestamp")), "formato": "Reel" if p.get("media_product_type") == "REELS" else "Imagen o carrusel",
                          "vistas": p.get("view_count"), "me_gusta": p.get("like_count"), "comentarios": p.get("comments_count")})
        sig = ((m.get("paging") or {}).get("cursors") or {}).get("after")
        if not sig or len(posts) >= (cuenta.get("media_count") or 0):
            break
        cursor = f".after({sig})"
    return resumen_canal("rosendo-instagram", "instagram", posts, cuenta.get("followers_count"), cuenta.get("media_count"), marca="rosendo"), posts, []


def rosendo_facebook():
    """Se activa sola en cuanto la página de Rosendo esté marcada en el permiso de la app NeogestLab de Meta."""
    slug = "rosendo-facebook"
    paginas = graph("me/accounts", os.environ["PAGE_TOKEN"], fields="id,name,followers_count,access_token", limit=100).get("data", [])
    pag = next((x for x in paginas if "filosof" in (x.get("name") or "").lower()), None)
    if not pag:
        return rosendo_buffer("facebook")   # sin el permiso de Meta: lo publicado desde Buffer
    tok, posts, error = pag["access_token"], [], ""
    r = graph(f"{pag['id']}/video_reels", tok, fields="id,description,created_time,length,permalink_url,likes.summary(true).limit(0),comments.summary(true).limit(0)", limit=100)
    for d in r.get("data", []):
        vistas = seg = None
        for met in ("blue_reels_play_count", "post_video_avg_time_watched"):
            try:
                for it in graph(f"{d['id']}/video_insights", tok, metric=met).get("data", []):
                    v = (it.get("values") or [{}])[0].get("value")
                    if isinstance(v, (int, float)):
                        vistas, seg = (vistas, v / 1000) if "avg_time" in met else (v, seg)
            except Exception as e:
                error = limpiar(e)[:160]
        url, dur = d.get("permalink_url") or "", d.get("length")
        posts.append({"canal": slug, "marca": "rosendo", "red": "facebook", "id_red": d["id"], "titulo": (d.get("description") or "").split("\n")[0][:200],
                      "url": "https://www.facebook.com" + url if url.startswith("/") else url, "publicado": iso(d.get("created_time")), "formato": "Reel", "duracion_s": dur,
                      "vistas": vistas, "me_gusta": total(d, "likes"), "comentarios": total(d, "comments"), "ver_medio_s": seg,
                      "pct_visto": round(min(seg / dur, 1) * 100, 1) if seg and dur else None})
    canal = resumen_canal(slug, "facebook", posts, pag.get("followers_count"), marca="rosendo")
    if posts and all(p["vistas"] is None for p in posts):
        canal.update(conexion="parcial", nota_conexion="Facebook no da las visitas de sus vídeos. " + error)
    return canal, posts, []


CLAVES_BUFFER = ("BUFFER_API_KEY_ROSENDO", "BUFFER_API_KEY_ROSENDO_2")   # los canales están repartidos en dos cuentas (rosendo/redes.py)
CONSULTA_BUFFER = """query($org: OrganizationId!, $canal: ChannelId!, $desde: String) {
  posts(first: 50, after: $desde, input: {organizationId: $org, filter: {status: [sent], channelIds: [$canal]}, sort: [{field: dueAt, direction: desc}]}) {
    edges { node { id text sentAt externalLink metrics { type value } } } pageInfo { endCursor hasNextPage } } }"""


def buffer(clave, consulta, **variables):
    r = http_json("https://api.buffer.com", json.dumps({"query": consulta, "variables": variables}).encode(),
                  {"Content-Type": "application/json", "User-Agent": "neogest-redes", "Authorization": "Bearer " + clave}, "POST")
    if r.get("errors"):
        raise RuntimeError("Buffer: " + "; ".join(e.get("message", "") for e in r["errors"])[:250])
    return r["data"]


def canal_buffer(red):
    """(clave, organización, canal) del canal de Rosendo de esa red, buscando en todas las cuentas; None si no hay ninguna clave."""
    claves = [c for c in ((os.environ.get(k) or "").strip() for k in CLAVES_BUFFER) if c]
    fallos = []
    for clave in claves:
        try:
            for org in buffer(clave, "query { account { organizations { id } } }")["account"]["organizations"]:
                for c in buffer(clave, "query($o: OrganizationId!) { channels(input: {organizationId: $o}) { id name service } }", o=org["id"])["channels"]:
                    nombre = "".join(x for x in (c.get("name") or "").lower().replace("í", "i") if x.isalnum())
                    if c["service"] == red and nombre == "filosofiaenloshuesos":
                        return clave, org["id"], c["id"]
        except Exception as e:   # una cuenta con fallo no tapa a la otra
            fallos.append(limpiar(e)[:150])
    if claves:
        raise RuntimeError(f"ninguna clave de Buffer da acceso a este canal. {' '.join(fallos)}".strip())
    return None


def rosendo_buffer(red):
    slug = f"rosendo-{red}"
    donde = canal_buffer(red)
    if not donde:
        return pendiente(slug, "Falta la clave gratuita de Buffer en GitHub. Al ponerla se conecta sola.")
    clave, org, canal_b = donde
    posts, desde = [], None
    for _ in range(10):
        r = buffer(clave, CONSULTA_BUFFER, org=org, canal=canal_b, desde=desde)["posts"]
        for n in (e["node"] for e in r["edges"]):
            if not (n.get("text") or "").strip():   # las historias van sin texto (rosendo/redes.py) y no son un vídeo más
                continue
            m = {x["type"]: x["value"] for x in n.get("metrics") or []}
            seg = m.get("averageTimeWatched")
            posts.append({"canal": slug, "marca": "rosendo", "red": red, "id_red": n["id"], "titulo": n["text"].split("\n")[0][:200], "url": n.get("externalLink"),
                          "publicado": iso(n.get("sentAt")), "formato": "Short" if red == "tiktok" or "/reel/" in (n.get("externalLink") or "") else "Publicación", "vistas": m.get("views"), "me_gusta": m.get("likes", m.get("reactions")),
                          "comentarios": m.get("comments"), "compartidos": m.get("shares"), "guardados": m.get("saves"), "alcance": m.get("reach"), "ver_medio_s": seg})
        if not r["pageInfo"]["hasNextPage"]:
            break
        desde = r["pageInfo"]["endCursor"]
    tipos = sorted({k for p in posts for k in ("vistas", "me_gusta", "comentarios", "compartidos", "guardados", "alcance", "ver_medio_s") if p[k] is not None})
    print(f"Buffer {red}: datos que da = {', '.join(tipos) or 'ninguno todavía'}")
    nota = "Vía Buffer: solo lo publicado desde Buffer y sin número de seguidores." + ("" if any(p["vistas"] is not None for p in posts) else " Buffer aún no ha dado visitas.")
    return resumen_canal(slug, red, posts, None, marca="rosendo", nota_conexion=nota), posts, []


def rosendo_tiktok():
    return rosendo_buffer("tiktok")


# ------------------------------------------------------------------ identificación y envío
def permiso():
    """Token OIDC de este workflow (dura minutos: se pide uno nuevo en cada envío)."""
    url = os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"] + "&audience=neogest-redes"
    return http_json(url, cabeceras={"Authorization": "Bearer " + os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]})["value"]


def enviar(url, cuerpo):
    datos = json.dumps(cuerpo, ensure_ascii=False).encode()
    for intento in range(3):
        try:
            return http_json(url, datos, {"Content-Type": "application/json", "User-Agent": "neogest-redes", "X-Github-Oidc": permiso()}, "POST", 120)
        except Exception:
            if intento == 2:
                raise
            time.sleep(8 * (intento + 1))


def embudo():
    filas = {}
    for f in enviar(CENTRO, {})["filas"]:
        filas[(f["fecha"], f["red"])] = f
    for f in enviar(APP_7D, {})["filas"]:
        filas[(f["fecha"], "7d")] = {"fecha": f["fecha"], "red": "7d", "altas_7d": f["altas"]}
    return list(filas.values())


def calcular_avisos(canales, posts, fuentes_mal):
    av = []
    for k, e in fuentes_mal.items():
        av.append({"clave": f"fuente|{k}", "nivel": "alto", "titulo": f"No se pueden leer los datos: {NOMBRES.get(k, k)}", "detalle": e[:500], "canal": k if k in NOMBRES else None})
    for c in canales:
        s = c["slug"]
        if c["conexion"] == "pendiente":
            continue
        ult = max((p["publicado"] for p in posts if p["canal"] == s and p.get("publicado")), default=None)
        c["ultima_publicacion"], c["ultima_lectura"] = ult, iso(ahora())
        if c["conexion"] == "parcial":
            av.append({"clave": f"parcial|{s}", "nivel": "medio", "titulo": f"Datos incompletos: {NOMBRES[s]}", "detalle": c["nota_conexion"], "canal": s})
        if ult and (ahora() - fecha(ult)).total_seconds() / 3600 > HORAS_MAX[s]:
            h = int((ahora() - fecha(ult)).total_seconds() // 3600)
            av.append({"clave": f"parado|{s}", "nivel": "alto", "titulo": f"{NOMBRES[s]} lleva {h} horas sin publicar", "detalle": f"Lo normal es publicar al menos cada {HORAS_MAX[s]} horas.", "canal": s})
    if os.environ.get("ZERNIO_API_KEY"):
        try:
            for p in (zernio("posts", status="failed", limit=20).get("posts") or [])[:10]:
                cuando = p.get("scheduledFor") or p.get("createdAt")
                if fecha(cuando) and ahora() - fecha(cuando) > dt.timedelta(days=3):
                    continue
                av.append({"clave": f"fallo|{p.get('_id')}", "nivel": "alto", "titulo": "Publicación fallida en TikTok", "detalle": (p.get("content") or "")[:200], "canal": "neogest-tiktok"})
        except Exception as e:
            print("::warning::fallidas de Zernio: " + limpiar(e)[:200])
    for i in (leer_json(os.path.join(RAIZ, "docs", "panel", "data.json"), {}) or {}).get("items", []):
        d = fecha(i.get("cuando"))
        if d and i.get("estado") in ("aprobado", "pendiente") and dt.timedelta(hours=3) < ahora() - d < dt.timedelta(days=3):
            av.append({"clave": f"retraso|{i['id']}", "nivel": "medio", "titulo": "Publicación con retraso", "detalle": f"«{i.get('titulo')}» tocaba el {d.astimezone(MADRID).strftime('%d/%m a las %H:%M')} y sigue como {i['estado']}."[:500]})
    return av[:100]


def main():
    simular = "--simular" in sys.argv
    por_id, por_texto, por_slug = cargar_piezas()
    tareas = {s: (lambda s=s: youtube(s, por_id)) for s in CANALES_YT}
    tareas["neogest-instagram"] = lambda: instagram(por_id, por_texto, por_slug)
    tareas["neogest-tiktok"] = lambda: tiktok(por_id, por_texto, por_slug)
    tareas["neogest-facebook"] = lambda: facebook(por_slug)
    tareas["rosendo-instagram"], tareas["rosendo-facebook"], tareas["rosendo-tiktok"] = rosendo_instagram, rosendo_facebook, rosendo_tiktok
    canales, posts, lecturas, fuentes, mal = [], [], [], {}, {}
    for slug, f in tareas.items():
        try:
            c, p, l = f()
            canales.append(c)
            if c["conexion"] == "pendiente":
                fuentes[NOMBRES[slug]] = "Por conectar: " + c["nota_conexion"]
                continue
            posts += p
            hoy = ahora().astimezone(MADRID).date().isoformat()
            if not any(x["fecha"] == hoy and x.get("visitas_total") is not None for x in l):
                l = [x for x in l if x["fecha"] != hoy] + [{"canal": slug, "fecha": hoy, "seguidores": c["seguidores"], "visitas_total": c["visitas_total"], "publicaciones_total": c["publicaciones_total"]}]
            lecturas += l
            con = sum(x.get("vistas") is not None for x in p)
            fuentes[NOMBRES[slug]] = f"{len(p)} publicaciones leídas, {con} con visitas, {sum(x.get('pct_visto') is not None for x in p)} con porcentaje visto"
        except Exception as e:
            mal[slug] = limpiar(f"{type(e).__name__}: {e}")[:300]
            fuentes[NOMBRES[slug]] = "Error: " + mal[slug]
    filas = []
    if not simular:
        try:
            filas = embudo()
            fuentes["Web y altas de 7D"] = f"{len(filas)} filas por día y origen"
        except Exception as e:
            mal["Web y altas de 7D"] = limpiar(e)[:300]
            fuentes["Web y altas de 7D"] = "Error: " + mal["Web y altas de 7D"]
    avisos = calcular_avisos(canales, posts, mal)
    for s, e in mal.items():
        if s in NOMBRES:
            marca, red = s.split("-")[0], s.split("-")[1]
            canales.append({"slug": s, "marca": marca, "red": red, "conexion": "error", "nota_conexion": e})
    for k, v in fuentes.items():   # solo recuentos: este registro es público
        print(f"{k}: {v}")
    print(f"avisos: {len(avisos)}")
    pieza_de(por_id, posts)
    if "--volcar" in sys.argv:   # para herramientas/entrenador.py, en el mismo trabajo; nunca se sube al repo
        with open(sys.argv[sys.argv.index("--volcar") + 1], "w", encoding="utf-8") as f:
            json.dump(posts, f, ensure_ascii=False)
    if simular:
        return 0
    enviar(APP, {"canales": canales})
    for i in range(0, len(lecturas), 400):
        enviar(APP, {"lecturas": lecturas[i:i + 400]})
    for i in range(0, len(posts), 100):
        enviar(APP, {"posts": posts[i:i + 100]})
    for i in range(0, len(filas), 400):
        enviar(APP, {"embudo": filas[i:i + 400]})
    enviar(APP, {"avisos": avisos, "recogida": {"ok": not mal, "fuentes": fuentes, "posts": len(posts)}})
    print(f"enviado a la app: {len(canales)} canales, {len(posts)} publicaciones, {len(lecturas)} lecturas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
