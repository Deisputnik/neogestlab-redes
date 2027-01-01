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
MANUAL_HUMOR = os.path.join(RAIZ, "equipo", "manual_humor.md")   # 04/12/2026 (V8): oficio de comedia; fórmula §2 y prueba de la risa §4

# 04/12/2026 (orden del dueño: «no me parecen graciosos ni con enganche»): Calidad aprobó con un 94 un episodio sin un solo chiste porque
# puntuaba una lista de casillas. El bloque V8 «Risa y enganche» de equipo/estandar_calidad.md pesa de verdad en la nota. Para no tumbar
# episodios ya escritos (su voz está grabada), V8 solo BLOQUEA en guiones generados desde este corte; en los anteriores solo baja nota.
# Mismo mecanismo de fecha que el corte v7 de version_guion.py (`generado` en pendientes/, `_generado` en cola/<id>/guion.json).
V8_CORTE = "2026-12-04T14:00:00Z"
PATRON_MOTIVO_V8 = re.compile(r"\bV8\b(?!\.\d)|\bRISA\b|(?i:prueba de la risa|risa y enganche|risas_detectadas|gancho_segundo_cero)")
REINTENTOS_RISA = 1   # reintentos que se piden al modelo por V8 (campos sin rellenar, o rechazo solo por V8 de un guion anterior al corte)


def es_v8(guion):
    """True si el guion se generó desde V8_CORTE (manual de humor v8). A diferencia de es_v7, una fecha desconocida NO cuenta como v8:
    el Guionista siempre escribe la fecha y todas las piezas de cola/ la llevan; ante la duda V8 no bloquea (orden: no parar la cola)."""
    if not isinstance(guion, dict):
        return False
    f = vg._fecha(vg.fecha_generado(guion))
    return f is not None and f >= vg._fecha(V8_CORTE)


def lista_risas(v):
    """`risas_detectadas` siempre como lista de {"frase", "mecanismo"}. Una risa sin frase literal o sin mecanismo NO cuenta (se descarta)."""
    if isinstance(v, str):
        try:
            v = json.loads(v)
        except ValueError:
            return []
    if isinstance(v, dict):
        v = [v]
    out = []
    for x in v if isinstance(v, (list, tuple)) else []:
        if not isinstance(x, dict):
            continue
        frase, mec = str(x.get("frase") or "").strip(), str(x.get("mecanismo") or "").strip()
        if frase and mec:
            out.append({"frase": frase, "mecanismo": mec})
    return out


def gancho_cero(v):
    """`gancho_segundo_cero` siempre como {"cumple": bool, "por_que": str}. Admite bool o texto que empiece por «sí»/«no»."""
    if isinstance(v, dict):
        c = v.get("cumple")
        cumple = c is True or str(c).strip().lower() in ("true", "si", "sí")
        return {"cumple": cumple, "por_que": str(v.get("por_que") or v.get("porque") or "").strip()}
    if isinstance(v, bool):
        return {"cumple": v, "por_que": ""}
    if isinstance(v, str):
        return {"cumple": bool(re.match(r"\s*s[ií]\b", v, re.I)), "por_que": v.strip()}
    return {"cumple": False, "por_que": ""}


def politica_entiende(datos, guion):
    """31/12/2026 (orden del dueño): un capítulo cuya historia no se entiende viendo solo el vídeo no aprueba, saque lo que saque en lo demás.
    En la estructura de bucle la casilla es obligatoria: sin rellenar tampoco aprueba."""
    v = datos.get("se_entiende_solo_video")
    if v is False or (v is not True and isinstance(guion, dict) and guion.get("_bucle")):
        datos = dict(datos, aprobado=False, nota=min(int(datos.get("nota", 0)), 60))
        datos["motivos"] = ["NO SE ENTIENDE viendo solo el vídeo" + (": " + str(datos.get("historia_en_dos_frases")) if datos.get("historia_en_dos_frases") else "")] + list(datos.get("motivos") or [])
        datos.setdefault("como_arreglarlo", "GUIONISTA: reescribir la historia para que se entienda sola")
    return datos


