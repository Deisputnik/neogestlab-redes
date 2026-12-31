#!/usr/bin/env python3
"""Ciclo automático de @nosabesloquehasvisto en GitHub Actions (sin ningún dispositivo encendido).

Lo ejecuta .github/workflows/ciclo.yml varias veces al día. En cada pasada:
  1. Renderiza los reels nuevos de cola/ (guion.json -> hacer_reel.py, remaster.json -> remaster.py),
     les pone la voz (edge-tts, según equipo/voz.json "motor")
     y guarda el vídeo como archivo de la release "cola" (no en el historial de git).
  2. Publica en Instagram los que ya tienen su hora y el visto bueno de Calidad (calidad.json).
  3. Responde a los comentarios con la palabra clave de cada reel.
  4. Actualiza estadisticas.json y originales/*.json.

Formato de una carpeta de cola/<NNN_tema>/:
  post.json   {"tipo": "reel", "texto": "...", "cuando": "2026-11-06T20:40:00+01:00",
               "palabra_clave": "BAILE", "respuesta": "...", "original_id": "<solo remaster>", "portada_ms": 2800}
  guion.json  (reel nuevo)   o   remaster.json (reutiliza el reel original_id de la cuenta)
  calidad.json {"aprobado": true, ...}   (lo escribe el agente de Calidad)

Secretos/variables del repositorio: PAGE_TOKEN (secreto). El resto está en equipo/config_publico.json.
Solo usa la librería estándar, Pillow/numpy (para los generadores), ffmpeg, gh y edge-tts (voz).
"""
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "herramientas"))
from cierre_nuevo import necesita_cierre, poner_cierre
from frase_retirada import limpiar

BASE = os.path.dirname(os.path.abspath(__file__))
COLA = os.path.join(BASE, "cola")
PUBLICADOS = os.path.join(BASE, "publicados")
REVISION = os.path.join(BASE, "revision")
ERRORES = os.path.join(BASE, "errores")
ORIGINALES = os.path.join(BASE, "originales")
EQUIPO = os.path.join(BASE, "equipo")
ESTADISTICAS = os.path.join(BASE, "estadisticas.json")
REGISTRO = os.path.join(BASE, "registro.log")
RESPONDIDOS = os.path.join(EQUIPO, "respondidos.json")
AJUSTES_VOZ = os.path.join(EQUIPO, "voz.json")
HERR_REEL = os.path.join(BASE, "herramientas")
CACHE = os.path.expanduser(os.environ.get("CACHE_HERRAMIENTAS", "~/.cache/expedientes"))
GRAPH = "https://graph.facebook.com"
RELEASE = "cola"
VOZ_EDGE = os.path.join(BASE, "herramientas", "voz_edge.py")
ATRIBUCION_IA = "Voz generada por IA"
ATRIBUCIONES = {"edge": ATRIBUCION_IA}
MAX_RENDERS = 2
GRACIA_SIN_CALIDAD = timedelta(hours=3)  # ya no se usa (7/11/2026)
NOTA_MINIMA = 90  # nota mínima de Calidad para publicar (7/11/2026)


# ---------------------------------------------------------------- utilidades
def log(msg):
    hora = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=1))).strftime("%Y-%m-%d %H:%M")
    linea = f"{hora}  {msg}"
    print(linea, flush=True)
    with open(REGISTRO, "a", encoding="utf-8") as f:
        f.write(linea + "\n")


def log_no_publicado(nombre):
    """Registra como máximo un aviso de bloqueo por reel y día (hora de Madrid)."""
    hoy = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=1))).strftime("%Y-%m-%d")
    marcador = f"  {nombre}: NO publicado,"
    if os.path.exists(REGISTRO):
        with open(REGISTRO, encoding="utf-8") as f:
            if any(linea.startswith(hoy + " ") and marcador in linea for linea in f):
                return
    log(f"{nombre}: NO publicado, sin aprobación de Calidad (nota >= {NOTA_MINIMA}) ni del dueño")


def recortar_registro(max_lineas=600):
    try:
        with open(REGISTRO, encoding="utf-8") as f:
            lineas = f.readlines()
        if len(lineas) > max_lineas:
            with open(REGISTRO, "w", encoding="utf-8") as f:
                f.writelines(lineas[-max_lineas:])
    except OSError:
        pass


class ErrorAPI(Exception):
    pass


_TOKEN_AVISADO = set()
ESPERA_TOKEN_MAX = timedelta(days=4)   # lo que aguanta en cola/ una pieza parada solo por el permiso de Meta


def es_fallo_token(error):
    """22/12/2026: el permiso de Meta está anulado o caducado (o le faltan permisos). Es un fallo de la cuenta, no de la pieza."""
    return bool(re.search(r"código (190|102)\b|subcódigo 46[0-9]|Error validating access token", str(error)))


def aviso_token(servicio, detalle):
    """13/11/2026: deja en registro.log «AVISO TOKEN» (una vez por ejecución y servicio) cuando un token de Instagram/Meta
    falla con 190/463/467 o «Error validating access token». Nunca lanza ni para el ciclo."""
    try:
        d = str(detalle)
        if not re.search(r"código 190|subcódigo 46[37]|Error validating access token|invalid_grant", d):
            return
        if servicio in _TOKEN_AVISADO:
            return
        _TOKEN_AVISADO.add(servicio)
        log(f"AVISO TOKEN {servicio}: token caducado o anulado; renovar el secreto en GitHub (el ciclo sigue). Detalle: {d[:140]}")
    except Exception:
        pass


class SinURLPublica(ErrorAPI):
    """La imagen no es accesible desde fuera (p. ej. repo privado): no se gasta intento, se reintenta en otra pasada."""


def peticion(url, metodo="GET", datos=None, cabeceras=None, cuerpo=None, timeout=120):
    cab = dict(cabeceras or {})
    if datos is not None:
        cuerpo = urllib.parse.urlencode(datos).encode()
        cab.setdefault("Content-Type", "application/x-www-form-urlencoded")
    req = urllib.request.Request(url, data=cuerpo, method=metodo, headers=cab)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        texto = e.read().decode(errors="replace")
        try:
            err = json.loads(texto).get("error", {})
            msg_err = f"{err.get('message', texto)} (código {err.get('code')}, subcódigo {err.get('error_subcode')})"
            aviso_token("Instagram/Meta", msg_err)
            raise ErrorAPI(msg_err)
        except (ValueError, AttributeError):
            raise ErrorAPI(f"HTTP {e.code}: {texto[:300]}")
    except urllib.error.URLError as e:
        raise ErrorAPI(f"Sin conexión: {e.reason}")


