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
| R4    | rechazada con salida < 2 h, o sin_render pendiente del ciclo           | lanzar ciclo.yml (aplica relevo.py, masteriza y publica)                        | cooldown 30 min |
| (R5 retirada: creador_api.yml gasta créditos de API y no arregla huecos de vídeo) | | | |
| R6    | hay guiones en equipo/guiones_gemini/pendientes/ y < 5 episodios Neo (aprobados o pendientes) en cola/ con `cuando` futuro | ejecutar herramientas/montar_episodio.py EN ESTE MISMO workflow (antes del commit; no lanza nada externo) | cada pasada |
| R7    | cola/<id>/ con eps.json y sin video_externo (< 3 intentos fallidos, y sin `_espera_voz`: las piezas en espera de voz no se relanzan en bucle, las reevalúa el cron del workflow; EXCEPTO las que esperan a Gemini y ya tienen voces completas en la release «voces») | lanzar render_episodios.yml (si última ≥ 20 min y ninguna en cola/curso); las montadas en esta pasada esperan a la siguiente (aún sin commit) | cooldown 20 min |
| R8    | menos de 8 guiones en equipo/guiones_gemini/pendientes/                | lanzar guionista_gemini.yml (Gemini gratis; si última ≥ 120 min y ninguna en cola/curso) | cooldown 120 min |
| R9    | EXPIRACIÓN (solo motivos reales, 1/12/2026): pieza rechazada por Calidad con `cuando` pasado hace > 6 h; episodio con eps.json sin vídeo y `_intentos_render` ≥ 3 (render fallido para siempre) con `cuando` pasado hace > 12 h; episodio de El Jambo sin vídeo con más de `antiguedad_max_dias` (4, equipo/control/reprogramar.json) desde su primera hora. Un episodio sin vídeo o en espera de voz que NO esté en esos casos ya no se borra: lo mueve R12 | borrar cola/<id>/ y anotarlo en estado.json («expiradas»); así no bloquea. Nunca borra aprobadas ni con `aprobado_por` | cada pasada |
| R13   | rehechos activos (equipo/control/rehechos.json) y menos de ~1 día de rehechos en cola/ (12/12/2026) | lanzar render_rehechos.yml (ffmpeg, sin Gemini ni ElevenLabs) | — |
| R12   | REPROGRAMAR (1/12/2026, herramientas/reprogramar.py): episodio de El Jambo sin vídeo (en espera de voz o sin renderizar) con la hora pasada o a < 2 h; o que no cabe en la capacidad de voz real (cuota por clave y voces que sirve cada clave, voz_capacidad.py) dentro de las próximas 48 h | mover `cuando` al siguiente hueco libre (separación con capítulos y recortes, tope por día, orden relativo); anotarlo en post.json, equipo/control/reprogramaciones.json y ESTADO.md | cada pasada, ANTES de R6 |
| R11   | recortes de El Jambo activos (equipo/control/recortes.json), sin pasar `fecha_fin`, y menos de ~6 recortes futuros en cola/ | lanzar render_recortes.yml (ffmpeg y Whisper local: sin Gemini ni ElevenLabs; corta tramos de episodios YA publicados y crea cola/rec*/ con su `cuando` repartido) | cooldown 120 min |
| R10   | ya son las 06:30 UTC (o más tarde) | lanzar aprendizaje.yml (aprendizaje.py + actualidad.py: métricas por red y titulares de la semana; sin coste de API) | cooldown 20 h (una vez al día, a las 06:30 UTC o en la primera pasada posterior) |

ANTIBUCLE: equipo/control/estado.json guarda la hora de la última acción por clave «regla:id» y respeta los cooldowns;
un mismo workflow se lanza como mucho una vez por pasada; máximo 6 lanzamientos de workflow por pasada.

