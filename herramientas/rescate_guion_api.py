#!/usr/bin/env python3
"""Agente de apoyo «Rescate de guion» vía API de Anthropic (10/12/2026, orden del dueño: «si hace falta algún agente de apoyo lo creamos por API»).

Cierra el hueco que dejaban Creador API (solo texto del post.json) y Guionista (solo episodios nuevos): una pieza de El Jambo ya guardada y
rechazada por Calidad o por el control de audio por el GUION (gancho, remate, muletillas, palabra que la voz dice mal) no la reescribía nadie.
Aquí se reescriben SOLO esas réplicas con Sonnet; `rescate_guion.py` aplica el cambio a guion.json y eps.json, pasa el validador del Guionista
y deja la pieza lista para renderizar (render_episodios.yml la recoge sola).

Seguridad de coste: MAX_PIEZAS por pasada, MAX_TURNOS por pieza y MAX_RESCATES por pieza (3; después la ve una persona). Sin piezas candidatas no se llama a la API.
Variables de entorno: GEMINI_API_KEY (y _2.._10). Desde el 14/12/2026 usa Gemini (herramientas/cliente_gemini.py), no Anthropic. Uso: python3 herramientas/rescate_guion_api.py
"""
import datetime
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import rescate_guion as RG

RAIZ = RG.RAIZ
COLA = RG.COLA
TABLON = os.path.join(RAIZ, "equipo", "tablon.md")
MODELO = "claude-sonnet-5"
MAX_PIEZAS = 3
MAX_TURNOS = 3
CLAVES_GUION = ("gancho", "r1", "remate", "guion", "guion.json", "muletilla", "coletilla", "palabra", "pronunci", "control_audio", "aprobado: false",
                "aprobado=false", "voz sintetizada", "no coincide", "faltan:", "sobran:", "v8", "risa")
HERRAMIENTAS = [
    {"name": "proponer_cambios",
     "description": "Cambios mínimos a las réplicas del guion. `buscar` es el texto EXACTO actual de la réplica. El código los aplica a guion.json y eps.json y pasa el validador; si lo rechaza te devuelve sus motivos.",
     "input_schema": {"type": "object", "properties": {
         "reemplazos": {"type": "array", "items": {"type": "object", "properties": {
             "buscar": {"type": "string"}, "v": {"type": "string"}, "emo": {"type": "string"}}, "required": ["buscar"]}},
         "inserciones": {"type": "array", "items": {"type": "object", "properties": {
             "despues_de": {"type": "string"}, "h": {"type": "string", "enum": ["jambo"]}, "v": {"type": "string"}, "emo": {"type": "string"}},
             "required": ["despues_de", "h", "v"]}, "maxItems": 2},
         "campos": {"type": "object", "description": "opcional: golpes_humor_negro (lista completa nueva) o coletillas, SOLO si una réplica citada ahí ha cambiado"},
         "motivo": {"type": "string", "description": "qué se arregla, en una línea"}}, "required": ["motivo"]}},
    {"name": "sin_arreglo",
     "description": "Ningún motivo es de guion (es de vídeo/render/texto del post) o no se puede arreglar sin cambiar la idea.",
     "input_schema": {"type": "object", "properties": {"explicacion": {"type": "string"}}, "required": ["explicacion"]}},
]


