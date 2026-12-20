#!/usr/bin/env python3
"""PROTAGONISTA ROTATORIO, TODOS EN ESCENA Y CONTINUIDAD (orden del dueño 14/12/2026).

Orden literal: «cada episodio debe centrarse en un personaje y el resto aportan, deben salir todos, pero rotar los protagonistas, deben enganchar, debe tener
continuidad entre episodios, situaciones reales de humor». Antes cada personaje soltaba su golpe y su coletilla sin responder a los demás y el episodio no tenía
un dueño: ahora lo decide el CÓDIGO por número de capítulo (como el padre y el guiño de país), el prompt lo explica (R8 de guionista_gemini._bloque_v9) y
`comprobar` rechaza el guion que no lo cumple. Lógica pura (sin red). Solo se aplica a guiones con `_guion_v10` (los escritos antes no se tocan).

Reglas (las comprueba `comprobar`):
1. `protagonista` = el que dice el código para ese capítulo (rotación de 10, 15/12/2026: Jambo, Felipe, Sindy y Concha 2 de cada 10; Rosa y el padre 1 de cada 10).
2. Salen TODOS: rosa, felipe, sindy, jambo, padre, conchaqueton y neo dicen al menos una réplica.
3. El protagonista tiene al menos 3 réplicas y ninguno tiene más que él; el giro lo dice él o trata de él.
4. `lio_del_protagonista` (qué le pasa y por qué es SU problema) y `aporta` (una pieza distinta del mismo lío por cada uno de los demás).
5. `continuidad`: qué del capítulo anterior retoma, y ese hilo SALE de verdad en las 5 primeras réplicas.
6. `avance_siguiente` deja colgado al protagonista del capítulo siguiente (así el hilo pasa de un episodio al siguiente).
7. Si el protagonista es el padre: `capricho_padre` (algo que ha comprado y no usa, o usó tres días) y ese objeto sale en una réplica.
Revertir: PROTAGONISTA_ACTIVO = False (vuelve a ser como antes de esta orden).
"""
import os
import re
import sys
import unicodedata

HERR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERR)

PROTAGONISTA_ACTIVO = True
# 15/12/2026 (orden del dueño: «estáis poniendo demasiado protagonista a Rosa y su padre, hay que ir rotando»): rotación de 10 (antes de 6, donde Rosa y el padre
# eran 2 de cada 6 = 33 %): Jambo, Felipe, Sindy y Concha 2 de cada 10 (20 % cada uno); Rosa y el padre 1 de cada 10 (10 % cada uno). Nunca el mismo dos seguidos.
ROTACION = ("jambo", "felipe", "sindy", "conchaqueton", "rosa", "jambo", "felipe", "sindy", "conchaqueton", "padre")
MAX_REPLICAS_ROSA_SECUNDARIA = 3   # cuando NO protagoniza ni ella ni su padre: como mucho 3 réplicas (19/12/2026: antes 2; cabe el momento «lo niego pero me gusta» con Jambo)
REPARTO = ("rosa", "felipe", "sindy", "jambo", "padre", "conchaqueton", "neo")
NOMBRE = {"jambo": "el Nene (Jambo Reseco)", "rosa": "Rosa Melano", "felipe": "Felipe Lotas", "sindy": "Sindy Entes",
          "padre": "el padre de Rosa", "conchaqueton": "Concha Quetón", "neo": "Neo"}
ALIAS = {"jambo": r"jambo|nene|pintas|piezas|reseco", "rosa": r"\brosa\b|melano", "felipe": r"felipe|lotas", "sindy": r"sindy|entes\b",
         "padre": r"padre|pap[aá]\b|gaspar", "conchaqueton": r"concha|quet[oó]n|ram[oó]n", "neo": r"\bneo\b"}

