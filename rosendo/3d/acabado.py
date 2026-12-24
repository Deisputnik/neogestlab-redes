"""Acabado fino de Rosendo (orden del dueño, 24/12/2026): dibujo más suave y dos muelas más. Se aplica al cargar rosendo.blend, sin tocar el original.
Uso: acabado.aplica() con la colección «Rosendo» ya enlazada en la escena."""
import bpy, bmesh, math
HZ = 3.28   # altura de la cabeza en modelo_rosendo.py

def _golpe_bump(nombre, fuerza):
    m = bpy.data.materials.get(nombre)
    for n in (m.node_tree.nodes if m else []):
        if n.type == "BUMP": n.inputs["Strength"].default_value = fuerza

def _muelas(col):
    """Una muela más a cada lado, al fondo de la fila de arriba, siguiendo el mismo arco que los otros dientes."""
    dientes = [o for o in col.all_objects if o.name.split(".")[0] == "tu"]
    if len(dientes) != 10: return
    ref = dientes[0]
    for sx in (-1, 1):
        a = math.radians(sx*(58 + 116/9))
        o = ref.copy(); o.data = ref.data.copy(); o.name = "muela"; col.objects.link(o)
        for v in o.data.vertices: v.co.x *= 1.18; v.co.y *= 1.25   # las muelas son algo más anchas
        o.location = (math.sin(a)*0.44, -0.625 - math.cos(a)*0.34, HZ - 0.785); o.rotation_euler = (0, 0, a*0.75)

def _elipsoide(loc, sc, rot=(0, 0, 0), seg=160):
    from mathutils import Euler, Matrix, Vector
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg//2, radius=1.0)
    bm.transform(Matrix.LocRotScale(Vector(loc), Euler(rot), Vector(sc)))
    return bm

def _objeto(col, nombre, bms, mat):
    junto = bmesh.new()
    for bm in bms:
        tmp = bpy.data.meshes.new("tmp"); bm.to_mesh(tmp); bm.free(); junto.from_mesh(tmp); bpy.data.meshes.remove(tmp)
    me = bpy.data.meshes.new(nombre); junto.to_mesh(me); junto.free(); me.materials.append(mat)
    o = bpy.data.objects.new(nombre, me); col.objects.link(o); return o

def _fija(o):
    """Aplica los modificadores y devuelve la malla final."""
    dg = bpy.context.evaluated_depsgraph_get(); return bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)

def _craneo(col):
    """El mismo cráneo de modelo_rosendo.py con el doble de detalle: se alisa ANTES de abrir cuencas y nariz, para que sus bordes queden limpios."""
    hueso, hueco = bpy.data.materials["bone"], bpy.data.materials["socket"]
    P = [((0,0.08,HZ+0.30),(1.02,1.04,0.95)), ((0,-0.30,HZ-0.22),(0.76,0.66,0.62)), ((0,-0.62,HZ+0.27),(0.82,0.36,0.24)),
         ((-0.62,-0.50,HZ-0.22),(0.27,0.30,0.20)), ((0.62,-0.50,HZ-0.22),(0.27,0.30,0.20)), ((0,-0.60,HZ-0.56),(0.50,0.36,0.27))]
    o = _objeto(col, "craneo_fino", [_elipsoide(l, s, seg=96) for l, s in P], hueso)
    r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = 0.016
    a = o.modifiers.new("s", "SMOOTH"); a.factor = 0.6; a.iterations = 45
    o.data = _fija(o); o.modifiers.clear()
    HUECOS = [((sx*0.38,-0.97,HZ+0.02),(0.30,0.40,0.31),(0,0,0)) for sx in (-1, 1)] + [((sx*0.065,-0.99,HZ-0.34),(0.085,0.22,0.135),(0,math.radians(-sx*28),0)) for sx in (-1, 1)]
    for h in HUECOS:
        c = _objeto(col, "corte", [_elipsoide(*h)], hueco)
        b = o.modifiers.new("b", "BOOLEAN"); b.object = c; b.operation = "DIFFERENCE"; b.solver = "EXACT"; b.material_mode = "TRANSFER"
        o.data = _fija(o); o.modifiers.clear(); bpy.data.objects.remove(c)
    me = o.data
    for p in me.polygons: p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(me)
    for e in bm.edges: e.smooth = len({f.material_index for f in e.link_faces}) < 2   # canto vivo solo donde cambia el hueso por el hueco
    bm.to_mesh(me); bm.free()
    viejo = next(x for x in col.all_objects if x.name.split(".")[0] == "cr"); viejo.data = me; bpy.data.objects.remove(o)

