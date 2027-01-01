#!/usr/bin/env python3
"""GUARDIA DE REGRESIÓN DE CALIDAD (1/12/2026). Sin red, sin API, sin créditos.

Motivo: un cambio de estándar de Calidad (v11) rechazó episodios que ya estaban preparados y ninguna prueba lo cazó antes de fusionar.
Esta guardia toma los episodios de El Jambo MÁS RECIENTES ya publicados con nota ≥ 90 (publicados/<id>/ con calidad.json aprobado) y comprueba,
de forma mecánica, que el estándar y las comprobaciones actuales NO los habrían bloqueado:

  1. criterio de versión (version_guion.py): V1-V7 solo bloquean en guiones v7; un guion antiguo da `comprobaciones_pieza` vacío, y si el modelo
     rechazara una pieza antigua por V1-V7, `politica_version` pide reintentar (nunca la deja rechazada); un guion v7 completo no se fuerza;
  2. contexto que recibe Calidad (calidad_api._bloque_version): «ANTIGUO … NO SE APLICAN» o «v7 … BLOQUEANTES» según la versión;
  3. comprobaciones previas a Calidad (pre_entrega.py): 0 ERRORES;
  4. límites mecánicos del formato vigente sobre el guion (los mismos que usa el Guionista): 80-112 palabras de voz, 5-8 golpes, ≥ 8 escenas, gancho
     primero y remate, título fijo ≤ 10 palabras, Jambo habla, sin la palabra «moraleja» en voz; duración 38-70 s (formato HISTORIA: 25-45 s) si se conoce.
     El tope de 112 palabras nació con la biblia v7 (30/11/2026; antes era 170): solo se exige a los guiones v7. Un guion ANTIGUO (mismo criterio
     que V1-V7: version_guion.es_v7) ya publicado no se puede reescribir, así que se mide con el tope con el que se escribió (170);
  5. el propio estándar (equipo/estandar_calidad.md): sigue declarando el ámbito de V1-V7 (guion antiguo exento), la nota mínima 90 y su versión.

Si un cambio en calidad_api.py, estandar_calidad.md, version_guion.py o autocritica_gemini.py (o en los límites del Guionista) rompe alguna de estas
comprobaciones sobre un episodio que ya salió bien, la guardia falla ANTES de fusionar. Lo corre pruebas.yml (siempre) y guardia_calidad.yml (cuando
cambian esos archivos). Uso: python3 herramientas/guardia_calidad.py [--n 3] [--publicados DIR]
"""
import json
import os
import re
import shutil
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import version_guion as vg  # noqa: E402

PUBLICADOS = os.path.join(RAIZ, "publicados")
ESTANDAR = os.path.join(RAIZ, "equipo", "estandar_calidad.md")
NOTA_MIN = 90
DURACION_S = (38.0, 70.0)   # 24/12/2026: objetivo 40-50 s; se admite hasta 70 por los ya hechos
# 04/12/2026: tope de palabras de voz con el que se escribieron los guiones ANTIGUOS (anteriores a la biblia v7). El 30/11/2026 el Guionista bajó
# MAX_PALABRAS_VOZ de 170 a 112 para los guiones v7; aplicar 112 a episodios antiguos ya publicados (550, 552, 557: 115-121 palabras, nota 92-93)
# daba «regresión» en cualquier PR según qué tres episodios fueran los últimos publicados. Lo publicado no se puede cambiar: se mide con su regla.
MAX_PALABRAS_VOZ_ANTIGUO = 170


def leer_json(ruta):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def muestras(publicados=PUBLICADOS, n=3, nota_min=NOTA_MIN):
    """Los `n` episodios de El Jambo más recientes (id más alto) publicados con calidad aprobada y nota ≥ nota_min, con guion.json y post.json.
    Se prefieren los que conservan eps.json (comprobación completa); si no hay suficientes, se completa con los demás. Se descartan recortes y los
    aprobados solo por visto bueno del dueño (no pasaron por el estándar)."""
    con, sin = [], []
    try:
        ids = sorted(os.listdir(publicados), reverse=True)
    except OSError:
        return []
    for pid in ids:
        d = os.path.join(publicados, pid)
        if "jambo" not in pid or not os.path.isdir(d):
            continue
        cal, post, guion = (leer_json(os.path.join(d, x)) for x in ("calidad.json", "post.json", "guion.json"))
        if not (isinstance(cal, dict) and isinstance(post, dict) and isinstance(guion, dict)) or post.get("tipo") == "recorte":
            continue
        try:
            nota = float(cal.get("nota"))
        except (TypeError, ValueError):
            continue
        if cal.get("aprobado") is not True or nota < nota_min or cal.get("aprobado_por"):
            continue
        m = {"pid": pid, "dir": d, "cal": cal, "post": post, "guion": guion, "eps": leer_json(os.path.join(d, "eps.json"))}
        (con if os.path.exists(os.path.join(d, "eps.json")) else sin).append(m)
    return (con + sin)[:n]


