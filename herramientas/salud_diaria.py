#!/usr/bin/env python3
"""SALUD DIARIA (orden del dueño 29/12/2026: «revisa todo y déjalo en mejora recurrente»). Sin modelo, solo biblioteca estándar y `gh`.

Una vez al día (salud_diaria.yml, lo lanza el Reloj) escribe equipo/salud_diaria.md (30 días): ejecuciones fallidas de las últimas 24 h en los dos
repos con su causa, vídeos que no salieron a su hora, datos diarios parados más de 48 h y lo que se sabe del cupo de YouTube.
Una línea en el tablón solo si hay algo en rojo. No publica, no relanza ni toca la cola."""
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UTC = dt.timezone.utc
REPOS = ("Deisputnik/neogestlab-redes", "Deisputnik/moneybaby")
SALIDA = os.path.join(RAIZ, "equipo", "salud_diaria.md")
TABLON = os.path.join(RAIZ, "equipo", "tablon.md")
DIAS, PARADO_H, RETRASO_H = 30, 48, 3
# fichero -> patrón de su propia fecha (la del commit no vale: si los datos no cambian, no hay commit)
DATOS = {"datos/aprendizaje.json": r'"generado":\s*"([^"]+)"', "datos/retencion.json": r'"generado":\s*"([^"]+)"',
         "datos/sin_vistas.json": r'"generado":\s*"([^"]+)"', "estadisticas.json": r'"actualizado":\s*"([^"]+)"',
         "rosendo/estadisticas.json": r'"actualizado":\s*"([^"]+)"', "equipo/formula/estado.json": r'"_ultima":\s*"([^"]+)"',
         "equipo/motor_crecimiento.md": r"datos: (\d{4}-\d\d-\d\d)", "equipo/retencion_semana.md": r"Generado (\d\d/\d\d/\d{4} \d\d:\d\d)"}
REMOTOS = {"moneybaby: analiticas/ultimo.json": ("https://raw.githubusercontent.com/Deisputnik/moneybaby/main/analiticas/ultimo.json", r'"generado":\s*"([^"]+)"')}
CON_CUPO = ("rosendo.yml", "rosendo_estadisticas.yml", "youtube_guardia.yml")


def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=180)
    if r.returncode:
        raise RuntimeError((r.stderr or "gh falló").strip()[:150])
    return r.stdout


def limpiar(t):
    """El repo es público: fuera direcciones con parámetros, correos, usuarios y cadenas largas que puedan ser claves."""
    t = re.sub(r"\x1b\[[0-9;]*m", "", t)
    t = re.sub(r"(https?://[^\s?]+)\?\S*", r"\1", t)
    t = re.sub(r"\S+@\S+\.\w+", "(correo)", t)
    t = re.sub(r"(?<!\w)@[\w.]+", "@…", t)
    t = re.sub(r"(?<![/\w])[A-Za-z0-9_\-]{32,}", "(…)", t)
    return " ".join(t.split())[:170]


def causa(registro):
    """La línea que explica el fallo, sacada del registro de la ejecución."""
    lineas = [re.sub(r"^\ufeff?\d{4}-\d\d-\d\dT[\d:.]+Z ?", "", x.split("\t")[-1]) for x in registro.splitlines()]
    lineas = [x for x in lineas if x and "[36;1m" not in x]
    errores = [x.split("##[error]", 1)[1] for x in lineas if "##[error]" in x and "Process completed" not in x]
    if errores:
        t = errores[0]
        if t.rstrip().endswith("{"):   # error de una API: el texto útil viene en las líneas siguientes
            t = next((t.rstrip(" {") + " " + x.strip() for x in lineas if '"message"' in x), t)
        return limpiar(t)
    for patron in (r"^(FALLO|No se pudo|fatal:|CONFLICT)", r"^\w*(Error|Exception)\b", r"^FAIL: ", r"(?i)\berror\b"):
        hallado = [x for x in lineas if re.search(patron, x)]
        if hallado:
            return limpiar(hallado[-1])
    return "el registro no dice la causa"


