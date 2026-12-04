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

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIONES = os.path.join(RAIZ, "equipo", "guiones_gemini")
PENDIENTES = os.path.join(GUIONES, "pendientes")
PROCESADOS = os.path.join(GUIONES, "procesados")
DESCARTADOS = os.path.join(GUIONES, "descartados")
COLA = os.path.join(RAIZ, "cola")
UTC = dt.timezone.utc

# Huecos de salida (hora de Madrid), orden del dueño 29/11/2026. Mínimo 100 min entre piezas del mismo canal (DIRECTIVA §3).
HUECOS = ["12:40", "14:30", "16:30", "19:40", "21:30"]
MIN_ENTRE_PIEZAS = 100
MARGEN_MIN = 180          # el hueco tiene que quedar a ≥ 3 h: render + Calidad + ciclo
CARPETAS_NUMERO = ["cola", "publicados", "revision", "errores", "descartados"]
CLAVES_ESCENA = ("e", "h", "v", "t", "p", "a", "emo", "plano", "set", "sello", "risas", "risa")   # 30/11/2026: «risa» (v7) = golpe marcado por el guion; «risas» solo en guiones antiguos
URL_SOLICITAR = "https://centro-de-contenido-apps-2f0a3cd6.base44.app/solicitar?app=gestion-integral-7d&src={red}"
CIERRE = "Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso"
AVISO_IA = "Humor negro de ficción; los personajes son inventados. Voz y personajes generados por IA"
MUSICA_TXT = "Música: biblioteca Pixabay de Neogest Studio (licencia de contenido de Pixabay)"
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


def siguiente_hueco(ahora, ocup, aceptar=None):
    """Primer hueco de HUECOS (Madrid) a ≥ MARGEN_MIN de «ahora» y a ≥ MIN_ENTRE_PIEZAS de cualquier pieza ya programada.
    `aceptar(t)` (1/12/2026, capacidad de voz): si se da, el hueco además debe cumplirlo; si ninguno lo cumple en DIAS_VOZ días (p. ej. una voz que
    ninguna clave puede servir) se usa el primer hueco libre sin la condición, como antes: nunca se queda sin hueco por la cuota."""
    dia = madrid(ahora).date()
    primero = None
    for n in range(60):
        for h in HUECOS:
            t = madrid_a_utc(dia, h)
            if (t - ahora).total_seconds() < MARGEN_MIN * 60:
                continue
            if all(abs((t - o).total_seconds()) >= MIN_ENTRE_PIEZAS * 60 for o in ocup):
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
    s = re.sub(r"^jambo_?", "", s)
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
        for p in glob.glob(os.path.join(RAIZ, c, "*jambo*", "guion.json")):
            g = leer(p, {}) or {}
            if g.get("titulo_fijo"):
                t.add(norm(g["titulo_fijo"]).strip())
    return t


def slugs_existentes():
    s = {slug_base(n) for n in nombres_existentes() if "jambo" in n}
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
    if not any(e.get("e") == "remate" and e.get("h") == "neo" for e in escenas):
        m.append("falta el remate de Neo")
    if not any(e.get("h") == "jambo" for e in escenas):
        m.append("Jambo no dice ninguna réplica")
    tf = str(g.get("titulo_fijo") or "")
    if not tf.strip() or palabras(tf) > 10:
        m.append("falta titulo_fijo o pasa de 10 palabras")
    if not g.get("moraleja"):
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
    if g.get("capitulo") is not None or g.get("pregunta_existencial") is not None:   # guion v7
        pe = g.get("pregunta_existencial")
        if not isinstance(pe, dict) or not str(pe.get("texto") or "").strip() or not str(pe.get("respuesta_neo") or "").strip():
            m.append("guion v7 sin pregunta_existencial {texto, respuesta_neo}")
        else:
            if palabras(pe["texto"]) > 28 or "¿" not in pe["texto"] or palabras(pe["respuesta_neo"]) > 8:
                m.append("pregunta_existencial fuera de tope (texto ≤ 28 palabras entre ¿?, respuesta de Neo ≤ 8)")
            if re.search(r"\bmoralej", pe["texto"] + " " + pe["respuesta_neo"], re.I):
                m.append("la palabra «moraleja» aparece en la pregunta existencial")
        if not str(g.get("titulo_capitulo") or "").strip() or len(str(g["titulo_capitulo"]).split()) > 6:
            m.append("guion v7 sin titulo_capitulo (≤ 6 palabras)")
        est = duracion_estimada(escenas, pe)
        if est > 72:
            m.append(f"duración estimada {est:.0f} s (> 72 s): el episodio no puede pasar de 70 s; recorta golpes")
    for e in escenas:
        tope = TOPE_PALABRAS.get(e.get("h"), 14)
        if e.get("e") == "remate":
            tope = max(tope, 20)
        if e.get("e") != "cierre" and palabras(e["v"]) > tope + 4:
            m.append(f"réplica de {e.get('h')} de {palabras(e['v'])} palabras (tope {tope}); el Guionista debe recortarla")
            break
    return m


# ---------------------------------------------------------------- textos
def frase(s):
    s = str(s).strip()
    return s[:1].upper() + s[1:].lower() if s.isupper() else s


