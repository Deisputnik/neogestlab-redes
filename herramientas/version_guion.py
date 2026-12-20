#!/usr/bin/env python3
"""Criterio ÚNICO para distinguir un guion de El Jambo «v7» (biblia v7, PR #58, 30/11/2026) de uno ANTIGUO.

Lo usan autocritica_gemini.py (borradores), calidad_api.py (Calidad sobre piezas de cola/) y las pruebas. Sin red, sin API.

Un guion es v7 si se cumple CUALQUIERA de estas (en este orden):
  1. lleva algún campo exclusivo de la biblia v7 (V7_CLAVES): lo escribe el Guionista v7, no se puede «colar» sin ellos si es nuevo;
  2. su fecha de generación (`generado` en pendientes/, `_generado` en cola/<id>/guion.json: el Guionista la escribe con la hora real
     de UTC y montar_episodio.py solo le antepone «_») es igual o posterior a V7_CORTE (momento en que se fusionó el PR #58);
  3. no se puede saber su fecha (falta o no se entiende): se trata como v7 (lado estricto; un guion nuevo sin campos v7 NO puede
     pasar por antiguo). Todas las piezas antiguas de cola/ llevan `_generado`.
Solo es ANTIGUO si no lleva campos v7 Y su fecha es anterior al corte.

Uso: python3 herramientas/version_guion.py reevaluar [--aplicar]   (ver `candidatas_reevaluar`).
"""
import datetime
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formato_serie as FS  # noqa: E402  10/12/2026: final nuevo (pregunta_final)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLA = os.path.join(RAIZ, "cola")

# PR #58 fusionado el 30/11/2026 16:57 (hora de Madrid, UTC+1) = 15:57 UTC; el corte se redondea a las 16:00 UTC.
V7_CORTE = "2026-11-30T16:00:00Z"
V7_CLAVES = ("capitulo", "titulo_capitulo", "caso_real", "pregunta_existencial", "pregunta_final", "coletillas", "origen_revelado", "gancho_favorito")
DUROS = "veinte " + "duros"   # coletilla antigua de Jambo (derogada en la biblia v7)
PATRON_MOTIVO_V = re.compile(r"\bV[1-7]\b(?!\.\d)|(?i:biblia\s*v7|caso_id|pregunta\s+existencial|titulo_capitulo|gancho_favorito)")   # «V5» sí; «v5.3» (versión del formato) no


def _fecha(texto):
    """datetime UTC de «2026-11-30T16:00[:00][Z|+01:00]» o None."""
    try:
        t = datetime.datetime.fromisoformat(str(texto).strip().replace("Z", "+00:00"))
    except Exception:
        return None
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def fecha_generado(guion):
    return (guion or {}).get("_generado") or (guion or {}).get("generado")


def es_v7(guion):
    """True si el guion (dict de pendientes/ o de cola/<id>/guion.json) es de la biblia v7. Ver cabecera del módulo."""
    if not isinstance(guion, dict):
        return True   # sin guion legible no hay base para eximir
    if any(k in guion for k in V7_CLAVES):
        return True
    f = _fecha(fecha_generado(guion))
    return f is None or f >= _fecha(V7_CORTE)


def _palabras(s):
    return len(re.findall(r"\w+", str(s or ""), re.UNICODE))


def _norm(s):
    t = str(s or "").lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u")):
        t = t.replace(a, b)
    return " ".join(re.sub(r"[^a-z0-9ñ ]+", " ", t).split())


def comprobaciones_guion(ep):
    """Comprobaciones mecánicas V1-V7 sobre un guion v7 (de pendientes/ o cola/<id>/guion.json). Para un guion antiguo, []."""
    if not es_v7(ep):
        return []
    m = []
    esc = ep.get("escenas") or []
    texto = " ".join(str(e.get("t", "")) for e in esc).lower()
    if not str(ep.get("titulo_capitulo") or "").strip() or len(str(ep.get("titulo_capitulo")).split()) > 6:
        m.append("V7 CAPITULO: falta titulo_capitulo o pasa de 6 palabras")
    if not isinstance(ep.get("caso_real"), dict) or not ep["caso_real"].get("caso_id"):
        m.append("V7 CASO REAL: falta caso_real con caso_id verificado (equipo/casos_reales.md)")
    pq = FS.final_de(ep) or ep.get("pregunta_existencial")   # 10/12/2026: final nuevo (pregunta_final) o antiguo (pregunta_existencial)
    if not isinstance(pq, dict) or not str(pq.get("texto") or "").strip() or not str(pq.get("respuesta_neo") or "").strip():
        m.append("V7 PREGUNTA: falta pregunta_final (o pregunta_existencial antigua) con texto y respuesta_neo")
    if not str(ep.get("avance_siguiente") or "").strip():
        m.append("V7 AVANCE: falta avance_siguiente (gancho del siguiente capitulo)")
    gf = ep.get("gancho_favorito")
    if not isinstance(gf, str) or not 5 <= _palabras(gf) <= 30:
        m.append("V7 FAVORITO: falta gancho_favorito (pregunta de 6-30 palabras para elegir personaje preferido)")
    if DUROS in texto:
        m.append("V7 COLETILLA: sigue la coletilla antigua de los duros; la vigente es «Dame algo, por mis hijos»")
    marcadas = [e for e in esc if e.get("risa") is True]
    if not 1 <= len(marcadas) <= 3:
        m.append("V7 RISAS: debe haber entre 1 y 3 escenas con risa:true (hay %d)" % len(marcadas))
    if any("risas" in e for e in esc):
        m.append("V7 RISAS: el campo antiguo «risas» no vale; usa risa:true solo en los golpes")
    sin_pq = [i + 1 for i, e in enumerate(esc) if e.get("e") in ("gag", "remate") and len(str(e.get("por_que_hace_gracia") or "").split()) < 5]
    if sin_pq:
        m.append("V7 EXPLICACION: golpes sin por_que_hace_gracia razonado (escenas %s): si no sabes explicar por que hace gracia, no la tiene" % sin_pq)
    return m


