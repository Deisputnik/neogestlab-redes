"""Monta el episodio: poses + voz + subtítulos. python3 monta.py <slug> [prueba t1 t2 ...]"""
import json, sys, subprocess, difflib, unicodedata, math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
R = os.path.dirname(os.path.abspath(__file__)) + "/.."; SLUG = sys.argv[1]; del sys.argv[1]
BASE = SLUG[:-3] if SLUG.endswith("_r1") else SLUG; REHECHO = BASE != SLUG   # <slug>_r1 = segunda versión (rosendo/segundas.py)
G = json.load(open(f"{R}/guiones/{BASE}.json", encoding="utf-8")); V = json.load(open(f"{R}/voces/episodios/{BASE}.json", encoding="utf-8"))
AUDIO = f"{R}/voces/episodios/{BASE}.mp3"
if REHECHO:   # misma voz con un 6 % más de ritmo (sin cambiar el tono) y titular nuevo
    G["gancho"] = json.load(open(f"{R}/rehechos.json", encoding="utf-8"))["versiones"].get(BASE, {}).get("gancho", G["gancho"])
    RITMO = 1.06; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", AUDIO, "-af", f"atempo={RITMO}", f"/tmp/{SLUG}_voz.wav"], check=True)
    AUDIO = f"/tmp/{SLUG}_voz.wav"; V["segundos"] /= RITMO
    for p_ in V["palabras"]: p_["a"] /= RITMO; p_["b"] /= RITMO
DUR = V["segundos"] + 1.0; N = int(DUR*FPS)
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
VERSION = "v6"   # versión del montaje: se guarda en la agenda para comparar métricas entre versiones
def suave(im):   # quita el ruido del render (Cycles) conservando los contornos: el dibujo queda limpio y sin temblor entre poses
    if GRANDE: return cv2.addWeighted(im, 1.22, cv2.GaussianBlur(im, (0, 0), 1.1), -0.22, 0)   # poses a 1080x1920 (24/12/2026): ya salen limpias, solo se perfilan
    return cv2.fastNlMeansDenoisingColored(im, None, 3, 3, 5, 15)
GRANDE = False
def carga(cam):
    global GRANDE
    b0 = cv2.imread(f"{R}/poses/{cam}_base.jpg"); GRANDE = b0.shape[1] >= W; base = suave(b0); h, w = base.shape[:2]
    x0, x1, y0, y1 = json.load(open(f"{R}/poses/{cam}.json"))
    out = {}; roi = None
    for n in sorted(os.listdir(R+"/poses")):
        if re.fullmatch(re.escape(cam) + r"_\d\d\.jpg", n):
            c = suave(cv2.imread(R+"/poses/"+n)); ch, cw = c.shape[:2]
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
        _MANO[cam] = capas_mano(cam, D, (rx0, rx1, ry0, ry1))
        _IMG[cam] = dict(cam=cam, D=D, lienzo=full["00"], roi=(rx0, rx1, ry0, ry1), nh=max(int(k[0]) for k in D)+1, nm=max(int(k[1]) for k in D)+1, gx=gx, gy=gy, flujos={})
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
# ---------- la mano que gesticula es una pieza rígida: se separa del fondo y se mueve entera (el flujo óptico deshacía el dedo) ----------
_MANO = {}
def capas_mano(cam, D, roi):
    ruta = f"{R}/poses/{cam}_mano.json"
    if not os.path.exists(ruta): return None
    mov = json.load(open(ruta)); n = len(mov)+1; rx0, rx1, ry0, ry1 = roi
    alfa = [cv2.imread(f"{R}/poses/{cam}_mano{i}.png", 0)[ry0:ry1, rx0:rx1] for i in range(n)]
    tapa = [cv2.dilate((a > 4).astype(np.uint8), np.ones((9, 9), np.uint8)) for a in alfa]
    T = np.float64([[1, 0, -rx0], [0, 1, -ry0], [0, 0, 1]]); aff = [np.eye(3)] + [T @ np.vstack([np.float64(mov[str(i)]), [0, 0, 1]]) @ np.linalg.inv(T) for i in range(1, n)]
    capas = {}
    for p, q in ((0, 1), (0, 2), (0, 3), (3, 1), (0, 4), (4, 2)):
        if f"{p}0" not in D or f"{q}0" not in D or max(p, q) >= n or (n > 3 and (p, q) in ((0, 1), (0, 2))): continue
        A, B = D[f"{p}0"], D[f"{q}0"]; capas[p, q] = dict(M=aff[q] @ np.linalg.inv(aff[p]), limpia=[])
        for X, Y, tx, ty in ((A, B, tapa[p], tapa[q]), (B, A, tapa[q], tapa[p])):   # fondo sin mano: lo que tapa en una pose se ve en la otra; el resto se rellena
            f = X.copy(); ve = (tx > 0) & (ty == 0); f[ve] = Y[ve]; nudo = ((tx > 0) & (ty > 0)).astype(np.uint8)
            ys, xs = np.where(nudo); y0, y1, x0, x1 = max(ys.min()-12, 0), ys.max()+13, max(xs.min()-12, 0), xs.max()+13
            f[y0:y1, x0:x1] = cv2.inpaint(f[y0:y1, x0:x1], nudo[y0:y1, x0:x1], 5, cv2.INPAINT_TELEA)
            capas[p, q]["limpia"].append((tx > 0, f))
    return dict(alfa=alfa, capas=capas)
