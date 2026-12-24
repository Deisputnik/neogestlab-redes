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
    HUECOS = [((sx*0.38,-1.12,HZ+0.015),(0.292,0.70,0.300),(0,0,0)) for sx in (-1, 1)] + [((sx*0.065,-0.99,HZ-0.34),(0.085,0.22,0.135),(0,math.radians(-sx*28),0)) for sx in (-1, 1)]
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

def _piernas(col):
    """Piernas de hueso (orden del dueño, 24/12/2026): salen de la chaqueta y van cruzadas, en postura cómoda."""
    from mathutils import Matrix, Vector
    raiz, hueso = bpy.data.objects["Rosendo"], bpy.data.materials["bone"]
    piezas = []
    pieza = piezas.append
    def funde():
        """Une lo acumulado en un solo hueso, sin costuras."""
        o = _objeto(col, "pierna", list(piezas), hueso); piezas.clear()
        m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = 0.014
        m = o.modifiers.new("s", "SMOOTH"); m.factor = 0.6; m.iterations = 28
        o.data = _fija(o); o.modifiers.clear()
        for p in o.data.polygons: p.use_smooth = True
        o.parent = raiz; o.matrix_parent_inverse = raiz.matrix_world.inverted()
    def bola(c, r): pieza(_elipsoide(c, r if isinstance(r, tuple) else (r,)*3, seg=64))
    def cana(a, b, r0, r1=None):
        """Hueso largo: estrecho en el centro y ancho en los extremos."""
        a, b = Vector(a), Vector(b); eje = b-a; r1 = r1 or r0; bm = bmesh.new(); N, K = 24, 48; aros = []
        q = eje.to_track_quat("Z", "Y")
        for i in range(N+1):
            t = i/N; r = (r0*(1-t)+r1*t)*(1 + 0.55*abs(2*t-1)**4); c = a+eje*t
            aros.append([bm.verts.new(c + q @ Vector((math.cos(2*math.pi*k/K)*r, math.sin(2*math.pi*k/K)*r, 0))) for k in range(K)])
        for u, v in zip(aros, aros[1:]):
            for k in range(K): bm.faces.new((u[k], u[(k+1) % K], v[(k+1) % K], v[k]))
        bm.faces.new(aros[0][::-1]); bm.faces.new(aros[-1]); pieza(bm); bola(a, r0*1.55); bola(b, r1*1.55)   # extremos redondeados, como en un hueso de verdad
    # (cadera, rodilla, tobillo, hacia dónde mira el pie): la derecha apoya en la alfombra y la izquierda cruza por encima, relajada
    cuadros, borrego, suela = _telas_zapatilla()
    for cadera, rodilla, tobillo, mira in (((0.52, -0.02, -0.72), (0.54, -1.42, -0.80), (0.38, -1.46, -2.50), (0.02, -1, 0)),
                                           ((-0.52, -0.02, -0.68), (0.66, -1.64, -0.36), (1.02, -2.16, -1.86), (0.42, -0.86, -0.22))):
        R_, T_ = Vector(rodilla), Vector(tobillo); baja = (T_-R_).normalized(); muslo = (R_-Vector(cadera)).normalized()
        lado = baja.cross(muslo).normalized()   # eje de la bisagra de la rodilla
        cana(cadera, rodilla, 0.150, 0.150)
        for d in (-0.105, 0.105): bola(R_+lado*d, 0.195)
        bola(R_+(muslo-baja*0.35).normalized()*0.175, 0.115); funde()   # rótula
        cana(R_+baja*0.16, T_, 0.122, 0.105); cana(R_+baja*0.30+lado*0.165, T_+lado*0.125, 0.052); funde()
        f = Vector(mira).normalized(); s = f.cross(Vector((0, 0, 1))).normalized(); u = s.cross(f).normalized(); q = Matrix((s, -f, u)).transposed().to_euler()
        L = lambda i, j, k: T_ + s*i + f*j + u*k   # medidas del pie: lado, delante, arriba
        def tela(nombre, partes, mat, liso):
            o = _objeto(col, "pierna", [_elipsoide(L(*c), r, q, 96) for c, r in partes], mat)
            m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = 0.014
            m = o.modifiers.new("s", "SMOOTH"); m.factor = 0.6; m.iterations = liso
            o.data = _fija(o); o.modifiers.clear()
            for p in o.data.polygons: p.use_smooth = True
            o.parent = raiz; o.matrix_parent_inverse = raiz.matrix_world.inverted()
        tela("empeine", [((0, 0.42, -0.15), (0.265, 0.36, 0.175)), ((0, 0.12, -0.10), (0.245, 0.34, 0.20)), ((0, -0.13, -0.10), (0.225, 0.22, 0.19))], cuadros, 25)
        tela("suela", [((0, 0.40, -0.275), (0.285, 0.41, 0.055)), ((0, 0.12, -0.275), (0.25, 0.40, 0.055)), ((0, -0.12, -0.275), (0.245, 0.26, 0.055))], suela, 8)
        tela("cuello", [((math.cos(t)*0.185, -0.02+math.sin(t)*0.185, 0.045+0.035*math.sin(t)), (0.085, 0.085, 0.075)) for t in [2*math.pi*i/20 for i in range(20)]], borrego, 4)

