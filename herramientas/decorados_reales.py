"""Decorados de foto en los capítulos NUEVOS de El Jambo (orden del dueño 25/12/2026).

montar_episodio.py marca el eps.json con "decorados": "real" y gen_episodios.py llama a `aplicar` sobre las escenas del spec: el decorado de dibujo
pasa a su foto «…real» (el motor la desenfoca y oscurece al cargarla). El guion sigue diciendo el decorado de dibujo. Los capítulos sin la marca
(los que ya estaban en cola o publicados) no cambian. Respaldo: si falta la foto de ese momento (día o noche) o algo falla, se queda el dibujo; si la
foto no carga en el navegador, el motor pinta `respaldo`.
"""
import os

CARPETA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "render", "estudio", "public", "decorados3d")
REALES = {"salon": "salonreal", "salon2": "salonreal", "salon3d": "salonreal",
          "cocina": "cocinareal", "cocina2": "cocinareal", "cocina3d": "cocinareal",
          "dormitorio": "dormitorioreal", "dormitorio3d": "dormitorioreal",
          "bano3d": "banoreal", "pasillo3d": "pasilloreal",
          "portal": "portalreal", "portal3d": "portalreal", "calle": "callereal"}


def es_noche(bg):
    """Misma regla que esNoche3d (render/estudio/src/studio/decorados3d.js)."""
    if bg.get("luz") in ("noche", "dia"):
        return bg["luz"] == "noche"
    h = bg.get("hour")
    if h is not None:
        return h >= 20 or h < 7 or bool(bg.get("night"))
    return bool(bg.get("night"))


def fondo_real(bg, carpeta=CARPETA):
    """El mismo fondo con la foto, o `bg` sin tocar si no hay foto para él."""
    try:
        real = REALES.get(bg.get("set")) if bg.get("type") == "set" else None
        if not real or not os.path.getsize(os.path.join(carpeta, "%s_%s.jpg" % (real, "noche" if es_noche(bg) else "dia"))):
            return bg
        return {**bg, "set": real, "respaldo": bg["set"]}
    except Exception:   # sin foto o dato raro: decorado de dibujo, el capítulo nunca se para por esto
        return bg


def aplicar(ep, escenas, carpeta=CARPETA):
    if ep.get("decorados") != "real":
        return
    for sc in escenas:
        if isinstance(sc.get("background"), dict):
            sc["background"] = fondo_real(sc["background"], carpeta)
