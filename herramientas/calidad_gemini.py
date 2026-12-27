#!/usr/bin/env python3
"""Calidad de RESPALDO con Gemini (11/12/2026, orden del dueño: «lo dejamos de respaldo, todo preparado, por si algún día falla algo»).

Es un RESPALDO: solo actúa si la API de Anthropic NO está disponible por un motivo PERMANENTE (falta ANTHROPIC_API_KEY, 401/402/403, saldo
agotado «credit balance is too low», cuenta suspendida/desactivada). NUNCA por 429/5xx/overloaded/timeouts: eso sigue como siempre (reintento
con espera en `calidad_api._crear_mensaje`, y si no hay manera, la pieza queda para la pasada siguiente). Con Anthropic funcionando el
comportamiento de `calidad_api.py` es idéntico al de antes: este módulo ni se importa.

Interruptor: `equipo/control/calidad_respaldo.json` → {"modo": "auto" | "off" | "forzar"}
  auto   (por defecto) respaldo solo ante error permanente de Anthropic o falta de clave;
  off    nunca (si Anthropic no está disponible, pasa lo de antes: no se evalúa nada);
  forzar usa el respaldo SIEMPRE, sin llamar a Anthropic (para pruebas).

Veredicto del respaldo, ESTRICTO (aprueba solo si se cumple TODO; ante la duda, no hay veredicto o rechazo, nunca aprobación por defecto):
  1. Reglas mecánicas en código, SIN LLM (`reglas_texto`, `reglas_video`): control_audio.json con aprobado=false, duración, LUFS/pico, silencios,
     «moraleja», embudo «comenta X y te envío», cierre obligatorio, título de YouTube de los recortes, V7 (`version_guion`). Si falla una →
     RECHAZO sin llamar a Gemini.
  2. Gemini (gratis; claves de los huecos 1-3 empezando por la última para no gastar la del Guionista; sin su modelo principal gemini-4-hydrogen)
     con el MISMO prompt, contexto, vídeo inspeccionado (ffprobe, silencios, LUFS/pico, fotogramas) y reglas V7/V8 que Anthropic. Reintentos
     con espera y rotación de modelos y claves ante 503/429/timeouts.
  3. Aprueba solo si pasa lo mecánico, Gemini da aprobado con nota ≥ 90 y las reglas V7/V8 no lo bajan. Sin vídeo no se aprueba.
  4. Si Gemini no da veredicto (todo 503/429, sin JSON, sin vídeo): la pieza queda SIN calidad.json y se reintenta en la pasada siguiente.
  5. `revisor: "Calidad (Gemini respaldo)"` en calidad.json. En registro.log una línea «AVISO CALIDAD…» con el motivo y UNA línea al día en
     equipo/pendiente_usuario.md (nada de correos). Ambas pasan por el stash de `calidad_api.guardar()` para subirse con el resto.
Pruebas (sin red ni API): herramientas/test_calidad_respaldo.py. Prueba histórica (16 piezas ya evaluadas): rama claude/prueba-calidad-gemini.
"""
import collections
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import calidad_api as CA
import gemini_claves as GC
import version_guion as vg

RUTA_MODO = os.path.join(RAIZ, "equipo", "control", "calidad_respaldo.json")
REVISOR = "Calidad (Gemini respaldo)"
NOTA_RECHAZO_MECANICO = 75

# Sin gemini-4-hydrogen (primer modelo del Guionista). Orden según la prueba del 11/12/2026: 3.6 y 3.5 respondieron; 3.7 y 3.8 casi siempre 503.
MODELOS = ["gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.7-flash", "gemini-3.8-flash", "gemini-flash-latest",
           "gemini-3-flash-preview", "gemini-2.5-flash"]
ESPERAS_503 = [8, 20, 40]                                   # segundos entre intentos con el mismo modelo ante 5xx/timeouts
MAX_PETICIONES = int(os.environ.get("CALIDAD_GEMINI_MAX_PETICIONES", "24"))   # tope de peticiones a Gemini por pasada (cuota gratuita)
PRESUPUESTO_PIEZA_S = float(os.environ.get("CALIDAD_GEMINI_PRESUPUESTO_PIEZA_S", "240"))
PAUSA_S = float(os.environ.get("CALIDAD_GEMINI_PAUSA_S", "4"))