def _limites_guion(guion, es7=None):
    """Fallos de los límites mecánicos del formato vigente (mismas constantes que el Guionista). El tope de palabras de voz es el del Guionista
    en los guiones v7 y MAX_PALABRAS_VOZ_ANTIGUO en los antiguos (ver la cabecera, punto 4); el mínimo y lo demás, igual para todos."""
    import guionista_gemini as gg
    if es7 is None:
        es7 = vg.es_v7(guion)
    max_voz = gg.MAX_PALABRAS_VOZ if es7 else max(gg.MAX_PALABRAS_VOZ, MAX_PALABRAS_VOZ_ANTIGUO)
    if guion.get("_bucle"):
        # 01/01/2027: la estructura de bucle (45 s: gancho al espectador, historia, Neo, «¿Sabías que…?») tiene su propio validador
        # (bucle45.py). Medirla con los límites del formato anterior («remate», 7-11 golpes) daba un fallo falso en el primer
        # capítulo publicado con ella (707, hipnosis) y dejaba en rojo las pruebas.
        import bucle45
        return [str(x) for x in bucle45.validar(guion)]
    f = []
    esc = guion.get("escenas") or []
    # El Guionista valida el tope sobre el cuerpo del episodio: la pregunta existencial de Sindy y la respuesta de Neo (escenas «pregunta») se añaden
    # después y no cuentan (581: 130 palabras en total, 110 de cuerpo). Contarlas daba «regresión» falsa en cuanto los últimos publicados eran v7.
    voz = sum(len(str(e.get("t", "")).split()) for e in esc if e.get("e") != "pregunta")
    if len(esc) < 8:
        f.append(f"{len(esc)} escenas (mínimo 8)")
    if [e.get("e") for e in esc][:1] != ["gancho"]:
        f.append("la primera escena ya no es el gancho")
    if not any(e.get("e") == "remate" for e in esc):
        f.append("sin remate")
    golpes = sum(1 for e in esc if e.get("e") == "gag")
    lo_g, hi_g = gg.MIN_GAGS, gg.MAX_GAGS
    if guion.get("_historia"):   # el formato HISTORIA tiene su propio validador (historia.py): gancho + golpes + remate
        import historia
        lo_g, hi_g = historia.ESCENAS_MIN - 2, historia.ESCENAS_MAX - 2
    if not lo_g <= golpes <= hi_g:
        f.append(f"{golpes} golpes (límites {lo_g}-{hi_g})")
    if guion.get("_guion_v11"):
        # 21/12/2026: el formato sketch v11 sustituye los topes v7-v10 y cuenta con sus propias constantes y su propio contador (sketch_v11.VOZ_MIN/VOZ_MAX);
        # medirlo con el tope v7 daba un fallo falso en 662 (121 palabras con otro contador, 45-65 s dentro de lo permitido).
        import sketch_v11 as sk
        total = sum(gg._palabras(e.get("t")) for e in esc)
        if not sk.VOZ_MIN <= total <= sk.VOZ_MAX:
            f.append(f"{total} palabras de voz (límites v11 {sk.VOZ_MIN}-{sk.VOZ_MAX})")
    elif not gg.MIN_PALABRAS_VOZ <= voz <= max_voz:
        f.append(f"{voz} palabras de voz (límites {gg.MIN_PALABRAS_VOZ}-{max_voz}{'' if es7 else ', guion antiguo'})")
    tf = guion.get("titulo_fijo")
    if not isinstance(tf, str) or not tf.strip() or len(tf.split()) > 10:
        f.append("titulo_fijo ausente o de más de 10 palabras")
    if not any(e.get("h") == "jambo" for e in esc):
        f.append("Jambo no habla")
    if re.search(r"\bmoralej", " ".join(str(e.get("t", "")) for e in esc), re.I):
        f.append("la palabra «moraleja» sale en una réplica")
    return f


def _bloque_calidad(m):
    """Texto que calidad_api.py daría al modelo para esta pieza (carpeta temporal como cola/)."""
    import calidad_api as ca
    d = tempfile.mkdtemp()
    viejo = ca.COLA
    try:
        os.makedirs(os.path.join(d, m["pid"]))
        with open(os.path.join(d, m["pid"], "guion.json"), "w", encoding="utf-8") as f:
            json.dump(m["guion"], f)
        ca.COLA = d
        return ca._bloque_version(m["pid"], m["post"], m["guion"], m["eps"])
    finally:
        ca.COLA = viejo
        shutil.rmtree(d, ignore_errors=True)


