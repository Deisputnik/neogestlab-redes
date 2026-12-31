#!/usr/bin/env python3
"""REPROGRAMAR EN VEZ DE EXPIRAR (1/12/2026, orden del dueño: «se prepara todo y al día siguiente falla todo»).

Antes, la regla R9 del Controlador borraba un episodio sin vídeo 12 h después de su hora (540 y 543 se perdieron así con el guion hecho, porque
esperaban voz de Gemini). Ahora el Controlador (R12) mueve esos episodios al siguiente hueco libre y solo expira por motivos reales.

QUÉ MUEVE (solo episodios de El Jambo con eps.json; nunca promos de app ni recortes):
- A) sin vídeo (esperando voz o sin renderizar, con menos de MAX_INTENTOS_RENDER fallos), no aprobados ni con visto bueno del dueño, y con la hora
  ya pasada o a menos de `antelacion_min` (2 h): al siguiente hueco libre de su formato (montar_episodio.huecos_de: los 4 huecos de Jambo
  08:30/16:30/19:40/21:30 para El Jambo y el 11:30 para el «¿Sabías que?»; el 13:40 es de las promos y nunca se ofrece a un episodio) que cumpla:
    · a ≥ `margen_min` de ahora (render + Calidad + ciclo) y a ≥ `min_entre_piezas` de cualquier capítulo o promo (cola/ y publicados/),
    · a ≥ `separacion_recorte_min` de cualquier recorte (los recortes nunca caen en la hora de un capítulo),
    · con menos de `tope_dia_canal` capítulos/promos ese día (DIRECTIVA §3: máx. 6 por canal y día; los recortes tienen su propio tope),
    · y, si se conoce la cuota, sin dejar a ningún episodio fuera de la capacidad de voz (voz_capacidad.PlanVoz).
  Orden relativo: las piezas movidas conservan su orden DENTRO DE SU FORMATO (cada una va a un hueco posterior al de la anterior del mismo formato:
  un Jambo movido a las 16:30 no empuja un día entero al «¿Sabías que?» de las 11:30, ni al revés).
- B) programación consciente de la cuota de voz: un episodio sin voz cuya hora cae dentro de `horizonte_rebalanceo_h` y no cabe en la capacidad
  de voz real (peticiones libres por clave y voces que cada clave puede servir) se mueve al primer hueco libre en que sí cabe. Nunca se adelanta.
  montar_episodio.py usa el mismo PlanVoz al asignar `cuando` a episodios nuevos.

QUÉ EXPIRA (R9, en controlador.py): rechazo de Calidad con la hora pasada hace > 6 h; episodio sin vídeo con `_intentos_render` ≥ 3 (fallo definitivo
de render) y hora pasada > 12 h; y episodio sin vídeo de más de `antiguedad_max_dias` (4) desde su primera hora (`_cuando_original`).

Cada movimiento queda en post.json (`_cuando_original`, `_reprogramado`), en equipo/control/reprogramaciones.json (acotado) y en ESTADO.md.
Sin red, sin Gemini, sin ElevenLabs, sin Anthropic. Uso: python3 herramientas/reprogramar.py [--aplicar] [--ahora 2026-12-01T09:00:00Z]
(sin --aplicar solo imprime lo que haría).
"""
import datetime as dt
import glob
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montar_episodio as M   # noqa: E402  (HUECOS, huecos_de, madrid, madrid_a_utc: una sola definición de los huecos de capítulo)
import formato_serie as FS    # noqa: E402
import voz_capacidad as VC    # noqa: E402

UTC = dt.timezone.utc
COLA = os.path.join(RAIZ, "cola")
PUBLICADOS = os.path.join(RAIZ, "publicados")
CONFIG = os.path.join(RAIZ, "equipo", "control", "reprogramar.json")
REGISTRO = os.path.join(RAIZ, "equipo", "control", "reprogramaciones.json")
MAX_INTENTOS_RENDER = 3

