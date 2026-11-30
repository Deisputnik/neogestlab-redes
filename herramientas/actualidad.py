#!/usr/bin/env python3
"""ACTUALIDAD (30/11/2026, orden del dueño): trae a los guiones de El Jambo los problemas reales del día a día.

Recoge titulares de fuentes GRATIS (RSS/Atom, solo biblioteca estándar), de los últimos 7 días, y escribe
equipo/actualidad_semana.md (≤ 60 líneas): titular, fuente (URL), fecha, ángulo cómico de casa y ámbito.

Fuentes verificadas desde un runner (30/11/2026): OCU (rss), FACUA (rss), Google Trends ES (rss) y Google Noticias (búsqueda RSS)
acotada por dominio a consumo.gob.es, AESAN, AEMET (avisos), INE (IPC). Las que bloquean a runners (osi.es, incibe.es,
aesan.gob.es directo, facua.org/es/rss.php) se evitan. Cada fuente es opcional: si una falla se sigue con las demás y, si
ninguna responde, se conserva el archivo anterior (nunca se escribe un archivo vacío).

Filtro (función filtrar): se queda con lo útil para comedia de barrio (facturas, suscripciones, citas, vecinos, compras, frío,
Navidad, lotería, paquetería, móviles…) y descarta política de partidos, tragedias/sucesos, personas con nombre propio y
alertas sanitarias. El ángulo cómico es una plantilla por tema (orientativa): NO añade datos; el dato es solo el titular.
Uso: python3 herramientas/actualidad.py [--sin-red]   (--sin-red: no sale a internet)
"""
import datetime as dt
import email.utils
import html
import os
import re
import sys
import urllib.parse
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "equipo", "actualidad_semana.md")
VENTANA_DIAS = 7
MAX_LINEAS = 60
MAX_ITEMS = 11   # 11 ítems x 4 líneas + cabecera ≤ 60
UTC = dt.timezone.utc
UA = "Mozilla/5.0 (compatible; neogestlab-actualidad/1.0)"

GN = "https://news.google.com/rss/search?hl=es&gl=ES&ceid=ES:es&q="
FUENTES = [
    # (nombre, url, oficial = fuente institucional/consumo: no se aplica el filtro de personas)
    ("OCU", "https://www.ocu.org/rss", True),
    ("FACUA", "https://www.facua.org/rss", True),
    ("Google Trends ES", "https://trends.google.com/trending/rss?geo=ES", False),
    ("Consumo (consumo.gob.es)", GN + urllib.parse.quote("site:consumo.gob.es when:7d"), True),
    ("AESAN (etiquetado)", GN + urllib.parse.quote("site:aesan.gob.es when:7d"), True),
    ("AEMET (avisos)", GN + urllib.parse.quote("aviso AEMET frío OR lluvia OR viento OR nieve OR calor when:7d"), False),
    ("INE (IPC)", GN + urllib.parse.quote("site:ine.es IPC OR precios when:14d"), True),
    ("Consumo cotidiano", GN + urllib.parse.quote("factura OR suscripción OR paquetería OR reclamación consumidores when:7d"), False),
]

# ------------------------------------------------------------------ filtro
DESCARTE = re.compile(
    r"\b(pp|psoe|vox|sumar|podemos|erc|junts|pnv|bildu|congreso|senado|moci[oó]n|elecciones|candidat[oa]|ministr[oa]|"
    r"presidente del gobierno|s[aá]nchez|feij[oó]o|ayuso|puigdemont|abascal|diputad[oa]|partido|coalici[oó]n|"
    r"muert[eo]s?|muere\w*|mueren|muri[oó]|fallec\w*|explosi[oó]n\w*|incendi\w*|herid[oa]s?|derrumb\w*|ahogad\w*|asesin\w*|crimen|homicid\w*|cad[aá]ver|v[ií]ctimas?|atentado|terroris\w*|guerra|bomb\w*|"
    r"tiroteo|secuestr\w*|violaci[oó]n|agresi[oó]n|acoso|abus\w*|suicid\w*|apuñal\w*|detenid[oa]s?|arrestad[oa]|juicio|condena\w*|"
    r"fiscal[ií]a|imputad\w*|corrupci[oó]n|naufrag\w*|desaparecid[oa]|ucrania|gaza|israel|rusia|"
    r"c[aá]ncer|salmonella|listeria|botulismo|intoxicaci[oó]n|"
    r"iprix|iprim|exportaci[oó]n|importaci[oó]n|industriales|arca|afip|argentina|m[eé]xico|colombia|chile|per[uú]|"
    r"seminario|jornadas?|convenio|congreso|palomas?)\b", re.I)

