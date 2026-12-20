
import bpy, bmesh, math, sys, os
from pathlib import Path
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view

K = 0.01  # 1 BU = 100 mm
ROOT = Path(__file__).resolve().parent.parent
SRC = str(ROOT / "export") + "/"
OUTD = os.environ.get("OUTD", str(ROOT / "renders") + "/")
args = sys.argv[sys.argv.index("--")+1:]
shot = args[0]; preview = len(args) > 1 and args[1] == "preview"

# ---- geometry constants (geometry.py) ----
A = math.radians(70.0)
U = (-math.cos(A), math.sin(A)); N = (math.sin(A), math.cos(A))
Z0 = 6.0 + 16*math.cos(A)
def P(s, d): return (s*U[0]-d*N[0], Z0 + s*U[1]-d*N[1])
X_S = -143.0
YO = 88.0 + 8.0   # cheek outer base plane

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def load_stl(name):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.stl_import(filepath=SRC + name + ".stl")
    o = bpy.context.selected_objects[0]
    bpy.ops.object.select_all(action="DESELECT")
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(o.data); bm.free()
    return o

def xform(o, m3, t, extra=(0, 0, 0)):
    M = Matrix.Translation(Vector(extra)*K) @ Matrix.Scale(K, 4) @ Matrix.Translation(Vector(t)) @ m3.to_4x4()
    o.data.transform(M); o.data.update()

def smooth(o, ang=32):
    for p in o.data.polygons: p.use_smooth = True
    o.data.shade_flat()
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
    o.select_set(False)

exploded = shot == "03"
ZLIFT = 44.0
# right cheek: world = (px, 96-pz, py); left: (-px, -96+pz, py)
mR = Matrix(((1,0,0),(0,0,-1),(0,1,0)))
mL = Matrix(((-1,0,0),(0,0,1),(0,1,0)))
cR = load_stl("wange_rechts"); xform(cR, mR, (0, 0, 0)); 
cL = load_stl("wange_links");  xform(cL, mL, (0, 0, 0))
# translations: right y = 96 - pz  -> after matrix y=-pz, add 96 ; left y = pz -> add -96
for o, ty in ((cR, 96.0), (cL, -96.0)):
    o.data.transform(Matrix.Translation((0, ty*K, 0))); 
st = load_stl("strebe"); xform(st, Matrix.Identity(3), (X_S, 0, 0), extra=(0, 0, ZLIFT if exploded else 0))
for o in (cR, cL, st): smooth(o)
cR.name, cL.name, st.name = "CheekR", "CheekL", "Strut"

