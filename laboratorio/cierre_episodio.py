#!/usr/bin/env python3
"""Cierre del render de un episodio del laboratorio: miniatura, estado.json y subida a la release «laboratorio» (nada va a cola/ ni al flujo).
Uso: python3 laboratorio/cierre_episodio.py <job> <mp4> <eps.json> <definitivo 0|1> <log_gen>"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

job, mp4, eps_f, definitivo, log_f = sys.argv[1:6]
repo = os.environ["GITHUB_REPOSITORY"]
ep = json.load(open(eps_f, encoding="utf-8"))[0]
log = open(log_f, errors="ignore").read() if os.path.exists(log_f) else ""
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout.strip() or 0)
jpg = f"/tmp/{job}.jpg"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.9", "-i", mp4, "-frames:v", "1", "-q:v", "3", jpg], check=False)
chars = re.findall(r"ElevenLabs: (\d+) caracteres", log)
avisos = []
if os.path.exists(eps_f + ".avisos.json"):
    avisos = json.load(open(eps_f + ".avisos.json", encoding="utf-8"))
titulo = str(ep.get("titulo_fijo") or ep.get("slug"))
estado = {
    "ok": True, "job": job, "tipo": "episodio", "definitivo": definitivo == "1", "creado": dt.datetime.utcnow().isoformat() + "Z",
    "avisos": avisos[:8],
    "voz": {"eleven_caracteres": int(chars[-1]) if chars and definitivo == "1" else 0, "definitivo": definitivo == "1"},
    "atribucion": "Música de la serie: biblioteca del estudio (Pixabay «comedia»), la misma del flujo.",
    "duracion": round(dur, 2), "escenas": len(ep.get("escenas") or []), "titulo": titulo.capitalize(),
    "post": {"texto": f"{titulo.capitalize()}. {ep.get('moraleja', '')}".strip(), "hashtags": (["#sabiasque", "#curiosidades", "#serieeljambo", "#Neogestlab"] if ep.get("casa_pos") == 1 else ["#ElJamboQueSabe", "#HumorNegro", "#Neogestlab", "#Humor"])},
    "mp4": f"{job}.mp4",
}
if ep.get("serie_nombre"):  # serie propia del laboratorio: su nombre y sus hashtags, no los de El Jambo
    estado["serie"] = ep["serie_nombre"]
    etq = list(ep.get("serie_hashtags") or [])
    if not any(h.lower() == "#neogestlab" for h in etq):
        etq.append("#Neogestlab")
    estado["post"]["hashtags"] = etq
json.dump(estado, open(f"/tmp/{job}.estado.json", "w"), ensure_ascii=False, indent=2)
json.dump(ep, open(f"/tmp/{job}.spec.json", "w"), ensure_ascii=False)
os.replace(mp4, f"/tmp/{job}.mp4") if os.path.abspath(mp4) != f"/tmp/{job}.mp4" else None
files = [f"/tmp/{job}.mp4", f"/tmp/{job}.spec.json"] + ([jpg] if os.path.exists(jpg) else []) + [f"/tmp/{job}.estado.json"]
subprocess.run(["gh", "release", "upload", "laboratorio", *files, "--clobber", "-R", repo], check=True)   # el estado va el último: la app lo lee al terminar
print(f"OK {job} · {dur:.1f} s")
