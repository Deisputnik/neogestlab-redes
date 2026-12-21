import bpy, sys
sys.path.insert(0, __file__.rsplit("/",1)[0])
exec(open(__file__.rsplit("/",1)[0] + "/comun.py").read())
_marks = {}
def _mark(k): _marks[k] = set(S.collection.objects)
HZ = 3.28
_mark('cab')
HZ = 3.28
parts = [ell("cr", (0,0.08,HZ+0.30), (1.02,1.04,0.95)),
         ell("face", (0,-0.30,HZ-0.22), (0.76,0.66,0.62)),
         ell("brow", (0,-0.62,HZ+0.27), (0.82,0.36,0.24)),
         ell("chL", (-0.62,-0.50,HZ-0.22), (0.27,0.30,0.20)),
         ell("chR", ( 0.62,-0.50,HZ-0.22), (0.27,0.30,0.20)),
         ell("max", (0,-0.60,HZ-0.56), (0.50,0.36,0.27))]
skull = union(parts, bone, voxel=0.03, smooth=5)
for sx in (-1,1):
    carve(skull, ell("eyec", (sx*0.38,-0.97,HZ+0.02), (0.30,0.40,0.31), socket))
carve(skull, ell("n1", (-0.065,-0.99,HZ-0.34), (0.085,0.22,0.135), socket, rot=(0,math.radians(28),0)))
carve(skull, ell("n2", ( 0.065,-0.99,HZ-0.34), (0.085,0.22,0.135), socket, rot=(0,math.radians(-28),0)))
# colour the carved faces dark
if socket.name not in [m.name for m in skull.data.materials]: skull.data.materials.append(socket)

# eyes: friendly eyeballs sitting in the sockets
for sx in (-1,1):
    ex, ey, ez = sx*0.37, -0.68, HZ+0.01
    ell("eye", (ex,ey,ez), (0.215,0.19,0.215), white)
    ell("iris", (ex-sx*0.02,ey-0.170,ez+0.005), (0.122,0.040,0.122), iris)
    ell("pup", (ex-sx*0.02,ey-0.203,ez+0.005), (0.070,0.018,0.070), pupil)
    ell("gl", (ex-sx*0.02+0.038,ey-0.222,ez+0.047), (0.022,0.008,0.022), glint)

# eyebrows (bone ridges, one raised = curious)
curve("browL", [(-0.66,-0.86,HZ+0.36),(-0.40,-1.01,HZ+0.45),(-0.14,-0.95,HZ+0.37)], 0.062, bone, radii=[0.5,1.0,0.7])
curve("browR", [( 0.14,-0.95,HZ+0.43),( 0.40,-1.01,HZ+0.57),( 0.66,-0.86,HZ+0.47)], 0.062, bone, radii=[0.7,1.0,0.5])

# teeth
def teeth(z, h, n, rx, ry, y0, prefix):
    for i in range(n):
        a = math.radians(-58 + 116*i/(n-1))
        x = math.sin(a)*rx; y = y0 - math.cos(a)*ry
        box(prefix, (x,y,z), (0.092,0.085,h), bone, rot=(0,0,a*0.75), bevel=0.032)
teeth(HZ-0.79, 0.16, 10, 0.44, 0.34, -0.625, "tu")
ell("mouth", (0,-0.55,HZ-0.93), (0.42,0.34,0.14), socket)

_mark('jaw')
# jaw (slightly open: smiling / talking)
JD = -0.07
jaw = [curve("jawc", [(-0.70,-0.05,HZ-0.55+JD),(-0.55,-0.50,HZ-0.93+JD),(-0.28,-0.88,HZ-1.13+JD),(0,-0.97,HZ-1.16+JD),
                      (0.28,-0.88,HZ-1.13+JD),(0.55,-0.50,HZ-0.93+JD),(0.70,-0.05,HZ-0.55+JD)], 0.135, bone, radii=[0.75,0.9,1.0,1.15,1.0,0.9,0.75]),
       ell("chin", (0,-0.93,HZ-1.18+JD), (0.27,0.17,0.16), bone)]
