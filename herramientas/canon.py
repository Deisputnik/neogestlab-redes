#!/usr/bin/env python3
"""CONTROL DE CANON (orden del dueño 31/12/2026): que un guion no contradiga la serie. Va ANTES de las tres lecturas a ciegas, que solo miran
si el guion se entiende por dentro. Hechos y reglas: equipo/guionista_claude/canon.json (a mano).

errores(ep): rechazan (parentescos, parejas, «jefe» al padre, declaraciones).  avisos(ep): sutileza y gestos de tonteo con el padre mirando.
Gestos mudos en una escena: "gesto": [{"quien": "jambo", "que": "reojo"}] (lista cerrada: equipo/control/gestos.json)."""
import json
import os
import re
import unicodedata

RUTA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "equipo", "guionista_claude", "canon.json")

SIEMPRE = [(r"\b(suegr|yern|cunad|nuera)\w*", "nadie es suegro, yerno ni cuñado de nadie")]
TRAMA = [(r"\b(novi[oa]s?|noviazgo|pareja|mi chic[oa]|tu chic[oa]|enamorad\w+|boda|casaros|casaos|casarse|casarnos)\b",
          "el Nene y Rosa no son novios ni pareja, y nadie los da por pareja"),
         (r"\b(besos?|besa\w*|te quiero|te amo|vivir sin ti)\b", "sin besos ni declaraciones"),
         (r"\b(os doy permiso|te doy permiso|tienes mi permiso|toda tuya|te la quedas|salir juntos|sois pareja)\b", "el padre nunca aprueba ni cede esa relación")]
ENUNCIA = [r"\b(me|te|le|os|les) gustas?\b", r"\bte gusta(n)?\b", r"\bpor (mi )?rosa\b", r"\b(olvidas?|olvidate de) a (mi )?rosa\b",
           r"\bte acerques\b", r"\bpara (ver|estar con) (a )?(mi )?rosa\b"]
PIROPO = r"\b(guap[oa]|guapisim[oa]|preciosa|bonita|reina|diosa|sublime)\b"
GESTOS_TONTEO = ("reojo", "mano_al_pelo")   # equipo/control/gestos.json


def _n(t):
    t = unicodedata.normalize("NFKD", str(t or "").lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def reglas():
    with open(RUTA, encoding="utf-8") as f:
        return json.load(f)


def bloque():
    """Texto para el encargo del guionista y para el crítico."""
    c = reglas()
    return "\n".join(f"- {x}" for x in [*c["reglas_dueno_31_12"], c["sutileza"], *c["hechos"]])


def _escenas(ep):
    return [e for e in ep.get("escenas") or [] if isinstance(e, dict)]


def _quienes(e):
    return {e.get("h"), *(e.get("p") or [])}


def _con_trama(ep):
    esc = _escenas(ep)
    return any({"rosa", "padre"} & _quienes(e) for e in esc) or any(re.search(r"\brosa\b", _n(e.get("t") or e.get("v"))) for e in esc)


def errores(ep):
    m, trama = [], _con_trama(ep)
    hay_padre = any("padre" in _quienes(e) for e in _escenas(ep))
    lineas = [(i, e, _n(e.get("t") or e.get("v"))) for i, e in enumerate(_escenas(ep), 1)]
    lineas += [(0, {}, _n(ep.get(k))) for k in ("titulo_fijo", "moraleja", "comentario") if ep.get(k)]
    for i, e, t in lineas:
        donde = f"escena {i}" if i else "texto del capítulo"
        de_felipe = e.get("h") == "novia" or re.search(r"\b(felipe|vanesa)\b", t)
        for patron, por in SIEMPRE + (TRAMA if trama and not de_felipe else []):
            x = re.search(patron, t)
            if x:
                m.append(f"canon, {donde}: «{x.group(0)}»: {por}")
        if e.get("h") == "jambo" and re.search(r"\b(mi vida|carino|mi amor)\b", t):
            m.append(f"canon, {donde}: el Nene no tiene pareja")
        if hay_padre and re.search(r"\bjef[ea]\b", t) and (e.get("h") == "padre" or "padre" in _quienes(e)):
            m.append(f"canon, {donde}: el padre y el Nene se llaman «nene», no «jefe»")
    return list(dict.fromkeys(m))


def avisos(ep):
    a, trama = [], _con_trama(ep)
    for i, e in enumerate(_escenas(ep), 1):
        t, delante = _n(e.get("t") or e.get("v")), "padre" in _quienes(e)
        if trama and any(re.search(p, t) for p in ENUNCIA):
            a.append(f"sutileza, escena {i}: se dice con palabras la relación o el motivo")
        if delante and e.get("h") in ("jambo", "rosa") and re.search(PIROPO, t):
            a.append(f"sutileza, escena {i}: piropo con el padre delante")
        gs = e.get("gesto") if isinstance(e.get("gesto"), list) else [e.get("gesto")]
        gs = [g for g in gs if isinstance(g, dict)]
        dormido = any(g.get("quien") == "padre" and g.get("que") in ("dormido", "ojos_cerrados", "hipnotizado") for g in gs)
        for g in gs:
            if trama and g.get("quien") in ("jambo", "rosa") and (g.get("tonteo") or g.get("que") in GESTOS_TONTEO):
                if delante and not dormido and g.get("padre_mira") is not False:
                    a.append(f"sutileza, escena {i}: gesto de tonteo con el padre delante y despierto")
    return a
