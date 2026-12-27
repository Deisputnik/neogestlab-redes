#!/usr/bin/env python3
"""Orden del dueño (27/12/2026): todo lo publicado lleva la etiqueta de contenido creado con IA.
Repasa lo ya subido a Instagram y Facebook, intenta ponerla por API y deja en
equipo/control/sin_etiqueta_ia.json lo que haya que marcar a mano."""
import json
import os
import sys
import urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import facebook  # noqa: E402

SALIDA = os.path.join(AQUI, "..", "equipo", "control", "sin_etiqueta_ia.json")
IG = "17841400403112257"


def todo(ruta, **params):
    r = facebook.graph(ruta, limit=50, **params)
    while r:
        yield from r.get("data", [])
        sig = (r.get("paging") or {}).get("next")
        r = facebook._peticion(sig) if sig else None


def instagram():
    faltan = [m for m in todo(f"{IG}/media", fields="id,permalink,timestamp,is_ai_generated") if not m.get("is_ai_generated")]
    puestas = 0
    for m in list(faltan):
        try:
            facebook.graph(m["id"], "POST", is_ai_generated="true", comment_enabled="true")
            if not facebook.graph(m["id"], fields="is_ai_generated").get("is_ai_generated"):
                break   # la API responde bien pero no la aplica: no tiene sentido seguir
            faltan.remove(m)
            puestas += 1
        except Exception as e:
            print("Instagram no deja etiquetar lo ya publicado:", facebook._limpio(e)[-200:])
            break
    return puestas, [{"enlace": m.get("permalink"), "fecha": m.get("timestamp")} for m in faltan]


def facebook_videos():
    aceptados, fallos = 0, []
    for v in todo(f"{facebook.PAGINA}/videos", fields="id,permalink_url,created_time"):
        try:
            facebook.graph(v["id"], "POST", video_labels=json.dumps(["LABELED_AI_GENERATED"]))
            aceptados += 1
        except Exception as e:
            fallos.append({"enlace": "https://www.facebook.com" + v.get("permalink_url", ""), "error": facebook._limpio(e)[-160:]})
    return aceptados, fallos


def main():
    informe = {}
    for red, f in (("instagram", instagram), ("facebook", facebook_videos)):
        try:
            puestas, faltan = f()
            informe[red] = {"etiquetadas": puestas, "a_mano": len(faltan), "lista": faltan}
        except Exception as e:
            informe[red] = {"error": facebook._limpio(e)[-200:]}
        print(red, {k: v for k, v in informe[red].items() if k != "lista"})
    with open(SALIDA, "w", encoding="utf-8") as fich:
        json.dump(informe, fich, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
