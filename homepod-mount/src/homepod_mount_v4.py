"""HomePod mini ceiling mount v4.

v4 vs v3.2:
* FABRIC: closed press-fit clamp rings (no more open C-rings). The cloth wraps over the visible cage edges into
  axial face grooves (bottom groove opens downwards, top groove opens upwards under the hood). The clamp ring is
  pressed into the groove against the groove's INNER wall; the cloth is squeezed between the ring OD and the
  OUTER groove wall. Clamp force = one parameter CLAMP_INTERF (radial squeeze of the cloth). Ring section
  ~3 x 6 mm. A few drops of CA glue secure it. Glued seam: closed 12 mm strip (no windows) in the lattice.
* LOCKS: ring<->hood: deeper J-pocket (1.75 mm drop, 1.55 mm step), PLUS three printed spring arms in the hood
  band whose V-bumps snap into V-notches in the ceiling-ring OD with preload -> zero rotational/radial play and a
  real threshold (bump must ride out of the notch, arm deflects 0.9 mm). hood<->cage: J-slot with a 1.75 mm deep
  gravity pocket, 45 deg conical bearing faces (cage self-centres on the spigot), tight pocket (0.15 mm/side).
* Cage: same hex/diamond lattice idea as v3.2 (struts 3.5 mm, 50 deg pointed windows), 4 mm deep, cylinder.
* Everything printable without supports on the Kobra S1 in PETG.
Cylinder form, closed hood with reflector floor, stack space, hidden anchors, 15 mm acoustic gap unchanged.
"""
import math, os, json, sys
import numpy as np
import cadquery as cq
import trimesh, manifold3d as mf
from shapely.geometry import Polygon, LineString, box as sbox
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import homepod_mount_v3_1 as B
from homepod_mount_v3_1 import ring, _arc_shell, revolve_profile, sector, make_power_proxy

FRAME_W = B.FRAME_W
# ------------------------------------------------------------------------------------------------ parameters
HP_D, HP_H = B.HP_D, B.HP_H
HP_R = HP_D / 2
ACOUSTIC_GAP = 15.0
TWIST_DEG = 25.0                 # both locks (v3: 22)
# fabric + clamp
FABRIC_T = float(os.environ.get("HPM_FABRIC_T", 1.0))       # nominal cloth thickness the cage/hood are drawn for
CLAMP_INTERF = {0.6: 0.20, 1.0: 0.35, 1.4: 0.50}           # radial squeeze of the cloth per thickness (tune!)
CLAMP_H = 6.0                    # clamp ring height (axial)
GROOVE_W = 3.7                   # radial groove width (same groove for all cloth thicknesses; the ring changes)
CLAMP_IN_CLR = 0.10              # ring ID to groove inner wall (radial)
CLAMP_CH_OUT, CLAMP_CH_IN = 0.6, 0.3
GROOVE_DEPTH = CLAMP_H + 0.5     # straight part; bottom groove adds a 45 deg gable roof (print)
W_IN, W_OUT = 2.0, 1.6           # groove inner wall (carries the bayonet lugs) / outer wall (cloth wraps it)
BOT_CH = 0.6                     # cage bottom outer edge chamfer (cloth wrap + bed)
MOUTH_CH = 0.4                   # bottom groove mouth chamfer on the outer wall
SEAM_STRIP_W = 12.0              # closed glue strip
SEAM_EXTRA = 1.0                 # cloth length extra for the butt joint
# cage lattice
LAT_D = 4.0
STRUT_T = 3.5
N_COL = 15
ROOF_DEG = 50.0
MIN_WIN_AREA = 25.0
# cage <-> hood lock (cage lugs inward, J-slots in the hood spigot)
CAGE_LUG_D = 1.8
CAGE_LUG_TIP = 1.2               # lug height at the tip; 45 deg underside + 45 deg top -> 4.8 mm at the root
CAGE_LUG_ARC = 14.0
CAGE_LUG_ANGS = (0.0, 120.0, 240.0)
HP_PASS_CLR = 0.55               # HomePod passes the lugs with this radial clearance
CAGE_FIT = 0.3                   # cage bore <-> spigot (radial)
CAGE_POCKET = 1.75               # gravity drop into the locking pocket
CAGE_CLR = 0.2                   # vertical clearance in travel
CAGE_SLOT_RCLR = 0.25            # radial clearance at the slot bottom
CAGE_POCKET_CLR_MM = 0.15        # tangential clearance per side in the pocket
CAGE_TRAVEL_CLR_DEG = 0.8
SPIGOT_WALL = 4.0
SPIG_V = 9.0                     # vertical spigot below the 45 deg bevel
G_V = 3.2                        # vertical gap hood bevel -> cage top cone (cloth 1.4 + lift 1.75 + air)
SEAT_CLR = 0.3
LIP_ID, LIP_H = 86.0, 10.0
# ring <-> hood lock (v3.1 geometry, deeper + tighter + spring detent)
RING_H = 8.0
RING_BOT_CH = 1.0
RL_ANGS = (60.0, 180.0, 300.0)
RL_ARC_DEG, RL_D, RL_H, RL_ROOT_CH = 20.0, 2.6, 2.0, 0.5
SLOT_ANG_CLR = 0.8
SLOT_CLR = 0.30                  # radial (v3.1 0.35)
HOOD_FIT_CLR = 0.30              # (v3.1 0.4)
NOTCH = 1.75                     # (v3.1 1.0)
ROOF_CLR = 0.20                  # (v3.1 0.25)
SLOT_BACK = 3.0
LEDGE_CH, LIP_TOP, LEDGE_H = 0.7, 0.6, 1.5
HOOD_CEIL_GAP = NOTCH + 0.35     # hood must lift NOTCH(+clr) to twist
# spring arms (hood band) + V-notches (ring OD)
ARM_A0, ARM_A1 = 55.0, 76.0      # deg from each ring-lug angle (hood coords): root .. free end
ARM_T = 2.0
SLIT = 0.7
ARM_GAP_DEG = 0.8
BUMP_ANG = 74.0
VNOTCH_D = 1.2                   # V-notch depth in the ring OD (90 deg V)
BUMP_PRELOAD = 0.3               # bump V is 0.3 mm 'deeper' than the notch V -> arm stays deflected 0.3 mm when locked
BUMP_Z = (-6.6, -3.0)            # bump flat part, locked hood coords (ring spans -8..0)
# hood
HOOD_WALL, FLOOR_T, R_BLEND_MIN = 3.2, 3.2, 6.0
CABLE_HOLE_D, CABLE_HOLE_R, CABLE_HOLE_ANG = 15.0, 30.0, 180.0

