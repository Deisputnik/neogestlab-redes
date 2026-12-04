#!/usr/bin/env python3
"""Cuenta los episodios de cola/ que render_episodios.yml debe intentar en esta pasada (29/11/2026).

Pendiente = eps.json + post.json, sin video_externo y con < 3 intentos fallidos (o PIEZA indicada).
Una pieza en espera de voz (`_espera_voz`) solo cuenta si pudo cambiar algo, para no gastar minutos de Actions en bucle:
- espera de Neo/ElevenLabs («neo...»): solo si `node render/eleven_gasto.mjs puede episodios` dice que ya hay clave y caracteres;
- espera de Gemini u otra: solo si pasó el mínimo desde `_espera_voz_desde`: 12 min si AÚN QUEDA cuota Gemini hoy en alguna clave (30/11/2026: varias
  claves; si el dueño añade o cambia una clave el mínimo es 0 y se reevalúa ya) (los reintentos de
  voces ya van DENTRO del job, voces_para_cola.py); con la cuota agotada (429 o 20/20) NO se relanza hasta el reinicio de cuota
  (medianoche de Pacífico = 09:00 Madrid = 08:00 UTC en invierno) + 4 min; el cron :11/:41 lo recoge justo después (08:11 UTC).
Imprime el número; con --ids, los ids (orden por hora de salida `cuando`).
"""
import datetime as dt, json, os, subprocess, sys

MIN_CON_CUOTA = 12 * 60
MIN_SIN_CUOTA = 25 * 60


def queda_cuota_gemini():
    """True si alguna clave de Gemini presente (GEMINI_API_KEY, GEMINI_API_KEY_2..10) puede dar al menos una petición hoy según el contador
    (equipo/control/gemini_gasto.json, día de Pacífico). Sin ninguna clave en el entorno: False (no hay nada que reintentar hasta que se añada una;
    el paso que lo ejecuta debe pasar los secretos)."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import gemini_claves as gc
        presentes = gc.leer_claves()
        if not presentes:
            return False
        ahora = dt.datetime.now(dt.timezone.utc)
        pac_ini = gc.reinicio_cuota(ahora) - dt.timedelta(days=1)   # último reinicio (aprox. si cambió el horario de verano)
        if ahora < pac_ini + dt.timedelta(minutes=4):
            return False   # margen tras el reinicio: la cuota de Google se repone con un pequeño retraso
        return gc.hay_cuota(gc.cargar(gc.GASTO, presentes, ahora), presentes)
    except Exception:
        return False


def hay_clave_nueva():
    """True si hay una clave presente que el contador aún no conoce (hueco nuevo o clave cambiada): se reintenta sin esperar los 12 min."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import gemini_claves as gc
        presentes = gc.leer_claves()
        return bool(presentes) and bool(gc.cargar(gc.GASTO, presentes)["nuevas"])
    except Exception:
        return False


def eleven_reparto_posible(post, eleven_puede=None):
    """04/12/2026 (reparto de ElevenLabs): una pieza que espera cuota de Gemini SIN réplicas de Gemini guardadas se reintenta aunque Gemini esté agotado
    si el reparto de ElevenLabs está activo, no está fijada a Gemini y hay saldo para un capítulo (`eleven_puede`, inyectable en las pruebas)."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import re
        import reparto_eleven as RE
        if post.get("_reparto_voz") == "gemini" or not RE.activo():
            return False
        m = re.search(r"\((\d+) ya (?:aprobadas|guardadas)", str(post.get("_espera_voz") or ""))
        if m and int(m.group(1)) > 0:
            return False
        if eleven_puede is not None:
            return bool(eleven_puede())
        return subprocess.run(["node", "render/eleven_gasto.mjs", "puede", "episodios", str(RE.CARACTERES_CAPITULO)], capture_output=True, timeout=60).returncode == 0
    except Exception:
        return False


def pendientes(solo="", ahora=None, neo_puede=None, cuota=None, nueva=None, eleven_puede=None):
    """Ids pendientes. `neo_puede`, `cuota`, `nueva` y `eleven_puede` (callables) se inyectan en las pruebas."""
    ahora = ahora or dt.datetime.now(dt.timezone.utc)
    ids = []
    neo_ok = None
    min_gemini = None
    for n in sorted(os.listdir("cola")):
        d = f"cola/{n}"
        if not (os.path.exists(f"{d}/eps.json") and os.path.exists(f"{d}/post.json")):
            continue
        try:
            p = json.load(open(f"{d}/post.json", encoding="utf-8"))
        except Exception:
            continue
        if (p.get("video_externo") or p.get("_video_externo_usado")) or (solo and n != solo) or (not solo and (p.get("_intentos_render") or 0) >= 3):
            continue
        esp = p.get("_espera_voz")
        if esp and not solo:
            if str(esp).startswith("neo"):
                if neo_ok is None:
                    try:
                        neo_ok = neo_puede() if neo_puede else subprocess.run(["node", "render/eleven_gasto.mjs", "puede", "episodios", "300"], capture_output=True, timeout=60).returncode == 0
                    except Exception:
                        neo_ok = True
                if not neo_ok:
                    continue
            elif eleven_reparto_posible(p, eleven_puede):
                pass   # ElevenLabs puede con el capítulo entero: se reintenta ya (voces_para_cola.py decide el reparto)
            else:
                if min_gemini is None:
                    min_gemini = (0 if (nueva or hay_clave_nueva)() else MIN_CON_CUOTA) if (cuota or queda_cuota_gemini)() else None
                if min_gemini is None:
                    continue   # cuota agotada hoy: gastar minutos de Actions no sirve de nada hasta el reinicio
                try:
                    desde = dt.datetime.fromisoformat(p.get("_espera_voz_desde"))
                    if desde.tzinfo is None:
                        desde = desde.replace(tzinfo=dt.timezone.utc)
                    if (ahora - desde).total_seconds() < min_gemini:
                        continue
                except Exception:
                    pass
        ids.append((str(p.get("cuando") or "9"), n))
    return [n for _, n in sorted(ids)]


if __name__ == "__main__":
    ids = pendientes(os.environ.get("PIEZA", "").strip())
    print("\n".join(ids) if "--ids" in sys.argv else len(ids))