def _pelvis(col):
    """Cadera de hueso (orden del dueño, 24/12/2026): alas abiertas, pubis e isquiones; asoma entre el bajo de la chaqueta y el asiento."""
    raiz, hueso = bpy.data.objects["Rosendo"], bpy.data.materials["bone"]
    P = [((0, 0.34, -0.42), (0.26, 0.14, 0.32), (0.15, 0, 0)), ((0, 0.32, -0.70), (0.15, 0.11, 0.20), (0.4, 0, 0))]   # sacro
    for sx in (-1, 1):
        P += [((sx*0.52, 0.02, -0.42), (0.40, 0.12, 0.34), (0.20, sx*0.35, sx*0.45)),   # ala, abierta hacia fuera
              ((sx*0.72, 0.0, -0.34), (0.19, 0.12, 0.23), (0.2, sx*0.3, sx*0.2)),        # cresta
              ((sx*0.54, -0.04, -0.70), (0.21, 0.21, 0.20), (0, 0, 0)),                  # cotilo
              ((sx*0.28, -0.20, -0.72), (0.27, 0.105, 0.10), (0, 0, sx*0.45)),           # rama del pubis
              ((sx*0.09, -0.30, -0.76), (0.11, 0.095, 0.13), (0, 0, 0)),
              ((sx*0.24, -0.20, -0.87), (0.20, 0.10, 0.085), (0, 0, sx*0.35)),
              ((sx*0.40, -0.04, -0.85), (0.14, 0.17, 0.12), (0, 0, 0))]                  # isquion
    for z in (-0.02, -0.17): P.append(((0, 0.16, z), (0.21, 0.19, 0.062), (0, 0, 0)))    # últimas lumbares
    P.append(((0, 0.20, -0.12), (0.12, 0.12, 0.30), (0, 0, 0)))
    o = _objeto(col, "pelvis", [_elipsoide(*x, seg=80) for x in P], hueso)
    m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = 0.014
    m = o.modifiers.new("s", "SMOOTH"); m.factor = 0.6; m.iterations = 30
    o.data = _fija(o); o.modifiers.clear()
    for p in o.data.polygons: p.use_smooth = True
    o.parent = raiz; o.matrix_parent_inverse = raiz.matrix_world.inverted()

