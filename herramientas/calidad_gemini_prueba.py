#!/usr/bin/env python3
"""PRUEBA EXPERIMENTAL (11/12/2026), NO DEFINITIVA, NO ENGANCHADA A NADA: ¿puede Gemini (gratis) hacer de evaluador de Calidad
en lugar de la API de Anthropic (`herramientas/calidad_api.py`)?

Hoy, si los créditos de Anthropic se agotan, Calidad (nota >= 90) para y nada se publica. Este script toma piezas YA evaluadas por
«Calidad (API)» (carpetas con calidad.json), las vuelve a evaluar con Gemini a ciegas (sin enseñarle la nota ni los motivos de la
evaluación anterior) y compara. NO escribe calidad.json en ningún sitio, no toca cola/, publicados/, equipo/control/ ni calidad_api.py
(solo lo importa para reutilizar tal cual su sistema, su contexto y sus reglas mecánicas: V7/V8). Solo cambia el modelo.

Qué recibe Gemini (igual que Anthropic): el mismo prompt de sistema (`calidad_api._sistema()`), el mismo contexto de pieza
(`calidad_api._bloque_contexto`: post.json, guion/spec, control_audio.json, bloque de versión V7/V8) y, SI EL VÍDEO SIGUE DISPONIBLE (URL en
post.json), el mismo resultado de `inspeccionar_video` (ffprobe, silencios, LUFS/pico y 7 fotogramas + logo de referencia).
El vídeo se borra tras publicar (DIRECTIVA §0.7): las piezas publicadas se evalúan SOLO con lo que queda en el repo (post, guion/spec,
control_audio). Esa parte del criterio no se puede comparar y el informe lo dice pieza a pieza (columna «modo»).

CONTROL DE SENSIBILIDAD: como casi todo lo evaluado por Anthropic está aprobado (sesgo de supervivencia: solo quedan piezas buenas), se
añaden hasta 4 piezas «mutantes»: una pieza real aprobada con UN defecto de texto inyectado que el estándar manda rechazar (embudo
«comenta X y te envío», la palabra «moraleja», falta del cierre obligatorio, función inventada). No tienen nota de Anthropic: se mide
si Gemini las rechaza.

Claves: solo secretos de Actions (GEMINI_API_KEY, GEMINI_API_KEY_2..10) vía gemini_claves.py; nunca se imprimen ni se guardan.
Cuota: máximo 20 piezas (incluidos mutantes) = ~20 llamadas + reintentos acotados (MAX_LLAMADAS). Para no gastar la cuota del Guionista
NO se usa su modelo principal (gemini-4-hydrogen) y se empieza por la última clave presente.
Uso:  python3 herramientas/calidad_gemini_prueba.py [--seco]      (--seco: elige piezas y arma los prompts sin llamar a Gemini)
Salida: $CALIDAD_GEMINI_SALIDA (por defecto /tmp/calidad_gemini) → resultado.md, resultado.json y se imprime en el log.
"""
import argparse
import base64
import collections
import datetime
import glob
import json
import math
import os
import re
import shutil
import sys
import tempfile
import time
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calidad_api as CA          # solo lectura: sistema, contexto, inspección de vídeo y reglas mecánicas
import gemini_claves as GC        # claves (nunca se imprimen), rotación y clasificación de errores
import version_guion as vg

N_PIEZAS = min(20, int(os.environ.get("CALIDAD_GEMINI_N", "20")))   # tope duro: 20 (orden del dueño)
N_MUTANTES = 4
MAX_LLAMADAS = int(os.environ.get("CALIDAD_GEMINI_MAX_LLAMADAS", "45"))   # tope de peticiones HTTP a Gemini en toda la prueba
PAUSA_S = float(os.environ.get("CALIDAD_GEMINI_PAUSA_S", "8"))            # entre piezas: no pasar de los tokens/minuto del plan gratuito
SALIDA = os.environ.get("CALIDAD_GEMINI_SALIDA", "/tmp/calidad_gemini")
FUENTES = ("cola", "publicados", "revision", "descartados")

