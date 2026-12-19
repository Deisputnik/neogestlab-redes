#!/usr/bin/env python3
"""Añade a cada cuenta de ElevenLabs del flujo las voces de BIBLIOTECA del reparto que todavía no tenga (19/12/2026: el vecino inspector).

Lee equipo/voz_gemini.json -> eleven_principal.voces_biblioteca = {personaje: {"id", "buscar", "nombre"}}. Para cada clave
(ELEVEN_KEY_A/B/C o ELEVENLABS_API_KEY/_2/_3) mira si la voz ya está en la cuenta (GET /v1/voices/{id}); si no, la busca en
/v1/shared-voices y la añade con POST /v1/voices/add/{public_owner_id}/{id}. Añadir una voz de biblioteca no gasta créditos.
Nunca imprime las claves. Nunca falla el job: si algo va mal lo dice y sigue (sin la voz, ese personaje espera, como cualquier voz).
"""
import json
import os
import sys
import urllib.parse
import urllib.request

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
API = "https://api.elevenlabs.io/v1"


def http(metodo, ruta, clave, cuerpo=None):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    req = urllib.request.Request(API + ruta, data=datos, method=metodo,
                                 headers={"xi-api-key": clave, "Content-Type": "application/json", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except Exception:
            return e.code, {}
    except Exception as e:
        return 0, {"error": str(e)}


def voces_biblioteca():
    try:
        cfg = json.load(open(os.path.join(RAIZ, "equipo", "voz_gemini.json"), encoding="utf-8"))
    except Exception:
        return {}
    return (cfg.get("eleven_principal") or {}).get("voces_biblioteca") or {}


def asegurar(clave, quien, voces):
    for pers, v in voces.items():
        vid = v.get("id")
        st, _ = http("GET", f"/voices/{vid}", clave)
        if st == 200:
            print(f"[{quien}] {pers}: voz ya en la cuenta")
            continue
        st, d = http("GET", "/shared-voices?" + urllib.parse.urlencode({"search": v.get("buscar") or v.get("nombre") or vid, "page_size": 50}), clave)
        dueno = next((x.get("public_owner_id") for x in (d.get("voices") or []) if x.get("voice_id") == vid), None)
        if not dueno:
            print(f"[{quien}] {pers}: no aparece en la biblioteca compartida (HTTP {st})")
            continue
        st, d2 = http("POST", f"/voices/add/{dueno}/{vid}", clave, {"new_name": v.get("nombre") or pers})
        print(f"[{quien}] {pers}: {'añadida' if st == 200 else f'no se pudo añadir (HTTP {st}: {str(d2)[:160]})'}")


def main():
    voces = voces_biblioteca()
    if not voces:
        print("sin voces de biblioteca que asegurar")
        return 0
    vistos = set()
    for nombre in ("ELEVEN_KEY_A", "ELEVEN_KEY_B", "ELEVEN_KEY_C", "ELEVENLABS_API_KEY", "ELEVENLABS_API_KEY_2", "ELEVENLABS_API_KEY_3"):
        clave = os.environ.get(nombre, "").strip()
        if clave and clave not in vistos:
            vistos.add(clave)
            asegurar(clave, nombre, voces)
    if not vistos:
        print("sin claves de ElevenLabs en el entorno")
    return 0


if __name__ == "__main__":
    sys.exit(main())
