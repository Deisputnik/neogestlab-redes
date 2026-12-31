#!/usr/bin/env python3
"""ESTRUCTURA FIJA de El Jambo (órdenes del dueño del 31/12/2026). Única definición; la usan el guionista, el montaje, el lector a ciegas,
Calidad y el render. Guiones con "_bucle": true.

gancho al espectador (segundo 1) → historia corta (2 personajes) → moraleja de Neo → «¿Sabías que…?» del Nene → empalma con el gancho.
Menos de 45 s. Sin título en pantalla, sin casa, sin tarjeta de cierre, sin silencios en las puntas.

El Nene como «presentador»: puede abrir (gancho) y cerrar (¿Sabías que?) sin contar como personaje de la historia, igual que Neo.

Además: la puerta de la revisión del dueño (6 horas y vetos) y el texto llano para enviárselo.
"""
import datetime as dt
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTROL = os.path.join(RAIZ, "equipo", "control")
PARA_REVISAR = os.path.join(RAIZ, "equipo", "guiones_para_revisar.md")
CORTE = "2026-12-31T15:00:00Z"   # desde aquí ningún capítulo nuevo se monta con la estructura anterior

PERSONAJES = ("jambo", "rosa", "padre", "felipe", "novia", "sindy", "conchaqueton", "inspector", "ruskis", "anfeta", "ojopollo")
NOMBRE = {"jambo": "el Nene", "rosa": "Rosa", "padre": "Padre de Rosa", "felipe": "Felipe", "novia": "Vanesa", "sindy": "Sindy",
          "conchaqueton": "Concha", "inspector": "el Inspector", "ruskis": "el Ruskis", "anfeta": "el Anfeta", "ojopollo": "el Ojo Pollo", "neo": "Neo"}
PALABRAS_MIN, PALABRAS_MAX = 45, 72   # ≈ 0,55 s por palabra con la voz del Nene: 72 palabras ≈ 42 s
GANCHO_MAX, REPLICA_MAX, NEO_MAX, SABIAS_MAX = 11, 13, 16, 20
ESPECTADOR = re.compile(r"\b(tu|tus|te|ti|contigo|oye|mira|tienes|eres|imagina|recuerdas|acuerdas|sabes)\b")
SABIAS = re.compile(r"sabias que")
DIAS_SIN_SALIR = 3


