import bpy, sys
sys.path.insert(0, __file__.rsplit("/",1)[0])
exec(open(__file__.rsplit("/",1)[0] + "/comun.py").read())
# ---------- armchair ----------
box("back", (0,1.15,0.55), (3.5,0.7,3.5), leather, bevel=0.55, segs=8)
for sx in (-1,1):
    box("wing", (sx*1.78,0.95,1.25), (0.50,0.85,1.7), leather, rot=(0,math.radians(sx*6),math.radians(sx*14)), bevel=0.24, segs=8)
    box("arm", (sx*2.02,-0.15,-0.75), (0.72,2.3,1.25), leather, bevel=0.34, segs=8)
    for k in range(9):
        ell("nail", (sx*2.02 + 0.27*math.cos(math.pi*k/8), -1.31, -0.45 + 0.27*math.sin(math.pi*k/8)), (0.035,)*3, brass, seg=12)
box("seat", (0,0.0,-1.35), (3.5,2.2,0.8), leather, bevel=0.3, segs=8)
for x in (-1.05,0,1.05):
    for z in (1.35,2.0):
        ell("tuft", (x + (0.5 if z > 1.6 else 0),0.80,z-0.55), (0.06,0.04,0.06), leather, seg=12)

# patas y faldón del sillón
box("faldon", (0,0.05,-2.03), (3.55,2.15,0.62), leather, bevel=0.14, segs=5)
for sx in (-1.55,1.55):
    for y in (-0.82,0.95):
        curve("pata_sillon", [(sx,y,-2.30),(sx*1.04,y,-2.90)], 0.14, wood, radii=[1.15,0.7], smooth_pts=False)
# ---------- room ----------
box("wall", (0,6.6,4), (24,0.3,18), wall)
box("floor", (0,2,-3.0), (24,14,0.2), floor)
cols = [(0.16,0.022,0.018),(0.02,0.07,0.05),(0.02,0.035,0.11),(0.20,0.10,0.02),(0.11,0.045,0.02),(0.30,0.24,0.15),(0.055,0.012,0.045)]
bmats = [mat(f"bk{i}", c, 0.55) for i,c in enumerate(cols)]
def shelf_unit(x0, x1, z_levels, y=5.6):
    for z in z_levels:
        box("shelf", ((x0+x1)/2,y,z), (x1-x0+0.2,0.95,0.12), wood, bevel=0.02)
        x = x0+0.1
        while x < x1-0.25:
            w = random.uniform(0.13,0.30); h = random.uniform(0.75,1.25); d = random.uniform(0.5,0.7)
            lean = random.random() < 0.07
            box("b", (x+w/2+(0.18 if lean else 0), y-0.05+random.uniform(-0.05,0.08), z+0.06+h/2), (w,d,h), random.choice(bmats),
                rot=(0, math.radians(14) if lean else 0, 0), bevel=0.02, segs=2)
            if random.random() < 0.7:
                for dz in (h*0.30, -h*0.30):
                    box("g", (x+w/2+(0.18 if lean else 0), y-0.05-d/2-0.012, z+0.06+h/2+dz), (w*0.82,0.015,0.035), brass, rot=(0, math.radians(14) if lean else 0, 0))
            x += w + 0.012 + (0.40 if lean else 0)
    for x in (x0-0.12, x1+0.12):
        box("side", (x,y,2.6), (0.18,1.0,11.0), wood, bevel=0.03)
shelf_unit(-4.6, 0.9, [-1.3,0.25,1.8,3.35,4.9,6.45])
# window with night sky
wx, wz = 2.55, 4.3
box("skyp", (wx,6.40,wz), (2.5,0.05,3.9), sky)
ell("moon", (wx+0.45,6.33,wz+0.95), (0.30,0.03,0.30), moon)
for _ in range(35):
    ell("star", (wx+random.uniform(-1.15,1.15),6.34,wz+random.uniform(-1.6,1.8)), (0.012,)*3, moon, seg=8)