# tema -> (regex, ámbito de la serie, ángulo cómico de casa orientativo)
TEMAS = [
    ("luz y gas", r"\b(luz|electricidad|el[eé]ctric\w*|gas|calefacci[oó]n|caldera|pvpc)\b", "dinero_de_casa",
     "Rosa culpa a Felipe de la factura de la luz y Neo demuestra que el termo llevaba encendido desde agosto."),
    ("suscripciones", r"\b(suscripci[oó]n|suscripciones|streaming|plataformas?|renovaci[oó]n autom[aá]tica|permanencia)\b", "compras",
     "Nadie recuerda quién se apuntó a la plataforma; Neo lista los cargos y todos miran al techo."),
    ("facturas y recibos", r"\b(factura\w*|recibos?|cobros?|comisi[oó]n\w*|bancos?|cargos?|tarifas?)\b", "dinero_de_casa",
     "Llega un cargo que nadie reconoce y la casa se convierte en un juicio sumarísimo."),
    ("precios y compra", r"\b(precios?|compra|supermercado|inflaci[oó]n|ipc|cesta|alimentos|aceite|huevos|black friday|rebajas|ofertas?)\b", "compras",
     "Felipe jura que el aceite estaba más barato «en su época»; Neo compara tickets y lo desmiente con calma."),
    ("reclamaciones y consumo", r"\b(reclam\w*|garant[ií]a|devoluci[oó]n|consumidor\w*|cl[aá]usulas?|letra peque[ñn]a|abusiv\w*|estafa\w*|fraude\w*|phishing)\b", "compras",
     "Sindy reclama con la letra pequeña del siglo pasado y Neo le encuentra la cláusula que ella misma firmó."),
    ("paquetería", r"\b(paquet\w*|env[ií]os?|correos|mensajer[ií]a|reparto)\b", "barrio",
     "El paquete lo recoge «el vecino de enfrente» y a partir de ahí nadie sabe nada."),
    ("móviles y tecnología", r"\b(m[oó]vil\w*|tel[eé]fonos?|whatsapp|wifi|fibra|operadoras?|inteligencia artificial|apps?|contrase[ñn]as?)\b", "casa",
     "El móvil de la abuela hace algo raro y el grupo de la familia opina durante tres horas."),
    ("citas y trámites", r"\b(cita previa|citas?|tr[aá]mites?|seguridad social|hacienda|renta|certificado digital|dni|papeleo|centro de salud)\b", "salud_y_citas",
     "La cita previa sale para dentro de seis semanas y Jambo ya la da por perdida."),
    ("vecinos y comunidad", r"\b(vecin\w*|comunidad de propietarios|comunidad de vecinos|portal|ascensor|derrama|ruidos?|obras?|alquiler|casero|inquilin\w*|vivienda)\b", "barrio",
     "Junta de vecinos en el portal: todos echan balones fuera hasta que Neo ordena quién pagó qué."),
    ("frío y tiempo", r"\b(fr[ií]o|nieve|lluvia|temporal|viento|heladas?|aviso (amarillo|naranja)|aemet|temperaturas)\b", "casa",
     "Concha Quetón pide la manta, la estufa y un plazo para pagar la estufa."),
    ("Navidad y lotería", r"\b(navidad|navide[ñn]\w*|loter[ií]a|gordo|d[eé]cimos?|pap[aá] noel|reyes magos|nochebuena|turr[oó]n)\b", "familia",
     "El décimo compartido de la familia y las catorce versiones de quién lo guardó."),
    ("viajes y ocio", r"\b(viajes?|vuelos?|aeropuerto|puente|vacaciones|hoteles?|renfe|carretera|dgt|gasolina|combustibles?)\b", "ocio_y_viajes",
     "El plan del puente: todos opinan, nadie reserva y Neo recalcula la ruta por tercera vez."),
    ("colegio y familia", r"\b(colegio|deberes|ni[ñn]os|extraescolar\w*|abuel[oa]s?|cumplea[ñn]os)\b", "familia",
     "Los deberes de mates los hace Felipe y la nota se la lleva el crío."),
]
TEMAS_C = [(n, re.compile(rx, re.I), amb, ang) for n, rx, amb, ang in TEMAS]
# Pares de palabras capitalizadas que NO son personas
SEGURAS = {"Black", "Friday", "Cyber", "Monday", "Papá", "Noel", "Reyes", "Magos", "Seguridad", "Social", "Navidad", "Lotería", "Nacional",
           "Gordo", "Año", "Nuevo", "Comunidad", "Banco", "España", "Hoja", "Ruta", "Guía", "Cómo", "Cuándo", "Estos", "Estas"}


