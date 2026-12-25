#!/usr/bin/env python3
"""TRAMA NENE-ROSA-PADRE (orden del dueño 23/12/2026).

«Falta lo del tonteo entre Rosa y el Jambo, con el padre que lo impide; los dos se gustan, pero el padre todo el rato se entromete, es parte de la
trama, y el Jambo poco a poco se irá arreglando su físico; ya no será un pintas a la larga, lo hará por Rosa.»

Antes era una sugerencia del prompt («sutil: nunca el tema del capítulo») que nada comprobaba. Ahora lo decide el código por número de capítulo:
- 1 de cada `cada` capítulos es DE LA TRAMA: hablan el Nene, Rosa y el padre (y Neo), y el juego sale de que el padre se entromete.
- En los demás hay un GUIÑO: una réplica en la que se nota lo suyo.
- El aspecto del Nene mejora por niveles (equipo/guionista_claude/trama_rosa.json): lo cuenta el guion y lo dibuja el motor (spec.aspecto_nene).
Lógica pura, sin red.
"""
import glob
import json
import os
import re

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TRIO = ("jambo", "rosa", "padre")
TACOS = re.compile(r"\b(joder|jodid[oa]s?|hostia\w*|ostia\w*|cono|cojon\w*|cabron\w*|mierda\w*|gilipoll\w*|put[oa]s?|me cago|capull\w*|carajo)\b")
PROTAS = ("jambo", "rosa", "jambo", "padre")


def config():
    with open(os.path.join(RAIZ, "equipo", "guionista_claude", "trama_rosa.json"), encoding="utf-8") as f:
        return json.load(f)


def activa(c):
    return isinstance(c, int) and not isinstance(c, bool) and c >= config()["desde_capitulo"]


def centrado(c):
    k = config()
    return activa(c) and (c - k["desde_capitulo"]) % k["cada"] == 0