# ------------------------------------------------------------------------------------------------ derived
R_C = B.R_C                                       # ring OD radius (frame dependent)
R_HI = R_C + HOOD_FIT_CLR
R_SB = R_C + RL_D + SLOT_CLR
HOOD_OR_TOP = R_SB + SLOT_BACK
Z_LUG = -HOOD_CEIL_GAP - LIP_TOP - (RL_H + RL_D - HOOD_FIT_CLR + ROOF_CLR)
Z_TRAVEL = Z_LUG - NOTCH
assert Z_LUG - RL_ROOT_CH >= -RING_H
R_IN = HP_R + HP_PASS_CLR + CAGE_LUG_D            # cage bore (top band)
R_SPIG = R_IN - CAGE_FIT
R_GI = R_IN + W_IN
R_GO = R_GI + GROOVE_W
R_O = R_GO + W_OUT                                # cage OD (cloth lies on it)
R_LI = R_O - LAT_D                                # lattice bore
R_HB = R_O + 1.0                                  # hood bottom edge = cloth OD for 1.0 mm cloth
SEAT_R = HP_R + SEAT_CLR
Z_C_LOCAL = math.sqrt(SEAT_R ** 2 - (LIP_ID / 2) ** 2)
_K45 = math.sin(math.radians(45)) - (1 - math.cos(math.radians(45)))
DZ_V = -Z_TRAVEL - HOOD_CEIL_GAP
DR = HOOD_OR_TOP - R_HB
_Z_STACK0 = B.FRAME_PROTRUSION + B.ADAPTER_PROTRUSION + B.ANGLE_ADAPTER_H + B.STACK_CLR


def _h_vis(z_stack):
    z_ref = -(z_stack + FLOOR_T)
    z_he = z_ref + SPIG_V + (R_HB - R_SPIG)
    return -HOOD_CEIL_GAP - z_he


HOOD_EXTRA = max(0.0, round(R_BLEND_MIN * _K45 + DZ_V + DR - _h_vis(_Z_STACK0), 2))
Z_STACK = _Z_STACK0 + HOOD_EXTRA
Z_REF = -(Z_STACK + FLOOR_T)
Z_SPT = Z_REF + SPIG_V                            # spigot top / bevel start
Z_HE = Z_SPT + (R_HB - R_SPIG)                    # hood bottom edge
H_VIS = -HOOD_CEIL_GAP - Z_HE
R_BLEND = (H_VIS - DZ_V - DR) / _K45
assert R_BLEND >= R_BLEND_MIN - 1e-6, R_BLEND
# cage (world)
bevel = lambda r: Z_SPT + (r - R_SPIG)
Z_CT = bevel(R_O) - G_V                            # cage top outer edge
HP_TOP_W = Z_REF - ACOUSTIC_GAP
HP_CTR_W = HP_TOP_W - HP_H / 2
CAGE_BOTTOM_WORLD = HP_CTR_W - Z_C_LOCAL
CAGE_H = Z_CT - CAGE_BOTTOM_WORLD
HP_BOT_W = HP_CTR_W - HP_H / 2
TOTAL_DROP = -HP_BOT_W
cone_l = lambda r: CAGE_H - (R_O - r)             # cage top cone (local)
# cage lugs (local)
LT_W = cone_l(R_IN) - 0.3                          # lug top at the bore
LB_W = LT_W - (CAGE_LUG_TIP + 2 * CAGE_LUG_D)      # lug underside at the bore
# grooves (local)
Z_RING_TOP = cone_l(R_GI) - 0.3
Z_GT = Z_RING_TOP - CLAMP_H - 0.5                  # top groove bottom
Z_TB_CH = Z_GT - 2.0                               # solid under the top groove, then 45 deg to the lattice bore
Z_WIN_HI = Z_TB_CH - (R_LI - R_IN) - 0.3
BB_H = GROOVE_DEPTH + GROOVE_W / 2 + 2.5           # bottom band (groove + gable + solid)
Z_WIN_LO = BB_H + 0.3                              # not coplanar with the inner ledge
CIRC = 2 * math.pi * R_O
PITCH = CIRC / N_COL
TAN = math.tan(math.radians(ROOF_DEG))
assert 2 * (R_IN - CAGE_LUG_D) > HP_D + 1.0
assert LB_W > Z_GT - 1.0