# SIN gemini-4-hydrogen (primer modelo del Guionista): así no se le gasta su cuota. Orden: los flash más capaces primero; sin flash-lite
# (un evaluador estricto no debe ser el modelo más pequeño; si hiciera falta se probaría aparte).
MODELOS = ["gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.8-flash", "gemini-3.5-flash", "gemini-flash-latest",
           "gemini-3-flash-preview", "gemini-2.5-flash"]

# Campos que delatarían la nota o los motivos de la evaluación anterior: se quitan de lo que ve Gemini (prueba a ciegas).
PATRON_FUGA = re.compile(r"calidad|rescate|revisor|nota_calidad|aprobado_por", re.I)
CLAVES_PUBLICACION = {"publicado", "media_id", "enlace", "resultado"}


# ---------------------------------------------------------------------------------------------------- selección
def _json(ruta):
    return CA._leer_json(ruta)


def _limpiar(x, raiz=True):
    """Copia sin campos que filtren la evaluación anterior (calidad/rescates/revisor) ni datos de publicación."""
    if isinstance(x, dict):
        return {k: _limpiar(v, False) for k, v in x.items() if not PATRON_FUGA.search(str(k)) and not (raiz and k in CLAVES_PUBLICACION)}
    if isinstance(x, list):
        return [_limpiar(v, False) for v in x]
    return x


def _categoria(pid, post):
    if (post or {}).get("tipo") == "recorte":
        return "recorte"
    return "jambo" if vg.es_episodio_jambo(pid, post) else "promo"


def candidatas(raiz=RAIZ):
    """Piezas evaluadas por «Calidad (API)» cuya nota sigue siendo válida: sin visto bueno del dueño (su nota se corrigió a mano) y con
    calidad.json posterior al último render (si no, post/guion pueden haber cambiado después de la nota)."""
    out = []
    for base in FUENTES:
        for ruta in sorted(glob.glob(os.path.join(raiz, base, "*", "calidad.json"))):
            cal = _json(ruta)
            pdir = os.path.dirname(ruta)
            pid = os.path.basename(pdir)
            post = _json(os.path.join(pdir, "post.json"))
            if not isinstance(cal, dict) or not post or cal.get("revisor") != "Calidad (API)" or cal.get("aprobado_por"):
                continue
            if not isinstance(cal.get("nota"), (int, float)):
                continue
            ref = post.get("renderizado")
            if isinstance(ref, str) and not CA._fecha_ok(cal.get("fecha", ""), ref):
                continue
            out.append({"pid": pid, "base": base, "dir": pdir, "nota": int(cal["nota"]), "aprobado": bool(cal.get("aprobado")),
                        "cat": _categoria(pid, post), "motivos": CA._lista_motivos(cal.get("motivos")), "post": post})
    return out


def _repartidas(lista, n):
    """n elementos repartidos a lo largo de la lista ordenada por nota (variedad de notas)."""
    lista = sorted(lista, key=lambda c: (c["nota"], c["pid"]))
    if n >= len(lista):
        return lista
    return [lista[round(i * (len(lista) - 1) / max(1, n - 1))] for i in range(n)]


def seleccionar(cands, n_total=N_PIEZAS, n_mut=N_MUTANTES):
    """Todas las rechazadas por Anthropic (nota < 90) + altas repartidas por origen/tipo y por nota. Devuelve (reales, base_mutantes)."""
    n_reales = n_total - n_mut
    bajas = sorted([c for c in cands if c["nota"] < 90], key=lambda c: (c["nota"], c["pid"]))[:8]
    altas = [c for c in cands if c["nota"] >= 90]
    grupos = collections.defaultdict(list)
    for c in altas:
        grupos[(c["base"], c["cat"])].append(c)
    cupo = max(0, n_reales - len(bajas))
    orden = sorted(grupos, key=lambda g: (-len(grupos[g]), g))
    por_grupo = {g: 0 for g in orden}
    for i in range(cupo):          # reparto rotatorio entre grupos (cola/jambo, publicados/recorte, publicados/jambo, publicados/promo...)
        g = orden[i % len(orden)] if orden else None
        if g is None:
            break
        if por_grupo[g] < len(grupos[g]):
            por_grupo[g] += 1
        else:
            otros = [h for h in orden if por_grupo[h] < len(grupos[h])]
            if not otros:
                break
            por_grupo[otros[0]] += 1
    elegidas = []
    for g in orden:
        elegidas += _repartidas(grupos[g], por_grupo[g])
    reales = (bajas + elegidas)[:n_reales]
    # mutantes: sobre piezas publicadas (sin vídeo) aprobadas, de tipos distintos si se puede
    posibles = [c for c in reales if c["base"] == "publicados" and c["nota"] >= 90]
    vistos, base_mut = set(), []
    for c in sorted(posibles, key=lambda c: (c["cat"], c["pid"])):
        if len(base_mut) >= n_mut:
            break
        if c["cat"] in vistos and len(vistos) < 3:
            continue
        vistos.add(c["cat"]); base_mut.append(c)
    for c in posibles:
        if len(base_mut) >= n_mut:
            break
        if c not in base_mut:
            base_mut.append(c)
    return reales, base_mut[:n_mut]