curve("ramL", [(-0.70,-0.05,HZ-0.55+JD),(-0.76,0.02,HZ-0.18)], 0.10, bone)
curve("ramR", [( 0.70,-0.05,HZ-0.55+JD),( 0.76,0.02,HZ-0.18)], 0.10, bone)
teeth(HZ-1.00+JD, 0.13, 10, 0.40, 0.33, -0.595, "tl")

_mark('gafas')
# gafas
def ring(cx, cz, r, y):
    pts = [(cx+math.cos(t)*r, y, cz+math.sin(t)*r) for t in [2*math.pi*i/24 for i in range(24)]]
    curve("ring", pts, 0.042, frame, cyclic=True)
gy, gz, gr = -1.17, HZ-0.01, 0.335
for sx in (-1,1):
    ring(sx*0.395, gz, gr, gy)
    curve("temple", [(sx*(0.395+gr),gy,gz+0.05),(sx*0.93,-0.62,gz+0.10),(sx*1.04,0.05,gz+0.06),(sx*1.01,0.28,gz-0.18)], 0.030, frame)
curve("bridge", [(-0.075,gy,gz+0.09),(0,gy-0.02,gz+0.16),(0.075,gy,gz+0.09)], 0.032, frame)

_mark('cuerpo')
# cuerpo
for i in range(5):
    z = HZ-1.02 - i*0.17
    ell("vert", (0,0.12,z), (0.235-0.004*i,0.22,0.070), bone)
    ell("disc", (0,0.12,z-0.085), (0.15,0.14,0.045), socket)

torso = union([ell("t1", (0,0.20,0.75), (1.12,0.66,1.20)), ell("t2", (0,0.20,1.38), (1.28,0.62,0.62)),
               ell("t3", (0,0.20,-0.20), (1.02,0.70,1.00)),
               ell("shL", (-1.12,0.20,1.40), (0.48,0.50,0.46)), ell("shR", (1.12,0.20,1.40), (0.48,0.50,0.46))], jacket, voxel=0.06, smooth=6)

def panel(name, pts, th, m, bev=0.025):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [g for g in ex["geom"] if isinstance(g, bmesh.types.BMVert)]: v.co.y += th
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, m, smooth=False)
    md = o.modifiers.new("b","BEVEL"); md.width = bev; md.segments = 3
    return o
panel("shirtp", [(-0.44,-0.50,1.90),(0.44,-0.50,1.90),(0.0,-0.55,0.45)], 0.12, shirt)
for sx in (-1,1):
    panel("lap", [(sx*0.34,-0.55,1.94),(sx*0.70,-0.50,1.72),(sx*0.56,-0.55,1.50),(sx*0.72,-0.53,1.40),(sx*0.04,-0.64,0.38),(sx*0.02,-0.62,0.52)][::sx], 0.10, lapel)
    panel("collar", [(sx*0.02,-0.60,1.93),(sx*0.36,-0.56,2.02),(sx*0.42,-0.62,1.66)][::sx], 0.06, shirt)
    panel("bow", [(sx*0.03,-0.70,1.76),(sx*0.40,-0.70,1.93),(sx*0.40,-0.70,1.57)][::sx], 0.11, tie, 0.05)
ell("knot", (0,-0.69,1.75), (0.095,0.09,0.095), tie)
for z in (0.20,-0.25):
    ell("btn", (0.03,-0.66,z), (0.065,0.04,0.065), frame)
curve("pocket", [(0.48,-0.56,0.92),(0.88,-0.44,0.94)], 0.028, lapel)
box("pen", (0.66,-0.53,1.02), (0.05,0.05,0.26), brass, bevel=0.02)

# ---------- arms and hands ----------
def phalanx(a, b, r):
    a, b = Vector(a), Vector(b)
    curve("ph", [a, b], r, bone, smooth_pts=False)
    ell("j1", a, (r*1.35,)*3, bone, seg=20); ell("j2", b, (r*1.35,)*3, bone, seg=20)
def finger(base, d1, d2, l1=0.20, l2=0.17, r=0.040):
    a = Vector(base); b = a + Vector(d1).normalized()*l1; c = b + Vector(d2).normalized()*l2
    phalanx(a,b,r); phalanx(b,c,r*0.85)

