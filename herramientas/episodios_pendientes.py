#!/usr/bin/env python3
"""Cuenta los episodios de cola/ que render_episodios.yml debe intentar en esta pasada (29/11/2026).

Pendiente = eps.json + post.json, sin video_externo y con < 3 intentos fallidos (o PIEZA indicada).
Una pieza en espera de voz (`_espera_voz`) solo cuenta si pudo cambiar algo, para no gastar minutos de Actions en bucle:
- espera de Neo/ElevenLabs («neo...»): solo si `node render/eleven_gasto.mjs puede episodios` dice que ya hay clave y caracteres;
- espera de Gemini u otra: solo si pasó el mínimo desde `_espera_voz_desde`: 12 min si AÚN QUEDA cuota Gemini hoy (los reintentos de
  voces ya van DENTRO del job, voces_para_cola.py); con la cuota agotada (429 o 20/20) NO se relanza hasta el reinicio de cuota
  (medianoche de Pacífico = 09:00 Madrid = 08:00 UTC en invierno) + 4 min; el cron :11/:41 lo recoge justo después (08:11 UTC).
Imprime el número; con --ids, los ids (orden por hora de salida `cuando`).
"""
import datetime as dt, json, os, subprocess, sys

MIN_CON_CUOTA = 12 * 60
MIN_SIN_CUOTA = 25 * 60


def queda_cuota_gemini():
    """True si el contador diario (equipo/control/gemini_gasto.json, día de Pacífico) deja al menos una petición."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import voces_para_cola as v
        g = v.gasto_hoy()
        pac_ini = v.reinicio_cuota() - dt.timedelta(days=1)   # último reinicio (aprox. si cambió el horario de verano)
        if v.ahora() < pac_ini + dt.timedelta(minutes=4):
            return False   # margen tras el reinicio: la cuota de Google se repone con un pequeño retraso
        return not g.get("agotado") and g.get("peticiones", 0) < v.CUOTA_DIA
    except Exception:
        return False


def pendientes(solo="", ahora=None, neo_puede=None, cuota=None):
    """Ids pendientes. `neo_puede` y `cuota` (callables) se inyectan en las pruebas."""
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
            else:
                if min_gemini is None:
                    min_gemini = MIN_CON_CUOTA if (cuota or queda_cuota_gemini)() else None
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
