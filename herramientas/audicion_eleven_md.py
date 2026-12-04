#!/usr/bin/env python3
"""Escribe la tabla de la audición en equipo/control/audicion_eleven.md a partir de audicion.json (entre las marcas <!-- TABLA -->) y comprueba los enlaces.
Uso: audicion_eleven_md.py <audicion.json> <repo owner/nombre> [--sin-comprobar]"""
import json, os, re, sys, time, urllib.request, datetime

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(RAIZ, "equipo", "control", "audicion_eleven.md")
NOMBRES = {"rosa": "Rosa", "felipe": "Felipe", "sindy": "Sindy", "concha": "Concha", "jambo": "Jambo (el Pintas)"}


def enlace_ok(url, intentos=4):
    for i in range(intentos):   # justo tras subir, el CDN de GitHub puede tardar unos segundos
        try:
            req = urllib.request.Request(url, method="GET", headers={"Range": "bytes=0-1023", "User-Agent": "audicion-eleven"})
            with urllib.request.urlopen(req, timeout=60) as r:
                if r.status in (200, 206):
                    return True
        except Exception:
            pass
        time.sleep(5)
    return False


def tabla(inf, repo, comprobar=True):
    base = f"https://github.com/{repo}/releases/download/audicion-eleven/"
    f = ["| Personaje | Candidata | Enlace directo al mp3 | ID de voz | Origen · acento · edad · formato | ¿Enlace responde? |", "|---|---|---|---|---|---|"]
    for m in sorted(inf["muestras"], key=lambda x: (list(NOMBRES).index(x["personaje"]), x["n"])):
        url = base + m["fichero"]
        ok = ("sí" if enlace_ok(url) else "NO") if comprobar else "sin comprobar"
        f.append(f"| {NOMBRES[m['personaje']]} | {m['n']} · {m['voz']} | {url} | `{m['voice_id']}` | {m['origen']} · {m['acento'] or '?'} · {m['edad'] or '?'} · {m.get('formato', '?')} | {ok} |")
    s = inf.get("saldo_inicial") or {}; fin = inf.get("saldo_final") or {}
    f += ["", "Réplicas de prueba (la misma para las tres candidatas de cada personaje; texto exacto enviado al TTS entre comillas):", ""]
    for pj, nom in NOMBRES.items():
        m = next((x for x in inf["muestras"] if x["personaje"] == pj), None)
        if m:
            f.append(f"- **{nom}** · {m['fuente']} · «{m['texto_pedido']}»" + (" (ceceo y alargue solo en el texto del TTS; el guion dice «" + m["texto_guion"] + "»)" if m["texto_pedido"] != m["texto_guion"] else ""))
    f += ["", f"Generada el {datetime.datetime.now(datetime.timezone.utc).strftime('%d/%m/%Y %H:%M UTC')} · caracteres gastados: {inf.get('caracteres_gastados', 0)} · saldo del ciclo antes: {s.get('restante')} ({s.get('fuente')}) · después: {fin.get('restante')} ({fin.get('fuente')}).",
          f"Voces vistas: {inf.get('voces_cuenta')} en la cuenta, {inf.get('voces_biblioteca')} en la biblioteca, {inf.get('voces_espana')} de español de España. Las candidatas de la biblioteca se han AÑADIDO a la cuenta (no gasta créditos) con el nombre `audicion-<personaje>-<voz>`; las que el dueño no elija se pueden quitar desde «Mis voces»."]
    if inf.get("avisos"):
        f += ["", "Avisos:"] + [f"- {a}" for a in inf["avisos"]]
    return "\n".join(f)


def main():
    inf = json.load(open(sys.argv[1], encoding="utf-8")); repo = sys.argv[2]
    md = open(MD, encoding="utf-8").read()
    t = tabla(inf, repo, "--sin-comprobar" not in sys.argv)
    nuevo = re.sub(r"(<!-- TABLA -->).*?(<!-- /TABLA -->)", lambda m: m.group(1) + "\n" + t + "\n" + m.group(2), md, flags=re.S)
    assert nuevo != md or t in md, "no se encontraron las marcas <!-- TABLA -->"
    open(MD, "w", encoding="utf-8").write(nuevo)
    print(t)
    if "NO |" in t:
        print("AVISO: algún enlace no responde"); sys.exit(2)


if __name__ == "__main__":
    main()
