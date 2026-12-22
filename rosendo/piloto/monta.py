"""Monta el episodio: poses + voz + subtítulos. python3 monta.py <slug> [prueba t1 t2 ...]"""
import json, sys, subprocess, difflib, unicodedata, math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
R = os.path.dirname(os.path.abspath(__file__)) + "/.."; SLUG = sys.argv[1]; del sys.argv[1]
G = json.load(open(f"{R}/guiones/{SLUG}.json", encoding="utf-8")); V = json.load(open(f"{R}/voces/episodios/{SLUG}.json", encoding="utf-8"))
AUDIO = f"{R}/voces/episodios/{SLUG}.mp3"; DUR = V["segundos"] + 1.0; N = int(DUR*FPS)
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
# ---------- imágenes (se cargan solo los planos que se usan) ----------
import random, hashlib, re
def carga(cam):
    base = cv2.imread(f"{R}/poses/{cam}_base.jpg"); h, w = base.shape[:2]
    x0, x1, y0, y1 = json.load(open(f"{R}/poses/{cam}.json"))
    out = {}; roi = None
    for n in sorted(os.listdir(R+"/poses")):
        if re.fullmatch(re.escape(cam) + r"_\d\d\.jpg", n):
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
            roi = (max(int(x*W/w)-6, 0), min(int((x+cw)*W/w)+6, W), max(int(y*H/h)-6, 0), min(int((y+ch)*H/h)+6, H))
    return out, roi
DISPONIBLES = [c for c in ("primer_plano", "medio", "lateral", "lateral_der", "contrapicado", "picado", "ojos", "general")
               if all(os.path.exists(f"{R}/poses/{c}{e}") for e in ("_base.jpg", ".json", "_00.jpg"))]
