#!/usr/bin/env python3
"""Orden del dueño (27/12/2026): todo vídeo publicado lleva un comentario con un resumen, su pregunta y la invitación a comentar.
Vale para todos los canales. Instagram, YouTube, TikTok (Zernio) y Rosendo se hacen aquí, en una pasada del ciclo (también cubre
atrasos y reintentos); Facebook lo pone herramientas/facebook.py al publicar. Se anota en equipo/comentarios_resumen.json y
nunca se repite. YouTube necesita el permiso youtube.force-ssl; si falta, queda anotado el error."""
import glob
import json
import os
import re
import urllib.parse
from datetime import datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESTADO = os.path.join(RAIZ, "equipo", "comentarios_resumen.json")
DESDE = datetime(2026, 12, 27, tzinfo=timezone.utc)
VENTANA = timedelta(hours=72)
INTENTOS = 3
MAXIMO = 8          # comentarios nuevos por pasada


def _leer(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def _fecha(t, zona=timezone.utc):
    try:
        d = datetime.fromisoformat(str(t).replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=zona)
    except ValueError:
        return None


def _lineas(t):
    """Líneas con contenido: sin enlaces, etiquetas, créditos, avisos ni ventas."""
    fuera = r"(?i)^(#|m[uú]sica|m[aá]ndaselo|comp[aá]rtelo|siguiente|web:|by neogest|fuente|voz |humor negro de ficci[oó]n; |curiosidad real)"
    salida = []
    for x in str(t or "").split("\n"):
        x = re.split(r"Todo un mundo|https?://", x)[0]
        x = re.sub(r"^\s*¿Sabías que[^?]*\?\s*", "", x).strip()
        if x and not re.search(fuera, x):
            salida.append(x)
    return salida


def pregunta(post):
    for campo in (post.get("pregunta"), post.get("comentario_fijado")):
        frases = re.split(r"(?<=[.?!»])\s+", str(campo or "").strip())
        t = " ".join(f for f in frases if "perfil" not in f.lower()).strip()
        if "?" in t:
            return t
    return next((x for x in _lineas(post.get("texto")) if "?" in x), "¿Te ha pasado algo parecido?")


def resumen(post):
    if post.get("resumen"):
        return str(post["resumen"]).strip()
    desc = str((post.get("youtube") or {}).get("descripcion") or "")
    m = re.search(r"Humor negro de ficci[oó]n:\s*(.+)", desc)
    if m:
        t = m.group(1)
    else:
        lineas = _lineas(desc) or _lineas(post.get("texto"))
        datos = [x for x in lineas if "?" not in x]
        t = max(datos, key=len) if datos and len(max(datos, key=len)) > 60 else (lineas[0] if lineas else "")
    t = re.split(r"Todo un mundo|https?://", t)[0].strip()
    return re.sub(r"^¿Sabías que[^?]*\?\s*", "", t).strip()


# 27/12/2026 (orden del dueño): el comentario suena a persona y da pie a contestar. Nada de 📌/❓, resúmenes pegados ni hashtags.
# Lo mejor es el campo «comentario», escrito para cada vídeo; si falta, entradilla corta + la pregunta + remate (varían por vídeo).
ENTRADAS = ["Vale, sinceridad:", "Yo no digo nada, pero…", "Aquí más de uno se ha sentido señalado 😅", "Pregunta seria:",
            "Venga, que esto hay que hablarlo.", "A ver quién lo confiesa:"]
CIERRES = ["Te leo 👇", "Va, cuenta 👇", "Con una palabra me vale 👇", "El mejor lo contesto 👇", "Sin vergüenza, que estamos en confianza 😂"]
ENTRADAS_EN = ["Okay, be honest:", "Not saying anything, but…", "Some of you just felt attacked 😅", "Serious question:"]
CIERRES_EN = ["Tell me 👇", "One word is enough 👇", "Best answer gets a reply 👇"]


def _humano(preg, ingles=False):
    n = sum(map(ord, preg))
    e, c = (ENTRADAS_EN, CIERRES_EN) if ingles else (ENTRADAS, CIERRES)
    return f"{e[n % len(e)]} {preg}\n\n{c[(n // 7) % len(c)]}"


def texto_comentario(post):
    if post.get("comentario"):
        return str(post["comentario"]).strip()[:2000]
    return _humano(pregunta(post))[:2000]


def texto_rosendo(episodio):
    if episodio.get("comentario"):
        return str(episodio["comentario"]).strip()[:2000]
    cuerpo = str(episodio.get("descripcion", "")).split("\n")[0]
    cuerpo = re.sub(r"\s*#\w+", "", cuerpo).strip()
    preg = " ".join(f for f in re.split(r"(?<=[.?!])\s+", cuerpo) if "?" in f)
    ingles = episodio.get("idioma") == "en"
    return _humano(preg or ("What do you think?" if ingles else "¿Tú qué opinas?"), ingles)


def publicado(nombre):
    return _leer(os.path.join(RAIZ, "publicados", nombre, "post.json"), None), _leer(os.path.join(RAIZ, "publicados", nombre, "resultado.json"), {})


def pendientes(ahora):
    """[(clave, red, id, texto, extra)] de lo publicado en la ventana."""
    vale = lambda f, margen=0: f is not None and max(DESDE, ahora - VENTANA) <= f <= ahora - timedelta(minutes=margen)
    salida = []
    for carpeta in sorted(glob.glob(os.path.join(RAIZ, "publicados", "*"))):
        post, res = publicado(os.path.basename(carpeta))
        if not post or post.get("tipo") == "historia":
            continue
        ig = _fecha(res.get("publicado"))
        if res.get("media_id") and not res.get("borrado_en_ig") and vale(ig):
            salida.append((f"instagram:{res['media_id']}", "instagram", res["media_id"], texto_comentario(post), None))
        yt = res.get("youtube") or {}
        if yt.get("video_id") and vale(_fecha(yt.get("publicado") or res.get("publicado"))):
            salida.append((f"youtube:{yt['video_id']}", "youtube", yt["video_id"], texto_comentario(post), None))
    zernio = _leer(os.path.join(RAIZ, "equipo", "zernio", "estado.json"), {}).get("enviados", {})
    for nombre, e in zernio.items():
        post = publicado(nombre)[0]
        if post and e.get("zernio_id") and vale(_fecha(e.get("dueAt")), 15):
            salida.append((f"tiktok:{e['zernio_id']}", "tiktok", e["zernio_id"], texto_comentario(post), None))
    try:
        from zoneinfo import ZoneInfo
        madrid = ZoneInfo("Europe/Madrid")
    except Exception:
        madrid = timezone(timedelta(hours=1))
    for e in _leer(os.path.join(RAIZ, "rosendo", "agenda.json"), {}).get("episodios", []):
        if e.get("estado") == "programado" and e.get("video_id") and vale(_fecha(e.get("fecha"), madrid), 10):
            salida.append((f"rosendo:{e['video_id']}", "rosendo", e["video_id"], texto_rosendo(e), e.get("idioma", "es")))
    return salida


def _youtube(video_id, texto, secreto):
    import youtube
    previo = os.environ.get("YOUTUBE_REFRESH_TOKEN")
    token = os.environ.get(secreto, "").strip()
    if not token:
        raise LookupError(f"falta el secreto {secreto}")
    try:
        os.environ["YOUTUBE_REFRESH_TOKEN"] = token
        cuerpo = {"snippet": {"videoId": video_id, "topLevelComment": {"snippet": {"textOriginal": texto}}}}
        youtube._peticion(f"{youtube.API}/commentThreads?part=snippet", json.dumps(cuerpo).encode(),
                          {"Authorization": f"Bearer {youtube.token_acceso()}", "Content-Type": "application/json"})
    finally:
        if previo is not None:
            os.environ["YOUTUBE_REFRESH_TOKEN"] = previo


def _tiktok(zernio_id, texto):
    import redes_zernio
    clave = os.environ.get("ZERNIO_API_KEY", "").strip()
    if not clave:
        raise LookupError("falta el secreto ZERNIO_API_KEY")
    cuenta = _leer(os.path.join(RAIZ, "equipo", "zernio", "config.json"), {}).get("account_id") or redes_zernio.cuenta_tiktok(clave, "neogestlab")
    redes_zernio._pedir("POST", f"/inbox/comments/{urllib.parse.quote(zernio_id)}", clave, {"accountId": cuenta, "message": texto[:150 * 4]})


def comentar(instagram, log=print, ahora=None):
    """`instagram(media_id, texto)` publica el comentario en Instagram (lo pasa publicar_gh con su API)."""
    ahora = ahora or datetime.now(timezone.utc)
    estado = _leer(ESTADO, {})
    hechos = 0
    for clave, red, ident, texto, idioma in pendientes(ahora):
        previo = estado.get(clave, {})
        if previo.get("estado") == "publicado" or previo.get("intentos", 0) >= INTENTOS or hechos >= MAXIMO:
            continue
        try:
            if red == "instagram":
                instagram(ident, texto)
            elif red == "youtube":
                _youtube(ident, texto, "YOUTUBE_REFRESH_TOKEN")
            elif red == "tiktok":
                _tiktok(ident, texto)
            else:
                _youtube(ident, texto, f"YOUTUBE_REFRESH_TOKEN_ROSENDO_{idioma.upper()}")
            estado[clave] = {"estado": "publicado", "cuando": ahora.isoformat(timespec="seconds")}
            log(f"comentario con resumen publicado: {clave}")
        except LookupError as e:          # falta un secreto: no gasta intentos
            log(f"comentario con resumen en espera ({clave}): {e}")
            continue
        except Exception as e:
            estado[clave] = {"estado": "error", "intentos": previo.get("intentos", 0) + 1, "error": str(e)[-300:]}
            log(f"comentario con resumen falló ({clave}): {str(e)[-200:]}")
        hechos += 1
        with open(ESTADO, "w", encoding="utf-8") as f:
            json.dump(estado, f, ensure_ascii=False, indent=1)
