"""Laboratorio de Vídeo · BORRADOR (voces gratuitas edge-tts).
Ejecuta herramientas/estudio/gen_episodios.py SIN modificarlo, pero añadiendo una voz gratuita para los personajes que en el flujo
solo tienen ElevenLabs (el padre de Rosa no figura en su tabla VOZ de edge-tts y daba KeyError en el borrador).
gen_episodios.py lanza main() al cargarse, por eso el parche se inyecta en el texto justo antes de esa llamada.
En el render DEFINITIVO no se usa este envoltorio: manda ElevenLabs como siempre.
Uso: python3 laboratorio/gen_borrador.py <eps.json> <carpeta_salida>"""
import os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA = os.path.join(RAIZ, "herramientas", "estudio", "gen_episodios.py")
sys.path.insert(0, os.path.dirname(RUTA))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.argv = [RUTA] + sys.argv[1:]

# voz del borrador del padre: hombre mayor, grave y algo lento (distinta de Felipe y de Jambo). Provisional; el definitivo usa su voz clonada.
PARCHE = 'VOZ.setdefault("padre", ("es-ES-AlvaroNeural", -10, -16))\n'
PARCHE += 'VOZ.setdefault("inspector", ("es-MX-JorgeNeural", -4, -6))\nNOMBRES.setdefault("inspector", "El Inspector")\n'   # 19/12/2026: voz gratuita del Inspector en el borrador (el definitivo usa ElevenLabs)

# voces gratuitas elegibles (laboratorio/voces_lab.py): sirven para personajes nuevos y para una línea concreta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voces_lab import VOCES_NUEVAS, VOZ_PADRE  # noqa: E402
try:
    import json
    for ep in json.load(open(sys.argv[1], encoding="utf-8")):
        for slug, d in (ep.get("personajes_extra") or {}).items():
            v = VOCES_NUEVAS.get(str(d.get("voz")), VOCES_NUEVAS["hombre"])
            PARCHE += f'VOZ.setdefault({slug!r}, {v!r})\nNOMBRES.setdefault({slug!r}, {str(d.get("nombre") or slug)!r})\n'
except Exception as e:  # noqa: BLE001
    print("gen_borrador: sin personajes nuevos:", str(e)[:100])
# voces elegidas por el dueño para una línea concreta (ep["voces_linea"] = [{h, v, vz}]): solo en el borrador, con voces edge-tts gratuitas
VOCES_LINEA = dict(VOCES_NUEVAS)
try:
    OV = {}
    for ep in json.load(open(sys.argv[1], encoding="utf-8")):
        for o in ep.get("voces_linea") or []:
            if o.get("vz") in VOCES_LINEA:
                OV[(o.get("h"), "".join(ch for ch in str(o.get("v")).lower() if ch.isalnum()))] = VOCES_LINEA[o["vz"]]
    if OV:
        PARCHE += f"""
_OV = {OV!r}
_tts_original = tts
async def tts(text, who, path, accion="habla", emo=None):
    k = (who, "".join(ch for ch in str(text).lower() if ch.isalnum()))
    if k not in _OV:
        return await _tts_original(text, who, path, accion, emo)
    antes = VOZ.get(who); VOZ[who] = _OV[k]
    try:
        return await _tts_original(text, who, path, accion, emo)
    finally:
        if antes is None: VOZ.pop(who, None)
        else: VOZ[who] = antes
"""
except Exception as e:  # noqa: BLE001
    print("gen_borrador: sin voces por línea:", str(e)[:100])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parche_decorados  # decorados con foto y más cambios de estancia (en memoria)
PARCHE += parche_decorados.parche(sys.argv[1])
fuente = open(RUTA, encoding="utf-8").read()
LLAMADA = "asyncio.run(main())"
assert fuente.count(LLAMADA) == 1, "gen_episodios.py ha cambiado: revisar laboratorio/gen_borrador.py"
fuente = fuente.replace(LLAMADA, PARCHE + LLAMADA)
exec(compile(fuente, RUTA, "exec"), {"__name__": "__main__", "__file__": RUTA})
