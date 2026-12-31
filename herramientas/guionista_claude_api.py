#!/usr/bin/env python3
"""Guionista de El Jambo por la API de Anthropic, en GitHub Actions (orden del dueño 22/12/2026: «el 1 de enero usamos la API que se renueva»).

30/12/2026 (orden del dueño: la tarea programada de Claude sigue «hasta que ponga la API»): esta vía NO releva sola el 1/1. Solo actúa cuando
además existe equipo/control/GUIONISTA_API_ACTIVO (se crea cuando el dueño diga que la API está puesta, apagando antes la tarea programada para
no escribir por duplicado). Sin clave, sin crédito o con cualquier fallo de la API termina bien con un aviso: sigue escribiendo la tarea. Mismo encargo (guionista_claude.preparar), mismo validador
(sketch_v11) y mismo crítico (equipo/guionista_claude/critico.md, en una llamada aparte que no ve el razonamiento). Antes de DESDE o sin el interruptor no hace nada.
Un guion que no pasa el validador o el crítico se descarta: nunca se guarda forzado.

Uso: python3 herramientas/guionista_claude_api.py     (ANTHROPIC_API_KEY en el entorno; lo lanza guionista_claude_api.yml)
"""
import contextlib
import datetime as dt
import io
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guionista_claude as GC
import sketch_v11 as SK

import bucle45 as BU   # noqa: E402

DESDE = dt.date(2027, 1, 1)
INTERRUPTOR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "equipo", "control", "GUIONISTA_API_ACTIVO")
MODELO = os.environ.get("GUIONISTA_MODELO", "claude-sonnet-5-6")
MAX_TOKENS = 16000
VUELTAS_VALIDADOR, VUELTAS_CRITICO = 3, 2
CRITERIOS = ("se_entiende", "un_solo_juego", "escalada_y_giro", "hace_reir", "personajes", "remate")
FINAL = ("## 8. ENTREGA (sin herramientas de archivos)\nBusca las noticias con web_search y responde con el array JSON completo dentro de un único bloque ```json … ```, "
         "sin nada después. El validador y un crítico independiente lo revisan y te devuelven los fallos.\n")


