#!/usr/bin/env python3
"""Genera docs/panel/data.json (cola de publicaciones) para el panel de calendario estático. Solo stdlib.
No incluye guiones, tokens, claves ni rutas internas: solo id, tipo, título corto, redes, fecha, estado, nota y enlace público."""
import glob, json, os, re, sys
from datetime import datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "docs", "panel", "data.json")
DIAS_HISTORIAL = 30
SECRETO = re.compile(r"(token|api[_-]?key|secret(?!ari)|bearer|sk-[A-Za-z0-9]{8,}|AIza[0-9A-Za-z_-]{10,}|ghp_[A-Za-z0-9]+)", re.I)


def leer(ruta):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def limpiar(txt, n=80):
    txt = re.sub(r"https?://\S+", "", str(txt or ""))
    txt = re.sub(r"#\w+", "", txt)
    txt = " ".join(txt.split())
    if SECRETO.search(txt):
        return ""
    return txt if len(txt) <= n else txt[: n - 1].rstrip() + "…"


def titulo(post):
    yt = post.get("youtube") if isinstance(post.get("youtube"), dict) else {}
    for cand in (post.get("titulo_fijo"), yt.get("titulo"), str(post.get("texto") or "").split("\n")[0]):
        t = limpiar(cand)
        if t:
            return t
    return "(sin título)"


def tipo(carpeta, post, pid):
    if os.path.exists(os.path.join(carpeta, "eps.json")) or "jambo" in pid:
        return "episodio"
    f = (str(post.get("formato", "")) + " " + pid).lower()
    if post.get("app") or post.get("app_slug") or "promo" in f or "recepcionista" in f or "demo" in f:
        return "promo"
    return "pieza"


def enlace_ok(u):
    u = str(u or "")
    return u if re.match(r"https://(www\.)?(instagram\.com|youtube\.com|facebook\.com|tiktok\.com)/", u) else ""


def registro(carpeta, publicado):
    pid = os.path.basename(carpeta)
    post = leer(os.path.join(carpeta, "post.json")) or {}
    cal = leer(os.path.join(carpeta, "calidad.json"))
    res = leer(os.path.join(carpeta, "resultado.json")) or {}
    redes = ["instagram"]
    for r in ("youtube", "facebook", "tiktok"):
        if post.get(r) or isinstance(res.get(r), dict):
            redes.append(r)
    enlaces = {}
    if enlace_ok(res.get("enlace")):
        enlaces["instagram"] = res["enlace"]
    for r in ("youtube", "facebook"):
        v = res.get(r)
        if isinstance(v, dict) and v.get("estado") == "publicado" and enlace_ok(v.get("enlace")):
            enlaces[r] = v["enlace"]
    video = bool(str(post.get("video_externo") or "").strip() or str(post.get("_video_externo_usado") or "").strip())
    necesita_video = os.path.exists(os.path.join(carpeta, "eps.json")) or os.path.exists(os.path.join(carpeta, "spec.json"))
    nota = None
    aprobado = None
    if isinstance(cal, dict):
        try:
            nota = float(cal.get("nota"))
            nota = int(nota) if nota == int(nota) else nota
        except (TypeError, ValueError):
            nota = None
        aprobado = cal.get("aprobado") is True and not cal.get("caducado")
    if publicado:
        estado = "publicado"
    elif post.get("rechazado") or (isinstance(cal, dict) and cal.get("aprobado") is False and not cal.get("caducado")):
        estado = "rechazado"
    elif post.get("_espera_voz") and not video:
        estado = "esperando voz"
    elif aprobado and (video or not necesita_video):
        estado = "aprobado"
    elif necesita_video and not video:
        estado = "en render"
    elif not post.get("renderizado") and not post.get("asset") and not video and post.get("motor"):
        estado = "en render"
    else:
        estado = "pendiente"
    cuando = post.get("cuando") or res.get("publicado") or ""
    publicado_en = res.get("publicado") or ""
    return {
        "id": pid, "tipo": tipo(carpeta, post, pid), "titulo": titulo(post), "redes": redes,
        "cuando": cuando, "publicado_en": publicado_en if publicado else "", "estado": estado,
        "calidad": nota, "enlaces": enlaces,
    }


def capacidad_voz(ahora):
    """Capacidad de voz de Gemini de hoy y de mañana (herramientas/voz_capacidad.py; solo contadores por hueco, sin claves)."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import voz_capacidad
        return voz_capacidad.resumen(ahora)
    except Exception as e:
        return {"disponible": False, "motivo": str(e)[:80]}


def main():
    ahora = datetime.now(timezone.utc)
    corte = ahora - timedelta(days=DIAS_HISTORIAL)
    items = [registro(os.path.dirname(f), False) for f in sorted(glob.glob(os.path.join(RAIZ, "cola", "*", "post.json")))]
    for f in sorted(glob.glob(os.path.join(RAIZ, "publicados", "*", "post.json"))):
        it = registro(os.path.dirname(f), True)
        try:
            t = datetime.fromisoformat((it["publicado_en"] or it["cuando"]).replace("Z", "+00:00"))
            if t.tzinfo is None:
                t = t.replace(tzinfo=timezone.utc)
            if t < corte:
                continue
        except Exception:
            continue
        items.append(it)
    salida = {"generado": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"), "items": items, "capacidad_voz": capacidad_voz(ahora)}
    texto = json.dumps(salida, ensure_ascii=False, indent=1)
    if SECRETO.search(re.sub(r'"titulo":.*', "", texto)):
        print("::error::posible secreto en data.json", file=sys.stderr)
        sys.exit(1)
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write(texto + "\n")
    print(f"panel: {len(items)} piezas -> docs/panel/data.json")


if __name__ == "__main__":
    main()
