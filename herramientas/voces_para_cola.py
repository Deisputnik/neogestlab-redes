#!/usr/bin/env python3
"""Voces Gemini del reparto no-Neo para los episodios de cola/ que va a renderizar la pasada (29/11/2026).

REGLA DEL DUEÑO: las voces no cambian de motor. Rosa, Felipe, Sindy, Jambo y Conchaquetón = voces Gemini diseñadas; edge-tts NO es respaldo.
Si no hay clave o cuota, el episodio ESPERA: post.json -> _espera_voz = "gemini sin cuota" (+ _espera_voz_desde), sin gastar _intentos_render.

Para cada cola/<id>/ con eps.json y post.json, sin video_externo y sin cola/<id>/voces/ (orden por hora de salida `cuando`, los que salen antes
primero, hasta MAX_PIEZAS, o solo PIEZA) construye UN pedido conjunto (/tmp/voces_pedido.json: cada personaje gasta UNA petición por pasada) y
encadena voces_gemini.py preparar -> generar -> cortar -> reparar. Los mp3 y <NNN>_voces.json van a cola/<id>/voces/ (en .gitignore).

Ahorro de cuota:
- Caché por episodio: release «voces» del repo, asset voces_<id>_<hash del eps.json>.tgz. Si el render falla o se repite, se bajan de ahí y no se
  vuelve a pedir nada a Gemini; solo se regenera si cambia el guion (otro hash). El orquestador borra el asset al publicar el vídeo.
- Contador diario equipo/control/gemini_gasto.json (día de Pacífico, el de la cuota), POR CLAVE: 10 peticiones/día por modelo x 2 modelos = 20 por clave.
  Con varias claves (GEMINI_API_KEY, GEMINI_API_KEY_2..10, herramientas/gemini_claves.py) se rota a la siguiente al agotarse una; el episodio solo
  espera «sin cuota» cuando TODAS están agotadas o inválidas. Mismo modelo y mismas voces con cualquier clave. Lo escribe voces_gemini.py generar.
  Un lote cuesta una petición por personaje distinto (<= 5). Sin cuota para el lote, no se gasta nada y los episodios esperan.
- Si Neo no tiene ElevenLabs disponible (clave, tope mensual o saldo) no se gasta cuota Gemini en voces que no se podrán usar todavía.
Nunca tumba el render: sale siempre con código 0.

PERSISTENCIA PARCIAL (29/11/2026, tras el run 46298926844: ningún episodio completo por 7 réplicas de 35 que no pasaban el control):
- Cada réplica que PASA el control de Calidad (Whisper compara lo oído con el guion) se guarda ya, por episodio, en la release «voces»
  (asset voces_<id>_parcial.tgz: mp3 + parcial.json con el «sello» de voz+texto de cada réplica). No se regenera nunca mientras el sello no cambie.
- Cada pasada pide solo lo que FALTA, en tandas: por personaje, como mucho K_REPLICAS réplicas (las de los episodios que salen antes primero)
  por petición; las que fallan se reintentan en la tanda siguiente en modo estricto («di exactamente el texto, sin añadir ni quitar»).
- Un episodio solo se completa (cola/<id>/voces/ + caché completa) cuando TODAS sus réplicas pasan; hasta entonces espera (sin edge-tts).
- Cuota: cada tanda cuesta una petición por personaje con réplicas pendientes; se apunta tanda a tanda en gemini_gasto.json y una pasada no gasta
  más de PETICIONES_PASADA (el resto del día queda para otras pasadas).
- Sin cabeza de línea: los episodios cuya hora ya pasó y llevan >= PASADAS_VENCIDA pasadas (y >= VENCIDA_H horas) esperando voz van DETRÁS de los
  frescos al elegir los MAX_PIEZAS de la pasada (no se borran: desde el 1/12/2026 el Controlador los REPROGRAMA al siguiente hueco libre, R12, en vez de expirarlos).
"""
import datetime, glob, hashlib, json, os, shutil, subprocess, sys, tarfile, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import telefono as TEL   # 30/12/2026: voz del otro lado del teléfono
import invitados as INV   # 25/12/2026: personajes invitados (voz propia, con relevo si falla)
import gemini_claves as GC   # 30/11/2026: varias claves (GEMINI_API_KEY, GEMINI_API_KEY_2..10)

