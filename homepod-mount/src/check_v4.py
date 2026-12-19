"""v4 verification: watertight, assembly collisions (locked / hanging / insertion / twist / detent), spring-bump
preload, HomePod + power clearances, clamp ring fit, overhangs (support-free) in print orientation."""
import os, sys, json, math, glob
import numpy as np, trimesh, manifold3d as mf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import homepod_mount_v4 as M

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "export_v4")
if M.FRAME_W != 80.0:
    OUT = os.path.join(OUT, f"variant_frame{M.FRAME_W:.0f}x{M.FRAME_W:.0f}")
REF = os.path.join(OUT, "reference")
res = dict(frame=M.FRAME_W)


def load(p):
    return trimesh.load(p)


def man(t):
    return M.to_man(t)


def inter(a, b):
    return (a ^ b).volume()


def moved(m, dz=0.0, rot=0.0):
    return m.rotate((0, 0, rot)).translate((0, 0, dz))


# 1) watertight
wt = {}
for f in sorted(glob.glob(os.path.join(OUT, "*.stl"))):
    t = trimesh.load(f)
    bodies = [b for b in M.to_man(t).decompose() if b.volume() > 1e-3]
    wt[os.path.basename(f)] = dict(watertight=bool(t.is_watertight), bodies=len(bodies), vol_cm3=round(t.volume / 1000, 2),
                                   bbox=[round(x, 1) for x in t.extents])
res["stl"] = wt

ring = man(load(os.path.join(REF, "asm_ring.stl")))
hood = man(load(os.path.join(REF, "asm_hood.stl")))
hood_nb = man(load(os.path.join(REF, "asm_hood_nobumps.stl")))
TW = M.TWIST_DEG

# 2) ring <-> hood
rh = {}
rh["locked_nominal"] = round(inter(ring, hood_nb), 3)
rh["hanging_on_roof_dz-0.2"] = round(inter(ring, moved(hood_nb, -M.ROOF_CLR)), 3)
rh["hanging_dz-0.25"] = round(inter(ring, moved(hood_nb, -0.25)), 3)
rh["bump_preload_overlap_locked(expected>0)"] = round(inter(ring, hood) - inter(ring, hood_nb), 3)
# insertion: hood at entry angle (-TW), coming up from below to the travel height
rh["insertion_path_max"] = round(max(inter(ring, moved(hood_nb, dz, -TW)) for dz in np.arange(-14, M.NOTCH + 0.01, 0.5)), 3)
# twist in travel height
rh["twist_path_max"] = round(max(inter(ring, moved(hood_nb, M.NOTCH, a)) for a in np.arange(-TW, 0.01, 1.0)), 3)
rh["twist_path_bump_ride_overlap(expected>0, arm deflects)"] = round(max(inter(ring, moved(hood, M.NOTCH, a)) for a in np.arange(-TW + 2, -1.5, 2.0)), 3)
# detent: in the pocket, try to turn back (-) without lifting -> must collide
rh["detent_turnback_-2deg(expected>0)"] = round(inter(ring, moved(hood_nb, -0.2, -2.0)), 3)
rh["detent_turnback_-4deg(expected>0)"] = round(inter(ring, moved(hood_nb, -0.2, -4.0)), 3)
rh["detent_turnback_lifted_1.4mm_-3deg(expected>0)"] = round(inter(ring, moved(hood_nb, 1.4, -3.0)), 3)
rh["overtravel_+2deg(expected>0, slot end)"] = round(inter(ring, moved(hood_nb, M.NOTCH, 2.0 + 0.9)), 3)
rh["hood_top_to_ceiling_when_lifted_mm"] = round(M.HOOD_CEIL_GAP - M.NOTCH, 2)
res["ring_hood"] = rh