def fallos(repo, desde):
    """[(workflow, veces, causa de la más reciente)] con las ejecuciones fallidas desde `desde`."""
    runs = []
    for estado in ("failure", "timed_out", "startup_failure"):
        runs += json.loads(gh("run", "list", "-R", repo, "--status", estado, "--created", ">=" + desde.strftime("%Y-%m-%dT%H:%M:%SZ"),
                              "-L", "100", "--json", "databaseId,workflowName,createdAt"))
    grupos = {}
    for r in sorted(runs, key=lambda r: r["createdAt"], reverse=True):
        grupos.setdefault(r["workflowName"], []).append(r["databaseId"])
    salida = []
    for nombre, ids in sorted(grupos.items()):
        try:
            c = causa(gh("run", "view", str(ids[0]), "-R", repo, "--log-failed"))
        except Exception:
            c = "no se pudo leer el registro (no llegó a arrancar o no hay acceso)"
        try:   # ¿la última ejecución terminada ya fue bien?
            ultimas = json.loads(gh("run", "list", "-R", repo, "-w", nombre, "--status", "completed", "-L", "1", "--json", "conclusion"))
            resuelto = bool(ultimas) and ultimas[0]["conclusion"] == "success"
        except Exception:
            resuelto = False
        salida.append((nombre, len(ids), c, f"https://github.com/{repo}/actions/runs/{ids[0]}", resuelto))
    return salida


def fecha(texto):
    texto = str(texto or "").strip()
    try:
        if re.match(r"\d\d/\d\d/\d{4}", texto):
            return dt.datetime.strptime(texto, "%d/%m/%Y %H:%M").replace(tzinfo=UTC)
        d = dt.datetime.fromisoformat(texto.replace("Z", "+00:00"))
        if len(texto) == 10:   # solo el día: se cuenta desde su final
            d += dt.timedelta(days=1)
        return d if d.tzinfo else d.replace(tzinfo=UTC)
    except ValueError:
        return None


def parados(ahora, leer_remoto=None):
    """Datos que deberían refrescarse a diario y llevan más de 48 h parados (o no se pueden leer)."""
    textos = {}
    for ruta, patron in DATOS.items():
        try:
            with open(os.path.join(RAIZ, ruta), encoding="utf-8") as f:
                textos[ruta] = (f.read(), patron)
        except OSError:
            textos[ruta] = ("", patron)
    for nombre, (url, patron) in REMOTOS.items():
        try:
            texto = leer_remoto(url) if leer_remoto else urllib.request.urlopen(url, timeout=30).read().decode("utf-8")
        except Exception:
            texto = ""
        textos[nombre] = (texto, patron)
    salida = []
    for ruta, (texto, patron) in textos.items():
        m = re.search(patron, texto)
        d = fecha(m.group(1)) if m else None
        if not d:
            salida.append(f"`{ruta}`: no se puede leer su fecha")
        elif (ahora - d).total_seconds() > PARADO_H * 3600:
            dicho = fecha(m.group(1)[:10] + "T12:00:00") if re.match(r"\d{4}-", m.group(1)) else d
            salida.append(f"`{ruta}`: parado desde el {dicho:%d/%m} ({int((ahora - d).total_seconds() // 86400)} días)")
    return salida