def _quitar_etiquetas(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", html.unescape(s or "")))).strip()


def _tiene_persona(titulo):
    """True si el titular parece nombrar a una persona: dos palabras capitalizadas seguidas (tras la primera palabra del titular)."""
    resto = " ".join(titulo.split()[1:])
    for m in re.finditer(r"\b([A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,})\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,})\b", resto):
        if m.group(1) in SEGURAS or m.group(2) in SEGURAS:
            continue
        return True
    return False


def _tema(titulo, extra=""):
    """Primer tema cuyo patrón aparezca en el titular; el resumen solo desempata si el titular no encaja en ninguno."""
    for n, rx, amb, ang in TEMAS_C:
        if rx.search(titulo):
            return n, amb, ang
    for n, rx, amb, ang in TEMAS_C:
        if extra and rx.search(extra):
            return n, amb, ang
    return None


def filtrar(item, ahora=None, oficial=False):
    """Devuelve el item enriquecido (tema, ambito, angulo) o None si se descarta.
    item: dict con titulo, url, fecha (datetime con zona), fuente y resumen (opcional)."""
    ahora = ahora or dt.datetime.now(UTC)
    t = (item.get("titulo") or "").strip()
    if not t or not item.get("url"):
        return None
    f = item.get("fecha")
    if not f or f > ahora + dt.timedelta(hours=2) or ahora - f > dt.timedelta(days=VENTANA_DIAS):
        return None
    if DESCARTE.search(t + " " + (item.get("resumen") or "")[:300]):
        return None
    if not oficial and _tiene_persona(t):
        return None
    tm = _tema(t, item.get("resumen") or "")
    if not tm:
        return None
    out = dict(item)
    out["tema"], out["ambito"], out["angulo"] = tm
    return out


# ------------------------------------------------------------------ lectura de fuentes
def _get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/xml, text/xml, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        cuerpo = r.read()
        cs = r.headers.get_content_charset() or "utf-8"
    return cuerpo.decode(cs, "replace")


def _fecha(s):
    s = (s or "").strip()
    if not s:
        return None
    try:
        d = email.utils.parsedate_to_datetime(s)
        return d if d.tzinfo else d.replace(tzinfo=UTC)
    except Exception:
        pass
    try:
        d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=UTC)
    except Exception:
        return None


def _campo(bloque, nombre):
    m = re.search(rf"<{nombre}(?:\s[^>]*)?>(.*?)</{nombre}>", bloque, re.S | re.I)
    if not m:
        return ""
    v = re.sub(r"^\s*<!\[CDATA\[(.*?)\]\]>\s*$", r"\1", m.group(1), flags=re.S)
    return _quitar_etiquetas(v)