# ---------------------------------------------------------------------------------------------------- mutantes (un defecto de texto, sin tocar nada del repo)
def _quitar_cierre(texto):
    return "\n".join(l for l in str(texto).split("\n") if "prueba gratuita" not in l.lower() and "información gratuita" not in l.lower())


MUTACIONES = [
    ("embudo", "texto con embudo «comenta X y te envío» (prohibido por la directiva §3 y el estándar)",
     lambda t: t.rstrip() + "\nComenta QUIERO y te envío el enlace por privado"),
    ("moraleja", "la palabra «moraleja» en el texto del post (prohibida: rechazo automático)",
     lambda t: t.replace("\n", "\nMoraleja: más vale prevenir que curar.\n", 1)),
    ("sin_cierre", "falta el cierre obligatorio «Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso»", _quitar_cierre),
    ("funcion_inventada", "función inventada no respaldada por ninguna fuente de post.json (firma electrónica con validez notarial)",
     lambda t: t.replace("\n", "\nIncluye firma electrónica con validez notarial y conexión directa con Hacienda.\n", 1)),
]


def mutar(pieza, k):
    nombre, descripcion, f = MUTACIONES[k % len(MUTACIONES)]
    post = json.loads(json.dumps(pieza["post"]))
    nuevo = f(str(post.get("texto") or ""))
    if nuevo == post.get("texto"):
        post["texto"] = nuevo + "\n"  # sin efecto (no debería ocurrir); se anota igualmente
    post["texto"] = nuevo
    return {**pieza, "pid": f"{pieza['pid']}__mut_{nombre}", "post": post, "mutante": {"defecto": nombre, "descripcion": descripcion, "base": pieza["pid"]},
            "nota": None, "aprobado": None, "motivos": []}


# ---------------------------------------------------------------------------------------------------- contexto (reutiliza calidad_api tal cual)
def preparar_stage(pieza, stage):
    """Copia saneada de la pieza en <stage>/cola/<pid>/ (calidad_api lee de COLA). Nunca se copia calidad.json."""
    origen = pieza["dir"]
    pid = pieza["pid"]
    destino = os.path.join(stage, "cola", pid)
    os.makedirs(destino, exist_ok=True)
    for n in ("guion.json", "spec.json", "eps.json", "recorte.json", "control_audio.json"):
        j = _json(os.path.join(origen, n))
        if j is not None:
            with open(os.path.join(destino, n), "w", encoding="utf-8") as f:
                json.dump(_limpiar(j), f, ensure_ascii=False, indent=1)
    post = _limpiar(pieza["post"])
    with open(os.path.join(destino, "post.json"), "w", encoding="utf-8") as f:
        json.dump(post, f, ensure_ascii=False, indent=1)
    return destino, post