def politica_risa(datos, guion, intentos):
    """Aplica el bloque V8 al veredicto del modelo para un episodio de El Jambo. Devuelve (accion, datos, mensaje), como vg.politica_version:
      "ok"         escribir tal cual (con risas_detectadas y gancho_segundo_cero normalizados);
      "forzar"     guion v8 sin dos risas claras o sin gancho en el segundo cero: nunca aprobado (aprobado=false, nota ≤ 89);
      "reintentar" el modelo no rellenó los dos campos en un guion v8, o rechazó SOLO por V8 un guion anterior al corte;
      "omitir"     guion anterior al corte, el modelo insiste en rechazarlo solo por V8: no se escribe (se reevalúa en la siguiente pasada)."""
    datos = dict(datos)
    faltan_campos = "risas_detectadas" not in datos or "gancho_segundo_cero" not in datos
    risas, gancho = lista_risas(datos.get("risas_detectadas")), gancho_cero(datos.get("gancho_segundo_cero"))
    datos["risas_detectadas"], datos["gancho_segundo_cero"] = risas, gancho
    if es_v8(guion):
        if faltan_campos and intentos < REINTENTOS_RISA:
            return "reintentar", datos, (
                "ERROR: este guion es v8 y el bloque V8 «Risa y enganche» es bloqueante. Vuelve a llamar a escribir_calidad con `risas_detectadas` "
                "(frases literales que de verdad hacen gracia, cada una con su mecanismo; lista vacía si no hay ninguna) y `gancho_segundo_cero` "
                "({\"cumple\": true/false, \"por_que\": \"...\"}).")
        faltas = []
        if len(risas) < 2:
            faltas.append("V8 RISA: %d risa(s) clara(s) con mecanismo reconocible (mínimo 2): el episodio no hace gracia" % len(risas))
        if not gancho["cumple"]:
            faltas.append("V8 GANCHO: no engancha en el segundo cero" + (" (%s)" % gancho["por_que"][:200] if gancho["por_que"] else ""))
        if faltas and (datos.get("aprobado") or int(datos.get("nota", 0)) >= 90):
            datos["aprobado"] = False
            datos["nota"] = min(int(datos.get("nota", 0)), 89)
            datos["motivos"] = list(datos.get("motivos") or []) + faltas
            if not str(datos.get("como_arreglarlo") or "").strip():
                datos["como_arreglarlo"] = ("GUIONISTA: reescribir el guion con equipo/manual_humor.md (fórmula §2: gancho de 4-7 palabras con acusación o "
                                            "misterio, un solo juego cómico, cada golpe con mecanismo; prueba de la risa §4). Hace falta rehacer guion, voz y vídeo.")
            return "forzar", datos, "guion v8 sin risa o sin gancho"
        return "ok", datos, ""
    vs = [m for m in datos.get("motivos") or [] if PATRON_MOTIVO_V8.search(str(m))]
    if datos.get("aprobado") or not vs or len(vs) < len(datos.get("motivos") or []):
        return "ok", datos, ""   # aprobado, o rechazado (también) por motivos que no son V8
    if intentos < REINTENTOS_RISA:
        return "reintentar", datos, (
            "ERROR: este guion es ANTERIOR al corte v8 (" + str(vg.fecha_generado(guion)) + " < " + V8_CORTE + "): el bloque V8 «Risa y enganche» SOLO BAJA NOTA "
            "(como mucho 5 puntos y nunca por debajo de 90 por sí solo) y NO puede ser el único motivo de rechazo: su voz ya está grabada. Reevalúa con "
            "todo lo demás igual de estricto y vuelve a llamar a escribir_calidad; deja lo que hayas visto en risas_detectadas y gancho_segundo_cero y, "
            "si quieres, en `comentario`. Motivos a retirar: " + " | ".join(str(x) for x in vs)[:600])
    return "omitir", datos, "guion anterior al corte v8 rechazado solo por V8"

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
                           | {round(max(0.0, duracion - 4.0), 2)}
                           # 27/12/2026: los primeros 3 s (cara y ojos sin rótulos encima; vídeos aprobados con la cara tapada).
                           | {t for t in (1.0, 2.0, 3.0) if t < duracion})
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
                "risas_detectadas": {
                    "type": "array",
                    "description": ("Episodios de El Jambo (bloque V8): SOLO las frases literales del episodio que de verdad hacen gracia a quien no conoce "
                                    "la serie, cada una con su mecanismo (manual_humor §2.3). Una frase enfadada, un taco, una coletilla suelta o «Que lo "
                                    "resuelva el Neo» no son risas. Lista vacía si no hay ninguna: no rellenes por cumplir."),
                    "items": {"type": "object",
                              "properties": {"frase": {"type": "string"}, "mecanismo": {"type": "string"}},
                              "required": ["frase", "mecanismo"]},
                },
                "se_entiende_solo_video": {
                    "type": "boolean",
                    "description": ("Capítulos de El Jambo, OBLIGATORIO: viendo SOLO el vídeo (sin texto del post ni guion), ¿se sabe quién quiere qué, qué "
                                    "se lo impide y cómo acaba, y ninguna frase depende de algo que no se ha visto ni dicho? Si es false la pieza se "
                                    "rechaza aunque todo lo demás sea perfecto."),
                },
                "historia_en_dos_frases": {"type": "string", "description": "Capítulos de El Jambo: la historia que has entendido viendo solo el vídeo."},
                "gancho_segundo_cero": {
                    "type": "object",
                    "description": ("Episodios de El Jambo (bloque V8): ¿la primera frase (4-7 palabras, en mitad del lío, con dinero, culpa o plazo) "
                                    "plantea una pregunta que solo se contesta al final? cumple=true/false y por qué."),
                    "properties": {"cumple": {"type": "boolean"}, "por_que": {"type": "string"}},
                    "required": ["cumple", "por_que"],
                },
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


# 12/12/2026 (orden del dueño): REHECHOS (herramientas/rehechos.py). Un vídeo que no funcionaba se rehace con otra fórmula reaprovechando el vídeo
# original ya aprobado y publicado (ffmpeg, sin voces nuevas). Es de tipo «recorte» con la clave `rehecho` en post.json; este bloque MANDA sobre BLOQUE_RECORTE.
BLOQUE_REHECHO = (
    "ESTA PIEZA ES UN REHECHO (post.json → tipo «recorte» con la clave `rehecho`; recorte.json = tramos y fórmula). Es OTRA VERSIÓN de un episodio de "
    "El Jambo ya publicado y aprobado que no retuvo, montada con ffmpeg sobre su vídeo final (sin voces nuevas). `rehecho.formula` dice cuál: "
    "«golpe_primero» = abre con el golpe del giro (2-6 s, con el título fijo en pantalla desde el fotograma 0) y sigue con el episodio ÍNTEGRO desde el "
    "principio hasta su promo final de 3 s (duración total en `rehecho.duracion_s`, normalmente 47-80 s); «expres_directo» = versión exprés de 15-25 s "
    "(gancho → golpe → remate, sin casa ni promo, tarjeta corta de marca). Aplica a «golpe_primero» las reglas de episodio (final con la pregunta absurda del "
    "Jambo y «Sin créditos de uso.» si el original lo traía, promo de 3 s al final) SALVO que el golpe repetido al principio y al medio es LO ESPERADO y no es "
    "repetición ni fallo de ritmo; a «expres_directo» aplica el bloque de recortes. En ambos: audio −14 LUFS ±1 y pico real ≤ −1 dBFS, sin cortes en media palabra "
    "(ni en la unión del avance ni en las demás), sin silencios largos, 1080x1920, texto del post en 3 líneas + 3-5 hashtags + cierre «Todo un mundo de apps, hecho para ti» + aviso de IA + música, sin «moraleja» y con título de YouTube ≤ 45 caracteres. SE EXIGE ADEMÁS la coherencia "
    "general de la historia (criterio «COHERENCIA GENERAL DE LA HISTORIA Y HUMOR» del prompt de sistema): el golpe del avance tiene que entenderse sin contexto y "
    "no destripar un remate que no sea el propio golpe. El listón de 90 se mantiene.\n\n"
)