for dx in (-1.30,0,1.30): box("fv", (wx+dx,6.22,wz), (0.14,0.16,4.1), wood, bevel=0.02)
for dz in (-2.0,0,2.0): box("fh", (wx,6.22,wz+dz), (2.75,0.16,0.14), wood, bevel=0.02)
# floor lamp
lx, ly = 2.45, 2.3
curve("pole", [(lx,ly,-2.9),(lx,ly,2.35)], 0.055, brass, smooth_pts=False)
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.72, radius2=0.42, depth=0.85)
o = obj_from_bm("shadem", bm, shade); o.location = (lx,ly,2.65)
# side table with cup
box("table", (-2.55,-0.35,-0.55), (1.1,1.1,0.12), wood, bevel=0.05)
curve("leg", [(-2.55,-0.35,-2.9),(-2.55,-0.35,-0.6)], 0.09, wood, smooth_pts=False)
curve("cup", [(-2.45,-0.55,-0.45),(-2.45,-0.55,-0.02)], 0.23, china, smooth_pts=False)
ell("tea", (-2.45,-0.55,-0.015), (0.20,0.20,0.008), mat("team",(0.14,0.045,0.008),0.08))
curve("handle", [(-2.68,-0.55,-0.10),(-2.86,-0.55,-0.22),(-2.68,-0.55,-0.35)], 0.04, china)
ell("saucer", (-2.45,-0.55,-0.46), (0.40,0.40,0.035), china)

# ---------- light, camera ----------
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True
bg = W.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.012,0.014,0.022,1); bg.inputs["Strength"].default_value = 1.0
def area(loc, energy, color, size, target=(0,0,2.2)):
    l = bpy.data.lights.new("a","AREA"); l.energy = energy; l.color = color; l.size = size
    o = link(bpy.data.objects.new("a", l)); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
area((3.6,-5.0,5.2), 520, (1.0,0.74,0.48), 2.6)          # warm key from lamp side
area((-5.5,-5.5,2.2), 130, (0.62,0.72,1.0), 5.0)         # soft cool fill
area((2.9,4.6,5.4), 420, (0.38,0.55,1.0), 1.6, (0,0,3.0))# moon rim
area((-3.4,3.0,5.6), 260, (1.0,0.55,0.25), 1.2, (0,0,3.0))
area((-1.5,3.2,6.0), 120, (1.0,0.66,0.38), 2.0, (-2,6,2)) # light on books
def point(loc, e, color, r=0.25):
    l = bpy.data.lights.new("p","POINT"); l.energy = e; l.color = color; l.shadow_soft_size = r
    o = link(bpy.data.objects.new("p", l)); o.location = loc
point((lx,ly,2.6), 140, (1.0,0.60,0.26))


# ---------- plató completo ----------
planks = [mat(f"plank{i}", c, 0.48, bump=("noise", 4, 0.25), coat=0.08) for i,c in enumerate([(0.075,0.032,0.012),(0.095,0.042,0.016),(0.060,0.025,0.010),(0.085,0.036,0.013)])]
bpy.data.objects.remove(bpy.data.objects["floor"])
x = -9.0
while x < 9.0:
    y = -12 + random.uniform(-3,0)
    while y < 6.5:
        L = random.uniform(2.5,4.5)
        box("plank", (x+0.35, y+L/2, -3.0), (0.69, L-0.02, 0.2), random.choice(planks), bevel=0.012, segs=1)
        y += L
    x += 0.70
rugR = mat("rugR", (0.19,0.018,0.014), 0.95, bump=("noise", 55, 0.5)); rugG = mat("rugG", (0.45,0.28,0.09), 0.95, bump=("noise", 55, 0.5)); rugB = mat("rugB", (0.018,0.028,0.08), 0.95, bump=("noise", 55, 0.5))
for k,(sx,sy,m) in enumerate([(9.0,6.4,rugR),(8.3,5.7,rugG),(8.0,5.4,rugB),(5.6,3.6,rugG),(5.3,3.3,rugR)]):
    box("rug", (0,-0.8,-2.88+k*0.006), (sx,sy,0.03), m, bevel=0.01, segs=1)
for sx in (-1,1):
    box("sidew", (sx*9.0,-2.5,4), (0.3,18.4,18), wall)
    for k in range(7):
        box("panelz", (sx*8.80,-9+k*2.4,-1.55), (0.10,2.1,2.3), wood, bevel=0.05)
    box("rail", (sx*8.78,-2.5,-0.25), (0.16,18.4,0.16), wood, bevel=0.04)
box("zocalo", (0,6.40,-2.55), (18,0.14,0.7), wood, bevel=0.04)
# cortinas
curt = mat("curtain", (0.16,0.012,0.012), 0.75, bump=("noise", 60, 0.2))
for side, cx in ((-1, wx-1.75),(1, wx+1.75)):
    for k in range(5):
        px = cx + (k-2)*0.17
        curve("cort", [(px,6.02+0.10*(k%2),wz+2.45),(px+side*0.05,6.0+0.10*(k%2),wz),(px+side*0.22,6.02+0.10*(k%2),wz-2.6),(px+side*0.16,6.02,-2.8)], 0.13, curt)
    curve("tie", [(cx-0.45,5.86,wz-1.9),(cx+side*0.15,5.80,wz-2.05),(cx+0.55,5.86,wz-1.9)], 0.045, brass)
