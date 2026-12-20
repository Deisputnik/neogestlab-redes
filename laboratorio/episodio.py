#!/usr/bin/env python3
"""Laboratorio de Vídeo · modo EPISODIO (El Jambo que sabe) — del encargo del dueño al eps.json, sin tocar cola/ ni nada del flujo.

Uso: python3 laboratorio/episodio.py <payload.json> <eps_salida.json> [<base.spec.json>]
payload: modo (guion|prompt|literal|cambio|spec), texto, spec (episodio editado a mano), titulo, preset{protagonista, set, padre, instrucciones}.

Gemini NO adivina los roles: se reutiliza el prompt del guionista del flujo (herramientas/guionista_gemini.py: biblia de la serie, manual de humor,
reglas de formato, coletillas) y se le añaden las fichas de cada personaje (equipo/personajes/*.md) y el encargo concreto. Solo se LEE: no se
escribe memoria de la serie, ni cola/, ni equipo/. Los avisos del validador del flujo se anotan, no bloquean (el dueño manda sobre su guion).
"""
import copy
import hashlib
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import formato_serie as FS  # noqa: E402
import guionista_gemini as G  # noqa: E402
import montar_episodio as M  # noqa: E402
import protagonista as PR  # noqa: E402

PERSONAJES = {"rosa", "felipe", "sindy", "neo", "jambo", "padre", "conchaqueton", "inspector", "cliente"}
ALIAS = {"concha": "conchaqueton", "concha quetón": "conchaqueton", "conchaquetón": "conchaqueton", "el padre": "padre", "padre de rosa": "padre",
         "el pintas": "jambo", "pintas": "jambo", "piezas": "jambo", "jambo reseco": "jambo", "rosa melano": "rosa", "felipe lotas": "felipe", "sindy entes": "sindy"}


