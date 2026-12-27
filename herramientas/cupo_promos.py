#!/usr/bin/env python3
"""Promos a 2 por semana: martes y viernes a las 13:40 (orden del dueño 27/12/2026). Recoloca las promos de cola/ cada ciclo."""
import datetime as dt
import glob
import json
import os
import re
from zoneinfo import ZoneInfo

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MADRID = ZoneInfo("Europe/Madrid")
DIAS = (1, 4)   # martes y viernes
HORA = (13, 40)


def _j(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def es_promo(carpeta, post):
    nombre = os.path.basename(carpeta)
    return (post or {}).get("tipo", "reel") == "reel" and bool(re.match(r"\d+_", nombre)) and "jambo" not in nombre and "sabias" not in nombre


def dias_usados(raiz=None):
    usados = set()
    for f in glob.glob(os.path.join(raiz or RAIZ, "publicados", "*", "resultado.json")):
        d = os.path.dirname(f)
        if not es_promo(d, _j(os.path.join(d, "post.json"))):
            continue
        try:
            usados.add(dt.datetime.fromisoformat(str(_j(f)["publicado"]).replace("Z", "+00:00")).astimezone(MADRID).date())
        except Exception:
            continue
    return usados


def planificar(ahora=None, raiz=None):
    """[(carpeta, cuando)] de las promos que hay que mover."""
    raiz = raiz or RAIZ
    ahora = (ahora or dt.datetime.now(dt.timezone.utc)).astimezone(MADRID)
    cola = []
    for d in glob.glob(os.path.join(raiz, "cola", "*")):
        post = _j(os.path.join(d, "post.json"))
        if post and post.get("cuando") and es_promo(d, post):
            cola.append((dt.datetime.fromisoformat(post["cuando"].replace("Z", "+00:00")), d))
    usados, dia, cambios = dias_usados(raiz), ahora.date(), []
    for actual, d in sorted(cola):
        while True:
            hueco = dt.datetime(dia.year, dia.month, dia.day, *HORA, tzinfo=MADRID)
            # el hueco de hoy vale hasta 4 h después (el ciclo puede llegar tarde)
            if dia.weekday() in DIAS and dia not in usados and ahora <= hueco + dt.timedelta(hours=4):
                break
            dia += dt.timedelta(days=1)
        if actual.astimezone(MADRID) != hueco:
            cambios.append((d, hueco))
        dia += dt.timedelta(days=1)
    return cambios


def main():
    for d, hueco in planificar():
        ruta = os.path.join(d, "post.json")
        post = _j(ruta)
        post["cuando"] = hueco.isoformat(timespec="seconds")
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(post, f, ensure_ascii=False, indent=2)
        print(f"cupo de promos: {os.path.basename(d)} -> {post['cuando']}")


if __name__ == "__main__":
    main()
