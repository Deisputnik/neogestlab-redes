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

# personajes NUEVOS del dueño (laboratorio): voz gratuita según el tipo elegido y nombre para la etiqueta
VOCES_NUEVAS = {"hombre": ("es-ES-AlvaroNeural", 0, 0), "hombre_grave": ("es-ES-AlvaroNeural", -8, -14),
                "mujer": ("es-ES-ElviraNeural", 0, 0), "mujer_joven": ("es-ES-XimenaNeural", 4, 2), "mujer_mayor": ("es-ES-ElviraNeural", -8, -4)}
try:
    import json
    for ep in json.load(open(sys.argv[1], encoding="utf-8")):
        for slug, d in (ep.get("personajes_extra") or {}).items():
            v = VOCES_NUEVAS.get(str(d.get("voz")), VOCES_NUEVAS["hombre"])
            PARCHE += f'VOZ.setdefault({slug!r}, {v!r})\nNOMBRES.setdefault({slug!r}, {str(d.get("nombre") or slug)!r})\n'
except Exception as e:  # noqa: BLE001
    print("gen_borrador: sin personajes nuevos:", str(e)[:100])
fuente = open(RUTA, encoding="utf-8").read()
LLAMADA = "asyncio.run(main())"
assert fuente.count(LLAMADA) == 1, "gen_episodios.py ha cambiado: revisar laboratorio/gen_borrador.py"
fuente = fuente.replace(LLAMADA, PARCHE + LLAMADA)
exec(compile(fuente, RUTA, "exec"), {"__name__": "__main__", "__file__": RUTA})
