#!/usr/bin/env python3
"""Guionista de El Jambo que sabe con una tarea programada de Claude (orden del dueño, 19/12/2026).

Sustituye al guionista de Gemini hasta que el dueño ponga la API (orden 30/12/2026; no hay apagado por fecha). Misma regla de oro: los guiones los
valida el MISMO código que ya usa el flujo (`guionista_gemini._validar`: gancho, hilo, giro, humor, reparto, protagonista rotatorio,
continuidad, padre, cabra, guiño de país, longitud). Lo único nuevo es el prompt: ~5.000 tokens en vez de ~57.000.

Uso (lo ejecuta la tarea programada de Claude; Claude es quien escribe los guiones):
    python3 herramientas/guionista_claude.py preparar [n]   → imprime el encargo breve (o «NO HACE FALTA»)
    python3 herramientas/guionista_claude.py comprobar f.json → solo valida (no guarda)
    python3 herramientas/guionista_claude.py guardar f.json → valida el array de guiones de f.json y guarda los buenos en
                                                              equipo/guiones_gemini/pendientes/; imprime los motivos de los rechazados
"""
import datetime
import glob
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guionista_gemini as G
import sketch_v11 as SK
import coherencia as CO
import cadencia as CAD
import protagonista as PR
import guino_pais as GP
import trama_nene as TN
import invitados as INV
import bucle45 as BU

RAIZ = G.RAIZ
DIR = os.path.join(RAIZ, "equipo", "guionista_claude")
MAX_VOZ_NUEVOS = 78   # 27/12/2026 (orden del dueño): menos de 45 s (≈ 0,53 s por palabra medidos)
N_POR_PASADA = 2   # por pasada como mucho; el crítico descarta los flojos
RESERVA_NUEVOS = 3   # 22/12/2026 tarde (orden del dueño): sale 1 capítulo nuevo al día; se escribe solo hasta tener 3 en reserva
FUENTE = "claude"


def _en_espera():
    ahora = datetime.datetime.now().timestamp()
    return [f for f in os.listdir(G.PENDIENTES)
            if f.endswith(".json") and (ahora - G._generado_ts(os.path.join(G.PENDIENTES, f))) / 3600 < 36]


def _parte2_pendiente():
    try:
        with open(os.path.join(RAIZ, "equipo", "parte2.json"), encoding="utf-8") as f:
            return next((s for s in json.load(f).get("pendientes", []) if os.path.exists(os.path.join(RAIZ, "publicados", s, "post.json"))), None)
    except Exception:
        return None


def _marcar_parte2(slug):
    ruta = os.path.join(RAIZ, "equipo", "parte2.json")
    try:
        with open(ruta, encoding="utf-8") as f:
            estado = json.load(f)
    except Exception:
        return
    if slug in estado.get("pendientes", []):
        estado["pendientes"].remove(slug)
        estado.setdefault("hechas", []).append(slug)
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(estado, f, ensure_ascii=False, indent=2)


def _leer(nombre):
    return open(os.path.join(DIR, nombre), encoding="utf-8").read().strip()


def _casos_titulos():
    out = []
    for cid, txt in G._casos_reales():
        primera = txt.splitlines()[0].replace("###", "").strip()
        out.append(primera)
    return out


def _formula():
    """Lo aprendido de las métricas (equipo/formula/jambo.md, lo escribe herramientas/entrenador.py cada día); si aún no existe, las lecciones claras de retención."""
    try:
        return open(os.path.join(RAIZ, "equipo", "formula", "jambo.md"), encoding="utf-8").read().split("\n\n", 1)[1].strip()
    except (OSError, IndexError):
        return _datos_retencion()


def _datos_retencion():
    """Lo que dicen los datos propios (equipo/retencion_semana.md, lo escribe retencion.py): solo lecciones con diferencia clara + mejores/peores ganchos."""
    try:
        txt = open(os.path.join(RAIZ, "equipo", "retencion_semana.md"), encoding="utf-8").read()
    except OSError:
        return "(sin datos de retención todavía)"
    out = []
    for ln in txt.splitlines():
        if ln.startswith("- ") and "diferencia clara" in ln and "→" in ln:
            out.append(ln.split("(+")[0].split("(-")[0].strip() + "→ " + ln.rsplit("→", 1)[1].strip())
        elif ln.startswith(("Mejores:", "Peores:")):
            out.append(ln.strip())
    try:   # 27/12/2026: qué trae gente nueva (herramientas/motor_crecimiento.py)
        with open(os.path.join(RAIZ, "equipo", "motor_crecimiento.md"), encoding="utf-8") as f:
            out = out[:10] + [ln.strip() for ln in f if ln.startswith(("REPETIR", "NO REPETIR", "Cada guion"))]
    except OSError:
        pass
    return "\n".join(out) or "(sin lecciones claras todavía)"