RAIZ = os.getcwd()
HERR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voces_gemini.py")
PEDIDO = "/tmp/voces_pedido.json"
SALIDA = "/tmp/voces_cola"
GASTO = GC.GASTO
REPO = os.environ.get("GITHUB_REPOSITORY", "Deisputnik/neogestlab-redes")
CUOTA_DIA = GC.CUOTA_DIA   # por clave: 10 peticiones/día por modelo x 2 modelos (plan gratuito)
K_REPLICAS = int(os.environ.get("VOCES_REPLICAS_TANDA") or 8)       # réplicas por personaje y petición (≈ 12 frases como mucho)
MAX_TANDAS = int(os.environ.get("VOCES_MAX_TANDAS") or 12)          # tandas generar+cortar por pasada (29/11/2026: antes 4; ahora el límite real son PETICIONES_PASADA, la cuota diaria y TIEMPO_VOCES_S)
PETICIONES_PASADA = int(os.environ.get("VOCES_PETICIONES_PASADA") or 14)   # tope por pasada: deja cuota para las siguientes del día
TIEMPO_VOCES_S = float(os.environ.get("TIEMPO_VOCES_MIN") or 19) * 60       # no se empieza una tanda nueva pasado este tiempo
PASADAS_VENCIDA = int(os.environ.get("VOCES_PASADAS_VENCIDA") or 6)
VENCIDA_H = float(os.environ.get("VOCES_VENCIDA_H") or 6)
NEO_ELEVEN = os.environ.get("NEO_VOZ", "elevenlabs") == "elevenlabs"
T0 = None
ELEVEN_PUEDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "render", "eleven_gasto.mjs")


def ahora():
    return datetime.datetime.now(datetime.timezone.utc)


def dia_cuota():
    """La cuota diaria de Gemini se reinicia a medianoche de Pacífico (09:00 de Madrid)."""
    return GC.dia_cuota(ahora())


def reinicio_cuota():
    """Próxima medianoche de Pacífico (= 09:00 Madrid = 08:00 UTC en invierno, 07:00 UTC en verano), en UTC."""
    return GC.reinicio_cuota(ahora())


def gasto_hoy():
    """Contador de hoy en el formato antiguo (fecha, peticiones = suma de todas las claves, agotado = ninguna clave puede dar más)."""
    presentes = GC.leer_claves()
    return GC.compat(GC.cargar(GASTO, presentes, ahora()), presentes)


def espera(n, motivo, pasadas=None):
    """Marca el episodio en espera (sin gastar intento de render). Solo reescribe post.json si cambia el motivo (o el contador de pasadas
    llega a un hito: 1, 3 y cada 6) para no hacer commits en bucle. _espera_voz_primera = primera vez que esperó (no se pisa)."""
    pj = f"cola/{n}/post.json"
    try:
        post = json.load(open(pj, encoding="utf-8"))
        hito = pasadas is not None and pasadas != post.get("_espera_voz_pasadas") and (pasadas in (1, 3) or pasadas % 6 == 0)
        if post.get("_espera_voz") == motivo and not hito:
            return
        if post.get("_espera_voz") != motivo:
            post["_espera_voz_desde"] = ahora().isoformat(timespec="seconds")
        post["_espera_voz"] = motivo
        post.setdefault("_espera_voz_primera", ahora().isoformat(timespec="seconds"))
        if pasadas is not None:
            post["_espera_voz_pasadas"] = pasadas
        json.dump(post, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=2); open(pj, "a").write("\n")
    except Exception as e:
        print(f"voces_para_cola: no se pudo marcar la espera de {n}: {e}")
    print(f"voces_para_cola: ESPERA {n}: {motivo}", flush=True)


