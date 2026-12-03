#!/usr/bin/env python3
"""Calidad vía API directa de Anthropic (piloto, orden del dueño 16/11/2026: "todo lo que se
pueda usar con la API y no gastar tokens, se hace"), siguiendo el mismo patrón que
`herramientas/supervisor_api.py` para el rol Supervisor.

Sustituye, para este rol, la tarea programada de Claude Code (gasta límite semanal del plan
Max) por una llamada directa a la API de Anthropic con tool use real (gasta créditos de pago
por uso, separados del plan Max). Mismo rol, mismo horario (11:41 y 17:41 Madrid), mismo
criterio (`equipo/estandar_calidad.md` v9 y `equipo/roles/calidad.md`).

Alcance de este piloto v1 (deliberadamente reducido, como hizo Supervisor):
  - SÍ: para cada pieza de cola/ renderizada sin calidad.json o con uno anterior a su render,
    descarga el vídeo (asset de la release "cola" o video_externo), ffprobe + silencedetect +
    una medida de LUFS/pico + 3 fotogramas, y deja que el modelo (Sonnet, con tool use) decida
    aprobado/rechazado y escriba calidad.json con el mismo formato que usa Calidad hoy.
  - NO todavía: no lee `hechos_verificados`/`prohibido_afirmar` de las apps (solo hay
    una caché en equipo/hechos_verificados.json; todo corre en GitHub Actions): para reels de apps, el modelo solo contrasta con las
    fuentes que el propio post.json ya cita (_fuentes/_comprobado) y, si no puede verificar
    una cifra, dejarlo anotado en vez de aprobar. No relanza `ciclo.yml` ni mueve `cuando`
    (eso lo sigue haciendo Calidad en Claude Code hasta validar varias pasadas sin fallos).
  - Límite de piezas por pasada (MAX_PIEZAS) para acotar coste y tiempo de cada ejecución.

Variables de entorno: ANTHROPIC_API_KEY (secreto del repo). Usa `gh` (GITHUB_TOKEN) para leer
la release "cola" — ya autenticado dentro de GitHub Actions.
Uso: python3 herramientas/calidad_api.py
"""
import base64
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import random
import tempfile
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import version_guion as vg   # criterio único v7/antiguo (compartido con autocritica_gemini.py)
COLA = os.path.join(RAIZ, "cola")
TABLON = os.path.join(RAIZ, "equipo", "tablon.md")
ROL = os.path.join(RAIZ, "equipo", "roles", "calidad.md")
ESTANDAR = os.path.join(RAIZ, "equipo", "estandar_calidad.md")
LECCIONES = os.path.join(RAIZ, "equipo", "lecciones_calidad.md")
DIRECTIVA = os.path.join(RAIZ, "equipo", "DIRECTIVA_VIGENTE.md")

MODELO = "claude-sonnet-5"
RELEASE = "cola"
REPO = os.environ.get("GITHUB_REPOSITORY", "Deisputnik/neogestlab-redes")
# 29/11/2026 (render paralelo de 8-10 episodios): las piezas de una pasada se evalúan EN PARALELO (mismo prompt, misma nota
# mínima 90, mismas comprobaciones; solo cambia que van varias a la vez). Cuesta lo mismo por pieza.
MAX_PIEZAS = int(os.environ.get("CALIDAD_MAX_PIEZAS", "12"))      # tope de piezas evaluadas por pasada
HILOS = max(1, min(6, int(os.environ.get("CALIDAD_HILOS", "5"))))  # evaluaciones simultáneas (1-6; límites de tasa y CPU del runner)
MAX_TURNOS = 6          # tope de turnos de tool-use por pieza
# Presupuesto de tiempo: el job tiene timeout de 15 min y hay que dejar margen para instalar y guardar. Pasado el presupuesto
# no se EMPIEZA ninguna pieza más (quedan para la siguiente pasada); las ya empezadas pueden seguir hasta el límite duro.
PRESUPUESTO_S = float(os.environ.get("CALIDAD_PRESUPUESTO_S", str(10 * 60)))
GRACIA_S = float(os.environ.get("CALIDAD_GRACIA_S", str(150)))    # tras el presupuesto, tiempo máximo para terminar las ya empezadas
REINTENTOS_API = int(os.environ.get("CALIDAD_REINTENTOS_API", "6"))
STASH = os.environ.get("CALIDAD_STASH") or os.path.join(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir(), "calidad_stash")
_CERROJO = threading.Lock()


def _leer(ruta):
    if not os.path.exists(ruta):
        return ""
    with open(ruta, encoding="utf-8") as f:
        return f.read()


def _leer_json(ruta):
    if not os.path.isfile(ruta):
        return None
    try:
        return json.load(open(ruta, encoding="utf-8"))
    except Exception:
        return None


def _fecha_ok(fecha_texto, referencia_texto):
    """True si `fecha_texto` (calidad.json) es posterior o igual a `referencia_texto`
    (renderizado). Si no se puede comparar, se considera caducado (False) para forzar revisión."""
    try:
        f = datetime.datetime.fromisoformat(fecha_texto.replace("Z", "+00:00"))
        r = datetime.datetime.fromisoformat(referencia_texto.replace("Z", "+00:00"))
        return f >= r
    except Exception:
        return False


def _recortes_activos():
    try:
        sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
        import recortes
        return recortes.publicacion_permitida()
    except Exception:
        return False


