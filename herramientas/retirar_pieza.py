#!/usr/bin/env python3
"""Retirar de las redes UNA pieza ya publicada (orden expresa del dueño). Solo se lanza a mano (workflow retirar_pieza.yml).

Uso: python3 herramientas/retirar_pieza.py 705 [--solo-comprobar]

Toma los identificadores de resultado.json de esa pieza y de ninguna otra. YouTube pasa a PRIVADO (reversible); Instagram
(reel e historia) y Facebook (reel e historia) no tienen «privado» y se borran; TikTok se quita vía Zernio si se llegó a mandar.
Deja apuntado en resultado.json["retirada"] qué se hizo y qué se comprobó, y aparta la carpeta a retirados/ para que ningún
proceso (recortes, rehechos, partes 2, espejos de TikTok, atrasos) la vuelva a usar.
"""
import glob
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))


def leer(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def carpeta_de(numero):
    for base in ("publicados", "retirados"):
        c = glob.glob(os.path.join(RAIZ, base, f"{int(numero):03d}_*"))
        if len(c) == 1:
            return c[0]
    raise SystemExit(f"No encuentro una única pieza publicada con el número {numero}")


NO_EXISTE = ("does not exist", "cannot be loaded", "nonexisting", '"error_subcode":33', "Object with ID")


def sin_objeto(sigue, detalle):
    """Solo se da por retirado si la red dice que el objeto no existe: un fallo de token o de red no vale como comprobación."""
    if sigue:
        return False, "SIGUE existiendo"
    if any(t in str(detalle) for t in NO_EXISTE):
        return True, "la red ya no lo devuelve"
    return False, "no se pudo comprobar"


def intentar(accion):
    try:
        return True, accion()
    except Exception as e:  # cada red se intenta aunque otra falle
        return False, str(e)[:300]


def permisos():
    """Nombres de los permisos de cada token (nunca el token), para saber por qué una red no deja borrar."""
    import facebook as FB
    res = {}
    for nombre in ("PAGE_TOKEN", "FACEBOOK_PAGE_TOKEN"):
        t = os.environ.get(nombre)
        if not t:
            continue

        def pedir():
            url = f"{FB.GRAPH}/debug_token?" + urllib.parse.urlencode({"input_token": t, "access_token": t})
            with urllib.request.urlopen(url, timeout=60) as r:
                return sorted(json.load(r)["data"].get("scopes", []))
        ok, det = intentar(pedir)
        res[nombre] = det if ok else "no se pudieron leer"
    return res


def instagram(media_id, borrar):
    cfg = leer(os.path.join(RAIZ, "equipo", "config_publico.json"))
    base = f"https://graph.facebook.com/{cfg.get('version', 'v27.0')}/{media_id}"
    import facebook as FB
    token = os.environ["PAGE_TOKEN"]

    def pedir(metodo, clave=None, **extra):
        clave = clave or token
        url = base + "?" + urllib.parse.urlencode(dict(extra, access_token=clave))
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method=metodo), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"Instagram HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:250]}".replace(clave, "***")) from None

    res = {"accion": "borrar", "id": media_id}
    res["antes_existia"] = intentar(lambda: pedir("GET", fields="id"))[0]
    if borrar:
        ok, det = intentar(lambda: pedir("DELETE"))
        if not ok and os.environ.get("FACEBOOK_PAGE_TOKEN"):   # segundo intento con el permiso de la página de Facebook
            ok, det2 = intentar(lambda: pedir("DELETE", FB._token()))
            det = det2 if ok else f"{det} | con el token de la página: {det2}"
        res.update(pedido_ok=ok, respuesta=det)
    sigue, det = intentar(lambda: pedir("GET", fields="id"))
    retirado, texto = sin_objeto(sigue, det)
    res.update(retirado=retirado, comprobacion=texto, detalle=str(det)[:250])
    return res


def facebook(objeto_id, borrar):
    import facebook as FB
    res = {"accion": "borrar", "id": objeto_id}
    res["antes_existia"] = intentar(lambda: FB.graph(objeto_id, fields="id"))[0]
    if borrar:
        ok, det = intentar(lambda: FB._peticion(f"{FB.GRAPH}/{objeto_id}?" + urllib.parse.urlencode({"access_token": FB._token()}), metodo="DELETE"))
        res.update(pedido_ok=ok, respuesta=det)
    sigue, det = intentar(lambda: FB.graph(objeto_id, fields="id"))
    retirado, texto = sin_objeto(sigue, det)
    res.update(retirado=retirado, comprobacion=texto, detalle=str(det)[:250])
    return res


