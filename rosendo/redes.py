#!/usr/bin/env python3
"""Programa en Buffer los episodios de Rosendo en español para Instagram, TikTok y Facebook, con su historia.

Misma hora que YouTube (rosendo/agenda.json) e historia 15 min después (norma del dueño: toda publicación nueva va a stories;
TikTok no admite historias desde Buffer). Los vídeos salen de la release «rosendo» (rosendo/medios.py).
También las segundas versiones («rehechos» de la agenda, ver rosendo/segundas.py), a las 09:30, 11:30 y 16:30,
y las fotos con frase (rosendo/fotos.py) a las 08:15 y 15:00.
No guarda estado: mira lo que ya hay en Buffer a esa hora, así que repetir la pasada nunca duplica.
Si una publicación falla, la repite 1 h después y, si vuelve a fallar, 2 h después.

  BUFFER_API_KEY_ROSENDO=… python3 rosendo/redes.py [--simular]
"""
import base64, datetime as dt, json, os, subprocess, sys, urllib.error, urllib.request
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fotos

RAIZ = os.path.dirname(os.path.abspath(__file__))
ZONA = ZoneInfo("Europe/Madrid")
MARCA = "filosofiaenloshuesos"
REDES = ("instagram", "tiktok", "facebook")
RELEASE = "rosendo"        # release de GitHub con los vídeos (matias/otras_redes.py la cambia)
MAX_EN_COLA = 10          # plan gratuito: 10 programadas por canal
DIAS = 4
REINTENTOS = (0, 60, 120)  # minutos
HISTORIA = 15
# Hasta esa hora Facebook ya tiene los reels programados desde la propia página: aquí no se repiten.
DESDE = {"facebook": dt.datetime(2026, 12, 23, 20, 0, tzinfo=ZONA)}
# Los canales están repartidos en dos cuentas de Buffer: una clave por cuenta.
CLAVES = ("BUFFER_API_KEY_ROSENDO", "BUFFER_API_KEY_ROSENDO_2")


CLAVE = {"valor": ""}   # la de la cuenta con la que se trabaja en cada momento


