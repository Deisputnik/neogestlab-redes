#!/usr/bin/env python3
"""FORMATO NUEVO DE LA SERIE (orden del dueño 10/12/2026, pilotos 901/902/903 aprobados). Lógica PURA: sin red, sin API, sin claves.

La comparten el Guionista (`guionista_gemini.py`: prompt y validador), el montaje (`montar_episodio.py`), el render (`estudio/gen_episodios.py`),
la guardia de versión (`version_guion.py`) y el rescate de guion. Una sola definición de:

1. FINAL NUEVO: tras la enseñanza, el JAMBO hace una pregunta absurda pero original y NEO responde siempre «Sin créditos de uso.» (como una IA que
   se queda sin sesión). Sustituye a la pregunta existencial de Sindy. Campo del guion: `pregunta_final {id, tema, texto, respuesta_neo}` (los
   pilotos la guardan como `{jambo, neo}`: se leen las dos formas). Las dos escenas `pregunta` las añade el montaje (`escenas_final`).
2. PADRE DE ROSA: voz Gaspar, seseo escrito solo en sus réplicas, 1-2 réplicas por episodio, Rosa habla escondida detrás de él.
3. LA CABRA: cruza el fondo sin motivo, en un pase fugaz de CABRA_DUR = 0,5 s (orden del dueño 11/12/2026), por delante, con un adorno distinto cada vez, 1-3 cruces por episodio, determinista según el id.
4. «¿SABÍAS QUE?»: estructura, banco de hechos verificados y comprobación de cifras (el generador NO inventa datos: sin hecho verificado no hay pieza).
"""
import copy
import hashlib
import json
import os
import re
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HECHOS_SABIAS_QUE = os.path.join(RAIZ, "equipo", "sabias_que_hechos.json")

# ------------------------------------------------------------------------------------------------ utilidades
def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFD", str(s).lower()) if unicodedata.category(c) != "Mn")
    return " ".join(re.sub(r"[^a-z0-9ñ ]+", " ", s).split())


def palabras(t):
    return len(re.findall(r"[\wáéíóúüñÁÉÍÓÚÜÑ]+", str(t)))


def _h(texto, salt=""):
    return int(hashlib.sha256((salt + "|" + str(texto)).encode("utf-8")).hexdigest(), 16)


# ------------------------------------------------------------------------------------------------ 1. FINAL NUEVO
FRASE_NEO_FINAL = "Sin créditos de uso."
MIN_PALABRAS_PREGUNTA_FINAL, MAX_PALABRAS_PREGUNTA_FINAL = 5, 14   # el Pintas habla despacio (≈ 1,7 palabras/s): 14 palabras son ≈ 8 s con la respuesta
# temas que ninguna pregunta final puede tocar (biblia §4 y §14): se comparte con el Guionista
PATRON_VETADO = re.compile(r"(muert|morir|\bmuer[oe]\b|\bmori[rdé]|entierr|funeral|\bdios\b|religi|iglesia|cristo|jes[uú]s|\bpapa\b|pol[ií]tic|\bpartido\b|gobierno|elecciones|enfermed|c[aá]ncer|suicid|\bnegros?\b|gitan|inmigra|jud[ií]os|musulman)", re.I)


def es_respuesta_neo(texto):
    """True si Neo dice exactamente «Sin créditos de uso.» (se ignoran mayúsculas, tildes y puntuación)."""
    return norm(texto) == norm(FRASE_NEO_FINAL)


def final_de(g):
    """El final NUEVO del guion como {texto, respuesta_neo, ...} o None si no lo tiene. Lee `pregunta_final` con `{texto, respuesta_neo}` (Guionista)
    o `{jambo, neo}` (pilotos 901-903). No mira `pregunta_existencial` (el final antiguo de Sindy: ver `final_antiguo`)."""
    pf = (g or {}).get("pregunta_final") if isinstance(g, dict) else None
    if not isinstance(pf, dict):
        return None
    texto = pf.get("texto") if pf.get("texto") is not None else pf.get("jambo")
    resp = pf.get("respuesta_neo") if pf.get("respuesta_neo") is not None else pf.get("neo")
    if not str(texto or "").strip() and not str(resp or "").strip():
        return None
    return {**{k: v for k, v in pf.items() if k not in ("jambo", "neo")}, "texto": str(texto or "").strip(), "respuesta_neo": str(resp or "").strip()}


