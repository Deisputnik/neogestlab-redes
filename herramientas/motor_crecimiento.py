#!/usr/bin/env python3
"""Motor de crecimiento (orden del dueño 27/12/2026: conseguir seguidores). Puntúa cada reel por lo que hace que lo vea gente
nueva (compartidos, guardados, comentarios, me gusta por persona alcanzada, y segundos vistos) y escribe qué repetir y qué dejar
en equipo/motor_crecimiento.md, que leen los guionistas. Solo lee estadisticas.json: coste cero. Nada de bots ni seguidores comprados."""
import glob
import json
import os
from datetime import datetime, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "equipo", "motor_crecimiento.md")
PESOS = {"shares": 5, "comments": 4, "saved": 3, "likes": 1}
MINIMO_ALCANCE = 30
MINIMO_PIEZAS = 6


def puntos(metricas):
    """Interacciones ponderadas por cada 100 personas alcanzadas + segundos vistos de media."""
    alcance = metricas.get("reach") or 0
    if alcance < MINIMO_ALCANCE:
        return None
    peso = sum(PESOS[k] * (metricas.get(k) or 0) for k in PESOS)
    return round(100 * peso / alcance + (metricas.get("ig_reels_avg_watch_time") or 0) / 1000, 1)


def informe(datos):
    piezas = [(puntos(p.get("metricas") or {}), (p.get("caption") or "").split("\n")[0]) for p in datos.get("posts", [])]
    piezas = sorted((x for x in piezas if x[0] is not None and x[1]), reverse=True)
    if len(piezas) < MINIMO_PIEZAS:
        return ""
    n = 3
    lineas = [f"REPETIR (parte 2 o misma situación con otro giro en 48 h): " + " · ".join(f"«{t}» ({p})" for p, t in piezas[:n]),
              "NO REPETIR esa situación ni ese gancho: " + " · ".join(f"«{t}» ({p})" for p, t in piezas[-n:]),
              "Cada guion: una situación que la gente quiera mandar a una persona concreta, decirlo en voz alta en el remate y acabar con una pregunta de respuesta corta."]
    return "\n".join(lineas)


def parte2(datos, raiz=None):
    """Apunta en equipo/parte2.json los capítulos del top 3 que aún no tienen «Parte 2» (orden del dueño 27/12/2026)."""
    raiz = raiz or RAIZ
    ids = {}
    for f in glob.glob(os.path.join(raiz, "publicados", "*jambo*", "resultado.json")):
        try:
            with open(f, encoding="utf-8") as h:
                mid = json.load(h).get("media_id")
        except Exception:
            continue
        if mid:
            ids[str(mid)] = os.path.basename(os.path.dirname(f))
    mejores = sorted(((puntos(p.get("metricas") or {}), ids.get(str(p.get("id")))) for p in datos.get("posts", []) if ids.get(str(p.get("id")))),
                     key=lambda x: x[0] if x[0] is not None else -1, reverse=True)
    ruta = os.path.join(raiz, "equipo", "parte2.json")
    try:
        with open(ruta, encoding="utf-8") as h:
            estado = json.load(h)
    except Exception:
        estado = {"pendientes": [], "hechas": []}
    estado["pendientes"] = [s for p, s in mejores[:3] if p is not None and s not in estado["hechas"]]
    with open(ruta, "w", encoding="utf-8") as h:
        json.dump(estado, h, ensure_ascii=False, indent=2)
    return estado["pendientes"]


def main():
    with open(os.path.join(RAIZ, "estadisticas.json"), encoding="utf-8") as f:
        datos = json.load(f)
    parte2(datos)
    texto = informe(datos)
    if not texto:
        return
    seguidores = (datos.get("cuenta") or {}).get("followers_count")
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write(f"# Motor de crecimiento (automático)\nSeguidores en Instagram: {seguidores} · datos: {datos.get('actualizado', datetime.now(timezone.utc).isoformat())[:10]}\n\n{texto}\n")


if __name__ == "__main__":
    main()