def pendientes():
    """Episodios sin vídeo y sin voces, por hora de salida (los que salen antes, primero), hasta MAX_PIEZAS."""
    solo = os.environ.get("PIEZA", "").strip()
    maximo = int(os.environ.get("MAX_PIEZAS") or 4)
    res = []
    for n in os.listdir("cola"):
        if solo and n != solo:
            continue
        d = f"cola/{n}"
        if not (os.path.exists(f"{d}/eps.json") and os.path.exists(f"{d}/post.json")) or os.path.isdir(f"{d}/voces"):
            continue
        try:
            post = json.load(open(f"{d}/post.json", encoding="utf-8"))
        except Exception:
            continue
        if (post.get("video_externo") or post.get("_video_externo_usado")) or (not solo and (post.get("_intentos_render") or 0) >= 3):
            continue
        res.append((1 if vencida(post) else 0, str(post.get("cuando") or "9"), n))
    return [n for _, _, n in sorted(res)][:maximo]


def _fecha(s):
    try:
        t = datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)
    except Exception:
        return None


def vencida(post):
    """Hora de salida ya pasada y varias pasadas / horas esperando voz: va detrás de los frescos (no bloquea la cabeza de la línea)."""
    cuando, primera = _fecha(post.get("cuando")), _fecha(post.get("_espera_voz_primera"))
    if not cuando or cuando > ahora() or not post.get("_espera_voz"):
        return False
    return int(post.get("_espera_voz_pasadas") or 0) >= PASADAS_VENCIDA or bool(primera and (ahora() - primera).total_seconds() > VENCIDA_H * 3600)


def hash_guion(n):
    return hashlib.sha1(open(f"cola/{n}/eps.json", "rb").read()).hexdigest()[:16]


def gh(*args):
    return subprocess.run(["gh", *args, "-R", REPO], text=True, capture_output=True)


def cache_bajar(n):
    """Voces ya generadas de este episodio y este guion (release «voces»). True si se restauraron."""
    nombre = f"voces_{n}_{hash_guion(n)}.tgz"; tmp = f"/tmp/vc_{n}"
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    try:
        if gh("release", "download", "voces", "-p", nombre, "-D", tmp).returncode or not os.path.exists(f"{tmp}/{nombre}"):
            return False
        dst = f"cola/{n}/voces"; os.makedirs(dst, exist_ok=True)
        with tarfile.open(f"{tmp}/{nombre}") as t:
            t.extractall(dst, filter="data") if sys.version_info >= (3, 12) else t.extractall(dst)
        return os.path.exists(f"{dst}/{n[:3]}_voces.json")
    except Exception as e:
        print(f"voces_para_cola: caché de {n} ilegible ({e})"); shutil.rmtree(f"cola/{n}/voces", ignore_errors=True); return False


def cache_subir(n):
    nombre = f"voces_{n}_{hash_guion(n)}.tgz"; ruta = f"/tmp/{nombre}"
    try:
        with tarfile.open(ruta, "w:gz") as t:
            for f in os.listdir(f"cola/{n}/voces"):
                t.add(f"cola/{n}/voces/{f}", arcname=f)
        if gh("release", "view", "voces").returncode:
            gh("release", "create", "voces", "-t", "voces", "-n", "Voces Gemini por episodio y guion (caché; el orquestador las borra al publicar)")
        gh("release", "upload", "voces", ruta, "--clobber")
    except Exception as e:
        print(f"voces_para_cola: no se pudo guardar la caché de {n}: {e}")


def correr(*args):
    p = subprocess.run([sys.executable, HERR, *args], text=True, capture_output=True)
    print(p.stdout[-6000:], p.stderr[-800:], flush=True)
    return p.returncode