curve("barra", [(wx-2.7,6.0,wz+2.5),(wx+2.7,6.0,wz+2.5)], 0.06, brass, smooth_pts=False)
# chimenea
stone = mat("stone", (0.20,0.17,0.14), 0.75, bump=("noise", 6, 0.6))
dark = mat("hollin", (0.008,0.006,0.005), 0.95)
fx = 6.6
for sx in (-1,1): box("jamba", (fx+sx*1.25,5.85,-1.0), (0.65,0.95,3.8), stone, bevel=0.07)
box("dintel", (fx,5.85,1.05), (3.15,0.95,0.55), stone, bevel=0.07)
box("repisa", (fx,5.70,1.45), (3.55,1.25,0.20), wood, bevel=0.05)
box("fondo", (fx,6.3,-1.0), (1.9,0.1,3.6), dark)
box("base", (fx,5.6,-2.82), (3.3,1.5,0.18), stone, bevel=0.05)
for i,(dx,rz) in enumerate([(-0.35,0.35),(0.30,-0.3),(0.0,0.05)]):
    curve("lena", [(fx+dx-0.45,5.75,-2.55+0.1*i-rz*0.3),(fx+dx+0.45,5.75,-2.55+0.1*i+rz*0.3)], 0.13, wood, smooth_pts=False)
fireA = mat("fireA", (1,0.25,0.02), 1, emit=(1.0,0.20,0.01), emit_s=4); fireB = mat("fireB", (1,0.6,0.1), 1, emit=(1.0,0.52,0.07), emit_s=6)
for i in range(11):
    bx = fx + random.uniform(-0.55,0.55); h = random.uniform(0.5,1.25)
    curve("llama", [(bx,5.75,-2.45),(bx+random.uniform(-0.15,0.15),5.75,-2.45+h*0.55),(bx+random.uniform(-0.2,0.2),5.75,-2.45+h)], 0.15, fireA if i%3 else fireB, radii=[0.8,0.7,0.02])
point((fx,5.2,-1.7), 260, (1.0,0.38,0.08), 0.5)
# reloj de repisa y velas
curve("reloj", [(fx,5.65,2.15),(fx,5.80,2.15)], 0.50, wood, smooth_pts=False)
curve("esfera", [(fx,5.60,2.15),(fx,5.66,2.15)], 0.39, paper, smooth_pts=False)
curve("aguja1", [(fx,5.55,2.15),(fx,5.55,2.45)], 0.022, dark, smooth_pts=False)
curve("aguja2", [(fx,5.55,2.15),(fx+0.22,5.55,2.05)], 0.028, dark, smooth_pts=False)
def vela(x,y,z,h=0.55):
    curve("plat", [(x,y,z),(x,y,z+0.08)], 0.17, brass, smooth_pts=False)
    curve("vela", [(x,y,z+0.08),(x,y,z+h)], 0.075, paper, smooth_pts=False)
    ell("llamita", (x,y,z+h+0.13), (0.05,0.05,0.12), fireB)
    point((x,y-0.12,z+h+0.18), 9, (1.0,0.55,0.18), 0.08)
vela(fx-1.25,5.45,1.55); vela(fx+1.25,5.45,1.55,0.40)
# cuadro sobre la chimenea
box("marco", (fx,6.35,4.3), (2.5,0.12,3.0), brass, bevel=0.06)
box("lienzo", (fx,6.27,4.3), (2.1,0.05,2.6), mat("lienzo",(0.03,0.07,0.06),0.6,bump=("noise",3,0.8)))
box("templo_b", (fx,6.22,3.75), (1.5,0.04,0.12), paper)
for i in range(5): box("columna", (fx-0.6+0.3*i,6.22,4.25), (0.12,0.04,0.9), paper)
panel_pts = [(fx-0.85,6.22,4.72),(fx+0.85,6.22,4.72),(fx,6.22,5.25)]
bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in panel_pts]); obj_from_bm("fronton", bm, paper, smooth=False)
# librería izquierda
shelf_unit(-8.5, -5.6, [-1.3,0.25,1.8,3.35,4.9,6.45])
# busto de filósofo sobre columna
marble = mat("marble", (0.62,0.60,0.56), 0.28, bump=("noise", 2.5, 0.15), coat=0.3)
bx, by = -5.2, 3.0
curve("fuste", [(bx,by,-2.7),(bx,by,-0.35)], 0.42, stone, smooth_pts=False)
box("plinto", (bx,by,-2.8), (1.3,1.3,0.3), stone, bevel=0.05); box("capitel", (bx,by,-0.25), (1.15,1.15,0.22), stone, bevel=0.05)
busto = [ell("bh", (bx,by,0.14), (0.62,0.45,0.34), marble), ell("bc", (bx,by,0.55), (0.20,0.20,0.32), marble),
         ell("bk", (bx,by,1.02), (0.38,0.40,0.48), marble), ell("bn", (bx,by-0.40,1.02), (0.07,0.11,0.15), marble),
         ell("bb", (bx,by-0.26,0.66), (0.27,0.20,0.36), marble), ell("bm", (bx,by-0.37,0.85), (0.22,0.09,0.07), marble)]