def pedir(url, cuerpo, cabeceras):
    r = urllib.request.Request(url, cuerpo, {"Authorization": "Bearer " + CLAVE["valor"],
                                             "User-Agent": "neogestlab-redes", **cabeceras}, method="POST")
    try:
        with urllib.request.urlopen(r, timeout=300) as s:
            return json.loads(s.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Buffer {e.code}: {e.read()[:300].decode(errors='replace')}") from None


def gql(consulta, **variables):
    r = pedir("https://api.buffer.com", json.dumps({"query": consulta, "variables": variables}).encode(),
              {"Content-Type": "application/json"})
    if r.get("errors"):
        raise RuntimeError("Buffer: " + "; ".join(e.get("message", "?") for e in r["errors"])[:300])
    return r["data"]


def es_nuestro(canal):
    """Solo los canales de Rosendo: nunca se toca otro canal conectado a Buffer."""
    n = (canal.get("name") or "").lower()
    n = "".join(c for c in n.replace("í", "i") if c.isalnum())
    return canal["service"] in REDES and n == MARCA


IDS = {}   # (canal, minuto UTC) -> id de Buffer, para poder apartar lo más lejano


def leer_cola(org, canales, ahora):
    """{canal: {minuto UTC: estado}} de lo programado, enviado o fallido desde ayer."""
    cola, cursor = {c: {} for c in canales}, None
    while True:
        d = gql("""query($i: PostsInput!, $a: String) { posts(first: 100, after: $a, input: $i) {
                   edges { node { id channelId dueAt status } } pageInfo { hasNextPage endCursor } } }""",
                a=cursor, i={"organizationId": org, "filter": {"channelIds": list(canales), "status": ["scheduled", "sending", "sent", "error"]},
                             "sort": [{"field": "dueAt", "direction": "desc"}]})["posts"]   # sin startDate: con ese filtro Buffer devuelve 0 (22/12/2026)
        for n in (e["node"] for e in d["edges"]):
            if n["dueAt"]:
                m = dt.datetime.fromisoformat(n["dueAt"].replace("Z", "+00:00")).replace(second=0, microsecond=0)
                if cola[n["channelId"]].get(m) in (None, "error"):   # si a esa hora hay algo bueno, manda lo bueno
                    cola[n["channelId"]][m] = n["status"]
                    IDS[(n["channelId"], m)] = n.get("id")
        ultimo = next((e["node"]["dueAt"] for e in reversed(d["edges"]) if e["node"]["dueAt"]), "")
        if not d["pageInfo"]["hasNextPage"] or ultimo < (ahora - dt.timedelta(days=1)).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"):
            return cola
        cursor = d["pageInfo"]["endCursor"]


def hueco(base, ocupado, ahora):
    """Hora a la que falta programar, o None si ya está hecho o se ha pasado el plazo."""
    for m in REINTENTOS:
        h = base + dt.timedelta(minutes=m)
        estado = ocupado.get(h.astimezone(dt.timezone.utc))
        if estado and estado != "error":
            return None
        if not estado and h > ahora + dt.timedelta(minutes=10):
            return h
    return None


def candidatos(agenda, ahora, hay):
    """Todo lo que toca publicar en los próximos días: vídeos nuevos, segundas versiones y fotos."""
    for e in agenda["episodios"] + agenda.get("rehechos", []) + agenda.get("fotos", []):
        base = dt.datetime.fromisoformat(e["fecha"]).replace(tzinfo=ZONA)
        if e["idioma"] == "es" and e["estado"] == "programado" and (e["slug"] in hay or "foto" in e) \
                and ahora - dt.timedelta(hours=3) < base < ahora + dt.timedelta(days=DIAS):
            yield e, base


def tipos(e, red, base):
    if (red in DESDE and base < DESDE[red]) or red not in e.get("redes", REDES):
        return ()
    return (("post" if "foto" in e else "reel", 0),) + ((("story", HISTORIA),) if red != "tiktok" else ())


def faltan(agenda, canales, cola, ahora, hay):
    f = []
    for e, base in candidatos(agenda, ahora, hay):
        for c, red in canales.items():
            for tipo, mas in tipos(e, red, base):
                h = hueco(base + dt.timedelta(minutes=mas), cola[c], ahora)
                if h:
                    f.append((e, c, tipo, h))
    return sorted(f, key=lambda x: x[3])


def libres(cola, c):
    return MAX_EN_COLA - sum(s in ("scheduled", "sending") for s in cola[c].values())


def apartar(agenda, canales, cola, ahora, hay):
    """[(canal, minuto UTC)] que conviene quitar de la cola llena para que quepa algo más próximo. Solo lo que esta misma tarea sabe volver a programar."""
    quitar, f = [], faltan(agenda, canales, cola, ahora, hay)
    for c, red in canales.items():
        rehacibles = {(base + dt.timedelta(minutes=mas)).astimezone(dt.timezone.utc) for e, base in candidatos(agenda, ahora, hay) for _, mas in tipos(e, red, base)}
        lejos = sorted((m for m, s in cola[c].items() if s == "scheduled" and m in rehacibles), reverse=True)
        for x in [x for x in f if x[1] == c][max(libres(cola, c), 0):]:
            if not lejos or lejos[0] <= x[3] + dt.timedelta(hours=1):
                break
            quitar.append((c, lejos.pop(0)))
    return quitar


def plan(agenda, canales, cola, ahora, hay):
    """[(episodio, canal, tipo, hora)] que faltan, lo más próximo primero y sin pasar del tope de cada canal."""
    quedan, salida = {c: libres(cola, c) for c in canales}, []
    for x in faltan(agenda, canales, cola, ahora, hay):
        if quedan[x[1]] > 0:
            quedan[x[1]] -= 1
            salida.append(x)
    return salida


def texto(e):
    t = e["titulo"] + ("" if e["titulo"][-1] in ".?!" else ".") + " " + e["descripcion"].replace(" #shorts", "")
    return t[:2100]


def entrada(e, canal, red, tipo, hora, activo):
    meta = {"instagram": {"type": tipo, "shouldShareToFeed": tipo != "story", "isAiGenerated": True},
            "facebook": {"type": tipo}, "tiktok": {"isAiGenerated": True}}[red]
    return {"channelId": canal, "text": "" if tipo == "story" else texto(e), "schedulingType": "automatic", "mode": "customScheduled",
            "dueAt": hora.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
            "assets": [{"image" if "foto" in e else "video": {"id": activo}}], "metadata": {red: meta}}


def subir(slug, org, foto=None, historia=False):
    ruta = f"/tmp/{slug}.jpg" if foto else f"/tmp/{slug}.mp4"
    if foto:
        fotos.dibuja(foto, historia, ruta)
    else:
        subprocess.run(["gh", "release", "download", RELEASE, "-p", f"{slug}.mp4", "-O", ruta, "--clobber"], check=True)
    datos, b64 = open(ruta, "rb").read(), lambda s: base64.b64encode(s.encode()).decode()
    return pedir("https://uploads.buffer.com/uploads", datos, {
        "Tus-Resumable": "1.0.0", "Content-Type": "application/offset+octet-stream", "Upload-Length": str(len(datos)),
        "Upload-Metadata": f"filename {b64(os.path.basename(ruta))},organizationId {b64(org)}"})["id"]


def main(simular):
    claves = [v for v in (os.environ.get(k, "").strip() for k in CLAVES) if v]
    if not claves:
        print("::warning::falta el secreto BUFFER_API_KEY_ROSENDO: no se programa nada en Instagram, TikTok ni Facebook de Rosendo")
        return 0
    agenda, ahora = json.load(open(os.path.join(RAIZ, "agenda.json"), encoding="utf-8")), dt.datetime.now(ZONA)
    try:
        agenda["fotos"] = fotos.entradas(agenda)
    except Exception as ex:   # sin fotos, los vídeos salen igual
        print(f"::warning::fotos: {ex}")
    hay = {n[:-4] for n in subprocess.run(["gh", "release", "view", RELEASE, "--json", "assets", "-q", ".assets[].name"],
                                          capture_output=True, text=True, check=True).stdout.split() if n.endswith(".mp4")}
    vistas, fallos = set(), 0
    for n, clave in enumerate(claves, 1):
        CLAVE["valor"] = clave
        try:
            fallos += cuenta(agenda, ahora, hay, simular, vistas)
        except Exception as ex:   # una cuenta con fallo no frena a la otra
            fallos += 1
            print(f"::error::cuenta {n} de Buffer: {ex}")
    for red in REDES:
        if red not in vistas:
            print(f"::warning::{red}: ninguna clave de Buffer da acceso al canal de Rosendo")
    return 1 if fallos else 0


def cuenta(agenda, ahora, hay, simular, vistas):
    """Programa lo que falta en los canales de Rosendo de una cuenta de Buffer. Devuelve los fallos."""
    canales, org_de = {}, {}
    for o in gql("query { account { organizations { id } } }")["account"]["organizations"]:
        for c in gql("query($i: ChannelsInput!) { channels(input: $i) { id name service } }", i={"organizationId": o["id"]})["channels"]:
            if es_nuestro(c) and c["service"] not in vistas:   # si una red está en las dos cuentas, solo se usa una
                canales[c["id"]], org_de[c["id"]] = c["service"], o["id"]
                vistas.add(c["service"])
    cola = {}
    for org in set(org_de.values()):
        cola.update(leer_cola(org, [c for c in canales if org_de[c] == org], ahora))
    for c, red in canales.items():   # resumen para revisar cada red de un vistazo
        n = {k: sorted(m for m, x in cola[c].items() if x == k) for k in ("sent", "scheduled", "error")}
        print(f"{red}: {len(n['sent'])} publicados, {len(n['scheduled'])} programados" + (f" hasta {n['scheduled'][-1].astimezone(ZONA):%d/%m %H:%M}" if n["scheduled"] else "")
              + (", con error: " + ", ".join(f"{m.astimezone(ZONA):%d/%m %H:%M}" for m in n["error"]) if n["error"] else ""))
    activos, fallos = {}, 0
    for c, m in apartar(agenda, canales, cola, ahora, hay):   # la cola gratuita es de 10: lo próximo va antes que lo lejano
        print(f"{'haría: apartar' if simular else 'apartado'}: {canales[c]} {m.astimezone(ZONA):%d/%m %H:%M} (se vuelve a programar más adelante)")
        if not simular:
            r = gql("mutation($i: DeletePostInput!) { deletePost(input: $i) { ... on DeletePostSuccess { id } ... on MutationError { message } } }", i={"id": IDS[(c, m)]})["deletePost"]
            if "id" not in r:
                print(f"::warning::{canales[c]}: no se pudo apartar ({r.get('message')})")
                continue
        del cola[c][m]
    for e, c, tipo, h in plan(agenda, canales, cola, ahora, hay):
        que = f"{canales[c]} {tipo} {e['slug']} {h:%d/%m %H:%M}"
        if simular:
            print("haría:", que)
            continue
        try:
            k = (e["slug"], org_de[c], e.get("foto") and tipo)   # la historia de una foto es otra imagen (vertical)
            activos[k] = activos.get(k) or subir(e["slug"], org_de[c], e.get("foto"), tipo == "story")
            r = gql("""mutation($i: CreatePostInput!) { createPost(input: $i) {
                       ... on PostActionSuccess { post { id } } ... on MutationError { message } } }""",
                    i=entrada(e, c, canales[c], tipo, h, activos[k]))["createPost"]
            if "post" not in r:
                raise RuntimeError(r.get("message"))
            print("programado:", que)
        except Exception as ex:   # un fallo no frena a los demás
            fallos += 1
            print(f"::error::{que}: {ex}")
    return fallos


if __name__ == "__main__":
    sys.exit(main("--simular" in sys.argv))
