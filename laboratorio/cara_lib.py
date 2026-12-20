"""Laboratorio de Vídeo · CARA DESDE UNA FOTO (gratis, solo OpenCV; nada de IA de pago).
Dos servicios para un personaje nuevo, a partir de una foto de cara (normalmente generada por IA):
  analizar(img)      -> rasgos para el editor de aspecto (piel, pelo, barba, bigote, gafas, peinado) con colores medidos en la foto.
  cabeza_dibujo(img) -> PNG RGBA de la cabeza (pelo incluido) pasada a dibujo: colores planos y contorno negro, para pintarla como cabeza del personaje.
Todo es aproximado: el dueño ve el resultado y lo retoca en el editor antes de crear el personaje.
La url solo puede ser de Base44 (https, hosts base44.*): la pone la app al subir la foto. Máx. 15 MB."""
import io, urllib.parse, urllib.request

import cv2
import numpy as np

MAX_BYTES = 15 * 1024 * 1024
LADO = 512            # lado del PNG de la cabeza
ESCALA = 2.0          # el recorte mide ESCALA veces el ancho de la cara (el motor lo pinta con la misma proporción)


def url_valida(u):
    p = urllib.parse.urlparse(str(u))
    return p.scheme == "https" and bool(p.hostname) and "base44" in p.hostname


def descargar(u):
    if not url_valida(u):
        raise ValueError("url de foto no válida")
    req = urllib.request.Request(u, headers={"User-Agent": "neogest-laboratorio"})
    with urllib.request.urlopen(req, timeout=40) as r:
        datos = r.read(MAX_BYTES + 1)
    if len(datos) > MAX_BYTES:
        raise ValueError("la foto pesa más de 15 MB")
    return datos


def leer(datos):
    from PIL import Image, ImageOps   # PIL respeta la orientación EXIF del móvil
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(datos))).convert("RGB")
    img = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    h, w = img.shape[:2]
    k = 900 / max(h, w)
    if k < 1:
        img = cv2.resize(img, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA)
    return img


def hexc(bgr):
    b, g, r = [int(max(0, min(255, round(v)))) for v in bgr]
    return f"#{r:02x}{g:02x}{b:02x}"


def mediana(img, cx, cy, rx, ry):
    h, w = img.shape[:2]
    x0, x1 = int(max(0, cx - rx)), int(min(w, cx + rx))
    y0, y1 = int(max(0, cy - ry)), int(min(h, cy + ry))
    if x1 <= x0 or y1 <= y0:
        return np.array([128.0, 128.0, 128.0])
    return np.median(img[y0:y1, x0:x1].reshape(-1, 3), axis=0)


def lum(c):
    return 0.114 * c[0] + 0.587 * c[1] + 0.299 * c[2]


def dist(a, b):
    return float(np.linalg.norm(np.asarray(a, float) - np.asarray(b, float)))


