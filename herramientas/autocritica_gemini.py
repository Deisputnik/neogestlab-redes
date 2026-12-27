#!/usr/bin/env python3
"""Autocritica de Guionista contra el criterio real de Calidad.

Orden del dueno (22/11/2026): "que calidad y creador, guionista se pongan
de acuerdo, usa recursos de gemini". Este script revisa cada borrador de
equipo/guiones_gemini/pendientes/ con el mismo criterio que usa Calidad
(equipo/estandar_calidad.md + equipo/lecciones_calidad.md + la biblia de
la serie) ANTES de que Creador lo escoja para renderizar, para no gastar
un render caro en algo que Calidad va a rechazar de todos modos.

Variable de entorno: GEMINI_API_KEY (la misma que ya usa guionista_gemini.py).
Uso: python3 herramientas/autocritica_gemini.py
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESTANDAR = os.path.join(RAIZ, "equipo", "estandar_calidad.md")
LECCIONES = os.path.join(RAIZ, "equipo", "lecciones_calidad.md")
BIBLIA = os.path.join(RAIZ, "equipo", "serie_jambo.md")
MANUAL_HUMOR = os.path.join(RAIZ, "equipo", "manual_humor.md")   # 04/12/2026 (v8): criterio de risa y enganche; va ENTERO en el prompt
TABLON = os.path.join(RAIZ, "equipo", "tablon.md")
PENDIENTES = os.path.join(RAIZ, "equipo", "guiones_gemini", "pendientes")
REVISAR = os.path.join(RAIZ, "equipo", "guiones_gemini", "revisar")

MODELOS = [
    "gemini-3.7-flash",
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-flash-latest",
    "gemini-3.1-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-3.5-flash",
    "gemini-2.5-flash",
]

MOTORES_DESCARTADOS = {"sketch"}

GANCHO_FORMULA = re.compile(
    r"\btu\s+\S+.{0,25}?\ben\s+\d+\s+(pasos|minutos|segundos|dias|clics?)\b",
    re.IGNORECASE,
)


def _leer(ruta, limite=None):
    if not os.path.isfile(ruta):
        return ""
    with open(ruta, encoding="utf-8") as f:
        texto = f.read()
    if limite and len(texto) > limite:
        texto = texto[:limite]
    return texto


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import version_guion as _vg   # criterio único v7/antiguo y comprobaciones V1-V7 (compartido con calidad_api.py)

V7_CORTE = _vg.V7_CORTE   # guiones generados antes de la biblia v7 quedan exentos de los requisitos v7
V7_CLAVES = _vg.V7_CLAVES
_DUROS = _vg.DUROS


def _es_v7(ep):
    return _vg.es_v7(ep)


# --- v8 (04/12/2026, orden del dueño: «no me parecen graciosos ni con enganche»): prueba de la risa (equipo/manual_humor.md §4) ANTES de gastar
# voz y render. El corte de fecha y es_v8 son los de calidad_api.py (mismo mecanismo `generado`/`_generado` que el corte v7).
import calidad_api as _ca
import hilo_guion as _hg   # 11/12/2026 (v9): gancho e hilo (comprobaciones mecánicas compartidas con el Guionista)
import guino_pais as _gp   # 11/12/2026 (v9): guiño de país determinista por capítulo y personas reales prohibidas

V8_CORTE = _ca.V8_CORTE
MIN_GOLPES_CON_MECANISMO = 4
_RELLENO = ("que lo resuelva el neo", "dame algo por mis hijos", "illo dame algo por mis hijos")
_FOLLETO = re.compile(
    r"^\s*[¡«\"]?\s*\w+(ar|er|ir)\b.{0,60}\b(evita|evitan|asegura|aseguran|garantiza|garantizan|previene|previenen|ayuda a|permite|protege)\b",
    re.IGNORECASE,
)


def _es_v8(ep):
    return _ca.es_v8(ep)


def _comprobaciones_risa(ep):
    """Parte de la prueba de la risa que se comprueba sin leer (sin API). Solo en guiones v8 (generados desde V8_CORTE): los anteriores se
    escribieron con la fórmula antigua (coletillas obligatorias) y los juzga el modelo con el criterio RISA del prompt."""
    if not _es_v8(ep):
        return []
    m = []
    for i, esc in enumerate(ep.get("escenas") or []):
        if _vg._norm(esc.get("t")) in _RELLENO:
            m.append("RISA: la réplica de la escena %d es solo una coletilla o solo «Que lo resuelva el Neo» (%r): tiene que ir pegada a un golpe"
                     % (i + 1, str(esc.get("t"))[:60]))
    ens = str(ep.get("moraleja") or "")
    if _FOLLETO.search(ens):
        m.append("RISA: la enseñanza suena a folleto (%r): escríbela como refrán de bar con mala leche, de 6 a 9 palabras" % ens[:80])
    cols = ep.get("coletillas")
    usadas = [v for v in cols.values() if str(v or "").strip()] if isinstance(cols, dict) else []
    if len(usadas) > 3:
        m.append("RISA: más de tres coletillas (%d): como mucho la del Pintas y dos más, y solo si son el chiste" % len(usadas))
    return m


def _comprobaciones_v7(ep):
    """Comprobaciones mecánicas de la biblia v7 (orden del dueño 30/11/2026). Solo si el guion es v7 (herramientas/version_guion.py)."""
    return _vg.comprobaciones_guion(ep)


def _comprobaciones_v9(ep):
    """Guiones v9 (11/12/2026), solo añade: gancho e hilo mecánicos (hilo_guion), guiño de país (guino_pais) y premisa en una frase. Las personas reales se
    comprueban en TODO borrador (aún sin voz ni render): solo endurece."""
    m = list(_gp.comprobar_personas_reales(ep)) if not _hg.es_v9(ep) else []
    if not _hg.es_v9(ep):
        return m
    pr = ep.get("premisa_una_frase")
    if not isinstance(pr, str) or not 8 <= _hg.palabras(pr) <= 35:
        m.append("HILO: falta premisa_una_frase (8-35 palabras): sin premisa no hay hilo que comprobar")
    return m + _hg.comprobar(ep) + _gp.comprobar(ep)


def _comprobaciones_mecanicas(ep):
    motivos = list(_comprobaciones_v7(ep)) + _comprobaciones_risa(ep) + _comprobaciones_v9(ep)
    motor = str(ep.get("motor", "")).lower()
    if motor in MOTORES_DESCARTADOS:
        motivos.append(
            "motor descartado por Calidad (sketch): no se debe renderizar asi"
        )
    for esc in ep.get("escenas") or []:
        t = str(esc.get("t", ""))
        if GANCHO_FORMULA.search(t):
            motivos.append(
                "frase con patron formulario tipo <<Tu X en N pasos>>, "
                "ya rechazado antes: %r" % t[:60]
            )
    return motivos


def _llamar_gemini(prompt, api_key):
    for modelo in MODELOS:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            + modelo
            + ":generateContent?key="
            + api_key
        )
        datos = json.dumps(
            {"contents": [{"parts": [{"text": prompt}]}]}
        ).encode("utf-8")
        peticion = urllib.request.Request(
            url,
            data=datos,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(peticion, timeout=60) as resp:
                cuerpo = json.loads(resp.read().decode("utf-8"))
            partes = cuerpo["candidates"][0]["content"]["parts"]
            return "".join(p.get("text", "") for p in partes)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                time.sleep(2)
                continue
            if e.code == 404:
                continue
        except Exception:
            time.sleep(1)
            continue
    return None


def _prompt_autocritica(ep):
    estandar = _leer(ESTANDAR, 12000)   # 19/12/2026: 9000 -> 12000 (directrices del 19/12 al principio); 04/12/2026: el bloque V8 «Risa y enganche» va el primero; 9000 para que siga cabiendo el formato vigente (v11)
    manual = _leer(MANUAL_HUMOR) or "(falta equipo/manual_humor.md: aplica el bloque V8 del estandar)"
    version = ("v8 (generado desde %s): escrito ya con el manual de humor" % V8_CORTE) if _es_v8(ep) else (
        "anterior al corte v8 (%s): escrito con la formula antigua; la prueba de la risa se le aplica igual porque aun no ha gastado voz ni render" % V8_CORTE)
    lecciones = _leer(LECCIONES, 6000)
    biblia = _leer(BIBLIA, 12000)   # 27/11/2026: la biblia v5.3 es corta y limpia; se lee hasta el patrón fijo (apartados 1-6)
    guion = json.dumps(ep, ensure_ascii=False, indent=2)
    return (
        "Eres el mismo Calidad que evalua los videos ya renderizados de "
        "esta serie, pero ahora revisas un GUION ANTES de renderizarlo, "
        "para evitar gastar un render caro en algo que luego rechazarias.\n\n"
        "ESTANDAR DE CALIDAD:\n" + estandar + "\n\n"
        "LECCIONES DE RECHAZOS ANTERIORES:\n" + lecciones + "\n\n" + _ca.LECCIONES_V8 + "\n\n"
        "BIBLIA DE LA SERIE:\n" + biblia + "\n\n"
        "MANUAL DE HUMOR v8 (orden del dueno 04/12/2026: 'no me parecen graciosos ni con enganche'; MANDA sobre el estandar, las lecciones y la "
        "biblia en COMO se escribe el chiste; las lineas rojas de la biblia no cambian):\n" + manual + "\n\n"
        "GUION A REVISAR (JSON):\n" + guion + "\n\n"
        "VERSION DEL GUION: " + version + ".\n\n"
        "CRITERIO RISA (orden del dueno 04/12/2026; es el PRIMERO y el que mas pesa; motivo con prefijo 'RISA:'): Calidad aprobo con un 94 un episodio sin "
        "un solo chiste porque cumplia una lista de casillas. Cumplir campos y coletillas NO es hacer gracia. Aplica la PRUEBA DE LA RISA del punto 4 del "
        "manual y la formula del punto 2. riesgo_rechazo=true si falla CUALQUIERA de estas: (R1) el gancho (primera escena) no plantea una pregunta "
        "abierta que solo se contesta al final (una queja suelta, un saludo o un anuncio de lo que pasa no valen; debe ser acusacion o misterio con "
        "dinero, culpa o plazo, en 4-7 palabras); (R2) menos de CUATRO golpes tienen un mecanismo reconocible de la lista del punto 2.3 del manual (logica "
        "absurda defendida en serio, desverguenza con nombre de estrategia, verdad que nadie queria oir, el que saca tajada, literalidad y cifra exacta, "
        "regla de tres, comparacion imposible, eufemismo traducido, recuperacion); una frase enfadada, un taco o una exclamacion no son un golpe; (R3) "
        "alguna replica es SOLO una coletilla o SOLO 'Que lo resuelva el Neo'; (R4) el remate de Neo informa o aconseja en vez de dejar a alguien en "
        "evidencia con un dato; (R5) la ensenanza suena a folleto ('Consultar/Guardar/Firmar X evita/asegura Y') y no a refran de bar con mala leche; (R6) "
        "leido en voz alta con cara seria no hay DOS sitios donde se escape una sonrisa. Para que no apruebes por inercia, devuelve en "
        "'golpes_con_mecanismo' SOLO las replicas literales que de verdad son un golpe, cada una con su mecanismo (lista vacia si no hay ninguna: no "
        "rellenes por cumplir; el codigo las cuenta), y en 'gancho_pregunta_abierta' true o false. Ejemplo de guion que DEBE rechazarse (se aprobo con 94): "
        "Felipe: 'Rosa, ha tocado el decimo de loteria!' / Rosa: 'Manda huevos! Yo mando, tu lo piensas. Ensename el papel!' / el Pintas: 'Illo, dame algo, "
        "por mis hijos.' / Neo: 'Procedo con calma. La captura bancaria demuestra que el Pintas no pago el decimo.' / ensenanza: 'Firmar las "
        "participaciones evita perder los premios compartidos.' (cero golpes con mecanismo, replica que es solo coletilla, remate que informa, ensenanza de "
        "folleto). arreglo_sugerido dice que juego comico unico usar y que golpes reescribir, al nivel de los ejemplos DESPUES del punto 5 del manual.\n\n"
        "CRITERIO NUEVO (orden del dueno 27/11/2026: 'no se entiende mucho el sentido de los guiones, tienen que mejorar; "
        "que adapte chistes modernos'): lee el guion UNA sola vez como un espectador que no conoce la serie. "
        "riesgo_rechazo=true tambien si (a) no puedes resumir en una frase quien quiere que, que lo impide y como acaba; "
        "(b) el remate no se entiende a la primera o no sale de lo visto; (c) hay mas de una idea o golpes sueltos que no "
        "son consecuencia del anterior; (d) el chiste es rancio o no se reconoce ningun chiste o situacion de humor actual. "
        "En ese caso el motivo empieza por 'NO SE ENTIENDE:' o 'CHISTE:' y arreglo_sugerido dice que simplificar.\n\n"
        "CRITERIOS DE LA ORDEN FINAL DEL 27/11/2026 (riesgo_rechazo=true si falla alguno, SALVO el (2), que desde el 04/12/2026 NO es bloqueante; el "
        "motivo empieza por 'REPARTO:', 'ESTANCIAS:' o 'MARCA:'): (1) Rosa, Felipe, Sindy, Jambo y Neo tienen replica y cada una solo la "
        "podria decir ese personaje; (2) NO BLOQUEANTE (04/12/2026: eran casillas que quitaban sitio al chiste): que alguna replica recuerde algo de un "
        "episodio anterior y que se diga el nombre y apellido de un personaje se VALORAN, pero NUNCA pongas riesgo_rechazo=true ni un motivo 'MEMORIA:' "
        "porque falten; (3) la accion pasa por "
        "2 o 3 estancias (campo set de escena) con grupos y conversaciones distintos, no todos juntos todo el rato; (4) la palabra "
        "'moraleja' no aparece en ninguna replica ni texto; (5) Neogest Lab, si se nombra, es una sola vez, de pasada y sin sonar a "
        "anuncio ni nombrar aplicaciones concretas; (6) el final deja una ensenanza que sale de lo que se ha visto; (7) APERTURA EN FRIO (biblia §6, 27/11): la primera escena es el gancho, "
        "con titulo_fijo de 10 palabras como mucho (la situacion con el colectivo, sin preguntas de producto), y el guion no pide plano de casa "
        "al abrir ni al cerrar ni bucle (motivo 'APERTURA:').\n\n"
        "CRITERIOS v7 (orden del dueno 30/11/2026; motivo con prefijo 'PRUEBA:'): PRUEBA DE LA EXPLICACION: para cada golpe, "
        "lee su por_que_hace_gracia y comprueba que es verdad y que de verdad hace gracia a un espectador que no conoce la serie "
        "(incongruencia, exageracion o giro claro); si la explicacion es vaga ('es gracioso', 'sorprende') o el golpe es solo una "
        "frase suelta, riesgo_rechazo=true. Tambien: que el caso_real se reconozca como situacion actual, que la pregunta existencial "
        "salga del tema del episodio y que Neo responda con la frase fija, y que el "
        "humor negro no nombre sustancias ni toque temas vetados. COLETILLAS (desde el 04/12/2026 ya no son una por personaje): no exijas que cada personaje diga la "
        "suya ni marques riesgo por 'falta la coletilla de X'; la UNICA obligatoria es la del Pintas ('Dame algo, por mis hijos', en su voz y detras de "
        "una peticion que sale del lio); ademas, como mucho dos mas, y solo si SON el chiste; una coletilla de relleno o mas de tres es motivo 'RISA:'. POLITICA (ajuste del 04/12/2026): lo vetado es la politica "
        "de partidos (siglas, partidos, cargos, personas reales, consignas); la satira social de actualidad (vivienda, crispacion, bulos, extremos como "
        "actitud) esta permitida si apunta a actitudes y negocios y el golpe vale para quien vota una cosa y para quien vota la contraria: no la marques "
        "como tema vetado.\n\n"
        "CRITERIO HILO · TEST DEL HILO (orden del dueno 11/12/2026: 'los guiones a veces pierden el sentido y el hilo'; motivo con prefijo 'HILO:'; se SUMA a todo lo "
        "anterior): (1) resume el guion en UNA frase, la premisa ('quien quiere o a quien le cobran que, que se lo impide, de que trata todo'); (2) para CADA "
        "escena de gancho, golpe y remate (numerala como en el JSON, desde 1) di si hace avanzar esa premisa (responde a la anterior, la escala, descubre algo o "
        "la cierra) o si es una frase suelta, un tema nuevo o relleno; (3) el GIRO tiene que salir de la premisa (algo sembrado antes), no de la nada; (4) el REMATE "
        "de Neo tiene que cerrar ESE hilo y no otro; (5) ninguna escena salta de tema respecto a la contigua y en el ultimo tercio no entran personajes ni temas "
        "nuevos. Devuelve 'premisa', 'hilo_escenas' ([{\"escena\": n, \"avanza\": true/false, \"como\": \"...\"}] con TODAS las escenas de gancho, golpe y remate), "
        "'giro_deriva_premisa', 'remate_cierra_hilo' y 'salta_de_tema' (true si alguna escena salta de tema). No aprobes por inercia: si una escena se puede quitar "
        "sin que se note, 'avanza' es false.\n\n"
        "CRITERIO GUINO DE PAIS Y PERSONAS REALES (orden del dueno 11/12/2026; motivos 'GUINO:' y 'PERSONA REAL:'): 'evoca_persona_real' = true si algun personaje, voz, "
        "gesto, atrezo o frase pretende ser o evocar de forma reconocible a una persona real (politicos, presidentes, famosos), con nombre o sin el; "
        "'guino_problema' = true SOLO si el guion lleva guino_pais y el guino tiene un estereotipo o burla de un pais o de su gente, caricatura de acento o jerga ajena, "
        "politica, un hecho o costumbre del pais afirmado como cierto (solo se permite una persona concreta y cotidiana: un primo, una amiga), o rompe el hilo / ocupa el "
        "remate de Neo, el titulo o el cierre. Si no hay guino_pais, 'guino_problema' es false.\n\n"
        "Responde SOLO con un JSON de una linea con esta forma exacta:\n"
        '{"riesgo_rechazo": true/false, "motivos": ["..."], '
        '"arreglo_sugerido": "...", "golpes_con_mecanismo": [{"frase": "...", "mecanismo": "..."}], "gancho_pregunta_abierta": true/false, '
        '"premisa": "...", "hilo_escenas": [{"escena": 1, "avanza": true, "como": "..."}], "giro_deriva_premisa": true/false, "remate_cierra_hilo": true/false, '
        '"salta_de_tema": true/false, "evoca_persona_real": true/false, "guino_problema": true/false}\n'
        "riesgo_rechazo=true solo si de verdad crees que Calidad lo "
        "rechazaria tal cual esta. Si esta bien, riesgo_rechazo=false y "
        "motivos=[]."
    )


def _parsear_veredicto(texto):
    if not texto:
        return None
    m = re.search(r"\{.*\}", texto, re.DOTALL)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except Exception:
        return None


def _risa_del_veredicto(veredicto):
    """Prueba de la risa contada por el código sobre lo que devuelve el modelo: (motivos 'RISA:' añadidos, resumen para guardar).
    Si el modelo no devuelve los campos nuevos no se añade nada (manda su riesgo_rechazo)."""
    motivos, resumen = [], {}
    if "golpes_con_mecanismo" in veredicto:
        golpes = _ca.lista_risas(veredicto.get("golpes_con_mecanismo"))
        resumen["golpes_con_mecanismo"] = golpes
        if len(golpes) < MIN_GOLPES_CON_MECANISMO:
            motivos.append("RISA: solo %d golpe(s) con mecanismo reconocible (mínimo %d): el guion no hace gracia" % (len(golpes), MIN_GOLPES_CON_MECANISMO))
    if "gancho_pregunta_abierta" in veredicto:
        abierto = veredicto.get("gancho_pregunta_abierta") is True
        resumen["gancho_pregunta_abierta"] = abierto
        if not abierto:
            motivos.append("RISA: el gancho no plantea una pregunta abierta que solo se conteste al final")
    return motivos, resumen


UMBRAL_ESCENAS_SIN_HILO = 3   # calibrado con la prueba A/B del 11/12/2026: con 1-2 escenas «de relleno» el modelo evaluador marcaba casi todos los guiones (también los del prompt anterior)


def _hilo_del_veredicto(veredicto, ep):
    """Test del hilo contado por el código sobre lo que devuelve el modelo (11/12/2026): (motivos, resumen). Suspende si TRES o más escenas no avanzan la premisa (1-2 quedan anotadas como aviso en el resumen, sin suspender),
    si el giro no sale de la premisa, si el remate no cierra ese hilo, si el guion salta de tema, si evoca a una persona real o si el guiño de país rompe las
    reglas. Si el modelo no devuelve los campos no se añade nada (manda su riesgo_rechazo): solo endurece."""
    motivos, resumen = [], {}
    n = len(ep.get("escenas") or [])
    hilo = veredicto.get("hilo_escenas")
    if isinstance(hilo, list):
        malas = []
        for h in hilo:
            if isinstance(h, dict) and h.get("avanza") is False and isinstance(h.get("escena"), int) and 1 <= h["escena"] <= max(n, 1):
                malas.append(h["escena"])
        resumen["escenas_que_no_avanzan"] = sorted(set(malas))
        if len(set(malas)) >= UMBRAL_ESCENAS_SIN_HILO:
            motivos.append("HILO: la escena %s no hace avanzar la premisa (frase suelta, tema nuevo o relleno): cada réplica responde o escala la anterior" % ", ".join(str(x) for x in sorted(set(malas))))
    if veredicto.get("premisa"):
        resumen["premisa"] = str(veredicto.get("premisa"))[:300]
    if veredicto.get("giro_deriva_premisa") is False:
        resumen["giro_deriva_premisa"] = False
        motivos.append("HILO: el giro no sale de la premisa (no esta sembrado o aparece de la nada)")
    if veredicto.get("remate_cierra_hilo") is False:
        resumen["remate_cierra_hilo"] = False
        motivos.append("HILO: el remate de Neo no cierra el hilo de la premisa")
    if veredicto.get("salta_de_tema") is True:
        resumen["salta_de_tema"] = True
        motivos.append("HILO: alguna escena salta de tema respecto a la contigua o el ultimo tercio abre un tema nuevo")
    if veredicto.get("evoca_persona_real") is True:
        resumen["evoca_persona_real"] = True
        motivos.append("PERSONA REAL: algun personaje, voz, gesto o frase evoca de forma reconocible a una persona real (politico, presidente, famoso)")
    if veredicto.get("guino_problema") is True and ep.get("guino_pais"):
        resumen["guino_problema"] = True
        motivos.append("GUINO: el guiño de pais tiene estereotipo, burla, hechos sobre el pais o rompe el hilo / ocupa el remate, el titulo o el cierre")
    return motivos, resumen


def evaluar(ep, api_key=None, llamar=None):
    """Autocrítica de UN guion en memoria (sin tocar ficheros): comprobaciones mecánicas + veredicto del modelo + prueba de la risa + test del hilo.
    Devuelve (riesgo, motivos, extra) con extra = campos que se guardan en `_autocritica_calidad` (arreglo_sugerido, fuente, risa, hilo).
    `llamar` = función(prompt) -> texto o dict con el veredicto (los tests y la prueba A/B pasan la suya); por defecto Gemini con `api_key`."""
    motivos = list(_comprobaciones_mecanicas(ep))
    veredicto = None
    if llamar is not None:
        r = llamar(_prompt_autocritica(ep))
        veredicto = r if isinstance(r, dict) else _parsear_veredicto(r)
    elif api_key:
        veredicto = _parsear_veredicto(_llamar_gemini(_prompt_autocritica(ep), api_key))
    riesgo = bool(motivos)
    risa = hilo = None
    if veredicto:
        riesgo = riesgo or bool(veredicto.get("riesgo_rechazo"))
        motivos.extend(veredicto.get("motivos") or [])
        risa_motivos, risa = _risa_del_veredicto(veredicto)
        if risa_motivos:
            riesgo = True
            motivos.extend(risa_motivos)
        hilo_motivos, hilo = _hilo_del_veredicto(veredicto, ep)   # 11/12/2026: test del hilo (solo suma motivos)
        if hilo_motivos:
            riesgo = True
            motivos.extend(hilo_motivos)
    extra = {"arreglo_sugerido": (veredicto or {}).get("arreglo_sugerido", ""), "fuente": "gemini" if veredicto else "mecanica",
             **({"risa": risa} if risa else {}), **({"hilo": hilo} if hilo else {})}
    return riesgo, motivos, extra


def procesar_uno(ruta, api_key):
    with open(ruta, encoding="utf-8") as f:
        ep = json.load(f)

    if "_autocritica_calidad" in ep:
        return None
    if ep.get("_historia"):   # 27/12/2026: el formato HISTORIA tiene su validador y su crítico; estas reglas son las del formato antiguo
        return None
    if ep.get("formato") == "sabias_que":   # 10/12/2026: el «¿Sabías que?» tiene su propio validador (formato_serie.py) y su dato ya viene verificado; esta crítica es la del Jambo (giro, gancho de pregunta abierta)
        return None

    riesgo, motivos, extra = evaluar(ep, api_key)

    ep["_autocritica_calidad"] = {
        "riesgo_rechazo": riesgo,
        "motivos": motivos,
        "arreglo_sugerido": extra["arreglo_sugerido"],
        "fuente": extra["fuente"],
        **({"risa": extra["risa"]} if "risa" in extra else {}),
        **({"hilo": extra["hilo"]} if "hilo" in extra else {}),
        "fecha": datetime.datetime.utcnow().isoformat() + "Z",
    }

    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(ep, f, ensure_ascii=False, indent=2)
        f.write("\n")

    if riesgo:
        os.makedirs(REVISAR, exist_ok=True)
        destino = os.path.join(REVISAR, os.path.basename(ruta))
        os.replace(ruta, destino)
        return (os.path.basename(ruta), True, motivos)

    return (os.path.basename(ruta), False, motivos)


def main():
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not os.path.isdir(PENDIENTES):
        print("No hay carpeta de pendientes, nada que revisar.")
        return 0

    nombres = sorted(
        n for n in os.listdir(PENDIENTES) if n.endswith(".json")
    )
    if not nombres:
        print("No hay borradores pendientes.")
        return 0

    resultados = []
    for nombre in nombres:
        ruta = os.path.join(PENDIENTES, nombre)
        try:
            r = procesar_uno(ruta, api_key)
        except Exception as e:
            print("Error procesando %s: %s" % (nombre, e))
            continue
        if r:
            resultados.append(r)

    if not resultados:
        print("Todos los borradores ya tenian autocritica.")
        return 0

    revisados = len(resultados)
    movidos = sum(1 for _, riesgo, _ in resultados if riesgo)
    linea = (
        "- %s Autocritica Guionista-Calidad: %d borrador(es) revisado(s), "
        "%d movido(s) a revisar por riesgo de rechazo.\n"
        % (
            datetime.date.today().isoformat(),
            revisados,
            movidos,
        )
    )
    try:
        with open(TABLON, "a", encoding="utf-8") as f:
            f.write(linea)
    except Exception as e:
        print("No se pudo escribir en el tablon: %s" % e)

    for nombre, riesgo, motivos in resultados:
        print(nombre, "-> riesgo" if riesgo else "-> ok", motivos)

    return 0


if __name__ == "__main__":
    sys.exit(main())
