#!/usr/bin/env python3
"""Vídeo de Matías con el motor del Jambo (render/estudio, dibujo pulido): muñeco con boca sincronizada, gestos, decorado, música y subtítulos.
Uso: monta.py <slug>  (antes voz.py <slug>). Deja /tmp/<slug>.mp4"""
import json, os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(D)

# dos planos por frase (corte cada pocos segundos): (plano, cara, emoción, gesto). El primero y el último son iguales: bucle.
# cada corte: dos gestos (cambia a la mitad) para que no pare de gesticular (orden 02/01/2027)
INICIO = ("primerplano", "sorprendido", "sorpresa", ("der:alfrente", "der:alfrente"))
PLANOS = [INICIO, ("medio", "enfadado", "seco", ("der:aparta", "der:senala")),
          ("medio", "neutral", "normal", ("der:explica", "der:palma")), ("primerplano", "sorprendido", "sorpresa", ("der:alfrente", "der:arribita")),
          ("medio", "enfadado", "seco", ("der:alfrente", "izq:palma")), ("primerplano", "feliz", "normal", ("der:palma", "der:senala")),
          ("primerplano", "neutral", "normal", ("der:explica", "der:alfrente")), ("medio", "feliz", "normal", ("der:pecho", "der:palma")),
          ("medio", "enfadado", "seco", ("der:aparta", "izq:aparta")), ("primerplano", "sorprendido", "sorpresa", ("der:arriba", "izq:arriba")),
          ("medio", "neutral", "normal", ("der:palma", "izq:explica")), ("primerplano", "feliz", "normal", ("der:alfrente", "der:senala"))]
MUSICA = "sneaky_snitch.mp3"


def tramos(frases, palabras):
    """[(ini, fin, [palabras])] de cada frase dentro del audio entero (mismas palabras que el guion)."""
    salida, i = [], 0
    for f in frases:
        n = len(f.split())
        salida.append(palabras[i:i + n])
        i += n
    assert i == len(palabras) and all(salida), f"la voz no cuadra con el guion: {len(palabras)} palabras, {i} en el guion"
    total = []
    for k, t in enumerate(salida):
        ini = max(0.0, t[0]["a"] - 0.05) if k == 0 else (salida[k - 1][-1]["b"] + t[0]["a"]) / 2
        fin = t[-1]["b"] + 0.08 if k == len(salida) - 1 else (t[-1]["b"] + salida[k + 1][0]["a"]) / 2
        total.append((ini, fin, t))
    return total


def mitades(ini, fin, pal):
    """Parte una frase en dos cortes por la palabra central (si es larga)."""
    if len(pal) < 8:
        return [(ini, fin, pal)]
    m = len(pal) // 2
    corte = (pal[m - 1]["b"] + pal[m]["a"]) / 2
    return [(ini, corte, pal[:m]), (corte, fin, pal[m:])]


def spec(g, voz, carpeta):
    cortes = [(k, *c) for k, t in enumerate(tramos(g["frases"], voz["palabras"])) for c in mitades(*t)]
    gancho = lambda t0: [{"id": f"h{n}-{t0}", "text": x, "style": "hook", "anim": "pop", "start": t0, "y": 0.11 + 0.075 * n, "scale": 0.85, "inmediato": True}
                         for n, x in enumerate(g["gancho"])]
    escenas = []
    for n, (k, ini, fin, pal) in enumerate(cortes):
        ultima = n == len(cortes) - 1
        plano, cara, emo, gesto = INICIO if n == 0 or ultima else PLANOS[n % len(PLANOS)]
        mp3 = f"{carpeta}/f{n}.mp3"
        dur = round(fin - ini, 3)
        words = [{"w": p["w"], "s": round(p["a"] - ini, 3), "e": round(p["b"] - ini, 3)} for p in pal]
        cartel = (g.get("carteles") or [])[k:k + 1]
        textos = gancho(0.0) if k == 0 else []
        aviso = g.get("llamada") or {}
        llamada = {**aviso, "t0": 0.0} if k == 0 and aviso else None
        if ultima:   # vuelve la llamada y el rótulo: enlaza con el primer fotograma
            t0 = round(max(0.0, dur - 0.9), 2)
            textos, llamada = [{**x, "end": dur + 1} for x in gancho(t0)], ({**aviso, "t0": t0} if aviso else None)
        elif cartel and cartel[0]:
            textos.append({"id": f"c{n}", "text": cartel[0], "style": "hook", "anim": "pop", "start": 0.0, "y": 0.13, "scale": 0.8})
        e = {"id": f"s{n}", "duration": dur, "transition": "none", "shot": plano, "plano": plano, "emo": emo,
             "background": {"type": "set", "set": "cyber", "hour": 11, "night": False},
             "characters": [{"who": "matias", "x": 0.5, "mira": 0, "expr": cara, "gestos": [{"desde": 0, "que": gesto[0]}, {"desde": 0.5, "que": gesto[1]}]}], "texts": textos,
             "voice": {"text": " ".join(p["w"] for p in pal), "provider": "edge", "speaker": "matias", "url": mp3, "duration": dur, "words": words, "offset": 0.0, "tail": 0.0},
             "_corte": (ini, dur)}
        if llamada:
            e["llamada"] = llamada
            e["overlays"] = [{"type": "ring", "start": llamada["t0"], "sfx": "notificacion"}]
        escenas.append(e)
    return {"version": 1, "format": "9:16", "fps": 30, "dibujo": "pulido", "music": {"track": "kmacleod:" + MUSICA, "url": "/musica/" + MUSICA},
            "subtitles": {"enabled": True, "words": 3, "style": "amarillo", "emojis": False, "size": 0.058},
            "brand": {"watermark": False, "progress": False}, "sfx": {"enabled": True, "volume": 0.6}, "sinMarcaCasa": True, "scenes": escenas}


def main(slug):
    g = json.load(open(f"{D}/guiones/{slug}.json", encoding="utf-8"))
    voz = json.load(open(f"{D}/voces/{slug}.json", encoding="utf-8"))
    carpeta = f"/tmp/matias_{slug}"
    os.makedirs(carpeta, exist_ok=True)
    s = spec(g, voz, carpeta)
    for e in s["scenes"]:
        ini, dur = e.pop("_corte")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D}/voces/{slug}.mp3", "-ss", str(ini), "-t", str(dur), "-b:a", "192k", e["voice"]["url"]], check=True)
    json.dump(s, open(f"{carpeta}/spec.json", "w", encoding="utf-8"), ensure_ascii=False)
    subprocess.run(["node", f"{R}/render/estudio/scripts/render.mjs", f"{carpeta}/spec.json", f"/tmp/{slug}.mp4", "--calidad", "maxima", "--hoja"], check=True)


if __name__ == "__main__":
    main(sys.argv[1])