# 30/11/2026 (recortes de El Jambo, herramientas/recortes.py): un recorte NO es un episodio. Este bloque va en el contexto de las piezas de
# tipo «recorte» y manda sobre las reglas de episodio (duración 38-70 s, remate, promo final de 3 s...).
# 04/12/2026 (PR 77, recortes exprés): el recorte ya no es UN tramo «Así empieza» sino la versión exprés (gancho → golpe del giro → remate de
# Neo) hecha con varios tramos unidos; el salto entre escenas es lo esperado y «Episodio completo en el perfil» pasa a opcional.
BLOQUE_RECORTE = (
    "ESTA PIEZA ES UN RECORTE (post.json → tipo «recorte»; recorte.json = tramos elegidos), NO UN EPISODIO. Desde el 04/12/2026 es la VERSIÓN EXPRÉS "
    "de un episodio de El Jambo ya publicado y aprobado: 15-25 s, montada con ffmpeg (sin voces nuevas) con VARIOS TRAMOS de su vídeo final, en este "
    "orden: gancho (la primera frase, con el título fijo del episodio en pantalla desde el fotograma 0) → el golpe del giro → remate de Neo (→ la "
    "enseñanza solo si cabe), unidos con un fundido de audio de 40 ms. El SALTO de imagen y de escena entre tramos es LO ESPERADO: no es un fallo de "
    "montaje, de ritmo ni de continuidad, y que falten los golpes intermedios no es motivo de rechazo. No lleva plano de la casa, pregunta existencial "
    "ni promo, y ya no lleva el rótulo «Así empieza». Por tanto NO apliques: duración de 38-70 s, casa por fuera tras el gancho, pregunta existencial, "
    "promo de 3 s al final ni los bloques V1-V8 de episodio (cierre = tarjeta corta). SÍ exige, y rechaza si falla: (1) 15-25 s en total y 1080x1920; "
    "(2) audio a −14 LUFS (±1) y pico real ≤ −1 dBFS, sin silencios largos; (3) el primer fotograma es la escena del gancho con el título fijo ya "
    "entero en pantalla (no hace falta ningún otro texto añadido); (4) ni el principio, ni el final, ni ninguna unión entre tramos cortan una palabra a "
    "media frase (los cortes van en el silencio entre réplicas: compara con `segmentos` y con las escenas y tiempos de recorte.json); (5) la pieza SE "
    "VALE SOLA: quien no ha visto el episodio entiende el lío con lo que oye y el vídeo ACABA EN EL REMATE de Neo (o en la enseñanza), no en un "
    "«continuará» ni en un principio sin final; (6) cierra con la tarjeta corta de marca: logo oficial 2026 y «Todo un mundo de apps, hecho para ti.» (sin «By Neogest Lab» debajo; los renderizados antes del 22/12/2026 que aún la lleven sin la frase de prueba gratuita valen), sin URL en pantalla. "
    "La frase «Episodio completo en el perfil» es OPCIONAL en la tarjeta y en el texto del post: ni que esté ni que falte es motivo de rechazo; (7) el "
    "texto del post (3 líneas + 3-5 hashtags + «Todo un mundo de apps, hecho para ti» + aviso de IA + música) va "
    "sin la palabra «moraleja», sin «comenta X y te envío» y sin repetir otro texto; (8) título de YouTube ≤ 45 caracteres antes de « #Shorts» (cuenta "
    "cada carácter como 1, sin inventar «unidades de YouTube»; el generador ya lo valida y no lleva emoji; si lleva emoji o pasa de 45 es rechazo solo "
    "de texto); (9) humor negro, vocabulario de barrio y voces de los personajes tal cual salen en el episodio (no se cambian). Un recorte cuyo remate "
    "no se entiende sin el resto del episodio es nota < 90. Un recorte antiguo de UN solo tramo (generado antes del 04/12/2026) que siga en cola se "
    "evalúa con estas mismas reglas: que sea un solo tramo no es motivo de rechazo. El listón de 90 se mantiene.\n\n"
)


def _es_jambo(pid, post):
    """Episodio de El Jambo con guion.json (sin él no hay base para decidir la versión: se evalúa como hasta ahora)."""
    return vg.es_episodio_jambo(pid, post) and os.path.isfile(os.path.join(COLA, pid, "guion.json"))


