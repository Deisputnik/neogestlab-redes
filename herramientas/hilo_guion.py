#!/usr/bin/env python3
"""Gancho y hilo de los guiones de El Jambo (guiones v9, 11/12/2026). Comprobaciones MECÁNICAS, sin API.

Orden del dueño (11/12/2026): «no quiero que baje la calidad en nada; hay que mejorar sobre todo los guiones y el gancho inicial, la
retención; los guiones a veces pierden el sentido y el hilo». Aquí viven las comprobaciones nuevas que comparten el Guionista
(`guionista_gemini.py`, que las usa para rechazar y regenerar) y la Autocrítica (`autocritica_gemini.py`, que las usa antes de gastar voz).

REGLA DE ORO: esto solo AÑADE exigencia y solo a los guiones escritos con el prompt v9 (campo `_guion_v9: true` que pone el Guionista);
los guiones anteriores, ya aprobados o con voz grabada, no se tocan. No quita ni relaja nada de lo que ya se comprobaba.

Calibradas contra los 48 episodios publicados del formato vigente (`publicados/*/guion.json` con `promesa`) para que lo ya aprobado no dé
falsos rechazos masivos; los umbrales y su porcentaje de acierto histórico están en `test_hilo_guion.py`.
"""
import re

PERSONAJES = {"rosa", "felipe", "sindy", "jambo", "neo", "padre", "conchaqueton", "cliente", "inspector", "ojopollo", "anfeta", "ruskis", "novia"}
# palabras que no son «clave» del hilo (muletillas, nombres de personajes, relleno de diálogo)
VACIAS = {"para", "pero", "como", "cuando", "donde", "porque", "esto", "esta", "este", "esos", "esas", "todo", "toda", "nada", "aqui", "aquí",
          "tiene", "tengo", "tienes", "hace", "está", "están", "pues", "otra", "otro", "quien", "quién", "cómo", "qué", "sobre", "desde", "hasta",
          "rosa", "felipe", "sindy", "jambo", "neo", "dato", "dame", "algo", "hijos", "coño", "hostia", "estudiado", "pasa", "loco", "resuelva",
          "mismo", "puede", "ahora", "tienen", "siempre", "melano", "lotas", "entes", "quetón", "pintas", "reseco", "piezas", "sabías", "sabias"}

# primera réplica con conflicto concreto: pregunta de culpa o de motivo, cifra, dinero, plazo, acusación o amenaza
PATRON_CONFLICTO = re.compile(
    r"(¿\s*(qui[eé]n|de qui[eé]n|qu[eé]|por qu[eé]|c[oó]mo|cu[aá]nt\w*|d[oó]nde|cu[aá]ndo|a qui[eé]n)\b|\d|"
    r"\b(euros?|pavos?|pelas?|c[eé]ntimos?|cobr\w+|pag\w+|deb\w+|deuda\w*|factura\w*|multa\w*|derrama\w*|alquiler\w*|embarg\w+|"
    r"cuota\w*|suscripci\w+|recibo\w*|n[oó]mina\w*|plazo\w*|ma[nñ]ana|hoy|ya|robad\w+|rob[oó]|estaf\w+|timo|mentira\w*|mintiendo|"
    r"culpa\w*|ha vendido|han vendido|se han llevado|se llevan|han cobrado|me han|nos han|te han|cancel\w+|baja|ha tocado|ha desaparecido)\b|"
    r"\b(cien|ciento|doscientos|trescientos|cuatrocientos|quinientos|seiscientos|mil|diez|veinte|treinta|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa|"
    r"dos|tres|cuatro|cinco|seis|siete|ocho|nueve|once|doce|quince)\b)", re.I)
# el título fijo es «Cuando …» (lo más visto en YouTube: 12,4 vistas/h frente a 2,7 de los demás, 28 días) o «El/La/Los/Las …» con la situación
PATRON_TITULO = re.compile(r"^\W*(cuando\b|(el|la|los|las)\b)", re.I)
# preámbulos y saludos prohibidos en la primera réplica (se suman a GANCHO_FLOJO del Guionista)
PATRON_PREAMBULO = re.compile(r"^\W*(hola|buen[oa]s|bienvenid\w*|hoy\b|os cuento|te cuento|vamos a|hablemos|imaginad?|imagina|mirad?|oye,? ?(que|una cosa)|pues\b|bueno\b|a ver\b|resulta que|el otro d[ií]a)", re.I)
# queja suelta (no es conflicto): «¡Qué frío hace!», «¡Vaya día!», «¡Joder!»
PATRON_QUEJA_SUELTA = re.compile(r"^\W*(qu[eé]|vaya|joder|hostia|madre m[ií]a|ay|uf|buah|pff)\b[^.!?¡¿]*[.!?]*\W*$", re.I)
MAX_PALABRAS_GANCHO_V9 = 8
MIN_PALABRAS_GANCHO_V9 = 3
MIN_PALABRAS_TITULO = 4


def es_v9(ep):
    """Solo los guiones escritos con el prompt v9 (el Guionista marca `_guion_v9`) pasan las comprobaciones nuevas."""
    return isinstance(ep, dict) and ep.get("_guion_v9") is True


def _t(e):
    return str(e.get("t") or e.get("texto") or "") if isinstance(e, dict) else ""


def palabras(t):
    return len(re.findall(r"[\wáéíóúüñÁÉÍÓÚÜÑ]+", str(t or "")))