def interp_mano(C, A, B, i, key, w):
    """Como interp, pero con la mano aparte: el fondo por flujo óptico y la mano entera girando de la pose i[0] a la i[1]."""
    K = _MANO.get(C["cam"])
    if not K or i not in K["capas"] or w < 0.03 or w > 0.97: return interp(C, A, B, key, w)
    c = K["capas"][i]; fondos = []
    for X, (t, limpia) in zip((A, B), c["limpia"]):
        f = X.copy(); f[t] = limpia[t]; fondos.append(f)
    out = interp(C, fondos[0], fondos[1], key, w)
    h_, w_ = out.shape[:2]; I3 = np.eye(3); ida = I3 + w*(c["M"]-I3); vuelta = ida @ np.linalg.inv(c["M"])
    def capa_(X, a, m):
        al = cv2.warpAffine(a, m[:2], (w_, h_), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); return cv2.warpAffine(X, m[:2], (w_, h_), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), al
    ca, aa = capa_(A, K["alfa"][i[0]], ida); cb, ab = capa_(B, K["alfa"][i[1]], vuelta)
    mano = cv2.addWeighted(ca, 1-w, cb, w, 0); al = cv2.cvtColor(cv2.addWeighted(aa, 1-w, ab, w, 0), cv2.COLOR_GRAY2BGR)
    return cv2.add(cv2.multiply(mano, al, scale=1/255), cv2.multiply(out, 255-al, scale=1/255))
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
    C = imgs(cam); nh, nm = C["nh"], C["nm"]; w = min(abs(u), 1.0); A = None
    if nh > 1 and w >= 0.03:
        lejos = 1 if (u >= 0 or nh == 2) else 2; mi = min(max(int(round(v)), 0), nm-1)
        p, q = 0, lejos
        if nh >= 5:   # con pose intermedia: dos tramos cortos en vez de uno largo
            p, q, w = (0, lejos+2, 2*w) if w <= 0.5 else (lejos+2, lejos, 2*w-1)
        A = interp_mano(C, mezcla_boca(C, p, v), mezcla_boca(C, q, v), (p, q), ("h", p, q, mi), w)
    else: A = mezcla_boca(C, 0, v)
    rx0, rx1, ry0, ry1 = C["roi"]; out = C["lienzo"].copy(); out[ry0:ry1, rx0:rx1] = A
    return out