# ---------------------------------------------------------------------------------------------------- interruptor y activación
def leer_modo(ruta=None, hoy=None):
    """«auto» (defecto, también si el fichero falta o está mal), «off» o «forzar». «forzar_hasta» (AAAA-MM-DD): desde ese día «forzar» pasa a «auto»."""
    try:
        with open(ruta or RUTA_MODO, encoding="utf-8") as f:
            d = json.load(f) or {}
        m = str(d.get("modo", "auto")).strip().lower()
        if m == "forzar" and d.get("forzar_hasta") and str(hoy or datetime.date.today()) >= d["forzar_hasta"]:
            m = "auto"
    except Exception:
        return "auto"
    return m if m in ("auto", "off", "forzar") else "auto"


PATRON_PERMANENTE = re.compile(
    r"credit balance|usage limits|billing|insufficient (funds|credit|quota)|payment|suspend|deactivat|disabled|has been (banned|closed|restricted)|"
    r"account (is )?(closed|banned|restricted)|organization (is )?(disabled|restricted)|invalid x-api-key|invalid api key|authentication", re.I)
ESTADOS_TRANSITORIOS = (408, 409, 429, 500, 502, 503, 504, 529)


def es_error_permanente(e):
    """True solo para errores que NO se arreglan esperando: 401/402/403, o 400 con saldo agotado/cuenta suspendida. Nunca 429, 5xx, overloaded ni red."""
    estado = getattr(e, "status_code", None)
    if estado in ESTADOS_TRANSITORIOS:
        return False
    if estado in (401, 402, 403):
        return True
    nombre = type(e).__name__
    if nombre in ("AuthenticationError", "PermissionDeniedError"):
        return True
    if estado == 400 or nombre == "BadRequestError":
        return bool(PATRON_PERMANENTE.search(str(e)))
    return False


def usa_respaldo_directo(modo, hay_clave):
    """Sin llamar a Anthropic: «forzar», o sin ANTHROPIC_API_KEY en modo auto."""
    return modo == "forzar" or (modo == "auto" and not hay_clave)


# ---------------------------------------------------------------------------------------------------- reglas mecánicas (sin LLM)
CAMPOS_TEXTO_POST = ("texto", "comentario_fijado")
PATRON_MORALEJA = re.compile(r"moraleja", re.I)
PATRONES_EMBUDO = [
    re.compile(r"\bcoment(a|e|ad|ar)\b[^\n]{0,80}\b(te|os)\s+(lo\s+)?(env[ií]o|mando|paso|doy|escribo|escribir[eé])\b", re.I),
    re.compile(r"\bpalabra\s+clave\b", re.I),
    re.compile(r"\b(te|os)\s+(lo\s+)?(env[ií]o|mando)\s+(por|al)\s+(dm|privado|mensaje)", re.I),
]
CIERRES = ("todo un mundo de apps, hecho para ti",
           "quiero conocerla", "app gratis", "pruébala gratis")   # las apps gratuitas (MEDICATOR, Patinete al Día…) cierran con «gratis»
DURACION = {"jambo": (38.0, 70.0), "recorte": (15.0, 25.0), "promo": (25.0, 45.0)}
TOLERANCIA_S = 0.5


def rango_jambo(pid, guion):
    """27/12/2026 (orden del dueño): lo nuevo dura menos de 45 s (formato HISTORIA y «¿Sabías que?»). Los capítulos anteriores conservan 38-70 s."""
    if isinstance(guion, dict) and guion.get("_historia"):
        return (25.0, 45.0)
    if "sabias_que" in str(pid):
        nuevo = str((guion or {}).get("_generado") or (guion or {}).get("generado") or "") >= "2026-12-27"
        return (25.0, 45.0 if nuevo else 70.0)
    return DURACION["jambo"]


def categoria(pid, post):
    if (post or {}).get("tipo") == "recorte":
        return "rehecho" if (post or {}).get("rehecho") else "recorte"   # 12/12/2026: rehechos (herramientas/rehechos.py), con su propio rango de duración por fórmula
    if vg.es_episodio_jambo(pid, post):
        return "jambo"
    if (post or {}).get("app") or (post or {}).get("app_slug"):
        return "promo"
    return "otro"


