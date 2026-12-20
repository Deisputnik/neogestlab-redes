"""Laboratorio de Vídeo · PRUEBA DE VOZ de una línea (gratis, edge-tts), para oírla antes de renderizar.
Usa la MISMA función de voz del borrador (herramientas/estudio/gen_episodios.py sin modificarlo): mismas voces, emoción y ritmo por frases.
Entrada: variable PAYLOAD (json: texto, h, emo, vz, voz_personaje) y argumento = ruta del mp3 de salida. No toca nada del flujo."""
import asyncio, json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA = os.path.join(RAIZ, "herramientas", "estudio", "gen_episodios.py")
sys.path.insert(0, os.path.dirname(RUTA))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voces_lab import VOCES_NUEVAS, VOZ_PADRE  # noqa: E402

p = json.loads(os.environ["PAYLOAD"])
texto = " ".join(str(p.get("texto") or "").split())[:400]
h = str(p.get("h") or "felipe")
salida = sys.argv[1]
assert texto, "no hay texto"

open("/tmp/vacio.json", "w").write("[]")   # gen_episodios.py lee al cargarse la lista de episodios: aquí, ninguno
sys.argv = [RUTA, "/tmp/vacio.json", "/tmp/vacio"]
fuente = open(RUTA, encoding="utf-8").read()
LLAMADA = "asyncio.run(main())"
assert fuente.count(LLAMADA) == 1, "gen_episodios.py ha cambiado: revisar laboratorio/voz_prueba.py"
ns = {"__name__": "gen_episodios_voz", "__file__": RUTA}
exec(compile(fuente.replace(LLAMADA, ""), RUTA, "exec"), ns)
VOZ = ns["VOZ"]
VOZ.setdefault("padre", VOZ_PADRE)
if p.get("vz") in VOCES_NUEVAS:                       # voz elegida para esta línea
    VOZ[h] = VOCES_NUEVAS[p["vz"]]
elif h not in VOZ:                                    # personaje nuevo: la voz con que se creó
    VOZ[h] = VOCES_NUEVAS.get(str(p.get("voz_personaje")), VOCES_NUEVAS["hombre"])
emo = p.get("emo") if p.get("emo") in ns["EMO_VOZ"] else "normal"
palabras = asyncio.run(ns["tts"](texto, h, salida, "habla", emo))
print(f"voz: {VOZ[h][0]} · emoción {emo} · {len(palabras)} palabras · {os.path.getsize(salida)} bytes")
