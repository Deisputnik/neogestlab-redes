#!/usr/bin/env python3
"""REPARAR GUIONES RECHAZADOS (13/12/2026, orden del dueño: «no he visto capítulos nuevos… y que no pase más»).

Problema: la autocrítica (autocritica_gemini.py) mueve a equipo/guiones_gemini/revisar/ los guiones con riesgo de rechazo y ahí se quedaban para siempre
(85 acumulados; los 6 del 13/12, todos con el padre de Rosa, incluidos): sin guiones aprobados no hay capítulos nuevos.

Qué hace: para los guiones de revisar/ (los más nuevos primero, solo v9, máximo MAX_POR_PASADA por pasada y MAX_INTENTOS intentos cada uno)
  1. pide a Gemini el guion corregido con los motivos de la autocrítica y su «arreglo sugerido» (el mismo prompt de corrección del Guionista);
  2. lo pasa por el validador del Guionista (incluido el padre obligatorio) y otra vez por la autocrítica;
  3. si pasa las dos, lo devuelve a pendientes/ (con `_reparado_de_revisar` y la autocrítica nueva) y lo quita de revisar/; si no, se queda en revisar/ con el
     contador `_reparaciones` y los motivos nuevos. Pasados MAX_INTENTOS intentos no se vuelve a tocar.
Solo toca equipo/guiones_gemini/. Uso: python3 herramientas/reparar_guiones.py [--simular]
"""
import copy
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guionista_gemini as G   # noqa: E402
import autocritica_gemini as AC   # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIONES = os.path.join(RAIZ, "equipo", "guiones_gemini")
REVISAR = os.path.join(GUIONES, "revisar")
PENDIENTES = os.path.join(GUIONES, "pendientes")
MAX_POR_PASADA = 4
MAX_INTENTOS = 3
DESDE = "2026-12-12"          # los borradores anteriores están caducados (otros capítulos ya los sustituyeron)
CAMPOS_SOLO_REVISION = ("_autocritica_calidad", "corregido_en_ronda", "fuente", "generado", "_reparaciones", "_reparado_de_revisar")


def candidatos(carpeta=REVISAR):
    """[ruta] de revisar/ aptos para reparar, los más nuevos primero (por nombre AAAA-MM-DD_slug)."""
    try:
        nombres = sorted((n for n in os.listdir(carpeta) if n.endswith(".json") and n[:10] >= DESDE), reverse=True)
    except OSError:
        return []
    out = []
    for n in nombres:
        ruta = os.path.join(carpeta, n)
        try:
            with open(ruta, encoding="utf-8") as fh:
                ep = json.load(fh)
        except Exception:
            continue
        if not isinstance(ep, dict) or ep.get("formato") == "sabias_que" or not ep.get("_guion_v9"):
            continue
        if int(ep.get("_reparaciones") or 0) >= MAX_INTENTOS:
            continue
        out.append(ruta)
    return out


def _motivos_para_gemini(ep):
    ac = ep.get("_autocritica_calidad") or {}
    motivos = list(ac.get("motivos") or [])
    if ac.get("arreglo_sugerido"):
        motivos.append("ARREGLO SUGERIDO POR LA AUTOCRÍTICA: " + str(ac["arreglo_sugerido"]))
    motivos.append("MANTÉN al padre de Rosa: el guion DEBE llevar 1-2 réplicas con \"h\": \"padre\" en golpes de la escalada (nunca gancho, remate ni cierre), "
                   "con seseo y, ante el problema de otro, «eso es del corasón» (nunca «mi corasón»); no las quites al reescribir. Mantén también el capítulo y el resto de la idea.")
    return motivos