# Lo que pone cada protagonista en el lío (solo rasgos de sus fichas en equipo/personajes/; nada inventado)
FICHA = {
    "jambo": "su NEGOCIO de barrio (un timo o «precio de amigo» con el tema del episodio) se le complica: el lío es SUYO, él lo monta y él lo sufre; cuando lo pillan "
             "no pierde el aplomo y sigue pidiendo («Dame algo, por mis hijos»).",
    "rosa": "quiere algo PARA SÍ (decidir, salir, quedarse con algo suyo) y su padre se lo frena sin decirlo; con él al lado es valiente («¡Cómeme los huevos!») y si "
            "se aparta se encoge. Ternura, nunca burla.",
    "felipe": "se ha metido en el lío por NO SABER DECIR QUE NO (a todo contesta «sí»), le toman el pelo y peca de bueno; su novia le grita delante de la gente "
              "(solo oída o mencionada, sin burla de su origen ni de su acento); algún chiste suave de olor, nada explícito.",
    "sindy": "DICE EN VOZ ALTA lo que nadie se atreve y destapa lo que incomoda a todos (ironía de bar); el lío es lo que ella ha dicho o descubierto. Su episodio gira en torno a UNA verdad que se le atasca (la única que no se atreve a decir) y su bolsa de pipas la delata; no es un tema de dinero.",
    "padre": "su CAPRICHO: ha comprado algo que no necesita (lo usó tres días o ninguno) y el lío gira en torno a eso; dos caras (predica lo contrario de lo que "
             "hace), le endosa el problema a Rosa y ante el problema ajeno diagnostica «eso es del corasón».",
    "conchaqueton": "lo deja todo «para la semana que viene» y el plazo se le echa encima; le cuenta el lío a Ramón, su bolsa de agua caliente, y a veces le echa la culpa.",
}
MIN_REPLICAS_PROTAGONISTA = 3
MIN_PAL_LIO, MAX_PAL_LIO = 8, 28
MIN_PAL_APORTA, MAX_PAL_APORTA = 4, 18
MIN_PAL_CONT, MAX_PAL_CONT = 8, 30
PRIMERAS_REPLICAS = 5
_VACIAS = {"sobre", "entre", "desde", "hasta", "cuando", "donde", "porque", "aunque", "ahora", "antes", "siempre", "capitulo", "episodio", "anterior", "personaje",
           "vuelve", "retoma", "sigue", "tiene", "tienen", "hacer", "estaba", "estaban", "ayer", "pasado", "mismo", "misma", "todo", "todos", "nadie", "queda"}


def protagonista(capitulo):
    """Quién protagoniza el capítulo (rotación fija por número). None si no hay número válido o la función está apagada."""
    if not PROTAGONISTA_ACTIVO or isinstance(capitulo, bool) or not isinstance(capitulo, int) or capitulo < 1:
        return None
    return ROTACION[capitulo % len(ROTACION)]


def tope_replicas_padre(ep):
    """Tope de réplicas del padre en un guion: 4 si protagoniza él, 2 siempre desde el 19/12/2026 (antes 1 fuera del suyo; Rosa ya tenía 2) en el resto de capítulos v10 (sale, pero no manda); el tope
    clásico de formato_serie (2) en guiones que no son v10."""
    import formato_serie as FS
    if isinstance(ep, dict) and ep.get("_guion_v10") is True:
        p = ep.get("protagonista") if ep.get("protagonista") in REPARTO else protagonista(ep.get("capitulo"))   # el declarado: los guiones ya generados con la rotación antigua se respetan (el Guionista obliga a que coincida con el código)
        if p == "padre":
            return FS.PADRE_MAX_REPLICAS_PROTAGONISTA
        if p == "rosa":
            return 2
        if p is not None:
            return 2   # 19/12/2026 (dueño, rol del padre): 2 réplicas siempre (antes 1) para que quepan sus frases-escudo y su pulso con Jambo
    return FS.PADRE_MAX_REPLICAS


def siguiente(capitulo):
    return protagonista(capitulo + 1) if isinstance(capitulo, int) and not isinstance(capitulo, bool) else None


