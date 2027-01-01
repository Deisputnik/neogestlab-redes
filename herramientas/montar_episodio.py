#!/usr/bin/env python3
"""MONTAR EPISODIO (29/11/2026): convierte guiones del Guionista en piezas de cola/, sin LLM y sin red.

Toma equipo/guiones_gemini/pendientes/*.json (formato real del Guionista, herramientas/guionista_gemini.py) y crea
  cola/<NNN>_jambo_<slug>/guion.json   el guion tal cual (con giro y recuerdo)
  cola/<NNN>_jambo_<slug>/eps.json     lo que necesita herramientas/estudio/gen_episodios.py (render/orquestar_episodios.mjs lo usa)
  cola/<NNN>_jambo_<slug>/post.json    campos de la directiva §3/§7: texto por red, cierre, atribución musical, `cuando`,
                                       renderizado:false y motor:"estudio-actions" (sin video_externo: lo pone render_episodios.yml)
y mueve el guion procesado a equipo/guiones_gemini/procesados/ (duplicados o inválidos, a descartados/ con su motivo).
Después pasa herramientas/pre_entrega.py a cada pieza: si da ERRORES, la pieza se deshace y el guion va a descartados/.

Uso: python3 herramientas/montar_episodio.py [--max N] [--dry-run] [--ahora 2026-11-29T18:00:00Z] [guion.json ...]
Determinista: mismo guion, mismo resultado. Solo biblioteca estándar.
Lo que NO puede inferir (se avisa, no se inventa): `recuerdo` ausente o null (se monta igual y se anota en `_avisos_montaje`).
"""
import datetime as dt
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bucle45 as BU
import cadencia as CAD
import formato_serie as FS   # noqa: E402  10/12/2026: final nuevo, padre de Rosa, cabra automática y «¿Sabías que?» (una sola definición)
import telefono as TEL   # noqa: E402  30/12/2026: una llamada sin móvil marcado no se monta
import coherencia as CO   # noqa: E402  30/12/2026: un guion HISTORIA no se monta sin pasar la prueba del lector a ciegas

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIONES = os.path.join(RAIZ, "equipo", "guiones_gemini")
PENDIENTES = os.path.join(GUIONES, "pendientes")
PROCESADOS = os.path.join(GUIONES, "procesados")
DESCARTADOS = os.path.join(GUIONES, "descartados")
COLA = os.path.join(RAIZ, "cola")
UTC = dt.timezone.utc

# Huecos de salida (hora de Madrid). Parrilla vigente (orden del dueño 10/12/2026, DIRECTIVA §3 y plan.json → parrilla_diaria):
# 08:30 Jambo · 11:30 ¿Sabías que? · 13:40 promo de app · 16:30 / 19:40 / 21:30 Jambo. Mínimo 100 min entre piezas del mismo canal.
HUECOS = ["21:30"]   # 22/12/2026 tarde (orden del dueño): 1 capítulo nuevo al día y el resto rehechos (4, herramientas/rehechos.py); 11:30 es del «¿Sabías que?» y 13:40 de la promo; los 5 rehechos van aparte
RETENIDA_DIAS = 60   # una pieza retenida lleva una hora lejana: ninguna regla de hora la toca mientras espera
HUECOS_SABIAS_QUE = [FS.HORA_SABIAS_QUE]   # 10/12/2026: el «¿Sabías que?» sale a las 11:30; sin pieza aprobada ese hueco lo ocupa el siguiente Jambo aprobado (relevo.py), nunca al revés
HUECO_PROMO = "13:40"                      # promos de app: las programa el Creador/promos, no este montaje; se declara aquí para que ningún episodio lo ocupe
MIN_ENTRE_PIEZAS = 100
MARGEN_MIN = 180          # el hueco tiene que quedar a ≥ 3 h: render + Calidad + ciclo
CARPETAS_NUMERO = ["cola", "publicados", "revision", "errores", "descartados", "retirados"]
CLAVES_ESCENA = ("e", "h", "v", "t", "p", "a", "emo", "plano", "set", "sello", "risas", "risa", "cabra", "cast", "giro", "telefono", "responde", "responde_voz", "gesto")   # 30/11/2026: «risa» (v7) = golpe marcado por el guion; «risas» solo en guiones antiguos
URL_SOLICITAR = "https://neogestlab.com/?src={red}"
CIERRE = "Todo un mundo de apps, hecho para ti"
AVISO_IA = "Humor negro de ficción; los personajes son inventados. Voz y personajes generados por IA"
# 21/12/2026: Content ID reclamó la biblioteca Pixabay; los episodios solo llevan Kevin MacLeod (CC BY 4.0) y el crédito es OBLIGATORIO.
# La lista y la rotación son las de herramientas/estudio/gen_episodios.py (LIBRES; un test comprueba que coinciden).
LIBRES_MUSICA = ["Fluffing a Duck", "Monkeys Spinning Monkeys", "Sneaky Snitch", "Life of Riley"]


def titulo_musica(n):
    try:
        return LIBRES_MUSICA[int(n) % len(LIBRES_MUSICA)]
    except (TypeError, ValueError):
        return LIBRES_MUSICA[0]


def credito_musica(n):
    t = titulo_musica(n)
    return {"titulo": t, "autor": "Kevin MacLeod", "licencia": "CC BY 4.0", "url": "https://incompetech.com",
            "atribucion": f'Música: "{t}" de Kevin MacLeod (incompetech.com), licencia CC BY 4.0'}


def musica_txt(n):
    return credito_musica(n)["atribucion"]
TOPE_PALABRAS = {"jambo": 10, "neo": 20}   # el resto 14 (equipo/voz_palabras_dificiles.json «reglas»)

# A quién mandárselo, hashtag del colectivo, emoji de YouTube y etiquetas por ámbito del lío (campo «ambito» del Guionista)
AMBITO = {
    "casa": ("a ese de tu casa que siempre lo lía", "#vidadecasa", "🏠", ["humornegro", "casa", "familia"]),
    "familia": ("a tu familia, la del grupo de WhatsApp", "#familia", "👨‍👩‍👧", ["humornegro", "familia", "grupodewhatsapp"]),
    "compras": ("a quien siempre firma sin leer", "#consumo", "🛒", ["humornegro", "compras", "ahorro"]),
    "salud_y_citas": ("a quien siempre llega tarde a la cita", "#citamedica", "🩺", ["humornegro", "citas", "salud"]),
    "dinero_de_casa": ("a quien lleva las cuentas de tu casa", "#economiadomestica", "💸", ["humornegro", "ahorro", "facturas"]),
    "ocio_y_viajes": ("a quien organiza los planes del grupo", "#planes", "🚗", ["humornegro", "viajes", "planes"]),
    "barrio": ("al vecino que ya sabes", "#vecinos", "🏘️", ["humornegro", "vecinos", "barrio"]),
    "trabajo": ("a ese compañero que ya sabes", "#trabajo", "💼", ["humornegro", "trabajo", "oficina"]),
}


