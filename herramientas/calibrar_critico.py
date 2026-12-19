#!/usr/bin/env python3
"""Calibración del crítico con datos reales (orden del dueño 19/12/2026): ¿la nota de Calidad predice lo que ve la gente?
Cruza la nota de `publicados/<slug>/calidad.json` con las vistas y el «% que se queda viendo» de `datos/retencion.json` (YouTube Studio) y mide
qué frases del Nene se repiten más en los episodios que retienen. Solo lectura. Uso: python3 herramientas/calibrar_critico.py
"""
import glob
import json
import os
import re
import statistics

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRASES = {"qué pasa, loco": r"qu[eé] pasa,? loco", "dame algo, por mis hijos": r"dame algo,? por mis hijos", "pero qué dices, loco": r"pero qu[eé] dices,? loco",
          "semana que viene": r"semana que viene", "eso es del corasón": r"del coras[oó]n"}


def correlacion(a, b):
    if len(a) < 5:
        return None
    ma, mb = statistics.mean(a), statistics.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return round(num / den, 2) if den else None


def cargar():
    ret = json.load(open(os.path.join(RAIZ, "datos", "retencion.json"), encoding="utf-8"))
    out = []
    for p in ret.get("piezas") or []:
        slug, m = p.get("slug", ""), p.get("m") or {}
        if not re.match(r"\d{3}_jambo_", slug) or m.get("se_queda_pct") is None:
            continue
        d = os.path.join(RAIZ, "publicados", slug)
        try:
            nota = json.load(open(os.path.join(d, "calidad.json"), encoding="utf-8")).get("nota")
        except Exception:
            nota = None
        try:
            texto = open(os.path.join(d, "guion.json"), encoding="utf-8").read().lower()
        except Exception:
            texto = ""
        out.append({"slug": slug, "nota": nota, "se_queda": float(m["se_queda_pct"]), "vistas": float(m.get("vistas") or 0), "texto": texto})
    return out


def main():
    d = cargar()
    con = [x for x in d if isinstance(x["nota"], (int, float))]
    print("Episodios con retención: %d · con nota de Calidad: %d" % (len(d), len(con)))
    r1 = correlacion([x["nota"] for x in con], [x["se_queda"] for x in con])
    r2 = correlacion([x["nota"] for x in con], [x["vistas"] for x in con])
    print("Correlación nota↔«%% que se queda»: %s · nota↔vistas: %s  (cerca de 0 = la nota NO predice; >0,3 = ayuda)" % (r1, r2))
    print("\nFrase · media «% que se queda» con / sin ella (n con)")
    for nombre, rx in FRASES.items():
        si = [x["se_queda"] for x in d if x["texto"] and re.search(rx, x["texto"])]
        no = [x["se_queda"] for x in d if x["texto"] and not re.search(rx, x["texto"])]
        if len(si) >= 3 and no:
            print("  %-26s %.1f  /  %.1f   (n=%d)" % (nombre, statistics.mean(si), statistics.mean(no), len(si)))
        else:
            print("  %-26s sin datos suficientes (n=%d)" % (nombre, len(si)))


if __name__ == "__main__":
    main()