def _textos_publicos(post):
    """Textos que verá el público: post de las redes (no los campos de servicio como _comprobado o _nota_creador)."""
    out = []
    for k in CAMPOS_TEXTO_POST:
        if post.get(k):
            out.append(("post.json " + k, str(post[k])))
    for red in ("youtube", "facebook", "tiktok"):
        d = post.get(red)
        if isinstance(d, dict):
            for k in ("titulo", "descripcion", "texto", "comentario", "caption"):
                if d.get(k):
                    out.append((f"post.json {red}.{k}", str(d[k])))
    return out


def _textos_voz(guion):
    """Frases dichas en el vídeo (campo `t` de las escenas); no los campos internos del guion como `moraleja`."""
    out = []
    if isinstance(guion, dict):
        for i, e in enumerate(guion.get("escenas") or []):
            if isinstance(e, dict) and e.get("t"):
                out.append((f"guion escena {i + 1}", str(e["t"])))
        if guion.get("titulo_fijo"):
            out.append(("guion titulo_fijo", str(guion["titulo_fijo"])))
    return out


PATRON_VOZ = re.compile(r"faltan \[(.*?)\], sobran \[(.*?)\]")
PATRON_SILENCIO = re.compile(r"silencio de ([\d.]+) s .*?\(máximo ([\d.]+) s\)")


def _bloqueo_grave(b):
    """Qué bloqueos de control_audio.json rechazan de verdad. Medido con las piezas ya aprobadas (11/12/2026): Whisper escribe variantes
    («eme»/«m», «verguenza»/«vergonza») que no son fallos de voz y `dura X s (máximo 30)` es un falso bloqueo de los sets nuevos. Rechazan:
    ≥ 4 palabras que FALTAN con menos de la mitad de «sobran» (una réplica entera sin decir, como en 613 y 617), un silencio por encima del
    máximo + 0,05 s (609: 0,72 s) y cualquier otro bloqueo (falta el giro, muletillas, atribución musical…)."""
    if b.startswith("dura "):
        return False
    m = PATRON_VOZ.search(b)
    if m:
        faltan = [x for x in m.group(1).split(",") if x.strip()]
        sobran = [x for x in m.group(2).split(",") if x.strip()]
        return len(faltan) >= 4 and len(sobran) < len(faltan) / 2
    m = PATRON_SILENCIO.search(b)
    if m:
        return float(m.group(1)) > float(m.group(2)) + 0.05
    return True


def reglas_texto(pid, post, guion, eps, control_audio):
    """Rechazos deterministas con lo que hay en el repo (sin vídeo, sin LLM). Devuelve la lista de motivos (vacía = pasa lo mecánico)."""
    motivos = []
    post = post or {}
    cat = categoria(pid, post)
    if isinstance(control_audio, dict) and control_audio.get("aprobado") is False:
        bl = control_audio.get("bloqueos") or []
        graves = [str(b) for b in bl if _bloqueo_grave(str(b))]
        if graves or not bl:
            motivos.append("MECÁNICO control_audio.json aprobado=false (el audio no coincide con el guion o incumple medidas): " + "; ".join(graves)[:400])
    textos = _textos_publicos(post) + _textos_voz(guion)
    for donde, t in textos:
        if PATRON_MORALEJA.search(t):
            motivos.append(f"MECÁNICO la palabra «moraleja» no puede decirse ni escribirse ({donde})")
            break
    for donde, t in _textos_publicos(post):
        if any(p.search(t) for p in PATRONES_EMBUDO):
            motivos.append(f"MECÁNICO embudo prohibido «comenta X y te envío» / «palabra clave» ({donde})")
            break
    if cat in ("jambo", "recorte", "rehecho", "promo"):
        texto = str(post.get("texto") or "").lower()
        if not any(c in texto for c in CIERRES):
            motivos.append("MECÁNICO falta el cierre obligatorio en el texto del post: «Todo un mundo de apps, hecho para ti»")
    if cat in ("recorte", "rehecho"):
        tit = str((post.get("youtube") or {}).get("titulo") or "")
        base = tit.replace(" #Shorts", "").replace("#Shorts", "").strip()
        if len(base) > 45:
            motivos.append(f"MECÁNICO título de YouTube de {len(base)} caracteres (máximo 45 antes de « #Shorts»)")
    if cat == "jambo" and guion is not None:
        faltas = vg.comprobaciones_pieza(guion, eps, post)
        if faltas:
            motivos.append("MECÁNICO V7: faltan campos de la biblia v7 → " + " | ".join(faltas))
    return motivos