# ================================================================================================ helpers
def to_man(t):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


def from_man(m):
    me = m.to_mesh()
    return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False)


def cq_to_trimesh(wp, tol=0.02, ang=0.1):
    import tempfile
    f = tempfile.mktemp(suffix=".stl")
    cq.exporters.export(wp, f, tolerance=tol, angularTolerance=ang)
    t = trimesh.load(f); os.remove(f); return t


def revolve_poly(poly):
    pts = list(poly.exterior.coords)[:-1]
    return revolve_profile(pts)


# ================================================================================================ 1 ring
def _ring_lug_profile():
    z = Z_LUG
    return [(R_C - 1.0, z - RL_ROOT_CH), (R_C, z - RL_ROOT_CH), (R_C + RL_ROOT_CH, z), (R_C + RL_D, z),
            (R_C + RL_D, z + RL_H), (R_C, z + RL_H + RL_D), (R_C - 1.0, z + RL_H + RL_D)]


def make_ring():
    prof = [(30.0, 0.0), (R_C, 0.0), (R_C, -RING_H + RING_BOT_CH), (R_C - RING_BOT_CH, -RING_H), (30.0, -RING_H)]
    r = revolve_profile(prof)
    cut = (cq.Workplane("XY").workplane(offset=-RING_H - 1).rect(2 * B.HALF_CUT, 2 * B.HALF_CUT)
           .extrude(RING_H + 2).edges("|Z").fillet(B.FRAME_CORNER_R))
    r = r.cut(cut)
    for a in RL_ANGS:
        r = r.union(sector(_ring_lug_profile(), a - RL_ARC_DEG / 2, a + RL_ARC_DEG / 2))
    for a in B.ANCHOR_ANGS:
        x, y = B.BC_R * math.cos(math.radians(a)), B.BC_R * math.sin(math.radians(a))
        r = r.cut(cq.Workplane("XY").workplane(offset=-RING_H - 1).center(x, y).circle(B.ANCHOR_CLEAR / 2).extrude(RING_H + 2))
        r = r.cut(cq.Workplane("XY").workplane(offset=-RING_H - 0.01).center(x, y).circle(B.ANCHOR_CSK_D / 2 + 0.01)
                  .workplane(offset=(B.ANCHOR_CSK_D - B.ANCHOR_CLEAR) / 2 + 0.01).circle(B.ANCHOR_CLEAR / 2).loft())
    # V-notches for the hood spring arms (90 deg V, full height -> printable either way)
    for a in RL_ANGS:
        ang = a + BUMP_ANG
        d = VNOTCH_D
        tri = (cq.Workplane("XY").workplane(offset=-RING_H - 1)
               .polyline([(R_C - d, 0), (R_C + 1.0, -(d + 1.0)), (R_C + 1.0, d + 1.0)]).close().extrude(RING_H + 2))
        r = r.cut(tri.rotate((0, 0, 0), (0, 0, 1), ang))
    return r


# ================================================================================================ 2 hood
def _hood_outer_pts():
    s45, c45 = math.sin(math.radians(45)), math.cos(math.radians(45))
    pts = [(0, Z_REF), (R_SPIG, Z_REF), (R_SPIG, Z_SPT), (R_HB, Z_HE)]
    dz_c = DR - (1 - c45) * R_BLEND
    pts.append((R_HB + dz_c, Z_HE + dz_c))
    cx, cz = HOOD_OR_TOP - R_BLEND, Z_HE + dz_c + s45 * R_BLEND
    for k in range(1, 13):
        ang = math.radians(-45 + 45 * k / 12)
        pts.append((cx + R_BLEND * math.cos(ang), cz + R_BLEND * math.sin(ang)))
    pts += [(HOOD_OR_TOP, -HOOD_CEIL_GAP), (0, -HOOD_CEIL_GAP)]
    return pts


def _hood_inner_pts():
    s45, c45 = math.sin(math.radians(45)), math.cos(math.radians(45))
    dz_c = DR - (1 - c45) * R_BLEND
    cx, cz = HOOD_OR_TOP - R_BLEND, Z_HE + dz_c + s45 * R_BLEND
    zf = Z_REF + FLOOR_T
    r_si = R_SPIG - SPIGOT_WALL
    c_in = (R_HB - Z_HE) - HOOD_WALL * math.sqrt(2)
    assert r_si - c_in > zf + 1.0, (r_si - c_in, zf)
    pts = [(0, zf), (r_si, zf), (r_si, r_si - c_in)]
    ri = R_BLEND - HOOD_WALL
    for k in range(0, 13):
        ang = math.radians(-45 + 45 * k / 12)
        pts.append((cx + ri * math.cos(ang), cz + ri * math.sin(ang)))
    pts += [(HOOD_OR_TOP - HOOD_WALL, 1.0), (0, 1.0)]
    return pts


