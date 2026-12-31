#!/usr/bin/env python3
"""RELEVO DE HUECOS (29/11/2026, orden prioritaria del dueño: «no quiero más atascos nunca más»).

Implementa la regla de la parrilla (equipo/plan.json → parrilla_diaria) que hasta hoy solo estaba escrita:
«nunca un hueco vacío habiendo aprobadas en cola».

Cada ciclo, antes de publicar: si un hueco del día ya llegó (o falta ≤ 60 min) y ninguna pieza aprobada lo cubre,
adelanta a ese hueco la siguiente pieza APROBADA (puede_publicar: nota ≥ 90 o aprobación del dueño) de cola/.
Solo cambia el campo «cuando» de post.json (guarda el original en «cuando_original»). Nunca toca una pieza
rechazada ni sin vídeo, respeta el máximo diario y los 100 min entre piezas.

Parrilla con «¿Sabías que?» (orden del dueño 10/12/2026): el hueco de las 11:30 es del «¿Sabías que?» (carpeta NNN_sabias_que_<slug>):
  · 11:30 sin pieza: lo ocupa primero un «¿Sabías que?» aprobado con vídeo (aunque esté programado otro día) y, si no hay ninguno,
    el siguiente Jambo/promo aprobado (el respaldo de siempre). Un Jambo nunca le quita el 11:30 a un «¿Sabías que?» aprobado.
  · El resto de huecos (08:30, 13:40, 16:30, 19:40, 21:30) solo se rellenan con piezas que NO sean «¿Sabías que?»: ese formato es de 1 al día,
    a las 11:30 (y como mucho uno por día: si hoy ya hay uno publicado o programado, no se adelanta otro).

Uso: python3 herramientas/relevo.py [--simular]
"""
import datetime as dt
import glob
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formato_serie as FS   # noqa: E402  (HORA_SABIAS_QUE, es_sabias_que: una sola definición)
import cupo_promos
import cadencia as CAD
UTC = dt.timezone.utc
try:
    from zoneinfo import ZoneInfo
    MADRID = ZoneInfo("Europe/Madrid")
except Exception:  # pragma: no cover
    MADRID = dt.timezone(dt.timedelta(hours=1))

ANTELACION_MIN = 60      # un hueco sin cubrir a 60 min o menos se rellena
HOLGURA_MIN = 240        # un hueco ya pasado hace más de 4 h se da por perdido (se rellena el siguiente)
CUBRE_MIN = 60           # una pieza a ±60 min del hueco lo cubre
SEPARACION_MIN = 100     # separación mínima entre piezas del mismo canal
MARGEN_MIN = 8           # margen para que el siguiente ciclo la recoja
NOTA_MINIMA = 90


def _j(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _fecha(s):
    try:
        t = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=UTC)
    except Exception:
        return None


def aprobada(carpeta):
    """Misma regla que publicar_gh.puede_publicar."""
    cal = _j(os.path.join(carpeta, "calidad.json"))
    if not isinstance(cal, dict):
        return False
    if cal.get("aprobado_por") == "dueño":
        return True
    if cal.get("caducado"):
        return False
    try:
        nota = float(cal.get("nota", 0))
    except (TypeError, ValueError):
        nota = 0
    return cal.get("aprobado") is True and nota >= NOTA_MINIMA


def huecos_de_hoy(ahora):
    plan = _j(os.path.join(RAIZ, "equipo", "plan.json")) or {}
    par = plan.get("parrilla_diaria") or {}
    hoy = ahora.astimezone(MADRID).date()
    out = []
    for h in CAD.valor("parrilla", None) or [x.get("hora") for x in par.get("huecos", [])]:
        try:
            hh, mm = str(h).split(":")
            out.append(dt.datetime(hoy.year, hoy.month, hoy.day, int(hh), int(mm), tzinfo=MADRID))
        except Exception:
            continue
    maximo = int(CAD.valor("tope_dia_canal", par.get("maximo_por_canal_y_dia", 6)))
    return sorted(out), maximo