# ---------------------------------------------------------------- utilidades
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", str(s).lower()) if unicodedata.category(c) != "Mn")


def leer(p, defecto=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def escribir(p, datos):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write("\n")


def palabras(t):
    return len(re.findall(r"[\wáéíóúüñÁÉÍÓÚÜÑ]+", str(t)))


def fecha(s):
    try:
        t = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=UTC)
    except Exception:
        return None


def _ultimo_domingo(anio, mes):
    d = dt.date(anio, mes, 31)
    return d - dt.timedelta(days=(d.weekday() + 1) % 7)


def madrid(t_utc):
    """Hora de Madrid de un instante UTC (zoneinfo o, si falta tzdata, regla europea a mano: último domingo de marzo/octubre a 01:00 UTC)."""
    try:
        from zoneinfo import ZoneInfo
        return t_utc.astimezone(ZoneInfo("Europe/Madrid"))
    except Exception:
        ini = dt.datetime.combine(_ultimo_domingo(t_utc.year, 3), dt.time(1), UTC)
        fin = dt.datetime.combine(_ultimo_domingo(t_utc.year, 10), dt.time(1), UTC)
        off = 2 if ini <= t_utc < fin else 1
        return t_utc.astimezone(dt.timezone(dt.timedelta(hours=off)))


def madrid_a_utc(dia, hhmm):
    """Instante (con offset de Madrid) de «dia» (date) a las hhmm."""
    h, m = map(int, hhmm.split(":"))
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime(dia.year, dia.month, dia.day, h, m, tzinfo=ZoneInfo("Europe/Madrid"))
    except Exception:
        ingenuo = dt.datetime(dia.year, dia.month, dia.day, h, m)
        for off in (1, 2):
            cand = ingenuo.replace(tzinfo=dt.timezone(dt.timedelta(hours=off)))
            if madrid(cand.astimezone(UTC)).utcoffset() == cand.utcoffset():
                return cand
        return ingenuo.replace(tzinfo=dt.timezone(dt.timedelta(hours=1)))


def huecos_de(pid):
    """Huecos de salida que le corresponden a una pieza: el 11:30 para el «¿Sabías que?», los 4 de Jambo para el resto de episodios."""
    return HUECOS_SABIAS_QUE if FS.es_sabias_que(pid) else HUECOS


def ocupados():
    """Instantes de salida ya ocupados por piezas de cola/ (y futuras de publicados/)."""
    out = []
    for base in ("cola", "publicados"):
        for p in glob.glob(os.path.join(RAIZ, base, "*", "post.json")):
            post = leer(p, {}) or {}
            if post.get("tipo") == "recorte":
                continue   # 30/11/2026: los recortes se reparten alrededor de los capítulos; nunca desplazan el hueco de un capítulo
            t = fecha(post.get("cuando"))
            if t:
                out.append(t)
    return out


def siguiente_hueco(ahora, ocup, aceptar=None, huecos=None):
    """Primer hueco de HUECOS (Madrid) a ≥ MARGEN_MIN de «ahora» y a ≥ MIN_ENTRE_PIEZAS de cualquier pieza ya programada.
    `aceptar(t)` (1/12/2026, capacidad de voz): si se da, el hueco además debe cumplirlo; si ninguno lo cumple en DIAS_VOZ días (p. ej. una voz que
    ninguna clave puede servir) se usa el primer hueco libre sin la condición, como antes: nunca se queda sin hueco por la cuota."""
    dia = madrid(ahora).date()
    primero = None
    huecos = huecos or CAD.valor("huecos_jambo", HUECOS)
    separacion = CAD.valor("min_entre_piezas", MIN_ENTRE_PIEZAS)
    for n in range(60):
        for h in huecos:
            t = madrid_a_utc(dia, h)
            if (t - ahora).total_seconds() < MARGEN_MIN * 60:
                continue
            if all(abs((t - o).total_seconds()) >= separacion * 60 for o in ocup):
                if aceptar is None or aceptar(t):
                    return t
                if primero is None:
                    primero = t
        if aceptar is not None and primero is not None and n >= DIAS_VOZ:
            return primero
        dia += dt.timedelta(days=1)
    if primero is not None:
        return primero
    raise RuntimeError("sin hueco libre en 60 días")


DIAS_VOZ = 14


def plan_voz(ahora):
    """PlanVoz con los episodios de cola/ que aún necesitan voz (None si no se puede construir: entonces no se limita nada)."""
    try:
        import reprogramar as RP
        import voz_capacidad as VC
        cfg = RP.leer_config()
        piezas = RP.leer_piezas(COLA)
        claves, voces = VC.cargar_claves(None, ahora), VC.cargar_voces()
        plan = VC.PlanVoz(ahora, claves, voces, cfg["margen_voz_h"])
        prev = RP.reparto_previsto(piezas, ahora)
        plan.eleven_libres = None
        try:   # capítulos nuevos que aún caben con ElevenLabs tras los ya previstos (saldo estimado; el real lo frena la API)
            import reparto_eleven as RE
            if RE.activo(ahora=ahora):
                e = RE.estado_ciclo(ahora)
                gastado = sum(RE.coste_capitulo((p["eps"][0] if isinstance(p["eps"], list) else p["eps"]), RE.config()) for p in piezas
                              if prev.get(p["pid"]) == "eleven" and p.get("eps") and p["post"].get("_reparto_voz") != "eleven")
                plan.eleven_libres = max(0, e["restante"] - gastado) // RE.CARACTERES_CAPITULO
        except Exception:
            plan.eleven_libres = None
        for p in piezas:
            t = RP.fecha(p["post"].get("cuando"))
            if t and RP.en_cola_de_voz(p["pid"], p["post"], p["cal"], p["hay_eps"]):
                plan.anadir(p["pid"], t, RP.demanda_de(p, voces, claves, set(), cfg, prev))
        return plan, cfg
    except Exception as e:
        print(f"AVISO plan de voz no disponible, huecos sin límite de cuota: {str(e)[:100]}")
        return None, None


def demanda_voz(plan, cfg, escenas):
    import voz_capacidad as VC
    ps = []
    for e in escenas:
        h = e.get("h")
        if h and e.get("v") and h != "neo" and h not in ps:
            ps.append(h)
    reparto = None
    if getattr(plan, "eleven_libres", None):   # 04/12/2026: un capítulo nuevo que cabe en el saldo de ElevenLabs no gasta cuota de Gemini
        plan.eleven_libres -= 1
        reparto = "eleven"
    return VC.coste_pieza(ps, None, plan.voces, plan.claves, por_personaje=cfg["coste_por_personaje"], reparto=reparto)


