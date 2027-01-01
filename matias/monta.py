#!/usr/bin/env python3
"""Vídeo de Matías con el motor del Jambo (render/estudio, dibujo pulido): muñeco con boca sincronizada, gestos, decorado, música y subtítulos.
Uso: monta.py <slug>  (antes voz.py <slug>). Deja /tmp/<slug>.mp4"""
import json, os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(D)

# por frase: plano y expresión; la primera es el segundo uno (primer plano + rótulo dirigido al espectador)
# la última repite plano y cara de la primera: el bucle no se nota
PLANOS = ["primerplano", "medio", "primerplano", "medio", "primerplano", "medio", "primerplano"]
CARAS = ["sorprendido", "neutral", "enfadado", "neutral", "feliz", "neutral", "sorprendido"]
EMOS = ["sorpresa", "normal", "seco", "normal", "normal", "normal", "sorpresa"]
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


def spec(g, voz, carpeta):
    escenas = []
    for k, (ini, fin, pal) in enumerate(tramos(g["frases"], voz["palabras"])):
        i = min(k, len(PLANOS) - 1)
        mp3 = f"{carpeta}/f{k}.mp3"
        dur = round(fin - ini, 3)
        words = [{"w": p["w"], "s": round(p["a"] - ini, 3), "e": round(p["b"] - ini, 3)} for p in pal]
        textos = [{"id": f"h{n}", "text": t, "style": "hook", "anim": "pop", "start": 0.0, "y": 0.11 + 0.075 * n, "scale": 0.85, "inmediato": True}
                  for n, t in enumerate(g["gancho"])] if k == 0 else []
        cartel = (g.get("carteles") or [])[k:k + 1]
        if cartel and cartel[0]:
            textos.append({"id": f"c{k}", "text": cartel[0], "style": "hook", "anim": "pop", "start": 0.0, "y": 0.13, "scale": 0.8})
        escenas.append({"id": f"s{k}", "duration": dur, "transition": "none", "shot": PLANOS[i], "plano": PLANOS[i], "emo": EMOS[i],
                        "background": {"type": "set", "set": "cyber", "hour": 11, "night": False},
                        "characters": [{"who": "matias", "x": 0.5, "expr": CARAS[i]}], "texts": textos,
                        "voice": {"text": g["frases"][k], "provider": "edge", "speaker": "matias", "url": mp3, "duration": dur, "words": words, "offset": 0.0, "tail": 0.0}})
        escenas[-1]["_corte"] = (ini, dur)
    return {"version": 1, "format": "9:16", "fps": 30, "dibujo": "pulido", "music": {"track": "kmacleod:" + MUSICA, "url": "/musica/" + MUSICA},
            "subtitles": {"enabled": True, "words": 3, "style": "amarillo", "emojis": False, "size": 0.058},
            "brand": {"watermark": False, "progress": True}, "sfx": {"enabled": True, "volume": 0.5}, "sinMarcaCasa": True, "scenes": escenas}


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
    subprocess.run(["node", f"{R}/render/estudio/scripts/render.mjs", f"{carpeta}/spec.json", f"/tmp/{slug}.mp4", "--hoja"], check=True)


if __name__ == "__main__":
    main(sys.argv[1])
