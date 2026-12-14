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
fuente = open(RUTA, encoding="utf-8").read()
LLAMADA = "asyncio.run(main())"
assert fuente.count(LLAMADA) == 1, "gen_episodios.py ha cambiado: revisar laboratorio/gen_borrador.py"
fuente = fuente.replace(LLAMADA, PARCHE + LLAMADA)
exec(compile(fuente, RUTA, "exec"), {"__name__": "__main__", "__file__": RUTA})