def final_antiguo(g):
    """Final antiguo (la pregunta existencial de Sindy y «Sin datos suficientes»): lo tienen los guiones previos al 10/12/2026."""
    return isinstance(g, dict) and isinstance(g.get("pregunta_existencial"), dict) and final_de(g) is None


def texto_final(g):
    """(texto de la pregunta, respuesta de Neo) del final que lleve el guion, nuevo o antiguo; ('', '') si no tiene."""
    pf = final_de(g)
    if pf:
        return pf["texto"], pf["respuesta_neo"]
    pe = (g or {}).get("pregunta_existencial") if isinstance(g, dict) else None
    if isinstance(pe, dict):
        return str(pe.get("texto") or "").strip(), str(pe.get("respuesta_neo") or "").strip()
    return "", ""


def validar_final(pf, usadas=()):
    """Motivos de rechazo del final NUEVO (lista vacía = válido). `pf` = dict de `final_de`. `usadas` = textos normalizados ya usados."""
    m = []
    if not isinstance(pf, dict):
        return ['falta "pregunta_final": {"id", "tema", "texto", "respuesta_neo"} (el Jambo pregunta y Neo responde «Sin créditos de uso.»; biblia §6 punto 7)']
    txt, rsp = str(pf.get("texto") or ""), str(pf.get("respuesta_neo") or "")
    n = palabras(txt)
    if not (MIN_PALABRAS_PREGUNTA_FINAL <= n <= MAX_PALABRAS_PREGUNTA_FINAL) or "¿" not in txt or "?" not in txt:
        m.append(f"pregunta_final: texto de {MIN_PALABRAS_PREGUNTA_FINAL}-{MAX_PALABRAS_PREGUNTA_FINAL} palabras entre ¿? (tiene {n}); la dice el Jambo, que habla despacio")
    elif PATRON_VETADO.search(txt):
        m.append("pregunta_final toca un tema vetado (muerte, religión, política, enfermedad o colectivos)")
    elif norm(txt) in usadas:
        m.append("pregunta_final repetida: ya se usó en otro guion o está marcada como usada; inventa otra original")
    if re.search(r"\bjambo\b", txt, re.I):
        m.append("pregunta_final dice «Jambo»: nadie pronuncia ese nombre (la voz lo lee mal)")
    if not es_respuesta_neo(rsp):
        m.append(f"pregunta_final.respuesta_neo debe ser exactamente «{FRASE_NEO_FINAL}» (Neo se queda sin sesión, como una IA sin créditos)")
    return m


def escenas_final(pf):
    """Las dos escenas finales (tras el cierre, antes de la promo de 3 s), igual que en los pilotos: el Jambo pregunta en plano medio y Neo responde en seco."""
    t1, t2 = str(pf["texto"]).strip(), (str(pf.get("respuesta_neo") or "").strip() or FRASE_NEO_FINAL)
    return [{"e": "pregunta", "h": "jambo", "v": t1, "t": t1, "p": ["jambo", "neo"], "emo": "chulea", "risa": False, "plano": "medio"},
            {"e": "pregunta", "h": "neo", "v": t2, "t": t2, "p": ["neo", "jambo"], "emo": "seco", "risa": False, "plano": "medio"}]


def migrar_final(g):
    """Guion con el final ANTIGUO (pregunta_existencial de Sindy) → final nuevo. Devuelve (guion nuevo, motivo de descarte o None).
    Solo para borradores que ya estaban esperando en pendientes/ cuando cambió el formato; el Guionista ya no los produce. Si la pregunta cabe en 14
    palabras la dice el Jambo igual; si no, el guion se descarta para regenerarlo (nunca se acorta una pregunta a ciegas)."""
    if not isinstance(g, dict) or final_de(g) is not None or not isinstance(g.get("pregunta_existencial"), dict):
        return g, None
    pe = g["pregunta_existencial"]
    txt = str(pe.get("texto") or "").strip()
    if not txt or palabras(txt) > MAX_PALABRAS_PREGUNTA_FINAL:
        return g, (f"final antiguo de Sindy con una pregunta de {palabras(txt)} palabras (> {MAX_PALABRAS_PREGUNTA_FINAL}): "
                   "no cabe en la voz del Jambo; regenerar el guion con el final nuevo (pregunta_final)")
    g2 = {k: v for k, v in g.items() if k != "pregunta_existencial"}
    g2["pregunta_final"] = {"id": pe.get("id") or "", "tema": pe.get("tema") or "libre", "texto": txt, "respuesta_neo": FRASE_NEO_FINAL}
    g2["_final_migrado"] = "final antiguo (Sindy + «sin datos») pasado al final nuevo (Jambo + «Sin créditos de uso.») al montar, 10/12/2026"
    return g2, None


