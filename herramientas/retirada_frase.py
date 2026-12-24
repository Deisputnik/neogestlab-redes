#!/usr/bin/env python3
"""Retirada de «Pide tu prueba gratuita» de lo YA publicado (plan aprobado por el dueño el 22/12/2026).

  textos [--youtube N] [--facebook N]  corrige por tandas descripciones de YouTube, textos de Facebook y comentarios propios
  promos                               prepara (de una en una) la versión nueva de las promos que tienen spec.json
  borrar                               borra cada vídeo antiguo SOLO si su sustituto está publicado y comprobado en esa red
  estado                               resumen
  iniciar                              (una vez) crea equipo/retirada_frase/*.json desde el encargo del 22/12

Las versiones nuevas sin spec (tarjeta o voz) las genera rehechos.py llamando a `generar_rehechos` en su hueco normal.
Lo lanza .github/workflows/retirada_frase.yml cada día. Interruptor y topes: equipo/control/retirada_frase.json."""
import argparse
import copy
import csv
import datetime as dt
import json
import os
import re
import sys
import urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
sys.path.insert(0, RAIZ)
from frase_retirada import CIERRE, limpiar, tiene_frase  # noqa: E402

DIR = os.path.join(RAIZ, "equipo", "retirada_frase")
VIDEOS = os.path.join(DIR, "videos.json")
TEXTOS = os.path.join(DIR, "textos.json")
BORRADOS = os.path.join(DIR, "borrados.csv")
CONTROL = os.path.join(RAIZ, "equipo", "control", "retirada_frase.json")
ENCARGO = os.path.join(RAIZ, "equipo", "rehechos", "ENCARGO_cierre_2026-12-22.md")
PUBLICADOS = os.path.join(RAIZ, "publicados")
COLA = os.path.join(RAIZ, "cola")
REDES = ("instagram", "youtube", "facebook")
MAX_INTENTOS = 3
# claves del render y de la publicación anterior que un sustituto no hereda
FUERA = ("renderizado", "asset", "video_externo", "_video_externo_usado", "_intentos", "_intentos_render", "_master_ciclo",
         "_youtube_hecho", "_espera_token", "_espera_voz", "_espera_voz_desde", "cuando_original", "prioridad_padre", "_rescates",
         "_calidad_previa", "tiktok", "voz_render", "_cierre_corregido")


def log(m):
    print(m, flush=True)


