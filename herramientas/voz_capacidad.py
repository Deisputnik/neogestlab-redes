#!/usr/bin/env python3
"""CAPACIDAD DE VOZ (1/12/2026): cuántos episodios de El Jambo pueden tener sus voces Gemini hechas a tiempo.

Causa que resuelve: había más episodios programados que cuota de voz. Las voces diseñadas (Felipe, Sindy, Jambo, Conchaquetón) solo las sirve
la clave 1 (20 peticiones/día); las claves 2 y 3 solo sirven la voz preestablecida de Rosa. Con 10-12 episodios en cola y ~4 peticiones de voz
diseñada por episodio, la hora de salida pasaba antes de que hubiera voz.

Todo es LÓGICA PURA (sin red, sin claves, sin Gemini): lee `equipo/control/gemini_gasto.json` (solo huecos y huellas, nunca claves) y
`equipo/voz_gemini.json` (personaje -> voz). Modelo de coste (el del dueño): una petición por personaje de Gemini y episodio
(`coste_por_personaje`); Neo va con ElevenLabs y no cuenta.

Modelo de capacidad:
- Cada clave (hueco) tiene `CUOTA_DIA` peticiones por día de Pacífico (reinicio = 09:00 Madrid = 08:00 UTC en invierno).
- Una clave puede servir una voz salvo que conste en su `sin_voz` (se trata como permanente al planificar) o esté inválida/agotada hoy.
- Un conjunto de episodios cabe si, para CADA subconjunto S de voces, la demanda de S no supera las peticiones de las claves que pueden servir
  alguna voz de S (condición de Hall del reparto de peticiones entre claves; exacta porque las peticiones son divisibles).
- Los episodios se ordenan por hora de salida; la demanda acumulada hasta cada episodio debe caber en la capacidad acumulada hasta
  (su hora − `margen_voz_h`): lo que queda hoy y 20 por clave tras cada reinicio de cuota anterior a esa hora.
Si no se conoce el contador (fichero ausente o sin claves), no se limita nada (`PlanVoz.activo` es False).
"""
import datetime as dt
import itertools
import json
import math
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini_claves as GC  # noqa: E402  (día de cuota y reinicio, ya probados)

UTC = dt.timezone.utc
GASTO = os.path.join(RAIZ, "equipo", "control", "gemini_gasto.json")
VOCES = os.path.join(RAIZ, "equipo", "voz_gemini.json")
CUOTA_DIA = GC.CUOTA_DIA
COSTE_POR_PERSONAJE = 1.0
MARGEN_VOZ_H = 2.0
HUECO_VOCES_DISENADAS = 1   # las voces diseñadas (id «voice_…») nacen en el proyecto de la clave 1: las claves 2 y 3 solo sirven la de Rosa (preestablecida)
PERSONAJES_TIPO = ("rosa", "felipe", "sindy", "jambo")   # episodio típico (Conchaquetón sale poco: ~0,2 por episodio)