# ---------- guion de planos: cortes por frase y dentro de las frases largas ----------
cortes = [0.0]
ini_pal = [[x_["a"] for x_ in words if x_["f"] == i] for i in range(len(fr))]
for i in range(len(fr)):
    s0 = fr[i][0] if i else 0.0; s1 = fr[i+1][0] if i+1 < len(fr) else DUR
    if i: cortes.append(max(s0-0.12, 0))
    partes = max(1, round((s1-s0)/2.6))
    for p in range(1, partes):
        obj = s0 + (s1-s0)*p/partes
        c = [t_ for t_ in ini_pal[i][1:] if t_ < s1-0.8]
        if c: cortes.append(min(c, key=lambda t_: abs(t_-obj)) - 0.08)
cortes = sorted(set(round(c_, 3) for c_ in cortes))
lim = [0.0]
for c_ in cortes[1:]:
    if c_-lim[-1] >= 1.5 and DUR-c_ >= 1.5: lim.append(c_)
cortes = lim + [DUR]
RNG = random.Random(SLUG)
SEQ = [c for c in ["lateral", "medio", "contrapicado", "lateral_der", "primer_plano", "general", "picado", "medio", "lateral", "ojos", "contrapicado", "medio", "lateral_der", "general", "primer_plano", "picado"] if c in DISPONIBLES] or ["medio"]
# apertura y portada distintas en cada capítulo (24/12/2026): en la cuadrícula del perfil todos parecían el mismo vídeo
import apertura
CAM0, ACENTO = apertura.elige(SLUG, f"{R}/agenda.json", DISPONIBLES)
ENTRADA = apertura.entrada(SLUG, f"{R}/agenda.json")
off = RNG.randrange(len(SEQ)); PLANOS = []; MOV = []
for k in range(len(cortes)-1):
    dur = cortes[k+1]-cortes[k]
    if k == 0: cam = CAM0 or SEQ[0]
    else:
        for _ in range(len(SEQ)):
            cam = SEQ[off % len(SEQ)]; off += 1
            if cam in ("ojos", "general") and dur > 2.3: continue
            if cam != PLANOS[-1]: break
    PLANOS.append(cam)
    MOV.append("in" if k == 0 else RNG.choice(["in", "out", "pan", "empuje", "diag", "giro", "orbita", "empuje"]))
if "general" in DISPONIBLES and "general" not in PLANOS and len(PLANOS) > 5:   # en todos los vídeos se le ve entero una vez, con sus zapatillas
    medio_ = [k for k in range(2, len(PLANOS)-2)]; k = min(medio_, key=lambda k: cortes[k+1]-cortes[k]); PLANOS[k] = "general"; MOV[k] = "empuje"
    if PLANOS[k-1] == PLANOS[k+1]: PLANOS[k+1] = next(c for c in SEQ if c not in (PLANOS[k-1], "general", "ojos", PLANOS[min(k+2, len(PLANOS)-1)]))
# transición en cada corte: fundido (lo normal), barrido de cámara, golpe de impacto o destello; nunca dos iguales seguidas salvo el fundido
DURTR = {"fundido": 0.34, "barrido": 0.30, "golpe": 0.07, "destello": 0.30}
TR = [("fundido", 0.0)]
for k in range(1, len(PLANOS)):
    t_ = RNG.choices(["fundido", "barrido", "golpe", "destello"], [55, 18, 15, 12])[0]
    if t_ != "fundido" and TR[-1][0] == t_: t_ = "fundido"
    TR.append((t_, DURTR[t_]))
print("planos:", [(PLANOS[k], MOV[k], TR[k][0], round(cortes[k], 1)) for k in range(len(PLANOS))], flush=True)
# ---------- textos ----------
def font(s, w=800):
    f = ImageFont.truetype(R+"/piloto/Playfair.ttf", s); f.set_variation_by_axes([w]); return f