# ---------------------------------------------------------------- numeración y duplicados
def slug_base(s):
    s = norm(s)
    s = re.sub(r"[^a-z0-9_]+", "_", s).strip("_")
    s = re.sub(r"^\d+_?", "", s)
    s = re.sub(r"^(jambo|sabias_que)_?", "", s)
    return s.strip("_") or "episodio"


def nombres_existentes():
    nombres = []
    for c in CARPETAS_NUMERO:
        d = os.path.join(RAIZ, c)
        if os.path.isdir(d):
            nombres += [n for n in os.listdir(d) if os.path.isdir(os.path.join(d, n))]
    return nombres


def siguiente_numero(nombres, reservados=()):
    """Siguiente NNN libre: por encima del mayor de las carpetas «jambo» y sin chocar con ningún número ya usado en cola/ publicados/ revision/ errores/ descartados/."""
    usados = {int(m.group(1)) for n in nombres if (m := re.match(r"(\d{3})_", n))} | set(reservados)
    jambo = [int(m.group(1)) for n in nombres if "jambo" in n and (m := re.match(r"(\d{3})_", n)) and int(m.group(1)) < 900]   # 9xx = pilotos
    n = (max(jambo) if jambo else 500) + 1
    while n in usados:
        n += 1
    return n


def titulos_existentes():
    t = set()
    for c in ("cola", "publicados", "revision"):
        for p in glob.glob(os.path.join(RAIZ, c, "*jambo*", "guion.json")) + glob.glob(os.path.join(RAIZ, c, "*sabias_que*", "guion.json")):
            g = leer(p, {}) or {}
            if g.get("titulo_fijo"):
                t.add(norm(g["titulo_fijo"]).strip())
    return t


def titulos_para(g, titulos):
    """Títulos contra los que se compara ESTE guion. Un guion que rehace un capítulo retirado SIN PUBLICAR (carpeta de
    revision/ nombrada en «_sustituye») puede llevar su mismo título: lo sustituye, no lo duplica. 01/01/2027: el control de
    duplicados descartó «táper» y «no quiero nada», ya aprobados, por coincidir con los originales que ellos mismos rehacían."""
    s = os.path.basename(str(g.get("_sustituye") or "").strip("/"))
    if not s:
        return titulos
    gs = leer(os.path.join(RAIZ, "revision", s, "guion.json"), None)
    if not isinstance(gs, dict) or not gs.get("titulo_fijo"):
        return titulos
    return set(titulos) - {norm(str(gs["titulo_fijo"])).strip()}


def slugs_existentes():
    s = {slug_base(n) for n in nombres_existentes() if "jambo" in n or "sabias_que" in n}
    for c in ("usados", "procesados"):
        for p in glob.glob(os.path.join(GUIONES, c, "*.json")):
            s.add(slug_base(re.sub(r"^\d{4}-\d{2}-\d{2}_", "", os.path.basename(p)[:-5])))
    return s


# ---------------------------------------------------------------- validación y limpieza del guion
def dificiles():
    d = (leer(os.path.join(RAIZ, "equipo", "voz_palabras_dificiles.json"), {}) or {}).get("palabras") or {}
    return [norm(w) for w in d]


def recortar(texto, tope):
    """Deja las primeras frases que caben en «tope» palabras (campo «ajustar» del Guionista). None si ni la primera cabe."""
    frases = [f.strip() for f in re.findall(r"[^.!?…]+[.!?…]+|[^.!?…]+$", texto) if f.strip()]
    salida, n = [], 0
    for f in frases:
        if n + palabras(f) > tope:
            break
        salida.append(f)
        n += palabras(f)
    return " ".join(salida) if salida else None


def preparar(g):
    """Normaliza las escenas (v = t si falta, p por defecto) y aplica «ajustar». Devuelve (escenas, problemas)."""
    problemas, escenas = [], []
    hay_risa = any(isinstance(x, dict) and "risa" in x for x in (g.get("escenas") or []))
    for i, e in enumerate(g.get("escenas") or []):
        if not isinstance(e, dict):
            problemas.append(f"escena {i + 1} no es un objeto")
            continue
        e = dict(e)
        v = str(e.get("v") or e.get("t") or "").strip()
        t = str(e.get("t") or e.get("v") or "").strip()
        if not v:
            problemas.append(f"escena {i + 1} sin texto")
        h = e.get("h")
        tope = TOPE_PALABRAS.get(h, 14)
        if g.get("ajustar") and palabras(v) > tope and e.get("e") != "cierre":
            r = recortar(v, tope)
            if r:
                v = t = r
        e["v"], e["t"] = v, t
        if hay_risa:   # v7: las risas solo en los golpes marcados con «risa: true»; el campo antiguo «risas» no vale
            e.pop("risas", None)
            e["risa"] = e.get("risa") in (True, "true", "True", 1)
        if not (isinstance(e.get("p"), list) and 1 <= len(e["p"]) <= 2):
            e["p"] = [h] if h else []
        escenas.append(e)
    return escenas, problemas


