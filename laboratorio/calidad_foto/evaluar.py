"""Prueba de un solo uso (25/12/2026): puntúa con la Calidad de respaldo (Gemini) el cap. 675 con fondos de dibujo y de foto. No escribe en el repo."""
import os, shutil, sys, tempfile, time
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "herramientas"))
import calidad_api as CA
import calidad_gemini as G

ORIGEN = os.path.join(CA.COLA, "675_jambo_tele_pingueinos_sindy")
tmp = tempfile.mkdtemp()
CA.COLA = tmp
CA._guardar_en_stash = lambda *a, **k: None
actual = {}
def bajar(pid, post, destino):
    shutil.copy(actual["mp4"], destino)
    return "asset"
CA.descargar_video = bajar
cliente = G.ClienteGemini()
for vuelta in (1, 2):
    for modo in ("dibujo", "foto"):
        pid = "675_jambo_tele_pingueinos_sindy"
        shutil.rmtree(os.path.join(tmp, pid), ignore_errors=True)
        shutil.copytree(ORIGEN, os.path.join(tmp, pid))
        os.remove(os.path.join(tmp, pid, "calidad.json"))
        actual["mp4"] = os.path.join(AQUI, modo + ".mp4")
        r = G.evaluar_pieza(cliente, CA._sistema(), pid, limite=time.monotonic() + 240)
        cal = CA._leer_json(os.path.join(tmp, pid, "calidad.json")) or {}
        print("RESULTADO", vuelta, modo, r.get("nota"), r.get("aprobado"), (cal.get("respaldo") or {}).get("modelo"), "|", r.get("resumen"), "|", cal.get("motivos"), flush=True)
        time.sleep(20)
