"""Monta el episodio: poses + voz + subtítulos. python3 monta.py <slug> [prueba t1 t2 ...]"""
import json, sys, subprocess, difflib, unicodedata, math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
R = os.path.dirname(os.path.abspath(__file__)) + "/.."; SLUG = sys.argv[1]; del sys.argv[1]
G = json.load(open(f"{R}/guiones/{SLUG}.json", encoding="utf-8")); V = json.load(open(f"{R}/voces/episodios/{SLUG}.json", encoding="utf-8"))
AUDIO = f"{R}/voces/episodios/{SLUG}.mp3"; DUR = V["segundos"] + 1.6; N = int(DUR*FPS)
# ---------- tiempos de cada palabra del guion ----------
norm = lambda w: "".join(c for c in unicodedata.normalize("NFD", w.lower()) if c.isalnum())
sw = [(i, w) for i, f in enumerate(G["frases"]) for w in f.split()]
a = [norm(w) for _, w in sw]; b = [norm(p["w"]) for p in V["palabras"]]
t = [None]*len(sw)
for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
    for k in range(blk.size): t[blk.a+k] = (V["palabras"][blk.b+k]["a"], V["palabras"][blk.b+k]["b"])
i = 0
while i < len(t):
    if t[i] is None:
        j = i
        while j < len(t) and t[j] is None: j += 1
        ini = t[i-1][1] if i else 0.0; fin = t[j][0] if j < len(t) else V["segundos"]; p = (fin-ini)/(j-i)
        for k in range(i, j): t[k] = (ini+p*(k-i), ini+p*(k-i+1))
        i = j
    i += 1
words = [{"f": f, "w": w, "a": t[k][0], "b": t[k][1]} for k, (f, w) in enumerate(sw)]
fr = [(min(x["a"] for x in words if x["f"] == i), max(x["b"] for x in words if x["f"] == i)) for i in range(len(G["frases"]))]
# ---------- imágenes ----------
def carga(cam):
    base = cv2.imread(f"{R}/poses/{cam}_base.jpg"); h, w = base.shape[:2]
    x0, x1, y0, y1 = json.load(open(f"{R}/poses/{cam}.json"))
    out = {}
    for n in sorted(os.listdir(R+"/poses")):
        if n.startswith(cam+"_") and n.endswith(".jpg") and not n.endswith("base.jpg"):
            c = cv2.imread(R+"/poses/"+n); ch, cw = c.shape[:2]
            x = int(x0*w); y = max(h - int(y0*h) - ch, 0); cw = min(cw, w-x); ch = min(ch, h-y); c = c[:ch, :cw]
            m = np.ones((ch, cw), np.float32); F = 18
            ramp = np.linspace(0, 1, F, dtype=np.float32)
            if x > 0: m[:, :F] *= ramp
            if x+cw < w-1: m[:, -F:] *= ramp[::-1]
            if y > 0: m[:F] *= ramp[:, None]
            if y+ch < h-1: m[-F:] *= ramp[::-1][:, None]
            full = base.copy(); reg = full[y:y+ch, x:x+cw]
            reg[:] = (reg*(1-m[..., None]) + c*m[..., None] + 0.5).astype(np.uint8)
            out[n[len(cam)+1:-4]] = cv2.resize(full, (W, H), interpolation=cv2.INTER_LANCZOS4)
    return out
IMG = {c: carga(c) for c in ("medio", "primer_plano")}
# ---------- boca según el volumen ----------
pcm = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", AUDIO, "-f", "s16le", "-ar", "24000", "-ac", "1", "-"], capture_output=True, check=True).stdout, np.int16).astype(np.float32)
hop = 24000//FPS
rms = np.array([np.sqrt(np.mean(pcm[i*hop:(i+1)*hop+400]**2)) if i*hop < len(pcm) else 0 for i in range(N)])
ref = np.percentile(rms[rms > 200], 90)
boca = [0 if r < ref*0.12 else 1 if r < ref*0.40 else 2 if r < ref*0.75 else 3 for r in rms]
for i in range(1, N-1):
    if boca[i-1] == boca[i+1] != boca[i]: boca[i] = boca[i-1]
PLANOS = (["primer_plano", "medio", "primer_plano", "medio", "medio", "primer_plano", "medio"]*3)[:len(fr)]
cortes = [0.0] + [max(fr[i][0]-0.12, 0) for i in range(1, len(fr))] + [DUR]
# ---------- textos ----------
def font(s, w=800):
    f = ImageFont.truetype(R+"/piloto/Playfair.ttf", s); f.set_variation_by_axes([w]); return f
