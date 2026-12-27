#!/usr/bin/env python3
"""Motor de crecimiento (orden del dueño 27/12/2026: conseguir seguidores). Puntúa cada reel por lo que hace que lo vea gente
nueva (compartidos, guardados, comentarios, me gusta por persona alcanzada, y segundos vistos) y escribe qué repetir y qué dejar
en equipo/motor_crecimiento.md, que leen los guionistas. Solo lee estadisticas.json: coste cero. Nada de bots ni seguidores comprados."""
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


def main():
    with open(os.path.join(RAIZ, "estadisticas.json"), encoding="utf-8") as f:
        datos = json.load(f)
    texto = informe(datos)
    if not texto:
        return
    seguidores = (datos.get("cuenta") or {}).get("followers_count")
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write(f"# Motor de crecimiento (automático)\nSeguidores en Instagram: {seguidores} · datos: {datos.get('actualizado', datetime.now(timezone.utc).isoformat())[:10]}\n\n{texto}\n")


if __name__ == "__main__":
    main()
