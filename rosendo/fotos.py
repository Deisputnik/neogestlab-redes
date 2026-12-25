"""Fotos de Rosendo: el resumen de cada vídeo en una frase con guasa y su autor (orden del dueño, 24/12/2026).
Instagram y Facebook, con su historia. Se dibujan aquí mismo con las poses 3D ya hechas (coste 0). python3 fotos.py <salida> dibuja todas."""
import datetime as dt
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
HORAS = ("08:15", "15:00")     # Madrid, entre vídeo y vídeo
REDES = ("instagram", "facebook")
CAMARAS = ("medio", "lateral", "contrapicado", "lateral_der", "picado", "primer_plano")
COLORES = ((226, 176, 92), (255, 122, 89), (96, 205, 196), (255, 214, 64), (150, 200, 255))
CREMA = (250, 244, 230)


def datos():
    with open(os.path.join(RAIZ, "fotos.json"), encoding="utf-8") as f:
        return json.load(f)


def calendario(d=None):
    """[(fecha, foto)]: cada foto una sola vez, en orden, respetando las fechas fijas."""
    d = d or datos(); por = {f["de"]: f for f in d["fotos"]}; libres = [f for f in d["fotos"] if f["de"] not in d["fijas"].values()]
    salida, t = [], dt.datetime.fromisoformat(d["inicio"]); fijas = dict(d["fijas"])
    while libres or fijas:
        k = t.strftime("%Y-%m-%dT%H:%M")
        if k in fijas:
            salida.append((k, por[fijas.pop(k)]))
        elif libres:
            salida.append((k, libres.pop(0)))
        i = HORAS.index(t.strftime("%H:%M"))
        t = t.replace(hour=int(HORAS[1][:2]), minute=int(HORAS[1][3:])) if i == 0 else (t + dt.timedelta(days=1)).replace(hour=int(HORAS[0][:2]), minute=int(HORAS[0][3:]))
    return salida


def entradas(agenda):
    """Como episodios de la agenda, para que redes.py los programe igual que los vídeos."""
    eps = {e["slug"]: e for e in agenda["episodios"]}
    return [{"slug": "foto_" + f["de"], "idioma": "es", "fecha": k, "estado": "programado", "redes": list(REDES), "foto": f,
             "titulo": f["frase"].replace("*", ""), "descripcion": f"La idea es de {f['autor']}; el chiste, de Rosendo. Vídeo nuevo cada día en el perfil.\n\n"
             + " ".join(re.findall(r"#\w+", eps[f["de"]]["descripcion"].replace("#shorts", "")))
             + "\n\nRosendo es un personaje de ficción creado con IA."} for k, f in calendario() if f["de"] in eps]


def parte(palabras, mide, ancho):
    """Reparte las palabras en líneas; una palabra de una letra («y», «a», «o») nunca se queda colgando al final de la línea."""
    lineas, cur = [], []
    for w in palabras:
        if cur and mide(cur + [w]) > ancho:
            cola = [cur.pop()] if len(cur) > 1 and len(cur[-1][0].strip("¿¡«(")) == 1 else []
            lineas.append(cur); cur = cola
        cur.append(w)
    return lineas + [cur]


def dibuja(foto, historia, salida):
    from PIL import Image, ImageDraw, ImageFont
    n = [f["de"] for f in datos()["fotos"]].index(foto["de"]); W, H = 1080, 1920 if historia else 1350
    cam, color = CAMARAS[n % len(CAMARAS)], COLORES[n % len(COLORES)]
    im = Image.open(os.path.join(RAIZ, "poses", cam + "_base.jpg")).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    if not historia:
        y0 = {"contrapicado": 470, "picado": 420, "primer_plano": 430, "lateral": 260, "lateral_der": 260}.get(cam, 250); im = im.crop((0, y0, 1080, y0 + H))
    px = [0] * H
    for y in range(H):
        px[y] = int(238 * min(1, max(0, (y - H * 0.44) / (H * 0.24))))
    m = Image.new("L", (1, H)); m.putdata(px); im.paste((14, 9, 8), (0, 0), m.resize((W, H)))
    d = ImageDraw.Draw(im)

    def letra(t, peso=800):
        f = ImageFont.truetype(os.path.join(RAIZ, "piloto", "Playfair.ttf"), t); f.set_variation_by_axes([peso]); return f
    palabras, oro = [], False
    for p in foto["frase"].split():
        if "*" in p.lstrip("¿¡«(")[:1]: oro = True
        palabras.append((p.replace("*", ""), color if oro else CREMA))
        if "*" in p[1:]: oro = False
    for t in range(92, 50, -2):
        f = letra(t); mide = lambda lin: d.textlength(" ".join(x for x, _ in lin), font=f); lineas = parte(palabras, mide, W - 150)
        if len(lineas) <= 4: break
    for ancho in range(W - 150, 300, -10):   # mismas líneas, pero parejas: sin palabras sueltas al final
        otra = parte(palabras, mide, ancho)
        if len(otra) > len(lineas) or max(map(mide, otra)) > W - 150: break
        lineas = otra
    alto = int(t * 1.26); fondo = H - (330 if historia else 70); y = fondo - 120 - alto * len(lineas)
    for lin in lineas:
        esp = d.textlength(" ", font=f); x = (W - sum(d.textlength(w, font=f) for w, _ in lin) - esp * (len(lin) - 1)) / 2
        for w, c in lin:
            d.text((x, y), w, font=f, fill=c, stroke_width=4, stroke_fill=(14, 9, 8)); x += d.textlength(w, font=f) + esp
        y += alto
    d.line([(W / 2 - 60, y + 26), (W / 2 + 60, y + 26)], fill=color, width=4)
    for texto, t, c, dy in ((f"La idea, de {foto['autor']}. El chiste, de Rosendo.", 38, CREMA, 44), ("@filosofiaenloshuesos", 30, color, 96)):
        d.text(((W - d.textlength(texto, font=letra(t, 600))) / 2, y + dy), texto, font=letra(t, 600), fill=c)
    im.save(salida, quality=93)
    return salida


if __name__ == "__main__":
    for f_ in datos()["fotos"]:
        dibuja(f_, False, os.path.join(sys.argv[1], f_["de"] + ".jpg"))
    dibuja(datos()["fotos"][0], True, os.path.join(sys.argv[1], "zz_historia.jpg"))