# ------------------------------------------------------------------------------------------------ 2. PADRE DE ROSA
PADRE = "padre"
PADRE_VOZ_ID = "nMvZRihyU408YNgNXHuX"   # Gaspar · Raspy Grumpy Spanish Man (la misma que usa herramientas/pilotos_voces.py)
PADRE_MAX_REPLICAS = 2
PADRE_MAX_REPLICAS_PROTAGONISTA = 4   # 14/12/2026: el capítulo que protagoniza el padre (rotación de herramientas/protagonista.py) le da 3-4 réplicas
PADRE_FRASE = "del corasón"   # 14/12/2026 (orden del dueño): ante cualquier problema AJENO dice «eso es del corasón» (diagnostica al otro); NUNCA «mi corasón» (antes: «¡Eso es un problema de mi corasón!»)
PATRON_MI_CORAZON = re.compile(r"\bmi\s+cora[sz][oó]n|\bcora[sz][oó]n\s+m[ií]o|\bme\s+(?:\w+\s+){1,3}?(?:el|al|del)\s+cora[sz][oó]n", re.I)   # «mi corasón», «el corasón mío», «me altera el corasón»
# Reparto de los pilotos (herramientas/pilotos/A_eps.json): el padre en primer término mirando a Rosa y Rosa, más pequeña, asomando por detrás
CAST_PADRE_ROSA = {"padre": {"x": 0.46, "flip": True}, "rosa": {"x": 0.73, "flip": True, "scale": 0.94, "detras": True}}   # 19/12/2026: 0,63 -> 0,73, el dueño: «sepárala un poquito para que se le vea más»
# formas con seseo del padre (resibía, corasón, vesino, vergüensa): en la boca de cualquier otro personaje son un error
PATRON_SESEO_AJENO = re.compile(r"\b(coras[oó]n|resib\w*|vesin\w*|vergüens\w*|verguens\w*)", re.I)


def sesear(texto):
    """Seseo ESCRITO (z y c suave → s): «corazón» → «corasón», «vecino» → «vesino», «vergüenza» → «vergüensa». Idempotente. Solo se aplica a las réplicas del padre."""
    t = re.sub(r"c(?=[eiéíEIÉÍ])", "s", str(texto))
    t = re.sub(r"C(?=[eiéíEIÉÍ])", "S", t)
    return t.replace("z", "s").replace("Z", "S")


def con_padre(escenas):
    return any(isinstance(e, dict) and (e.get("h") == PADRE or PADRE in (e.get("p") or [])) for e in escenas)


def _pareja(e):
    """[hablante, otro] si el Nene habla de Rosa o Rosa habla al Nene: salen los dos en el plano (orden del dueño 23/12/2026: que se note)."""
    t = str(e.get("t") or e.get("v") or "").lower()
    if e.get("e") in ("gancho", "moraleja", "absurdo"):
        return None
    if e.get("h") == "jambo" and re.search(r"\brosa\b", t):
        return ["jambo", "rosa"]
    if e.get("h") == "rosa" and re.search(r"\bnene\b", t):
        return ["rosa", "jambo"]
    return None


def normalizar_padre(escenas):
    """Deja el reparto del padre como en los pilotos, EN SITIO y de forma idempotente: (1) seseo en sus réplicas (v, t y voz_tts); (2) donde él o Rosa
    hablan y el otro está en escena, la pareja va junta (`p` = [hablante, otro]) y Rosa asoma por su hombro (`cast` de los pilotos, solo si la escena
    no trae el suyo). Devuelve la lista de cambios (para el log)."""
    cambios = []
    for i, e in enumerate(escenas, 1):
        if isinstance(e, dict) and _pareja(e) and e.get("p") != _pareja(e):
            e["p"] = _pareja(e); e.pop("cast", None); cambios.append(f"escena {i}: el Nene y Rosa, juntos en el plano")
    if not con_padre(escenas):
        return cambios
    for i, e in enumerate(escenas, 1):
        if not isinstance(e, dict):
            continue
        if e.get("h") == PADRE:
            for k in ("v", "t", "voz_tts"):
                if isinstance(e.get(k), str) and sesear(e[k]) != e[k]:
                    e[k] = sesear(e[k]); cambios.append(f"escena {i}: seseo en «{k}» del padre")
        if e.get("h") in (PADRE, "rosa") and not _pareja(e):
            otro = "rosa" if e["h"] == PADRE else PADRE
            if e.get("p") != [e["h"], otro]:
                e["p"] = [e["h"], otro]; cambios.append(f"escena {i}: p = [{e['h']}, {otro}] (Rosa habla escondida detrás del padre)")
        p = e.get("p") or []
        if PADRE in p and "rosa" in p and not isinstance(e.get("cast"), dict):
            e["cast"] = copy.deepcopy(CAST_PADRE_ROSA); cambios.append(f"escena {i}: Rosa asoma por el hombro del padre (cast)")
    return cambios


