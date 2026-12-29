#!/usr/bin/env python3
"""Guardia de YouTube (09/12/2026, orden del dueño tras los bloqueos Content ID de comedia:4 y comedia:2).

Hasta hoy NADIE revisaba YouTube Studio: los bloqueos se veían cuando el dueño abría la app. Este paso corre solo (youtube_guardia.yml, 3 veces al día) y:
  republicar : sube a YouTube, como NO LISTADO, las piezas de equipo/control/youtube_republicar.json cuyo mp4 ya está renderizado (cola/<id>_yt, con "_solo_youtube":
               el publicador de Instagram/Facebook/TikTok las ignora). Un vídeo nuevo NO sale en público hasta pasar la revisión de copyright.
  revisar    : lee por API todos los vídeos del canal. Marca como sospechosos los que YouTube tiene con licencia de un tercero (contentDetails.licensedContent),
               con restricción de regiones o rechazados. Escribe equipo/control/youtube_bloqueados.json y una línea AVISO en registro.log.
               Las piezas subidas como no listadas pasan a PÚBLICO solo si han pasado ESPERA_H horas y no están marcadas; si lo están, quedan «bloqueado» y NO se publican.
LÍMITE: la API no muestra el detalle de una reclamación de Content ID (eso solo está en Studio); licensedContent y regionRestriction son las señales que sí da. Es una
revisión de apoyo, no una garantía: por eso las pistas solo salen de la rotación PISTAS de herramientas/estudio/gen_episodios.py (con PISTAS_PROHIBIDAS vetadas) y el vídeo nuevo no se hace público hasta pasar esta revisión.
Credenciales solo por variables de entorno (YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN)."""
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import youtube  # noqa: E402

REPUBLICAR = os.path.join(RAIZ, "equipo", "control", "youtube_republicar.json")
SALIDA = os.path.join(RAIZ, "equipo", "control", "youtube_bloqueados.json")
ESPERA_H = 3          # horas que debe pasar un vídeo no listado sin marcas antes de hacerse público
MAX_SUBIDAS = 2       # por pasada (cuota de YouTube: cada subida gasta 1.600 de 10.000 unidades diarias)
MAX_PAGINAS = 12      # 600 vídeos del canal como mucho
TOPE_IA_DIA = 60   # vídeos etiquetados al día como mucho (3.000 unidades de 10.000)