def reglas_video(pid, post, datos, guion=None):
    """Rechazos deterministas con las medidas de `inspeccionar_video` (duración, LUFS/pico, silencios). `datos` = su primer resultado."""
    motivos = []
    cat = categoria(pid, post)
    dur = datos.get("duracion_s")
    rango = rango_jambo(pid, guion) if cat == "jambo" else DURACION.get(cat)
    if cat == "rehecho":   # el rango lo fija la fórmula (equipo/control/rehechos.json → formulas.<f>.duracion_s, copiado a post.json → rehecho.duracion_s)
        try:
            rango = tuple(float(x) for x in (post.get("rehecho") or {}).get("duracion_s"))
            assert len(rango) == 2
        except Exception:
            rango = (15.0, 80.0)
    if rango and isinstance(dur, (int, float)):
        lo, hi = rango
        if dur < lo - TOLERANCIA_S or dur > hi + TOLERANCIA_S:
            motivos.append(f"MECÁNICO duración {dur:.1f} s fuera de {lo:g}-{hi:g} s ({cat})")
    au = datos.get("audio") or {}
    lufs, pico = au.get("lufs_medido"), au.get("pico_real_medido_db")
    # LUFS/pico solo en episodios y recortes (salen del render ya a −14 LUFS): las promos de app llegan a Calidad antes de la masterización del ciclo
    # (720 mide −15,5 LUFS y pico 0 dBFS y Calidad la aprobó con 92), así que aquí darían falsos rechazos.
    if cat in ("jambo", "recorte", "rehecho"):
        if isinstance(lufs, (int, float)) and lufs == lufs and not (-15.0 <= lufs <= -13.0):
            motivos.append(f"MECÁNICO volumen {lufs:.1f} LUFS fuera de −14 ±1")
        if isinstance(pico, (int, float)) and pico == pico and pico > -0.95:
            motivos.append(f"MECÁNICO pico real {pico:.2f} dBFS por encima de −1 dBFS")
    if cat in ("jambo", "promo") and isinstance(dur, (int, float)):
        tope = 0.6 if cat == "jambo" else 1.5
        largos = [s for s in datos.get("silencios") or []
                  if s.get("duracion_s", 0) > tope + 0.05 and s.get("inicio_s", 1) > 0.05 and s.get("fin_s", 0) < dur - 0.05]
        if largos:
            s = max(largos, key=lambda x: x["duracion_s"])
            motivos.append(f"MECÁNICO silencio de {s['duracion_s']:.2f} s entre {s['inicio_s']:.1f} y {s['fin_s']:.1f} s (máximo {tope:g} s)")
    return motivos


# ---------------------------------------------------------------------------------------------------- Gemini
ADAPTACION_SISTEMA = (
    "ADAPTACIÓN DEL RESPALDO (manda sobre lo que lees abajo sobre herramientas): NO hay herramientas. Donde el rol dice «llama a inspeccionar_video» "
    "el resultado de esa inspección ya viene en el mensaje, y donde dice «llama a escribir_calidad» respondes AHORA con UN SOLO objeto JSON con las "
    "claves de escribir_calidad: aprobado (bool), nota (entero 0-100), motivos (lista de textos; vacía si apruebas), como_arreglarlo (texto), comentario "
    "(texto), risas_detectadas (lista de {frase, mecanismo}; solo en episodios de El Jambo) y gancho_segundo_cero ({cumple, por_que}; solo en episodios "
    "de El Jambo). aprobado=true solo con nota >= 90. Sé igual de estricto que el evaluador original: en caso de duda, rechaza. Si el control_audio.json "
    "trae aprobado=false o bloqueos, la pieza NO se aprueba. No inventes lo que no ves.\n\n")
CIERRE_PETICION = ("\n\nDevuelve AHORA tu veredicto final como un único objeto JSON (sin texto fuera del JSON) con las claves: aprobado, nota, motivos, "
                   "como_arreglarlo, comentario, risas_detectadas, gancho_segundo_cero.")
SEGURIDAD = [{"category": c, "threshold": "BLOCK_NONE"} for c in (
    "HARM_CATEGORY_HARASSMENT", "HARM_CATEGORY_HATE_SPEECH", "HARM_CATEGORY_SEXUALLY_EXPLICIT", "HARM_CATEGORY_DANGEROUS_CONTENT")]


