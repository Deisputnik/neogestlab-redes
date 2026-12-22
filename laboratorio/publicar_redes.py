#!/usr/bin/env python3
"""Laboratorio de Vídeo · publicación directa en una red (15/12/2026, orden del dueño: un botón por red con vista previa).

Uso:
  publicar_redes.py preparar <job> <token>                  -> <job>.redes.json en la release «laboratorio» (textos propuestos por red)
  publicar_redes.py publicar <job> <red> <token> <textos.json> -> <job>.pub.<red>.json (resultado de la publicación)

Reglas de texto: las de DIRECTIVA_VIGENTE §3 (Instagram 3 líneas + 3-5 hashtags; YouTube título ≤45 + « #Shorts», ≤3 hashtags;
Facebook 3 líneas, ≤3 hashtags y el enlace en el primer comentario; TikTok como Instagram sin el reparto).
Publica con las MISMAS funciones del flujo (publicar_gh.publicar_reel, youtube.subir_short, facebook.publicar_reel y la API de Zernio
para TikTok), pero solo cuando el dueño pulsa el botón: no toca cola/, plan.json, la parrilla ni los estados del flujo.
Nunca imprime claves: todo error pasa por limpiar()."""
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
REPO = os.environ.get("GITHUB_REPOSITORY", "Deisputnik/neogestlab-redes")
RELEASE = "laboratorio"
TMP = "/tmp/labpub"
CENTRO = "https://centro-de-contenido-apps-2f0a3cd6.base44.app"
CIERRE = "Todo un mundo de apps, hecho para ti"   # 22/12/2026, orden del dueño
AVISO = "Humor negro de ficción; los personajes son inventados. Voz y personajes generados por IA"
AVISO_CORTO = "Voz generada por IA"
APP_POR_DEFECTO = "gestion-integral-7d"
ETIQUETAS = {
    "jambo": ["#serieeljambo", "#humornegro", "#humor", "#barrio", "#vecinos"],
    "sabias": ["#sabiasque", "#curiosidades", "#serieeljambo", "#Neogestlab", "#humor"],
    "app": ["#autonomos", "#pymes", "#negocios", "#apps", "#Neogestlab"],
}
REDES = ("instagram", "tiktok", "youtube", "facebook")


def limpiar(txt):
    txt = str(txt)
    for k, v in os.environ.items():
        if v and len(v) > 12 and any(s in k for s in ("TOKEN", "KEY", "SECRET")):
            txt = txt.replace(v, "***")
    return txt


def gh(*args, check=True):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(limpiar(f"gh {' '.join(args[:3])}: {r.stderr[-300:]}"))
    return r


def bajar(job, *sufijos):
    os.makedirs(TMP, exist_ok=True)
    for s in sufijos:
        gh("release", "download", RELEASE, "-p", f"{job}{s}", "-D", TMP, "--clobber", "-R", REPO)


