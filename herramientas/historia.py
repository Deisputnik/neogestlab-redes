#!/usr/bin/env python3
"""Formato HISTORIA de El Jambo (orden del dueño 27/12/2026: «los capítulos del Nene son los menos coherentes; Rosendo sí tiene coherencia»).

Una sola historia de principio a fin, contada al espectador, sin ingredientes obligatorios: ni noticia, ni cifra, ni moraleja de Neo, ni
«¿Sabías que…?», ni cambios de estancia, ni invitados, ni trama del padre. Solo para guiones con "_historia": True (lo pone el código al guardar).
"""
import json
import os

import coherencia as CO
import guionista_gemini as G
import formato_serie as FS
import trama_nene as TN
import sketch_v11 as SK
import telefono as TEL

ESCENAS_MIN, ESCENAS_MAX = 9, 13
VOZ_MIN, VOZ_MAX = 65, 78
VOCES = ("jambo", "rosa", "felipe", "sindy", "padre", "conchaqueton", "inspector", "neo", "novia")


def validar(ep):
    m = []
    for campo, lo, hi in (("juego", 8, 35), ("premisa_una_frase", 8, 35), ("titulo_fijo", 3, 10), ("giro", 5, 18), ("titulo_capitulo", 1, 6)):
        if not lo <= G._palabras(ep.get(campo)) <= hi:
            m.append(f"«{campo}» de {lo}-{hi} palabras (tiene {G._palabras(ep.get(campo))})")
    if not str(ep.get("titulo_fijo") or "").upper().startswith("CUANDO"):
        m.append("titulo_fijo empieza por «CUANDO» + situación cotidiana reconocible")
    if ep.get("set") not in G.ESTANCIAS:
        m.append(f"set: una de {', '.join(sorted(G.ESTANCIAS))}")
    cap = ep.get("capitulo")
    if not isinstance(cap, int) or isinstance(cap, bool) or cap < 1:
        m.append('falta "capitulo"')
    elif cap in G._capitulos_usados():
        m.append(f"el capítulo {cap} ya está usado por otro guion: usa el número que te toca")
    if ep.get("noticia") is not None:
        m += SK.validar_noticia(ep)
    if ep.get("atrezo") and ep["atrezo"] not in CO.ATREZOS:
        m.append(f"atrezo «{ep['atrezo']}» no existe (disponibles: {', '.join(CO.ATREZOS)}): lo que no se puede dibujar no se dice que esté delante")
    if ep.get("parte2_de"):   # 30/12/2026: la «parte 2» del 681 salió sin el hombre de la bañera
        try:
            with open(os.path.join(G.RAIZ, "publicados", str(ep["parte2_de"]), "guion.json"), encoding="utf-8") as f:
                previo = json.load(f).get("atrezo")
        except (OSError, ValueError):
            previo = None
        if previo and ep.get("atrezo") != previo:
            m.append(f'la parte 2 conserva lo que se veía en la primera: pon "atrezo": "{previo}"')
    esc = ep.get("escenas")
    if not isinstance(esc, list) or not ESCENAS_MIN <= len(esc) <= ESCENAS_MAX or any(not isinstance(e, dict) for e in esc):
        return m + [f"escenas: entre {ESCENAS_MIN} y {ESCENAS_MAX} objetos"]
    tipos = [e.get("e") for e in esc]
    if tipos[0] != "gancho" or tipos[-1] != "remate" or any(t != "gag" for t in tipos[1:-1]):
        m.append("orden de escenas: gancho, gags y remate (el último; después no hay nada)")
    hablan = [e.get("h") for e in esc]
    distintos = set(hablan)
    prota = ep.get("protagonista")
    if any(h not in VOCES for h in distintos):
        m.append(f"solo hablan: {', '.join(VOCES)}")
    if "jambo" not in distintos:
        m.append("el Nene (jambo) sale y habla: es su serie")
    if prota not in distintos:
        m.append("el protagonista no habla")
    if not 2 <= len(distintos) <= 3:
        m.append(f"hablan {len(distintos)} personajes: 2 (3 como mucho, si la historia lo pide)")
    elif len(distintos) == 3 and min(hablan.count(h) for h in distintos) > 2:
        m.append("con 3 personajes, el tercero solo entra 1 o 2 veces")
    voz = [G._palabras(e.get("t")) for e in esc]
    if voz[0] > SK.PALABRAS_GANCHO:
        m.append(f"gancho de {voz[0]} palabras (máx {SK.PALABRAS_GANCHO})")
    for i, (e, n) in enumerate(zip(esc, voz), 1):
        tope = 16 if e.get("e") == "remate" else 15
        if i > 1 and n > tope:
            m.append(f"escena {i}: {n} palabras (máx {tope})")
    if not VOZ_MIN <= sum(voz) <= VOZ_MAX:
        m.append(f"{sum(voz)} palabras de voz (entre {VOZ_MIN} y {VOZ_MAX}: menos de 45 s)")
    giros = [i for i, e in enumerate(esc) if e.get("giro")]
    if len(giros) != 1 or not len(esc) // 2 <= giros[0] < len(esc) - 1:
        m.append('exactamente una escena con "giro": true, en la segunda mitad y antes del remate')
    if any(not str(e.get("por_que_hace_gracia") or "").strip() for e in esc[1:]):
        m.append("cada escena desde la 2 lleva «por_que_hace_gracia» (de qué réplica anterior es consecuencia)")
    base = " ".join(str(x) for x in (ep.get("juego"), ep.get("titulo_fijo"), esc[0].get("t")))
    if not SK._comparten(esc[-1].get("t", ""), base):
        m.append("el remate vuelve al principio: recoge una palabra del gancho, del título o del juego")
    if not 1 <= sum(1 for e in esc if e.get("risa")) <= 3:
        m.append('"risa": true en 1-3 escenas')
    des = ep.get("remates_descartados")
    if not isinstance(des, list) or len([x for x in des if G._palabras(x) >= 3]) < 4:
        m.append('"remates_descartados": al menos 4 remates alternativos descartados')
    calle = " ".join(G._norm(str(e.get("t") or "")) for e in esc if e.get("h") != "neo")
    if len(SK.TACOS.findall(calle)) < 2:
        m.append("hablan como en la calle: al menos 2 tacos repartidos con naturalidad")
    todo = " ".join(G._norm(str(e.get("t") or "")) for e in esc)
    if SK.INSULTOS_PROHIBIDOS.search(todo):
        m.append("insulto contra un colectivo: prohibido")
    if "moraleja" in todo:
        m.append("la palabra «moraleja» no se dice")
    if any("jambo" in G._norm(str(e.get("t") or "")) for e in esc):
        m.append("nadie dice «Jambo»: se le llama «el Nene»")
    for i, e in enumerate(esc):
        if "comeme los huevos" in G._norm(str(e.get("t") or "")) and (e.get("h") != "rosa" or "jambo" not in hablan[max(i - 1, 0):i + 2]):
            m.append("«¡Cómeme los huevos!» solo lo dice Rosa y solo al Nene")
    m.extend(x for x in FS.validar_padre(esc, len(esc)) if not (prota == "padre" and "no abre ni remata" in x))
    m.extend(TN.validar_trato(ep))
    m.extend(TEL.validar(esc))   # 30/12/2026: nadie habla solo por teléfono
    if "novia" in distintos and not ({"novia", "felipe"} <= distintos):
        m.append("la novia solo sale si la historia es de Felipe (él también habla)")
    return m