def _band_poly():
    zb = Z_TRAVEL - LEDGE_H
    w = R_SB + 0.5 - R_HI
    return Polygon([(R_HI, -HOOD_CEIL_GAP + 5), (R_SB + 0.5, -HOOD_CEIL_GAP + 5), (R_SB + 0.5, zb - w), (R_HI, zb)])


def hood_section_poly():
    return Polygon(_hood_outer_pts()).difference(Polygon(_hood_inner_pts()).difference(_band_poly()))


def _slot_profile(z0, r_in=None):
    c = ROOF_CLR
    top_tip = z0 + RL_H + c
    r_in = R_HI - 1.0 if r_in is None else r_in
    return [(r_in, z0 - (R_HI + LEDGE_CH - r_in)), (R_HI + LEDGE_CH, z0), (R_SB, z0),
            (R_SB, top_tip - (R_SB - R_C - RL_D)), (R_C + RL_D, top_tip), (r_in, top_tip + (R_C + RL_D - r_in))]


def ring_slot_cutters():
    z_top = -HOOD_CEIL_GAP
    e = 0.05
    travel = _slot_profile(Z_TRAVEL)
    pk = _slot_profile(Z_LUG, R_HI - 1.37)   # different inner radius: no coincident faces with the travel leg
    pocket = pk[:2] + [(R_SB + e, Z_LUG), (R_SB + e, pk[3][1] - e)] + pk[4:]   # 45 deg corner instead of a flat bridge
    entry = [(R_HI - 0.73, Z_TRAVEL + RL_H / 2), (R_SB + 2 * e, Z_TRAVEL + RL_H / 2), (R_SB + 2 * e, z_top + 2), (R_HI - 0.73, z_top + 2)]
    h = RL_ARC_DEG / 2 + SLOT_ANG_CLR
    out = []
    for A in RL_ANGS:
        out.append(sector(travel, A - h + 0.3, A + TWIST_DEG + h - 0.3))
        out.append(sector(pocket, A - h, A + h))
        out.append(sector(entry, A + TWIST_DEG - h, A + TWIST_DEG + h))
    return out


# --- spring arms
Z_SLIT_KNEE = None


def _slit_poly():
    """(r, z) slit that frees the arm: vertical behind the arm from the top, then 45 deg inward-down into the cavity
    (arm underside = 45 deg, printable)."""
    rk = R_HI + ARM_T + SLIT / 2
    zk = Z_SLIT_K
    line = LineString([(rk, -HOOD_CEIL_GAP + 1.5), (rk, zk), (R_HI - 2.5, zk - (rk - (R_HI - 2.5)))])
    return line.buffer(SLIT / 2, cap_style=2, join_style=2, mitre_limit=3.0)


def _find_slit_knee():
    """lowest knee z for which the arm is a separate piece in the (r, z) section but the wall keeps >= 2.2 mm."""
    global Z_SLIT_K
    sec = hood_section_poly()
    best = None
    for zk in np.arange(Z_TRAVEL - LEDGE_H + 2.0, Z_TRAVEL - LEDGE_H - 4.0, -0.25):
        Z_SLIT_K = zk
        d = sec.difference(_slit_poly())
        parts = list(d.geoms) if d.geom_type == "MultiPolygon" else [d]
        arm = [p for p in parts if p.bounds[2] < R_HI + ARM_T + 0.3 and p.area > 1.0]
        if arm:
            best = zk
            break
    Z_SLIT_K = best
    return best


Z_SLIT_K = 0.0
_find_slit_knee()


def arm_cutters():
    out = []
    sp = [(x, z) for x, z in list(_slit_poly().exterior.coords)[:-1]]
    zlo = Z_SLIT_K - (ARM_T + 4) - 1
    gap = [(R_HI - 2.5, zlo), (R_HI + ARM_T + SLIT, zlo), (R_HI + ARM_T + SLIT, -HOOD_CEIL_GAP + 1.5), (R_HI - 2.5, -HOOD_CEIL_GAP + 1.5)]
    for A in RL_ANGS:
        out.append(sector(sp, A + ARM_A0, A + ARM_A1 + ARM_GAP_DEG / 2))
        out.append(sector(gap, A + ARM_A1, A + ARM_A1 + ARM_GAP_DEG))
    return out


def bumps():
    """V-bumps on the arm free ends (hood coords, locked): tip at R_C - VNOTCH_D - BUMP_PRELOAD, 90 deg V in plan,
    45 deg chamfers top (lead-in when the hood is pushed up over the ring) and bottom (print)."""
    r_b = R_C - VNOTCH_D - BUMP_PRELOAD
    base = R_HI + 0.5
    p = base - r_b
    z0, z1 = BUMP_Z
    out = None
    for A in RL_ANGS:
        ang = A + BUMP_ANG
        v = (cq.Workplane("XY").workplane(offset=z0 - p - 1)
             .polyline([(r_b, 0), (base, -(base - r_b)), (base, base - r_b)]).close().extrude(z1 - z0 + 2 * p + 2))
        top = -HOOD_CEIL_GAP
        prof = [(base, z0 - p), (r_b, z0), (r_b, z1), (r_b + (top - z1), top), (base, top)]
        s = sector(prof, -6, 6)
        bmp = v.intersect(s).rotate((0, 0, 0), (0, 0, 1), ang)
        out = bmp if out is None else out.union(bmp)
    return out


