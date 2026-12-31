#!/usr/bin/env python3
"""Lista de capítulos de El Jambo a REHACER ENTEROS (orden del dueño 31/12/2026: «los rehechos que no funcionen»).
Criterio: nota del Entrenador (log2 visitas / mediana de los vecinos en el tiempo del mismo canal) media de sus redes ≤ -0,5
(≈ 30 % por debajo de lo normal), medida en 2 redes o más. Nunca la pieza 705, recortes, «¿Sabías que?» ni lo ya rehecho.
Escribe equipo/control/rehacer_lista.json (solo la lista: los guiones los escribe el guionista y pasan la espera de revisión)."""
import datetime as dt
import json
import os
import re
import statistics

import entrenador as E

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UMBRAL, REDES_MIN = -0.5, 2


def lista(piezas, ahora):
    posts = [{"slug": p["slug"], "canal": red, "red": red, "vistas": m.get("vistas"), "publicado": p.get("publicado")}
             for p in piezas for red, m in (p.get("metricas") or {}).items()]
    notas = {}
    for p in E.puntuar(posts, ahora):
        if p["nota"] is not None:
            notas.setdefault(p["slug"], []).append(p["nota"])
    out = []
    for slug, n in notas.items():
        if not re.match(r"\d+_jambo_", slug) or slug.startswith("705_") or len(n) < REDES_MIN:
            continue
        post = E.ap.leer_json(os.path.join(RAIZ, "publicados", slug, "post.json"), {}) or {}
        if post.get("rehecho") or os.path.exists(os.path.join(RAIZ, "publicados", "rec" + slug.split("_")[0] + "_rn_" + slug.split("_jambo_")[1])):
            continue
        media = statistics.mean(n)
        if media <= UMBRAL:
            out.append({"slug": slug, "veces_lo_normal": round(2 ** media, 2), "redes": len(n)})
    return sorted(out, key=lambda x: x["veces_lo_normal"])


def main():
    with open(os.path.join(RAIZ, "datos", "aprendizaje.json"), encoding="utf-8") as f:
        d = json.load(f)
    r = lista(d["piezas"], dt.datetime.now(dt.timezone.utc))
    with open(os.path.join(RAIZ, "equipo", "control", "rehacer_lista.json"), "w", encoding="utf-8") as f:
        json.dump({"_nota": __doc__, "metricas_de": d.get("generado"), "capitulos": r}, f, ensure_ascii=False, indent=1)
    for x in r:
        print(x)
    print(len(r), "capítulos")


if __name__ == "__main__":
    main()