# ---- materials ----
def mat(name, col, rough, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m
def hexc(h):
    h = h.lstrip("#"); r, g, b = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    f = lambda c: ((c+0.055)/1.055)**2.4 if c > 0.04045 else c/12.92
    return (f(r), f(g), f(b), 1)
black = mat("PLA", hexc("#1C1D21"), 0.48, **{"Specular IOR Level": 0.55})
# subtle layer-line-ish micro bump
nt = black.node_tree
noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 900; noise.inputs["Detail"].default_value = 2
bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.03; bump.inputs["Distance"].default_value = 0.001
nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
for o in (cR, cL, st): o.data.materials.append(black)
peg_mat = mat("Peg", hexc("#3A3D42"), 0.42)
box_mat = mat("Acrylic", hexc("#DCE0E6"), 0.30, **{"Transmission Weight": 0.18, "Coat Weight": 0.15, "Coat Roughness": 0.2, "Specular IOR Level": 0.5})

# ---- placeholder box ----
box = None
if shot in ("01", "02", "04"):
    pts = [P(0,0), P(240,0), P(240,16), P(0,16)]
    bm = bmesh.new()
    vs = []
    for y in (-88.0, 88.0):
        vs.append([bm.verts.new((x*K, y*K, z*K)) for (x, z) in pts])
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
    for i in range(4):
        j = (i+1) % 4
        bm.faces.new((vs[0][i], vs[0][j], vs[1][j], vs[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Box"); bm.to_mesh(me); bm.free()
    box = bpy.data.objects.new("Box", me); sc.collection.objects.link(box)
    bv = box.modifiers.new("bev", "BEVEL"); bv.width = 1.0*K; bv.segments = 3; bv.limit_method = "ANGLE"
    bpy.context.view_layer.objects.active = box
    bpy.ops.object.modifier_apply(modifier="bev")
    smooth(box, 40)
    box.data.materials.append(box_mat)

# ---- pegs: Technic 2L, shaft 4.8, end rims 5.8 with split tip ----
def make_peg():
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.4*K, depth=16*K); shaft = bpy.context.object
    parts = [shaft]
    for sgn in (1, -1):
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=2.9*K, radius2=2.45*K, depth=1.6*K, location=(0, 0, sgn*(8-0.8)*K))
        c = bpy.context.object
        if sgn < 0: c.rotation_euler = (math.pi, 0, 0)
        parts.append(c)
    # rim: a short cylinder behind the cone
    for sgn in (1, -1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.9*K, depth=0.8*K, location=(0, 0, sgn*(8-2.0)*K)); parts.append(bpy.context.object)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = shaft
    bpy.ops.object.join()
    peg = bpy.context.object
    # split slit at both tips
    for sgn in (1, -1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, sgn*(8-1.75)*K)); cu = bpy.context.object
        cu.scale = (0.7*K, 8*K, 3.5*K)
        m = peg.modifiers.new("b", "BOOLEAN"); m.object = cu; m.operation = "DIFFERENCE"; m.solver = "EXACT"
        bpy.context.view_layer.objects.active = peg
        bpy.ops.object.modifier_apply(modifier="b")
        bpy.data.objects.remove(cu)
    smooth(peg, 35)
    peg.data.materials.append(peg_mat)
    return peg

pegs = []
if shot in ("01", "03", "04") or shot == "02":
    tmpl = make_peg()
    holes = [(24.0, 6.0), (16.0, 6.0), (224.0, 6.0), (216.0, 6.0)]   # s = 240 - dist, d
    # (s values for dist 216,224 -> 24,16 ; dist 16,24 -> 224,216)
    for side, sg in (("R", 1), ("L", -1)):
        for (s, d) in holes:
            x, z = P(s, d)
            if shot == "04" and side == "L": continue
            if shot == "03":
                yc = sg*(87.4 + 20.0)
            else:
                yc = sg*(87.4)
            ob = bpy.data.objects.new("Peg", tmpl.data); sc.collection.objects.link(ob)
            ob.rotation_euler = (math.pi/2, 0, 0)
            ob.location = (x*K, yc*K, z*K)
            pegs.append(ob)
    bpy.data.objects.remove(tmpl)
    # tmpl data stays alive via users

# ---- cyclorama ----
def make_cyc(az_deg, cx, cy):
    R = 6.0; WALL = 11.0; hf = 40.0; wz = 40.0; hw = 60.0
    prof = [(-hf, 0)]
    prof.append((WALL - R, 0))
    n = 24
    for i in range(1, n+1):
        a = -math.pi/2 + (math.pi/2)*i/n
        prof.append((WALL - R + R*math.cos(a)*1.0, R + R*math.sin(a)))
    # arc end at (WALL, R); then up the wall
    prof.append((WALL, wz))
    verts, faces = [], []
    for (y, z) in prof:
        verts.append((-hw, y, z)); verts.append((hw, y, z))
    for i in range(len(prof)-1):
        a, b, c, d = 2*i, 2*i+1, 2*i+3, 2*i+2
        faces.append((a, d, c, b))
    me = bpy.data.meshes.new("Cyc"); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new("Cyc", me); sc.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    ob.rotation_euler = (0, 0, math.radians(az_deg + 90))
    ob.location = (cx*K, cy*K, 0)
    m = mat("Cyc", hexc("#F0F2F5"), 0.55, **{"Specular IOR Level": 0.25})
    ob.data.materials.append(m)
    return ob

# ---- shot config ----
cfg = {
 "01": dict(az=38, el=19, f=85, tgt=(-85, 0, 105), m=(0.05, 0.07)),
 "02": dict(az=145, el=24, f=85, tgt=(-95, 0, 100), m=(0.05, 0.07)),
 "03": dict(az=42, el=26, f=70, tgt=(-80, 0, 100), m=(0.05, 0.07)),
 "04": dict(az=66, el=20, f=105, tgt=(-70, 95, 215), m=(0.06, 0.10)),
}[shot]
az, el, f = cfg["az"], cfg["el"], cfg["f"]
tgt = Vector(cfg["tgt"])*K

subject = [o for o in (cR, cL, st, box) if o] + pegs
if shot == "04":
    # macro: subject region = cheek top corner near the upper peg pair
    pts = []
    for s in (207, 233):
        for d in (-3, 14):
            x, z = P(s, d)
            for y in (86, 101): pts.append(Vector((x, y, z))*K)
    pts += [Vector((P(s, d)[0], 98, P(s, d)[1]))*K for s in (207, 233) for d in (-3, 14)]
else:
    pts = []
    for o in subject:
        for c in o.bound_box:
            pts.append(o.matrix_world @ Vector(c))
    # bound_box for objects with identity transform: fine
sub_c = sum(pts, Vector())/len(pts)
cyc = make_cyc(az, sub_c.x/K, sub_c.y/K) if shot != "04" else make_cyc(az, -70, 0)

# ---- camera ----
camd = bpy.data.cameras.new("Cam"); camd.lens = f; camd.sensor_width = 36
cam = bpy.data.objects.new("Cam", camd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = 960 if preview else 1920
sc.render.resolution_y = 540 if preview else 1080
dirv = Vector((math.cos(math.radians(el))*math.cos(math.radians(az)), math.cos(math.radians(el))*math.sin(math.radians(az)), math.sin(math.radians(el))))
dist = 14.0 if shot != "04" else 4.0
mx, my = cfg["m"]
def place():
    cam.location = tgt + dirv*dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
def extents():
    xs, ys = [], []
    for p in pts:
        v = world_to_camera_view(sc, cam, p); xs.append(v.x); ys.append(v.y)
    return min(xs), max(xs), min(ys), max(ys)
for it in range(10):
    place()
    x0, x1, y0, y1 = extents()
    cx, cy = (x0+x1)/2, (y0+y1)/2
    camd.shift_x += (cx-0.5); camd.shift_y += (cy-0.5)*(9/16)
    place()
    x0, x1, y0, y1 = extents()
    ratio = max((x1-x0)/(0.75-2*mx), (y1-y0)/(1-2*my))
    dist *= ratio
place(); x0, x1, y0, y1 = extents()
print("FIT", shot, "x %.3f..%.3f  y %.3f..%.3f  dist %.2f" % (x0, x1, y0, y1, dist))
if shot == "04":
    camd.dof.use_dof = True; camd.dof.focus_distance = dist; camd.dof.aperture_fstop = 9.0

# ---- lights (camera-relative) ----
def area(name, rel_az, rel_el, d, size, power, color=(1, 1, 1), shape="RECTANGLE", sy=None):
    a = math.radians(az + rel_az); e = math.radians(rel_el)
    loc = sub_c + Vector((math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e)))*d
    ld = bpy.data.lights.new(name, "AREA"); ld.shape = shape; ld.size = size
    if sy: ld.size_y = sy
    ld.energy = power; ld.color = color
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (sub_c - loc).to_track_quat("-Z", "Y").to_euler()
    return lo
if shot == "04":
    sub_c = tgt
S = 1.0
if shot == "04":
    area("Key", 35, 42, 6, 3.0, 650*S, (1.0, 0.98, 0.95))
    area("Fill", -60, 20, 6, 4, 300*S, (0.95, 0.97, 1.0))
else:
    area("Key", -45, 38, 9, 6, 1500*S, (1.0, 0.98, 0.95))
    area("Fill", 55, 20, 9, 7, 500*S, (0.95, 0.97, 1.0))
area("Rim", 160, 35, 9, 5, 1400*S, (1, 1, 1))
area("Top", 0, 80, 8, 7, 900*S, (1, 1, 1))
area("Rim2", -150, 30, 9, 4, 700*S, (1, 1, 1))
area("StripL", -100, 12, 7, 1.0, 900*S, (1, 1, 1), sy=6)
area("StripR", 95, 18, 7, 1.0, 900*S, (1, 1, 1), sy=6)
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = hexc("#EEF0F3"); bg.inputs["Strength"].default_value = 0.9

# ---- render ----
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"; sc.cycles.samples = 24 if preview else 96
sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 4; sc.cycles.transmission_bounces = 4
sc.cycles.use_adaptive_sampling = True
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.view_settings.exposure = float(os.environ.get("EXPO", "-2.2"))
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
sc.render.filepath = OUTD + ("preview_" if preview else "") + {
    "01": "01_hero_front", "02": "02_rear_three_quarter", "03": "03_exploded_assembly", "04": "04_detail_counterbore"}[shot] + ".png"
sc.render.threads = 8
bpy.ops.render.render(write_still=True)
print("DONE", sc.render.filepath)
