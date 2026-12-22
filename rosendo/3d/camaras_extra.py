"""Añade al plató las cámaras de los planos nuevos (idempotente). python3 camaras_extra.py"""
import bpy, os
from mathutils import Vector
d = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=d + "/estancia.blend")
S = bpy.context.scene
def camara(name, loc, target, lens, focus, fstop):
    if name in bpy.data.objects:
        o = bpy.data.objects[name]; bpy.data.objects.remove(o, do_unlink=True)
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_fit = "VERTICAL"; c.sensor_height = 36
    o = bpy.data.objects.new(name, c); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    c.dof.use_dof = True; c.dof.focus_distance = (Vector(focus)-Vector(loc)).length; c.dof.aperture_fstop = fstop
CAMS = {
 "lateral_der":  ((8.0, -11.5, 3.4), (-0.2, 0.3, 1.95), 62, (0, -0.8, 2.8), 0.40),
 "contrapicado": ((1.0, -9.8, 0.9), (0.0, 0.0, 3.2), 52, (0, -1.0, 3.2), 0.45),
 "picado":       ((-1.6, -10.5, 6.3), (0.0, 0.0, 2.7), 58, (0, -1.0, 3.2), 0.45),
 "ojos":         ((0.0, -6.5, 3.47), (0.06, 0.0, 3.40), 80, (0, -1.1, 3.4), 0.30),
}
for n, a in CAMS.items(): camara(n, *a)
bpy.ops.wm.save_as_mainfile(filepath=d + "/estancia.blend")
print("cámaras:", [o.name for o in bpy.data.objects if o.type == "CAMERA"])