def _chaqueta(col):
    """Bajo de la chaqueta a la altura de la cadera, con dobladillo; mangas de una pieza (sin costura en el codo) y bolsillo de verdad."""
    t = next(o for o in col.all_objects if o.name.split(".")[0] == "t1")
    m = t.modifiers.new("alisa", "SMOOTH"); m.factor = 0.5; m.iterations = 30
    m = t.modifiers.new("fino", "SUBSURF"); m.levels = 1; m.render_levels = 1
    t.data = _fija(t); t.modifiers.clear()
    bm = bmesh.new(); bm.from_mesh(t.data)
    corte = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, 0.2, -0.11), plane_no=(0, 0.10, -1), clear_outer=True)
    aro = [v for v in corte["geom_cut"] if isinstance(v, bmesh.types.BMVert)]; bm.to_mesh(t.data)
    borde = sorted((v.co.copy() for v in aro), key=lambda c: math.atan2(c.y-0.2, c.x)); bm.free()
    m = t.modifiers.new("grosor", "SOLIDIFY"); m.thickness = 0.05; m.offset = -1
    for p in t.data.polygons: p.use_smooth = True
    c = bpy.data.curves.new("bajo", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 0.034; c.bevel_resolution = 12; sp = c.splines.new("POLY")   # dobladillo
    paso = borde[::max(1, len(borde)//160)]; sp.points.add(len(paso)-1); sp.use_cyclic_u = True
    for q, v in zip(sp.points, paso): q.co = (*v, 1)
    c.materials.append(bpy.data.materials["jacket"]); b = bpy.data.objects.new("bajo", c); col.objects.link(b); b.parent = t.parent; b.matrix_parent_inverse = t.matrix_parent_inverse
    for a, z in (("armL", "armL2"), ("armR", "armR2")):
        A, Z = bpy.data.objects[a], bpy.data.objects[z]
        for o in (A, Z): o.data.resolution_u = o.data.render_resolution_u = 40; o.data.bevel_resolution = 16
        bms = []
        for o in (A, Z):
            me = _fija(o); bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bmesh.ops.holes_fill(bm, edges=bm.edges[:]); bms.append(bm)
        codo = Z.matrix_world @ Z.data.splines[0].bezier_points[0].co; bms.append(_elipsoide(codo, (0.262,)*3, seg=64))
        o = _objeto(col, "manga", bms, bpy.data.materials["jacket"])
        m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = 0.018
        m = o.modifiers.new("s", "SMOOTH"); m.factor = 0.6; m.iterations = 25
        o.data = _fija(o); o.modifiers.clear()
        for p in o.data.polygons: p.use_smooth = True
        o.parent = A.parent; o.matrix_parent_inverse = A.parent.matrix_world.inverted()
        bpy.data.objects.remove(A); bpy.data.objects.remove(Z)
    bpy.data.objects["btn"].location.z = 0.30; bpy.data.objects["btn.001"].location.z = 0.05
    bpy.data.objects["pocket"].data.bevel_depth = 0.048   # vivo del bolsillo; el bolígrafo sale de detrás en vez de cruzarlo
    bpy.data.objects["pen"].location.z += 0.085; bpy.data.objects["pen"].location.x += 0.09; bpy.data.objects["pen"].location.y += 0.035
    bpy.data.objects["pen"].rotation_euler.y = 0.12

def _telas_zapatilla():
    """Paño de cuadros, borreguito y suela de goma."""
    def nuevo(nombre, color, rug, bulto=None):
        m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (*color, 1); p.inputs["Roughness"].default_value = rug
        if bulto:
            t = nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = bulto[0]; c = nt.nodes.new("ShaderNodeTexCoord")
            b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bulto[1]; b.inputs["Distance"].default_value = 0.04
            nt.links.new(c.outputs["Object"], t.inputs["Vector"]); nt.links.new(t.outputs["Fac"], b.inputs["Height"]); nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
        return m
    c = nuevo("cuadros", (0.20, 0.02, 0.02), 0.9); nt = c.node_tree; p = nt.nodes["Principled BSDF"]; co = nt.nodes.new("ShaderNodeTexCoord"); ant = None
    for eje, col_ in (("X", (0.012, 0.022, 0.075, 1)), ("Y", (0.012, 0.022, 0.075, 1)), ("X", (0.62, 0.45, 0.20, 1)), ("Y", (0.62, 0.45, 0.20, 1))):
        fina = col_[0] > 0.5
        w = nt.nodes.new("ShaderNodeTexWave"); w.bands_direction = eje; w.wave_profile = "SIN"; w.inputs["Scale"].default_value = 1.6; w.inputs["Phase Offset"].default_value = math.pi if fina else 0
        r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = 0.985 if fina else 0.55; r.color_ramp.elements[1].position = 0.992 if fina else 0.60
        k = nt.nodes.new("ShaderNodeMix"); k.data_type = "RGBA"; k.inputs[7].default_value = col_
        g = nt.nodes.new("ShaderNodeMath"); g.operation = "MULTIPLY"; g.inputs[1].default_value = 0.85 if fina else 0.6
        nt.links.new(co.outputs["Object"], w.inputs["Vector"]); nt.links.new(w.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], g.inputs[0]); nt.links.new(g.outputs["Value"], k.inputs[0])
        if ant: nt.links.new(ant.outputs[2], k.inputs[6])
        else: k.inputs[6].default_value = (0.20, 0.02, 0.02, 1)
        ant = k
    nt.links.new(ant.outputs[2], p.inputs["Base Color"])
    return c, nuevo("borrego", (0.78, 0.70, 0.55), 1.0, (22, 0.9)), nuevo("suela", (0.10, 0.055, 0.03), 0.7)

def aplica():
    col = bpy.data.collections["Rosendo"]
    bpy.context.view_layer.update(); _muelas(col); _craneo(col); _mano_libro(col); _pelvis(col); _piernas(col); _chaqueta(col)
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
            if n in ("dedo", "nudillo", "palma", "pierna", "pelvis", "manga", "t1"): continue
            if n == "cr": continue   # ya viene terminado de _craneo
            if len(o.data.vertices) > 100:
                d = o.modifiers.new("fino", "SUBSURF"); d.levels = 0; d.render_levels = 1
            else:   # paneles y dientes: caras planas limpias con el canto redondeado
                o.modifiers.new("normales", "WEIGHTED_NORMAL")
    _golpe_bump("bone", 0.05); _golpe_bump("jacket", 0.30); _golpe_bump("lapel", 0.25); _golpe_bump("tie", 0.08)
