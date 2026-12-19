"""Blender 4.2 headless renders for v4:  blender -b -P render_blender_v4.py -- <view>"""
import bpy, sys, os, math, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "export_v4", "reference"); OUT = os.path.join(HERE, "renders_v4"); os.makedirs(OUT, exist_ok=True)
view = sys.argv[sys.argv.index("--") + 1]
S = json.load(open(os.path.join(HERE, "export_v4", "dimensions_summary_v4.json")))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 112; sc.cycles.use_denoising = True
sc.cycles.transparent_max_bounces = 16
sc.render.resolution_x, sc.render.resolution_y = 1800, 1350
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 0.45

def mat(name, rgb, rough=0.5, sheen=0.0, metal=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    if sheen: b.inputs["Sheen Weight"].default_value = sheen
    return m

def fabric_mat():
    m = bpy.data.materials.new("fabric"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.58, 0.59, 0.61, 1); b.inputs["Roughness"].default_value = 0.75
    b.inputs["Metallic"].default_value = 0.25; b.inputs["Sheen Weight"].default_value = 0.5
    # open knit: 3D voronoi cells (~0.9 mm) on object coords -> no UV/projection streaks on the cylinder
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 1.1
    vo.inputs["Randomness"].default_value = 0.15
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.6
    mr.inputs["To Min"].default_value = 0.45; mr.inputs["To Max"].default_value = 0.97
    nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Alpha"])
    bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.35
    nt.links.new(vo.outputs["Distance"], bu.inputs["Height"]); nt.links.new(bu.outputs["Normal"], b.inputs["Normal"])
    return m

M = dict(petg=mat("petg", (0.86, 0.86, 0.84), 0.38), hp=mat("hp", (0.80, 0.80, 0.79), 0.95, sheen=0.6),
         hp_dark=mat("hp_dark", (0.10, 0.10, 0.11), 0.9, sheen=0.4), fabric=fabric_mat(),
         ring_s=mat("ring_s", (0.30, 0.48, 0.72), 0.5), hood_s=mat("hood_s", (0.93, 0.62, 0.30), 0.5),
         cage_s=mat("cage_s", (0.88, 0.88, 0.86), 0.45), cable=mat("cable", (0.92, 0.92, 0.90), 0.6),
         dark=mat("dark", (0.06, 0.06, 0.06), 0.4, metal=0.5), power=mat("power", (0.97, 0.97, 0.95), 0.5),
         box=mat("box", (0.85, 0.42, 0.12), 0.6), crings=mat("crings", (0.12, 0.38, 0.72), 0.45), clamp=mat("clamp", (0.16, 0.42, 0.75), 0.45), bump=mat("bump", (0.85, 0.2, 0.25), 0.45),
         fabric_s=mat("fabric_s", (0.20, 0.21, 0.24), 0.85))

def load(name, m, dz=0.0, dx=0.0):
    bpy.ops.wm.stl_import(filepath=os.path.join(REF, name + ".stl"))
    o = bpy.context.selected_objects[0]; o.data.materials.append(m); o.location.z += dz; o.location.x += dx
    bpy.ops.object.shade_auto_smooth(angle=math.radians(35)); return o

def world(strength=0.5, col=(0.94, 0.94, 0.95)):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength

def area(loc, rot, size, energy, color=(1, 1, 1)):
    l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = energy; l.color = color
    o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o

def camera(loc, look_at, lens=60, ortho=None):
    c = bpy.data.cameras.new("c"); c.clip_start = 1; c.clip_end = 10000
    if ortho: c.type = "ORTHO"; c.ortho_scale = ortho
    else: c.lens = lens
    o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); sc.camera = o; o.location = loc
    o.rotation_euler = (Vector(look_at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

def plane(col, size=8000, rot=(0, 0, 0), loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
    o = bpy.context.active_object; o.data.materials.append(mat("bd", col, 0.9)); return o

def save(name, labels=None):
    sc.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
    if labels is not None:
        pts = {}
        for k, p in labels.items():
            v = world_to_camera_view(sc, sc.camera, Vector(p))
            pts[k] = (v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y)
        json.dump(pts, open(os.path.join(OUT, name + "_labels.json"), "w"))

Z = S["z"]; zb = Z["cage_bottom"]; C = S["cage"]; G = C["groove"]
VIEW_DIR = lambda ang: (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
if view in ("hero", "hero_lattice"):
    world(0.35); plane((0.80, 0.80, 0.79)); sc.view_settings.exposure = 0.85
    load("asm_ring", M["petg"]); load("asm_hood", M["petg"]); load("asm_cage", M["petg"]); load("asm_homepod", M["hp"])
    if view == "hero":
        load("px_fabric", M["fabric"]); load("px_clamps", M["petg"])
    area((-250, -300, -500), (-35, -25, 0), 400, 1.6e6); area((350, 150, -300), (25, 50, 0), 300, 5e5, (1, 0.97, 0.92))
    camera((-250, -400, -470), (0, 0, -70), lens=72)
    save("v4_01_view_from_below" if view == "hero" else "v4_02_view_from_below_lattice_no_fabric")
elif view == "section":
    world(0.55)
    load("sec_ceiling", mat("plaster", (0.90, 0.89, 0.86), 0.95)); load("sec_flushbox", M["box"])
    load("sec_ring", M["ring_s"]); load("sec_hood", M["hood_s"]); load("sec_cage", M["cage_s"])
    load("sec_fabric", M["fabric_s"]); load("sec_clamps", M["clamp"]); load("sec_homepod", M["hp_dark"])
    load("sec_power", M["power"]); load("sec_coil", M["cable"]); load("sec_riser", M["cable"]); load("sec_anchors", M["dark"])
    plane((0.50, 0.51, 0.53), rot=(math.radians(90), 0, 0), loc=(0, 300, 0))
    area((-200, -500, -50), (80, 0, -20), 500, 1.6e6); area((250, -400, -200), (70, 0, 40), 300, 4e5)
    camera((0, -1500, -60), (0, 0, -60), ortho=300)
    save("v4_03_section_view", labels=dict(
        ring=(-50, 0, -4), hood=(-64.0, 0, -10), lug=(-50.2, 0, zb + C["h"] - 9.5),
        strut=(-56.6, 0, zb + 45), fabric=(59.1, 0, zb + 45),
        ctop=(55.2, 0, zb + G["top_groove_bottom_z"] + 3.5), cbot=(55.2, 0, zb + 3.0), seat=(44, 0, zb + 5),
        gap_top=(0, 0, Z["reflector"]), gap_bot=(0, 0, Z["reflector"] - 15), touch=(0, 0, Z["hp_bottom"])))
elif view in ("detail_top", "detail_bot"):
    world(0.55)
    load("sec_cage", M["cage_s"]); load("sec_fabric", M["fabric_s"]); load("sec_clamps", M["clamp"])
    load("sec_hood", M["hood_s"]); load("sec_homepod", M["hp_dark"])
    plane((0.50, 0.51, 0.53), rot=(math.radians(90), 0, 0), loc=(0, 300, 0))
    area((-200, -500, -50), (80, 0, -20), 500, 1.6e6)
    zc = zb + ((C["h"] - 8.0) if view == "detail_top" else 6.0)
    sc.render.resolution_x, sc.render.resolution_y = 1350, 1350
    xc = 55.0
    camera((xc, -1500, zc), (xc, 0, zc), ortho=19 if view == "detail_bot" else 24)
    save("v4_07_fabric_clamp_" + ("top" if view == "detail_top" else "bottom"), labels=dict(c=(xc, 0, zc)))
elif view in ("lockA", "lockA_zoom"):
    # plan cut z=-4.6 through ring lug, J-pocket, spring arm + bump in the V-notch (seen from above, ceiling removed)
    world(0.55, (0.93, 0.93, 0.94))
    load("lockA_asm_ring", M["ring_s"]); load("lockA_asm_hood", M["hood_s"])
    area((0, 0, 300), (0, 0, 0), 400, 9e5); area((200, 200, 120), (-40, 40, 0), 200, 2e5, (1, 0.97, 0.92))
    sc.view_settings.exposure = 0.1
    if view == "lockA":
        tgt = (-3.5, 53.0, -6.0); sc.render.resolution_x, sc.render.resolution_y = 2000, 800
        camera((tgt[0], tgt[1], 300), tgt, ortho=100)
    else:
        a = math.radians(127.0); tgt = (62.6 * math.cos(a), 62.6 * math.sin(a), -6.0)
        sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
        cam = camera((tgt[0], tgt[1], 300), tgt, ortho=19)
        sc.camera.rotation_euler.z += math.radians(127.0 - 90.0)
    pt = lambda ang, rr, z=-4.6: (rr * math.cos(math.radians(ang)), rr * math.sin(math.radians(ang)), z)
    save("v4_04_lock_ring_hood_plan_cutaway" + ("_zoom_spring" if view == "lockA_zoom" else ""), labels=dict(
        lug=pt(60, 62.9), pocket_end=pt(60 - 11.0, 63.5), arm=pt(118, 63.2), slit=pt(108, 64.5), bump=pt(134, 61.0),
        notch=pt(134, 60.3), entry=pt(85, 63.5), root=pt(115.5, 66.0)))
elif view in ("lockV60", "lockV0"):
    ang = 60.0 if view == "lockV60" else 0.0
    world(0.55, (0.93, 0.93, 0.94))
    load(view + "_asm_ring", M["ring_s"]); load(view + "_asm_hood", M["hood_s"]); load(view + "_asm_cage", M["cage_s"])
    d = VIEW_DIR(ang); n = VIEW_DIR(ang - 90)
    l = area((n[0] * 300, n[1] * 300, 50), (0, 0, 0), 500, 1.2e6)
    l.rotation_euler = (Vector((0, 0, 0)) - Vector((n[0] * 300, n[1] * 300, 50))).to_track_quat("-Z", "Y").to_euler()
    if view == "lockV60":
        r, z, ortho = 62.5, -5.0, 16
    else:
        r, z, ortho = 51.0, Z["spigot_top"] - 3.5, 20
    tgt = (r * d[0], r * d[1], z)
    sc.render.resolution_x, sc.render.resolution_y = 1500, 1350; sc.view_settings.exposure = 0.0
    camera((tgt[0] + n[0] * 1500, tgt[1] + n[1] * 1500, tgt[2]), tgt, ortho=ortho)
    save("v4_05_lock_ring_hood_J_pocket_section" if view == "lockV60" else "v4_06_lock_cage_hood_section",
         labels=dict(t=tgt))
elif view == "print":
    world(0.5, (0.93, 0.93, 0.94))
    load("cage_local", M["petg"], dx=-75)
    load("coupon", M["petg"], dx=75); load("coupon_ring", M["clamp"], dx=75 + 125)
    plane((0.62, 0.63, 0.65), size=3000, loc=(0, 0, -0.01))
    area((-150, -250, 250), (45, 0, -30), 300, 1.1e6); area((250, -150, 120), (60, 0, 60), 200, 2.5e5, (1, 0.97, 0.92))
    camera((55, -500, 290), (62, 0, 20), lens=44)
    save("v4_09_print_orientation_cage_coupon_ring")
