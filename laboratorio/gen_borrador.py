"""Laboratorio de Vídeo · BORRADOR (voces gratuitas edge-tts).
Lanza herramientas/estudio/gen_episodios.py SIN modificarlo, pero añadiendo una voz gratuita para los personajes que en el flujo
solo tienen ElevenLabs (el padre de Rosa no figura en su tabla VOZ de edge-tts y daba KeyError en el borrador).
En el render DEFINITIVO no se usa este envoltorio: manda ElevenLabs como siempre.
Uso: python3 laboratorio/gen_borrador.py <eps.json> <carpeta_salida>"""
import asyncio, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas", "estudio"))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.argv = ["gen_episodios.py"] + sys.argv[1:]   # gen_episodios lee argv al importarse
import gen_episodios as G  # noqa: E402

# voz del borrador del padre: hombre mayor, grave y algo lento (distinta de Felipe y de Jambo). Solo es provisional; el definitivo usa su voz clonada.
G.VOZ.setdefault("padre", ("es-ES-AlvaroNeural", -10, -16))

if __name__ == "__main__":
    asyncio.run(G.main())
