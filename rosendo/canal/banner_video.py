"""Banner de vídeo de los canales de Rosendo: él en su biblioteca, mueve la cabeza y se ríe. Bucle de 12 s sin salto.

Cómo enseña YouTube un banner de vídeo (comprobado el 25/12/2026):
  - ordenador: a todo lo ancho, solo la franja de arriba (un 40-55 %), con el nombre del canal encima en la mitad izquierda;
  - móvil: toda la altura, el centro en 4:3, con la foto de perfil encima, abajo en el centro.
Por eso no lleva letras (las pone YouTube) y la cabeza va arriba, a la derecha del centro.

Uso: python3 banner_video.py <carpeta con sala.png y giros/giro0..4.png y boca.png> <es|en> <salida.mp4> [carpeta de muestras]
Las imágenes salen de 3d/canal_arte.py (modos sala y giros).
"""
import cv2, numpy as np, subprocess, sys

origen, idioma, salida = sys.argv[1:4]
W, H, FPS, T = 2560, 1440, 24, 12.0
K = W/1920                                                    # las medidas en píxeles están pensadas a 1920x1080 y se multiplican por esto


def px(v):
    return int(round(v*K))


TINTE = {"es": (46, 58, 18), "en": (24, 18, 72)}[idioma]      # verde en español, granate en inglés (BGR)
FX, FY = px(855), px(-90)                                     # esquina de la figura (pintada a 1000x1600): cabeza arriba, a la derecha del centro
LUNA = (px(1630), px(304))                                    # centro de la luna en la sala
CLAVES = [(0, 2), (1.6, 2), (3.3, 0.2), (4.8, 0.2), (6.2, 2), (7.5, 2), (9.1, 3.85), (10.5, 3.85), (12.0, 2)]   # (segundo, giro): 0 mira a las estanterías, 2 de frente, 4 a la ventana
RISAS = (0.15, 6.3)                                           # cuándo se ríe (con la cabeza de frente, que es donde está pintada la boca abierta)


def suave(x):
    x = np.clip(x, 0, 1)
    return x*x*(3 - 2*x)


def giro_en(t):
    for (a, ga), (b, gb) in zip(CLAVES, CLAVES[1:]):
        if a <= t <= b:
            return ga + (gb - ga)*suave((t - a)/(b - a))
    return 2.0


def risa_en(t):
    r = 0.0
    for ini in RISAS:
        u = t - ini
        if 0 <= u <= 1.2:
            r = max(r, abs(np.sin(u*np.pi*3.3))*suave(u/0.15)*suave((1.2 - u)/0.25))
    return r


# ---- la figura: poses pintadas y paso de una a otra siguiendo el movimiento (sin contornos dobles)
def premul(f):
    f = cv2.imread(f, cv2.IMREAD_UNCHANGED).astype(np.float32)
    f[..., :3] *= f[..., 3:]/255
    return f


G = [premul(f"{origen}/giros/giro{i}.png") for i in range(5)]
BOCA = premul(f"{origen}/giros/boca.png")
h0, w0 = G[0].shape[:2]
yy, xx = np.mgrid[0:h0, 0:w0].astype(np.float32)