_IMG = {}
try: DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
except Exception: DIS = cv2.DISOpticalFlow.create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def flujo(A, B):  # flujo óptico A -> B (a media resolución: más suave y 4 veces más rápido)
    g = lambda im: cv2.cvtColor(cv2.resize(im, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    f = DIS.calc(g(A), g(B), None)
    return cv2.resize(f, (A.shape[1], A.shape[0]), interpolation=cv2.INTER_LINEAR)*2
def imgs(cam):
    if cam not in _IMG:
        full, (rx0, rx1, ry0, ry1) = carga(cam)
        D = {k: v[ry0:ry1, rx0:rx1].copy() for k, v in full.items()}
        hh, ww = ry1-ry0, rx1-rx0; gx, gy = np.meshgrid(np.arange(ww, dtype=np.float32), np.arange(hh, dtype=np.float32))
        _IMG[cam] = dict(D=D, lienzo=full["00"], roi=(rx0, rx1, ry0, ry1), nh=max(int(k[0]) for k in D)+1, nm=max(int(k[1]) for k in D)+1, gx=gx, gy=gy, flujos={})
    return _IMG[cam]
def interp(C, A, B, key, w):
    """Imagen intermedia entre A y B (peso w) moviendo los píxeles con el flujo óptico: sin dobles contornos."""
    w = float(w)
    if w < 0.03: return A
    if w > 0.97: return B
    if key not in C["flujos"]: C["flujos"][key] = flujo(A, B)
    F = C["flujos"][key]; gx, gy = C["gx"], C["gy"]
    Aw = cv2.remap(A, gx-w*F[..., 0], gy-w*F[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    Bw = cv2.remap(B, gx+(1-w)*F[..., 0], gy+(1-w)*F[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(Aw, 1-w, Bw, w, 0)
CARA = {"medio": (540, 700), "primer_plano": (540, 800)}
def cara(cam):
    if cam not in CARA:
        p = f"{R}/poses/{cam}_cara.json"
        if os.path.exists(p): cx, cy = json.load(open(p)); CARA[cam] = (cx*W, cy*H)
        else: CARA[cam] = (540, 800)
    return CARA[cam]
# ---------- boca continua según el volumen ----------
pcm = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", AUDIO, "-f", "s16le", "-ar", "24000", "-ac", "1", "-"], capture_output=True, check=True).stdout, np.int16).astype(np.float32)
hop = 24000//FPS
rms = np.array([np.sqrt(np.mean(pcm[i*hop:(i+1)*hop+400]**2)) if i*hop < len(pcm) else 0 for i in range(N)])
ref = np.percentile(rms[rms > 200], 90)
xv = np.clip(rms/ref, 0, 1.5)
objetivo = np.interp(xv, [0.06, 0.18, 0.5, 0.9], [0, 1, 2, 3])
BOCA = np.zeros(N)
for i in range(1, N):  # ataque rápido, cierre algo más lento: la mandíbula no vibra, se mueve
    BOCA[i] = BOCA[i-1] + (0.65 if objetivo[i] > BOCA[i-1] else 0.38)*(objetivo[i]-BOCA[i-1])
BOCA = np.convolve(np.pad(BOCA, 1, mode="edge"), [0.25, 0.5, 0.25], "valid")
ENV = np.convolve(np.pad(np.clip(xv, 0, 1), 7, mode="edge"), np.ones(15)/15, "valid")
# ---------- cabeza: balanceo continuo, más viva cuanto más fuerte habla ----------
FASE = [int(hashlib.md5((SLUG+str(i)).encode()).hexdigest(), 16) % 628/100 for i in range(6)]
def balanceo(s, n):
    u = 0.55*math.sin(2*math.pi*s/3.7+FASE[0]) + 0.35*math.sin(2*math.pi*s/1.9+FASE[1]) + 0.1*math.sin(2*math.pi*s/0.9+FASE[2])
    return max(-1.0, min(1.0, u*(0.55+0.45*ENV[min(n, N-1)])))
def mezcla_boca(C, h, v):
    nm = C["nm"]; v = max(0.0, min(v, nm-1)); i = int(v); D = C["D"]
    if nm == 1 or i >= nm-1: return D[f"{h}{min(i, nm-1)}"]
    return interp(C, D[f"{h}{i}"], D[f"{h}{i+1}"], ("b", h, i), v-i)
def pose(cam, u, v):
    C = imgs(cam); nh, nm = C["nh"], C["nm"]; A = mezcla_boca(C, 0, v); w = abs(u)
    if nh > 1 and w >= 0.03:
        h1 = 1 if (u >= 0 or nh == 2) else 2; mi = min(max(int(round(v)), 0), nm-1)
        A = interp(C, A, mezcla_boca(C, h1, v), ("h", h1, mi), w)
    rx0, rx1, ry0, ry1 = C["roi"]; out = C["lienzo"].copy(); out[ry0:ry1, rx0:rx1] = A
    return out
# ---------- guion de planos: cortes por frase y dentro de las frases largas ----------
cortes = [0.0]
ini_pal = [[x_["a"] for x_ in words if x_["f"] == i] for i in range(len(fr))]
for i in range(len(fr)):
    s0 = fr[i][0] if i else 0.0; s1 = fr[i+1][0] if i+1 < len(fr) else DUR
    if i: cortes.append(max(s0-0.12, 0))
    partes = max(1, round((s1-s0)/2.7))
    for p in range(1, partes):
        obj = s0 + (s1-s0)*p/partes
        c = [t_ for t_ in ini_pal[i][1:] if t_ < s1-1.0]
        if c: cortes.append(min(c, key=lambda t_: abs(t_-obj)) - 0.08)
cortes = sorted(set(round(c_, 3) for c_ in cortes))
lim = [0.0]
for c_ in cortes[1:]:
    if c_-lim[-1] >= 1.3 and DUR-c_ >= 1.3: lim.append(c_)
cortes = lim + [DUR]
RNG = random.Random(SLUG)
SEQ = [c for c in ["lateral", "medio", "contrapicado", "lateral_der", "primer_plano", "picado", "medio", "lateral", "ojos", "contrapicado", "medio", "lateral_der", "general", "primer_plano", "picado"] if c in DISPONIBLES] or ["medio"]
off = RNG.randrange(len(SEQ)); PLANOS = []; MOV = []
for k in range(len(cortes)-1):
    dur = cortes[k+1]-cortes[k]
    if k == 0: cam = "primer_plano" if "primer_plano" in DISPONIBLES else SEQ[0]
    else:
        for _ in range(len(SEQ)):
            cam = SEQ[off % len(SEQ)]; off += 1
            if cam in ("ojos", "general") and dur > 2.3: continue
            if cam != PLANOS[-1]: break
    PLANOS.append(cam)
    MOV.append("in" if k == 0 else RNG.choice(["in", "out", "pan", "in"]))
print("planos:", [(PLANOS[k], MOV[k], round(cortes[k], 1)) for k in range(len(PLANOS))], flush=True)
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
TRANS = 0.32; SUBY = 1550
fase = lambda p: p*p*(3-2*p)
def plano(k, s, n, extra=0.0):
    """Fotograma del plano k en el instante s; extra: zoom añadido durante el fundido."""
    cam = PLANOS[k]; p = min(max((s-cortes[k])/(cortes[k+1]-cortes[k]), 0), 1); e = 0.5*p + 0.5*fase(p)
    img = pose(cam, balanceo(s, n), BOCA[min(n, N-1)])
    mov = MOV[k]; dx = 0.0
    if mov == "in": z = 1.0 + 0.07*e
    elif mov == "out": z = 1.07 - 0.07*e
    else: z = 1.045; dx = (-22 + 44*e)*(1 if k % 2 else -1)
    if k == 0: z += 0.10*max(0, 1-s/0.35)
    z *= 1 + extra
    cx, cy = cara(cam)
    ang = 0.25*math.sin(2*math.pi*s/4.9+FASE[3])
    M = cv2.getRotationMatrix2D((cx, cy), ang, z)
    M[0, 2] += dx + 5*math.sin(2*math.pi*s/3.1+FASE[4]) + 3*math.sin(2*math.pi*s/1.3+FASE[5])
    M[1, 2] += 4*math.sin(2*math.pi*s/2.7+FASE[2])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def cuadro(n):
    s = n/FPS
    k = max(i for i in range(len(PLANOS)) if i == 0 or s >= cortes[i]-TRANS/2)
    if k > 0 and s < cortes[k]+TRANS/2:  # fundido con zoom que sigue: el plano que sale se acerca, el que entra se asienta
        w = fase((s-(cortes[k]-TRANS/2))/TRANS)
        out = cv2.addWeighted(plano(k-1, s, n, 0.035*w), 1-w, plano(k, s, n, 0.035*(1-w)), w, 0)
    else: out = plano(k, s, n)
    if s < fr[0][1]: pega(out, GANCHO)
    for i, c in FUENTES.items():
        if fr[i][0] <= s <= fr[i][1]+0.3: pega(out, c)
    if s > V["segundos"]-0.1: pega(out, FIN)
    for gi, g in enumerate(GR):
        ini = words[g[0]]["a"]-0.05; fin = words[g[-1]]["b"]+0.18
        if gi+1 < len(GR): fin = min(fin, words[GR[gi+1][0]]["a"]-0.05)
        if ini <= s < fin:
            act = [k2 for k2 in g if words[k2]["a"] <= s+0.03]
            pega(out, subt(gi, act[-1] if act else g[0], SUBY)); break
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