OFICIOS_PINTAS = [
    "peluquero a domicilio sin tijeras", "gestor de trasteros ajenos", "intérprete jurado de gritos de vecinos",
    "tasador de recuerdos", "guía turístico del propio portal", "vendedor de sombra por horas",
    "agente de colocación de calcetines desparejados", "notario de apuestas de bar", "adiestrador de plantas",
    "alquilador de silencio", "chófer de carrito de la compra", "perito de goteras con certificado propio",
    "representante de artistas de azotea", "cobrador de aplausos", "asesor de cambios de hora",
    "taxista de ascensor", "tatuador de pegatinas", "empeñista de promesas",
]
MODOS_PINTAS = ["negocio", "apuro"]
GAGS_CONCHA = ["su frío tiene consecuencias (cambia algo en el episodio)", "el plazo imposible («la semana que viene del año que viene»)", "Ramón reacciona (se ve su respuesta, sin hablar)"]
GAGS_FELIPE = ["sentencia («Lo vi en Tok Tok») y la realidad le desmiente", "«sí a todo» con una trampa que le compromete", "algo de la basura que sirve al desenlace",
               "su novia manda: le regaña delante de la gente (sale ella, «h»: «novia», o le llama por teléfono) y él obedece («Te pido disculpas»)", "desastre con la tecnología (algo se rompe al tocarlo)"]


# 25/12/2026 (queja del dueño: «la personalidad nueva de Felipe no se ha aplicado»): el gag asignado por código y los rasgos solo vivían en
# bloque_pintas, que el formato SKETCH v11 no usa, y nada lo comprobaba. Ahora van en la sección 4c del encargo y los exige validar_felipe.
RASGOS_FELIPE = (   # mismo orden que GAGS_FELIPE; se buscan en lo que se dice en el sketch (sin tildes ni mayúsculas)
    r"tok ?tok",
    r"\b(si|vale|claro|hecho|venga)\b|decir que no",
    r"basura|contenedor|reciclaje",
    r"tengo hambre|comprar ahora|mi novia|te pido disculpas",
    r"\brot[oa]s?\b|romp|fundi|chispa|petad|revent|explot|apagad|bloquead|colgad|quemad|averia|estropea|cargado",
)


