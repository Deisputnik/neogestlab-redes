#!/usr/bin/env python3
"""Prueba A/B ciega de los guiones v9 (11/12/2026) SIN tocar producción.

Genera N guiones con el prompt NUEVO (v9) y N con el prompt ANTERIOR (el de antes de la orden del dueño del 11/12/2026), los mezcla sin etiquetas y los
pasa por el mismo evaluador (autocrítica con el test del hilo + comprobaciones mecánicas + métricas de estructura). La clave de qué guion es de qué
brazo solo se escribe aparte (`clave.json`), después de evaluar.

NO escribe en cola/, pendientes/, publicados/ ni memoria de la serie; NO lanza render ni gasta voz; solo Gemini gratis. Salida: carpeta --salida
(artefacto del workflow `prueba_guiones_v9.yml`). Reintentos con espera ante 503/429 (los hace `guionista_gemini._llamar_gemini`). Gasto de claves:
las huecos 2..10 van primero y la clave del Guionista (hueco 1) solo si no queda otra; tope de llamadas `--max-llamadas`.

Uso: python3 herramientas/prueba_guiones_v9.py [--n 6] [--lote 3] [--salida /tmp/prueba_v9] [--max-llamadas 45] [--semilla 11]
"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini_claves as GC
import guionista_gemini as G
import autocritica_gemini as AC
import hilo_guion as HG
import guino_pais as GP
import diagnostico_guiones as DG

ESPERA_ENTRE_LLAMADAS = 4   # s: el plan gratuito limita peticiones por minuto
LLAMADAS = {"n": 0, "max": 45}
RONDAS = 1   # una sola ronda de corrección: con 503/429 del plan gratuito, más rondas solo alargan la prueba


def _preparar_claves():
    """Hueco 1 (la clave del Guionista) al final: solo se usa si las demás no responden."""
    presentes = GC.leer_claves()
    orden = [x for x in presentes if x[0] != 1] + [x for x in presentes if x[0] == 1]
    G._ROTOR = GC.Rotor(presentes=orden)
    return [h for h, _ in orden]


def llamar(prompt):
    if LLAMADAS["n"] >= LLAMADAS["max"]:
        print(f"Tope de {LLAMADAS['max']} llamadas alcanzado: no se pide más.")
        return None
    LLAMADAS["n"] += 1
    time.sleep(ESPERA_ENTRE_LLAMADAS)
    return G._llamar_gemini(prompt)


def generar_brazo(nombre, v9, n, lote, cap_inicio):
    """Genera `n` guiones válidos con el prompt v9 o el anterior. Devuelve (aceptados, informe). Mismo bucle de corrección que producción, sin efectos secundarios."""
    G._siguiente_capitulo = lambda: cap_inicio   # mismos capítulos (y mismo plan de guiños) para los dos brazos
    aceptados, informe = [], {"pedidos": 0, "primera_pasada_ok": 0, "primera_pasada_total": 0, "rechazos_primera_pasada": [], "tandas": 0, "borradores": []}
    tandas = 0
    while len(aceptados) < n and tandas < 2:
        tandas += 1
        informe["tandas"] = tandas
        guiones = llamar(G._prompt(lote, v9=v9))
        if guiones is None:
            break
        if not isinstance(guiones, list):
            guiones = [guiones]
        informe["pedidos"] += lote
        lote_ = guiones
        for ronda in range(RONDAS + 1):
            malos = []
            for ep in lote_:
                if not isinstance(ep, dict):
                    continue
                if v9:
                    ep["_guion_v9"] = True
                motivos = G._validar(ep)
                if ronda == 0:
                    informe["borradores"].append(json.loads(json.dumps(ep)))   # el borrador tal como lo escribió el modelo, antes de corregir
                    informe["primera_pasada_total"] += 1
                    informe["primera_pasada_ok"] += not motivos
                    if motivos:
                        informe["rechazos_primera_pasada"].append(motivos)
                if not motivos:
                    ep["_ronda"] = ronda
                    aceptados.append(ep)
                else:
                    malos.append((ep, motivos))
            largos = [(ep, m) for ep, m in malos if G._solo_largo(m)]
            if largos:
                G._recortar_frases(largos)
                malos = [(ep, m) for ep, m in malos if not G._solo_largo(m)]
                for ep, _ in largos:
                    m2 = G._validar(ep)
                    if not m2:
                        ep["_ronda"] = ronda
                        aceptados.append(ep)
                    else:
                        malos.append((ep, m2))
            if not malos or ronda == RONDAS:
                break
            corregidos = llamar(G._prompt_correccion(malos))
            if isinstance(corregidos, dict):
                corregidos = [corregidos]
            if not isinstance(corregidos, list) or not corregidos:
                break
            lote_ = corregidos
    print(f"[{nombre}] aceptados {len(aceptados)}/{n} en {tandas} tanda(s); primera pasada {informe['primera_pasada_ok']}/{informe['primera_pasada_total']}")
    return aceptados[:n], informe


def _para_el_modelo(ep):
    """Lo que ve el evaluador: sin marcas que delaten el brazo (ni `_guion_v9`, ni `premisa_una_frase`, ni `guino_pais`, ni `_ronda`)."""
    c = json.loads(json.dumps(ep))
    for k in ("_guion_v9", "premisa_una_frase", "guino_pais", "_ronda"):
        c.pop(k, None)
    return c


def evaluar(ep):
    ciego = _para_el_modelo(ep)
    viejo = G._validar(json.loads(json.dumps(ciego)))      # el validador de antes (sin reglas v9), antes de poner el caso_id de prueba
    cr = ciego.get("caso_real")
    if isinstance(cr, dict) and cr.get("resumen") and not cr.get("caso_id"):
        cr["caso_id"] = "prueba"   # el caso_id lo asigna después la producción; aquí no debe tapar lo que se quiere medir (igual en A y B)
    riesgo, motivos, extra = AC.evaluar(ciego, llamar=lambda p: llamar(p))
    mec_v9 = HG.comprobar({**ciego, "_guion_v9": True})   # gancho + hilo mecánicos v9 aplicados a TODOS por igual (sin premisa ni guiño)
    est = DG.estructura(ciego) or {}
    hilo = extra.get("hilo") or {}
    risa = extra.get("risa") or {}
    return {
        "riesgo_rechazo": riesgo, "n_motivos": len(motivos), "motivos": motivos, "fuente": extra.get("fuente"),
        "pasa_validador_antiguo": not viejo, "pasa_gancho_hilo_mecanico_v9": not mec_v9, "motivos_mecanicos_v9": mec_v9,
        "golpes_con_mecanismo": len(risa.get("golpes_con_mecanismo") or []) if risa else None,
        "gancho_pregunta_abierta": risa.get("gancho_pregunta_abierta") if risa else None,
        "escenas_que_no_avanzan": hilo.get("escenas_que_no_avanzan"), "giro_deriva_premisa": hilo.get("giro_deriva_premisa", True) if hilo else None,
        "remate_cierra_hilo": hilo.get("remate_cierra_hilo", True) if hilo else None, "salta_de_tema": hilo.get("salta_de_tema", False) if hilo else None,
        "estructura": est,
    }


def _elegibles(aceptados, borradores, n):
    """Guiones que evalúa el modelo: los aceptados y, si faltan, borradores de primera pasada que pasan el validador ANTIGUO (el mismo listón mínimo para A y B)."""
    usados = {json.dumps(e, sort_keys=True) for e in aceptados}
    out = list(aceptados)
    extra = [b for b in borradores if isinstance(b, dict) and json.dumps(b, sort_keys=True) not in usados]
    random.shuffle(extra)
    for b in extra:
        if len(out) >= n:
            break
        c = json.loads(json.dumps(b))
        c.pop("_guion_v9", None)
        if not G._validar(c):
            out.append(b)
    return out[:n]


def mecanico_borradores(informes):
    """Medidas mecánicas sobre TODOS los borradores de primera pasada de cada brazo (sin modelo evaluador; mismo rasero para A y B)."""
    out = {}
    for b in ("A", "B"):
        filas = []
        for ep in informes[b]["borradores"]:
            if not isinstance(ep, dict):
                continue
            c = _para_el_modelo(ep)
            antiguo = not G._validar(json.loads(json.dumps(c)))
            mec = HG.comprobar({**c, "_guion_v9": True})
            est = DG.estructura(c) or {}
            filas.append({"antiguo": antiguo, "gancho_hilo": not mec, "est": est})
        out[b] = filas
    return out


def _media(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 2) if xs else None


def _tasa(xs):
    xs = [x for x in xs if x is not None]
    return f"{sum(1 for x in xs if x)}/{len(xs)}" if xs else "n/d"


def resumen_md(res, informes):
    L = ["# Prueba A/B ciega de guiones v9", "",
         "A = prompt anterior · B = prompt v9. Mismo evaluador (autocrítica con test del hilo + mecánicas), sin etiquetas.", "",
         "| medida | A (anterior) | B (v9) |", "|---|---|---|"]
    def fila(nombre, f):
        L.append(f"| {nombre} | {f('A')} | {f('B')} |")
    por = {b: [r for r in res if r["brazo"] == b] for b in ("A", "B")}
    fila("guiones evaluados", lambda b: len(por[b]))
    fila("primera pasada del validador de producción (sin corregir)", lambda b: f"{informes[b]['primera_pasada_ok']}/{informes[b]['primera_pasada_total']}")
    fila("pasan el validador antiguo", lambda b: _tasa([r["ev"]["pasa_validador_antiguo"] for r in por[b]]))
    fila("pasan gancho+hilo mecánico v9", lambda b: _tasa([r["ev"]["pasa_gancho_hilo_mecanico_v9"] for r in por[b]]))
    fila("autocrítica SIN riesgo de rechazo (aprobados)", lambda b: _tasa([not r["ev"]["riesgo_rechazo"] for r in por[b]]))
    fila("motivos de autocrítica por guion (media)", lambda b: _media([r["ev"]["n_motivos"] for r in por[b]]))
    fila("golpes con mecanismo (media; mínimo exigido 4)", lambda b: _media([r["ev"]["golpes_con_mecanismo"] for r in por[b]]))
    fila("gancho con pregunta abierta", lambda b: _tasa([r["ev"]["gancho_pregunta_abierta"] for r in por[b]]))
    fila("escenas que no avanzan (media)", lambda b: _media([len(r["ev"]["escenas_que_no_avanzan"]) if r["ev"]["escenas_que_no_avanzan"] is not None else None for r in por[b]]))
    fila("giro sale de la premisa", lambda b: _tasa([r["ev"]["giro_deriva_premisa"] for r in por[b]]))
    fila("remate cierra el hilo", lambda b: _tasa([r["ev"]["remate_cierra_hilo"] for r in por[b]]))
    fila("salta de tema", lambda b: _tasa([r["ev"]["salta_de_tema"] for r in por[b]]))
    fila("palabras de voz (media)", lambda b: _media([r["ev"]["estructura"].get("palabras") for r in por[b]]))
    fila("palabras del gancho (media)", lambda b: _media([r["ev"]["estructura"].get("gancho_palabras") for r in por[b]]))
    fila("palabras hasta el conflicto (media)", lambda b: _media([r["ev"]["estructura"].get("palabras_hasta_conflicto") for r in por[b]]))
    fila("giro = golpe de risa", lambda b: _tasa([r["ev"]["estructura"].get("giro_es_risa") for r in por[b]]))
    fila("título «Cuando…»", lambda b: _tasa([r["ev"]["estructura"].get("titulo_cuando") for r in por[b]]))
    return "\n".join(L) + "\n"


def resumen_mecanico_md(mec):
    L = ["", "## Sobre todos los borradores de primera pasada (mecánico, sin modelo evaluador)", "",
         "| medida | A (anterior) | B (v9) |", "|---|---|---|"]
    def fila(nombre, f):
        L.append(f"| {nombre} | {f('A')} | {f('B')} |")
    fila("borradores", lambda b: len(mec[b]))
    fila("pasan el validador antiguo", lambda b: _tasa([r["antiguo"] for r in mec[b]]))
    fila("pasan gancho+hilo mecánico v9", lambda b: _tasa([r["gancho_hilo"] for r in mec[b]]))
    fila("palabras del gancho (media)", lambda b: _media([r["est"].get("gancho_palabras") for r in mec[b]]))
    fila("palabras hasta el conflicto (media)", lambda b: _media([r["est"].get("palabras_hasta_conflicto") for r in mec[b]]))
    fila("giro = golpe de risa", lambda b: _tasa([r["est"].get("giro_es_risa") for r in mec[b]]))
    fila("título «Cuando…»", lambda b: _tasa([r["est"].get("titulo_cuando") for r in mec[b]]))
    fila("palabras de voz (media)", lambda b: _media([r["est"].get("palabras") for r in mec[b]]))
    return "\n".join(L) + "\n"


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    def opt(nombre, defecto):
        return type(defecto)(argv[argv.index(nombre) + 1]) if nombre in argv else defecto
    n, lote, salida = opt("--n", 6), opt("--lote", 3), opt("--salida", "/tmp/prueba_v9")
    LLAMADAS["max"] = opt("--max-llamadas", 45)
    random.seed(opt("--semilla", 11))
    os.makedirs(salida, exist_ok=True)
    huecos = _preparar_claves()
    if not huecos:
        print("Sin claves de Gemini en el entorno: no se puede hacer la prueba.")
        return 1
    print(f"Claves presentes (huecos, la 1 al final): {huecos}")
    cap0 = G._siguiente_capitulo()
    cap_inicio = next(c for c in range(cap0, cap0 + 40) if GP.toca_guino(c))   # la primera tanda lleva un capítulo con guiño para poder probarlo
    informes, brazos = {}, {}
    for nombre, v9 in (("B", True), ("A", False)):
        brazos[nombre], informes[nombre] = generar_brazo(nombre, v9, n, lote, cap_inicio)
        with open(os.path.join(salida, f"bruto_{nombre}.json"), "w", encoding="utf-8") as f:
            json.dump(brazos[nombre], f, ensure_ascii=False, indent=1)
        with open(os.path.join(salida, f"borradores_{nombre}.json"), "w", encoding="utf-8") as f:
            json.dump(informes[nombre]["borradores"], f, ensure_ascii=False, indent=1)
        brazos[nombre] = _elegibles(brazos[nombre], informes[nombre]["borradores"], n)
    todos = [(b, ep) for b in ("A", "B") for ep in brazos.get(b, [])]
    random.shuffle(todos)
    clave, ciego, res = {}, [], []
    for i, (b, ep) in enumerate(todos, 1):
        gid = f"G{i:02d}"
        clave[gid] = b
        ciego.append({"id": gid, "guion": _para_el_modelo(ep)})
    with open(os.path.join(salida, "ciego.json"), "w", encoding="utf-8") as f:
        json.dump(ciego, f, ensure_ascii=False, indent=1)
    for gid, (b, ep) in zip(clave, todos):
        ev = evaluar(ep)
        res.append({"id": gid, "brazo": b, "ev": ev})
        print(f"{gid} evaluado (brazo oculto): riesgo={ev['riesgo_rechazo']} motivos={ev['n_motivos']}")
    with open(os.path.join(salida, "clave.json"), "w", encoding="utf-8") as f:
        json.dump(clave, f, ensure_ascii=False, indent=1)
    with open(os.path.join(salida, "evaluacion.json"), "w", encoding="utf-8") as f:
        json.dump({"informes_generacion": {k: {a: b for a, b in v.items() if a != "borradores"} for k, v in informes.items()}, "evaluacion": res, "llamadas": LLAMADAS["n"]}, f, ensure_ascii=False, indent=1)
    md = resumen_md(res, informes) if res else "Sin guiones que evaluar.\n"
    mec = mecanico_borradores(informes)
    md += resumen_mecanico_md(mec)
    with open(os.path.join(salida, "mecanico.json"), "w", encoding="utf-8") as f:
        json.dump(mec, f, ensure_ascii=False, indent=1)
    with open(os.path.join(salida, "resumen.md"), "w", encoding="utf-8") as f:
        f.write(md)
    # guiones completos legibles de B (los mejores por la autocrítica) para que el dueño los juzgue
    with open(os.path.join(salida, "guiones_B.txt"), "w", encoding="utf-8") as f:
        for r, (b, ep) in zip(res, todos):
            if b != "B":
                continue
            f.write(f"=== {ep.get('slug')} · capítulo {ep.get('capitulo')} · guino_pais={ep.get('guino_pais')} · autocrítica riesgo={r['ev']['riesgo_rechazo']} motivos={r['ev']['n_motivos']}\n")
            f.write(f"TÍTULO: {ep.get('titulo_fijo')}\nPREMISA: {ep.get('premisa_una_frase')}\n")
            for e in ep.get("escenas", []):
                f.write(f"  {e.get('h','?'):>12}: {e.get('t')}" + (" [GIRO]" if e.get("giro") else "") + (" [RISA]" if e.get("risa") in (True, 'true') else "") + "\n")
            pf = ep.get("pregunta_final") or {}
            f.write(f"  FINAL: jambo: {pf.get('texto') or pf.get('jambo')} / neo: {pf.get('respuesta_neo') or pf.get('neo')}\nENSEÑANZA: {ep.get('moraleja')}\n\n")
    print(md)
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        with open(summ, "a", encoding="utf-8") as f:
            f.write(md)
    print(f"Llamadas a Gemini: {LLAMADAS['n']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