ORO, CREMA = (226,176,92), (250,244,230)
def capa(lineas, y, size, colores=None, caja=False):
    """lineas: lista de listas de (palabra, color). Devuelve (rgb BGR premultiplicado, inv alfa, y0, y1)."""
    im = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(im); f = font(size); yy = y
    for lin in lineas:
        esp = d.textlength(" ", font=f); ancho = sum(d.textlength(p, font=f) for p, _ in lin) + esp*(len(lin)-1); x = (W-ancho)/2
        if caja: d.rounded_rectangle((x-28, yy-8, x+ancho+28, yy+size*1.38), 22, fill=(12,9,9,205))
        for p, col in lin:
            d.text((x, yy), p, font=f, fill=col+(255,), stroke_width=0 if caja else max(5, size//11), stroke_fill=(14,8,6,255)); x += d.textlength(p, font=f)+esp
        yy += int(size*1.4)
    arr = np.array(im); al = arr[..., 3]
    ys = np.where(al.any(axis=1))[0]; y0, y1 = ys[0], ys[-1]+1
    aa = al[y0:y1].astype(np.uint16)[..., None]
    pre = ((arr[y0:y1, :, 2::-1].astype(np.uint16)*aa)//255).astype(np.uint8)
    inv = np.repeat((255-aa).astype(np.uint8), 3, axis=2)
    return pre, inv, y0, y1
def pega(img, c):
    pre, inv, y0, y1 = c; img[y0:y1] = cv2.add(cv2.multiply(img[y0:y1], inv, scale=1/255), pre)
def grupos():
    g, cur = [], []
    for k, x in enumerate(words):
        cur.append(k)
        nxt = words[k+1] if k+1 < len(words) else None
        largo = sum(len(words[j]["w"]) for j in cur)
        if nxt is None or nxt["f"] != x["f"] or x["w"][-1] in ".?!:," or len(cur) >= 4 or largo + len(nxt["w"]) > 17 or nxt["a"]-x["b"] > 0.35:
            g.append(cur); cur = []
    return g
GR = grupos(); cache = {}
def subt(gi, activa, sy=1400):
    if (gi, activa, sy) not in cache:
        lin = [[(words[k]["w"], ORO if k == activa else CREMA) for k in GR[gi]]]
        size = 82
        while ImageDraw.Draw(Image.new("L", (1,1))).textlength(" ".join(w for w, _ in lin[0]), font=font(size)) > 960: size -= 3
        cache[(gi, activa, sy)] = capa(lin, sy, size)
    return cache[(gi, activa, sy)]
def linea(t):  # *palabras* entre asteriscos van en oro
    out, oro = [], False
    for p in t.split():
        if p.startswith("*"): oro = True
        out.append((p.strip("*"), ORO if oro else CREMA))
        if p.endswith("*"): oro = False
    return out
GANCHO = capa([linea(t) for t in G["gancho"]], 105, 88)
FUENTES = {int(i): capa([[(t, CREMA)]], 170, 40, caja=True) for i, t in G.get("rotulos", {}).items()}
F = G.get("fin", ["Filosofía", "en los huesos"])
FIN = capa([[(F[0], CREMA)], [(F[1], ORO)]], 140, 104)
CARA = {"medio": (540, 700), "primer_plano": (540, 800)}
def cuadro(n):
    s = n/FPS
    k = max(i for i in range(len(PLANOS)) if cortes[i] <= s); cam = PLANOS[k]
    bloque = int((s - cortes[k])/2.1) + k
    nh = 3 if cam == "medio" else 2
    h = 0 if k == 0 and s < 2.1 else bloque % nh
    img = IMG[cam][f"{h}{boca[n]}"]
    p = (s - cortes[k])/(cortes[k+1]-cortes[k]); z = 1.0 + 0.055*p
    if k == 0: z = 1.0 + 0.10*max(0, 1-s/0.35) + 0.05*p
    cx, cy = CARA[cam]
    M = np.float32([[z, 0, cx*(1-z)], [0, z, cy*(1-z)]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if s < fr[0][1]: pega(out, GANCHO)
    for i, c in FUENTES.items():
        if fr[i][0] <= s <= fr[i][1]+0.3: pega(out, c)
    if s > V["segundos"]-0.1: pega(out, FIN)
    for gi, g in enumerate(GR):
        ini = words[g[0]]["a"]-0.05; fin = words[g[-1]]["b"]+0.18
        if gi+1 < len(GR): fin = min(fin, words[GR[gi+1][0]]["a"]-0.05)
        if ini <= s < fin:
            act = [k2 for k2 in g if words[k2]["a"] <= s+0.03]
            pega(out, subt(gi, act[-1] if act else g[0], 1550 if cam == "primer_plano" else 1400)); break
    return out
if len(sys.argv) > 1:
    hoja = [cv2.resize(cuadro(int(float(x)*FPS)), (360, 640)) for x in sys.argv[2:]]
    cv2.imwrite("hoja.jpg", np.hstack(hoja)); sys.exit()
import musica; musica.compone(int(SLUG[:2]), DUR, V["segundos"], f"/tmp/{SLUG}_musica.wav")
MEZCLA = "[1:a]aresample=48000,apad,asplit=2[v][k];[2:a][k]sidechaincompress=threshold=0.03:ratio=3:attack=20:release=350[m];[v][m]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5,aresample=48000[a]"
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", AUDIO, "-i", f"/tmp/{SLUG}_musica.wav",
    "-filter_complex", MEZCLA, "-map", "0:v", "-map", "[a]", "-t", f"{N/FPS:.3f}", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "tmp.mp4"], stdin=subprocess.PIPE)
for n in range(N): ff.stdin.write(cuadro(n).tobytes())
ff.stdin.close()
assert ff.wait() == 0
os.replace("tmp.mp4", f"{SLUG}.mp4")