def es_sketch(guion):
    g = guion or {}
    return bool(g.get("_guion_v11") or (g.get("juego") and (g.get("noticia") or g.get("rehecho_de") or any((e or {}).get("e") in ("moraleja", "absurdo") for e in g.get("escenas") or []))))


def comprobaciones_pieza(guion, eps=None, post=None):
    """Lo anterior más lo que debe llevar la pieza MONTADA de cola/<id>/ (guion.json + eps.json + post.json). [] si el guion es antiguo.
    Es lo que Calidad recibe como «comprobación mecánica» y lo que hace BLOQUEANTE para una pieza v7."""
    if not es_v7(guion):
        return []
    if es_sketch(guion):   # 20/12/2026: el formato SKETCH aprobado por el dueño el 19/12 tiene su propio validador (sketch_v11): sin caso_real, avance, favorito ni coletilla fija
        return []
    m = comprobaciones_guion(guion or {})
    voz = _norm(" ".join(str(e.get("v") or e.get("t") or "") for e in (guion or {}).get("escenas") or []))
    if "dame algo por mis hijos" not in voz:
        m.append("V6 COLETILLA: Jambo no dice «Dame algo, por mis hijos» en la voz del guion")
    if re.search(r"dame algo(?! por mis hijos)", voz):
        m.append("V6 COLETILLA: queda un «Dame algo» sin «por mis hijos» (coletilla antigua)")
    if isinstance(eps, list) and eps and isinstance(eps[0], dict):
        e0 = eps[0]
        if not isinstance(e0.get("capitulo"), int):
            m.append("V5 eps.json sin capitulo")
        if not str(e0.get("titulo_capitulo") or "").strip():
            m.append("V5 eps.json sin titulo_capitulo")
        ees = e0.get("escenas") or []
        if not 1 <= sum(1 for e in ees if e.get("risa") is True) <= 3:
            m.append("V4 eps.json: debe haber entre 1 y 3 escenas con risa:true")
        pq = FS.final_de(guion or {}) or (guion or {}).get("pregunta_existencial")
        if isinstance(pq, dict) and not any(e.get("e") == "pregunta" for e in ees):
            m.append("V2 eps.json sin las escenas del final (pregunta y respuesta de Neo): el vídeo no las diría")
    if isinstance(post, dict):
        cid = ((guion or {}).get("caso_real") or {}).get("caso_id") if isinstance((guion or {}).get("caso_real"), dict) else None
        if cid and cid not in json.dumps(post.get("_fuentes") or [], ensure_ascii=False):
            m.append("V1 post.json: _fuentes no cita el caso_id %s" % cid)
        if not str(post.get("avance_siguiente") or "").strip() or not str(post.get("comentario_fijado") or "").strip():
            m.append("V5 post.json sin avance_siguiente o comentario_fijado")
    return m


def motivos_v(motivos):
    """Los motivos de una lista que citan los bloques V1-V7 / biblia v7."""
    return [x for x in (motivos or []) if PATRON_MOTIVO_V.search(str(x))]