def _linea_v8(guion):
    """04/12/2026: si el bloque V8 «Risa y enganche» bloquea (guion v8) o solo baja nota (guion anterior al corte)."""
    gen = vg.fecha_generado(guion)
    if isinstance(guion, dict) and guion.get("_bucle"):   # 31/12/2026: estructura fija (herramientas/bucle45.py)
        return ("VERSIÓN DEL GUION: BUCLE (órdenes del dueño del 31/12/2026; mandan sobre todo lo demás). Los bloqueos V1-V7 NO SE APLICAN. ES CORRECTO que "
                "NO haya rótulo de título al principio, ni casa por fuera, ni tarjeta final de Neogest Lab, ni frase de prueba gratuita, ni barra de progreso, "
                "ni créditos: no lo cites nunca como fallo. La marca de agua pequeña sí tiene que verse. EXIGE, y si falta algo la nota es ≤ 89: "
                "(1) en el segundo 1 alguien habla al espectador, de tú; (2) historia corta con 2 personajes como mucho, que se entiende sola; "
                "(3) comentario final de Neo, visible y dibujado como los demás, que sale de esta historia; (4) el Nene cierra con «¿Sabías que…?» a cámara; "
                "(5) el último plano empalma con el primero: sin fundido, sin silencio al final ni al principio; (6) menos de 45 s. Lo demás (audio, voces, "
                "dibujo, subtítulos, que haga gracia) igual de estricto; nota mínima 90. Rellena se_entiende_solo_video e historia_en_dos_frases.\n\n")
    if isinstance(guion, dict) and guion.get("_historia"):   # 27/12/2026: en HISTORIA el gancho es «al espectador, de tú», sin coletillas obligatorias
        return ("RISA Y ENGANCHE (formato HISTORIA): se piden dos risas claras con mecanismo en `risas_detectadas` y `gancho_segundo_cero` = la primera frase "
                "habla al espectador de tú, sin saludo, y abre algo que solo se contesta en el remate (NO se exigen 4-7 palabras, ni dinero, culpa o plazo, "
                "ni coletilla alguna, ni remate de Neo, ni enseñanza). Sin eso, nota máxima 89.\n\n")
    if es_v8(guion):
        return ("RISA Y ENGANCHE (bloque V8 del estándar): GUION v8 (generado %s, desde el corte %s). V8 ES BLOQUEANTE: sin dos risas claras con mecanismo "
                "en `risas_detectadas` o con `gancho_segundo_cero.cumple`=false, la nota máxima es 89 aunque cumpla todas las casillas (lo aplica también el "
                "código). Rellena los dos campos en escribir_calidad.\n\n") % (gen, V8_CORTE)
    return ("RISA Y ENGANCHE (bloque V8 del estándar): guion ANTERIOR al corte v8 (generado %s; corte %s). V8 SOLO BAJA NOTA, NO BLOQUEA: rellena igualmente "
            "`risas_detectadas` y `gancho_segundo_cero`; si falla, resta como mucho 5 puntos, nunca dejes la pieza por debajo de 90 solo por esto y no lo "
            "pongas como motivo de rechazo (su voz ya está grabada).\n\n") % (gen, V8_CORTE)


def _bloque_version(pid, post, guion, eps):
    """1/12/2026: qué versión de guion es la pieza y qué exige por ello. Solo para episodios de El Jambo (no recortes ni promos).
    04/12/2026: añade la línea del bloque V8 (risa y enganche)."""
    if not _es_jambo(pid, post):
        return ""
    return _bloque_version_v7(guion, eps, post) + _linea_v8(guion)


def _bloque_version_v7(guion, eps, post):
    gen = vg.fecha_generado(guion)
    if isinstance(guion, dict) and guion.get("_historia"):   # 27/12/2026: formato HISTORIA (orden del dueño)
        return ("VERSIÓN DEL GUION: HISTORIA (formato ordenado por el dueño el 27/12/2026). Los bloqueos V1-V7 NO SE APLICAN. Es CORRECTO que no haya noticia, "
                "cifra, moraleja, «¿Sabías que…?», remate de Neo, casa por fuera ni reparto completo: una sola historia entre 2-3 personajes que acaba en el golpe. "
                "Exige que cada réplica sea consecuencia de la anterior y que la última dé la vuelta a la primera. Lo demás igual de estricto "
                "(audio, menos de 45 s, marca, voces, que se entienda y haga gracia, texto del post, nota mínima 90).\n\n")
    if vg.es_sketch(guion):   # 20/12/2026: formato SKETCH aprobado por el dueño el 19/12 («La bombilla fundida»)
        return ("VERSIÓN DEL GUION: SKETCH v11 (formato APROBADO POR EL DUEÑO el 19/12/2026). Los bloqueos V1-V7 NO SE APLICAN: no hay caso_real, "
                "pregunta_final, avance_siguiente, gancho_favorito ni coletilla fija de Jambo, y eso es CORRECTO. Lo valida su propio código (sketch_v11). "
                "Es correcto también: noticia real como chispa, tacos y lenguaje de calle (Neo fino), gritos en las discusiones, plano de la casa a mitad, "
                "y el final golpe → moraleja de Neo con la cifra → «¿Sabías que…?» del Nene en susurro (esa última escena no es «algo después del remate»). "
                "Evalúa con todo lo demás igual de estricto (audio, 38-70 s, marca, voces, que se entienda y haga gracia, texto del post, nota mínima 90). "
                "No cites V1-V7 en motivos.\n\n")
    if vg.es_v7(guion):
        faltas = vg.comprobaciones_pieza(guion, eps, post)
        g = guion if isinstance(guion, dict) else {}
        resumen = {k: g.get(k) for k in ("capitulo", "titulo_capitulo", "caso_real", "pregunta_final", "pregunta_existencial", "avance_siguiente", "gancho_favorito", "coletillas")}
        resumen["escenas_con_risa_true"] = [i + 1 for i, e in enumerate(g.get("escenas") or []) if e.get("risa") is True]
        return ("VERSIÓN DEL GUION: v7 (biblia v7; generado %s, desde el corte %s). Los bloqueos V1-V7 de equipo/estandar_calidad.md SON BLOQUEANTES.\n"
                "Comprobación mecánica determinista (no la discutas): %s\nCampos v7 del guion (completos, el guion de abajo puede ir recortado):\n```json\n%s\n```\n\n") % (
            gen, vg.V7_CORTE, ("FALTAN → " + " | ".join(faltas) + ". Con esto la pieza NO puede aprobarse (nota ≤ 89)." if faltas else "todo presente."),
            json.dumps(resumen, ensure_ascii=False, indent=1))
    return ("VERSIÓN DEL GUION: ANTIGUO (generado %s, anterior al corte v7 %s; sin campos de la biblia v7). Los bloqueos V1-V7 NO SE APLICAN a esta pieza: "
            "NO la rechaces ni bajes nota por falta de caso_id/_fuentes de caso real, pregunta existencial final, risa:true, capitulo/titulo_capitulo, "
            "gancho_favorito ni por la coletilla antigua de Jambo. Evalúa con el estándar anterior (v10 + FORMATO VIGENTE): todo lo demás sigue igual de "
            "estricto (audio pico ≤ −1 dBFS y −14 LUFS, 38-70 s, apertura en frío, marca, humor, voces, texto del post, moraleja prohibida en voz, "
            "nota mínima 90). No cites V1-V7 ni «biblia v7» en motivos ni en como_arreglarlo.\n\n") % (gen, vg.V7_CORTE)


