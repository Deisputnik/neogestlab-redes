#!/usr/bin/env python3
"""Laboratorio de Vídeo · paso 1: de prompt/guion/cambio a spec.json (el mismo formato que usa render/build.mjs).

Uso: python3 laboratorio/guion.py payload.json salida_spec.json [spec_base.json]
Entorno: GEMINI_API_KEY..._10 (las del repo, gratis). Sin claves o con error de Gemini se usa un reparto por frases (aviso en estado).
Modos del payload:
  prompt  -> una idea; Gemini escribe el guion y las escenas
  guion   -> un guion ya escrito; Gemini lo reparte en escenas SIN cambiar las palabras de la voz
  cambio  -> spec_base + instrucción en texto; Gemini devuelve el spec completo modificado
  spec    -> spec ya editado a mano en las tarjetas de la app; solo se normaliza
Nada de este script escribe fuera de la carpeta de trabajo ni toca cola/.
"""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas"))

MARTIN = "D7dkYvH17OKLgp4SLulf"          # Martin Osborne (ElevenLabs): voz de promos y datos
EDGE_DEF = "es-ES-AlvaroNeural"
ESTILOS = {"hook", "subtitle", "badge"}
PALABRAS_SEG = 2.5

SISTEMA = """Eres el guionista de vídeos verticales cortos (Reels, Shorts, TikTok) de Neogest Lab, en español de España, tono cercano y claro.
Devuelves SOLO un JSON con esta forma exacta:
{"titulo": "...", "post": {"texto": "...", "hashtags": ["#..."]},
 "scenes": [{"duration": 3.0,
   "background": {"type": "gradient"} | {"type": "image", "url": "<url de los fondos dados>"} | {"type": "video", "url": "<url de los fondos dados>", "trimStart": 0, "dim": 0.35},
   "texts": [{"text": "...", "style": "hook|subtitle|badge", "y": 0.34, "start": 0}],
   "voice": {"text": "frase que dice la voz"}}]}
Reglas:
- Escena 1 = gancho: el texto en pantalla del segundo cero tiene como máximo 8 palabras y no hay saludo ni presentación.
- Un capítulo largo se reparte en tantas escenas como haga falta (de 3 a 5 segundos cada una, máximo 60); no resumas ni recortes un guion que te den.
- Una idea por escena. La voz de cada escena es una o dos frases cortas (unas 2,5 palabras por segundo). `duration` es una estimación de lo que dura esa frase.
- En `text` puedes resaltar palabras con *asteriscos*. `y` va de 0.15 a 0.75 (fracción de la altura). `start` en segundos dentro de la escena.
- NO inventes funciones, cifras, precios, nombres ni datos que no estén en lo que te da el usuario. Si falta algo, no lo afirmes.
- Sin marcas ajenas, sin caras reconocibles, sin lenguaje agresivo.
- Usa solo las URLs de fondos que te den; si no hay ninguna, usa {"type": "gradient"}.
- El cierre de marca (isotipo y «By Neogest Lab») lo añade el motor: no lo escribas.
"""


def n_palabras(t):
    return len(re.findall(r"\w+", t or ""))