def politica_version(datos, guion, faltas, intentos):
    """Aplica al veredicto del modelo (datos de escribir_calidad) el criterio por versión. Devuelve (accion, datos, mensaje):
      "ok"        escribir tal cual;
      "forzar"    pieza v7 con faltas mecánicas: nunca aprobada (aprobado=false, nota ≤ 89, faltas añadidas a motivos);
      "reintentar" pieza ANTIGUA con motivos V1-V7: el modelo debe rehacer el veredicto sin ellos (mensaje de error para el tool_result);
      "omitir"    pieza antigua, el modelo insiste tras 2 reintentos y no queda ningún motivo válido: no se escribe (se reevalúa en la siguiente pasada)."""
    datos = dict(datos)
    if es_v7(guion):
        if faltas and (datos.get("aprobado") or int(datos.get("nota", 0)) >= 90):
            datos["aprobado"] = False
            datos["nota"] = min(int(datos.get("nota", 0)), 89)
            ya = " ".join(str(x) for x in datos.get("motivos") or [])
            datos["motivos"] = list(datos.get("motivos") or []) + [f for f in faltas if f not in ya]
            datos.setdefault("como_arreglarlo", "GUIONISTA/MONTAJE: completar los campos de la biblia v7 que faltan (ver motivos).")
            return "forzar", datos, "pieza v7 con faltas mecánicas"
        return "ok", datos, ""
    vs = motivos_v(datos.get("motivos"))
    if not vs and not PATRON_MOTIVO_V.search(str(datos.get("como_arreglarlo") or "")):
        return "ok", datos, ""
    if intentos < 2:
        return "reintentar", datos, (
            "ERROR: esta pieza es ANTIGUA (guion generado antes de la biblia v7, " + str(fecha_generado(guion)) + "): los bloqueos V1-V7 y los campos "
            "capitulo, titulo_capitulo, caso_real/caso_id, pregunta_final/pregunta_existencial, gancho_favorito, risa:true y la coletilla «Dame algo, por mis hijos» "
            "NO SE EXIGEN. Reevalúa con el estándar v10 (audio, LUFS, 45-70 s, cold open, marca, humor, voces…, sin relajar nada de eso) y vuelve a "
            "llamar a escribir_calidad sin citar V1-V7 ni la biblia v7 en motivos ni en como_arreglarlo. Motivos a retirar: " + " | ".join(vs)[:600])
    resto = [x for x in datos.get("motivos") or [] if x not in vs]
    if not resto and not datos.get("aprobado"):
        return "omitir", datos, "pieza antigua rechazada solo por V1-V7"
    datos["motivos"] = resto
    datos["como_arreglarlo"] = "" if PATRON_MOTIVO_V.search(str(datos.get("como_arreglarlo") or "")) else datos.get("como_arreglarlo", "")
    return "ok", datos, ""


def _leer_json(ruta):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def es_episodio_jambo(pid, post):
    return "jambo" in str(pid).lower() and (post or {}).get("tipo") != "recorte"


def rechazo_v_obsoleto(pid, post, guion, cal):
    """True si cal (calidad.json) rechazó una pieza ANTIGUA de El Jambo por motivos V1-V7 (rechazo que el criterio por versión anula)."""
    return bool(cal) and cal.get("aprobado") is False and not cal.get("aprobado_por") and es_episodio_jambo(pid, post) \
        and (not es_v7(guion) or es_sketch(guion)) and bool(motivos_v(cal.get("motivos")))   # 20/12/2026: también los sketches (V1-V7 no les aplica)


def candidatas_reevaluar(ahora=None, cola=COLA):
    """[(pid, motivo)] de piezas de cola/ rechazadas por V1-V7 siendo antiguas, con `cuando` en el futuro (las pasadas no valen la pena)."""
    ahora = ahora or datetime.datetime.now(datetime.timezone.utc)
    out = []
    for p in sorted(glob.glob(os.path.join(cola, "*", "post.json"))):
        d = os.path.dirname(p)
        pid = os.path.basename(d)
        post = _leer_json(p) or {}
        cal = _leer_json(os.path.join(d, "calidad.json"))
        guion = _leer_json(os.path.join(d, "guion.json"))
        if guion is None or not rechazo_v_obsoleto(pid, post, guion, cal):
            continue
        cuando = _fecha(post.get("cuando"))
        if cuando is None or cuando <= ahora:
            continue
        out.append((pid, "nota %s, generado %s, sale %s" % (cal.get("nota"), fecha_generado(guion), post.get("cuando"))))
    return out


def reevaluar(aplicar=False, ahora=None, cola=COLA):
    """Borra el calidad.json de las candidatas (así `piezas_pendientes` y la regla R2 del Controlador las ven «sin nota»), como
    recortes.rescatar. No toca `cuando`, el vídeo ni el post."""
    hechas = []
    for pid, motivo in candidatas_reevaluar(ahora, cola):
        print("%s: %s · %s" % (pid, "REEVALUAR" if aplicar else "reevaluaría", motivo))
        if aplicar:
            os.remove(os.path.join(cola, pid, "calidad.json"))
            hechas.append(pid)
    return hechas


if __name__ == "__main__":
    if sys.argv[1:2] == ["reevaluar"]:
        reevaluar("--aplicar" in sys.argv)
    else:
        print(__doc__)