DEFECTOS = {
    "activo": True,
    "antelacion_min": 120,          # A: una pieza sin vídeo a menos de esto de su hora (o ya pasada) se reprograma
    "margen_min": 180,              # el hueco nuevo debe quedar a ≥ 3 h (render + Calidad + ciclo), como montar_episodio.MARGEN_MIN
    "antiguedad_max_dias": 4,       # tope: un episodio sin vídeo más viejo que esto (desde su primera hora) expira
    "min_entre_piezas": 100,        # DIRECTIVA §3
    "separacion_recorte_min": 40,   # = recortes.json separacion_capitulo_min
    "tope_dia_canal": 6,            # DIRECTIVA §3: máx. 6 por canal y día (capítulos y promos; los recortes tienen su tope aparte)
    "horizonte_rebalanceo_h": 48,   # B: solo se reequilibran por falta de voz los episodios que salen dentro de este plazo
    "margen_voz_h": 2.0,            # las voces deben estar hechas ≥ 2 h antes de la hora de salida
    "coste_por_personaje": 1.0,     # peticiones de Gemini por personaje y episodio
    "busqueda_max_dias": 14,
    "registro_max": 60,
}


def leer_json(ruta, por_defecto=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return por_defecto


def escribir_json(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, ruta)


def leer_config(ruta=None):
    c = dict(DEFECTOS)
    d = leer_json(ruta or CONFIG, {})
    if isinstance(d, dict):
        c.update({k: v for k, v in d.items() if k in DEFECTOS and not k.startswith("_")})
    import cadencia as CAD
    for k in ("min_entre_piezas", "tope_dia_canal"):
        c[k] = CAD.valor(k, c[k])
    return c


def fecha(s):
    try:
        t = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=UTC)
    except Exception:
        return None


def iso_madrid(t):
    """«2026-12-02T14:30:00+01:00»: misma forma que escribe montar_episodio.py."""
    return M.madrid(t.astimezone(UTC)).isoformat(timespec="seconds")


# ---------------------------------------------------------------------------------------------------- piezas
def tiene_video(post):
    return bool(post.get("video_externo") or post.get("_video_externo_usado") or isinstance(post.get("renderizado"), str))


def es_episodio(pid, post, hay_eps):
    """Episodio de El Jambo con eps.json (nunca recortes ni promos de app: esas no se reprograman aquí)."""
    return bool(hay_eps) and ("jambo" in str(pid).lower() or FS.es_sabias_que(pid)) and (post or {}).get("tipo") != "recorte"   # 10/12/2026: «¿Sabías que?» también es un episodio con voz


def antiguedad_dias(post, ahora):
    t = fecha(post.get("_cuando_original")) or fecha(post.get("cuando"))
    return None if t is None else (ahora - t).total_seconds() / 86400


def protegida(post, cal):
    """Nunca se toca lo aprobado ni lo que lleva el visto bueno del dueño; lo rechazado lo trata R9 por su cuenta."""
    return bool(cal.get("aprobado") or cal.get("aprobado_por") or post.get("aprobado_por") or cal.get("aprobado") is False)


def en_cola_de_voz(pid, post, cal, hay_eps):
    """Episodio sin vídeo que aún puede salir (no rechazado, no agotó los intentos de render)."""
    return (es_episodio(pid, post, hay_eps) and not tiene_video(post) and not protegida(post, cal)
            and int(post.get("_intentos_render") or 0) < MAX_INTENTOS_RENDER)


def expira_por_antiguedad(pid, post, cal, hay_eps, ahora, cfg):
    """Motivo (texto) si un episodio sin vídeo supera el tope de antigüedad; None si no."""
    if not en_cola_de_voz(pid, post, cal, hay_eps):
        return None
    d = antiguedad_dias(post, ahora)
    if d is not None and d > cfg["antiguedad_max_dias"]:
        return f"episodio sin vídeo tras {d:.1f} días desde su primera hora (tope {cfg['antiguedad_max_dias']} días)"
    return None