def protagonista(c):
    """Protagonista del capítulo de la trama; None si el capítulo no es de la trama (manda la rotación normal)."""
    k = config()
    return PROTAS[(c - k["desde_capitulo"]) // k["cada"] % len(PROTAS)] if centrado(c) else None


def tope_padre(ep):
    """Réplicas máximas del padre en un sketch. ÚNICA definición: la usan el validador (sketch_v11) y el montaje (montar_episodio)."""
    return 4 if ep.get("protagonista") == "padre" else 3 if centrado(ep.get("capitulo")) else 2


def nivel(c):
    """Aspecto del Nene en ese capítulo: 0 = como siempre … 5 = arreglado del todo."""
    return max([a["nivel"] for a in config()["aspecto"] if isinstance(c, int) and c >= a["desde"]], default=0)


def _guiones():
    for patron in ("publicados/*/guion.json", "cola/*/guion.json", "equipo/guiones_gemini/pendientes/*.json"):
        for f in glob.glob(os.path.join(RAIZ, patron)):
            try:
                g = json.load(open(f, encoding="utf-8"))
            except Exception:
                continue
            if isinstance(g, dict) and isinstance(g.get("capitulo"), int):
                yield g


def fase(c):
    """Fase de la historia en ese capítulo. La última («juntos») no empieza hasta que el dueño le ponga capítulo."""
    fs = config()["fases"]
    return ([f for f in fs if f["desde"] and c >= f["desde"]] or fs[:1])[-1]


def nivel_para(capitulo=None):
    """Nivel de un vídeo: el de su capítulo; sin número («¿Sabías que?»), el del último capítulo escrito."""
    if not isinstance(capitulo, int):
        capitulo = max((g["capitulo"] for g in _guiones()), default=0)
    return nivel(capitulo)


def nivel_de(ep):
    """Nivel con el que se dibuja un episodio. Por defecto 0 (lo rehecho y lo que no lleva número no cambia);
    «aspecto_nene» en el episodio manda; el «¿Sabías que?» sigue al último capítulo escrito."""
    if isinstance(ep.get("aspecto_nene"), int):
        return ep["aspecto_nene"]
    if ep.get("rehecho_de"):
        return 0
    if isinstance(ep.get("capitulo"), int):
        return nivel(ep["capitulo"])
    return nivel_para() if "sabias_que" in str(ep.get("slug") or "") else 0


EDUCACION = """EL NENE HABLA MEJOR (25/12/2026, manda sobre «todos hablan mal»): más educado y con menos tacos; con Rosa atento, cuida las palabras y a veces se le escapa el barrio.
Si coinciden los tres, el padre SIEMPRE se mete en medio justo tras el gesto, cada vez de otra forma."""


def pasos_recientes(k=6):
    hechos = sorted((g["capitulo"], g["trama"]["paso"]) for g in _guiones() if isinstance(g.get("trama"), dict) and g["trama"].get("paso"))
    return hechos[-k:]


def bloque(cap0, n):
    asp = {a["nivel"]: a for a in config()["aspecto"]}
    lin = []
    for c in range(cap0, cap0 + n):
        niv = nivel(c)
        como = "el pintas de siempre" if not niv else f"etapa {niv} de 5"
        estrena = f" ESTRENA CAMBIO: {asp[niv]['cambio']}. Él lo niega." if any(a["desde"] == c for a in asp.values()) else ""
        if centrado(c):
            lin.append(f"- Cap. {c}: CAPÍTULO DE LA TRAMA. Hablan solo el Nene, Rosa y el padre (más la moraleja de Neo). La noticia es la excusa: el Nene la usa para acercarse a Rosa, "
                       f"ella le sigue el juego a escondidas y el padre se mete en medio (mínimo 2 réplicas): critica al Nene para que a ella no le guste e intenta impedirlo. Aspecto del Nene: {como}.{estrena}")
        else:
            lin.append(f"- Cap. {c}: GUIÑO. Aspecto del Nene: {como}.{estrena}")
    previos = "\n".join(f"- cap. {c}: {p}" for c, p in pasos_recientes()) or "- (todavía ninguno: este es el primero)"
    return f"""## 4b. LA TRAMA DE FONDO: EL NENE, ROSA Y SU PADRE (OBLIGATORIA, la comprueba el código)
Se gustan los dos y ninguno lo dice. El padre CRITICA AL NENE delante de Rosa para quitárselo de la cabeza (pinta, dinero, negocios). Su verdadero miedo es que ella se vaya con él y quedarse solo: ¿quién se va a ocupar de él? De vez en cuando se le escapa con una pregunta práctica («¿y a mí quién me hase la sena?»), nunca como discurso. El Nene se va arreglando poco a poco, POR ELLA, y nunca lo reconoce.
Cómo se nota: regalo de cartón que ella guarda en el bolso, excusa tonta para verla, Rosa dulce en cuanto el padre se gira, los dos hablando a la vez, el padre mandándola a por algo («Rosa, el bolso») o cobrándole al Nene por mirarla. Con ternura: nunca cursi ni sexual.
MEDIDA, «sutil y poco a poco, pero que se note»: un gesto o una frase que el público pilla y ellos no reconocen. Si alguien lo explica en voz alta, te has pasado; si se puede quitar sin que nadie lo eche de menos, te has quedado corto.
{EDUCACION}
ADÓNDE VA (no lo adelantes): acabarán juntos, pero muy poco a poco. Antes Rosa tiene que madurar y plantarle cara a su padre.
FASE ACTUAL, «{fase(cap0)['nombre']}»: {fase(cap0)['regla']}.
Límites: todavía no se besan ni se declaran. Avanza un pasito respecto a lo anterior y no lo repitas:
{previos}
GUIÑO = una sola réplica, sin salirse del juego, deja ver que se gustan (si no salen, otro lo comenta: «el Nene se ha peinado, que viene Rosa»).
{chr(10).join(lin)}
Rellena en cada sketch "trama": {{"paso": "qué pasa entre ellos en este capítulo, 6-25 palabras", "escena": número de la escena donde se nota (1 = gancho; no vale la moraleja ni el «¿Sabías que…?»)}}.
"""


def _norm(t):
    return str(t or "").lower().translate(str.maketrans("áéíóúü", "aeiouu"))


def validar_trato(ep):
    """Orden del 25/12/2026: el Nene, educado con Rosa (se le puede escapar el barrio una vez) y el padre en medio si coinciden los tres."""
    c, desde = ep.get("capitulo"), config().get("educado_desde")
    if ep.get("rehecho_de") or not desde or not isinstance(c, int) or c < desde:
        return []
    m, esc = [], [e for e in ep.get("escenas") or [] if isinstance(e, dict)]
    bastos = [e for e in esc if e.get("h") == "jambo" and re.search(r"\brosa\b", _norm(e.get("t"))) and TACOS.search(_norm(e.get("t")).replace("ñ", "n"))]
    if len(bastos) > 1:
        m.append("el Nene habla a Rosa con educación (orden del 25/12): como mucho se le escapa el barrio una vez en lo que le dice a ella")
    t = ep.get("trama")
    i = t.get("escena") if isinstance(t, dict) else None
    if {"jambo", "rosa", "padre"} <= {e.get("h") for e in esc} and isinstance(i, int) and 1 <= i <= len(esc):
        if not any(e.get("h") == "padre" for e in esc[i - 1:i + 2]):
            m.append(f"coinciden los tres: el padre tiene que meterse en medio justo en la escena {i} de la trama o en las dos siguientes")
    return m


def validar(ep):
    c = ep.get("capitulo")
    if ep.get("rehecho_de"):
        return []
    previos = validar_trato(ep)
    if not activa(c):
        return previos
    m, esc, t = previos, [e for e in ep.get("escenas") or [] if isinstance(e, dict)], ep.get("trama")
    if not isinstance(t, dict) or not 6 <= len(str(t.get("paso") or "").split()) <= 25:
        return previos + ['falta "trama": {paso (6-25 palabras), escena}: la historia del Nene, Rosa y su padre avanza en todos los capítulos']
    i = t.get("escena")
    if not isinstance(i, int) or isinstance(i, bool) or not 1 <= i <= len(esc) - 2:
        m.append("trama.escena: número de la escena donde se nota (ni la moraleja ni el «¿Sabías que…?»)")
    else:
        e = esc[i - 1]
        txt = _norm(e.get("t"))
        if not ((e.get("h") == "jambo" or re.search(r"\bnene\b", txt)) and (e.get("h") == "rosa" or re.search(r"\brosa\b", txt))):
            m.append(f"trama.escena {i}: en esa réplica tienen que estar los dos (la dice uno y nombra al otro, u otro personaje nombra a los dos)")
    if centrado(c):
        hablan = [e.get("h") for e in esc[:-1] if e.get("h") != "neo"]
        if set(hablan) != set(TRIO):
            m.append("capítulo de la trama: hablan exactamente el Nene, Rosa y el padre (más Neo en la moraleja)")
        if hablan.count("padre") < 2:
            m.append("capítulo de la trama: el padre se entromete al menos en 2 réplicas")
        if ep.get("protagonista") != protagonista(c):
            m.append(f"capítulo de la trama: el protagonista es «{protagonista(c)}»")
    return m
