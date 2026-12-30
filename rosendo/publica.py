#!/usr/bin/env python3
"""Produce y programa los Shorts de Rosendo pendientes en rosendo/agenda.json.

Voz (Gemini) → montaje → subida a YouTube con fecha de publicación. Cada canal usa su propio
permiso (YOUTUBE_REFRESH_TOKEN_ROSENDO_ES / _EN) y solo sube si el permiso es de SU canal.
Nunca usa el permiso de Neogest Lab. Sin permiso, ese idioma se salta sin gastar nada.

  python3 rosendo/publica.py            # hace lo pendiente
  python3 rosendo/publica.py --simular  # dice qué haría, sin voz, sin montaje y sin subir
"""
import time, datetime as dt
import json
import os
import subprocess
import sys
from zoneinfo import ZoneInfo

RAIZ = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(RAIZ)
sys.path.insert(0, os.path.join(REPO, "herramientas"))
import youtube  # noqa: E402  (solo se reutilizan sus peticiones; el permiso se elige aquí)
from guardia_youtube import motivo  # noqa: E402  (bloqueos y posible Content ID, como en los otros canales)

AGENDA = os.path.join(RAIZ, "agenda.json")
ZONA = ZoneInfo("Europe/Madrid")
# 3 al día por canal en horas punta (orden del dueño, 22/12/2026; se bajará al tener seguidores).
# es: 13:30, 19:00 y 21:30 en España. en: 12:00, 17:00 y 20:00 de la costa este de EE. UU. (hora de Madrid).
HORAS = {"es": ((13, 30), (19, 0), (21, 30)), "en": ((2, 0), (18, 0), (23, 0))}
MONTAJE = "v6"           # versión del montaje (planos en movimiento, transiciones con efecto, gancho del segundo 0); se guarda para comparar métricas
ANTELACION = 3            # días: lo que se deja programado por adelantado


def fecha(texto):
    return dt.datetime.fromisoformat(texto).replace(tzinfo=ZONA)


def siguiente_hueco(ahora, ocupadas, idioma="es"):
    """Primera hora punta del canal posterior a `ahora` + 2 h y libre."""
    dia = ahora.astimezone(ZONA).replace(hour=0, minute=0, second=0, microsecond=0)
    while True:
        for h, m in HORAS[idioma]:
            d = dia.replace(hour=h, minute=m)
            if d > ahora + dt.timedelta(hours=2) and d.strftime("%Y-%m-%dT%H:%M") not in ocupadas:
                return d
        dia += dt.timedelta(days=1)


def en_utc(d):
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def pendientes(agenda, ahora):
    """Entradas a producir ya. Las que se quedaron sin fecha futura pasan al siguiente hueco libre."""
    salida = []
    for e in agenda["episodios"]:
        if e["estado"] == "rehacer":
            if fecha(e["fecha"]) <= ahora + dt.timedelta(minutes=10):
                e["estado"] = "programado"   # ya sale o ha salido: se queda la versión anterior
                print(f"::warning::{e['slug']}: sin tiempo para rehacerlo; se queda el vídeo anterior")
                continue
            salida.append(e)
            continue
        if e["estado"] != "pendiente":
            continue
        if fecha(e["fecha"]) <= ahora + dt.timedelta(hours=2):
            ocupadas = {x["fecha"] for x in agenda["episodios"] if x is not e and x["idioma"] == e["idioma"]}
            e["fecha"] = siguiente_hueco(ahora, ocupadas, e["idioma"]).strftime("%Y-%m-%dT%H:%M")
        if fecha(e["fecha"]) <= ahora + dt.timedelta(days=ANTELACION):
            salida.append(e)
    # YouTube limita las subidas al día: primero los huecos vacíos y después rehacer lo que ya tiene versión programada (22/12/2026)
    return sorted(salida, key=lambda e: (e["estado"] == "rehacer", e["fecha"]))


def acceso(idioma):
    """Token de acceso del canal de ese idioma, o None si falta el secreto."""
    nombre = f"YOUTUBE_REFRESH_TOKEN_ROSENDO_{idioma.upper()}"
    token = os.environ.get(nombre, "").strip()    # un salto de línea pegado rompe el permiso
    if token and not token.startswith("1//"):
        print(f"::warning::{nombre} no parece un Refresh token (empieza por 1//): revisa qué se pegó")
    if not (token and os.environ.get("YOUTUBE_CLIENT_ID") and os.environ.get("YOUTUBE_CLIENT_SECRET")):
        return None
    os.environ["YOUTUBE_REFRESH_TOKEN"] = token   # solo dentro de este proceso
    return youtube.token_acceso()