def validar(g, escenas, titulos, slugs, difs):
    """Motivos de descarte (lista vacía = válido)."""
    m = []
    if not escenas:
        return ["sin escenas"]
    if escenas[0].get("e") != "gancho":
        m.append("la primera escena no es el gancho")
    if not g.get("_historia") and not any(e.get("e") in ("remate", "moraleja") and e.get("h") == "neo" for e in escenas):   # 19/12/2026: en el sketch Neo dice la moraleja tras el golpe
        m.append("falta el remate de Neo")
    if not any(e.get("h") == "jambo" for e in escenas) and not (g.get("_guion_v11") or g.get("juego")):   # 19/12/2026: en el sketch el Nene puede no salir (cierra con la pregunta final)
        m.append("Jambo no dice ninguna réplica")
    tf = str(g.get("titulo_fijo") or "")
    if not tf.strip() or palabras(tf) > 10:
        m.append("falta titulo_fijo o pasa de 10 palabras")
    if not g.get("moraleja") and not g.get("_historia"):
        m.append("falta moraleja")
    if not g.get("giro"):
        if any(e.get("giro") for e in escenas):
            pass  # se infiere del golpe marcado, ver construir_guion
        else:
            m.append("falta giro (campo y golpe marcado)")
    if g.get("set") not in {"salon", "salon2", "cocina", "cocina2", "portal", "terraza", "dormitorio", "bar", "calle", "salon3d", "cocina3d", "dormitorio3d", "bano3d", "pasillo3d"}:
        m.append(f"set inválido: {g.get('set')!r}")
    if norm(tf).strip() in titulos:
        m.append(f"duplicado: ya hay un episodio con el título «{tf}»")
    if slug_base(g.get("slug", "")) in slugs:
        m.append(f"duplicado: ya existe un episodio «{slug_base(g.get('slug', ''))}» (cola, publicados, revision, errores, descartados o usados)")
    voz = norm(" ".join(e["v"] for e in escenas))
    for w in difs:
        if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", voz):
            m.append(f"palabra que la voz dice mal: «{w}» (equipo/voz_palabras_dificiles.json)")
    if re.search(r"\bmoralej", " ".join(e["v"] for e in escenas), re.I):
        m.append("la palabra «moraleja» aparece en una réplica")
    if g.get("capitulo") is not None or g.get("pregunta_existencial") is not None or g.get("pregunta_final") is not None:   # guion v7
        pf = FS.final_de(g)
        pe = g.get("pregunta_existencial")
        if pf is not None:   # 10/12/2026: final nuevo (el Jambo pregunta y Neo responde «Sin créditos de uso.»)
            m.extend(FS.validar_final(pf))
            pe = {"texto": pf["texto"], "respuesta_neo": pf["respuesta_neo"]}
        elif g.get("juego"):   # 19/12/2026: el sketch acaba en el remate, sin pregunta final
            pe = None
        elif not isinstance(pe, dict) or not str(pe.get("texto") or "").strip() or not str(pe.get("respuesta_neo") or "").strip():
            m.append("guion v7 sin pregunta_final {texto, respuesta_neo}")
        else:   # final antiguo: lo migra main() antes de validar; aquí solo llega con migrar_final desactivado (compatibilidad)
            if palabras(pe["texto"]) > 28 or "¿" not in pe["texto"] or palabras(pe["respuesta_neo"]) > 8:
                m.append("pregunta_existencial fuera de tope (texto ≤ 28 palabras entre ¿?, respuesta de Neo ≤ 8)")
        if isinstance(pe, dict) and re.search(r"\bmoralej", str(pe.get("texto")) + " " + str(pe.get("respuesta_neo")), re.I):
            m.append("la palabra «moraleja» aparece en la pregunta final")
        if not str(g.get("titulo_capitulo") or "").strip() or len(str(g["titulo_capitulo"]).split()) > 6:
            m.append("guion v7 sin titulo_capitulo (≤ 6 palabras)")
        est = duracion_estimada(escenas, pe) + 2.5 * sum(1 for x in escenas if x.get("telefono") and x.get("responde"))
        try:   # 15/12/2026: tope de réplicas del padre según quién protagoniza (mismo criterio que el Guionista)
            import protagonista as PR
            tope_padre = PR.tope_replicas_padre(g)
        except Exception:
            tope_padre = FS.PADRE_MAX_REPLICAS
        if g.get("_guion_v11") or g.get("juego"):   # 19/12/2026: formato sketch: si protagoniza el padre, hasta 4 réplicas y puede abrir
            import trama_nene as TN
            tope_padre = TN.tope_padre(g)
            m.extend(x for x in FS.validar_padre(escenas, tope_padre) if not (g.get("protagonista") == "padre" and "no abre ni remata" in x))
            m.extend(FS.validar_cabra(escenas))
        else:
            m.extend(FS.validar_padre(escenas, tope_padre) + FS.validar_cabra(escenas))
        if est > 72:
            m.append(f"duración estimada {est:.0f} s (> 72 s): el episodio no puede pasar de 70 s; recorta golpes")
    m.extend(TEL.validar(escenas))   # 30/12/2026: llamadas con el móvil marcado
    for e in escenas:
        tope = TOPE_PALABRAS.get(e.get("h"), 14)
        if e.get("e") in ("remate", "moraleja", "absurdo"):
            tope = max(tope, 20)
        if g.get("_historia"):   # 27/12/2026: historia.py admite réplicas de hasta 15 palabras
            tope = max(tope, 15)
        if e.get("e") != "cierre" and palabras(e["v"]) > tope + 4:
            m.append(f"réplica de {e.get('h')} de {palabras(e['v'])} palabras (tope {tope}); el Guionista debe recortarla")
            break
    return m