def piezas_pendientes():
    """Determinista (sin API): qué carpetas de cola/ están renderizadas y necesitan
    calidad.json nuevo (igual que el punto 1 de 'Qué se revisa en cada pasada' de roles/calidad.md)."""
    pendientes, al_dia, sin_render = [], [], []
    orden = {}
    if not os.path.isdir(COLA):
        return pendientes, al_dia, sin_render
    for pid in sorted(os.listdir(COLA)):
        pdir = os.path.join(COLA, pid)
        post = _leer_json(os.path.join(pdir, "post.json"))
        if not post:
            continue
        if post.get("tipo") == "recorte" and not _recortes_activos():
            continue   # recortes apagados (equipo/control/recortes.json): no se evalúan ni gastan créditos de API
        renderizado = post.get("renderizado")
        tiene_render = bool(renderizado) or bool(post.get("video_externo"))
        if os.path.exists(os.path.join(pdir, "eps.json")) or os.path.exists(os.path.join(pdir, "spec.json")):
            # 29/11/2026: El Jambo y las piezas con spec solo tienen vídeo real cuando hay video_externo (o ya se masterizó)
            tiene_render = bool(post.get("video_externo") or post.get("_video_externo_usado"))
        if not tiene_render:
            sin_render.append(pid)
            continue
        cal = _leer_json(os.path.join(pdir, "calidad.json"))
        if cal and cal.get("aprobado_por") == "dueño":
            al_dia.append(pid)  # visto bueno del dueño: no se reevalúa (roles/calidad.md)
            continue
        ref = renderizado if isinstance(renderizado, str) else None
        if cal and vg.rechazo_v_obsoleto(pid, post, _leer_json(os.path.join(pdir, "guion.json")), cal):
            pendientes.append(pid)   # 1/12/2026: rechazo por V1-V7 de un guion ANTIGUO (anterior a la biblia v7): ya no vale, se reevalúa
            orden[pid] = _clave_orden(pid, post)
            continue
        if cal and cal.get("fecha") and (ref is None or _fecha_ok(cal["fecha"], ref)):
            al_dia.append(pid)
            continue
        pendientes.append(pid)
        orden[pid] = _clave_orden(pid, post)
    pendientes.sort(key=lambda x: orden[x])
    return pendientes, al_dia, sin_render


def _clave_orden(pid, post):
    """Cola de Calidad (29/11/2026): primero lo que YA tiene video_externo (vídeo real subido) y después lo demás; dentro de
    cada grupo, la hora de salida (`cuando`) más próxima primero; sin `cuando`, al final; empate por nombre."""
    try:
        t = datetime.datetime.fromisoformat(str(post.get("cuando")).replace("Z", "+00:00"))
        if t.tzinfo is None:
            t = t.replace(tzinfo=datetime.timezone.utc)
        t = t.timestamp()
    except Exception:
        t = float("inf")
    return (0 if post.get("video_externo") else 1, t, pid)


# ---------------------------------------------------------------- vídeo: descarga e inspección

def _gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args[:2])}: {r.stderr.strip()[-400:]}")
    return r.stdout


def descargar_video(pid, post, destino):
    url = post.get("video_externo")
    if url:
        req = urllib.request.Request(url, headers={"User-Agent": "calidad-api/1.0"})
        with urllib.request.urlopen(req, timeout=180) as resp, open(destino, "wb") as f:
            shutil.copyfileobj(resp, f)
        return "video_externo"
    nombre = post.get("asset")
    if not nombre:
        raise RuntimeError("post.json no tiene 'asset' ni 'video_externo': nada que descargar")
    aid = _gh("api", f"repos/{REPO}/releases/tags/{RELEASE}",
               "--jq", f'.assets[] | select(.name=="{nombre}") | .id').strip()
    if not aid:
        raise RuntimeError(f"no encuentro el asset {nombre} en la release {RELEASE}")
    salida = subprocess.run(
        ["gh", "api", "-H", "Accept: application/octet-stream",
         f"repos/{REPO}/releases/assets/{aid}"],
        capture_output=True, timeout=180)
    if salida.returncode != 0:
        raise RuntimeError(f"descarga del asset {nombre}: {salida.stderr.decode()[-400:]}")
    with open(destino, "wb") as f:
        f.write(salida.stdout)
    return "asset"


def _ffprobe(video):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration:stream=width,height,codec_name,codec_type",
         "-of", "json", video], capture_output=True, text=True, timeout=60)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {"error": r.stderr.strip()[-300:]}


def _silencios(video, umbral="-45dB", minimo=0.5):
    r = subprocess.run(
        ["ffmpeg", "-i", video, "-af", f"silencedetect=noise={umbral}:d={minimo}",
         "-f", "null", "-"], capture_output=True, text=True, timeout=90)
    tramos, inicio = [], None
    for linea in r.stderr.splitlines():
        m1 = re.search(r"silence_start:\s*([\d.]+)", linea)
        m2 = re.search(r"silence_end:\s*([\d.]+)\s*\|\s*silence_duration:\s*([\d.]+)", linea)
        if m1:
            inicio = float(m1.group(1))
        if m2 and inicio is not None:
            tramos.append({"inicio_s": round(inicio, 2), "fin_s": round(float(m2.group(1)), 2),
                           "duracion_s": round(float(m2.group(2)), 2)})
            inicio = None
    return tramos


def _lufs_pico(video):
    r = subprocess.run(
        ["ffmpeg", "-i", video, "-af", "loudnorm=I=-14:TP=-1:print_format=json",
         "-f", "null", "-"], capture_output=True, text=True, timeout=90)
    bloque = r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1]
    try:
        m = json.loads(bloque)
        return {"lufs_medido": float(m.get("input_i", "nan")),
                "pico_real_medido_db": float(m.get("input_tp", "nan"))}
    except Exception:
        return {"error": "no se pudo medir LUFS/pico"}


LOGO_REFERENCIA = os.path.join(RAIZ, "equipo", "perfil_kit", "logo_neogest_lab_oficial.png")


