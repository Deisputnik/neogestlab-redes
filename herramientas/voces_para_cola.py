#!/usr/bin/env python3
"""Voces Gemini del reparto no-Neo para los episodios de cola/ que va a renderizar la pasada (29/11/2026).

Para cada cola/<id>/ con eps.json y post.json, sin video_externo y sin cola/<id>/voces/ (los mismos que elige
render/orquestar_episodios.mjs: orden alfabético, hasta MAX_PIEZAS, o solo PIEZA) construye UN pedido conjunto
(/tmp/voces_pedido.json, así cada personaje gasta UNA petición Gemini por pasada) y encadena con voces_gemini.py
preparar -> generar -> cortar -> reparar. Los mp3 y <NNN>_voces.json se copian a cola/<id>/voces/, donde el orquestador los recoge.
voces/ está en .gitignore: los binarios nunca llegan a main.

Nunca tumba el render: sin GEMINI_API_KEY, con 429 o con cualquier fallo sale con código 0 y el orquestador sigue con edge-tts.
Cuota gratuita: 10 peticiones al día por modelo (voces_gemini.py ya prueba el segundo modelo si el primero da 429).
Un episodio solo se copia si todas sus réplicas salieron bien (informe.json sin «repetir» ni personajes sin audio).
"""
import glob, json, os, shutil, subprocess, sys

RAIZ = os.getcwd()
HERR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voces_gemini.py")
PEDIDO = "/tmp/voces_pedido.json"
SALIDA = "/tmp/voces_cola"


def pendientes():
    solo = os.environ.get("PIEZA", "").strip()
    maximo = int(os.environ.get("MAX_PIEZAS") or 4)
    res = []
    for n in sorted(os.listdir("cola")):
        if solo and n != solo:
            continue
        d = f"cola/{n}"
        if not (os.path.exists(f"{d}/eps.json") and os.path.exists(f"{d}/post.json")) or os.path.isdir(f"{d}/voces"):
            continue
        try:
            post = json.load(open(f"{d}/post.json", encoding="utf-8"))
        except Exception:
            continue
        if post.get("video_externo") or (not solo and (post.get("_intentos_render") or 0) >= 3):
            continue
        res.append(n)
    # mismo corte que el orquestador: se cuenta sobre todos los pendientes (también los que ya traen voces)
    return res[:maximo]


def correr(*args):
    p = subprocess.run([sys.executable, HERR, *args], text=True, capture_output=True)
    print(p.stdout[-1500:], p.stderr[-800:], flush=True)
    return p.returncode


def main():
    if not os.environ.get("GEMINI_API_KEY"):
        print("voces_para_cola: sin GEMINI_API_KEY, el reparto saldrá con edge-tts."); return
    ids = pendientes()
    if not ids:
        print("voces_para_cola: ningún episodio pendiente sin voces."); return
    base = json.load(open("equipo/voces_gemini/pedido.json", encoding="utf-8"))
    episodios = []
    for n in ids:
        eps = json.load(open(f"cola/{n}/eps.json", encoding="utf-8"))
        ep = dict(eps[0] if isinstance(eps, list) else eps)
        ep["slug"] = n   # el orquestador busca <NNN>_ = n[:3]; voces_gemini.py nombra por slug[:3]
        episodios.append(ep)
    json.dump({"modelos": base.get("modelos"), "episodios": episodios}, open(PEDIDO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    shutil.rmtree(SALIDA, ignore_errors=True); os.makedirs(SALIDA)
    print("voces_para_cola: generando voces para", ", ".join(ids), flush=True)
    if correr("preparar", PEDIDO, SALIDA) or correr("generar", PEDIDO, SALIDA) not in (0, 1):
        print("voces_para_cola: generar falló; se sigue con lo que haya.")
    if not glob.glob(f"{SALIDA}/lote_*.wav"):
        print("voces_para_cola: Gemini no devolvió audio (¿cuota agotada o 429?). Edge-tts de respaldo."); return
    if correr("cortar", PEDIDO, SALIDA):
        print("voces_para_cola: cortar dejó réplicas por repetir; reparar...")
    if correr("reparar", PEDIDO, SALIDA):
        print("voces_para_cola: quedan réplicas sin reparar.")
    try:
        inf = json.load(open(f"{SALIDA}/informe.json", encoding="utf-8"))
    except Exception:
        inf = {}
    malas = {x["replica"] for x in inf.get("repetir") or []}
    sin_audio = {q for q, v in inf.items() if q != "repetir" and (isinstance(v, str) or (isinstance(v, dict) and v.get("error")))}
    for n in ids:
        p = n[:3]
        if not os.path.exists(f"{SALIDA}/{p}_voces.json"):
            print(f"voces_para_cola: {n}: sin {p}_voces.json, edge-tts."); continue
        if sin_audio or any(m.startswith(p + "_") for m in malas):
            print(f"voces_para_cola: {n}: voces incompletas (repetir {sorted(m for m in malas if m.startswith(p + '_'))}, sin audio {sorted(sin_audio)}), edge-tts."); continue
        dst = f"cola/{n}/voces"; os.makedirs(dst, exist_ok=True)
        for f in glob.glob(f"{SALIDA}/{p}_[0-9]*.mp3") + [f"{SALIDA}/{p}_voces.json"]:
            shutil.copy(f, dst)
        print(f"voces_para_cola: {n}: voces Gemini listas en {dst}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:   # nunca tumba el render
        print(f"voces_para_cola: error {type(e).__name__}: {e}; se sigue con edge-tts.")
    sys.exit(0)