def gag_felipe(cap):
    """Índice del gag principal de Felipe en ese capítulo. (cap // 5 + cap) para que rote también en los capítulos en los que protagoniza
    (la rotación de protagonistas cae cada 5 y con cap % 5 le tocaría siempre el mismo)."""
    return (cap // 5 + cap) % len(GAGS_FELIPE)


def bloque_felipe(cap0, n):
    lin = [f"- Cap. {c}: gag principal de Felipe = {GAGS_FELIPE[gag_felipe(c)]}{' · puede llevar además UN chiste suave de gases, de apoyo' if c % 3 == 0 else ''}"
           for c in range(cap0, cap0 + n)]
    return """## 4c. FELIPE (solo si sale en la historia; sin gag obligatorio)
Se le tiene que reconocer por su carácter y por cómo va con su novia (memoria de la serie). Lo de abajo es una sugerencia: úsalo solo si la historia lo pide. Una sola coletilla como mucho.
""" + "\n".join(lin) + "\n"


ESPECTADOR = re.compile(r"\b(tu|tus|te|ti|contigo|oye|mira|tienes|eres|imagina|recuerdas|acuerdas|levanta)\b")


def bloque_gancho():
    return """## 4d. TÉCNICA ROSENDO (orden del dueño 27/12/2026; el gancho lo comprueba el código)
SEGUNDO 1: sin saludos ni coletillas delante. La primera frase va DIRECTA AL ESPECTADOR, de tú, ya en sus primeras palabras («¿Te acuerdas…?», «Oye, tú:…», «¿Tú también…?»), y a la vez dice qué pasa raro. No repitas el arranque ni las dos primeras palabras del sketch anterior (rota: pregunta incómoda, pillada, reto, orden, aviso).
UN SOLO HILO: la situación del gancho es la que sube, gira y se remata. Si quitando el gancho se entiende igual, el gancho no vale.
CADENA: cada réplica es consecuencia de la anterior (se unen con «y por eso» o «pero», nunca con «y además»). Nadie sabe ni trae nada que no se haya presentado. Quien no vio capítulos anteriores lo entiende entero; en una «parte 2», el gancho recuerda en una frase de qué iba.
ENGANCHE (lo puntúa Calidad): el gancho abre una pregunta que solo se contesta en el remate; un golpe o sorpresa cada 2-3 réplicas; sobra toda frase que se pueda quitar.
PRUEBA: resume el sketch en tres frases (empieza, se complica, acaba). Si no salen seguidas, reescribe.
"""


def validar_gancho(ep):
    """Solo para guiones NUEVOS: el primer segundo habla al espectador."""
    esc = ep.get("escenas") or []
    t = G._norm(str((esc[0] if esc and isinstance(esc[0], dict) else {}).get("t") or ""))
    if re.match(r"\W*que pasa,? loco", t):
        return ["el gancho no empieza saludando («¡Qué pasa, loco!»): el segundo 1 va al espectador; el saludo, más adelante (sección 4d)"]
    return [] if ESPECTADOR.search(t) else ["el gancho (escena 1) tiene que hablarle directamente al espectador, de tú (sección 4d)"]


def validar_felipe(ep):
    """Motivos si Felipe sale sin su personalidad. Solo al escribir guiones NUEVOS (guardar y guionista de la API): no toca lo ya en cola."""
    esc = [e for e in ep.get("escenas") or [] if isinstance(e, dict)]
    suyas = [G._norm(str(e.get("t") or "")) for e in esc if e.get("h") == "felipe"]
    if not suyas:
        return []
    todo, m = " ".join(G._norm(str(e.get("t") or "")) for e in esc), []
    if "copa abollada" in todo:
        m.append("la copa abollada de Felipe está eliminada")
    fel = " ".join(suyas)
    if re.search(r"tok ?tok", fel) and "te pido disculpas" in fel:
        m.append("Felipe: una sola coletilla por sketch («Lo vi en Tok Tok» o «Te pido disculpas»)")
    cap = ep.get("capitulo")
    if ep.get("protagonista") == "felipe" and isinstance(cap, int):
        i = gag_felipe(cap)
        if not re.search(RASGOS_FELIPE[i], todo):
            m.append(f"Felipe protagoniza y no se ve su gag asignado: {GAGS_FELIPE[i]}")
    elif not any(re.search(r, fel) for r in RASGOS_FELIPE):
        if any(isinstance(x, dict) and x.get("h") == "novia" for x in ep.get("escenas") or []):
            return m
        m.append("Felipe sale sin ningún rasgo suyo (sección 4c): dale una réplica en la que no sepa decir que no, rompa un aparato, saque algo de la basura, cite a su novia o suelte su coletilla")
    return m


HILOS_SERIE = ("el café del Nene y Concha", "el secreto de Sindy", "el Nene y Rosa con su padre en medio")


def bloque_pintas(cap0, n):
    """Oficio y modo del Pintas por capítulo (reparto rotatorio, lo decide el código para dar variedad)."""
    lin = []
    for i in range(n):
        c = cap0 + i
        extra = " · MOMENTO DE DEBILIDAD del padre: se queda solo 1 segundo y se le nota el miedo, sin explicarlo" if c % 30 == 0 else ""
        lin.append(f"- Cap. {c}: oficio «{OFICIOS_PINTAS[c % len(OFICIOS_PINTAS)]}», modo {MODOS_PINTAS[(c // 2) % 2]}{extra} · Felipe: gag principal = {GAGS_FELIPE[c % len(GAGS_FELIPE)]}{'; gases de apoyo' if c % 3 == 0 else ''} · Concha: gag principal = {GAGS_CONCHA[c % len(GAGS_CONCHA)]}{'; ESTE EPISODIO PAGA A TIEMPO y todos se sorprenden' if c % 10 == 0 else ''}{'; hilo del café: el Nene se lo devuelve y ella se emociona' if c % 7 == 0 else ''} · Neo: remate = moraleja crítica con dato real{'; FALLO HUMANO pequeño de Neo que todos notan y nadie le dice' if c % 10 == 5 else ''} · HILO QUE AVANZA este episodio: {HILOS_SERIE[c % len(HILOS_SERIE)]} (un paso concreto; termina con una pregunta pendiente){' · RELÁMPAGO: voz 80-92 palabras, réplicas de 3-6 palabras, ritmo seco, sin relleno (siguen todas las escenas obligatorias)' if c % 10 in (3, 8) else ''}")
    return "\n".join(lin)



def _rehechos_ya():
    """Slugs antiguos que ya se han reescrito como sketch (campo rehecho_de en pendientes, procesados, cola o publicados)."""
    hechos = set()
    for patron in (os.path.join(G.PENDIENTES, "*.json"), os.path.join(RAIZ, "equipo", "guiones_gemini", "procesados", "*.json"),
                   os.path.join(RAIZ, "cola", "*", "guion.json"), os.path.join(RAIZ, "publicados", "*", "guion.json")):
        for f in glob.glob(patron):
            try:
                d = json.load(open(f, encoding="utf-8"))
            except Exception:
                continue
            for g in (d if isinstance(d, list) else [d]):
                if isinstance(g, dict) and g.get("rehecho_de"):
                    hechos.add(str(g["rehecho_de"]))
    return hechos


def candidatos_rehacer(k=3):
    """19/12/2026 (orden del dueño: «rehacer los capítulos antiguos con las métricas antiguas, aprovechándolos al máximo»): episodios
    antiguos del Jambo (sin formato sketch) ordenados por peor resultado: primero los de 0 vistas (datos/sin_vistas.json), luego el menor
    «% que se queda» (datos/retencion.json), luego el resto."""
    pub = {}
    for d in glob.glob(os.path.join(RAIZ, "publicados", "*_jambo_*")):
        try:
            g = json.load(open(os.path.join(d, "guion.json"), encoding="utf-8"))
        except Exception:
            continue
        if isinstance(g, dict) and not g.get("juego") and g.get("escenas"):
            pub[os.path.basename(d)] = g
    ya = _rehechos_ya()
    orden = []
    try:
        orden += [p["slug"] for p in json.load(open(os.path.join(RAIZ, "datos", "sin_vistas.json"), encoding="utf-8"))["piezas"]]
    except Exception:
        pass
    ret = {}
    try:
        for p in json.load(open(os.path.join(RAIZ, "datos", "retencion.json"), encoding="utf-8"))["piezas"]:
            v = (p.get("m") or {}).get("se_queda_pct")
            if v is not None:
                ret[p["slug"]] = v
    except Exception:
        pass
    orden += sorted(ret, key=ret.get) + sorted(pub)
    vistos, out = set(), []
    for slug in orden:
        if slug in vistos or slug in ya or slug not in pub:
            continue
        vistos.add(slug)
        g = pub[slug]
        out.append({"slug": slug, "titulo": g.get("titulo_fijo"), "premisa": g.get("premisa_una_frase") or g.get("resumen"),
                    "chiste_base": g.get("chiste_base"), "giro": g.get("giro"), "moraleja": g.get("moraleja"),
                    "metrica": ("0 vistas en TikTok" if slug in orden[:len(orden) - len(ret) - len(pub)] else
                                (f"{ret[slug]} % se queda viendo" if slug in ret else "sin datos"))})
        if len(out) >= k:
            break
    return out


def brief_sketch():
    """Secciones 1-3 del encargo (cómo se construye la risa, juegos y tono): las comparten el guionista y el Laboratorio de Vídeo (19/12/2026)."""
    return """## 1. CÓMO SE CONSTRUYE LA RISA (manda sobre todo lo demás; sale de analizar los sketches en español más vistos y compartidos de las últimas semanas, de 300.000 a 26 millones de vistas, y de la teoría del chiste)
Un chiste funciona así: la preparación te hace entender la situación de una manera y el remate te obliga a entenderla de OTRA, que también encaja con todo lo dicho. La risa es ese clic. Si no hay clic, no hay chiste, por mucho absurdo que haya.
- PREMISA que se reconoce en 2 segundos (la compra cada vez más cara, el casero que sube el alquiler, el grupo de la familia).
- UN JUEGO: una sola regla absurda que sale de la noticia y se SUBE tres veces sin cambiar de regla. 2-3 personajes; Neo solo habla en la moraleja. Cada réplica contesta a la anterior.
- GIRO = REVELACIÓN o INVERSIÓN, antes del remate: algo que estaba delante todo el rato cambia el sentido de lo anterior (el que vendía el oro era el que lo había comprado barato; el que impone la norma acaba sufriéndola; el que se quejaba lo hace peor). Siémbralo antes sin que se note: sorprendente pero inevitable.
- REMATE (≤16 palabras, lo dice quien tenga la gracia): un golpe CONCRETO (cifra, objeto, consecuencia) que da una vuelta más o deja en evidencia a alguien. Nunca expliques el chiste. Después solo van la moraleja de Neo y el «¿Sabías que…?» del Nene (ver FINAL).
- PROHIBIDO como remate: preguntas absurdas («¿si alquilo mi sombra pago comunidad?»), juegos de palabras flojos, frases que resumen lo que ya se ha visto («Felipe paga por su puerta»).
- PRUEBA DEL REMATE: (a) si se entiende sin lo anterior, es un chiste suelto: malo; (b) si al oírlo recuerdas el gancho y lo ves de otra forma: bueno; (c) ¿se lo contarías a un amigo en el bar? Si no, cámbialo.
- PROCESO OBLIGATORIO: escribe 5 remates de tipos distintos (revelación, inversión, literal llevado al extremo, cifra que da la vuelta, frase del personaje) y quédate con el que más sorprenda; los otros 4 van en "remates_descartados".
- Humor NEGRO = sin piedad con la situación y con el poder (precios, caseros, trámites, hipocresía), nunca con víctimas ni colectivos. Lo dice todo con cara seria: cuanto más serio el personaje, más gracia.
- Réplicas cortas (≤13 palabras; el Nene ≤15) que se entiendan oídas una vez. De 9 a 10 escenas. Voz total 65-75 palabras, nunca más de 78 (orden del dueño 27/12/2026: el vídeo dura MENOS DE 45 s): si sobra una réplica, quítala.
- DECORADOS (orden del dueño 19/12/2026): 1 o 2 cambios de estancia A MITAD del sketch ("set" en la escena; nunca en las dos primeras ni en la moraleja/absurdo); el montaje mete ahí el plano de la casa por fuera.
- FAMILIA (orden del dueño 19/12/2026): en el fondo todos se quieren. Se gritan y se pelean, pero el capítulo acaba bien: tras el golpe llega la conclusión (moraleja) y nadie queda mal de verdad.
- El Nene, Rosa y su padre: sección 4b.
- DISCUSIONES (orden del dueño 19/12/2026): cuando discuten, GRITAN: pon "emo": "grita" en esas réplicas (o "enfado" si es rabia contenida). El montaje las hace gritar de verdad. Neo nunca grita.
- REGISTRO (orden del dueño, vigente desde el 22/11): todos hablan MAL, como en la calle: tacos y vulgarismos naturales (joder, coño, hostia, cojones, me cago en…, puto, chaval), al menos 3 repartidos. Es cambiar palabras finas por las de la calle sin perder la coherencia. Neo es el ÚNICO fino. Prohibidos los insultos contra colectivos (origen, orientación, discapacidad).
- FINAL (orden del dueño 19/12/2026): 1) "remate": el golpe, lo dice quien tenga la gracia (≤16 palabras), idealmente una INVERSIÓN: la solución del problema se convierte en otro problema igual (la bombilla arreglada = «reforma», otra subida). 2) "moraleja": Neo, fino, con la cifra real de la noticia y la crítica en una frase (≤22 palabras). 3) "absurdo": el Nene cierra con «¿Sabías que…?» de un dato ABSURDO PERO CIERTO contado como un GRAN SECRETO, en susurro (modelo: «¡Qué pasa, loco! Te cuento un secreto… ¿Sabías que la piscina del Titanic sigue llena de agua?»). Sin guiño ni coletilla después: el dato solo, y se acaba (≤20 palabras). Ejemplo completo: equipo/guionista_claude/borradores/2026-12-19_prueba_bombilla.json.

## 2. JUEGOS QUE YA FUNCIONAN (para llevar la noticia al absurdo)
1. Lo caro tratado como lujo: lo básico (patatas, pisos, luz) se tasa, se empeña o se custodia como joyas.
2. Trámite absurdo en casa: la burocracia de la noticia aplicada a un favor doméstico (cita previa para el baño).
3. El negocio imposible: el Nene hace negocio con el problema de la noticia y la gente paga.
4. El experto falso: alguien explica la noticia con seguridad total y todo sale al revés (Felipe «lo vi en Tok Tok»).
5. La regla al pie de la letra: alguien cumple la nueva norma de forma literal hasta el absurdo.
6. El cambio de papeles: el que se quejaba de la noticia acaba haciendo lo mismo, pero peor.
7. La verdad incómoda: alguien dice en voz alta lo que la noticia significa de verdad (Sindy) y nadie sabe dónde meterse.
Títulos que mejor funcionan: «CUANDO…» + momento cotidiano concreto («CUANDO LA PATATA CUESTA MÁS QUE EL ORO»).

## 3. TONO
Sitcom de verdad, humor NEGRO, realista y crítico con moraleja (hipocresía, trámites, consumo, vecindad, dinero), contra la situación y el poder, nunca contra colectivos ni víctimas. El Nene parece el tonto y es el más listo. Español de calle de España; lo entiende un chaval de 12 años sin haber visto la serie. Sin marcas, partidos, sustancias ni personas reales.

"""


def capitulos_en_cola():
    """Capítulos nuevos de El Jambo en cola/ que aún no han salido y no son de hoy (los de hoy no son reserva)."""
    manana = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1)).date() + datetime.timedelta(days=1)
    salida = []
    for ruta in glob.glob(os.path.join(RAIZ, "cola", "[0-9]*_jambo_*", "post.json")):
        try:
            p = json.load(open(ruta, encoding="utf-8"))
            if not p.get("rehecho") and not p.get("rehecho_de") and datetime.datetime.fromisoformat(p["cuando"]).date() >= manana:
                salida.append(os.path.basename(os.path.dirname(ruta)))
        except Exception:
            continue
    return salida


