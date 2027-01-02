#!/usr/bin/env python3
"""Programa los Shorts de Matías con el mismo código de subida y revisión que Rosendo.
Permiso propio (YOUTUBE_REFRESH_TOKEN_MATIAS): sin él no gasta voz ni sube nada."""
import os, subprocess, sys, types
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(D), "rosendo"))
sys.modules["segundas"] = types.SimpleNamespace(planifica=lambda *a: [])   # los rehechos son de Rosendo
import publica as base  # noqa: E402  (rosendo/publica.py)


def acceso(idioma):
    token = os.environ.get("YOUTUBE_REFRESH_TOKEN_MATIAS", "").strip()
    if not (token and os.environ.get("YOUTUBE_CLIENT_ID") and os.environ.get("YOUTUBE_CLIENT_SECRET")):
        return None
    os.environ["YOUTUBE_REFRESH_TOKEN"] = token
    return base.youtube.token_acceso()


def producir(slug):
    if not os.path.exists(f"{D}/voces/{slug}.json"):
        subprocess.run([sys.executable, f"{D}/voz.py", slug], check=True)
    subprocess.run([sys.executable, f"{D}/monta.py", slug], check=True)
    ruta = f"/tmp/{slug}.mp4"
    guardar(ruta)
    return ruta


def guardar(ruta):
    """Copia el vídeo en la release «matias»: de ahí lo toma matias/otras_redes.py para las otras redes."""
    if not os.environ.get("GH_TOKEN"):
        return
    if subprocess.run(["gh", "release", "view", "matias"], capture_output=True).returncode:
        subprocess.run(["gh", "release", "create", "matias", "--title", "Vídeos de Matías", "--notes", "Vídeos para las otras redes"], check=False)
    subprocess.run(["gh", "release", "upload", "matias", ruta, "--clobber"], check=False)


base.AGENDA, base.acceso, base.producir, base.MONTAJE = f"{D}/agenda.json", acceso, producir, "matias-v1"

if __name__ == "__main__":
    if "--simular" not in sys.argv and not os.environ.get("YOUTUBE_REFRESH_TOKEN_MATIAS", "").strip():
        print("::warning::Falta el secreto YOUTUBE_REFRESH_TOKEN_MATIAS: no se produce ni se sube nada")
        sys.exit(0)
    sys.exit(base.main("--simular" in sys.argv))
