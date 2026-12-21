"""Uso: python3 render.py <camara> <ancho> <muestras> <salida.png> [sin_rosendo]"""
import bpy, sys, os
d = os.path.dirname(os.path.abspath(__file__))
cam, w, n, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
bpy.ops.wm.open_mainfile(filepath=d + "/estancia.blend")
S = bpy.context.scene
if len(sys.argv) < 6:
    with bpy.data.libraries.load(d + "/rosendo.blend") as (src, dst): dst.collections = ["Rosendo"]
    S.collection.children.link(dst.collections[0])
S.camera = bpy.data.objects[cam]
C = S.cycles; C.samples = n; C.use_adaptive_sampling = True; C.adaptive_threshold = 0.03; C.use_denoising = True; C.max_bounces = 5; C.sample_clamp_indirect = 8
S.render.resolution_x = w; S.render.resolution_y = w*16//9
S.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