def comprobar(m):
    """Lista de fallos (texto) de una muestra; vacía = el estándar actual no la habría bloqueado."""
    f = []
    g, post, eps, cal = m["guion"], m["post"], m["eps"], m["cal"]
    es7 = vg.es_v7(g)
    # 1. criterio de versión
    faltas = vg.comprobaciones_pieza(g, eps, post)
    if faltas:
        f.append("comprobaciones V1-V7 bloquearían la pieza (%s): %s" % ("guion v7" if es7 else "guion ANTIGUO", " | ".join(faltas)[:300]))
    aprobado = {"aprobado": True, "nota": cal.get("nota"), "motivos": [], "como_arreglarlo": ""}
    accion, _, _ = vg.politica_version(aprobado, g, faltas, 0)
    if accion != "ok":
        f.append("politica_version no deja pasar el veredicto aprobado de la pieza (acción %s)" % accion)
    if not es7:
        rechazo = {"aprobado": False, "nota": 80, "motivos": ["V1 sin caso real verificado", "V2 sin pregunta existencial"], "como_arreglarlo": "añadir V1 y V2"}
        accion, _, _ = vg.politica_version(rechazo, g, [], 0)
        if accion not in ("reintentar", "omitir"):
            f.append("un rechazo V1-V7 sobre un guion antiguo ya no se reintenta (acción %s): bloquearía un episodio preparado" % accion)
    # 2. lo que lee Calidad
    t = _bloque_calidad(m)
    if g.get("_historia"):   # 27/12/2026: el formato HISTORIA lleva su propio bloque
        if "HISTORIA" not in t:
            f.append("el contexto de Calidad ya no reconoce el formato HISTORIA")
    elif vg.es_sketch(g):   # 20/12/2026: formato sketch aprobado: Calidad debe recibir su propio bloque (sin V1-V7)
        if "SKETCH v11" not in t:
            f.append("el contexto de Calidad ya no reconoce el formato sketch aprobado")
    elif es7 and "BLOQUEANTES" not in t:
        f.append("el contexto de Calidad ya no marca V1-V7 como bloqueantes en un guion v7")
    if not es7 and not vg.es_sketch(g) and ("ANTIGUO" not in t or "NO SE APLICAN" not in t):
        f.append("el contexto de Calidad ya no exime V1-V7 a un guion antiguo")
    # 3. pre_entrega
    import pre_entrega
    try:
        errores, _avisos = pre_entrega.revisar(m["dir"])
    except Exception as e:
        errores = [f"pre_entrega falló: {str(e)[:100]}"]
    if errores:
        f.append("pre_entrega da ERRORES: " + " | ".join(str(x) for x in errores)[:300])
    # 4. límites del formato vigente
    f += _limites_guion(g, es7)
    dur, _ = pre_entrega.duracion_s(m["dir"], g) if hasattr(pre_entrega, "duracion_s") else (None, "")
    lo, hi = (25.0, 45.0) if g.get("_historia") else DURACION_S   # 27/12/2026: formato HISTORIA, menos de 45 s
    if dur is not None and not lo <= dur <= hi:
        f.append(f"duración {dur:.0f} s fuera de {lo:.0f}-{hi:.0f} s")
    return f


def comprobar_estandar(ruta=ESTANDAR):
    """El estándar debe seguir declarando lo que el sistema asume: versión, nota mínima y ámbito (antiguo exento de V1-V7)."""
    try:
        with open(ruta, encoding="utf-8") as f:
            t = f.read()
    except OSError:
        return ["no se puede leer equipo/estandar_calidad.md"]
    f = []
    if not re.search(r"^Versión \d+", t, re.M):
        f.append("el estándar no declara su versión («Versión N …» en la cabecera)")
    if not re.search(r"nota m[ií]nima[^.\n]{0,40}\b90\b", t, re.I):
        f.append("el estándar ya no dice que la nota mínima es 90")
    if not (re.search(r"[ÁA]mbito de V1-V7", t) and re.search(r"ANTIGUO", t) and "estándar v10" in t):
        f.append("el estándar ya no declara el ámbito de V1-V7 (guion ANTIGUO evaluado con v10, sin bloqueos V1-V7)")
    if "bloqueantes solo en piezas" not in t:
        f.append("falta la frase «bloqueantes solo en piezas v7» en el ámbito de V1-V7")
    return f


def ejecutar(publicados=PUBLICADOS, n=3, estandar=ESTANDAR):
    """(muestras, {pid: fallos}, fallos_del_estandar)."""
    ms = muestras(publicados, n)
    return ms, {m["pid"]: comprobar(m) for m in ms}, comprobar_estandar(estandar)


def main(argv):
    n = int(argv[argv.index("--n") + 1]) if "--n" in argv else 3
    pub = argv[argv.index("--publicados") + 1] if "--publicados" in argv else PUBLICADOS
    ms, por_pieza, estandar = ejecutar(pub, n)
    if len(ms) < 2:
        print("GUARDIA: hay menos de 2 episodios publicados con nota ≥ 90 para comparar; no se puede garantizar nada.")
        return 1
    mal = 0
    for m in ms:
        fallos = por_pieza[m["pid"]]
        print("%s %s (nota %s, guion %s)" % ("FALLA" if fallos else "ok   ", m["pid"], m["cal"].get("nota"), "v7" if vg.es_v7(m["guion"]) else "antiguo"))
        for x in fallos:
            print("   - " + x)
        mal += bool(fallos)
    for x in estandar:
        print("FALLA estándar: " + x)
    mal += bool(estandar)
    print("GUARDIA: %s" % ("REGRESIÓN DE CALIDAD: este cambio habría bloqueado episodios que ya salieron bien" if mal else "sin regresión (%d episodios publicados comprobados)" % len(ms)))
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