def leer_json(ruta, por_defecto=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return por_defecto


def cargar_voces(ruta=None):
    """{personaje: id de voz} de equipo/voz_gemini.json (sin Neo: lo paga ElevenLabs)."""
    d = leer_json(ruta or VOCES, {}) or {}
    v = d.get("voces") if isinstance(d, dict) else {}
    return {str(k): str(x) for k, x in (v or {}).items() if k != "neo"}


def cargar_claves(gasto=None, ahora=None):
    """{hueco(int): {"libres_hoy": int, "invalida": bool, "sin_voz": set(ids)}} o {} si no hay contador.
    `gasto` = dict del JSON (o None: se lee el fichero). Si el contador es de otro día de cuota, hoy no se ha gastado nada (pero `sin_voz`
    se conserva: es una limitación de la clave, no del día)."""
    d = gasto if gasto is not None else leer_json(GASTO, {})
    if not isinstance(d, dict) or not isinstance(d.get("claves"), dict) or not d["claves"]:
        return {}
    ahora = ahora or dt.datetime.now(UTC)
    hoy = d.get("fecha") == GC.dia_cuota(ahora)
    out = {}
    for k, e in d["claves"].items():
        try:
            hueco = int(k)
        except (TypeError, ValueError):
            continue
        e = e if isinstance(e, dict) else {}
        gastadas = int(e.get("peticiones") or 0) if hoy else 0
        invalida = bool(e.get("invalida")) and hoy
        agotada = bool(e.get("agotada")) and hoy
        libres = 0 if (invalida or agotada) else max(0, CUOTA_DIA - gastadas)
        out[hueco] = {"libres_hoy": libres, "invalida": invalida,
                      "sin_voz": {str(x) for x in (e.get("sin_voz") or [])}}
    return out


def capaces(claves, voces, hueco_disenadas=HUECO_VOCES_DISENADAS):
    """{personaje: {huecos que pueden servirlo}}. Una voz diseñada («voice_…») solo la sirve la clave `hueco_disenadas` (dato del dueño 1/12/2026,
    coherente con `sin_voz` de gemini_gasto.json, que se reinicia cada día y a veces aún no lo ha aprendido); una preestablecida (Rosa), cualquiera."""
    def sirve(h, e, v):
        return v not in e["sin_voz"] and (not str(v).startswith("voice_") or h == hueco_disenadas)
    return {p: {h for h, e in claves.items() if sirve(h, e, v)} for p, v in voces.items()}


def reinicios_hasta(ahora, t):
    """Cuántos reinicios de cuota (medianoche de Pacífico) hay en (ahora, t]."""
    n, r = 0, GC.reinicio_cuota(ahora)
    while r <= t and n < 400:
        n += 1
        r = GC.reinicio_cuota(r + dt.timedelta(seconds=1))
    return n


def capacidad_hasta(claves, ahora, t):
    """{hueco: peticiones disponibles entre ahora y t}: lo que queda hoy + CUOTA_DIA por cada reinicio hasta t. Las claves inválidas hoy cuentan
    como 0 hoy y como completas mañana (la validez se reevalúa cada día)."""
    n = reinicios_hasta(ahora, max(t, ahora))
    return {h: e["libres_hoy"] + n * CUOTA_DIA for h, e in claves.items()}


# ---------------------------------------------------------------------------------------------------- demanda
def personajes_de(eps):
    """Personajes de Gemini que hablan en un eps.json (lista de episodios o uno solo), en orden de aparición, sin Neo."""
    ep = eps[0] if isinstance(eps, list) and eps else (eps if isinstance(eps, dict) else {})
    vistos = []
    for e in ep.get("escenas") or []:
        h = e.get("h")
        if h and e.get("v") and h != "neo" and h not in vistos:
            vistos.append(h)
    return vistos


def coste_pieza(personajes, espera_voz, voces, claves, listas=False, tiene_video=False, por_personaje=COSTE_POR_PERSONAJE, reparto=None):
    """{personaje: peticiones} que aún necesita un episodio.
    - con vídeo, o con las voces completas en la release «voces» (`listas`): nada;
    - esperando a Neo/ElevenLabs («neo...»): las voces de Gemini ya están hechas: nada;
    - esperando Gemini con «faltan X de N réplicas»: como mucho X personajes (los más restrictivos primero, por prudencia);
    - con el reparto de ElevenLabs (`reparto == "eleven"`, 04/12/2026, herramientas/reparto_eleven.py): nada de Gemini (lo limita el saldo de ElevenLabs);
    - en cualquier otro caso: un personaje = `por_personaje` peticiones."""
    if tiene_video or listas or reparto == "eleven":
        return {}
    espera = str(espera_voz or "")
    if espera.startswith("neo"):
        return {}
    ps = [p for p in personajes if p in voces]
    m = re.search(r"faltan\s+(\d+)\s+de\s+(\d+)", espera)
    if m and espera.startswith("gemini"):
        faltan = int(m.group(1))
        cap = capaces(claves, voces) if claves else {}
        ps = sorted(ps, key=lambda p: (len(cap.get(p, ())), p))[:max(0, faltan)]
    return {p: por_personaje for p in ps}


# ---------------------------------------------------------------------------------------------------- condición de Hall
def cabe(demanda, capacidad, cap_voz, voces=None, tolerancia=1e-9):
    """True si la demanda ({personaje: peticiones}) cabe en la capacidad ({hueco: peticiones}); cap_voz = {personaje: {huecos}}."""
    ps = [p for p, d in demanda.items() if d > 0]
    for r in range(1, len(ps) + 1):
        for S in itertools.combinations(ps, r):
            huecos = set().union(*(cap_voz.get(p, set()) for p in S))
            if sum(demanda[p] for p in S) > sum(capacidad.get(h, 0) for h in huecos) + tolerancia:
                return False
    return True


def sumar(a, b):
    out = dict(a)
    for p, d in b.items():
        out[p] = out.get(p, 0) + d
    return out


class PlanVoz:
    """Episodios con su hora y su demanda de voz; decide si caben. `items`: [(id, t_utc, {personaje: peticiones})].
    `activo` = False cuando no se conoce la cuota (no se limita nada)."""
    def __init__(self, ahora, claves=None, voces=None, margen_h=MARGEN_VOZ_H):
        self.ahora = ahora
        self.claves = cargar_claves(None, ahora) if claves is None else claves
        self.voces = cargar_voces() if voces is None else voces
        self.cap_voz = capaces(self.claves, self.voces)
        self.margen = dt.timedelta(hours=margen_h)
        self.items = []

    @property
    def activo(self):
        return bool(self.claves) and bool(self.voces)

    def anadir(self, pid, t, demanda):
        self.items.append((pid, t, dict(demanda)))

    def quitar(self, pid):
        self.items = [x for x in self.items if x[0] != pid]

    def violaciones(self, items=None):
        """Ids cuya demanda acumulada (por hora de salida) no cabe en la capacidad acumulada hasta su hora − margen."""
        if not self.activo:
            return set()
        malos, acum = set(), {}
        for pid, t, dem in sorted(self.items if items is None else items, key=lambda x: (x[1], x[0])):
            acum = sumar(acum, dem)
            if not any(d > 0 for d in dem.values()):
                continue
            cap = capacidad_hasta(self.claves, self.ahora, max(t - self.margen, self.ahora))
            if not cabe(acum, cap, self.cap_voz):
                malos.add(pid)
        return malos

    def admite(self, pid, t, demanda):
        """¿Poner `pid` a la hora `t` (quitándolo de donde estuviera) deja a alguien fuera de capacidad que antes cupiera, o a él mismo?
        Lo que ya estaba fuera de capacidad no impide colocar otros ni a sí mismo en un hueco válido."""
        if not self.activo or not any(d > 0 for d in demanda.values()):
            return True
        sin = [x for x in self.items if x[0] != pid]
        antes = self.violaciones(sin)
        despues = self.violaciones(sin + [(pid, t, dict(demanda))])
        return pid not in despues and despues <= antes


# ---------------------------------------------------------------------------------------------------- resumen para panel y ESTADO.md
def episodios_posibles(claves, voces, capacidad, personajes=PERSONAJES_TIPO):
    """Cuántos episodios típicos (un personaje de Gemini = una petición) caben en `capacidad` ({hueco: peticiones})."""
    cap_voz = capaces(claves, voces)
    ps = [p for p in personajes if p in voces]
    if not ps:
        return 0
    n = 0
    while n < 200 and cabe({p: n + 1 for p in ps}, capacidad, cap_voz):
        n += 1
    return n


def resumen(ahora=None, gasto=None, voces=None, items=None, margen_h=MARGEN_VOZ_H):
    """Capacidad de voz de hoy y de mañana para el panel y ESTADO.md. Sin claves: solo huecos y contadores.
    `items` = [(id, t_utc, demanda)] de los episodios en cola para comparar con la capacidad."""
    ahora = ahora or dt.datetime.now(UTC)
    claves = cargar_claves(gasto, ahora)
    voces = cargar_voces() if voces is None else voces
    if not claves:
        return {"disponible": False, "motivo": "sin contador de Gemini (gemini_gasto.json)"}
    reinicio = GC.reinicio_cuota(ahora)
    hoy = {h: e["libres_hoy"] for h, e in claves.items()}
    manana = {h: CUOTA_DIA for h in claves}   # el día siguiente, tras el reinicio (la validez de las claves se reevalúa)
    cap_voz = capaces(claves, voces)
    r = {
        "disponible": True,
        "reinicio_utc": reinicio.strftime("%Y-%m-%d %H:%M UTC"),
        "claves": {str(h): {"libres_hoy": e["libres_hoy"], "voces_que_no_sirve": len(e["sin_voz"]),
                            "invalida_hoy": e["invalida"]} for h, e in sorted(claves.items())},
        "voces_por_clave": {p: sorted(h for h in cap_voz[p]) for p in sorted(cap_voz)},
        "hoy": {"peticiones_libres": sum(hoy.values()), "episodios": episodios_posibles(claves, voces, hoy)},
        "manana": {"peticiones": sum(manana.values()), "episodios": episodios_posibles(claves, voces, manana)},
        "coste_episodio_tipico": {p: COSTE_POR_PERSONAJE for p in PERSONAJES_TIPO if p in voces},
    }
    if items is not None:
        plan = PlanVoz(ahora, claves, voces, margen_h)
        for pid, t, dem in items:
            plan.anadir(pid, t, dem)
        r["pendientes"] = {
            "episodios_con_voz_pendiente": sum(1 for _, _, d in items if any(x > 0 for x in d.values())),
            "peticiones_pendientes": round(sum(sum(d.values()) for _, _, d in items), 2),
            "fuera_de_capacidad": sorted(plan.violaciones()),
        }
    return r


def lineas_md(res):
    """Líneas de ESTADO.md."""
    if not res or not res.get("disponible"):
        return [f"- (sin datos: {(res or {}).get('motivo', 'sin contador')})"]
    L = [f"- Hoy (hasta el reinicio de cuota, {res['reinicio_utc']}): {res['hoy']['peticiones_libres']} peticiones libres = "
         f"{res['hoy']['episodios']} episodios típicos con voz · Mañana: {res['manana']['peticiones']} peticiones = "
         f"{res['manana']['episodios']} episodios"]
    L.append("- Por clave (libres hoy): " + ", ".join(
        f"clave {h}: {c['libres_hoy']}" + (" (inválida)" if c["invalida_hoy"] else "") + (f" (no sirve {c['voces_que_no_sirve']} voces)" if c["voces_que_no_sirve"] else "")
        for h, c in res["claves"].items()))
    L.append("- Voces que sirve cada clave: " + "; ".join(f"{p} → {','.join(map(str, hs)) or 'ninguna'}" for p, hs in res["voces_por_clave"].items()))
    try:
        import reparto_eleven as RE
        L += RE.lineas_md(RE.resumen())
    except Exception:
        pass
    p = res.get("pendientes")
    if p:
        L.append(f"- Episodios en cola con voz pendiente: {p['episodios_con_voz_pendiente']} ({p['peticiones_pendientes']} peticiones); "
                 f"fuera de capacidad a su hora: {', '.join(p['fuera_de_capacidad']) or 'ninguno'}")
    return L


if __name__ == "__main__":
    print(json.dumps(resumen(), ensure_ascii=False, indent=1))
