#!/usr/bin/env python3
"""Monta un capítulo de Matías con la biblioteca de movimientos (personaje/movimientos/*.mp4), solo ffmpeg.
Los movimientos se generaron una vez (Google Flow) y son plantilla: ningún capítulo vuelve a usar Flow.
Uso: monta_clips.py <slug> [salida.mp4]  (antes voz.py <slug>)."""
import glob, json, os, subprocess, sys

from monta import mitades, tramos

D = os.path.dirname(os.path.abspath(__file__))
MOV = f"{D}/personaje/movimientos"
MUSICA = f"{D}/../render/estudio/public/musica/sneaky_snitch.mp3"
CREDITO = "Música: «Sneaky Snitch», Kevin MacLeod (incompetech.com), CC BY 4.0"
W, H, FPS = 1080, 1920, 30
# (movimiento preferido, segundo de inicio, zoom, altura del centro del recorte 0..1). El primero cierra el bucle.
INICIO = ("sorpresa", 4.3, 1.5, 0.26)
PLANOS = [INICIO, ("stop", 2.8, 1.0, 0.5), ("explica", 3.4, 1.25, 0.34), ("sorpresa", 1.8, 1.0, 0.5),
          ("senala", 2.6, 1.5, 0.26), ("base", 1.0, 1.0, 0.5), ("explica", 0.3, 1.5, 0.26), ("base", 4.0, 1.25, 0.34),
          ("stop", 0.3, 1.5, 0.26), ("senala", 4.5, 1.0, 0.5)]


def clip(nombre):
    """Ruta del movimiento; si aún no existe, cae en el movimiento base."""
    for p in (f"{MOV}/{nombre}.mp4", f"{MOV}/base.mp4"):
        if os.path.exists(p):
            return p
    hay = sorted(glob.glob(f"{MOV}/*.mp4"))
    if not hay:
        raise SystemExit("no hay movimientos en matias/personaje/movimientos")
    return hay[0]


def hora(t):
    return f"{int(t // 3600)}:{int(t // 60 % 60):02d}:{t % 60:05.2f}"


def rotulos(g, cortes, total):
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: sub,Montserrat ExtraBold,84,&H0000E6FF,&H00000000,&H64000000,-1,1,7,3,2,80,80,430
Style: gancho,Montserrat Black,104,&H00FFFFFF,&H00261207,&H00000000,-1,1,9,4,8,60,60,70
Style: cartel,Montserrat ExtraBold,68,&H00FFFFFF,&H00B8C812,&H00000000,-1,3,16,0,8,60,60,90
Style: llamada,Montserrat ExtraBold,60,&H00FFFFFF,&H001F1F1F,&H00000000,-1,3,26,0,8,60,60,1060

[Events]
Format: Layer, Start, End, Style, Text
"""
    ev = []

    def pon(a, b, estilo, texto, capa=0):
        ev.append(f"Dialogue: {capa},{hora(a)},{hora(min(b, total))},{estilo},{texto}")

    pop = "{\\fscx70\\fscy70\\t(0,120,\\fscx100\\fscy100)}"
    gancho = "\\N".join(g["gancho"])
    fin_gancho = next((ini for k, ini, _, _ in cortes if k > 0), 3.0)
    pon(0, fin_gancho, "gancho", gancho)
    pon(total - 0.9, total, "gancho", pop + gancho)
    aviso = g.get("llamada")
    if aviso:
        texto = f"{aviso['titulo']}\\N{aviso['quien']}"
        pon(0.0, fin_gancho, "llamada", texto, 1)
        pon(total - 0.9, total, "llamada", texto, 1)
    for k, ini, fin, pal in cortes:
        cartel = (g.get("carteles") or [])[k:k + 1]
        if cartel and cartel[0]:
            pon(ini, fin, "cartel", pop + cartel[0], 2)
        for i in range(0, len(pal), 3):
            trozo = pal[i:i + 3]
            sig = pal[i + 3]["a"] if i + 3 < len(pal) else fin
            pon(trozo[0]["a"], min(sig, fin), "sub", " ".join(p["w"] for p in trozo).upper(), 3)
    return cab + "\n".join(ev) + "\n"


def monta(g, palabras, voz, salida, carpeta, musica=True):
    os.makedirs(carpeta, exist_ok=True)
    cortes = [(k, *c) for k, t in enumerate(tramos(g["frases"], palabras)) for c in mitades(*t)]
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voz]))
    # los cortes cubren el audio entero, sin huecos
    bordes = [0.0] + [c[1] for c in cortes[1:]] + [total]
    trozos = []
    for n in range(len(cortes)):
        mov, desde, zoom, cy = INICIO if n in (0, len(cortes) - 1) else PLANOS[n % len(PLANOS)]
        dur = round(bordes[n + 1] * FPS) / FPS - round(bordes[n] * FPS) / FPS
        cw, ch = int(720 / zoom) // 2 * 2, int(1280 / zoom) // 2 * 2
        x, y = (720 - cw) // 2, max(0, min(1280 - ch, int(1280 * cy - ch / 2)))
        f = f"{carpeta}/c{n:02d}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-ss", str(desde), "-i", clip(mov), "-an", "-frames:v", str(round(dur * FPS)),
                        "-vf", f"fps={FPS},crop={cw}:{ch}:{x}:{y},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5,setsar=1",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", f], check=True)
        trozos.append(f)
    open(f"{carpeta}/lista.txt", "w").write("".join(f"file '{t}'\n" for t in trozos))
    open(f"{carpeta}/r.ass", "w", encoding="utf-8").write(rotulos(g, cortes, total))
    entradas = ["-f", "concat", "-safe", "0", "-i", f"{carpeta}/lista.txt", "-i", voz]
    audio = "[1:a]loudnorm=I=-14:TP=-1.5[a]"
    if musica:
        entradas += ["-stream_loop", "-1", "-i", MUSICA]
        audio = "[1:a]asplit[v1][v2];[2:a]volume=0.22[m];[m][v1]sidechaincompress=threshold=0.05:ratio=4:release=350[md];[v2][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", f"[0:v]ass={carpeta}/r.ass[v];{audio}", "-map", "[v]", "-map", "[a]",
                    "-t", str(total), "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", salida], check=True)


def main(slug, salida=None):
    g = json.load(open(f"{D}/guiones/{slug}.json", encoding="utf-8"))
    voz = json.load(open(f"{D}/voces/{slug}.json", encoding="utf-8"))
    monta(g, voz["palabras"], f"{D}/voces/{slug}.mp3", salida or f"/tmp/{slug}.mp4", f"/tmp/matias_{slug}")


if __name__ == "__main__":
    main(*sys.argv[1:])