def _j(ruta, defecto=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto


def activo():
    return bool((_j(os.path.join(CONTROL, "estructura.json"), {}) or {}).get("bucle45", True))


def _norm(t):
    import formato_serie as FS
    return FS.norm(t)


def _pal(t):
    import formato_serie as FS
    return FS.palabras(t)


def _escenas(ep):
    return [e for e in ep.get("escenas") or [] if isinstance(e, dict)]


def presentador(ep):
    """True si el Nene solo abre y cierra: no cuenta como personaje de la historia."""
    esc = _escenas(ep)
    return bool(esc) and esc[0].get("h") == "jambo" and not any(e.get("h") == "jambo" or "jambo" in (e.get("p") or []) for e in esc[1:-2])


def pareja(ep):
    """Personajes de la historia (sin Neo ni el Nene cuando solo presenta ni el del «¿Sabías que?»)."""
    esc = _escenas(ep)
    cuerpo = esc[1:-2] if presentador(ep) else esc[:-2]
    out = []
    for e in cuerpo:
        for q in [e.get("h"), *(e.get("p") or [])]:
            if q and q != "neo" and q not in out:
                out.append(q)
    return out


def validar(ep):
    m = []
    esc = _escenas(ep)
    if not 5 <= len(esc) <= 10:
        return [f"{len(esc)} escenas: entre 5 y 10 (gancho, historia, Neo y «¿Sabías que?»)"]
    tipos = [e.get("e") for e in esc]
    if tipos[0] != "gancho" or tipos[-2] != "moraleja" or tipos[-1] != "absurdo" or any(t != "gag" for t in tipos[1:-2]):
        m.append("orden de escenas: «gancho», «gag»…, «moraleja» (Neo) y «absurdo» (el «¿Sabías que?»)")
        return m
    gancho, neo, sabias = esc[0], esc[-2], esc[-1]
    hablan = {e.get("h") for e in esc[:-2]}
    if any(h not in PERSONAJES for h in hablan):
        m.append("en la historia solo hablan: " + ", ".join(PERSONAJES))
    g = _norm(gancho.get("t", ""))
    if re.match(r"\W*que pasa,? loco", g) or not ESPECTADOR.search(g):
        m.append("la primera frase habla al espectador, de tú, sin saludo (segundo 1)")
    if _pal(gancho.get("t")) > GANCHO_MAX:
        m.append(f"gancho de {_pal(gancho.get('t'))} palabras (máx {GANCHO_MAX}: unos 2-3 s)")
    for i, e in enumerate(esc[1:-2], 2):
        if _pal(e.get("t")) > REPLICA_MAX:
            m.append(f"escena {i}: {_pal(e.get('t'))} palabras (máx {REPLICA_MAX})")
    p = pareja(ep)
    if not 1 <= len(p) <= 2:
        m.append(f"la historia tiene {len(p)} personajes ({', '.join(p)}): dos como máximo, más Neo")
    for i, e in enumerate(esc[:-2], 1):
        if len(e.get("p") or []) > 2 or (e.get("p") and e.get("h") not in e["p"]):
            m.append(f"escena {i}: «p» lleva como mucho 2 y siempre quien habla")
        if e.get("set"):
            m.append(f"escena {i}: sin cambios de habitación")
    if neo.get("h") != "neo":
        m.append("falta el cierre de Neo: la penúltima escena es su moraleja («e»: «moraleja», «h»: «neo»)")
    else:
        t = str(neo.get("t") or "")
        if _pal(t) > NEO_MAX or len([x for x in re.split(r"[.!?…]+", t) if x.strip()]) > 2:
            m.append(f"la moraleja de Neo es corta: una frase, dos como mucho, {NEO_MAX} palabras")
        if "moraleja" in _norm(t):
            m.append("Neo no dice la palabra «moraleja»")
    s = _norm(sabias.get("t", ""))
    if sabias.get("h") != "jambo" or not SABIAS.search(s):
        m.append("el último es el Nene con «¿Sabías que…?», al espectador")
    if _pal(sabias.get("t")) > SABIAS_MAX:
        m.append(f"«¿Sabías que?» de {_pal(sabias.get('t'))} palabras (máx {SABIAS_MAX})")
    f = ep.get("fuente_sabias")
    if not isinstance(f, dict) or not str(f.get("url") or "").startswith("http") or _pal(f.get("dato")) < 5 or not str(f.get("fuente") or "").strip():
        m.append('falta "fuente_sabias": {"dato", "fuente", "url"}: el «¿Sabías que?» es cierto y comprobado, o no hay capítulo')
    if gancho.get("h") != "jambo" or "?" not in str(gancho.get("t") or ""):
        m.append("bucle: abre el Nene, a cámara, con una pregunta al espectador")
    if sabias.get("h") != "jambo":
        m.append("bucle: cierra el Nene con el «¿Sabías que…?»")
    if _pal(ep.get("bucle")) < 5:
        m.append('falta "bucle": cómo empalma la última frase con la primera')
    total = sum(_pal(e.get("t")) for e in esc)
    if not PALABRAS_MIN <= total <= PALABRAS_MAX:
        m.append(f"{total} palabras de voz (entre {PALABRAS_MIN} y {PALABRAS_MAX}: el vídeo dura menos de 45 s)")
    if sum(1 for e in esc[:-2] if e.get("giro")) != 1:
        m.append('exactamente una escena de la historia con "giro": true')
    if not 1 <= sum(1 for e in esc if e.get("risa") is True) <= 3:
        m.append('"risa": true en 1-3 escenas')
    todo = " ".join(_norm(e.get("t", "")) for e in esc)
    if re.search(r"\bjambo\b", todo):
        m.append("nadie dice «Jambo»: es «el Nene»")
    import sketch_v11 as SK
    if SK.INSULTOS_PROHIBIDOS.search(todo):
        m.append("insulto contra un colectivo: prohibido")
    for campo, lo, hi in (("titulo_fijo", 3, 10), ("premisa_una_frase", 8, 35), ("giro", 4, 20), ("titulo_capitulo", 1, 6), ("moraleja", 3, NEO_MAX)):
        if not lo <= _pal(ep.get(campo)) <= hi:
            m.append(f"«{campo}» de {lo}-{hi} palabras")
    m += validar_gestos(ep)
    import canon
    m += canon.errores(ep)   # 31/12/2026: que no contradiga la serie (equipo/guionista_claude/canon.json)
    if not str(ep.get("titulo_fijo") or "").upper().startswith("CUANDO"):
        m.append("titulo_fijo empieza por «CUANDO» (va en el texto de la publicación, no en el vídeo)")
    return m


def lista_gestos():
    return (_j(os.path.join(RAIZ, "equipo", "control", "gestos.json"), {}) or {}).get("gestos") or {}


def gestos_de(e):
    g = e.get("gesto")
    return [] if not g else g if isinstance(g, list) else [g]


def validar_gestos(ep):
    """Un guion solo puede pedir lo que el motor dibuja: si no, promete cosas que luego no salen."""
    m, lista = [], lista_gestos()
    for i, e in enumerate(_escenas(ep), 1):
        for g in gestos_de(e):
            if not isinstance(g, dict) or g.get("que") not in lista:
                m.append(f"escena {i}: gesto u objeto «{g.get('que') if isinstance(g, dict) else g}» que el motor no sabe dibujar (lista: {', '.join(lista)})")
            elif g.get("quien") == "neo" or g.get("quien") not in (e.get("p") or [e.get("h")]):
                m.append(f"escena {i}: el gesto «{g.get('que')}» es de «{g.get('quien')}», que no está en pantalla o es Neo")
    return m


# ---------------------------------------------------------------- rotación de personajes
def capitulos_hechos(raiz=None):
    """[(fecha AAAA-MM-DD, personajes, pareja)] de los capítulos con esta estructura: publicados, en cola y pendientes."""
    raiz = raiz or RAIZ
    out, vistos = [], set()
    rutas = (glob.glob(os.path.join(raiz, "publicados", "*_jambo_*", "guion.json")) + glob.glob(os.path.join(raiz, "cola", "*_jambo_*", "guion.json"))
             + glob.glob(os.path.join(raiz, "equipo", "guiones_gemini", "pendientes", "*.json")))
    for r in rutas:
        ep = _j(r)
        if not isinstance(ep, dict) or not ep.get("_bucle") or ep.get("slug") in vistos:
            continue
        vistos.add(ep.get("slug"))
        p = pareja(ep)
        todos = set(p) | {q for e in _escenas(ep)[:-1] for q in [e.get("h")] if q and q != "neo"}
        out.append((str(ep.get("_generado") or ep.get("generado") or "")[:10], todos, frozenset(p)))
    return sorted(out, key=lambda x: x[0])


def validar_tanda(nuevos, hechos=None):
    """Motivos (por slug) si la tanda no rota: misma pareja dos veces el mismo día, o más de la mitad de la tanda con el mismo personaje."""
    hechos = capitulos_hechos() if hechos is None else hechos
    hoy = dt.date.today().isoformat()
    usadas = {p for f, _, p in hechos if f == hoy}
    cuenta, m = {}, {}
    pendientes = set(ausentes(hechos))   # nadie más de DIAS_SIN_SALIR días sin salir: mientras falte alguien, cada capítulo mete a uno
    for ep in nuevos:
        p = frozenset(pareja(ep))
        salen = set(p) | {e.get("h") for e in _escenas(ep)[:-1]}
        if pendientes and not salen & pendientes:
            m.setdefault(ep.get("slug"), []).append("rotación: mete a alguien que lleva días sin salir: " + ", ".join(NOMBRE[q] for q in PERSONAJES if q in pendientes))
        pendientes -= salen
        if salen & {"ruskis", "anfeta", "ojopollo"}:   # voces frágiles: uno por tanda
            pendientes -= {"ruskis", "anfeta", "ojopollo"}
        if p in usadas:
            m.setdefault(ep.get("slug"), []).append("rotación: la pareja " + " y ".join(NOMBRE.get(x, x) for x in sorted(p)) + " ya sale hoy")
        usadas.add(p)
        for q in p:
            cuenta[q] = cuenta.get(q, 0) + 1
            if len(nuevos) >= 3 and cuenta[q] > (len(nuevos) + 1) // 2:
                m.setdefault(ep.get("slug"), []).append(f"rotación: {NOMBRE.get(q, q)} sale en más de la mitad de la tanda")
    return m


def ausentes(hechos=None, hoy=None):
    """Personajes que llevan DIAS_SIN_SALIR días o más sin salir (los primeros, los que nunca han salido)."""
    hechos = capitulos_hechos() if hechos is None else hechos
    hoy = hoy or dt.date.today()
    ultimo = {}
    for f, todos, _ in hechos:
        for q in todos:
            ultimo[q] = max(f, ultimo.get(q, ""))
    limite = (hoy - dt.timedelta(days=DIAS_SIN_SALIR - 1)).isoformat()
    return sorted((q for q in PERSONAJES if ultimo.get(q, "") < limite), key=lambda q: ultimo.get(q, ""))


# ---------------------------------------------------------------- revisión del dueño
def vetos():
    return {str(v.get("slug")): str(v.get("motivo") or "") for v in (_j(os.path.join(CONTROL, "vetos.json"), {}) or {}).get("vetos", []) if isinstance(v, dict)}


def horas_de_espera():
    c = _j(os.path.join(CONTROL, "revision_guiones.json"), {}) or {}
    return float(c.get("horas", 6)) if c.get("activo") else 0.0


def huella_texto(ep):
    """Huella del texto exacto de las réplicas (para atar una lectura del dueño a ESE texto y no a otro)."""
    import hashlib
    return hashlib.sha256("\n".join(str(e.get("t", "")) for e in (ep.get("escenas") or []) if isinstance(e, dict)).encode("utf-8")).hexdigest()[:16]


def leidos_por_el_dueno():
    """Guiones que el dueño ya leyó y mandó grabar sin esperar (equipo/control/revision_guiones.json -> leidos_por_el_dueno).
    Cada entrada lleva su frase literal y la huella del texto: si el guion cambia una palabra, la lectura deja de valer."""
    c = _j(os.path.join(CONTROL, "revision_guiones.json"), {}) or {}
    return {str(x.get("slug")): str(x.get("huella") or "") for x in (c.get("leidos_por_el_dueno") or []) if isinstance(x, dict)}


def puerta(ep, ahora=None):
    """('ok'|'espera'|'veto', motivo) para un guion pendiente antes de grabarlo."""
    v = vetos().get(str(ep.get("slug")))
    if v is not None:
        return "veto", v or "rechazado por el dueño"
    hl = leidos_por_el_dueno().get(str(ep.get("slug")))
    if hl and hl == huella_texto(ep):   # 31/12/2026: el dueño ya lo leyó; la espera es para que lo lea, así que no hace falta
        return "ok", "leído por el dueño"
    h = horas_de_espera()
    if not h:
        return "ok", ""
    ahora = ahora or dt.datetime.now(dt.timezone.utc)
    try:
        t = dt.datetime.fromisoformat(str(ep.get("generado") or ep.get("_generado")).replace("Z", "+00:00"))
    except ValueError:
        return "espera", "sin fecha de escritura"
    falta = h - (ahora - t).total_seconds() / 3600
    return ("espera", f"el dueño puede leerlo {falta:.1f} h más") if falta > 0 else ("ok", "")


def texto_llano(ep):
    p = ", ".join(NOMBRE.get(x, x) for x in pareja(ep))
    lineas = [f"### {ep.get('titulo_fijo')}", f"Personajes: {p} (más Neo y el Nene en el cierre) · `{ep.get('slug')}`", ""]
    lineas += [f"{NOMBRE.get(e.get('h'), e.get('h'))}: {e.get('t')}  " for e in _escenas(ep)]
    f = ep.get("fuente_sabias") or {}
    lineas.append(f"\nFuente del «¿Sabías que?»: {f.get('fuente')} — {f.get('url')}")
    return "\n".join(lineas) + "\n"


def apuntar_para_revisar(eps):
    """Deja la tanda en texto llano, lo más nuevo arriba."""
    cab = "# Guiones para revisar\n\nLo más nuevo arriba. Para rechazar uno: `equipo/control/vetos.json`.\n\n"
    try:
        with open(PARA_REVISAR, encoding="utf-8") as f:
            previo = f.read().split("vetos.json`.\n\n", 1)[-1]
    except OSError:
        previo = ""
    tanda = f"## Tanda del {dt.datetime.now(dt.timezone.utc):%d/%m/%Y %H:%M} UTC\n\n" + "\n".join(texto_llano(e) for e in eps) + "\n"
    with open(PARA_REVISAR, "w", encoding="utf-8") as f:
        f.write(cab + tanda + previo[:60000])


def _rehacer():
    import cadencia as CAD
    l = (_j(os.path.join(CONTROL, "rehacer_lista.json"), {}) or {}).get("capitulos") or []
    if not CAD.activa() or not l:
        return ""
    hechos = " ".join(open(r, encoding="utf-8").read() for r in glob.glob(os.path.join(RAIZ, "cola", "*", "post.json")) + glob.glob(os.path.join(RAIZ, "publicados", "*", "post.json")) + glob.glob(os.path.join(RAIZ, "equipo", "guiones_gemini", "pendientes", "*.json")))
    quedan = [x["slug"] for x in l if x["slug"] not in hechos][:3]
    return "\n## REHECHOS COMPLETOS (además de los nuevos, hasta 3 al día)\nReescribe de cero, con esta misma estructura, el tema de: " + ", ".join(quedan) + ". Pon \"rehecho_de\": \"<ese nombre>\".\n" if quedan else ""


def encargo(cap0, n):
    """Encargo completo del guionista para n capítulos."""
    import canon
    import coherencia as CO
    faltan = ausentes()
    hoy = dt.date.today().isoformat()
    parejas = [" + ".join(NOMBRE.get(x, x) for x in sorted(p)) for f, _, p in capitulos_hechos() if f == hoy]
    return f"""ENCARGO: escribe {n} capítulos de «El Jambo que sabe», del {cap0} al {cap0 + n - 1}. Entrega un array JSON.
ESTRUCTURA FIJA (órdenes del dueño, 31/12/2026). Vídeo vertical de MENOS DE 45 s que se repite en bucle.

{CO.bloque_memoria()}
## 1. LA ESTRUCTURA (el código la comprueba; si falta algo, fuera)
a) «gancho» (segundo 1, ≤{GANCHO_MAX} palabras): habla AL ESPECTADOR, de tú, y le mete en la situación. Sin saludo, sin título, sin casa.
b) «gag» (3-5 réplicas, ≤{REPLICA_MAX} palabras): UNA situación, UN deseo, UN obstáculo, UN giro ("giro": true en una). DOS personajes como máximo.
   Cada réplica empuja la historia, se entiende sola y suena a su personaje. Si hace falta explicarla, reescribe. No nombres nada que no se haya visto u oído.
c) «moraleja» (h: neo, ≤{NEO_MAX} palabras): crítica con mala leche, sale de lo que ACABA de pasar y la cierra. Ni refrán ni sermón; no dice «moraleja».
d) «absurdo» (h: jambo, ≤{SABIAS_MAX} palabras): «¿Sabías que…?» al espectador, como gran secreto, del MISMO tema del capítulo. CIERTO: búscalo y apunta
   "fuente_sabias": {{"dato": "...", "fuente": "...", "url": "https://..."}}. Sin fuente comprobada no hay capítulo.
e) BUCLE: el Nene ABRE y CIERRA, siempre. Es el presentador: su primera frase va a cámara con una pregunta al espectador y la última es el
   «¿Sabías que…?». Si solo presenta, no cuenta como uno de los dos personajes de la historia. Explica el empalme en "bucle".
TOTAL: {PALABRAS_MIN}-{PALABRAS_MAX} palabras. Con dos cierres la historia tiene que ser SIMPLE: no la recortes a trozos, piénsala pequeña.
Humor ácido, español de calle de España con algún taco (Neo habla fino). Sin marcas, personas reales, sustancias ni colectivos.

## CANON (si lo contradices, fuera)
{canon.bloque()}
Lo que se ve además de la cara (gestos y objetos) SOLO puede salir de esta lista; cualquier otro objeto o acción no se dibuja y el guion se rechaza:
{chr(10).join("- " + k + ": " + v for k, v in lista_gestos().items())}
Se escribe en su réplica: "gesto": [{{"quien": "padre", "que": "reloj"}}, {{"quien": "jambo", "que": "reojo", "desde": 0.5}}].

## 2. ROTACIÓN (orden del dueño: que vayan cambiando los personajes)
- En esta tanda no se repite pareja ni sale nadie en más de la mitad. No siempre el Nene y Rosa.
- El Nene puede solo presentar (abre y cierra) y la historia ser de otros dos: así no cuenta como personaje.
- Llevan {DIAS_SIN_SALIR} días o más sin salir; mientras quede alguno, CADA capítulo lleva uno (lo comprueba el código): {', '.join(NOMBRE[q] + ' («' + q + '»)' for q in faltan[:6]) or 'ninguno'}.
- Parejas ya usadas hoy (no repetir): {'; '.join(parejas) or 'ninguna'}.
- El Ojo Pollo, el Anfeta y el Ruskis tienen voz frágil: como mucho uno por tanda y con 1-2 frases.

{_rehacer()}
## 3. ESQUEMA
Cada capítulo: slug, set (salon3d, cocina3d, dormitorio3d, bano3d, pasillo3d, portal, terraza, bar, calle), hora, protagonista, capitulo, titulo_capitulo
(≤6), titulo_fijo («CUANDO…», solo para el texto de la publicación), juego, premisa_una_frase, giro, resumen, moraleja (la frase de Neo), bucle,
fuente_sabias, comentario, escenas[]: {{"e", "h", "emo", "t", "p": [quién se ve, máx 2], "plano": "primerplano" en gancho y «absurdo"}}.
El «gancho» y el «absurdo» llevan el mismo "p" y el mismo "plano" para que el bucle no se note. «emo»: grita, ironia, susurra, chulea, cansado, enfado, sorpresa, seco.
"""
