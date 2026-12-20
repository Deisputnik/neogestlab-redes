#!/usr/bin/env python3
"""Diagnóstico medido de la estructura de los guiones de El Jambo frente a su rendimiento (11/12/2026, guiones v9).

Solo LEE: datos/aprendizaje.json (vistas/hora ya calculadas con la misma regla que aprendizaje.py) y publicados/<slug>/guion.json.
No escribe nada en el repo; imprime una tabla y los hallazgos. Uso:
    python3 herramientas/diagnostico_guiones.py [--n 6] [--moderno] [--json]

Qué mide de cada episodio (todo mecánico, sin modelo):
  - palabras_hasta_conflicto: palabras dichas hasta el final de la primera réplica con conflicto concreto (pregunta de culpa, cifra, dinero o plazo).
  - golpe_risa_pct: posición (0-100 % de las palabras de voz) del primer golpe marcado con risa; si el guion no marca risas, del primer «gag».
  - giro_pct: posición del golpe con giro:true (si no lo marca, vacío).
  - escenas, palabras: tamaño del guion.
  - remate_retoma: el remate de Neo repite alguna raíz de palabra del gancho o del título fijo.
  - gancho_palabras, gancho_interrogacion / gancho_cifra: forma de la primera réplica.
  - titulo_cuando: el título fijo empieza por «Cuando».
Los segundos son una ESTIMACIÓN (palabras / 2,0 por segundo): los vídeos ya no están y no hay marcas de tiempo en los guiones publicados.
"""
import datetime
import json
import os
import re
import statistics
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PALABRAS_POR_SEGUNDO = 2.0
CONFLICTO = re.compile(r"(¿\s*(qui[eé]n|de qui[eé]n|qu[eé]|por qu[eé]|c[oó]mo|cu[aá]nt)|\d|\beuros?\b|\bpavos?\b|factura|multa|deuda|derrama|cobr|pag[ao]|alquiler|embarg|plazo|ma[nñ]ana|\bya\b|\bhoy\b|robad|estaf|timo)", re.I)
VACIAS = {"para", "pero", "como", "cuando", "donde", "porque", "esto", "esta", "este", "esos", "esas", "todo", "toda", "nada", "aqui", "tiene",
          "tengo", "tienes", "hace", "pues", "otra", "otro", "quien", "sobre", "desde", "hasta", "rosa", "felipe", "sindy", "jambo", "neo"}


def _t(e):
    return str(e.get("t") or e.get("texto") or e.get("v") or "")


def _n(t):
    return len(re.findall(r"[\wáéíóúüñÁÉÍÓÚÜÑ]+", t))


def _raices(t):
    return {w[:5] for w in re.findall(r"[a-záéíóúüñ]{4,}", str(t).lower()) if w not in VACIAS}


def estructura(g):
    esc = [e for e in (g.get("escenas") or []) if isinstance(e, dict) and _t(e)]
    if len(esc) < 5:
        return None
    pal = [_n(_t(e)) for e in esc]
    total = sum(pal)
    acum, hasta_conf = 0, None
    for e, n in zip(esc, pal):
        acum += n
        if hasta_conf is None and CONFLICTO.search(_t(e)):
            hasta_conf = acum
    marcadas = [i for i, e in enumerate(esc) if e.get("risa") in (True, "true", 1) and e.get("e") in ("gag", "remate")]
    gags = [i for i, e in enumerate(esc) if e.get("e") == "gag"]
    i_risa = marcadas[0] if marcadas else (gags[0] if gags else None)
    i_giro = next((i for i, e in enumerate(esc) if e.get("giro") in (True, "true", 1)), None)
    remate = next((e for e in esc if e.get("e") == "remate"), None)
    gancho = _t(esc[0])
    tf = str(g.get("titulo_fijo") or "")
    base = _raices(gancho) | _raices(tf) | _raices(g.get("promesa"))
    pos = lambda i: None if i is None else round(100 * sum(pal[:i + 1]) / total)
    return {
        "escenas": len(esc), "palabras": total, "segundos_est": round(total / PALABRAS_POR_SEGUNDO),
        "gancho_palabras": pal[0], "gancho_interrogacion": "?" in gancho, "gancho_cifra": bool(re.search(r"\d|\b(uno|dos|tres|cuatro|cinco|diez|veinte|treinta|cien|mil)\b", gancho, re.I)),
        "palabras_hasta_conflicto": hasta_conf,
        "golpe_risa_pct": pos(i_risa), "golpe_risa_palabras": None if i_risa is None else sum(pal[:i_risa + 1]),
        "giro_pct": pos(i_giro), "giro_marcado": i_giro is not None,
        "remate_retoma": bool(remate and (_raices(_t(remate)) & base)),
        "titulo_cuando": tf.strip().lower().startswith("cuando"),
        "con_risas_marcadas": bool(marcadas),
        "giro_es_risa": bool(marcadas and i_giro is not None and i_giro in marcadas and marcadas[0] == i_giro),   # el primer golpe de risa ES el giro
    }