def publicadas_hoy(ahora):
    hoy = ahora.astimezone(MADRID).date()
    ts = []
    for f in glob.glob(os.path.join(RAIZ, "publicados", "*", "resultado.json")):
        r = _j(f)
        t = _fecha((r or {}).get("publicado")) if isinstance(r, dict) else None
        if (_j(os.path.join(os.path.dirname(f), "post.json")) or {}).get("tipo") == "recorte":
            continue   # 30/11/2026: los recortes no gastan el máximo diario de capítulos ni mueven huecos de la parrilla
        if t and t.astimezone(MADRID).date() == hoy:
            ts.append(t)
    return ts


def sabias_hoy(ahora, cola):
    """¿Hay ya un «¿Sabías que?» publicado hoy o aprobado y programado hoy? (máx. 1 al día)"""
    hoy = ahora.astimezone(MADRID).date()
    for f in glob.glob(os.path.join(RAIZ, "publicados", "*", "resultado.json")):
        if not FS.es_sabias_que(os.path.basename(os.path.dirname(f))):
            continue
        t = _fecha((_j(f) or {}).get("publicado")) if isinstance(_j(f), dict) else None
        if t and t.astimezone(MADRID).date() == hoy:
            return True
    return any(FS.es_sabias_que(os.path.basename(d)) and aprobada(d) and c.astimezone(MADRID).date() == hoy for c, d, p in cola)


def cola_reels():
    out = []
    for d in sorted(glob.glob(os.path.join(RAIZ, "cola", "*", ""))):
        carpeta = d.rstrip("/")
        post = _j(os.path.join(carpeta, "post.json"))
        if not isinstance(post, dict) or post.get("tipo", "reel") != "reel" or post.get("_retenida"):   # retenida: ni se adelanta ni rellena huecos
            continue
        cuando = _fecha(post.get("cuando"))
        if cuando is None:
            continue
        out.append((cuando, carpeta, post))
    return sorted(out, key=lambda x: x[0])


def con_padre(carpeta):
    """13/12/2026: episodio NUEVO (lleva al padre de Rosa en eps.json). Los nuevos tienen prioridad total sobre la reserva antigua."""
    eps = _j(os.path.join(carpeta, "eps.json"))
    if not isinstance(eps, list):
        return False
    return any(isinstance(e, dict) and e.get("h") == "padre" for ep in eps if isinstance(ep, dict) for e in (ep.get("escenas") or []))


def listo(post):
    """Tiene vídeo: renderizado o vídeo externo ya subido."""
    return bool(post.get("renderizado") or post.get("video_externo"))


def planificar(ahora=None):
    """Devuelve la lista de (carpeta, cuando_nuevo, hueco) a aplicar."""
    ahora = ahora or dt.datetime.now(UTC)
    huecos, maximo = huecos_de_hoy(ahora)
    pub = publicadas_hoy(ahora)
    cola = cola_reels()
    if any(p.get("_espera_token") for _, _, p in cola):   # 22/12/2026: permiso de Meta caído; el hueco no está libre y mover piezas solo las retrasa
        return []
    hoy = ahora.astimezone(MADRID).date()
    # instantes ya ocupados hoy: publicadas + aprobadas de cola con hora de hoy
    ocupados = list(pub) + [c for c, d, p in cola if aprobada(d) and c.astimezone(MADRID).date() == hoy]
    cambios = []
    movidas = set()
    for hueco in huecos:
        falta = (hueco - ahora).total_seconds() / 60
        if falta > ANTELACION_MIN or falta < -HOLGURA_MIN:
            continue
        if len(ocupados) >= maximo:
            break
        if any(abs((t - hueco).total_seconds()) / 60 <= CUBRE_MIN for t in ocupados):
            continue
        # candidata: la aprobada con vídeo más próxima, que no esté ya hoy. El 11:30 es del «¿Sabías que?» (si no hay ninguno aprobado, el
        # siguiente Jambo/promo); el resto de huecos nunca se rellenan con un «¿Sabías que?».
        es_sabias = hueco.astimezone(MADRID).strftime("%H:%M") == FS.HORA_SABIAS_QUE
        cand = None
        for quiere_sabias in ((True, False) if es_sabias and not sabias_hoy(ahora, cola) else (False,)):
            for c, d, p in sorted(cola, key=lambda x: (0 if con_padre(x[1]) else 1, x[0])):   # 13/12/2026: primero los nuevos (con padre)
                if cupo_promos.es_promo(d, p):
                    continue   # 27/12/2026: las promos solo salen martes y viernes (cupo_promos.py)
                if d in movidas or not listo(p) or not aprobada(d) or FS.es_sabias_que(os.path.basename(d)) != quiere_sabias:
                    continue
                if c.astimezone(MADRID).date() == hoy and c <= ahora + dt.timedelta(minutes=ANTELACION_MIN):
                    continue  # ya sale en breve por sí sola
                cand = (c, d, p)
                break
            if cand:
                break
        if not cand:
            continue
        nuevo = max(hueco, ahora + dt.timedelta(minutes=MARGEN_MIN))
        # respetar separación con piezas del mismo día
        separacion = CAD.valor("min_entre_piezas", SEPARACION_MIN)
        for _ in range(12):
            choque = [t for t in ocupados if abs((t - nuevo).total_seconds()) / 60 < separacion]
            if not choque:
                break
            nuevo = max(choque) + dt.timedelta(minutes=separacion)
        if not 8 <= nuevo.astimezone(MADRID).hour < 22 or nuevo >= cand[0]:   # 22/12/2026: solo se adelanta, nunca se retrasa (la 666 pasó de las 16:30 a las 00:50)
            continue  # nada de publicar de noche; se intenta mañana por la mañana
        cambios.append((cand[1], nuevo, hueco))
        movidas.add(cand[1])
        ocupados.append(nuevo)
    return cambios