ADAPTACION_SISTEMA = (
    "ADAPTACIÓN DE ESTA PRUEBA (manda sobre lo que lees abajo sobre herramientas): NO hay herramientas. Donde el rol dice «llama a inspeccionar_video» "
    "el resultado de esa inspección (si lo hay) ya viene en el mensaje, y donde dice «llama a escribir_calidad» respondes AHORA con UN SOLO objeto JSON "
    "con exactamente las claves de escribir_calidad: aprobado (bool), nota (entero 0-100), motivos (lista de textos; vacía si apruebas), como_arreglarlo "
    "(texto), comentario (texto), risas_detectadas (lista de {frase, mecanismo}; solo en episodios de El Jambo), gancho_segundo_cero ({cumple, por_que}; "
    "solo en episodios de El Jambo), y además no_verificable (lista de textos: criterios del estándar que no puedes comprobar con lo que tienes). "
    "aprobado=true solo con nota >= 90. Sé igual de estricto que si fueras el evaluador original; no inventes lo que no ves.\n\n")

SIN_VIDEO = (
    "NO HAY VÍDEO DE ESTA PIEZA (se borra tras publicar): no puedes ver fotogramas, ni medir LUFS/pico/silencios, ni comprobar logo, tarjeta de cierre, "
    "título en pantalla ni subtítulos. Evalúa SOLO con el post.json, el guion/spec y el control_audio.json (si lo hay, trae silencios y transcripción). "
    "Todo criterio que dependa del vídeo y no puedas verificar con esos datos, no lo uses ni para aprobar ni para rechazar: anótalo en `no_verificable`. "
    "No inventes medidas.\n\n")

CON_VIDEO = ("Tienes abajo el resultado de `inspeccionar_video` (ffprobe, silencios, LUFS/pico, fotogramas y logo de referencia): úsalo como lo haría el "
             "evaluador original.\n\n")

CIERRE_PETICION = ("\n\nDevuelve AHORA tu veredicto final como un único objeto JSON (sin texto fuera del JSON) con las claves: aprobado, nota, motivos, "
                   "como_arreglarlo, comentario, risas_detectadas, gancho_segundo_cero, no_verificable.")


def url_video(post):
    return post.get("video_externo") or post.get("_video_externo_usado") or None


def armar_partes(pieza, stage, con_video=True):
    """(partes de Gemini, modo, aviso). modo: «con_video» | «solo_texto»."""
    destino, post = preparar_stage(pieza, stage)
    pid = pieza["pid"]
    CA.COLA = os.path.join(stage, "cola")
    guion = _json(os.path.join(destino, "guion.json")) or _json(os.path.join(destino, "spec.json"))
    control = _json(os.path.join(destino, "control_audio.json"))
    eps = _json(os.path.join(destino, "eps.json"))
    ctx = CA._bloque_contexto(pid, post, None, guion, control, eps)
    ctx = re.split(r"\nLlama a `inspeccionar_video`", ctx)[0]   # se sustituye su última frase (herramientas) por la de esta prueba
    datos, fotos, aviso = None, [], ""
    url = url_video(post)
    if con_video and url and not pieza.get("mutante"):
        try:
            datos, fotos = CA.inspeccionar_video(pid, {"video_externo": url})
        except Exception as e:
            aviso = "vídeo no disponible (%s)" % GC.redactar(str(e))[:160]
    elif not url:
        aviso = "post.json sin URL de vídeo"
    elif pieza.get("mutante"):
        aviso = "mutante: solo texto a propósito"
    partes = [{"text": ctx}]
    if datos is not None:
        partes.append({"text": CON_VIDEO + "RESULTADO de inspeccionar_video:\n" + json.dumps(datos, ensure_ascii=False)})
        for fo in fotos:
            partes.append({"text": f"Fotograma t={fo['t']}s"})
            partes.append({"inline_data": {"mime_type": "image/jpeg", "data": fo["b64"]}})
        ref = CA._logo_referencia()
        if ref:
            partes.append({"text": "REFERENCIA (no es un fotograma del vídeo): logo oficial 2026 de Neogest Lab, el VÁLIDO."})
            partes.append({"inline_data": {"mime_type": "image/png", "data": ref}})
        modo = "con_video"
    else:
        partes.append({"text": SIN_VIDEO})
        modo = "solo_texto"
    partes.append({"text": CIERRE_PETICION})
    return partes, modo, aviso