def validar_bucle(g, escenas, titulos, slugs, difs):
    m = BU.validar({**g, "escenas": escenas})
    if norm(str(g.get("titulo_fijo") or "")).strip() in titulos:
        m.append(f"duplicado: ya hay un episodio con el título «{g.get('titulo_fijo')}»")
    if slug_base(g.get("slug", "")) in slugs:
        m.append(f"duplicado: ya existe un episodio «{slug_base(g.get('slug', ''))}»")
    voz = norm(" ".join(e["v"] for e in escenas))
    m += [f"palabra que la voz dice mal: «{w}»" for w in difs if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", voz)]
    if g.get("set") not in {"salon3d", "cocina3d", "dormitorio3d", "bano3d", "pasillo3d", "portal", "terraza", "bar", "calle"}:
        m.append(f"set inválido: {g.get('set')!r}")
    return m + TEL.validar(escenas)


# ---------------------------------------------------------------- textos
def frase(s):
    s = str(s).strip()
    return s[:1].upper() + s[1:].lower() if s.isupper() else s


def sin_punto(s):
    return str(s).strip().rstrip(".")


SUSCRIPCION_YT = "Suscríbete y mañana, el siguiente episodio."   # 19/12/2026: el 99,7 % del tiempo de visualización de YouTube es de no suscritos


def linea_suscripcion(av):
    """Línea de la descripción de YouTube: avance del siguiente + petición de suscripción (directiva, «YouTube: ajustes por métricas»)."""
    return f"{sin_punto(av)}. {SUSCRIPCION_YT}\n" if str(av or "").strip() else f"{SUSCRIPCION_YT}\n"


def titulo_youtube(tf, emoji):
    base = frase(tf).rstrip(".")
    pal = base.split()
    while len(" ".join(pal)) > 45 and len(pal) > 3:
        pal.pop()
    return f"{' '.join(pal)} {emoji} #Shorts"


def con_quien(q):
    """«a ese de tu casa…» -> «ese de tu casa…»; «al vecino…» -> «el vecino…» (para «Compártelo con …»)."""
    return "el " + q[3:] if q.startswith("al ") else q[2:] if q.startswith("a ") else q


def pregunta_cifra(g):
    p = str(g.get("promesa") or "").strip()
    if p.startswith("¿") and p.endswith("?"):
        return f"{p} Contesta con una palabra."
    return "¿Te ha pasado algo parecido? Cuéntalo con un número del uno al diez."


def fuentes_caso(g):
    """v7 (V1): el caso real adaptado queda citado en `_fuentes` (caso_id de equipo/casos_reales.md + tipo de fuente) para que Calidad lo vea."""
    n = g.get("noticia")   # 19/12/2026: sketch a partir de una noticia real
    if isinstance(n, dict) and n.get("url"):
        return [f"noticia real: «{n.get('titular')}» ({n.get('fuente')}, {n.get('pais')}, {n.get('fecha')}) {n.get('url')}"]
    cr = g.get("caso_real")
    if isinstance(cr, dict) and cr.get("caso_id"):
        return [f"caso_real {cr['caso_id']} (equipo/casos_reales.md): {str(cr.get('tipo_fuente') or '').strip()}"]
    return []


def comprobado_caso(g):
    n = g.get("noticia")
    if isinstance(n, dict) and n.get("url"):
        return (f"Sketch de humor de ficción a partir de la noticia real «{n.get('titular')}» ({n.get('fuente')}, {n.get('fecha')}, {n.get('url')}). "
                f"Cifra real citada: {n.get('dato') or 'ninguna'}. Personajes y situación inventados.")
    cr = g.get("caso_real")
    if isinstance(cr, dict) and cr.get("caso_id"):
        return (f"Episodio de humor de ficción que adapta el caso real {cr['caso_id']} (equipo/casos_reales.md), anonimizado: "
                f"{str(cr.get('resumen') or '').strip()} Sin cifras ni datos verificables añadidos; el giro es de ficción.")
    return "Episodio de humor sin cifras verificables; el giro es de ficción."


def comentario_fijado(g, q):
    """v7: pregunta existencial de Sindy + «¿Quién es tu favorito?» (el cebo del comentario fijado)."""
    if g.get("juego"):   # 19/12/2026: sketch sin pregunta final
        return "¿Os ha pasado algo parecido? Contadlo aquí abajo 👇 ¿Y quién ha estado mejor?"
    pf = FS.final_de(g)
    if pf and pf["texto"]:   # 10/12/2026: final nuevo (como el piloto 903)
        return f"El Jambo pregunta: «{pf['texto']}» Neo ya se ha quedado sin créditos de uso. ¿Y tú, qué responderías? ¿Quién es tu favorito?"
    pe = g.get("pregunta_existencial")
    if isinstance(pe, dict) and str(pe.get("texto") or "").strip():
        return f"{str(pe['texto']).strip()} Neo dice que no tiene datos. ¿Y tú? ¿Quién es tu favorito?"
    return f"{q} Episodio nuevo cada día en @neogestlab"


def avance(g, siguiente_titulo):
    a = str(g.get("avance_siguiente") or "").strip()
    if a:
        return a if a.lower().startswith("siguiente") else f"Siguiente: {sin_punto(a)}"
    return (f"Siguiente: {sin_punto(frase(siguiente_titulo)).lower()}" if siguiente_titulo
            else "Siguiente: otro lío en casa de Rosa. Episodio nuevo cada día en @neogestlab")


def linea_sigue(g, siguiente_titulo):
    """04/12/2026: petición de seguir (Playbook: «Follow for…» 1,12× frente a «comenta» 1,00×; el 98 % del alcance es de no seguidores)."""
    a = sin_punto(avance(g, siguiente_titulo))
    return a + "." if "@neogestlab" in a else f"{a}. Sigue @neogestlab para no perdértelo."


def construir_post(g, escenas, nnn, cuando, siguiente_titulo):
    a = AMBITO.get(g.get("ambito"), AMBITO["casa"])
    quien, tag, emoji, etiquetas = a
    tf = str(g["titulo_fijo"]).strip()
    q = pregunta_cifra(g)
    linea1 = frase(tf)
    texto = "\n".join([
        linea1,
        f"Mándaselo {quien}.",
        q,
        linea_sigue(g, siguiente_titulo),
        f"{tag} #humornegro #serieeljambo",
        f"{CIERRE} → {URL_SOLICITAR.format(red='instagram')}",
        AVISO_IA,
        "",
        musica_txt(nnn),
    ])
    resumen = sin_punto(g.get("resumen") or linea1)
    return {
        "tipo": "reel",
        "compartir_en_feed": True,
        "prueba_no_seguidores": False,
        "formato": "Serie El Jambo",
        "publico": "barrio",
        "portada_ms": 0,
        "monetizacion": {
            "objetivo": "visita_perfil",
            "oferta": "catálogo en neogestlab.com (texto del post)",
            "paso_embudo": "alcance → visita al perfil → web",
        },
        "musica": credito_musica(nnn),
        "musica_atribucion_requerida": True,
        "motor": "estudio-actions",
        "motor_voz": "voz_disenada",
        "texto": texto,
        "cuando": cuando.isoformat(timespec="seconds"),
        "formula": "El Jambo que sabe v5.3",
        "_fuentes": fuentes_caso(g),
        "_comprobado": comprobado_caso(g),
        "comentario_fijado": comentario_fijado(g, q),
        "comentario": str(g.get("comentario") or "").strip(),
        "avance_siguiente": avance(g, siguiente_titulo),
        "youtube": {
            "titulo": titulo_youtube(tf, emoji),
            "descripcion": f"Humor negro de ficción: {resumen}. {CIERRE}: {URL_SOLICITAR.format(red='youtube')}\n{linea_suscripcion(avance(g, siguiente_titulo))}Web: neogestlab.com\nBy Neogest Lab",
            "etiquetas": etiquetas,
        },
        "facebook": {
            "texto": f"{linea1}\nCompártelo con {con_quien(quien)} 😂\n{q}",
            "comentario": f"{CIERRE} → {URL_SOLICITAR.format(red='facebook')}",
        },
        **({"capitulo": g["capitulo"]} if isinstance(g.get("capitulo"), int) else {}),
        **({"titulo_capitulo": str(g["titulo_capitulo"]).strip()} if str(g.get("titulo_capitulo") or "").strip() else {}),
        **({"gancho_favorito": str(g["gancho_favorito"]).strip()} if str(g.get("gancho_favorito") or "").strip() else {}),
        "renderizado": False,
        "_nota_creador": "Montado por herramientas/montar_episodio.py (sin LLM); el vídeo lo renderiza render_episodios.yml (motor estudio-actions).",
    }


def validar_sabias_que(g, escenas, titulos, slugs, difs):
    """«¿Sabías que?» (guion con formato:"sabias_que"): el hecho del banco verificado manda. Sin hecho verificado con fuentes no se monta pieza."""
    hecho = next((h for h in FS.cargar_hechos() if h.get("id") == g.get("hecho_id")), None)
    m = []
    if not escenas:
        return ["sin escenas"]
    if hecho is None:
        return [f"hecho_id {g.get('hecho_id')!r} no está en equipo/sabias_que_hechos.json: sin dato verificado no hay pieza (cero invención)"]
    m.extend(FS.validar_sabias_que({**g, "escenas": escenas}, hecho, titulos))
    m.extend(TEL.validar(escenas))
    if slug_base(g.get("slug", "")) in slugs:
        m.append(f"duplicado: ya existe una pieza «{slug_base(g.get('slug', ''))}»")
    voz = norm(" ".join(e["v"] for e in escenas))
    for w in difs:
        if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", voz):
            m.append(f"palabra que la voz dice mal: «{w}» (equipo/voz_palabras_dificiles.json)")
    fuentes = [str(f).strip() for f in g.get("_fuentes") or [] if str(f).strip()]
    if len(fuentes) < 2 or fuentes != [str(f).strip() for f in hecho.get("fuentes") or [] if str(f).strip()]:
        m.append("_fuentes del guion no coinciden con las del hecho verificado (≥ 2): las copia el código, no el modelo")
    return m


def construir_post_sabias_que(g, nnn, cuando, siguiente_titulo):
    """post.json de un «¿Sabías que?», con la forma del piloto 903 (cola/903_piloto_c_sabias_que_chicles/post.json). Las fuentes salen del hecho verificado."""
    tf = str(g["titulo_fijo"]).strip()
    tit = str(g.get("titular_post") or "").strip()
    pf = FS.final_de(g) or {"texto": "", "respuesta_neo": FS.FRASE_NEO_FINAL}
    resumen = sin_punto(g.get("resumen") or tit)
    sig = (f"Siguiente: {sin_punto(frase(siguiente_titulo)).lower()}" if siguiente_titulo
           else "Siguiente: otro lío en casa de Rosa. Episodio nuevo cada día en @neogestlab")
    sigue = sig + "." if "@neogestlab" in sig else f"{sig}. Sigue @neogestlab para no perdértelo."
    q = "¿Qué te ha parecido? Cuéntalo con una palabra."
    texto = "\n".join([
        tit,
        "Mándaselo a alguien que se lo va a creer a la primera.",
        q,
        sigue,
        "#sabiasque #curiosidades #serieeljambo",
        f"{CIERRE} → {URL_SOLICITAR.format(red='instagram')}",
        "Curiosidad real; humor de ficción con personajes inventados. Voz y personajes generados por IA",
        "",
        musica_txt(nnn),
    ])
    # 19/12/2026: título de YouTube = título fijo (≤ 45 caracteres + « #Shorts», sin «¿»), como en los episodios; antes se cortaba a 80 con «…»
    yt_titulo = titulo_youtube(tf, "").replace("  #Shorts", "").replace(" #Shorts", "").strip()
    return {
        "tipo": "reel",
        "compartir_en_feed": True,
        "prueba_no_seguidores": False,
        "formato": "Serie El Jambo — ¿Sabías que?",
        "publico": "barrio",
        "portada_ms": 0,
        "monetizacion": {"objetivo": "visita_perfil", "oferta": "catálogo en neogestlab.com (texto del post)", "paso_embudo": "alcance → visita al perfil → web"},
        "musica": credito_musica(nnn),
        "musica_atribucion_requerida": True,
        "motor": "estudio-actions",
        "motor_voz": "voz_disenada",
        "texto": texto,
        "cuando": cuando.isoformat(timespec="seconds"),
        "formula": "El Jambo que sabe v7 · ¿Sabías que?",
        "_fuentes": list(g.get("_fuentes") or []),
        "comentario": str(g.get("comentario") or "").strip(),
        "_comprobado": f"Dato verificado ({g.get('hecho_id')}): {g.get('hecho_dato', '')} Fuentes: {'; '.join(g.get('_fuentes') or [])}. El humor y los personajes son de ficción.",
        "comentario_fijado": f"El Jambo pregunta: «{pf['texto']}» Neo ya se ha quedado sin créditos de uso. ¿Y tú, qué responderías?",
        "avance_siguiente": sig,
        "youtube": {
            "titulo": f"{yt_titulo} #Shorts",
            "descripcion": f"{tit} {resumen}. {CIERRE}: {URL_SOLICITAR.format(red='youtube')}\n{linea_suscripcion(sig)}Web: neogestlab.com\nBy Neogest Lab",
            "etiquetas": ["sabiasque", "curiosidades", "serieeljambo"],
        },
        "facebook": {"texto": f"{tit}\nCompártelo con alguien que se lo va a creer a la primera.\n{q}",
                     "comentario": f"{CIERRE} → {URL_SOLICITAR.format(red='facebook')}"},
        "gancho_favorito": str(g.get("gancho_favorito") or "").strip() or str((g.get("escenas") or [{}])[0].get("t") or "").strip(),
        "titulo_fijo": tf,
        "renderizado": False,
        "_nota_creador": "Montado por herramientas/montar_episodio.py (sin LLM) desde un guion «¿Sabías que?»; el vídeo lo renderiza render_episodios.yml (motor estudio-actions).",
    }


def duracion_estimada(escenas, pe=None):
    """Estimación gruesa en segundos (calibrada con 539/541: 104-105 palabras ≈ 54-57 s con casa, promo de 3 s y transiciones): 13 s fijos + 0,42 s por palabra."""
    n = sum(palabras(e.get("v") or e.get("t")) for e in escenas)
    if isinstance(pe, dict):
        n += palabras(pe.get("texto")) + palabras(pe.get("respuesta_neo"))
    return 13 + 0.42 * n


def escenas_pregunta(pe):
    """Dos escenas finales (tras el cierre, antes de la promo de 3 s): Sindy suelta la pregunta existencial (plano medio, voz Gemini de Sindy) y Neo contesta en seco."""
    t1, t2 = str(pe["texto"]).strip(), str(pe["respuesta_neo"]).strip()
    return [{"e": "pregunta", "h": "sindy", "v": t1, "t": t1, "emo": "pregunta", "p": ["sindy", "neo"], "plano": "medio"},
            {"e": "pregunta", "h": "neo", "v": t2, "t": t2, "emo": "seco", "p": ["neo", "sindy"], "plano": "medio"}]


def capitulos_usados():
    usados = set()
    for c in ("cola", "publicados", "revision"):
        for p in glob.glob(os.path.join(RAIZ, c, "*jambo*", "guion.json")):
            n = (leer(p, {}) or {}).get("capitulo")
            if isinstance(n, int):
                usados.add(n)
    return usados


def construir_guion(g, escenas):
    out = dict(g)
    out.pop("ajustar", None)
    for k in ("fuente", "generado"):   # pre_entrega (B9) lee los campos sin guion bajo: «gemini» sería «marca ajena»
        if k in out:
            out["_" + k] = out.pop(k)
    pf = FS.final_de(out)
    if pf and pf["texto"]:   # 10/12/2026: final nuevo (el Jambo pregunta, Neo «Sin créditos de uso.»); si no, el antiguo de Sindy (guiones montados antes)
        out["escenas"] = escenas + FS.escenas_final(pf)
    else:
        out["escenas"] = escenas + (escenas_pregunta(out["pregunta_existencial"]) if isinstance(out.get("pregunta_existencial"), dict) and out["pregunta_existencial"].get("texto") else [])
    if not out.get("giro"):
        for e in escenas:
            if e.get("giro"):
                out["giro"] = " ".join(e["v"].split()[:14])
                out["_giro_inferido"] = "tomado del golpe marcado con giro:true"
                break
    return out


def construir_eps(g, escenas, nombre):
    ep = {"slug": nombre, "set": g["set"], "hora": int(g.get("hora") or 19), "moraleja": str(g.get("moraleja") or "").strip(),
          "titulo_fijo": str(g["titulo_fijo"]).strip(),
          "escenas": [{k: e[k] for k in CLAVES_ESCENA if k in e and e[k] not in (None, "")} for e in escenas]}   # `escenas` ya trae las de la pregunta existencial (guion["escenas"])
    if "_sabias_que" not in nombre:   # 25/12/2026 (orden del dueño): los capítulos NUEVOS del Jambo se renderizan con decorados de foto (decorados_reales.py)
        ep["decorados"] = "real"
    if str(g.get("atrezo") or "").strip():   # 27/12/2026: atrezo dibujado en la estancia del capítulo (render/estudio/src/studio/atrezo.js)
        ep["atrezo"] = str(g["atrezo"]).strip()
    if isinstance(g.get("capitulo"), int):   # 30/11/2026: gen_episodios.py los copia al spec y el motor pinta «CAPÍTULO N» + título junto a la casa por fuera
        ep["capitulo"] = g["capitulo"]
        if g.get("titulo_capitulo"):
            ep["titulo_capitulo"] = str(g["titulo_capitulo"]).strip()
    if g.get("formato") == FS.FORMATO_SABIAS_QUE:   # 10/12/2026: la casa justo tras la frase y 0,7 s (gen_episodios.py)
        ep["casa_pos"], ep["casa_dur"] = FS.SABIAS_CASA_POS, FS.SABIAS_CASA_DUR
    if g.get("_bucle"):
        ep["bucle"] = True
        ep.pop("capitulo", None); ep.pop("titulo_capitulo", None)
    if g.get("_guion_v11") or g.get("juego"):   # 19/12/2026: formato sketch: sin plano de casa por fuera a mitad (cortaba la historia tras el primer golpe)
        ep["sin_casa"] = True
    if isinstance(g.get("noticia"), dict) and g["noticia"].get("titular"):   # 19/12/2026: rótulo con el titular real al inicio
        tit = " ".join(str(g["noticia"]["titular"]).split()[:14])
        ep["noticia_titular"] = tit + (f" ({g['noticia'].get('pais')})" if g["noticia"].get("pais") else "")
    if isinstance(g.get("merch"), list):
        ep["merch"] = g["merch"]
    if isinstance(g.get("musica"), dict):
        ep["musica"] = g["musica"]
    return [ep]


# ---------------------------------------------------------------- principal
def pre_entrega(carpeta):
    r = subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "herramientas", "pre_entrega.py"), carpeta],
                       capture_output=True, text=True, timeout=120)
    lineas = (r.stdout or "").splitlines()
    return [l for l in lineas if l.startswith("ERROR")], [l for l in lineas if l.startswith("AVISO")]