def leer_json(ruta, defecto=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto


def escribir_json(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)


def caducar_calidad(carpeta, motivo="re-render"):
    """13/11/2026 (petición de Calidad del 12/11 17:50): una pieza que se vuelve a renderizar ya no es el vídeo que
    Calidad revisó. Se marca su calidad.json como caducado (aprobado=false, se conserva lo anterior) para que
    el ciclo no publique con una aprobación antigua; Calidad la reevalúa y escribe un calidad.json nuevo.
    Devuelve True si había una aprobación vigente que se ha caducado."""
    ruta = os.path.join(carpeta, "calidad.json")
    cal = leer_json(ruta)
    if not isinstance(cal, dict) or cal.get("caducado"):
        return False
    vigente = bool(cal.get("aprobado"))
    cal["aprobado_anterior"] = vigente
    cal["nota_anterior"] = cal.get("nota")
    cal["aprobado"] = False
    cal["caducado"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cal["motivo_caducidad"] = motivo
    escribir_json(ruta, cal)
    return vigente


def cargar_config():
    cfg = leer_json(os.path.join(EQUIPO, "config_publico.json"), {})
    cfg["page_token"] = os.environ.get("PAGE_TOKEN", "")
    if not cfg["page_token"]:
        raise SystemExit("Falta el secreto PAGE_TOKEN en el repositorio.")
    return cfg


def api(cfg, ruta, metodo="GET", **params):
    params["access_token"] = cfg["page_token"]
    url = f"{GRAPH}/{cfg['version']}/{ruta}"
    if metodo == "GET":
        return peticion(url + "?" + urllib.parse.urlencode(params))
    # 27/12/2026 (orden del dueño): todo lo que sube a Instagram lleva la etiqueta oficial de contenido creado con IA.
    # En un carrusel va solo en el contenedor principal, nunca en las imágenes sueltas.
    if ruta.endswith("/media") and not params.get("is_carousel_item"):
        try:
            return peticion(url, metodo, datos=dict(params, is_ai_generated="true"))
        except ErrorAPI as e:
            if not re.search(r"is_ai_generated|Invalid parameter", str(e)):
                raise
            r = peticion(url, metodo, datos=params)   # si sin ella también falla, el error sigue su curso
            log(f"AVISO: Instagram rechazó la etiqueta de IA; marcarla a mano ({str(e)[-160:]})")
            return r
    return peticion(url, metodo, datos=params)


def leer_fecha(texto):
    d = datetime.fromisoformat(texto.strip().replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone(timedelta(hours=1)))


def descargar(url, destino):
    req = urllib.request.Request(url, headers={"User-Agent": "expedientes/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(destino + ".tmp", "wb") as f:
        shutil.copyfileobj(r, f)
    os.replace(destino + ".tmp", destino)


def gh(*args, check=True):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise ErrorAPI(f"gh {' '.join(args[:3])}: {r.stderr.strip()[-300:]}")
    return r


# ---------------------------------------------------------------- voz (edge-tts; DIRECTIVA §6: Chatterbox, MeloTTS, Kokoro, Pocket y Piper retirados)
MOTORES = ("edge",)


def ajustes_voz():
    base = {"motor": "edge", "respaldo": [],
            "volumen_voz": 1.25, "umbral_duck": 0.04, "ratio_duck": 3, "limite": 0.7, "cadena_voz": ""}
    base.update(leer_json(AJUSTES_VOZ, {}) or {})
    return base


def cadena_motores(aj):
    """Motor principal y después los de respaldo, sin repetir y solo los conocidos (hoy solo edge-tts)."""
    orden = [str(aj.get("motor", "edge")).lower()] + [str(m).lower() for m in (aj.get("respaldo") or [])]
    vistos = []
    for m in orden:
        if m in MOTORES and m not in vistos:
            vistos.append(m)
    return vistos


def _sintetizar_lote(nombre, script, python, lote_datos, textos, salidas, trabajo, max_s, extras=None):
    """Todas las frases en un solo proceso (el modelo se carga una vez). Lanza ErrorAPI si algo falla.
    Devuelve el JSON que imprime el script (tiempos, modelo usado...).
    extras: lista opcional (una por frase) de dicts con ajustes propios de esa frase (p. ej. "exageracion")."""
    lote = os.path.join(trabajo, "lote_" + "".join(c if c.isalnum() else "_" for c in nombre.lower()) + ".json")
    lote_datos = dict(lote_datos)
    lote_datos["frases"] = [dict((extras[i] if extras and i < len(extras) and extras[i] else {}), texto=t, salida=s)
                            for i, (t, s) in enumerate(zip(textos, salidas))]
    escribir_json(lote, lote_datos)
    t0 = time.time()
    try:
        r = subprocess.run([python, script, lote], capture_output=True, text=True, timeout=float(max_s))
    except subprocess.TimeoutExpired:
        raise ErrorAPI(f"{nombre} tardó más de {max_s} s")
    if r.returncode != 0 or not all(os.path.exists(s) and os.path.getsize(s) > 1000 for s in salidas):
        lineas = [l.strip() for l in ((r.stderr or "") + "\n" + (r.stdout or "")).splitlines() if l.strip()]
        raise ErrorAPI(f"{nombre} falló: {' | '.join(lineas[-2:])[-300:]}")
    try:
        info = json.loads((r.stdout or "").strip().splitlines()[-1])
    except Exception:
        info = {}
    info["_segundos"] = round(time.time() - t0)
    return info


def ajustes_por_estilo(cfg_motor, estilos, claves):
    """Ajustes por frase según el estilo de su escena (equipo/voz.json <motor>.por_estilo, p. ej.
    {"gancho": {"exageracion": 0.85, "cfg": 0.3}}). 6/11/2026: el gancho y el giro con más intensidad (énfasis)."""
    pe = cfg_motor.get("por_estilo") or {}
    if not estilos or not isinstance(pe, dict):
        return None
    out = []
    for e in estilos:
        d = pe.get(str(e or ""), {}) if isinstance(pe.get(str(e or "")), dict) else {}
        out.append({k: d[k] for k in claves if k in d})
    return out if any(out) else None


def sintetizar_edge(textos, salidas, trabajo, aj, estilos=None, hablantes=None):
    """edge-tts (Microsoft Edge neural, gratis), una voz por personaje y cadena de audio de la DIRECTIVA 14/11/2026."""
    ed = dict(aj.get("edge") or {})
    extras = [{"hablante": (hablantes[i] if hablantes and i < len(hablantes) else None)} for i in range(len(textos))]
    info = _sintetizar_lote("edge-tts", VOZ_EDGE, sys.executable, {"voces": ed.get("voces") or {}},
                            textos, salidas, trabajo, ed.get("max_s", 600), extras=extras)
    log(f"Voz con edge-tts: {len(textos)} frases en {info['_segundos']} s")


SINTETIZADORES = {"edge": sintetizar_edge}


def generar_locucion(textos, trabajo, aj=None, estilos=None, hablantes=None):
    """Devuelve (lista de wav, motor usado). Se prueba el motor de equipo/voz.json y, si falla, los de "respaldo"
    en orden. Toda la locución sale del mismo motor: no se mezclan voces.
    estilos: estilo de la escena de cada frase (gancho, giro...) para los ajustes por estilo del motor."""
    aj = aj or ajustes_voz()
    salidas = [os.path.join(trabajo, f"voz{i}.wav") for i in range(len(textos))]
    motores = cadena_motores(aj)
    ultimo = None
    for motor in motores:
        try:
            if motor == "edge":
                SINTETIZADORES[motor](textos, salidas, trabajo, aj, estilos=estilos, hablantes=hablantes)
            else:
                SINTETIZADORES[motor](textos, salidas, trabajo, aj, estilos=estilos)
            return salidas, motor
        except Exception as e:
            ultimo = e
            if motor != motores[-1]:
                log(f"Voz {motor} no disponible en este render ({str(e)[-200:]}); se prueba el siguiente")
            for s in salidas:
                if os.path.exists(s):
                    os.remove(s)
    raise ErrorAPI(f"Ningún motor de voz funcionó ({motores}): {str(ultimo)[-200:]}")


def con_atribucion(texto, motor):
    """Se marca que la voz es generada por IA (Meta pide marcar el audio realista generado).
    Se añade al final del texto del post (una sola vez)."""
    linea = ATRIBUCIONES.get(str(motor or "").lower())
    if not linea or linea in (texto or "") or "Voz generada" in (texto or "") or "Voz: generada" in (texto or ""):
        return texto
    return (texto or "").rstrip() + "\n\n" + linea


# Experimento de monetización 06–12/12/2026 (§0.9): Instagram no hace clicable una URL escrita en el pie (0 toques de enlace
# con la URL puesta), así que en Instagram el pie dice «Enlace en el perfil.» y el enlace medible es el de la bio (src=bio).
# Solo cambia lo que se envía a Instagram: post["texto"] no se toca, porque YouTube y Facebook sacan de él su enlace clicable.
_URL_PIE_IG = re.compile(
    r"[ \t]*(?:→|->)?[ \t]*https?://(?:\S*/solicitar|neogestlab\.com/)\?\S*"
    # dominio desnudo (23/12/2026, promos 668 y 669): «Conócelas en neogestlab.com» / «neogestlab.com» a secas; tampoco es clicable
    r"|[ \t]*(?:\b(?:en|visita|web)\b[ \t]*:?[ \t]*|→[ \t]*)?(?<![\w./@-])neogestlab\.com(?![\w./?@-])",
    re.IGNORECASE,
)


def pie_instagram(texto):
    """Pie para Instagram: quita la URL de /solicitar y deja «Enlace en el perfil.» en su sitio (una sola vez)."""
    texto = texto or ""
    if not _URL_PIE_IG.search(texto):
        return texto
    ya = "enlace en el perfil" in texto.lower()

    def cambio(m):
        nonlocal ya
        antes = texto[:m.start()].rstrip(" \t")
        if ya:
            return ""
        ya = True
        if not antes or antes.endswith("\n"):
            return "Enlace en el perfil."
        return (" " if antes[-1] in ".!?:…" else ". ") + "Enlace en el perfil."

    limpio = _URL_PIE_IG.sub(cambio, texto)
    limpio = re.sub(r"[ \t]+\n", "\n", limpio)
    return re.sub(r"\n{3,}", "\n\n", limpio).strip()


def duracion_wav(ruta):
    with wave.open(ruta) as w:
        return w.getnframes() / float(w.getframerate())


def normalizar_pico(ruta, db=-6.0):
    """Escala la frase (wav 16 bit) para que su pico quede en `db` dBFS. Devuelve la ganancia en dB (None si no se pudo)."""
    try:
        import numpy as np
        with wave.open(ruta) as w:
            sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
            raw = w.readframes(w.getnframes())
        if sw != 2:
            return None
        x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768.0
        pk = float(np.abs(x).max()) if x.size else 0.0
        if pk < 1e-4:
            return None
        g = (10 ** (db / 20)) / pk
        y = np.clip(x * g, -1.0, 1.0)
        with wave.open(ruta, "wb") as w:
            w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((y * 32767).astype("<i2").tobytes())
        return round(20 * np.log10(g), 1)
    except Exception as e:
        log(f"Normalización de pico omitida en {os.path.basename(ruta)}: {str(e)[-120:]}")
        return None


def recortar_silencios(ruta, cfg):
    """Quita el silencio del principio y del final de una frase y acorta las pausas internas largas.

    equipo/voz.json "recorte": {"umbral_db": -40, "margen_ms": 70, "pausa_larga_s": 0.5, "pausa_max_s": 0.35}
    (umbral relativo al pico de la frase; ventanas de 20 ms). Así la voz arranca justo al empezar la escena,
    hace falta menos atempo para que quepa y no quedan huecos muertos dentro de una frase.
    Si algo falla, la frase se queda como estaba (devuelve False)."""
    if not cfg or cfg.get("activo") is False:
        return False
    try:
        import numpy as np
        with wave.open(ruta) as w:
            sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
            raw = w.readframes(w.getnframes())
        if sw != 2:
            return False
        x = np.frombuffer(raw, "<i2").astype(np.float32).reshape(-1, ch)
        mono = np.abs(x).mean(axis=1)
        hop = max(1, int(sr * 0.02))
        nv = len(mono) // hop
        if nv < 10:
            return False
        rms = np.sqrt((mono[:nv * hop].reshape(nv, hop) ** 2).mean(axis=1) + 1e-9)
        pico = rms.max()
        if pico < 30:  # frase casi muda: no se toca
            return False
        habla = 20 * np.log10(rms / pico) > float(cfg.get("umbral_db", -40))
        idx = np.flatnonzero(habla)
        if idx.size == 0:
            return False
        margen = int(float(cfg.get("margen_ms", 70)) / 1000 * sr / hop + 0.5)
        larga = float(cfg.get("pausa_larga_s", 0.5)) * sr / hop
        maxp = float(cfg.get("pausa_max_s", 0.35)) * sr / hop
        # tramos de habla (ventanas) separados por pausas; las pausas > pausa_larga se dejan en pausa_max
        trozos, ini, prev = [], idx[0], idx[0]
        for i in idx[1:]:
            if i - prev - 1 > larga:
                trozos.append((ini, prev)); ini = i
            prev = i
        trozos.append((ini, prev))
        piezas = []
        fade = int(sr * 0.012)
        for k, (a, b) in enumerate(trozos):
            ext_a = margen if k == 0 else int(maxp / 2)
            ext_b = margen if k == len(trozos) - 1 else int(maxp / 2)
            s0 = max(0, (a - ext_a) * hop)
            s1 = min(len(x), (b + 1 + ext_b) * hop)
            seg = x[s0:s1].copy()
            if len(seg) > 2 * fade:  # fundidos cortos para que no haya chasquidos en los cortes
                r = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
                seg[:fade] *= r; seg[-fade:] *= r[::-1]
            piezas.append(seg)
        y = np.concatenate(piezas)
        if len(y) < sr * 0.2 or len(y) > len(x):
            return False
        with wave.open(ruta, "wb") as w:
            w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes(np.clip(y, -32768, 32767).astype("<i2").tobytes())
        return round((len(x) - len(y)) / sr, 2)
    except Exception as e:
        log(f"Recorte de silencios omitido en {os.path.basename(ruta)}: {str(e)[-120:]}")
        return False


# Serie «El Jambo que sabe y las IAs» (10/11/2026): una sola voz base (la del motor, genérica de España, nunca la del dueño);
# las IAs suenan distinto con tono, ritmo y un filtro (equipo/voz.json → "hablantes"; estos son los valores por defecto).
HABLANTES_DEF = {
    "jupillo": {"tono": 1.14, "tempo": 0.93, "filtro": "lowpass=f=5600"},                       # cansada, resignada
    "pelota": {"tono": 1.28, "tempo": 1.07, "filtro": "highshelf=f=4000:g=3"},                  # sabelotodo, aguda y rápida
    "bola": {"tono": 0.84, "tempo": 1.04,                                                       # coach tóxico: megáfono
             "filtro": "highpass=f=180,lowpass=f=4200,acompressor=threshold=0.05:ratio=6:makeup=4,aecho=0.8:0.6:25:0.25"},
    "tramites": {"tono": 0.94, "tempo": 0.96, "filtro": "highpass=f=260,lowpass=f=3400,tremolo=f=38:d=0.18"},   # ventanilla
}
ESTILO_VOZ = {"remate": "giro", "mensaje": "cierre"}   # estilos del sketch -> ajustes por estilo del motor


def aplicar_voz_hablante(wav, cfg):
    """Cambia el timbre de una frase (wav 16 bit) según el personaje: tono (asetrate + atempo para conservar la
    duración), ritmo y un filtro de ffmpeg. Se hace sobre el wav del motor, antes del recorte y la alineación.
    Nunca lanza: si falla, la frase queda como estaba. Devuelve True si se aplicó."""
    try:
        if not isinstance(cfg, dict):
            return False
        with wave.open(wav) as w:
            sr = w.getframerate()
        tono = float(cfg.get("tono", 1.0)); tempo = float(cfg.get("tempo", 1.0))
        cadena = []
        if abs(tono - 1.0) > 0.005:
            cadena += [f"asetrate={int(sr * tono)}", f"aresample={sr}"]
        ritmo = tempo / tono
        if abs(ritmo - 1.0) > 0.005:
            cadena.append(f"atempo={min(2.0, max(0.5, ritmo)):.4f}")
        if cfg.get("filtro"):
            cadena.append(str(cfg["filtro"]).strip(","))
        if not cadena:
            return False
        tmp = wav + ".hab.wav"
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", ",".join(cadena), "-ar", str(sr), "-ac", "1",
                            "-c:a", "pcm_s16le", tmp], capture_output=True, text=True, timeout=120)
        if r.returncode != 0 or not os.path.exists(tmp) or os.path.getsize(tmp) < 1000:
            log(f"Voz de personaje no aplicada ({(r.stderr or '')[-120:]})")
            return False
        os.replace(tmp, wav)
        return True
    except Exception as e:
        log(f"Voz de personaje no aplicada ({str(e)[-120:]})")
        return False


def preparar_voz(locucion, trabajo):
    """Genera y recorta la voz de cada tramo de locucion.json. Devuelve (tramos, [(wav, duración)], motor, ajustes)."""
    tramos = [t for t in (leer_json(locucion, []) or []) if t.get("texto", "").strip()]
    if not tramos:
        return tramos, [], None, None
    aj = ajustes_voz()
    rutas, motor = generar_locucion([t["texto"] for t in tramos], trabajo, aj,
                                    estilos=[ESTILO_VOZ.get(t.get("estilo"), t.get("estilo")) for t in tramos],
                                    hablantes=[t.get("hablante") for t in tramos])
    hab = {} if motor == "edge" else dict(HABLANTES_DEF)   # edge-tts ya trae una voz por personaje: sin trucos de timbre
    if motor != "edge":
        hab.update(aj.get("hablantes") if isinstance(aj.get("hablantes"), dict) else {})
    hechos = [t.get("hablante") for t, w in zip(tramos, rutas) if t.get("hablante") in hab and aplicar_voz_hablante(w, hab[t["hablante"]])]
    if hechos:
        log(f"Voz: timbre de personaje aplicado a {len(hechos)} frases ({sorted(set(hechos))})")
    recortes = [recortar_silencios(w, aj.get("recorte")) for w in rutas]
    if any(recortes):
        log(f"Voz: silencios recortados por frase (s): {[r or 0 for r in recortes]}")
    # 10/11/2026: pico de cada frase a -6 dBFS ANTES de la cadena (así el compresor trabaja siempre al mismo nivel y no hace
    # falta un limitador por frase que sature).
    if aj.get("normalizar_pico_db") is not None:
        gan = [normalizar_pico(w, float(aj["normalizar_pico_db"])) for w in rutas]
        log(f"Voz: pico de cada frase normalizado a {aj['normalizar_pico_db']} dBFS (ganancia aplicada, dB): {gan}")
    # Alineación palabra a palabra (faster-whisper) → subtítulos clavados a la voz y énfasis en las palabras marcadas
    palabras = alinear_palabras(rutas, [t["texto"] for t in tramos], trabajo, aj)
    for t, w, p in zip(tramos, rutas, palabras):
        if p:
            t["palabras"] = p
            if t.get("enfasis"):
                aplicar_enfasis(w, p, t["enfasis"], aj)
    return tramos, [(w, duracion_wav(w)) for w in rutas], motor, aj


VOZ_ALINEAR = os.path.join(BASE, "herramientas", "alinear_voz.py")


def alinear_palabras(rutas, textos, trabajo, aj):
    """[(inicio, fin) por palabra] para cada frase, o None por frase si no se pudo. Nunca lanza: si falta
    faster-whisper o falla, se sigue con la estimación (subtítulos a ritmo estimado, sin realce de énfasis)."""
    cfg = aj.get("alineacion") if isinstance(aj.get("alineacion"), dict) else {}
    if cfg.get("activo") is False:
        return [None] * len(rutas)
    lote = os.path.join(trabajo, "lote_alineacion.json")
    escribir_json(lote, {"modelo": cfg.get("modelo", "small"),
                         "frases": [{"wav": w, "texto": t} for w, t in zip(rutas, textos)]})
    try:
        r = subprocess.run([sys.executable, VOZ_ALINEAR, lote], capture_output=True, text=True,
                           timeout=float(cfg.get("max_s", 420)))
        if r.returncode != 0:
            raise ErrorAPI((r.stderr or r.stdout)[-200:])
        info = json.loads((r.stdout or "").strip().splitlines()[-1])
        res = list(info.get("frases") or [])
        res += [None] * (len(rutas) - len(res))
        log(f"Voz: alineación palabra a palabra ({info.get('modelo')}, {info.get('segundos')} s): "
            f"{sum(1 for x in res if x)}/{len(rutas)} frases")
        return res[:len(rutas)]
    except Exception as e:
        log(f"Voz: sin alineación por palabra ({str(e)[-160:]}); subtítulos a ritmo estimado")
        return [None] * len(rutas)


def aplicar_enfasis(wav, palabras, indices, aj):
    """Énfasis de las palabras marcadas con *asteriscos* en el guion, parte 1 (sobre el wav, antes de la cadena):
    mete un respiro de `pausa_ms` (90 ms) antes de la primera palabra de cada grupo, como quien recalca algo, y
    un realce previo opcional `db_previo` (0 por defecto; el compresor de la cadena lo aplastaría). La subida de
    volumen de verdad (`db`, +3,5 dB) se aplica DESPUÉS de la cadena, en la mezcla (_mezclar_voz). Nunca lanza."""
    cfg = aj.get("enfasis") if isinstance(aj.get("enfasis"), dict) else {}
    if cfg.get("activo") is False or not indices:
        return False
    db = float(cfg.get("db_previo", 0.0)); pausa = float(cfg.get("pausa_ms", 90)) / 1000.0
    try:
        import numpy as np
        import wave
        with wave.open(wav, "rb") as f:
            sr, nch, sw, n = f.getframerate(), f.getnchannels(), f.getsampwidth(), f.getnframes()
            raw = f.readframes(n)
        if sw != 2:
            return False
        x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
        if nch > 1:
            x = x.reshape(-1, nch).mean(1)
        g = np.ones(len(x), np.float32)
        ramp = max(1, int(sr * 0.025))
        idx = sorted(set(int(i) for i in indices if 0 <= int(i) < len(palabras)))
        inserts = []   # (posición, nº de muestras de silencio) antes de la primera palabra de cada grupo
        for i in idx:
            a, b = palabras[i]
            i0, i1 = int(a * sr), int(b * sr)
            i0 = max(0, min(i0, len(x))); i1 = max(i0, min(i1, len(x)))
            amp = 10 ** (db / 20)
            seg = np.full(i1 - i0, amp, np.float32)
            k = min(ramp, len(seg) // 2)
            if k > 0:
                seg[:k] = np.linspace(1.0, amp, k); seg[-k:] = np.linspace(amp, 1.0, k)
            g[i0:i1] = np.maximum(g[i0:i1], seg)
            if (i - 1) not in idx and i > 0 and pausa > 0:
                inserts.append((i0, int(pausa * sr)))
        y = x * g
        # respiro antes del énfasis: se inserta silencio con fundidos de 15 ms a cada lado (sin chasquido ni corte seco)
        fd = int(sr * 0.015)
        for pos, m in sorted(inserts, reverse=True):
            antes, despues = y[:pos].copy(), y[pos:].copy()
            if len(antes) > fd: antes[-fd:] *= np.linspace(1.0, 0.0, fd, dtype=np.float32)
            if len(despues) > fd: despues[:fd] *= np.linspace(0.0, 1.0, fd, dtype=np.float32)
            y = np.concatenate([antes, np.zeros(m, np.float32), despues])
        pk = float(np.abs(y).max()) if y.size else 0.0
        if pk > 0.97:
            y *= 0.97 / pk
        with wave.open(wav, "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr)
            f.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
        # los tiempos de las palabras posteriores a cada respiro se desplazan
        if inserts:   # (la palabra enfatizada también se desplaza: el silencio va delante de ella)
            for j, (a, b) in enumerate(palabras):
                desplaza = sum(m for pos, m in inserts if pos <= int(a * sr)) / sr
                palabras[j] = [round(a + desplaza, 3), round(b + desplaza, 3)]
        return True
    except Exception as e:
        log(f"Voz: énfasis no aplicado ({str(e)[-120:]})")
        return False


def anadir_voz(video, locucion, trabajo):
    tramos, wavs, motor, aj = preparar_voz(locucion, trabajo)
    if not tramos:
        return
    mezclar_voz(video, tramos, wavs, aj, trabajo)
    return motor


CONTROL_AUDIO = {}   # resultado del último control de audio (lo lee renderizar() para bloquear la publicación)


def controlar_audio(video, tramos, wavs, aj, trabajo, guion=None):
    """Directiva de vídeo 14/11/2026: faster-whisper contra el guion + silencedetect (-45 dB / 0,6 s) + duración + giro.
    herramientas/control_audio.py. Si falla, renderizar() no sube el reel ni lo publica. Nunca lanza (sin whisper = no bloquea)."""
    CONTROL_AUDIO.clear()
    cfg = aj.get("control_audio") if isinstance(aj.get("control_audio"), dict) else {}
    if cfg.get("activo") is False:
        return
    try:
        sys.path.insert(0, HERR_REEL)
        import control_audio
        g = leer_json(guion, None) if guion else None
        if not isinstance(g, dict):   # sin guion (ruta antigua): se comprueba solo lo que dicen los tramos y se da por bueno el giro
            g = {"escenas": [{"voz": t["texto"], "estilo": t.get("estilo")} for t in tramos] + [{"estilo": "remate"}]}
        res = control_audio.control(video, g, tramos=tramos, wavs=[w for w, _ in wavs])
    except Exception as e:
        log(f"Control de audio no disponible ({str(e)[-160:]}); no se bloquea")
        return
    CONTROL_AUDIO.update(res)
    try:
        escribir_json(os.path.join(trabajo, "control_audio.json"), res)
    except Exception:
        pass
    log("Control de audio: %s; duración %s s%s" % ("OK" if res["aprobado"] else "FALLA " + "; ".join(res["bloqueos"])[:300],
        res.get("duracion_s"), ("; avisos: %s" % res["avisos"]) if res.get("avisos") else ""))


def mezclar_voz(video, tramos, wavs, aj, trabajo):
    cadena = (aj.get("cadena_voz") or "").strip().strip(",")
    try:
        _mezclar_voz(video, tramos, wavs, aj, cadena, trabajo)
    except ErrorAPI as e:
        if not cadena:
            raise
        # Si la cadena de voz de equipo/voz.json da problemas, se mezcla sin ella en vez de no publicar.
        log(f"Cadena de voz descartada en este render ({str(e)[-160:]}); se mezcla sin procesar la voz")
        _mezclar_voz(video, tramos, wavs, aj, "", trabajo)


def resolver_videos_guion(cfg, guion, trabajo):
    """Clips de video REAL del propio usuario en un guion en modo humano (6/11/2026, humanizar).
    En "imagenes" una entrada puede llevar {"original_id": "<id del reel antiguo de la cuenta>", "inicio": s, ...}:
    aquí se descarga ese reel (media_url de la API) a la carpeta de trabajo y se escribe una copia del guion con
    "video": <ruta local> para hacer_reel.py. Si un original no se puede bajar, la entrada queda como estaba
    (hacer_reel.py la ignora y usa la foto "url" si la hay, o el fondo neutro) y se anota en registro.log.
    Devuelve la ruta del guion que hay que renderizar (el original si no había nada que resolver)."""
    g = leer_json(guion, None)
    if not isinstance(g, dict):
        return guion
    cambiado = False
    bajados = {}
    for esc in g.get("escenas") or []:
        for im in (esc.get("imagenes") or []) if isinstance(esc, dict) else []:
            if not isinstance(im, dict):
                continue
            v = str(im.get("video") or "").strip()
            if v and not v.startswith("http") and not os.path.isabs(v):   # ruta relativa a la carpeta del guion
                im["video"] = os.path.join(os.path.dirname(os.path.abspath(guion)), v)
                cambiado = True
            oid = str(im.get("original_id") or "").strip()
            if not oid or im.get("video"):
                continue
            if oid not in bajados:
                destino = os.path.join(trabajo, f"original_{oid}.mp4")
                try:
                    url = api(cfg, oid, fields="media_url").get("media_url")
                    if not url:
                        raise ErrorAPI("Instagram no da media_url (¿música con licencia?)")
                    descargar(url, destino)
                    bajados[oid] = destino
                except Exception as e:
                    bajados[oid] = None
                    log(f"Clip propio {oid} no disponible ({str(e)[-160:]}); la escena usa su foto o el fondo neutro")
            if bajados.get(oid):
                im["video"] = bajados[oid]
                cambiado = True
    if not cambiado:
        return guion
    copia = os.path.join(trabajo, "guion_resuelto.json")
    escribir_json(copia, g)
    return copia


def grabar_pantalla_guion(guion, trabajo):
    """Plantilla de grabación de pantalla (7/11/2026, directiva «mismo patrón que @claudeai»): si junto al guion hay un
    grabacion.json, herramientas/grabar_pantalla.py abre la página REAL con Playwright (móvil/portátil sobre fondo plano,
    cursor, zoom) y escribe trabajo/grabacion.mp4; devuelve una copia del guion con "video" apuntando a él. Sin
    grabacion.json o si falla, devuelve el guion tal cual (hacer_reel.py ya se detiene si no encuentra el vídeo)."""
    carpeta = os.path.dirname(os.path.abspath(guion))
    spec = os.path.join(carpeta, "grabacion.json")
    if not os.path.exists(spec):
        return guion
    g = leer_json(guion, None)
    if not isinstance(g, dict) or str(g.get("modo", "")).lower() != "app":
        return guion
    salida = os.path.join(trabajo, "grabacion.mp4")
    r = subprocess.run([sys.executable, os.path.join(HERR_REEL, "grabar_pantalla.py"), spec, salida],
                       capture_output=True, text=True, timeout=900, cwd=HERR_REEL)
    if r.returncode != 0 or not os.path.exists(salida):
        raise ErrorAPI(f"La grabación de pantalla falló: {(r.stderr or r.stdout)[-400:]}")
    log("Grabación de pantalla: " + (r.stdout.strip().splitlines() or [""])[-1][:160])
    g["video"] = salida
    g.setdefault("plantilla", True)
    copia = os.path.join(trabajo, "guion_grabado.json")
    escribir_json(copia, g)
    return copia


def envolvente_voz(ruta, fps=30):
    """Envolvente de la voz de una frase (wav 16 bits) a `fps` valores por segundo, 0-1 (normalizada al percentil 95,
    suavizada): hacer_reel.py mueve la boca de Bit y Paco con ella (labios sincronizados con la voz real).
    Si algo falla devuelve None y el render alterna la boca con las palabras, como antes."""
    try:
        import numpy as np
        with wave.open(ruta) as w:
            sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
            raw = w.readframes(w.getnframes())
        if sw != 2 or not raw:
            return None
        x = np.frombuffer(raw, "<i2").astype(np.float32).reshape(-1, ch).mean(axis=1) / 32768.0
        hop = max(1, int(sr / fps))
        nv = len(x) // hop
        if nv < 2:
            return None
        rms = np.sqrt((x[:nv * hop].reshape(nv, hop) ** 2).mean(axis=1))
        ref = max(float(np.percentile(rms, 95)), 1e-4)
        e = np.clip(rms / ref, 0.0, 1.0)
        e = np.convolve(e, [0.25, 0.5, 0.25], mode="same")   # suaviza (sin aleteo entre fotogramas)
        e = np.where(e < 0.06, 0.0, e)                       # el ruido de fondo no abre la boca
        return [round(float(v), 2) for v in e]
    except Exception:
        return None


def renderizar_guion(guion, video, trabajo):
    """Reel nuevo con la VOZ PRIMERO (6/11/2026, humanizar): 1) hacer_reel.py --solo-locucion escribe los tramos;
    2) se genera y recorta la voz; 3) hacer_reel.py --tiempos renderiza con cada escena alargada a la duración real
    de su frase (sin acelerar la voz) y los subtítulos al ritmo real; 4) se mezcla. Devuelve el motor de voz usado.
    Si el paso 1 falla (generador antiguo), se hace como antes: render y después la voz acelerada para que quepa."""
    locucion = os.path.splitext(video)[0] + ".locucion.json"
    r = subprocess.run([sys.executable, os.path.join(HERR_REEL, "hacer_reel.py"), guion, video, "--solo-locucion"],
                       capture_output=True, text=True, timeout=300, cwd=HERR_REEL)
    tramos, wavs, motor, aj = (None, None, None, None)
    if r.returncode == 0 and os.path.exists(locucion):
        tramos, wavs, motor, aj = preparar_voz(locucion, trabajo)
    else:
        log(f"Voz primero no disponible ({(r.stderr or r.stdout)[-160:]}); se renderiza como antes")
    cmd = [sys.executable, os.path.join(HERR_REEL, "hacer_reel.py"), guion, video]
    if tramos:
        tiempos = os.path.join(trabajo, "tiempos_voz.json")
        escribir_json(tiempos, {str(t.get("escena", i)): {"dur": round(d, 3), "palabras": t.get("palabras"),
                                                          "env": envolvente_voz(wav)}   # boca sincronizada con la voz
                                for i, (t, (wav, d)) in enumerate(zip(tramos, wavs))})
        cmd += ["--tiempos", tiempos]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200, cwd=HERR_REEL)
    if r.returncode != 0 or not os.path.exists(video):
        raise ErrorAPI(f"El generador falló: {(r.stderr or r.stdout)[-500:]}")
    if not os.path.exists(locucion):
        return None
    if tramos:
        nuevos = [t for t in (leer_json(locucion, []) or []) if t.get("texto", "").strip()]
        if len(nuevos) == len(tramos) and all(a["texto"] == b["texto"] for a, b in zip(nuevos, tramos)):
            for a, b in zip(nuevos, tramos):   # los tiempos por palabra (alineación) viven en los tramos viejos
                if b.get("palabras"):
                    a["palabras"] = b["palabras"]
            mezclar_voz(video, nuevos, wavs, aj, trabajo)
            controlar_audio(video, nuevos, wavs, aj, trabajo, guion)
            return motor
        log("Voz primero: los tramos cambiaron entre pasadas; se vuelve a generar la voz")
    return anadir_voz(video, locucion, trabajo)


def realce_enfasis(tramo, aj):
    """Filtros ffmpeg 'volume' con línea de tiempo para subir `enfasis.db` las palabras marcadas (grupos de
    palabras seguidas en un solo filtro, 20 ms de margen a cada lado). Cadena vacía si no hay énfasis o tiempos."""
    cfg = aj.get("enfasis") if isinstance(aj.get("enfasis"), dict) else {}
    pal = tramo.get("palabras"); idx = sorted(set(int(i) for i in (tramo.get("enfasis") or [])))
    if cfg.get("activo") is False or not pal or not idx:
        return ""
    db = float(cfg.get("db", 3.5))
    if db <= 0:
        return ""
    grupos, cur = [], None
    for i in idx:
        if i < 0 or i >= len(pal):
            continue
        if cur and i == cur[1] + 1:
            cur[1] = i
        else:
            if cur: grupos.append(cur)
            cur = [i, i]
    if cur: grupos.append(cur)
    # Ganancia con RAMPAS suaves (`rampa_ms`, 60 ms) a cada lado, no un escalón: un cambio brusco de nivel se oye
    # como un corte (queja del usuario 6/11). La expresión se evalúa por fotograma de audio (~23 ms).
    r = max(0.01, float(cfg.get("rampa_ms", 60)) / 1000.0)
    g = 10 ** (db / 20)
    out = "asetnsamples=n=256:p=0,"   # fotogramas de audio de 256 muestras (~6 ms) para que la rampa sea fina
    for a, b in grupos:
        t0 = max(r, float(pal[a][0]) - 0.01); t1 = float(pal[b][1]) + 0.01
        expr = (f"if(between(t,{t0:.3f},{t1:.3f}),{g:.4f},"
                f"if(between(t,{t0 - r:.3f},{t0:.3f}),1+({g:.4f}-1)*(t-{t0 - r:.3f})/{r:.3f},"
                f"if(between(t,{t1:.3f},{t1 + r:.3f}),{g:.4f}-({g:.4f}-1)*(t-{t1:.3f})/{r:.3f},1)))")
        out += f"volume=volume='{expr}':eval=frame,"
    return out


def _grafo_voz(video, tramos, wavs, aj, cadena):
    """Entradas y filtros ffmpeg de la voz (cada frase con su cadena, énfasis, tempo y retardo) hasta [vox][key].
    cadena (equipo/voz.json "cadena_voz"): paso alto + EQ de presencia + compresor + de-esser. Vacía = voz sin procesar."""
    entradas, filtros, etiquetas = ["-i", video], [], []
    for i, (t, (wav, d)) in enumerate(zip(tramos, wavs)):
        hueco = max(float(t.get("duracion", d)) - 0.15, 0.5)
        tempo = min(max(d / hueco, 1.0), 1.35)
        entradas += ["-i", wav]
        ms = int(float(t["inicio"]) * 1000 + 120)
        proc = f"{cadena}," if cadena else ""
        proc += realce_enfasis(t, aj)   # énfasis (+dB en las palabras marcadas), después de la cadena
        # 10/11/2026: fundido de entrada 15 ms y de salida 40 ms por frase (sin clics en los bordes) y silencio limpio entre frases
        fin = max(d / tempo - 0.04, 0.05)
        fade = f"afade=t=in:d=0.015,afade=t=out:st={fin:.3f}:d=0.04," if aj.get("fundidos_frase", True) else ""
        filtros.append(f"[{i + 1}:a]aresample={int(aj.get('sr_voz', 44100))},{proc}atempo={tempo:.3f},{fade}adelay={ms}|{ms},volume={aj['volumen_voz']}[v{i}]")
        etiquetas.append(f"[v{i}]")
    filtros.append(f"{''.join(etiquetas)}amix=inputs={len(etiquetas)}:normalize=0,pan=stereo|c0=c0|c1=c0,apad,asplit=2[vox][key]")
    return entradas, filtros


def _filtros_fondo(aj, ratio):
    """Música (volumen_musica) con ducking suave bajo la voz (8/11/2026, dueño: «la música tiene que resaltar»)."""
    vm = float(aj.get("volumen_musica", 1.0))
    return [f"[0:a]volume={vm}[mus]",
            f"[mus][key]sidechaincompress=threshold={aj['umbral_duck']}:ratio={ratio:.3f}:attack=30:release=400:makeup=1[fondo]"]


def _lufs_pico(ruta, crudo=False):
    """(LUFS integrados, pico dBFS) de un audio/vídeo con ebur128; crudo=True para f32le estéreo 44,1 kHz sin cabecera."""
    pre = ["-f", "f32le", "-ar", "44100", "-ac", "2"] if crudo else []
    r = subprocess.run(["ffmpeg", "-nostats", *pre, "-i", ruta, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, timeout=300)
    fin = r.stderr.split("Summary:")[-1]
    import re
    i = re.search(r"I:\s+(-?\d+\.?\d*) LUFS", fin)
    pk = re.search(r"Peak:\s+(-?\d+\.?\d*) dBFS", fin)
    return (float(i.group(1)) if i else None, float(pk.group(1)) if pk else None)


def _duracion_media(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ruta],
                       capture_output=True, text=True, timeout=60)
    return float(r.stdout.strip())


def _extraer_pistas(video, entradas, filtros_voz, aj, ratio, dur, trabajo):
    """Escribe tres pistas f32le (voz, música sin ducking, música con ducking) para medir la mezcla. Devuelve las rutas."""
    rutas = {k: os.path.join(trabajo, f"pista_{k}.raw") for k in ("vox", "mus", "fondo")}
    f = filtros_voz + [f"[0:a]volume={float(aj.get('volumen_musica', 1.0))},asplit=2[mus][musr]",
                       f"[mus][key]sidechaincompress=threshold={aj['umbral_duck']}:ratio={ratio:.3f}:attack=30:release=400:makeup=1[fondo]"]
    cmd = ["ffmpeg", "-y", *entradas, "-filter_complex", ";".join(f), "-t", f"{dur:.3f}"]
    for etq, k in (("vox", "vox"), ("musr", "mus"), ("fondo", "fondo")):
        cmd += ["-map", f"[{etq}]", "-f", "f32le", "-ac", "2", "-ar", "44100", rutas[k]]
    r = subprocess.run(cmd, capture_output=True, timeout=600)
    if r.returncode != 0:
        raise ErrorAPI(f"ffmpeg falló al extraer las pistas: {r.stderr.decode(errors='replace')[-300:]}")
    return rutas


def _analizar_pistas(rutas, hueco_max):
    """Mide por fotogramas de 50 ms: cuánto baja la música mientras habla la voz (percentil 90), cuánto sobresale la voz
    sobre la música, nivel de la música entre frases y huecos de voz mayores que `hueco_max` segundos."""
    import numpy as np
    hop = 2205
    def rms_db(ruta):
        x = np.fromfile(ruta, dtype="<f4").reshape(-1, 2).mean(axis=1)
        n = len(x) // hop
        r = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)
        return 20 * np.log10(r)
    v, m, f = rms_db(rutas["vox"]), rms_db(rutas["mus"]), rms_db(rutas["fondo"])
    n = min(len(v), len(m), len(f))
    v, m, f = v[:n], m[:n], f[:n]
    habla = v > -45.0
    # una pausa corta dentro de la frase (< 0,3 s) sigue contando como voz
    cerrado = habla.copy(); idx = np.flatnonzero(habla)
    for a, b in zip(idx[:-1], idx[1:]):
        if 1 < b - a <= 6:
            cerrado[a:b] = True
    util = cerrado & (m > -60.0)
    out = {"duracion_s": round(n * 0.05, 2), "voz_activa_pct": round(100.0 * float(cerrado.mean()), 1)}
    if util.sum() >= 10:
        bajada = m[util] - f[util]
        out["bajada_musica_p90_db"] = round(float(np.percentile(bajada, 90)), 2)
        out["bajada_musica_mediana_db"] = round(float(np.median(bajada)), 2)
        out["voz_sobre_musica_db"] = round(float(np.median(v[util] - f[util])), 2)
    libre = ~cerrado & (m > -60.0)
    if libre.sum() >= 10:
        out["musica_entre_frases_db"] = round(float(np.median(f[libre])), 1)
        if util.sum() >= 10:
            out["musica_en_voz_db"] = round(float(np.median(f[util])), 1)
    huecos, ini = [], None
    for i, h in enumerate(list(cerrado) + [True]):
        if not h and ini is None:
            ini = i
        elif h and ini is not None:
            if (i - ini) * 0.05 > hueco_max:
                huecos.append([round(ini * 0.05, 2), round(i * 0.05, 2)])
            ini = None
    out["huecos_voz"] = huecos
    return out


def _ajustar_ducking(video, entradas, filtros_voz, aj, dur, trabajo, informe):
    """Mide el ducking real y, si la música baja más de `duck_max_db` (6 dB, directiva 8/11) bajo la voz, suaviza el
    ratio y vuelve a medir (hasta 2 veces). Devuelve el ratio a usar y rellena `informe`."""
    ratio = float(aj["ratio_duck"])
    tope = float(aj.get("duck_max_db", 6.0))
    hueco_max = float(aj.get("hueco_voz_max_s", 1.5))
    for intento in range(3):
        rutas = _extraer_pistas(video, entradas, filtros_voz, aj, ratio, dur, trabajo)
        res = _analizar_pistas(rutas, hueco_max)
        p90 = res.get("bajada_musica_p90_db")
        if p90 is None or p90 <= tope or ratio <= 1.05 or intento == 2:
            break
        k = (1.0 - 1.0 / ratio) * tope / p90          # la reducción de ganancia crece con (1 - 1/ratio)
        nuevo = max(1.05, 1.0 / (1.0 - k))
        informe.setdefault("ajustes_ducking", []).append({"ratio": round(ratio, 3), "bajada_p90_db": p90, "ratio_nuevo": round(nuevo, 3)})
        ratio = nuevo
    informe.update(res)
    informe["ratio_duck_usado"] = round(ratio, 3)
    informe["voz_lufs"] = _lufs_pico(rutas["vox"], crudo=True)[0]
    informe["musica_lufs"] = _lufs_pico(rutas["mus"], crudo=True)[0]
    informe["musica_con_ducking_lufs"] = _lufs_pico(rutas["fondo"], crudo=True)[0]
    for r in rutas.values():
        try: os.remove(r)
        except OSError: pass
    return ratio


def _masterizar(video, entradas, filtros, aj, salida, dur, trabajo, informe):
    """Máster a `master.lufs` (-14 LUFS, directiva 8/11): mezcla a wav float, loudnorm en dos pasadas (lineal) y pico
    real ≤ `master.pico_db`; un solo AAC al final. Devuelve True si escribió `salida`."""
    cfg = aj.get("master") if isinstance(aj.get("master"), dict) else {}
    objetivo, pico = float(cfg.get("lufs", -14.0)), float(cfg.get("pico_db", -1.0))
    wav = os.path.join(trabajo, "mezcla_previa.wav")
    r = subprocess.run(["ffmpeg", "-y", *entradas, "-filter_complex", ";".join(filtros), "-map", "[a]", "-t", f"{dur:.3f}",
                        "-c:a", "pcm_f32le", wav], capture_output=True, timeout=600)
    if r.returncode != 0:
        raise ErrorAPI(f"ffmpeg falló en la mezcla previa: {r.stderr.decode(errors='replace')[-300:]}")
    ln = f"loudnorm=I={objetivo}:TP={pico}:LRA=11"
    r = subprocess.run(["ffmpeg", "-nostats", "-i", wav, "-af", ln + ":print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, timeout=300)
    m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    informe["master"] = {"objetivo_lufs": objetivo, "antes_lufs": float(m["input_i"]), "antes_pico_dbtp": float(m["input_tp"])}
    lim = round(10 ** (pico / 20), 4)
    af = (f"{ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=44100,"
          f"alimiter=limit={lim}:level=false")
    r = subprocess.run(["ffmpeg", "-y", "-i", video, "-i", wav, "-af", af, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", salida],
                       capture_output=True, timeout=600)
    try: os.remove(wav)
    except OSError: pass
    if r.returncode != 0:
        raise ErrorAPI(f"ffmpeg falló en el máster: {r.stderr.decode(errors='replace')[-300:]}")
    i, pk = _lufs_pico(salida)
    informe["master"].update({"despues_lufs": i, "despues_pico_dbfs": pk})
    return True


def _mezclar_voz(video, tramos, wavs, aj, cadena, trabajo):
    entradas, filtros_voz = _grafo_voz(video, tramos, wavs, aj, cadena)
    ratio = float(aj["ratio_duck"])
    informe = {"fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"), "avisos": []}
    dur = None
    # 8/11/2026 (Mejora): se mide la mezcla (voz, música, ducking, huecos) y se corrige antes de dar el reel por bueno.
    try:
        dur = _duracion_media(video)
        ratio = _ajustar_ducking(video, entradas, filtros_voz, aj, dur, trabajo, informe)
    except Exception as e:
        informe["avisos"].append(f"medición de la mezcla no disponible ({str(e)[-120:]})")
        log(f"Mezcla: medición no disponible ({str(e)[-120:]}); se mezcla como antes")
    filtros = filtros_voz + _filtros_fondo(aj, ratio)
    filtros.append(f"[fondo][vox]amix=inputs=2:duration=first:normalize=0,alimiter=limit={aj['limite']}:level=false[a]")
    salida = os.path.join(trabajo, "con_voz.mp4")
    cfg = aj.get("master") if isinstance(aj.get("master"), dict) else {}
    hecho = False
    if dur and cfg.get("activo", True):
        try:
            hecho = _masterizar(video, entradas, filtros, aj, salida, dur, trabajo, informe)
        except Exception as e:
            informe["avisos"].append(f"máster no aplicado ({str(e)[-120:]})")
            log(f"Mezcla: máster a -14 LUFS no aplicado ({str(e)[-160:]}); se mezcla como antes")
    if not hecho:
        r = subprocess.run(["ffmpeg", "-y", *entradas, "-filter_complex", ";".join(filtros),
                            "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                            "-movflags", "+faststart", "-shortest", salida], capture_output=True, timeout=600)
        if r.returncode != 0:
            raise ErrorAPI(f"ffmpeg falló al mezclar la voz: {r.stderr.decode(errors='replace')[-400:]}")
    os.replace(salida, video)
    if informe.get("voz_sobre_musica_db") is not None and informe["voz_sobre_musica_db"] < 2.0:
        informe["avisos"].append(f"la voz solo sobresale {informe['voz_sobre_musica_db']} dB sobre la música mientras habla (revisar inteligibilidad)")
    if informe.get("huecos_voz"):
        informe["avisos"].append(f"huecos de voz > {aj.get('hueco_voz_max_s', 1.5)} s (solo suena la música): {informe['huecos_voz']}")
    mst = informe.get("master") or {}
    log("Mezcla: voz {} LUFS, música {} LUFS (con ducking {}), la música baja {} dB (p90) bajo la voz, ratio {}; "
        "máster {} -> {} LUFS, pico {} dBFS; huecos de voz: {}".format(
            informe.get("voz_lufs"), informe.get("musica_lufs"), informe.get("musica_con_ducking_lufs"),
            informe.get("bajada_musica_p90_db"), informe.get("ratio_duck_usado"), mst.get("antes_lufs"),
            mst.get("despues_lufs"), mst.get("despues_pico_dbfs"), informe.get("huecos_voz")))
    try:
        escribir_json(os.path.join(trabajo, "voz_musica.json"), informe)
    except Exception:
        pass


# ---------------------------------------------------------------- render
def carpetas_cola():
    if not os.path.isdir(COLA):
        return []
    salida = []
    for nombre in sorted(os.listdir(COLA)):
        carpeta = os.path.join(COLA, nombre)
        post = leer_json(os.path.join(carpeta, "post.json"))
        if post is None:
            continue
        if post.get("_solo_youtube"):   # 09/12/2026: pieza re-renderizada para YouTube (herramientas/guardia_youtube.py); Instagram/Facebook/TikTok ya la tienen
            continue
        try:
            cuando = leer_fecha(post["cuando"])
        except Exception as e:
            log(f"{nombre}: post.json sin 'cuando' válido ({e})")
            continue
        salida.append((cuando, carpeta, post))
    return sorted(salida, key=lambda x: x[0])


def asegurar_release():
    if gh("release", "view", RELEASE, check=False).returncode != 0:
        gh("release", "create", RELEASE, "--title", "Vídeos en cola",
           "--notes", "Vídeos renderizados pendientes de publicar. Se borran solos al publicarse.")


def audio_ig_para(nombre, con_voz, estilo=None):
    """Cancion de la biblioteca de Instagram para una pieza (equipo/musica_instagram.json), elegida por el nombre para
    que cada reel lleve una distinta y siempre la misma. None si esta apagado."""
    c = leer_json(os.path.join(EQUIPO, "musica_instagram.json")) or {}
    if not c.get("activo"):
        return None
    sys.path.insert(0, HERR_REEL)
    try:
        import pistas
        if pistas.hay_pistas():   # hay pistas reales en musica/: van dentro del video, no se usa la de Instagram
            return None
    except Exception:
        pass
    clave = (c.get("alias") or {}).get(estilo or "", None) or sorted(c["estilos"])[int(hashlib.md5(nombre.encode()).hexdigest(), 16) % len(c["estilos"])]
    ids = c["estilos"][clave]
    aid = ids[int(hashlib.md5((nombre + clave).encode()).hexdigest(), 16) % len(ids)]
    return {"audio_id": aid, "titulo": (c.get("titulos") or {}).get(aid, ""), "origen": "biblioteca de Instagram (colección libre de derechos)",
            "audio_volume": c["volumen_cancion_con_voz"] if con_voz else c["volumen_cancion_sin_voz"],
            "video_volume": 1.0 if con_voz else c["volumen_video_sin_voz"]}


MOODS_DEF = {"comedia": ["upbeat", "funny", "playful"], "datos": ["tech house", "house", "instrumental"],
             "app": ["upbeat", "house", "energetic"], "calido": ["calm", "acoustic", "piano"], "defecto": ["upbeat", "instrumental"]}


def mood_para(guion):
    """Humor de la pieza para elegir canción (12/11/2026): comedia (sketch), datos, app, cálido (mayores/cuidadores) o defecto."""
    g = leer_json(guion, None)
    if not isinstance(g, dict):
        return "defecto"
    txt = json.dumps(g, ensure_ascii=False).lower()
    if any(k in txt for k in ("medicator", "mayores", "cuidador", "pastilla")):
        return "calido"
    if any(isinstance(e, dict) and e.get("estilo") in ("avisos", "ab") for e in (g.get("escenas") or [])):
        return "app"   # 13/11/2026: escenas de interfaz F12/F13 (avisos, A contra B) = pieza de app, no sketch de humor
    return {"sketch": "comedia", "datos": "datos", "app": "app"}.get(str(g.get("modo") or "").lower(), "defecto")


def elegir_cancion_en_vivo(cfg, post):
    """Justo ANTES de publicar (12/11/2026, orden del dueño: «busca la música más usada y que se adapte al vídeo»): consulta
    GET /ig_audio con las búsquedas del humor de la pieza (equipo/musica_instagram.json → moods) y elige entre las canciones
    de la colección libre de derechos (is_ads_eligible no False). Instagram NO da el número de usos: el orden de resultados de
    la API (el que usa su propio buscador) es el único indicio de popularidad; se evitan las 12 últimas canciones usadas, se
    prefieren las instrumentales y se exige duración >= 90 s. Cualquier fallo = se queda la canción de render (post.audio_ig).
    Devuelve el dict audio_ig elegido o None."""
    c = leer_json(os.path.join(EQUIPO, "musica_instagram.json")) or {}
    ai = post.get("audio_ig")
    if not (c.get("buscar_en_vivo") and isinstance(ai, dict) and ai.get("audio_id")):
        return None
    usadas_f = os.path.join(EQUIPO, "canciones_usadas.json")
    usadas = leer_json(usadas_f, []) or []
    recientes = {u.get("audio_id") for u in usadas[-12:]}
    moods = dict(MOODS_DEF); moods.update(c.get("moods") or {})
    consultas = moods.get(ai.get("mood") or "defecto") or moods["defecto"]
    cand = []
    for q in consultas:
        try:
            r = api(cfg, "ig_audio", audio_type="music", user_id=cfg["ig_user_id"], search_query=q)
        except Exception as e:
            log(f"búsqueda de música «{q}» falló ({str(e)[-100:]})")
            continue
        for pos, x in enumerate(r.get("audio") or r.get("data") or []):
            if x.get("is_ads_eligible") is False or not x.get("audio_id") or (x.get("duration_in_ms") or 0) < 90000:
                continue
            instr = "instrumental" in str(x.get("title", "")).lower()
            cand.append((pos + (0 if instr else 6) + (50 if x["audio_id"] in recientes else 0), q, pos, x))
    if not cand:
        return None
    cand.sort(key=lambda z: z[0])
    _, q, pos, x = cand[0]
    nuevo = dict(ai)
    nuevo.update({"audio_id": str(x["audio_id"]), "titulo": "%s · %s" % (x.get("title", ""), x.get("display_artist", "")),
                  "origen": "biblioteca de Instagram (búsqueda en vivo «%s», puesto %d)" % (q, pos + 1)})
    usadas.append({"fecha": datetime.now(timezone.utc).isoformat(timespec="minutes"), "audio_id": nuevo["audio_id"],
                   "titulo": nuevo["titulo"], "mood": ai.get("mood"), "busqueda": q, "puesto": pos + 1,
                   "pieza": post.get("nombre") or post.get("titulo") or ""})
    escribir_json(usadas_f, usadas[-200:])
    log(f"Música elegida antes de publicar: {nuevo['titulo']} (búsqueda «{q}», puesto {pos + 1}, humor {ai.get('mood')})")
    return nuevo


def guion_tiene_voz(guion):
    """True si alguna escena del guion.json (ruta) tiene texto en "voz". Sin ninguna escena con voz = reel mudo (texto en
    pantalla + música): la canción va a pleno volumen. Si el guion no se puede leer, se supone que lleva voz (lo de antes)."""
    g = leer_json(guion, None)
    if not isinstance(g, dict) or not isinstance(g.get("escenas"), list):
        return True
    return any(str((e or {}).get("voz") or "").strip() for e in g["escenas"] if isinstance(e, dict))


def guion_sin_musica(guion, trabajo):
    """`guion` es la RUTA de un guion.json (no un dict). Escribe una copia con "musica": false en la carpeta de trabajo y
    devuelve su ruta. El "video" relativo se vuelve absoluto, porque hacer_reel.py lo resuelve respecto a la carpeta del guion.
    (10/11/2026, 4.ª ejecución: antes se hacía guion["musica"] = False sobre la ruta y los 7 reels fallaban con
    «'str' object does not support item assignment».) Si no se puede leer el guion, se devuelve tal cual."""
    g = leer_json(guion, None)
    if not isinstance(g, dict):
        return guion
    v = str(g.get("video") or "").strip()
    if v and not v.startswith("http") and not os.path.isabs(v):
        g["video"] = os.path.join(os.path.dirname(os.path.abspath(guion)), v)
    g["musica"] = False
    copia = os.path.join(trabajo, "guion_sin_musica.json")
    escribir_json(copia, g)
    return copia


def masterizar_externo(video):
    """Deja el vídeo en -14 LUFS y con el pico por debajo de -1 dBFS, midiendo el RESULTADO. Devuelve (LUFS inicial, pico inicial, resultado o None).
    23/12/2026 (676): el AAC sube el pico tras loudnorm (pedido -1,5, medido -0,76) y Calidad rechazaba la pieza; pedir más margen a
    loudnorm bajaba el volumen a -15,2. Ahora: ganancia medida + limitador, corrigiendo ambos con lo medido. Se queda el mejor intento."""
    def fallo(l, p):
        return max(0.0, (p if p is not None else -9) + 1.0) + max(0.0, abs((l if l is not None else -14.0) + 14.0) - 0.6)
    lufs0, pico0 = _lufs_pico(video)
    if fallo(lufs0, pico0) == 0 or lufs0 is None:
        return lufs0, pico0, None
    ganancia, techo, mejor = -14.0 - lufs0, -2.0, None
    mast, bueno = video + ".master.mp4", video + ".mejor.mp4"
    for _ in range(5):
        subprocess.run(["ffmpeg", "-hide_banner", "-y", "-i", video, "-map", "0:v:0", "-map", "0:a:0?", "-c:v", "copy",
                        "-af", f"volume={ganancia:.2f}dB,aresample=192000,alimiter=limit={10 ** (techo / 20):.4f}:level=false:attack=5:release=60,aresample=48000",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mast], check=True, capture_output=True, timeout=600)
        l, p = _lufs_pico(mast)
        if mejor is None or fallo(l, p) < fallo(*mejor):
            mejor = (l, p)
            os.replace(mast, bueno)
        if fallo(l, p) == 0:
            break
        if l is not None:
            ganancia += -14.0 - l
        if p is not None and p > -1.0:
            techo -= p + 1.3
    os.replace(bueno, video)
    return lufs0, pico0, mejor


def renderizar(cfg, carpeta, post):
    nombre = os.path.basename(carpeta)
    trabajo = os.path.join("/tmp", "render_" + nombre)
    shutil.rmtree(trabajo, ignore_errors=True)
    os.makedirs(trabajo)
    video = os.path.join(trabajo, "video.mp4")
    externo = str(post.get("video_externo") or "").strip()
    if externo.startswith("https://"):
        # vídeo ya terminado fuera del ciclo (p. ej. Neogest Studio): se descarga, se sube a la release y Calidad lo revisa
        descargar(externo, video)
        # 21/11/2026 (Calidad, orden del dueño «sin cuellos de botella»): si el vídeo externo llega fuera de -14 LUFS ±1 o
        # con pico real > -1 dB, el ciclo lo masteriza aquí (solo audio: loudnorm a -14 LUFS / pico -1,5; vídeo copiado),
        # 22/12/2026 (671): el margen de aquí es más estrecho que el de Calidad (±1); con -15,0 justo pasaba aquí y Calidad medía -15,2.
        # porque las sesiones no pueden subir mp4 corregidos a la release y eso dejaba piezas buenas bloqueadas días.
        try:
            lufs0, pico0, final = masterizar_externo(video)
            if final is not None:
                post["_master_ciclo"] = f"{datetime.now(timezone.utc).isoformat(timespec='seconds')}: LUFS {lufs0} / pico {pico0} -> {final[0]} / {final[1]}"
                log(f"{nombre}: vídeo externo masterizado en el ciclo (LUFS {lufs0}, pico {pico0} -> {final[0]} / {final[1]})")
        except Exception as e:
            log(f"{nombre}: máster del vídeo externo no disponible ({str(e)[-120:]}); se sube tal cual")
        # 18/11/2026 (Mejora, petición de Calidad 15/11): control de audio también sobre el mp4 externo. Informativo: no bloquea
        # la subida; deja control_audio.json en la carpeta con transcripción, silencios, pico y LUFS para que Calidad lo lea.
        try:
            guion_ext = os.path.join(carpeta, "guion.json")
            if os.path.exists(guion_ext):
                controlar_audio(video, [], [], {}, trabajo, guion=guion_ext)
                res_ext = dict(CONTROL_AUDIO)
            else:
                res_ext = {"aprobado": None, "avisos": ["sin guion.json: no se compara la voz con el guion"]}
            try:
                r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-af", "ebur128=peak=true", "-f", "null", "-"],
                                   capture_output=True, text=True, timeout=180).stderr
                m_l = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
                m_p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
                if m_l: res_ext["lufs"] = float(m_l[-1])
                if m_p: res_ext["pico_dbfs"] = float(m_p[-1])
                if res_ext.get("lufs") is not None and not (-15.5 <= res_ext["lufs"] <= -12.5):
                    res_ext.setdefault("avisos", []).append("LUFS fuera de -14 ±1,5")
                if res_ext.get("pico_dbfs") is not None and res_ext["pico_dbfs"] > -1.0:
                    res_ext.setdefault("avisos", []).append("pico real > -1 dB")
            except Exception as e:
                res_ext.setdefault("avisos", []).append("medición de LUFS no disponible: " + str(e)[-80:])
            escribir_json(os.path.join(carpeta, "control_audio.json"), res_ext)
            log(f"{nombre}: control de audio del vídeo externo: aprobado={res_ext.get('aprobado')} LUFS={res_ext.get('lufs')} pico={res_ext.get('pico_dbfs')}")
        except Exception as e:
            log(f"{nombre}: control de audio del vídeo externo no disponible ({str(e)[-120:]}); no se bloquea")
        asset = os.path.join(trabajo, f"{nombre}.mp4")
        os.replace(video, asset)
        asegurar_release()
        gh("release", "upload", RELEASE, asset, "--clobber")
        post["renderizado"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        post["asset"] = f"{nombre}.mp4"
        post["_video_externo_usado"] = post.pop("video_externo")
        post.pop("_error_render", None)
        post.pop("_control_audio_fallo", None)
        escribir_json(os.path.join(carpeta, "post.json"), post)
        shutil.rmtree(trabajo, ignore_errors=True)
        caducar_calidad(carpeta, "vídeo externo subido " + post["renderizado"])
        log(f"{nombre}: vídeo externo subido a la release '{RELEASE}' (Calidad debe evaluarlo)")
        return
    if os.path.exists(os.path.join(carpeta, "remaster.json")):
        oid = post.get("original_id")
        if not oid:
            raise ErrorAPI("remaster.json sin 'original_id' en post.json")
        url = api(cfg, str(oid), fields="media_url").get("media_url")
        if not url:
            raise ErrorAPI("Instagram no da el vídeo original (puede tener música con licencia)")
        original = os.path.join(trabajo, "original.mp4")
        descargar(url, original)
        cmd = [sys.executable, os.path.join(HERR_REEL, "remaster.py"), original,
               os.path.join(carpeta, "remaster.json"), video]
    elif os.path.exists(os.path.join(carpeta, "guion.json")):
        cmd = None  # reel nuevo: voz primero y después el render ajustado a la voz (renderizar_guion)
    else:
        raise ErrorAPI("Falta guion.json o remaster.json")
    locucion = os.path.join(trabajo, "video.locucion.json")
    if cmd is None:
        guion = grabar_pantalla_guion(os.path.join(carpeta, "guion.json"), trabajo)
        guion = resolver_videos_guion(cfg, guion, trabajo)
        # 12/11/2026 (Mejora, orden del dueño «la música tiene que resaltar»): un reel SIN voz (texto en pantalla + música) lleva
        # la canción a volumen_cancion_sin_voz (1,0) y no a 0,5/0,35: antes se mandaba siempre como «con voz» y quedaba enterrada.
        ig = audio_ig_para(nombre, guion_tiene_voz(guion))
        if ig:
            ig["mood"] = mood_para(guion)   # humor de la pieza: la canción definitiva se busca justo antes de publicar   # 10/11/2026: la musica la pone Instagram al publicar; el video lleva solo la voz (y los efectos)
            guion = guion_sin_musica(guion, trabajo)
            post["audio_ig"] = ig
        else:
            post.pop("audio_ig", None)
        g_sk = leer_json(guion, None)   # sketch y datos: la portada es el fotograma 0 (cara en primer plano + texto gigante; Calidad B7)
        if isinstance(g_sk, dict) and g_sk.get("modo") in ("sketch", "datos") and post.get("portada_ms") is None:
            post["portada_ms"] = 0
        motor = renderizar_guion(guion, video, trabajo)
        if os.path.exists(locucion):
            shutil.copy(locucion, os.path.join(carpeta, "locucion.json"))
        if os.path.exists(os.path.join(trabajo, "voz_musica.json")):   # LUFS de voz y música por reel (para Calidad)
            shutil.copy(os.path.join(trabajo, "voz_musica.json"), os.path.join(carpeta, "voz_musica.json"))
        if motor:
            post["motor_voz"] = motor
        mj = os.path.join(trabajo, "video.musica.json")   # pista real de musica/ usada por hacer_reel.py
        if os.path.exists(mj):
            m = leer_json(mj) or {}
            post["musica"] = {k: m.get(k) for k in ("titulo", "autor", "licencia", "url", "archivo", "bpm")}
            if m.get("atribucion") and m["atribucion"] not in post.get("texto", ""):
                # 15/11/2026: fuera la atribución de un render anterior (otra pista): solo la de la música que suena
                limpio = "\n".join(l for l in post.get("texto", "").split("\n") if not l.startswith('Música: "'))
                post["texto"] = limpio.rstrip() + "\n\n" + m["atribucion"]
    else:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200, cwd=HERR_REEL)
        if r.returncode != 0 or not os.path.exists(video):
            raise ErrorAPI(f"El generador falló: {(r.stderr or r.stdout)[-500:]}")
        if os.path.exists(locucion):
            shutil.copy(locucion, os.path.join(carpeta, "locucion.json"))
            motor = anadir_voz(video, locucion, trabajo)
            if os.path.exists(os.path.join(trabajo, "voz_musica.json")):
                shutil.copy(os.path.join(trabajo, "voz_musica.json"), os.path.join(carpeta, "voz_musica.json"))
            if motor:
                post["motor_voz"] = motor
    if CONTROL_AUDIO and not CONTROL_AUDIO.get("aprobado", True):
        # el reel NO se sube ni se publica; queda anotado en post.json y control_audio.json. No se reintenta hasta que cambie el guion.
        gj = os.path.join(carpeta, "guion.json")
        post["_control_audio_fallo"] = {"fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"), "bloqueos": CONTROL_AUDIO.get("bloqueos"),
                                        "guion_md5": hashlib.md5(open(gj, "rb").read()).hexdigest() if os.path.exists(gj) else ""}
        escribir_json(os.path.join(carpeta, "control_audio.json"), dict(CONTROL_AUDIO))
        escribir_json(os.path.join(carpeta, "post.json"), post)
        shutil.rmtree(trabajo, ignore_errors=True)
        raise ControlAudioFallo("control de audio: " + "; ".join(CONTROL_AUDIO.get("bloqueos") or [])[:300])
    asset = os.path.join(trabajo, f"{nombre}.mp4")
    os.replace(video, asset)
    asegurar_release()
    gh("release", "upload", RELEASE, asset, "--clobber")
    post["renderizado"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    post["asset"] = f"{nombre}.mp4"
    post.pop("_error_render", None)
    post.pop("_control_audio_fallo", None)
    if CONTROL_AUDIO:
        post["control_audio"] = {"aprobado": CONTROL_AUDIO.get("aprobado"), "duracion_s": CONTROL_AUDIO.get("duracion_s")}
        # 15/11/2026 (Mejora): el control_audio.json de la carpeta se reescribe también al APROBAR; antes se quedaba el del último
        # fallo y Calidad rechazaba 323-325 por un «silencio de 0,83 s» de un render que ya no existía.
        escribir_json(os.path.join(carpeta, "control_audio.json"), dict(CONTROL_AUDIO))
    escribir_json(os.path.join(carpeta, "post.json"), post)
    shutil.rmtree(trabajo, ignore_errors=True)
    if caducar_calidad(carpeta, "re-render del ciclo " + post["renderizado"]):
        log(f"{nombre}: re-renderizado; su aprobación de Calidad anterior queda caducada (Calidad debe reevaluarlo)")
    log(f"{nombre}: renderizado con voz y subido a la release '{RELEASE}'")


class ControlAudioFallo(Exception):
    pass


def _recortes_mod():
    """herramientas/recortes.py (30/11/2026) o None: un fallo de los recortes nunca debe romper el ciclo de los capítulos."""
    try:
        sys.path.insert(0, os.path.join(BASE, "herramientas"))
        import recortes
        return recortes
    except Exception as e:
        log(f"recortes no disponible ({str(e)[-120:]})")
        return None


def recortes_activos():
    """Interruptor de los recortes (equipo/control/recortes.json → activo). Sin el módulo o con el fichero roto, apagado: los capítulos no dependen de esto."""
    r = _recortes_mod()
    try:
        return bool(r and r.publicacion_permitida())
    except Exception:
        return False


def capitulos_primero(piezas):
    """30/11/2026: en cada pasada se publica antes un capítulo que un recorte (solo sale un reel por pasada); el orden entre capítulos no cambia."""
    return sorted(piezas, key=lambda x: x[2].get("tipo") == "recorte")


def renderizar_pendientes(cfg):
    hechos = 0
    if os.environ.get("OMITIR_RENDER") == "1":   # ciclo.yml: falta el motor de voz o faster-whisper; no se gastan intentos
        log("Render omitido: ciclo.yml avisó de que falta un motor de voz o faster-whisper ")
        return
    limite = MAX_RENDERS
    for _, carpeta, post in capitulos_primero(carpetas_cola()):   # 30/11/2026: los capítulos se descargan y masterizan antes que los recortes
        if post.get("renderizado") or post.get("tipo") in ("carrusel", "imagen", "historia") or hechos >= limite:
            continue
        nombre = os.path.basename(carpeta)
        if post.get("tipo") == "recorte" and not recortes_activos():
            continue   # recortes apagados (equipo/control/recortes.json): ni se descargan ni se masterizan
        bloq = post.get("_control_audio_fallo")
        gj = os.path.join(carpeta, "guion.json")
        if isinstance(bloq, dict) and bloq.get("guion_md5") and os.path.exists(gj) and \
                hashlib.md5(open(gj, "rb").read()).hexdigest() == bloq["guion_md5"]:
            continue   # falló el control de audio con este mismo guion: no se vuelve a renderizar hasta que cambie
        # 20/11/2026 (bug real, Claude Code): piezas de un motor externo (Neogest Studio, agente telefónico…) que
        # TODAVÍA no tienen su vídeo (post.json sin "video_externo") no se intentan renderizar aquí: ni tienen
        # remaster.json, ni un guion.json con "escenas" (hacer_reel.py). Antes se gastaban los 3 intentos contra
        # un KeyError/"Falta guion.json" y la pieza acababa en errores/ sin que el motor externo hubiera podido
        # terminarla; ahora se espera sin consumir intentos ni ensuciar el registro.
        # 29/11/2026 (bug real en producción): el ciclo renderizaba con hacer_reel.py (música Kevin MacLeod, «cámara de
        # vigilancia», 33 s) episodios de El Jambo (eps.json) y piezas con spec.json, que SOLO renderizan render_episodios.yml
        # y render_piezas.yml, y les escribía «renderizado»/«asset» falsos. Con el pipeline actual el ciclo ya no renderiza
        # vídeos nuevos (se desactiva el camino hacer_reel.py): solo descarga y masteriza lo que ya trae video_externo y
        # remasteriza lo que lleva remaster.json. Una pieza sin vídeo real espera; nunca se publica.
        if not str(post.get("video_externo") or "").strip() and (os.path.exists(os.path.join(carpeta, "eps.json")) or os.path.exists(os.path.join(carpeta, "spec.json"))):
            continue   # sin video_externo: lo renderizan render_episodios.yml / render_piezas.yml, nunca el ciclo
        if not str(post.get("video_externo") or "").strip() and not os.path.exists(os.path.join(carpeta, "remaster.json")):
            continue   # sin vídeo externo ni remaster: el ciclo no lo renderiza (camino hacer_reel.py desactivado)
        try:
            renderizar(cfg, carpeta, post)
            hechos += 1
        except ControlAudioFallo as e:
            log(f"{nombre}: NO se publica, {e}")
        except Exception as e:
            intentos = post.get("_intentos_render", 0) + 1
            post["_intentos_render"] = intentos
            post["_error_render"] = str(e)[:400]
            escribir_json(os.path.join(carpeta, "post.json"), post)
            log(f"{nombre}: error al renderizar ({intentos}/3): {e}")
            if intentos >= 3:
                mover(carpeta, ERRORES, {"error": f"Render: {e}"})


# ---------------------------------------------------------------- publicar
def mover(carpeta, destino, resultado):
    os.makedirs(destino, exist_ok=True)
    escribir_json(os.path.join(carpeta, "resultado.json"), resultado)
    final = os.path.join(destino, os.path.basename(carpeta))
    if os.path.exists(final):
        final += "_" + datetime.now().strftime("%H%M%S")
    shutil.move(carpeta, final)
    return final


def esperar_contenedor(cfg, cid, max_seg=900):
    inicio = time.time()
    while time.time() - inicio < max_seg:
        r = api(cfg, cid, fields="status_code,status")
        estado = r.get("status_code")
        if estado == "FINISHED":
            return
        if estado in ("ERROR", "EXPIRED"):
            raise ErrorAPI(f"Instagram rechazó el vídeo: {r.get('status', estado)}")
        time.sleep(10)
    raise ErrorAPI("Instagram tardó demasiado en procesar el vídeo")


def subir_y_esperar(cfg, cid, video, uri=None):
    uri = uri or f"https://rupload.facebook.com/ig-api-upload/{cfg['version']}/{cid}"
    with open(video, "rb") as f:
        datos = f.read()
    peticion(uri, "POST", cuerpo=datos, timeout=600, cabeceras={
        "Authorization": f"OAuth {cfg['page_token']}", "offset": "0", "file_size": str(len(datos)),
        "Content-Type": "application/octet-stream"})
    esperar_contenedor(cfg, cid)


class _SinRedireccion(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def url_directa_release(nombre):
    """URL directa (firmada, sin redirección) del asset de la release 'cola'. Solo funciona con el repo PÚBLICO.
    Instagram descarga el vídeo desde ahí con video_url. La firma dura minutos: se pide justo antes de usarla.
    25/11/2026 (el dueño: «no quiero más fallos de conexión al repo»): el 404 no siempre era repo privado —
    un asset recién subido a la release tarda unos segundos en propagarse por la CDN de GitHub antes de poder
    descargarse. Antes esto se trataba como fallo definitivo a la primera; ahora se reintenta con espera breve
    antes de darse por vencido, para que una pieza no pierda un intento de publicación por pura carrera."""
    repo = os.environ.get("GITHUB_REPOSITORY", "Deisputnik/neogestlab-redes")
    url = f"https://github.com/{repo}/releases/download/{RELEASE}/{urllib.parse.quote(nombre)}"
    opener = urllib.request.build_opener(_SinRedireccion)
    ultimo = None
    for intento, espera in enumerate((0, 3, 8)):
        if espera:
            time.sleep(espera)
        try:
            opener.open(urllib.request.Request(url, method="HEAD"), timeout=60)
            return url
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                return e.headers["Location"]
            ultimo = e
            if e.code != 404:
                break  # otro código (p.ej. 403) no es una carrera de propagación: no insistir
    raise ErrorAPI(f"el vídeo no es descargable desde la release ({ultimo.code}); ¿el repositorio es privado?")


def _externo_publico(post):
    """URL pública del MISMO fichero que hay en la release (los vídeos de Neogest Studio se suben tal cual, byte a byte)."""
    if (post or {}).get("_cierre_corregido"):
        return None   # 22/12/2026: la URL original lleva el cierre retirado; la versión buena está en la release «cola» (667 salió con el antiguo)
    u = (post or {}).get("_video_externo_usado") or (post or {}).get("video_externo")
    return u if isinstance(u, str) and u.startswith("https://") else None


def crear_contenedor_url(cfg, params, video, post=None):
    p = {k: v for k, v in params.items() if k != "upload_type"}
    # 23/11/2026: con el repo privado la release da 404 y este plan B estaba muerto (517 agotó 2 de sus 3 intentos a las
    # 17:10-17:17: 8 subidas directas fallidas y ninguna alternativa). Si la pieza viene de Neogest Studio, Instagram
    # descarga el mismo fichero de su URL pública (media.base44.com); la release solo se usa si no hay esa URL.
    p["video_url"] = _externo_publico(post) or url_directa_release(os.path.basename(video))
    try:
        r = api(cfg, f"{cfg['ig_user_id']}/media", "POST", **p)
        esperar_contenedor(cfg, r["id"])
    except ErrorAPI as e:
        if "audio_configuration" not in p:
            raise
        log(f"audio de Instagram rechazado en el contenedor por URL ({str(e)[-160:]}); se publica sin él")
        p.pop("audio_configuration")
        r = api(cfg, f"{cfg['ig_user_id']}/media", "POST", **p)
        esperar_contenedor(cfg, r["id"])
    return r["id"]


def _nota_cancion(post, params):
    """Si el reel debia llevar cancion de Instagram y no se aplico, se deja dicho en el resultado: el dueno la añade a mano
    despues de publicar (editar el reel > Audio)."""
    ai = post.get("audio_ig")
    if not (isinstance(ai, dict) and ai.get("audio_id")):
        return {}
    if "audio_configuration" in params:
        return {"cancion_instagram": ai.get("titulo") or ai["audio_id"]}
    return {"cancion_instagram": None, "falta_cancion": "Instagram no aplico la cancion; añadela editando el reel (Audio): sugerida «%s»" % (ai.get("titulo") or ai["audio_id"])}


def _subir_directo(cfg, params, video, intentos=2, espera=20):
    """Contenedor nuevo + subida directa del vídeo, con reintentos en la misma pasada (no gasta intentos de la pieza)."""
    ultimo = None
    for n in range(intentos):
        time.sleep(espera)
        try:
            r = api(cfg, f"{cfg['ig_user_id']}/media", "POST", **params)
            subir_y_esperar(cfg, r["id"], video, r.get("uri"))
            return r["id"]
        except ErrorAPI as e:
            ultimo = e
            if n + 1 < intentos:
                log(f"subida directa fallida otra vez ({str(e)[-120:]}); reintento {n + 2}/{intentos}")
    raise ultimo


def publicar_reel(cfg, video, post):
    params = {"media_type": "REELS", "upload_type": "resumable",
              "caption": con_atribucion(pie_instagram(limpiar(post.get("texto", ""), "instagram")), post.get("motor_voz")),
              "share_to_feed": "true" if post.get("compartir_en_feed", True) else "false"}
    if post.get("portada_ms") is not None:
        params["thumb_offset"] = str(int(post["portada_ms"]))
    # Reel de prueba (trial reel): Instagram lo enseña primero solo a no seguidores.
    # post.json: "prueba_no_seguidores": true (se gradúa solo si rinde, SS_PERFORMANCE) o "MANUAL".
    prueba = post.get("prueba_no_seguidores")
    if prueba:
        estrategia = "MANUAL" if str(prueba).upper() == "MANUAL" else "SS_PERFORMANCE"
        params["trial_params"] = json.dumps({"graduation_strategy": estrategia})
    # 10/11/2026: cancion de la biblioteca de Instagram (API de audio; ver equipo/audios_instagram.json). post.json:
    # "audio_ig": {"audio_id": "...", "audio_volume": 0.8, "video_volume": 1.0}. Si Instagram la rechaza, se publica sin ella
    # (el reel lleva su musica horneada o solo la voz).
    ai = post.get("audio_ig")
    try:
        vivo = elegir_cancion_en_vivo(cfg, post)
        if vivo:
            ai = post["audio_ig"] = vivo
    except Exception as e:
        log(f"búsqueda de música en vivo no disponible ({str(e)[-120:]}); se usa la de render")
    if isinstance(ai, dict) and ai.get("audio_id"):
        params["audio_configuration"] = json.dumps({
            "audio_id": str(ai["audio_id"]), "audio_volume": float(ai.get("audio_volume", 0.8)),
            "video_volume": float(ai.get("video_volume", 1.0))})
    r = None
    if "audio_configuration" in params:   # primero con la cancion; si Instagram no la acepta, sin ella
        try:
            r = api(cfg, f"{cfg['ig_user_id']}/media", "POST", **params)
        except ErrorAPI as e:
            log(f"audio de Instagram rechazado por la API ({str(e)[-200:]}); se publica sin él")
            params.pop("audio_configuration")
    if r is None:
        try:
            r = api(cfg, f"{cfg['ig_user_id']}/media", "POST", **params)
        except ErrorAPI as e:
            if "trial_params" not in params:
                raise
            log(f"reel de prueba rechazado por la API ({e}); se publica como reel normal")
            params.pop("trial_params")
            prueba = None
            r = api(cfg, f"{cfg['ig_user_id']}/media", "POST", **params)
    cid = r["id"]
    metodo = None
    try:
        subir_y_esperar(cfg, cid, video, r.get("uri"))
    except ErrorAPI as e:
        # 23/11/2026 (orden del dueño: «no quiero fallos ni embudos»): la subida directa falla a ratos con
        # «ProcessingFailedError» y al repetirla entra (519: falló a las 09:11 y entró a las 09:12, pero gastó 1 de
        # los 3 intentos de la pieza y perdió el reel de prueba). Con el repo privado el plan B de video_url ya no
        # existe (la release da 404), así que el reintento se hace AQUÍ, en la misma pasada: primero el mismo tipo de
        # reel otra vez, después como reel normal, y solo al final video_url (por si el repo vuelve a ser público).
        log(f"subida directa fallida ({str(e)[-160:]}); se reintenta en esta misma pasada")
        cid = None
        if _externo_publico(post):
            # Plan B fiable y rápido: Instagram baja el vídeo de su URL pública. Conserva el reel de prueba si lo era.
            try:
                cid = crear_contenedor_url(cfg, params, video, post)
                metodo = "video_url"
                log("publicado por video_url desde la URL pública del vídeo (la subida directa falló)")
            except ErrorAPI as e0:
                log(f"video_url desde la URL pública también falló ({str(e0)[-160:]}); se sigue con la subida directa")
        if cid is None:
            try:
                cid = _subir_directo(cfg, params, video, intentos=1 if "trial_params" in params else 2)
            except ErrorAPI as e1:
                if "trial_params" in params:
                    log(f"reel de prueba: fallo al subir/procesar ({str(e1)[-160:]}); se publica como reel normal")
                    params.pop("trial_params")
                    prueba = None
                    try:
                        cid = _subir_directo(cfg, params, video, intentos=2)
                    except ErrorAPI as e2:
                        log(f"subida directa fallida ({str(e2)[-120:]}); se reintenta con video_url")
                else:
                    log(f"subida directa fallida ({str(e1)[-120:]}); se reintenta con video_url")
        if cid is None:
            cid = crear_contenedor_url(cfg, params, video, post)
            metodo = "video_url"
    mid = api(cfg, f"{cfg['ig_user_id']}/media_publish", "POST", creation_id=cid)["id"]
    enlace = ""
    try:
        enlace = api(cfg, mid, fields="permalink").get("permalink", "")
    except ErrorAPI:
        pass
    res = {"media_id": mid, "enlace": enlace, "prueba_no_seguidores": bool(prueba), **_nota_cancion(post, params)}
    if metodo:
        res["metodo"] = metodo
    return res


def _historia_por_url(cfg, medio):
    """Plan B (22/12/2026: 666 y 671 se quedaron sin historia): se cuelga el mismo fichero en la release y lo descarga Instagram."""
    copia = os.path.splitext(medio)[0] + "_hist_url.mp4"
    shutil.copy(medio, copia)
    gh("release", "upload", RELEASE, copia, "--clobber")
    try:
        return crear_contenedor_url(cfg, {"media_type": "STORIES"}, copia)
    finally:
        gh("release", "delete-asset", RELEASE, os.path.basename(copia), "-y", check=False)


def reintentar_historias(cfg):
    """Repite la historia de Instagram que falló en lo publicado en las últimas 20 h: una por pasada, 3 intentos como mucho."""
    ahora = datetime.now(timezone.utc)
    for f in sorted(glob.glob(os.path.join(PUBLICADOS, "*", "resultado.json"))):
        res = leer_json(f) or {}
        h = res.get("historia")
        if not (isinstance(h, dict) and h.get("estado") == "error" and res.get("publicado")) or h.get("intentos", 1) >= 4 \
                or ahora - _fecha_utc(res["publicado"]) > timedelta(hours=20):
            continue
        carpeta = os.path.dirname(f)
        post = leer_json(os.path.join(carpeta, "post.json")) or {}
        if not post.get("asset"):
            continue
        trabajo = tempfile.mkdtemp()
        try:
            ruta = os.path.join(trabajo, os.path.basename(post["asset"]))
            gh("release", "download", RELEASE, "-p", post["asset"], "-D", trabajo, "--clobber", check=False)
            if not os.path.exists(ruta):
                url = post.get("_video_externo_usado") or ""
                if not url.startswith("https://"):
                    continue
                urllib.request.urlretrieve(url, ruta)
                post.pop("_cierre_corregido", None)   # el original siempre lleva el cierre retirado
            if necesita_cierre(post, carpeta):
                poner_cierre(ruta, ruta + ".cierre.mp4")
                os.replace(ruta + ".cierre.mp4", ruta)
            nueva = historia_de_publicacion(cfg, video=ruta)
            nueva["intentos"] = h.get("intentos", 1) + 1
            res["historia"] = nueva
            escribir_json(f, res)
            log(f"{os.path.basename(carpeta)}: historia repetida: {nueva['estado']}")
        finally:
            shutil.rmtree(trabajo, ignore_errors=True)
        return


def historia_de_publicacion(cfg, video=None, carpeta=None):
    """Norma del dueño (22/12/2026): toda publicación nueva de Instagram sale también en la historia. Nunca lanza."""
    try:
        if video:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "herramientas"))
            import facebook
            medio = facebook.video_para_historia(video)
            try:
                cid = _subir_directo(cfg, {"media_type": "STORIES", "upload_type": "resumable"}, medio, intentos=2)
            except ErrorAPI as e:
                log(f"historia: subida directa fallida ({str(e)[-120:]}); se prueba por URL")
                cid = _historia_por_url(cfg, medio)
            mid = api(cfg, f"{cfg['ig_user_id']}/media_publish", "POST", creation_id=cid)["id"]
        else:
            mid = publicar_historia(cfg, carpeta, {})["media_id"]
        log(f"historia de Instagram publicada ({mid})")
        return {"estado": "publicada", "media_id": mid}
    except Exception as e:
        log(f"historia de Instagram no publicada (la publicación sí): {str(e)[-160:]}")
        return {"estado": "error", "error": str(e)[-200:]}


def puede_publicar(carpeta):
    """Solo permite publicar con Calidad aprobada y nota mínima, o con aprobación expresa del dueño.
    29/11/2026: una pieza con eps.json (El Jambo) o spec.json nunca se publica sin vídeo real (video_externo, o
    _video_externo_usado una vez masterizado), ni con la aprobación del dueño."""
    if os.path.exists(os.path.join(carpeta, "eps.json")) or os.path.exists(os.path.join(carpeta, "spec.json")):
        pj = leer_json(os.path.join(carpeta, "post.json"), {}) or {}
        if not (str(pj.get("video_externo") or "").strip() or str(pj.get("_video_externo_usado") or "").strip()):
            return False
    if (leer_json(os.path.join(carpeta, "post.json"), {}) or {}).get("_retenida"):   # 31/12/2026: esperando a que el dueño la vea
        return False
    cal = leer_json(os.path.join(carpeta, "calidad.json"))
    if not isinstance(cal, dict):
        return False
    if cal.get("aprobado_por") == "dueño":
        return True
    if cal.get("caducado"):   # caducado = la pieza se re-renderizó después de la revisión de Calidad
        return False
    try:
        nota = float(cal.get("nota", 0))
    except (TypeError, ValueError):
        nota = 0
    return cal.get("aprobado") is True and nota >= NOTA_MINIMA


def publicar_carrusel(cfg, carpeta, post):
    """Publica una imagen o un carrusel (2-10 imágenes JPG en <carpeta>/slides/, en orden alfabético).
    Instagram descarga cada imagen desde raw.githubusercontent.com (el repo es público)."""
    repo = os.environ.get("GITHUB_REPOSITORY", "Deisputnik/neogestlab-redes")
    rama = os.environ.get("GITHUB_REF_NAME", "main")
    carpeta_rel = os.path.relpath(carpeta, os.path.dirname(os.path.abspath(__file__)))
    imgs = sorted(f for f in os.listdir(os.path.join(carpeta, "slides")) if f.lower().endswith((".jpg", ".jpeg")))[:10]
    if not imgs:
        raise ErrorAPI("el carrusel no tiene imágenes en slides/")
    # raw.githubusercontent no le vale a Instagram («Only photo or video can be accepted»): se usa la CDN
    # pública jsDelivr del repo público, fijada al commit del ciclo para que no sirva una versión vieja.
    ref = os.environ.get("GITHUB_SHA") or rama
    urls = [f"https://cdn.jsdelivr.net/gh/{repo}@{ref}/{urllib.parse.quote(carpeta_rel)}/slides/{urllib.parse.quote(f)}" for f in imgs]
    comprobar_url_publica(urls[0])
    # Diagnóstico: comprobar desde el runner que la primera imagen se descarga como JPEG.
    try:
        with urllib.request.urlopen(urllib.request.Request(urls[0], headers={"User-Agent": "facebookexternalhit/1.1"}), timeout=60) as r0:
            log(f"imagen de prueba {urls[0]} -> {r0.status} {r0.headers.get('Content-Type')} {len(r0.read())} bytes")
    except Exception as e0:
        log(f"imagen de prueba {urls[0]} -> no se descarga: {e0}")

    def contenedor_imagen(u, **extra):
        try:
            return api(cfg, f"{cfg['ig_user_id']}/media", "POST", image_url=u, **extra)["id"]
        except ErrorAPI as e1:
            # Plan B: subir la imagen a la release 'cola' y pasar a Instagram la URL directa firmada.
            nombre = f"{os.path.basename(carpeta)}__{os.path.basename(urllib.parse.unquote(u))}"
            local = os.path.join(carpeta, "slides", os.path.basename(urllib.parse.unquote(u)))
            log(f"image_url rechazada ({str(e1)[:80]}); se prueba desde la release como {nombre}")
            copia = os.path.join("/tmp", nombre)
            shutil.copyfile(local, copia)
            gh("release", "upload", RELEASE, copia, "--clobber")
            return api(cfg, f"{cfg['ig_user_id']}/media", "POST", image_url=url_directa_release(nombre), **extra)["id"]

    if len(urls) == 1:
        r = {"id": contenedor_imagen(urls[0], caption=pie_instagram(limpiar(post.get("texto", ""), "instagram")))}
        cid = r["id"]
    else:
        hijos = []
        for u in urls:
            h = contenedor_imagen(u, is_carousel_item="true")
            esperar_contenedor(cfg, h, max_seg=300)
            hijos.append(h)
        cid = api(cfg, f"{cfg['ig_user_id']}/media", "POST", media_type="CAROUSEL",
                  children=",".join(hijos), caption=pie_instagram(limpiar(post.get("texto", ""), "instagram")))["id"]
    esperar_contenedor(cfg, cid, max_seg=300)
    mid = api(cfg, f"{cfg['ig_user_id']}/media_publish", "POST", creation_id=cid)["id"]
    enlace = ""
    try:
        enlace = api(cfg, mid, fields="permalink").get("permalink", "")
    except ErrorAPI:
        pass
    return {"media_id": mid, "enlace": enlace, "tipo": "carrusel" if len(urls) > 1 else "imagen", "imagenes": len(urls)}


def comprobar_url_publica(url):
    """Instagram descarga las imágenes él mismo: si la URL no da una imagen (repo privado, CDN caída), no se intenta."""
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers={"Range": "bytes=0-15"}), timeout=60)
        tipo = r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        raise SinURLPublica(f"la imagen no es pública ({e.code} en {url.split('/gh/')[-1][:80]}); ¿el repositorio es privado?")
    except Exception as e:
        raise SinURLPublica(f"no se pudo comprobar la imagen ({e})")
    if not tipo.startswith("image/"):
        raise SinURLPublica(f"la URL de la imagen no devuelve una imagen ({tipo})")


def quitar_imagenes(carpeta):
    """Tras publicar, las imágenes salen del árbol (quedan en el historial de git): jsDelivr solo sirve repos
    de hasta 50 MB y mide el árbol entero del commit, así que publicados/ no debe ir acumulando JPG (8/11/2026)."""
    shutil.rmtree(os.path.join(carpeta, "slides"), ignore_errors=True)
    shutil.rmtree(os.path.join(carpeta, "control"), ignore_errors=True)


def cancion_para_historia(cfg, carpeta, post):
    """Canción de la biblioteca de Instagram para una historia en vídeo. APAGADO por defecto: probado dos veces el 12/11/2026
    (workflow audios_ig con historia=true) y la API rechaza audio_configuration en STORIES («Invalid parameter», código 100,
    subcódigo 2207065); por eso las historias llevan la música DENTRO del vídeo (demo_app.video_historia, máster -14 LUFS).
    Si Meta lo abre algún día: equipo/musica_instagram.json → "historias_con_cancion": true (y volver a pasar la prueba).
    Usa post.audio_ig si ya viene; si no, la elige por el estilo de la música del vídeo y, si está activa, la búsqueda en
    vivo. Nunca lanza: cualquier fallo = None (se publica como antes)."""
    try:
        c = leer_json(os.path.join(EQUIPO, "musica_instagram.json")) or {}
        if not c.get("activo") or c.get("historias_con_cancion") is not True:
            return None
        ai = post.get("audio_ig")
        if not (isinstance(ai, dict) and ai.get("audio_id")):
            mus = post.get("musica") if isinstance(post.get("musica"), dict) else {}
            ai = audio_ig_para(os.path.basename(carpeta), False, mus.get("estilo"))
            if not ai:
                return None
            ai["mood"] = "calido" if "medicator" in os.path.basename(carpeta).lower() else "app"
        ai = dict(ai, audio_volume=1.0, video_volume=0.0)
        try:
            vivo = elegir_cancion_en_vivo(cfg, dict(post, audio_ig=ai, nombre=os.path.basename(carpeta)))
            if vivo:
                ai = vivo
        except Exception as e:
            log(f"historia: búsqueda de música en vivo no disponible ({str(e)[-120:]}); se usa la de la lista")
        return ai
    except Exception as e:
        log(f"historia: no se pudo elegir canción de Instagram ({str(e)[-160:]})")
        return None


def publicar_historia(cfg, carpeta, post):
    """Historia (8/11/2026): "tipo": "historia". Imagen = primer JPG de <carpeta>/slides/ (servido por jsDelivr fijado
    al commit, como los carruseles); vídeo = post["asset"] de la release 'cola' (video_url). Instagram no admite texto
    en las historias por API: el texto va dentro de la imagen."""
    repo = os.environ.get("GITHUB_REPOSITORY", "Deisputnik/neogestlab-redes")
    ref = os.environ.get("GITHUB_SHA") or os.environ.get("GITHUB_REF_NAME", "main")
    carpeta_rel = os.path.relpath(carpeta, os.path.dirname(os.path.abspath(__file__)))
    sl = os.path.join(carpeta, "slides")
    imgs = sorted(f for f in os.listdir(sl) if f.lower().endswith((".jpg", ".jpeg"))) if os.path.isdir(sl) else []
    if post.get("asset"):
        imgs = []   # historia en vídeo con música (8/11/2026): manda el vídeo de la release aunque haya imágenes
    extra = {}
    if imgs:
        url = f"https://cdn.jsdelivr.net/gh/{repo}@{ref}/{urllib.parse.quote(carpeta_rel)}/slides/{urllib.parse.quote(imgs[0])}"
        comprobar_url_publica(url)
        r = api(cfg, f"{cfg['ig_user_id']}/media", "POST", media_type="STORIES", image_url=url)
        esperar_contenedor(cfg, r["id"], max_seg=300)
    elif post.get("asset"):
        base = dict(media_type="STORIES", video_url=url_directa_release(post["asset"]))
        r = None
        # 12/11/2026 (queja del dueño: «las historias publicadas están sin música de Instagram»): se pide a Instagram una
        # canción de su biblioteca igual que en los reels (audio_configuration). Con canción, el sonido del vídeo va a 0
        # (lleva música generada por código y no deben sonar dos a la vez). Si Instagram no la acepta en historias,
        # se publica como antes (con la música del vídeo) y queda dicho en el resultado.
        cancion = cancion_para_historia(cfg, carpeta, post)
        if cancion:
            try:
                r = api(cfg, f"{cfg['ig_user_id']}/media", "POST", audio_configuration=json.dumps({
                    "audio_id": str(cancion["audio_id"]), "audio_volume": float(cancion.get("audio_volume", 1.0)),
                    "video_volume": float(cancion.get("video_volume", 0.0))}), **base)
                esperar_contenedor(cfg, r["id"])
            except ErrorAPI as e:
                log(f"historia: Instagram no aceptó la canción «{cancion.get('titulo') or cancion['audio_id']}» "
                    f"({str(e)[-200:]}); se publica con la música del vídeo")
                extra = {"cancion_instagram": None, "falta_cancion": "Instagram rechazó la canción en la historia: " + str(e)[-200:]}
                r, cancion = None, None
        if r is None:
            r = api(cfg, f"{cfg['ig_user_id']}/media", "POST", **base)
            esperar_contenedor(cfg, r["id"])
        elif cancion:
            extra = {"cancion_instagram": cancion.get("titulo") or cancion["audio_id"], "audio_ig": cancion}
    else:
        raise ErrorAPI("la historia no tiene imagen en slides/ ni 'asset' de vídeo")
    mid = api(cfg, f"{cfg['ig_user_id']}/media_publish", "POST", creation_id=r["id"])["id"]
    if post.get("asset") and not imgs:
        gh("release", "delete-asset", RELEASE, post["asset"], "-y", check=False)
    return {"media_id": mid, "tipo": "historia", "medio": "imagen" if imgs else "video", **extra}


def publicar_en_youtube(video, post, nombre):
    """Orden del dueño 12/11/2026: cada reel publicado en Instagram sale también como YouTube Short.
    Nunca rompe la publicación de Instagram: cualquier fallo queda anotado en resultado.json["youtube"]."""
    if post.get("youtube", {}).get("omitir"):
        return {"estado": "omitido"}
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "herramientas"))
        import youtube
        if post.get("tipo") == "recorte":   # 30/11/2026: un recorte solo sube si después caben los capítulos que faltan hoy (cuota de YouTube ≈ 6 subidas al día)
            import atrasos
            hechas, _ = atrasos._publicadas_hoy("youtube")
            if not _recortes_mod().hay_cupo_recorte(hechas, atrasos.MAX_POR_CANAL["youtube"], _recortes_mod().capitulos_pendientes_hoy(datetime.now(timezone.utc))):
                log(f"{nombre}: YouTube omitido para el recorte (se deja sitio a los capítulos de hoy)")
                if post.get("sustituye"):   # un sustituto tiene que salir: queda como error para que se reintente
                    return {"estado": "error", "error": "sin cupo hoy"}
                return {"estado": "omitido", "motivo": "tope diario de YouTube reservado a los capítulos"}
        res = youtube.subir_short(video, post)
        log(f"{nombre}: YouTube {res.get('estado')} {res.get('enlace', '')}")
        return res
    except Exception as e:
        log(f"{nombre}: YouTube falló (Instagram sí publicado): {str(e)[-200:]}")
        return {"estado": "error", "error": str(e)[-300:]}


