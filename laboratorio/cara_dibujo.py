"""Laboratorio de Vídeo · CARA DE FOTO COMO CABEZA (gratis, OpenCV). Para cada personaje nuevo con aspecto.cara_url (foto subida a Base44) deja en el motor
compilado el dibujo de su cabeza: <salida>/caras/<slug>.png (RGBA 512x512, pelo incluido, colores planos y contorno negro).
Uso: cara_dibujo.py <eps.json> [carpeta_dist]      (por defecto render/estudio/dist)
Si una foto falla, se avisa y ese personaje se dibuja con su cabeza de siempre. No toca nada del repo; la carpeta es la del motor ya compilado en el runner."""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2  # noqa: E402
import cara_lib as C  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
eps = json.load(open(sys.argv[1], encoding="utf-8"))
dist = sys.argv[2] if len(sys.argv) > 2 else os.path.join(RAIZ, "render", "estudio", "dist")
hechas = set()
for ep in eps if isinstance(eps, list) else [eps]:
    for slug, d in (ep.get("personajes_extra") or {}).items():
        url = ((d or {}).get("aspecto") or {}).get("cara_url")
        if not url or slug in hechas or not re.match(r"^[a-z0-9_]{2,30}$", slug):
            continue
        hechas.add(slug)
        try:
            img, caja, ok, mascara = C.preparar(url)
            if not ok:
                print(f"AVISO cara de «{slug}»: no se detectó la cara con claridad; se usa el centro de la foto")
            os.makedirs(os.path.join(dist, "caras"), exist_ok=True)
            cv2.imwrite(os.path.join(dist, "caras", f"{slug}.png"), C.cabeza_dibujo(img, caja, mascara))
            print(f"cara de «{slug}»: dibujo listo")
        except Exception as e:  # noqa: BLE001
            print(f"AVISO cara de «{slug}»: {str(e)[:150]}; se dibuja con su cabeza de siempre")
