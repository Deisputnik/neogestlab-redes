"""Plano y color con los que abre cada capítulo (y, por tanto, su portada). Rotan por orden de publicación en su canal:
dos capítulos cercanos nunca abren igual. 7 planos x 5 colores = 35 portadas distintas antes de repetir combinación."""
import json
import zlib

CAMARAS = ["medio", "lateral", "contrapicado", "primer_plano", "lateral_der", "picado", "general"]
COLORES = [(226, 176, 92), (255, 122, 89), (96, 205, 196), (255, 214, 64), (150, 200, 255)]   # oro, coral, turquesa, amarillo, celeste


def orden(slug, agenda):
    """Puesto del capítulo en su canal por fecha; si no está en la agenda, un número fijo sacado del nombre."""
    try:
        eps = json.load(open(agenda, encoding="utf-8"))["episodios"]
        mio = next(e for e in eps if e["slug"] == slug)
        return sorted((e["fecha"], e["slug"]) for e in eps if e["idioma"] == mio["idioma"]).index((mio["fecha"], slug))
    except (OSError, StopIteration):
        return zlib.crc32(slug.encode())


def elige(slug, agenda, disponibles):
    cams = [c for c in CAMARAS if c in disponibles]
    if slug.endswith("_r1"):   # segunda versión: nunca con el plano del original (los primeros 17 abrían todos con primer_plano)
        n = orden(slug[:-3], agenda) + 3
        cams = [c for c in cams if c not in ("primer_plano", elige(slug[:-3], agenda, disponibles)[0])] or cams
    else:
        n = orden(slug, agenda)
    return (cams[n % len(cams)] if cams else None), COLORES[n % len(COLORES)]