def canal(tok):
    _, _, c = youtube._peticion(f"{youtube.API}/channels?part=snippet,contentDetails&mine=true",
                                cabeceras={"Authorization": f"Bearer {tok}"})
    items = json.loads(c).get("items", [])
    if not items:
        raise RuntimeError("el permiso no da acceso a ningún canal")
    return items[0]["snippet"].get("customUrl", ""), items[0]["contentDetails"]["relatedPlaylists"]["uploads"]


def ya_subidos(tok, lista):
    """{título: id} de lo último subido al canal (incluye programados): evita duplicados."""
    _, _, c = youtube._peticion(f"{youtube.API}/playlistItems?part=snippet&maxResults=50&playlistId={lista}",
                                cabeceras={"Authorization": f"Bearer {tok}"})
    return {i["snippet"]["title"]: i["snippet"]["resourceId"]["videoId"] for i in json.loads(c).get("items", [])}


def otros_ids(tok, lista, titulo, viejo):
    """Id de una subida anterior de esta misma repetición (mismo título, distinto del vídeo a sustituir)."""
    _, _, c = youtube._peticion(f"{youtube.API}/playlistItems?part=snippet&maxResults=50&playlistId={lista}",
                                cabeceras={"Authorization": f"Bearer {tok}"})
    return next((i["snippet"]["resourceId"]["videoId"] for i in json.loads(c).get("items", [])
                 if i["snippet"]["title"] == titulo and i["snippet"]["resourceId"]["videoId"] not in viejo), None)


