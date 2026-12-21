"""Banner y avatar del canal a partir del plató 3D. Uso: python3 canal_arte.py <carpeta_salida>"""
import bpy, sys, os
from mathutils import Vector
d = os.path.dirname(os.path.abspath(__file__)); out = os.path.abspath(sys.argv[1])
bpy.ops.wm.open_mainfile(filepath=d + "/estancia.blend")
S = bpy.context.scene
with bpy.data.libraries.load(d + "/rosendo.blend") as (src, dst): dst.collections = ["Rosendo"]
S.collection.children.link(dst.collections[0])
C = S.cycles; C.use_adaptive_sampling = True; C.adaptive_threshold = 0.03; C.use_denoising = True; C.max_bounces = 5; C.sample_clamp_indirect = 8
def toma(name, loc, target, lens, fit, focus, fstop, w, h, n):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_fit = fit; c.sensor_width = 36; c.sensor_height = 36
    o = bpy.data.objects.new(name, c); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    c.dof.use_dof = True; c.dof.focus_distance = (Vector(focus)-Vector(loc)).length; c.dof.aperture_fstop = fstop
    S.camera = o; C.samples = n; S.render.resolution_x = w; S.render.resolution_y = h
    S.render.filepath = out + "/" + name + ".png"; bpy.ops.render.render(write_still=True)
toma("avatar", (0.3,-10.5,3.45), (0,0,3.12), 108, "VERTICAL", (0,-1.1,3.2), 0.4, 800, 800, 48)
toma("banner_base", (3.3,-21.5,3.3), (3.3,0,3.05), 50, "HORIZONTAL", (0,-1.0,3.1), 0.4, 2560, 1440, 24)
