#!/usr/bin/env python3
"""RESCATE DE GUION (10/12/2026, orden del dueño: «arregla todo, revisa todo el flujo»).

Hueco que cerraba: una pieza ya guardada y rechazada por Calidad por el GUION o el AUDIO (gancho que anuncia el chiste, remate débil,
muletilla que falta, voz que no coincide con el texto) no tenía dueño: el Creador por API solo toca el texto del post.json y el Guionista
solo genera episodios nuevos, así que la pieza volvía a salir rechazada ronda tras ronda (la 609 ya iba por la tercera entrega).

Este módulo es la parte MECÁNICA y determinista del rescate (sin red, sin API); la redacción la hace una persona, una sesión de Claude o
`rescate_guion_api.py`. Aplica los cambios a guion.json Y a eps.json a la vez (comparten escenas), pasa el validador del Guionista y, solo
si todo está bien, escribe los ficheros y deja la pieza lista para volver a renderizar.

Uso:
  python3 herramientas/rescate_guion.py cambios <slug> cambios.json [--probar]   # aplica (o solo prueba con --probar)
  python3 herramientas/rescate_guion.py reiniciar <slug> "motivo"                # solo vuelve a renderizar (p. ej. arreglo de pronunciación)
Formato de cambios.json:
  {"reemplazos":  [{"buscar": "<v actual de una réplica>", "v": "<nuevo>", "emo": "chulea"}],
   "inserciones": [{"despues_de": "<v de una réplica>", "h": "jambo", "v": "...", "emo": "chulea"}],
   "campos": {"golpes_humor_negro": [{"escena": 8, "frase": "<remate nuevo>", "por_que_incomoda": "..."}]},   # opcional
   "motivo": "qué se arregla"}
Solo se pueden cambiar `v`/`t` (se mantienen iguales), `emo` y añadir réplicas; nunca se tocan la idea, el giro, el orden ni las banderas `risa`/`giro`.
"""
import copy
import datetime as dt
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLA = os.path.join(RAIZ, "cola")
CAMPOS_EDITABLES = ("golpes_humor_negro", "coletillas")   # campos del guion que citan réplicas: si cambia la réplica, se actualizan aquí
MAX_RESCATES = 3        # por pieza: pasado esto no se vuelve a intentar sola (la ve el panel como sin_solucion_auto)
EMO_VALIDAS = {"normal", "grita", "enfado", "sorpresa", "ironia", "chulea", "cansado", "susurra", "miedo", "llora", "rie", "seco", "pregunta"}
# marcas de render de post.json que hay que quitar para que render_episodios.yml vuelva a hacer el vídeo (episodios_pendientes.py)
CLAVES_RENDER = ("video_externo", "_video_externo_usado", "asset", "_duracion_s", "_espera_voz", "_espera_voz_desde", "_intentos_render", "_fallo_render")


