#!/usr/bin/env python3
"""Cliente de Gemini con la misma forma que el de Anthropic (14/12/2026, orden del dueño: «arréglalo y que funcione»).

Por qué existe: la API de Anthropic quedó sin acceso (error 400 «specified API usage limits», hasta el 01/01/2027) y el crédito restante caduca el 30/12.
Rescate de guion, Creador y Comunidad hablaban con `anthropic.Anthropic().messages.create(...)`; este módulo ofrece un objeto con ese mismo método
(`cliente.messages.create(model=, max_tokens=, system=, messages=, tools=, thinking=)`) que responde con bloques `.type/.text/.id/.name/.input`
como los de Anthropic, pero habla con Gemini (gratis; varias claves GEMINI_API_KEY..._10, rotación por cuota). Así la lógica de cada agente no cambia.

Reglas del repo público: una clave NUNCA se imprime (se redacta con gemini_claves.redactar). `model` de la llamada se ignora: se usan los modelos de Gemini
de MODELOS por orden (el primero que responde va primero en las siguientes llamadas de la pasada).
"""
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import gemini_claves as GC

MODELOS = ["gemini-3.7-flash", "gemini-3.8-flash", "gemini-3.6-flash", "gemini-flash-latest", "gemini-3.1-flash-lite", "gemini-flash-lite-latest"]
CAMPOS_ESQUEMA = {"type", "description", "properties", "items", "required", "enum", "maxItems", "minItems", "nullable"}
_ULTIMO = []
_ROTOR = GC.Rotor()


class ErrorGemini(Exception):
    def __init__(self, mensaje, status_code=None):
        super().__init__(mensaje)
        self.status_code = status_code


class Bloque:
    """Bloque de respuesta con la forma de los de Anthropic. `_raw` es la parte original de Gemini (con su thoughtSignature si la hay)."""
    def __init__(self, tipo, texto=None, nombre=None, entrada=None, ident=None, raw=None):
        self.type, self.text, self.name, self.input, self.id, self._raw = tipo, texto, nombre, entrada, ident, raw


class Respuesta:
    def __init__(self, content):
        self.content = content


def _esquema(s):
    """Deja solo los campos que Gemini admite en un esquema de herramienta (sin additionalProperties, etc.)."""
    if isinstance(s, list):
        return [_esquema(x) for x in s]
    if not isinstance(s, dict):
        return s
    out = {}
    for k, v in s.items():
        if k == "properties" and isinstance(v, dict):
            out[k] = {n: _esquema(p) for n, p in v.items()}
        elif k in CAMPOS_ESQUEMA:
            out[k] = _esquema(v)
    return out


def _herramientas(tools):
    return [{"functionDeclarations": [{"name": t["name"], "description": t.get("description", ""), "parameters": _esquema(t.get("input_schema") or {"type": "object", "properties": {}})}
                                      for t in tools]}]


def _a_contenidos(mensajes):
    nombres = {}
    for m in mensajes:
        if isinstance(m.get("content"), list):
            for b in m["content"]:
                if isinstance(b, Bloque) and b.type == "tool_use":
                    nombres[b.id] = b.name
    out = []
    for m in mensajes:
        c = m["content"]
        if isinstance(c, str):
            out.append({"role": "user" if m["role"] == "user" else "model", "parts": [{"text": c}]})
        elif m["role"] == "assistant":
            partes = []
            for b in c:
                if isinstance(b, Bloque):
                    partes.append(b._raw or ({"text": b.text or ""} if b.type == "text" else {"functionCall": {"name": b.name, "args": b.input}}))
            out.append({"role": "model", "parts": partes or [{"text": ""}]})
        else:
            partes = []
            for b in c:
                if b.get("type") == "tool_result":
                    r = b.get("content")
                    partes.append({"functionResponse": {"name": nombres.get(b.get("tool_use_id"), "herramienta"),
                                                        "response": {"error" if b.get("is_error") else "result": r if isinstance(r, str) else json.dumps(r, ensure_ascii=False)}}})
                elif b.get("type") == "text":
                    partes.append({"text": b.get("text", "")})
            out.append({"role": "user", "parts": partes})
    return out


