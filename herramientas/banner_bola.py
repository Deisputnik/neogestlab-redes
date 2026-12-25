"""Banner de vídeo del canal de YouTube de Neogest Lab: la bola del mundo girando (clip de marca), sola. Bucle de 12 s sin salto (ida y vuelta suave).

Sin letras: YouTube pone encima el nombre y el logo del canal (en ordenador solo se ve la franja de arriba; en móvil, el centro).
Uso: python3 herramientas/banner_bola.py <clip de la bola en vertical.mp4> <salida.mp4>
Después se comprime a menos de 3,8 MB (HEVC en dos pasadas, unos 2.300 kbps) para poder subirlo desde el navegador.
"""
import cv2, numpy as np, subprocess, sys
W, H, FPS, T = 1920, 1080, 24, 12.0
cap = cv2.VideoCapture(sys.argv[1]); src = []
while True:
    ok, f = cap.read()
    if not ok: break
    src.append(cv2.rotate(f, cv2.ROTATE_90_CLOCKWISE))      # 1280x720: la bola entera a lo ancho, cortada arriba y abajo
N = len(src); gris = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in src]
yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32); flujo = {}
def entre(p):
    """Fotograma en la posición fraccionaria p, interpolado por flujo óptico (sin imagen doble)."""
    i = min(int(p), N-2); a = p - i
    if a < 0.02: return src[i]
    if a > 0.98: return src[i+1]
    if i not in flujo: flujo[i] = cv2.calcOpticalFlowFarneback(gris[i], gris[i+1], None, 0.5, 4, 25, 3, 7, 1.5, 0)
    fl = flujo[i]
    a = np.float32(a)
    A = cv2.remap(src[i], xx - a*fl[..., 0], yy - a*fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    B = cv2.remap(src[i+1], xx + (1-a)*fl[..., 0], yy + (1-a)*fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(A, float(1-a), B, float(a), 0)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
# sin letras: en el canal ya salen el nombre y el logo encima; solo un borde algo más oscuro
oscuro = cv2.merge([np.clip(255*(1.0 - 0.30*np.clip((((X-W/2)/(W*0.62))**2 + ((Y-H/2)/(H*0.80))**2), 0, 1)), 0, 255).astype(np.uint8)]*3)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
n = int(T*FPS)
for j in range(n):
    p = (N-1)*0.5*(1 - np.cos(2*np.pi*j/n))                                 # ida y vuelta con arranque y frenada suaves
    f = cv2.resize(entre(p), (W, H), interpolation=cv2.INTER_LANCZOS4)
    f = cv2.addWeighted(f, 1.35, cv2.GaussianBlur(f, (0, 0), 2.2), -0.35, 0)
    f = cv2.multiply(f, oscuro, scale=1/255); enc.stdin.write(cv2.cvtColor(f, cv2.COLOR_BGR2RGB).tobytes())
enc.stdin.close(); enc.wait()