def preparar(n=None, rehacer=None):
    os.makedirs(G.PENDIENTES, exist_ok=True)
    pausa = os.path.join(RAIZ, "equipo", "control", "GUIONISTA_CLAUDE_PAUSADO")
    if os.path.exists(pausa):   # 19/12/2026 (orden del dueño): no entra nada nuevo en la cola hasta que apruebe el formato
        print("NO HACE FALTA: guionista en pausa por orden del dueño hasta aprobar el formato (equipo/control/GUIONISTA_CLAUDE_PAUSADO). Termina sin escribir nada.")
        return 0
    esperando = _en_espera()
    segunda = _parte2_pendiente()
    tope, reserva = CAD.valor("max_en_espera", G.MAX_EN_ESPERA), CAD.valor("reserva_nuevos", RESERVA_NUEVOS)
    hueco = tope - len(esperando)
    if hueco <= 0:
        print(f"NO HACE FALTA: ya hay {len(esperando)} guiones esperando en pendientes/ (tope {tope}). Termina sin escribir nada.")
        return 0
    listos = capitulos_en_cola()
    if len(listos) + len(esperando) >= reserva and not segunda:
        print(f"NO HACE FALTA: hay {len(listos) + len(esperando)} capítulos nuevos en reserva (tope {reserva}). Termina sin escribir nada.")
        return 0
    # 20/12/2026 (orden del dueño): EXACTAMENTE 3 capítulos nuevos al día = 2 en la pasada de la mañana + 1 en la de la tarde.
    # Los rehechos van aparte (herramientas/rehechos.py, 5 al día); el guionista ya no rehace antiguos salvo que se le pida (--rehacer).
    # 22/12/2026 (orden del dueño): 5 al día hasta nueva orden = 3 por la mañana + 2 por la tarde (el número pedido en la tarea ya no limita).
    # 22/12/2026 tarde (orden del dueño): 1 nuevo al día y el resto rehechos: el número pedido en la tarea no manda, manda la reserva.
    n = max(min(CAD.valor("guiones_por_pasada", N_POR_PASADA), reserva - len(listos) - len(esperando), hueco), 1)
    cap0 = G._siguiente_capitulo()
    if BU.activo():   # 31/12/2026 (orden del dueño): estructura fija con bucle
        print(BU.encargo(cap0, n) + "\n## 4. TEMAS YA HECHOS (no repitas): " + ", ".join(G._temas_recientes()[-30:])
              + "\n\n## 5. REPARTO\n" + _leer("reparto.md"))
        return 0
    if rehacer is None:
        rehacer = False
    cands = candidatos_rehacer(3) if rehacer else []
    protas = {c: TN.protagonista(c) or PR.protagonista(c) for c in range(cap0, cap0 + n)}
    tabla = "\n".join(f"- capítulo {c}: PROTAGONISTA = {PR.NOMBRE.get(p, p)} (\"protagonista\": \"{p}\")" for c, p in protas.items())
    bloque_rehacer = ""
    if cands:
        lista = "\n".join(f"- {c['slug']} ({c['metrica']}): «{c['titulo']}». Premisa: {c['premisa']} Giro: {c['giro']}" for c in cands)
        bloque_rehacer = f"""## 0b. EL ÚLTIMO SKETCH DE ESTA TANDA REHACE UN CAPÍTULO ANTIGUO (orden del dueño: aprovechar lo antiguo que funcionó mal)
Elige UNO de estos capítulos ya publicados, los de peor resultado, y reescríbelo como sketch del formato nuevo para el capítulo {cap0 + n - 1}. Conserva lo aprovechable (la situación cotidiana y la idea de fondo), redúcelo a UN solo juego con 2-3 personajes y escribe chistes nuevos; título «CUANDO…» nuevo. Pon "rehecho_de": "<slug elegido>". Si encaja una noticia actual sobre lo mismo, añádela en "noticia" (mejor); si no, puedes omitir "noticia" en este sketch.
{lista}

"""
    bloque_parte2 = ""
    if segunda:
        o = json.load(open(os.path.join(RAIZ, "publicados", segunda, "post.json"), encoding="utf-8"))
        og = CO._leer_json(os.path.join(RAIZ, "publicados", segunda, "guion.json")) or {}
        bloque_parte2 = f"""## 0a. EL PRIMER SKETCH DE ESTA TANDA ES LA «PARTE 2» DE UNO DE LOS 3 MEJORES (orden del dueño 27/12/2026)
Original: «{o.get('titulo_capitulo') or segunda}». Lo que se dijo y se vio, entero (atrezo: {og.get('atrezo') or 'ninguno'}; si tenía, pon el mismo en "atrezo"):
{CO.guion_en_lineas(og)}
Empieza donde acabó esa historia y no contradigas nada de ella. Misma situación y personajes con un giro nuevo, que se entienda sin ver el primero; título «CUANDO…» nuevo que acabe en «(parte 2)». Pon "rehecho_de": "{segunda}" y "parte2_de": "{segunda}" .

"""
    p = f"""ENCARGO: escribe {n} HISTORIAS de humor de «El Jambo que sabe» (Shorts verticales de menos de 45 s), capítulos {cap0} a {cap0 + n - 1}. Entrega un array JSON.
Formato HISTORIA (orden del dueño 27/12/2026: «los capítulos del Nene son los menos coherentes; Rosendo sí tiene coherencia y las bromas son buenas»). Un código estricto lo valida.

{CO.bloque_memoria()}
## 1. UNA SOLA COSA, DE PRINCIPIO A FIN
- Una situación que le ha pasado a todo el mundo (una excusa, una mentira pequeña, el grupo de la familia, el «ya voy», el regalo repetido, devolver un táper).
- Se cuenta como una anécdota: el Nene (u otro) la suelta AL ESPECTADOR, se ve lo que pasó y se vuelve al espectador.
- Cadena: cada réplica es consecuencia de la anterior («y por eso» o «pero»). Si una se puede quitar sin que se note, fuera. Si una se puede cambiar de sitio, está mal.
- 2 personajes (3 solo si la historia lo pide). El Nene siempre sale. Sin noticia, sin cifra, sin moraleja, sin «¿Sabías que…?», sin cambios de habitación, sin invitados y sin meter al padre o a Rosa si la historia no los pide.
- La mentira o el plan del Nene crece cada vez y le estalla (o resulta que iba un paso por delante).
- GIRO: algo que estaba delante desde el principio cambia el sentido de todo.
- TELÉFONO (orden del dueño 30/12/2026): nadie habla solo. Si alguien habla por teléfono, esa escena lleva "telefono": true (se le ve el móvil en la oreja). Si hace falta oír al otro, "responde": "frase de ≤9 palabras" y "responde_voz": "mujer", "hombre" o "novia" (máx. 3 por capítulo). Esas palabras no cuentan como escena.
- NOVIA DE FELIPE (orden del dueño 30/12/2026): ahora tiene voz y dibujo («h»: «novia»). Manda, le regaña y le mete caña; Felipe es una marioneta: pide permiso, cambia lo que dice en cuanto aparece y se le van pegando sus frases. La gracia sale de su carácter, nunca de su origen ni de su acento.
- TONO: parte de un caso real de hoy (vivienda, sueldos, precios, apps, ghosting…), humor ácido, nunca blanco, y 2-3 expresiones que usa ahora la gente joven, claras por el contexto.
- REGLA DEL SEGUNDO UNO (dueño, 01/01/2027): el título fijo habla de tú al espectador o nombra su situación; en el primer segundo tiene que notar que el vídeo es para él.
- LEE y cumple equipo/lecciones_jambo.md (qué funciona, qué no, y el rasgo de cada personaje): el capítulo debe superar al anterior.
- REMATE (última escena, ≤16 palabras): vuelve a la primera frase y le da la vuelta. Nunca explica. Escribe 5 y quédate con el que más sorprenda; los otros 4 van en "remates_descartados".
- MODELO DE CADENA (no copies la historia): «¿Tú también dices “ya estoy llegando” desde el sofá?» → se lo dije a Rosa, en gayumbos → me pide la ubicación → me invento un atasco → «¿en tu salón?» → «está fatal el salón» → «abre, estoy en tu puerta» → «¿desde cuándo?» → «desde “ya estoy llegando”, te oigo la tele» → ahora digo la verdad, «estoy en el sofá», y ella: «vale, ya estoy llegando».

## 2. FORMA
- 9-11 escenas: gancho, gags y remate. Voz total 65-78 palabras (menos de 45 s de audio real; si sale más largo se devuelve: con llamadas de teléfono, ve a la parte baja); réplicas ≤15; gancho ≤14.
- Español de calle de España, al menos 2 tacos naturales; Neo, si sale, habla fino. Sin insultos a colectivos, sin marcas, personas reales ni sustancias. Si gritan, "emo": "grita".
- Título: «CUANDO…» + el momento concreto. Se entiende sin haber visto nada antes.

{bloque_gancho()}## 3. LO QUE DICEN NUESTRAS MÉTRICAS (úsalo para elegir situación; no copies los vídeos citados)
{_formula()}

{bloque_parte2}{bloque_rehacer}## 4. TABLA DE ESTE ENCARGO (obligatoria)
{tabla}
Aspecto del Nene: nivel {TN.nivel(cap0)} (se va arreglando por Rosa; solo se menciona si la historia lo pide). Si habla a Rosa, con educación; de vez en cuando (no siempre) le cuela una palabra culta para impresionarla. Rosa le llama «Nene» y le va gustando; el padre se opone porque la necesita para los recados (orden del dueño 30/12/2026; solo si salen en la historia).

{bloque_felipe(cap0, n)}
## 5. REPARTO (usa solo el carácter de quien sale; no valen cupos, gags asignados, hilos ni apariciones obligatorias de las fichas)
{_leer('reparto.md')}

## 6. TEMAS YA HECHOS (no repitas situación): {', '.join(G._temas_recientes()[-14:])}

## 7. ESQUEMA JSON
Campos: slug, set ({', '.join(sorted(G.ESTANCIAS))}), hora(0-23), protagonista, capitulo, titulo_capitulo(≤6 palabras), titulo_fijo, juego(8-35 palabras), premisa_una_frase(8-35), giro(5-18), resumen, escenas[] (cada una: e, h, emo, t; "por_que_hace_gracia" desde la 2: de qué réplica sale; "giro": true en una de la segunda mitad; "risa": true en 1-3), remates_descartados[4], comentario. "comentario" = lo que escribiría una persona bajo su vídeo (1-3 frases, coloquial, en primera persona: una confesión o pulla corta sobre la historia y una pregunta fácil de contestar en pocas palabras; sin hashtags, sin resumen de ficha, sin «en los comentarios»). El remate recoge una palabra del gancho, título o juego.
«h»: jambo (el Nene), rosa, felipe, sindy, padre, conchaqueton, inspector, neo, novia (solo con Felipe). Opcionales: "telefono", "responde", "responde_voz" (ver punto 2). «emo»: grita, ironia, chulea, seco, dolido, sorpresa, enfado, susurra, cansado.

## 8. EL EQUIPO Y CÓMO TERMINAR
1. Escribe las {n} historias en /tmp/guiones.json.
2. python3 herramientas/guionista_claude.py comprobar /tmp/guiones.json → corrige hasta que no quede ningún motivo.
3. CRÍTICO: subagente nuevo (modelo sonnet) con equipo/guionista_claude/critico.md, el reparto y /tmp/guiones.json. Corrige solo lo que señale (máx. 2 vueltas). Lo que siga en REESCRIBE no se guarda.
4. python3 herramientas/guionista_claude.py guardar /tmp/guiones.json
5. git add -A equipo/ ; git commit ; git pull --rebase origin main ; git push origin HEAD:main, y una línea en equipo/tablon.md con la nota del crítico de cada historia.
"""
    print(p)
    return 0