ORO, CREMA = (226,176,92), (250,244,230)
def capa(lineas, y, size, colores=None, caja=False, fondo=205):
    """lineas: lista de listas de (palabra, color). Devuelve (rgb BGR premultiplicado, inv alfa, y0, y1)."""
    im = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(im); f = font(size); yy = y
    for lin in lineas:
        esp = d.textlength(" ", font=f); ancho = sum(d.textlength(p, font=f) for p, _ in lin) + esp*(len(lin)-1); x = (W-ancho)/2
        if caja: d.rounded_rectangle((x-28, yy-8, x+ancho+28, yy+size*1.38), 22, fill=(12,9,9,fondo))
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
# Altura de los subtítulos en cada plano (24/12/2026): en el hueco entre la mano y el libro, sin pisar cara, manos ni libro, y por encima de los textos de TikTok
SUBY = {"medio": 1200, "lateral": 1200, "lateral_der": 1200, "general": 1620, "contrapicado": 1525, "picado": 1525, "primer_plano": 1590, "ojos": 1425}
def subt(gi, activa, sy=1400):
    if (gi, activa, sy) not in cache:
        lin = [[(words[k]["w"], ORO if k == activa else CREMA) for k in GR[gi]]]
        size = 78
        while ImageDraw.Draw(Image.new("L", (1,1))).textlength(" ".join(w for w, _ in lin[0]), font=font(size)) > 860: size -= 3
        cache[(gi, activa, sy)] = capa(lin, sy, size, caja=True, fondo=150)
    return cache[(gi, activa, sy)]
def linea(t, oro_=ORO):  # *palabras* entre asteriscos van en oro (o en el color del capítulo)
    out, oro = [], False
    for p in t.split():
        limpio = p.replace("*", "")
        if "*" in p.lstrip("¿¡«(\"")[:1]: oro = True
        out.append((limpio, oro_ if oro else CREMA))
        if "*" in p[1:]: oro = False   # el asterisco de cierre puede ir seguido de signos: «*sofá*?»
    return out
GANCHO = capa([linea(t, ACENTO) for t in G["gancho"]], 105, 88)
FUENTES = {int(i): capa([[(t, CREMA)]], 170, 40, caja=True) for i, t in G.get("rotulos", {}).items()}
F = G.get("fin", ["Filosofía", "en los huesos"])
SIGUE = capa([[(G.get("sigue") or ("Follow me: a new sage every day" if BASE.endswith("_en") else "Sígueme: cada día, un sabio nuevo"), ORO)]], 262, 50, caja=True)   # pide seguir (orden del dueño, 24/12/2026: ganar seguidores)
FIN = capa([[(F[0], CREMA)], [(F[1], ORO)]], 140, 104)
fase = lambda p: p*p*(3-2*p)
BLANCO = np.full((H, W, 3), 255, np.uint8); CALIDO = np.full((H, W, 3), (235, 248, 255), np.uint8)
def capa_completa(c):
    pre, inv, y0, y1 = c; P = np.zeros((H, W, 3), np.uint8); I = np.full((H, W, 3), 255, np.uint8)
    P[y0:y1] = pre; I[y0:y1] = inv; return P, I, (y0+y1)/2
GP, GI, GCY = capa_completa(GANCHO)
def pega_gancho(img, s):
    """El titular entra con la imagen (cada entrada a su manera) en 0,22 s y se queda fijo en pantalla."""
    u = s/0.22
    if u >= 1: pega(img, GANCHO); return
    q = (1-u)**2
    M = cv2.getRotationMatrix2D((W/2, GCY), -14*q if ENTRADA == "gira" else 0, 1 + (0.45*q if ENTRADA in ("abre", "gira") else -0.35*q if ENTRADA == "acerca" else 0))
    if ENTRADA == "barrido": M[0, 2] += 900*q
    elif ENTRADA == "sube": M[1, 2] -= 420*q
    P = cv2.warpAffine(GP, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
    I = cv2.warpAffine(GI, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255))
    img[:] = cv2.add(cv2.multiply(img, I, scale=1/255), P)