def historia_facebook(post_id, borrar):
    """Las historias no se leen por su id: se buscan en la lista de historias de la página."""
    import facebook as FB

    def buscar():
        datos = FB.graph(f"{FB.PAGINA}/stories", limit=100).get("data", [])
        return next((d for d in datos if str(d.get("post_id")) == str(post_id)), None)

    ok, antes = intentar(buscar)
    res = {"accion": "borrar", "id": post_id, "antes": antes if ok else str(antes)}
    if borrar and ok and antes and antes.get("status") != "DELETED":
        for ident in filter(None, (antes.get("media_id"), f"{FB.PAGINA}_{post_id}", post_id)):
            hecho, det = intentar(lambda: FB._peticion(f"{FB.GRAPH}/{ident}?" + urllib.parse.urlencode({"access_token": FB._token()}), metodo="DELETE"))
            res.setdefault("intentos", []).append({"id": str(ident), "ok": hecho, "respuesta": det})
            if hecho:
                break
    ok, ahora = intentar(buscar)
    if not ok:
        res.update(retirado=False, comprobacion=f"no se pudo comprobar: {ahora}")
    elif ahora is None:
        res.update(retirado=True, comprobacion="no está en la lista de historias de la página")
    else:
        res.update(retirado=ahora.get("status") in ("DELETED", "ARCHIVED"), comprobacion=f"estado de la historia: {ahora.get('status')}")
    return res


def youtube(video_id, borrar):
    import youtube as YT
    cab = {"Authorization": f"Bearer {YT.token_acceso()}"}

    def estado():
        _, _, c = YT._peticion(f"{YT.API}/videos?part=status&id={video_id}", cabeceras=cab)
        items = json.loads(c).get("items", [])
        return items[0]["status"] if items else None

    res = {"accion": "poner en privado", "id": video_id}
    if borrar:
        def privar():
            actual = estado()
            if actual is None:
                return "ya no existe"
            nuevo = {k: actual[k] for k in ("license", "embeddable", "publicStatsViewable", "selfDeclaredMadeForKids", "containsSyntheticMedia") if k in actual}
            nuevo["privacyStatus"] = "private"
            YT._peticion(f"{YT.API}/videos?part=status", json.dumps({"id": video_id, "status": nuevo}).encode(),
                         dict(cab, **{"Content-Type": "application/json"}), "PUT")
            return "privado pedido"
        ok, det = intentar(privar)
        res.update(pedido_ok=ok, respuesta=det)
    ok, est = intentar(estado)
    for _ in range(6):   # YouTube tarda unos segundos en reflejar el cambio
        if not borrar or (ok and (est is None or est.get("privacyStatus") == "private")):
            break
        time.sleep(10)
        ok, est = intentar(estado)
    privado = ok and (est is None or est.get("privacyStatus") == "private")
    res.update(retirado=bool(privado), comprobacion=f"estado en YouTube: {(est or {}).get('privacyStatus', 'no existe') if ok else est}")
    return res


def tiktok(nombre, borrar):
    estado = leer(os.path.join(RAIZ, "equipo", "zernio", "estado.json"))
    envios = [c["enviados"][nombre] for c in estado.values() if isinstance(c, dict) and nombre in (c.get("enviados") or {})]
    if not envios:
        return {"accion": "nada", "retirado": True, "comprobacion": "no se había mandado a TikTok; la pieza apartada ya no se manda"}
    return {"accion": "a mano", "retirado": False, "comprobacion": "se mandó a TikTok por Zernio", "id": envios[0].get("zernio_id")}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1 or not args[0].isdigit():
        raise SystemExit("Uso: retirar_pieza.py NÚMERO [--solo-comprobar]")
    borrar = "--solo-comprobar" not in sys.argv
    carpeta = carpeta_de(args[0])
    nombre = os.path.basename(carpeta)
    ruta = os.path.join(carpeta, "resultado.json")
    res = leer(ruta)
    yt, fb = res.get("youtube") or {}, res.get("facebook") or {}
    redes = {}
    pendientes = [("instagram_reel", instagram, res.get("media_id")), ("instagram_historia", instagram, (res.get("historia") or {}).get("media_id")),
                  ("youtube", youtube, yt.get("video_id")), ("facebook_reel", facebook, fb.get("video_id")),
                  ("facebook_historia", historia_facebook, (fb.get("historia") or {}).get("id"))]
    for red, funcion, ident in pendientes:
        if ident:
            ok, det = intentar(lambda: funcion(ident, borrar))
            redes[red] = det if ok else {"id": ident, "retirado": False, "comprobacion": det}
    redes["tiktok"] = tiktok(nombre, borrar)
    if any(not d.get("retirado") for d in redes.values()):
        res["permisos_tokens"] = permisos()
    # una comprobación posterior no pisa el registro de la retirada
    res["retirada" if borrar else "comprobacion_posterior"] = {"cuando": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                                             "solo_comprobacion": not borrar, "redes": redes}
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    destino = os.path.join(RAIZ, "retirados", nombre)
    if os.path.abspath(carpeta) != destino:
        shutil.move(carpeta, destino)
    for red, d in redes.items():
        print(f"{red}: {'RETIRADO' if d.get('retirado') else 'NO retirado'} · {d.get('comprobacion')} · {d.get('respuesta', '')}")


if __name__ == "__main__":
    main()