# 3) hood <-> cage
if M.FRAME_W == 80.0:
    cage = man(load(os.path.join(REF, "asm_cage.stl")))
    hp = man(load(os.path.join(REF, "asm_homepod.stl")))
    pw = man(load(os.path.join(REF, "px_power.stl")))
    ch = {}
    ch["locked"] = round(inter(cage, hood_nb), 3)
    ch["hanging_dz-0.05"] = round(inter(moved(cage, -0.05), hood_nb), 3)
    ch["insertion_path_max"] = round(max(inter(moved(cage, dz, -TW), hood_nb) for dz in np.arange(-15, M.CAGE_POCKET + 0.01, 0.5)), 3)
    ch["twist_path_max"] = round(max(inter(moved(cage, M.CAGE_POCKET, a), hood_nb) for a in np.arange(-TW, 0.01, 1.0)), 3)
    ch["detent_turnback_-2deg(expected>0)"] = round(inter(moved(cage, 0.0, -2.0), hood_nb), 3)
    ch["detent_turnback_lifted_1.4_-3deg(expected>0)"] = round(inter(moved(cage, 1.4, -3.0), hood_nb), 3)
    ch["cage_top_to_hood_bevel_gap_locked_mm"] = M.G_V
    ch["cage_top_to_hood_bevel_gap_lifted_mm(>cloth 1.4)"] = round(M.G_V - M.CAGE_POCKET, 2)
    res["cage_hood"] = ch
    o = {}
    o["cage_vs_homepod"] = round(inter(cage, hp), 3)
    o["hood_vs_homepod"] = round(inter(hood, hp), 3)
    o["ring_vs_power"] = round(inter(ring, pw), 3)
    o["hood_vs_power"] = round(inter(hood, pw), 3)
    o["cage_vs_ring"] = round(inter(cage, ring), 3)
    o["homepod_passes_cage_lugs_clearance_d_mm"] = round(2 * (M.R_IN - M.CAGE_LUG_D) - M.HP_D, 2)
    o["acoustic_gap_mm"] = round(M.Z_REF - M.HP_TOP_W, 2)
    o["hp_top_below_window_zone_top_mm"] = round((M.CAGE_BOTTOM_WORLD + M.Z_WIN_HI) - M.HP_TOP_W, 2)
    res["other"] = o
    # clamp rings in the grooves (local cage coordinates): the ring alone must not touch the walls except
    # through the cloth; ring OD - outer groove wall gap = cloth - interference
    cl = {}
    cage_l = man(load(os.path.join(OUT, "v4_03_cage_hex.stl")))
    for t in M.CLAMP_INTERF:
        ri, ro, i = M.clamp_dims(t)
        cr = M.to_man(M.cq_to_trimesh(M.make_clamp_ring(t), 0.01, 0.08))
        bot = cr.translate((0, 0, 0.0))                               # bottom groove: ring flush with the cage bottom
        top = cr.translate((0, 0, M.Z_GT + 0.01))
        cl[str(t)] = dict(interference=i, cloth_gap_mm=round(M.R_GO - ro, 2), inner_clr_mm=round(ri - M.R_GI, 2),
                          ring_radial_mm=round(ro - ri, 2), bottom_groove_collision=round(inter(cage_l, bot), 3),
                          top_groove_collision=round(inter(cage_l, top), 3),
                          cloth_squeeze_pct=round(100 * i / t, 0))
    res["clamp"] = cl

# 4) overhangs in print orientation
def overhang(path, name):
    t = trimesh.load(path)
    z0 = t.bounds[0][2]
    n = t.face_normals
    c = t.triangles_center
    down = (n[:, 2] < -math.sin(math.radians(45)) - 0.02) & (c[:, 2] > z0 + 0.05)
    a = t.area_faces[down]
    ang = np.degrees(np.arcsin(-n[down, 2])) if down.any() else np.array([])
    flat = down & (n[:, 2] < -0.99)
    return dict(overhang_area_mm2=round(float(a.sum()), 1), worst_deg_from_vertical=round(90 - float(ang.min()), 1) if len(ang) else None,
                flat_down_area_mm2=round(float(t.area_faces[flat].sum()), 2),
                max_flat_down_span_mm=round(float(max((np.ptp(t.vertices[t.faces[f]][:, :2], axis=0).max() for f in np.where(flat)[0]), default=0)), 2))

oh = {}
for f in sorted(glob.glob(os.path.join(OUT, "*.stl"))):
    oh[os.path.basename(f)] = overhang(f, f)
res["overhangs_(down faces steeper than 46.1deg from vertical, bed excluded)"] = oh
print(json.dumps(res, indent=1))
json.dump(res, open(os.path.join(OUT, "check_v4_results.json"), "w"), indent=1)
