"""Sube a la release «rosendo» el mp4 de cada episodio en español ya programado en YouTube y aún por salir. Borra los que salieron hace más de 3 días."""
import datetime as dt, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import publica as P

R = "rosendo"
REMONTAR = "2026-12-25T18:04:59Z"   # los montados antes de esta hora llevan la portada vieja (25/12/2026: portadas pensadas para la rejilla del perfil): se rehacen si aún faltan más de 30 h para que salgan (los más próximos ya están en la cola de Buffer)


def viejos(agenda, ahora, creados):
    """Nombres de los mp4 con el dibujo anterior que da tiempo a cambiar."""
    limite = ahora + dt.timedelta(hours=30)
    return {e["slug"] + ".mp4" for e in agenda["episodios"] + agenda.get("rehechos", [])
            if creados.get(e["slug"] + ".mp4", REMONTAR) < REMONTAR and P.fecha(e["fecha"]) > limite}


def gh(*a):
    return subprocess.run(["gh", *a], capture_output=True, text=True)


def pendientes(agenda, ahora, hay):
    return [e for e in sorted(agenda["episodios"] + agenda.get("rehechos", []), key=lambda e: e["fecha"]) if e["idioma"] == "es" and e["estado"] == "programado"
            and P.fecha(e["fecha"]) > ahora and e["slug"] + ".mp4" not in hay]


def main():
    agenda, ahora, fallos = json.load(open(P.AGENDA, encoding="utf-8")), dt.datetime.now(P.ZONA), 0
    if gh("release", "view", R).returncode:
        gh("release", "create", R, "--prerelease", "--title", R, "--notes", "Vídeos de Rosendo para Instagram, Facebook y TikTok.")
    creados = dict(x.split() for x in gh("release", "view", R, "--json", "assets", "-q", '.assets[]|"\\(.name) \\(.createdAt)"').stdout.splitlines())
    hay = set(creados) - viejos(agenda, ahora, creados)
    for e in pendientes(agenda, ahora, hay):
        try:
            v = P.producir(e["slug"]) if "de" not in e else P.montar(e["slug"])   # los rehechos usan la voz del original
            destino = f"/tmp/{e['slug']}.mp4"
            if os.path.abspath(v) != destino:
                os.replace(v, destino)
            r = gh("release", "upload", R, destino, "--clobber")
            print(e["slug"], e["fecha"], "OK" if r.returncode == 0 else r.stderr[-200:])
            fallos += r.returncode != 0
        except Exception as ex:
            fallos += 1
            print(f"::error::{e['slug']}: {ex}")
    for e in agenda["episodios"] + agenda.get("rehechos", []):
        if e["slug"] + ".mp4" in hay and P.fecha(e["fecha"]) < ahora - dt.timedelta(days=3):
            gh("release", "delete-asset", R, e["slug"] + ".mp4", "-y")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
