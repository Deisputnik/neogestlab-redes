"""Acabado de calidad (propuesta, 25/12/2026): se aplica después de acabado.aplica(). No toca los .blend ni cambia modelo ni encuadres."""
import bpy, bmesh, math
from mathutils import Vector
HZ = 3.28

def _nodo(nt, tipo, **val):
    n = nt.nodes.new(tipo)
    for k, v in val.items(): n.inputs[k].default_value = v
    return n

def _color(mat, manchas=None, ao=None):
    """Color con variación suave (deja de parecer plástico) y sombra de contacto en juntas y huecos."""
    m = bpy.data.materials.get(mat)
    if not m: return
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; base = tuple(p.inputs["Base Color"].default_value)
    mezcla = nt.nodes.new("ShaderNodeMix"); mezcla.data_type = "RGBA"; A, B = mezcla.inputs[6], mezcla.inputs[7]
    A.default_value = base; B.default_value = base; mezcla.inputs[0].default_value = 0
    if manchas:
        escala, oscuro = manchas
        tc = nt.nodes.new("ShaderNodeTexCoord"); t = _nodo(nt, "ShaderNodeTexNoise", Scale=escala, Detail=8, Roughness=0.7)
        r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = 0.42; r.inputs[2].default_value = 0.66
        nt.links.new(tc.outputs["Object"], t.inputs["Vector"]); nt.links.new(t.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], mezcla.inputs[0])
        B.default_value = tuple(base[i]*oscuro[i] for i in range(3)) + (1,)
    salida = mezcla.outputs[2]
    if ao:
        dist, fuerza, tinte = ao
        a = nt.nodes.new("ShaderNodeAmbientOcclusion"); a.samples = 2; a.only_local = False; a.inputs["Distance"].default_value = dist
        r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = 0.35; r.inputs[2].default_value = 0.95
        r.inputs[3].default_value = fuerza; r.inputs[4].default_value = 0.0
        mm = nt.nodes.new("ShaderNodeMix"); mm.data_type = "RGBA"
        nt.links.new(a.outputs["AO"], r.inputs[0]); nt.links.new(r.outputs[0], mm.inputs[0]); nt.links.new(salida, mm.inputs[6])
        mm.inputs[7].default_value = tuple(base[i]*tinte[i] for i in range(3)) + (1,)
        salida = mm.outputs[2]
    nt.links.new(salida, p.inputs["Base Color"])
    return m

def _pon(mat, **val):
    m = bpy.data.materials.get(mat)
    if m:
        p = m.node_tree.nodes["Principled BSDF"]
        for k, v in val.items(): p.inputs[k.replace("_", " ")].default_value = v

def _grano(mat, escala, fuerza, dist=0.02):
    """Relieve fino añadido sobre el que ya tuviera."""
    m = bpy.data.materials.get(mat)
    if not m: return
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); t = _nodo(nt, "ShaderNodeTexVoronoi", Scale=escala)
    b = _nodo(nt, "ShaderNodeBump", Strength=fuerza, Distance=dist)
    nt.links.new(tc.outputs["Object"], t.inputs["Vector"]); nt.links.new(t.outputs["Distance"], b.inputs["Height"])
    if p.inputs["Normal"].is_linked: nt.links.new(p.inputs["Normal"].links[0].from_socket, b.inputs["Normal"])
    nt.links.new(b.outputs["Normal"], p.inputs["Normal"])

def _luz(nombre, loc, mira, energia, color, tam):
    l = bpy.data.lights.new(nombre, "AREA"); l.energy = energia; l.color = color; l.shape = "DISK"; l.size = tam
    o = bpy.data.objects.new(nombre, l); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(mira)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o

def _lentes():
    m = bpy.data.materials.new("lente"); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.96, 0.98, 1, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.04
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.009
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    cabeza = bpy.data.objects["Cabeza"]
    for sx in (-1, 1):
        bm = bmesh.new(); N, K = 10, 64; R = 0.325; aros = [[bm.verts.new((0, -0.07, 0))]]
        for i in range(1, N+1):
            r = R*i/N
            aros.append([bm.verts.new((r*math.cos(2*math.pi*k/K), -0.07*(1-(r/R)**2), r*math.sin(2*math.pi*k/K))) for k in range(K)])
        for k in range(K): bm.faces.new((aros[0][0], aros[1][k], aros[1][(k+1) % K]))
        for u, v in zip(aros[1:], aros[2:]):
            for k in range(K): bm.faces.new((u[k], v[k], v[(k+1) % K], u[(k+1) % K]))
        for f in bm.faces: f.smooth = True
        me = bpy.data.meshes.new("lente"); bm.to_mesh(me); bm.free(); me.materials.append(m)
        o = bpy.data.objects.new("lente", me); bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update(); o.parent = cabeza; o.matrix_parent_inverse = cabeza.matrix_world.inverted(); o.location = (sx*0.395, -1.17, HZ-0.01)
        o.visible_shadow = False

