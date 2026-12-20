"""Laboratorio de Vídeo · análisis de una foto de cara (gratis, OpenCV). Entrada: variable PAYLOAD (json {url}); argumentos: salida .json y salida .png.
Escribe {aspecto, avisos, detectada} y un PNG RGBA 256x256 con la cabeza ya dibujada (vista previa de «usar la cara de la foto»). No toca nada del flujo."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2  # noqa: E402
import cara_lib as C  # noqa: E402

url = str(json.loads(os.environ["PAYLOAD"]).get("url") or "")
salida_json, salida_png = sys.argv[1], sys.argv[2]
img, caja, ok, mascara = C.preparar(url)
aspecto, avisos = C.analizar(img, caja, mascara)
if not ok:
    avisos.insert(0, "No he detectado la cara con claridad: usa una foto de frente, con la cara grande y bien iluminada")
cabeza = C.cabeza_dibujo(img, caja, mascara)
cv2.imwrite(salida_png, cv2.resize(cabeza, (256, 256), interpolation=cv2.INTER_AREA))
json.dump({"aspecto": aspecto, "avisos": avisos, "detectada": bool(ok)}, open(salida_json, "w"), ensure_ascii=False)
print(f"cara: detectada={ok} · aspecto={len(aspecto)} rasgos")
