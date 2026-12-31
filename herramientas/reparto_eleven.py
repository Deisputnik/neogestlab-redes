#!/usr/bin/env python3
"""REPARTO DE ELEVENLABS COMO VOZ PRINCIPAL DE LOS EPISODIOS (orden del dueño 04/12/2026, noche: «pasamos todo a Eleven de momento durante un mes»).

Lógica pura (sin red): la comparten `voces_para_cola.py` (decide el reparto de cada capítulo), `preparar_listos.py`, `gen_episodios.py` (construye la voz de
cada escena), `episodios_pendientes.py` y la capacidad de voz (`voz_capacidad.py`, `reprogramar.py`). El gasto, la caché por hash y el freno de saldo NO están
aquí: los hace `render/estudio/scripts/eleven_neo.mjs` + `render/eleven_gasto.mjs` (los mismos que ya usa Neo, tipo de gasto «episodios»).

Reglas (diseño de equipo/control/audicion_eleven.md):
- Un capítulo va ENTERO con un solo reparto, `_reparto_voz` en post.json: «eleven» o «gemini». Neo es siempre Johnny, en los dos.
- Interruptor: equipo/voz_gemini.json -> eleven_principal.activo (y `hasta`). Apagado, nada cambia respecto a Gemini.
- Un capítulo con réplicas de Gemini ya aprobadas y guardadas (parcial o caché completa) se termina con Gemini: no se mezcla.
- Un capítulo nuevo va con ElevenLabs si hay interruptor, todos sus personajes tienen voz elegida y el saldo real del ciclo cubre el capítulo entero
  (todo o nada: eleven_neo.mjs no paga nada si no cabe el capítulo). Si no, Gemini. Una vez fijado, la decisión no cambia en los reintentos
  (salvo que ElevenLabs diga «sin saldo» al pre-generar: entonces pasa a Gemini entero, porque no se ha pagado ninguna réplica).
- Ritmo y emoción: ElevenLabs no recibe `emo` como estilo hablado; se traduce a `stability`, `style` y `speed` (tabla POR_EMO, valores prudentes).
"""
import datetime as dt
import json
import os
import re
import sys

HERR = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(HERR)
sys.path.insert(0, HERR)
CONFIG = os.environ.get("REPARTO_ELEVEN_CONFIG") or os.path.join(RAIZ, "equipo", "voz_gemini.json")
CICLO = os.environ.get("ELEVEN_CICLO_FILE") or os.path.join(RAIZ, "equipo", "control", "eleven_ciclo.json")
GASTO = os.environ.get("ELEVEN_GASTO_FILE") or os.path.join(RAIZ, "equipo", "control", "eleven_gasto.json")
UTC = dt.timezone.utc
PERSONAJES = ("rosa", "felipe", "sindy", "jambo", "conchaqueton")
SOLO_ELEVEN = ("padre", "inspector")   # 19/12/2026: + vecino inspector (Toribio)
#   # 10/12/2026: el padre de Rosa (Gaspar) no tiene voz de Gemini ni de edge-tts: un capítulo con él se hace entero con ElevenLabs o espera saldo, nunca con el respaldo de Gemini
NEO_ID = "HMCmDsbKeaSZp5LMOYKR"   # Johnny: solo Neo
MODELO = "eleven_multilingual_v2"
MODELO_GRITO = "eleven_v4"   # 19/12/2026: acepta etiquetas de interpretación ([shouting], [angry]); probado con la voz del padre (Gaspar)
TACOS_GRITO = re.compile(r"(?i)\b(joder|jodid\w*|hostia\w*|coño|cojon\w*|cabr[oó]n\w*|mierda|gilipoll\w*|put[oa]\w*|me cago)\b")


# 19/12/2026 (orden del dueño: «más bestia cuando se pelean; Rosa tiene que gritar con una voz muy aguda»)
GRITO_POR_PERSONAJE = {"rosa": "[shrieking, very high-pitched, furious]", "sindy": "[shrieking, high-pitched]", "conchaqueton": "[screeching]"}