def _ambiente():
    """Fondo con más profundidad: cielo degradado, estrellas finas, dos apliques y luz cálida dentro de la librería."""
    S = bpy.context.scene
    cielo = bpy.data.materials.get("sky")
    if cielo:
        nt = cielo.node_tree; p = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], r.inputs["Fac"])
        e = r.color_ramp.elements; e[0].position = 0.0; e[0].color = (0.11, 0.16, 0.30, 1); e[1].position = 1.0; e[1].color = (0.006, 0.015, 0.07, 1)
        nt.links.new(r.outputs["Color"], p.inputs["Emission Color"])
    for o in bpy.data.objects:
        if o.name.split(".")[0] == "star": o.scale = o.scale*0.65
    def pieza(nombre, mat, r1, r2, alto, loc):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=r1, radius2=r2, depth=alto)
        for f in bm.faces: f.smooth = True
        me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); me.materials.append(mat)
        o = bpy.data.objects.new(nombre, me); S.collection.objects.link(o); o.location = loc; return o
    for x in (-2.6, 1.6):
        pieza("aplique", bpy.data.materials["shade"], 0.34, 0.22, 0.42, (x, 6.05, 8.25))
        pieza("aplique_pie", bpy.data.materials["brass"], 0.10, 0.05, 0.50, (x, 6.25, 7.85))
        for dz in (0.42, -0.45):
            l = bpy.data.lights.new("aplique_luz", "POINT"); l.energy = 45; l.color = (1.0, 0.56, 0.22); l.shadow_soft_size = 0.1
            o = bpy.data.objects.new("aplique_luz", l); S.collection.objects.link(o); o.location = (x, 6.05, 8.25+dz)
    for x, z in ((-3.4, 4.55), (-0.6, 3.0), (-2.4, 1.45), (-7.0, 3.0)):   # luz de librería bajo cada balda
        _luz("balda", (x, 4.95, z), (x, 5.9, z-1.2), 9, (1.0, 0.62, 0.30), 0.5)

def aplica():
    S = bpy.context.scene
    # hueso: marfil con poros, manchas suaves y sombra en juntas (sin dispersión bajo la superficie: doblaba el tiempo)
    _color("bone", manchas=(2.6, (0.86, 0.78, 0.66)), ao=(0.22, 0.75, (0.45, 0.30, 0.18)))
    _pon("bone", Roughness=0.40); _grano("bone", 38, 0.10)
    # chaqueta de pana y solapas: veta de color, pelillo y sombra en pliegues
    for n in ("jacket", "lapel"):
        _color(n, manchas=(14, (0.70, 0.66, 0.62)), ao=(0.30, 0.7, (0.35, 0.3, 0.3)))
        _pon(n, Sheen_Weight=0.55, Sheen_Roughness=0.35, Sheen_Tint=(0.85, 0.42, 0.2, 1))
    _color("shirt", ao=(0.25, 0.7, (0.45, 0.42, 0.4))); _grano("shirt", 70, 0.15)
    _color("tie", ao=(0.12, 0.6, (0.3, 0.3, 0.3))); _pon("tie", Sheen_Weight=0.3)
    # cuero verde gastado, con grano
    _color("leather", manchas=(2.2, (2.1, 1.7, 1.6)), ao=(0.45, 0.6, (0.3, 0.3, 0.3))); _grano("leather", 30, 0.16)
    _pon("leather", Roughness=0.30)
    _color("wood", manchas=(5, (0.5, 0.45, 0.4)))
    # ojos más vivos
    _color("eyew", ao=(0.16, 0.7, (0.45, 0.35, 0.3))); _pon("iris", Base_Color=(0.27, 0.12, 0.028, 1), Emission_Color=(0.27, 0.11, 0.02, 1), Emission_Strength=0.12)
    for o in [x for x in bpy.data.objects if x.name.split(".")[0] == "gl"]:
        g = o.copy(); bpy.context.scene.collection.objects.link(g); g.scale = o.scale*0.45; g.location = o.location + Vector((-0.070, 0.0, -0.085))
    _lentes()
    # suelo: sin puntitos blancos
    for i in range(4): _pon(f"plank{i}", Roughness=0.62, Coat_Weight=0.0)
    # chimenea: llamas naranjas en vez de blancas
    _pon("fireA", Emission_Strength=0.9, Emission_Color=(1.0, 0.12, 0.004, 1)); _pon("fireB", Emission_Strength=1.2, Emission_Color=(1.0, 0.28, 0.015, 1))
    _pon("shade", Emission_Strength=2.2)
    _ambiente()
    # contraluces que recortan cabeza y hombros del fondo, y un brillo suave de cara
    _luz("recorte_calido", (-2.9, 0.55, 5.0), (0, 0, 2.6), 170, (1.0, 0.55, 0.24), 0.7)
    _luz("recorte_frio", (2.9, 0.65, 4.6), (0, 0, 2.6), 190, (0.45, 0.62, 1.0), 0.7)
    _luz("chispa", (-1.7, -5.5, 4.6), (0, -0.9, 3.2), 28, (1.0, 0.86, 0.70), 0.8)
    for o in bpy.data.objects:   # el relleno frío baja un poco: la cara gana volumen
        if o.type == "LIGHT" and o.name.startswith("a") and abs(o.location.x + 5.5) < 0.1: o.data.energy = 85
