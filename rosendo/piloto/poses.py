"""python3 poses.py <camara> — pinta el fotograma base y las 12 poses (cabeza x boca) recortando solo cabeza y brazo."""
import bpy, sys, os, math, json, time
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
aqui = os.path.dirname(os.path.abspath(__file__)); d = aqui + "/../3d"; out = aqui + "/../poses"
cam = sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=d + "/estancia.blend")
S = bpy.context.scene
with bpy.data.libraries.load(d + "/rosendo.blend") as (src, dst): dst.collections = ["Rosendo"]
S.collection.children.link(dst.collections[0])
sys.path.insert(0, d); import acabado; acabado.aplica(); import calidad; calidad.aplica()
S.camera = bpy.data.objects[cam]
C = S.cycles; C.samples = 128; C.use_adaptive_sampling = True; C.adaptive_threshold = 0.02; C.use_denoising = True; C.max_bounces = 5; C.sample_clamp_indirect = 8
W, H = 1080, 1920; S.render.resolution_x, S.render.resolution_y = W, H; S.render.use_persistent_data = True
S.render.image_settings.file_format = "PNG"
O = bpy.data.objects; head, jaw, hand = O["Cabeza"], O["Mandibula"], O["BrazoGesto"]
base = {o: o.rotation_euler.copy() for o in (head, jaw, hand)}
#        cabeza (x: asiente, y: ladea, z: gira)        mano (y)
CAB = [((0.0, 0.0, 0.0), 0.0), ((0.07, -0.09, 0.10), -0.07), ((-0.05, 0.08, -0.09), 0.08)]
CAB += [(tuple(x/2 for x in r), m/2) for r, m in CAB[1:]]   # 3 y 4: a medio camino de la 1 y la 2 (24/12/2026): así dientes y gafas no se ven dobles al girar
BOCA = [-0.06, 0.02, 0.10, 0.19]
def pon(h, m):
    r, mr = CAB[h]
    head.rotation_euler = [base[head][i] + r[i] for i in range(3)]
    jaw.rotation_euler = (base[jaw][0] + BOCA[m], base[jaw][1], base[jaw][2])
    hand.rotation_euler = (base[hand][0], base[hand][1] + mr, base[hand][2])
    bpy.context.view_layer.update()
def descend(o):
    for c in o.children:
        yield c; yield from descend(c)
pts = []
for h in range(3):
    pon(h, 3)
    for o in list(descend(head)) + list(descend(hand)):
        if o.type in ("MESH", "CURVE"):
            pts += [w2c(S, S.camera, o.matrix_world @ Vector(c)) for c in o.bound_box]
x0 = max(min(p.x for p in pts) - 0.04, 0); x1 = min(max(p.x for p in pts) + 0.04, 1)
y0 = max(min(p.y for p in pts) - 0.025, 0); y1 = min(max(p.y for p in pts) + 0.025, 1)
box = [x0, x1, y0, y1]
json.dump(box, open(f"{out}/{cam}.json", "w"))
# centro de la cara (normalizado, y hacia abajo) para centrar el zoom de cada plano
pon(0, 1); cp = []
for o in [head] + list(descend(head)):
    if o.type in ("MESH", "CURVE"): cp += [w2c(S, S.camera, o.matrix_world @ Vector(c)) for c in o.bound_box]
json.dump([round((min(p.x for p in cp)+max(p.x for p in cp))/2, 4), round(1-(min(p.y for p in cp)+max(p.y for p in cp))/2, 4)], open(f"{out}/{cam}_cara.json", "w"))
if len(sys.argv) > 2 and sys.argv[2] == "cara": sys.exit()
def pinta(nombre, borde):
    S.render.use_border = borde; S.render.use_crop_to_border = borde
    if borde:
        S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = x0, x1, y0, y1
    t = time.time(); S.render.filepath = f"{out}/{nombre}.png"; bpy.ops.render.render(write_still=True)
    print("HECHO", nombre, round(time.time() - t), "s", box, flush=True)
# (poses de cabeza, niveles de boca)
NH, NM = (5, 1) if cam == "ojos" else (5, 4)
pon(0, 0); pinta(f"{cam}_base", False)
for h in range(NH):
    for m in range(NM):
        pon(h, m if NM > 1 else 1); pinta(f"{cam}_{h}{m}", True)
import cv2, glob
for f in glob.glob(f"{out}/{cam}_*.png"):
    cv2.imwrite(f[:-4] + ".jpg", cv2.imread(f), [cv2.IMWRITE_JPEG_QUALITY, 95]); os.remove(f)