def _leer(ruta, tope=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            t = f.read()
        return t[:tope] if tope else t
    except OSError:
        return ""


def _json(ruta):
    try:
        return json.loads(_leer(ruta))
    except ValueError:
        return None


def candidatas():
    """Piezas de El Jambo rechazadas (calidad.json aprobado=false por motivos de guion/audio) o con control_audio.json aprobado=false."""
    res = []
    if not os.path.isdir(COLA):
        return res
    for pid in sorted(os.listdir(COLA)):
        d = os.path.join(COLA, pid)
        if "jambo" not in pid or not os.path.exists(os.path.join(d, "eps.json")):
            continue
        if (_json(f"{d}/guion.json") or {}).get("_historia"):   # 27/12/2026: el rescate reescribe con el formato antiguo (Neo, muletillas)
            continue
        post, cal, ca = _json(f"{d}/post.json") or {}, _json(f"{d}/calidad.json") or {}, _json(f"{d}/control_audio.json") or {}
        if cal.get("aprobado_por") == "dueño" or len(post.get("_rescates") or []) >= RG.MAX_RESCATES:
            continue
        motivos = [str(m) for m in (cal.get("motivos") or [])] if cal.get("aprobado") is False else []
        if ca.get("aprobado") is False:
            motivos.append("control_audio.json aprobado=false: " + json.dumps({k: ca.get(k) for k in ("faltan", "sobran", "frases") if ca.get(k)}, ensure_ascii=False)[:500])
        if motivos and any(k in " ".join(motivos).lower() for k in CLAVES_GUION):
            res.append({"pid": pid, "motivos": motivos, "como": cal.get("como_arreglarlo", ""), "hora": str(post.get("cuando") or "9999")})
    res.sort(key=lambda c: c["hora"])   # primero lo que sale antes
    return res


def sistema():
    return ("Eres el agente de apoyo «Rescate de guion» de Neogest Lab. Sigues al pie de la letra tu rol y las fichas de abajo. Respondes SOLO llamando a "
            "`proponer_cambios` (cambios mínimos) o a `sin_arreglo`.\n\n--- equipo/roles/rescate_guion.md ---\n" + _leer(os.path.join(RAIZ, "equipo/roles/rescate_guion.md"))
            + "\n\n--- equipo/personajes/jambo.md ---\n" + _leer(os.path.join(RAIZ, "equipo/personajes/jambo.md"), 5000)
            + "\n\n--- equipo/manual_humor.md (extracto) ---\n" + _leer(os.path.join(RAIZ, "equipo/manual_humor.md"), 9000))


def rescatar(cliente, sis, cand):
    pid = cand["pid"]
    d = os.path.join(COLA, pid)
    guion = _json(f"{d}/guion.json") or {}
    escenas = [{"e": e.get("e"), "h": e.get("h"), "emo": e.get("emo"), "v": e.get("v") or e.get("t")} for e in guion.get("escenas", [])]
    msg = (f"Pieza: {pid}\nGiro: {guion.get('giro')}\n\nMotivos del rechazo:\n" + json.dumps(cand["motivos"], ensure_ascii=False, indent=1)
           + "\n\ncomo_arreglarlo:\n" + json.dumps(cand["como"], ensure_ascii=False) + "\n\nEscenas actuales:\n" + json.dumps(escenas, ensure_ascii=False, indent=1))
    mensajes, res = [{"role": "user", "content": msg}], {"pid": pid, "ok": False, "nota": ""}
    for _ in range(MAX_TURNOS):
        r = cliente.messages.create(model=MODELO, max_tokens=2500, system=sis, tools=HERRAMIENTAS, thinking={"type": "disabled"}, messages=mensajes)
        mensajes.append({"role": "assistant", "content": r.content})
        llamadas = [b for b in r.content if getattr(b, "type", None) == "tool_use"]
        if not llamadas:
            res["nota"] = "sin llamada a herramienta"
            break
        bloques, fin = [], False
        for ll in llamadas:
            if ll.name == "sin_arreglo":
                res["nota"], fin = str(ll.input.get("explicacion", ""))[:300], True
                bloques.append({"type": "tool_result", "tool_use_id": ll.id, "content": "entendido"})
            elif ll.name == "proponer_cambios":
                out = RG.aplicar(pid, dict(ll.input))
                if out["ok"]:
                    res.update(ok=True, nota=str(ll.input.get("motivo", ""))[:300])
                    fin = True
                    bloques.append({"type": "tool_result", "tool_use_id": ll.id, "content": "aplicado; la pieza vuelve a renderizar"})
                else:
                    res["nota"] = "validador: " + " | ".join(out["motivos"])[:300]
                    bloques.append({"type": "tool_result", "tool_use_id": ll.id, "is_error": True,
                                    "content": "NO aplicado. Motivos del validador (corrige y vuelve a llamar): " + json.dumps(out["motivos"], ensure_ascii=False)})
            else:
                bloques.append({"type": "tool_result", "tool_use_id": ll.id, "is_error": True, "content": "herramienta desconocida"})
        mensajes.append({"role": "user", "content": bloques})
        if fin:
            break
    return res


def linea_tablon(resultados, total):
    ahora = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    if not total:
        return f"{ahora} · Rescate de guion (API) · sin piezas rechazadas por guion o audio · nada"
    partes = [f"{r['pid']} {'reescrita y a renderizar' if r['ok'] else 'sin arreglo'}: {r['nota']}" for r in resultados]
    return f"{ahora} · Rescate de guion (API) · {len(resultados)} de {total} candidatas: " + " · ".join(partes)


def main():
    import cliente_gemini   # 14/12/2026: la API de Anthropic está sin acceso; el mismo agente habla con Gemini (gratis)
    cands = candidatas()
    resultados = []
    if cands:
        try:
            cliente = cliente_gemini.crear()
        except cliente_gemini.ErrorGemini as e:
            print(str(e), file=sys.stderr)
            return 1
        sis = sistema()
        for c in cands[:MAX_PIEZAS]:
            try:
                resultados.append(rescatar(cliente, sis, c))
            except Exception as e:   # un fallo de red o de cuota no tumba la pasada
                resultados.append({"pid": c["pid"], "ok": False, "nota": f"error: {e}"})
    linea = linea_tablon(resultados, len(cands))
    with open(TABLON, "a", encoding="utf-8") as f:
        f.write(linea + "\n")
    print(linea)
    return 0


if __name__ == "__main__":
    sys.exit(main())
