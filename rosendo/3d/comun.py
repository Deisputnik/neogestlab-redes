import bpy, bmesh, math, random, sys
from mathutils import Vector, Euler
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
# ---------- helpers ----------
def mat(name, color, rough=0.5, metal=0.0, emit=None, emit_s=0.0, sss=0.0, bump=None, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat: b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_s
    if bump:
        kind, scale, strength = bump
        tc = nt.nodes.new("ShaderNodeTexCoord")
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = 0.05
        if kind == "cord":
            t = nt.nodes.new("ShaderNodeTexWave"); t.inputs["Scale"].default_value = scale; t.bands_direction = "X"
        else:
            t = nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
        nt.links.new(t.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def link(o):
    S.collection.objects.link(o); return o

def obj_from_bm(name, bm, m=None, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    if m: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o

def ell(name, loc, sc, m=None, rot=(0,0,0), seg=40):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg//2, radius=1.0)
    o = obj_from_bm(name, bm, m); o.location = loc; o.scale = sc; o.rotation_euler = rot; return o

def box(name, loc, size, m=None, rot=(0,0,0), bevel=0.0, segs=4):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = obj_from_bm(name, bm, m, smooth=bevel > 0); o.location = loc; o.rotation_euler = rot
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = segs
    return o

def curve(name, pts, r, m, radii=None, cyclic=False, smooth_pts=True, caps=True):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 6; c.use_fill_caps = caps
    s = c.splines.new("BEZIER" if smooth_pts else "POLY")
    if smooth_pts:
        s.bezier_points.add(len(pts)-1)
        for i, p in enumerate(pts):
            bp = s.bezier_points[i]; bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
            if radii: bp.radius = radii[i]
    else:
        s.points.add(len(pts)-1)
        for i, p in enumerate(pts): s.points[i].co = (*p, 1)
    s.use_cyclic_u = cyclic
    o = link(bpy.data.objects.new(name, c)); c.materials.append(m); return o

def apply_all(o):
    bpy.context.view_layer.objects.active = o
    for ob in bpy.context.selected_objects: ob.select_set(False)
    o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)

def union(objs, m, voxel=0.035, smooth=3):
    for o in objs: apply_all(o)
    for ob in bpy.context.selected_objects: ob.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = objs[0]
    md = o.modifiers.new("r", "REMESH"); md.mode = "VOXEL"; md.voxel_size = voxel
    sm = o.modifiers.new("s", "SMOOTH"); sm.iterations = smooth; sm.factor = 0.6
    apply_all(o)
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o

def carve(target, cutter):
    apply_all(cutter)
    md = target.modifiers.new("cut", "BOOLEAN"); md.object = cutter; md.operation = "DIFFERENCE"; md.solver = "EXACT"
    apply_all(target)
    bpy.data.objects.remove(cutter)

# ---------- materials ----------
bone   = mat("bone", (0.80,0.69,0.50), 0.48, bump=("noise", 9, 0.22))
socket = mat("socket", (0.055,0.030,0.018), 0.9)
white  = mat("eyew", (0.85,0.82,0.76), 0.18, coat=0.6)
iris   = mat("iris", (0.16,0.075,0.02), 0.15, coat=1.0)
pupil  = mat("pupil", (0.004,0.003,0.002), 0.08, coat=1.0)
glint  = mat("glint", (1,1,1), 0.2, emit=(1,0.95,0.85), emit_s=4)
frame  = mat("frame", (0.045,0.018,0.008), 0.18, coat=0.8)
jacket = mat("jacket", (0.165,0.068,0.026), 0.85, bump=("cord", 4.2, 0.65))
lapel  = mat("lapel", (0.19,0.080,0.030), 0.8, bump=("cord", 4.2, 0.5))
shirt  = mat("shirt", (0.72,0.68,0.58), 0.7)
tie    = mat("tie", (0.28,0.018,0.016), 0.5, bump=("noise", 40, 0.2))
leather= mat("leather", (0.012,0.075,0.045), 0.34, bump=("noise", 26, 0.12), coat=0.25)
wood   = mat("wood", (0.075,0.030,0.011), 0.38, bump=("noise", 3, 0.3), coat=0.2)
wall   = mat("wall", (0.045,0.052,0.050), 0.85, bump=("noise", 30, 0.1))
floor  = mat("floor", (0.05,0.022,0.009), 0.4)
brass  = mat("brass", (0.75,0.50,0.17), 0.28, metal=1.0)
paper  = mat("paper", (0.78,0.72,0.58), 0.8)
china  = mat("china", (0.80,0.78,0.72), 0.12, coat=0.7)
shade  = mat("shade", (0.9,0.62,0.30), 0.8, emit=(1.0,0.55,0.18), emit_s=3.2)
sky    = mat("sky", (0.01,0.025,0.07), 1.0, emit=(0.035,0.085,0.22), emit_s=1.0)
moon   = mat("moon", (1,1,0.9), 1.0, emit=(0.9,0.93,1.0), emit_s=5)

