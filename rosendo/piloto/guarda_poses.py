"""python3 guarda_poses.py <carpeta de artefactos> <camaras...> — comprueba que cada plano está entero y a 1080x1920 y lo copia a poses/. Si falta algo, no toca nada."""
import datetime as dt, glob, os, re, shutil, sys
import cv2
aqui = os.path.dirname(os.path.abspath(__file__)); poses = aqui + "/../poses"; origen, cams = sys.argv[1], sys.argv[2:]
copiar = []
for c in cams:
    nm = 1 if c == "ojos" else 4
    n = [f"{c}_base.jpg", f"{c}.json", f"{c}_cara.json"] + [f"{c}_{h}{m}.jpg" for h in range(5) for m in range(nm)]
    if c != "ojos": n += [f"{c}_mano.json"] + [f"{c}_mano{i}.png" for i in range(5)]
    for x in n:
        f = f"{origen}/poses-{c}/{x}"
        if not os.path.exists(f): sys.exit(f"falta {f}")
        if x.endswith("_base.jpg"):
            im = cv2.imread(f)
            if im is None or im.shape[:2] != (1920, 1080) or im.mean() < 8: sys.exit(f"mal {f}")
        copiar.append((f, f"{poses}/{x}"))
for a, b in copiar: shutil.copy(a, b)
m = aqui + "/../medios.py"; s = open(m, encoding="utf-8").read()   # lo montado hasta ahora lleva el dibujo anterior
open(m, "w", encoding="utf-8").write(re.sub(r'REMONTAR = "[^"]+"', f'REMONTAR = "{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%M:%SZ}"', s, count=1))
print("copiados", len(copiar))