def leer_piezas(cola=COLA):
    """[{pid, post, cal, guion, eps, hay_eps}] de cola/."""
    out = []
    for d in sorted(glob.glob(os.path.join(cola, "*", ""))):
        pid = os.path.basename(os.path.dirname(d))
        post = leer_json(os.path.join(d, "post.json"), {})
        if not isinstance(post, dict):
            continue
        cal = leer_json(os.path.join(d, "calidad.json"), {})
        eps = leer_json(os.path.join(d, "eps.json"), None)
        out.append({"pid": pid, "post": post, "cal": cal if isinstance(cal, dict) else {}, "eps": eps,
                    "hay_eps": os.path.exists(os.path.join(d, "eps.json"))})
    return out


def ocupacion(piezas, publicados=PUBLICADOS):
    """{pid: (t_utc, es_recorte)} de cola/ y de publicados/ (las salidas ya hechas también ocupan el hueco de su hora)."""
    occ = {}
    for p in piezas:
        t = fecha(p["post"].get("cuando"))
        if t:
            occ[p["pid"]] = (t, p["post"].get("tipo") == "recorte")
    for f in glob.glob(os.path.join(publicados, "*", "post.json")):
        post = leer_json(f, {}) or {}
        t = fecha(post.get("cuando"))
        if t:
            occ["pub:" + os.path.basename(os.path.dirname(f))] = (t, post.get("tipo") == "recorte")
    return occ


def demanda_de(p, voces, claves, voces_listas, cfg, prev=None):
    """`prev` = {pid: «eleven»|«gemini»} (reparto_eleven.previsto): lo que va con ElevenLabs no gasta cuota de Gemini."""
    return VC.coste_pieza(VC.personajes_de(p["eps"]), p["post"].get("_espera_voz"), voces, claves,
                          listas=p["pid"] in voces_listas, tiene_video=tiene_video(p["post"]),
                          por_personaje=cfg["coste_por_personaje"], reparto=(prev or {}).get(p["pid"]))


def reparto_previsto(piezas, ahora):
    """{pid: «eleven»|«gemini»} previsto para los episodios en cola de voz ({} si el reparto de ElevenLabs no está activo o falla: se calcula todo con Gemini)."""
    try:
        import reparto_eleven as RE
        if not RE.activo(ahora=ahora):
            return {}
        pend = [p for p in piezas if en_cola_de_voz(p["pid"], p["post"], p["cal"], p["hay_eps"])]
        return RE.previsto(pend, ahora)
    except Exception:
        return {}


# ---------------------------------------------------------------------------------------------------- huecos
def dia_madrid(t):
    return M.madrid(t.astimezone(UTC)).date()


def hueco_libre(t, occ, cfg, ignorar=None):
    """¿Se puede poner un capítulo a la hora t? Separación con capítulos/promos y recortes, y tope diario de capítulos/promos."""
    d = dia_madrid(t)
    n_dia = 0
    for pid, (o, recorte) in occ.items():
        if pid == ignorar:
            continue
        sep = cfg["separacion_recorte_min"] if recorte else cfg["min_entre_piezas"]
        if abs((t - o).total_seconds()) < sep * 60:
            return False
        if not recorte and dia_madrid(o) == d:
            n_dia += 1
    return n_dia < cfg["tope_dia_canal"]


def huecos_desde(desde, cfg, huecos=None):
    """Instantes de salida (Madrid) ≥ desde, en orden, hasta `busqueda_max_dias` días. `huecos` = horas «HH:MM» del formato (por defecto, las de Jambo)."""
    dia = dia_madrid(desde)
    for _ in range(int(cfg["busqueda_max_dias"]) + 2):
        for h in (huecos or M.HUECOS):
            t = M.madrid_a_utc(dia, h).astimezone(UTC)
            if t >= desde:
                yield t
        dia += dt.timedelta(days=1)


