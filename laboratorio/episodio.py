#!/usr/bin/env python3
"""Laboratorio de Vídeo · modo EPISODIO (El Jambo que sabe) — del encargo del dueño al eps.json, sin tocar cola/ ni nada del flujo.

Uso: python3 laboratorio/episodio.py <payload.json> <eps_salida.json> [<base.spec.json>]
payload: modo (guion|prompt|cambio|spec), texto, spec (episodio editado a mano), titulo, preset{protagonista, set, padre, instrucciones}.

Gemini NO adivina los roles: se reutiliza el prompt del guionista del flujo (herramientas/guionista_gemini.py: biblia de la serie, manual de humor,
reglas de formato, coletillas) y se le añaden las fichas de cada personaje (equipo/personajes/*.md) y el encargo concreto. Solo se LEE: no se
escribe memoria de la serie, ni cola/, ni equipo/. Los avisos del validador del flujo se anotan, no bloquean (el dueño manda sobre su guion).
"""
import copy
import hashlib
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import formato_serie as FS  # noqa: E402
import guionista_gemini as G  # noqa: E402
import montar_episodio as M  # noqa: E402
import protagonista as PR  # noqa: E402

PERSONAJES = {"rosa", "felipe", "sindy", "neo", "jambo", "padre", "conchaqueton", "cliente"}
ALIAS = {"concha": "conchaqueton", "concha quetón": "conchaqueton", "conchaquetón": "conchaqueton", "el padre": "padre", "padre de rosa": "padre",
         "el pintas": "jambo", "pintas": "jambo", "piezas": "jambo", "jambo reseco": "jambo", "rosa melano": "rosa", "felipe lotas": "felipe", "sindy entes": "sindy"}