def validar_padre(escenas, max_replicas=PADRE_MAX_REPLICAS):
    """Motivos de rechazo del padre de Rosa en un guion NUEVO (lista vacía si no sale o si está bien). `max_replicas` sube a PADRE_MAX_REPLICAS_PROTAGONISTA
    en el capítulo que protagoniza (herramientas/protagonista.py)."""
    m = []
    suyas = [e for e in escenas if isinstance(e, dict) and e.get("h") == PADRE]
    if suyas and len(suyas) > max_replicas:
        m.append(f"el padre de Rosa tiene {len(suyas)} réplicas (máx {max_replicas}): la serie no gira en torno a él ni a Rosa (salvo en el capítulo que protagoniza)")
    for i, e in enumerate(escenas, 1):
        if isinstance(e, dict) and e.get("h") == PADRE and PATRON_MI_CORAZON.search(str(e.get("t", ""))):
            m.append(f"escena {i}: el padre NO dice «mi corasón» (orden del dueño 14/12/2026): ante el problema AJENO diagnostica «eso es del corasón» (p. ej. «Eso es del corasón, hijo.»)")
    if con_padre(escenas) and not suyas:
        m.append("el padre de Rosa sale en el plano pero no dice ninguna réplica: o habla (1-2) o no aparece")
    for i, e in enumerate(escenas, 1):
        if isinstance(e, dict) and e.get("h") not in (PADRE, None) and PATRON_SESEO_AJENO.search(str(e.get("t", ""))):
            m.append(f"escena {i}: seseo escrito («corasón», «resibía», «vesino»…) en una réplica que no es del padre: el seseo es solo suyo")
    for i, e in enumerate(escenas, 1):
        if isinstance(e, dict) and e.get("h") == PADRE and e.get("e") in ("remate", "cierre", "gancho"):
            m.append(f"escena {i}: el padre no abre ni remata: sus 1-2 réplicas van en golpes de la escalada")
    return m


# 13/12/2026 (orden del dueño: «solo he visto 1 o 2 nuevos con la cabra, el padre…»): hasta hoy el padre era «opcional» en el prompt y el modelo nunca lo usaba
# (0 de 17 episodios en cola). Ahora lo decide el CÓDIGO por número de capítulo, como el guiño de país: 1 de cada PADRE_FRECUENCIA episodios de El Jambo lleva
# al padre (1-2 réplicas) y, con él, un momento del arco de Rosa (la frecuencia se fija abajo: hoy, todos). Revertir: PADRE_FRECUENCIA = 0 (vuelve a ser opcional y sin comprobación).
PADRE_FRECUENCIA = 1   # 13/12/2026 (2.ª orden del dueño: «en todos aparecen el padre, la cabra, los nuevos roles»): 1 = todos los episodios de El Jambo; 2 = uno de cada dos


def toca_padre(capitulo):
    """¿Este capítulo de El Jambo lleva al padre de Rosa? Por hash del número de capítulo (no por azar del modelo). None si no hay número válido."""
    if not PADRE_FRECUENCIA:
        return None
    if isinstance(capitulo, bool) or not isinstance(capitulo, int):
        return None
    return _h(f"padre-toca:{capitulo}") % PADRE_FRECUENCIA == 0


def bloque_padre_prompt(capitulo0, n):
    """Filas del prompt: capítulo a capítulo, a quién le toca el padre (decidido por código)."""
    return "\n".join(f"    - capítulo {c}: " + ("CON EL PADRE (1-2 réplicas suyas + momento del arco de Rosa)" if toca_padre(c) else "SIN el padre (no escribas réplicas suyas ni lo pongas en escena)")
                     for c in range(capitulo0, capitulo0 + n))


