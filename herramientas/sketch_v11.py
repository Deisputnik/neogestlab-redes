#!/usr/bin/env python3
"""FORMATO SKETCH v11 (orden del dueño 19/12/2026: «no se entiende nada, cada personaje va a su historia, la historia es pobre, no hace gracia;
ajusta sketch de humor que ya sepas que funcionan»).

Un capítulo = UN sketch con UN juego (la cosa absurda que alguien hace en una situación cotidiana reconocible), que escala tres veces entre
2-3 personajes y lo cierra Neo. Sustituye, solo para los guiones con "_guion_v11", a las reglas acumuladas de v7-v10 que obligaban a que hablaran
los siete personajes, cada uno con su gag, más guiño de país, hilo del capítulo anterior y cambio de decorado (el ruido que impedía entenderlo).

Estructura obligatoria (escenas, en orden):
  1 gancho   — el juego YA en marcha, en una frase (≤ 9 palabras): se entiende dónde estamos y qué pasa raro.
  2 gag      — el «normal» reacciona y pregunta o se queja.
  3-7 gag    — ESCALADA: el protagonista justifica el absurdo con su lógica y lo sube de nivel (mínimo 3 subidas del MISMO juego); cada réplica
               contesta a la anterior.
  giro       — en el último tercio: la lógica del juego se vuelve contra él o el normal acaba haciéndolo también (consecuencia de lo dicho).
  remate     — Neo, con un dato frío que cierra ESE juego y deja a alguien en evidencia (crítica con moraleja).
  cierre     — Neo, la enseñanza en una línea (= "moraleja").
  + pregunta_final del Nene que sea un coletazo del MISMO juego (contiene una palabra del juego), y Neo: «Sin créditos de uso.».

Uso: import sketch_v11 as SK; SK.validar(ep) → lista de motivos (vacía = válido).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formato_serie as FS  # noqa: E402
import guionista_gemini as G  # noqa: E402
import trama_nene as TN  # noqa: E402
import invitados as INV  # noqa: E402

HABLANTES_MIN, HABLANTES_MAX = 2, 3          # sin contar a Neo
ESCENAS_MIN, ESCENAS_MAX = 9, 12   # 19/12/2026 (3.ª): + moraleja de Neo + «¿Sabías que…?» absurdo del Nene
VOZ_MIN, VOZ_MAX = 65, 120   # 19/12/2026: el remate cierra el vídeo (sin cierre ni pregunta después)                   # palabras de voz (≈ 45-65 s con el reparto de ElevenLabs)
TOTAL_MAX = 122                              # con la pregunta final
PALABRAS_GANCHO = 14   # 19/12/2026: el dueño: «tienes vistas» tan corto no se entiende; la frase completa
PALABRAS_REPLICA = 13                        # el Nene hasta 15 (sus coletillas)
MIN_ESCALADA = 3
VACIAS = {"cuando", "porque", "pero", "para", "como", "esto", "esta", "este", "todo", "todos", "nada", "algo", "ahora", "aqui", "solo", "hasta",
          "desde", "sobre", "entre", "tiene", "tengo", "hace", "hacer", "dice", "mismo", "misma", "vecino", "vecina", "loco", "pasa", "dame",
          "hijos", "quien", "donde", "otra", "otro"}


TACOS = re.compile(r"\b(joder|jodid[oa]s?|hostia\w*|ostia\w*|cono|conazo|cojon\w*|cabron\w*|mierda\w*|gilipoll\w*|put[oa]s?|puta\w*|me cago|capull\w*|imbecil\w*|carajo|pavos|cagad\w*|tocapelotas|pringad[oa]s?|cutre\w*|mamon\w*|chorrad\w*)\b")
INSULTOS_PROHIBIDOS = re.compile(r"\b(maric\w*|subnormal\w*|retrasad\w*|sudac\w*|panchit\w*|negrat\w*|moro|moros|gitanad\w*|mongol\w*)\b")


def _claves(t):
    return {w for w in re.findall(r"[a-zñ]{4,}", G._norm(t)) if w not in VACIAS}


def _comparten(a, b):
    ka, kb = _claves(a), _claves(b)
    return bool(ka & kb) or any(x[:5] == y[:5] for x in ka for y in kb if len(x) >= 5 and len(y) >= 5)


# 19/12/2026 (orden del dueño): cada sketch parte de una NOTICIA REAL y reciente que la gente conoce (vivienda, precios, sueldos,
# burocracia, consumo, leyes absurdas, tecnología…), del país que sea. Nunca de sucesos con víctimas: el humor negro va contra la
# situación y el poder, no contra quien sufre un delito.
NOTICIA_DIAS_MAX = 45
PATRON_NOTICIA_PROHIBIDA = re.compile(
    r"violac|agresi[oó]n sexual|abuso|sexual|asesin|homicid|muert|muri[oó]|fallec|cad[aá]ver|suicid|v[ií]ctima|maltrat|"
    r"violencia de g[eé]nero|machis|secuestr|apu[ñn]al|dispar|tirot|atentad|terror|guerra|bombarde|accidente|incendio mortal|"
    r"menor de edad|ni[ñn]o|ni[ñn]a|beb[eé]|pederast|c[aá]rcel|prisi[oó]n|detenid|condenad|juicio|dedo", re.I)


def validar_noticia(ep, hoy=None):
    import datetime as _dt
    m = []
    n = ep.get("noticia")
    if not isinstance(n, dict):
        return ['falta "noticia": {titular, pais, fecha, fuente, url, dato}: el sketch parte de una noticia real reciente']
    tit = str(n.get("titular") or "")
    if not 4 <= G._palabras(tit) <= 25:
        m.append("noticia.titular: el titular real, 4-25 palabras")
    if not re.fullmatch(r"[A-Z]{2}", str(n.get("pais") or "")):
        m.append("noticia.pais: código de 2 letras (ES, MX, AR, CL, CO, US…)")
    if not str(n.get("url") or "").startswith("https://"):
        m.append("noticia.url: enlace https a la noticia")
    if not str(n.get("fuente") or "").strip():
        m.append("noticia.fuente: medio u organismo que la publica")
    try:
        f = _dt.date.fromisoformat(str(n.get("fecha")))
        hoy = hoy or _dt.date.today()
        if not 0 <= (hoy - f).days <= NOTICIA_DIAS_MAX:
            m.append(f"noticia.fecha: de los últimos {NOTICIA_DIAS_MAX} días (actualidad)")
    except ValueError:
        m.append("noticia.fecha: AAAA-MM-DD")
    if PATRON_NOTICIA_PROHIBIDA.search(" ".join([tit, str(ep.get("juego") or "")])):
        m.append("noticia prohibida: sucesos con víctimas (violencia, delitos sexuales, muertes, menores, cárcel) no se usan; elige economía, vivienda, precios, trámites, consumo, leyes o tecnología")
    dato = str(n.get("dato") or "").strip()
    if dato:
        num = re.findall(r"\d+(?:[.,]\d+)?", dato)
        rem = " ".join(str(e.get("t") or "") for e in (ep.get("escenas") or [])[-3:] if isinstance(e, dict))
        if num and not any(x in rem or x.replace(",", ".") in rem or x.replace(".", ",") in rem for x in num):
            m.append("la cifra real de noticia.dato (en número) sale en el giro o en el remate")
    return m


def validar(ep):
    if isinstance(ep, dict) and ep.get("_historia"):   # 27/12/2026: formato HISTORIA (herramientas/historia.py)
        import historia
        return historia.validar(ep)
    m = []
    if isinstance(ep, dict):
        if ep.get("rehecho_de"):   # 19/12/2026: reescritura de un capítulo antiguo; la noticia es opcional (si la trae, se valida)
            if not os.path.isdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "publicados", str(ep["rehecho_de"]))):
                m.append("rehecho_de: el slug de un capítulo publicado (de la lista del encargo)")
            if ep.get("noticia") is not None:
                m += validar_noticia(ep)
        else:
            m += validar_noticia(ep)
    if not isinstance(ep, dict):
        return ["no es un objeto JSON"]
    for campo, lo, hi in (("juego", 8, 35), ("premisa_una_frase", 8, 35), ("titulo_fijo", 3, 10), ("giro", 5, 18), ("moraleja", 5, 10)):
        n = G._palabras(ep.get(campo))
        if not lo <= n <= hi:
            m.append(f'«{campo}» de {lo}-{hi} palabras (tiene {n})')
    if not str(ep.get("titulo_fijo") or "").upper().startswith("CUANDO"):
        m.append("titulo_fijo empieza por «CUANDO» + situación cotidiana reconocible")
    if ep.get("set") not in G.ESTANCIAS:
        m.append(f"set: una de {', '.join(sorted(G.ESTANCIAS))}")
    prota = ep.get("protagonista")
    if prota not in G.PERSONAJES_VALIDOS or prota in ("neo", "cliente"):
        m.append("protagonista: uno del reparto (no Neo)")
    cap = ep.get("capitulo")
    if not isinstance(cap, int) or isinstance(cap, bool) or cap < 1:
        m.append('falta "capitulo"')
    elif cap in G._capitulos_usados():
        m.append(f"el capítulo {cap} ya está usado por otro guion: usa el número que te toca")
    if not 1 <= G._palabras(ep.get("titulo_capitulo")) <= 6:
        m.append("titulo_capitulo de 1-6 palabras")
    esc = ep.get("escenas")
    if not isinstance(esc, list) or not ESCENAS_MIN <= len(esc) <= ESCENAS_MAX:
        return m + [f"escenas: entre {ESCENAS_MIN} y {ESCENAS_MAX}"]
    if any(not isinstance(e, dict) for e in esc):
        return m + ["cada escena es un objeto"]
    tipos = [e.get("e") for e in esc]
    # 19/12/2026 (orden del dueño: «los remates son demasiado básicos»): el vídeo TERMINA EN EL GOLPE. Nada de cierre explicado ni pregunta
    # absurda después: la moraleja sale solo como rótulo. Orden: gancho, gags (escalada y giro) y el remate (último; lo dice Neo).
    # 19/12/2026 (3.ª orden del dueño): tras el golpe, Neo dice la moraleja con el dato real y el Nene cierra con un «¿Sabías que…?» absurdo
    # (verdad tonta contada como misterio, tipo «la piscina del Titanic sigue llena de agua»).
    if tipos[0] != "gancho" or tipos[-3:] != ["remate", "moraleja", "absurdo"] or any(t != "gag" for t in tipos[1:-3]):
        m.append("orden de escenas: gancho, gags (escalada y giro), remate (el golpe), moraleja de Neo y «¿Sabías que…?» absurdo del Nene")
    if esc[-2].get("h") != "neo" or G._palabras(esc[-2].get("t")) > 22:
        m.append("la moraleja la dice Neo, con el dato real, en 22 palabras como mucho")
    if esc[-1].get("h") != "jambo" or "sabias que" not in G._norm(str(esc[-1].get("t") or "")) or G._palabras(esc[-1].get("t")) > 20:
        m.append("la última escena es el Nene con un «¿Sabías que…?» absurdo pero cierto, en 20 palabras como mucho")
    # 19/12/2026 (2.ª): el remate lo dice quien tenga el golpe (no forzosamente Neo)
    if G._palabras(esc[-3].get("t")) > 16:
        m.append("remate de más de 16 palabras: un golpe corto, no una explicación")
    des = ep.get("remates_descartados")
    if not isinstance(des, list) or len([x for x in des if G._palabras(x) >= 3]) < 4:
        m.append('"remates_descartados": al menos 4 remates alternativos que escribiste y descartaste (te obliga a buscar el mejor)')
    hablan = [e.get("h") for e in esc[:-1] if e.get("h") != "neo"]   # el «¿Sabías que…?» final del Nene no cuenta como papel
    distintos = set(hablan)
    if any(h not in G.PERSONAJES_VALIDOS for h in distintos):
        m.append("solo hablan personajes del reparto con voz (los nuevos solo se citan)")
    if not HABLANTES_MIN <= len(distintos) <= HABLANTES_MAX:
        m.append(f"hablan {len(distintos)} personajes además de Neo: deben ser {HABLANTES_MIN}-{HABLANTES_MAX} (un sketch, no un desfile)")
    if prota in distintos:
        n_p = hablan.count(prota)
        if n_p < 3 or any(hablan.count(h) > n_p for h in distintos):
            m.append(f"el protagonista habla {n_p} veces: mínimo 3 y más que nadie (el juego es suyo)")
    else:
        m.append("el protagonista no habla")
    if any(e.get("h") == "neo" for i, e in enumerate(esc) if i != len(esc) - 2):
        m.append("Neo solo habla en la moraleja: dentro del sketch distrae")
    # 19/12/2026 (orden del dueño): 1-2 cambios de estancia a mitad del sketch; cada uno mete el plano de la casa por fuera (el ya guardado)
    cambios, est = [], ep.get("set")
    for i, e in enumerate(esc):
        if e.get("set") and e.get("set") != est:
            if e["set"] not in G.ESTANCIAS:
                m.append(f"escena {i + 1}: set desconocido «{e['set']}»")
            cambios.append(i); est = e["set"]
    if not 1 <= len(cambios) <= 2:
        m.append(f"{len(cambios)} cambios de estancia: pon 1 o 2 a mitad del sketch (cada uno mete el plano de la casa por fuera)")
    if any(i < 2 or i >= len(esc) - 2 for i in cambios):
        m.append("los cambios de estancia van a mitad: ni en las dos primeras escenas ni en el remate")
    voz = [G._palabras(e.get("t")) for e in esc]
    if voz[0] > PALABRAS_GANCHO:
        m.append(f"gancho de {voz[0]} palabras (máx {PALABRAS_GANCHO}): el juego en una frase")
    for i, (e, n) in enumerate(zip(esc, voz), 1):
        tope = 15 if e.get("h") == "jambo" else PALABRAS_REPLICA
        if i > 1 and e.get("e") == "gag" and n > tope:
            m.append(f"escena {i}: {n} palabras (máx {tope})")
    total = sum(voz)
    if not VOZ_MIN <= total <= VOZ_MAX:
        m.append(f"{total} palabras de voz (entre {VOZ_MIN} y {VOZ_MAX}: 45-65 s)")
    giros = [i for i, e in enumerate(esc) if e.get("giro")]
    if len(giros) != 1:
        m.append('exactamente una escena con "giro": true')
    elif giros[0] < (len(esc) * 2) // 3 - 1 or esc[giros[0]].get("e") != "gag" or giros[0] >= len(esc) - 3:
        m.append("el giro va en el último tercio, antes del remate")
    escalada = [e for e in esc[2:-1] if e.get("h") == prota and not e.get("giro")]
    if len(escalada) < MIN_ESCALADA - 1:
        m.append(f"escalada floja: el protagonista sube el juego al menos {MIN_ESCALADA} veces (gancho incluido)")
    for i in range(1, len(esc)):
        if not str(esc[i].get("por_que_hace_gracia") or "").strip():
            m.append(f"escena {i + 1}: falta «por_que_hace_gracia» (qué sube del juego)")
            break
    juego = str(ep.get("juego") or "")
    base = " ".join([juego, str(ep.get("titulo_fijo") or ""), str(esc[0].get("t") or "")])
    if giros and not _comparten(esc[giros[0]].get("t", ""), base):
        m.append("el giro no recoge ninguna palabra del juego, del título o del gancho: tiene que salir del mismo juego")
    if not _comparten(esc[-3].get("t", ""), base) and not _comparten(esc[-3].get("t", ""), esc[-4].get("t", "")):
        m.append("el remate no recoge nada del juego ni del giro: tiene que rematar ESE juego")
    risas = sum(1 for e in esc if e.get("risa"))
    if not 1 <= risas <= 3:
        m.append('"risa": true en 1-3 escenas (el giro y, si acaso, un golpe de la escalada o el remate)')
    textos_nene = [str(e.get("t") or "") for e in esc if e.get("h") == "jambo"]
    if textos_nene and not any(G.PATRON_MULETILLA_JAMBO.search(G._norm(t)) for t in textos_nene):
        m.append("el Nene dice al menos una vez «¡Qué pasa, loco!»")
    if sum(G._norm(t).count(G.COLETILLA_JAMBO) for t in textos_nene) > 1:
        m.append("«Dame algo, por mis hijos» como mucho una vez")
    if any(re.search(r"\bjambo\b", str(e.get("t") or ""), re.I) for e in esc):
        m.append("nadie dice «Jambo»: se le llama «el Nene»")
    if sum(G._norm(str(e.get("t") or "")).count("comeme los huevos") for e in esc) > 1:
        m.append("«¡Cómeme los huevos!» como mucho una vez")
    for i, e in enumerate(esc):   # 19/12/2026 (orden del dueño): solo Rosa, solo al Nene
        if "comeme los huevos" in G._norm(str(e.get("t") or "")):
            vecinos = {esc[j].get("h") for j in (i - 1, i + 1) if 0 <= j < len(esc)}
            if e.get("h") != "rosa" or "jambo" not in vecinos:
                m.append("«¡Cómeme los huevos!» solo lo dice Rosa y solo al Nene (justo después o antes de una réplica suya)")
    m.extend(x for x in FS.validar_padre(esc, TN.tope_padre(ep)) if not (prota == "padre" and "no abre ni remata" in x))   # si protagoniza, puede abrir
    # 19/12/2026 (orden del dueño, ya vigente desde el 22/11): hablan como en la calle, con tacos; Neo es el único fino
    voz_calle = " ".join(G._norm(str(e.get("t") or "")) for e in esc if e.get("h") != "neo")
    if len(TACOS.findall(voz_calle)) < 3:
        m.append("hablan demasiado fino: al menos 3 tacos o vulgarismos de calle (joder, coño, hostia, cojones, mierda, cabrón, gilipollas, me cago en…) repartidos con naturalidad; Neo es el único fino")
    if any(TACOS.search(G._norm(str(e.get("t") or ""))) for e in esc if e.get("h") == "neo"):
        m.append("Neo no dice tacos: es el único fino (el contraste hace gracia)")
    if INSULTOS_PROHIBIDOS.search(" ".join(G._norm(str(e.get("t") or "")) for e in esc)):
        m.append("insulto contra un colectivo (origen, orientación, discapacidad): prohibido; los tacos sí, los insultos a colectivos no")
    if any(re.search(r"\bmoralej", str(e.get("t") or ""), re.I) for e in esc):
        m.append("la palabra «moraleja» no se dice")
    m.extend(INV.validar(ep))   # 25/12/2026: invitados (turno por capítulo, réplicas y sitio)
    m.extend(TN.validar(ep))   # 23/12/2026 (orden del dueño): la trama del Nene, Rosa y el padre va en todos los capítulos
    if ep.get("pregunta_final"):
        m.append("sin pregunta_final: el vídeo acaba en el remate (orden del dueño 19/12/2026: las preguntas absurdas del final no tenían gracia)")
    return m