def leer(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def fichas():
    d = os.path.join(RAIZ, "equipo", "personajes")
    out = []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith(".md"):
            with open(os.path.join(d, f), encoding="utf-8") as fh:
                out.append(f"### FICHA DE {f[:-3].upper()}\n{fh.read()[:3500]}")
    return "\n\n".join(out)


def ajustes(p):
    pre = p.get("preset") or {}
    lineas = []
    prot = (pre.get("protagonista") or "").strip().lower()
    if prot:
        lineas.append(f"- El episodio se centra en el personaje «{prot}»: es quien lleva el conflicto; los demás aportan su rol y sus coletillas.")
    if pre.get("set"):
        lineas.append(f"- El episodio EMPIEZA en la estancia «{pre['set']}».")
    if pre.get("padre") is False:
        lineas.append("- En este episodio NO sale el padre de Rosa.")
    if pre.get("instrucciones"):
        lineas.append(f"- Instrucciones de estilo del dueño: {pre['instrucciones']}")
    return "\n".join(lineas) or "- (sin ajustes extra)"


def bloque_encargo(p):
    extra = ajustes(p)
    if p["modo"] == "guion":
        cuerpo = (
            "El dueño YA HA ESCRITO el guion del capítulo (abajo). RESPETA SUS FRASES: no las reescribas ni cambies su sentido; solo puedes partir una réplica muy larga o "
            "recortarla si supera el límite de palabras. Quien habla suele ir antes de los dos puntos (Rosa:, Jambo:, Neo:…); si no está marcado, repártelo según el rol y la ficha "
            "de cada personaje. Rellena TODO lo demás del esquema (slug, set, hora, moraleja, titulo_fijo, gancho, giro, emo, plano, p, risa, pregunta_final…) siguiendo las reglas. "
            "Si el guion no trae un final de Jambo (pregunta absurda) y Neo («Sin créditos de uso.»), añádelo como indican las reglas. Mantén las coletillas de cada personaje.")
    else:
        cuerpo = ("El dueño pide UN episodio nuevo a partir de la IDEA de abajo. Escríbelo con los roles, las coletillas y el humor de cada personaje según sus fichas y las reglas "
                  "de la serie. No inventes datos reales: si la idea necesita una cifra o un hecho, usa solo lo que traiga la biblia o evítalo.")
    return (
        "\n\n=== ENCARGO DEL DUEÑO PARA ESTE EPISODIO (PRIORIDAD MÁXIMA sobre los temas libres y los casos reales de arriba) ===\n"
        "Devuelve UN solo guion (lista con 1 elemento) en el esquema indicado.\n" + cuerpo + "\nAjustes:\n" + extra +
        "\n\n=== FICHAS DE LOS PERSONAJES (roles, coletillas, voz, origen) ===\n" + fichas() +
        "\n\n=== TEXTO DEL DUEÑO ===\n" + p["texto"].strip()[:30000] + "\n=== FIN ===\n")


def pedir(prompt):
    r = G._llamar_gemini(prompt)
    if isinstance(r, dict):
        r = r.get("guiones") or r.get("episodios") or [r]
    if not isinstance(r, list) or not r or not isinstance(r[0], dict):
        raise SystemExit("ERROR: Gemini no devolvió un episodio utilizable (sin cuota o sin clave). Reintenta en unos minutos.")
    return r[0]


def limpiar_escenas(escenas):
    for e in escenas:
        h = str(e.get("h") or "").strip().lower()
        h = ALIAS.get(h, h)
        e["h"] = h if h in PERSONAJES else "neo"
        v = str(e.get("v") or e.get("t") or "").strip()
        e["v"] = v
        e["t"] = str(e.get("t") or v).strip()
        if not isinstance(e.get("p"), list) or not e["p"]:
            e["p"] = [e["h"]]
        e["p"] = [ALIAS.get(str(x).lower(), str(x).lower()) for x in e["p"]]
        e["p"] = [x for x in e["p"] if x in PERSONAJES][:2] or [e["h"]]
        if e["h"] not in e["p"]:
            e["p"][0] = e["h"]
        e.setdefault("risa", False)
    return escenas


def numero(job):
    return 800 + int(hashlib.sha1(job.encode()).hexdigest(), 16) % 100


def hecho_del_dueno(p):
    """«¿Sabías que?»: lo que escribe el dueño ES el dato (él responde de que es verdad). El prompt del flujo solo deja a Neo decir cifras de este dato."""
    return {"id": "lab", "dato": p["texto"].strip()[:1500], "fuentes": []}


def episodio_nuevo(p, job, avisos):
    pre = p.get("preset") or {}
    sabias = pre.get("formato") == "sabias_que"
    hecho = hecho_del_dueno(p) if sabias else None
    if sabias:
        prompt = G._prompt_sabias_que(hecho) + "\n\nAJUSTES DEL DUEÑO (no cambian ninguna regla de arriba):\n" + ajustes(p) + \
            "\n\n=== FICHAS DE LOS PERSONAJES ===\n" + fichas()
    else:
        prot = str(pre.get("protagonista") or "").strip().lower()
        if prot in PR.ROTACION:   # el protagonista lo fija el código por número de capítulo (biblia, 14/12/2026): se elige un número cuya rotación sea el pedido
            n_fijo = 900 + ((PR.ROTACION.index(prot) - 900) % len(PR.ROTACION))
            G._siguiente_capitulo = lambda n=n_fijo: n
        prompt = G._prompt(1) + bloque_encargo(p)
    g = pedir(prompt)
    g["escenas"] = limpiar_escenas(g.get("escenas") or [])
    if not g["escenas"]:
        raise SystemExit("ERROR: el guion devuelto no trae escenas.")
    if sabias:
        FS.aplicar_formato_sabias_que(g, hecho)      # formato, casa justo tras la frase (0,7 s) y dato: lo pone el código, no el modelo
    G._normalizar_escenas(g["escenas"])
    try:
        G._normalizar_estancias(g, g["escenas"])
    except Exception as e:  # noqa: BLE001
        avisos.append(f"estancias: {e}")
    if not sabias:
        g["_guion_v9"] = True                         # lo pone el código, como el guionista del flujo: activa las comprobaciones de gancho, hilo y protagonista
        if PR.PROTAGONISTA_ACTIVO:
            g["_guion_v10"] = True
    g.setdefault("set", pre.get("set") or "salon3d")
    g.setdefault("hora", 19)
    g.setdefault("moraleja", "Quien mucho promete, poco cumple.")
    g.setdefault("titulo_fijo", (p.get("titulo") or g.get("slug") or "El Jambo que sabe").upper()[:70])
    try:
        for m in (G._validar_sabias_que(copy.deepcopy(g), hecho) if sabias else G._validar(copy.deepcopy(g))) or []:
            avisos.append(str(m)[:200])
    except Exception as e:  # noqa: BLE001
        avisos.append(f"validador del flujo no aplicable: {str(e)[:120]}")
    escenas, prob = M.preparar(g)                     # misma normalización de escenas que el montaje del flujo
    avisos.extend(prob)
    FS.normalizar_padre(escenas)
    gg = M.construir_guion(g, escenas)                # añade el final de la serie (Jambo pregunta absurda, Neo «Sin créditos de uso.»)
    slug = f"{numero(job)}_{re.sub(r'[^a-z0-9]+', '-', str(g.get('slug') or 'lab').lower()).strip('-')[:30] or 'lab'}"
    ep = M.construir_eps(gg, gg["escenas"], slug)[0]   # trae casa_pos/casa_dur si es «¿Sabías que?»
    ep.pop("capitulo", None)           # el laboratorio no gasta números de capítulo de la serie: solo si el dueño lo pide en el ajuste
    ep.pop("titulo_capitulo", None)
    if not sabias and str(pre.get("capitulo") or "").strip().isdigit():
        ep["capitulo"] = int(pre["capitulo"])
        ep["titulo_capitulo"] = (str(pre.get("titulo_capitulo") or "").strip() or ep.get("titulo_fijo") or "").capitalize()[:80]
    return ep


def episodio_cambio(p, base, avisos):
    cambio = p["texto"].strip()[:4000]
    prompt = (
        "Eres el guionista de la serie de humor «El Jambo que sabe». Tienes el episodio ACTUAL en JSON y un CAMBIO pedido por el dueño. Aplícalo cambiando SOLO lo necesario y "
        "devuelve el episodio COMPLETO en el MISMO formato JSON (mismas claves: slug, set, hora, moraleja, titulo_fijo, escenas[{e,h,v,t,p,emo,plano,risa,cast,set,cabra…}]). "
        "Respeta los roles y coletillas de cada personaje, el final (Jambo pregunta absurda y Neo «Sin créditos de uso.») y no toques lo que no se pide. En cada escena `t` es el "
        "subtítulo y `v` lo que dice la voz (normalmente iguales). Si cambias quién habla, cambia también `p`.\n\n=== BIBLIA DE LA SERIE ===\n" + G._biblia_para_guion()[:9000] +
        "\n\n=== FICHAS DE LOS PERSONAJES ===\n" + fichas() + "\n\n=== EPISODIO ACTUAL ===\n" + json.dumps(base, ensure_ascii=False) + "\n\n=== CAMBIO PEDIDO ===\n" + cambio + "\n")
    r = G._llamar_gemini(prompt)
    if isinstance(r, list) and r:
        r = r[0]
    if not isinstance(r, dict) or not r.get("escenas"):
        raise SystemExit("ERROR: Gemini no devolvió el episodio retocado (sin cuota o sin clave). Reintenta en unos minutos.")
    ep = {**base, **{k: v for k, v in r.items() if k in ("set", "hora", "moraleja", "titulo_fijo", "escenas", "casa_dur", "musica")}}
    ep["slug"] = base["slug"]
    return ep


def main():
    p = leer(sys.argv[1])
    salida = sys.argv[2]
    job = os.environ.get("JOB", "lab0000")
    avisos = []
    base = leer(sys.argv[3]) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else None
    modo = p["modo"]
    if modo == "spec":
        ep = p["spec"]
        ep["slug"] = (base or {}).get("slug") or ep.get("slug") or f"{numero(job)}_lab"
    elif modo == "cambio":
        if not base:
            raise SystemExit("ERROR: falta la versión base para aplicar el cambio.")
        ep = episodio_cambio(p, base, avisos)
    else:
        ep = episodio_nuevo(p, job, avisos)
    if modo != "spec":
        limpiar_escenas(ep["escenas"])
        FS.normalizar_padre(ep["escenas"])
    else:
        limpiar_escenas(ep["escenas"])   # edición a mano: el guion ya viene montado (con su final), se pasa tal cual
    if not str(ep["slug"])[:3].isdigit():
        ep["slug"] = f"{numero(job)}_{ep['slug']}"
    with open(salida, "w", encoding="utf-8") as f:
        json.dump([ep], f, ensure_ascii=False, indent=2)
    with open(salida + ".avisos.json", "w", encoding="utf-8") as f:
        json.dump(avisos, f, ensure_ascii=False)
    print(f"eps.json listo: {ep['slug']} · {len(ep['escenas'])} escenas · avisos: {len(avisos)}")


if __name__ == "__main__":
    main()