def _json(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto


def _guardar(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)


def _ahora():
    return dt.datetime.now(dt.timezone.utc)


def _log(linea):
    try:
        with open(os.path.join(RAIZ, "registro.log"), "a", encoding="utf-8") as f:
            f.write(f"{_ahora():%Y-%m-%d %H:%M UTC}  {linea}\n")
    except OSError:
        pass
    print(linea)


def _get(token, ruta, **params):
    _, _, c = youtube._peticion(f"{youtube.API}/{ruta}?" + urllib.parse.urlencode(params), None, {"Authorization": "Bearer " + token})
    return json.loads(c)


def motivo(v):
    """Por qué un vídeo es sospechoso (None si está limpio). v = recurso de la API con status y contentDetails."""
    cd, st = v.get("contentDetails") or {}, v.get("status") or {}
    rr = cd.get("regionRestriction") or {}
    if "allowed" in rr and not rr["allowed"]:
        return "bloqueado en todo el mundo (regionRestriction.allowed vacío)"
    if len(rr.get("blocked") or []) >= 100:
        return "bloqueado en casi todo el mundo (%d países)" % len(rr["blocked"])
    if rr.get("blocked"):
        return "bloqueado en %d países" % len(rr["blocked"])
    if st.get("rejectionReason"):
        return "rechazado por YouTube: %s" % st["rejectionReason"]
    if st.get("uploadStatus") in ("rejected", "failed"):
        return "subida %s" % st["uploadStatus"]
    if cd.get("licensedContent"):
        return "YouTube lo marca con contenido con licencia de un tercero (licensedContent: posible Content ID)"
    return None


def videos_del_canal(token):
    lista = _get(token, "channels", part="contentDetails", mine="true")
    subidas = lista["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, pagina = [], None
    for _ in range(MAX_PAGINAS):
        p = dict(part="contentDetails", playlistId=subidas, maxResults=50)
        if pagina:
            p["pageToken"] = pagina
        r = _get(token, "playlistItems", **p)
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        pagina = r.get("nextPageToken")
        if not pagina:
            break
    salida = []
    for k in range(0, len(ids), 50):
        r = _get(token, "videos", part="snippet,status,contentDetails", id=",".join(ids[k:k + 50]))
        salida += r.get("items", [])
    return salida


def _episodio_de(video_id):
    """Carpeta de publicados/ cuyo resultado.json trae ese video_id de YouTube (para saber qué episodio es)."""
    base = os.path.join(RAIZ, "publicados")
    for nombre in os.listdir(base) if os.path.isdir(base) else []:
        r = _json(os.path.join(base, nombre, "resultado.json"), {})
        if (r.get("youtube") or {}).get("video_id") == video_id:
            return nombre
    return None


def pista_probable(nombre):
    """Pista de comedia por rotación (solo fiable para episodios renderizados desde el 02/12/2026; antes la rotación era otra)."""
    if not nombre or not nombre[:3].isdigit():
        return None
    p = _json(os.path.join(RAIZ, "publicados", nombre, "post.json"), {})
    if str(p.get("renderizado") or "") < "2026-12-02":
        return "desconocida (renderizado antes del 02/12; otra rotación)"
    n = int(nombre[:3])
    if str(p.get("renderizado") or "") < "2026-12-09":
        return ["comedia:1", "comedia:3", "comedia:2"][n % 3]
    return ["comedia:1", "comedia:3"][n % 2]


def _poner_publico(token, video_id):
    cuerpo = json.dumps({"id": video_id, "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}).encode()
    youtube._peticion(f"{youtube.API}/videos?part=status", cuerpo, {"Authorization": "Bearer " + token, "Content-Type": "application/json"}, "PUT")


def republicar():
    datos = _json(REPUBLICAR, {"piezas": []})
    hechas = 0
    for p in datos["piezas"]:
        if p.get("estado") != "pendiente" or hechas >= MAX_SUBIDAS:
            continue
        post = _json(os.path.join(RAIZ, p["cola"], "post.json"), None)
        url = (post or {}).get("_video_externo_usado") or (post or {}).get("video_externo")
        if not url:
            print(f"{p['cola']}: aún sin renderizar")
            continue
        trabajo = tempfile.mkdtemp(prefix="yt_")
        try:
            v = os.path.join(trabajo, "v.mp4")
            urllib.request.urlretrieve(url, v)
            post.setdefault("youtube", {})["privacidad"] = "unlisted"   # nunca público antes de la revisión de copyright
            res = youtube.subir_short(v, post)
            p.update(estado="subido_privado", video_id=res.get("video_id"), enlace=res.get("enlace", ""), subido=_ahora().isoformat(timespec="seconds"))
            hechas += 1
            _log(f"YOUTUBE republicar: {p['cola']} subido como no listado ({p['enlace']}); pasa a público si la revisión sale limpia en {ESPERA_H} h")
            # la pieza ya no se necesita en cola: se retira y se borran sus mp4 de la release (ya no hay riesgo de que otro canal la recoja)
            destino = os.path.join(RAIZ, "descartados", os.path.basename(p["cola"]))
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            if os.path.isdir(os.path.join(RAIZ, p["cola"])):
                shutil.move(os.path.join(RAIZ, p["cola"]), destino)
            for a in (post.get("asset"), (post.get("asset") or "").replace(".mp4", "_corto.mp4")):
                if a:
                    subprocess.run(["gh", "release", "delete-asset", "render", a, "-y"], capture_output=True)
        except Exception as e:
            p["errores"] = p.get("errores", 0) + 1
            p["ultimo_error"] = str(e)[-200:]
            if p["errores"] >= 3:
                p["estado"] = "error"
            _log(f"YOUTUBE republicar: {p['cola']} falló: {p['ultimo_error']}")
        finally:
            shutil.rmtree(trabajo, ignore_errors=True)
    _guardar(REPUBLICAR, datos)


def etiquetar_ia(token, videos, maximo=None):
    """Orden del dueño (27/12/2026): ningún vídeo sin la etiqueta de contenido creado con IA. Repasa los ya subidos.
    videos.update sustituye todo «status», así que se reenvían los campos que ya tenía."""
    maximo = int(os.environ.get("IA_MAX") or 30) if maximo is None else maximo   # 50 unidades de cuota por vídeo
    # La lista de YouTube no devuelve el campo aunque esté puesto: se lleva la cuenta con la respuesta de cada cambio.
    ruta = os.path.join(RAIZ, "equipo", "control", "youtube_etiqueta_ia.json")
    previo = _json(ruta, {})
    puestos = set(previo.get("puestos", []))
    # 29/12/2026: tope DIARIO (el 27/12 este repaso agotó el cupo de todo el proyecto y fallaron las pasadas de Rosendo). El día es el de
    # YouTube, que renueva el cupo a medianoche del Pacífico.
    dia = (_ahora() - dt.timedelta(hours=8)).strftime("%Y-%m-%d")
    hoy = previo.get("hoy", 0) if previo.get("dia") == dia else 0
    maximo = max(0, min(maximo, TOPE_IA_DIA - hoy))
    pendientes = [v for v in videos if v["id"] not in puestos and not (v.get("status") or {}).get("containsSyntheticMedia")]
    hechos = 0
    for v in pendientes[:maximo]:
        st = v.get("status") or {}
        nuevo = {k: st[k] for k in ("privacyStatus", "publishAt", "license", "embeddable", "publicStatsViewable",
                                    "selfDeclaredMadeForKids") if k in st}
        nuevo["containsSyntheticMedia"] = True
        cuerpo = json.dumps({"id": v["id"], "status": nuevo}).encode()
        try:
            _, _, resp = youtube._peticion(f"{youtube.API}/videos?part=status", cuerpo,
                                           {"Authorization": "Bearer " + token, "Content-Type": "application/json"}, "PUT")
        except Exception as e:   # p. ej. cuota agotada: se sigue en la próxima pasada
            _log(f"YOUTUBE: no se pudo poner la etiqueta de IA en {v['id']}: {str(e)[:160]}")
            break
        if not (json.loads(resp).get("status") or {}).get("containsSyntheticMedia"):
            _log(f"YOUTUBE: {v['id']} aceptó el cambio pero no confirma la etiqueta de IA: {resp[:200]!r}")
            break
        puestos.add(v["id"])
        hechos += 1
    if hechos:
        _guardar(ruta, {"puestos": sorted(puestos), "dia": dia, "hoy": hoy + hechos})
    _log(f"YOUTUBE: etiqueta de IA confirmada en {hechos}; quedan {len(pendientes) - hechos} de {len(videos)}")
    return hechos


def revisar():
    token = youtube.token_acceso()
    videos = videos_del_canal(token)
    etiquetar_ia(token, videos)
    previo = {b["video_id"] for b in _json(SALIDA, {}).get("bloqueados", [])}
    sospechosos = []
    marcados = {}
    for v in videos:
        m = motivo(v)
        if m:
            nombre = _episodio_de(v["id"])
            marcados[v["id"]] = m
            sospechosos.append({"video_id": v["id"], "titulo": (v.get("snippet") or {}).get("title"), "motivo": m,
                                "episodio": nombre, "pista_probable": pista_probable(nombre), "privacidad": (v.get("status") or {}).get("privacyStatus")})
    nuevos = [s for s in sospechosos if s["video_id"] not in previo]
    _guardar(SALIDA, {"revisado": _ahora().isoformat(timespec="seconds"), "videos_revisados": len(videos), "bloqueados": sospechosos,
                      "nota": "Señales de la API (licensedContent, regionRestriction). El detalle de la reclamación solo está en YouTube Studio."})
    if nuevos:
        _log("AVISO YOUTUBE: %d vídeo(s) nuevos con posible reclamación: %s" % (len(nuevos), "; ".join(f"{s['video_id']} {s['motivo']} (pista probable {s['pista_probable']})" for s in nuevos)))
    # piezas subidas como no listadas: públicas solo si limpias y pasado el tiempo de espera
    datos = _json(REPUBLICAR, {"piezas": []})
    for p in datos["piezas"]:
        if p.get("estado") != "subido_privado":
            continue
        vid = p["video_id"]
        if vid in marcados:
            p.update(estado="bloqueado", motivo=marcados[vid])
            _log(f"YOUTUBE: {vid} NO se publica: {marcados[vid]}")
            continue
        horas = (_ahora() - dt.datetime.fromisoformat(p["subido"])).total_seconds() / 3600
        if horas >= ESPERA_H:
            _poner_publico(token, vid)
            p.update(estado="publicado", publicado=_ahora().isoformat(timespec="seconds"))
            _log(f"YOUTUBE: {vid} revisado sin marcas y publicado ({p['enlace']})")
    _guardar(REPUBLICAR, datos)


if __name__ == "__main__":
    if not youtube.credenciales_listas():
        sys.exit("faltan YOUTUBE_CLIENT_ID / YOUTUBE_CLIENT_SECRET / YOUTUBE_REFRESH_TOKEN")
    orden = sys.argv[1] if len(sys.argv) > 1 else "revisar"
    try:
        {"republicar": republicar, "revisar": revisar}.get(orden, lambda: sys.exit(__doc__))()
    except RuntimeError as ex:
        if not youtube.sin_cupo(ex):
            raise
        print("::warning::sin cupo de YouTube por hoy: se revisa en la siguiente pasada")