# --- spigot J-slots for the cage lugs
def _cage_lug_lines(dz=0.0):
    """underside / top lines z(r) of the cage lug in WORLD coords for the locked cage lifted by dz."""
    lb = LB_W + CAGE_BOTTOM_WORLD + dz
    lt = LT_W + CAGE_BOTTOM_WORLD + dz
    return (lambda r: lb + (R_IN - r)), (lambda r: lt - (R_IN - r))


def spigot_slot_cutters():
    r_sb = R_IN - CAGE_LUG_D - CAGE_SLOT_RCLR
    r_o = R_SPIG + 1.0
    fu_t, ft_t = _cage_lug_lines(CAGE_POCKET)
    fu_p, ft_p = _cage_lug_lines(0.0)
    travel = [(r_o, fu_t(r_o) - CAGE_CLR), (r_sb, fu_t(r_sb) - CAGE_CLR), (r_sb, ft_t(r_sb) + CAGE_CLR), (r_o, ft_t(r_o) + CAGE_CLR)]
    pocket = [(r_o, fu_p(r_o) - 0.02), (r_sb, fu_p(r_sb) - 0.02), (r_sb, ft_p(r_sb) + CAGE_CLR), (r_o, ft_p(r_o) + CAGE_CLR)]
    entry = [(r_sb, Z_REF - 1), (r_o, Z_REF - 1), (r_o, fu_t(r_o) + 0.6), (r_sb, fu_t(r_sb) + 0.6)]
    hp = CAGE_LUG_ARC / 2 + math.degrees(CAGE_POCKET_CLR_MM / R_IN)
    ht = CAGE_LUG_ARC / 2 + CAGE_TRAVEL_CLR_DEG
    out = []
    for a in CAGE_LUG_ANGS:
        out.append(sector(travel, a - TWIST_DEG - ht, a + hp - 0.05))
        out.append(sector(pocket, a - hp, a + hp))
        out.append(sector(entry, a - TWIST_DEG - ht, a - TWIST_DEG + ht))
    return out


def make_hood_mesh(with_bumps=True):
    """hood as a mesh: robust revolve in CQ, all slot/arm cuts + bumps as manifold booleans (OCC choked on the
    overlapping J-slot sectors). Watertight by construction."""
    sec = hood_section_poly().simplify(0.0005)
    assert sec.geom_type == "Polygon" and len(sec.interiors) == 0
    base = revolve_poly(sec)
    hx, hy = CABLE_HOLE_R * math.cos(math.radians(CABLE_HOLE_ANG)), CABLE_HOLE_R * math.sin(math.radians(CABLE_HOLE_ANG))
    base = base.cut(cq.Workplane("XY").workplane(offset=Z_REF - 1).center(hx, hy).circle(CABLE_HOLE_D / 2).extrude(FLOOR_T + 2))
    eps = 0.37
    m = to_man(cq_to_trimesh(base)).rotate((0, 0, eps))
    cut = [to_man(cq_to_trimesh(p, 0.01, 0.08)).rotate((0, 0, eps)) for p in ring_slot_cutters() + arm_cutters() + spigot_slot_cutters()]
    m = m - mf.Manifold.batch_boolean(cut, mf.OpType.Add)
    if with_bumps:
        m = m + to_man(cq_to_trimesh(bumps(), 0.01, 0.08)).rotate((0, 0, eps))
    return from_man(m.rotate((0, 0, -eps)))


# ================================================================================================ 3 cage
def cage_profile_poly():
    outer = Polygon([(LIP_ID / 2 - 1, 0), (R_O - BOT_CH, 0), (R_O, BOT_CH), (R_O, CAGE_H), (R_IN, cone_l(R_IN)),
                     (R_IN, Z_TB_CH), (R_LI, Z_TB_CH - (R_LI - R_IN)), (R_LI, BB_H), (R_IN, BB_H), (R_IN, LIP_H),
                     (LIP_ID / 2 - 1, LIP_H)])
    g_bot = Polygon([(R_GI, -1), (R_GO + MOUTH_CH + 1, -1), (R_GO + MOUTH_CH, 0), (R_GO, MOUTH_CH), (R_GO, GROOVE_DEPTH),
                     ((R_GI + R_GO) / 2, GROOVE_DEPTH + GROOVE_W / 2), (R_GI, GROOVE_DEPTH)])
    g_top = Polygon([(R_GI, Z_GT), (R_GO, Z_GT), (R_GO, CAGE_H + 5), (R_GI, CAGE_H + 5)])
    return outer.difference(g_bot).difference(g_top)


