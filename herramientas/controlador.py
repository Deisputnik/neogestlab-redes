#!/usr/bin/env python3
"""CONTROLADOR DE ATASCOS (29/11/2026, orden prioritaria del dueño: «cero atascos»).

Lo ejecuta GitHub Actions (.github/workflows/controlador.yml). Es 100 % determinista: no llama a ningún LLM.
Toma el diagnóstico de herramientas/atascos.py y ejecuta SOLO acciones mecánicas que un agente no puede hacer.

TABLA DE REGLAS
| Regla | Cuándo                                                                 | Acción                                                        | Cuándo se repite      |
|-------|------------------------------------------------------------------------|---------------------------------------------------------------|-----------------------|
| R1    | tipo sin_render y existe cola/<id>/spec.json                           | lanzar render_piezas.yml (si última ejecución ≥ 20 min y ninguna en cola/curso) | cooldown 20 min |
| R2    | tipo sin_nota (renderizada sin calidad.json vigente)                   | lanzar calidad_api.yml (si última ≥ 25 min y ninguna en cola/curso)            | cooldown 25 min |
| R3    | tipo sin_render SIN spec.json y sin video_externo                      | ninguna: se registra en sin_solucion_auto (sin avisar al dueño)                | — |
| R4    | tipo rechazada con horas_para_salir < 2 (o ya pasada)                  | ejecutar herramientas/relevo.py (no lanza ningún workflow)                     | cooldown 30 min |
| R5    | equipo/reserva.md en ALERTA y sin guionista/creador en curso o lanzados hace < 60 min | lanzar creador_api.yml                                  | cooldown 60 min |

ANTIBUCLE: equipo/control/estado.json guarda la hora de la última acción por clave «regla:id» y respeta los cooldowns;
un mismo workflow se lanza como mucho una vez por pasada; máximo 4 lanzamientos de workflow por pasada.

MODO: --dry-run (por defecto si falta GH_TOKEN) imprime lo que haría sin ejecutar nada y sin escribir estado.
SALIDAS (se reescriben en cada pasada): equipo/control/estado.json, equipo/control/ESTADO.md.
equipo/tablon.md solo recibe una línea cuando aparece o cambia el conjunto de sin_solucion_auto.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import atascos  # noqa: E402  (diagnóstico único de la cola)

UTC = dt.timezone.utc
CONTROL = os.path.join(RAIZ, "equipo", "control")
ESTADO_JSON = os.path.join(CONTROL, "estado.json")
ESTADO_MD = os.path.join(CONTROL, "ESTADO.md")
TABLON = os.path.join(RAIZ, "equipo", "tablon.md")
RESERVA = os.path.join(RAIZ, "equipo", "reserva.md")
MAX_LANZAMIENTOS = 4
ACTIVOS = {"queued", "in_progress", "pending", "waiting", "requested"}
TXT_ARREGLO_SPEC = "lo renderiza render_piezas.yml (lo lanza el Controlador)"
TXT_ARREGLO_SIN_SPEC = "sin spec.json: el Creador debe escribir cola/<id>/spec.json"


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def fecha(s):
    try:
        t = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=UTC)
    except Exception:
        return None


def leer_json(p, por_defecto):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return por_defecto


def leer_texto(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def reserva_actual():
    txt = leer_texto(RESERVA)
    m_est = re.search(r"estado:\s*(\S+)", txt)
    m_n = re.search(r"aprobadas con vídeo en cola:\s*(\d+)", txt)
    return {"estado": m_est.group(1).strip().upper() if m_est else "DESCONOCIDO",
            "aprobadas": int(m_n.group(1)) if m_n else None}


class Ctx:
    def __init__(self, real, ahora, estado_previo):
        self.real = real
        self.ahora = ahora
        self.estado = estado_previo
        self.repo = os.environ.get("REPO") or os.environ.get("GITHUB_REPOSITORY") or ""
        self.gh = bool(os.environ.get("GH_TOKEN")) and bool(self.repo)
        self.acciones = []        # acciones de esta pasada
        self.notas = []           # decisiones de no actuar (con su motivo)
        self.lanzados = 0
        self.wf_pasada = set()
        self.cache_wf = {}
        self.nuevas_ultima = {}   # hora de la última acción por clave «regla:id»

    def en_cooldown(self, clave, minutos):
        t = fecha((self.estado.get("ultima") or {}).get(clave))
        return t is not None and (self.ahora - t).total_seconds() < minutos * 60


def estado_wf(ctx, wf):
    """{'activa': bool, 'ult_min': float|None}; None si no se puede consultar."""
    if wf in ctx.cache_wf:
        return ctx.cache_wf[wf]
    res = None
    if ctx.gh:
        try:
            out = subprocess.run(["gh", "run", "list", "-R", ctx.repo, "-w", wf, "-L", "5", "--json", "status,createdAt"],
                                 capture_output=True, text=True, timeout=60, check=True).stdout
            datos = json.loads(out or "[]")
            fechas = [f for f in (fecha(d.get("createdAt")) for d in datos) if f]
            res = {"activa": any(d.get("status") in ACTIVOS for d in datos),
                   "ult_min": (ctx.ahora - max(fechas)).total_seconds() / 60 if fechas else None}
        except Exception as e:
            ctx.notas.append(f"no se pudo consultar {wf} con gh: {str(e)[:120]}")
    ctx.cache_wf[wf] = res
    return res


def puede_lanzar(ctx, wf, minutos):
    """(True, nota) si se puede lanzar; (False, motivo) si no."""
    s = estado_wf(ctx, wf)
    if s is None:
        if not ctx.gh:
            return True, "estado de ejecuciones no consultado (sin GH_TOKEN)"
        return False, "sin datos de gh"
    if s["activa"]:
        return False, "ya hay una ejecución en cola o en curso"
    if s["ult_min"] is not None and s["ult_min"] < minutos:
        return False, f"la última se lanzó hace {s['ult_min']:.0f} min (mínimo {minutos})"
    return True, ""


def lanzar_workflow(ctx, regla, wf, minutos, piezas, cooldown):
    clave = f"{regla}:{wf}"
    if wf in ctx.wf_pasada or ctx.en_cooldown(clave, cooldown):
        return
    ok, nota = puede_lanzar(ctx, wf, minutos)
    if not ok:
        ctx.notas.append(f"{regla} {wf}: no se lanza ({nota})")
        return
    if ctx.lanzados >= MAX_LANZAMIENTOS:
        ctx.notas.append(f"{regla} {wf}: tope de {MAX_LANZAMIENTOS} lanzamientos por pasada")
        return
    ctx.wf_pasada.add(wf)
    ctx.lanzados += 1
    if ctx.real:
        try:
            subprocess.run(["gh", "workflow", "run", wf, "-R", ctx.repo, "--ref", "main"],
                           capture_output=True, text=True, timeout=60, check=True)
            resultado = "lanzado"
        except Exception as e:
            resultado = f"error: {str(e)[:140]}"
        ctx.nuevas_ultima[clave] = iso(ctx.ahora)
    else:
        resultado = "lanzaría" + (f" ({nota})" if nota else "")
    ctx.acciones.append({"hora": iso(ctx.ahora), "regla": regla, "accion": f"lanzar {wf}",
                         "piezas": piezas, "resultado": resultado})


def ejecutar_relevo(ctx, piezas):
    clave = "R4:relevo"
    if ctx.en_cooldown(clave, 30):
        return
    if ctx.real:
        try:
            r = subprocess.run([sys.executable, os.path.join(RAIZ, "herramientas", "relevo.py")], cwd=RAIZ,
                               capture_output=True, text=True, timeout=300)
            resultado = "ejecutado" if r.returncode == 0 else f"error {r.returncode}: {(r.stderr or r.stdout).strip()[-140:]}"
        except Exception as e:
            resultado = f"error: {str(e)[:140]}"
        ctx.nuevas_ultima[clave] = iso(ctx.ahora)
    else:
        resultado = "ejecutaría (dry-run)"
    ctx.acciones.append({"hora": iso(ctx.ahora), "regla": "R4", "accion": "python3 herramientas/relevo.py",
                         "piezas": piezas, "resultado": resultado})


def regla_r5(ctx, reserva):
    if reserva["estado"] != "ALERTA":
        return
    for wf in ("guionista_gemini.yml", "creador_api.yml"):
        s = estado_wf(ctx, wf)
        if s is None and ctx.gh:
            ctx.notas.append(f"R5: no se pudo consultar {wf}; no se lanza")
            return
        if s and (s["activa"] or (s["ult_min"] is not None and s["ult_min"] < 60)):
            ctx.notas.append(f"R5: {wf} en curso o lanzado hace menos de 60 min")
            return
    lanzar_workflow(ctx, "R5", "creador_api.yml", 60, ["reserva ALERTA"], 60)


def clasificar(lista):
    """Asigna a cada atasco la regla que le toca (R1, R2, R3, R4 o ninguna)."""
    for a in lista:
        d = os.path.join(RAIZ, "cola", a["pieza"])
        spec = os.path.exists(os.path.join(d, "spec.json"))
        post = leer_json(os.path.join(d, "post.json"), {})
        externo = bool(post.get("video_externo")) if isinstance(post, dict) else False
        h = a.get("horas_para_salir")
        a["regla"] = "ninguna"
        a["spec"] = spec
        if a["tipo"] == "sin_render" and spec:
            a["regla"] = "R1"
        elif a["tipo"] == "sin_nota":
            a["regla"] = "R2"
        elif a["tipo"] == "sin_render" and not spec and not externo:
            a["regla"] = "R3"
        elif a["tipo"] == "rechazada" and h is not None and h < 2:
            a["regla"] = "R4"
    return lista


def main(argv):
    real = "--dry-run" not in argv and bool(os.environ.get("GH_TOKEN"))
    ahora = dt.datetime.now(UTC)
    previo = leer_json(ESTADO_JSON, {})
    ctx = Ctx(real, ahora, previo if isinstance(previo, dict) else {})

    lista = clasificar(atascos.diagnosticar(ahora))
    reserva = reserva_actual()

    r1 = [a["pieza"] for a in lista if a["regla"] == "R1"]
    r2 = [a["pieza"] for a in lista if a["regla"] == "R2"]
    r4 = [a["pieza"] for a in lista if a["regla"] == "R4"]
    sin_sol = [a for a in lista if a["regla"] == "R3"]

    if r1:
        lanzar_workflow(ctx, "R1", "render_piezas.yml", 20, r1, 20)
    if r2:
        lanzar_workflow(ctx, "R2", "calidad_api.yml", 25, r2, 25)
    if r4:
        ejecutar_relevo(ctx, r4)
    regla_r5(ctx, reserva)

    ids_sin_sol = sorted(a["pieza"] for a in sin_sol)
    previo_ids = previo.get("sin_solucion_auto_ids") or [] if isinstance(previo, dict) else []
    sin_sol_out = [{"pieza": a["pieza"], "horas_parada": round(max(0.0, -(a.get("horas_para_salir") or 0)), 1),
                    "motivo": a.get("motivo", "")[:160]} for a in sin_sol]

    if sin_sol and sorted(previo_ids) != ids_sin_sol:
        linea = (f"{ahora:%Y-%m-%d %H:%M} UTC · Controlador (Actions) · sin solución automática: "
                 f"{', '.join(ids_sin_sol)} · Creador: escribir cola/<id>/spec.json para cada una · nada del dueño")
    else:
        linea = None

    semaforo = "ROJO" if (sin_sol or reserva["estado"] == "ALERTA") else ("ÁMBAR" if lista else "VERDE")
    historial = ((previo.get("historial") or []) if isinstance(previo, dict) else []) + ctx.acciones
    estado = {
        "hora_utc": ahora.strftime("%Y-%m-%d %H:%M UTC"),
        "modo": "real" if real else "dry-run",
        "semaforo": semaforo,
        "acciones": ctx.acciones,
        "notas": ctx.notas,
        "historial": historial[-10:],
        "sin_solucion_auto": sin_sol_out,
        "sin_solucion_auto_ids": ids_sin_sol,
        "atascos": [{"pieza": a["pieza"], "tipo": a["tipo"], "rol": a["rol"], "urgencia": a.get("urgencia", 0),
                     "horas_para_salir": a.get("horas_para_salir"), "motivo": a.get("motivo", "")[:120],
                     "regla": a["regla"]} for a in lista],
        "piezas": {"paradas": len(lista),
                   "por_tipo": {t: sum(1 for a in lista if a["tipo"] == t) for t in sorted({a["tipo"] for a in lista})},
                   "con_accion_auto": sum(1 for a in lista if a["regla"] in ("R1", "R2", "R4")),
                   "sin_solucion_auto": len(sin_sol)},
        "reserva": reserva,
        "ultima": {**(previo.get("ultima") or {} if isinstance(previo, dict) else {}), **ctx.nuevas_ultima},
    }

    if real:
        os.makedirs(CONTROL, exist_ok=True)
        with open(ESTADO_JSON, "w", encoding="utf-8") as f:
            json.dump(estado, f, ensure_ascii=False, indent=1)
        with open(ESTADO_MD, "w", encoding="utf-8") as f:
            f.write(markdown(estado))
        if linea:
            previo_txt = leer_texto(TABLON)
            with open(TABLON, "a", encoding="utf-8") as f:
                f.write(("" if previo_txt.endswith("\n") or not previo_txt else "\n") + linea + "\n")
    else:
        print("DRY-RUN: no se ejecuta nada y no se escribe estado.")
        print(f"Semáforo: {semaforo} · reserva: {reserva['estado']} ({reserva['aprobadas']} aprobadas)")
        for a in lista:
            print(f"  [{a.get('urgencia')}] {a['pieza']:<36} {a['tipo']:<14} {a['regla']:<6} {a.get('motivo', '')[:80]}")
        for a in ctx.acciones:
            print(f"ACCIÓN {a['regla']}: {a['accion']} · piezas {', '.join(a['piezas'])} · {a['resultado']}")
        for n in ctx.notas:
            print(f"NOTA: {n}")
        if linea:
            print(f"TABLÓN (no escrito): {linea}")
    return 0


def markdown(estado):
    L = ["# Estado del Controlador (automático; no editar a mano)",
         f"Última pasada: {estado['hora_utc']} · semáforo: {estado['semaforo']} · "
         f"reserva: {estado['reserva']['estado']} ({estado['reserva']['aprobadas']} aprobadas)", "",
         "## Piezas paradas", "| Pieza | Tipo | Rol | Sale (h) | Acción automática |", "|---|---|---|---|---|"]
    filas = estado["atascos"][:20]
    L += [f"| {a['pieza']} | {a['tipo']} | {a['rol']} | {a['horas_para_salir']} | {a['regla']} |" for a in filas] or ["| (ninguna) | | | | |"]
    L += ["", "## Acciones de esta pasada"]
    L += [f"- {a['hora']} · {a['regla']} · {a['accion']} · {a['resultado']}" for a in estado["acciones"][:10]] or ["- (ninguna)"]
    L += ["", "## Últimas 10 acciones"]
    L += [f"- {a['hora']} · {a['regla']} · {a['accion']} · {a['resultado']}" for a in estado["historial"]] or ["- (ninguna)"]
    L += ["", "## Sin solución automática"]
    L += [f"- {s['pieza']} · parada {s['horas_parada']} h" for s in estado["sin_solucion_auto"]] or ["- (ninguna)"]
    return "\n".join(L[:60]) + "\n"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
