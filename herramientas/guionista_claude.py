#!/usr/bin/env python3
"""Guionista de El Jambo que sabe con una tarea programada de Claude (orden del dueño, 19/12/2026).

Sustituye TEMPORALMENTE (hasta el 1/1/2027, cuando vuelve la API de Claude) al guionista de Gemini. Misma regla de oro: los guiones los
valida el MISMO código que ya usa el flujo (`guionista_gemini._validar`: gancho, hilo, giro, humor, reparto, protagonista rotatorio,
continuidad, padre, cabra, guiño de país, longitud). Lo único nuevo es el prompt: ~5.000 tokens en vez de ~57.000.

Uso (lo ejecuta la tarea programada de Claude; Claude es quien escribe los guiones):
    python3 herramientas/guionista_claude.py preparar [n]   → imprime el encargo breve (o «NO HACE FALTA»)
    python3 herramientas/guionista_claude.py comprobar f.json → solo valida (no guarda)
    python3 herramientas/guionista_claude.py guardar f.json → valida el array de guiones de f.json y guarda los buenos en
                                                              equipo/guiones_gemini/pendientes/; imprime los motivos de los rechazados
"""
import datetime
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guionista_gemini as G
import protagonista as PR
import guino_pais as GP

RAIZ = G.RAIZ
DIR = os.path.join(RAIZ, "equipo", "guionista_claude")
N_POR_PASADA = 2   # 19/12/2026: 3 capítulos nuevos al día con 2 pasadas (el crítico descarta los flojos)
FUENTE = "claude"


def _en_espera():
    ahora = datetime.datetime.now().timestamp()
    return [f for f in os.listdir(G.PENDIENTES)
            if f.endswith(".json") and (ahora - G._generado_ts(os.path.join(G.PENDIENTES, f))) / 3600 < 36]


def _leer(nombre):
    return open(os.path.join(DIR, nombre), encoding="utf-8").read().strip()


def _casos_titulos():
    out = []
    for cid, txt in G._casos_reales():
        primera = txt.splitlines()[0].replace("###", "").strip()
        out.append(primera)
    return out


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
    return "\n".join(out[:10]) or "(sin lecciones claras todavía)"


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
               "su novia (cita su grito con motivo concreto y Felipe se disculpa: «Te pido disculpas»)", "desastre con la tecnología (algo se rompe al tocarlo)"]


HILOS_SERIE = ("el café del Nene y Concha", "el secreto de Sindy", "el Nene y Rosa con su padre en medio")


def bloque_pintas(cap0, n):
    """Oficio y modo del Pintas por capítulo (reparto rotatorio, lo decide el código para dar variedad)."""
    lin = []
    for i in range(n):
        c = cap0 + i
        extra = " · MOMENTO DE DEBILIDAD del padre: se queda solo 1 segundo y se le nota el miedo, sin explicarlo" if c % 30 == 0 else ""
        lin.append(f"- Cap. {c}: oficio «{OFICIOS_PINTAS[c % len(OFICIOS_PINTAS)]}», modo {MODOS_PINTAS[(c // 2) % 2]}{extra} · Felipe: gag principal = {GAGS_FELIPE[c % len(GAGS_FELIPE)]}{'; gases de apoyo' if c % 3 == 0 else ''} · Concha: gag principal = {GAGS_CONCHA[c % len(GAGS_CONCHA)]}{'; ESTE EPISODIO PAGA A TIEMPO y todos se sorprenden' if c % 10 == 0 else ''}{'; hilo del café: el Nene se lo devuelve y ella se emociona' if c % 7 == 0 else ''} · Neo: remate = moraleja crítica con dato real{'; FALLO HUMANO pequeño de Neo que todos notan y nadie le dice' if c % 10 == 5 else ''} · HILO QUE AVANZA este episodio: {HILOS_SERIE[c % len(HILOS_SERIE)]} (un paso concreto; termina con una pregunta pendiente){' · RELÁMPAGO: voz 80-92 palabras, réplicas de 3-6 palabras, ritmo seco, sin relleno (siguen todas las escenas obligatorias)' if c % 10 in (3, 8) else ''}")
    return "\n".join(lin)