def neo_disponible():
    """False si Neo no puede renderizar ahora (sin clave, tope mensual o saldo): no se gasta cuota Gemini en voces que esperarían."""
    if not os.environ.get("ELEVENLABS_API_KEY"):
        return False
    try:
        r = subprocess.run(["node", os.path.join(os.path.dirname(HERR), "..", "render", "eleven_gasto.mjs"), "puede", "episodios", "300"], text=True, capture_output=True, timeout=60)
        return r.returncode == 0
    except Exception:
        return True   # sin node o sin red no se bloquea: manda el orquestador


# ------------------------------------------------------------------------------------------------ reparto de ElevenLabs (04/12/2026)
def eleven_puede(minimo):
    """¿Quedan al menos `minimo` caracteres en el saldo real del ciclo (tipo «episodios», sin reserva)? Mismo comando que neo_disponible()."""
    if not os.environ.get("ELEVENLABS_API_KEY"):
        return False
    try:
        r = subprocess.run(["node", ELEVEN_PUEDE, "puede", "episodios", str(int(minimo))], text=True, capture_output=True, timeout=60)
        print(f"voces_para_cola: ElevenLabs puede({int(minimo)}): {r.stdout.strip()[:300]}", flush=True)
        return r.returncode == 0
    except Exception:
        return False


def fijar_reparto(n, reparto, motivo):
    """Guarda en post.json el reparto del capítulo (no cambia en los reintentos) y lo deja en el log."""
    pj = f"cola/{n}/post.json"
    try:
        post = json.load(open(pj, encoding="utf-8"))
        if post.get("_reparto_voz") == reparto and post.get("_reparto_voz_motivo") == motivo:
            return
        post["_reparto_voz"] = reparto; post["_reparto_voz_motivo"] = motivo[:200]
        if reparto == "eleven":   # ya no espera a Gemini: se limpia la marca de espera de Gemini (la de Neo/ElevenLabs la maneja preparar_listos.py)
            if str(post.get("_espera_voz") or "").startswith("gemini"):
                for c in ("_espera_voz", "_espera_voz_desde", "_espera_voz_pasadas", "_espera_voz_primera"):
                    post.pop(c, None)
        json.dump(post, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=2); open(pj, "a").write("\n")
    except Exception as e:
        print(f"voces_para_cola: no se pudo fijar el reparto de {n}: {e}")
    print(f"voces_para_cola: REPARTO {n}: {reparto} · {motivo}", flush=True)


def repartir(ids):
    """Decide Gemini o ElevenLabs para cada capítulo pendiente (herramientas/reparto_eleven.py). Devuelve los ids que SIGUEN en Gemini.
    Los de ElevenLabs no gastan cuota de Gemini: su voz la genera preparar_listos.py (caché por hash, freno de saldo, todo o nada)."""
    import reparto_eleven as RE
    c = RE.config(); activa = RE.activo(c)
    print(f"voces_para_cola: reparto de ElevenLabs {'ACTIVO' if activa else 'apagado'} (hasta {c.get('hasta')})", flush=True)
    comprometido = 0   # caracteres ya prometidos a capítulos decididos en esta pasada (aún no pagados)
    gemini = []
    for n in ids:
        try:
            post = json.load(open(f"cola/{n}/post.json", encoding="utf-8"))
            ep = cargar_ep(n)
        except Exception:
            gemini.append(n); continue
        fijado = post.get("_reparto_voz")
        voces_listas = os.path.isdir(f"cola/{n}/voces") or cache_bajar(n)
        parcial = 0
        if not voces_listas and fijado != "eleven" and activa:
            parcial = len(parcial_bajar(n)["replicas"])
        def puede(coste):
            return eleven_puede(comprometido + coste)
        rep, motivo, fijar = RE.decidir(post, ep, activa, voces_gemini=voces_listas, replicas_gemini=parcial, puede=puede, c=c)
        if rep == "eleven":
            if fijar:
                comprometido += RE.coste_capitulo(ep, c)
                fijar_reparto(n, "eleven", motivo)
            continue
        if fijar:
            fijar_reparto(n, "gemini", motivo)
        elif fijado == "eleven":   # estaba fijado y ya no vale (interruptor apagado): se vuelve a Gemini
            fijar_reparto(n, "gemini", motivo)
        gemini.append(n)
    return gemini