def detectar(img):
    """Caja (x, y, w, h) de la cara y si se ha detectado de verdad. Sin detección: cuadrado centrado (aviso)."""
    gris = cv2.equalizeHist(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    h, w = gris.shape
    for fichero in ("haarcascade_frontalface_default.xml", "haarcascade_frontalface_alt2.xml"):
        casc = cv2.CascadeClassifier(cv2.data.haarcascades + fichero)
        for escala, vec in ((1.1, 5), (1.05, 3)):
            caras = casc.detectMultiScale(gris, scaleFactor=escala, minNeighbors=vec, minSize=(max(40, w // 10), max(40, h // 10)))
            if len(caras):
                x, y, fw, fh = max(caras, key=lambda c: c[2] * c[3])
                return (int(x), int(y), int(fw), int(fh)), True
    lado = int(min(w, h) * 0.5)
    return (int((w - lado) / 2), int(h * 0.25), lado, lado), False


def mascara_cabeza(img, caja):
    """GrabCut: cabeza + pelo recortados del fondo. Devuelve máscara uint8 0/255 del tamaño de img (cortada a la altura de la barbilla)."""
    h, w = img.shape[:2]
    x, y, fw, fh = caja
    k = 420 / max(h, w)
    peq = cv2.resize(img, (max(2, int(w * k)), max(2, int(h * k))), interpolation=cv2.INTER_AREA) if k < 1 else img.copy()
    k = peq.shape[1] / w
    ph, pw = peq.shape[:2]
    rx0, ry0 = max(1, int((x - 0.35 * fw) * k)), max(1, int((y - 0.5 * fh) * k))
    rx1, ry1 = min(pw - 1, int((x + 1.35 * fw) * k)), min(ph - 1, int((y + 1.15 * fh) * k))
    m = np.full((ph, pw), cv2.GC_BGD, np.uint8)
    m[ry0:ry1, rx0:rx1] = cv2.GC_PR_FGD
    cx0, cy0 = int((x + 0.25 * fw) * k), int((y + 0.2 * fh) * k)
    cx1, cy1 = int((x + 0.75 * fw) * k), int((y + 0.85 * fh) * k)
    m[cy0:cy1, cx0:cx1] = cv2.GC_FGD
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(peq, m, None, bg, fg, 4, cv2.GC_INIT_WITH_MASK)
        sal = np.where((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    except cv2.error:
        sal = np.zeros((ph, pw), np.uint8)
        cv2.ellipse(sal, (int((x + fw / 2) * k), int((y + fh / 2) * k)), (int(fw * 0.5 * k), int(fh * 0.6 * k)), 0, 0, 360, 255, -1)
    # mayor componente, sin huecos
    n, lab, st, _ = cv2.connectedComponentsWithStats(sal)
    if n > 1:
        mayor = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        sal = np.where(lab == mayor, 255, 0).astype(np.uint8)
    cont, _ = cv2.findContours(sal, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    sal[:] = 0
    cv2.drawContours(sal, cont, -1, 255, -1)
    sal = cv2.resize(sal, (w, h), interpolation=cv2.INTER_LINEAR)
    sal = cv2.morphologyEx(sal, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    # nada por debajo de la barbilla (el cuello y la ropa los pone el motor): mandíbula redondeada en vez de un corte recto
    jaula = np.zeros_like(sal)
    cv2.ellipse(jaula, (int(x + fw / 2), int(y + fh * 0.47)), (int(fw * 0.62), int(fh * 0.62)), 0, 0, 360, 255, -1)
    corte = int(y + fh * 0.62)
    sal[corte:, :] = cv2.bitwise_and(sal[corte:, :], jaula[corte:, :])
    return sal


def analizar(img, caja=None, mascara=None):
    """Rasgos del editor de aspecto a partir de la foto. Devuelve (aspecto, avisos)."""
    avisos = []
    if caja is None:
        caja, ok = detectar(img)
        if not ok:
            avisos.append("No he detectado la cara con claridad: los rasgos pueden fallar")
    x, y, fw, fh = caja
    h, w = img.shape[:2]
    if mascara is None:
        mascara = mascara_cabeza(img, caja)
    a = {}
    # piel: mejillas y frente
    piel = np.median(np.stack([mediana(img, x + 0.27 * fw, y + 0.62 * fh, 0.06 * fw, 0.05 * fh), mediana(img, x + 0.73 * fw, y + 0.62 * fh, 0.06 * fw, 0.05 * fh),
                               mediana(img, x + 0.5 * fw, y + 0.17 * fh, 0.1 * fw, 0.04 * fh)]), axis=0)
    a["piel"] = hexc(piel)
    # fondo: esquinas de la foto
    fondo = np.median(np.stack([mediana(img, 0.05 * w, 0.05 * h, 0.04 * w, 0.04 * h), mediana(img, 0.95 * w, 0.05 * h, 0.04 * w, 0.04 * h)]), axis=0)
    # pelo: justo encima de la frente (dentro de la máscara)
    arriba = mediana(img, x + 0.5 * fw, y - 0.08 * fh, 0.22 * fw, 0.05 * fh)
    en_mascara = mascara[int(max(0, min(h - 1, y - 0.08 * fh))), int(max(0, min(w - 1, x + 0.5 * fw)))] > 0
    calvo = (not en_mascara) or dist(arriba, piel) < 38 or dist(arriba, fondo) < 22
    if calvo:
        a["peinado"], a["calvo"] = "calvo", True
        pelo = mediana(img, x + 0.12 * fw, y + 0.3 * fh, 0.04 * fw, 0.1 * fh) if lum(piel) > 60 else arriba
        if dist(pelo, piel) < 38:
            pelo = piel * 0.45
        a["pelo"] = hexc(pelo)
    else:
        a["pelo"] = hexc(arriba)
        fila = lambda yy: int((mascara[int(max(0, min(h - 1, yy)))] > 0).sum())
        ancho_barbilla, ancho_cara = fila(y + 0.95 * fh), fw
        ancho_cima = fila(y - 0.15 * fh)
        if ancho_cima > 1.7 * fw:
            a["peinado"] = "afro"
        elif ancho_barbilla > 1.5 * ancho_cara:
            a["peinado"] = "largo"
        else:
            a["peinado"] = "normal"
    pelo_c = np.array([int(a["pelo"][5:7], 16), int(a["pelo"][3:5], 16), int(a["pelo"][1:3], 16)], float)
    # bigote y barba: zonas oscuras (parecidas al pelo) donde la cara debería ser piel
    labio = mediana(img, x + 0.5 * fw, y + 0.69 * fh, 0.12 * fw, 0.025 * fh)
    barbilla = mediana(img, x + 0.5 * fw, y + 0.88 * fh, 0.16 * fw, 0.04 * fh)
    mejilla_b = mediana(img, x + 0.2 * fw, y + 0.78 * fh, 0.05 * fw, 0.06 * fh)
    oscuro = lambda c: lum(piel) - lum(c) > 34 and dist(c, pelo_c) < dist(c, piel)
    if oscuro(labio) and not calvo or (oscuro(labio) and lum(pelo_c) < 120):
        a["bigote"] = True
    if oscuro(barbilla):
        a["barba"] = "larga" if oscuro(mejilla_b) else "perilla" if not oscuro(mejilla_b) and dist(barbilla, pelo_c) < 60 and oscuro(labio) is False else "corta"
        a["barbaColor"] = a["pelo"]
    # gafas: la cascada «con gafas» ve ojos y la normal no, o la zona de los ojos es muy oscura (de sol)
    gris = cv2.equalizeHist(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    banda = gris[int(max(0, y + 0.22 * fh)):int(min(h, y + 0.52 * fh)), int(max(0, x)):int(min(w, x + fw))]
    if banda.size > 400:
        normal = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye.xml").detectMultiScale(banda, 1.1, 4, minSize=(fw // 10, fw // 10))
        gafas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye_tree_eyeglasses.xml").detectMultiScale(banda, 1.1, 4, minSize=(fw // 10, fw // 10))
        ojos_c = cv2.cvtColor(img[int(max(0, y + 0.3 * fh)):int(min(h, y + 0.45 * fh)), int(max(0, x + 0.15 * fw)):int(min(w, x + 0.85 * fw))], cv2.COLOR_BGR2GRAY)
        if ojos_c.size and float(np.mean(ojos_c)) < 0.42 * lum(piel) and lum(piel) > 80:
            a["gafasTipo"], a["gafas"] = "sol", True
        elif len(normal) < 2 and len(gafas) >= 2:
            a["gafasTipo"], a["gafas"] = "normales", True
    avisos.append("Rasgos medidos en la foto: revísalos y retócalos antes de crear el personaje")
    return a, avisos


def _cuantizar(bgr, mascara, colores=11):
    muestra = bgr[mascara > 0]
    if len(muestra) < colores * 4:
        return bgr
    muestra = cv2.resize(muestra.reshape(-1, 1, 3), (1, min(len(muestra), 6000)), interpolation=cv2.INTER_AREA).reshape(-1, 3).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, _, centros = cv2.kmeans(muestra, colores, None, crit, 2, cv2.KMEANS_PP_CENTERS)
    centros = centros.astype(np.float32)
    plano = bgr.reshape(-1, 3).astype(np.float32)
    d = ((plano[:, None, :] - centros[None, :, :]) ** 2).sum(axis=2)
    return centros[np.argmin(d, axis=1)].reshape(bgr.shape).astype(np.uint8)


def cabeza_dibujo(img, caja=None, mascara=None):
    """RGBA LADO x LADO: la cabeza recortada y pasada a dibujo. El centro de la caja de la cara queda en el centro del PNG
    y el recorte mide ESCALA veces el ancho de la cara (así la pinta el motor, ver characters.js)."""
    if caja is None:
        caja, _ = detectar(img)
    if mascara is None:
        mascara = mascara_cabeza(img, caja)
    x, y, fw, fh = caja
    lado = int(fw * ESCALA)
    cx, cy = int(x + fw / 2), int(y + fh / 2)
    M = np.float32([[LADO / lado, 0, LADO / 2 - cx * LADO / lado], [0, LADO / lado, LADO / 2 - cy * LADO / lado]])
    col = cv2.warpAffine(img, M, (LADO, LADO), flags=cv2.INTER_AREA if lado > LADO else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    mas = cv2.warpAffine(mascara, M, (LADO, LADO), flags=cv2.INTER_LINEAR, borderValue=0)
    mas = cv2.GaussianBlur(mas, (0, 0), 1.6)
    mas = np.where(mas > 127, 255, 0).astype(np.uint8)
    # dibujo: suavizado que conserva bordes, colores planos, trazo negro en las líneas fuertes
    for _ in range(3):
        col = cv2.bilateralFilter(col, d=9, sigmaColor=45, sigmaSpace=9)
    gris = cv2.medianBlur(cv2.cvtColor(col, cv2.COLOR_BGR2GRAY), 5)
    linea = cv2.adaptiveThreshold(gris, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 7)
    plano = _cuantizar(col, mas)
    hsv = cv2.cvtColor(plano, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.minimum(255, hsv[..., 1] * 1.12)
    plano = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    plano[linea == 0] = (24, 20, 20)
    # contorno de la cabeza
    cont, _ = cv2.findContours(mas, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(plano, cont, -1, (24, 20, 20), 4)
    alfa = cv2.GaussianBlur(mas, (0, 0), 0.9)
    return np.dstack([plano, alfa])


def preparar(url):
    """url -> (img, caja, detectada, mascara)."""
    img = leer(descargar(url))
    caja, ok = detectar(img)
    return img, caja, ok, mascara_cabeza(img, caja)