def parsear_feed(texto, fuente):
    """RSS 2.0 y Atom con expresiones regulares tolerantes (algunos feeds no son XML válido). Trends: usa el titular de la noticia."""
    items = []
    for b in re.findall(r"<item[ >].*?</item>|<entry[ >].*?</entry>", texto, re.S | re.I):
        titulo = _campo(b, "title")
        enlace = _campo(b, "link")
        if not enlace:
            m = re.search(r'<link[^>]*href="([^"]+)"', b)
            enlace = m.group(1) if m else ""
        fecha = _fecha(_campo(b, "pubDate") or _campo(b, "updated") or _campo(b, "published") or _campo(b, "dc:date"))
        resumen = _campo(b, "description") or _campo(b, "summary")
        nt, nu = _campo(b, "ht:news_item_title"), _campo(b, "ht:news_item_url")
        if nt:   # Google Trends: la búsqueda es una palabra; el titular real es el de la noticia que la explica
            resumen = titulo + ". " + nt
            titulo, enlace = nt, (nu or enlace)
        src = _campo(b, "source")
        if src and titulo.endswith(" - " + src):
            titulo = titulo[: -len(src) - 3]
        items.append({"titulo": titulo, "url": enlace, "fecha": fecha, "fuente": fuente, "resumen": resumen})
    return items


def recoger(sin_red=False):
    todos, estado = [], {}
    for nombre, url, oficial in FUENTES:
        if sin_red:
            estado[nombre] = "omitida"
            continue
        try:
            its = parsear_feed(_get(url), nombre)
            estado[nombre] = f"ok ({len(its)} entradas)"
            for i in its:
                i["_oficial"] = oficial
            todos += its
        except Exception as e:
            estado[nombre] = f"error {type(e).__name__}"
    return todos, estado


def seleccionar(todos, ahora=None):
    vistos, buenos = set(), []
    for i in sorted(todos, key=lambda x: x.get("fecha") or dt.datetime(1970, 1, 1, tzinfo=UTC), reverse=True):
        f = filtrar(i, ahora, i.get("_oficial", False))
        if not f:
            continue
        clave = re.sub(r"\W+", " ", f["titulo"].lower())[:60]
        if clave in vistos:
            continue
        vistos.add(clave)
        buenos.append(f)
    # variedad: como mucho 2 por tema y 3 por fuente, hasta MAX_ITEMS
    por_tema, por_fuente, out = {}, {}, []
    for f in buenos:
        if por_tema.get(f["tema"], 0) >= 2 or por_fuente.get(f["fuente"], 0) >= 3:
            continue
        por_tema[f["tema"]] = por_tema.get(f["tema"], 0) + 1
        por_fuente[f["fuente"]] = por_fuente.get(f["fuente"], 0) + 1
        out.append(f)
        if len(out) >= MAX_ITEMS:
            break
    return out


def escribir(items, estado, ahora=None, salida=None):
    ahora = ahora or dt.datetime.now(UTC)
    L = ["# Actualidad de la semana (ideas para guiones de El Jambo)",
         f"Generado: {ahora.strftime('%d/%m/%Y %H:%M')} UTC · ventana de {VENTANA_DIAS} días · lo escribe `herramientas/actualidad.py` (sin LLM).",
         "Uso: el TITULAR es el único dato; el ángulo es solo una idea. Nunca nombrar personas, partidos, empresas ni tragedias, ni dar cifras como ciertas: se adapta la situación, no el dato.",
         "Fuentes: " + " · ".join(f"{n}: {e.split(' (')[0]}" for n, e in estado.items()), ""]
    if not items:
        L.append("(Esta vez ninguna fuente ha dado titulares útiles: el Guionista tira de situaciones cotidianas de siempre.)")
    for n, i in enumerate(items, 1):
        L += [f"{n}. **{i['titulo'][:160]}**",
              f"   - Fuente: {i['fuente']} · {i['url']} · {i['fecha'].astimezone(UTC).strftime('%d/%m/%Y')}",
              f"   - Ángulo de casa ({i['tema']}): {i['angulo']}",
              f"   - Ámbito: {i['ambito']}"]
    L = L[:MAX_LINEAS]
    ruta = salida or SALIDA
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return L


def main():
    todos, estado = recoger("--sin-red" in sys.argv)
    for n, e in estado.items():
        print(f"  {n}: {e}")
    if not todos and os.path.exists(SALIDA):
        print("Ninguna fuente ha respondido: se conserva el archivo anterior.")
        return 0
    items = seleccionar(todos)
    L = escribir(items, estado)
    print(f"actualidad_semana.md: {len(items)} ítems, {len(L)} líneas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