def encargo():
    """Texto del encargo de guionista_claude.preparar con el final adaptado, o None si no hace falta escribir."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        GC.preparar(None)
    txt = buf.getvalue()
    if txt.startswith("NO HACE FALTA"):
        print(txt.strip())
        return None
    corte = txt.find("## 8. EL EQUIPO Y CÓMO TERMINAR")
    if corte < 0 and "ESTRUCTURA FIJA" in txt:   # 31/12/2026: el encargo de bucle no lleva sección 8
        return txt + "\n" + FINAL
    if corte < 0:
        raise RuntimeError("el encargo ya no tiene la sección 8: hay que revisar guionista_claude_api.encargo")
    return txt[:corte] + FINAL


def pedir(cliente, mensajes, tools=None):
    """Una respuesta completa; continúa las pausas de la búsqueda web (stop_reason «pause_turn»). Devuelve el texto y el historial."""
    mensajes, partes = list(mensajes), []
    for _ in range(8):
        kw = {"tools": tools} if tools else {}
        r = cliente.messages.create(model=MODELO, max_tokens=MAX_TOKENS, messages=mensajes, **kw)
        partes += [b.text for b in r.content if getattr(b, "type", "") == "text"]
        mensajes.append({"role": "assistant", "content": r.content})
        if r.stop_reason != "pause_turn":
            return "".join(partes), mensajes
    raise RuntimeError("la búsqueda web no terminó")


def leer_json(texto):
    bloques = re.findall(r"```(?:json)?\s*(.*?)```", texto, re.S)
    for b in reversed(bloques or [texto]):
        try:
            d = json.loads(b.strip())
            return d if isinstance(d, list) else [d]
        except ValueError:
            continue
    raise ValueError("la respuesta no trae un JSON válido")


def fallos_validador(lote):
    out = {}
    for i, ep in enumerate(lote):
        if not isinstance(ep, dict):
            out[f"#{i}"] = ["no es un objeto JSON"]
            continue
        if BU.activo():
            ep.update(_bucle=True, _historia=True, _guion_v11=True)
            m = BU.validar(ep)
            if m:
                out[ep.get("slug") or f"#{i}"] = m
            continue
        ep["_guion_v9"] = ep["_guion_v11"] = ep["_historia"] = True
        motivos = [*SK.validar(ep), *GC.validar_gancho(ep)]   # las mismas comprobaciones que la tarea programada (30/12/2026)
        if motivos:
            out[ep.get("slug") or f"#{i}"] = motivos
    return out


def pasa(n):
    """Listón de critico.md: total >= 80 (orden del dueño 30/12/2026), ningún criterio < 13, SE ENTIENDE y REMATE >= 15."""
    try:
        v = [float(n[c]) for c in CRITERIOS]
    except (KeyError, TypeError, ValueError):
        return False
    return sum(v) >= 80 and min(v) >= 13 and v[0] >= 15 and v[-1] >= 15


def sin_explicaciones(lote):
    """El crítico lee lo que verá el espectador: con la premisa y el «por qué hace gracia» delante, entendía lo que el vídeo no contaba."""
    return [{**{k: e.get(k) for k in ("slug", "titulo_fijo", "set", "atrezo")}, "escenas": [{k: x.get(k) for k in ("e", "h", "t", "p")} for x in e.get("escenas") or []]} for e in lote]


def criticar(cliente, lote):
    """{slug: notas} del crítico, en una conversación nueva."""
    p = (GC._leer("critico.md") + "\n\n# REPARTO\n" + GC._leer("reparto.md") + "\n\n# SKETCHES\n" + json.dumps(sin_explicaciones(lote), ensure_ascii=False)
         + "\n\n# SALIDA\nEn lugar de la tabla, SOLO un bloque ```json con un array: [{\"slug\": …, " + ", ".join(f'"{c}": 0-20' for c in CRITERIOS)
         + ', "fallos": "escenas exactas y qué falla"}].')
    texto, _ = pedir(cliente, [{"role": "user", "content": p}])
    return {str(x.get("slug")): x for x in leer_json(texto) if isinstance(x, dict)}


def escribir(cliente):
    """Devuelve (aprobados, descartados={slug: motivo}). None si no hace falta escribir."""
    p = encargo()
    if p is None:
        return None
    tools = [{"type": "web_search_20250305", "name": "web_search", "max_uses": 12}]
    texto, hist = pedir(cliente, [{"role": "user", "content": p}], tools)
    lote, notas = [], {}
    for vuelta in range(VUELTAS_CRITICO + 1):
        for intento in range(VUELTAS_VALIDADOR + 1):
            try:
                lote = leer_json(texto)
                malos = fallos_validador(lote)
            except ValueError as e:
                lote, malos = [], {"json": [str(e)]}
            if not malos or intento == VUELTAS_VALIDADOR:
                break
            hist.append({"role": "user", "content": "El validador rechaza:\n" + json.dumps(malos, ensure_ascii=False)
                         + "\nCorrige solo eso y devuelve el array JSON completo en un bloque ```json."})
            texto, hist = pedir(cliente, hist, tools)
        buenos = [e for e in lote if isinstance(e, dict) and (e.get("slug") or "") not in malos]
        buenos = [e for e in buenos if not SK.validar(e)]
        if not buenos:
            return [], {k: "validador: " + "; ".join(v)[:300] for k, v in malos.items()}
        notas = criticar(cliente, buenos)
        flojos = {e["slug"]: notas.get(e["slug"], {}).get("fallos", "sin nota del crítico") for e in buenos if not pasa(notas.get(e["slug"], {}))}
        if not flojos or vuelta == VUELTAS_CRITICO:
            fuera = {k: "crítico: " + str(v)[:300] for k, v in flojos.items()}
            fuera.update({k: "validador: " + "; ".join(v)[:300] for k, v in malos.items()})
            return [e for e in buenos if e["slug"] not in flojos], fuera
        hist.append({"role": "user", "content": "El crítico pide reescribir:\n" + json.dumps(flojos, ensure_ascii=False)
                     + "\nCorrige solo lo señalado, deja iguales los demás y devuelve el array JSON completo en un bloque ```json."})
        texto, hist = pedir(cliente, hist, tools)


def main(hoy=None, cliente=None):
    hoy = hoy or dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).date()
    if hoy < DESDE:
        print(f"Aún no toca: hasta el {DESDE:%d/%m/%Y} escribe la tarea programada de Claude.")
        return 0
    if not os.path.exists(INTERRUPTOR):
        print("La API aún no está puesta (no existe equipo/control/GUIONISTA_API_ACTIVO): escribe la tarea programada de Claude.")
        return 0
    try:
        if cliente is None:
            if not os.environ.get("ANTHROPIC_API_KEY"):
                print("::warning::Falta el secreto ANTHROPIC_API_KEY: no escribo; no apagar la tarea programada de Claude")
                return 0
            import anthropic
            cliente = anthropic.Anthropic(max_retries=4, timeout=600.0)
        r = escribir(cliente)
    except Exception as e:   # sin crédito, clave rechazada, caída: un aviso, nunca un flujo en rojo
        print(f"::warning::La API de Anthropic no ha respondido ({type(e).__name__}: {str(e)[:200]}): no escribo; no apagar la tarea programada de Claude")
        return 0
    if r is None:
        return 0
    aprobados, fuera = r
    for k, v in fuera.items():
        print(f"DESCARTADO {k}: {v}")
    if not aprobados:
        print("::warning::Ningún guion ha pasado el listón en esta pasada")
        return 1
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(aprobados, f, ensure_ascii=False)
    return GC.guardar(f.name)


if __name__ == "__main__":
    sys.exit(main())