def publicar_en_facebook(medio, post, nombre, tipo):
    """Orden del dueño 12/11/2026: todo lo que sale en Instagram sale también en la página de Facebook (herramientas/facebook.py).
    tipo "reel" (medio = ruta del mp4) o "foto" (medio = carpeta con slides/). Nunca rompe Instagram: el error queda en resultado.json["facebook"]."""
    if post.get("facebook", {}).get("omitir"):
        return {"estado": "omitido"}
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "herramientas"))
        import facebook
        try:   # 27/11/2026 (biblia §11.3 punto 6): tope diario TOTAL de Facebook (ciclo + atrasos), 4 al día
            import atrasos
            hechas, _ = atrasos._publicadas_hoy("facebook")
            if hechas >= atrasos.MAX_POR_CANAL["facebook"]:
                log(f"{nombre}: Facebook omitido, tope diario de {atrasos.MAX_POR_CANAL['facebook']} alcanzado (biblia §11.3)")
                return {"estado": "omitido", "motivo": "tope diario de Facebook (biblia §11.3)"}
            if post.get("tipo") == "recorte" and not _recortes_mod().hay_cupo_recorte(
                    hechas, atrasos.MAX_POR_CANAL["facebook"], _recortes_mod().capitulos_pendientes_hoy(datetime.now(timezone.utc))):
                log(f"{nombre}: Facebook omitido para el recorte (se deja sitio a los capítulos de hoy)")
                if post.get("sustituye"):   # un sustituto tiene que salir: queda como error para que se reintente
                    return {"estado": "error", "error": "sin cupo hoy"}
                return {"estado": "omitido", "motivo": "tope diario de Facebook reservado a los capítulos"}
        except Exception as e:
            log(f"{nombre}: no se pudo comprobar el tope de Facebook, se publica igual: {str(e)[-120:]}")
        res = facebook.publicar_reel(medio, post) if tipo == "reel" else facebook.publicar_foto(medio, post)
        log(f"{nombre}: Facebook {res.get('estado')} {res.get('enlace', '')}")
        return res
    except Exception as e:
        try:
            msg = facebook._limpio(e)
        except Exception:
            msg = "error"
        log(f"{nombre}: Facebook falló (Instagram sí publicado): {msg[-200:]}")
        return {"estado": "error", "error": msg[-300:]}