def subir(job, nombre, datos):
    ruta = os.path.join(TMP, f"{job}{nombre}")
    json.dump(datos, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    gh("release", "upload", RELEASE, ruta, "--clobber", "-R", REPO)


def leer(ruta, defecto=None):
    try:
        return json.load(open(ruta, encoding="utf-8"))
    except Exception:
        return defecto


def enlace(app, canal):
    return f"{CENTRO}/solicitar?{'app=' + app + '&' if app else ''}src={canal}"


def titulo_corto(t):
    t = re.sub(r"\s+", " ", str(t)).strip()
    if len(t) > 45:
        t = t[:45].rsplit(" ", 1)[0].rstrip(" ,;:.") if " " in t[:45] else t[:45]
    return t


def frases_ia(titulo, moraleja):
    """Las dos líneas que pide la directiva (colectivo + pregunta de una palabra). Con Gemini; si falla, textos neutros."""
    base = {"mandaselo": "Mándaselo a quien lo haya vivido.", "pregunta": "¿Te ha pasado algo parecido? Contesta con una palabra."}
    try:
        import cliente_gemini as CG
        cl = CG.crear()
        pedido = (f"Reel de humor negro de ficción en español de España. Título: «{titulo}». Remate: «{moraleja}».\n"
                  "Devuelve SOLO un JSON {\"mandaselo\":\"...\",\"pregunta\":\"...\"}. mandaselo = frase que empieza por «Mándaselo a » "
                  "seguida del colectivo al que le pasa (≤ 12 palabras, termina en punto). pregunta = pregunta al espectador que se "
                  "contesta con una palabra o una cifra (≤ 14 palabras). Sin hashtags, sin emojis, sin la palabra «moraleja».")
        r = cl.messages.create(model="x", max_tokens=400, messages=[{"role": "user", "content": pedido}])
        txt = "".join(b.text or "" for b in r.content if getattr(b, "type", "") == "text").strip()
        d = json.loads(re.sub(r"^```(?:json)?|```$", "", txt, flags=re.M).strip())
        m, p = str(d.get("mandaselo", "")).strip(), str(d.get("pregunta", "")).strip()
        if m.lower().startswith("mándaselo a") and p.endswith("?") and len(m) < 140 and len(p) < 160:
            return {"mandaselo": m, "pregunta": p}
    except Exception as e:
        print("Gemini no disponible para las frases del post; se usan las neutras:", limpiar(e)[:160])
    return base


def hashtags(lista, n):
    vistos, salida = set(), []
    for h in lista:
        h = "#" + re.sub(r"[^\wáéíóúñü]", "", str(h).lstrip("#"), flags=re.I)
        if len(h) > 1 and h.lower() not in vistos:
            vistos.add(h.lower())
            salida.append(h)
    return " ".join(salida[:n])


def preparar(job, token):
    bajar(job, ".estado.json")
    est = leer(f"{TMP}/{job}.estado.json", {})
    if not est.get("ok"):
        raise RuntimeError("Ese vídeo no está terminado")
    post = est.get("post") or {}
    titulo = str(est.get("titulo") or post.get("texto", "").split("\n")[0] or "Vídeo").strip()
    episodio = est.get("tipo") == "episodio"
    app = None if episodio and False else (est.get("app") or APP_POR_DEFECTO)
    base_tags = list(post.get("hashtags") or [])
    if episodio:
        sabias = any(str(h).lower() == "#sabiasque" for h in base_tags)
        if not est.get("serie"):  # las series propias llevan sus propios hashtags
            base_tags = ETIQUETAS["sabias" if sabias else "jambo"]
    elif not base_tags:
        base_tags = ETIQUETAS["app"]
    if episodio:
        moraleja = str(post.get("texto", "")).split(". ", 1)[-1] if ". " in str(post.get("texto", "")) else ""
        f = frases_ia(titulo, moraleja)
        cuerpo = [f["mandaselo"], f["pregunta"]]
        fb_cuerpo = [re.sub(r"(?i)^mándaselo a ", "Compártelo con ", f["mandaselo"]).rstrip(".") + " 😂", f["pregunta"]]
        aviso, aviso_tk = AVISO, AVISO_CORTO
    else:
        lineas = [l.strip() for l in str(post.get("texto", "")).split("\n") if l.strip() and not re.fullmatch(r"(#\w+\s*)+", l.strip())]
        cuerpo = lineas or [titulo]
        if cuerpo and cuerpo[0].lower() == titulo.lower():
            cuerpo = cuerpo[1:] or [""]
        fb_cuerpo = cuerpo
        aviso, aviso_tk = AVISO_CORTO, AVISO_CORTO
    cierre = CIERRE
    ig = "\n".join([titulo, *cuerpo, f"{cierre}. Enlace en el perfil.", aviso])
    tk = "\n".join([titulo, *cuerpo, f"{cierre}. Enlace en el perfil.", aviso_tk])
    yt = "\n".join([*cuerpo, f"{cierre}: https://neogestlab.com/?app={app}&src=youtube", "Web: neogestlab.com", "By Neogest Lab"]).strip()
    fb = "\n".join([titulo, *fb_cuerpo])
    redes = {
        "instagram": {"texto": ig, "hashtags": hashtags(base_tags, 5)},
        "tiktok": {"texto": tk, "hashtags": hashtags(base_tags, 5)},
        "youtube": {"titulo": titulo_corto(titulo) + " #Shorts", "texto": yt, "hashtags": hashtags(base_tags, 3)},
        "facebook": {"texto": fb, "hashtags": hashtags(base_tags, 3), "comentario": f"{cierre} → https://neogestlab.com/?app={app}&src=facebook"},
    }
    aviso_borrador = "" if est.get("definitivo") else "Es un borrador (voces gratuitas de ordenador). Para publicar, mejor haz antes la versión definitiva con ElevenLabs."
    subir(job, ".redes.json", {"ok": True, "token": token, "job": job, "definitivo": bool(est.get("definitivo")), "aviso": aviso_borrador, "redes": redes})
    print("textos preparados para", ", ".join(redes))


def ensamblar(texto, tags):
    return (texto.strip() + ("\n\n" + tags.strip() if tags and tags.strip() else "")).strip()


def pub_instagram(mp4, t):
    import publicar_gh as P
    cfg = P.cargar_config()
    post = {"tipo": "reel", "texto": ensamblar(t["texto"], t.get("hashtags")), "compartir_en_feed": True, "portada_ms": 0, "prueba_no_seguidores": False}
    r = P.publicar_reel(cfg, mp4, post)
    return {"estado": "publicado", "enlace": r.get("enlace", ""), "id": r.get("media_id", "")}


def pub_youtube(mp4, t):
    import youtube
    titulo = t.get("titulo") or "Vídeo #Shorts"
    if "#shorts" not in titulo.lower():
        titulo = titulo_corto(titulo) + " #Shorts"
    etiquetas = re.findall(r"#(\w+)", t.get("hashtags", ""))
    desc = ensamblar(t["texto"], t.get("hashtags"))
    r = youtube.subir_short(mp4, {"texto": t["texto"], "youtube": {"titulo": titulo, "descripcion": desc, "etiquetas": etiquetas}})
    if r.get("estado") != "publicado":
        raise RuntimeError(f"YouTube: {r.get('estado')} {r.get('error', '')}")
    return {"estado": "publicado", "enlace": r.get("enlace", ""), "id": r.get("video_id", "")}


def pub_facebook(mp4, t):
    import facebook
    r = facebook.publicar_reel(mp4, {"texto": t["texto"], "facebook": {"texto": ensamblar(t["texto"], t.get("hashtags")), "comentario": t.get("comentario", "")}})
    if r.get("estado") != "publicado":
        raise RuntimeError(f"Facebook: {r.get('estado')} {r.get('error', '')}")
    return {"estado": "publicado", "enlace": r.get("enlace", ""), "id": r.get("video_id", ""), "comentario": r.get("comentario", "")}


def pub_tiktok(mp4, t):
    import redes_zernio as Z
    clave = os.environ.get("ZERNIO_API_KEY")
    if not clave:
        raise RuntimeError("Falta el secreto ZERNIO_API_KEY en el repositorio")
    cfg = Z.leer(os.path.join(RAIZ, "equipo", "zernio", "config.json"), {})
    cuenta = cfg.get("account_id") or Z.cuenta_tiktok(clave, cfg.get("usuario", "neogestlab"))
    if not cuenta:
        raise RuntimeError("La cuenta de TikTok no está conectada en Zernio")
    pre = Z._pedir("POST", "/media/presign", clave, {"filename": os.path.basename(mp4), "contentType": "video/mp4"})
    req = urllib.request.Request(pre["uploadUrl"], data=open(mp4, "rb").read(), method="PUT", headers={"Content-Type": "video/mp4"})
    urllib.request.urlopen(req, timeout=600).close()
    cuando = (datetime.now(timezone.utc) + timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    pid = Z.crear_post(clave, cuenta, ensamblar(t["texto"], t.get("hashtags"))[:2200], cuando, pre["publicUrl"])
    return {"estado": "programado", "id": str(pid), "cuando": cuando, "nota": "Zernio lo sube a TikTok en unos 2 minutos."}


PUBLICAR = {"instagram": pub_instagram, "tiktok": pub_tiktok, "youtube": pub_youtube, "facebook": pub_facebook}


def publicar(job, red, token, ruta_textos):
    if red not in REDES:
        raise RuntimeError("Red desconocida")
    t = json.load(open(ruta_textos, encoding="utf-8"))
    if not str(t.get("texto", "")).strip():
        raise RuntimeError("El texto está vacío")
    bajar(job, ".mp4")
    mp4 = f"{TMP}/{job}.mp4"
    if not os.path.exists(mp4) or os.path.getsize(mp4) < 100_000:
        raise RuntimeError("No se encuentra el vídeo en la release")
    res = PUBLICAR[red](mp4, t)
    subir(job, f".pub.{red}.json", {"ok": True, "token": token, "red": red, "cuando_publicado": datetime.now(timezone.utc).isoformat(timespec="seconds"), **res})
    print(f"{red}: {res.get('estado')} {res.get('enlace', '')}")


if __name__ == "__main__":
    orden, job = sys.argv[1], sys.argv[2]
    if not re.fullmatch(r"[a-z0-9_-]{3,60}", job):
        sys.exit("job no válido")
    try:
        if orden == "preparar":
            preparar(job, sys.argv[3])
        else:
            publicar(job, sys.argv[3], sys.argv[4], sys.argv[5])
    except Exception as e:
        msg = limpiar(e)[-400:]
        print("ERROR:", msg)
        nombre = ".redes.json" if orden == "preparar" else f".pub.{sys.argv[3]}.json"
        token = sys.argv[3] if orden == "preparar" else sys.argv[4]
        try:
            subir(job, nombre, {"ok": False, "token": token, "error": msg})
        except Exception as e2:
            print("no se pudo guardar el error:", limpiar(e2)[-200:])
        sys.exit(1)