def etiqueta_grito(escena):
    """[shouting] si la escena es una discusión a gritos (emo grita, o una exclamación con taco); [angry] si es enfado. Neo nunca grita."""
    if escena.get("h") == "neo":
        return None
    emo, t = escena.get("emo"), str(escena.get("v") or escena.get("t") or "")
    if emo == "grita" or (("¡" in t or t.rstrip().endswith("!")) and TACOS_GRITO.search(t)):
        return GRITO_POR_PERSONAJE.get(escena.get("h"), "[shouting angrily]")
    if emo == "enfado":
        return "[angry, raising voice]"
    return None
CARACTERES_CAPITULO = 700   # estimación de equipo/control/audicion_eleven.md (el 569 con reparto completo: 697)
DIA_RENOVACION = 14

# Ajustes de voz por emoción del guion (campo `emo` de cada escena). Base = los de Neo en el repo (stability 0,4, style 0,35, speed 1,0).
# Criterio (documentado, prudente: nada de extremos, que con eleven_multilingual_v2 deforman la dicción):
#   stability baja (0,30-0,35) = más variación y emoción en gritos/enfado/miedo; alta (0,55-0,60) = voz plana y contenida en seco/cansado/susurro/ironía.
#   style sube (0,45-0,55) en las emociones fuertes y baja (0,15-0,25) en las contenidas. speed (rango admitido por la API 0,7-1,2): 1,05-1,08 en
#   gritos y miedo, 0,90-0,95 en cansado/susurro/ironía/llanto; el resto 1,0.
POR_EMO = {
    "normal":   {"stability": 0.45, "style": 0.30, "speed": 1.00},
    "grita":    {"stability": 0.30, "style": 0.55, "speed": 1.08},
    "enfado":   {"stability": 0.30, "style": 0.50, "speed": 1.06},
    "sorpresa": {"stability": 0.33, "style": 0.45, "speed": 1.05},
    "ironia":   {"stability": 0.50, "style": 0.30, "speed": 0.95},
    "chulea":   {"stability": 0.42, "style": 0.40, "speed": 1.00},
    "cansado":  {"stability": 0.55, "style": 0.25, "speed": 0.90},
    "susurra":  {"stability": 0.55, "style": 0.20, "speed": 0.92},
    "miedo":    {"stability": 0.30, "style": 0.45, "speed": 1.08},
    "llora":    {"stability": 0.30, "style": 0.50, "speed": 0.95},
    "rie":      {"stability": 0.30, "style": 0.45, "speed": 1.03},
    "seco":     {"stability": 0.60, "style": 0.15, "speed": 0.97},
    "pregunta": {"stability": 0.42, "style": 0.35, "speed": 1.00},
}
# 10/12/2026 (orden del dueño): el Pintas es un ESTAFADOR TOTAL PERO CON GRACIA (labia, aplomo, sonrisa; ya no «colocado y cansino»). Más expresivo
# (stability baja, style alto) y más fluido: el arrastre desaparece, la calle se queda en el acento y la jerga. Solo cambia el Pintas.
AJUSTES_JAMBO = {
    # 19/12/2026 (dueño: «a veces no se entiende»): stability sube y style baja = dicción estable y clara, sin perder el morro (antes 0,28-0,40 / 0,50-0,65, que arrastraba y comía sílabas).
    "normal":   {"stability": 0.52, "style": 0.35, "speed": 1.00},
    "chulea":   {"stability": 0.48, "style": 0.40, "speed": 1.00},   # el vendedor seguro de sí mismo (su estado natural)
    "ironia":   {"stability": 0.54, "style": 0.35, "speed": 0.98},
    "susurra":  {"stability": 0.56, "style": 0.30, "speed": 0.96},   # el trato «entre tú y yo»
    "cansado":  {"stability": 0.56, "style": 0.30, "speed": 0.96},   # ya no hay Pintas cansino: se trata como susurra
    "grita":    {"stability": 0.42, "style": 0.45, "speed": 1.00},   # «¡Qué pasa, loco!»
    "enfado":   {"stability": 0.42, "style": 0.45, "speed": 1.00},
    "sorpresa": {"stability": 0.44, "style": 0.42, "speed": 1.00},
    "pregunta": {"stability": 0.52, "style": 0.35, "speed": 1.00},
}
# Concha, algo más pausada. El Pintas (10/12/2026, voz nueva elegida por el dueño): más lento y arrastrado (velocidad x0,86, tope 0,94); el alargue de vocales sigue solo en el TTS.
FACTOR_VELOCIDAD = {"jambo": 1.05, "conchaqueton": 1.12}   # 19/12/2026: Concha 0,95 → 1,12 (orden del dueño: «habla demasiado despacio»)   # 14/12/2026 (orden del dueño: «la voz de el Jambo es demasiado lenta»): 0,86 → 1,05 (normal 1,05; grita 1,10)
TOPE_VELOCIDAD = {"jambo": 1.08}   # 19/12/2026: 1,12 → 1,08 (más claro)   # antes 0,94 (10/12). Revertir: FACTOR 0.86 y TOPE 0.94
MARCA_PRONUNCIADA = ((re.compile(r"\bNeogest\b", re.I), "Neojést"),)   # 10/12/2026: la voz leía «Neo Guest Lab» (g de «guest»); en español es «Neojést» (j de «gesto»)