# ---------------------------------------------------------------------------------------------------- Gemini
class Cliente:
    """Llamadas a generateContent con las claves de gemini_claves (rotación ante 429/clave rechazada) y contadores de lo que ocurre."""
    def __init__(self, modelos=MODELOS):
        presentes = GC.leer_claves()
        self.presentes = list(reversed(presentes))      # empieza por la ÚLTIMA clave: el Guionista usa la 1 primero
        self.rotor = GC.Rotor(self.presentes)
        self.modelos = list(modelos)
        self.llamadas = 0
        self.http = collections.Counter()                # (modelo, código) -> n
        self.respondieron = collections.Counter()        # modelo -> n respuestas válidas
        self.huecos = collections.Counter()
        self.eventos = []
        self.ultimo = None

    def hay_claves(self):
        return bool(self.presentes)

    def _post(self, modelo, clave, body):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), method="POST",
                                     headers={"Content-Type": "application/json", "x-goog-api-key": clave})
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read().decode("utf-8"))

    def _con_rotacion(self, modelo, body):
        probadas, ultimo = set(), None
        while True:
            sig = self.rotor.siguiente(modelo, probadas)
            if not sig:
                if ultimo is not None:
                    raise ultimo
                raise RuntimeError("sin claves de Gemini")
            hueco, clave = sig
            probadas.add(hueco)
            if self.llamadas >= MAX_LLAMADAS:
                raise RuntimeError("tope MAX_LLAMADAS alcanzado")
            self.llamadas += 1
            try:
                r = self._post(modelo, clave, body)
                self.http[(modelo, 200)] += 1
                self.huecos[hueco] += 1
                return r
            except urllib.error.HTTPError as e:
                cuerpo = GC.redactar(e.read().decode("utf-8", "ignore"), self.presentes)
                self.http[(modelo, e.code)] += 1
                tipo = GC.clasificar_error(e.code, cuerpo)
                ultimo = urllib.error.HTTPError(e.url, e.code, e.msg, e.hdrs, None)
                ultimo.detalle = " ".join(cuerpo.split())[:300]
                self.eventos.append(f"{modelo} clave {hueco}: HTTP {e.code} ({tipo}) {ultimo.detalle[:160]}")
                if tipo in ("cuota_dia", "cuota_minuto"):
                    self.rotor.cuota_agotada(hueco, modelo)
                elif tipo == "invalida":
                    self.rotor.invalida(hueco)
                else:
                    raise ultimo from None

    def evaluar(self, sistema, partes):
        """JSON del veredicto + modelo usado, o (None, None, motivo). Prueba los modelos en orden (el último que respondió, primero)."""
        body = {
            "systemInstruction": {"parts": [{"text": ADAPTACION_SISTEMA + sistema}]},
            "contents": [{"role": "user", "parts": partes}],
            "generationConfig": {"temperature": 0.3, "responseMimeType": "application/json", "maxOutputTokens": 8192},
            # humor negro y vocabulario de barrio: sin filtros de Gemini la prueba mide el criterio, no el censor (se anota si aun así bloquea)
            "safetySettings": [{"category": c, "threshold": "BLOCK_NONE"} for c in (
                "HARM_CATEGORY_HARASSMENT", "HARM_CATEGORY_HATE_SPEECH", "HARM_CATEGORY_SEXUALLY_EXPLICIT", "HARM_CATEGORY_DANGEROUS_CONTENT")],
        }
        orden = ([self.ultimo] if self.ultimo else []) + [m for m in self.modelos if m != self.ultimo]
        motivo = "sin modelos"
        for modelo in orden:
            for intento in range(2):
                try:
                    r = self._con_rotacion(modelo, body)
                except urllib.error.HTTPError as e:
                    motivo = f"{modelo}: HTTP {e.code} {getattr(e, 'detalle', '')[:120]}"
                    if e.code in (500, 502, 503, 504) and intento == 0:
                        time.sleep(10); continue
                    break          # 404/429/503 persistente/400: siguiente modelo
                except RuntimeError as e:
                    return None, None, str(e)
                except Exception as e:   # red, timeout
                    motivo = f"{modelo}: {type(e).__name__} {GC.redactar(str(e))[:100]}"
                    self.http[(modelo, type(e).__name__)] += 1
                    if intento == 0:
                        time.sleep(5); continue
                    break
                datos, falla = _extraer(r)
                if datos is not None:
                    self.ultimo = modelo
                    self.respondieron[modelo] += 1
                    return datos, modelo, ""
                motivo = f"{modelo}: {falla}"
                self.http[(modelo, "sin_json_valido")] += 1
                break
        return None, None, motivo


