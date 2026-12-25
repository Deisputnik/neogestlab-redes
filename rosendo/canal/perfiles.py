"""Imágenes de los perfiles de Rosendo a partir de lo que pinta 3d/canal_arte.py (sin coste).
Uso: python3 perfiles.py <carpeta con avatar.png, figura.png y sala.png>   -> avatar_canal.png, avatar_english.png, banner_canal.jpg, banner_english.jpg, portada_facebook.jpg"""
import os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
aqui = os.path.dirname(os.path.abspath(__file__)); origen = sys.argv[1]
ORO, CREMA = (226, 176, 92), (250, 244, 230)

def retrato(sal, centro, borde, lado=1080):
    """Rosendo recortado sobre fondo liso de estudio, con luz detrás de la cabeza: se reconoce hasta en un círculo de 40 píxeles."""
    im = cv2.imread(f"{origen}/avatar.png", cv2.IMREAD_UNCHANGED).astype(np.float32); h, w = im.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.clip(np.hypot((xx-w*0.5)/(w*0.62), (yy-h*0.42)/(h*0.62)), 0, 1)[..., None]
    fondo = np.float32(centro[::-1])*(1-d)**1.3 + np.float32(borde[::-1])*(1-(1-d)**1.3)
    a = im[..., 3:]/255; sombra = cv2.GaussianBlur(np.roll(a[..., 0], (14, 0), (0, 1)), (0, 0), 26)[..., None]*0.35   # la figura se despega del fondo
    out = fondo*(1-sombra*(1-a)) ; out = out*(1-a) + im[..., :3]*a
    out += np.random.default_rng(7).normal(0, 1.1, (h, w, 1))   # grano mínimo: evita bandas en el degradado
    cv2.imwrite(f"{aqui}/{sal}", cv2.resize(np.clip(out, 0, 255).astype(np.uint8), (lado, lado), interpolation=cv2.INTER_AREA))

FUENTE = f"{aqui}/../piloto/Playfair.ttf"
def letra(px, peso):
    f = ImageFont.truetype(FUENTE, px); f.set_variation_by_axes([peso]); return f

def linea(d, x, y, trozos, f):
    """Escribe una línea con trozos de distinto color y devuelve dónde acaba."""
    for t, c in trozos: d.text((x, y), t, font=f, fill=c, anchor="ls"); x += d.textlength(t, font=f)
    return x

def fondo(W, H, tinte, foco):
    """Biblioteca desenfocada y oscurecida, con un halo cálido detrás de Rosendo (foco = x, y, radio) y las esquinas apagadas."""
    s = cv2.imread(f"{origen}/sala.png")[..., :3]; k = max(W/s.shape[1], H/s.shape[0])
    p = cv2.resize(s, (480, round(480*s.shape[0]/s.shape[1])), interpolation=cv2.INTER_AREA); p = cv2.GaussianBlur(p, (0, 0), 3.2*480/(s.shape[1]*k)*2560/480*W/2560)
    p = cv2.resize(p, (round(s.shape[1]*k), round(s.shape[0]*k)), interpolation=cv2.INTER_CUBIC).astype(np.float32); y0 = (p.shape[0]-H)//2; x0 = (p.shape[1]-W)//2; p = p[y0:y0+H, x0:x0+W]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); luz = np.exp(-(((xx-foco[0])/foco[2])**2+((yy-foco[1])/foco[2])**2))[..., None]
    borde = np.clip(1-((xx-W/2)/(W*0.72))**2-((yy-H/2)/(H*0.95))**2, 0.25, 1)[..., None]
    p = p*(0.40+0.42*luz)*borde + np.float32(tinte[::-1])*0.30*borde + np.float32((60, 110, 190))*0.20*luz
    return p + np.random.default_rng(7).normal(0, 1.2, (H, W, 1))

def cabecera(sal, W, H, tinte, fig, titulo, lema, px, x, y, aire=1.02):
    """Portada: fondo + Rosendo recortado (fig = escala, x, y de su esquina) + título de dos líneas y lema a su derecha."""
    e, fx, fy = fig; im = cv2.imread(f"{origen}/figura.png", cv2.IMREAD_UNCHANGED); im = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_LANCZOS4).astype(np.float32)
    out = fondo(W, H, tinte, (fx+375*1.6*e, fy+300*1.6*e, 620*1.6*e)); h, w = im.shape[:2]
    X0, Y0, X1, Y1 = max(0, fx), max(0, fy), min(W, fx+w), min(H, fy+h); capa = np.zeros((H, W, 4), np.float32); capa[Y0:Y1, X0:X1] = im[Y0-fy:Y1-fy, X0-fx:X1-fx]
    a = capa[..., 3:]/255; s = cv2.resize(cv2.GaussianBlur(cv2.resize(a[..., 0], (W//4, H//4), interpolation=cv2.INTER_AREA), (0, 0), 9*e), (W, H))[..., None]*0.45
    out = out*(1-s*(1-a))*(1-a) + capa[..., :3]*a; out = np.clip(out, 0, 255).astype(np.uint8)
    t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t); f = letra(px, 800); g = letra(round(px*0.46), 560)
    linea(d, x, y, titulo[0], f); linea(d, x, y+round(px*aire), titulo[1], f); yr = y+round(px*(aire+0.44))
    d.rounded_rectangle((x+4, yr, x+4+round(px*1.15), yr+max(3, round(px*0.045))), 4, fill=ORO+(255,)); linea(d, x+2, yr+round(px*0.70), [(lema, CREMA)], g)
    t = np.array(t).astype(np.float32); at = t[..., 3:]/255; so = cv2.GaussianBlur(np.roll(at[..., 0], (round(px*0.03),)*2, (0, 1)), (0, 0), px*0.10)[..., None]
    out = out*(1-np.clip(so*1.1, 0, 0.8)); out = out*(1-at) + t[..., 2::-1]*at
    cv2.imwrite(f"{aqui}/{sal}", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])

if __name__ == "__main__":
    VERDE, GRANATE = (18, 58, 46), (70, 18, 22)
    retrato("avatar_canal.png", (58, 122, 96), (12, 34, 28))        # verde sillón: español
    retrato("avatar_english.png", (150, 58, 52), (44, 12, 14))      # granate pajarita: inglés, para distinguir los dos canales
    # YouTube: en el ordenador solo se ve la franja central (y 508-931) y en el móvil, su centro (x 507-2053). La cara y el título van dentro; el resto es para la tele.
    es = [[("Filosofía", CREMA)], [("en los ", CREMA), ("huesos", ORO)]]; en = [[("Philosophy", CREMA)], [("to the ", CREMA), ("Bone", ORO)]]
    cabecera("banner_canal.jpg", 2560, 1440, VERDE, (0.56, 540, 414), es, "Sabios antiguos, líos de hoy", 114, 1235, 640)
    cabecera("banner_english.jpg", 2560, 1440, GRANATE, (0.56, 540, 414), en, "Ancient sages, modern messes", 114, 1235, 640)
    # Facebook: el ordenador enseña todo (2,63:1) y el móvil recorta los lados (x 398-2062); la foto de perfil tapa abajo a la izquierda.
    cabecera("portada_facebook.jpg", 2460, 936, VERDE, (0.86, 290, -95), es, "Sabios antiguos, líos de hoy", 122, 1245, 415)