def _post_http(modelo, clave, body):
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                                 data=json.dumps(body).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": clave})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode("utf-8"))


def claves_respaldo(presentes=None):
    """Huecos 1-3 (o los que haya), de la última a la primera: el Guionista empieza por la 1 y su cuota no se toca."""
    presentes = GC.leer_claves() if presentes is None else presentes
    sel = [(h, c) for h, c in presentes if h <= 3] or list(presentes)
    return list(reversed(sel))


class ClienteGemini:
    """generateContent con reintentos con espera y rotación de modelos y claves. `post_fn`, `dormir` y `ahora` son inyectables (pruebas)."""
    def __init__(self, presentes=None, modelos=None, post_fn=None, dormir=time.sleep, ahora=time.monotonic, max_peticiones=None):
        self.presentes = claves_respaldo(presentes)
        self.rotor = GC.Rotor(self.presentes)
        self.modelos = list(modelos or MODELOS)
        self.post_fn = post_fn or _post_http
        self.dormir, self.ahora = dormir, ahora
        self.max_peticiones = MAX_PETICIONES if max_peticiones is None else max_peticiones
        self.peticiones = 0
        self.http = collections.Counter()
        self.respondieron = collections.Counter()
        self.ultimo = None

    def hay_claves(self):
        return bool(self.presentes)

    def _con_rotacion(self, modelo, body):
        probadas, ultimo = set(), None
        while True:
            sig = self.rotor.siguiente(modelo, probadas)
            if not sig:
                if ultimo is not None:
                    raise ultimo
                raise RuntimeError("sin claves de Gemini utilizables")
            hueco, clave = sig
            probadas.add(hueco)
            if self.peticiones >= self.max_peticiones:
                raise RuntimeError("tope de peticiones a Gemini de esta pasada")
            self.peticiones += 1
            try:
                r = self.post_fn(modelo, clave, body)
                self.http[(modelo, 200)] += 1
                return r
            except urllib.error.HTTPError as e:
                cuerpo = GC.redactar((e.read().decode("utf-8", "ignore") if hasattr(e, "read") and e.fp else ""), self.presentes)
                self.http[(modelo, e.code)] += 1
                tipo = GC.clasificar_error(e.code, cuerpo)
                ultimo = e
                if tipo in ("cuota_dia", "cuota_minuto"):
                    self.rotor.cuota_agotada(hueco, modelo)
                elif tipo == "invalida":
                    self.rotor.invalida(hueco)
                else:
                    raise

    def evaluar(self, sistema, partes, limite=None):
        """(dict del veredicto, modelo, "") o (None, None, motivo). Nunca lanza por errores de Gemini."""
        body = {"systemInstruction": {"parts": [{"text": ADAPTACION_SISTEMA + sistema}]},
                "contents": [{"role": "user", "parts": partes}],
                "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json", "maxOutputTokens": 8192},
                "safetySettings": SEGURIDAD}
        orden = ([self.ultimo] if self.ultimo else []) + [m for m in self.modelos if m != self.ultimo]
        motivo = "sin modelos"
        for modelo in orden:
            for intento in range(len(ESPERAS_503)):
                if limite is not None and self.ahora() > limite:
                    return None, None, "sin tiempo en esta pasada (" + motivo + ")"
                try:
                    r = self._con_rotacion(modelo, body)
                except urllib.error.HTTPError as e:
                    motivo = f"{modelo}: HTTP {e.code}"
                    if e.code in (500, 502, 503, 504) and intento < len(ESPERAS_503) - 1:
                        self.dormir(ESPERAS_503[intento]); continue
                    break          # 429 en todas las claves, 404, 400, 503 persistente: siguiente modelo
                except RuntimeError as e:
                    return None, None, str(e)
                except Exception as e:     # red / timeout
                    motivo = f"{modelo}: {type(e).__name__}"
                    self.http[(modelo, type(e).__name__)] += 1
                    if intento < len(ESPERAS_503) - 1:
                        self.dormir(ESPERAS_503[intento]); continue
                    break
                datos, falla = extraer_veredicto(r)
                if datos is not None:
                    self.ultimo = modelo
                    self.respondieron[modelo] += 1
                    return datos, modelo, ""
                motivo = f"{modelo}: {falla}"
                break
        return None, None, motivo