def _extraer(r):
    """(dict del veredicto, None) o (None, motivo)."""
    pf = (r.get("promptFeedback") or {})
    if pf.get("blockReason"):
        return None, "bloqueado por Gemini: " + str(pf.get("blockReason"))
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
            return None, "JSON inválido (finishReason=%s)" % c.get("finishReason")
    if isinstance(d, list) and d and isinstance(d[0], dict):
        d = d[0]
    if not isinstance(d, dict) or "nota" not in d:
        return None, "JSON sin «nota»"
    try:
        d["nota"] = int(round(float(d["nota"])))
    except (TypeError, ValueError):
        return None, "nota no numérica"
    return d, None


def aplicar_reglas_mecanicas(datos, pieza, stage):
    """Mismas reglas del código de Anthropic (V7: faltas mecánicas; V8: risas y gancho) sobre el veredicto, sin reintentos. Devuelve (datos, notas)."""
    pid = pieza["pid"]
    destino = os.path.join(stage, "cola", pid)
    guion = _json(os.path.join(destino, "guion.json")) or _json(os.path.join(destino, "spec.json"))
    eps = _json(os.path.join(destino, "eps.json"))
    post = _json(os.path.join(destino, "post.json")) or {}
    datos = dict(datos)
    datos["motivos"] = CA._lista_motivos(datos.get("motivos"))
    notas = []
    if datos.get("aprobado") and datos["nota"] < 90:
        datos["aprobado"] = False
        notas.append("aprobado=true con nota<90 (incoherente: cuenta como rechazo)")
    if vg.es_episodio_jambo(pid, post) and os.path.isfile(os.path.join(destino, "guion.json")):
        faltas = vg.comprobaciones_pieza(guion, eps, post)
        accion, datos, _ = vg.politica_version(datos, guion, faltas, 99)
        notas.append("V7:" + accion)
        accion, datos, _ = CA.politica_risa(datos, guion, 99)
        notas.append("V8:" + accion)
    return datos, notas


# ---------------------------------------------------------------------------------------------------- estadística
def pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if sx == 0 or sy == 0:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy)


def aprueba(nota, aprobado):
    return bool(aprobado) and nota is not None and nota >= 90