def _bloque_contexto(pid, post, cal_anterior, guion, control_audio, eps=None):
    # 26/11/2026: antes se pasaba un resumen de 12 campos SIN motor_voz/_voz_nota/voces/motor, y el prompt exige comprobar
    # motor_voz: toda promo de app salía rechazada por «falta motor_voz» aunque el campo estuviera (805, 806, 109, 110).
    # Ahora va el post.json entero (salvo campos de servicio largos), así Calidad ve lo mismo que el Creador entregó.
    resumen_post = {k: v for k, v in post.items() if k not in ("_master_ciclo",)}
    extra = ""
    if post.get("tipo") == "recorte":
        rec = _leer_json(os.path.join(COLA, pid, "recorte.json")) or {}
        extra = (BLOQUE_REHECHO if post.get("rehecho") else BLOQUE_RECORTE) + "recorte.json (tramos y `segmentos`, tiempos, texto de las escenas y medidas del generador):\n```json\n" + json.dumps(rec, ensure_ascii=False, indent=1)[:3500] + "\n```\n\n"
    if _es_jambo(pid, post) and (not vg.es_v7(guion) or vg.es_sketch(guion)) and isinstance(cal_anterior, dict) and vg.motivos_v(cal_anterior.get("motivos")):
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



PATRON_DESCUADRE_VOZ = re.compile(r"faltan \[|sobran \[|voz distinta del guion|descuadre", re.I)


def control_audio_rehecho(post, control):
    """19/12/2026: un rehecho o recorte es un corte de un vídeo YA validado y publicado; su control_audio se mide contra el guion completo
    del original, así que el descuadre de palabras (faltan/sobran) es un falso positivo. Se quitan SOLO esos bloqueos; el resto cuenta."""
    if not isinstance(control, dict) or not isinstance(post, dict):
        return control
    if not (post.get("rehecho") or post.get("tipo") == "recorte"):
        return control
    bl = [str(b) for b in (control.get("bloqueos") or [])]
    quedan = [b for b in bl if not PATRON_DESCUADRE_VOZ.search(b)]
    if len(quedan) == len(bl):
        return control
    c = dict(control)
    c["bloqueos"] = quedan
    c["_nota_rehecho"] = "descuadre de voz contra el guion completo ignorado: es un corte de un vídeo ya validado (19/12/2026)"
    if not quedan:
        c["aprobado"] = True
    return c

def evaluar_pieza(cliente, sistema, pid, limite_duro=None):
    pdir = os.path.join(COLA, pid)
    post = _leer_json(os.path.join(pdir, "post.json")) or {}
    cal_anterior = _leer_json(os.path.join(pdir, "calidad.json"))
    guion = _leer_json(os.path.join(pdir, "guion.json")) or _leer_json(os.path.join(pdir, "spec.json"))
    control_audio = control_audio_rehecho(post, _leer_json(os.path.join(pdir, "control_audio.json")))
    eps = _leer_json(os.path.join(pdir, "eps.json"))
    jambo = _es_jambo(pid, post)
    faltas = vg.comprobaciones_pieza(guion, eps, post) if jambo else []
    intentos_version = 0
    intentos_risa = 0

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
                if jambo:
                    datos = politica_entiende(datos, guion)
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
                    accion, datos, aviso = politica_risa(datos, guion, intentos_risa)   # 04/12/2026: bloque V8 (risa y enganche)
                    if accion == "reintentar":
                        intentos_risa += 1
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
    "FORMATO HISTORIA (orden del dueño 27/12/2026; manda sobre TODO lo de abajo en las piezas cuyo «VERSIÓN DEL GUION» diga HISTORIA): una sola historia "
    "entre 2-3 personajes, menos de 45 s (de 30 a 44 s es correcto), sin casa por fuera obligatoria, sin estancias, sin reparto completo, sin noticia, "
    "moraleja, «¿Sabías que…?», remate de Neo, recuerdo ni coletillas obligatorias. No la rechaces ni bajes nota por nada de eso. "
    "Todo episodio nuevo dura menos de 45 s. "
    "DECORADOS DE FOTO (orden del dueño 25/12/2026): en los capítulos nuevos del Jambo los fondos (salón, cocina, dormitorio, baño, pasillo, portal y "
    "calle) son de aspecto fotográfico, algo desenfocados, con los personajes dibujados delante. Es el estilo vigente: no rechaces ni bajes la nota "
    "por mezclar foto y dibujo, ni porque el mismo capítulo tenga algún fondo dibujado (terraza, bar, calle de noche). "
    "DIBUJO «PULIDO» (orden del dueño 31/12/2026, desde esa fecha): personajes con trazo más limpio y muy expresivos, planos cortos y primeros planos, "
    "decorados DIBUJADOS (ya sin foto), móvil puesto en la oreja al llamar y la etiqueta con el nombre abajo, bajo su personaje. Es el estilo vigente: "
    "no rechaces ni bajes la nota por el cambio de estilo. Los capítulos anteriores con el dibujo y los decorados de antes siguen siendo válidos. "
    "FORMATO VIGENTE (manda sobre TODO lo que leas abajo si choca; DIRECTIVA §5, biblia v5.2): los episodios de El Jambo que sabe "
    "(slug con 'jambo', guion con set 'salon') son sitcom de barrio de 38-70 s. Los límites de 20, 25, 30 o 35 s de las órdenes "
    "del 13/11 y 15/11 y el Jambo de oficina de 15-25 s están DERROGADOS: nunca rechaces un episodio de 38-70 s por duración, "
    "y las lecciones antiguas de 502-515 que citan 20 s no valen. Desde el 27/11 noche hay APERTURA EN FRÍO: el vídeo empieza en el lío (escena del gancho con un título grande ≤ 10 palabras "
    "desde el fotograma 0), luego el primer golpe y a continuación 1,6 s de la casa por fuera con el título del capítulo (desde el 04/12/2026; los episodios anteriores la llevan justo tras el gancho y también valen), y termina con el remate de Neo y la promo de 3 s, SIN plano de "
    "casa al cierre. Rechaza el episodio producido desde el 28/11 que abra con la casa o con un texto que no sea la situación; lo "
    "renderizado antes con casa al abrir y cerrar no se rechaza por eso. Evalúa además (orden del dueño 22/11): "
    "todos hablan con vocabulario vulgar/choni de barrio y tacos comunes; Neo es el ÚNICO culto y habla con respeto; los demás MUY mal hablados y muy vulgares (no un taco suelto), Felipe Lotas como cuñado enterado y Jambo Reseco como gorrón caradura (orden del dueño 22/11 noche); humor negro "
    "real; Jambo Reseco presente cuando toque; giro de Neo, enseñanza final (la palabra «moraleja» NO puede decirse ni escribirse, ni en el vídeo ni en el texto del post: si aparece, rechaza) y recuerdo. «illo», «pa» y los tacos que Whisper no transcribe "
    "NO son error de voz. El listón de 90 se mantiene. Cierre fijo del post de Instagram: «Todo un mundo de apps, hecho para ti» (en Facebook el enlace va en el primer comentario, no en el texto); el texto del post tiene en la línea 1 la situación con el colectivo, en la 2 a quién mandárselo y en la 3 una pregunta que se contesta con una cifra, 3-5 hashtags, sin el reparto entero ni preguntas de producto como gancho (biblia §11); prohibido cualquier embudo («comenta X y te envío»). Repo vivo: Deisputnik/neogestlab-redes."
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
    "de la biblia v7: rechazarlo desperdicia la cuota de voz), pero TODO lo demás se aplica igual de estricto: audio pico ≤ −1 dBFS y −14 LUFS, 38-70 s, "
    "apertura en frío, marca y cierre, humor, voces, texto del post, «moraleja» prohibida, nota mínima 90. En piezas v7 la comprobación mecánica del "
    "mensaje es definitiva."
)

