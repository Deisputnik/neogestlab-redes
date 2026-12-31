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


def instagram(media_id, borrar):
    cfg = leer(os.path.join(RAIZ, "equipo", "config_publico.json"))
    base = f"https://graph.facebook.com/{cfg.get('version', 'v27.0')}/{media_id}"
    token = os.environ["PAGE_TOKEN"]

    def pedir(metodo, **extra):
        url = base + "?" + urllib.parse.urlencode(dict(extra, access_token=token))
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method=metodo), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"Instagram HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:250]}".replace(token, "***")) from None

    res = {"accion": "borrar", "id": media_id}
    res["antes_existia"] = intentar(lambda: pedir("GET", fields="id"))[0]
    if borrar:
        ok, det = intentar(lambda: pedir("DELETE"))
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
                  ("facebook_historia", facebook, (fb.get("historia") or {}).get("id"))]
    for red, funcion, ident in pendientes:
        if ident:
            ok, det = intentar(lambda: funcion(ident, borrar))
            redes[red] = det if ok else {"id": ident, "retirado": False, "comprobacion": det}
    redes["tiktok"] = tiktok(nombre, borrar)
    res["retirada"] = {"cuando": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "solo_comprobacion": not borrar, "redes": redes}
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    destino = os.path.join(RAIZ, "retirados", nombre)
    if os.path.abspath(carpeta) != destino:
        shutil.move(carpeta, destino)
    for red, d in redes.items():
        print(f"{red}: {'RETIRADO' if d.get('retirado') else 'NO retirado'} · {d.get('comprobacion')} · {d.get('respuesta', '')}")


if __name__ == "__main__":
    main()
