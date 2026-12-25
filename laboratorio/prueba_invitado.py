import json, os, shutil, sys, glob
from unittest import mock
sys.path.insert(0, "herramientas")
import invitados as I, voces_para_cola as VC, gemini_claves as GC
n = "999_prueba_invitado"; os.makedirs(f"cola/{n}", exist_ok=True)
frases = {"ojopollo": "El del chándal se llevó la tele a las tres.", "anfeta": "Ya está, bueno, casi, espera que se me quema el arroz.", "ruskis": "Los papeles están en regla, pero son de otra mercancía."}
json.dump([{"slug": n, "capitulo": 221, "escenas": [{"h": q, "e": "gag", "emo": "seco", "v": v, "p": [q]} for q, v in frases.items()]}], open(f"cola/{n}/eps.json", "w"), ensure_ascii=False)
antes = GC.cargar(GC.GASTO, GC.leer_claves())["claves"]
I.preparar_voces([n], VC.leer_eps_crudo, lambda x: "prueba", lambda *a: mock.Mock(returncode=1))
despues = GC.cargar(GC.GASTO, GC.leer_claves())["claves"]
r = "laboratorio/resultado_invitado"; os.makedirs(r, exist_ok=True)
for f in glob.glob(f"/tmp/invitado/{n}/*.json") + glob.glob(f"cola/{n}/invitado/*"):
    if not f.endswith("pedido.json"):
        shutil.copy(f, r)
json.dump({"huecos_presentes": [h for h, _ in GC.leer_claves()], "antes": {k: v.get("peticiones") for k, v in antes.items()},
           "despues": {k: v.get("peticiones") for k, v in despues.items()}, "con_audio": sorted(I.con_audio(n))}, open(f"{r}/resumen.json", "w"))
