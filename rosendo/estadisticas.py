#!/usr/bin/env python3
"""Lee las cifras públicas de los dos canales de Rosendo con su propio permiso (gratis, API de YouTube).

Escribe rosendo/estadisticas.json (suscriptores, visitas totales y visitas/me gusta de cada vídeo
publicado). Sin permiso en un idioma, ese idioma se salta. No escribe nada en YouTube.
"""
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import publica  # noqa: E402

youtube = publica.youtube
SALIDA = os.path.join(publica.RAIZ, "estadisticas.json")


def get(tok, ruta):
    _, _, c = youtube._peticion(f"{youtube.API}/{ruta}", cabeceras={"Authorization": f"Bearer {tok}"})
    return json.loads(c)


def main():
    agenda = json.load(open(publica.AGENDA, encoding="utf-8"))
    salida = {"actualizado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "canales": {}}
    for idioma in ("es", "en"):
        tok = publica.acceso(idioma)
        if not tok:
            print(f"{idioma}: sin permiso, se salta")
            continue
        ch = get(tok, "channels?part=snippet,statistics&mine=true")["items"][0]
        st = ch["statistics"]
        ids = [e["video_id"] for e in agenda["episodios"] if e["idioma"] == idioma and e.get("video_id")]
        montaje = {e["video_id"]: e.get("montaje", "v2") for e in agenda["episodios"] if e.get("video_id")}   # sin campo = montaje anterior
        vids = []
        for i in range(0, len(ids), 50):
            lote = get(tok, f"videos?part=snippet,statistics,status&id={','.join(ids[i:i+50])}")["items"]
            vids += lote
        publicados = [v for v in vids if v["status"]["privacyStatus"] == "public"]
        salida["canales"][idioma] = {
            "canal": ch["snippet"].get("customUrl", ""),
            "suscriptores": int(st.get("subscriberCount", 0)),
            "visitas_totales": int(st.get("viewCount", 0)),
            "videos": int(st.get("videoCount", 0)),
            "publicados": [{"id": v["id"], "titulo": v["snippet"]["title"],
                            "visitas": int(v["statistics"].get("viewCount", 0)),
                            "me_gusta": int(v["statistics"].get("likeCount", 0)),
                            "comentarios": int(v["statistics"].get("commentCount", 0)), "montaje": montaje.get(v["id"], "v2")} for v in publicados],
            "programados": sum(1 for v in vids if v["status"].get("publishAt")),
        }
        c = salida["canales"][idioma]
        print(f"{idioma} {c['canal']}: {c['suscriptores']} suscriptores · {c['visitas_totales']} visitas · "
              f"{len(publicados)} publicados · {c['programados']} programados")
        for v in c["publicados"]:
            print(f"   {v['id']}  {v['visitas']} visitas · {v['me_gusta']} me gusta · {v['montaje']} · {v['titulo'][:50]}")
    json.dump(salida, open(SALIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as ex:
        if not youtube.sin_cupo(ex):
            raise
        print("::warning::sin cupo de YouTube por hoy: se conservan las cifras anteriores y se leen en la siguiente pasada")