def publicar_atrasos(cfg):
    """Colas de atrasos (atrasos/facebook.json y youtube.json): hasta 6 al día por canal, 09:00-22:00 Madrid. Aislado de Instagram."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "herramientas"))
    import atrasos
    for canal in ("facebook", "youtube"):
        try:
            r = atrasos.publicar(canal)
            if r.get("estado") in ("publicado", "error"):
                log(f"atrasos {canal}: {r.get('estado')} {r.get('id')} {r.get('enlace', r.get('error', ''))}")
        except Exception as e:
            log(f"atrasos {canal}: fallo aislado ({str(e)[-160:]})")


REINTENTOS_RED = 4          # reintentos por canal y pieza
REINTENTO_DIAS = 7          # solo piezas publicadas en Instagram en los últimos 7 días
REINTENTO_SEPARACION = 50   # minutos desde lo último publicado en ese canal (las pasadas son cada hora; atrasos usa 60)


def _redes_pendientes(res, post):
    """Canales (youtube, facebook) en los que el reel NO salió y todavía se puede reintentar."""
    pend = []
    for canal in ("youtube", "facebook"):
        v = res.get(canal)
        if (post.get(canal) or {}).get("omitir") or not isinstance(v, dict):
            continue
        if v.get("estado") in ("error", "sin_credenciales") and int(v.get("_reintentos", 0)) < REINTENTOS_RED:
            pend.append(canal)
    return pend


def _fecha_utc(texto):
    d = datetime.fromisoformat(str(texto).strip().replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def reintentar_redes(cfg):
    """23/11/2026 (orden del dueño: «no quiero fallos ni embudos», las tres redes). Si YouTube o Facebook fallan al publicar
    un reel (token caducado, sin credenciales, error puntual), se reintenta solo en las pasadas siguientes hasta que salga.
    Antes el fallo se anotaba en resultado.json, el vídeo se borraba de la release y nadie lo repetía: 349, 350, 352 y 406
    se quedaron sin YouTube y/o Facebook. Una pieza por pasada y canal, la más reciente primero. Respeta el horario
    (09-22 Madrid), el tope diario del canal (dejando sitio a lo que hoy aún espera en cola/) y 50 min desde lo último del canal.
    El vídeo sale de la release 'cola' y, si ya no está, del propio reel de Instagram (media_url)."""
    madrid = timezone(timedelta(hours=1))
    try:
        from zoneinfo import ZoneInfo
        madrid = ZoneInfo("Europe/Madrid")
    except Exception:
        pass
    ahora = datetime.now(timezone.utc)
    if not (9 <= ahora.astimezone(madrid).hour < 22):
        return
    hoy = ahora.astimezone(madrid).date()
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "herramientas"))
    import atrasos
    publicadas = []
    for f in glob.glob(os.path.join(PUBLICADOS, "*", "resultado.json")):
        r = leer_json(f)
        if isinstance(r, dict) and r.get("publicado"):
            publicadas.append((os.path.dirname(f), r))
    # lo aprobado que hoy aún espera en cola/: tiene preferencia sobre los reintentos (cupo y separación)
    reserva = 0
    for cuando, carpeta, post in carpetas_cola():
        if cuando.astimezone(madrid).date() == hoy and post.get("tipo", "reel") == "reel" and puede_publicar(carpeta):
            reserva += 1
    for canal in ("youtube", "facebook"):
        n_hoy, ultima = atrasos._publicadas_hoy(canal)
        for _, r in publicadas:
            v = r.get(canal)
            if not (isinstance(v, dict) and v.get("estado") == "publicado"):
                continue
            try:
                t = _fecha_utc(v.get("publicado") or r["publicado"])
            except Exception:
                continue
            ultima = max(ultima, t) if ultima else t
            if canal == "facebook" and t.astimezone(madrid).date() == hoy:
                n_hoy += 1   # en YouTube ya los cuenta atrasos._publicadas_hoy
        if n_hoy + reserva >= atrasos.MAX_POR_CANAL.get(canal, atrasos.MAX_DIA):
            continue
        if ultima and ahora - ultima < timedelta(minutes=REINTENTO_SEPARACION):
            continue
        candidatas = []
        for carpeta, r in publicadas:
            post = leer_json(os.path.join(carpeta, "post.json")) or {}
            if (post.get("tipo", "reel") != "reel" and not post.get("sustituye")) or not r.get("media_id") or canal not in _redes_pendientes(r, post):
                continue
            try:
                t = _fecha_utc(r["publicado"])
            except Exception:
                continue
            if ahora - t <= timedelta(days=REINTENTO_DIAS):
                candidatas.append((t, carpeta, r, post))
        if not candidatas:
            continue
        _, carpeta, r, post = max(candidatas, key=lambda x: x[0])
        nombre = os.path.basename(carpeta)
        trabajo = os.path.join("/tmp", "red_" + nombre)
        shutil.rmtree(trabajo, ignore_errors=True)
        os.makedirs(trabajo)
        previo = r[canal]
        try:
            asset = post.get("asset") or (nombre + ".mp4")
            video = os.path.join(trabajo, asset)
            if gh("release", "download", RELEASE, "-p", asset, "-D", trabajo, "--clobber", check=False).returncode != 0 \
                    or not os.path.exists(video):
                url = api(cfg, r["media_id"], fields="media_url").get("media_url")
                if not url:
                    raise ErrorAPI("el vídeo ya no está en la release e Instagram no da media_url")
                descargar(url, video)
            else:   # si viene de Instagram (rama de arriba) es lo ya publicado; el de la release puede llevar el cierre antiguo
                cierre_vigente(video, post, carpeta)
            log(f"{nombre}: reintento de {canal} ({int(previo.get('_reintentos', 0)) + 1}/{REINTENTOS_RED}; antes: {previo.get('estado')})")
            res = publicar_en_youtube(video, post, nombre) if canal == "youtube" else publicar_en_facebook(video, post, nombre, "reel")
        except Exception as e:
            res = {"estado": "error", "error": str(e)[-300:]}
            log(f"{nombre}: reintento de {canal} sin vídeo: {str(e)[-200:]}")
        finally:
            shutil.rmtree(trabajo, ignore_errors=True)
        res["_reintentos"] = int(previo.get("_reintentos", 0)) + 1
        if res.get("estado") == "publicado":
            res["publicado"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            res["recuperado"] = True
        elif res.get("estado") == "sin_credenciales":
            res["_reintentos"] = int(previo.get("_reintentos", 0))   # faltan secretos: no gasta reintento
        r[canal] = res
        escribir_json(os.path.join(carpeta, "resultado.json"), r)
        if not _redes_pendientes(r, post) and post.get("asset"):
            gh("release", "delete-asset", RELEASE, post["asset"], "-y", check=False)


def recuperar_por_token():
    """22/12/2026 (bug real: 668 y 663 acabaron en errores/ al anularse el permiso de Meta): lo que cayó solo por el permiso vuelve a cola/."""
    vueltas = []
    for carpeta in sorted(glob.glob(os.path.join(ERRORES, "*"))):
        res = leer_json(os.path.join(carpeta, "resultado.json"), {}) or {}
        post = leer_json(os.path.join(carpeta, "post.json"), {}) or {}
        destino = os.path.join(COLA, os.path.basename(carpeta))
        if not es_fallo_token(res.get("error")) or not post.get("cuando") or os.path.exists(destino):
            continue
        if datetime.now(timezone.utc) - leer_fecha(post["cuando"]) > ESPERA_TOKEN_MAX:
            continue
        post.pop("_intentos", None)
        post["_espera_token"] = True
        escribir_json(os.path.join(carpeta, "post.json"), post)
        os.remove(os.path.join(carpeta, "resultado.json"))
        shutil.move(carpeta, destino)
        log(f"{os.path.basename(carpeta)}: vuelve a cola/; solo falló el permiso de Meta")
        vueltas.append(os.path.basename(carpeta))
    return vueltas


def esperar_token(carpeta, post, nombre, video=None):
    """El permiso de Meta falla: la pieza espera en cola/ sin gastar intentos y, si es un reel, sale ya en YouTube (una sola vez)."""
    post["_espera_token"] = True
    if video and not post.get("_youtube_hecho") and os.path.exists(video):
        res = publicar_en_youtube(video, post, nombre)
        if res.get("estado") == "publicado":
            res.setdefault("publicado", datetime.now(timezone.utc).isoformat(timespec="seconds"))
            post["_youtube_hecho"] = res
    escribir_json(os.path.join(carpeta, "post.json"), post)
    log(f"{nombre}: espera el permiso de Meta sin gastar intento" + (" (YouTube ya publicado)" if post.get("_youtube_hecho") else ""))


def cierre_vigente(ruta, post, carpeta):
    """22/12/2026 (orden del dueño: «pide tu prueba gratuita» en ningún sitio): antes de subir un episodio a ninguna red, sus últimos
    3 s pasan a ser el cierre vigente (herramientas/cierre_nuevo.py). El vídeo corregido sustituye al de la release «cola».
    Si falla, lanza: es preferible no publicar a publicar la frase retirada."""
    if not necesita_cierre(post, carpeta):
        return
    nuevo = ruta + ".cierre.mp4"
    poner_cierre(ruta, nuevo)
    os.replace(nuevo, ruta)
    gh("release", "upload", RELEASE, ruta, "--clobber")
    post["_cierre_corregido"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    escribir_json(os.path.join(carpeta, "post.json"), post)
    log(f"{os.path.basename(carpeta)}: cierre vigente puesto en el vídeo (bola del mundo, sin prueba gratuita)")


def publicar_pendientes(cfg):
    ahora = datetime.now(timezone.utc)
    sin_cdn = None  # si las imágenes no son públicas, carruseles e historias esperan sin gastar intentos
    # 12/12/2026 (orden del dueño: los rehechos van INDEPENDIENTES del flujo normal): en cada pasada sale como mucho un reel del flujo normal
    # (capítulo, promo, «¿Sabías que?»…) Y, además, como mucho un rehecho. Un rehecho nunca ocupa el sitio del reel normal ni espera detrás de él.
    reel_normal_hecho = rehecho_hecho = False
    token_caido = False   # 22/12/2026: con el permiso de Meta caído se sigue publicando en YouTube y no se gastan intentos
    for cuando, carpeta, post in capitulos_primero(carpetas_cola()):
        if cuando > ahora or not (post.get("renderizado") or post.get("tipo") in ("carrusel", "imagen", "historia")):
            continue
        if post.get("tipo") not in ("carrusel", "imagen", "historia"):
            if (post.get("rehecho") and rehecho_hecho) or (not post.get("rehecho") and reel_normal_hecho):
                continue
        if post.get("tipo") == "recorte" and not recortes_activos():
            continue   # interruptor apagado: el recorte espera en cola/ (caduca a las 36 h como cualquier pieza)
        nombre = os.path.basename(carpeta)
        if token_caido and (post.get("_youtube_hecho") or post.get("tipo") in ("carrusel", "imagen", "historia")):
            continue
        if ahora - cuando > (ESPERA_TOKEN_MAX if post.get("_espera_token") else timedelta(hours=36)):
            mover(carpeta, ERRORES, {"error": "Caducado: más de 36 h después de su hora"})
            log(f"{nombre}: caducado, movido a errores/")
            continue
        if not puede_publicar(carpeta):
            log_no_publicado(nombre)
            continue
        if sin_cdn and post.get("tipo") in ("carrusel", "imagen", "historia"):
            continue
        log(f"{nombre}: publicando…")
        trabajo = os.path.join("/tmp", "pub_" + nombre)
        shutil.rmtree(trabajo, ignore_errors=True)
        os.makedirs(trabajo)
        if post.get("tipo") == "historia":
            # Las historias no cuentan para el límite de una publicación por pasada ni bloquean la cola.
            try:
                res = publicar_historia(cfg, carpeta, post)
                res["publicado"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                quitar_imagenes(mover(carpeta, PUBLICADOS, res))
                log(f"{nombre}: historia publicada ({res.get('media_id')})")
            except SinURLPublica as e:
                sin_cdn = str(e)
                log(f"{nombre}: espera sin gastar intento (y el resto de carruseles e historias de esta pasada): {e}")
            except Exception as e:
                if es_fallo_token(e):
                    token_caido = True
                    esperar_token(carpeta, post, nombre)
                    continue
                intentos = post.get("_intentos", 0) + 1
                post["_intentos"] = intentos
                escribir_json(os.path.join(carpeta, "post.json"), post)
                log(f"{nombre}: fallo al publicar la historia {intentos}/3: {e}")
                if intentos >= 3:
                    mover(carpeta, ERRORES, {"error": str(e), "intentos": intentos})
            finally:
                shutil.rmtree(trabajo, ignore_errors=True)
            continue
        try:
            if post.get("tipo") in ("carrusel", "imagen"):
                res = publicar_carrusel(cfg, carpeta, post)
                res["publicado"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                res["historia"] = historia_de_publicacion(cfg, carpeta=carpeta)
                res["facebook"] = publicar_en_facebook(carpeta, post, nombre, "foto")
                quitar_imagenes(mover(carpeta, PUBLICADOS, res))
                log(f"{nombre}: publicado {res.get('enlace')}")
                continue
            gh("release", "download", RELEASE, "-p", post["asset"], "-D", trabajo, "--clobber")
            cierre_vigente(os.path.join(trabajo, post["asset"]), post, carpeta)
            res = publicar_reel(cfg, os.path.join(trabajo, post["asset"]), post)
            res["publicado"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            res["youtube"] = post.get("_youtube_hecho") or publicar_en_youtube(os.path.join(trabajo, post["asset"]), post, nombre)
            res["facebook"] = publicar_en_facebook(os.path.join(trabajo, post["asset"]), post, nombre, "reel")
            res["historia"] = historia_de_publicacion(cfg, video=os.path.join(trabajo, post["asset"]))
            mover(carpeta, PUBLICADOS, res)
            # 23/11/2026: si YouTube o Facebook han fallado, el vídeo se queda en la release para que
            # reintentar_redes() lo vuelva a subir en las pasadas siguientes; se borra cuando ya está en las tres.
            if post.get("tipo") == "recorte" or not _redes_pendientes(res, post):   # un recorte no se reintenta en YouTube/Facebook (no quita cupo a los capítulos)
                gh("release", "delete-asset", RELEASE, post["asset"], "-y", check=False)
            log(f"{nombre}: publicado {res.get('enlace')}")
        except SinURLPublica as e:
            sin_cdn = str(e)
            log(f"{nombre}: espera sin gastar intento (y el resto de carruseles e historias de esta pasada): {e}")
            continue
        except Exception as e:
            if es_fallo_token(e):
                token_caido, ya_en_youtube = True, bool(post.get("_youtube_hecho"))
                esperar_token(carpeta, post, nombre, os.path.join(trabajo, post.get("asset") or "-"))
                if ya_en_youtube or not post.get("_youtube_hecho"):
                    continue   # no ha salido nada: el hueco de esta pasada sigue libre para la siguiente pieza
                if post.get("rehecho"):
                    rehecho_hecho = True
                else:
                    reel_normal_hecho = True
                continue
            intentos = post.get("_intentos", 0) + 1
            post["_intentos"] = intentos
            escribir_json(os.path.join(carpeta, "post.json"), post)
            log(f"{nombre}: fallo al publicar {intentos}/3: {e}")
            if intentos >= 3:
                mover(carpeta, ERRORES, {"error": str(e), "intentos": intentos})
            if post.get("tipo") == "recorte":
                continue   # un recorte que falla NO corta la pasada: los capítulos que quedan por mirar siguen su camino
        finally:
            shutil.rmtree(trabajo, ignore_errors=True)
        if post.get("rehecho"):   # un reel normal y un rehecho por pasada, cada uno en su carril (12/12/2026)
            rehecho_hecho = True
        else:
            reel_normal_hecho = True
        if reel_normal_hecho and rehecho_hecho:
            break


def añadir_utm_a_enlaces(texto, medio, campaña):
    def etiquetar(match):
        url = match.group()
        sufijo = ""
        while url and url[-1] in ".,;:!?)]}":
            sufijo = url[-1] + sufijo
            url = url[:-1]
        partes = urllib.parse.urlsplit(url)
        if partes.scheme not in ("http", "https") or not partes.netloc:
            return match.group()
        utm = {"utm_source": "instagram", "utm_medium": medio, "utm_campaign": campaña}
        query = [(k, v) for k, v in urllib.parse.parse_qsl(partes.query, keep_blank_values=True)
                 if k not in utm]
        query.extend(utm.items())
        url = urllib.parse.urlunsplit(partes._replace(query=urllib.parse.urlencode(query)))
        return url + sufijo

    return re.sub(r"https?://[^\s<>\"']+", etiquetar, texto or "")


# ---------------------------------------------------------------- comentarios
def responder_comentarios(cfg, maximo=15):
    hechos = set(leer_json(RESPONDIDOS, []) or [])
    enviados = 0
    limite = datetime.now(timezone.utc) - timedelta(days=7)
    for carpeta in sorted(glob.glob(os.path.join(PUBLICADOS, "*"))):
        post = leer_json(os.path.join(carpeta, "post.json"), {}) or {}
        res = leer_json(os.path.join(carpeta, "resultado.json"), {}) or {}
        clave = (post.get("palabra_clave") or "").strip().lower()
        respuesta = (post.get("respuesta") or "").strip()
        mid = res.get("media_id")
        if not (clave and respuesta and mid) or res.get("borrado_en_ig"):
            continue
        try:
            if leer_fecha(res.get("publicado", "")) < limite:
                continue
        except Exception:
            pass
        try:
            datos = api(cfg, f"{mid}/comments", fields="id,text,username", limit=50).get("data", [])
        except ErrorAPI as e:
            if "subcódigo 33" in str(e) or "does not exist" in str(e):
                # La publicación ya no existe en Instagram (archivada o borrada): se marca y no se vuelve a consultar.
                res["borrado_en_ig"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                escribir_json(os.path.join(carpeta, "resultado.json"), res)
                log(f"{os.path.basename(carpeta)}: ya no existe en Instagram; se deja de leer sus comentarios")
            else:
                log(f"{os.path.basename(carpeta)}: no se pudieron leer comentarios: {e}")
            continue
        for c in datos:
            if enviados >= maximo:
                break
            if c["id"] in hechos or c.get("username") == cfg.get("ig_username"):
                continue
            if clave not in (c.get("text") or "").lower():
                continue
            try:
                respuesta_utm = añadir_utm_a_enlaces(respuesta, "comment_reply", os.path.basename(carpeta))
                api(cfg, f"{c['id']}/replies", "POST",
                    message=f"@{c.get('username', '')} {respuesta_utm}".strip())
                hechos.add(c["id"])
                enviados += 1
                time.sleep(3)
            except ErrorAPI as e:
                log(f"No se pudo responder a un comentario: {e}")
                break
    escribir_json(RESPONDIDOS, sorted(hechos))
    if enviados:
        log(f"Comentarios respondidos: {enviados}")


def comentarios_con_resumen(cfg):
    """Orden del dueño (27/12/2026): comentario con resumen, pregunta e invitación en cada vídeo (herramientas/comentario_resumen.py)."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "herramientas"))
    import comentario_resumen

    def instagram(mid, texto):
        r = api(cfg, f"{mid}/comments", "POST", message=texto)
        hechos = set(leer_json(RESPONDIDOS, []) or [])   # que el respondedor no conteste a nuestro propio comentario
        if r.get("id"):
            escribir_json(RESPONDIDOS, sorted(hechos | {r["id"]}))

    comentario_resumen.comentar(instagram, log=log)


