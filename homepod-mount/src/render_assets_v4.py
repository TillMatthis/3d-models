"""Proxy + section meshes for the v4 renders (fabric wrapped into the face grooves, closed clamp rings, v4 ring/hood/cage)."""
import os, math, shutil
import numpy as np, trimesh, manifold3d as mf
import cadquery as cq
from shapely.geometry import LineString
import homepod_mount_v4 as V
H = os.path.dirname(os.path.abspath(__file__))
ref = os.path.join(H, "export_v4", "reference"); ref1 = os.path.join(H, "export_v3_1", "reference")
zb = V.CAGE_BOTTOM_WORLD
B = V.B
dZ = V.Z_REF - B.Z_REF       # v3.1 -> v4 reflector shift (cable proxies)


def tm(wp, tol=0.03, ang=0.15): return V.cq_to_trimesh(wp, tol, ang)


def cut_half(t, keep_pos_y=True, ang=0.0):
    m = V.to_man(t) if isinstance(t, trimesh.Trimesh) else t
    b = mf.Manifold.cube((600, 300, 800)).translate((-300, 0 if keep_pos_y else -300, -400)).rotate((0, 0, ang))
    return V.from_man(m ^ b)


T = V.FABRIC_T; o = T / 2
# cloth path (local cage coords): inside the bottom groove against the outer wall -> around the bottom edge -> up the
# outside -> over the 45 deg top edge -> down the outer wall of the top groove
path = [(V.R_GO - o, V.CLAMP_H + 0.7), (V.R_GO - o, -o + 0.01), (V.R_O + o - 0.01, -o + 0.01), (V.R_O + o, V.CAGE_H + 0.4),
        (V.R_GO - o, V.cone_l(V.R_GO) + o + 0.2), (V.R_GO - o, V.Z_GT + 0.5)]
poly = LineString(path).buffer(o, cap_style=2, join_style=1, quad_segs=4)
pts = [(r, z + zb) for r, z in list(poly.exterior.coords)[:-1]]
fabric = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
ft = tm(fabric); ft.export(os.path.join(ref, "px_fabric.stl"))
# clamp rings as installed (OD drawn touching the cloth; in reality they squeeze it by the interference)
ri = V.R_GI + V.CLAMP_IN_CLR; ro = V.R_GO - T - 0.02
cr = V.revolve_profile([(ri + .3, 0), (ro - .6, 0), (ro, .6), (ro, V.CLAMP_H - .6), (ro - .6, V.CLAMP_H), (ri + .3, V.CLAMP_H), (ri, V.CLAMP_H - .3), (ri, .3)])
crs = cr.translate((0, 0, zb + 0.0)).union(cr.translate((0, 0, zb + V.Z_GT)))
ct = tm(crs, 0.01, 0.1); ct.export(os.path.join(ref, "px_clamps.stl"))
# cable proxies shifted with the reflector
for n in ("px_cable_coil", "px_cable_riser", "sec_coil", "sec_riser"):
    t = trimesh.load(os.path.join(ref1, n + ".stl")); t.apply_translation((0, 0, dZ)); t.export(os.path.join(ref, n + ".stl"))
for n in ("px_flushbox", "px_anchors", "sec_ceiling", "sec_flushbox", "sec_anchors"):
    shutil.copy(os.path.join(ref1, n + ".stl"), os.path.join(ref, n + ".stl"))
L = lambda n: trimesh.load(os.path.join(ref, n + ".stl"))
for n, t in (("ring", L("asm_ring")), ("hood", L("asm_hood")), ("cage", L("asm_cage")), ("homepod", L("asm_homepod")),
             ("power", L("px_power")), ("fabric", ft), ("clamps", ct)):
    cut_half(t).export(os.path.join(ref, "sec_" + n + ".stl"))
# lock close-ups: ring+hood sliced horizontally (plan cut through lug, bump and arm)
zc = -4.6
for n in ("asm_ring", "asm_hood"):
    m = V.to_man(L(n)); keep = mf.Manifold.cube((400, 400, 100)).translate((-200, -200, zc - 100))
    V.from_man(m ^ keep).export(os.path.join(ref, "lockA_" + n + ".stl"))
# vertical cut through the ring lug (60 deg) for the J-pocket close-up, and through a cage lug (0 deg)
for n in ("asm_ring", "asm_hood", "asm_cage"):
    m = V.to_man(L(n))
    cut_half(m, ang=60.0 - 90.0 + 90.0).export(os.path.join(ref, "lockV60_" + n + ".stl"))
    cut_half(m, ang=0.0).export(os.path.join(ref, "lockV0_" + n + ".stl"))
# print-orientation assets
cl = trimesh.load(os.path.join(H, "export_v4", "v4_03_cage_hex.stl")); cl.export(os.path.join(ref, "cage_local.stl"))
shutil.copy(os.path.join(H, "export_v4", "v4_05_test_coupon_cage_bottom_slice.stl"), os.path.join(ref, "coupon.stl"))
c1 = trimesh.load(os.path.join(H, "export_v4", "v4_06_test_clamp_ring_cloth1.0_nominal_i0.35.stl"))
c1.export(os.path.join(ref, "coupon_ring.stl"))
print("ok dZ", dZ)