def _norm(t):
    t = unicodedata.normalize("NFD", str(t or "").lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def _palabras(t):
    return len(str(t or "").split())


def _raices(t):
    return {w[:5] for w in re.findall(r"[a-zñ]{5,}", _norm(t)) if w not in _VACIAS}


def _habla(escenas, q):
    return [e for e in escenas if isinstance(e, dict) and e.get("h") == q and e.get("e") in ("gancho", "gag", "remate")]


def bloque_prompt(cap0, n):
    """Filas del prompt: capítulo a capítulo, protagonista, lo que lo mueve y a quién deja colgado el avance (todo decidido por código)."""
    filas = []
    for c in range(cap0, cap0 + n):
        p, s = protagonista(c), siguiente(c)
        if not p:
            continue
        filas.append(f"    - capítulo {c}: PROTAGONISTA = {NOMBRE[p]} (\"protagonista\": \"{p}\"). Su lío: {FICHA[p]} "
                     f"El \"avance_siguiente\" tiene que dejar colgado a {NOMBRE[s]}.")
    return "\n".join(filas)


def comprobar(ep, escenas):
    """Motivos de rechazo de la regla del protagonista (lista vacía si cumple o si el guion no es v10)."""
    if not PROTAGONISTA_ACTIVO or not isinstance(ep, dict) or ep.get("_guion_v10") is not True:
        return []
    cap = ep.get("capitulo")
    esperado = protagonista(cap)
    if esperado is None:
        return []
    m = []
    if ep.get("protagonista") != esperado:
        m.append(f'PROTAGONISTA: al capítulo {cap} le toca {NOMBRE[esperado]} (decidido por código): "protagonista": "{esperado}" y todo el episodio gira en torno a su lío')
    habla = {q: _habla(escenas, q) for q in REPARTO}
    # 2. salen todos
    callan = [NOMBRE[q] for q in REPARTO if not habla[q]]
    if callan:
        m.append("PROTAGONISTA: tienen que salir TODOS y hablar al menos una vez; faltan: " + ", ".join(callan))
    # 2 bis. Rosa y su padre salen, pero no mandan cuando no les toca (orden del dueño 15/12/2026)
    if esperado not in ("rosa", "padre") and len(habla["rosa"]) > MAX_REPLICAS_ROSA_SECUNDARIA:
        m.append(f"PROTAGONISTA: Rosa tiene {len(habla['rosa'])} réplicas (máx {MAX_REPLICAS_ROSA_SECUNDARIA}) en un capítulo de {NOMBRE[esperado]}: sale, pero el protagonista y los demás llevan la voz")
    # 3. el protagonista manda
    mios = len(habla[esperado])
    if mios < MIN_REPLICAS_PROTAGONISTA:
        m.append(f"PROTAGONISTA: {NOMBRE[esperado]} tiene {mios} réplicas (mínimo {MIN_REPLICAS_PROTAGONISTA}): el episodio es suyo y ha de llevar la voz")
    otros = max((len(habla[q]) for q in REPARTO if q != esperado), default=0)
    if mios < otros:
        m.append(f"PROTAGONISTA: {NOMBRE[esperado]} habla {mios} veces y otro personaje {otros}: el protagonista nunca habla menos que los demás")
    giros = [e for e in escenas if isinstance(e, dict) and e.get("giro") in (True, "true", "True", 1)]
    if giros and giros[0].get("h") != esperado and not re.search(ALIAS[esperado], _norm(giros[0].get("t"))):
        m.append(f"PROTAGONISTA: el giro lo dice {NOMBRE[esperado]} o trata de él/ella (nómbralo en el golpe del giro): es SU lío el que da la vuelta")
    # 4. lío y aportaciones
    if not MIN_PAL_LIO <= _palabras(ep.get("lio_del_protagonista")) <= MAX_PAL_LIO:
        m.append(f'falta "lio_del_protagonista" ({MIN_PAL_LIO}-{MAX_PAL_LIO} palabras): qué le pasa o quiere al protagonista y por qué es SU problema')
    ap = ep.get("aporta")
    if not isinstance(ap, dict):
        m.append('falta "aporta": {personaje: la pieza del MISMO lío que pone cada uno de los demás desde su carácter}')
    else:
        for q in REPARTO:
            if q == esperado:
                continue
            if not MIN_PAL_APORTA <= _palabras(ap.get(q)) <= MAX_PAL_APORTA:
                m.append(f'aporta.{q}: falta o no tiene {MIN_PAL_APORTA}-{MAX_PAL_APORTA} palabras (qué pieza del lío de {NOMBRE[esperado]} pone {NOMBRE[q]})')
    # 5. continuidad que SALE en el guion
    cont = ep.get("continuidad")
    if not MIN_PAL_CONT <= _palabras(cont) <= MAX_PAL_CONT:
        m.append(f'falta "continuidad" ({MIN_PAL_CONT}-{MAX_PAL_CONT} palabras): qué hilo del capítulo anterior (el avance_siguiente, una deuda, un rencor, un objeto de la memoria '
                 "de la serie) retoma este y dónde sale")
    else:
        primeras = " ".join(str(e.get("t", "")) for e in [x for x in escenas if isinstance(x, dict)][:PRIMERAS_REPLICAS])
        if not _raices(cont) & _raices(primeras):
            m.append(f"CONTINUIDAD: el hilo de «continuidad» no sale en las {PRIMERAS_REPLICAS} primeras réplicas (ninguna palabra en común): retómalo DENTRO del guion, "
                     "con el objeto, la deuda o el personaje concretos del capítulo anterior")
    # 6. el avance deja colgado al siguiente protagonista
    sig = siguiente(cap)
    if sig and not re.search(ALIAS[sig], _norm(ep.get("avance_siguiente"))):
        m.append(f'"avance_siguiente" tiene que dejar colgado a {NOMBRE[sig]} (protagonista del capítulo {cap + 1}): nómbralo en el avance')
    # 7. el capricho del padre
    if esperado == "padre":
        cap_p = ep.get("capricho_padre")
        if _palabras(cap_p) < 5:
            m.append('falta "capricho_padre" (5-18 palabras): lo que ha comprado por capricho y no usa (o usó tres días)')
        elif not _raices(cap_p) & _raices(" ".join(str(e.get("t", "")) for e in habla["padre"] + habla["rosa"] + habla["felipe"] + habla["sindy"] + habla["jambo"])):
            m.append("PADRE: el objeto del capricho (capricho_padre) no sale en ninguna réplica: que se oiga qué compró y que casi no lo usa")
    return m