def impacto(k, s):
    """Fuerza 0..1 del golpe de cámara: el segundo 0 del vídeo y los cortes de tipo «golpe»."""
    if k == 0: return max(0.0, 1-s/0.32)**2
    if TR[k][0] == "golpe": return max(0.0, 1-(s-(cortes[k]-TR[k][1]/2))/0.30)**2
    return 0.0
def movimiento(k, s, extra, ox):
    """Matriz de la cámara del plano k en el instante s."""
    cam = PLANOS[k]; p = min(max((s-cortes[k])/(cortes[k+1]-cortes[k]), 0), 1); e = 0.5*p + 0.5*fase(p)
    mov = MOV[k]; sg = 1 if k % 2 else -1; dx = dy = ang = 0.0
    if mov == "in": z = 1.0 + 0.09*e
    elif mov == "out": z = 1.09 - 0.09*e
    elif mov == "pan": z = 1.075; dx = sg*(-34 + 68*e)
    elif mov == "empuje": z = 1.0 + 0.15*(1-(1-p)**3)           # se lanza hacia la cara y frena
    elif mov == "diag": z = 1.07; dx = sg*(-30 + 60*e); dy = -22 + 44*e
    elif mov == "giro": z = 1.09 - 0.04*e; ang = sg*(-1.5 + 3.0*e)
    else: z = 1.07 + 0.02*e; dx = -sg*30*math.cos(math.pi*p); dy = 14*math.sin(math.pi*p)   # órbita
    u = impacto(k, s)
    if k == 0:                                                 # segundo 0: cinco entradas distintas (apertura.ENTRADAS)
        q = (1-min(s/0.85, 1))**2.2
        if ENTRADA == "abre": z += 0.20*q                      # arranca encima de la cara y se abre
        elif ENTRADA == "barrido": z += 0.24*q; dx += 130*q    # llega de lado
        elif ENTRADA == "sube": z += 0.22*q; dy += 150*q       # asoma desde abajo
        elif ENTRADA == "acerca": z += 0.16*fase(min(s/0.6, 1))*(1-fase(min(max(s-1.4, 0)/1.2, 1)))   # se te echa encima y luego se retira
        else: z += 0.24*q; ang += 7*q                          # entra torcida y se endereza
    z *= 1 + extra + 0.11*u*(0 if k == 0 else 1)
    cx, cy = cara(cam)
    ang += 0.25*math.sin(2*math.pi*s/4.9+FASE[3]) + 2.0*u*math.sin(2*math.pi*17*s)
    M = cv2.getRotationMatrix2D((cx, cy), ang, z)
    M[0, 2] += ox + dx + 5*math.sin(2*math.pi*s/3.1+FASE[4]) + 3*math.sin(2*math.pi*s/1.3+FASE[5]) + 16*u*math.sin(2*math.pi*23*s)
    M[1, 2] += dy + 4*math.sin(2*math.pi*s/2.7+FASE[2]) + 12*u*math.sin(2*math.pi*31*s+1)
    return M