def _logo_referencia():
    """Logo oficial 2026 en base64 (PNG), para que el modelo compare la marca con el original y no de memoria."""
    try:
        with open(LOGO_REFERENCIA, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except OSError:
        return None


def _fotogramas(video, duracion):
    out = []
    if not duracion or duracion <= 0:
        instantes = [0.5]
    else:
        # 21/11/2026 (cuellos de botella): 6 fotogramas y SIEMPRE el último; con 3 (8 %, 50 %, 90 %) nunca se veía la
        # tarjeta de cierre y el bloqueo 11 (isotipo 2026) se rechazaba «sin poder verificar» (329).
        instantes = sorted({round(min(0.3, duracion / 10), 2)} | {round(duracion * f, 2) for f in (0.25, 0.5, 0.75)}
                           | {round(max(0.0, duracion - 1.2), 2), round(max(0.0, duracion - 0.25), 2)}
                           # 23/11/2026: y uno ~4 s antes del final: en las promos es el plano con la frase de cierre («Pide tu
                           # prueba gratuita…»), que va justo antes de la tarjeta del logo y con 6 fotogramas no se veía (801, 802).
                           | {round(max(0.0, duracion - 4.0), 2)})
    with tempfile.TemporaryDirectory() as tmp:
        for i, t in enumerate(instantes):
            jpg = os.path.join(tmp, f"f{i}.jpg")
            subprocess.run(["ffmpeg", "-y", "-ss", str(t), "-i", video, "-frames:v", "1",
                             "-vf", "scale=480:-1", "-q:v", "4", jpg],
                            capture_output=True, timeout=60)
            if os.path.isfile(jpg):
                with open(jpg, "rb") as f:
                    out.append({"t": t, "b64": base64.b64encode(f.read()).decode()})
    return out


def inspeccionar_video(pid, post):
    with tempfile.TemporaryDirectory() as tmp:
        video = os.path.join(tmp, "pieza.mp4")
        origen = descargar_video(pid, post, video)
        info = _ffprobe(video)
        duracion = None
        try:
            duracion = float(info.get("format", {}).get("duration"))
        except Exception:
            pass
        datos = {
            "origen": origen,
            "ffprobe": info,
            "duracion_s": duracion,
            "silencios": _silencios(video),
            "audio": _lufs_pico(video),
        }
        fotos = _fotogramas(video, duracion)
    return datos, fotos


# ---------------------------------------------------------------- Anthropic (tool use)

HERRAMIENTAS = [
    {
        "name": "inspeccionar_video",
        "description": ("Descarga el mp4 de la pieza indicada (asset de la release «cola» o "
                         "video_externo de su post.json), y devuelve ffprobe (resolución, "
                         "duración), silencedetect a -45 dB, una medida de LUFS/pico real "
                         "(loudnorm) y 6 fotogramas (segundo 0, 25 %, 50 %, 75 % y los dos últimos, con la tarjeta de cierre) como imágenes. "
                         "Úsala una vez por pieza; no hace falta más de una llamada."),
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "escribir_calidad",
        "description": ("Escribe el calidad.json final de la pieza (sustituye cualquier "
                         "versión anterior). Debe seguir el formato de equipo/roles/calidad.md: "
                         "si aprobado=true, nota debe ser >= 90."),
        "input_schema": {
            "type": "object",
            "properties": {
                "aprobado": {"type": "boolean"},
                "nota": {"type": "integer"},
                "motivos": {"type": "array", "items": {"type": "string"},
                            "description": "obligatorio si aprobado=false"},
                "como_arreglarlo": {"type": "string"},
                "comentario": {"type": "string", "description": "si aprobado=true"},
            },
            "required": ["aprobado", "nota"],
        },
    },
]


def _lista_motivos(m):
    """29/11/2026: el modelo a veces devuelve «motivos» como TEXTO (un array JSON serializado o un párrafo) en vez de lista; con un
    str, "; ".join() lo separaba letra a letra (708 en atascos.md). Siempre se guarda y se usa como lista de cadenas."""
    if m is None or m == "":
        return []
    if isinstance(m, str):
        t = m.strip()
        if t.startswith("["):
            try:
                m = json.JSONDecoder().raw_decode(t)[0]   # tolera basura detrás del array (p. ej. «], "como_arreglarlo": …»)
            except ValueError:
                m = [t]
        else:
            m = [t]
    if not isinstance(m, (list, tuple)):
        m = [m]
    return [str(x).strip() for x in m if str(x).strip()]


# 30/11/2026 (recortes de El Jambo, herramientas/recortes.py): un recorte NO es un episodio. Este bloque va en el contexto de las piezas de
# tipo «recorte» y manda sobre las reglas de episodio (duración 45-70 s, remate, promo final de 3 s...).
BLOQUE_RECORTE = (
    "ESTA PIEZA ES UN RECORTE (post.json → tipo «recorte»; recorte.json = tramo elegido), NO UN EPISODIO. Es un tramo de 15-25 s de un episodio "
    "de El Jambo ya publicado y aprobado, cortado de su vídeo final con ffmpeg (sin voces nuevas). Por tanto NO apliques: duración de 45-70 s, "
    "apertura en frío con el título fijo del episodio, remate de Neo + enseñanza ni promo de 3 s al final (cierre = tarjeta corta). SÍ exige, y "
    "rechaza si falla: (1) 15-25 s en total y 1080x1920; (2) audio a −14 LUFS (±1) y pico real ≤ −1 dBFS, sin silencios largos; (3) el primer "
    "fotograma ya lleva gancho en pantalla (texto grande) o la escena del lío con el título; (4) el vídeo NO empieza ni acaba cortando una palabra a "
    "media frase (el corte se hizo en el silencio entre réplicas: compara con las escenas y sus tiempos de recorte.json); (5) cierra con la tarjeta corta de marca: logo oficial 2026, «By "
    "Neogest Lab» y la llamada «Episodio completo en el perfil», sin URL en pantalla; (6) el texto del post (3 líneas + 3-5 hashtags + «Pide tu "
    "prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso» + aviso de IA + música) dice «Episodio completo en el perfil», sin la "
    "palabra «moraleja», sin «comenta X y te envío» y sin repetir otro texto; (7) título de YouTube ≤ 45 caracteres antes de « #Shorts» (cuenta cada carácter como 1, sin inventar «unidades de YouTube»; el generador ya lo valida y no lleva emoji; si lleva emoji o pasa de 45 es rechazo solo de texto); (8) humor "
    "negro, vocabulario de barrio y voces de los personajes tal cual salen en el episodio (no se cambian). Un recorte con la gracia o el sentido "
    "rotos al sacarlo de contexto (golpe sin preparación) es nota < 90. El listón de 90 se mantiene.\n\n"
)


def _es_jambo(pid, post):
    """Episodio de El Jambo con guion.json (sin él no hay base para decidir la versión: se evalúa como hasta ahora)."""
    return vg.es_episodio_jambo(pid, post) and os.path.isfile(os.path.join(COLA, pid, "guion.json"))


def _bloque_version(pid, post, guion, eps):
    """1/12/2026: qué versión de guion es la pieza y qué exige por ello. Solo para episodios de El Jambo (no recortes ni promos)."""
    if not _es_jambo(pid, post):
        return ""
    gen = vg.fecha_generado(guion)
    if vg.es_v7(guion):
        faltas = vg.comprobaciones_pieza(guion, eps, post)
        g = guion if isinstance(guion, dict) else {}
        resumen = {k: g.get(k) for k in ("capitulo", "titulo_capitulo", "caso_real", "pregunta_existencial", "avance_siguiente", "gancho_favorito", "coletillas")}
        resumen["escenas_con_risa_true"] = [i + 1 for i, e in enumerate(g.get("escenas") or []) if e.get("risa") is True]
        return ("VERSIÓN DEL GUION: v7 (biblia v7; generado %s, desde el corte %s). Los bloqueos V1-V7 de equipo/estandar_calidad.md SON BLOQUEANTES.\n"
                "Comprobación mecánica determinista (no la discutas): %s\nCampos v7 del guion (completos, el guion de abajo puede ir recortado):\n```json\n%s\n```\n\n") % (
            gen, vg.V7_CORTE, ("FALTAN → " + " | ".join(faltas) + ". Con esto la pieza NO puede aprobarse (nota ≤ 89)." if faltas else "todo presente."),
            json.dumps(resumen, ensure_ascii=False, indent=1))
    return ("VERSIÓN DEL GUION: ANTIGUO (generado %s, anterior al corte v7 %s; sin campos de la biblia v7). Los bloqueos V1-V7 NO SE APLICAN a esta pieza: "
            "NO la rechaces ni bajes nota por falta de caso_id/_fuentes de caso real, pregunta existencial final, risa:true, capitulo/titulo_capitulo, "
            "gancho_favorito ni por la coletilla antigua de Jambo. Evalúa con el estándar anterior (v10 + FORMATO VIGENTE): todo lo demás sigue igual de "
            "estricto (audio pico ≤ −1 dBFS y −14 LUFS, 45-70 s, apertura en frío, marca, humor, voces, texto del post, moraleja prohibida en voz, "
            "nota mínima 90). No cites V1-V7 ni «biblia v7» en motivos ni en como_arreglarlo.\n\n") % (gen, vg.V7_CORTE)


def _bloque_contexto(pid, post, cal_anterior, guion, control_audio, eps=None):
    # 26/11/2026: antes se pasaba un resumen de 12 campos SIN motor_voz/_voz_nota/voces/motor, y el prompt exige comprobar
    # motor_voz: toda promo de app salía rechazada por «falta motor_voz» aunque el campo estuviera (805, 806, 109, 110).
    # Ahora va el post.json entero (salvo campos de servicio largos), así Calidad ve lo mismo que el Creador entregó.
    resumen_post = {k: v for k, v in post.items() if k not in ("_master_ciclo",)}
    extra = ""
    if post.get("tipo") == "recorte":
        rec = _leer_json(os.path.join(COLA, pid, "recorte.json")) or {}
        extra = BLOQUE_RECORTE + "recorte.json (tramo, tiempos, texto de las escenas y medidas del generador):\n```json\n" + json.dumps(rec, ensure_ascii=False, indent=1)[:3500] + "\n```\n\n"
    if _es_jambo(pid, post) and not vg.es_v7(guion) and isinstance(cal_anterior, dict) and vg.motivos_v(cal_anterior.get("motivos")):
        cal_anterior = {**cal_anterior, "motivos": [m for m in cal_anterior["motivos"] if m not in vg.motivos_v(cal_anterior["motivos"])],
                        "_nota": "motivos V1-V7 retirados: no aplican a un guion antiguo; reevalúa de cero"}
        cal_anterior.pop("como_arreglarlo", None)
    extra = _bloque_version(pid, post, guion, eps) + extra
    return (
        extra + f"Pieza: {pid}\n\npost.json (resumen):\n```json\n"
        + json.dumps(resumen_post, ensure_ascii=False, indent=1)
        + "\n```\ncalidad.json anterior (si lo había):\n```json\n"
        + json.dumps(cal_anterior, ensure_ascii=False, indent=1)
        + "\n```\nguion.json o spec (resumen, puede faltar):\n```json\n"
        + json.dumps(guion, ensure_ascii=False, indent=1)[:4000]
        + "\n```\ncontrol_audio.json de Actions (whisper contra guion, ya generado por el ciclo):\n```json\n"
        + json.dumps(control_audio, ensure_ascii=False, indent=1)
        + "\n```\nLlama a `inspeccionar_video` para ver el vídeo y después a `escribir_calidad` "
          "con tu decisión final. Si algo te lo impide (vídeo no descargable, formato raro), "
          "dilo en un texto final en vez de inventar una nota."
    )


class PresupuestoAgotado(Exception):
    pass


def _es_reintentable(e):
    estado = getattr(e, "status_code", None)
    if estado in (408, 409, 429, 500, 502, 503, 504, 529):
        return True
    return type(e).__name__ in ("RateLimitError", "InternalServerError", "APIConnectionError", "APITimeoutError", "OverloadedError")


def _crear_mensaje(cliente, limite_duro=None, **kw):
    """messages.create con reintentos y backoff exponencial (con jitter) ante 429/529/5xx y fallos de red, respetando
    `retry-after` si llega. No reintenta pasado el límite duro de tiempo."""
    for intento in range(REINTENTOS_API + 1):
        if limite_duro is not None and time.monotonic() > limite_duro:
            raise PresupuestoAgotado("presupuesto de tiempo agotado")
        try:
            return cliente.messages.create(**kw)
        except Exception as e:
            if intento >= REINTENTOS_API or not _es_reintentable(e):
                raise
            espera = min(60.0, 2.0 * (2 ** intento)) * (0.75 + random.random() / 2)
            try:
                ra = float(getattr(getattr(e, "response", None), "headers", {}).get("retry-after"))
                espera = max(espera, min(ra, 60.0))
            except (TypeError, ValueError, AttributeError):
                pass
            if limite_duro is not None and time.monotonic() + espera > limite_duro:
                raise
            print(f"  API {getattr(e, 'status_code', type(e).__name__)}: reintento {intento + 1}/{REINTENTOS_API} en {espera:.0f}s", flush=True)
            time.sleep(espera)


def _escribir_json_atomico(ruta, datos):
    tmp = ruta + f".tmp{os.getpid()}_{threading.get_ident()}"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    os.replace(tmp, ruta)


def _guardar_en_stash(pid, datos, video):
    """Copia aparte del calidad.json (y del vídeo evaluado) para reaplicarlo sobre main si el push choca (subcomando `guardar`)."""
    os.makedirs(os.path.join(STASH, "piezas"), exist_ok=True)
    _escribir_json_atomico(os.path.join(STASH, "piezas", pid + ".json"), {"calidad": datos, "video_externo": video})


def evaluar_pieza(cliente, sistema, pid, limite_duro=None):
    pdir = os.path.join(COLA, pid)
    post = _leer_json(os.path.join(pdir, "post.json")) or {}
    cal_anterior = _leer_json(os.path.join(pdir, "calidad.json"))
    guion = _leer_json(os.path.join(pdir, "guion.json")) or _leer_json(os.path.join(pdir, "spec.json"))
    control_audio = _leer_json(os.path.join(pdir, "control_audio.json"))
    eps = _leer_json(os.path.join(pdir, "eps.json"))
    jambo = _es_jambo(pid, post)
    faltas = vg.comprobaciones_pieza(guion, eps, post) if jambo else []
    intentos_version = 0

    mensajes = [{"role": "user", "content": _bloque_contexto(pid, post, cal_anterior, guion, control_audio, eps)}]
    resultado = {"pid": pid, "escrito": False, "resumen": ""}

    for _ in range(MAX_TURNOS):
        resp = _crear_mensaje(
            cliente, limite_duro, model=MODELO, max_tokens=2000, system=sistema, tools=HERRAMIENTAS,
            thinking={"type": "disabled"}, messages=mensajes,
        )
        mensajes.append({"role": "assistant", "content": resp.content})
        llamadas = [b for b in resp.content if getattr(b, "type", None) == "tool_use"]
        if not llamadas:
            textos = [b.text for b in resp.content if getattr(b, "type", None) == "text"]
            resultado["resumen"] = "\n".join(textos).strip()[:500]
            break

        bloques_resultado = []
        for llamada in llamadas:
            if llamada.name == "inspeccionar_video":
                try:
                    datos, fotos = inspeccionar_video(pid, post)
                    contenido = [{"type": "text", "text": json.dumps(datos, ensure_ascii=False)}]
                    for foto in fotos:
                        contenido.append({"type": "text", "text": f"Fotograma t={foto['t']}s"})
                        contenido.append({"type": "image", "source": {
                            "type": "base64", "media_type": "image/jpeg", "data": foto["b64"]}})
                    ref = _logo_referencia()
                    if ref:
                        contenido.append({"type": "text", "text": "REFERENCIA (no es un fotograma del vídeo): logo oficial 2026 de "
                                          "Neogest Lab, el VÁLIDO. Si la insignia o la tarjeta de cierre coinciden con él, la marca es correcta."})
                        contenido.append({"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": ref}})
                    bloques_resultado.append({"type": "tool_result", "tool_use_id": llamada.id,
                                               "content": contenido})
                except Exception as e:
                    bloques_resultado.append({"type": "tool_result", "tool_use_id": llamada.id,
                                               "content": f"ERROR: {e}", "is_error": True})
            elif llamada.name == "escribir_calidad":
                datos = dict(llamada.input)
                if datos.get("aprobado") and int(datos.get("nota", 0)) < 90:
                    bloques_resultado.append({"type": "tool_result", "tool_use_id": llamada.id,
                                               "content": "ERROR: aprobado=true exige nota >= 90",
                                               "is_error": True})
                    continue
                datos["motivos"] = _lista_motivos(datos.get("motivos"))
                if jambo:   # 1/12/2026: criterio por versión de guion (herramientas/version_guion.py)
                    accion, datos, aviso = vg.politica_version(datos, guion, faltas, intentos_version)
                    if accion == "reintentar":
                        intentos_version += 1
                        bloques_resultado.append({"type": "tool_result", "tool_use_id": llamada.id, "content": aviso, "is_error": True})
                        continue
                    if accion == "omitir":
                        resultado["resumen"] = "no escrito: " + aviso
                        bloques_resultado.append({"type": "tool_result", "tool_use_id": llamada.id, "content": "no escrito"})
                        resultado["omitido"] = True
                        continue
                datos["fecha"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                datos["revisor"] = "Calidad (API)"
                if post.get("renderizado"):
                    datos["render"] = post["renderizado"]
                _escribir_json_atomico(os.path.join(pdir, "calidad.json"), datos)   # cada hilo, SU pieza: nunca el mismo fichero
                _guardar_en_stash(pid, datos, post.get("video_externo"))
                resultado["escrito"] = True
                resultado["nota"] = datos.get("nota")
                resultado["aprobado"] = datos.get("aprobado")
                resultado["resumen"] = (datos.get("comentario") or "; ".join(datos.get("motivos", [])))[:300]
                bloques_resultado.append({"type": "tool_result", "tool_use_id": llamada.id,
                                           "content": "calidad.json escrito"})
            else:
                bloques_resultado.append({"type": "tool_result", "tool_use_id": llamada.id,
                                           "content": "ERROR: herramienta desconocida", "is_error": True})
        mensajes.append({"role": "user", "content": bloques_resultado})
        if resultado["escrito"] or resultado.get("omitido"):
            break
    return resultado


# 22/11/2026 (Coordinación, auditoría): Calidad rechazaba en falso el formato vigente citando órdenes derogadas
# (351: «40,1 s > 20 s»; 353: la foto de la casa con gancho = intro obligatoria). Este bloque va PRIMERO en el prompt y manda
# sobre cualquier duración o ejemplo antiguo que aparezca en estandar_calidad.md o lecciones_calidad.md.
FORMATO_VIGENTE = (
    "FORMATO VIGENTE (manda sobre TODO lo que leas abajo si choca; DIRECTIVA §5, biblia v5.2): los episodios de El Jambo que sabe "
    "(slug con 'jambo', guion con set 'salon') son sitcom de barrio de 45-70 s. Los límites de 20, 25, 30 o 35 s de las órdenes "
    "del 13/11 y 15/11 y el Jambo de oficina de 15-25 s están DERROGADOS: nunca rechaces un episodio de 45-70 s por duración, "
    "y las lecciones antiguas de 502-515 que citan 20 s no valen. Desde el 27/11 noche hay APERTURA EN FRÍO: el vídeo empieza en el lío (escena del gancho con un título grande ≤ 10 palabras "
    "desde el fotograma 0), luego el primer golpe y a continuación 1,6 s de la casa por fuera con el título del capítulo (desde el 04/12/2026; los episodios anteriores la llevan justo tras el gancho y también valen), y termina con el remate de Neo y la promo de 3 s, SIN plano de "
    "casa al cierre. Rechaza el episodio producido desde el 28/11 que abra con la casa o con un texto que no sea la situación; lo "
    "renderizado antes con casa al abrir y cerrar no se rechaza por eso. Evalúa además (orden del dueño 22/11): "
    "todos hablan con vocabulario vulgar/choni de barrio y tacos comunes; Neo es el ÚNICO culto y habla con respeto; los demás MUY mal hablados y muy vulgares (no un taco suelto), Felipe Lotas como cuñado enterado y Jambo Reseco como gorrón caradura (orden del dueño 22/11 noche); humor negro "
    "real; Jambo Reseco presente cuando toque; giro de Neo, enseñanza final (la palabra «moraleja» NO puede decirse ni escribirse, ni en el vídeo ni en el texto del post: si aparece, rechaza) y recuerdo. «illo», «pa» y los tacos que Whisper no transcribe "
    "NO son error de voz. El listón de 90 se mantiene. Cierre fijo del post de Instagram: «Pide tu prueba gratuita: sin tarjeta, sin datos "
    "bancarios y sin compromiso» (en Facebook el enlace va en el primer comentario, no en el texto); el texto del post tiene en la línea 1 la situación con el colectivo, en la 2 a quién mandárselo y en la 3 una pregunta que se contesta con una cifra, 3-5 hashtags, sin el reparto entero ni preguntas de producto como gancho (biblia §11); prohibido cualquier embudo («comenta X y te envío»). Repo vivo: Deisputnik/neogestlab-redes."
)


# 23/11/2026 (orden del dueño: «no quiero fallos ni embudos», «arregla todo»): Calidad rechazaba en falso por la marca.
# 518 (70), 801 (58) y 802 (70) se tumbaron por «logo antiguo» cuando llevan EXACTAMENTE la misma insignia y la misma
# tarjeta de cierre que 517, 519, 107 y 108, aprobadas con 91-93 (comprobado fotograma a fotograma). Lo que el modelo
# llamaba «recuadro oscuro NEOGESTLAB antiguo» es el logo oficial 2026. Este bloque y la imagen de referencia
# (equipo/perfil_kit/logo_neogest_lab_oficial.png, que se adjunta con los fotogramas) fijan qué es válido.
# 1/12/2026 (PR de Calidad por versión de guion): estandar_calidad.md v11 trae los bloques V1-V7 de la biblia v7, pero SOLO valen para
# piezas cuyo guion es v7. Los episodios ya escritos con el guion antiguo se evalúan con el estándar v10 (lo que aprobó 539/541/542).
# El mensaje de cada pieza lleva «VERSIÓN DEL GUION: v7 | ANTIGUO» (herramientas/version_guion.py); aquí va la regla general.
BLOQUE_VERSION_GUION = (
    "VERSIÓN DE GUION (manda sobre los bloques V1-V7 de abajo): cada episodio de El Jambo llega con una línea «VERSIÓN DEL GUION: v7» o «VERSIÓN DEL "
    "GUION: ANTIGUO». Los bloqueos V1-V7 (caso real, pregunta existencial, explicación del golpe, risas marcadas, capítulos, coletilla «Dame algo, por mis "
    "hijos», favorito) son BLOQUEANTES solo en piezas v7. En piezas ANTIGUAS no se exigen ni bajan nota (el guion se escribió y su voz se grabó antes "
    "de la biblia v7: rechazarlo desperdicia la cuota de voz), pero TODO lo demás se aplica igual de estricto: audio pico ≤ −1 dBFS y −14 LUFS, 45-70 s, "
    "apertura en frío, marca y cierre, humor, voces, texto del post, «moraleja» prohibida, nota mínima 90. En piezas v7 la comprobación mecánica del "
    "mensaje es definitiva."
)

MARCA_VIGENTE = (
    "MARCA Y CIERRE VIGENTES (manda sobre lo que leas abajo si choca; DIRECTIVA §4 y §5). LOGO OFICIAL 2026 = recuadro oscuro de "
    "esquinas redondeadas con la «N» hecha de pistas de circuito (azul-turquesa con nodos verdes) encima del rótulo «NEOGESTLAB» "
    "(«NEOGEST» en blanco, «LAB» en turquesa) y, debajo, el lema pequeño «Sistemas Digitales, Automatización e IA a Medida». "
    "Ese conjunto completo ES el logo nuevo y es CORRECTO en sus dos usos: como insignia pequeña arriba a la derecha en todos los "
    "planos, y como tarjeta central del cierre. El isotipo «N» de circuitos puede ir solo o con el rótulo y el lema: las dos formas "
    "cumplen el bloqueo 11. Nunca lo llames «logo antiguo», «recuadro antiguo» ni «cuadrado NEOGESTLAB antiguo». EL ÚNICO LOGO "
    "PROHIBIDO (bloqueo 10) son las letras «NL» en neón, SIN la N de circuitos. Con los fotogramas recibes una imagen de referencia "
    "del logo oficial: compara con ella; si lo que ves coincide, la marca está bien. "
    "TARJETA DE CIERRE del vídeo (DIRECTIVA §5): plano estático de hasta 3 s con el logo 2026, «By Neogest Lab» y el botón «Enlace en "
    "el perfil» (nunca una URL en pantalla). Esa tarjeta es la plantilla vigente: no la rechaces por no llevar escrita la frase de "
    "prueba gratuita; el cierre fijo («Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso», o «Solicita "
    "información gratuita…» en Recepcionista 24h) se exige en el TEXTO del post y suele ir además en el plano anterior a la tarjeta. "
    "RECREACIONES (Recepcionista 24h): el rótulo «Recreación · voces sintéticas» se exige mientras suena la llamada recreada (las voces "
    "del asistente y de quien llama), no en la locución del narrador que la presenta o la cierra. Ves pocos fotogramas sueltos: solo "
    "puedes rechazar por el rótulo si falta en un fotograma en el que claramente se está dentro de la llamada. "
    "COHERENCIA: no rechaces por marca o por cierre una pieza que lleva la misma insignia y la misma tarjeta que otras ya aprobadas. "
    "VOZ DE LAS PROMOS DE APP (orden del dueño 23/11/2026: «en las aplicaciones usamos Eleven siempre»): toda promo, demo o recreación "
    "de una app (cualquier pieza que NO sea un episodio de El Jambo) renderizada desde el 24/11/2026 debe llevar en post.json "
    "\"motor_voz\": \"elevenlabs\". Si pone \"edge\" u otro motor, es bloqueo, salvo que post.json lleve \"_voz_nota\" diciendo que el "
    "presupuesto de ElevenLabs estaba agotado; como_arreglarlo: «CREADOR: rehacer la voz con ElevenLabs (gen_promos.py + render.mjs "
    "--final con el estudio de Actions (render/estudio); ver herramientas/estudio/LEEME.md)». "
    "VOZ DE EL JAMBO (orden del dueño 23/11 22:57, estándar §voces): los episodios llevan \"motor_voz\": \"voz_disenada\" (voces Gemini por "
    "personaje); edge-tts solo vale si post.json lleva \"_voz_nota\" diciendo que el workflow de voces falló o no quedaba cuota. "
    "Antes de rechazar por un campo de post.json o guion.json, búscalo en el JSON que se te da: si está, no es motivo de rechazo."
)


def _lecciones_vigentes():
    """lecciones_calidad.md se genera sola con todos los motivos pasados: se quitan los de duración derogados (20/25/30 s)."""
    txt = _leer(LECCIONES) or ""
    return "\n".join(l for l in txt.split("\n")
                     if not re.search(r"supera los 20 s|más del doble del límite de 20 s|margen de 35 s|15-25 s", l))

def _sistema():
    return (
        "Eres el rol CALIDAD del equipo de redes de Neogest Lab, ejecutado vía API directa "
        "(piloto de créditos, ver cabecera de herramientas/calidad_api.py). Sigue el criterio "
        "de los archivos de abajo. Evalúas UNA pieza por turno de usuario: usa la herramienta "
        "`inspeccionar_video` para ver el vídeo (ffprobe, silencios, LUFS/pico y 7 fotogramas, el último es el cierre) "
        "y después `escribir_calidad` con tu veredicto final (aprobado solo con nota >= 90). "
        "No tienes acceso a hechos_verificados/prohibido_afirmar de Base44 en este piloto: para "
        "reels de apps, contrasta solo con las fuentes que el propio post.json ya cita "
        "(_fuentes/_comprobado); si una cifra o afirmación no tiene fuente citada y no puedes "
        "verificarla, trátala como no verificada (no la aprueba el estándar v9/A3) y dilo en "
        "los motivos, no inventes ni la des por buena. Sé estricto: el mínimo real para publicar "
        "es 90, y si 'suena a IA' el máximo es 89. No relances ciclo.yml ni muevas 'cuando': "
        "eso lo decide otra pasada.\n\n" + FORMATO_VIGENTE + "\n\n" + BLOQUE_VERSION_GUION + "\n\n" + MARCA_VIGENTE
        + "\n\n--- equipo/roles/calidad.md ---\n" + _leer(ROL)
        + "\n\n--- equipo/estandar_calidad.md ---\n" + _leer(ESTANDAR)
        + "\n\n--- equipo/lecciones_calidad.md (motivos de rechazo repetidos) ---\n" + _lecciones_vigentes()
    )


def _linea_tablon(resultados, sin_render_n, al_dia_n):
    ahora = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    if not resultados:
        return (f"{ahora} · Calidad (API) · pasada sin piezas pendientes de evaluar "
                f"({al_dia_n} al día, {sin_render_n} sin render todavía) · nada")
    partes = []
    for r in resultados:
        if r["escrito"]:
            estado = f"aprobada ({r['nota']})" if r["aprobado"] else f"rechazada ({r.get('nota')})"
            partes.append(f"{r['pid']} {estado}: {r['resumen']}")
        else:
            partes.append(f"{r['pid']} SIN calidad.json nuevo ({r['resumen'] or 'sin resumen'})")
    cuerpo = " · ".join(partes)
    return (f"{ahora} · Calidad (API) · evaluadas {len(resultados)} piezas: {cuerpo} · "
            f"Creador/Remasterizador: ver motivos arriba; necesito: nada del dueño")


def evaluar_en_paralelo(cliente, sistema, pids, hilos=None, presupuesto_s=None, gracia_s=None):
    """Evalúa `pids` con hasta `hilos` hilos. Devuelve los resultados en el orden de `pids`, SIN las piezas que no llegaron a
    empezar por falta de tiempo (esas se quedan sin calidad.json y las recoge la siguiente pasada)."""
    hilos = HILOS if hilos is None else hilos
    inicio = time.monotonic()
    corte = inicio + (PRESUPUESTO_S if presupuesto_s is None else presupuesto_s)
    duro = corte + (GRACIA_S if gracia_s is None else gracia_s)

    def tarea(pid):
        if time.monotonic() > corte:
            return None                      # no empezada: queda para la siguiente pasada
        try:
            return evaluar_pieza(cliente, sistema, pid, limite_duro=duro)
        except PresupuestoAgotado:
            return {"pid": pid, "escrito": False, "resumen": "sin tiempo en esta pasada: se reintenta en la siguiente"}
        except Exception as e:
            return {"pid": pid, "escrito": False, "resumen": f"error: {e}"}

    por_pid = {}
    with ThreadPoolExecutor(max_workers=max(1, hilos)) as pool:
        futuros = {pool.submit(tarea, pid): pid for pid in pids}
        for fut in as_completed(futuros):
            r = fut.result()
            if r is not None:
                por_pid[futuros[fut]] = r
    return [por_pid[p] for p in pids if p in por_pid]


def guardar():
    """Subida a main robusta (como aplicar_claves_render.py): las piezas propias de Calidad (cola/<pid>/calidad.json y una línea
    del tablón) se reaplican sobre el estado ACTUAL de main tras `git fetch` + `reset --hard origin/main`, con reintentos. Si el
    vídeo de la pieza cambió en main mientras se evaluaba, ese calidad.json se descarta (valdría para el vídeo viejo)."""
    def git(*a, check=False):
        return subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, text=True, check=check)

    piezas = {}
    d = os.path.join(STASH, "piezas")
    for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        j = _leer_json(os.path.join(d, n))
        if j and j.get("calidad"):
            piezas[n[:-5]] = j
    linea = _leer(os.path.join(STASH, "tablon.txt"))
    if not piezas and not linea:
        print("Calidad (guardar): nada que subir")
        return 0

    def aplicar():
        n = 0
        for pid, j in piezas.items():
            pdir = os.path.join(COLA, pid)
            post = _leer_json(os.path.join(pdir, "post.json"))
            if not post:
                print(f"guardar: {pid} ya no existe en main: se omite")
                continue
            if (post.get("video_externo") or None) != (j.get("video_externo") or None):
                print(f"guardar: {pid} tiene otro vídeo en main que el evaluado: se omite")
                continue
            _escribir_json_atomico(os.path.join(pdir, "calidad.json"), j["calidad"])
            n += 1
        if linea:
            with open(TABLON, "a", encoding="utf-8") as f:
                f.write(linea if linea.endswith("\n") else linea + "\n")
        return n

    git("config", "user.name", "expedientes-bot")
    git("config", "user.email", "expedientes-bot@users.noreply.github.com")
    for intento in range(1, 7):
        aplicar()
        git("add", "equipo/tablon.md", "cola/")
        if git("diff", "--cached", "--quiet").returncode == 0:
            print("Sin cambios que commitear")
            return 0
        git("commit", "-m", "Calidad (API): pasada automática")
        p = git("push", "origin", "HEAD:main")
        if p.returncode == 0:
            print(f"Calidad (guardar): subido en el intento {intento}")
            return 0
        print(f"guardar: push rechazado (intento {intento}): {p.stderr.strip()[-200:]}")
        git("fetch", "origin", "main")
        git("reset", "--hard", "origin/main")     # estado actual de main; se reaplican SOLO las claves de Calidad
        time.sleep(min(20, 2 * intento) + random.random() * 3)
    print("No se pudo subir el resultado de Calidad tras 6 intentos", file=sys.stderr)
    return 1


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "guardar":
        sys.exit(guardar())
    try:
        import anthropic
    except ImportError:
        print("Falta el paquete anthropic (pip install anthropic)", file=sys.stderr)
        sys.exit(1)
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Falta ANTHROPIC_API_KEY en el entorno", file=sys.stderr)
        sys.exit(1)

    shutil.rmtree(STASH, ignore_errors=True)
    pendientes, al_dia, sin_render = piezas_pendientes()
    resultados = []
    if pendientes:
        cliente = anthropic.Anthropic(api_key=api_key, max_retries=0, timeout=240.0)   # los reintentos los hace _crear_mensaje
        resultados = evaluar_en_paralelo(cliente, _sistema(), pendientes[:MAX_PIEZAS])
        if len(pendientes) > len(resultados):
            print(f"Calidad (API): {len(pendientes) - len(resultados)} piezas quedan para la siguiente pasada")

    if not resultados and os.environ.get("CALIDAD_SILENCIOSA"):
        # 21/11/2026: las pasadas horarias que lanza el reloj no ensucian el tablón cuando no hay nada que evaluar
        print(f"Calidad (API): nada pendiente ({len(al_dia)} al día, {len(sin_render)} sin render)")
        return
    linea = _linea_tablon(resultados, len(sin_render), len(al_dia))
    with open(TABLON, "a", encoding="utf-8") as f:
        f.write(linea + "\n")
    os.makedirs(STASH, exist_ok=True)
    with open(os.path.join(STASH, "tablon.txt"), "w", encoding="utf-8") as f:
        f.write(linea + "\n")
    print(linea)


if __name__ == "__main__":
    main()