def _json(ruta, defecto):
    try:
        with open(os.path.join(RAIZ, ruta), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto


def sin_salir(ahora):
    """Piezas de cola/ y vídeos de Rosendo cuya hora pasó hace más de 3 h y no constan como publicados."""
    salida = []
    for ruta in sorted(glob.glob(os.path.join(RAIZ, "cola", "*", "post.json"))):
        d = fecha(_json(ruta, {}).get("cuando"))
        if d and (ahora - d).total_seconds() > RETRASO_H * 3600:
            salida.append(f"{os.path.basename(os.path.dirname(ruta))} (tocaba el {d:%d/%m %H:%M})")
    est = _json("rosendo/estadisticas.json", {})
    leido = fecha(est.get("actualizado"))
    if leido:
        publicos = {v.get("id") for c in (est.get("canales") or {}).values() for v in c.get("publicados", [])}
        for e in _json("rosendo/agenda.json", {}).get("episodios", []):
            d = fecha(e.get("fecha"))   # hora de Madrid (invierno +1, verano +2): el margen de 3 h la cubre
            if d and (leido - d).total_seconds() > RETRASO_H * 3600 and (ahora - d).days < 7 and e.get("video_id") not in publicos:
                salida.append(f"Rosendo {e.get('slug')} (tocaba el {d:%d/%m %H:%M})")
    return salida


def cupo(desde):
    """YouTube no deja consultar el cupo gastado: se dice lo que anota el repo y si alguna pasada se quedó sin él."""
    ia = _json("equipo/control/youtube_etiqueta_ia.json", {})
    com = _json("rosendo/comentarios/estado.json", {}).get("cupo") or {}
    sabido = [f"etiqueta de IA {50 * ia.get('hoy', 0)} unidades ({ia.get('dia', 'sin anotar')}, canal NeogestLab)",
              f"comentarios de Rosendo {com.get('gastado', 0)} unidades ({com.get('dia', 'sin actividad')})"]
    sin = []
    for wf in CON_CUPO:
        try:
            runs = json.loads(gh("run", "list", "-R", REPOS[0], "-w", wf, "--created", ">=" + desde.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                 "-L", "20", "--json", "databaseId"))
            for r in runs:
                log = gh("run", "view", str(r["databaseId"]), "-R", REPOS[0], "--log")
                if re.search(r"##\[warning\][^\n]*sin cupo de YouTube|YouTube HTTP 403[^\n]*\n[^\n]*quota", log):
                    sin.append(wf)
                    break
        except Exception as e:
            sabido.append(f"no se pudo revisar {wf}: {limpiar(str(e))[:60]}")
    return sin, "; ".join(sabido)


def redactar(dia, por_repo, atrasados, viejos, sin_cupo, sabido):
    L = []
    for repo, lista in por_repo.items():
        nombre = repo.split("/")[1]
        if lista is None:
            L.append(f"- 🔴 {nombre}: no se pudo leer la lista de ejecuciones.")
        for wf, n, c, url, resuelto in lista or []:
            L.append(f"- {'🟢 (ya va bien)' if resuelto else '🔴'} {nombre} · {wf}: {n} {'fallo' if n == 1 else 'fallos'}. {c} ([registro]({url}))")
    L += [f"- 🔴 Vídeo sin salir a su hora: {x}." for x in atrasados]
    L += [f"- 🔴 Datos parados: {x}." for x in viejos]
    if sin_cupo:
        L.append(f"- 🔴 Cupo de YouTube agotado en: {', '.join(sin_cupo)}.")
    rojos = sum(x.startswith("- 🔴") for x in L)
    if not L:
        L.append("- sin fallos")
    L.append(f"- Cupo de YouTube (lo que se puede saber): {sabido}.")
    return f"{dia}\n" + "\n".join(L), rojos


def anotar(entrada):
    try:
        with open(SALIDA, encoding="utf-8") as f:
            viejo = f.read()
    except OSError:
        viejo = ""
    hoy = entrada.split("\n", 1)[0]
    dias = [entrada] + [d.strip() for d in re.split(r"^## ", viejo, flags=re.M)[1:] if not d.startswith(hoy)]
    cab = ("# Salud diaria\nLo escribe `herramientas/salud_diaria.py` una vez al día: fallos de las últimas 24 h, vídeos sin salir, datos parados y cupo. "
           f"Se guardan {DIAS} días.\n")
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write(cab + "".join(f"\n## {d}\n" for d in dias[:DIAS]))


def main():
    ahora = dt.datetime.now(UTC)
    desde = ahora - dt.timedelta(hours=24)
    por_repo = {}
    for repo in REPOS:
        try:
            por_repo[repo] = fallos(repo, desde)
        except Exception as e:
            print(f"::warning::{repo}: {limpiar(str(e))}")
            por_repo[repo] = None
    sin_cupo, sabido = cupo(desde)
    dia = ahora.astimezone(dt.timezone(dt.timedelta(hours=1))).strftime("%d/%m/%Y")
    entrada, rojos = redactar(dia, por_repo, sin_salir(ahora), parados(ahora), sin_cupo, sabido)
    print(entrada)
    anotar(entrada)
    if rojos:
        with open(TABLON, "a+", encoding="utf-8") as f:
            f.seek(0)
            if f.read()[-1:] not in ("", "\n"):
                f.write("\n")
            f.write(f"{ahora:%Y-%m-%d %H:%M} UTC · Salud diaria · {rojos} avisos en rojo · ver equipo/salud_diaria.md\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
