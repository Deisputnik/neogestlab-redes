#!/usr/bin/env python3
"""Guardado de renders sin conflictos de fichero (29/11/2026).

Los renders de Actions duran 20+ min y mientras tanto otros workflows (ciclo, calidad_api, controlador) tocan los mismos
cola/*/post.json. Un rebase de ficheros enteros chocaba siempre. Aquí se guardan APARTE solo las claves que pone el render
y se reaplican sobre el post.json ACTUAL de main:

  aplicar_claves_render.py extraer <dir>   # antes de tocar git: compara cola/*/post.json con HEAD y guarda las claves del render
  aplicar_claves_render.py aplicar <dir>   # tras `git reset --hard origin/main`: reaplica claves y mezcla los contadores

Imprime «extraer: N piezas, M contadores» / «aplicar: ...». Código 0 siempre salvo uso incorrecto.
"""
import glob, json, os, shutil, subprocess, sys

# Claves que escriben render/orquestar_episodios.mjs, render/orquestar.mjs y herramientas/voces_para_cola.py en post.json.
CLAVES = ["video_externo", "motor", "tiktok", "_duracion_s", "motor_voz", "voz_neo", "voz_render", "_voz_nota",
          "_reparto_voz", "_reparto_voz_motivo", "_espera_voz", "_espera_voz_desde", "_espera_voz_pasadas", "_espera_voz_primera", "_intentos_render", "_error_render", "renderizado", "ab_pausa", "ab_hueco_s"]
FICHEROS_VIEJOS = ["calidad.json", "control_audio.json"]   # los borra el render al subir un vídeo nuevo
CONTADORES = ["equipo/control/eleven_gasto.json", "equipo/control/gemini_gasto.json"]


def leer(ruta):
    try:
        return json.load(open(ruta, encoding="utf-8"))
    except Exception:
        return None


def escribir(ruta, datos):
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write("\n")


def en_head(ruta):
    r = subprocess.run(["git", "show", f"HEAD:{ruta}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def mezclar_contador(a, b):
    """Mezcla dos contadores: si el periodo (campos de texto: mes, fecha) difiere gana el más reciente; si es el mismo,
    máximo por clave numérica y OR de los booleanos."""
    if not isinstance(a, dict):
        return b
    if not isinstance(b, dict):
        return a
    for k in set(a) | set(b):
        va, vb = a.get(k), b.get(k)
        if isinstance(va, str) and isinstance(vb, str) and va != vb:
            return a if va > vb else b
    out = {}
    for k in list(a) + [k for k in b if k not in a]:
        va, vb = a.get(k), b.get(k)
        if va is None or vb is None:
            out[k] = vb if va is None else va
        elif isinstance(va, bool) or isinstance(vb, bool):
            out[k] = bool(va or vb)
        elif isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            out[k] = max(va, vb)
        elif isinstance(va, dict) and isinstance(vb, dict):
            out[k] = mezclar_contador(va, vb)
        else:
            out[k] = vb
    return out


def extraer(dest):
    shutil.rmtree(dest, ignore_errors=True)
    os.makedirs(os.path.join(dest, "piezas"))
    os.makedirs(os.path.join(dest, "contadores"))
    n = c = 0
    for pj in sorted(glob.glob("cola/*/post.json")):
        pid = pj.split("/")[1]
        nuevo = leer(pj)
        viejo_txt = en_head(pj)
        if not isinstance(nuevo, dict) or viejo_txt is None:
            continue
        try:
            viejo = json.loads(viejo_txt)
        except Exception:
            continue
        poner = {k: nuevo[k] for k in CLAVES if k in nuevo and (k not in viejo or viejo[k] != nuevo[k])}
        quitar = [k for k in CLAVES if k in viejo and k not in nuevo]
        borrar = [f for f in FICHEROS_VIEJOS if en_head(f"cola/{pid}/{f}") is not None and not os.path.exists(f"cola/{pid}/{f}")]
        if poner or quitar or borrar:
            escribir(os.path.join(dest, "piezas", pid + ".json"), {"poner": poner, "quitar": quitar, "borrar": borrar})
            n += 1
    for f in CONTADORES:
        if os.path.exists(f):
            shutil.copy(f, os.path.join(dest, "contadores", os.path.basename(f)))
            c += 1
    print(f"extraer: {n} piezas, {c} contadores")


def aplicar(dest):
    n = omitidas = c = 0
    for ruta in sorted(glob.glob(os.path.join(dest, "piezas", "*.json"))):
        pid = os.path.basename(ruta)[:-5]
        pj = f"cola/{pid}/post.json"
        post = leer(pj)
        if not isinstance(post, dict):
            print(f"aplicar: {pid} ya no existe en main (expirada o movida): se omite")
            omitidas += 1
            continue
        cambio = leer(ruta)
        if post.get("video_externo") and "video_externo" in cambio["poner"]:
            print(f"aplicar: {pid} ya tiene video_externo en main: se omite")
            omitidas += 1
            continue
        for k, v in cambio["poner"].items():
            if k == "renderizado" and post.get("renderizado"):
                continue   # no pisar un «renderizado» que ya puso el ciclo
            if isinstance(v, dict) and isinstance(post.get(k), dict):
                post[k] = {**post[k], **v}
            else:
                post[k] = v
        for k in cambio["quitar"]:
            post.pop(k, None)
        escribir(pj, post)
        for f in cambio["borrar"]:
            try:
                os.remove(f"cola/{pid}/{f}")
            except FileNotFoundError:
                pass
        n += 1
    for f in CONTADORES:
        guardado = leer(os.path.join(dest, "contadores", os.path.basename(f)))
        if guardado is None:
            continue
        actual = leer(f)
        final = mezclar_contador(actual, guardado) if actual is not None else guardado
        os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, "w", encoding="utf-8") as fh:
            json.dump(final, fh, indent=1)
            fh.write("\n")
        c += 1
    print(f"aplicar: {n} piezas, {omitidas} omitidas, {c} contadores")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("extraer", "aplicar"):
        sys.exit(__doc__)
    (extraer if sys.argv[1] == "extraer" else aplicar)(sys.argv[2])