def pronunciar_marca(texto):
    """Solo para el TTS (nunca para subtítulos ni para el guion): «Neogest Lab» → «Neojést Lab». Los nombres de pila no cambian."""
    for rx, nuevo in MARCA_PRONUNCIADA:
        texto = rx.sub(nuevo, texto)
    return texto
VELOCIDAD_API = (0.7, 1.2)


def leer_json(ruta, por_defecto=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return por_defecto


def config(ruta=None):
    """Bloque eleven_principal de voz_gemini.json ({} si falta)."""
    d = leer_json(ruta or os.environ.get("REPARTO_ELEVEN_CONFIG") or CONFIG, {}) or {}
    c = d.get("eleven_principal") if isinstance(d, dict) else None
    return c if isinstance(c, dict) else {}


def _fecha_hasta(c):
    try:
        return dt.datetime.fromisoformat(str(c.get("hasta")) + "T23:59:59+01:00")
    except Exception:
        return None


def activo(c=None, ahora=None, forzar=None):
    """¿Reparto de ElevenLabs en vigor? interruptor `activo` y fecha `hasta` (revisable). `forzar` (o ELEVEN_PRINCIPAL_FORZAR=1) lo da por activo,
    solo para la prueba real de un capítulo (workflow con `pieza`); no cambia el fichero."""
    c = config() if c is None else c
    if forzar is None:
        forzar = os.environ.get("ELEVEN_PRINCIPAL_FORZAR") == "1"
    if not c.get("voces"):
        return False
    if forzar:
        return True
    if c.get("activo") is not True:
        return False
    hasta = _fecha_hasta(c)
    return hasta is None or (ahora or dt.datetime.now(UTC)) <= hasta


def voz_nueva_en_uso(quien, c=None):
    """id de la voz nueva de `quien` si la cuenta elegida la ve (elegir_eleven.py exporta ELEVEN_VOZ_NUEVA); si no, None y sigue la anterior."""
    v = ((config() if c is None else c).get("voces") or {}).get(quien)
    n = v.get("nueva") if isinstance(v, dict) else None
    return n if n and os.environ.get("ELEVEN_VOZ_NUEVA") == n else None


def ajustes_voz(quien, emo, nueva=False):
    """{stability, style, speed} de una réplica según la emoción del guion y el personaje (valores de POR_EMO, velocidad dentro del rango de la API)."""
    if nueva:   # voz normal (orden del dueño 30/12/2026): ajustes neutros, sin la velocidad ni la estabilidad pensadas para la voz de calle
        return dict(POR_EMO.get(str(emo or "normal").lower(), POR_EMO["normal"]))
    tabla = AJUSTES_JAMBO if quien == "jambo" else POR_EMO
    a = dict(tabla.get(str(emo or "normal").lower(), tabla["normal"]))
    v = a["speed"] * FACTOR_VELOCIDAD.get(quien, 1.0)
    v = min(v, TOPE_VELOCIDAD.get(quien, VELOCIDAD_API[1]))
    a["speed"] = round(min(max(v, VELOCIDAD_API[0]), VELOCIDAD_API[1]), 2)
    return a


def claras_de(ep):
    import voces_gemini as VG   # mismas palabras «claras» (nombres, moraleja) que protegen del ceceo y el alargue en la ruta de Gemini
    return VG.claras_de(ep)


def texto_tts(quien, escena, claras, nueva=False):
    """Texto que va al TTS: el del guion (`voz_tts` si lo trae) con las mismas protecciones que la ruta de Gemini. El Pintas: ceceo y alargue SOLO aquí
    (el texto del guion, los subtítulos y el control de audio no cambian). El tope de 10 palabras por réplica del Pintas es regla del guion (pre_entrega.py)."""
    import voces_gemini as VG
    texto = str(escena.get("voz_tts") or escena["v"]).replace("*", "")
    calle = quien == "jambo" and not nueva   # la voz nueva es normal: sin ceceo, sin alargue y sin pausa en la coletilla
    if calle:
        texto = VG.alargar(VG.ceceo(texto, claras), claras)
    t = pronunciar_marca(" ".join(VG.despejar(f, claras) for f in VG.frases(texto)) or texto)
    return pausa_coletilla(t) if calle else t


PAUSA_COLETILLA = '<break time="0.4s" />'   # orden del dueño 10/12/2026: pequeño silencio antes de «por mis hijos»; 14/12/2026: 0,6 → 0,4 s (voz demasiado lenta)


def pausa_coletilla(texto):
    """«Dame algo, por mis hijos»: silencio de 0,6 s antes de «por mis hijos» (SSML <break>, solo en el TTS del Pintas; subtítulos y guion no cambian)."""
    # 10/12/2026: se aplica DESPUÉS del ceceo/alargue del Pintas, que escribe «por miz hijooz»; con «mis hijos» literal la pausa no se aplicaba nunca (comprobado en los pilotos v3)
    return re.sub(r"(?i)(dame\s+alg[oó]+)\s*[,.…]*\s*(por\s+mi[sz]+\s+hij[oó]+[sz]*)", lambda m: f"{m.group(1)}, {PAUSA_COLETILLA} {m.group(2)}", texto)


def voz_de(quien, c=None):
    c = config() if c is None else c
    if voz_nueva_en_uso(quien, c):
        return voz_nueva_en_uso(quien, c)
    v = (c.get("voces") or {}).get(quien)
    return v.get("id") if isinstance(v, dict) else v


# 31/12/2026 (orden del dueño tras oír la muestra del 687: «dale más expresión a la voz del Nene, está muy muerta; cuando está con Rosa, cambia»).
# La voz nueva del Nene actúa: cada emoción cambia la interpretación (etiquetas), la estabilidad, el estilo, el ritmo y la puntuación, con DOS REGISTROS:
# «calle» (el Nene de siempre) y «rosa» (Rosa en escena: más suave, algo nervioso, queriendo quedar bien). Tres opciones para que el dueño elija de oído
# (herramientas/audicion_nene.py); NENE_OPCION es la que usa la cadena.
NENE_OPCION = 2
# estabilidad, estilo y velocidad base por registro; `delta` por emoción (estabilidad, estilo, velocidad)
NENE_BASES = {
    1: {"modelo": "eleven_multilingual_v2", "etiquetas": False, "calle": (0.30, 0.55, 1.08), "rosa": (0.42, 0.40, 0.96)},
    2: {"modelo": "eleven_v4", "etiquetas": True, "calle": (0.35, 0.50, 1.05), "rosa": (0.45, 0.35, 0.97)},
    3: {"modelo": "eleven_v4", "etiquetas": True, "calle": (0.18, 0.70, 1.10), "rosa": (0.28, 0.50, 0.95)},
}
NENE_DELTA = {"grita": (-0.10, 0.20, 0.06), "enfado": (-0.08, 0.15, 0.05), "sorpresa": (-0.07, 0.12, 0.04), "chulea": (-0.03, 0.08, 0.0),
              "ironia": (0.08, 0.0, -0.06), "susurra": (0.08, -0.10, -0.08), "seco": (0.15, -0.20, 0.0), "dolido": (-0.02, 0.10, -0.07),
              "cansado": (0.10, -0.05, -0.09), "miedo": (-0.08, 0.10, 0.04), "llora": (-0.08, 0.15, -0.08), "rie": (-0.08, 0.15, 0.03), "pregunta": (-0.02, 0.05, 0.0)}
NENE_CALLE = {"normal": "cheeky street talk, lively", "chulea": "cocky, swaggering, smirking", "grita": "shouting, agitated", "enfado": "angry, indignant",
              "sorpresa": "startled, voice rising", "ironia": "sarcastic, mocking", "susurra": "whispering like selling something dodgy", "seco": "deadpan, quick",
              "dolido": "hurt, whining", "cansado": "weary, sighing", "miedo": "scared, stammering", "llora": "tearful", "rie": "laughing", "pregunta": "sly, curious"}
NENE_ROSA = {"normal": "softly, a bit nervous, trying to impress", "chulea": "softly, showing off but nervous", "grita": "shouting, then flustered",
             "enfado": "upset but holding back", "sorpresa": "flustered, startled", "ironia": "gentle irony, shy smile", "susurra": "whispering tenderly, shy",
             "seco": "quietly, caught out, embarrassed", "dolido": "wounded, soft voice", "cansado": "soft, sighing", "miedo": "nervous, stammering",
             "llora": "voice breaking", "rie": "nervous laugh", "pregunta": "softly, hopeful"}


def con_rosa(ep, i):
    """True si en la réplica `i` Rosa está delante: habla en el capítulo (o sale en el reparto de la escena) y esa escena no la deja fuera con `cast`."""
    escenas = (ep or {}).get("escenas") or []
    e = escenas[i] if 0 <= i < len(escenas) else {}
    cast = e.get("cast")
    if cast:
        return "rosa" in cast
    return any(x.get("h") == "rosa" or "rosa" in (x.get("cast") or []) for x in escenas)


def _actuar(texto, emo, registro):
    """Puntuación que se oye (nunca cambia palabras: subtítulos y control de audio comparan palabra a palabra)."""
    t = re.sub(r"\s*<break[^>]*/>\s*", " ", texto).strip()
    if emo in ("grita", "enfado", "sorpresa") and t.endswith(".") and not t.endswith(("..", "...")):
        t = "¡" + t[:-1].lstrip("¡") + "!"
    if registro == "rosa" or emo in ("susurra", "dolido", "cansado"):
        t = re.sub(r"(?<![.…])\.\s+(?=\S)", "… ", t)   # duda: pausa larga entre frases
    return t


def voz_nene(escena, texto, rosa=False, opcion=None):
    """{text, model, stability, style, speed} de una réplica del Nene con la voz nueva."""
    o = NENE_BASES[opcion or NENE_OPCION]
    registro = "rosa" if rosa else "calle"
    emo = str(escena.get("emo") or "normal").lower()
    emo = emo if emo in NENE_CALLE else "normal"
    st, es, ve = o[registro]
    d = NENE_DELTA.get(emo, (0.0, 0.0, 0.0))
    lim = lambda v, a, b: round(min(max(v, a), b), 2)
    t = _actuar(texto, emo, registro)
    if o["etiquetas"]:
        t = f"[{(NENE_ROSA if rosa else NENE_CALLE)[emo]}] {t}"
    return {"text": t, "model": o["modelo"], "stability": lim(st + d[0], 0.1, 0.8), "style": lim(es + d[1], 0.0, 0.9), "speed": lim(ve + d[2], 0.85, 1.18)}


def voice_spec(quien, escena, c, claras, rosa=False):
    """Bloque `voice` de una escena del spec para `quien` (ElevenLabs, igual que el de Neo: render/estudio/scripts/eleven_neo.mjs lo genera con caché por hash).
    `display` = texto del guion para los subtítulos (el TTS del Pintas lleva ceceo)."""
    nueva = bool(voz_nueva_en_uso(quien, c))
    a = ajustes_voz(quien, escena.get("emo"), nueva)
    texto, modelo = texto_tts(quien, escena, claras, nueva), MODELO
    etiqueta = etiqueta_grito(escena)
    if nueva and quien == "jambo":   # la voz nueva del Nene actúa y tiene dos registros (con Rosa / calle)
        v = voz_nene(escena, texto, rosa)
        texto, modelo, a, etiqueta = v["text"], v["model"], v, None
    if etiqueta:   # 19/12/2026 (orden del dueño: «cuando discuten tienen que alzar la voz, gritar»): con multilingual_v2 los ajustes no llegan a gritar
        texto, modelo = f"{etiqueta} " + re.sub(r"\s*<break[^>]*/>\s*", " ", texto).strip(), MODELO_GRITO
        a = {**a, "stability": min(a["stability"], 0.25), "style": max(a["style"], 0.7)}   # más suelto = grito más bestia
    return {"text": texto, "display": str(escena["v"]).replace("*", ""), "provider": "elevenlabs", "voiceId": voz_de(quien, c),
            "model": modelo, "stability": a["stability"], "style": a["style"], "speed": a["speed"], "speaker": quien, "offset": 0.05, "tail": 0.12}


def lineas(ep):
    import invitados as INV   # un invitado cuenta como su relevo (cobertura y coste por lo alto); su propia voz no es de ElevenLabs
    return [e for e in (INV.efectivo(ep).get("escenas") or []) if e.get("h") and e.get("v")]


def cubiertos(ep, c=None):
    """True si todos los que hablan (menos Neo, Johnny) tienen voz de ElevenLabs elegida."""
    c = config() if c is None else c
    return all(e["h"] == "neo" or voz_de(e["h"], c) for e in lineas(ep))


def solo_eleven(ep):
    """True si en el capítulo habla alguien que solo tiene voz de ElevenLabs (el padre de Rosa): no puede volver a Gemini."""
    return any(e.get("h") in SOLO_ELEVEN for e in lineas(ep or {}))


def coste_capitulo(ep, c=None):
    """Caracteres que cuesta el capítulo entero (todas las réplicas, Neo incluido) con el texto real del TTS. La versión corta repite frases: va a caché."""
    c = config() if c is None else c
    cl = claras_de(ep)
    return sum(len(texto_tts(e["h"], e, cl)) for e in lineas(ep))


def espera_gemini(post):
    """True si la pieza espera cuota/voz de Gemini (marca `_espera_voz` que empieza por «gemini»)."""
    return str(post.get("_espera_voz") or "").startswith("gemini")


def decidir(post, ep, activa, *, voces_gemini=False, replicas_gemini=0, puede=None, c=None):
    """(reparto, motivo, fijar). `voces_gemini`: voces completas de Gemini ya hechas (caché o carpeta); `replicas_gemini`: réplicas aprobadas y guardadas;
    `puede(coste)`: ¿cabe el capítulo en el saldo real? `fijar`=True: se guarda en post.json y no cambia."""
    fijado = post.get("_reparto_voz")
    if solo_eleven(ep) and activa and cubiertos(ep, c if c is not None else config()):
        # 10/12/2026: sin respaldo de Gemini para el padre de Rosa. Se fija «eleven»; si no hay saldo, preparar_listos.py lo deja esperando (no baja a Gemini).
        return "eleven", "el padre de Rosa solo tiene voz de ElevenLabs (Gaspar): capítulo entero con ElevenLabs", True
    # 04/12/2026 (noche, orden del dueño: «elimina el cuello de botella», los créditos del ciclo se gastan enteros antes del 14/12): un capítulo que ESPERA
    # cuota de Gemini sin tener las voces de Gemini completas se rehace entero con ElevenLabs en cuanto el saldo cubre el capítulo entero. Las réplicas
    # parciales de Gemini se descartan (son gratis; los créditos del ciclo caducan). Nunca se mezclan dos repartos dentro de un capítulo.
    reconvertir = bool(activa and not voces_gemini and espera_gemini(post))
    if fijado == "eleven" and not activa:
        fijado = None   # interruptor apagado o fecha pasada y aún sin vídeo: se vuelve a decidir (Gemini)
    if fijado == "gemini" and reconvertir:
        fijado = None   # estaba en Gemini pero espera cuota: se reevalúa con el saldo de ElevenLabs
    if fijado in ("eleven", "gemini"):
        return fijado, post.get("_reparto_voz_motivo") or "ya decidido", False
    if voces_gemini:
        return "gemini", "voces de Gemini ya completas para este guion", True
    if replicas_gemini > 0 and not reconvertir:
        return "gemini", f"{replicas_gemini} réplicas de Gemini ya aprobadas y guardadas: se termina el capítulo con Gemini (nunca mezclado)", True
    if not activa:
        return "gemini", "reparto de ElevenLabs no activo", False
    c = config() if c is None else c
    if not cubiertos(ep, c):
        return "gemini", "algún personaje del capítulo no tiene voz de ElevenLabs", False
    coste = coste_capitulo(ep, c)
    if puede is not None and not puede(coste):
        return "gemini", f"ElevenLabs sin saldo para el capítulo entero (≈ {coste} caracteres): respaldo Gemini", False
    if reconvertir:
        return "eleven", f"esperaba cuota de Gemini: pasa ENTERO a ElevenLabs para gastar el ciclo (≈ {coste} caracteres)", True
    return "eleven", f"reparto de ElevenLabs (capítulo entero, ≈ {coste} caracteres)", True


# ---------------------------------------------------------------------------------------------------- saldo estimado (sin red; solo para planificar)
def inicio_ciclo(ahora, dia=DIA_RENOVACION):
    a, m = ahora.year, ahora.month
    if ahora.day < dia:
        m -= 1
        if m < 1:
            m, a = 12, a - 1
    return f"{a:04d}-{m:02d}-{dia:02d}"


def estado_ciclo(ahora=None, ciclo=None, gasto=None):
    """{ciclo, total, usados, restante, dias, fuente}: el mismo respaldo que render/eleven_gasto.mjs (partida + gasto del repo) y, en un ciclo nuevo sin
    partida, la suposición de que empieza en 0. SOLO planificación: el gasto real lo frena la API de ElevenLabs."""
    ahora = ahora or dt.datetime.now(UTC)
    cic = ciclo if ciclo is not None else (leer_json(CICLO, {}) or {})
    dia = int(cic.get("dia_renovacion") or DIA_RENOVACION)
    ini = inicio_ciclo(ahora, dia)
    e = (cic.get("ciclos") or {}).get(ini) or {}
    total = int(e.get("total_plan") or cic.get("total_plan") or 39756)
    g = gasto if gasto is not None else (leer_json(GASTO, {}) or {})
    gastado_repo = sum(int(g.get(k) or 0) for k in ("episodios", "promos", "respaldo", "audicion")) if g.get("ciclo") == ini else 0
    p = e.get("partida")
    if p and p.get("ciclo") == ini:
        usados, fuente = int(p.get("gastado_en_cuenta") or 0) + gastado_repo, "partida+repo"
    else:
        usados, fuente = gastado_repo, "repo (ciclo nuevo, se supone que empieza en 0)"
    y, m, d = (int(x) for x in ini.split("-"))
    fin = dt.datetime(y + (m // 12), (m % 12) + 1, d, tzinfo=UTC)
    dias = max(0.0, (fin - ahora).total_seconds() / 86400)
    return {"ciclo": ini, "total": total, "usados": usados, "restante": max(0, total - usados), "dias": round(dias, 2), "fuente": fuente}


def capitulos_posibles(estado, caracteres=CARACTERES_CAPITULO):
    return int(estado["restante"] // max(1, caracteres))


def previsto(piezas, ahora=None, activa=None, c=None, estado=None):
    """{pid: «eleven»|«gemini»} previsto para los episodios en cola (para la capacidad de voz y la programación; la decisión real la toma voces_para_cola.py
    con el saldo de la API). Los fijados se respetan; los sin decidir, por hora de salida, van con ElevenLabs mientras el saldo estimado cubra el capítulo.
    `piezas` = [{pid, post, eps}] ya filtradas por «episodio sin vídeo»."""
    ahora = ahora or dt.datetime.now(UTC)
    c = config() if c is None else c
    activa = activo(c, ahora) if activa is None else activa
    estado = estado or estado_ciclo(ahora)
    libre = estado["restante"]
    out = {}
    def clave(p):
        return (str(p["post"].get("cuando") or "9"), p["pid"])
    for p in sorted(piezas, key=clave):
        post, eps = p["post"], p.get("eps")
        ep = (eps[0] if isinstance(eps, list) and eps else eps) if eps else None
        fij = post.get("_reparto_voz")
        reconv = bool(activa and espera_gemini(post))   # espera cuota de Gemini: pasa entero a ElevenLabs si el saldo alcanza
        if fij == "eleven" and activa:
            out[p["pid"]] = "eleven"; continue
        if (fij == "gemini" and not reconv) or not activa or not isinstance(ep, dict):
            out[p["pid"]] = "gemini"; continue
        m = re.search(r"\((\d+) ya (?:aprobadas|guardadas)", str(post.get("_espera_voz") or ""))
        if (m and int(m.group(1)) > 0 and not reconv) or not cubiertos(ep, c):
            out[p["pid"]] = "gemini"; continue
        coste = coste_capitulo(ep, c)
        if libre >= coste:
            libre -= coste; out[p["pid"]] = "eleven"
        else:
            out[p["pid"]] = "gemini"
    return out


def resumen(ahora=None, c=None, estado=None, caracteres=CARACTERES_CAPITULO):
    """Para ESTADO.md y el panel: interruptor, saldo estimado y capítulos que caben por día hasta la renovación."""
    ahora = ahora or dt.datetime.now(UTC)
    c = config() if c is None else c
    e = estado or estado_ciclo(ahora)
    dias = max(e["dias"], 1.0)
    return {"activo": activo(c, ahora), "hasta": c.get("hasta"), "restante_estimado": e["restante"], "total": e["total"], "dias": e["dias"],
            "capitulos_posibles": capitulos_posibles(e, caracteres), "capitulos_por_dia": round(e["restante"] / dias / caracteres, 1), "fuente": e["fuente"]}


def lineas_md(r):
    return [f"- Reparto de ElevenLabs: {'ACTIVO' if r['activo'] else 'apagado'} (hasta {r.get('hasta') or '?'}) · saldo estimado {r['restante_estimado']} de {r['total']} créditos "
            f"({r['fuente']}; el real lo da la API) · {r['dias']} días al ciclo siguiente · caben ≈ {r['capitulos_posibles']} capítulos enteros "
            f"(≈ {r['capitulos_por_dia']} al día)"]


if __name__ == "__main__":
    print(json.dumps({"config_activo": activo(), **resumen()}, ensure_ascii=False, indent=1))
