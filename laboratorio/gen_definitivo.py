"""Laboratorio de Vídeo · DEFINITIVO (ElevenLabs). Ejecuta herramientas/estudio/gen_episodios.py SIN modificarlo (voces como siempre) y solo inyecta, en memoria,
los decorados elegidos por el dueño (ver parche_decorados.py). Uso: python3 laboratorio/gen_definitivo.py <eps.json> <carpeta_salida>"""
import os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA = os.path.join(RAIZ, "herramientas", "estudio", "gen_episodios.py")
sys.path.insert(0, os.path.dirname(RUTA))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parche_decorados  # noqa: E402
sys.argv = [RUTA] + sys.argv[1:]
fuente = open(RUTA, encoding="utf-8").read()
LLAMADA = "asyncio.run(main())"
assert fuente.count(LLAMADA) == 1, "gen_episodios.py ha cambiado: revisar laboratorio/gen_definitivo.py"
fuente = fuente.replace(LLAMADA, parche_decorados.parche(sys.argv[1]) + LLAMADA)
exec(compile(fuente, RUTA, "exec"), {"__name__": "__main__", "__file__": RUTA})
