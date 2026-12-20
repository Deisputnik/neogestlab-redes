"""Laboratorio de Vídeo · DECORADOS CON FOTO (gratis, sin IA de pago).
Convierte las fotos que el dueño sube a la app en decorados de dibujo para el motor de render: vertical 9:16, colores planos, contorno negro,
versión de día y de noche. El motor los pinta como cualquier decorado 3D: /decorados3d/<set>_dia.png y _noche.png.
Uso: decorados_foto.py <eps.json> [carpeta_salida]      (por defecto render/estudio/dist/decorados3d)
- Solo se procesan los decorados `foto_<id>` que el episodio usa de verdad (set del episodio o de alguna escena) y que vienen en ep["decorados_foto"] = {id: url}.
- La url solo puede ser de Base44 (https, hosts base44.*): la pone la app al subir la foto. Máx. 15 MB.
- No toca ningún decorado existente ni ningún archivo del repo; la carpeta de salida es la del motor ya compilado en el runner."""
import json, os, re, sys, urllib.parse, urllib.request

import cv2
import numpy as np

W, H = 1350, 2400                    # 9:16; el motor la escala (los decorados 3D del flujo son de 1620x2880)
FOTO = re.compile(r"^foto_[a-z0-9]{3,20}$")
MAX_BYTES = 15 * 1024 * 1024


def url_valida(u):
    p = urllib.parse.urlparse(str(u))
    return p.scheme == "https" and bool(p.hostname) and "base44" in p.hostname


def descargar(u):
    req = urllib.request.Request(u, headers={"User-Agent": "neogest-laboratorio"})
    with urllib.request.urlopen(req, timeout=40) as r:
        datos = r.read(MAX_BYTES + 1)
    if len(datos) > MAX_BYTES:
        raise ValueError("la foto pesa más de 15 MB")
    return datos


def leer(datos):
    # PIL respeta la orientación EXIF del móvil (cv2.imdecode no)
    from PIL import Image, ImageOps
    import io
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(datos))).convert("RGB")
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


def a_vertical(img):
    """Recorte centrado 9:16 (cover) a W x H."""
    h, w = img.shape[:2]
    k = max(W / w, H / h)
    img = cv2.resize(img, (int(w * k + 0.5), int(h * k + 0.5)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    h, w = img.shape[:2]
    x, y = (w - W) // 2, (h - H) // 2
    return img[y:y + H, x:x + W]


def dibujo(img):
    """Foto -> dibujo: suavizado que conserva bordes, colores planos (cuantizados), más saturación y contorno negro."""
    peq = cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA)         # filtrar a medio tamaño: 4 veces menos coste
    for _ in range(4):
        peq = cv2.bilateralFilter(peq, d=9, sigmaColor=40, sigmaSpace=9)
    gris = cv2.cvtColor(peq, cv2.COLOR_BGR2GRAY)
    gris = cv2.medianBlur(gris, 7)
    borde = cv2.adaptiveThreshold(gris, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 11, 7)   # 0 = línea
    # colores planos: k-means a 14 colores sobre una muestra pequeña, aplicado a toda la imagen
    muestra = cv2.resize(peq, (160, 284), interpolation=cv2.INTER_AREA).reshape(-1, 3).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    cv2.setRNGSeed(7)
    _, _, centros = cv2.kmeans(muestra, 14, None, crit, 2, cv2.KMEANS_PP_CENTERS)
    px = peq.reshape(-1, 1, 3).astype(np.float32)
    d = ((px - centros.reshape(1, -1, 3)) ** 2).sum(axis=2)
    plano = centros[d.argmin(axis=1)].reshape(peq.shape).astype(np.uint8)
    hsv = cv2.cvtColor(plano, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.25, 0, 255)                              # algo más de color: dibujo animado
    plano = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    linea = cv2.erode(borde, np.ones((2, 2), np.uint8))                           # engorda un poco el trazo negro
    plano = cv2.bitwise_and(plano, plano, mask=linea)
    plano = cv2.GaussianBlur(plano, (3, 3), 0)
    return cv2.resize(plano, (W, H), interpolation=cv2.INTER_CUBIC)


def noche(img):
    """Versión de noche: más oscura, tono azulado y viñeta suave."""
    f = img.astype(np.float32) * np.array([0.78, 0.55, 0.45], dtype=np.float32)    # BGR: baja el rojo y el verde más que el azul
    y, x = np.ogrid[:H, :W]
    v = 1 - 0.35 * (((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / 2
    return np.clip(f * v[..., None], 0, 255).astype(np.uint8)


def usados(ep):
    s = {ep.get("set")} | {e.get("set") for e in ep.get("escenas") or []}
    return sorted(x for x in s if isinstance(x, str) and FOTO.match(x))


def main():
    ep = json.load(open(sys.argv[1], encoding="utf-8"))[0]
    salida = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "render", "estudio", "dist", "decorados3d")
    fotos = ep.get("decorados_foto") if isinstance(ep.get("decorados_foto"), dict) else {}
    os.makedirs(salida, exist_ok=True)
    for sid in usados(ep):
        url = fotos.get(sid[5:])
        if not url_valida(url):
            raise SystemExit(f"ERROR: el decorado «{sid}» no tiene una foto válida (se sube desde la app del laboratorio).")
        try:
            base = a_vertical(leer(descargar(url)))
        except Exception as e:  # noqa: BLE001
            raise SystemExit(f"ERROR: no se pudo leer la foto del decorado «{sid}»: {str(e)[:120]}")
        d = dibujo(base)
        cv2.imwrite(os.path.join(salida, f"{sid}_dia.png"), d)
        cv2.imwrite(os.path.join(salida, f"{sid}_noche.png"), noche(d))
        print(f"decorado {sid}: dibujo listo ({W}x{H}, día y noche)")


if __name__ == "__main__":
    main()