def extraer_veredicto(r):
    """(dict, None) o (None, motivo)."""
    if (r.get("promptFeedback") or {}).get("blockReason"):
        return None, "bloqueado por Gemini: " + str(r["promptFeedback"]["blockReason"])
    cands = r.get("candidates") or []
    if not cands:
        return None, "sin candidatos"
    c = cands[0]
    texto = "".join(p.get("text", "") for p in (c.get("content") or {}).get("parts", []) if not p.get("thought"))
    if not texto.strip():
        return None, "respuesta vacía (finishReason=%s)" % c.get("finishReason")
    texto = re.sub(r"^```(?:json)?|```$", "", texto.strip(), flags=re.M).strip()
    try:
        d = json.loads(texto)
    except ValueError:
        try:
            d = json.JSONDecoder().raw_decode(texto[texto.find("{"):])[0]
        except ValueError:
            return None, "JSON inválido"
    if isinstance(d, list) and d and isinstance(d[0], dict):
        d = d[0]
    if not isinstance(d, dict) or "nota" not in d or "aprobado" not in d:
        return None, "JSON sin «nota»/«aprobado»"
    try:
        d["nota"] = int(round(float(d["nota"])))
    except (TypeError, ValueError):
        return None, "nota no numérica"
    d["aprobado"] = d["aprobado"] is True or str(d["aprobado"]).strip().lower() in ("true", "si", "sí")
    return d, None


# ---------------------------------------------------------------------------------------------------- una pieza
def _rechazo_mecanico(motivos):
    return {"aprobado": False, "nota": NOTA_RECHAZO_MECANICO, "motivos": list(motivos),
            "como_arreglarlo": "CREADOR: corregir lo mecánico indicado en motivos (audio/voz, duración, texto del post o campos v7) y volver a render; "
                               "veredicto del respaldo por reglas en código, sin LLM."}


