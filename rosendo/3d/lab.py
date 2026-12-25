"""Pruebas de calidad: python3 lab.py <camara> <salida.png> <antes|despues> [ancho] [muestras] [x0,x1,y0,y1]  (pose base de poses.py)"""
import bpy, sys, os, time
d = os.path.dirname(os.path.abspath(__file__))
cam, out, modo = sys.argv[1:4]
w = int(sys.argv[4]) if len(sys.argv) > 4 else 1080; n = int(sys.argv[5]) if len(sys.argv) > 5 else 128
bpy.ops.wm.open_mainfile(filepath=d + "/estancia.blend"); S = bpy.context.scene
with bpy.data.libraries.load(d + "/rosendo.blend") as (a, b): b.collections = ["Rosendo"]
S.collection.children.link(b.collections[0]); sys.path.insert(0, d); import acabado; acabado.aplica()
if modo == "despues": import calidad; calidad.aplica()
S.camera = bpy.data.objects[cam]
C = S.cycles; C.samples = n; C.use_adaptive_sampling = True; C.adaptive_threshold = 0.02; C.use_denoising = True; C.max_bounces = 5; C.sample_clamp_indirect = 8
S.render.resolution_x, S.render.resolution_y = w, w*16//9
j = bpy.data.objects["Mandibula"]; j.rotation_euler.x += -0.06
if len(sys.argv) > 6:
    R = S.render; R.use_border = R.use_crop_to_border = True
    R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = map(float, sys.argv[6].split(","))
S.render.image_settings.file_format = "PNG"; S.render.filepath = out
t = time.time(); bpy.ops.render.render(write_still=True); print("TIEMPO", cam, modo, round(time.time()-t, 1), flush=True)
