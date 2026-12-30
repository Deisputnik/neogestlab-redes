#!/usr/bin/env python3
"""INVITADOS (25/12/2026, orden del dueño «Aplica y haz todo»): personajes nuevos como apoyos puntuales.

- Calendario por número de capítulo (`turno`): como mucho UN invitado por capítulo y nunca en capítulos seguidos.
- Voz: la suya, diseñada con Gemini, aunque el resto del capítulo vaya con ElevenLabs. Solo ellos pueden mezclar motor (no tienen otra voz).
- Cupo: NUNCA se usa la clave 1 de Gemini (es la de las voces del reparto); como mucho 2 intentos por capítulo.
- Si su voz falla, el capítulo sale igual: `efectivo` pasa su frase a otro personaje presente y quita su aparición. El texto no cambia, así
  que subtítulos, guion.json y control de audio siguen cuadrando.
"""
import json, os, shutil, subprocess, sys, tarfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

# voz = id diseñado el 25/12/2026 con la clave 2 (solo la ve la clave que la creó). max = réplicas por capítulo (0 = mudo).
INVITADOS = {
    "ojopollo": {"nombre": "El Ojo Pollo", "desde": 221, "max": 1, "voz": "voice_72ytyzypifvc",
                 "ficha": "amigo del Nene; lo ve todo y casi no habla: UNA sola frase, seca, al final (remate o el gag justo antes), que suelta algo que vio"},
    "anfeta": {"nombre": "El Anfeta", "desde": 230, "max": 2, "voz": "voice_cl2qfsdi3f48",
               "ficha": "amigo del Nene; hiperactivo, tres cosas a la vez y ninguna terminada; frases atropelladas y cortas (sin referencias a sustancias)"},
    "ruskis": {"nombre": "El Ruskis", "desde": 239, "max": 2, "voz": "voice_38yce22do3c7",
               "ficha": "amigo del Nene en chándal y riñonera; «importación» de cosas con papeles que no cuadran; tranquilo, comercial; sin burla de origen ni acento"},
    "nino": {"nombre": "El niño del bloque", "desde": 239, "max": 0, "voz": None,
             "ficha": "listo y callado; NO habla nunca: solo sale en «p» y reacciona con la cara"},
    # 30/12/2026 (orden del dueño): la novia de Felipe, con voz propia. Sin turno («siempre»): sale cuando la historia la pide. Si su voz no está,
    # el capítulo ESPERA («espera»): su bronca no la puede decir otro. Voz: catálogo de Google en castellano (telefono.candidatas).
    "novia": {"nombre": "Vanesa Cabó", "desde": 0, "max": 5, "voz": "catalogo", "siempre": True, "espera": True,
              "ficha": "novia de Felipe; mandona y sin una: le regaña, le exige y le deja en evidencia; él obedece"},
}
SUSTITUTOS = ("felipe", "rosa", "sindy", "conchaqueton")   # tienen voz en los dos motores (nunca el Nene: su voz va con ceceo)
MAX_INTENTOS = 2
MAX_INTENTOS_ESPERA = 8   # quien «espera» (la novia) reintenta en más pasadas
CARPETA = "invitado"   # cola/<id>/invitado/ (ignorada por git); en el artefacto «listos» viaja dentro de voces/


