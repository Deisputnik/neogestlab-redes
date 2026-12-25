"""Imágenes de los perfiles a partir del plató 3D: avatar, figura (Rosendo recortado) y sala (fondo). Uso: python3 canal_arte.py <carpeta_salida> [avatar] [figura] [sala] [giros] [prueba]
Luego canal/perfiles.py las monta. En grande, ~25 min en local."""
import bpy, sys, os
from mathutils import Vector
d = os.path.dirname(os.path.abspath(__file__)); out = os.path.abspath(sys.argv[1])
bpy.ops.wm.open_mainfile(filepath=d + "/estancia.blend")
S = bpy.context.scene
with bpy.data.libraries.load(d + "/rosendo.blend") as (src, dst): dst.collections = ["Rosendo"]
S.collection.children.link(dst.collections[0])
sys.path.insert(0, d); import acabado; acabado.aplica()
C = S.cycles; C.use_adaptive_sampling = True; C.adaptive_threshold = 0.02; C.use_denoising = True; C.max_bounces = 5; C.sample_clamp_indirect = 8
S.render.use_persistent_data = True   # no rehace la escena en cada toma
def toma(name, loc, target, lens, fit, focus, fstop, w, h, n):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_fit = fit; c.sensor_width = 36; c.sensor_height = 36
    o = bpy.data.objects.new(name, c); S.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    c.dof.use_dof = True; c.dof.focus_distance = (Vector(focus)-Vector(loc)).length; c.dof.aperture_fstop = fstop
    S.camera = o; C.samples = n; S.render.resolution_x = w; S.render.resolution_y = h
    S.render.filepath = out + "/" + name + ".png"; bpy.ops.render.render(write_still=True)
O = bpy.data.objects
que = sys.argv[2:] or ["avatar", "figura", "sala"]
PRUEBA = "prueba" in que; ESC = 0.3 if PRUEBA else 1
base = lambda o: o.name.split(".")[0]
suyos = set(bpy.data.collections["Rosendo"].all_objects); mano = set(O["BrazoGesto"].children_recursive)
SILLON = ("back", "arm", "wing", "seat", "faldon", "pata_sillon", "nail", "tuft")
def oculta(regla):
    """Lo que cumple la regla no se ve, pero sigue dando luz, sombra y reflejos."""
    for o in S.objects:
        if o.type in ("MESH", "CURVE", "FONT"): o.visible_camera = not regla(o)
def pinta(*a, **k):
    a = list(a); a[-3:] = [int(a[-3]*ESC), int(a[-2]*ESC), 24 if PRUEBA else a[-1]]; toma(*a)
if "sala" in que:   # biblioteca sin Rosendo, sin sillón y sin lámpara: fondo de las portadas (luego se desenfoca)
    oculta(lambda o: o in suyos or base(o) in SILLON + ("pole", "shadem", "table", "leg", "cup", "saucer", "handle", "tea"))
    for o in suyos: o.hide_render = True
    pinta("sala", (-2.3,-19.0,3.4), (-2.3,0,3.4), 60, "HORIZONTAL", (0,5.0,3.1), 0.8, 2560, 1440, 40)   # tamaño del banner de vídeo
    for o in suyos: o.hide_render = False
S.render.film_transparent = True; S.render.image_settings.color_mode = "RGBA"
if "figura" in que:   # Rosendo en su sillón, recortado, mirando hacia donde irá el título
    oculta(lambda o: o not in suyos and base(o) not in SILLON)
    giro = O["Cabeza"].rotation_euler.copy(); O["Cabeza"].rotation_euler.z += 0.16; O["Cabeza"].rotation_euler.y += 0.04; O["Mandibula"].rotation_euler.x += 0.03
    pinta("figura", (1.2,-20.0,3.0), (0.05,0,1.15), 83, "VERTICAL", (0,-1.0,3.1), 0.8, 1200, 1920, 128)
    O["Cabeza"].rotation_euler = giro; O["Mandibula"].rotation_euler.x -= 0.03
if "giros" in que:   # la misma figura con la cabeza en 5 giros y una con la boca abierta: canal/banner_video.py las anima
    oculta(lambda o: o not in suyos and base(o) not in SILLON)
    giro = O["Cabeza"].rotation_euler.copy(); boca = O["Mandibula"].rotation_euler.x
    import cv2, numpy as np
    ZONA = (150, 200, 850, 920)   # lo único que cambia al mover la cabeza (izq, arriba, der, abajo, en píxeles): el resto se copia de giro2
    R = S.render
    for nombre, dz, db in [("giro2", 0.16, 0.03), ("giro0", -0.02, 0.03), ("giro1", 0.07, 0.03), ("giro3", 0.25, 0.03), ("giro4", 0.34, 0.03), ("boca", 0.16, 0.12)]:
        if "faltan" in que and os.path.exists(f"{out}/{nombre}.png"): continue
        O["Cabeza"].rotation_euler = giro; O["Cabeza"].rotation_euler.z += dz; O["Cabeza"].rotation_euler.y += 0.04; O["Mandibula"].rotation_euler.x = boca + db
        parte = nombre != "giro2" and not PRUEBA
        if parte:
            R.use_border = True; R.use_crop_to_border = False
            R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = ZONA[0]/1000, ZONA[2]/1000, 1 - ZONA[3]/1600, 1 - ZONA[1]/1600
        pinta(nombre, (1.2,-20.0,3.0), (0.05,0,1.15), 83, "VERTICAL", (0,-1.0,3.1), 0.8, 1000, 1600, 64 if not parte else 48)   # 4/3 de la pintura anterior, para el banner a 2560x1440
        if parte:
            R.use_border = False
            base_, nuevo = (cv2.imread(f"{out}/{n}.png", cv2.IMREAD_UNCHANGED).astype(np.float32) for n in ("giro2", nombre))
            m = np.zeros(base_.shape[:2], np.float32); m[ZONA[1]+24:ZONA[3]-24, ZONA[0]+24:ZONA[2]-24] = 1
            m = cv2.blur(m, (41, 41))[..., None]                       # borde fundido: no se ve la unión
            cv2.imwrite(f"{out}/{nombre}.png", np.round(base_*(1 - m) + nuevo*m).astype(np.uint8))
    O["Cabeza"].rotation_euler = giro; O["Mandibula"].rotation_euler.x = boca
if "avatar" in que:   # retrato de estudio: solo Rosendo, sin sala ni mano; el fondo lo pone perfiles.py
    oculta(lambda o: o not in suyos or o in mano)
    for o in mano: o.hide_render = True
    O["Cabeza"].rotation_euler.y += 0.05; O["Cabeza"].rotation_euler.z += 0.04; O["Mandibula"].rotation_euler.x += 0.035
    pinta("avatar", (0.35,-10.5,3.30), (0.02,0,3.06), 100, "VERTICAL", (0,-1.1,3.2), 1.2, 1080, 1080, 160)