def sin_punto(s):
    return str(s).strip().rstrip(".")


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
    cr = g.get("caso_real")
    if isinstance(cr, dict) and cr.get("caso_id"):
        return [f"caso_real {cr['caso_id']} (equipo/casos_reales.md): {str(cr.get('tipo_fuente') or '').strip()}"]
    return []


def comprobado_caso(g):
    cr = g.get("caso_real")
    if isinstance(cr, dict) and cr.get("caso_id"):
        return (f"Episodio de humor de ficción que adapta el caso real {cr['caso_id']} (equipo/casos_reales.md), anonimizado: "
                f"{str(cr.get('resumen') or '').strip()} Sin cifras ni datos verificables añadidos; el giro es de ficción.")
    return "Episodio de humor sin cifras verificables; el giro es de ficción."


def comentario_fijado(g, q):
    """v7: pregunta existencial de Sindy + «¿Quién es tu favorito?» (el cebo del comentario fijado)."""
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
        MUSICA_TXT,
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
            "oferta": "prueba gratuita en /solicitar (texto del post)",
            "paso_embudo": "alcance → visita al perfil → prueba gratuita",
        },
        "musica": {"titulo": "Biblioteca Pixabay de Neogest Studio", "autor": "Pixabay",
                   "licencia": "Licencia de contenido de Pixabay", "archivo": "estudio"},
        "motor": "estudio-actions",
        "motor_voz": "voz_disenada",
        "texto": texto,
        "cuando": cuando.isoformat(timespec="seconds"),
        "formula": "El Jambo que sabe v5.3",
        "_fuentes": fuentes_caso(g),
        "_comprobado": comprobado_caso(g),
        "comentario_fijado": comentario_fijado(g, q),
        "avance_siguiente": avance(g, siguiente_titulo),
        "youtube": {
            "titulo": titulo_youtube(tf, emoji),
            "descripcion": f"Humor negro de ficción: {resumen}. {CIERRE}: {URL_SOLICITAR.format(red='youtube')}\nWeb: neogestlab.com\nBy Neogest Lab",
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
    out["escenas"] = escenas + (escenas_pregunta(out["pregunta_existencial"]) if isinstance(out.get("pregunta_existencial"), dict) and out["pregunta_existencial"].get("texto") else [])
    if not out.get("giro"):
        for e in escenas:
            if e.get("giro"):
                out["giro"] = " ".join(e["v"].split()[:14])
                out["_giro_inferido"] = "tomado del golpe marcado con giro:true"
                break
    return out


def construir_eps(g, escenas, nombre):
    ep = {"slug": nombre, "set": g["set"], "hora": int(g.get("hora") or 19), "moraleja": str(g["moraleja"]).strip(),
          "titulo_fijo": str(g["titulo_fijo"]).strip(),
          "escenas": [{k: e[k] for k in CLAVES_ESCENA if k in e and e[k] not in (None, "")} for e in escenas]}   # `escenas` ya trae las de la pregunta existencial (guion["escenas"])
    if isinstance(g.get("capitulo"), int):   # 30/11/2026: gen_episodios.py los copia al spec y el motor pinta «CAPÍTULO N» + título junto a la casa por fuera
        ep["capitulo"] = g["capitulo"]
        if g.get("titulo_capitulo"):
            ep["titulo_capitulo"] = str(g["titulo_capitulo"]).strip()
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
        escenas, prob = preparar(g)
        motivos = prob + validar(g, escenas, titulos, slugs, difs)
        if motivos:
            print(f"DESCARTADO {base}: {'; '.join(motivos)}")
            mover(f, DESCARTADOS, {"_motivo_descarte": "; ".join(motivos), "_descartado": ahora.strftime("%Y-%m-%dT%H:%MZ")}, dry)
            continue
        n = siguiente_numero(nombres, reservados)
        nombre = f"{n:03d}_jambo_{slug_base(g['slug'])}"[:64].rstrip("_")
        carpeta = os.path.join(COLA, nombre)
        dem = demanda_voz(plan, cfg_voz, escenas) if plan is not None else {}
        cuando = siguiente_hueco(ahora, ocup, (lambda t, nombre=nombre, dem=dem: plan.admite(nombre, t, dem)) if plan is not None and plan.activo else None)
        if plan is not None:
            plan.anadir(nombre, cuando, dem)   # los siguientes del mismo lote ya cuentan con este
        sig = next((x[1].get("titulo_fijo") for x in cargados[k + 1:] if isinstance(x[1], dict) and x[1].get("titulo_fijo")), None)
        avisos = []
        if isinstance(g.get("capitulo"), int):
            usados = capitulos_usados() | cap_reservados
            if g["capitulo"] in usados:
                nuevo = max(usados) + 1
                avisos.append(f"capítulo {g['capitulo']} ya usado: renumerado como {nuevo}")
                g = {**g, "capitulo": nuevo}
            cap_reservados.add(g["capitulo"])
        guion = construir_guion(g, escenas)
        post = construir_post(guion, escenas, n, cuando, sig)
        est = duracion_estimada(guion["escenas"] if guion.get("pregunta_existencial") else escenas, None)
        if est > 68:
            avisos.append(f"duración estimada {est:.0f} s: cerca del tope de 70 s; Calidad la medirá en el render")
        if not guion.get("recuerdo"):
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