def gris(f):
    return cv2.cvtColor(np.clip(f[..., :3] + 110*(1 - f[..., 3:]/255), 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)


def flujo(a, b):
    return cv2.calcOpticalFlowFarneback(gris(a), gris(b), None, 0.5, 6, px(31) | 1, 4, 7, 1.5, 0)


F = [(flujo(G[i], G[i+1]), flujo(G[i+1], G[i])) for i in range(4)]
FB = (flujo(G[2], BOCA), flujo(BOCA, G[2]))


def mezcla(A, B, fl, a):
    """Imagen intermedia entre A y B (a de 0 a 1): la más cercana se desplaza hacia la otra; solo se funden en el punto medio, para no ver contornos dobles."""
    if a < 0.01:
        return A
    if a > 0.99:
        return B
    ab, ba = fl
    a = np.float32(a)
    p = cv2.remap(A, xx + a*ba[..., 0], yy + a*ba[..., 1], cv2.INTER_CUBIC)
    q = cv2.remap(B, xx + (1 - a)*ab[..., 0], yy + (1 - a)*ab[..., 1], cv2.INTER_CUBIC)
    w = float(np.clip((a - 0.42)/0.16, 0, 1))
    return p if w <= 0 else q if w >= 1 else cv2.addWeighted(p, 1 - w, q, w, 0)


def figura(t):
    g = giro_en(t)
    i = min(int(g), 3)
    f = mezcla(G[i], G[i+1], F[i], g - i)
    r = risa_en(t)
    if r > 0.01 and abs(g - 2) < 0.08:
        f = mezcla(f, BOCA, FB, r)
    f = np.clip(f, 0, 255)
    np.minimum(f[..., :3], f[..., 3:], out=f[..., :3])   # color premultiplicado nunca por encima del alfa: sin halos en el recorte
    return f.astype(np.uint8)


# ---- el fondo, una sola vez: la sala, casi nítida, con la luz recogida en Rosendo y el color del canal en los bordes
sala = cv2.resize(cv2.imread(f"{origen}/sala.png")[..., :3], (W, H), interpolation=cv2.INTER_AREA)
sala = cv2.GaussianBlur(sala, (0, 0), 0.8).astype(np.float32)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
cx, cy = FX + 375*K, FY + 420*K
luz = np.exp(-(((X - cx)/(760*K))**2 + ((Y - cy)/(620*K))**2))[..., None]
borde = np.clip(((X - W/2)/(W*0.60))**2 + ((Y - H/2)/(H*0.78))**2, 0, 1)[..., None]
fondo = sala*(0.78 + 0.40*luz)*(1 - 0.34*borde) + np.float32(TINTE)*0.50*borde   # claro: YouTube ya oscurece el banner por su cuenta
alfa0 = cv2.resize(G[2][..., 3], (w0//4, h0//4), interpolation=cv2.INTER_AREA)
m4 = px(40)   # margen de la sombra, a un cuarto de tamaño
som = cv2.GaussianBlur(cv2.copyMakeBorder(alfa0, m4, m4, m4, m4, cv2.BORDER_CONSTANT), (0, 0), 7*K)
som = cv2.resize(som, (som.shape[1]*4, som.shape[0]*4))/255   # sombra de Rosendo en la sala
x0, y0 = FX - 4*m4 + px(10), FY - 4*m4 + px(14)
a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0 + som.shape[1]), min(H, y0 + som.shape[0])
fondo[b0:b1, a0:a1] *= 1 - 0.50*som[b0 - y0:b1 - y0, a0 - x0:a1 - x0, None]
FONDO = np.clip(fondo, 0, 255).astype(np.uint8)
AZUL = ((FONDO[..., 0].astype(np.int16) > FONDO[..., 2].astype(np.int16)*1.5 + 12)*255).astype(np.uint8)   # el cielo de la ventana
# la lumbre (fuera de plano, abajo a la izquierda) tiembla: cuánto sube o baja la luz en cada punto
lumbre = np.exp(-(((X - 260*K)/(1250*K))**2 + ((Y - 1000*K)/(900*K))**2))
LUMBRE = cv2.merge([(lumbre*c).astype(np.uint8) for c in (120, 190, 255)])
# halo de la luna y estrellas que titilan, solo sobre el cielo
r = px(150)
yy2, xx2 = np.mgrid[-r:r, -r:r].astype(np.float32)
halo = (np.exp(-(xx2**2 + yy2**2)/(2*(52.0*K)**2))*255).astype(np.uint8)
halo = cv2.bitwise_and(halo, AZUL[LUNA[1]-r:LUNA[1]+r, LUNA[0]-r:LUNA[0]+r])
HALO = cv2.merge([cv2.multiply(halo, c/255.0) for c in (255, 235, 215)])
rng = np.random.default_rng(7)
ESTRELLAS = []
while len(ESTRELLAS) < 12:
    ex, ey = int(rng.uniform(1415, 1745)*K), int(rng.uniform(175, 670)*K)
    if AZUL[ey-4:ey+5, ex-4:ex+5].min() and (ex - LUNA[0])**2 + (ey - LUNA[1])**2 > (70*K)**2:
        ESTRELLAS.append((ex, ey, int(rng.integers(2, 6)), rng.uniform(0, 6.28)))
MOTAS = [(rng.uniform(0, W/2), rng.uniform(0, H/2), rng.uniform(0.8, 1.7)*K, int(rng.integers(1, 3)), rng.uniform(0, 6.28), rng.uniform(0.3, 0.9)) for _ in range(54)]
LUZ8 = cv2.resize(cv2.merge([((0.30 + 0.70*luz[..., 0])*c).astype(np.uint8) for c in (150, 200, 235)]), (W//2, H//2), interpolation=cv2.INTER_AREA)

n = int(T*FPS)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", salida], stdin=subprocess.PIPE)
X0, Y0, X1, Y1 = max(0, FX), max(0, FY), min(W, FX + w0), min(H, FY + h0)
for j in range(n):
    t = j/FPS
    fase = 2*np.pi*j/n
    out = FONDO.copy()
    # cielo: la luna respira y las estrellas titilan
    z = out[LUNA[1]-r:LUNA[1]+r, LUNA[0]-r:LUNA[0]+r]
    cv2.addWeighted(z, 1, HALO, 0.30 + 0.16*np.sin(fase*2), 0, dst=z)
    for (ex, ey, veces, f0) in ESTRELLAS:
        b = max(0.0, np.sin(veces*fase + f0))**3
        if b > 0.03:
            c = (int(255*b), int(240*b), int(225*b))                      # se suma a la luz del cielo: nunca oscurece
            d = px(7)
            p = np.zeros((2*d + 1, 2*d + 1, 3), np.uint8)
            cv2.line(p, (d - px(5), d), (d + px(5), d), c, 1, cv2.LINE_AA)
            cv2.line(p, (d, d - px(5)), (d, d + px(5)), c, 1, cv2.LINE_AA)
            cv2.circle(p, (d, d), px(2), c, -1, cv2.LINE_AA)
            z = out[ey - d:ey + d + 1, ex - d:ex + d + 1]
            cv2.add(z, p, dst=z)
    # Rosendo
    f = figura(t)[Y0 - FY:Y1 - FY, X0 - FX:X1 - FX]
    z = out[Y0:Y1, X0:X1]
    cv2.multiply(z, cv2.merge([255 - f[..., 3]]*3), dst=z, scale=1/255)
    cv2.add(z, f[..., :3], dst=z)
    # la lumbre tiembla sobre todo
    k = 0.10*np.sin(3*fase) + 0.06*np.sin(7*fase + 1) + 0.04*np.sin(11*fase + 2)
    out = cv2.addWeighted(out, 1, cv2.multiply(out, LUMBRE, scale=1/255), float(k), 0)
    # motas de polvo a la luz (a media resolución): suben, se apagan y vuelven a nacer, sin salto al cerrar el bucle
    m = np.zeros((H//2, W//2), np.uint8)
    for (mx, my, rad, vueltas, f0, brillo) in MOTAS:
        u = (vueltas*j/n + f0/6.28) % 1.0
        qx = mx + 13*K*np.sin(fase + f0)
        qy = my - u*(H/2)*0.25 + 6*K*np.sin(2*fase + f0)
        cv2.circle(m, (int(qx*8), int(qy*8)), int(rad*8), int(255*brillo*np.sin(np.pi*u)**0.5*(0.6 + 0.4*np.sin(3*fase + f0))), -1, cv2.LINE_AA, 3)
    m = cv2.GaussianBlur(m, (0, 0), 1.1*K)
    m = cv2.multiply(cv2.merge([m, m, m]), LUZ8, scale=0.45/255)
    out = cv2.add(out, cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR))
    enc.stdin.write(cv2.cvtColor(out, cv2.COLOR_BGR2RGB).tobytes())
    if len(sys.argv) > 4 and j in (0, 8, 55, 66, 100, 160, 197, 236):
        cv2.imwrite(f"{sys.argv[4]}/r_{idioma}_{j}.jpg", out)
enc.stdin.close()
enc.wait()