def plano(k, s, n, extra=0.0, ox=0.0, desenfoque=False):
    """Fotograma del plano k en el instante s. desenfoque: estela de movimiento (3 muestras) en lo rápido."""
    img = pose(PLANOS[k], balanceo(s, n), BOCA[min(n, N-1)])
    dts = (-0.008, 0.0, 0.008) if (desenfoque or impacto(k, s) > 0.05) else (0.0,)
    acum = None
    for j, dt in enumerate(dts):
        f = cv2.warpAffine(img, movimiento(k, s+dt, extra, ox), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        acum = f if acum is None else cv2.addWeighted(acum, j/(j+1), f, 1/(j+1), 0)
    return acum
def cuadro(n):
    if n == 0: return portada()
    s = n/FPS
    k = max(i for i in range(len(PLANOS)) if i == 0 or s >= cortes[i]-TR[i][1]/2)
    if k > 0 and s < cortes[k]+TR[k][1]/2:   # el plano que sale y el que entra se funden con un movimiento propio de cada tipo
        tipo, d = TR[k]; w = fase((s-(cortes[k]-d/2))/d); eo, ei, oo, oi = 0.035*w, 0.035*(1-w), 0.0, 0.0
        if tipo == "barrido": eo, ei, oo, oi = 0.05*w, 0.05*(1-w), -260*w, 260*(1-w)
        elif tipo == "golpe": eo, ei = 0.03*w, 0.0
        rap = tipo in ("barrido", "golpe")
        out = cv2.addWeighted(plano(k-1, s, n, eo, oo, rap), 1-w, plano(k, s, n, ei, oi, rap), w, 0)
        if tipo == "barrido":
            kx = int(1 + 90*math.sin(math.pi*w)) | 1
            if kx > 1: out = cv2.blur(out, (kx, 1))
        elif tipo == "destello":
            a = 0.62*math.sin(math.pi*w)**2; out = cv2.addWeighted(out, 1-a, CALIDO, a, 0)
    else: out = plano(k, s, n)
    if s < 1.0:   # gancho del segundo 0: color con más chispa que se asienta, y un destello en los primeros fotogramas
        f = 1-s; out = cv2.convertScaleAbs(out, alpha=1+0.16*f, beta=-10*f)
        a = 0.7*max(0.0, 1-s/0.15) if ENTRADA == "abre" else 0
        if a > 0: out = cv2.addWeighted(out, 1-a, BLANCO, a, 0)
    if s < fr[0][1]: pega_gancho(out, s)
    for i, c in FUENTES.items():
        if fr[i][0] <= s <= fr[i][1]+0.3: pega(out, c)
    if s > V["segundos"]-0.1: pega(out, FIN)
    elif s > V["segundos"]-3.6: pega(out, SIGUE)
    for gi, g in enumerate(GR):
        ini = words[g[0]]["a"]-0.05; fin = words[g[-1]]["b"]+0.18
        if gi+1 < len(GR): fin = min(fin, words[GR[gi+1][0]]["a"]-0.05)
        if ini <= s < fin:
            act = [k2 for k2 in g if words[k2]["a"] <= s+0.03]
            medio_ = (ini+fin)/2; kp = max(i for i in range(len(PLANOS)) if i == 0 or medio_ >= cortes[i])   # no salta de sitio a mitad de frase
            pega(out, subt(gi, act[-1] if act else g[0], SUBY.get(PLANOS[kp], 1590))); break
    return out
# ---------- portada (fotograma 0) ----------
# Instagram y TikTok ponen el primer fotograma de portada y en la rejilla del perfil recortan a 3:4 (se ve de y=240 a y=1680): todo va dentro de esa zona (25/12/2026).
ZONA = (240, 1680); CARA_PORTADA = {"primer_plano": (0.90, 1150), "contrapicado": (0.98, 1150), "picado": (1.04, 1130), "ojos": (1.0, 1180), "general": (1.62, 1110)}   # plano: (zoom, altura de la cara)
def rotula(img, lineas, y, tam, aire):
    """Letra de portada: borde fino y sombra suave (en vez del borde grueso de los rótulos del vídeo)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(tam); esp = d.textlength(" ", font=f)
    for lin in lineas:
        x = (W - sum(d.textlength(p, font=f) for p, _ in lin) - esp*(len(lin)-1))/2
        for p, col in lin: d.text((x, y), p, font=f, fill=col+(255,), stroke_width=2, stroke_fill=(14, 8, 6, 255)); x += d.textlength(p, font=f)+esp
        y += int(tam*aire)
    a = np.array(im).astype(np.float32); al = a[..., 3:]/255; so = cv2.GaussianBlur(np.roll(al[..., 0], int(tam*0.04), 0), (0, 0), tam*0.11)[..., None]
    img[:] = np.clip(img*(1-np.clip(so*1.25, 0, 0.85))*(1-al) + a[..., 2::-1]*al, 0, 255).astype(np.uint8)
def portada():
    """Autor, titular grande y la cara de Rosendo debajo. Se lee entero en la rejilla del perfil y cada capítulo tiene la suya (plano y color de apertura.py)."""
    z, yc = CARA_PORTADA.get(CAM0, (1.16, 1110)); cx, cy = cara(CAM0); img = pose(CAM0, (0, 0.5, -0.5)[int(FASE[0]*100) % 3], 2)   # poses pintadas tal cual, sin mezclar: nitidez máxima
    M = np.float32([[z, 0, W/2-z*cx], [0, z, yc-z*cy]]); out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    tam = 144   # el titular, lo más grande que quepa a lo ancho
    while max(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(" ".join(p for p, _ in linea(t)), font=font(tam)) for t in G["gancho"]) > 960: tam -= 2
    y0 = ZONA[0]+112; pie = y0 + int(tam*1.16)*len(G["gancho"])
    yy = np.arange(H, dtype=np.float32); sombra = np.clip((pie+230-yy)/(pie+230-ZONA[0]), 0, 1)**0.8*0.86; sombra = np.maximum(sombra, np.clip((yy-1420)/500, 0, 1)*0.5)
    out = (out*(1-sombra)[:, None, None] + np.float32((10, 7, 8))*sombra[:, None, None]).astype(np.uint8)
    rotula(out, [linea(t, ACENTO) for t in G["gancho"]], y0, tam, 1.16)
    autor = next(iter(G.get("rotulos", {"0": ""}).values())).split(" · ")[0]
    if autor: rotula(out, [[("\u200a".join(autor.upper()), ACENTO)]], ZONA[0]+44, 54, 1)
    return out
if len(sys.argv) > 1:
    hoja = [cv2.resize(cuadro(int(float(x)*FPS)), (360, 640)) for x in sys.argv[2:]]
    cv2.imwrite("hoja.jpg", np.hstack(hoja)); sys.exit()
import musica, sfx; musica.compone(int(SLUG[:2]), DUR, V["segundos"], f"/tmp/{SLUG}_musica.wav", estilo=1 + int(SLUG[:2]) % 3 if REHECHO else 0)
# efectos de sonido: impacto en el segundo 0 y uno en cada corte, colocado para que su punto fuerte caiga sobre el corte
AVANCE = {"fundido": 0.10, "barrido": 0.22, "golpe": 0.07, "destello": 0.05}
EV = [(0.0, apertura.SONIDO[ENTRADA], 1.0)] + [(cortes[k]-AVANCE[TR[k][0]], TR[k][0], 1.0) for k in range(1, len(PLANOS))]
sfx.guarda(sfx.pista(EV, DUR), f"/tmp/{SLUG}_sfx.wav")
print("montaje", VERSION, "· efectos:", [(round(t_, 2), n_) for t_, n_, _ in EV], flush=True)
MEZCLA = "[1:a]aresample=48000,apad,asplit=2[v][k];[2:a][k]sidechaincompress=threshold=0.03:ratio=3:attack=20:release=350[m];[3:a]aresample=48000[fx];[v][m][fx]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5,aresample=192000,alimiter=limit=0.72:level=false:attack=2:release=50,aresample=48000[a]"   # el limitador evita que el golpe del segundo 0 distorsione
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", AUDIO, "-i", f"/tmp/{SLUG}_musica.wav", "-i", f"/tmp/{SLUG}_sfx.wav",
    "-filter_complex", MEZCLA, "-map", "0:v", "-map", "[a]", "-t", f"{N/FPS:.3f}", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "tmp.mp4"], stdin=subprocess.PIPE)
for n in range(N): ff.stdin.write(cuadro(n).tobytes())
ff.stdin.close()
assert ff.wait() == 0
os.replace("tmp.mp4", f"{SLUG}.mp4")