# 04/12/2026 (orden del dueño: «no me parecen graciosos ni con enganche»): regla general del bloque V8; el detalle por pieza va en _linea_v8.
BLOQUE_RISA = (
    "RISA Y ENGANCHE (bloque V8 de equipo/estandar_calidad.md; orden del dueño 04/12/2026; manda sobre cualquier lista de casillas de abajo en CÓMO se "
    "puntúa un episodio de El Jambo; no lo confundas con la sección «v8 (10/11/2026)» de retención): se aprobó con un 94 un episodio sin un solo chiste "
    "porque cumplía los campos y las coletillas. Eso se acabó: un episodio se aprueba porque HACE GRACIA y ENGANCHA en el segundo cero, no porque "
    "cumpla la lista. En TODO episodio de El Jambo rellena en escribir_calidad: `risas_detectadas` = SOLO las frases literales del episodio que de verdad "
    "hacen gracia a quien no conoce la serie, cada una con su mecanismo (lista del punto 2.3 del manual de humor de abajo); una frase enfadada, un taco, "
    "una coletilla suelta o «¡Que lo resuelva el Neo!» NO son risas; si no hay ninguna, lista vacía (no rellenes por cumplir: el código cuenta las que "
    "pones). `gancho_segundo_cero` = {cumple, por_que}: REGLA DEL SEGUNDO UNO: el título fijo o la primera frase debe dirigirse al espectador (de tú o nombrando su situación); si no, no cumple; además cumple solo si la primera frase (4-7 palabras, en mitad del lío, con dinero, culpa o plazo) "
    "plantea una pregunta que solo se contesta al final; una queja suelta o un saludo no cumple. Aplica además la prueba de la risa del punto 4 del manual "
    "al vídeo terminado: réplica que es solo coletilla o solo «Que lo resuelva el Neo», remate de Neo que informa o aconseja en vez de dejar a alguien en "
    "evidencia, y enseñanza de folleto bajan nota. Las coletillas ya no son una por personaje (biblia §5 v8): la única obligatoria es «Dame "
    "algo, por mis hijos» en voz del Pintas; además, como mucho dos más y solo si son el chiste: no rechaces ni bajes nota por «falta la coletilla de X». "
    "Excepción (orden del dueño 08/12/2026): el Pintas repite a propósito, muchas veces, su muletilla de calle «¡Qué pasa, loco!» / «¡Pero qué dices, loco!»; "
    "NO es relleno, NO es repetición y NO baja nota. Lo que sí baja nota es que su voz suene a actor y no a alguien de la calle que ha pasado una mala vida. "
    "Tampoco son bloqueo ni bajan de 90 que ninguna réplica recuerde un episodio anterior o que no se diga el nombre y apellido de un personaje: se "
    "valoran si están, no se exigen (eran casillas que quitaban sitio al chiste). Cada episodio llega con una línea «RISA Y ENGANCHE…» que dice si V8 es BLOQUEANTE "
    "(guion v8: sin dos risas claras o sin gancho, nota máxima 89) o si SOLO BAJA NOTA (guion anterior al corte). POLÍTICA (V6 ajustado el 04/12/2026): "
    "lo vetado es la política de partidos (siglas, partidos, cargos, personas reales, consignas); la sátira social de actualidad (vivienda, crispación, "
    "bulos, extremos como actitud) está permitida si apunta a actitudes y negocios y el golpe vale para quien vota una cosa y para quien vota la contraria."
)