for i in range(34):
    a = random.uniform(0,2*math.pi); t = random.uniform(0.15,1.2)
    p = (bx+0.38*math.sin(t)*math.cos(a), by+0.40*math.sin(t)*math.sin(a)+0.05, 1.02+0.48*math.cos(t))
    if not (p[1] < by-0.2 and p[2] < 1.3): busto.append(ell("rizo", p, (0.10,0.10,0.10), marble, seg=12))
for i in range(22):
    busto.append(ell("barba", (bx+random.uniform(-0.2,0.2), by-0.30+random.uniform(-0.1,0.04), 0.66+random.uniform(-0.28,0.14)), (0.085,0.085,0.085), marble, seg=12))
union(busto, marble, voxel=0.028, smooth=2)
# globo terráqueo
gx, gy_, gz_ = 4.7, 2.4, -0.75
glob = mat("globo", (0.03,0.12,0.18), 0.3, coat=0.5)
nt = glob.node_tree; tx = nt.nodes.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = 1.6; tx.inputs["Detail"].default_value = 8
tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], tx.inputs["Vector"])
rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = 0.50; rp.color_ramp.elements[0].color = (0.025,0.11,0.17,1)
rp.color_ramp.elements[1].position = 0.53; rp.color_ramp.elements[1].color = (0.45,0.30,0.11,1)
nt.links.new(tx.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
ell("esferag", (gx,gy_,gz_), (0.82,0.82,0.82), glob)
curve("meridiano", [(gx+0.92*math.sin(a),gy_,gz_+0.92*math.cos(a)) for a in [math.radians(d) for d in range(20,221,20)]], 0.045, brass)
curve("pieg", [(gx,gy_,-2.85),(gx,gy_,gz_-0.9)], 0.085, wood, smooth_pts=False)
for a in (0, 2.1, 4.2):
    curve("pata", [(gx,gy_,-2.3),(gx+0.7*math.cos(a),gy_+0.7*math.sin(a),-2.85)], 0.075, wood, smooth_pts=False)
# pila de libros en el suelo
z = -2.78
for i in range(6):
    h = random.uniform(0.16,0.26); box("pila", (-3.9+random.uniform(-0.08,0.08),1.2,z+h/2), (1.1-i*0.05,0.8,h), random.choice(bmats), rot=(0,0,random.uniform(-0.3,0.3)), bevel=0.03, segs=2); z += h+0.005
area((6.5,-1.0,6.0), 260, (1.0,0.70,0.42), 2.0, (6,5,1.5))
area((-7.0,-1.0,5.0), 80, (0.55,0.66,1.0), 2.5, (-5,3,0))

# ---------- cámaras guardadas en el plató ----------
def camara(name, loc, target, lens, focus, fstop):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_fit = "VERTICAL"; c.sensor_height = 36
    o = link(bpy.data.objects.new(name, c)); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    c.dof.use_dof = True; c.dof.focus_distance = (Vector(focus)-Vector(loc)).length; c.dof.aperture_fstop = fstop
    return o
S.camera = camara("general", (1.1,-24,6.0), (0.75,1.5,1.2), 43, (0,0,2), 0.8)
camara("medio", (0.55,-14.2,2.75), (0,0,2.02), 65, (0,-1.0,3.0), 0.35)
camara("primer_plano", (-0.9,-9.2,3.5), (0,0,3.05), 80, (0,-1.1,3.2), 0.30)
camara("lateral", (-8.5,-11.5,3.6), (0.2,0.3,1.9), 62, (0,-0.8,2.8), 0.40)
S.render.engine = "CYCLES"
S.view_settings.view_transform = "AgX"
try: S.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
col = bpy.data.collections.new("Estancia"); S.collection.children.link(col)
for o in list(S.collection.objects): col.objects.link(o); S.collection.objects.unlink(o)
bpy.ops.wm.save_as_mainfile(filepath=__file__.rsplit("/",1)[0] + "/estancia.blend", compress=True)
