"""Montaje vertical 1080x1920 de un guion de Matías a partir de su único dibujo.
Planos (entero, medio, cara) con movimiento, gancho en el segundo 0 y subtítulos palabra a palabra."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
LETRA = os.path.join(os.path.dirname(D), "rosendo", "piloto", "Playfair.ttf")
NEGRITAS = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf")
CIAN, BLANCO, ORO = (70, 225, 235), (255, 255, 255), (255, 210, 70)
# planos: (escala, centro x del dibujo, centro y del dibujo, dónde cae en pantalla)
PLANOS = [(1.55, 550, 420, 900), (1.0, 540, 960, 1000), (1.25, 540, 700, 880), (1.9, 540, 360, 800)]


def letra(t):
    return ImageFont.truetype(next((p for p in NEGRITAS if os.path.exists(p)), LETRA), t)


def fondo():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.clip(1 - np.hypot(x - W / 2, y - 760) / 1250, 0, 1)[..., None]
    base = np.array((4, 12, 30), np.float32) * (1 - r) + np.array((20, 55, 105), np.float32) * r
    return Image.fromarray(base.astype(np.uint8))


def texto(d, y, t, tam, color, ancho=1000):
    f = letra(tam)
    while d.textlength(t, font=f) > ancho and tam > 30:
        tam -= 4
        f = letra(tam)
    d.text((W / 2, y), t, font=f, fill=color, anchor="mm", stroke_width=max(4, tam // 14), stroke_fill=(0, 0, 0))


def grupos(palabras, n=3):
    g = []
    for p in palabras:
        if not g or len(g[-1]) >= n or g[-1][-1]["w"][-1] in ".?!:":
            g.append([])
        g[-1].append(p)
    return g


def cuadro(t, fondo_, fig, sombra, gancho, grs, dur):
    i = int(t / 2.6)
    esc, cx, cy, py = PLANOS[i % len(PLANOS)]
    u = (t % 2.6) / 2.6
    esc *= 1 + 0.06 * u + (0.10 * max(0, 1 - (t % 2.6) * 6))        # empuje al entrar en cada plano
    hablando = any(p["a"] <= t <= p["b"] for g in grs for p in g)
    ang = 1.1 * math.sin(t * 2.1) + (0.5 * math.sin(t * 13) if hablando else 0)
    bote = 7 * math.sin(t * 9) if hablando else 3 * math.sin(t * 2)
    img = fondo_.copy()
    d = ImageDraw.Draw(img)
    for k in range(26):                                              # partículas del fondo
        x = (k * 197 + 40 * math.sin(t + k)) % W
        y = (k * 311 - t * (30 + k % 5 * 14)) % H
        d.ellipse((x, y, x + 4 + k % 4 * 2, y + 4 + k % 4 * 2), fill=(45, 110, 160))
    rot = fig.rotate(ang, Image.BICUBIC, center=(540, 1900))
    m = (1 / esc, 0, cx - (W / 2) / esc, 0, 1 / esc, cy - (py + bote) / esc)
    capa = rot.transform((W, H), Image.AFFINE, m, Image.BICUBIC)
    img.paste((0, 0, 0), (0, 0), sombra.transform((W, H), Image.AFFINE, m, Image.BILINEAR).point(lambda a: a // 2))
    img.paste(capa, (0, 0), capa)
    d = ImageDraw.Draw(img)
    if t < 2.4:                                                      # gancho del segundo 0
        k = 1 + 0.25 * max(0, 1 - t * 5)
        texto(d, 250, gancho[0], int(112 * k), BLANCO)
        texto(d, 385, gancho[1], int(112 * k), ORO)
    else:
        texto(d, 170, "Matías · tu experto en IA", 44, CIAN)
    for g in grs:
        if g[0]["a"] <= t < g[-1]["b"] + 0.25:
            f = letra(80)
            while sum(d.textlength(p["w"].upper() + " ", font=f) for p in g) > 1020:
                f = letra(f.size - 4)
            x = (W - sum(d.textlength(p["w"].upper() + " ", font=f) for p in g)) / 2
            for p in g:
                s = p["w"].upper() + " "
                d.text((x, 1500), s, font=f, fill=ORO if p["a"] <= t <= p["b"] + 0.05 else BLANCO,
                       stroke_width=7, stroke_fill=(0, 0, 0))
                x += d.textlength(s, font=f)
            break
    d.rectangle((0, H - 14, W * t / dur, H), fill=CIAN)
    return img


def monta(slug, salida=None, voz=None):
    g = json.load(open(f"{D}/guiones/{slug}.json", encoding="utf-8"))
    v = voz or json.load(open(f"{D}/voces/{slug}.json", encoding="utf-8"))
    mp3 = f"{D}/voces/{slug}.mp3"
    salida = salida or f"/tmp/{slug}.mp4"
    dur = v["segundos"] + 0.8
    fig = Image.open(f"{D}/personaje/matias_recortado.png").convert("RGBA")
    sombra = fig.getchannel("A").filter(ImageFilter.GaussianBlur(28))
    f_, grs = fondo(), grupos(v["palabras"])
    audio = ["-i", mp3] if os.path.exists(mp3) else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    golpe = ["-f", "lavfi", "-i", "sine=f=70:d=0.45"]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", *audio, *golpe, "-filter_complex",
                          "[2:a]afade=t=out:st=0.05:d=0.4,volume=1.6[g];[1:a][g]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9,apad[a]",
                          "-map", "0:v", "-map", "[a]", "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", salida], stdin=subprocess.PIPE)
    for n in range(int(dur * FPS)):
        p.stdin.write(cuadro(n / FPS, f_, fig, sombra, g["gancho"], grs, dur).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg falló")
    return salida


if __name__ == "__main__":
    monta(sys.argv[1])