def cargar_json(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def gemini_json(usuario, max_tokens=16000):
    import cliente_gemini as CG
    cl = CG.crear()
    r = cl.messages.create(model="x", max_tokens=max_tokens, system=SISTEMA, messages=[{"role": "user", "content": usuario}])
    txt = "".join(b.text or "" for b in r.content if getattr(b, "type", "") == "text").strip()
    txt = re.sub(r"^```(?:json)?|```$", "", txt, flags=re.M).strip()
    return json.loads(txt)


def reparto_por_frases(texto, preset):
    """Sin Gemini: una escena por frase. La primera, con su texto como gancho (recortado a 8 palabras)."""
    frases = [f.strip() for f in re.split(r"(?<=[.!?¿?…])\s+|\n+", texto) if f.strip()]
    escenas = []
    for i, f in enumerate(frases[:60]):
        corto = " ".join(f.split()[:8]).rstrip(",;:")
        escenas.append({"duration": max(2.5, n_palabras(f) / PALABRAS_SEG + 0.4),
                        "background": {"type": "gradient"},
                        "texts": [{"text": corto if i == 0 else f, "style": "hook" if i == 0 else "subtitle", "y": 0.34 if i == 0 else 0.5}],
                        "voice": {"text": f}})
    return {"titulo": (frases[0] if frases else "Vídeo")[:80], "post": {"texto": texto[:400], "hashtags": []}, "scenes": escenas}


def aplicar_fondos(escenas, preset):
    fondos = [u for u in (preset.get("fondos") or []) if isinstance(u, str) and u.startswith("http")]
    if not fondos:
        for sc in escenas:
            if (sc.get("background") or {}).get("type") != "gradient":
                sc["background"] = {"type": "gradient"}
        return
    k = 0
    for sc in escenas:
        bg = sc.get("background") or {"type": "gradient"}
        if bg.get("type") == "gradient" or not str(bg.get("url", "")).startswith("http"):
            if preset.get("fondos_modo", "ciclo") == "ciclo":
                url = fondos[k % len(fondos)]
                k += 1
                es_video = re.search(r"\.(mp4|mov|webm)(\?|$)", url, re.I)
                bg = {"type": "video" if es_video else "image", "url": url, "trimStart": 0, "dim": preset.get("oscurecer", 0.35)}
        else:
            bg.setdefault("dim", preset.get("oscurecer", 0.35))
        sc["background"] = bg


def normalizar(data, preset, definitivo):
    escenas = data.get("scenes") or []
    if not escenas:
        raise SystemExit("El guion no tiene escenas")
    aplicar_fondos(escenas, preset)
    v = preset.get("voz") or {}
    motor = "elevenlabs" if (v.get("motor") == "eleven") else "edge"
    voz_id = v.get("id") or (MARTIN if motor == "elevenlabs" else EDGE_DEF)
    ritmo = preset.get("ritmo", "normal")
    pad, tail = {"rapido": (0.12, 0.05), "normal": (0.3, 0.1), "calmado": (0.6, 0.2)}.get(ritmo, (0.3, 0.1))
    for i, sc in enumerate(escenas):
        sc["duration"] = float(sc.get("duration") or 3)
        textos = []
        for tx in sc.get("texts") or []:
            if not str(tx.get("text", "")).strip():
                continue
            st = tx.get("style") if tx.get("style") in ESTILOS else "subtitle"
            textos.append({"text": str(tx["text"]), "style": st, "y": min(0.85, max(0.1, float(tx.get("y", 0.4)))),
                           **({"start": float(tx["start"])} if tx.get("start") else {})})
        sc["texts"] = textos
        voz = (sc.get("voice") or {}).get("text", "").strip()
        if voz:
            sc["voice"] = {"provider": "elevenlabs" if motor == "elevenlabs" else "edge", "voiceId": voz_id, "text": voz, "tail": tail}
            sc["pad"] = pad
            if preset.get("subtitulos") and not any(t["style"] == "subtitle" or t["text"].strip(" *") == voz for t in textos):
                sc["texts"].append({"text": voz if n_palabras(voz) <= 16 else " ".join(voz.split()[:16]) + "…", "style": "subtitle", "y": 0.72})
        else:
            sc.pop("voice", None)
    return {"brand": {"watermark": bool((preset.get("marca") or {}).get("firma", True))}, "scenes": escenas}


RAW = "https://raw.githubusercontent.com/Deisputnik/neogestlab-redes/main/render/fondos/"
# Capturas reales de pantalla que el repo ya tiene por app (las promos del flujo las usan de fondo: render/fondos/). Sin captura de esa app, degradado
# (el dueño puede pegar sus propias URLs en «Fondos» de los ajustes).
FONDOS_APP = {
    "gps-andaluz": [RAW + f for f in ("gps_v2_navegar.mp4", "gps_v2_radar.mp4", "gps_v2_guia.mp4", "gps_v2_musica_voces.mp4", "gps_v2_capas.mp4", "gps_v2_compartir.mp4", "gps_v2_descanso_zbe.mp4")],
    "patinete-al-dia": [RAW + "patinete_captura.mp4"],
}


def contexto_promo(preset):
    """Formato «Promo de app» (equipo/DIRECTIVA_VIGENTE.md §3 y cierre obligatorio): ANTES/DESPUÉS, solo funciones verificadas y cierre con la prueba gratuita."""
    slug = str(preset.get("app") or "").strip()
    ruta = os.path.join(AQUI, "..", "equipo", "hechos_verificados.json")
    app = ((cargar_json(ruta) or {}).get("apps") or {}).get(slug) if os.path.exists(ruta) else None
    if not app:
        raise SystemExit(f"Promo: la app «{slug}» no está en equipo/hechos_verificados.json (elige una de la lista)")
    cta = str(app.get("cta") or "").strip()
    if not cta or cta.lower().startswith("prueba gratuita"):   # cierre obligatorio de la directiva §3
        cta = "Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso"
    cierre = cta.rstrip(". ") + ". Enlace en el perfil."
    return (
        f"\n\nFORMATO PROMO DE APP «{app.get('nombre')}» (reglas del dueño, obligatorias):\n"
        "- Duración 25-45 s; el gancho (segundo cero) es una situación real de un autónomo o pyme o lo que NO hacen las demás apps (IA, cámara, lectura de documentos); nunca un saludo ni funciones básicas.\n"
        "- Estructura ANTES/DESPUÉS con bucle de retención: problema real → pregunta → la app lo resuelve en pantalla con datos ficticios → resultado.\n"
        "- Silencios ≤ 1,5 s. Ninguna app se presenta para un solo sector. Nunca la URL en pantalla: «Enlace en el perfil».\n"
        f"- SOLO puedes afirmar estas funciones verificadas (nada más, ninguna cifra ni precio inventados):\n  * " + "\n  * ".join(str(x) for x in app.get("hechos_verificados") or []) + "\n"
        f"- PROHIBIDO afirmar: {app.get('prohibido_afirmar') or '(nada extra)'}\n"
        f"- La ÚLTIMA escena (≤ 3 s) dice y escribe exactamente: «{cierre}»\n"
        "- Prohibido «comenta X y te envío» y «palabra clave → DM».\n"
        f"- Público: {app.get('publico') or 'autónomos y pymes'}.\n")


def main():
    payload = cargar_json(sys.argv[1])
    salida = sys.argv[2]
    base = cargar_json(sys.argv[3]) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else None
    modo, texto, preset = payload.get("modo", "prompt"), (payload.get("texto") or "").strip(), payload.get("preset") or {}
    avisos, meta = [], {}
    dur_obj = int(preset.get("duracion") or 30)
    extra = (preset.get("instrucciones") or "").strip()
    fondos = [u for u in (preset.get("fondos") or []) if isinstance(u, str)]
    promo = contexto_promo(preset) if preset.get("formato") == "promo" and modo != "spec" else ""
    if preset.get("formato") == "promo" and not [u for u in (preset.get("fondos") or []) if isinstance(u, str)]:
        preset["fondos"] = FONDOS_APP.get(str(preset.get("app") or ""), [])   # capturas reales de la app si el repo las tiene
        if preset["fondos"]:
            preset.setdefault("oscurecer", 0.35)
    ctx = promo + f"Duración objetivo: {dur_obj} s. Ritmo: {preset.get('ritmo', 'normal')}. Fondos disponibles: {fondos or 'ninguno (usa degradado)'}. {('Instrucciones fijas del usuario: ' + extra) if extra else ''}"
    try:
        if modo == "spec":
            data = payload.get("spec") or {}
            meta = {"titulo": payload.get("titulo", ""), "post": payload.get("post") or {}}
        elif modo == "cambio":
            if not base:
                raise SystemExit("Cambio sin versión base")
            data = gemini_json(f"{ctx}\n\nVersión actual (JSON):\n{json.dumps(base.get('spec_origen') or base, ensure_ascii=False)}\n\nCambio pedido por el usuario:\n{texto}\n\nDevuelve el JSON COMPLETO modificado. No cambies lo que no se pide.")
        elif modo == "guion":
            data = gemini_json(f"{ctx}\n\nGuion del usuario. Reparte este texto en escenas; la voz debe decir EXACTAMENTE estas palabras, sin añadir ni quitar:\n{texto}")
        else:
            data = gemini_json(f"{ctx}\n\nIdea del usuario:\n{texto}\n\nEscribe el guion y las escenas.")
    except SystemExit:
        raise
    except Exception as e:  # sin claves, cuota o respuesta no válida
        avisos.append(f"Gemini no respondió ({str(e)[:120]}): reparto por frases")
        if modo in ("prompt", "guion"):
            data = reparto_por_frases(texto, preset)
        elif modo == "cambio" and base:
            raise SystemExit("No se pudo aplicar el cambio: Gemini no respondió. Edita las tarjetas a mano o inténtalo luego.")
        else:
            raise
    meta = meta or {"titulo": data.get("titulo", ""), "post": data.get("post") or {}}
    spec = normalizar(data, preset, bool(payload.get("definitivo")))
    spec["_origen"] = {"modo": modo, "titulo": meta.get("titulo", ""), "post": meta.get("post", {})}
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
    with open(salida + ".avisos.json", "w", encoding="utf-8") as f:
        json.dump(avisos, f, ensure_ascii=False)
    print(f"spec: {len(spec['scenes'])} escenas; avisos: {avisos}")


if __name__ == "__main__":
    main()
