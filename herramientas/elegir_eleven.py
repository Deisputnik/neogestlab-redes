#!/usr/bin/env python3
"""Elige qué cuenta de ElevenLabs usa este job y exporta ELEVENLABS_API_KEY a $GITHUB_ENV.

Entorno: ELEVEN_KEY_A (secreto ELEVENLABS_API_KEY), ELEVEN_KEY_B (ELEVENLABS_API_KEY_2) y ELEVEN_KEY_C (ELEVENLABS_API_KEY_3, opcional: una tercera cuenta); cada uno puede ser
de cualquiera de las dos cuentas (ajreparcion, darbishf). Regla (orden del dueño 08/12/2026: usar las dos cuentas): la
que tenga más saldo restante según la API, que de paso gasta antes lo que más pesa; si falla la API de una, la otra. Si
solo hay una clave, se usa esa. La clave no se imprime nunca (add-mask). Sin ninguna clave utilizable no exporta nada y la pieza espera.

13/12/2026: la cuenta elegida tiene que SERVIR las voces del reparto (la voz clonada de Jambo, por ejemplo, solo existe en la cuenta
donde se clonó: en la otra la API da HTTP 400 y el render fallaría). Por eso, antes de comparar saldos se descartan las cuentas que
no ven todas las voces requeridas; si ninguna las ve todas, se usa la que vea más voces y se avisa en el log. También se imprime el
plan (tier) de cada clave, sin imprimir nunca la clave."""
import json, os, urllib.request

MIN = 800
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Voces de Neo (promos del Secretario y episodios): Martin y Johnny. El resto sale de equipo/voz_gemini.json (eleven_principal).
NEO = {"neo_martin": "D7dkYvH17OKLgp4SLulf", "neo_johnny": "HMCmDsbKeaSZp5LMOYKR"}


def suscripcion(clave):
    try:
        r = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": clave})
        return json.load(urllib.request.urlopen(r, timeout=20))
    except Exception:
        return None


def voces_requeridas():
    """({personaje: id}, {id: [ids de sus copias en otras cuentas]}). La copia («id_otra_cuenta») vale si la cuenta no ve el id principal."""
    req, alt = dict(NEO), {}
    try:
        v = json.load(open(os.path.join(RAIZ, "equipo", "voz_gemini.json"), encoding="utf-8"))["eleven_principal"]["voces"]
        for nombre, x in v.items():
            vid = x.get("id") if isinstance(x, dict) else x
            if vid:
                req[nombre] = vid
                if isinstance(x, dict) and x.get("id_otra_cuenta"):
                    o = x["id_otra_cuenta"]
                    alt[vid] = o if isinstance(o, list) else [o]   # una copia por cada otra cuenta donde se clonó
    except Exception:
        pass
    return req, alt


def voz_nueva():
    """(personaje, id) de una voz pedida por el dueño que aún puede no estar al alcance de ninguna clave (voz_gemini.json -> voces.<p>.nueva)."""
    try:
        v = json.load(open(os.path.join(RAIZ, "equipo", "voz_gemini.json"), encoding="utf-8"))["eleven_principal"]["voces"]
        return next(((p, x["nueva"]) for p, x in v.items() if isinstance(x, dict) and x.get("nueva")), (None, None))
    except Exception:
        return None, None


def ve_la_voz(clave, vid):
    try:
        r = urllib.request.Request(f"https://api.elevenlabs.io/v1/voices/{vid}", headers={"xi-api-key": clave})
        urllib.request.urlopen(r, timeout=20)
        return True
    except Exception:
        return False


def main():
    a, b, c3 = (os.environ.get(x, "").strip() for x in ("ELEVEN_KEY_A", "ELEVEN_KEY_B", "ELEVEN_KEY_C"))
    req, alt = voces_requeridas()
    quien_nueva, id_nueva = voz_nueva()
    cand = []
    for n, k in (("secreto ELEVENLABS_API_KEY_3", c3), ("secreto ELEVENLABS_API_KEY_2", b), ("secreto ELEVENLABS_API_KEY", a)):
        if not k:
            continue
        s = suscripcion(k)
        rest = (int(s["character_limit"]) - int(s["character_count"])) if s else None
        faltan, mapa = [], {}
        for nom, vid in sorted(req.items()):
            if not s or ve_la_voz(k, vid):
                if not s:
                    faltan.append(nom)
            elif vid in alt and any(ve_la_voz(k, c) for c in alt[vid]):
                mapa[vid] = next(c for c in alt[vid] if ve_la_voz(k, c))
            else:
                faltan.append(nom)
        ve_nueva = bool(id_nueva and s and ve_la_voz(k, id_nueva))
        if ve_nueva:   # con la voz nueva a mano, la anterior de ese personaje no hace falta en esta cuenta
            faltan = [x for x in faltan if x != quien_nueva]
            mapa.pop(req.get(quien_nueva), None)
        cand.append({"n": n, "k": k, "rest": rest, "faltan": faltan, "mapa": mapa, "s": s or {}, "nueva": ve_nueva})
    if not cand:
        print("Sin claves de ElevenLabs: las piezas con voz esperan."); return
    for c in cand:
        s = c["s"]
        print(f"Plan {c['n']}: tier={s.get('tier')} estado={s.get('status')} límite={s.get('character_limit')} "
              f"usado={s.get('character_count')} restante={c['rest']} reinicio_unix={s.get('next_character_count_reset_unix')} "
              f"voces_clonadas_límite={s.get('voice_limit')} pro_límite={s.get('professional_voice_limit')} "
              f"voces_que_no_ve={c['faltan'] or 'ninguna'} voces_con_copia={sorted(c['mapa'].values()) or 'ninguna'}")
    vivos = [c for c in cand if c["rest"] is not None]
    util = [c for c in vivos if c["rest"] >= MIN]
    completas = [c for c in (util or vivos) if not c["faltan"]]
    if completas:
        elegido = max(completas, key=lambda c: (c["nueva"], c["rest"]))
    elif vivos:
        # Ninguna cuenta ve todas las voces: la que vea más (y con saldo útil); empate -> más saldo.
        elegido = max(util or vivos, key=lambda c: (-len(c["faltan"]), c["rest"]))
        print("AVISO: ninguna cuenta ve todas las voces; se usa la que más ve. Faltan en la elegida:", elegido["faltan"])
    else:
        elegido = cand[0]
    if completas and len(completas) < len(util or vivos):
        print("Se descartaron por no ver todas las voces:", [c["n"] for c in (util or vivos) if c["faltan"]])
    print("Cuenta de ElevenLabs elegida:", elegido["n"], "| restante:", elegido["rest"],
          "| otras:", [(c["n"], c["rest"]) for c in cand if c is not elegido])
    print("::add-mask::" + elegido["k"])
    with open(os.environ["GITHUB_ENV"], "a") as f:
        f.write("ELEVENLABS_API_KEY=" + elegido["k"] + "\n")
        f.write("ELEVEN_VOZ_MAPA=" + json.dumps(elegido["mapa"]) + "\n")
        usa_nueva = elegido["nueva"] and not elegido["faltan"] and (elegido["rest"] or 0) >= MIN
        f.write("ELEVEN_VOZ_NUEVA=" + (id_nueva if usa_nueva else "") + "\n")
    if id_nueva:
        print(f"Voz nueva de {quien_nueva} ({id_nueva}): " + ("EN USO" if usa_nueva else "ninguna clave utilizable la ve; sigue la anterior"))


main()