def _cage_lug_profile():
    d = CAGE_LUG_D
    return [(R_IN + 0.6, LB_W - 0.6), (R_IN - d, LB_W + d), (R_IN - d, LT_W - d), (R_IN + 0.6, LT_W + 0.6)]


def window_polys():
    w = PITCH - STRUT_T
    hr = w / 2 * TAN
    L = math.hypot(hr, w / 2)
    c = hr + (STRUT_T * L - hr * STRUT_T / 2) / (w / 2)
    Hz = Z_WIN_HI - Z_WIN_LO
    lay = None
    for n in range(1, 8):
        hv = (Hz - 2 * hr - (n - 1) * c) / n
        if hv >= 0:
            lay = (hv, hv + c, n)
    hv, pz, n = lay
    z_first = Z_WIN_LO + hv / 2 + hr
    polys = []
    for row in range(-1, n + 1):
        zc = z_first + row * pz
        off = 0.5 if row % 2 == 0 else 0.0
        for i in range(-1, N_COL + 1):
            uc = (i + off) * PITCH
            hx = Polygon([(uc, zc - hv / 2 - hr), (uc + w / 2, zc - hv / 2), (uc + w / 2, zc + hv / 2), (uc, zc + hv / 2 + hr),
                          (uc - w / 2, zc + hv / 2), (uc - w / 2, zc - hv / 2)])
            gable = Polygon([(uc - 100, Z_WIN_HI - 100 * TAN), (uc, Z_WIN_HI), (uc + 100, Z_WIN_HI - 100 * TAN), (uc, -1000)])
            p = hx.intersection(gable).intersection(sbox(-1000, Z_WIN_LO, 1000, 1000))
            p = p.intersection(sbox(SEAM_STRIP_W / 2, -1000, CIRC - SEAM_STRIP_W / 2, 1000))
            if p.is_empty or p.area < MIN_WIN_AREA or p.buffer(-1.0).is_empty:
                continue
            polys.append(p)
    return polys, dict(w=w, hv=hv, hr=hr, pz=pz, rows=n)


def _window_cutter(poly, r1, r2, sub=6):
    xy = list(poly.exterior.coords)[:-1]
    pts = []
    for k in range(len(xy)):
        (u0, z0), (u1, z1) = xy[k], xy[(k + 1) % len(xy)]
        for s in range(sub):
            t = s / sub; u, z = u0 + (u1 - u0) * t, z0 + (z1 - z0) * t
            a = u / R_O
            for r in (r1, r2):
                pts.append((r * math.cos(a), r * math.sin(a), z))
    return mf.Manifold.hull_points(np.array(pts, np.float64))


def cage_base():
    cage = revolve_poly(cage_profile_poly())
    cage = cage.cut(cq.Workplane("XY").sphere(SEAT_R).translate((0, 0, Z_C_LOCAL)))
    for a in CAGE_LUG_ANGS:
        cage = cage.union(sector(_cage_lug_profile(), a - CAGE_LUG_ARC / 2, a + CAGE_LUG_ARC / 2))
    return cage


def make_cage_mesh(local=True):
    eps = 0.37      # odd rotation during the boolean (avoids pinched vertices on tessellation lines)
    base = to_man(cq_to_trimesh(cage_base())).rotate((0, 0, eps))
    r1, r2 = R_LI - 1.5, R_O + 3.0
    cut = [_window_cutter(p, r1, r2) for p in window_polys()[0]]
    m = (base - mf.Manifold.batch_boolean(cut, mf.OpType.Add)).rotate((0, 0, -eps))
    t = from_man(m)
    if not local:
        t.apply_translation((0, 0, CAGE_BOTTOM_WORLD))
    return t


# ================================================================================================ 4 clamp rings
def clamp_dims(t):
    i = CLAMP_INTERF[t]
    ri = R_GI + CLAMP_IN_CLR
    ro = R_GO - (t - i)
    return ri, ro, i


def make_clamp_ring(t=1.0, interf=None):
    ri, ro, i = clamp_dims(t)
    if interf is not None:
        ro = R_GO - (t - interf)
    co, ci = CLAMP_CH_OUT, CLAMP_CH_IN
    prof = [(ri + ci, 0), (ro - co, 0), (ro, co), (ro, CLAMP_H - co), (ro - co, CLAMP_H), (ri + ci, CLAMP_H), (ri, CLAMP_H - ci), (ri, ci)]
    return revolve_profile(prof)


# ================================================================================================ proxies
def make_homepod():
    hp = cq.Workplane("XY").sphere(HP_R).intersect(cq.Workplane("XY").box(HP_D + 2, HP_D + 2, HP_H))
    return hp.translate((0, 0, HP_CTR_W))


