#!/usr/bin/env python3
"""Refresca datos/sin_vistas.json (episodios de El Jambo con 0 vistas en TikTok tras 3 días) con las métricas que lee panel_redes.py.

Orden del dueño 19/12/2026: esos van los PRIMEROS en los rehechos. El fichero se había hecho a mano ese día y nadie lo refrescaba (29/12/2026).
Lo lanza panel_redes.yml cada 6 h. No publica nada. Uso: python3 herramientas/sin_vistas.py posts.json"""
import datetime as dt
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "datos", "sin_vistas.json")
MIN_DIAS = 3


def piezas(posts, ahora):
    out = {}
    for p in posts:
        slug = str(p.get("pieza") or "")
        if p.get("marca") != "neogest" or p.get("red") != "tiktok" or p.get("excluido") or not re.match(r"\d{3}_jambo_", slug):
            continue
        try:
            publicado = dt.datetime.fromisoformat(str(p.get("publicado")).replace("Z", "+00:00"))
        except ValueError:
            continue
        if publicado.tzinfo is None:
            publicado = publicado.replace(tzinfo=dt.timezone.utc)
        if (ahora - publicado).days < MIN_DIAS or p.get("vistas") is None:
            continue
        # si el mismo episodio se subió dos veces a TikTok y una copia sí se vio, no está sin vistas
        if slug not in out or p["vistas"] > out[slug]["vistas"]:
            out[slug] = {"slug": slug, "red": "tiktok", "vistas": p["vistas"], "publicado": publicado.date().isoformat()}
    return sorted((x for x in out.values() if x["vistas"] == 0), key=lambda x: (x["publicado"], x["slug"]), reverse=True)


def main(ruta):
    with open(ruta, encoding="utf-8") as f:
        posts = json.load(f)
    if not any(p.get("red") == "tiktok" and p.get("marca") == "neogest" and p.get("vistas") is not None for p in posts):
        print("::warning::sin_vistas: no ha llegado ninguna cifra de TikTok; se conserva el fichero anterior")
        return 0
    ahora = dt.datetime.now(dt.timezone.utc)
    lista = piezas(posts, ahora)
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump({"generado": ahora.date().isoformat(), "fuente": "Zernio analytics (TikTok @neogestlab), vistas = 0 tras más de 3 días",
                   "min_dias": MIN_DIAS, "piezas": lista}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"sin_vistas: {len(lista)} episodios sin vistas")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