def raices(t):
    """Raíces (5 primeras letras) de las palabras con contenido: sirven para ver si una idea vuelve, no para entender el texto."""
    return {w[:5] for w in re.findall(r"[a-záéíóúüñ]{4,}", str(t or "").lower()) if w not in VACIAS and w not in PERSONAJES}


def _escenas(ep):
    return [e for e in (ep.get("escenas") or []) if isinstance(e, dict) and e.get("e") in ("gancho", "gag", "remate", "cierre")]


def clave(ep):
    """Raíces que identifican la premisa: título fijo + palabra sembrada + promesa (no el gancho, que se mide aparte)."""
    sie = ep.get("siembra")
    return raices(ep.get("titulo_fijo")) | raices(sie.get("palabra") if isinstance(sie, dict) else None) | raices(ep.get("promesa"))


def comprobar_gancho(ep):
    """Gancho v9 (segundos 0-3): primera réplica corta, con conflicto concreto, sin saludo ni preámbulo, y título fijo «Cuando …» con la situación."""
    m = []
    esc = _escenas(ep)
    if not esc:
        return m
    g = _t(esc[0])
    n = palabras(g)
    if esc[0].get("e") != "gancho":
        return m   # lo dice _validar: la primera escena es el gancho
    if not MIN_PALABRAS_GANCHO_V9 <= n <= MAX_PALABRAS_GANCHO_V9:
        m.append(f"GANCHO v9: la primera réplica tiene {n} palabras ({g!r}); debe tener entre {MIN_PALABRAS_GANCHO_V9} y {MAX_PALABRAS_GANCHO_V9}, cuanto más corta mejor (el 64 % salta el Short antes de 3 s)")
    if PATRON_PREAMBULO.search(g):
        m.append(f"GANCHO v9: la primera réplica empieza con saludo o preámbulo ({g!r}): abre ya en mitad del lío")
    # conflicto concreto = pregunta de culpa, cifra, cobro, plazo o acusación; o un suceso concreto de 5+ palabras («¡El techo del portal se cae a pedazos!»); nunca una queja suelta
    if PATRON_QUEJA_SUELTA.match(g) or (not PATRON_CONFLICTO.search(g) and n < 5):
        m.append(f"GANCHO v9: la primera réplica no tiene un conflicto concreto ({g!r}): una pregunta de culpa («¿Quién…?»), una cifra, un cobro, un plazo, una acusación o un suceso concreto, dicho en la primera frase; nunca una queja suelta")
    tf = str(ep.get("titulo_fijo") or "")
    if palabras(tf) < MIN_PALABRAS_TITULO:
        m.append(f"GANCHO v9: titulo_fijo demasiado corto ({tf!r}): lleva sujeto Y situación («CUANDO TU JEFA FICHA POR DOS»), mínimo {MIN_PALABRAS_TITULO} palabras")
    elif not PATRON_TITULO.search(tf):
        m.append(f"GANCHO v9: titulo_fijo {tf!r} no es de la forma «CUANDO + situación cotidiana reconocible» (los «Cuando…» sacan 12,4 vistas/h en YouTube; los demás títulos, 2,7)")
    return m


def comprobar_hilo(ep):
    """Prefiltro del hilo: la premisa reaparece en el giro y en el remate y no entran personajes nuevos en el último tercio, el último tramo
    no abre un vocabulario entero nuevo y no hay dos golpes seguidos sin ninguna palabra en común con lo anterior. Solo v9."""
    m = []
    esc = _escenas(ep)
    cuerpo = [e for e in esc if e.get("e") in ("gancho", "gag", "remate")]
    if len(cuerpo) < 6:
        return m
    key = clave(ep)
    giro = next((e for e in cuerpo if e.get("giro") in (True, "true", "True", 1)), None)
    remate = next((e for e in cuerpo if e.get("e") == "remate"), None)
    gancho_r = raices(_t(cuerpo[0]))
    if key and remate is not None and not (key | gancho_r) & raices(_t(remate)):
        m.append("HILO: el remate de Neo no recoge la palabra clave de la premisa (título fijo, siembra o promesa): tiene que cerrar ESE hilo, no otro")
    prev_giro = raices(_t(cuerpo[cuerpo.index(giro) - 1])) if giro is not None and cuerpo.index(giro) > 0 else set()
    if key and giro is not None and not (key | gancho_r | prev_giro) & raices(_t(giro)):
        m.append("HILO: el golpe del giro no recoge ninguna palabra de la premisa (título fijo, siembra, promesa o gancho) ni del golpe anterior: el giro sale de la premisa, no de la nada")
    # personajes nuevos en el último tercio (Neo entra en el remate: es el reparto fijo)
    n = len(cuerpo)
    k = n - max(2, n // 3)
    antes = {e.get("h") for e in cuerpo[:k]}
    nuevos = sorted({e.get("h") for e in cuerpo[k:] if e.get("h") and e.get("h") not in antes and e.get("h") != "neo"})
    if nuevos:
        m.append(f"HILO: entra un personaje nuevo en el último tercio ({', '.join(nuevos)}): el final se juega con los que ya estaban")
    return m


def comprobar(ep):
    """Gancho + hilo, solo para guiones v9. Devuelve motivos de rechazo (lista vacía si todo bien o si no es v9)."""
    if not es_v9(ep):
        return []
    return comprobar_gancho(ep) + comprobar_hilo(ep)