def piezas(raiz=RAIZ):
    d = json.load(open(os.path.join(raiz, "datos", "aprendizaje.json"), encoding="utf-8"))
    ahora = datetime.datetime.fromisoformat(d["generado"].replace("Z", "+00:00"))
    out = []
    for p in d["piezas"]:
        if p["rasgos"].get("tipo") != "jambo" or p["slug"].startswith("rec"):
            continue
        ruta = os.path.join(raiz, "publicados", p["slug"], "guion.json")
        if not os.path.isfile(ruta):
            continue
        g = json.load(open(ruta, encoding="utf-8"))
        est = estructura(g)
        if not est:
            continue
        est["moderno"] = bool(g.get("promesa")) and est["palabras"] >= 80   # formato v12+ (promesa/giro/golpes); los de ~30 palabras son del formato antiguo
        pub = datetime.datetime.fromisoformat(p["publicado"]).replace(tzinfo=datetime.timezone.utc) if "+" not in p["publicado"] else datetime.datetime.fromisoformat(p["publicado"])
        edad = (ahora - pub).total_seconds() / 3600
        for red in ("youtube", "instagram"):
            m = p["metricas"].get(red)
            if m and m.get("vistas") is not None and edad >= d.get("min_edad_h", 6):
                out.append({"slug": p["slug"], "red": red, "vph": m["vistas"] / edad, "vistas": m["vistas"], "edad_h": round(edad), "titulo": p["titulo"], **est})
    return out


def media(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.mean(xs), 1) if xs else None


def resumen_grupo(g):
    return {k: media([float(x[k]) if isinstance(x[k], (bool, int, float)) else None for x in g]) for k in
            ("vph", "escenas", "palabras", "gancho_palabras", "palabras_hasta_conflicto", "golpe_risa_pct", "giro_pct", "remate_retoma", "giro_es_risa",
             "gancho_interrogacion", "gancho_cifra", "titulo_cuando", "con_risas_marcadas")}


def comparar_binaria(fs, campo):
    """vistas/h medias con y sin la característica (N de cada lado): lo que ya existe, no una opinión."""
    si = [f["vph"] for f in fs if f[campo]]
    no = [f["vph"] for f in fs if not f[campo]]
    return {"con": [len(si), media(si)], "sin": [len(no), media(no)]}


def spearman(xs, ys):
    pares = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    if len(pares) < 8:
        return None
    def rangos(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v)
        for k, i in enumerate(o):
            r[i] = k
        return r
    a, b = rangos([float(p[0]) for p in pares]), rangos([float(p[1]) for p in pares])
    ma, mb = statistics.mean(a), statistics.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b)); den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
    return round(num / den, 2) if den else None


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    n = int(argv[argv.index("--n") + 1]) if "--n" in argv else 6
    filas = piezas()
    if "--moderno" in argv:   # solo guiones del formato vigente: los antiguos (~30 palabras, sin giro) falsean la comparación
        filas = [f for f in filas if f["moderno"]]
    res = {}
    for red in ("youtube", "instagram"):
        fs = sorted((f for f in filas if f["red"] == red), key=lambda f: -f["vph"])
        res[red] = {"n": len(fs), "vph_medio": media([f["vph"] for f in fs]), "mejores": fs[:n], "peores": fs[-n:],
                    "resumen_mejores": resumen_grupo(fs[:n]), "resumen_peores": resumen_grupo(fs[-n:]), "resumen_todas": resumen_grupo(fs),
                    "binarias": {k: comparar_binaria(fs, k) for k in ("giro_es_risa", "titulo_cuando", "gancho_interrogacion", "gancho_cifra", "remate_retoma", "con_risas_marcadas")},
                    "spearman_vph": {k: spearman([f[k] if not isinstance(f[k], bool) else int(f[k]) for f in fs], [f["vph"] for f in fs])
                                      for k in ("palabras", "escenas", "gancho_palabras", "palabras_hasta_conflicto", "golpe_risa_pct", "giro_pct")}}
    if "--json" in argv:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0
    for red, r in res.items():
        print(f"\n== {red} · N={r['n']} · {r['vph_medio']} vistas/h de media ==")
        for et, g in (("MEJORES", r["mejores"]), ("PEORES", r["peores"])):
            print(f"-- {et} {n}")
            for f in g:
                print(f"  {f['vph']:6.1f}/h {f['slug'][:42]:42} esc={f['escenas']:2} pal={f['palabras']:3} gancho={f['gancho_palabras']}p conflicto@{f['palabras_hasta_conflicto']}p "
                      f"risa@{f['golpe_risa_pct']}% giro@{f['giro_pct']}% retoma={int(f['remate_retoma'])} cuando={int(f['titulo_cuando'])}")
        for et in ("resumen_mejores", "resumen_peores", "resumen_todas"):
            print(f"{et}: {json.dumps(r[et], ensure_ascii=False)}")
        print(f"con/sin (N, vistas/h): {json.dumps(r['binarias'])}")
        print(f"spearman con vistas/h (solo variables numéricas): {json.dumps(r['spearman_vph'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