def comprobar_padre_capitulo(ep, escenas):
    """Motivos si el guion no hace lo que el código decidió para ese capítulo (con padre / sin padre). Solo guiones de El Jambo v9."""
    cap = ep.get("capitulo")
    t = toca_padre(cap)
    if t is None:
        return []
    suyas = [e for e in escenas if isinstance(e, dict) and e.get("h") == PADRE]
    if t and not suyas:
        return [f"PADRE: al capítulo {cap} le toca el padre de Rosa (decidido por código): añade 1-2 réplicas suyas en golpes de la escalada, con su «eso es del corasón» "
                "ante el problema de otro (nunca «mi corasón»); sale, pero no manda: 1 réplica (2 si protagoniza Rosa, 3-4 si protagoniza él), nunca el gancho, el remate ni el cierre"]
    if not t and (suyas or con_padre(escenas)):
        return [f"PADRE: al capítulo {cap} no le toca el padre (decidido por código): quita sus réplicas y que no salga en escena"]
    return []


# ------------------------------------------------------------------------------------------------ 3. LA CABRA
# La misma lista y el mismo orden que ADORNOS_CABRA de render/estudio/src/studio/characters.js (lo comprueba test_formato_serie.py)
ADORNOS_CABRA = ["fiesta", "gafas_cadena", "tutu", "cono_obra", "chistera", "flotador", "flores", "capa", "corona", "auriculares"]
CABRA_MIN, CABRA_MAX = 1, 3
CABRA_F0, CABRA_F1 = 0.04, 0.96   # como los pilotos: ventana de la escena donde cabe el pase; el pase dura CABRA_DUR y va centrado en ella
# 11/12/2026 (orden del dueño: «tan rápida que casi ni se vea, pero se vea»): el pase pasa de ≤ 1,5 s a 0,5 s. A 30 fps son 15 fotogramas de recorrido
# (la cabra mide ≈ 0,37 de la anchura y entra y sale por los lados: ≈ 15 fotogramas con alguna parte a la vista, a ≈ 95 px por fotograma). Revertir: CABRA_DUR = 1.5.
CABRA_DUR = 0.5
CABRA_MIN_PALABRAS = 4            # 4 palabras ≈ 1,6-2 s de escena: de sobra para un pase de 0,5 s centrado (con 1,5 s hacía falta ≈ 2 s). No se baja: cambiaría el reparto determinista por id


def cabra_tiempos(cabra, dur_escena):
    """(t0, dur) en segundos del pase de la cabra dentro de una escena de `dur_escena` s, a partir de su `cabra {f0, f1}`. El pase dura CABRA_DUR
    (o toda la ventana f0-f1 si fuera más corta) y va centrado en la ventana. Lo usa `estudio/gen_episodios.py`."""
    f0, f1 = cabra.get("f0", CABRA_F0), cabra.get("f1", CABRA_F1)
    ventana = (f1 - f0) * dur_escena
    dur = min(CABRA_DUR, ventana)
    return round(f0 * dur_escena + max(0.0, (ventana - dur) / 2), 2), round(dur, 2)
PATRON_CABRA = re.compile(r"\bcabr(a|as|ita|itas)\b", re.I)


