#!/usr/bin/env python3
"""PRIORIDAD A LOS EPISODIOS NUEVOS CON PADRE (13/12/2026, orden del dueño: «en todos aparecen el padre, la cabra, los nuevos roles»).

Problema: los episodios escritos antes del 13/12 (sin padre) llenan los huecos de los próximos días y los nuevos, con padre, se montan al final de la cola
(`siguiente_hueco`) y tardarían casi una semana en salir. Este paso, que corre en cada ciclo antes del relevo, reordena SOLO los huecos de los episodios de
El Jambo aún sin publicar: los episodios con padre ya aprobados y con vídeo pasan a los primeros huecos y los antiguos se desplazan detrás (siguen de reserva).

Reglas (nada se inventa ni se pierde):
  · El conjunto de huecos (`cuando`) es el mismo: solo se permutan entre los episodios afectados. Misma separación, mismos máximos por día.
  · Solo episodios de El Jambo (carpeta NNN_jambo_*), tipo reel, no rehechos, no «¿Sabías que?», no promos, con `cuando` a ≥ 3 h de ahora.
  · Pasan delante los que tienen al padre en `eps.json` Y están aprobados (nota ≥ 90 o visto bueno) Y tienen vídeo. Un episodio con padre aún sin vídeo no mueve nada.
  · Guarda el original en `cuando_original` (si no estaba ya). Revertir: borrar este paso del ciclo (o PRIORIDAD_ACTIVA = False).
Uso: python3 herramientas/prioridad_padre.py [--simular]
"""
import datetime as dt
import glob
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relevo as R   # noqa: E402  (aprobada, listo, _fecha, _j: una sola definición)

PRIORIDAD_ACTIVA = True
ANTELACION_MIN = 180      # solo se tocan huecos a ≥ 3 h de ahora (como R12)
PATRON_JAMBO = re.compile(r"^\d+_jambo_")


def con_padre(carpeta):
    eps = R._j(os.path.join(carpeta, "eps.json"))
    if not isinstance(eps, list):
        return False
    for ep in eps:
        for e in (ep.get("escenas") or []) if isinstance(ep, dict) else []:
            if isinstance(e, dict) and (e.get("h") == "padre" or "padre" in (e.get("p") or [])):
                return True
    return False


def candidatos(ahora, raiz=RAIZ):
    out = []
    for d in sorted(glob.glob(os.path.join(raiz, "cola", "*", ""))):
        carpeta = d.rstrip("/")
        nombre = os.path.basename(carpeta)
        if not PATRON_JAMBO.match(nombre):
            continue
        post = R._j(os.path.join(carpeta, "post.json"))
        if not isinstance(post, dict) or post.get("tipo", "reel") != "reel" or post.get("rehecho"):
            continue
        t = R._fecha(post.get("cuando"))
        if t is None or t < ahora + dt.timedelta(minutes=ANTELACION_MIN):
            continue
        out.append((t, carpeta, post))
    return sorted(out, key=lambda x: (x[0], x[1]))


def planificar(ahora=None, raiz=RAIZ):
    """[(carpeta, nuevo_cuando_iso, antiguo)] con los cambios; [] si nada que mover."""
    ahora = ahora or dt.datetime.now(R.UTC)
    cand = candidatos(ahora, raiz)
    if len(cand) < 2:
        return []
    huecos = [t for t, _, _ in cand]
    prio = [c for c in cand if con_padre(c[1]) and R.aprobada(c[1]) and R.listo(c[2])]
    if not prio:
        return []
    ids_prio = {c[1] for c in prio}
    orden = prio + [c for c in cand if c[1] not in ids_prio]
    cambios = []
    for hueco, (t, carpeta, post) in zip(huecos, orden):
        if hueco != t:
            cambios.append((carpeta, hueco, t))
    return cambios


def aplicar(cambios):
    for carpeta, nuevo, antiguo in cambios:
        f = os.path.join(carpeta, "post.json")
        post = R._j(f)
        if not isinstance(post, dict):
            continue
        post.setdefault("cuando_original", post.get("cuando"))
        zona = nuevo.astimezone(R.MADRID)
        post["cuando"] = zona.isoformat(timespec="seconds")
        post["prioridad_padre"] = True
        with open(f, "w", encoding="utf-8") as fh:
            json.dump(post, fh, ensure_ascii=False, indent=2)
            fh.write("\n")


def main():
    if not PRIORIDAD_ACTIVA:
        print("Prioridad padre: desactivada.")
        return 0
    cambios = planificar()
    if not cambios:
        print("Prioridad padre: nada que reordenar.")
        return 0
    for carpeta, nuevo, antiguo in cambios:
        print(f"{'[simulación] ' if '--simular' in sys.argv else ''}{os.path.basename(carpeta)}: {antiguo.astimezone(R.MADRID):%d/%m %H:%M} -> {nuevo.astimezone(R.MADRID):%d/%m %H:%M}")
    if "--simular" not in sys.argv:
        aplicar(cambios)
    return 0


if __name__ == "__main__":
    sys.exit(main())