def retirar(tok, vid):
    """Quita la programación a la versión anterior: queda privada (no se borra)."""
    cuerpo = json.dumps({"id": vid, "status": {
        "privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}).encode()
    youtube._peticion(f"{youtube.API}/videos?part=status", cuerpo,
                      {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}, metodo="PUT")
    for _ in range(3):
        s = (estado_videos(tok, [vid]).get(vid) or {}).get("status", {})
        if not s.get("publishAt"): break
        time.sleep(6)
    if s.get("publishAt"):
        raise RuntimeError(f"la versión anterior {vid} sigue programada: quítala a mano en YouTube Studio")


def subir(tok, video, e):
    meta = json.dumps({
        "snippet": {"title": e["titulo"][:100], "description": e["descripcion"][:4900], "categoryId": "27",
                    "defaultLanguage": e["idioma"], "defaultAudioLanguage": e["idioma"]},
        "status": {"privacyStatus": "private", "publishAt": en_utc(fecha(e["fecha"])),
                   "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True},
    }).encode()
    tam = os.path.getsize(video)
    _, cab, _ = youtube._peticion(youtube.UPLOAD_URL, meta, {
        "Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(tam)}, metodo="POST")
    with open(video, "rb") as f:
        _, _, cuerpo = youtube._peticion(cab.get("Location") or cab["location"], f.read(), {
            "Authorization": f"Bearer {tok}", "Content-Type": "video/mp4", "Content-Length": str(tam)},
            metodo="PUT", timeout=900)
    return json.loads(cuerpo)["id"]


def producir(slug):
    """Devuelve la ruta del vídeo montado; genera la voz solo si no existe."""
    if not os.path.exists(os.path.join(RAIZ, "voces", "episodios", f"{slug}.json")):
        subprocess.run([sys.executable, os.path.join(RAIZ, "voces", "episodio.py"), slug], cwd=REPO, check=True)
    return montar(slug)


def montar(slug):
    subprocess.run([sys.executable, os.path.join(RAIZ, "piloto", "monta.py"), slug], cwd="/tmp", check=True)
    return f"/tmp/{slug}.mp4"


def estado_videos(tok, ids):
    _, _, c = youtube._peticion(f"{youtube.API}/videos?part=status,contentDetails&id={','.join(ids)}",
                                cabeceras={"Authorization": f"Bearer {tok}"})
    return {i["id"]: i for i in json.loads(c).get("items", [])}


def reprogramar(tok, vid, d):
    """Pone en YouTube la fecha de la agenda a un vídeo que aún no ha salido."""
    cuerpo = json.dumps({"id": vid, "status": {
        "privacyStatus": "private", "publishAt": en_utc(d), "selfDeclaredMadeForKids": False,
        "containsSyntheticMedia": True, "embeddable": True, "publicStatsViewable": True, "license": "youtube"}}).encode()
    youtube._peticion(f"{youtube.API}/videos?part=status", cuerpo,
                      {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}, metodo="PUT")


def inventario(tok, lista, agenda):
    """Imprime todo lo que hay en el canal y marca lo que la agenda no conoce (para detectar duplicados)."""
    _, _, c = youtube._peticion(f"{youtube.API}/playlistItems?part=snippet&maxResults=50&playlistId={lista}",
                                cabeceras={"Authorization": f"Bearer {tok}"})
    items = json.loads(c).get("items", [])
    ids = [x["snippet"]["resourceId"]["videoId"] for x in items]
    conocidos = {v for e in agenda["episodios"] for v in [e.get("video_id"), *e.get("anteriores", [])] if v}
    for v, d in (estado_videos(tok, ids) if ids else {}).items():
        s = d.get("status", {})
        t = next((x["snippet"]["title"] for x in items if x["snippet"]["resourceId"]["videoId"] == v), "?")
        print(f"inventario {v} {'agenda' if v in conocidos else 'FUERA-DE-AGENDA'} {s.get('privacyStatus')} {s.get('publishAt', '-')} {s.get('uploadStatus')} {t[:50]}")


def revisar(agenda, ahora):
    """Comprueba en cada canal que lo «programado» existe, no está rechazado y tiene su fecha. Devuelve los fallos."""
    fallos = 0
    for i, esperado in agenda["canales"].items():
        try:
            tok = acceso(i)
            if not tok:
                print(f"revisión {i}: falta el secreto del canal")
                continue
            handle, subidas = canal(tok)
            if handle.lower() != esperado.lower():
                raise RuntimeError(f"el permiso es del canal {handle}, no de {esperado}")
            previos = ya_subidos(tok, subidas)
            try: inventario(tok, subidas, agenda)
            except Exception as ex: print(f"::warning::inventario {i}: {ex}")
            mios = [e for e in agenda["episodios"] if e["idioma"] == i and e["estado"] == "programado"
                    and fecha(e["fecha"]) > ahora - dt.timedelta(days=7)]
            for e in mios:
                e["video_id"] = e.get("video_id") or previos.get(e["titulo"])
            estados = estado_videos(tok, [e["video_id"] for e in mios if e["video_id"]]) if mios else {}
            for e in mios:
                v = estados.get(e["video_id"])
                s = (v or {}).get("status")
                if s and fecha(e["fecha"]) > ahora and s.get("privacyStatus") == "private" \
                        and s.get("publishAt", "")[:16] != en_utc(fecha(e["fecha"]))[:16]:
                    reprogramar(tok, e["video_id"], fecha(e["fecha"]))
                    s = {**s, "publishAt": en_utc(fecha(e["fecha"]))}
                    print(f"revisión {i} {e['slug']}: fecha cambiada a {e['fecha']}")
                if not s:
                    mal = "no está en el canal"
                elif s.get("uploadStatus") in ("failed", "rejected", "deleted"):
                    mal = f"{s['uploadStatus']} {s.get('rejectionReason') or s.get('failureReason') or ''}"
                elif fecha(e["fecha"]) > ahora and not (s.get("privacyStatus") == "public" and fecha(e["fecha"]) <= dt.datetime.now(ZONA)) and not (
                        s.get("privacyStatus") == "private" and s.get("publishAt", "")[:16] == en_utc(fecha(e["fecha"]))[:16]):
                    mal = f"no está programado a su hora ({s.get('privacyStatus')}, {s.get('publishAt')})"
                else:
                    mal = ""
                if mal:
                    fallos += 1
                    print(f"::error::revisión {i} {e['slug']}: {mal}")
                else:
                    if motivo(v):
                        print(f"::warning::revisión {i} {e['slug']}: {motivo(v)}")
                    print(f"revisión {i} {e['slug']}: OK {e['fecha']} {s.get('uploadStatus')} https://youtube.com/shorts/{e['video_id']}")
            # Las versiones sustituidas no pueden quedar programadas: saldrían dos veces.
            actuales = {e.get("video_id") for e in agenda["episodios"]}  # nunca se retira un vídeo que sigue vigente
            viejos = [v for e in agenda["episodios"] if e["idioma"] == i for v in e.get("anteriores", []) if v not in actuales]
            for v, d in (estado_videos(tok, viejos) if viejos else {}).items():
                s = d.get("status", {})
                if s.get("privacyStatus") != "private" or s.get("publishAt"):
                    retirar(tok, v)
                    print(f"::warning::revisión {i}: retirada la versión anterior {v}")
                else:
                    print(f"revisión {i}: versión anterior {v} privada y sin programar")
            futuros = sorted(e["fecha"] for e in mios if fecha(e["fecha"]) > ahora)
            print(f"revisión {i} {handle}: {len(futuros)} programados, cubierto hasta {futuros[-1] if futuros else 'NADA'}")
        except Exception as ex:
            if youtube.sin_cupo(ex):
                print(f"::warning::revisión {i}: sin cupo de YouTube por hoy; se revisa en la siguiente pasada")
                continue
            fallos += 1
            print(f"::error::revisión {i}: {ex}")
    return fallos


def guardar(agenda):
    with open(AGENDA, "w", encoding="utf-8") as f:
        json.dump(agenda, f, ensure_ascii=False, indent=1)
        f.write("\n")


def main(simular):
    agenda = json.load(open(AGENDA, encoding="utf-8"))
    ahora = dt.datetime.now(ZONA)
    lista = pendientes(agenda, ahora)
    if simular:
        for e in lista:
            print(f"haría: {e['idioma']} {e['slug']} → {e['fecha']}")
        print(f"{len(lista)} pendientes en los próximos {ANTELACION} días")
        return 0
    canales, fallos = {}, 0
    for e in lista:
        i = e["idioma"]
        try:
            if i not in canales:
                tok = acceso(i)
                if not tok:
                    print(f"{i}: falta el secreto YOUTUBE_REFRESH_TOKEN_ROSENDO_{i.upper()}; se salta")
                    canales[i] = None
                else:
                    handle, subidas = canal(tok)
                    if handle.lower() != agenda["canales"][i].lower():
                        raise RuntimeError(f"el permiso es del canal {handle}, no de {agenda['canales'][i]}: no se sube nada")
                    canales[i] = (tok, ya_subidos(tok, subidas), subidas)
            if not canales[i]:
                continue
            tok, previos, subidas = canales[i]
            if e["estado"] == "rehacer":
                viejos = list(e.get("anteriores", []))
                if e.get("video_id") and e["video_id"] not in viejos:
                    viejos.append(e["video_id"])
                vid = otros_ids(tok, subidas, e["titulo"], viejos) or subir(tok, producir(e["slug"]), e)
                if vid in viejos:
                    raise RuntimeError("la versión nueva coincide con una anterior: no se retira nada")
                # Primero se guarda la versión nueva; solo después se retiran las anteriores (si la subida falla, no se toca nada).
                e.update(estado="programado", video_id=vid, anteriores=viejos, montaje=MONTAJE)
                guardar(agenda)
                for v in viejos:
                    retirar(tok, v)
            else:
                vid = previos.get(e["titulo"]) or subir(tok, producir(e["slug"]), e)
                e.update(estado="programado", video_id=vid, montaje=MONTAJE)
                guardar(agenda)
            print(f"{i} {e['slug']}: programado para {e['fecha']} (https://youtube.com/shorts/{vid})")
        except Exception as ex:  # un idioma o episodio con fallo no frena a los demás
            if youtube.sin_cupo(ex):   # cupo diario de todo el proyecto: no es una avería; la siguiente pasada retoma lo que falte
                print(f"::warning::{i} {e['slug']}: sin cupo de YouTube por hoy; se reintenta en la siguiente pasada")
                break
            if "uploadLimitExceeded" in str(ex):  # tope diario de subidas de YouTube: no se insiste, se reintenta en la siguiente pasada
                canales[i] = None
                queda = "se queda el vídeo anterior" if e["estado"] == "rehacer" else "el episodio sigue pendiente"
                print(f"::warning::{i} {e['slug']}: YouTube ha llegado al tope de subidas; {queda} y se reintenta en la siguiente pasada")
                continue
            fallos += 1
            canales.setdefault(i, None)
            print(f"::error::{i} {e['slug']}: {ex}")
    fallos += revisar(agenda, ahora)
    try:   # segundas versiones de lo que no despega, para Instagram, TikTok y Facebook
        import segundas
        for r in segundas.planifica(agenda, ahora):
            print(f"rehecho: {r['slug']} → {r['fecha']} ({', '.join(r['redes'])})")
    except Exception as ex:
        fallos += 1
        print(f"::error::rehechos: {ex}")
    guardar(agenda)
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main("--simular" in sys.argv))
