"""Laboratorio de Vídeo · decorados elegidos por el dueño.
gen_episodios.py solo acepta como «set» de escena los de su lista ESTANCIAS y limita a 2 los cambios de estancia por episodio (pensado para los guiones de Gemini del flujo).
Los envoltorios del laboratorio (gen_borrador.py y gen_definitivo.py) inyectan, en memoria y sin tocar el archivo, el texto devuelto por parche(): admite los decorados
con foto (`foto_<id>`) usados en el episodio y deja hasta 8 cambios de estancia (el guionista del flujo sigue limitándose él solo a 2) y las voces de ElevenLabs de los personajes nuevos (definitivo)."""
import json, re

FOTO = re.compile(r"^foto_[a-z0-9]{3,20}$")


def parche(ruta_eps):
    try:
        ep = json.load(open(ruta_eps, encoding="utf-8"))[0]
    except Exception:  # noqa: BLE001
        return ""
    sets = {ep.get("set")} | {e.get("set") for e in ep.get("escenas") or []}
    fotos = sorted(s for s in sets if isinstance(s, str) and FOTO.match(s))
    out = "MAX_CAMBIOS_ESTANCIA = 8\n"
    if fotos:
        out += f"ESTANCIAS = set(ESTANCIAS) | {set(fotos)!r}\n"
    # voces de ElevenLabs que el dueño eligió para sus personajes nuevos: se añaden al reparto SOLO en memoria (equipo/voz_gemini.json no se toca)
    voces = {k: {"id": d["voz_eleven"], "nombre": str(d.get("nombre") or k)[:40]} for k, d in (ep.get("personajes_extra") or {}).items()
             if isinstance(d, dict) and re.fullmatch(r"[A-Za-z0-9]{15,30}", str(d.get("voz_eleven") or ""))}
    if voces:
        out += f"if REPARTO_ELEVEN:\n    RE_CFG.setdefault('voces', {{}}).update({voces!r})\n"
    return out