def _http(modelo, clave, body):
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": clave}, method="POST")
    with urllib.request.urlopen(req, timeout=150) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _rotando(modelo, body, http=None):
    """Prueba las claves presentes: cuota o clave rechazada -> siguiente clave con el mismo modelo. Otros errores se relanzan."""
    http = http or _http
    probadas, ultimo = set(), None
    while True:
        sig = _ROTOR.siguiente(modelo, probadas)
        if not sig:
            if ultimo is not None:
                raise ultimo
            raise ErrorGemini("GEMINI_API_KEY no está en el entorno")
        hueco, clave = sig
        probadas.add(hueco)
        try:
            return http(modelo, clave, body)
        except urllib.error.HTTPError as e:
            texto = GC.redactar(e.read().decode("utf-8", "ignore"))
            tipo = GC.clasificar_error(e.code, texto)
            ultimo = ErrorGemini(f"HTTP {e.code} ({tipo}) con {modelo}: {texto[:200]}", e.code)
            if tipo in ("cuota_dia", "cuota_minuto"):
                _ROTOR.cuota_agotada(hueco, modelo)
            elif tipo == "invalida":
                _ROTOR.invalida(hueco)
            else:
                raise ultimo from None


def _llamar(body, http=None, pausa=time.sleep):
    orden = ([_ULTIMO[0]] if _ULTIMO else []) + [m for m in MODELOS if not _ULTIMO or m != _ULTIMO[0]]
    ultimo = None
    for modelo in orden:
        for intento in range(2):
            try:
                data = _rotando(modelo, body, http)
                _ULTIMO[:] = [modelo]
                return data
            except ErrorGemini as e:
                ultimo = e
                if e.status_code == 503 and intento == 0:
                    pausa(8)
                    continue
                if e.status_code in (404, 429, 503) or e.status_code is None:
                    break
                raise
            except Exception as e:   # red, timeout
                ultimo = ErrorGemini(GC.redactar(f"fallo de red con {modelo}: {e}"))
                if intento == 0:
                    pausa(5)
                    continue
                break
    raise ultimo or ErrorGemini("ningún modelo de Gemini respondió")


def _a_bloques(data):
    try:
        partes = data["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError, TypeError):
        return []
    out = []
    for i, p in enumerate(partes):
        if "functionCall" in p:
            fc = p["functionCall"]
            out.append(Bloque("tool_use", nombre=fc.get("name"), entrada=fc.get("args") or {}, ident=f"gem_{i}_{fc.get('name')}", raw=p))
        elif p.get("text") and not p.get("thought"):
            out.append(Bloque("text", texto=p["text"], raw=p))
    return out


class _Mensajes:
    def __init__(self, http=None):
        self._http = http

    def create(self, model=None, max_tokens=4000, system=None, messages=None, tools=None, thinking=None, **_):
        body = {"contents": _a_contenidos(messages or []),
                "generationConfig": {"temperature": 0.7, "maxOutputTokens": max(int(max_tokens or 0), 8192)}}
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}
        if tools:
            body["tools"] = _herramientas(tools)
            body["toolConfig"] = {"functionCallingConfig": {"mode": "ANY"}}
        else:
            body["generationConfig"]["responseMimeType"] = "application/json"
        return Respuesta(_a_bloques(_llamar(body, self._http)))


class Cliente:
    def __init__(self, http=None):
        self.messages = _Mensajes(http)


def hay_claves():
    return _ROTOR.hay_claves()


def crear(http=None):
    if not http and not hay_claves():
        raise ErrorGemini("Falta GEMINI_API_KEY en el entorno")
    return Cliente(http)