# ------------------------------------------------------------------------------------------------ persistencia parcial
def leer_eps_crudo(n):
    eps = json.load(open(f"cola/{n}/eps.json", encoding="utf-8"))
    return eps[0] if isinstance(eps, list) else eps


def cargar_ep(n):
    eps = json.load(open(f"cola/{n}/eps.json", encoding="utf-8"))
    ep = dict(eps[0] if isinstance(eps, list) else eps)
    ep["slug"] = n   # el orquestador busca <NNN>_ = n[:3]; voces_gemini.py nombra por slug[:3]
    return INV.efectivo(ep, INV.con_audio(n))   # invitado sin voz: su frase la dice otro (y se le pide a ese)


def necesarias(ep):
    """Índices de escena que llevan voz Gemini (Neo va con ElevenLabs)."""
    return [i for i, e in enumerate(ep["escenas"]) if e.get("h") and e.get("v") and e["h"] not in INV.INVITADOS and (e["h"] != "neo" or not NEO_ELEVEN)]


def sello(e, voces):
    """Huella de lo que define el audio de una réplica: quién, texto (y texto TTS), emoción, recortes y voz. Si cambia, se regenera."""
    return hashlib.sha1(json.dumps([e.get("h"), e.get("v"), e.get("voz_tts"), e.get("emo"), e.get("quitar"), voces.get(e.get("h"))],
                                   ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def parcial_vacio():
    return {"replicas": {}, "intentos": {}, "meta": {"pasadas": 0}}


def parcial_bajar(n):
    """Réplicas ya aprobadas de este episodio (release «voces», voces_<id>_parcial.tgz) -> /tmp/vp/<id>/. Devuelve el dict parcial.json."""
    d = f"/tmp/vp/{n}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    nombre = f"voces_{n}_parcial.tgz"; tmp = f"/tmp/vpd_{n}"
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    try:
        if gh("release", "download", "voces", "-p", nombre, "-D", tmp).returncode or not os.path.exists(f"{tmp}/{nombre}"):
            return parcial_vacio()
        with tarfile.open(f"{tmp}/{nombre}") as t:
            t.extractall(d, filter="data") if sys.version_info >= (3, 12) else t.extractall(d)
        return {**parcial_vacio(), **json.load(open(f"{d}/parcial.json", encoding="utf-8"))}
    except Exception as e:
        print(f"voces_para_cola: parcial de {n} ilegible ({e}); se empieza de cero")
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d); return parcial_vacio()


def parcial_subir(n, data):
    d = f"/tmp/vp/{n}"; nombre = f"voces_{n}_parcial.tgz"; ruta = f"/tmp/{nombre}"
    try:
        json.dump(data, open(f"{d}/parcial.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        with tarfile.open(ruta, "w:gz") as t:
            for f in os.listdir(d):
                t.add(f"{d}/{f}", arcname=f)
        if gh("release", "view", "voces").returncode:
            gh("release", "create", "voces", "-t", "voces", "-n", "Voces Gemini por episodio y guion (caché; el orquestador las borra al publicar)")
        r = gh("release", "upload", "voces", ruta, "--clobber")
        if r.returncode:
            print(f"voces_para_cola: no se pudo subir el parcial de {n}: {r.stderr[-200:]}")
    except Exception as e:
        print(f"voces_para_cola: no se pudo guardar el parcial de {n}: {e}")


def parcial_borrar(n):
    gh("release", "delete-asset", "voces", f"voces_{n}_parcial.tgz", "-y")
    shutil.rmtree(f"/tmp/vp/{n}", ignore_errors=True)


def faltan_de(n, ep, data, voces):
    """Réplicas (índices de escena) sin audio aprobado vigente (mismo sello)."""
    return [i for i in necesarias(ep) if (data["replicas"].get(f"{n[:3]}_{i}") or {}).get("sello") != sello(ep["escenas"][i], voces)]


def completar(n, ep, data):
    """Todas las réplicas aprobadas: cola/<id>/voces/ + caché completa; el parcial sobra."""
    p = n[:3]; dst = f"cola/{n}/voces"; os.makedirs(dst, exist_ok=True); man = {}
    for k, v in data["replicas"].items():
        shutil.copy(f"/tmp/vp/{n}/{v['archivo']}", dst)
        man[k] = {x: y for x, y in v.items() if x not in ("sello", "intentos")}
    json.dump(man, open(f"{dst}/{p}_voces.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    cache_subir(n)
    parcial_borrar(n)
    try:   # ya no espera voz de Gemini: se limpia la marca (si no, episodios_pendientes.py lo retrasaría hasta 55 min); la espera de Neo se respeta
        pj = f"cola/{n}/post.json"; post = json.load(open(pj, encoding="utf-8"))
        if str(post.get("_espera_voz") or "").startswith("gemini"):
            for c in ("_espera_voz", "_espera_voz_desde", "_espera_voz_pasadas", "_espera_voz_primera"):
                post.pop(c, None)
            json.dump(post, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=2); open(pj, "a").write("\n")
    except Exception as e:
        print(f"voces_para_cola: no se pudo limpiar la espera de {n}: {e}")
    print(f"voces_para_cola: {n}: voces Gemini COMPLETAS en {dst} ({len(man)} réplicas; guardadas en la caché de voces)", flush=True)


def construir_pedido(ids, eps, faltan, base, data, max_quienes=99):
    """Una tanda: por personaje, hasta K_REPLICAS réplicas pendientes (episodios en orden de prioridad). El resto de réplicas se quedan sin «v»
    (ni se piden ni se cortan; el índice de escena se conserva). Con poca cuota, solo los max_quienes personajes de los episodios más
    prioritarios (cada personaje = una petición). Devuelve (pedido, {quien: [réplicas]}, [personajes en reintento estricto])."""
    cuenta = {}; episodios = []; elegidas = {}; estrictos = set()
    for n in ids:
        ep = json.loads(json.dumps(eps[n])); incl = set()
        for i in faltan[n]:
            q = ep["escenas"][i]["h"]
            if q not in cuenta and len(cuenta) >= max_quienes:
                continue
            if cuenta.get(q, 0) < K_REPLICAS:
                cuenta[q] = cuenta.get(q, 0) + 1; incl.add(i); elegidas.setdefault(q, []).append(f"{n[:3]}_{i}")
                if (data[n]["intentos"].get(f"{n[:3]}_{i}") or 0) >= 1:
                    estrictos.add(q)
        for i, e in enumerate(ep["escenas"]):
            if i not in incl:
                e.pop("v", None)
        if incl:
            episodios.append(ep)
    return {"modelos": base.get("modelos"), "episodios": episodios, "estricto": sorted(estrictos)}, elegidas, estrictos


def tanda(k, pedido, elegidas, ids, eps, data, voces):
    """generar -> cortar de un pedido parcial. Guarda las réplicas que pasan el control; cuenta intentos de las que no.
    Devuelve (peticiones gastadas, 429?, réplicas aprobadas)."""
    out = f"{SALIDA}/t{k}"; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    json.dump(pedido, open(PEDIDO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    correr("generar", PEDIDO, out)
    try:
        plan_json = json.load(open(f"{out}/plan.json", encoding="utf-8"))
    except Exception:
        plan_json = {}
    plan = plan_json.get("personajes") or {}
    hubo_429 = any(isinstance(v, dict) and v.get("http") == 429 for v in plan.values())
    # peticiones realmente gastadas, por clave (plan.json -> claves.usadas: solo números de hueco); sin plan se asume una por personaje pedido
    usadas = (plan_json.get("claves") or {}).get("usadas")
    gastadas = sum(usadas.values()) if isinstance(usadas, dict) else len(elegidas)
    aprobadas = 0
    if glob.glob(f"{out}/lote_*.wav"):
        correr("cortar", PEDIDO, out)
        try:
            inf = json.load(open(f"{out}/informe.json", encoding="utf-8"))
        except Exception:
            inf = {}
        malas = {x["replica"]: x for x in inf.get("repetir") or []}
        for n in ids:
            p = n[:3]
            try:
                man = json.load(open(f"{out}/{p}_voces.json", encoding="utf-8"))
            except Exception:
                man = {}
            for r in [r for rs in elegidas.values() for r in rs if r.startswith(p + "_")]:
                if r in man and r not in malas and os.path.exists(f"{out}/{man[r]['archivo']}"):
                    shutil.copy(f"{out}/{man[r]['archivo']}", f"/tmp/vp/{n}/")
                    data[n]["replicas"][r] = {**man[r], "sello": sello(eps[n]["escenas"][int(r.split("_")[1])], voces)}
                    aprobadas += 1
                else:
                    data[n]["intentos"][r] = (data[n]["intentos"].get(r) or 0) + 1
                    m = malas.get(r) or {}
                    print(f"voces_para_cola: {r} ({m.get('quien', '?')}) NO pasa el control (intento {data[n]['intentos'][r]}): "
                          f"no se oye {m.get('no_se_oye')} · sobra {m.get('sobra')}", flush=True)
            parcial_subir(n, data[n])   # lo bueno se guarda YA, aunque el job muera después
    else:
        for n in ids:
            for r in [r for rs in elegidas.values() for r in rs if r.startswith(n[:3] + "_")]:
                data[n]["intentos"][r] = (data[n]["intentos"].get(r) or 0) + 1
    return gastadas, hubo_429, aprobadas


def main():
    global T0
    T0 = time.time()
    ids = pendientes()
    if not ids:
        print("voces_para_cola: ningún episodio pendiente sin voces."); return
    # voz de los invitados (nunca con la clave 1; si falla, el capítulo sigue igual)
    INV.preparar_voces(ids, leer_eps_crudo, hash_guion, gh)
    TEL.preparar_voces(ids, leer_eps_crudo, hash_guion, gh)
    # 0) reparto de ElevenLabs (04/12/2026): los capítulos que van con ElevenLabs salen de aquí; también restaura la caché completa de los de Gemini
    ids = repartir(ids)
    # 1) lo ya generado para este guion (caché completa) no vuelve a gastar cuota
    ids = [n for n in ids if not os.path.isdir(f"cola/{n}/voces") and not cache_bajar(n)]
    if not ids:
        print("voces_para_cola: todas las voces salieron de la caché (0 peticiones a Gemini)."); return
    if not neo_disponible():
        print("voces_para_cola: Neo no tiene ElevenLabs disponible ahora; no se gasta cuota Gemini todavía."); return
    presentes = GC.leer_claves()
    if not presentes:
        for n in ids:
            espera(n, "gemini sin cuota: falta GEMINI_API_KEY")
        return
    GC.sincronizar(GASTO, presentes, ahora())   # anota las claves presentes: una clave recién añadida deja de constar como «nueva»
    print(f"voces_para_cola: {len(presentes)} clave(s) de Gemini presente(s) (huecos {[h for h, _ in presentes]})", flush=True)
    base = json.load(open("equipo/voces_gemini/pedido.json", encoding="utf-8"))
    try:
        voces = json.load(open("equipo/voz_gemini.json", encoding="utf-8")).get("voces") or {}
    except Exception:
        voces = {}
    voces = {**voces, **(base.get("voces") or {})}
    shutil.rmtree("/tmp/vp", ignore_errors=True); os.makedirs("/tmp/vp"); shutil.rmtree(SALIDA, ignore_errors=True); os.makedirs(SALIDA)
    eps = {n: cargar_ep(n) for n in ids}
    data = {n: parcial_bajar(n) for n in ids}
    pend0 = {n: len(necesarias(eps[n])) for n in ids}
    hechos = set(); gastado_pasada = 0; hubo_429 = False; sin_cuota = False; todas_malas = False
    for k in range(1, MAX_TANDAS + 1):
        for n in ids:   # episodios que ya tienen TODAS sus réplicas aprobadas
            if n not in hechos and not faltan_de(n, eps[n], data[n], voces):
                completar(n, eps[n], data[n]); hechos.add(n)
        vivos = [n for n in ids if n not in hechos]
        faltan = {n: faltan_de(n, eps[n], data[n], voces) for n in vivos}
        if not vivos:
            break
        estado = GC.cargar(GASTO, presentes, ahora())   # lo escribe voces_gemini.py generar al terminar cada tanda
        libres = min(GC.peticiones_libres(estado, presentes), PETICIONES_PASADA * len(presentes) - gastado_pasada)
        pedido, elegidas, _ = construir_pedido(vivos, eps, faltan, base, data, max(libres, 0))
        coste = len(elegidas)
        sin_cuota = not GC.hay_cuota(estado, presentes)
        todas_malas = GC.todas_invalidas(estado, presentes)
        g = GC.compat(estado, presentes)
        if sin_cuota or not coste or time.time() - T0 > TIEMPO_VOCES_S:
            print(f"voces_para_cola: no se lanza la tanda {k} (peticiones hoy {g['peticiones']} con {len(presentes)} clave(s), disponibles {GC.disponibles(estado, presentes)}, "
                  f"esta pasada {gastado_pasada}/{PETICIONES_PASADA * len(presentes)}, coste {coste}, agotado={g.get('agotado')}, {int(time.time() - T0)} s)", flush=True)
            break
        print(f"voces_para_cola: tanda {k}: {sum(len(v) for v in elegidas.values())} réplicas · {coste} peticiones "
              f"({', '.join(f'{q} {len(v)}' for q, v in elegidas.items())}) · estricto {pedido['estricto']}", flush=True)
        gastadas, hubo_429, aprobadas = tanda(k, pedido, elegidas, vivos, eps, data, voces)
        gastado_pasada += gastadas
        print(f"voces_para_cola: tanda {k}: {aprobadas} réplicas aprobadas, gastadas {gastadas} (pasada {gastado_pasada})", flush=True)
    estado = GC.cargar(GASTO, presentes, ahora())   # estado tras la última tanda (generar lo dejó escrito)
    sin_cuota = not GC.hay_cuota(estado, presentes); todas_malas = GC.todas_invalidas(estado, presentes)
    for n in ids:   # recuento final
        if n not in hechos and not faltan_de(n, eps[n], data[n], voces):
            completar(n, eps[n], data[n]); hechos.add(n)
    for n in ids:
        if n in hechos:
            continue
        f = faltan_de(n, eps[n], data[n], voces); total = pend0[n]
        data[n]["meta"]["pasadas"] = int(data[n]["meta"].get("pasadas") or 0) + 1
        parcial_subir(n, data[n])
        if todas_malas:
            motivo = f"gemini sin clave válida (todas las claves presentes rechazadas hoy; añade o cambia una en los secretos): faltan {len(f)} de {total} réplicas del reparto ({total - len(f)} ya guardadas)"
        elif sin_cuota:
            motivo = f"gemini sin cuota hoy (429/agotado; se reinicia a las 09:00 de Madrid): faltan {len(f)} de {total} réplicas del reparto ({total - len(f)} ya guardadas)"
        else:
            motivo = f"gemini: faltan {len(f)} de {total} réplicas del reparto ({total - len(f)} ya aprobadas y guardadas; se completa en las próximas pasadas)"
        espera(n, motivo, data[n]["meta"]["pasadas"])


if __name__ == "__main__":
    try:
        main()
    except Exception as e:   # nunca tumba el render
        print(f"voces_para_cola: error {type(e).__name__}: {e}; los episodios sin voces esperan (sin edge-tts).")
    sys.exit(0)