def _mano_libro(col):
    """Mano que sujeta el libro: los dedos rodean el canto y se apoyan por fuera de la tapa (antes la atravesaban y parecían huesos sueltos)."""
    from mathutils import Vector
    libro, raiz, hueso = bpy.data.objects["cover"], bpy.data.objects["Rosendo"], bpy.data.materials["bone"]
    for o in [x for x in raiz.children if x.name.split(".")[0] in ("ph", "j1", "j2", "palmL")]: bpy.data.objects.remove(o)
    M = libro.matrix_world.copy(); esc = M.to_scale()
    P = lambda x, y, z: M @ Vector((x/esc.x, y/esc.y, z/esc.z))   # medidas del libro: tapa en y=-0,11; canto izquierdo en x=-0,43
    def pieza(nombre, bm):
        o = _objeto(col, nombre, [bm], hueso)
        for p in o.data.polygons: p.use_smooth = True
        o.parent = raiz; o.matrix_parent_inverse = raiz.matrix_world.inverted()
    def falange(a, b, r):
        eje = b-a; pieza("dedo", _elipsoide((a+b)/2, (r, r, eje.length/2+r*0.4), eje.to_track_quat("Z", "Y").to_euler(), 48))
        cil = bmesh.new(); bmesh.ops.create_cone(cil, segments=48, radius1=r, radius2=r*0.94, depth=eje.length)
        from mathutils import Matrix
        cil.transform(Matrix.LocRotScale((a+b)/2, eje.to_track_quat("Z", "Y"), Vector((1, 1, 1)))); pieza("dedo", cil)
        for c, k in ((a, 1.35), (b, 1.28)): pieza("nudillo", _elipsoide(c, (r*k,)*3, seg=48))
    for z, largo in ((0.27, 0.0), (0.10, 0.04), (-0.07, 0.03), (-0.23, -0.03)):
        a, b, c = P(-0.525, -0.150, z), P(-0.335, -0.178, z+0.012), P(-0.150+largo, -0.170, z)
        falange(a, b, 0.043); falange(b, c, 0.038)
    pieza("palma", _elipsoide(P(-0.565, -0.040, 0.02), (0.105, 0.135, 0.33), M.to_euler(), 96))

def aplica():
    col = bpy.data.collections["Rosendo"]
    bpy.context.view_layer.update(); _muelas(col); _craneo(col); _mano_libro(col)
    boca = bpy.data.materials["socket"].copy(); boca.name = "boca"   # interior de la boca casi negro: antes parecía una pieza marrón suelta
    boca.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.005, 0.004, 1); bpy.data.objects["mouth"].data.materials[0] = boca
    bpy.data.objects["cuffR"].data.bevel_depth = 0.224   # el puño tapa del todo la manga (antes se mordían)
    for o in list(col.all_objects):
        n = o.name.split(".")[0]
        if o.type == "CURVE":
            o.data.resolution_u = 40; o.data.render_resolution_u = 40; o.data.bevel_resolution = 16
        elif o.type == "MESH":
            if n != "cr":
                for p in o.data.polygons: p.use_smooth = True
            for md in o.modifiers:
                if md.type == "BEVEL": md.segments = 8
                if md.type == "BEVEL" and n in ("tu", "tl", "muela"): md.width = 0.040
            if n in ("dedo", "nudillo", "palma"): continue
            if n == "cr": continue   # ya viene terminado de _craneo
            if n == "t1":   # chaqueta: se borran los bultos de la unión de piezas
                s = o.modifiers.new("alisa", "SMOOTH"); s.factor = 0.5; s.iterations = 30
            if n == "t1" or len(o.data.vertices) > 100:
                d = o.modifiers.new("fino", "SUBSURF"); d.levels = 0; d.render_levels = 1
            else:   # paneles y dientes: caras planas limpias con el canto redondeado
                o.modifiers.new("normales", "WEIGHTED_NORMAL")
    _golpe_bump("bone", 0.05); _golpe_bump("jacket", 0.30); _golpe_bump("lapel", 0.25); _golpe_bump("tie", 0.08)