# ================================================================================================ fabric
def fabric_dims(t=FABRIC_T):
    """cloth rectangle. Height = groove tuck (bottom) + around the bottom edge + outside + over the top cone +
    groove tuck (top). Bottom tuck reaches 1 mm past the ring (ring flush with the cage bottom face), top tuck ends
    0.5 mm above the top-groove floor (ring pressed onto the floor) -> both rings clamp >= 5.5 mm of cloth."""
    circ = 2 * math.pi * (R_O + t / 2)
    tuck_bot = GROOVE_DEPTH - 0.5 + 1.0 - MOUTH_CH                       # inside the bottom groove
    wrap_bot = (R_O - R_GO) + 2 * t                                     # under the bottom edge (2 corners)
    outside = CAGE_H - BOT_CH
    wrap_top = (R_O - R_GO) * math.sqrt(2) + 2 * t                      # over the 45 deg top of the outer wall
    tuck_top = (cone_l(R_GO) - Z_GT) - 0.5                              # down the outer groove wall, ends 0.5 above the floor
                                                                        # (the top ring is pressed onto the groove floor)
    h = tuck_bot + wrap_bot + outside + wrap_top + tuck_top
    return dict(cloth_t=t, length=round(circ + SEAM_EXTRA, 1), height=round(h, 1), circumference=round(circ, 1),
                seam_extra=SEAM_EXTRA, tuck_bottom=round(tuck_bot, 1), wrap_bottom=round(wrap_bot, 1),
                visible_outside=round(outside, 1), wrap_top=round(wrap_top, 1), tuck_top=round(tuck_top, 1))


def summary():
    polys, lay = window_polys()
    win = sum(p.area for p in polys)
    zone = (Z_WIN_HI - Z_WIN_LO) * CIRC
    fab = (CAGE_H) * CIRC
    k_arm = None
    L = math.radians(BUMP_ANG - ARM_A0) * (R_HI + ARM_T / 2)
    h_arm = (-HOOD_CEIL_GAP) - (Z_SLIT_K - 0.5)
    E = 1800.0
    I = h_arm * ARM_T ** 3 / 12
    k_arm = 3 * E * I / L ** 3
    d_ride = VNOTCH_D + BUMP_PRELOAD
    return dict(
        version="4", frame_w=FRAME_W, fabric_t_nominal=FABRIC_T,
        ring=dict(od=round(2 * R_C, 1), od_over_lugs=round(2 * (R_C + RL_D), 1), h=RING_H, bolt_circle_d=2 * B.BC_R,
                  lugs=dict(angs=RL_ANGS, arc=RL_ARC_DEG, radial=RL_D, tip_h=RL_H), v_notch_depth=VNOTCH_D,
                  v_notch_angs=[a + BUMP_ANG for a in RL_ANGS]),
        ring_hood_lock=dict(twist=TWIST_DEG, pocket_drop=NOTCH, anti_rotation_step=round(NOTCH - ROOF_CLR, 2), roof_clr=ROOF_CLR,
                            radial_slot_clr=SLOT_CLR, hood_fit_clr=HOOD_FIT_CLR, ceiling_gap=HOOD_CEIL_GAP,
                            ceiling_gap_hanging=round(HOOD_CEIL_GAP + ROOF_CLR, 2),
                            arm=dict(n=3, length=round(L, 1), t=ARM_T, h=round(h_arm, 1), k_N_per_mm=round(k_arm, 2),
                                     ride_deflection=round(d_ride, 2), preload_deflection=BUMP_PRELOAD,
                                     ride_force_N=round(k_arm * d_ride, 2), preload_force_N=round(k_arm * BUMP_PRELOAD, 2),
                                     bending_stress_ride_MPa=round(3 * E * ARM_T * d_ride / (2 * L ** 2), 1),
                                     unlock_torque_Nm=round(3 * k_arm * d_ride * 1.86 * R_C / 1000, 2)),
                            slit_knee_z=round(Z_SLIT_K, 2)),
        cage_hood_lock=dict(twist=TWIST_DEG, pocket_drop=CAGE_POCKET, anti_rotation_step=round(CAGE_POCKET - CAGE_CLR, 2),
                            lug_arc=CAGE_LUG_ARC, lug_radial=CAGE_LUG_D, lug_h_root=round(LT_W - LB_W, 2), lug_h_tip=CAGE_LUG_TIP,
                            pocket_clr_per_side_mm=CAGE_POCKET_CLR_MM, bore_fit_clr=CAGE_FIT,
                            bearing="45 deg cone (self-centring)"),
        hood=dict(od_top=round(2 * HOOD_OR_TOP, 1), od_bottom=round(2 * R_HB, 1), visible_h=round(H_VIS, 1),
                  blend_r=round(R_BLEND, 1), wall=HOOD_WALL, floor=FLOOR_T, spigot_d=round(2 * R_SPIG, 2),
                  hood_extra=HOOD_EXTRA, band_wall=round(HOOD_OR_TOP - R_HI, 2)),
        cage=dict(od=round(2 * R_O, 1), cloth_od=round(2 * (R_O + FABRIC_T), 1), h=round(CAGE_H, 2), bore_top=round(2 * R_IN, 2),
                  lattice=dict(columns=N_COL, rows=lay["rows"], strut=STRUT_T, depth=LAT_D, roof_deg=ROOF_DEG,
                               n_windows=len(polys), open_area_window_zone=round(win / zone, 3),
                               open_area_cloth=round(win / fab, 3), window_w=round(lay["w"], 1),
                               window_h=round(lay["hv"] + 2 * lay["hr"], 1)),
                  seam_strip_w=SEAM_STRIP_W, groove=dict(r_inner=round(R_GI, 2), r_outer=round(R_GO, 2), width=GROOVE_W,
                  depth=GROOVE_DEPTH, top_groove_bottom_z=round(Z_GT, 2), wall_in=W_IN, wall_out=W_OUT),
                  window_zone=[round(Z_WIN_LO, 2), round(Z_WIN_HI, 2)]),
        clamp=dict(h=CLAMP_H, by_cloth={str(t): dict(interference=CLAMP_INTERF[t], id=round(2 * clamp_dims(t)[0], 2),
                   od=round(2 * clamp_dims(t)[1], 2), radial=round(clamp_dims(t)[1] - clamp_dims(t)[0], 2)) for t in CLAMP_INTERF}),
        fabric={str(t): fabric_dims(t) for t in CLAMP_INTERF},
        z=dict(reflector=round(Z_REF, 2), floor_top=round(Z_REF + FLOOR_T, 2), spigot_top=round(Z_SPT, 2), hood_edge=round(Z_HE, 2),
               cage_top=round(Z_CT, 2), cage_bottom=round(CAGE_BOTTOM_WORLD, 2), hp_top=round(HP_TOP_W, 2), hp_bottom=round(HP_BOT_W, 2)),
        acoustic_gap=ACOUSTIC_GAP, mount_drop=round(-CAGE_BOTTOM_WORLD + FABRIC_T, 1), total_drop=round(TOTAL_DROP, 1),
        hp_below_cage=round(CAGE_BOTTOM_WORLD - HP_BOT_W, 1))