def preparar(n=None):
    os.makedirs(G.PENDIENTES, exist_ok=True)
    esperando = _en_espera()
    hueco = G.MAX_EN_ESPERA - len(esperando)
    if hueco <= 0:
        print(f"NO HACE FALTA: ya hay {len(esperando)} guiones esperando en pendientes/ (tope {G.MAX_EN_ESPERA}). Termina sin escribir nada.")
        return 0
    n = min(n or N_POR_PASADA, hueco)
    cap0 = G._siguiente_capitulo()
    ej = json.load(open(os.path.join(DIR, "ejemplo.json"), encoding="utf-8"))
    guino, _pesos = GP.bloque_prompt(cap0, n)
    libres = []
    try:
        libres = [f"{p['id']}: {p['texto']}" for p in G._preguntas_libres(8)]
    except Exception:
        pass
    p = f"""ENCARGO: escribe {n} guiones de «El Jambo que sabe» (Shorts de humor de barrio, 45-70 s), capítulos {cap0} a {cap0 + n - 1}. Entrega un array JSON.
Lo que escribas lo valida un código estricto; si algo falla, te dirá el motivo exacto y lo corriges. Calidad antes que cantidad: un guion que no se entiende a la primera NO sirve.

## 0. TONO (orden del dueño 19/12/2026)
SITCOM de verdad, que haga reír de verdad: humor NEGRO, realista y CRÍTICO con moraleja (hipocresía, trámites, consumo, vecindad, dinero); nada de humor blanco ni ocurrencias suaves. Se ríe de la situación y del poder, nunca de colectivos ni de víctimas. El más listo de todos es el que menos lo parece: el Nene (Jambo); el giro o el remate deja ver que iba un paso por delante. La "moraleja" es una crítica concreta, no un refrán suave.

## 1. LA REGLA QUE MANDA: UNA HISTORIA, CAUSA → CONSECUENCIA
Antes de escribir cada guion, escribe en una frase causal («X quiere/le cobran A, no puede porque B, y por eso C») la "premisa_una_frase". Si necesitas «y luego…» o dos temas, no hay guion.
- Un solo lío, el que abre el gancho. CADA réplica contesta a la anterior o la complica; ninguna es un chiste suelto. Si quitas una réplica y se entiende igual, sobra.
- Todo lo que sale en las 3 primeras réplicas (objeto, cifra, rencor) vuelve en el giro y en el remate. La "siembra.palabra" sale en el gancho o los 2 primeros golpes Y en el golpe del giro.
- El giro es la consecuencia lógica y absurda de algo ya dicho, nunca un hecho nuevo. El remate de Neo cierra ESA historia con un dato frío (cifra, objeto, nombre).
- La risa nace de lo que quiere cada personaje y cómo le sale mal (escalada con regla de tres), no de insultos ni de frases raras. Situación cotidiana que cualquiera ha vivido; lo entiende un niño de 12 años sin haber visto la serie.
- Lenguaje de calle de España, frases de 3-8 palabras, golpes ≤14 palabras. Cada réplica se oye natural en voz alta.

## 2. FORMA FIJA DEL EPISODIO (9-11 escenas)
gancho (≤8 palabras, ya en mitad del lío, una pregunta de culpa, cifra, cobro o acusación; sin saludo) → 5-8 "gag" que escalan (el primero con risa antes de ~36 palabras de voz) → "remate" de Neo → "cierre" de Neo (la enseñanza en una línea, sin la palabra «moraleja»).
- Voz total entre 80 y 108 palabras (con la pregunta final, ≤126; más se pasa de 70 s). Recorta golpes antes que alargar.
- Sin saludos, sin explicar el chiste dentro de la réplica. «h» solo: rosa, felipe, sindy, neo, conchaqueton, jambo, padre. «emo»: grita, ironia, chulea, seco, dolido, sorpresa, enfado, susurra, cansado (no más de la mitad «normal»).
- Cambia de estancia al menos una vez (campo "set" en esa escena) con otro grupo en "p". Estancias: salon2, cocina2, portal, terraza, dormitorio, bar, calle, salon3d, cocina3d, dormitorio3d, bano3d, pasillo3d (3D en uno de cada dos).
- Salen TODOS y hablan al menos una vez. El protagonista (tabla) habla ≥3 veces y nunca menos que otro; los demás aportan una pieza del MISMO lío desde su carácter ("aporta"). Rosa hasta 3 réplicas si no es la protagonista; el padre 2 (3-4 si lo protagoniza él).
- A Jambo se le llama «el Nene» (ya no «el Pintas» ni «Jambo»; «Jambo» nunca se pronuncia). Sus amigos (el Ruskis, el Anfeta, el Ojo Pollo) solo se nombran: no hablan ni salen. Nada de partidos, sustancias, personas reales ni marcas. Neogest Lab, como mucho una vez y de pasada (normalmente "marca": false).
- 2 golpes de humor negro reales (tratar algo serio con frialdad de trámite) en "golpes_humor_negro", con la frase TAL CUAL de esa escena. "risa": true en 1-3 golpes: el del giro (obligatorio), un humor negro o el remate.
- Todo golpe y el remate llevan "por_que_hace_gracia" (5-25 palabras, lo explica a quien no conoce la serie).
- Final: tras el cierre el Jambo hace una pregunta absurda pero original (campo "pregunta_final", 5-14 palabras entre ¿?; nueva, inventada por ti) y Neo responde siempre «Sin créditos de uso.».
- Capítulos 1-6 llevarían "origen_revelado"; desde el {cap0} déjalo vacío.

## 2b. FÓRMULA VIRAL (lo que decide si se ve, se comparte o se salta)
El 63 % de los espectadores salta el Short antes de ~3 s: lo que no se entiende en el primer fotograma, no existe.
1. TÍTULO (titulo_fijo, el texto grande del primer fotograma): un momento reconocible con un OBJETO o gesto concreto («CUANDO ABRES UN TUPPER Y NO SABES EL AÑO»), que provoque «¡me pasa!». Los trámites abstractos (dividir la cuenta, compartir el décimo) rinden peor.
2. GANCHO: ya en mitad del lío, con una cosa concreta («Hay un calefactor enchufado en la escalera»). Mejor afirmación imposible o conflicto en marcha; la pregunta abierta retiene menos en los datos. Primera risa real antes de unas 25 palabras de voz (~segundo 10).
3. RITMO: golpes cortos y cambios de estancia (más cortes retienen más). El giro va en el último tercio, antes del remate: los datos castigan el giro en los segundos 15-30.
4. COMPARTIBLE: cada guion tiene UNA frase corta y repetible (en el giro o el remate) que alguien reenviaría «a mi vecino/a, a mi madre, a mi cuñado». Piensa a quién se la manda.
5. RE-VER: el remate de Neo da una vuelta a lo sembrado al principio, de modo que apetece volver a verlo.
6. COMENTARIOS: "gancho_favorito" y la pregunta final del Jambo tienen que ser concretas y divertidas, no genéricas; invitan a contestar.
7. Humor negro sereno (frialdad de trámite) por encima del sarcasmo blanco; vecinos, casa y hora del día son lo que más se reenvía en este nicho.
8. PRIMER SEGUNDO: la primera réplica ya es la frase más fuerte o el lío montado, sin presentación (lo que más pesa en ENGANCHE). Escena 1: el protagonista en primer plano, nunca un decorado vacío.
9. CIERRE QUE PROVOCA COMENTARIOS: el remate de Neo acaba con una moraleja crítica que invite a discrepar o a contar el propio caso (con tus palabras).
10. FRASES QUE SE REPITEN: no inventes coletillas nuevas para el Nene; se conservan las que más se citan (python3 herramientas/calibrar_critico.py).
Lo que dicen NUESTROS datos de retención (automático, solo diferencias claras; úsalo, no lo discutas):
{_datos_retencion()}

## 3. TABLA DE ESTE ENCARGO (decidida por código; es obligatoria)
{PR.bloque_prompt(cap0, n)}
Guiño de país (lo decide el código):
{guino}
Oficio y modo del Nene, gag principal de Felipe y de Concha, y Neo (lo decide el código; el oficio es el «negocio» del capítulo, el modo está definido en su ficha):
{bloque_pintas(cap0, n)}
"continuidad": 8-30 palabras sobre qué hilo del capítulo anterior (su avance, una deuda, un objeto) retoma este, y ese hilo SALE con palabras concretas en las 5 primeras réplicas. El primer capítulo de la tanda retoma lo que cierra el último publicado (abajo); los siguientes, el "avance_siguiente" del que acabas de escribir.
Si protagoniza el padre: "capricho_padre" (5-18 palabras: lo que compró y no usa) y que el objeto se oiga en las réplicas.

## 4. REPARTO (fichas cortas; respeta su carácter)
{_leer('reparto.md')}

## 5. CONTEXTO DE LA SERIE
Últimos capítulos:
{G._resumen_capitulos(4)}
Memoria viva (deudas, rencores, objetos que pueden volver):
{G._memoria_serie(8)}
Temas ya hechos (NO repitas situación): {', '.join(G._temas_recientes()[-14:])}
Casos reales para inspirar el lío (campo "caso_real": caso_id opcional + "tipo_fuente" tipo «nota de prensa de una asociación de consumidores» + "resumen" de 8-35 palabras anonimizado):
{chr(10).join('- ' + t for t in _casos_titulos())}
{('Preguntas finales libres (puedes usarlas con su id): ' + ' | '.join(libres)) if libres else ''}

## 6. ESQUEMA JSON
Un objeto por guion con EXACTAMENTE estos campos (el ejemplo de abajo pasa el validador; es de OTRO tema, su forma es lo que copias, nunca su historia ni sus frases):
slug, set, hora(0-23), moraleja(6-9 palabras, refrán de bar con mala leche), recuerdo(null o 6-12 palabras), titulo_fijo(≤10 palabras, empieza por «CUANDO» + situación cotidiana, sin IA/app/Neogest), gancho_tipo(afirmacion_imposible|conflicto_en_marcha|amenaza_con_plazo; evita pregunta_abierta), promesa(5-10 palabras), giro(6-14), marca(false), nombre_completo_dicho(a quién llaman por nombre y apellido), por_que_funcionara, ambito(casa|familia|compras|salud_y_citas|dinero_de_casa|ocio_y_viajes|barrio|trabajo), chiste_base(8-30 palabras), resumen(10-28), escenas[], capitulo, titulo_capitulo(≤6 palabras tipo sitcom), avance_siguiente(deja colgado al protagonista del capítulo siguiente de la tabla, nombrándolo), origen_revelado, caso_real, pregunta_final, coletillas(jambo siempre; rosa/felipe/concha/sindy solo si la coletilla ES el chiste; máx. 3 en total), gancho_favorito(pregunta de 6-30 palabras para elegir personaje favorito), golpes_humor_negro, siembra, memoria_nueva(0-3 {{tipo, texto}}), premisa_una_frase(8-35), protagonista, lio_del_protagonista(8-28), aporta{{todos menos el protagonista, 4-18 palabras cada uno}}, continuidad, capricho_padre, guino_pais(solo si la tabla lo manda).
No pongas _guion_v9, _guion_v10, fuente ni generado (los añade el código).

EJEMPLO (forma válida; capítulo 197, protagonista Sindy):
{json.dumps(ej, ensure_ascii=False)}

## 7. EL EQUIPO Y CÓMO TERMINAR (en este orden)
1. GUIONISTA (tú): escribe los {n} guiones como array JSON en /tmp/guiones.json.
2. VALIDADOR (código): python3 herramientas/guionista_claude.py comprobar /tmp/guiones.json  → muestra los motivos de rechazo SIN guardar nada. Corrige hasta que no quede ninguno.
3. CRÍTICO (subagente con contexto limpio, modelo Sonnet): lanza un agente nuevo con el contenido de equipo/guionista_claude/critico.md + el reparto + /tmp/guiones.json. Te devuelve notas y fallos por escena. Para cada guion en REESCRIBE, corrige SOLO las escenas señaladas y vuelve a pasar los pasos 2 y 3 (máx. 2 vueltas). Un guion que sigue en REESCRIBE tras 2 vueltas se descarta: no se guarda.
4. GUARDAR: python3 herramientas/guionista_claude.py guardar /tmp/guiones.json  → guarda los válidos en equipo/guiones_gemini/pendientes/ (los rechazados salen con su motivo).
5. SUBIR: git add -A equipo/ ; git commit ; git pull --rebase origin main ; git push origin HEAD:main. Escribe una línea en equipo/tablon.md con las notas del crítico (total de cada guion) para que el dueño vea la calidad.
Antes del paso 3 relee cada guion en voz alta: ¿cada réplica contesta a la anterior? ¿el giro sale de lo sembrado? ¿se entiende sin haber visto la serie? Si no, reescribe.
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
    guardados, rechazados = [], []
    for i, ep in enumerate(lote):
        if not isinstance(ep, dict):
            rechazados.append((f"#{i}", ["no es un objeto JSON"]))
            continue
        ep["_guion_v9"] = True
        if PR.PROTAGONISTA_ACTIVO:
            ep["_guion_v10"] = True
        motivos = G._validar(ep)
        if motivos:
            rechazados.append((ep.get("slug") or f"#{i}", motivos))
            continue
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
        guardados.append(nombre)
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
        return preparar(int(argv[1]) if len(argv) > 1 and argv[1].isdigit() else None)
    if len(argv) < 2:
        print("Falta el archivo JSON: guardar /tmp/guiones.json")
        return 2
    return guardar(argv[1], solo_comprobar=(argv[0] == "comprobar"))


if __name__ == "__main__":
    sys.exit(main())