# ---------------------------------------------------------------- estadísticas
METRICAS_REEL = ["reach", "views", "saved", "shares", "comments", "likes", "total_interactions",
                 "ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]
METRICAS_OTRO = ["reach", "views", "saved", "shares", "total_interactions"]


def metricas(cfg, mid, nombres):
    try:
        r = api(cfg, f"{mid}/insights", metric=",".join(nombres))
        return {m["name"]: (m.get("values") or [{}])[0].get("value") for m in r.get("data", [])}
    except ErrorAPI:
        salida = {}
        for n in nombres:
            try:
                r = api(cfg, f"{mid}/insights", metric=n)
                for m in r.get("data", []):
                    salida[m["name"]] = (m.get("values") or [{}])[0].get("value")
            except ErrorAPI:
                salida[n] = None
        return salida


def actualizar_estadisticas(cfg):
    cuenta = api(cfg, cfg["ig_user_id"], fields="username,followers_count,follows_count,media_count")
    medios = api(cfg, f"{cfg['ig_user_id']}/media", limit=30,
                 fields="id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count").get("data", [])
    for m in medios:
        m["metricas"] = metricas(cfg, m["id"], METRICAS_REEL if m.get("media_product_type") == "REELS" else METRICAS_OTRO)
        if m.get("media_product_type") == "REELS":
            ruta = os.path.join(ORIGINALES, f"{m['id']}.json")
            if not os.path.exists(ruta):
                escribir_json(ruta, {k: m.get(k) for k in ("id", "caption", "timestamp", "permalink",
                                                          "like_count", "comments_count")})
    historial = (leer_json(ESTADISTICAS, {}) or {}).get("historial_cuenta", [])
    historial.append({"fecha": datetime.now(timezone.utc).isoformat(timespec="minutes"),
                      "seguidores": cuenta.get("followers_count")})
    escribir_json(ESTADISTICAS, {"actualizado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                 "cuenta": cuenta, "posts": medios, "historial_cuenta": historial[-400:]})
    log(f"Estadísticas actualizadas ({len(medios)} posts, {cuenta.get('followers_count')} seguidores)")


def estadisticas_viejas(horas=6):
    datos = leer_json(ESTADISTICAS, {}) or {}
    try:
        return datetime.now(timezone.utc) - leer_fecha(datos["actualizado"]) > timedelta(hours=horas)
    except Exception:
        return True


# ---------------------------------------------------------------- principal
def liberar_rerender():
    """22/12/2026 (bug real: 4 capítulos parados y 2 huecos perdidos el 21/12): pedir un re-render con «renderizado»: false dejando
    «_video_externo_usado» bloqueaba la pieza para siempre: los renderizadores la saltaban (ya tenía vídeo) y el ciclo no la publicaba
    (sin renderizar). «renderizado» false + «_video_externo_usado» solo puede ser un re-render pedido: se quita el vídeo antiguo para que
    render_episodios.yml / render_piezas.yml la hagan de nuevo, y se caduca su Calidad (era de otro vídeo)."""
    liberadas = []
    for _, carpeta, post in carpetas_cola():
        if post.get("renderizado") or post.get("video_externo") or not post.get("_video_externo_usado"):
            continue
        if not (os.path.exists(os.path.join(carpeta, "eps.json")) or os.path.exists(os.path.join(carpeta, "spec.json"))):
            continue   # sin eps.json ni spec.json nadie podría volver a hacer el vídeo: no se toca
        for k in ("_video_externo_usado", "asset", "_intentos_render"):
            post.pop(k, None)
        escribir_json(os.path.join(carpeta, "post.json"), post)
        caducar_calidad(carpeta, "re-render pedido")
        nombre = os.path.basename(carpeta)
        log(f"{nombre}: re-render pedido; se libera para que lo haga el renderizador")
        liberadas.append(nombre)
    return liberadas


def ciclo():
    cfg = cargar_config()
    for d in (COLA, PUBLICADOS, REVISION, ERRORES, ORIGINALES):
        os.makedirs(d, exist_ok=True)
    # 8/11/2026: primero se publica lo que ya toca y después se renderiza (renderizar tarda minutos por reel
    # y retrasaba las publicaciones); al final otra pasada de publicar por si algo se renderizó con hora pasada.
    pasos = [("liberar re-render", lambda _cfg: liberar_rerender()), ("recuperar por permiso", lambda _cfg: recuperar_por_token()), ("publicar", publicar_pendientes), ("renderizar", renderizar_pendientes),
             ("publicar", publicar_pendientes), ("reintento de redes", reintentar_redes), ("reintento de historias", reintentar_historias), ("atrasos", publicar_atrasos),
             ("comentarios", responder_comentarios), ("comentario con resumen", comentarios_con_resumen)]
    if estadisticas_viejas() or os.environ.get("FORZAR_ESTADISTICAS"):
        pasos.append(("estadísticas", actualizar_estadisticas))
        pasos.append(("motor de crecimiento", lambda _cfg: subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "herramientas", "motor_crecimiento.py")], check=True)))
    for nombre, paso in pasos:
        try:
            paso(cfg)
        except Exception as e:
            log(f"Error en {nombre}: {e}")
    recortar_registro()


def estado():
    cfg = cargar_config()
    r = api(cfg, cfg["ig_user_id"], fields="username,followers_count")
    print(f"Conexión OK: @{r.get('username')} · {r.get('followers_count')} seguidores")
    for cuando, carpeta, post in carpetas_cola():
        print(f"  {cuando.isoformat()}  {os.path.basename(carpeta)}  renderizado={bool(post.get('renderizado'))}")


if __name__ == "__main__":
    orden = sys.argv[1] if len(sys.argv) > 1 else "ciclo"
    {"ciclo": ciclo, "estado": estado}.get(orden, ciclo)()