def guardar(ruta, solo_comprobar=False):
    try:
        lote = json.load(open(ruta, encoding="utf-8"))
    except Exception as e:
        print(f"ERROR: no se puede leer {ruta} como JSON ({e})")
        return 2
    if isinstance(lote, dict):
        lote = [lote]
    hoy = datetime.date.today().isoformat()
    guardados, rechazados, buenos, escritos = [], [], [], []
    for i, ep in enumerate(lote):
        if not isinstance(ep, dict):
            rechazados.append((f"#{i}", ["no es un objeto JSON"]))
            continue
        if BU.activo():   # 31/12/2026: estructura fija con bucle (herramientas/bucle45.py)
            ep.update(_bucle=True, _historia=True, _guion_v11=True)
            motivos = BU.validar(ep) or BU.validar_tanda([*buenos, ep]).get(ep.get("slug"), [])
        else:
            ep["_guion_v9"] = True
            ep["_historia"] = True   # 27/12/2026: una sola historia (herramientas/historia.py)
            ep["_guion_v11"] = True   # 19/12/2026: formato SKETCH (herramientas/sketch_v11.py) en lugar de las reglas acumuladas v7-v10
            motivos = [*SK.validar(ep), *validar_gancho(ep)]   # 27/12/2026 (aprobado por el dueño): sin gag fijo de Felipe; el gancho lo comprueba el código (4d)
            n_voz = sum(SK.G._palabras(x.get("t")) for x in ep.get("escenas") or [] if isinstance(x, dict))
            if n_voz > MAX_VOZ_NUEVOS: motivos = [*motivos, f"{n_voz} palabras de voz: recorta a {MAX_VOZ_NUEVOS} como mucho (menos de 45 s); quita la réplica que menos gracia tenga"]
            n_esc = len(ep.get("escenas") or [])
            if n_esc > 13: motivos = [*motivos, f"{n_esc} escenas: 13 como mucho (los episodios de 12 o más se ven un 23 % menos)"]
        if motivos:
            rechazados.append((ep.get("slug") or f"#{i}", motivos))
            continue
        buenos.append(ep)
        if solo_comprobar:
            guardados.append(f"(válido, sin guardar) {ep.get('slug')}")
            continue
        slug = re.sub(r"[^a-z0-9_]+", "_", str(ep.get("slug") or "").lower()).strip("_") or f"ep{i}"
        nombre = f"{hoy}_{slug}.json"
        ep["fuente"] = FUENTE
        ep["generado"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(os.path.join(G.PENDIENTES, nombre), "w", encoding="utf-8") as f:
            json.dump(ep, f, ensure_ascii=False, indent=2)
        G._marcar_pregunta(ep, nombre[:-5])
        G._actualizar_memoria(ep)
        escritos.append(ep)
        _marcar_parte2(ep.get("parte2_de"))
        guardados.append(nombre)
    if escritos and BU.activo():
        BU.apuntar_para_revisar(escritos)   # texto llano para el dueño, lo más nuevo arriba
    for nombre in guardados:
        print(nombre if solo_comprobar else f"GUARDADO: {nombre}")
    for slug, motivos in rechazados:
        print(f"RECHAZADO {slug}:")
        for m in motivos:
            print(f"  - {m}")
    if solo_comprobar:
        return 0 if not rechazados else 1
    linea = (f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC · Guionista Claude (tarea programada) · "
             f"{len(guardados)} guardados, {len(rechazados)} rechazados por el validador")
    with open(G.TABLON, "a", encoding="utf-8") as f:
        f.write(linea + "\n")
    print(linea)
    return 0 if not rechazados else 1


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in ("preparar", "guardar", "comprobar"):
        print(__doc__)
        return 2
    if argv[0] == "preparar":
        reh = True if "--rehacer" in argv else (False if "--sin-rehacer" in argv else None)
        nums = [a for a in argv[1:] if a.isdigit()]
        return preparar(int(nums[0]) if nums else None, rehacer=reh)
    if len(argv) < 2:
        print("Falta el archivo JSON: guardar /tmp/guiones.json")
        return 2
    return guardar(argv[1], solo_comprobar=(argv[0] == "comprobar"))


if __name__ == "__main__":
    sys.exit(main())