def leer(ruta, defecto=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto


def escribir(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write("\n")


def config():
    base = {"activo": True, "youtube_dia": 40, "facebook_dia": 25, "borrar_desde": "2026-12-23", "verificar_horas": 6}
    base.update(leer(CONTROL, {}) or {})
    return base


def ahora_utc():
    return dt.datetime.now(dt.timezone.utc)


def fecha(texto):
    try:
        t = dt.datetime.fromisoformat(str(texto).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


# ---------------------------------------------------------------- estado


def parsear_encargo(texto):
    videos = []
    a, _, b = texto.partition("\n## B.")
    for linea in a.split("\n"):
        c = [x.strip() for x in linea.split("|")]
        if len(c) < 8 or not c[1].isdigit():
            continue
        pieza, donde = c[2], c[6]
        metodo = "tarjeta"
        if "voz" in donde:
            metodo = "spec" if os.path.exists(os.path.join(PUBLICADOS, pieza, "spec.json")) else "voz"
        videos.append({"pieza": pieza, "metodo": metodo, "estado": "pendiente"})
    sin_comprobar = re.search(r"Sin comprobar[^\n]*", a)
    for num in re.findall(r"\b(801|802|805|806|711|715)\b", sin_comprobar.group(0) if sin_comprobar else ""):
        carpetas = [n for n in sorted(os.listdir(PUBLICADOS)) if n.startswith(num + "_")] if os.path.isdir(PUBLICADOS) else []
        videos += [{"pieza": n, "metodo": "voz", "estado": "pendiente", "por_comprobar": True} for n in carpetas]
    yt = re.search(r"- YouTube, descripción[^:]*:(.*)", b)
    lineas_fb = re.search(r"- Facebook, texto del reel[^:]*:(.*)", b)
    com = re.search(r"- Facebook, comentarios propios.*", b)
    textos = {
        "youtube": [x.strip() for x in (yt.group(1) if yt else "").split(",") if x.strip()],
        "facebook": re.findall(r"facebook\.com/(?:reel/)?([\d_]+)", lineas_fb.group(1) if lineas_fb else ""),
        "comentarios": re.findall(r"\b\d+_\d{6,}\b", com.group(0) if com else ""),
        "hechos": {}}
    return videos, textos


def iniciar():
    if os.path.exists(VIDEOS):
        log("Ya iniciado: no se toca.")
        return
    videos, textos = parsear_encargo(open(ENCARGO, encoding="utf-8").read())
    escribir(VIDEOS, {"videos": videos})
    escribir(TEXTOS, textos)
    log("Vídeos: %d · YouTube: %d · Facebook: %d · comentarios: %d" % (
        len(videos), len(textos["youtube"]), len(textos["facebook"]), len(textos["comentarios"])))


def cargar_videos():
    return leer(VIDEOS, {"videos": []})


def reconciliar(datos):
    """Un sustituto en cola que ya se publicó pasa a «publicado»; si desapareció sin publicarse, la pieza vuelve a pendiente."""
    for v in datos["videos"]:
        if v.get("estado") != "en_cola":
            continue
        s = v["sustituto"]
        if os.path.exists(os.path.join(PUBLICADOS, s, "resultado.json")):
            v["estado"] = "publicado"
        elif not os.path.isdir(os.path.join(COLA, s)):
            v["intentos"] = v.get("intentos", 0) + 1
            v["estado"] = "pendiente" if v["intentos"] < MAX_INTENTOS else "manual"
            v["motivo"] = "el sustituto no llegó a publicarse"
            v.pop("sustituto", None)
    return datos


def ids_publicados(res):
    """{red: id} de lo que de verdad está publicado según un resultado.json."""
    res = res or {}
    out = {}
    if res.get("media_id"):
        out["instagram"] = str(res["media_id"])
    for red in ("youtube", "facebook"):
        v = res.get(red) or {}
        if v.get("video_id") and v.get("estado") == "publicado":
            out[red] = str(v["video_id"])
    return out


# ---------------------------------------------------------------- textos


def tanda_youtube(ids, hechos, maximo, leer_video, actualizar):
    """leer_video(id) → snippet o None; actualizar(id, snippet). Solo cuentan para el tope las escrituras."""
    n = 0
    for vid in ids:
        if n >= maximo:
            break
        if hechos.get(vid):
            continue
        try:
            sn = leer_video(vid)
            if sn is None:
                hechos[vid] = "no_existe"
                continue
            desc = limpiar(sn.get("description", ""), "youtube")
            titulo = limpiar(sn.get("title", ""), "youtube")
            if desc == sn.get("description", "") and titulo == sn.get("title", ""):
                hechos[vid] = "sin_frase"
                continue
            nuevo = {k: sn[k] for k in ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage") if k in sn}
            nuevo.update(title=titulo[:100], description=desc[:4900])
            actualizar(vid, nuevo)
            hechos[vid] = "corregido"
            n += 1
        except Exception as e:
            log("YouTube %s: %s" % (vid, str(e)[:250]))
            if "quota" in str(e).lower():
                break
    return n


def tanda_facebook(ids, hechos, maximo, leer_obj, escribir_obj, comentarios):
    """Objetos de Facebook (reel: campo description; publicación «pagina_post»: message) y sus comentarios propios."""
    n = 0
    for oid in ids:
        if n >= maximo:
            break
        if hechos.get(oid):
            continue
        campo = "message" if "_" in oid else "description"
        try:
            texto = leer_obj(oid, campo)
            cambiado = False
            if tiene_frase(texto):
                escribir_obj(oid, campo, limpiar(texto, "facebook"))
                cambiado = True
            for cid, msg in comentarios(oid):
                if tiene_frase(msg):
                    escribir_obj(cid, "message", limpiar(msg, "facebook"))
                    hechos[cid] = "corregido"
                    cambiado = True
            hechos[oid] = "corregido" if cambiado else "sin_frase"
            n += 1 if cambiado else 0
        except Exception as e:
            log("Facebook %s: %s" % (oid, str(e)[:250]))
            hechos.setdefault("_fallos", {})[oid] = hechos.get("_fallos", {}).get(oid, 0) + 1
            if hechos["_fallos"][oid] >= MAX_INTENTOS:
                hechos[oid] = "error"
            if re.search(r"rate limit|request limit|código 4\b|\(#4\)|\(#32\)", str(e), re.I):
                break
    return n


def textos(max_yt=None, max_fb=None):
    cfg = config()
    t = leer(TEXTOS)
    if not cfg["activo"] or not t:
        log("Apagado o sin iniciar.")
        return
    max_yt = cfg["youtube_dia"] if max_yt is None else max_yt
    max_fb = cfg["facebook_dia"] if max_fb is None else max_fb
    h = t["hechos"]
    import youtube
    if youtube.credenciales_listas() and max_yt:
        cab = {"Authorization": "Bearer " + youtube.token_acceso()}

        def leer_video(vid):
            _, _, c = youtube._peticion("%s/videos?part=snippet&id=%s" % (youtube.API, vid), cabeceras=cab)
            items = json.loads(c).get("items") or []
            return items[0]["snippet"] if items else None

        def actualizar(vid, snippet):
            youtube._peticion("%s/videos?part=snippet" % youtube.API, json.dumps({"id": vid, "snippet": snippet}).encode(),
                              dict(cab, **{"Content-Type": "application/json"}), "PUT")

        log("YouTube corregidos: %d" % tanda_youtube(t["youtube"], h, max_yt, leer_video, actualizar))
        escribir(TEXTOS, t)
    import facebook
    if facebook.credenciales_listas() and max_fb:
        def leer_obj(oid, campo):
            return facebook.graph(oid, fields=campo).get(campo, "")

        def escribir_obj(oid, campo, texto):
            facebook.graph(oid, "POST", **{campo: texto})

        def comentarios(oid):
            try:
                datos = facebook.graph("%s/comments" % oid, fields="id,message,from", limit=50).get("data", [])
            except Exception:
                return []
            return [(c["id"], c.get("message", "")) for c in datos if (c.get("from") or {}).get("id") == facebook.PAGINA]

        # primero los comentarios propios ya conocidos
        for cid in t.get("comentarios", []):
            if not h.get(cid):
                try:
                    msg = leer_obj(cid, "message")
                    if tiene_frase(msg):
                        escribir_obj(cid, "message", limpiar(msg, "facebook"))
                    h[cid] = "corregido"
                except Exception as e:
                    log("Facebook comentario %s: %s" % (cid, str(e)[:250]))
        log("Facebook corregidos: %d" % tanda_facebook(t["facebook"], h, max_fb, leer_obj, escribir_obj, comentarios))
        escribir(TEXTOS, t)


# ---------------------------------------------------------------- borrado con sustituto


def borrar_antiguos(datos, cfg, verificar, eliminar, guardar=lambda: None, ahora=None, anotar=lambda filas: None):
    """Para cada pieza con sustituto publicado: red a red, comprueba el sustituto en la red (verificar(red, id_nuevo) → bool)
    y solo entonces borra el antiguo (eliminar(red, id_antiguo)). Devuelve las filas borradas."""
    ahora = ahora or ahora_utc()
    filas = []
    if not cfg.get("activo") or ahora.date().isoformat() < str(cfg.get("borrar_desde") or ""):
        return filas
    for v in reconciliar(datos)["videos"]:
        if v.get("estado") != "publicado" or not v.get("sustituto"):
            continue
        viejo = ids_publicados(leer(os.path.join(PUBLICADOS, v["pieza"], "resultado.json"), {}))
        res = leer(os.path.join(PUBLICADOS, v["sustituto"], "resultado.json"), {}) or {}
        nuevo = ids_publicados(res)
        t = fecha(res.get("publicado"))
        if not t or (ahora - t).total_seconds() < float(cfg.get("verificar_horas", 6)) * 3600:
            continue
        hechos = v.setdefault("borrados", {})
        for red in REDES:
            old, new = viejo.get(red), nuevo.get(red)
            if not old or not new or old == new or red in hechos:
                continue
            try:
                if not verificar(red, new):
                    log("%s %s: el sustituto %s aún no está comprobado; no se borra" % (v["pieza"], red, new))
                    continue
                eliminar(red, old)
            except Exception as e:
                log("%s %s: no se borra (%s)" % (v["pieza"], red, str(e)[:200]))
                v["error_" + red] = str(e)[:200]
                continue
            v.pop("error_" + red, None)
            hechos[red] = ahora.isoformat(timespec="seconds")
            filas.append({"id": old, "red": red, "fecha": hechos[red], "sustituto": new, "pieza": v["pieza"]})
            anotar(filas[-1:])   # registro inmediato: un fallo posterior no puede perder un borrado hecho
            guardar()
        if viejo and all(r in hechos for r in viejo):
            v["estado"] = "completado"
    return filas


def anotar_borrados(filas):
    nuevo = not os.path.exists(BORRADOS)
    os.makedirs(DIR, exist_ok=True)
    with open(BORRADOS, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "red", "fecha", "sustituto", "pieza"])
        if nuevo:
            w.writeheader()
        w.writerows(filas)


def borrar():
    cfg = config()
    datos = reconciliar(cargar_videos())
    escribir(VIDEOS, datos)
    if not any(v.get("estado") == "publicado" for v in datos["videos"]):
        log("Sin sustitutos publicados: no se borra nada.")
        return
    import facebook
    import publicar_gh as P
    import youtube
    ig = P.cargar_config()
    cab = {"Authorization": "Bearer " + youtube.token_acceso()}

    def verificar(red, nid):
        if red == "instagram":
            return str(P.api(ig, nid, fields="id,permalink").get("id")) == nid
        if red == "youtube":
            _, _, c = youtube._peticion("%s/videos?part=status,contentDetails&id=%s" % (youtube.API, nid), cabeceras=cab)
            items = json.loads(c).get("items") or []
            if not items:
                return False
            st = items[0].get("status") or {}
            bloqueado = (items[0].get("contentDetails") or {}).get("regionRestriction")
            return st.get("privacyStatus") == "public" and st.get("uploadStatus") == "processed" and not bloqueado
        d = facebook.graph(nid, fields="published,status")
        return d.get("published") is True and (d.get("status") or {}).get("video_status") == "ready"

    def eliminar(red, vid):
        if red == "instagram":
            url = "%s/%s/%s?%s" % (P.GRAPH, ig["version"], vid, urllib.parse.urlencode({"access_token": ig["page_token"]}))
            ok = P.peticion(url, "DELETE")
        elif red == "youtube":
            youtube._peticion("%s/videos?id=%s" % (youtube.API, vid), cabeceras=cab, metodo="DELETE")
            return
        else:
            ok = facebook.graph(vid, "POST", method="delete")
        if not (ok is True or ok.get("success")):
            raise RuntimeError("la red no confirmó el borrado: %s" % str(ok)[:150])

    def guardar():
        escribir(VIDEOS, datos)

    filas = borrar_antiguos(datos, cfg, verificar, eliminar, guardar, anotar=anotar_borrados)
    guardar()
    log("Borrados: %d" % len(filas))


# ---------------------------------------------------------------- textos del sustituto

# Nombres de app que han cambiado: un sustituto nunca sale con el anterior (24/12/2026: GPS Andaluz/GPS Libre → Copiloto Pro GPS).
NOMBRES = (("GPS Andaluz", "Copiloto Pro GPS"), ("GPS Libre", "Copiloto Pro GPS"), ("#gpsandaluz", "#copilotoprogps"),
           ("/gps_v2_compartir.mp4", "/gps_v2_compartir_cpg.mp4"))   # la grabación mostraba el nombre antiguo


def nombre_vigente(obj):
    """Copia de obj (dict/list/str) con los nombres vigentes en todos sus textos."""
    if isinstance(obj, str):
        for viejo, nuevo in NOMBRES:
            obj = obj.replace(viejo, nuevo)
        return obj
    if isinstance(obj, list):
        return [nombre_vigente(x) for x in obj]
    if isinstance(obj, dict):
        return {k: (v if k.startswith("_") else nombre_vigente(v)) for k, v in obj.items()}
    return obj



def post_sustituto(post, slug, red_ids):
    """Copia del post original sin la frase y sin restos del render. Las redes donde no había original se omiten."""
    nuevo = {k: copy.deepcopy(v) for k, v in post.items() if k not in FUERA}
    if nuevo.get("texto"):
        nuevo["texto"] = limpiar(nuevo["texto"], "instagram")
    for red in ("youtube", "facebook"):
        bloque = nuevo.get(red) if isinstance(nuevo.get(red), dict) else {}
        for k in ("descripcion", "texto", "comentario"):
            if bloque.get(k):
                bloque[k] = limpiar(bloque[k], red)
        if red in red_ids:
            bloque.pop("omitir", None)
        else:
            bloque["omitir"] = True
        nuevo[red] = bloque
    m = nuevo.get("monetizacion")
    if isinstance(m, dict) and "prueba" in json.dumps(m, ensure_ascii=False).lower():
        nuevo["monetizacion"] = {"objetivo": "visita_perfil", "oferta": "catálogo en neogestlab.com (texto del post)",
                                 "paso_embudo": "alcance → visita al perfil → web"}
    nuevo["tiktok"] = {"omitir": True}   # TikTok no deja borrar el antiguo por API: no se duplica
    nuevo["sustituye"] = slug
    nuevo["_nota_creador"] = "Sustituye a %s (frase retirada, 22/12/2026); repite su texto a propósito: el antiguo se borra." % slug
    nuevo = nombre_vigente(nuevo)
    if nuevo.get("app") == "Copiloto Pro GPS":
        nuevo["youtube"]["omitir"] = True   # DIRECTIVA: YouTube no recibe promos de Copiloto Pro GPS
    return nuevo


# ---------------------------------------------------------------- promos con spec (una cada vez)


def spec_sin_frase(spec):
    """Spec con las escenas de cierre corregidas (voz y rótulos). Devuelve (spec, escenas cambiadas)."""
    spec = copy.deepcopy(spec)
    n = 0
    for e in spec.get("scenes") or []:
        voz = e.get("voice") or {}
        rotulos = e.get("texts") or []
        malos = [t for t in rotulos if re.search(r"prueba gratuita|solicita |pru[eé]bala gratis", t.get("text", ""), re.I)]
        if not malos and not tiene_frase(voz.get("text")):
            continue
        n += 1
        if tiene_frase(voz.get("text")):
            voz["text"] = CIERRE + (" Enlace en el perfil." if "enlace en el perfil" in voz["text"].lower() else "")
        buenos = [t for t in rotulos if t not in malos and t.get("text") != "By Neogest Lab"
                  and not re.match(r"(?i)sin tarjeta", t.get("text", ""))]
        if malos:
            buenos.append(dict(malos[0], text=CIERRE))
        e["texts"] = buenos
    return nombre_vigente(spec), n


def cuando_libre(ahora):
    from zoneinfo import ZoneInfo
    t = ahora.astimezone(ZoneInfo("Europe/Madrid")).replace(hour=17, minute=30, second=0, microsecond=0)
    while (t - ahora).total_seconds() < 6 * 3600:
        t += dt.timedelta(days=1)
    return t


def promos():
    cfg = config()
    datos = reconciliar(cargar_videos())
    spec_v = [v for v in datos["videos"] if v["metodo"] == "spec"]
    if cfg["activo"] and not any(v["estado"] == "en_cola" for v in spec_v):
        for v in spec_v:
            if v["estado"] != "pendiente":
                continue
            origen = os.path.join(PUBLICADOS, v["pieza"])
            spec, n = spec_sin_frase(leer(os.path.join(origen, "spec.json"), {}))
            red_ids = ids_publicados(leer(os.path.join(origen, "resultado.json"), {}))
            if not n or not red_ids:
                v.update(estado="manual", motivo="el spec no muestra dónde está la frase" if not n else "sin ids publicados")
                continue
            ident = v["pieza"] + "_v2"
            post = post_sustituto(leer(os.path.join(origen, "post.json"), {}), v["pieza"], red_ids)
            post["cuando"] = cuando_libre(ahora_utc()).isoformat(timespec="seconds")
            escribir(os.path.join(COLA, ident, "spec.json"), spec)
            escribir(os.path.join(COLA, ident, "post.json"), post)
            if os.path.exists(os.path.join(origen, "guion.json")):
                escribir(os.path.join(COLA, ident, "guion.json"), leer(os.path.join(origen, "guion.json"), {}))
            v.update(estado="en_cola", sustituto=ident)
            log("Promo nueva en cola: %s (%s)" % (ident, post["cuando"]))
            break
    escribir(VIDEOS, datos)


# ---------------------------------------------------------------- tarjeta y voz (lo llama rehechos.py en sus huecos)


def inicio_frase(palabras, total):
    """Segundo en que la voz empieza a decir la frase (en la segunda mitad del vídeo) o None. palabras: [(palabra, ini, fin)]."""
    norm = [(re.sub(r"[^a-záéíóúñ0-9]", "", p.lower()), i) for p, i, _ in palabras]
    for k, (p, ini) in enumerate(norm):
        sig = [x for x, _ in norm[k + 1:k + 4]]
        if ini < total * 0.4:
            continue
        if (p == "pide" and "prueba" in sig) or (p == "solicita" and set(sig) & {"información", "informacion", "demo", "demostración"}) \
                or (p in ("pruébala", "pruebala") and "gratis" in sig and re.search(r"(2|dos) facturas", " ".join(x for x, _ in norm[k:k + 7]))):
            return ini
    return None


def cortar_y_cerrar(video, corte, salida, musica):
    """Recorta antes de la frase y añade la tarjeta de marca vigente (3 s) con música libre."""
    import recortes_video as RV
    from cierre_nuevo import CLIP
    fc = ("[0:v]trim=end=%.3f,setpts=PTS-STARTPTS,fps=30,scale=1080:1920,setsar=1,format=yuv420p[v0];"
          "[1:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p[v1];"
          "[0:a]atrim=end=%.3f,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[a0];"
          "[2:a]atrim=end=3,volume=0.25,aresample=48000,aformat=channel_layouts=stereo[a1];"
          "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]") % (corte, corte)
    RV.ejecutar(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", video, "-i", CLIP, "-i", musica, "-filter_complex", fc,
                 "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "192k",
                 "-movflags", "+faststart", salida])


def bajar_original(pieza, post, trabajo):
    """mp4 del original: release «render» y, si ya no está, el propio reel de Instagram (media_url)."""
    import recortes_video as RV
    destino = os.path.join(trabajo, pieza + ".mp4")
    nombre = post.get("asset") or (pieza + ".mp4")
    r = RV.gh("release", "download", RV.R.RELEASE_VIDEO, "-p", nombre, "-O", destino, "--clobber", check=False)
    if r.returncode == 0 and os.path.exists(destino):
        return destino
    import publicar_gh as P
    res = leer(os.path.join(PUBLICADOS, pieza, "resultado.json"), {}) or {}
    cfg = P.cargar_config()
    url = P.api(cfg, res["media_id"], fields="media_url").get("media_url")
    if not url:
        raise RuntimeError("sin vídeo en la release y sin media_url en Instagram")
    P.descargar(url, destino)
    return destino


def generar_rehechos(huecos, trabajo):
    """Crea cola/rec<NNN>_rn…/ para las siguientes piezas pendientes (orden de vistas), una por hueco. Devuelve cuántas."""
    if not huecos or not config()["activo"] or not os.path.exists(VIDEOS):
        return 0
    import recortes_video as RV
    from cierre_nuevo import poner_cierre
    R = RV.R
    datos = reconciliar(cargar_videos())
    creados = 0
    for v in datos["videos"]:
        if creados >= len(huecos):
            break
        if v["estado"] != "pendiente" or v["metodo"] == "spec":
            continue
        pieza = v["pieza"]
        origen = os.path.join(PUBLICADOS, pieza)
        video = None
        try:
            post0 = leer(os.path.join(origen, "post.json"), {}) or {}
            red_ids = ids_publicados(leer(os.path.join(origen, "resultado.json"), {}))
            if not red_ids:
                v.update(estado="manual", motivo="sin ids publicados")
                continue
            video = bajar_original(pieza, post0, trabajo)
            num, _, resto = pieza.partition("_")
            num = num if num.startswith("rec") else "rec" + num
            ident = ("%s_rn_%s" % (num, resto.replace("jambo_", "")))[:60]
            intermedio = os.path.join(trabajo, ident + "_cierre.mp4")
            musica_nueva = False
            if v["metodo"] == "tarjeta":
                # música antigua reclamada por Content ID: fuera, como en todos los rehechos
                poner_cierre(RV.limpiar_musica(video, pieza.replace("rec", ""), trabajo), intermedio)
                musica_nueva = True
            else:
                corte = inicio_frase(RV.transcribir(video), RV.duracion(video))
                if corte is None:
                    v.update(estado="sin_frase_en_voz" if v.get("por_comprobar") else "manual", motivo="la voz no dice la frase")
                    continue
                archivo, _ = RV.pista_libre(pieza)
                cortar_y_cerrar(video, max(0.0, corte - 0.15), intermedio, os.path.join(RAIZ, "musica", archivo))
                if inicio_frase(RV.transcribir(intermedio), RV.duracion(intermedio)) is not None:
                    raise RuntimeError("la frase sigue en la voz después del corte")
            salida = os.path.join(trabajo, "var_" + ident, ident + ".mp4")
            import rehechos
            var = rehechos.variar_video(intermedio, salida, pieza)
            medidas = RV.medir(salida)
            if not (RV.audio_ok(medidas) and (medidas.get("ancho"), medidas.get("alto")) == (1080, 1920)):
                maestro = salida + ".m.mp4"
                RV.ejecutar(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", salida, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", maestro])
                os.replace(maestro, salida)
                medidas = RV.medir(salida)
                if not RV.audio_ok(medidas):
                    raise RuntimeError("audio fuera de norma: %s" % medidas)
            hora = huecos[creados]
            post = post_sustituto(post0, pieza, red_ids)
            if musica_nueva:
                cred = RV.credito_libre(pieza.replace("rec", ""))
                post["musica"] = cred
                post["texto"] = re.sub(r"(?m)^M[uú]sica:.*$", cred["atribucion"], post.get("texto", ""))
                if cred["atribucion"] not in post["texto"]:
                    post["texto"] += "\n\n" + cred["atribucion"]
            sello = ahora_utc().isoformat(timespec="seconds")
            dur = medidas["duracion_s"]
            post.update(tipo="recorte", cuando=hora.isoformat(timespec="seconds"), renderizado=sello, asset=ident + ".mp4",
                        _cierre_corregido=sello, _duracion_s=dur,
                        rehecho={"formula": "cierre_nuevo", "episodio": pieza, "duracion_s": [dur - 1, dur + 1], "variante": var})
            destino = os.path.join(COLA, ident)
            RV.gh("release", "upload", "cola", salida, "--clobber")
            escribir(os.path.join(destino, "post.json"), post)
            if os.path.exists(os.path.join(origen, "guion.json")):
                escribir(os.path.join(destino, "guion.json"), leer(os.path.join(origen, "guion.json"), {}))
            cal = leer(os.path.join(origen, "calidad.json"), {}) or {}
            herencia = heredar_calidad(cal, pieza, sello)
            if herencia:   # sin nota heredable, la evalúa Calidad como cualquier pieza
                escribir(os.path.join(destino, "calidad.json"), herencia)
            v.update(estado="en_cola", sustituto=ident)
            creados += 1
            log("  SUSTITUTO %s ← %s (%s, %.1f s, sale %s)" % (ident, pieza, v["metodo"], dur, post["cuando"]))
        except Exception as e:
            v["intentos"] = v.get("intentos", 0) + 1
            v["motivo"] = str(e)[:250]
            if v["intentos"] >= MAX_INTENTOS:
                v["estado"] = "manual"
            log("  %s: no se sustituye todavía (%s)" % (pieza, str(e)[:250]))
        finally:
            escribir(VIDEOS, datos)
            if video and os.path.exists(video):
                os.remove(video)
    escribir(VIDEOS, datos)
    return creados


def heredar_calidad(cal, pieza, sello):
    """El sustituto es el mismo vídeo ya aprobado salvo el cierre: hereda la nota si el original pasó (≥ 90 o visto bueno del dueño)."""
    try:
        ok = cal.get("aprobado_por") == "dueño" or (cal.get("aprobado") is True and float(cal.get("nota", 0)) >= 90)
    except (TypeError, ValueError):
        ok = False
    if not ok:
        return None
    return {"aprobado": True, "nota": cal.get("nota", 90), "fecha": sello, "render": sello, "revisor": "Heredada del original",
            "comentario": "Mismo vídeo que %s ya aprobado; solo cambia el cierre (plan del dueño 22/12/2026). Comprobados audio y formato." % pieza}


def estado():
    datos = cargar_videos()
    cuenta = {}
    for v in datos["videos"]:
        k = (v["metodo"], v["estado"])
        cuenta[k] = cuenta.get(k, 0) + 1
    t = leer(TEXTOS, {}) or {}
    log("Vídeos: %s" % sorted(cuenta.items()))
    for red in ("youtube", "facebook"):
        ids = t.get(red, [])
        log("%s: %d de %d revisados" % (red, sum(1 for i in ids if t["hechos"].get(i)), len(ids)))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("orden", choices=["iniciar", "textos", "promos", "borrar", "estado"])
    p.add_argument("--youtube", type=int)
    p.add_argument("--facebook", type=int)
    a = p.parse_args(argv)
    if a.orden == "textos":
        textos(a.youtube, a.facebook)
    else:
        {"iniciar": iniciar, "promos": promos, "borrar": borrar, "estado": estado}[a.orden]()


if __name__ == "__main__":
    main()
