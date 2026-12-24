"""Norma visual «oscuro pero propio» (24/12/2026, equipo/biblia/02_imagen_corporativa.md) para los generadores en Python.
Solo estos colores y blanco; Montserrat; placas planas de radio 6 px (×3 en vídeo); sin degradados, brillos ni sombras.
El equivalente del estudio y de HyperFrames está en render/estudio/src/studio/brand.js."""
import os

FONDO = (7, 18, 38)          # #071226 azul noche
MARINO = (19, 48, 90)        # #13305A placas
TURQUESA = (18, 184, 200)    # #12B8C8 acción y pistas
VERDE = (141, 198, 63)       # #8DC63F acento / hecho
FONDO_CLARO = (243, 246, 251)  # hsl(214 47% 97%): lienzo de los modos dibujados (tinta oscura)
BLANCO = (255, 255, 255)
GRIS = (184, 198, 220)
RADIO = 18                   # 6 px a la escala de 1080 de ancho
PISTA = 3
MONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Montserrat-VF.ttf")


def fuente(tam, peso="ExtraBold"):
    from PIL import ImageFont
    f = ImageFont.truetype(MONT, int(tam))
    try:
        f.set_variation_by_name(peso)
    except Exception:
        pass
    return f


def placa(d, caja, filo=False, alfa=255, color=None):
    """Placa plana marino; con `filo`, borde de pista turquesa (o `color`) y un nodo en la esquina."""
    a = int(alfa)
    borde = (color or TURQUESA) + (a,)
    d.rounded_rectangle(caja, RADIO, fill=MARINO + (a,), outline=borde if filo else None, width=PISTA)
    if filo:
        x, y, r = caja[0], caja[1], PISTA * 3
        d.ellipse([x - r, y - r, x + r, y + r], fill=borde)


def pistas(d, w, h, alfa=255):
    """Pistas finas con nodos en los márgenes (la «N» de circuitos como estructura)."""
    col = MARINO + (int(alfa),)
    for x0, x1, y in ((0, 0.22, 0.09), (1, 0.79, 0.17), (0, 0.34, 0.86), (1, 0.64, 0.92)):
        d.line([(x0 * w, y * h), (x1 * w, y * h)], fill=col, width=PISTA)
        r = PISTA * 3
        d.ellipse([x1 * w - r, y * h - r, x1 * w + r, y * h + r], fill=col)