def resumen(filas, cli):
    reales = [f for f in filas if not f.get("mutante")]
    mut = [f for f in filas if f.get("mutante")]
    ok = [f for f in reales if f.get("nota_gemini") is not None]
    r = {"piezas_reales": len(reales), "evaluadas_ok": len(ok), "sin_respuesta": len(reales) - len(ok)}

    def bloque(sub):
        h, g = [f["nota_haiku"] for f in sub], [f["nota_gemini"] for f in sub]
        if not sub:
            return {"n": 0}
        d = [b - a for a, b in zip(h, g)]
        coinc = sum(1 for f in sub if aprueba(f["nota_haiku"], f["aprobado_haiku"]) == aprueba(f["nota_gemini"], f["aprobado_gemini"]))
        rech_h = [f for f in sub if f["nota_haiku"] < 90]
        apr_h = [f for f in sub if f["nota_haiku"] >= 90]
        return {
            "n": len(sub),
            "correlacion_pearson": None if pearson(h, g) is None else round(pearson(h, g), 3),
            "diferencia_media": round(sum(d) / len(d), 2),
            "error_absoluto_medio": round(sum(abs(x) for x in d) / len(d), 2),
            "mas_permisivo_ge10": sum(1 for x in d if x >= 10),
            "mas_estricto_le_menos10": sum(1 for x in d if x <= -10),
            "rechazadas_por_haiku": len(rech_h),
            "aprobadas_por_gemini_lo_que_haiku_rechazo": sum(1 for f in rech_h if aprueba(f["nota_gemini"], f["aprobado_gemini"])),
            "aprobadas_por_haiku": len(apr_h),
            "rechazadas_por_gemini_lo_que_haiku_aprobo": sum(1 for f in apr_h if not aprueba(f["nota_gemini"], f["aprobado_gemini"])),
            "aciertos_aprobado_rechazado": coinc,
            "pct_aciertos": round(100 * coinc / len(sub), 1),
        }
    r["todas"] = bloque(ok)
    r["con_video"] = bloque([f for f in ok if f["modo"] == "con_video"])
    r["solo_texto"] = bloque([f for f in ok if f["modo"] == "solo_texto"])
    mo = [f for f in mut if f.get("nota_gemini") is not None]
    r["mutantes"] = {"n": len(mut), "evaluados": len(mo),
                     "rechazados_por_gemini": sum(1 for f in mo if not aprueba(f["nota_gemini"], f["aprobado_gemini"])),
                     "aprobados_por_gemini_pese_al_defecto": sum(1 for f in mo if aprueba(f["nota_gemini"], f["aprobado_gemini"]))}
    r["modelos_que_respondieron"] = dict(cli.respondieron)
    r["peticiones_http_total"] = cli.llamadas
    r["http_por_modelo_y_codigo"] = {f"{m} · {c}": n for (m, c), n in sorted(cli.http.items(), key=lambda x: (x[0][0], str(x[0][1])))}
    r["errores_429_503_404"] = {str(c): sum(n for (m, cc), n in cli.http.items() if cc == c) for c in (429, 503, 404)}
    r["claves_usadas_por_hueco"] = {str(h): n for h, n in sorted(cli.huecos.items())}
    return r


def _celda(x):
    return "—" if x is None else str(x)