def _escribir(pid, pdir, post, datos, extra=None):
    datos = dict(datos)
    datos["fecha"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    datos["revisor"] = REVISOR
    if post.get("renderizado"):
        datos["render"] = post["renderizado"]
    if extra:
        datos.update(extra)
    CA._escribir_json_atomico(os.path.join(pdir, "calidad.json"), datos)
    CA._guardar_en_stash(pid, datos, post.get("video_externo"))
    return datos


def evaluar_pieza(cliente, sistema, pid, inspeccionar=None, limite=None):
    """Mismo formato de resultado que `calidad_api.evaluar_pieza`: {"pid", "escrito", "nota", "aprobado", "resumen"}. Sin veredicto → escrito=False."""
    inspeccionar = inspeccionar or CA.inspeccionar_video
    pdir = os.path.join(CA.COLA, pid)
    post = CA._leer_json(os.path.join(pdir, "post.json")) or {}
    cal_anterior = CA._leer_json(os.path.join(pdir, "calidad.json"))
    guion = CA._leer_json(os.path.join(pdir, "guion.json")) or CA._leer_json(os.path.join(pdir, "spec.json"))
    control = CA.control_audio_rehecho(post, CA._leer_json(os.path.join(pdir, "control_audio.json")))   # 19/12/2026
    eps = CA._leer_json(os.path.join(pdir, "eps.json"))
    res = {"pid": pid, "escrito": False, "resumen": "", "respaldo": True}

    def escribir(datos, resumen_extra=""):
        d = _escribir(pid, pdir, post, datos, {"respaldo": {"modelo": resumen_extra}} if resumen_extra else None)
        res.update(escrito=True, nota=d.get("nota"), aprobado=d.get("aprobado"),
                   resumen=(d.get("comentario") or "; ".join(d.get("motivos", [])))[:300])
        return res

    # 1) mecánico sin vídeo y sin LLM
    m = reglas_texto(pid, post, guion, eps, control)
    if m:
        return escribir(_rechazo_mecanico(m))
    # 2) vídeo (si no se puede, no hay veredicto: nunca se aprueba a ciegas)
    try:
        datos_video, fotos = inspeccionar(pid, post)
    except Exception as e:
        res["resumen"] = "sin veredicto: vídeo no disponible (%s)" % GC.redactar(str(e))[:160]
        return res
    m = reglas_video(pid, post, datos_video, guion)
    if m:
        return escribir(_rechazo_mecanico(m))
    # 3) Gemini con el mismo prompt, contexto y reglas V7/V8 que Anthropic
    ctx = CA._bloque_contexto(pid, post, cal_anterior, guion, control, eps)
    ctx = re.split(r"\nLlama a `inspeccionar_video`", ctx)[0]
    partes = [{"text": ctx}, {"text": "RESULTADO de inspeccionar_video:\n" + json.dumps(datos_video, ensure_ascii=False)}]
    for fo in fotos:
        partes.append({"text": f"Fotograma t={fo['t']}s"})
        partes.append({"inline_data": {"mime_type": "image/jpeg", "data": fo["b64"]}})
    ref = CA._logo_referencia()
    if ref:
        partes.append({"text": "REFERENCIA (no es un fotograma del vídeo): logo oficial 2026 de Neogest Lab, el VÁLIDO."})
        partes.append({"inline_data": {"mime_type": "image/png", "data": ref}})
    partes.append({"text": CIERRE_PETICION})
    datos, modelo, falla = cliente.evaluar(sistema, partes, limite)
    if datos is None:
        res["resumen"] = "sin veredicto de Gemini (se reintenta en la pasada siguiente): " + falla[:200]
        return res
    datos["motivos"] = CA._lista_motivos(datos.get("motivos"))
    if datos["aprobado"] and datos["nota"] < 90:
        datos["aprobado"] = False
    if CA._es_jambo(pid, post):
        faltas = vg.comprobaciones_pieza(guion, eps, post)
        accion, datos, _ = vg.politica_version(datos, guion, faltas, 99)
        accion, datos, _ = CA.politica_risa(datos, guion, 99)
    if not datos["aprobado"] and not str(datos.get("como_arreglarlo") or "").strip():
        datos["como_arreglarlo"] = "CREADOR: corregir los motivos indicados (veredicto del respaldo con Gemini)."
    if not datos["aprobado"] and not datos["motivos"]:
        datos["motivos"] = ["Gemini no aprueba la pieza (sin motivos concretos); rechazada por precaución"]
    return escribir(datos, modelo)


def evaluar_lote(pids, cliente=None, inspeccionar=None, dormir=time.sleep, presupuesto_s=None):
    """Evalúa `pids` (ya recortados a CALIDAD_MAX_PIEZAS por el llamador) de uno en uno, con una pausa corta. Devuelve los resultados en orden."""
    cliente = cliente or ClienteGemini()
    sistema = CA._sistema()
    corte = time.monotonic() + (CA.PRESUPUESTO_S if presupuesto_s is None else presupuesto_s)
    out = []
    for i, pid in enumerate(pids):
        if time.monotonic() > corte:
            out.append({"pid": pid, "escrito": False, "resumen": "sin tiempo en esta pasada: se reintenta en la siguiente", "respaldo": True})
            continue
        if not cliente.hay_claves():
            out.append({"pid": pid, "escrito": False, "resumen": "sin veredicto: no hay GEMINI_API_KEY (huecos 1-3)", "respaldo": True})
            continue
        try:
            out.append(evaluar_pieza(cliente, sistema, pid, inspeccionar, limite=time.monotonic() + PRESUPUESTO_PIEZA_S))
        except Exception as e:
            out.append({"pid": pid, "escrito": False, "resumen": "error en el respaldo: " + GC.redactar(str(e))[:200], "respaldo": True})
        if i < len(pids) - 1:
            dormir(PAUSA_S)
    return out


# ---------------------------------------------------------------------------------------------------- avisos (registro.log y pendiente_usuario.md, vía stash)
def anotar_aviso(motivo, stash=None, ahora=None):
    """Deja en el stash de Calidad las dos líneas que `calidad_api.guardar()` sube a main: AVISO en registro.log y UNA al día en pendiente_usuario.md."""
    stash = stash or CA.STASH
    ahora = ahora or datetime.datetime.now(datetime.timezone.utc)
    motivo = " ".join(GC.redactar(str(motivo)).split())[:220]
    os.makedirs(stash, exist_ok=True)
    with open(os.path.join(stash, "registro.txt"), "w", encoding="utf-8") as f:
        f.write(f"{ahora:%Y-%m-%d %H:%M UTC}  AVISO CALIDAD: Anthropic no disponible ({motivo}); evaluando con el respaldo de Gemini\n")
    with open(os.path.join(stash, "pendiente.txt"), "w", encoding="utf-8") as f:
        f.write(f"- Calidad en respaldo Gemini ({ahora:%d/%m/%Y}): revisar saldo/clave de Anthropic.\n")
