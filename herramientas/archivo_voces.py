#!/usr/bin/env python3
"""ARCHIVO PERMANENTE de las locuciones de ElevenLabs (norma del dueño: los audios generados se guardan SIEMPRE y no se vuelven a pagar).

La caché de Actions caduca; la release «voces-eleven» no. Uso:
  python3 herramientas/archivo_voces.py bajar <carpeta>   # antes de generar: rellena la caché con todo lo ya pagado
  python3 herramientas/archivo_voces.py subir <carpeta>   # después: sube en un .tar solo lo que aún no está archivado
Cada .tar va acompañado de la lista de sus ficheros dentro de él; no se borra ni se sobrescribe nada.

31/12/2026: las voces GRATIS de cada capítulo (la del otro lado del teléfono, tel_*, y la de los invitados, inv_*) no están en la caché de ElevenLabs y solo
duraban 2 días en el artefacto «listos». Se guardan por capítulo en la release «voces-piezas» (<id>__<huella>.tar) para poder volver a dibujarlo más adelante:
  python3 herramientas/archivo_voces.py piezas <carpeta_listos>   # <carpeta_listos>/<id>/voces/
"""
import glob, hashlib, json, os, subprocess, sys, tarfile, tempfile, time

TAG = "voces-eleven"
TAG_PIEZAS = "voces-piezas"


def gh(*a):
    return subprocess.run(["gh", "release", *a], capture_output=True, text=True)


def descargar(destino):
    """Baja todos los .tar de la release y devuelve las rutas (lista vacía si aún no hay release)."""
    gh("download", TAG, "-p", "*.tar", "-D", destino, "--clobber")
    return sorted(glob.glob(os.path.join(destino, "*.tar")))


def nombres_archivados(tars):
    n = set()
    for t in tars:
        with tarfile.open(t) as f:
            n.update(m.name for m in f.getmembers() if m.isfile())
    return n


def ficheros(carpeta):
    for raiz, _, fs in os.walk(carpeta):
        for f in fs:
            ruta = os.path.join(raiz, f)
            yield os.path.relpath(ruta, carpeta), ruta


def bajar(carpeta):
    os.makedirs(carpeta, exist_ok=True)
    n = 0
    with tempfile.TemporaryDirectory() as tmp:
        for t in descargar(tmp):
            with tarfile.open(t) as f:
                for m in f.getmembers():
                    if m.isfile() and not os.path.exists(os.path.join(carpeta, m.name)):
                        f.extract(m, carpeta, filter="data")
                        n += 1
    print(f"archivo_voces: {n} ficheros recuperados en {carpeta}")


def subir(carpeta):
    with tempfile.TemporaryDirectory() as tmp:
        hay = nombres_archivados(descargar(tmp))
        nuevos = [(r, p) for r, p in ficheros(carpeta) if r not in hay] if os.path.isdir(carpeta) else []
        if not nuevos:
            print("archivo_voces: nada nuevo que archivar")
            return
        if gh("view", TAG).returncode:
            gh("create", TAG, "-t", TAG, "-n", "Locuciones de ElevenLabs ya pagadas (archivo permanente; no borrar)")
        nombre = os.path.join(tmp, f"voces_{os.environ.get('GITHUB_RUN_ID') or int(time.time())}_{os.environ.get('GITHUB_RUN_ATTEMPT', '1')}_{int(time.time())}.tar")
        with tarfile.open(nombre, "w") as f:
            for r, p in nuevos:
                f.add(p, arcname=r)
        r = gh("upload", TAG, nombre)
        if r.returncode:
            print(f"::warning::archivo_voces: no se pudo subir ({r.stderr.strip()[-200:]}); queda en la caché de Actions")
            return
        print(f"archivo_voces: {len(nuevos)} ficheros archivados en la release «{TAG}»")


def _ficheros_pieza(voces):
    """Ficheros de voces que merece guardar (solo si hay teléfono o invitado); [] si no."""
    fs = sorted(f for f in os.listdir(voces) if os.path.isfile(os.path.join(voces, f))) if os.path.isdir(voces) else []
    return fs if any(f.startswith(("tel_", "inv_")) for f in fs) else []


def _assets_piezas():
    r = subprocess.run(["gh", "api", f"repos/{os.environ.get('GITHUB_REPOSITORY', 'Deisputnik/neogestlab-redes')}/releases/tags/{TAG_PIEZAS}"], capture_output=True, text=True)
    return json.loads(r.stdout).get("assets", []) if r.returncode == 0 else []


def guardar_pieza(pid, voces):
    """Archiva las voces de un capítulo. No sobrescribe: cada versión distinta queda con su huella."""
    fs = _ficheros_pieza(voces)
    if not fs:
        return False
    h = hashlib.sha1()
    for f in fs:
        with open(os.path.join(voces, f), "rb") as o:
            h.update(f.encode() + o.read())
    nombre = f"{pid}__{h.hexdigest()[:10]}.tar"
    if any(a["name"] == nombre for a in _assets_piezas()):
        return True
    if gh("view", TAG_PIEZAS).returncode:
        gh("create", TAG_PIEZAS, "-t", TAG_PIEZAS, "-n", "Voces de teléfono e invitados de cada capítulo (archivo permanente; no borrar)")
    with tempfile.TemporaryDirectory() as tmp:
        ruta = os.path.join(tmp, nombre)
        with tarfile.open(ruta, "w") as t:
            for f in fs:
                t.add(os.path.join(voces, f), arcname=f)
        r = gh("upload", TAG_PIEZAS, ruta)
    if r.returncode:
        print(f"::warning::archivo_voces: no se pudieron guardar las voces de {pid} ({r.stderr.strip()[-200:]})")
        return False
    print(f"archivo_voces: voces de {pid} guardadas en «{TAG_PIEZAS}»")
    return True


def bajar_pieza(pid, voces):
    """Recupera la versión más reciente de las voces guardadas del capítulo. False si no hay."""
    suyos = sorted((a for a in _assets_piezas() if a["name"].startswith(pid + "__")), key=lambda a: a["created_at"])
    if not suyos:
        return False
    with tempfile.TemporaryDirectory() as tmp:
        if gh("download", TAG_PIEZAS, "-p", suyos[-1]["name"], "-D", tmp).returncode:
            return False
        os.makedirs(voces, exist_ok=True)
        with tarfile.open(os.path.join(tmp, suyos[-1]["name"])) as t:
            t.extractall(voces, filter="data")
    print(f"archivo_voces: voces de {pid} recuperadas de «{TAG_PIEZAS}»")
    return True


def piezas(listos):
    for pid in sorted(os.listdir(listos)) if os.path.isdir(listos) else []:
        guardar_pieza(pid, os.path.join(listos, pid, "voces"))


if __name__ == "__main__":
    accion, carpeta = sys.argv[1], sys.argv[2]
    {"bajar": bajar, "subir": subir, "piezas": piezas}[accion](carpeta)