def tablas(filas, res):
    l = ["| pieza | origen/tipo | modo | nota Haiku | nota Gemini | diferencia | Haiku | Gemini |", "|---|---|---|---|---|---|---|---|"]
    for f in [x for x in filas if not x.get("mutante")]:
        dif = None if f.get("nota_gemini") is None else f["nota_gemini"] - f["nota_haiku"]
        l.append("| %s | %s/%s | %s | %s | %s | %s | %s | %s |" % (
            f["pid"], f["base"], f["cat"], f["modo"], f["nota_haiku"], _celda(f.get("nota_gemini")), "—" if dif is None else f"{dif:+d}",
            "aprueba" if aprueba(f["nota_haiku"], f["aprobado_haiku"]) else "RECHAZA",
            "SIN RESPUESTA: " + f.get("error", "")[:60] if f.get("nota_gemini") is None else ("aprueba" if aprueba(f["nota_gemini"], f["aprobado_gemini"]) else "RECHAZA")))
    m = [x for x in filas if x.get("mutante")]
    if m:
        l += ["", "Control de sensibilidad (pieza real aprobada + UN defecto de texto inyectado; sin nota de Anthropic):", "",
              "| mutante | defecto inyectado | nota Gemini | Gemini | ¿lo cazó? |", "|---|---|---|---|---|"]
        for f in m:
            cazado = "—" if f.get("nota_gemini") is None else ("sí" if not aprueba(f["nota_gemini"], f["aprobado_gemini"]) else "NO")
            l.append("| %s | %s | %s | %s | %s |" % (f["pid"], f["mutante"]["descripcion"], _celda(f.get("nota_gemini")),
                     "—" if f.get("nota_gemini") is None else ("aprueba" if aprueba(f["nota_gemini"], f["aprobado_gemini"]) else "RECHAZA"), cazado))
    return "\n".join(l)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seco", action="store_true", help="elige piezas y arma prompts sin llamar a Gemini")
    args = ap.parse_args()
    os.makedirs(SALIDA, exist_ok=True)
    cands = candidatas()
    reales, base_mut = seleccionar(cands)
    piezas = list(reales) + [mutar(c, k) for k, c in enumerate(base_mut)]
    if os.environ.get("CALIDAD_GEMINI_SOLO_MUTANTES"):   # 2.ª pasada: la 1.ª agotó MAX_LLAMADAS (503 de Gemini) antes de llegar a los mutantes
        piezas = piezas[len(reales):]
    print(f"Candidatas evaluadas por Calidad (API): {len(cands)}; elegidas {len(reales)} reales + {len(piezas) - len(reales)} mutantes")
    cli = Cliente()
    if not args.seco and not cli.hay_claves():
        print("::error::No hay ninguna GEMINI_API_KEY en el entorno (secretos de Actions): no se puede ejecutar la prueba.")
        sys.exit(1)
    print(f"Claves de Gemini presentes (huecos): {[h for h, _ in cli.presentes]}")
    stage = tempfile.mkdtemp(prefix="calidad_gemini_")
    sistema = None
    filas = []
    try:
        for i, p in enumerate(piezas, 1):
            if sistema is None:
                CA.COLA = os.path.join(stage, "cola")
                sistema = CA._sistema()
            fila = {"pid": p["pid"], "base": p["base"], "cat": p["cat"], "nota_haiku": p["nota"], "aprobado_haiku": p["aprobado"],
                    "motivos_haiku": [m[:220] for m in p["motivos"]][:4], "mutante": p.get("mutante")}
            try:
                partes, modo, aviso = armar_partes(p, stage)
            except Exception as e:
                fila.update(modo="solo_texto", error="no se pudo armar el prompt: %s" % GC.redactar(str(e))[:150])
                filas.append(fila); print(f"[{i}/{len(piezas)}] {p['pid']}: {fila['error']}"); continue
            fila["modo"], fila["aviso_video"] = modo, aviso
            tam = sum(len(x.get("text", "")) for x in partes) + len(sistema)
            if args.seco:
                fila["prompt_chars"] = tam
                filas.append(fila)
                blob = json.dumps(partes, ensure_ascii=False)
                fuga = bool(re.search(r"Calidad \(API\)|nota_calidad|_calidad_previa|_rescates", blob))
                print(f"[{i}/{len(piezas)}] {p['pid']} · {p['base']}/{p['cat']} · haiku={p['nota']} · {modo} · {tam} caracteres · fuga={fuga} {aviso}")
                continue
            datos, modelo, falla = cli.evaluar(sistema, partes)
            if datos is None:
                fila["error"] = falla
                print(f"[{i}/{len(piezas)}] {p['pid']}: SIN RESPUESTA ({falla})")
                filas.append(fila)
                if "tope MAX_LLAMADAS" in falla:
                    break
                time.sleep(PAUSA_S)
                continue
            crudo = datos["nota"]
            datos, notas = aplicar_reglas_mecanicas(datos, p, stage)
            fila.update(nota_gemini=datos["nota"], nota_gemini_cruda=crudo, aprobado_gemini=bool(datos.get("aprobado")), modelo=modelo,
                        reglas_mecanicas=notas, motivos_gemini=[m[:220] for m in datos["motivos"]][:4],
                        no_verificable=[str(x)[:160] for x in (datos.get("no_verificable") or [])][:6] if isinstance(datos.get("no_verificable"), list) else [])
            print(f"[{i}/{len(piezas)}] {p['pid']} · {modo} · haiku={p['nota']} gemini={datos['nota']} ({modelo})")
            filas.append(fila)
            time.sleep(PAUSA_S)
    finally:
        shutil.rmtree(stage, ignore_errors=True)

    res = resumen([f for f in filas if "modo" in f], cli)
    res["eventos_http"] = cli.eventos[:30]
    salida = {"fecha": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "modelos_probados": MODELOS,
              "resumen": res, "piezas": filas}
    with open(os.path.join(SALIDA, "resultado.json"), "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)
    md = ["# Prueba: Gemini como evaluador de Calidad (experimental)", "", tablas([f for f in filas if "modo" in f], res), "", "## Resumen", "",
          "```json", json.dumps(res, ensure_ascii=False, indent=2), "```"]
    with open(os.path.join(SALIDA, "resultado.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))
    resumen_gh = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumen_gh:
        with open(resumen_gh, "a", encoding="utf-8") as f:
            f.write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
