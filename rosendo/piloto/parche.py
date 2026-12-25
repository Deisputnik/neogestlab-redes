"""python3 parche.py [piernas] <camara...> — repinta solo la zona del libro y la mano que lo sujeta, o la de las piernas (no se mueven), y la pega en la base y en todas las poses.
Sirve para retocar esa zona sin volver a pintar los planos enteros (~3 min por plano en local)."""
import bpy, glob, json, os, re, sys
import cv2, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
aqui = os.path.dirname(os.path.abspath(__file__)); d = aqui + "/../3d"; out = aqui + "/../poses"
W, H = 1080, 1920
CAMS = [c for c in sys.argv[1:] if c != "piernas"]
ZONA, MARGEN = (("pierna",), 90) if "piernas" in sys.argv else (("cover", "pages", "dedo", "nudillo", "palma"), 45)
bpy.ops.wm.open_mainfile(filepath=d + "/estancia.blend"); S = bpy.context.scene
with bpy.data.libraries.load(d + "/rosendo.blend") as (a, b): b.collections = ["Rosendo"]
S.collection.children.link(b.collections[0]); sys.path.insert(0, d); import acabado; acabado.aplica(); import calidad; calidad.aplica(); bpy.context.view_layer.update()
C = S.cycles; C.samples = 128; C.use_adaptive_sampling = True; C.adaptive_threshold = 0.02; C.use_denoising = True; C.max_bounces = 5; C.sample_clamp_indirect = 8   # como poses.py
S.render.resolution_x, S.render.resolution_y = W, H; S.render.use_border = S.render.use_crop_to_border = True; S.render.image_settings.file_format = "PNG"
objs = [o for o in bpy.data.objects if o.name.split(".")[0] in ZONA]
for cam in CAMS:
    S.camera = bpy.data.objects[cam]
    P = [w2c(S, S.camera, o.matrix_world @ Vector(c)) for o in objs for c in o.bound_box]; m = MARGEN
    x0, x1 = max(int(min(p.x for p in P)*W)-m, 0), min(int(max(p.x for p in P)*W)+m, W)
    y0, y1 = max(int((1-max(p.y for p in P))*H)-m, 0), min(int((1-min(p.y for p in P))*H)+m, H)
    if x1-x0 < 60 or y1-y0 < 60: print("fuera de cuadro", cam); continue
    S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = x0/W, x1/W, 1-y1/H, 1-y0/H
    S.render.filepath = f"/tmp/parche_{cam}.png"; bpy.ops.render.render(write_still=True)
    p = cv2.imread(S.render.filepath); y1, x1 = min(y0+p.shape[0], H), min(x0+p.shape[1], W); p = p[:y1-y0, :x1-x0]
    alfa = np.ones(p.shape[:2], np.float32); F = 16; r = np.linspace(0, 1, F, dtype=np.float32)   # se funde con lo que ya había
    if x0 > 0: alfa[:, :F] *= r
    if x1 < W: alfa[:, -F:] *= r[::-1]
    if y0 > 0: alfa[:F] *= r[:, None]
    if y1 < H: alfa[-F:] *= r[::-1][:, None]
    bx0, _, by0, _ = json.load(open(f"{out}/{cam}.json")); n = 0
    for f in sorted(glob.glob(f"{out}/{cam}_*.jpg")):
        cola = os.path.basename(f)[len(cam)+1:-4]
        if cola != "base" and not re.fullmatch(r"\d\d", cola): continue
        im = cv2.imread(f); ih, iw = im.shape[:2]
        ox, oy = (0, 0) if cola == "base" else (int(bx0*W), max(H-int(by0*H)-ih, 0))   # el mismo encaje que usa monta.py
        ax0, ax1, ay0, ay1 = max(x0, ox), min(x1, ox+iw), max(y0, oy), min(y1, oy+ih)
        if ax1 <= ax0 or ay1 <= ay0: continue
        q = p[ay0-y0:ay1-y0, ax0-x0:ax1-x0]; al = alfa[ay0-y0:ay1-y0, ax0-x0:ax1-x0, None]
        z = im[ay0-oy:ay1-oy, ax0-ox:ax1-ox]; z[:] = (z*(1-al) + q*al + 0.5).astype(np.uint8)
        cv2.imwrite(f, im, [cv2.IMWRITE_JPEG_QUALITY, 96]); n += 1
    print("HECHO", cam, (x0, x1, y0, y1), n, "imágenes", flush=True)