def buscar_hueco(pid, desde, occ, cfg, plan=None, demanda=None):
    """Primer hueco libre ≥ desde en los huecos de su formato (que además quepa en la voz si hay plan). Devuelve (t, con_voz_verificada) o (None, False).
    Si ninguno cabe en la voz dentro de la búsqueda, devuelve (primer hueco libre, False): la pieza no se pierde."""
    primero = None
    for t in huecos_desde(desde, cfg, M.huecos_de(pid)):
        if not hueco_libre(t, occ, cfg, ignorar=pid):
            continue
        if primero is None:
            primero = t
        if plan is None or not plan.activo or plan.admite(pid, t, demanda or {}):
            return t, bool(plan is not None and plan.activo)
    return primero, False


# ---------------------------------------------------------------------------------------------------- plan
def planificar(piezas, ahora, cfg=None, claves=None, voces=None, voces_listas=(), occ=None):
    """Lista de movimientos [{pieza, de, a, motivo, voz_verificada}] (no escribe nada). `claves`/`voces` None = se leen de los ficheros."""
    cfg = cfg or leer_config()
    if not cfg.get("activo", True):
        return []
    claves = VC.cargar_claves(None, ahora) if claves is None else claves
    voces = VC.cargar_voces() if voces is None else voces
    occ = dict(ocupacion(piezas) if occ is None else occ)
    pend = [p for p in piezas if en_cola_de_voz(p["pid"], p["post"], p["cal"], p["hay_eps"]) and fecha(p["post"].get("cuando"))]
    plan = VC.PlanVoz(ahora, claves, voces, cfg["margen_voz_h"])
    prev = reparto_previsto(piezas, ahora)
    dem = {p["pid"]: demanda_de(p, voces, claves, set(voces_listas), cfg, prev) for p in pend}
    for p in pend:
        plan.anadir(p["pid"], fecha(p["post"]["cuando"]), dem[p["pid"]])
    cambios, movidas = [], {}
    por_pid = {p["pid"]: p for p in pend}

    def mover(p, nuevo, motivo, verificada):
        pid = p["pid"]
        antes = occ[pid][0] if pid in occ else fecha(p["post"]["cuando"])
        cambios.append({"pieza": pid, "de": antes, "a": nuevo, "motivo": motivo, "voz_verificada": verificada})
        movidas[pid] = nuevo
        occ[pid] = (nuevo, False)
        plan.quitar(pid)
        plan.anadir(pid, nuevo, dem[pid])

    # A) a punto de pasar o ya pasadas: al siguiente hueco libre, conservando el orden relativo
    pisos = {}   # último hueco asignado por formato (Jambo / ¿Sabías que?): el orden relativo se conserva dentro de cada formato
    limite = ahora + dt.timedelta(minutes=cfg["antelacion_min"])
    margen = ahora + dt.timedelta(minutes=cfg["margen_min"])
    for p in sorted(pend, key=lambda x: (fecha(x["post"]["cuando"]), x["pid"])):
        t = fecha(p["post"]["cuando"])
        if t >= limite:
            continue
        formato = FS.es_sabias_que(p["pid"])
        piso = pisos.get(formato)
        desde = max(margen, piso + dt.timedelta(minutes=1) if piso else margen)
        estado = "espera voz" if p["post"].get("_espera_voz") else "sin vídeo"
        nuevo, ver = buscar_hueco(p["pid"], desde, occ, cfg, plan, dem[p["pid"]])
        if nuevo is None:
            continue
        horas = (ahora - t).total_seconds() / 3600
        cuando_txt = f"su hora pasó hace {horas:.1f} h" if horas > 0 else f"sale en {-horas:.1f} h"
        mover(p, nuevo, f"{estado}: {cuando_txt}" + ("" if ver or not plan.activo else " (sin hueco con voz verificada en la búsqueda)"), ver)
        pisos[formato] = nuevo

    # B) fuera de la capacidad de voz dentro del horizonte: primer hueco libre posterior en que sí cabe (nunca se adelanta)
    horizonte = ahora + dt.timedelta(hours=cfg["horizonte_rebalanceo_h"])
    ya_probadas = set(movidas)
    for _ in range(len(pend) * 2):
        malos = [pid for pid in plan.violaciones() if pid in por_pid and pid not in ya_probadas
                 and (occ.get(pid) or (fecha(por_pid[pid]["post"]["cuando"]), False))[0] < horizonte]
        if not malos:
            break
        pid = min(malos, key=lambda x: (occ[x][0], x))
        p = por_pid[pid]
        ya_probadas.add(pid)
        actual = occ[pid][0]
        nuevo, ver = buscar_hueco(pid, max(actual + dt.timedelta(minutes=1), margen), occ, cfg, plan, dem[pid])
        if nuevo is None or not ver:
            continue   # sin hueco con voz verificada: se deja donde está (no se mueve a ciegas)
        mover(p, nuevo, "capacidad de voz: no cabe a su hora con la cuota real de las claves", True)
    return cambios