def leer(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _txt(v, n=1500):
    if isinstance(v, (list, tuple)):
        v = " · ".join(str(x).strip() for x in v if str(x).strip())
    return re.sub(r"\s+", " ", str(v or "")).strip()[:n]


def personajes_dueno(p):
    """Lista de controles del dueño (pantalla «Personajes»): {slug, activo, rol, comportamiento, coletillas, nuevo, nombre, aspecto, voz}."""
    out = []
    for q in (p.get("personajes") or [])[:20]:
        if isinstance(q, dict) and re.fullmatch(r"[a-z][a-z0-9_]{1,24}", str(q.get("slug") or "")):
            out.append(q)
    return out


def pausados(p):
    return {q["slug"] for q in personajes_dueno(p) if q.get("activo") is False}


def nuevos(p):
    return [q for q in personajes_dueno(p) if q.get("nuevo") and q.get("activo") is not False]


def fichas(p=None):
    d = os.path.join(RAIZ, "equipo", "personajes")
    ctl = {q["slug"]: q for q in personajes_dueno(p or {})}
    # el archivo de Concha se llama concha.md pero el personaje del motor es «conchaqueton»
    alias = {"concha": "conchaqueton"}
    out = []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.endswith(".md"):
            continue
        base = f[:-3]
        slug = alias.get(base, base)
        q = ctl.get(slug) or ctl.get(base)
        if q and q.get("activo") is False:
            continue                                   # personaje pausado: no se le da ficha, no sale
        with open(os.path.join(d, f), encoding="utf-8") as fh:
            txt = f"### FICHA DE {base.upper()}\n{fh.read()[:3500]}"
        if q and not q.get("nuevo"):
            extra = []
            for k, et in (("rol", "Rol"), ("comportamiento", "Comportamiento"), ("coletillas", "Coletillas")):
                v = _txt(q.get(k))
                if v:
                    extra.append(f"- {et}: {v}")
            if extra:
                txt += ("\n\n## AJUSTES DEL DUEÑO PARA ESTE EPISODIO (PRIORIDAD sobre lo anterior; lo que no se toca sigue como en la ficha)\n" + "\n".join(extra))
        out.append(txt)
    for q in nuevos(p or {}):
        lin = [f"### PERSONAJE NUEVO DEL DUEÑO (id en el guion, campo «h» y «p»: «{q['slug']}»)", f"Nombre: {_txt(q.get('nombre'), 60) or q['slug']}"]
        for k, et in (("rol", "Rol"), ("comportamiento", "Comportamiento"), ("coletillas", "Coletillas")):
            v = _txt(q.get(k))
            if v:
                lin.append(f"{et}: {v}")
        lin.append("Es del reparto SOLO en este episodio. Úsalo con ese id exacto y respeta su rol y sus coletillas.")
        out.append("\n".join(lin))
    return "\n\n".join(out)


def ajustes(p):
    pre = p.get("preset") or {}
    lineas = []
    prot = (pre.get("protagonista") or "").strip().lower()
    if prot:
        lineas.append(f"- El episodio se centra en el personaje «{prot}»: es quien lleva el conflicto; los demás aportan su rol y sus coletillas.")
    if pre.get("set") and not str(pre["set"]).startswith("foto_"):   # un decorado de foto no lo conoce el guionista: se impone después, en el código
        lineas.append(f"- El episodio EMPIEZA en la estancia «{pre['set']}».")
    if pre.get("padre") is False:
        lineas.append("- En este episodio NO sale el padre de Rosa.")
    for slug in sorted(pausados(p)):
        lineas.append(f"- El personaje «{slug}» está PAUSADO: NO sale en este episodio, no habla, no aparece en «p» ni en «cast» y nadie lo nombra como presente.")
    for q in nuevos(p):
        lineas.append(f"- Sale un personaje NUEVO con id «{q['slug']}» ({_txt(q.get('nombre'), 60) or q['slug']}): úsalo en «h» y «p» con ese id exacto. "
                      f"Las réplicas del texto del dueño marcadas «{(_txt(q.get('nombre'), 60) or q['slug']).upper()}:» o «{q['slug'].upper()}:» las dice ÉL (h = «{q['slug']}»), nunca Neo ni otro.")
    if pre.get("instrucciones"):
        lineas.append(f"- Instrucciones de estilo del dueño: {pre['instrucciones']}")
    return "\n".join(lineas) or "- (sin ajustes extra)"


def etiquetas_nuevos(texto, p):
    """«TÍA MARGA:» al inicio de línea pasa a «TIAMARGA:» (el id del personaje nuevo) para que el guionista no la confunda con otro."""
    import unicodedata
    def norm(x):
        return "".join(c for c in unicodedata.normalize("NFD", x) if unicodedata.category(c) != "Mn").lower()
    for q in nuevos(p):
        nombre = _txt(q.get("nombre"), 60)
        if not nombre:
            continue
        pat = re.compile(r"(?im)^(\s*)" + r"\s*".join(re.escape(c) for c in nombre.replace(" ", "")) + r"\s*:")
        # coincide con el nombre sin importar espacios ni mayúsculas; las tildes se comparan tal cual y, si no, vía norma
        texto = pat.sub(lambda m: f"{m.group(1)}{q['slug'].upper()}:", texto)
        lineas = []
        for ln in texto.split("\n"):
            m = re.match(r"^(\s*)([^:\n]{2,40}):", ln)
            if m and norm(m.group(2)).replace(" ", "") == norm(nombre).replace(" ", ""):
                ln = f"{m.group(1)}{q['slug'].upper()}:" + ln[m.end():]
            lineas.append(ln)
        texto = "\n".join(lineas)
    return texto


def bloque_encargo(p):
    extra = ajustes(p)
    if p["modo"] == "guion":
        cuerpo = (
            "El dueño YA HA ESCRITO el guion del capítulo (abajo). RESPETA SUS FRASES: no las reescribas ni cambies su sentido; solo puedes partir una réplica muy larga o "
            "recortarla si supera el límite de palabras. Quien habla suele ir antes de los dos puntos (Rosa:, Jambo:, Neo:…); si no está marcado, repártelo según el rol y la ficha "
            "de cada personaje. Rellena TODO lo demás del esquema (slug, set, hora, moraleja, titulo_fijo, gancho, giro, emo, plano, p, risa, pregunta_final…) siguiendo las reglas. "
            "Si el guion no trae un final de Jambo (pregunta absurda) y Neo («Sin créditos de uso.»), añádelo como indican las reglas. Mantén las coletillas de cada personaje.")
    else:
        cuerpo = ("El dueño pide UN episodio nuevo a partir de la IDEA de abajo. Escríbelo con los roles, las coletillas y el humor de cada personaje según sus fichas y las reglas "
                  "de la serie. No inventes datos reales: si la idea necesita una cifra o un hecho, usa solo lo que traiga la biblia o evítalo.")
    return (
        "\n\n=== ENCARGO DEL DUEÑO PARA ESTE EPISODIO (PRIORIDAD MÁXIMA sobre los temas libres y los casos reales de arriba) ===\n"
        "Devuelve UN solo guion (lista con 1 elemento) en el esquema indicado.\n" + cuerpo + "\nAjustes:\n" + extra +
        "\n\n=== FICHAS DE LOS PERSONAJES (roles, coletillas, voz, origen) ===\n" + fichas(p) +
        "\n\n=== TEXTO DEL DUEÑO ===\n" + etiquetas_nuevos(p["texto"].strip()[:30000], p) + "\n=== FIN ===\n")


def pedir(prompt):
    r = G._llamar_gemini(prompt)
    if isinstance(r, dict):
        r = r.get("guiones") or r.get("episodios") or [r]
    if not isinstance(r, list) or not r or not isinstance(r[0], dict):
        raise SystemExit("ERROR: Gemini no devolvió un episodio utilizable (sin cuota o sin clave). Reintenta en unos minutos.")
    return r[0]


def limpiar_escenas(escenas, permitidos=None, defecto=None):
    """permitidos/defecto: solo en las series propias (el reparto es el de la serie; cualquier otro id pasa a quien habla por defecto)."""
    for e in escenas:
        h = str(e.get("h") or "").strip().lower()
        h = ALIAS.get(h, h)
        if permitidos:
            e["h"] = h if h in permitidos else defecto
            v = str(e.get("v") or e.get("t") or "").strip()
            e["v"], e["t"] = v, str(e.get("t") or v).strip()
            e["p"] = [x for x in (e.get("p") if isinstance(e.get("p"), list) else []) if x in permitidos][:2] or [e["h"]]
            if e["h"] not in e["p"]:
                e["p"][0] = e["h"]
            e.setdefault("risa", False)
            continue
        e["h"] = h if h in PERSONAJES else "neo"
        v = str(e.get("v") or e.get("t") or "").strip()
        e["v"] = v
        e["t"] = str(e.get("t") or v).strip()
        if not isinstance(e.get("p"), list) or not e["p"]:
            e["p"] = [e["h"]]
        e["p"] = [ALIAS.get(str(x).lower(), str(x).lower()) for x in e["p"]]
        e["p"] = [x for x in e["p"] if x in PERSONAJES][:2] or [e["h"]]
        if e["h"] not in e["p"]:
            e["p"][0] = e["h"]
        e.setdefault("risa", False)
    return escenas


def numero(job):
    return 800 + int(hashlib.sha1(job.encode()).hexdigest(), 16) % 100


def hecho_del_dueno(p):
    """«¿Sabías que?»: lo que escribe el dueño ES el dato (él responde de que es verdad). El prompt del flujo solo deja a Neo decir cifras de este dato."""
    return {"id": "lab", "dato": p["texto"].strip()[:1500], "fuentes": []}


def registrar_nuevos(p):
    """Los personajes nuevos del dueño pasan a ser «válidos» para el guionista y los validadores del flujo, SOLO dentro de este proceso (no se modifica ningún archivo)."""
    ids = {q["slug"] for q in nuevos(p)}
    if ids:
        G.PERSONAJES_VALIDOS.update(ids)
        PERSONAJES.update(ids)
        FS.SABIAS_PERSONAJES.update(ids)


def aplicar_personajes(g, p, avisos):
    """Pausados: se quitan del reparto y se descartan sus réplicas. Nuevos: se comprueba que el id es el pedido."""
    pau = pausados(p)
    ids_nuevos = {q["slug"] for q in nuevos(p)}
    if not pau:
        return
    keep = []
    for i, e in enumerate(g.get("escenas") or [], 1):
        if not isinstance(e, dict):
            continue
        if e.get("h") in pau:
            avisos.append(f"escena {i}: la dice «{e['h']}», que está pausado; se descarta la réplica")
            continue
        if isinstance(e.get("p"), list):
            e["p"] = [x for x in e["p"] if x not in pau]
        if isinstance(e.get("cast"), dict):
            e["cast"] = {k: v for k, v in e["cast"].items() if k not in pau}
        keep.append(e)
    if len(keep) < 3:
        raise SystemExit("ERROR: con los personajes pausados el guion se queda sin escenas; reactiva a alguno o cambia la idea.")
    g["escenas"] = keep


# Rasgos del editor completo de personajes nuevos (el motor valida cada valor: render/estudio/src/studio/characters.js · registrarPersonajes)
CLAVES_ASPECTO = ("piel", "camisa", "pelo", "pantalon", "zapatos", "gafas", "calvo", "mujer", "barriga", "bigote", "corbata", "traje", "chaleco", "peinado", "barba", "barbaColor",
                  "sombrero", "sombreroColor", "gafasTipo", "gafasColor", "manchas", "manchasColor", "cejas", "estampado", "estampadoColor", "ojos", "nariz", "narizColor", "iris",
                  "ojeras", "mofletes", "papada", "dientesFaltan", "parpados", "ojosRojos", "parche", "pendientes", "pendientesColor", "lazo", "lazoColor", "auriculares", "mascarilla",
                  "cuello", "cuelloColor", "ropaExtra", "ropaExtraColor", "orejas", "cabeza", "altura", "cara_url")


def extra_en_spec(p):
    """Datos de dibujo y voz de los personajes nuevos, para el motor (solo si el dueño añade alguno)."""
    out = {}
    for q in nuevos(p):
        a = q.get("aspecto") if isinstance(q.get("aspecto"), dict) else {}
        out[q["slug"]] = {"nombre": _txt(q.get("nombre"), 40) or q["slug"], "aspecto": {k: a[k] for k in CLAVES_ASPECTO if k in a and isinstance(a[k], (str, int, float, bool))}, "voz": str(q.get("voz") or "hombre")}
        ve = str(q.get("voz_eleven") or "").strip()   # voz de ElevenLabs elegida por el dueño para el montaje final (id de voz)
        if re.fullmatch(r"[A-Za-z0-9]{15,30}", ve):
            out[q["slug"]]["voz_eleven"] = ve
    return out


# ---------------- SERIES PROPIAS del dueño (laboratorio): temática, tono y reparto propios; nada del universo de «El Jambo que sabe» ----------------
def serie_propia(p):
    s = p.get("serie")
    return s if isinstance(s, dict) and s.get("tipo") == "propia" else None


# Personajes de «El Jambo que sabe» disponibles en CUALQUIER serie propia (ya están dibujados y tienen su voz; en la pantalla Personajes de la serie se pueden pausar o ajustar solo allí).
# Descripciones breves sacadas de sus fichas (equipo/personajes/*.md); los ajustes del dueño en la serie se suman encima.
ORIGINALES_SERIE = {   # 19/12/2026 (orden del dueño: «ponme todos los personajes con su rol existente»): roles vigentes de equipo/guionista_claude/reparto.md
    "jambo": ("El Nene (Jambo Reseco)", "parece el tonto del barrio y es el más listo: sus «negocios» torpes le salen mejor de lo que nadie ve; entra con «¡Qué pasa, loco!»; «Dame algo, por mis hijos»; enamorado de Rosa (sutil); cierra con un «¿Sabías que…?» absurdo pero cierto, en susurro"),
    "rosa": ("Rosa Melano", "muy guapa, un poco pija, llena de complejos; habla escondida detrás de su padre, que la tiene de chacha; le gusta el Nene y lo niega delante del padre (sutil); chilla aguda cuando discute; «¡Cómeme los huevos!» solo al Nene y muy de vez en cuando"),
    "felipe": ("Felipe Lotas", "buenísima persona, enterado que sentencia («Lo vi en Tok Tok») y no sabe decir que no: siempre le toman el pelo; desastre con la tecnología; «Te pido disculpas»"),
    "sindy": ("Sindy Entes", "dice en voz alta lo que nadie se atreve, a la cara y sin filtro; tres dientes menos; siempre con su bolsa de pipas; amiga de Rosa"),
    "padre": ("Padre de Rosa", "unos 60 años, caprichoso y aficionado al dinero, habla con seseo («eso es del corasón»); compra tonterías en «Papazon»; celoso: no deja que el Nene se acerque a Rosa porque teme quedarse solo y sin quien le hace todo (se nota en la actitud); con el Nene se llaman «nene»"),
    "conchaqueton": ("Concha Quetón", "señora mayor, siempre con frío, habla con Ramón (su bolsa de agua caliente); lo deja todo «para la semana que viene» y paga tarde; tierna y dramática"),
    "inspector": ("El Inspector", "el vecino administrador del bloque: calvo, gafas, bigote y corbata; trae la norma, la multa o el trámite y lo aplica al pie de la letra («Normativa, caballero»)"),
    "neo": ("Neo", "la IA de la casa: culta, seca, literal y el único fino; dice la moraleja crítica con un dato real; nunca grita ni dice tacos"),
}


def originales_activos(p):
    pau = pausados(p)
    return [k for k in ORIGINALES_SERIE if k not in pau]


def reparto_serie(p):
    return originales_activos(p) + [q["slug"] for q in nuevos(p)]


def cabecera_serie(p, serie):
    cast = []
    ctl = {q["slug"]: q for q in personajes_dueno(p)}
    for k in originales_activos(p):
        nombre, desc = ORIGINALES_SERIE[k]
        q = ctl.get(k) or {}
        ajuste = "".join(f" {et}: {_txt(q.get(c), 800)}." for c, et in (("rol", "Rol en esta serie"), ("comportamiento", "Comportamiento"), ("coletillas", "Coletillas")) if _txt(q.get(c)))
        cast.append(f"- id «{k}» · {nombre} (personaje de siempre, con su dibujo y su voz): {desc}.{ajuste}")
    for q in nuevos(p):
        cast.append(f"- id «{q['slug']}» · {_txt(q.get('nombre'), 60) or q['slug']}. Rol: {_txt(q.get('rol'), 600) or '(libre)'}. Comportamiento: {_txt(q.get('comportamiento'), 800) or '(libre)'}. Coletillas: {_txt(q.get('coletillas'), 300) or '(ninguna)'}")
    return (
        f"Eres el guionista de la serie de vídeos cortos verticales «{_txt(serie.get('nombre'), 80)}» (Reels, Shorts, TikTok), en español de España.\n"
        f"TEMÁTICA DE LA SERIE: {_txt(serie.get('tematica'), 1500) or '(libre)'}\n"
        f"TONO: {_txt(serie.get('tono'), 600) or 'cercano y con humor'}\n"
        f"REGLAS DE LA SERIE: {_txt(serie.get('reglas'), 1500) or '(ninguna extra)'}\n"
        "REPARTO (usa SOLO estos ids en «h» y «p»; ningún otro personaje existe en esta serie; los de siempre se adaptan a la temática y el tono de ESTA serie, sin traer el universo de «El Jambo que sabe»):\n" + "\n".join(cast) + "\n"
        "Respeta el rol, el comportamiento y las coletillas de cada uno. Sin marcas ajenas, sin personas reales, sin datos ni cifras inventados.\n")


ESQUEMA_SERIE = (
    "Devuelve SOLO un objeto JSON con esta forma: {\"slug\": \"2-4-palabras-sin-espacios\", \"set\": \"salon3d|cocina3d|dormitorio3d|bano3d|pasillo3d|salon2|cocina2|portal|terraza|dormitorio|bar|calle\", "
    "\"hora\": 0-23, \"titulo_fijo\": \"≤ 10 palabras, la situación\", \"moraleja\": \"6-9 palabras, el mensaje final\", "
    "\"escenas\": [{\"e\": \"gancho|gag|remate\", \"h\": \"id de quien habla\", \"emo\": \"normal|grita|enfado|sorpresa|ironia|chulea|cansado|susurra|miedo|llora|rie|seco|pregunta\", "
    "\"t\": \"lo que dice (máx 14 palabras, frases cortas)\", \"p\": [\"ids en plano, máx 2, con quien habla\"], \"plano\": \"general|medio|primerplano\", \"risa\": false}]}. "
    "Entre 7 y 12 escenas. La primera es el gancho: situación reconocible desde el segundo cero, máx 8 palabras. Cada escena empeora o da la vuelta a la anterior; la última remata. "
    "Pon «risa»: true solo en el golpe de humor principal. No uses la palabra «moraleja» dentro de las frases.\n")


def prompt_serie(p, serie):
    pre = p.get("preset") or {}
    extra = f"\nAjustes: {pre['instrucciones']}" if pre.get("instrucciones") else ""
    if p["modo"] == "guion":
        cuerpo = ("El dueño YA HA ESCRITO el guion (abajo). RESPETA SUS FRASES: no las reescribas; solo parte las muy largas. Quien habla va antes de los dos puntos; si no está marcado, "
                  "repártelo según los roles. Rellena el resto del esquema.")
    else:
        cuerpo = "El dueño pide UN episodio nuevo a partir de la IDEA de abajo. Escríbelo con los roles y las coletillas del reparto y el tono de la serie."
    return cabecera_serie(p, serie) + ESQUEMA_SERIE + cuerpo + extra + "\n\n=== TEXTO DEL DUEÑO ===\n" + etiquetas_nuevos(p["texto"].strip()[:30000], p) + "\n=== FIN ===\n"


def episodio_serie(p, job, avisos):
    serie = serie_propia(p)
    ids = reparto_serie(p)
    if not ids:
        raise SystemExit("ERROR: esta serie no tiene personajes activos. Crea o reactiva a alguno en «Personajes» de la serie.")
    g = pedir(prompt_serie(p, serie))
    g["escenas"] = limpiar_escenas(g.get("escenas") or [], set(ids), ([q["slug"] for q in nuevos(p)] or ids)[0])
    if not g["escenas"]:
        raise SystemExit("ERROR: el guion devuelto no trae escenas.")
    G._normalizar_escenas(g["escenas"])
    try:
        G._normalizar_estancias(g, g["escenas"])
    except Exception as e:  # noqa: BLE001
        avisos.append(f"estancias: {e}")
    cierre = _txt(serie.get("cierre"), 200)  # escena "remate" (con el reparto de la serie); "cierre" es la de El Jambo (Felipe + Neo)
    if cierre:
        h = serie.get("cierre_h") if serie.get("cierre_h") in ids else g["escenas"][-1]["h"]
        g["escenas"].append({"e": "remate", "h": h, "t": cierre, "v": cierre, "p": [h], "emo": "normal", "risa": False})
    g.setdefault("set", (serie.get("set") or "salon3d"))
    g["hora"] = int(g.get("hora") or 19)
    g["moraleja"] = _txt(g.get("moraleja"), 120)
    g["titulo_fijo"] = _txt(g.get("titulo_fijo") or p.get("titulo") or g.get("slug") or serie.get("nombre"), 70).upper()
    escenas, prob = M.preparar(g)
    avisos.extend(prob)
    slug = f"{numero(job)}_{re.sub(r'[^a-z0-9]+', '-', str(g.get('slug') or 'lab').lower()).strip('-')[:30] or 'lab'}"
    ep = M.construir_eps(g, escenas, slug)[0]
    ep.pop("capitulo", None)
    ep.pop("titulo_capitulo", None)
    ep["serie_nombre"] = _txt(serie.get("nombre"), 60)
    ep["serie_hashtags"] = re.findall(r"#\w+", str(serie.get("hashtags") or ""))[:6]
    return ep


EMOCIONES = {"normal", "grita", "enfado", "sorpresa", "ironia", "chulea", "cansado", "susurra", "miedo", "llora", "rie", "seco", "pregunta"}
SETS_VALIDOS = {"salon3d", "cocina3d", "dormitorio3d", "bano3d", "pasillo3d", "salon2", "cocina2", "portal", "terraza", "dormitorio", "bar", "calle", "salon", "cocina"}
VOCES_LINEA = {"hombre", "hombre_grave", "mujer", "mujer_joven", "mujer_mayor", "mx_hombre", "mx_mujer", "ar_hombre", "ar_mujer", "co_hombre", "co_mujer", "cl_hombre", "cl_mujer"}

FOTO_RE = re.compile(r"^foto_[a-z0-9]{3,20}$")


def aplicar_decorados(ep, p, avisos):
    """Decorados elegidos por el dueño: los de siempre (SETS_VALIDOS) o sus fotos `foto_<id>` (payload `decorados` = [{slug, url}], las pone la app).
    Lo desconocido no rompe nada: la escena sigue en el decorado anterior. Deja en ep["decorados_foto"] solo las fotos que el episodio usa."""
    fotos = {}
    for d in (p.get("decorados") or [])[:30]:
        if isinstance(d, dict) and re.fullmatch(r"[a-z0-9]{3,20}", str(d.get("slug") or "")) and str(d.get("url") or "").startswith("https://"):
            fotos[d["slug"]] = d["url"]

    def valido(x):
        return x in SETS_VALIDOS or bool(FOTO_RE.match(str(x))) and str(x)[5:] in fotos
    for i, e in enumerate(ep.get("escenas") or [], 1):
        if e.get("set") and not valido(e["set"]):
            avisos.append(f"escena {i}: el decorado «{e['set']}» no existe; sigue el anterior")
            e.pop("set")
    if ep.get("set") and not valido(ep["set"]):
        avisos.append(f"el decorado inicial «{ep['set']}» no existe; se usa el salón")
        ep["set"] = "salon3d"
    usados = {ep.get("set")} | {e.get("set") for e in ep.get("escenas") or []}
    usadas = {x[5:]: fotos[x[5:]] for x in usados if isinstance(x, str) and FOTO_RE.match(x) and x[5:] in fotos}
    if usadas:
        ep["decorados_foto"] = usadas
    else:
        ep.pop("decorados_foto", None)


def episodio_literal(p, job, avisos):
    """TEXTO EXACTO (sin Gemini): las líneas del dueño son las escenas, palabra por palabra. Cada línea trae quién la dice (h), la emoción y, si quiere, la voz (vz).
    Nada se reescribe, se recorta ni se filtra: lo que no cuadra (un personaje que no existe) se avisa y la línea pasa a quien se indique en «h» de la anterior."""
    serie = serie_propia(p)
    permitidos = set(reparto_serie(p)) if serie else None
    if serie and not permitidos:
        raise SystemExit("ERROR: esta serie no tiene personajes activos. Crea o reactiva a alguno en «Personajes» de la serie.")
    lineas = []
    for l in (p.get("lineas") or [])[:80]:
        if not isinstance(l, dict):
            continue
        v = str(l.get("v") or l.get("t") or "").strip()
        if not v:
            continue
        h = str(l.get("h") or "").strip().lower()
        h = ALIAS.get(h, h)
        vz = str(l.get("vz") or "").strip()
        st = str(l.get("set") or "").strip()
        lineas.append({"set": st if (st in SETS_VALIDOS or FOTO_RE.match(st)) else "", "h": h, "v": v, "t": str(l.get("t") or v).strip(), "emo": str(l.get("emo") or "normal").lower() if str(l.get("emo") or "normal").lower() in EMOCIONES else "normal",
                       "vz": vz if vz in VOCES_LINEA else ""})
    if not lineas:
        raise SystemExit("ERROR: no hay ninguna línea con texto.")
    valido = permitidos if permitidos else PERSONAJES
    for i, l in enumerate(lineas, 1):
        if l["h"] not in valido:
            avisos.append(f"línea {i}: «{l['h']}» no está en el reparto; la dice {sorted(valido)[0]}")
            l["h"] = sorted(valido)[0]
    esc = []
    for i, l in enumerate(lineas):
        otro = next((x["h"] for x in reversed(lineas[:i]) if x["h"] != l["h"]), None) or next((x["h"] for x in lineas[i + 1:] if x["h"] != l["h"]), None)
        esc.append({"e": "gancho" if i == 0 else ("remate" if i == len(lineas) - 1 else "gag"), "h": l["h"], "v": l["v"], "t": l["t"], "emo": l["emo"],
                    "p": [l["h"]] + ([otro] if otro else []), "risa": False})
    pre = p.get("preset") or {}
    titulo = _txt(p.get("titulo"), 70) or _txt(lineas[0]["t"], 60)
    g = {"slug": re.sub(r"[^a-z0-9]+", "-", titulo.lower()).strip("-")[:30] or "texto", "set": pre.get("set") if pre.get("set") in SETS_VALIDOS else ((serie or {}).get("set") or "salon3d"),
         "hora": 19, "moraleja": _txt(p.get("moraleja"), 120), "titulo_fijo": titulo.upper(), "escenas": esc}
    if g["set"] not in SETS_VALIDOS:
        g["set"] = "salon3d"
    escenas, prob = M.preparar(g)
    avisos.extend(prob)
    slug = f"{numero(job)}_{g['slug']}"
    ep = M.construir_eps(g, escenas, slug)[0]
    for e, l in zip(ep["escenas"], lineas):      # la voz y el decorado elegidos viajan en la propia escena (construir_eps solo deja pasar sus claves de siempre)
        if l["vz"]:
            e["vz"] = l["vz"]
        if l["set"]:
            e["set"] = l["set"]
    if FOTO_RE.match(str(pre.get("set") or "")):
        ep["set"] = pre["set"]                   # estancia de foto elegida en Ajustes (aplicar_decorados la valida con los decorados del payload)
    if lineas[0]["set"]:                         # el decorado de la primera línea es el del episodio (sin plano de casa de transición al empezar)
        ep["set"] = lineas[0]["set"]
        ep["escenas"][0].pop("set", None)
    ep.pop("capitulo", None)
    ep.pop("titulo_capitulo", None)
    if serie:
        ep["serie_nombre"] = _txt(serie.get("nombre"), 60)
        ep["serie_hashtags"] = re.findall(r"#\w+", str(serie.get("hashtags") or ""))[:6]
    ex = extra_en_spec(p)
    if ex:
        ep["personajes_extra"] = ex
    return ep


def sketch_nuevo(p, job, avisos):
    """FORMATO SKETCH aprobado por el dueño el 19/12/2026 («La bombilla fundida»): las mismas reglas que el guionista del flujo
    (guionista_claude.brief_sketch + reparto + ejemplo), escrito por Gemini a partir de la idea o el guion del dueño. Sale como texto exacto."""
    import guionista_claude as GC
    import sketch_v11 as SK
    ej = json.load(open(os.path.join(RAIZ, "equipo", "guionista_claude", "ejemplo_v11.json"), encoding="utf-8"))
    reparto = open(os.path.join(RAIZ, "equipo", "guionista_claude", "reparto.md"), encoding="utf-8").read()
    if p["modo"] == "guion":
        encargo = ("El dueño YA HA ESCRITO el guion (abajo): RESPETA SUS FRASES y su historia; solo pásalo al esquema (quién habla, emo, set, giro, remate, "
                   "moraleja y absurdo). Si le falta el final (moraleja de Neo y «¿Sabías que…?» del Nene), añádelo.")
    else:
        encargo = "El dueño pide UN sketch a partir de la IDEA de abajo."
    prompt = ("ENCARGO: escribe UN SKETCH de humor de «El Jambo que sabe» (Short vertical de 45-65 s). Devuelve SOLO un objeto JSON con el esquema del ejemplo.\n"
              "La noticia es OPCIONAL aquí: si la idea trae una noticia o una cifra real, ponla en \"noticia\" y la moraleja de Neo dice esa cifra; si no, omite \"noticia\" "
              "y NO inventes cifras reales.\n\n" + GC.brief_sketch() + "\n## REPARTO (solo el carácter de quien sale)\n" + reparto +
              "\n\n«h»: rosa, felipe, sindy, jambo (el Nene), padre, conchaqueton, inspector, neo. «set» de estancia: salon3d, cocina3d, dormitorio3d, bano3d, pasillo3d."
              "\nEJEMPLO VÁLIDO (copia la FORMA, nunca su historia ni sus frases):\n" + json.dumps(ej, ensure_ascii=False) +
              "\n\n=== ENCARGO DEL DUEÑO (PRIORIDAD MÁXIMA) ===\n" + encargo + "\nAjustes:\n" + ajustes(p) + "\n\n=== TEXTO DEL DUEÑO ===\n" + p["texto"].strip()[:30000] + "\n=== FIN ===\n")
    def fallos(g):
        return [m for m in SK.validar(g) if "noticia" not in m and "cifra real" not in m]
    g = pedir(prompt)
    f = fallos(g)
    if f:
        g2 = pedir(prompt + "\n\nTU PRIMERA VERSIÓN FALLABA EN ESTO (corrígelo y devuelve el sketch entero):\n- " + "\n- ".join(f) + "\n" + json.dumps(g, ensure_ascii=False)[:12000])
        f2 = fallos(g2)
        if len(f2) <= len(f):
            g, f = g2, f2
    avisos.extend(f"Sketch: {m}" for m in f[:6])
    esc = [e for e in (g.get("escenas") or []) if isinstance(e, dict) and str(e.get("t") or e.get("v") or "").strip()]
    if not esc:
        raise SystemExit("ERROR: el guion devuelto no trae escenas.")
    q = dict(p, lineas=[{"h": e.get("h"), "v": e.get("t") or e.get("v"), "t": e.get("t") or e.get("v"), "emo": e.get("emo") or "normal", **({"set": e["set"]} if e.get("set") else {})} for e in esc],
             moraleja=g.get("moraleja") or "", titulo=p.get("titulo") or g.get("titulo_fijo") or "")
    ep = episodio_literal(q, job, avisos)
    for e, o in zip(ep["escenas"], esc):   # conserva los tipos del sketch (remate, moraleja, absurdo) para el montaje y el rótulo
        if o.get("e"):
            e["e"] = o["e"]
        if o.get("giro"):
            e["giro"] = True
        if o.get("risa"):
            e["risa"] = True
    ep["sin_casa"] = True     # plano de la casa solo en los cambios de estancia, nunca al principio
    return ep


def episodio_nuevo(p, job, avisos):
    if serie_propia(p):
        ep = episodio_serie(p, job, avisos)
        ex = extra_en_spec(p)
        if ex:
            ep["personajes_extra"] = ex
        return ep
    pre = p.get("preset") or {}
    sabias = pre.get("formato") == "sabias_que"
    hecho = hecho_del_dueno(p) if sabias else None
    if sabias:
        prompt = G._prompt_sabias_que(hecho) + "\n\nAJUSTES DEL DUEÑO (no cambian ninguna regla de arriba):\n" + ajustes(p) + \
            "\n\n=== FICHAS DE LOS PERSONAJES ===\n" + fichas(p)
    elif pre.get("formato") in (None, "", "capitulo") and not (p.get("preset") or {}).get("formato_antiguo"):
        return sketch_nuevo(p, job, avisos)   # 19/12/2026: el capítulo de El Jambo se escribe en el formato sketch aprobado por el dueño
    else:
        prot = str(pre.get("protagonista") or "").strip().lower()
        if prot in PR.ROTACION:   # el protagonista lo fija el código por número de capítulo (biblia, 14/12/2026): se elige un número cuya rotación sea el pedido
            n_fijo = 900 + ((PR.ROTACION.index(prot) - 900) % len(PR.ROTACION))
            G._siguiente_capitulo = lambda n=n_fijo: n
        prompt = G._prompt(1) + bloque_encargo(p)
    g = pedir(prompt)
    g["escenas"] = limpiar_escenas(g.get("escenas") or [])
    if not g["escenas"]:
        raise SystemExit("ERROR: el guion devuelto no trae escenas.")
    aplicar_personajes(g, p, avisos)
    if sabias:
        FS.aplicar_formato_sabias_que(g, hecho)      # formato, casa justo tras la frase (0,7 s) y dato: lo pone el código, no el modelo
    G._normalizar_escenas(g["escenas"])
    try:
        G._normalizar_estancias(g, g["escenas"])
    except Exception as e:  # noqa: BLE001
        avisos.append(f"estancias: {e}")
    if not sabias:
        g["_guion_v9"] = True                         # lo pone el código, como el guionista del flujo: activa las comprobaciones de gancho, hilo y protagonista
        if PR.PROTAGONISTA_ACTIVO:
            g["_guion_v10"] = True
    foto_set = pre.get("set") if FOTO_RE.match(str(pre.get("set") or "")) else ""
    g.setdefault("set", (pre.get("set") if not foto_set else "") or "salon3d")
    g.setdefault("hora", 19)
    g.setdefault("moraleja", "Quien mucho promete, poco cumple.")
    g.setdefault("titulo_fijo", (p.get("titulo") or g.get("slug") or "El Jambo que sabe").upper()[:70])
    try:
        for m in (G._validar_sabias_que(copy.deepcopy(g), hecho) if sabias else G._validar(copy.deepcopy(g))) or []:
            avisos.append(str(m)[:200])
    except Exception as e:  # noqa: BLE001
        avisos.append(f"validador del flujo no aplicable: {str(e)[:120]}")
    escenas, prob = M.preparar(g)                     # misma normalización de escenas que el montaje del flujo
    avisos.extend(prob)
    FS.normalizar_padre(escenas)
    gg = M.construir_guion(g, escenas)                # añade el final de la serie (Jambo pregunta absurda, Neo «Sin créditos de uso.»)
    slug = f"{numero(job)}_{re.sub(r'[^a-z0-9]+', '-', str(g.get('slug') or 'lab').lower()).strip('-')[:30] or 'lab'}"
    ep = M.construir_eps(gg, gg["escenas"], slug)[0]   # trae casa_pos/casa_dur si es «¿Sabías que?»
    if foto_set:
        ep["set"] = foto_set                          # estancia de foto elegida en Ajustes (la valida aplicar_decorados)
    ep.pop("capitulo", None)           # el laboratorio no gasta números de capítulo de la serie: solo si el dueño lo pide en el ajuste
    ep.pop("titulo_capitulo", None)
    ex = extra_en_spec(p)
    if ex:
        ep["personajes_extra"] = ex
    if pausados(p):
        ep["personajes_pausados"] = sorted(pausados(p))
    if not sabias and str(pre.get("capitulo") or "").strip().isdigit():
        ep["capitulo"] = int(pre["capitulo"])
        ep["titulo_capitulo"] = (str(pre.get("titulo_capitulo") or "").strip() or ep.get("titulo_fijo") or "").capitalize()[:80]
    return ep


def episodio_cambio(p, base, avisos):
    cambio = p["texto"].strip()[:4000]
    serie = serie_propia(p)
    if serie:
        prompt = (cabecera_serie(p, serie) + "Tienes el episodio ACTUAL en JSON y un CAMBIO pedido por el dueño. Aplícalo cambiando SOLO lo necesario y devuelve el episodio COMPLETO en el MISMO formato JSON "
                  "(slug, set, hora, moraleja, titulo_fijo, escenas[{e,h,v,t,p,emo,plano,risa}]). `t` es el subtítulo y `v` lo que dice la voz (normalmente iguales). Si cambias quién habla, cambia también `p`.\n\n"
                  "=== EPISODIO ACTUAL ===\n" + json.dumps(base, ensure_ascii=False) + "\n\n=== CAMBIO PEDIDO ===\n" + cambio + "\n")
    else:
      prompt = (
        "Eres el guionista de la serie de humor «El Jambo que sabe». Tienes el episodio ACTUAL en JSON y un CAMBIO pedido por el dueño. Aplícalo cambiando SOLO lo necesario y "
        "devuelve el episodio COMPLETO en el MISMO formato JSON (mismas claves: slug, set, hora, moraleja, titulo_fijo, escenas[{e,h,v,t,p,emo,plano,risa,cast,set,cabra…}]). "
        "Respeta los roles y coletillas de cada personaje, el final (Jambo pregunta absurda y Neo «Sin créditos de uso.») y no toques lo que no se pide. En cada escena `t` es el "
        "subtítulo y `v` lo que dice la voz (normalmente iguales). Si cambias quién habla, cambia también `p`.\n\n=== BIBLIA DE LA SERIE ===\n" + G._biblia_para_guion()[:9000] +
        "\n\n=== FICHAS DE LOS PERSONAJES ===\n" + fichas(p) + "\n\n=== EPISODIO ACTUAL ===\n" + json.dumps(base, ensure_ascii=False) + "\n\n=== CAMBIO PEDIDO ===\n" + cambio + "\n")
    r = G._llamar_gemini(prompt)
    if isinstance(r, list) and r:
        r = r[0]
    if not isinstance(r, dict) or not r.get("escenas"):
        raise SystemExit("ERROR: Gemini no devolvió el episodio retocado (sin cuota o sin clave). Reintenta en unos minutos.")
    ep = {**base, **{k: v for k, v in r.items() if k in ("set", "hora", "moraleja", "titulo_fijo", "escenas", "casa_dur", "musica")}}
    ep["slug"] = base["slug"]
    aplicar_personajes(ep, p, avisos)
    ex = extra_en_spec(p)
    if ex:
        ep["personajes_extra"] = ex
    if pausados(p):
        ep["personajes_pausados"] = sorted(pausados(p))
    return ep


def main():
    p = leer(sys.argv[1])
    salida = sys.argv[2]
    job = os.environ.get("JOB", "lab0000")
    registrar_nuevos(p)
    avisos = []
    base = leer(sys.argv[3]) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else None
    modo = p["modo"]
    if modo == "spec":
        ep = p["spec"]
        ep["slug"] = (base or {}).get("slug") or ep.get("slug") or f"{numero(job)}_lab"
        if isinstance(p.get("personajes"), list):   # el dueño pudo cambiar el aspecto/voz de un personaje nuevo después de crear el vídeo: manda lo vigente
            ex = extra_en_spec(p)
            if ex:
                ep["personajes_extra"] = ex
            else:
                ep.pop("personajes_extra", None)
    elif modo == "cambio":
        if not base:
            raise SystemExit("ERROR: falta la versión base para aplicar el cambio.")
        ep = episodio_cambio(p, base, avisos)
    elif modo == "literal":
        ep = episodio_literal(p, job, avisos)
    else:
        ep = episodio_nuevo(p, job, avisos)
    if modo != "spec":
        limpiar_escenas(ep["escenas"])
        FS.normalizar_padre(ep["escenas"])
    else:
        limpiar_escenas(ep["escenas"])   # edición a mano: el guion ya viene montado (con su final), se pasa tal cual
    aplicar_decorados(ep, p, avisos)
    vl = [{"h": e.get("h"), "v": e.get("v") or e.get("t") or "", "vz": e["vz"]} for e in ep["escenas"] if e.get("vz") in VOCES_LINEA]
    if vl:                                  # voces elegidas a mano por línea: solo las dice el borrador (voces gratuitas); el definitivo usa ElevenLabs
        ep["voces_linea"] = vl
        if p.get("definitivo"):
            avisos.append("Las voces elegidas por línea solo suenan en el borrador; el definitivo usa las voces de ElevenLabs.")
    else:
        ep.pop("voces_linea", None)
    if not str(ep["slug"])[:3].isdigit():
        ep["slug"] = f"{numero(job)}_{ep['slug']}"
    if (p.get("preset") or {}).get("calidad") == "mejorada":   # dibujo mejorado (luz, borde de luz, sombra): solo el laboratorio lo pide; el flujo no
        ep["calidad_dibujo"] = "mejorada"
    else:
        ep.pop("calidad_dibujo", None)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump([ep], f, ensure_ascii=False, indent=2)
    with open(salida + ".avisos.json", "w", encoding="utf-8") as f:
        json.dump(avisos, f, ensure_ascii=False)
    print(f"eps.json listo: {ep['slug']} · {len(ep['escenas'])} escenas · avisos: {len(avisos)}")


if __name__ == "__main__":
    main()
