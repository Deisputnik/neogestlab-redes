#!/usr/bin/env python3
"""ARCHIVO PERMANENTE de las locuciones de ElevenLabs (norma del dueño: los audios generados se guardan SIEMPRE y no se vuelven a pagar).

La caché de Actions caduca; la release «voces-eleven» no. Uso:
  python3 herramientas/archivo_voces.py bajar <carpeta>   # antes de generar: rellena la caché con todo lo ya pagado
  python3 herramientas/archivo_voces.py subir <carpeta>   # después: sube en un .tar solo lo que aún no está archivado
Cada .tar va acompañado de la lista de sus ficheros dentro de él; no se borra ni se sobrescribe nada.
"""
import glob, os, subprocess, sys, tarfile, tempfile, time

TAG = "voces-eleven"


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


if __name__ == "__main__":
    accion, carpeta = sys.argv[1], sys.argv[2]
    {"bajar": bajar, "subir": subir}[accion](carpeta)