# ---------------------------------------------------------------------------------------------------- aplicar y registrar
def aplicar(cambios, ahora, cola=COLA, registro=REGISTRO, cfg=None):
    """Escribe `cuando` nuevo (+ `_cuando_original`, `_reprogramado`) en post.json y apunta el movimiento en el registro acotado."""
    cfg = cfg or leer_config()
    hechos = []
    for c in cambios:
        ruta = os.path.join(cola, c["pieza"], "post.json")
        post = leer_json(ruta, None)
        if not isinstance(post, dict):
            continue
        post.setdefault("_cuando_original", post.get("cuando"))
        rep = post.get("_reprogramado") if isinstance(post.get("_reprogramado"), dict) else {}
        post["_reprogramado"] = {"veces": int(rep.get("veces") or 0) + 1, "ultima": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                 "de": post.get("cuando"), "motivo": c["motivo"]}
        post["cuando"] = iso_madrid(c["a"])
        escribir_json(ruta, post)
        hechos.append({"hora": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"), "pieza": c["pieza"], "de": iso_madrid(c["de"]) if c["de"] else None,
                       "a": post["cuando"], "motivo": c["motivo"]})
    if hechos:
        reg = leer_json(registro, {}) or {}
        lista = (reg.get("registro") if isinstance(reg, dict) else None) or []
        escribir_json(registro, {"_nota": "Movimientos de herramientas/reprogramar.py (acotado a los últimos %d)." % cfg["registro_max"],
                                 "registro": (lista + hechos)[-cfg["registro_max"]:]})
    return hechos


def describir(c):
    return f"{c['pieza']}: {iso_madrid(c['de']) if c['de'] else '?'} -> {iso_madrid(c['a'])} · {c['motivo']}"


def main(argv):
    """--raiz DIR simula sobre una copia del repo (cola/, publicados/, equipo/control/gemini_gasto.json, equipo/voz_gemini.json)."""
    ahora = dt.datetime.now(UTC)
    if "--ahora" in argv:
        ahora = fecha(argv[argv.index("--ahora") + 1])
    raiz = argv[argv.index("--raiz") + 1] if "--raiz" in argv else RAIZ
    cola, pub = os.path.join(raiz, "cola"), os.path.join(raiz, "publicados")
    cfg = leer_config(os.path.join(raiz, "equipo", "control", "reprogramar.json") if "--raiz" in argv and os.path.exists(os.path.join(raiz, "equipo", "control", "reprogramar.json")) else None)
    piezas = leer_piezas(cola)
    claves = VC.cargar_claves(leer_json(os.path.join(raiz, "equipo", "control", "gemini_gasto.json"), {}), ahora)
    voces = VC.cargar_voces(os.path.join(raiz, "equipo", "voz_gemini.json"))
    cambios = planificar(piezas, ahora, cfg, claves, voces, occ=ocupacion(piezas, pub))
    for c in cambios:
        print(("REPROGRAMADA " if "--aplicar" in argv else "reprogramaría ") + describir(c))
    if "--aplicar" in argv:
        aplicar(cambios, ahora, cola, os.path.join(raiz, "equipo", "control", "reprogramaciones.json"), cfg)
    if not cambios:
        print("reprogramar: nada que mover")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