def aplicar(cambios):
    for carpeta, nuevo, hueco in cambios:
        ruta = os.path.join(carpeta, "post.json")
        post = _j(ruta)
        if not isinstance(post, dict):
            continue
        post.setdefault("cuando_original", post.get("cuando"))
        post["cuando"] = nuevo.astimezone(MADRID).isoformat(timespec="seconds")
        post["relevo_hueco"] = hueco.astimezone(MADRID).strftime("%H:%M")
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(post, f, ensure_ascii=False, indent=2)
            f.write("\n")
        linea = (f"{dt.datetime.now(MADRID):%Y-%m-%d %H:%M}  {os.path.basename(carpeta)}: RELEVO — aprobada adelantada "
                 f"al hueco {post['relevo_hueco']} (sale {post['cuando']}; original {post.get('cuando_original')})")
        print(linea)
        try:
            with open(os.path.join(RAIZ, "registro.log"), "a", encoding="utf-8") as f:
                f.write(linea + "\n")
        except Exception:
            pass


def reserva(ahora=None):
    """Escribe equipo/reserva.md: piezas aprobadas con vídeo que esperan en cola. Con menos de 3 -> ALERTA (la lee el Supervisor)."""
    ahora = ahora or dt.datetime.now(UTC)
    ok = [(c, os.path.basename(d)) for c, d, p in cola_reels() if listo(p) and aprobada(d)]
    estado = "ALERTA" if len(ok) < 3 else "OK"
    lineas = ["# Reserva de piezas aprobadas (generado por herramientas/relevo.py; no editar a mano)",
              f"Actualizado: {ahora:%Y-%m-%d %H:%M} UTC · aprobadas con vídeo en cola: {len(ok)} · estado: {estado}",
              "Regla: mínimo 3 aprobadas de reserva (medio día de parrilla). Con ALERTA, el Supervisor escribe en el tablón "
              "«URGENTE para Creador y Centro: reserva baja» y se rehace antes lo rechazado que sale antes.", ""]
    lineas += [f"- {n} · sale {c.astimezone(MADRID):%Y-%m-%d %H:%M}" for c, n in ok] or ["- (ninguna)"]
    with open(os.path.join(RAIZ, "equipo", "reserva.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    return estado, len(ok)


def main():
    cambios = planificar()
    if "--simular" not in sys.argv:
        try:
            print("Reserva: %s (%d aprobadas)" % reserva())
        except Exception as e:
            print("reserva no disponible:", e)
    if not cambios:
        print("Relevo: ningún hueco vacío con aprobadas disponibles.")
        return 0
    if "--simular" in sys.argv:
        for carpeta, nuevo, hueco in cambios:
            print(f"[simulación] {os.path.basename(carpeta)} -> {nuevo.astimezone(MADRID).isoformat(timespec='minutes')} (hueco {hueco:%H:%M})")
        return 0
    aplicar(cambios)
    return 0


if __name__ == "__main__":
    sys.exit(main())
