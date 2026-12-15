"""Laboratorio de Vídeo · definitivo con voces de ElevenLabs elegidas por el dueño para sus personajes nuevos.
herramientas/elegir_eleven.py (flujo, sin tocar) ya eligió la cuenta que ve las voces del reparto de la serie. Aquí se comprueba que esa misma cuenta VE también las voces
elegidas para los personajes nuevos; si no, se pasa a otra cuenta que vea todas (las del reparto y las nuevas). Las claves no se imprimen.
Uso: eleven_cuenta_extra.py <eps.json>   (con ELEVENLABS_API_KEY y ELEVEN_KEY_A/B/C en el entorno; escribe en $GITHUB_ENV si cambia de cuenta)"""
import json, os, sys, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))


def ve(clave, vid):
    try:
        r = urllib.request.Request(f"https://api.elevenlabs.io/v1/voices/{vid}", headers={"xi-api-key": clave})
        urllib.request.urlopen(r, timeout=20)
        return True
    except Exception:  # noqa: BLE001
        return False


def main():
    ep = json.load(open(sys.argv[1], encoding="utf-8"))[0]
    nuevas = {k: d["voz_eleven"] for k, d in (ep.get("personajes_extra") or {}).items() if isinstance(d, dict) and d.get("voz_eleven")}
    if not nuevas:
        return
    actual = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    claves = [k for k in (actual,) + tuple(os.environ.get(n, "").strip() for n in ("ELEVEN_KEY_C", "ELEVEN_KEY_B", "ELEVEN_KEY_A")) if k]
    vistos, orden = set(), []
    for k in claves:
        if k not in vistos:
            vistos.add(k); orden.append(k)
    if not orden:
        print("Sin claves de ElevenLabs: el definitivo esperará.")
        return
    faltan = lambda k: [n for n, v in nuevas.items() if not ve(k, v)]
    f0 = faltan(orden[0])
    if not f0:
        print("La cuenta elegida ve las voces de los personajes nuevos:", ", ".join(sorted(nuevas)))
        return
    for k in orden[1:]:
        if not faltan(k):
            print("::add-mask::" + k)
            with open(os.environ["GITHUB_ENV"], "a") as f:
                f.write("ELEVENLABS_API_KEY=" + k + "\n")
            print("Cambio de cuenta: la elegida no veía las voces de", ", ".join(f0), "y esta sí las ve (si el reparto de la serie no está en ella, esas voces usarán su copia, si existe).")
            return
    print("AVISO: ninguna cuenta ve a la vez las voces de", ", ".join(f0), "- el render puede fallar; elige otra voz o añádela a una cuenta.")


main()