def export_all():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "export_v4")
    tag = "v4_"
    if FRAME_W != 80.0:
        out = os.path.join(out, f"variant_frame{FRAME_W:.0f}x{FRAME_W:.0f}"); tag = f"v4_frame{FRAME_W:.0f}_"
    ref = os.path.join(out, "reference"); os.makedirs(ref, exist_ok=True)
    S = summary(); print(json.dumps(S, indent=1))
    ringp = make_ring()
    hood = make_hood_mesh()
    ring_p = ringp.rotate((0, 0, 0), (1, 0, 0), 180); ring_p = ring_p.translate((0, 0, -ring_p.val().BoundingBox().zmin))
    cq.exporters.export(ring_p, os.path.join(out, tag + "01_ceiling_ring.stl"), tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(ring_p, os.path.join(out, tag + "01_ceiling_ring.step"))
    print("ring valid", ring_p.val().isValid(), "solids", len(ring_p.solids().vals()), "vol", round(ring_p.val().Volume() / 1000, 1))
    hp = hood.copy(); hp.apply_translation((0, 0, -hp.bounds[0][2])); hp.export(os.path.join(out, tag + "02_hood_reflector.stl"))
    print("hood watertight", hp.is_watertight, "bodies", len(hp.split(only_watertight=False)), "vol", round(hp.volume / 1000, 1))
    cq.exporters.export(ringp, os.path.join(ref, "asm_ring.stl"), tolerance=0.03, angularTolerance=0.15)
    hood.export(os.path.join(ref, "asm_hood.stl"))
    make_hood_mesh(with_bumps=False).export(os.path.join(ref, "asm_hood_nobumps.stl"))
    json.dump(S, open(os.path.join(out, "dimensions_summary_v4.json"), "w"), indent=1)
    if FRAME_W != 80.0:
        return
    cage = make_cage_mesh(); cage.export(os.path.join(out, tag + "03_cage_hex.stl"))
    make_cage_mesh(local=False).export(os.path.join(ref, "asm_cage.stl"))
    cq.exporters.export(cage_base(), os.path.join(ref, "cage_base_without_lattice.step"))
    # clamp rings (print 2 each) for 0.6 / 1.0 / 1.4 mm cloth + tuning set for 1.0 mm
    for t in CLAMP_INTERF:
        c = make_clamp_ring(t)
        nm = f"{tag}04_clamp_ring_cloth{t:.1f}mm_print2x"
        cq.exporters.export(c, os.path.join(out, nm + ".stl"), tolerance=0.01, angularTolerance=0.08)
        cq.exporters.export(c, os.path.join(out, nm + ".step"))
    # test coupons: bottom slice of the cage + clamp rings with -0.1 / 0 / +0.1 interference for 1.0 mm cloth
    cm = to_man(cage).trim_by_plane((0, 0, -1), -(BB_H - 0.4))
    from_man(cm).export(os.path.join(out, tag + "05_test_coupon_cage_bottom_slice.stl"))
    for d, lab in ((-0.10, "looser"), (0.0, "nominal"), (0.10, "tighter")):
        i = CLAMP_INTERF[1.0] + d
        c = make_clamp_ring(1.0, interf=i)
        cq.exporters.export(c, os.path.join(out, f"{tag}06_test_clamp_ring_cloth1.0_{lab}_i{i:.2f}.stl"), tolerance=0.01, angularTolerance=0.08)
    cq.exporters.export(make_homepod(), os.path.join(ref, "asm_homepod.stl"), tolerance=0.03, angularTolerance=0.15)
    cq.exporters.export(make_power_proxy(), os.path.join(ref, "px_power.stl"), tolerance=0.03, angularTolerance=0.15)


if __name__ == "__main__":
    export_all()
