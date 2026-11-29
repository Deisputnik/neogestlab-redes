#!/usr/bin/env python3
"""Cuenta los episodios de cola/ que render_episodios.yml debe intentar en esta pasada (29/11/2026).

Pendiente = eps.json + post.json, sin video_externo y con < 3 intentos fallidos (o PIEZA indicada).
Una pieza en espera de voz (`_espera_voz`) solo cuenta si pudo cambiar algo, para no gastar minutos de Actions en bucle:
- espera de Neo/ElevenLabs («neo...»): solo si `node render/eleven_gasto.mjs puede episodios` dice que ya hay clave y caracteres;
- espera de Gemini u otra: solo si pasó más de 55 min desde `_espera_voz_desde` (la cuota diaria se reinicia a las 09:00 de Madrid).
Imprime el número; con --ids, los ids.
"""
import datetime as dt, json, os, subprocess, sys

ids = []
neo_ok = None
solo = os.environ.get("PIEZA", "").strip()
for n in sorted(os.listdir("cola")):
    d = f"cola/{n}"
    if not (os.path.exists(f"{d}/eps.json") and os.path.exists(f"{d}/post.json")):
        continue
    try:
        p = json.load(open(f"{d}/post.json", encoding="utf-8"))
    except Exception:
        continue
    if p.get("video_externo") or (solo and n != solo) or (not solo and (p.get("_intentos_render") or 0) >= 3):
        continue
    esp = p.get("_espera_voz")
    if esp and not solo:
        if str(esp).startswith("neo"):
            if neo_ok is None:
                try:
                    neo_ok = subprocess.run(["node", "render/eleven_gasto.mjs", "puede", "episodios", "300"], capture_output=True, timeout=60).returncode == 0
                except Exception:
                    neo_ok = True
            if not neo_ok:
                continue
        else:
            try:
                desde = dt.datetime.fromisoformat(p.get("_espera_voz_desde"))
                if (dt.datetime.now(dt.timezone.utc) - desde).total_seconds() < 55 * 60:
                    continue
            except Exception:
                pass
    ids.append(n)
print("\n".join(ids) if "--ids" in sys.argv else len(ids))
