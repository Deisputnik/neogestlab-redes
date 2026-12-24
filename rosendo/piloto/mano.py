"""python3 mano.py [camara...] — silueta (alfa) de la mano que gesticula en las 3 poses de cada plano y el movimiento que las une (poses/mano.json).
Con eso monta.py la mueve como una pieza rígida: con el flujo óptico solo, el dedo se deshacía sobre el fondo (24/12/2026). ~10 min en local."""
import bpy, json, os, sys
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
aqui = os.path.dirname(os.path.abspath(__file__)); d = aqui + "/../3d"; out = aqui + "/../poses"
CAMS = sys.argv[1:] or ["medio", "primer_plano", "lateral", "lateral_der", "contrapicado", "picado", "general"]
MANO = [0.0, -0.07, 0.08]   # igual que CAB en poses.py
W, H = 1080, 1920
bpy.ops.wm.open_mainfile(filepath=d + "/estancia.blend"); S = bpy.context.scene
with bpy.data.libraries.load(d + "/rosendo.blend") as (a, b): b.collections = ["Rosendo"]
S.collection.children.link(b.collections[0]); sys.path.insert(0, d); import acabado; acabado.aplica()
O = bpy.data.objects; h = O["BrazoGesto"]; b0 = h.rotation_euler.y; brazo = set(h.children_recursive)
for o in S.objects:
    if o.type in ("MESH", "CURVE"): o.is_holdout = o not in brazo
huesos = [o for o in brazo if o.name.split(".")[0] in ("ph", "j1", "j2", "palm", "cuffR", "armR2")]
S.render.resolution_x, S.render.resolution_y = W, H; S.render.film_transparent = True
S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"
C = S.cycles; C.samples = 32; C.use_adaptive_sampling = False; C.use_denoising = False; C.max_bounces = 0
def pon(r): h.rotation_euler.y = b0 + r; bpy.context.view_layer.update()
def puntos(cam):
    P = [w2c(S, O[cam], o.matrix_world @ Vector(c)) for o in huesos for c in o.bound_box]
    return np.array([[p.x*W, (1-p.y)*H] for p in P])
ruta = out + "/mano.json"; R = json.load(open(ruta)) if os.path.exists(ruta) and sys.argv[1:] else {}
for cam in CAMS:
    S.camera = O[cam]; pon(0); A = puntos(cam); r = {}
    for i in range(3):
        pon(MANO[i])
        if i:
            M = np.linalg.lstsq(np.c_[A, np.ones(len(A))], puntos(cam), rcond=None)[0].T; r[str(i)] = [[round(float(x), 6) for x in f] for f in M]
        S.render.filepath = f"{out}/{cam}_mano{i}.png"; bpy.ops.render.render(write_still=True)
        import cv2; im = cv2.imread(S.render.filepath, cv2.IMREAD_UNCHANGED); cv2.imwrite(S.render.filepath, im[..., 3])
    R[cam] = r; print("HECHO", cam, flush=True)
json.dump(R, open(ruta, "w"))