def turno(cap):
    """Invitado que puede salir en el capítulo `cap`, o None. Determinista: 221 Ojo Pollo, 230 estrena el Anfeta, 239 el Ruskis, 242 el niño."""
    if not isinstance(cap, int) or cap < 221 or (cap - 221) % 3:
        return None
    if cap < 230:
        return "ojopollo"
    if cap < 239:
        return ("anfeta", "ojopollo", "anfeta")[(cap - 230) // 3]
    return ("ruskis", "nino", "ojopollo", "anfeta")[((cap - 239) // 3) % 4]


def encargo(cap0, n):
    """Texto para el guionista: qué invitado puede salir en cada capítulo de la tanda."""
    lineas = []
    for c in range(cap0, cap0 + n):
        q = turno(c)
        if q:
            d = INVITADOS[q]
            uso = "MUDO, sin réplicas" if not d["max"] else f"máx. {d['max']} réplica(s)"
            lineas.append(f"- Cap. {c}: «{q}» ({d['nombre']}: {d['ficha']}; {uso}).")
    if not lineas:
        return ""
    return ("INVITADOS (opcional; solo en su capítulo, nunca protagonista ni gancho; cuenta como un hablante más; su frase no lo nombra y vale "
            "dicha por otro):\n" + "\n".join(lineas) + "\n")


def _habla(e):
    return bool(e.get("h") in INVITADOS and (e.get("v") or e.get("t")))


def validar(ep):
    """Motivos (lista vacía = bien). Solo para guiones NUEVOS; los rehechos no se tocan."""
    if ep.get("rehecho_de"):
        return []
    esc = [e for e in ep.get("escenas") or [] if isinstance(e, dict)]
    salen = {e.get("h") for e in esc} | {q for e in esc for q in (e.get("p") or []) if isinstance(q, str)}
    salen &= set(INVITADOS)
    m = []
    if ep.get("protagonista") in INVITADOS:
        m.append("un invitado nunca es protagonista")
    if not salen:
        return m
    toca = turno(ep.get("capitulo"))
    for q in sorted(salen):
        if q != toca and not INVITADOS[q].get("siempre"):
            m.append(f"«{q}» no toca en el capítulo {ep.get('capitulo')} (invitado de este capítulo: {toca or 'ninguno'}): quítalo")
    for q in sorted(salen):
        suyas = [i for i, e in enumerate(esc) if e.get("h") == q]
        tope = INVITADOS[q]["max"]
        if not tope and suyas:
            m.append(f"«{q}» es mudo: no puede tener réplicas (solo en «p»)")
        elif len(suyas) > tope:
            m.append(f"«{q}» habla {len(suyas)} veces (máximo {tope})")
        if 0 in suyas:
            m.append(f"«{q}» no abre el capítulo: el gancho es del protagonista")
        if q == "ojopollo" and suyas and min(suyas) < len(esc) - 4:
            m.append("el Ojo Pollo habla al final: en el remate o en el gag justo antes")
    return m


def hablan(ep):
    """Invitados con réplica en el episodio, en orden de aparición."""
    return list(dict.fromkeys(e["h"] for e in ep.get("escenas") or [] if _habla(e)))


def _sustituto(escenas, i):
    for q in (escenas[i].get("p") or []):
        if q in SUSTITUTOS:
            return q
    for e in reversed(escenas[:i]):
        if e.get("h") in SUSTITUTOS:
            return e["h"]
    return "felipe"


def efectivo(ep, con_audio=()):
    """Copia del episodio tal y como se va a montar. `con_audio` = índices de escena cuya voz de invitado existe. El invitado con ALGUNA réplica
    sin voz desaparece entero: sus frases las dice otro personaje presente y deja de salir en pantalla. Sin invitados, devuelve lo mismo."""
    escenas = ep.get("escenas") or []
    fuera = {e["h"] for i, e in enumerate(escenas) if _habla(e) and i not in con_audio}
    if not fuera:
        return ep
    nuevas = []
    for i, e in enumerate(escenas):
        c = dict(e)
        relevo = _sustituto(escenas, i) if c.get("h") in fuera else None
        if relevo:
            c["h"] = relevo
        if isinstance(c.get("p"), list) and fuera & set(c["p"]):
            p = [relevo if q in fuera and relevo else q for q in c["p"]]
            c["p"] = list(dict.fromkeys(q for q in p if q not in fuera)) or ([c["h"]] if c.get("h") else [])
        for k in ("a", "cast"):
            if isinstance(c.get(k), dict) and fuera & set(c[k]):
                c[k] = {q: v for q, v in c[k].items() if q not in fuera}
        nuevas.append(c)
    return {**ep, "escenas": nuevas}


# ------------------------------------------------------------------------------------------------ audio
def leer_audio(carpeta, n3):
    """{índice de escena: entrada} de las voces de invitado listas en `carpeta` (invitado.json + mp3). Cualquier fallo = {}."""
    try:
        d = json.load(open(os.path.join(carpeta, "invitado.json"), encoding="utf-8"))
        return {int(k.split("_")[1]): v for k, v in d.get("replicas", {}).items()
                if k.startswith(n3 + "_") and os.path.isfile(os.path.join(carpeta, v["archivo"]))}
    except Exception:
        return {}


def sin_voz_obligada(ep, con_audio=()):
    """Escenas de quien no admite relevo («espera») y aún no tiene audio: el capítulo no se monta todavía."""
    return [i for i, e in enumerate(ep.get("escenas") or []) if _habla(e) and INVITADOS[e["h"]].get("espera") and i not in con_audio]


def con_audio(n):
    return set(leer_audio(f"cola/{n}/{CARPETA}", n[:3]))


def copiar(n, destino):
    """Lleva las voces de invitado de cola/<n> junto al resto (carpeta de salida del montaje o artefacto)."""
    d = f"cola/{n}/{CARPETA}"
    if os.path.isdir(d):
        os.makedirs(destino, exist_ok=True)
        for f in os.listdir(d):
            if f == "invitado.json" or f.startswith("inv_"):
                shutil.copy(f"{d}/{f}", f"{destino}/{f}")


def _guardar_json(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def _voces_gemini(pedido_f, out, env):
    """generar + cortar (Whisper comprueba que se oye el texto) en procesos aparte, con tiempo máximo."""
    herr = os.path.join(AQUI, "voces_gemini.py")
    for paso, limite in (("generar", 150), ("cortar", 150)):
        p = subprocess.run([sys.executable, herr, paso, pedido_f, out], env=env, text=True, capture_output=True, timeout=limite)
        print(p.stdout[-3000:], p.stderr[-600:], flush=True)


def _apuntar_gasto(copia, ruta):
    """Suma al contador real SOLO las peticiones gastadas por el invitado: un error de su voz no puede marcar una clave como agotada o mala."""
    import gemini_claves as GC
    presentes = GC.leer_claves()
    estado, gastado = GC.cargar(ruta, presentes), GC.cargar(copia, presentes)
    for k, e in gastado["claves"].items():
        extra = e.get("peticiones", 0) - (estado["claves"].get(k) or {}).get("peticiones", 0)
        if extra > 0:
            GC.registrar(estado, k, peticiones=extra)
    GC.guardar(estado, presentes, ruta)


def generar(n, ep, correr=_voces_gemini):
    """Intenta dejar en cola/<n>/invitado/ la voz de sus invitados. Devuelve True si están todas. Puede lanzar: quien llama lo protege."""
    import gemini_claves as GC
    quienes = hablan(ep)
    if not quienes or any(not INVITADOS[q]["voz"] for q in quienes):
        return False
    n3, d = n[:3], f"cola/{n}/{CARPETA}"
    os.makedirs(d, exist_ok=True)
    idx = [i for i, e in enumerate(ep["escenas"]) if _habla(e)]
    if set(idx) <= set(leer_audio(d, n3)):
        return True
    try:
        estado = json.load(open(f"{d}/invitado.json", encoding="utf-8"))
    except Exception:
        estado = {}
    if estado.get("intentos", 0) >= (MAX_INTENTOS_ESPERA if any(INVITADOS[q].get("espera") for q in quienes) else MAX_INTENTOS):
        return False
    if not [h for h, _ in GC.leer_claves() if h != 1]:
        print("invitados: no hay clave de Gemini distinta de la 1; su frase la dirá otro personaje", flush=True)
        return False
    estado = {"intentos": estado.get("intentos", 0) + 1, "replicas": {}}
    _guardar_json(f"{d}/invitado.json", estado)   # se cuenta el intento ANTES: si el proceso muere, no se repite sin fin
    out = f"/tmp/invitado/{n}"; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    solo = json.loads(json.dumps(ep)); solo["slug"] = n
    for i, e in enumerate(solo["escenas"]):
        if i not in idx:
            e.pop("v", None)
    try:
        modelos = json.load(open("equipo/voces_gemini/pedido.json", encoding="utf-8")).get("modelos")
    except Exception:
        modelos = None
    import telefono as TEL
    pedido = {"modelos": modelos, "episodios": [solo],
              "voces": {q: TEL.candidatas(q) if INVITADOS[q]["voz"] == "catalogo" else [INVITADOS[q]["voz"]] for q in quienes},
              "estricto": quienes if estado["intentos"] > 1 else []}
    _guardar_json(f"{out}/pedido.json", pedido)
    copia = f"{out}/gasto.json"
    if os.path.exists(GC.GASTO):
        shutil.copy(GC.GASTO, copia)
    env = {k: v for k, v in os.environ.items() if k != "GEMINI_API_KEY"}   # la clave 1 es la de las voces del capítulo: no se toca
    env["GEMINI_GASTO_FILE"] = copia
    try:
        correr(f"{out}/pedido.json", out, env)
    finally:
        if os.path.exists(copia):
            _apuntar_gasto(copia, GC.GASTO)
    man = json.load(open(f"{out}/{n3}_voces.json", encoding="utf-8"))
    malas = {x["replica"] for x in json.load(open(f"{out}/informe.json", encoding="utf-8")).get("repetir") or []}
    claves = [f"{n3}_{i}" for i in idx]
    if not all(k in man and k not in malas and os.path.isfile(f"{out}/{man[k]['archivo']}") for k in claves):
        print(f"invitados: {n}: la voz no pasa el control; su frase la dirá otro personaje", flush=True)
        return False
    for k in claves:
        nombre = f"inv_{k}.mp3"
        shutil.copy(f"{out}/{man[k]['archivo']}", f"{d}/{nombre}")
        estado["replicas"][k] = {**man[k], "archivo": nombre}
    _guardar_json(f"{d}/invitado.json", estado)
    return True


def preparar_voces(ids, leer_ep, hash_guion, gh, tiempo_max=420):
    """Para el job `voces`: voz de invitado de cada episodio pendiente, con caché en la release «voces». Nunca lanza."""
    import time
    t0 = time.time()
    for n in ids:
        try:
            ep = leer_ep(n)
            if not hablan(ep):
                continue
            d = f"cola/{n}/{CARPETA}"
            nombre = f"voces_{n}_invitado_{hash_guion(n)}.tgz"
            if not os.path.isdir(d):
                tmp = f"/tmp/inv_{n}"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
                if not gh("release", "download", "voces", "-p", nombre, "-D", tmp).returncode and os.path.exists(f"{tmp}/{nombre}"):
                    os.makedirs(d)
                    with tarfile.open(f"{tmp}/{nombre}") as t:
                        t.extractall(d, filter="data") if sys.version_info >= (3, 12) else t.extractall(d)
            if set(i for i, e in enumerate(ep["escenas"]) if _habla(e)) <= set(leer_audio(d, n[:3])) or time.time() - t0 > tiempo_max:
                continue
            try:
                ok = generar(n, ep)
                print(f"invitados: {n}: voz de invitado {'lista' if ok else 'no disponible (saldrá sin él)'}", flush=True)
            finally:
                if os.path.isfile(f"{d}/invitado.json"):   # se guarda también el intento fallido, para no gastar cupo sin fin
                    ruta = f"/tmp/{nombre}"
                    with tarfile.open(ruta, "w:gz") as t:
                        for f in os.listdir(d):
                            t.add(f"{d}/{f}", arcname=f)
                    gh("release", "upload", "voces", ruta, "--clobber")
        except Exception as e:
            print(f"invitados: {n}: {type(e).__name__}: {e} (saldrá sin él)", flush=True)