def reparar_uno(ruta, llamar_gemini=None, evaluar=None, validar=None, capitulos_usados=None, siguiente_capitulo=None):
    """Devuelve «reparado», «sigue_mal» o «sin_respuesta» y deja los ficheros en su sitio."""
    llamar_gemini = llamar_gemini or G._llamar_gemini
    evaluar = evaluar or (lambda ep: AC.evaluar(ep, os.environ.get("GEMINI_API_KEY", "").strip()))
    validar = validar or G._validar
    capitulos_usados = capitulos_usados or G._capitulos_usados
    siguiente_capitulo = siguiente_capitulo or G._siguiente_capitulo
    with open(ruta, encoding="utf-8") as fh:
        original = json.load(fh)
    intentos = int(original.get("_reparaciones") or 0) + 1
    motivos = _motivos_para_gemini(original)
    base = {k: v for k, v in copy.deepcopy(original).items() if k not in CAMPOS_SOLO_REVISION}
    r = llamar_gemini(G._prompt_correccion([(base, motivos)]))
    if isinstance(r, list) and r:
        r = r[0]
    if not isinstance(r, dict):
        original["_reparaciones"] = intentos
        _guardar(ruta, original)
        return "sin_respuesta"
    ep = r
    ep["_guion_v9"] = True
    if original.get("_guion_v10"):   # 14/12/2026: solo los guiones escritos con protagonista rotatorio siguen exigiéndolo al repararlos
        ep["_guion_v10"] = True
    for k in ("slug", "set"):      # no se cambian
        if original.get(k) is not None:
            ep[k] = original[k]
    # El borrador original sigue en revisar/ y el validador lo cuenta como «otro guion» (su capítulo y su pregunta figuran como usados POR ÉL MISMO):
    # se aparta mientras se valida y se restaura si no pasa. Si el capítulo lo ha tomado entre tanto OTRO guion, se le da el siguiente libre.
    apartado = ruta + ".reparando"
    os.replace(ruta, apartado)
    try:
        ep["capitulo"] = original.get("capitulo")
        if ep["capitulo"] in capitulos_usados():
            ep["capitulo"] = siguiente_capitulo()
        fallos = [m for m in validar(ep) if not (_misma_pregunta(ep, original) and "pregunta_final repetida" in m)]
        riesgo, motivos_ac, extra = (False, [], {"arreglo_sugerido": "", "fuente": "validador"})
        if not fallos:
            riesgo, motivos_ac, extra = evaluar(ep)
    except Exception:
        os.replace(apartado, ruta)
        raise
    ahora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ep["fuente"] = "gemini"
    ep["generado"] = original.get("generado") or ahora
    ep["_reparaciones"] = intentos
    ep["_autocritica_calidad"] = {"riesgo_rechazo": bool(fallos or riesgo), "motivos": fallos + list(motivos_ac),
                                  "arreglo_sugerido": extra.get("arreglo_sugerido", ""), "fuente": extra.get("fuente", ""), "fecha": ahora,
                                  **({"risa": extra["risa"]} if "risa" in extra else {}), **({"hilo": extra["hilo"]} if "hilo" in extra else {})}
    if fallos or riesgo:
        os.replace(apartado, ruta)
        _guardar(ruta, ep)
        return "sigue_mal"
    ep["_reparado_de_revisar"] = ahora
    os.makedirs(PENDIENTES, exist_ok=True)
    _guardar(os.path.join(PENDIENTES, os.path.basename(ruta)), ep)
    os.remove(apartado)
    return "reparado"


def _misma_pregunta(ep, original):
    def texto(g):
        pf = g.get("pregunta_final") or g.get("pregunta_existencial") or {}
        return " ".join(str(pf.get("texto") or "").lower().split())
    return texto(ep) != "" and texto(ep) == texto(original)


def _guardar(ruta, ep):
    with open(ruta, "w", encoding="utf-8") as fh:
        json.dump(ep, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def main(argv):
    # 27/12/2026: con Gemini en pausa los capítulos nuevos son HISTORIA; reparar borradores de revisar/ resucitaría el formato antiguo.
    if os.path.exists(os.path.join(RAIZ, "equipo", "control", "GUIONISTA_GEMINI_PAUSADO")):
        print("Reparar guiones: en pausa (formato antiguo de El Jambo).")
        return 0
    cand = candidatos()
    if not cand:
        print("Reparar guiones: nada en revisar/ que reparar.")
        return 0
    if "--simular" in argv:
        for r in cand[:MAX_POR_PASADA]:
            print("[simulación] repararía", os.path.basename(r))
        return 0
    cuenta = {"reparado": 0, "sigue_mal": 0, "sin_respuesta": 0}
    for ruta in cand[:MAX_POR_PASADA]:
        try:
            res = reparar_uno(ruta)
        except Exception as e:   # un guion roto no frena a los demás
            print("Error reparando %s: %s" % (os.path.basename(ruta), str(e)[:150]))
            continue
        cuenta[res] += 1
        print("%s: %s" % (os.path.basename(ruta), res))
    print("Reparar guiones: %d reparados, %d siguen mal, %d sin respuesta de Gemini." % (cuenta["reparado"], cuenta["sigue_mal"], cuenta["sin_respuesta"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
