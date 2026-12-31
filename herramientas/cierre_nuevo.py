#!/usr/bin/env python3
"""Cierre vigente (orden del dueño 22/12/2026) sobre vídeos ya renderizados: la bola del mundo girando con el logo quieto y
«Todo un mundo de apps, hecho para ti.», sin «By Neogest Lab». Tapa los últimos 3 s (la escena promo_empresa() de
gen_episodios.py, que en lo renderizado antes del 22/12 decía «Pide tu prueba gratuita»). Solo ffmpeg: no re-renderiza ni
gasta voz; el audio se copia tal cual. Lo llaman el ciclo (publicar_gh.py) y rehechos.py (golpe_primero).

Uso: python3 herramientas/cierre_nuevo.py entrada.mp4 salida.mp4
Solo vídeos LARGOS de El Jambo / «¿Sabías que?»: la versión corta (_corto) y los expres_directo no llevan esa escena."""
import os
import subprocess
import sys

MOTORES = ("estudio-actions", "neogest-studio")
DURACION = 3.0                      # lo que dura la escena promo_empresa()
# Clip fijo de marca (3 s, sin audio), sacado del cierre de la promo 669.
CLIP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "recursos", "cierre_mundo.mp4")


def necesita_cierre(post, carpeta):
    """¿La pieza de esta carpeta es un episodio largo (o su rehecho completo) al que aún no se le ha puesto el cierre?"""
    post = post or {}
    if post.get("_cierre_corregido") or post.get("_bucle"):   # 31/12/2026: en bucle no se tapa el final
        return False
    if post.get("rehecho"):
        return post["rehecho"].get("formula") == "golpe_primero"
    # OJO: los episodios del estudio también llevan «_video_externo_usado» (el render entra como vídeo externo): se mira el motor.
    return (str(post.get("formato") or "").startswith("Serie El Jambo") and post.get("tipo") != "recorte"
            and post.get("motor") in MOTORES and os.path.exists(os.path.join(carpeta, "eps.json")))


def poner_cierre(entrada, salida, clip=CLIP):
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", entrada],
                                 check=True, capture_output=True, text=True).stdout.strip())
    inicio = total - DURACION
    filtro = ("[1:v]fps=30,scale=1080:1920,setsar=1,format=yuva420p,fade=t=in:st=0:d=0.3:alpha=1,"
              "setpts=PTS-STARTPTS+%.3f/TB[c];[0:v][c]overlay=eof_action=repeat:enable='gte(t,%.3f)',format=yuv420p[v]"
              % (inicio, inicio))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", entrada, "-i", clip, "-filter_complex", filtro, "-map", "[v]",
                    "-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-t", "%.3f" % total,
                    "-movflags", "+faststart", salida], check=True, capture_output=True, timeout=600)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    poner_cierre(*sys.argv[1:])
