"""Segundas versiones («rehechos») de los episodios en español que no despegan (orden del dueño, 24/12/2026).

Misma voz ya guardada (coste 0) con otro titular, otro plano de apertura, otros cortes, otra música y un 6 % más de ritmo.
Van a Instagram, TikTok y Facebook, con su historia; a YouTube no, porque su tope diario de subidas se reserva para los capítulos nuevos.
Se guardan en agenda.json («rehechos») para que la fecha de cada uno no cambie nunca. Nombre: <slug>_r1.
"""
import datetime as dt
import json
import os

RAIZ = os.path.dirname(os.path.abspath(__file__))
HORAS = ("09:30", "11:30", "16:30")     # Madrid; los capítulos nuevos salen a las 13:30, 19:00 y 21:30
ESPERA = 2                     # días que se deja respirar al original
REDES = ("instagram", "tiktok", "facebook")


def datos():
    with open(os.path.join(RAIZ, "rehechos.json"), encoding="utf-8") as f:
        return json.load(f)


def planifica(agenda, ahora, dias=3, d=None):
    """Añade los rehechos que falten hasta cubrir `dias`. Devuelve los nuevos. Nunca cambia los ya puestos."""
    d, lista, nuevos = d or datos(), agenda.setdefault("rehechos", []), []
    hechos, ocupadas = {r["de"] for r in lista}, {r["fecha"] for r in lista}
    origen = sorted((e for e in agenda["episodios"] if e["idioma"] == "es" and e["estado"] == "programado" and e["slug"] not in d["no"]),
                    key=lambda e: e["fecha"])
    for n in range(dias + 1):
        for h in HORAS:
            f = f"{ahora.date() + dt.timedelta(days=n)}T{h}"
            if f in ocupadas or f < (ahora + dt.timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M"):
                continue
            tope = (dt.datetime.fromisoformat(f) - dt.timedelta(days=ESPERA)).strftime("%Y-%m-%dT%H:%M")
            e = next((e for e in origen if e["slug"] not in hechos and e["fecha"][:10] <= tope[:10]), None)
            redes = [r for r in REDES if e and r not in d["funciona"].get(e["slug"], [])]
            if not e or not redes:
                continue
            r = {"slug": e["slug"] + "_r1", "de": e["slug"], "idioma": "es", "fecha": f, "estado": "programado", "redes": redes,
                 "titulo": d["versiones"].get(e["slug"], {}).get("titulo", e["titulo"]), "descripcion": e["descripcion"]}
            lista.append(r); nuevos.append(r); hechos.add(e["slug"]); ocupadas.add(f)
    return nuevos