MODO: --dry-run (por defecto si falta GH_TOKEN) imprime lo que haría sin ejecutar nada y sin escribir estado.
SALIDAS (se reescriben en cada pasada): equipo/control/estado.json, equipo/control/ESTADO.md.
equipo/tablon.md solo recibe una línea cuando aparece o cambia el conjunto de sin_solucion_auto.
"""
import datetime as dt
import hashlib
import json
import os
import re
import shutil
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
COLA = os.path.join(RAIZ, "cola")
PENDIENTES = os.path.join(RAIZ, "equipo", "guiones_gemini", "pendientes")
MONTAR = os.path.join(RAIZ, "herramientas", "montar_episodio.py")
# R6: episodios Neo en cola con `cuando` futuro. 29/11/2026: 5 -> 10 (orden del dueño: que siempre haya episodios con las voces ya hechas por adelantado).
# Cálculo con la cuota (medido sobre los 9 episodios de cola/ del 29/11): un episodio lleva ~8,6 réplicas Gemini (rosa 2,4 · felipe 2,8 · sindy 2,2 ·
# jambo 1,0 · conchaqueton 0,2) y ~134 caracteres de Neo (ElevenLabs). voces_para_cola pide K_REPLICAS=8 réplicas por personaje y petición, así que
# un lote de 10 episodios (~86 réplicas; rosa 24 -> 3 peticiones, felipe 28 -> 4, sindy 22 -> 3, jambo 10 -> 2, concha 2 -> 1) son ~13 peticiones, que
# caben en UNA pasada (tope VOCES_PETICIONES_PASADA = 14) y en el día (cuota 20). Con reparación de las réplicas que no pasan el control (~+3) quedan
# ~16 de 20. En régimen estacionario se publican 5 al día (DIRECTIVA: cadencia 5/día): reponer 5 = ~43 réplicas = ~7-8 peticiones + ~3 de reparación
# = ~10-11/día de 20 (el 50 %): cabe, y queda margen para un día de 429. ElevenLabs: Neo cuesta 5 x 134 = 670 caracteres/día = 20.100/mes < 23.000
# (≈ 165 episodios/mes con 23.000): tener 10 en lugar de 5 por delante no gasta más al mes (solo adelanta el pago ~5 episodios = 670 caracteres, 2,9 %
# del tope), porque los episodios con `cuando` futuro no se expiran (R9 solo expira los de hora pasada). 10 = 2 días de colchón; más de ~13 haría
# que el lote no cupiera en una pasada de 14 peticiones y mantendría voces pagadas varios días sin salir.
# 13/12/2026: 10 -> 18 (orden del dueño: «a trabajar en capítulos nuevos», 6 al día): con la cuenta nueva de ElevenLabs (121.002 créditos) y la de darbishf, el saldo
# de voz ya no limita; 18 = 3 días de colchón a 6 capítulos nuevos diarios.
OBJETIVO_NEO = 18
MIN_GUIONES = 8           # R8: guiones esperando en pendientes/
MAX_INTENTOS_RENDER = 3   # tras 3 fallos de render una pieza deja de relanzarse (la expira R9)
EXPIRA_RECHAZADA_H = 6
EXPIRA_SIN_RENDER_H = 12
EXPIRA_ESPERA_VOZ_H = 12   # solo para piezas en espera de voz con render fallido para siempre (_intentos_render >= 3); el resto lo reprograma R12
RESERVA = os.path.join(RAIZ, "equipo", "reserva.md")
MAX_LANZAMIENTOS = 6
HORA_APRENDIZAJE = (6, 30)   # R10: UTC; desde esa hora se lanza aprendizaje.yml (una vez al día por el cooldown de 20 h)
COOLDOWN_APRENDIZAJE_MIN = 20 * 60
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


def toca_aprendizaje(ahora):
    """R10: True desde las 06:30 UTC (la primera pasada del controlador después de esa hora; el reloj externo lo llama cada hora)."""
    return (ahora.hour, ahora.minute) >= HORA_APRENDIZAJE


def _con_padre(ruta):
    try:
        with open(ruta, encoding="utf-8") as fh:
            g = json.load(fh)
        return any(isinstance(e, dict) and e.get("h") in ("padre", "inspector") for e in (g.get("escenas") or []))   # 19/12/2026: también el inspector (solo ElevenLabs)
    except Exception:
        return False


def guiones_pendientes():
    try:
        return sorted(f for f in os.listdir(PENDIENTES) if f.endswith(".json"))
    except OSError:
        return []


def piezas_cola():
    """[(id, post, calidad)] de cola/ (post y calidad como dict, vacío si faltan)."""
    out = []
    try:
        ids = sorted(os.listdir(COLA))
    except OSError:
        return out
    for i in ids:
        d = os.path.join(COLA, i)
        if os.path.isdir(d):
            post, cal = leer_json(os.path.join(d, "post.json"), {}), leer_json(os.path.join(d, "calidad.json"), {})
            out.append((i, post if isinstance(post, dict) else {}, cal if isinstance(cal, dict) else {}))
    return out


def rechazada(cal):
    return bool(cal) and cal.get("aprobado") is False


def neo_en_cola(ahora):
    """R6: episodios de El Jambo con `cuando` futuro que no están rechazados por Calidad."""
    n = 0
    for i, post, cal in piezas_cola():
        t = fecha(post.get("cuando"))
        if "jambo" in i and t and t > ahora and not rechazada(cal):
            n += 1
    return n


def voces_completas_release(repo=None, ids=()):
    """Ids cuyas voces Gemini ya están COMPLETAS en la release «voces» (asset voces_<id>_<sha1 de eps.json[:16]>.tgz, el que sube voces_para_cola.py
    al completar). Devuelve set vacío si no hay release, gh o red (nunca lanza)."""
    if not ids:
        return set()
    try:
        r = subprocess.run(["gh", "release", "view", "voces", "-R", repo or os.environ.get("GITHUB_REPOSITORY", "Deisputnik/neogestlab-redes"),
                            "--json", "assets"], capture_output=True, text=True, timeout=60, check=True)
        nombres = {a["name"] for a in json.loads(r.stdout).get("assets", [])}
    except Exception:
        return set()
    ok = set()
    for i in ids:
        try:
            h = hashlib.sha1(open(os.path.join(COLA, i, "eps.json"), "rb").read()).hexdigest()[:16]
        except OSError:
            continue
        if f"voces_{i}_{h}.tgz" in nombres:
            ok.add(i)
    return ok


def sin_video_eps(repo=None):
    """R7: ids de cola/ con eps.json, sin video_externo y con menos de MAX_INTENTOS_RENDER fallos.
    Las piezas en espera de voz no disparan R7 en bucle, SALVO las que esperan a Gemini y ya tienen sus voces completas en la release «voces»
    (29/11/2026: listas para renderizar; las que esperan a Neo/ElevenLabs siguen sin lanzarse hasta que cambie el saldo)."""
    base = [(i, post) for i, post, _ in piezas_cola()
            if os.path.exists(os.path.join(COLA, i, "eps.json")) and not (post.get("video_externo") or post.get("_video_externo_usado"))
            and int(post.get("_intentos_render") or 0) < MAX_INTENTOS_RENDER]
    esperan_gemini = [i for i, post in base if post.get("_espera_voz") and str(post["_espera_voz"]).startswith("gemini")]
    listas = voces_completas_release(repo, esperan_gemini)
    return [i for i, post in base if not post.get("_espera_voz") or i in listas]


def _vencida_h(post, ahora):
    """Horas que lleva pasada la hora de salida (0 si aún no llegó)."""
    t = fecha(post.get("cuando"))
    return round(max((ahora - t).total_seconds() / 3600, 0), 1) if t else 0


def expirar(ctx):
    """R9: borra de cola/ lo que ya no puede salir y bloquearía (nunca aprobadas ni con visto bueno del dueño).
    1/12/2026: un episodio de El Jambo sin vídeo y SIN fallo definitivo de render ya no expira por pasarse de hora: lo reprograma R12
    (540 y 543 se perdieron con el guion hecho porque esperaban voz). Solo expira por antigüedad (reprogramar.json) o por rechazo/render fallido."""
    out = []
    try:
        import reprogramar as RP
        cfg = RP.leer_config()
    except Exception as e:
        RP, cfg = None, None
        ctx.notas.append(f"R9: reprogramar.py no disponible, se aplica la expiración antigua ({str(e)[:100]})")
    for i, post, cal in piezas_cola():
        t = fecha(post.get("cuando"))
        if not t or cal.get("aprobado") or cal.get("aprobado_por") or post.get("aprobado_por"):
            continue
        horas = (ctx.ahora - t).total_seconds() / 3600
        motivo = None
        hay_eps = os.path.exists(os.path.join(COLA, i, "eps.json"))
        sin_video = hay_eps and not (post.get("video_externo") or post.get("_video_externo_usado")) and not isinstance(post.get("renderizado"), str)
        if rechazada(cal) and horas > EXPIRA_RECHAZADA_H:
            motivo = f"rechazada por Calidad (nota {cal.get('nota')}) y su hora pasó hace {horas:.1f} h"
        elif sin_video and RP and cfg.get("activo", True) and RP.es_episodio(i, post, hay_eps) and int(post.get("_intentos_render") or 0) < MAX_INTENTOS_RENDER:
            antig = RP.expira_por_antiguedad(i, post, cal, hay_eps, ctx.ahora, cfg)
            if antig:
                motivo = antig
        elif sin_video and horas > (EXPIRA_ESPERA_VOZ_H if post.get("_espera_voz") else EXPIRA_SIN_RENDER_H):
            motivo = f"episodio sin vídeo renderizado y su hora pasó hace {horas:.1f} h"
        if motivo:
            if ctx.real:
                shutil.rmtree(os.path.join(COLA, i), ignore_errors=True)
            out.append({"hora": iso(ctx.ahora), "pieza": i, "motivo": motivo, "borrada": ctx.real})
    return out


def reprogramar(ctx):
    """R12: mueve al siguiente hueco libre los episodios sin vídeo cuya hora pasó o está a punto, y los que no caben en la capacidad de voz.
    Devuelve (cambios, piezas_leidas, voces_listas). Nunca lanza: un fallo aquí solo deja una nota y las demás reglas siguen."""
    try:
        import reprogramar as RP
        cfg = RP.leer_config()
        piezas = RP.leer_piezas(COLA)
        sin_marca = [p["pid"] for p in piezas if RP.en_cola_de_voz(p["pid"], p["post"], p["cal"], p["hay_eps"]) and not p["post"].get("_espera_voz")]
        listas = voces_completas_release(ctx.repo, sin_marca) if (ctx.gh and ctx.real and sin_marca) else set()
        cambios = RP.planificar(piezas, ctx.ahora, cfg, voces_listas=listas)
        hechos = RP.aplicar(cambios, ctx.ahora, COLA, cfg=cfg) if (ctx.real and cambios) else []
        for c in cambios:
            ctx.acciones.append({"hora": iso(ctx.ahora), "regla": "R12", "accion": "reprogramar " + c["pieza"], "piezas": [c["pieza"]],
                                 "resultado": ("movida: " if ctx.real else "movería: ") + f"{RP.iso_madrid(c['de']) if c['de'] else '?'} -> {RP.iso_madrid(c['a'])} · {c['motivo']}"})
        return cambios, hechos, listas
    except Exception as e:
        ctx.notas.append(f"R12 reprogramar falló: {str(e)[:160]}")
        return [], [], set()


def capacidad_voz(ctx, listas):
    """Capacidad de voz de hoy y de mañana (y qué episodios en cola no caben) para estado.json, ESTADO.md y el panel. Nunca lanza."""
    try:
        import reprogramar as RP
        import voz_capacidad as VC
        cfg = RP.leer_config()
        piezas = RP.leer_piezas(COLA)
        claves, voces = VC.cargar_claves(None, ctx.ahora), VC.cargar_voces()
        prev = RP.reparto_previsto(piezas, ctx.ahora)
        items = [(p["pid"], RP.fecha(p["post"].get("cuando")), RP.demanda_de(p, voces, claves, set(listas), cfg, prev)) for p in piezas
                 if RP.en_cola_de_voz(p["pid"], p["post"], p["cal"], p["hay_eps"]) and RP.fecha(p["post"].get("cuando"))]
        return VC.resumen(ctx.ahora, items=items, margen_h=cfg["margen_voz_h"])
    except Exception as e:
        ctx.notas.append(f"capacidad de voz no calculada: {str(e)[:120]}")
        return {"disponible": False, "motivo": "error al calcular"}


def montar(ctx, k):
    """R6: ejecuta montar_episodio.py (determinista, sin red) para llenar la cola; devuelve los ids montados."""
    cmd = [sys.executable, "-I", MONTAR, "--max", str(k)] + ([] if ctx.real else ["--dry-run"])
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        sal = (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        ctx.notas.append(f"R6 montar_episodio.py falló: {str(e)[:120]}")
        return []
    for l in sal.splitlines():
        if l.startswith(("DESCARTADO", "ERROR", "Traceback")):
            ctx.notas.append("R6 " + l[:200])
    return re.findall(r"^(?:MONTADO|\[dry-run\] montaría) (\S+)", sal, flags=re.M)


def clasificar(lista):
    """Asigna a cada atasco la regla que le toca (R1, R2, R3, R4 o ninguna)."""
    for a in lista:
        d = os.path.join(RAIZ, "cola", a["pieza"])
        spec = os.path.exists(os.path.join(d, "spec.json"))
        post = leer_json(os.path.join(d, "post.json"), {})
        externo = bool((post.get("video_externo") or post.get("_video_externo_usado"))) if isinstance(post, dict) else False
        h = a.get("horas_para_salir")
        a["regla"] = "ninguna"
        a["spec"] = spec
        eps = os.path.exists(os.path.join(d, "eps.json"))
        if eps and not externo and a["tipo"] == "espera_voz":
            a["regla"] = "ESPERA"   # el controlador no actúa: la reevalúa render_episodios.yml cuando cambie la cuota
        elif eps and not externo and a["tipo"] in ("sin_render", "render_fallido"):
            a["regla"] = "R7" if int(post.get("_intentos_render") or 0) < MAX_INTENTOS_RENDER else "ninguna"
        elif a["tipo"] == "sin_render" and spec:
            a["regla"] = "R1"
        elif a["tipo"] == "sin_nota":
            a["regla"] = "R2"
        elif a["tipo"] == "sin_render" and not spec and not externo and a.get("rol") == "Creador":
            a["regla"] = "R3"
        elif a["tipo"] == "sin_render" and a.get("rol") != "Creador":
            a["regla"] = "R4"  # pendiente de render del ciclo
        elif a["tipo"] == "rechazada" and h is not None and h < 2:
            a["regla"] = "R4"
    return lista


def main(argv):
    real = "--dry-run" not in argv and bool(os.environ.get("GH_TOKEN"))
    ahora = dt.datetime.now(UTC)
    previo = leer_json(ESTADO_JSON, {})
    ctx = Ctx(real, ahora, previo if isinstance(previo, dict) else {})

    # R9 (expiración) y R6 (montaje) tocan cola/ ANTES del diagnóstico para que lo borrado no se cuente y lo montado sí.
    expiradas = expirar(ctx)
    reprogramadas, reprog_hechos, listas_voz = reprogramar(ctx)   # R12: antes del montaje, para que R6 vea los huecos que ocupan
    montadas = []
    pend = guiones_pendientes()
    neo = neo_en_cola(ahora)
    # 13/12/2026 (orden del dueño: «en todos aparecen el padre, la cabra…»): los guiones con padre se montan aunque la cola esté llena (hasta 4 por pasada);
    # montar_episodio.py los coge primero y prioridad_padre.py les da los primeros huecos en cuanto tienen vídeo.
    n_padre = sum(1 for f in pend if _con_padre(os.path.join(PENDIENTES, f)))
    k_montar = max(OBJETIVO_NEO - neo, min(n_padre, 4))
    if pend and k_montar > 0:
        montadas = montar(ctx, k_montar)
        for m in montadas:
            ctx.acciones.append({"hora": iso(ahora), "regla": "R6", "accion": "montar_episodio.py", "piezas": [m],
                                 "resultado": "montado" if real else "montaría"})
    elif pend:
        ctx.notas.append(f"R6: {len(pend)} guiones en pendientes/ pero ya hay {neo} episodios Neo con `cuando` futuro (objetivo {OBJETIVO_NEO})")
    for x in expiradas:
        ctx.acciones.append({"hora": iso(ahora), "regla": "R9", "accion": "expirar cola/" + x["pieza"], "piezas": [x["pieza"]],
                             "resultado": ("borrada: " if real else "borraría: ") + x["motivo"]})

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
        lanzar_workflow(ctx, "R4", "ciclo.yml", 20, r4, 30)  # el ciclo masteriza, publica y aplica relevo.py

    # R7: episodios con eps.json sin vídeo; los montados en ESTA pasada aún no están en main (el commit va al final): esperan a la siguiente.
    r7 = [i for i in sin_video_eps(ctx.repo if ctx.gh and ctx.real else None) if i not in montadas]
    if r7:
        lanzar_workflow(ctx, "R7", "render_episodios.yml", 20, r7, 20)
    # R8: guiones para el montaje (Gemini gratis); el montaje de esta pasada ya ha gastado algunos
    quedan = len(guiones_pendientes()) if real else max(0, len(pend) - len(montadas))
    if quedan < MIN_GUIONES:
        lanzar_workflow(ctx, "R8", "guionista_gemini.yml", 120, [f"{quedan} guiones"], 120)

    # R11 (30/11/2026): recortes de El Jambo. Aislado: cualquier fallo aquí solo deja una nota, nunca frena las reglas de los capítulos.
    try:
        import recortes
        toca_rec, motivo_rec = recortes.toca_generar(ahora)
        if toca_rec:
            lanzar_workflow(ctx, "R11", "render_recortes.yml", 120, ["recortes: " + motivo_rec], 120)
        else:
            ctx.notas.append("R11: " + motivo_rec)
    except Exception as e:
        ctx.notas.append(f"R11 recortes no disponible: {str(e)[:120]}")

    # R13 (12/12/2026, orden del dueño): rehechos de los vídeos que no funcionan (herramientas/rehechos.py). Piezas EXTRA, aisladas: un fallo aquí solo deja una nota.
    try:
        import rehechos
        toca_reh, motivo_reh = rehechos.toca_generar(ahora)
        if toca_reh:
            lanzar_workflow(ctx, "R13", "render_rehechos.yml", 120, ["rehechos: " + motivo_reh], 120)
        else:
            ctx.notas.append("R13: " + motivo_reh)
    except Exception as e:
        ctx.notas.append(f"R13 rehechos no disponible: {str(e)[:120]}")

    # R10: aprendizaje + actualidad una vez al día (cooldown 20 h: si ya corrió hoy, ni se lanza ni gasta nada)
    if toca_aprendizaje(ahora):
        lanzar_workflow(ctx, "R10", "aprendizaje.yml", COOLDOWN_APRENDIZAJE_MIN, ["aprendizaje diario"], COOLDOWN_APRENDIZAJE_MIN)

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
                   "con_accion_auto": sum(1 for a in lista if a["regla"] in ("R1", "R2", "R4", "R7")),
                   "sin_solucion_auto": len(sin_sol)},
        # vencida_h > 0: la hora de salida ya pasó y sigue sin voz; voces_para_cola.py la pone detrás de las frescas (no bloquea la cabeza) y R9 la
        # (1/12/2026) R12 la reprograma al siguiente hueco libre en vez de expirarla; el relevo solo mueve piezas con vídeo, así que una pieza en espera no ocupa huecos
        "espera_voz": [{"pieza": i, "motivo": str(post.get("_espera_voz"))[:160], "desde": post.get("_espera_voz_desde"),
                        "pasadas": post.get("_espera_voz_pasadas"), "vencida_h": _vencida_h(post, ctx.ahora)}
                       for i, post, _ in piezas_cola() if post.get("_espera_voz") and not (post.get("video_externo") or post.get("_video_externo_usado"))],
        "reserva": reserva,
        "cola": {"neo_futuros": neo + len(montadas), "guiones_pendientes": quedan, "montadas": montadas},
        "expiradas": (((previo.get("expiradas") or []) if isinstance(previo, dict) else []) + expiradas)[-20:],
        "reprogramadas": (((previo.get("reprogramadas") or []) if isinstance(previo, dict) else []) + reprog_hechos)[-20:],
        "capacidad_voz": capacidad_voz(ctx, listas_voz),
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
    L += ["", "## Expiradas (R9, últimas 5)"]
    L += [f"- {x['hora']} · {x['pieza']} · {x['motivo']}" for x in (estado.get("expiradas") or [])[-5:]] or ["- (ninguna)"]
    L += ["", "## Reprogramadas (R12: movidas al siguiente hueco en vez de expirar, últimas 6)"]
    L += [f"- {x['hora']} · {x['pieza']} · {x['de']} -> {x['a']} · {x['motivo']}" for x in (estado.get("reprogramadas") or [])[-6:]] or ["- (ninguna)"]
    L += ["", "## Capacidad de voz de Gemini (hoy / mañana)"]
    try:
        import voz_capacidad as VC
        L += VC.lineas_md(estado.get("capacidad_voz"))
    except Exception:
        L += ["- (sin datos)"]
    L += ["", "## En espera de voz (sin cuota ElevenLabs/Gemini; nunca se usa otra voz)"]
    L += [f"- {x['pieza']} · {x['motivo']} · desde {x.get('desde') or '?'}" for x in (estado.get("espera_voz") or [])[:8]] or ["- (ninguna)"]
    L += ["", "## Sin solución automática"]
    L += [f"- {s['pieza']} · parada {s['horas_parada']} h" for s in estado["sin_solucion_auto"]] or ["- (ninguna)"]
    return "\n".join(L[:100]) + "\n"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