def mover(origen, destino_dir, extra=None, dry=False):
    if dry:
        return
    os.makedirs(destino_dir, exist_ok=True)
    if extra:
        d = leer(origen, {}) or {}
        d.update(extra)
        escribir(origen, d)
    shutil.move(origen, os.path.join(destino_dir, os.path.basename(origen)))


def guion_con_padre(g):
    """True si algún golpe del guion lo dice el padre de Rosa (h == «padre»)."""
    if not isinstance(g, dict):
        return False
    return any(isinstance(e, dict) and e.get("h") == "padre" for e in (g.get("escenas") or []))


def main(argv):
    dry = "--dry-run" in argv
    tope = None
    ahora = dt.datetime.now(UTC)
    args, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--max":
            tope = int(argv[i + 1]); i += 1
        elif a == "--ahora":
            ahora = fecha(argv[i + 1]); i += 1
        elif not a.startswith("--"):
            args.append(a)
        i += 1
    ficheros = [os.path.abspath(a) for a in args] or sorted(glob.glob(os.path.join(PENDIENTES, "*.json")))
    if not args:
        # 13/12/2026: los guiones con el padre de Rosa se montan ANTES que los antiguos sin padre (orden estable: dentro de cada grupo, por antigüedad)
        ficheros.sort(key=lambda f: (0 if (leer(f) or {}).get("parte2_de") else 1, 0 if guion_con_padre(leer(f)) else 1))
    if not ficheros:
        print("montar_episodio: no hay guiones en pendientes/")
        return 0

    nombres = nombres_existentes()
    titulos, slugs, difs = titulos_existentes(), slugs_existentes(), dificiles()
    ocup = ocupados()
    plan = cfg_voz = None
    if "--sin-voz" not in argv:
        plan, cfg_voz = plan_voz(ahora)
    # título del siguiente guion pendiente (para «avance_siguiente»)
    cargados = [(f, leer(f)) for f in ficheros]
    montados = 0
    reservados = set()
    cap_reservados = set()
    for k, (f, g) in enumerate(cargados):
        base = os.path.basename(f)
        if tope is not None and montados >= tope:
            break
        if not isinstance(g, dict):
            print(f"DESCARTADO {base}: no es JSON válido")
            mover(f, DESCARTADOS, None, dry)
            continue
        if g.get("_historia") and not CO.aprobado(g):   # 30/12/2026: sin veredicto espera en pendientes/; no se aprueba por defecto
            print(f"ESPERA {base}: todavía no ha pasado la prueba de coherencia (herramientas/coherencia.py)")
            continue
        bucle = bool(g.get("_bucle"))   # 31/12/2026: estructura de bucle (herramientas/bucle45.py)
        if bucle:
            estado, motivo = BU.puerta(g, ahora)
            if estado == "espera":
                print(f"ESPERA {base}: {motivo}")
                continue
            if estado == "veto":
                print(f"DESCARTADO {base}: veto del dueño: {motivo}")
                mover(f, DESCARTADOS, {"_motivo_descarte": f"veto del dueño: {motivo}", "_descartado": ahora.strftime("%Y-%m-%dT%H:%MZ")}, dry)
                continue
        elif (BU.activo() and g.get("formato") != FS.FORMATO_SABIAS_QUE and isinstance(g.get("capitulo"), int)
              and str(g.get("generado") or "") >= BU.CORTE):
            motivo = "estructura anterior: desde el 31/12 todo capítulo lleva gancho, Neo, «¿Sabías que?» y bucle (herramientas/bucle45.py)"
            print(f"DESCARTADO {base}: {motivo}")
            mover(f, DESCARTADOS, {"_motivo_descarte": motivo, "_descartado": ahora.strftime("%Y-%m-%dT%H:%MZ")}, dry)
            continue
        g, motivo_final = FS.migrar_final(g)   # 10/12/2026: borrador con el final antiguo de Sindy → final nuevo (o se descarta si la pregunta no cabe)
        sabias = g.get("formato") == FS.FORMATO_SABIAS_QUE
        escenas, prob = preparar(g)
        if motivo_final:
            prob.append(motivo_final)
        if bucle:
            motivos = prob + validar_bucle(g, escenas, titulos_para(g, titulos), slugs, difs)
        else:
            motivos = prob + (validar_sabias_que(g, escenas, titulos, slugs, difs) if sabias else validar(g, escenas, titulos, slugs, difs))
        if motivos:
            print(f"DESCARTADO {base}: {'; '.join(motivos)}")
            mover(f, DESCARTADOS, {"_motivo_descarte": "; ".join(motivos), "_descartado": ahora.strftime("%Y-%m-%dT%H:%MZ")}, dry)
            continue
        n = siguiente_numero(nombres, reservados)
        nombre = f"{n:03d}_{'sabias_que' if sabias else 'jambo'}_{slug_base(g['slug'])}"[:64].rstrip("_")
        if bucle:
            for e in escenas:   # dos personajes como mucho en plano: solo el seseo del padre
                if e.get("h") == FS.PADRE:
                    e["v"], e["t"] = FS.sesear(e["v"]), FS.sesear(e["t"])
        else:
            FS.normalizar_padre(escenas)         # 10/12/2026: padre de Rosa (seseo solo suyo, pareja en plano, Rosa detrás)
        if not bucle and (g.get("_guion_v11") or g.get("juego")):   # 19/12/2026: en el sketch, quien habla se ve: Rosa sale delante cuando es su réplica
            for e in escenas:
                if isinstance(e, dict) and e.get("h") == "rosa" and isinstance(e.get("cast"), dict):
                    e.pop("cast")
        if not bucle: FS.cabra_auto(nombre, escenas)       # 10/12/2026: la cabra cruza sola, determinista por id; idempotente (gen_episodios.py repite la llamada)
        carpeta = os.path.join(COLA, nombre)
        dem = demanda_voz(plan, cfg_voz, escenas) if plan is not None else {}
        cuando = siguiente_hueco(ahora, ocup, (lambda t, nombre=nombre, dem=dem: plan.admite(nombre, t, dem)) if plan is not None and plan.activo else None,
                                 HUECOS_SABIAS_QUE if sabias else CAD.valor("huecos_rehechos", None) if g.get("rehecho_de") else None)
        retenida = bool(g.get("_retenida"))   # marca «retenida»: se graba y se monta, pero ni ocupa hueco ni se publica (ver marcar_retenida)
        if retenida:
            cuando = ahora + dt.timedelta(days=RETENIDA_DIAS)
        elif plan is not None:
            plan.anadir(nombre, cuando, dem)   # los siguientes del mismo lote ya cuentan con este
        sig = next((x[1].get("titulo_fijo") for x in cargados[k + 1:] if isinstance(x[1], dict) and x[1].get("titulo_fijo")), None)
        avisos = []
        if bucle:
            import canon
            avisos += canon.avisos(g)
        if isinstance(g.get("capitulo"), int) and not sabias:
            usados = capitulos_usados() | cap_reservados
            if g["capitulo"] in usados:
                nuevo = max(usados) + 1
                avisos.append(f"capítulo {g['capitulo']} ya usado: renumerado como {nuevo}")
                g = {**g, "capitulo": nuevo}
            cap_reservados.add(g["capitulo"])
        guion = construir_guion(g, escenas)
        post = construir_post_sabias_que(guion, n, cuando, sig) if sabias else construir_post(guion, escenas, n, cuando, sig)
        est = duracion_estimada(guion["escenas"] if (guion.get("pregunta_existencial") or FS.final_de(guion)) else escenas, None)
        if retenida:
            post["_retenida"] = str(g["_retenida"])
        if g.get("rehecho_de"):
            post["rehecho_de"] = str(g["rehecho_de"])
        if bucle:
            post["_bucle"] = True
        elif est > 68:
            avisos.append(f"duración estimada {est:.0f} s: cerca del tope de 70 s; Calidad la medirá en el render")
        if not guion.get("recuerdo") and not sabias and not bucle:
            avisos.append("falta «recuerdo» en el guion (episodio anterior dicho en una réplica): no se puede inferir")
        if avisos:
            post["_avisos_montaje"] = avisos
        if dry:
            print(f"[dry-run] montaría {nombre}  cuando={post['cuando']}  ({len(escenas)} escenas, {sum(palabras(e['v']) for e in escenas)} palabras)")
        else:
            escribir(os.path.join(carpeta, "guion.json"), guion)
            escribir(os.path.join(carpeta, "eps.json"), construir_eps(guion, guion["escenas"], nombre))   # 1/12/2026: con las escenas de la pregunta existencial (antes se pasaban las del guion SIN ellas y el vídeo no la decía)
            escribir(os.path.join(carpeta, "post.json"), post)
            errores, av = pre_entrega(carpeta)
            for l in av:
                print("  " + l)
            if errores:
                shutil.rmtree(carpeta, ignore_errors=True)
                print(f"DESCARTADO {base}: pre_entrega con ERRORES: " + " | ".join(errores)[:400])
                mover(f, DESCARTADOS, {"_motivo_descarte": "pre_entrega: " + " | ".join(errores)[:600],
                                       "_descartado": ahora.strftime("%Y-%m-%dT%H:%MZ")}, dry)
                continue
            mover(f, PROCESADOS, {"_montado_como": nombre, "_montado": ahora.strftime("%Y-%m-%dT%H:%MZ")}, dry)
            print(f"MONTADO {nombre}  cuando={post['cuando']}")
        if not retenida:
            ocup.append(cuando)
        nombres.append(nombre)
        reservados.add(n)
        titulos.add(norm(g["titulo_fijo"]).strip())
        slugs.add(slug_base(g["slug"]))
        montados += 1
    print(f"montar_episodio: {montados} montados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