def cabra_auto(slug, escenas):
    """Reparte 1-3 cruces de la cabra por el episodio, de forma DETERMINISTA según el id (slug). EN SITIO; devuelve la lista de escenas con cabra nueva.
    - Solo en golpes de la escalada (`gag`) de ≥ 4 palabras: nunca en el gancho (título fijo), el remate de Neo, el cierre ni el final.
    - Ya hay cabra en el guion (los pilotos, o una pasada anterior): no se toca nada (idempotente).
    - Dirección alternando desde una semilla del id, adorno bizarro distinto en cada cruce y distinto de un episodio a otro según el id."""
    esc = [e for e in escenas if isinstance(e, dict)]
    if any(isinstance(e.get("cabra"), dict) for e in esc):
        return []
    cand = [i for i, e in enumerate(esc) if e.get("e") == "gag" and palabras(e.get("v") or e.get("t")) >= CABRA_MIN_PALABRAS]
    if not cand:
        return []
    h = _h(slug, "cabra")
    k = min(len(cand), CABRA_MIN + h % (CABRA_MAX - CABRA_MIN + 1))
    arranque, paso = (h // 7) % len(cand), max(1, len(cand) // k)
    elegidas = []
    j = 0
    while len(elegidas) < k and j < 2 * len(cand):
        i = cand[(arranque + j * paso) % len(cand)]
        if i not in elegidas:
            elegidas.append(i)
        j += 1
    elegidas.sort()
    direccion = 1 if (h // 11) % 2 == 0 else -1
    adorno0 = (h // 13) % len(ADORNOS_CABRA)
    nuevas = []
    for n, i in enumerate(elegidas):
        esc[i]["cabra"] = {"f0": CABRA_F0, "f1": CABRA_F1, "dir": direccion * (1 if n % 2 == 0 else -1), "adorno": ADORNOS_CABRA[(adorno0 + 3 * n) % len(ADORNOS_CABRA)]}   # 3 es primo con 10: nunca repite adorno
        nuevas.append(esc[i])
    return nuevas


def golpes_corto(candidatos, escenas_giro, duracion, hueco, maximo=3):
    """30/12/2026: qué golpes entran en la versión corta. Antes eran los PRIMEROS que cabían, y el giro (segunda mitad) se perdía: el
    remate quedaba sin sentido. Ahora entra el giro y los que van pegados al remate, de atrás adelante. Devuelve en el orden original."""
    orden = [s for s in candidatos if s in escenas_giro] + [s for s in reversed(candidatos) if s not in escenas_giro]
    elegidas = []
    for s in orden:
        d = duracion(s)
        if len(elegidas) >= maximo or d > hueco:
            break
        elegidas.append(s)
        hueco -= d
    return [s for s in candidatos if s in elegidas]


def validar_cabra(escenas):
    """Motivos de rechazo: la cabra la pone el código; nadie la comenta ni la escribe."""
    return [f"escena {i}: la réplica habla de la cabra: nadie la comenta ni reacciona (la pone el render sola)"
            for i, e in enumerate(escenas, 1) if isinstance(e, dict) and PATRON_CABRA.search(str(e.get("t", "")))]


# ------------------------------------------------------------------------------------------------ 4. «¿SABÍAS QUE?»
FORMATO_SABIAS_QUE = "sabias_que"
SABIAS_OBJETIVO = 74   # 27/12/2026 (orden del dueño): menos de 45 s (≈ 0,55 s por palabra medidos)
SABIAS_MIN_VOZ, SABIAS_MAX_VOZ = 60, 80      # palabras del cuerpo: 79 → 43-48 s con la pregunta final
SABIAS_MAX_TOTAL = 125                         # cuerpo + pregunta final + respuesta de Neo (≈ 70 s)
SABIAS_MAX_GANCHO = 8                          # «¿Sabías que…?» en menos de 3 s
SABIAS_CASA_POS, SABIAS_CASA_DUR = 1, 0.7      # la casa justo tras la frase, 0,7 s (DIRECTIVA §4)
SABIAS_PERSONAJES = {"sindy", "felipe", "neo", "rosa", "padre", "conchaqueton", "jambo"}
SABIAS_COLETILLA_FELIPE = "lo vi en tok tok"
HORA_SABIAS_QUE = "11:30"


def es_sabias_que(pid):
    """El «¿Sabías que?» se reconoce por el nombre de su carpeta (`NNN_sabias_que_<slug>`, como el piloto 903): una sola definición para el montaje,
    la reprogramación y el relevo de huecos."""
    return "sabias_que" in str(pid).lower()
PATRON_GANCHO_SABIAS = re.compile(r"^\W*¿\s*sab[ií]as que\b", re.I)
PATRON_DATO_NEO = re.compile(r"^\W*dato\s*:", re.I)

_UNIDADES = ("cero dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte "
             "veintiuno veintidos veintitres veinticuatro veinticinco veintiseis veintisiete veintiocho veintinueve treinta cuarenta cincuenta sesenta setenta "
             "ochenta noventa cien ciento doscientos doscientas trescientos trescientas cuatrocientos cuatrocientas quinientos quinientas seiscientos seiscientas "
             "setecientos setecientas ochocientos ochocientas novecientos novecientas mil miles millon millones billon billones medio media docena").split()
NUMERALES = frozenset(_UNIDADES)   # «un», «uno», «una» quedan fuera: son artículos casi siempre


def cifras_en(texto):
    """Conjunto de cifras de un texto: dígitos y numerales escritos con letra (la voz dice las cifras en letra), normalizados."""
    t = norm(texto)
    return {tok for tok in t.split() if tok.isdigit() or tok in NUMERALES}


def cargar_hechos(ruta=None):
    try:
        with open(ruta or HECHOS_SABIAS_QUE, encoding="utf-8") as f:
            d = json.load(f)
        return [h for h in d.get("hechos", []) if isinstance(h, dict)]
    except Exception:
        return []


def hecho_valido(h):
    """Un hecho solo vale para generar si está VERIFICADO, con fecha de verificación, el dato escrito y al menos 2 fuentes con nombre."""
    return (isinstance(h, dict) and h.get("estado") == "verificado" and str(h.get("verificado_el") or "").strip() and len(str(h.get("dato") or "").split()) >= 6
            and isinstance(h.get("fuentes"), list) and len([f for f in h["fuentes"] if str(f).strip()]) >= 2 and str(h.get("id") or "").strip() != "")


def hechos_libres(hechos=None):
    """Hechos verificados y aún sin usar. Sin ninguno, el generador no produce pieza (no inventa datos)."""
    return [h for h in (cargar_hechos() if hechos is None else hechos) if hecho_valido(h) and not h.get("usado_en")]


def cifras_permitidas(hecho):
    """Cifras que Neo puede decir: las del dato verificado y las que el hecho lista aparte (`cifras_permitidas`, escritas con letra o dígitos)."""
    return cifras_en(hecho.get("dato", "")) | cifras_en(" ".join(str(x) for x in hecho.get("cifras_permitidas") or []))


def validar_sabias_que(ep, hecho, usadas_titulos=()):
    """Estructura del guion «¿Sabías que?» (equipo/serie_jambo.md §19). `hecho` = el del banco verificado al que dice responder (`hecho_id`).
    Devuelve motivos de rechazo (lista vacía = válido). No llama a ninguna API."""
    m = []
    if not hecho_valido(hecho):
        return ["hecho_id sin hecho verificado en equipo/sabias_que_hechos.json (con fuentes y fecha de verificación): sin dato verificado no hay pieza"]
    escenas = [e for e in (ep.get("escenas") or []) if isinstance(e, dict)]
    if len(escenas) < 7:
        m.append(f"solo {len(escenas)} escenas (mínimo 7: gancho, golpes, remate y cierre)")
    if not escenas or escenas[0].get("e") != "gancho":
        m.append("la primera escena no es el gancho")
    else:
        g = str(escenas[0].get("t", ""))
        if not PATRON_GANCHO_SABIAS.search(g):
            m.append("el gancho debe empezar por «¿Sabías que…?» desde el fotograma 0")
        elif palabras(g) > SABIAS_MAX_GANCHO:
            m.append(f"el gancho tiene {palabras(g)} palabras (máx {SABIAS_MAX_GANCHO}): «¿Sabías que…?» tiene que decirse en menos de 3 s")
    estilos = [e.get("e") for e in escenas]
    if estilos.count("remate") != 1 or not any(e.get("e") == "remate" and e.get("h") == "neo" for e in escenas):
        m.append("falta un único remate de Neo")
    if not any(e.get("e") == "cierre" for e in escenas) or estilos[-1:] != ["cierre"]:
        m.append("el cuerpo debe acabar en el cierre con la enseñanza de bar")
    hablan = {e.get("h") for e in escenas if e.get("h")}
    if not {"neo", "felipe", "sindy"} <= hablan:
        m.append("Neo da el dato y Felipe y Sindy reaccionan: faltan réplicas de " + ", ".join(sorted({"neo", "felipe", "sindy"} - hablan)))
    for e in escenas:
        if e.get("h") and e["h"] not in SABIAS_PERSONAJES:
            m.append(f"personaje inválido: {e['h']!r}")
        if e.get("e") not in ("gancho", "gag", "remate", "cierre"):
            m.append(f"estilo de escena inválido: {e.get('e')!r}")
    neo = [e for e in escenas if e.get("h") == "neo" and e.get("e") in ("gag", "remate")]
    if not any(PATRON_DATO_NEO.search(str(e.get("t", ""))) for e in neo):
        m.append("Neo da el dato con «Dato: …» (año, lugar, cifra) en una de sus réplicas")
    felipe = " ".join(norm(e.get("t", "")) for e in escenas if e.get("h") == "felipe")
    if SABIAS_COLETILLA_FELIPE not in felipe:
        m.append("Felipe no dice su coletilla «Lo vi en Tok Tok»")
    # cero invención: toda cifra que dice Neo sale del hecho verificado
    permitidas = cifras_permitidas(hecho)
    for i, e in enumerate(escenas, 1):
        if e.get("h") == "neo" and e.get("e") in ("gag", "remate"):
            ajenas = sorted(cifras_en(e.get("t", "")) - permitidas)
            if ajenas:
                m.append(f"escena {i}: Neo dice cifras que no están en el hecho verificado «{hecho.get('id')}»: {', '.join(ajenas)} (cero invención)")
    voz = sum(palabras(e.get("t")) for e in escenas)
    if not (SABIAS_MIN_VOZ <= voz <= SABIAS_MAX_VOZ):
        m.append(f"{voz} palabras de voz en el cuerpo (deben ser entre {SABIAS_MIN_VOZ} y {SABIAS_MAX_VOZ} para durar menos de 45 s)")
    if any(palabras(e.get("t")) > 20 for e in escenas):
        m.append("alguna réplica pasa de 20 palabras: reacciones cortas, el dato en una frase")
    tf = ep.get("titulo_fijo")
    if not isinstance(tf, str) or not tf.strip() or palabras(tf) > 10:
        m.append("falta titulo_fijo o pasa de 10 palabras")
    elif norm(tf) in usadas_titulos:
        m.append("titulo_fijo repetido: ya hay una pieza con ese título")
    mo = palabras(ep.get("moraleja"))
    if not 6 <= mo <= 9:
        m.append(f"moraleja con {mo} palabras (debe ser 6-9; refrán de bar, sin decir «moraleja»)")
    if re.search(r"\bmoralej", " ".join(str(e.get("t", "")) for e in escenas) + " " + str(ep.get("moraleja") or ""), re.I):
        m.append("aparece la palabra «moraleja»")
    pf = final_de(ep)
    m.extend(validar_final(pf))
    if pf and voz + palabras(pf["texto"]) + palabras(pf["respuesta_neo"]) > SABIAS_MAX_TOTAL:
        m.append(f"{voz + palabras(pf['texto']) + palabras(pf['respuesta_neo'])} palabras de voz con la pregunta final (máx {SABIAS_MAX_TOTAL}): recorta")
    risas = [e for e in escenas if e.get("risa") in (True, "true", "True", 1)]
    if not 1 <= len(risas) <= 3:
        m.append(f"{len(risas)} golpes con risa:true (deben ser entre 1 y 3)")
    tit = str(ep.get("titular_post") or "")
    if not PATRON_GANCHO_SABIAS.search(tit) or not tit.strip().endswith("?") or palabras(tit) > 22:
        m.append('falta "titular_post": «¿Sabías que …?» entero, ≤ 22 palabras (primera línea del post)')
    if not 1 <= palabras(ep.get("resumen")) <= 40:
        m.append('falta "resumen": una frase con el dato y el cierre de bar')
    if ep.get("hecho_id") != hecho.get("id"):
        m.append(f"hecho_id {ep.get('hecho_id')!r} no coincide con el hecho verificado {hecho.get('id')!r}")
    problemas_padre = validar_padre(escenas)
    m.extend(problemas_padre)
    m.extend(validar_cabra(escenas))
    return m


def aplicar_formato_sabias_que(ep, hecho):
    """Campos que pone el CÓDIGO (no el modelo) en un guion «¿Sabías que?» ya validado: formato, casa a 0,7 s tras la frase, y las fuentes copiadas del banco
    (el modelo nunca escribe ni cambia las fuentes)."""
    ep["formato"] = FORMATO_SABIAS_QUE
    ep["casa_pos"], ep["casa_dur"] = SABIAS_CASA_POS, SABIAS_CASA_DUR
    ep["_fuentes"] = [str(f).strip() for f in hecho.get("fuentes") or [] if str(f).strip()]
    ep["hecho_id"] = hecho.get("id")
    ep["hecho_dato"] = str(hecho.get("dato") or "").strip()
    return ep


# ---------------------------------------------------------------- A/B de retención (25/12/2026, equipo/ab_retencion_2026-12-25.md)
AB_PAUSA_CONFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "equipo", "control", "ab_pausa.json")


def ab_pausa_config(ruta=None):
    """Interruptor de la prueba. Sin fichero o ilegible = apagada."""
    try:
        with open(ruta or AB_PAUSA_CONFIG, encoding="utf-8") as f:
            c = json.load(f)
        return c if isinstance(c, dict) else {}
    except (OSError, ValueError):
        return {}


def ab_pausa(slug, capitulo, config=None):
    """Variante del hueco tras la primera frase: capítulo par «B», impar «A». None = fuera de la prueba (apagada, no es del Jambo o sin número)."""
    c = ab_pausa_config() if config is None else config
    if c.get("activo") is not True or "_jambo_" not in str(slug) or not isinstance(capitulo, int) or isinstance(capitulo, bool):
        return None
    return "B" if capitulo % 2 == 0 else "A"