def _leer(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def _guardar(ruta, datos):
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write("\n")


def _texto(e):
    return str(e.get("v") or e.get("t") or "")


def _validar(guion):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import guionista_gemini as gg
    # La pieza ya está guardada y montada: (1) el montaje v7 le añadió las escenas e:'pregunta' (pregunta existencial) que el validador de borradores no
    # conoce ni cuenta en sus palabras; (2) su capítulo, su pregunta y sus coletillas figuran como «usados» POR ELLA MISMA. Se valida el guion sin esas escenas y se
    # descartan esos avisos propios; el resto del validador (gancho, golpes, remate, muletillas, palabras de voz) vale entero.
    sin_pregunta = dict(guion, escenas=[e for e in guion.get("escenas", []) if e.get("e") != "pregunta"])
    propios = ("el capítulo", "pregunta_existencial repetida", "pregunta_final repetida")
    antiguo = "pregunta_existencial" in guion and "pregunta_final" not in guion   # 10/12/2026: piezas montadas con el final antiguo de Sindy se rescatan sin exigirles el nuevo
    return [m for m in gg._validar(sin_pregunta, final_antiguo_ok=antiguo)
            if not (m.lower().startswith(propios) and ("ya está usado" in m or "REPETIDA" in m)) and "repetida de un episodio reciente" not in m]


def aplicar_en_escenas(escenas, cambios):
    """Devuelve (escenas nuevas, errores). No modifica la lista de entrada."""
    esc, err = copy.deepcopy(escenas), []
    for r in cambios.get("reemplazos") or []:
        hit = [e for e in esc if _texto(e) == r.get("buscar")]
        if len(hit) != 1:
            err.append(f"reemplazo: la réplica {r.get('buscar')!r} aparece {len(hit)} veces (debe ser 1)")
            continue
        e = hit[0]
        if r.get("v"):
            e["v"] = e["t"] = r["v"]
        if r.get("emo"):
            if r["emo"] not in EMO_VALIDAS:
                err.append(f"emo no válida: {r['emo']!r}")
            else:
                e["emo"] = r["emo"]
    for ins in cambios.get("inserciones") or []:
        pos = [i for i, e in enumerate(esc) if _texto(e) in (ins.get("despues_de"),)]
        if len(pos) != 1:
            err.append(f"inserción: la réplica {ins.get('despues_de')!r} aparece {len(pos)} veces (debe ser 1)")
            continue
        base = esc[pos[0]]
        nueva = {"e": "gag", "h": ins["h"], "emo": ins.get("emo") or "normal", "t": ins["v"], "v": ins["v"], "p": [ins["h"]],
                 "por_que_hace_gracia": ins.get("por_que") or "El Pintas vende humo con total aplomo y se le ve el truco.", "risa": False}
        for k in ("set", "plano"):
            if ins.get(k):
                nueva[k] = ins[k]
            elif k == "set" and base.get("set"):
                nueva[k] = base["set"]
        if ins.get("emo") and ins["emo"] not in EMO_VALIDAS:
            err.append(f"emo no válida: {ins['emo']!r}")
        if base.get("e") in ("cierre", "pregunta"):
            err.append("no se inserta después del cierre ni de la pregunta")
        esc.insert(pos[0] + 1, nueva)
    return esc, err


def reiniciar_render(slug, motivo="", ahora=None):
    """Quita las marcas de render para que se vuelva a montar el vídeo y archiva la nota de Calidad que ya no vale."""
    d = os.path.join(COLA, slug)
    post = _leer(os.path.join(d, "post.json"))
    ahora = (ahora or dt.datetime.now(dt.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    cal_ruta = os.path.join(d, "calidad.json")
    if os.path.exists(cal_ruta):
        try:
            c = _leer(cal_ruta)
            post["_calidad_previa"] = {"nota": c.get("nota"), "fecha": c.get("fecha"), "motivos": [str(m)[:220] for m in (c.get("motivos") or [])][:4]}
        except Exception:
            pass
        os.remove(cal_ruta)
    for k in CLAVES_RENDER:
        post.pop(k, None)
    post["renderizado"] = False
    hist = post.get("_rescates") if isinstance(post.get("_rescates"), list) else []
    hist.append({"fecha": ahora, "motivo": motivo[:300]})
    post["_rescates"] = hist
    _guardar(os.path.join(d, "post.json"), post)
    ca = os.path.join(d, "control_audio.json")
    if os.path.exists(ca):
        os.remove(ca)   # era del audio anterior; el render genera uno nuevo
    return post


def aplicar(slug, cambios, probar=False, ahora=None):
    d = os.path.join(COLA, slug)
    g = _leer(os.path.join(d, "guion.json"))
    eps = _leer(os.path.join(d, "eps.json"))
    post = _leer(os.path.join(d, "post.json"))
    n_prev = len(post.get("_rescates") or [])
    if n_prev >= MAX_RESCATES and not probar:
        return {"ok": False, "motivos": [f"ya lleva {n_prev} rescates: lo revisa una persona (sin_solucion_auto)"]}
    esc, err = aplicar_en_escenas(g["escenas"], cambios)
    if err:
        return {"ok": False, "motivos": err}
    g2 = dict(g, escenas=esc)
    for k, v in (cambios.get("campos") or {}).items():   # solo estos campos del guion: citan frases y deben seguir al texto nuevo
        if k not in CAMPOS_EDITABLES:
            return {"ok": False, "motivos": [f"campo no editable: {k!r} (solo {', '.join(CAMPOS_EDITABLES)})"]}
        g2[k] = v
    g2["corregido_en_rescate"] = (ahora or dt.datetime.now(dt.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        motivos = _validar(g2)
    except Exception as ex:
        return {"ok": False, "motivos": [f"el validador no pudo ejecutarse: {ex}"]}
    if motivos:
        return {"ok": False, "motivos": motivos}
    if probar:
        return {"ok": True, "motivos": [], "probado": True}
    eps2 = copy.deepcopy(eps)
    eps2[0]["escenas"], _ = aplicar_en_escenas(eps[0]["escenas"], cambios)
    _guardar(os.path.join(d, "guion.json"), g2)
    _guardar(os.path.join(d, "eps.json"), eps2)
    reiniciar_render(slug, cambios.get("motivo", "rescate de guion"), ahora)
    return {"ok": True, "motivos": []}


def main(argv):
    if len(argv) >= 4 and argv[1] == "cambios":
        cambios = _leer(argv[3])
        r = aplicar(argv[2], cambios, probar="--probar" in argv)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    if len(argv) >= 3 and argv[1] == "reiniciar":
        reiniciar_render(argv[2], " ".join(argv[3:]) or "reinicio de render")
        print("ok")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
