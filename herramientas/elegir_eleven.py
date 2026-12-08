#!/usr/bin/env python3
"""Elige qué cuenta de ElevenLabs usa este job y exporta ELEVENLABS_API_KEY a $GITHUB_ENV.

Entorno: ELEVEN_KEY_A (secreto ELEVENLABS_API_KEY) y ELEVEN_KEY_B (secreto ELEVENLABS_API_KEY_2); cada uno puede ser
de cualquiera de las dos cuentas (ajreparcion, darbishf). Regla (orden del dueño 08/12/2026: usar las dos cuentas): la
que tenga más saldo restante según la API, que de paso gasta antes lo que más pesa; si falla la API de una, la otra. Si
solo hay una clave, se usa esa. La clave no se imprime nunca (add-mask). Sin ninguna clave utilizable no exporta nada y la pieza espera."""
import json, os, urllib.request

MIN = 800

def restante(clave):
    try:
        r = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": clave})
        d = json.load(urllib.request.urlopen(r, timeout=20))
        return int(d["character_limit"]) - int(d["character_count"])
    except Exception:
        return None

def main():
    a, b = os.environ.get("ELEVEN_KEY_A", "").strip(), os.environ.get("ELEVEN_KEY_B", "").strip()
    cand = [(n, k, restante(k)) for n, k in (("secreto ELEVENLABS_API_KEY_2", b), ("secreto ELEVENLABS_API_KEY", a)) if k]
    if not cand:
        print("Sin claves de ElevenLabs: las piezas con voz esperan."); return
    vivos = [c for c in cand if c[2] is not None]
    util = [c for c in vivos if c[2] >= MIN]
    elegido = max(util or vivos, key=lambda c: c[2]) if vivos else cand[0]
    print("Cuenta de ElevenLabs elegida:", elegido[0], "| restante:", elegido[2],
          "| otras:", [(c[0], c[2]) for c in cand if c is not elegido])
    print("::add-mask::" + elegido[1])
    with open(os.environ["GITHUB_ENV"], "a") as f:
        f.write("ELEVENLABS_API_KEY=" + elegido[1] + "\n")

main()