_mark('mano')
# raised right-of-screen hand, index finger up (teaching gesture)
curve("armR", [(1.22,0.15,1.35),(1.72,-0.10,0.45),(1.62,-0.55,0.35)], 0.27, jacket, radii=[1.25,1.0,0.95])
curve("armR2", [(1.62,-0.55,0.35),(1.50,-0.92,0.95),(1.44,-1.05,1.38)], 0.24, jacket, radii=[1.05,0.95,0.82])
curve("cuffR", [(1.455,-1.03,1.32),(1.435,-1.065,1.46)], 0.20, shirt, smooth_pts=False)
phalanx((1.44,-1.07,1.47),(1.42,-1.10,1.62),0.075)
ell("palm", (1.40,-1.11,1.74), (0.19,0.085,0.17), bone)
finger((1.29,-1.12,1.86), (-0.05,0,1), (0.02,0,1), 0.27, 0.24)
for k,x in enumerate((1.40,1.50,1.58)):
    finger((x,-1.12,1.85-0.03*k), (0.05,-0.45,0.8), (-0.1,-0.45,-0.75), 0.17, 0.15)
finger((1.23,-1.13,1.68), (-0.35,-0.3,0.6), (0.6,-0.4,0.35), 0.17, 0.14, 0.045)

_mark('brazoizq')
# left arm resting with a book
curve("armL", [(-1.22,0.15,1.35),(-1.72,-0.05,0.30),(-1.45,-0.55,-0.05)], 0.27, jacket, radii=[1.25,1.0,0.95])
curve("armL2", [(-1.45,-0.55,-0.05),(-1.05,-1.0,0.02),(-0.80,-1.18,0.08)], 0.23, jacket, radii=[1.05,0.95,0.85])
bk = (-0.55,-1.30,0.22); br = (math.radians(-8), math.radians(14), math.radians(8))
box("cover", bk, (0.86,0.22,1.12), mat("bookc",(0.028,0.055,0.16),0.45, coat=0.3), rot=br, bevel=0.03)
box("pages", (bk[0]+0.035,bk[1],bk[2]), (0.84,0.17,1.06), paper, rot=br, bevel=0.008)
box("band", (bk[0]-0.01,bk[1]-0.115,bk[2]+0.28), (0.66,0.01,0.05), brass, rot=br)
box("band2", (bk[0]+0.05,bk[1]-0.115,bk[2]-0.28), (0.66,0.01,0.05), brass, rot=br)
for k in range(4):
    z = 0.30-0.17*k
    finger((-0.93+0.02*k,-1.40,z), (1,-0.35,0.05), (1,0.1,-0.05), 0.19, 0.16, 0.042)
ell("palmL", (-0.99,-1.30,0.04), (0.12,0.14,0.30), bone)


_mark('fin')
def empty(name, loc, parent=None):
    e = link(bpy.data.objects.new(name, None)); e.location = loc
    bpy.context.view_layer.update()
    if parent: adopt(parent, [e])
    return e
def adopt(p, objs):
    bpy.context.view_layer.update()
    for o in objs:
        o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted()
order = ['cab','jaw','gafas','cuerpo','mano','brazoizq','fin']
grp = {a: list(_marks[b]-_marks[a]) for a, b in zip(order, order[1:])}
root = empty("Rosendo", (0,0,0))
head = empty("Cabeza", (0,0.1,HZ-1.0), root)
jawp = empty("Mandibula", (0,0.0,HZ-0.45), head)
hand = empty("BrazoGesto", (1.62,-0.55,0.35), root)
adopt(head, grp['cab'] + grp['gafas']); adopt(jawp, grp['jaw']); adopt(root, grp['cuerpo'] + grp['brazoizq']); adopt(hand, grp['mano'])
col = bpy.data.collections.new("Rosendo"); S.collection.children.link(col)
for o in list(S.collection.objects): col.objects.link(o); S.collection.objects.unlink(o)
bpy.ops.wm.save_as_mainfile(filepath=__file__.rsplit("/",1)[0] + "/rosendo.blend", compress=True)