LECCIONES_V8 = (
    "## Lecciones fijas del manual de humor v8 (04/12/2026; mandan sobre las de la biblia v7 si chocan)\n"
    "- Cumplir la lista de campos no es hacer gracia: sin dos risas claras con mecanismo y sin gancho en el segundo cero no hay 90.\n"
    "- Una réplica que es solo una coletilla o solo «¡Que lo resuelva el Neo!» es relleno: se reescribe.\n"
    "- Las coletillas ya no son una por personaje: obligatoria solo «Dame algo, por mis hijos» del Pintas; como mucho dos más, y solo si son el chiste.\n"
    "- El recuerdo de un episodio anterior y el nombre y apellido dichos se valoran, pero no se exigen ni son motivo de rechazo.\n"
    "- El remate de Neo deja a alguien en evidencia con un dato, en tres tiempos; si solo informa o aconseja, no vale.\n"
    "- La enseñanza es un refrán de bar con mala leche (6-9 palabras); «Consultar/Guardar/Firmar X evita/asegura Y» es folleto.\n"
    "- «Sin partidos ni política» quiere decir política de partidos (siglas, cargos, personas, consignas); la sátira social de actualidad sí vale."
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
    "TARJETA DE CIERRE del vídeo (DIRECTIVA §5): hasta 3 s con el logo 2026 quieto (puede girar detrás una bola del mundo) y, debajo, «Todo un mundo de apps, hecho para ti.», "
    "SIN «By Neogest Lab» debajo (orden del dueño 22/12/2026); nunca una URL en pantalla. «Pide tu prueba gratuita» o «Solicita información» "
    "en voz, rótulo o texto es rechazo. No rechaces por marca una tarjeta que solo lleve logo y esa frase, sin firma. El cierre fijo («Todo un mundo de apps, hecho para ti», o «Quiero "
    "conocerla» en Recepcionista 24h) se exige en el TEXTO del post y suele ir además en el plano anterior a la tarjeta. "
    "RECREACIONES (Recepcionista 24h): el rótulo «Recreación · voces sintéticas» se exige mientras suena la llamada recreada (las voces "
    "del asistente y de quien llama), no en la locución del narrador que la presenta o la cierra. Ves pocos fotogramas sueltos: solo "
    "puedes rechazar por el rótulo si falta en un fotograma en el que claramente se está dentro de la llamada. "
    "COHERENCIA GENERAL DE LA HISTORIA Y HUMOR (orden del dueño 12/12/2026: «los guiones con coherencia y humor; la historia no tiene una coherencia general»; se SUMA a todo lo demás y aplica a episodios de El Jambo, «¿Sabías que?» y rehechos con la fórmula «golpe_primero»): cuenta la historia en UNA frase causal con lo que ves y oyes. Nota < 90 («HILO: …» en motivos, con la escena o el minuto concreto) si: (a) no se puede resumir sin «y luego» ni sin dos temas distintos; (b) tres o más escenas no avanzan, complican ni agravan el conflicto del gancho; (c) el giro es un hecho nuevo que no sale de lo sembrado en las primeras escenas; (d) el remate de Neo no cierra esa misma historia o abre otro tema; (e) los chistes son frases sueltas que valdrían en cualquier otro episodio y no nacen de la situación. Una o dos escenas flojas son solo aviso (no rechazo). Si falla, como_arreglarlo = «GUIONISTA: reescribir el guion con una historia resumible en una frase causal (apartado P2 del prompt de guionista_gemini.py)»; en un rehecho, «REHECHOS: usar la fórmula expres_directo». "
    "COHERENCIA: no rechaces por marca o por cierre una pieza que lleva la misma insignia y la misma tarjeta que otras ya aprobadas. "
    "VOZ DE LAS PROMOS DE APP (orden del dueño 23/11/2026: «en las aplicaciones usamos Eleven siempre»): toda promo, demo o recreación "
    "de una app (cualquier pieza que NO sea un episodio de El Jambo) renderizada desde el 24/11/2026 debe llevar en post.json "
    "\"motor_voz\": \"elevenlabs\". Si pone \"edge\" u otro motor, es bloqueo, salvo que post.json lleve \"_voz_nota\" diciendo que el "
    "presupuesto de ElevenLabs estaba agotado; como_arreglarlo: «CREADOR: rehacer la voz con ElevenLabs (gen_promos.py + render.mjs "
    "--final con el estudio de Actions (render/estudio); ver herramientas/estudio/LEEME.md)». "
    "VOZ DE EL JAMBO (orden del dueño 23/11 22:57, estándar §voces): los episodios llevan \"motor_voz\": \"voz_disenada\" (voces Gemini por "
    "personaje) o, desde el 04/12/2026, \"voz_eleven\" (reparto entero de ElevenLabs: Rosa, Felipe, Sindy, Concha y el Pintas con las voces vigentes de equipo/voz_gemini.json eleven_principal, Neo con Johnny; "
    "un capítulo va ENTERO con un solo reparto). Ambos valen: NO rechaces por llevar voces distintas de las de Gemini ni por \"voz_eleven\"; edge-tts solo vale si post.json lleva \"_voz_nota\" diciendo que el workflow de voces falló o no quedaba cuota. "
    "Antes de rechazar por un campo de post.json o guion.json, búscalo en el JSON que se te da: si está, no es motivo de rechazo."
)


def _lecciones_vigentes():
    """lecciones_calidad.md se genera sola con todos los motivos pasados: se quitan los de duración derogados (20/25/30 s)."""
    txt = _leer(LECCIONES) or ""
    return "\n".join(l for l in txt.split("\n")
                     if not re.search(r"supera los 20 s|más del doble del límite de 20 s|margen de 35 s|15-25 s", l)) + "\n\n" + LECCIONES_V8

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
        "eso lo decide otra pasada.\n\n" + FORMATO_VIGENTE + "\n\n" + BLOQUE_VERSION_GUION + "\n\n" + BLOQUE_RISA + "\n\n" + MARCA_VIGENTE
        + "\n\n--- equipo/roles/calidad.md ---\n" + _leer(ROL)
        + "\n\n--- equipo/estandar_calidad.md ---\n" + _leer(ESTANDAR)
        + "\n\n--- equipo/lecciones_calidad.md (motivos de rechazo repetidos) ---\n" + _lecciones_vigentes()
        + "\n\n--- equipo/manual_humor.md (criterio de RISA Y ENGANCHE, bloque V8: fórmula §2 y prueba de la risa §4) ---\n"
        + (_leer(MANUAL_HUMOR) or "(falta equipo/manual_humor.md: aplica el bloque V8 del estándar)")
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
            partes.append(f"{r['pid']} {estado}{' [respaldo Gemini]' if r.get('respaldo') else ''}: {r['resumen']}")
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

    caido = threading.Event()   # 11/12/2026: Anthropic no disponible por un motivo PERMANENTE (ver _es_permanente): no se sigue llamándola en esta pasada

    def tarea(pid):
        if caido.is_set():
            return {"pid": pid, "escrito": False, "permanente": True, "resumen": "Anthropic no disponible (error permanente)"}
        if time.monotonic() > corte:
            return None                      # no empezada: queda para la siguiente pasada
        try:
            return evaluar_pieza(cliente, sistema, pid, limite_duro=duro)
        except PresupuestoAgotado:
            return {"pid": pid, "escrito": False, "resumen": "sin tiempo en esta pasada: se reintenta en la siguiente"}
        except Exception as e:
            if _es_permanente(e):
                caido.set()
                return {"pid": pid, "escrito": False, "permanente": True, "motivo_permanente": f"{type(e).__name__} {getattr(e, 'status_code', '')}".strip(),
                        "resumen": f"error: {e}"}
            return {"pid": pid, "escrito": False, "resumen": f"error: {e}"}

    por_pid = {}
    with ThreadPoolExecutor(max_workers=max(1, hilos)) as pool:
        futuros = {pool.submit(tarea, pid): pid for pid in pids}
        for fut in as_completed(futuros):
            r = fut.result()
            if r is not None:
                por_pid[futuros[fut]] = r
    return [por_pid[p] for p in pids if p in por_pid]


def _es_permanente(e):
    """11/12/2026 (respaldo de Calidad con Gemini): True solo para 401/402/403 o saldo agotado/cuenta suspendida; nunca 429/5xx/timeouts."""
    try:
        import calidad_gemini
        return calidad_gemini.es_error_permanente(e)
    except Exception:
        return False


def _modo_respaldo():
    """«auto» | «off» | «forzar» (equipo/control/calidad_respaldo.json). Si el módulo del respaldo no carga, «off»: comportamiento de siempre."""
    try:
        import calidad_gemini
        return calidad_gemini.leer_modo()
    except Exception:
        return "off"


def evaluar_lote(cliente, sistema, pids, modo="auto", directo=False, respaldo=None):
    """Anthropic primero (como siempre). Solo si falla por un motivo PERMANENTE (o `directo`: sin clave / modo forzar) las piezas sin veredicto
    pasan a Calidad de respaldo con Gemini (herramientas/calidad_gemini.py). 429/5xx/timeouts NO activan el respaldo. `respaldo` = módulo inyectable."""
    def por_respaldo(lista, motivo):
        r = respaldo
        if r is None:
            import calidad_gemini as r
        r.anotar_aviso(motivo)
        print(f"Calidad: Anthropic no disponible ({motivo}); {len(lista)} pieza(s) al respaldo de Gemini", flush=True)
        return r.evaluar_lote(lista)

    if directo:
        return por_respaldo(pids, "modo forzar" if modo == "forzar" else "falta ANTHROPIC_API_KEY")
    resultados = evaluar_en_paralelo(cliente, sistema, pids)
    caidas = [r for r in resultados if r.get("permanente")]
    if caidas and modo != "off":
        motivo = next((r.get("motivo_permanente") for r in caidas if r.get("motivo_permanente")), "error permanente de Anthropic")
        nuevos = {r["pid"]: r for r in por_respaldo([r["pid"] for r in caidas], motivo)}
        resultados = [nuevos.get(r["pid"], r) if r.get("permanente") else r for r in resultados]
    return resultados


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
    aviso = _leer(os.path.join(STASH, "registro.txt"))      # 11/12/2026: respaldo de Calidad (AVISO en registro.log)
    pendiente = _leer(os.path.join(STASH, "pendiente.txt"))  # ... y UNA línea al día en equipo/pendiente_usuario.md
    if not piezas and not linea and not aviso:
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
        if aviso:
            with open(os.path.join(RAIZ, "registro.log"), "a", encoding="utf-8") as f:
                f.write(aviso if aviso.endswith("\n") else aviso + "\n")
        if pendiente:
            ruta = os.path.join(RAIZ, "equipo", "pendiente_usuario.md")
            clave = pendiente.split(")")[0]     # «- Calidad en respaldo Gemini (11/12/2026»: una línea por día
            if clave not in _leer(ruta):
                with open(ruta, "a", encoding="utf-8") as f:
                    f.write(pendiente if pendiente.endswith("\n") else pendiente + "\n")
        return n

    git("config", "user.name", "expedientes-bot")
    git("config", "user.email", "expedientes-bot@users.noreply.github.com")
    for intento in range(1, 7):
        aplicar()
        git("add", "equipo/tablon.md", "cola/", "registro.log", "equipo/pendiente_usuario.md")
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
    # 11/12/2026: respaldo con Gemini (equipo/control/calidad_respaldo.json). Con Anthropic funcionando nada de esto cambia el comportamiento.
    modo = _modo_respaldo()
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    directo = modo == "forzar" or (modo == "auto" and not api_key)   # sin llamar a Anthropic
    anthropic = None
    if not directo:
        try:
            import anthropic
        except ImportError:
            print("Falta el paquete anthropic (pip install anthropic)", file=sys.stderr)
            sys.exit(1)
        if not api_key:
            print("Falta ANTHROPIC_API_KEY en el entorno", file=sys.stderr)
            sys.exit(1)

    shutil.rmtree(STASH, ignore_errors=True)
    pendientes, al_dia, sin_render = piezas_pendientes()
    resultados = []
    if pendientes:
        cliente = None if directo else anthropic.Anthropic(api_key=api_key, max_retries=0, timeout=240.0)   # los reintentos los hace _crear_mensaje
        resultados = evaluar_lote(cliente, None if directo else _sistema(), pendientes[:MAX_PIEZAS], modo, directo)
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
