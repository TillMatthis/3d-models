"""
HomePod mini ceiling mount  -  v3.1  (v3 + strengthened ceiling ring / hood lock)  -  CadQuery
==================================================================================
Fits over EITHER
  (a) a surface Schuko socket (80x80 frame, ~10 mm proud) with a Brennenstuhl
      'Steckdosenadapter USB C PD 20W' (1508110020) + 90 deg USB-C adapter, OR
  (b) a flush USB-C insert / PSE module in the box (v2 case).
Parts (PETG):
  1 ceiling ring  - 3 anchors (heads hidden), square cut-out around the socket frame
  2 hood          - shallow round dome, closed floor = acoustic reflector, spigot for cage
  3 cage skeleton - thin ribs + top/bottom bands with fabric grooves + spherical seat
  4 C-clamp ring  - x2, snaps into the band grooves over the grille fabric
  5 fit test ring - seat check
World coords: z = 0 ceiling, the mount hangs into -z.
v3.1 changes: solid 8 mm ceiling ring with 3 big outward lugs (flat bearing face, 45 deg top,
root chamfer); L-slots now in a 5.5 mm thick hood top band (>= 3 mm behind every slot) with a
gravity drop-in notch (0.7 mm) as positive lock; hood wall 3.2, reflector floor 3.2.
Run: python homepod_mount_v3_1.py  -> export_v3_1/
"""
import math, os, json
import cadquery as cq

# =============================================================================
# PARAMETERS (mm)
# =============================================================================
# --- HomePod mini (Apple: 84.3 x 97.9, 345 g) ---------------------------------
HP_D, HP_H = 97.9, 84.3
HP_SPHERE_R = HP_D / 2

# --- Power situation (a): socket + adapter  (ASSUMPTIONS - measure!) ------------
FRAME_W          = float(os.environ.get("HPM_FRAME_W", 80.0))   # square frame size (use 86 for 86x86 frames; round frames <= FRAME_W fit)
FRAME_CORNER_R   = 4.0
FRAME_CLR        = 1.0    # per side, cut-out in ceiling ring
FRAME_PROTRUSION = 10.0   # socket face (central plate) proud of the ceiling
SOCKET_FACE_D    = 52.0   # proxy only
ADAPTER_D        = 39.0   # Brennenstuhl adapter front flange (39 x 39 round)
ADAPTER_BODY_D   = 36.0   # body diameter (from product photo)
ADAPTER_PROTRUSION = 9.0  # beyond socket face: body 19 + flange 4 - recess ~15 (+1 margin)
ANGLE_ADAPTER_H  = 11.0   # 90 deg USB-C adapter: height above the adapter face
STACK_CLR        = 2.5    # air below the 90 deg adapter
ANGLE_ADAPTER_L  = 20.0   # 90 deg adapter body length (port centre -> far end)
PLUG_LEN         = 28.0   # HomePod straight USB-C plug incl. strain relief (proxy)
MAX_SIDE_REACH   = 46.0   # adapter + plug must end within this radius at plug height

# --- Ceiling ring + anchors (v3.1: solid ring) -----------------------------------------
RING_H           = 8.0    # solid ring thickness (v3: 4 mm plate + 2.6 mm collar wall)
ANCHOR_CLEAR     = 4.8    # 4.0-4.5 mm wood/chipboard screws
ANCHOR_CSK_D     = 9.4
ANCHOR_ANGS      = (0.0, 120.0, 240.0)   # 0 deg = midpoint of a frame edge
ANCHOR_EDGE_MARGIN = 1.3  # csk edge to frame cut-out (bottom face; grows upwards)
RING_OD_MARGIN   = 2.5    # csk edge to ring OD
# --- Ring <-> hood twist lock (v3.1) ---------------------------------------------------
RL_ANGS          = (60.0, 180.0, 300.0)  # between the anchors
RL_ARC_DEG       = 20.0   # lug length ~21.5 mm (v3: 12 deg / 13 mm)
RL_D             = 2.6    # radial lug depth (v3: 1.4)
RL_H             = 2.0    # lug height at the tip; 45 deg top -> 4.6 mm at the root (v3: 3.0)
RL_ROOT_CH       = 0.5    # 45 deg root chamfer under the lug
SLOT_ANG_CLR     = 0.8    # deg each side
NOTCH            = 1.0    # J-slot pocket: hood drops 1.0 mm into the lock under its own weight (lift to unlock)
ROOF_CLR         = 0.25   # lug top <-> slot roof -> anti-rotation engagement = NOTCH - ROOF_CLR = 0.75 mm
SLOT_BACK        = 3.0    # hood wall behind the slot bottom
LEDGE_CH         = 0.7    # chamfer on the hood ledge inner edge (clears lug root chamfer)
LIP_TOP          = 0.6    # min. material above the slot roof at the hood inner edge
LEDGE_H          = 1.5    # thick band continues this far below the notch floor, then 45 deg

# --- Hood ----------------------------------------------------------------------------
HOOD_WALL        = 3.2    # v3: 2.4
HOOD_FIT_CLR     = 0.4    # radial, hood band <-> ring OD
HOOD_CEIL_GAP    = 1.2    # v3 0.5; hood must be able to lift NOTCH (1.0) for twisting/unlocking
FLOOR_T          = 3.2    # reflector floor (v3: 2.4)
CABLE_HOLE_D     = 15.0   # HomePod USB-C plug must pass (thread before plugging in)
CABLE_HOLE_R     = 30.0   # offset so it is not under the adapter stack
CABLE_HOLE_ANG   = 180.0
SPIGOT_WALL      = 3.2
SPIGOT_BELOW_TOP = 11.0   # reflector this far below the cage top edge
R_BLEND_MIN      = 6.0    # hood gets taller (HOOD_EXTRA) only if the blend would be tighter

# --- Cage skeleton + fabric -------------------------------------------------------
HP_RADIAL_CLR    = 2.0
FIT_CLR          = 0.4
RIB_DEPTH        = 2.4    # radial
RIB_N            = 24
RIB_W            = 2.2
SEAM_RIB_W       = 10.0   # seam rib (fabric ends dive into its slot)
SEAM_SLOT_W      = 1.6    # ~2 x fabric compressed
FABRIC_T         = 1.0    # grille cloth thickness (ANCLLO listing says 3-layer: MEASURE)
FABRIC_COMP      = 0.7    # compressed fraction in the clamp
BAND_PROUD       = 1.0    # band surface stands this much proud of the fabric
CRING_RAD        = 1.2    # C-ring radial thickness
CRING_AX         = 2.0    # C-ring axial height
CRING_PRELOAD    = 1.0    # ring ID smaller than seat diameter by this (snap tension)
CRING_GAP        = 4.0    # opening of the C
CONE_W           = None   # derived (cage top cone)
ACOUSTIC_GAP     = 15.0
LIP_ID           = 86.0
SEAT_CLR         = 0.3
LIP_H            = 10.0
BOT_BAND_H       = 4.0    # proud band below bottom groove
TOP_BAND_H       = 7.0    # proud band above top groove (incl. cone)
SHADOW_GAP       = 0.6    # vertical gap hood edge <-> cage top

# --- Bayonets ------------------------------------------------------------------------
LUG_ARC_DEG, LUG_DEPTH, LUG_H, SLOT_CLR = 12.0, 1.4, 3.0, 0.35
TWIST_DEG        = 22.0
DETENT_CAGE      = 0.4    # weaker -> cage releases before the hood
DETENT_HOOD      = 0.8

# --- Fabric template ---------------------------------------------------------------
TUCK_TAIL        = 4.0    # extra fabric beyond the clamp, hidden in the groove
SEAM_TAIL        = 6.0    # extra per end inside the seam slot (behind rib)

# =============================================================================
# DERIVED
# =============================================================================
CAGE_ID   = HP_D + 2 * HP_RADIAL_CLR
R_IN      = CAGE_ID / 2
R_RIB     = R_IN + RIB_DEPTH
R_FAB     = R_RIB + FABRIC_T
R_BAND    = R_FAB + BAND_PROUD
R_GB      = R_FAB - CRING_RAD - FABRIC_T * FABRIC_COMP      # groove bottom
GROOVE_W  = CRING_AX + 2 * FABRIC_T * FABRIC_COMP + 0.4
R_SPIG    = R_IN - FIT_CLR                                  # spigot outer
CONE_W    = R_BAND - R_IN                                   # 45 deg cone width
# ceiling ring
HALF_CUT  = FRAME_W / 2 + FRAME_CLR
_r_need = max((HALF_CUT + ANCHOR_CSK_D / 2 + ANCHOR_EDGE_MARGIN) / math.cos(math.radians(30)),
              HALF_CUT + ANCHOR_CSK_D / 2 + ANCHOR_EDGE_MARGIN)
BC_R      = math.ceil(_r_need * 2) / 2
CUT_CORNER_R = (HALF_CUT - FRAME_CORNER_R) * math.sqrt(2) + FRAME_CORNER_R
R_C       = max(BC_R + ANCHOR_CSK_D / 2, CUT_CORNER_R + 1.5) + RING_OD_MARGIN   # ring OD radius (corner wall >= 4 mm)
COLLAR_OR = R_C                                   # (name kept for scripts)
R_HI      = R_C + HOOD_FIT_CLR                    # hood band inner
R_SB      = R_C + RL_D + SLOT_CLR                 # slot bottom in the hood band
HOOD_OR_TOP = R_SB + SLOT_BACK
HOOD_IR_TOP = R_HI
Z_LUG     = -HOOD_CEIL_GAP - LIP_TOP - (RL_H + RL_D - HOOD_FIT_CLR + ROOF_CLR)  # lug bearing face (locked, seated in the pocket)
Z_TRAVEL  = Z_LUG - NOTCH                         # travel-leg ledge in the hood (hood lifted by NOTCH while twisting)
assert Z_LUG - RL_ROOT_CH >= -RING_H
DZ_V      = -Z_TRAVEL - HOOD_CEIL_GAP             # outer vertical down to the lowest slot floor -> full SLOT_BACK
DR        = HOOD_OR_TOP - R_BAND
_K45      = math.sin(math.radians(45)) - (1 - math.cos(math.radians(45)))
# vertical stack
_Z_STACK0 = FRAME_PROTRUSION + ADAPTER_PROTRUSION + ANGLE_ADAPTER_H + STACK_CLR
_H_VIS0   = -HOOD_CEIL_GAP + (_Z_STACK0 + FLOOR_T) - SPIGOT_BELOW_TOP - SHADOW_GAP
HOOD_EXTRA = max(0.0, round(R_BLEND_MIN * _K45 + DZ_V + DR - _H_VIS0, 2))
Z_STACK   = _Z_STACK0 + HOOD_EXTRA
Z_REF     = -(Z_STACK + FLOOR_T)                     # reflector face (floor underside)
Z_CT      = Z_REF + SPIGOT_BELOW_TOP                 # cage top outer edge
Z_HE      = Z_CT + SHADOW_GAP                        # hood bottom edge
H_VIS     = -HOOD_CEIL_GAP - Z_HE
R_BLEND   = (H_VIS - DZ_V - DR) / _K45
assert R_BLEND > HOOD_WALL + 2, f"R_BLEND={R_BLEND:.1f}"
SEAT_R    = HP_SPHERE_R + SEAT_CLR
Z_C_LOCAL = math.sqrt(SEAT_R**2 - (LIP_ID / 2) ** 2)
HP_BOTTOM_LOCAL = Z_C_LOCAL + HP_H / 2
CAGE_H    = HP_BOTTOM_LOCAL + ACOUSTIC_GAP + SPIGOT_BELOW_TOP
CAGE_BOTTOM_WORLD = Z_CT - CAGE_H
HP_PROTRUSION = HP_H / 2 - Z_C_LOCAL
TOTAL_DROP = -CAGE_BOTTOM_WORLD + HP_PROTRUSION
# cage local z of grooves / fabric zone
BOT_G_LO, BOT_G_HI = BOT_BAND_H, BOT_BAND_H + GROOVE_W
TOP_G_HI = CAGE_H - TOP_BAND_H
TOP_G_LO = TOP_G_HI - GROOVE_W
FAB_LO, FAB_HI = BOT_G_HI, TOP_G_LO                  # visible fabric zone
assert CAGE_ID - 2 * LUG_DEPTH > HP_D + 0.6
assert R_GB - R_IN >= 1.4, "groove neck too thin"


def ring(od, id_, h, z0=0):
    return cq.Workplane("XY").workplane(offset=z0).circle(od / 2).circle(id_ / 2).extrude(h)


def _arc_shell(r_out, r_in, a_start, a_end, z0, z1, n=24):
    a = [math.radians(a_start + (a_end - a_start) * t / n) for t in range(n + 1)]
    pts = [(r_out * math.cos(x), r_out * math.sin(x)) for x in a] + \
          [(r_in * math.cos(x), r_in * math.sin(x)) for x in reversed(a)]
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)


def revolve_profile(pts):
    """pts: list of (r, z) closed polygon in the RZ half-plane -> solid of revolution."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def l_slots(solid, r_out, z_bottom, lug_top, angles, detent):
    """cut bayonet L-slots into the outer surface of a cylinder (lugs enter from below)."""
    depth = LUG_DEPTH + SLOT_CLR
    leg_top, leg_bot = lug_top + SLOT_CLR, lug_top - LUG_H - SLOT_CLR
    for a0 in angles:
        va = LUG_ARC_DEG + 3
        solid = solid.cut(_arc_shell(r_out + 1, r_out - depth, a0 - va / 2, a0 + va / 2, z_bottom - 1, leg_top))
        solid = solid.cut(_arc_shell(r_out + 1, r_out - depth, a0 - va / 2, a0 + va / 2 + TWIST_DEG, leg_bot, leg_top))
        if detent > 0:
            ad = a0 + va / 2 + 2.5
            solid = solid.union(_arc_shell(r_out - 0.01, r_out - depth - 0.2, ad - 1.2, ad + 1.2,
                                           leg_bot - 0.1, leg_bot + detent))
    return solid


def lugs_inward(r_wall_in, lug_top, angles):
    """inward lugs with 45 deg chamfer underneath (support-free when printed lug-up)."""
    out = None
    r_in = r_wall_in - LUG_DEPTH
    for a0 in angles:
        lug = _arc_shell(r_wall_in + 0.6, r_in, a0 - LUG_ARC_DEG / 2, a0 + LUG_ARC_DEG / 2, lug_top - LUG_H, lug_top)
        ramp = _arc_shell(r_wall_in + 0.6, r_wall_in - 0.01, a0 - LUG_ARC_DEG / 2, a0 + LUG_ARC_DEG / 2,
                          lug_top - LUG_H - LUG_DEPTH - 0.6, lug_top - LUG_H)
        cone = cq.Solid.makeCone(r_in, r_wall_in + 0.6, r_wall_in + 0.6 - r_in,
                                 pnt=cq.Vector(0, 0, lug_top - LUG_H - (r_wall_in + 0.6 - r_in)), dir=cq.Vector(0, 0, 1))
        keep = cq.Workplane("XY").add(cone).union(
            cq.Workplane("XY").workplane(offset=lug_top - LUG_H).circle(r_wall_in + 5).extrude(LUG_H))
        piece = lug.union(ramp).intersect(keep)
        out = piece if out is None else out.union(piece)
    return out


# =============================================================================
# 1  CEILING RING
# =============================================================================
def wedge(a0, a1, z0, z1, r=300.0, n=None):
    """pie-slice prism a0..a1 (deg), z0..z1."""
    n = n or max(2, int(abs(a1 - a0) / 3) + 1)
    pts = [(0, 0)] + [(r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
                      for k in range(n + 1)]
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)


def sector(pts, a0, a1):
    """partial revolve of an (r, z) profile from angle a0 to a1 (deg) - no seams, no wedge booleans."""
    w = cq.Workplane("XZ").polyline(pts).close().revolve(a1 - a0, (0, 0, 0), (0, 1, 0))
    return w.rotate((0, 0, 0), (0, 0, 1), a0)


def _ring_lug_profile():
    """(r, z) cross-section of one ring lug: flat underside at Z_LUG (print face-up), 45 deg top = load face, 45 deg root chamfer."""
    z = Z_LUG
    return [(R_C - 1.0, z - RL_ROOT_CH), (R_C, z - RL_ROOT_CH), (R_C + RL_ROOT_CH, z), (R_C + RL_D, z),
            (R_C + RL_D, z + RL_H), (R_C, z + RL_H + RL_D), (R_C - 1.0, z + RL_H + RL_D)]


def make_ring():
    """solid ring (RING_H) around the socket frame, 3 countersunk anchors, 3 outward lugs."""
    prof = [(30.0, 0.0), (R_C, 0.0), (R_C, -RING_H + 0.6), (R_C - 0.6, -RING_H), (30.0, -RING_H)]
    r = revolve_profile(prof)
    cut = (cq.Workplane("XY").workplane(offset=-RING_H - 1).rect(2 * HALF_CUT, 2 * HALF_CUT)
           .extrude(RING_H + 2).edges("|Z").fillet(FRAME_CORNER_R))
    r = r.cut(cut)
    for a in RL_ANGS:
        r = r.union(sector(_ring_lug_profile(), a - RL_ARC_DEG / 2, a + RL_ARC_DEG / 2))
    for a in ANCHOR_ANGS:
        x, y = BC_R * math.cos(math.radians(a)), BC_R * math.sin(math.radians(a))
        r = r.cut(cq.Workplane("XY").workplane(offset=-RING_H - 1).center(x, y).circle(ANCHOR_CLEAR / 2).extrude(RING_H + 2))
        r = r.cut(cq.Workplane("XY").workplane(offset=-RING_H - 0.01).center(x, y).circle(ANCHOR_CSK_D / 2 + 0.01)
                  .workplane(offset=(ANCHOR_CSK_D - ANCHOR_CLEAR) / 2 + 0.01).circle(ANCHOR_CLEAR / 2).loft())
    return r


# =============================================================================
# 2  HOOD
# =============================================================================
def _hood_outer_pts():
    s45 = math.sin(math.radians(45)); c45 = math.cos(math.radians(45))
    z_top = -HOOD_CEIL_GAP
    pts = [(0, Z_REF), (R_SPIG, Z_REF), (R_SPIG, Z_HE - (R_BAND - R_SPIG)), (R_BAND, Z_HE)]
    # 45 deg straight from the bottom edge, then arc to vertical, then vertical
    dz_c = DR - (1 - c45) * R_BLEND
    p_c = (R_BAND + dz_c, Z_HE + dz_c)
    pts.append(p_c)
    cx, cz = HOOD_OR_TOP - R_BLEND, Z_HE + dz_c + s45 * R_BLEND  # arc centre
    for k in range(1, 13):
        ang = math.radians(-45 + 45 * k / 12)       # from -45 deg to 0 deg
        pts.append((cx + R_BLEND * math.cos(ang), cz + R_BLEND * math.sin(ang)))
    pts += [(HOOD_OR_TOP, z_top), (0, z_top)]
    return pts


def _hood_inner_pts():
    s45 = math.sin(math.radians(45)); c45 = math.cos(math.radians(45))
    dz_c = DR - (1 - c45) * R_BLEND
    cx, cz = HOOD_OR_TOP - R_BLEND, Z_HE + dz_c + s45 * R_BLEND
    zf = Z_REF + FLOOR_T
    r_si = R_SPIG - SPIGOT_WALL
    c_in = (R_BAND - Z_HE) - HOOD_WALL * math.sqrt(2)
    pts = [(0, zf), (r_si, zf), (r_si, r_si - c_in)]
    ri = R_BLEND - HOOD_WALL
    for k in range(0, 13):
        ang = math.radians(-45 + 45 * k / 12)
        pts.append((cx + ri * math.cos(ang), cz + ri * math.sin(ang)))
    pts += [(HOOD_OR_TOP - HOOD_WALL, 1.0), (0, 1.0)]
    return pts


def _slot_profile(z0):
    """(r, z) cutter for the ring lug resting with its bearing face at z0 (clearances included)."""
    c = ROOF_CLR
    top_tip = z0 + RL_H + c
    r_in = R_HI - 1.0
    return [(r_in, z0 - LEDGE_CH - 1.0), (R_HI + LEDGE_CH, z0), (R_SB, z0), (R_SB, top_tip),
            (R_C + RL_D, top_tip), (r_in, top_tip + (R_C + RL_D - r_in))]


def hood_slot_cutter():
    """per lug (J-slot): travel leg (roof NOTCH lower) over the full twist range, locking pocket with the roof raised
    by NOTCH, entry opening up through the rim. The hood HANGS on its 45 deg slot roof (conical contact with the lug
    top, self-centring on the closed hoop band); in the pocket it drops 1.0 mm under its own weight = positive lock;
    lift ~1 mm to unlock. The flat ledge under the lug only stops the push-up. Cut one by one; no coincident faces (OCC booleans are fragile there)."""
    z_top = -HOOD_CEIL_GAP
    e = 0.05
    travel = _slot_profile(Z_TRAVEL)
    pk = _slot_profile(Z_LUG)
    pocket = pk[:2] + [(R_SB + e, Z_LUG), (R_SB + e, pk[3][1])] + pk[4:]
    entry = [(R_HI - 1.0, Z_TRAVEL + RL_H / 2), (R_SB + e, Z_TRAVEL + RL_H / 2), (R_SB + e, z_top + 2), (R_HI - 1.0, z_top + 2)]
    h = RL_ARC_DEG / 2 + SLOT_ANG_CLR
    out = []
    for A in RL_ANGS:
        out.append(sector(travel, A - h + 0.3, A + TWIST_DEG + h - 0.3))
        out.append(sector(pocket, A - h, A + h))
        out.append(sector(entry, A + TWIST_DEG - h, A + TWIST_DEG + h))
    return out


def _hood_inner_profile_with_band():
    """2D cavity profile = offset-inner profile minus the thick top band (R_HI .. R_SB+0.5, 45 deg underside).
    Done in 2D (shapely) so the hood is a single robust revolve."""
    from shapely.geometry import Polygon
    zb = Z_TRAVEL - LEDGE_H
    w = R_SB + 0.5 - R_HI
    band = Polygon([(R_HI, -HOOD_CEIL_GAP - 0.001), (R_SB + 0.5, -HOOD_CEIL_GAP - 0.001), (R_SB + 0.5, zb - w), (R_HI, zb)])
    cav = Polygon(_hood_inner_pts()).difference(band)
    cav = cav.simplify(0.001)
    assert cav.geom_type == "Polygon", cav.geom_type
    return list(cav.exterior.coords)[:-1]


def make_hood():
    outer = revolve_profile(_hood_outer_pts())
    hood = outer.cut(revolve_profile(_hood_inner_profile_with_band()))
    for piece in hood_slot_cutter():          # sequential cuts (a compound/union of the pieces is not robust)
        hood = hood.cut(piece)
    # cable hole
    hx, hy = CABLE_HOLE_R * math.cos(math.radians(CABLE_HOLE_ANG)), CABLE_HOLE_R * math.sin(math.radians(CABLE_HOLE_ANG))
    hood = hood.cut(cq.Workplane("XY").workplane(offset=Z_REF - 1).center(hx, hy).circle(CABLE_HOLE_D / 2).extrude(FLOOR_T + 2))
    # L-slots on spigot for the cage (unchanged from v3)
    lug_top_cage = Z_CT - CONE_W - 0.4
    hood = l_slots(hood, R_SPIG, Z_REF, lug_top_cage, (0.0, 120.0, 240.0), DETENT_CAGE)
    return hood


# =============================================================================
# 3  CAGE SKELETON (local z = 0 at bottom)
# =============================================================================
def make_cage(local=True, test_ring=False):
    H = CAGE_H if not test_ring else LIP_H + 4
    prof = [(R_IN, 0), (R_BAND, 0), (R_BAND, H)] if test_ring else \
           [(R_IN, 0), (R_BAND, 0), (R_BAND, H), (R_IN, H - CONE_W)]
    cage = revolve_profile(prof)
    cage = cage.union(ring(2 * R_BAND - 0.1, LIP_ID - 2, LIP_H))
    cage = cage.cut(cq.Workplane("XY").sphere(SEAT_R).translate((0, 0, Z_C_LOCAL)))
    try:
        cage = cage.faces("<Z").edges(cq.selectors.RadiusNthSelector(-1)).fillet(1.2)
    except Exception:
        pass
    if test_ring:
        return cage
    # fabric zone: reduce outer radius to rib radius between the grooves
    cage = cage.cut(ring(2 * R_BAND + 2, 2 * R_RIB, FAB_HI - FAB_LO, z0=FAB_LO))
    # grooves (rectangular; the 2-3 mm roof is a short ledge, fine in PETG)
    for z0 in (BOT_G_LO, TOP_G_LO):
        cage = cage.cut(ring(2 * R_BAND + 2, 2 * R_GB, GROOVE_W, z0=z0))
    # windows between ribs, pointed (45 deg) tops -> no bridges
    z_lo, z_hi = LIP_H + 2.0, TOP_G_LO - 1.0
    pitch = 360.0 / RIB_N
    cutters = []
    for i in range(RIB_N):
        a = (i + 0.5) * pitch
        w_out = 2 * math.pi * R_RIB / RIB_N - RIB_W
        if i == 0 or i == RIB_N - 1:     # neighbours of the seam rib at 0 deg
            w_out -= (SEAM_RIB_W - RIB_W) / 2
            shift = ((SEAM_RIB_W - RIB_W) / 4) * (1 if i == 0 else -1)
        else:
            shift = 0
        tip = w_out / 2
        pts = [(-w_out / 2, z_lo), (w_out / 2, z_lo), (w_out / 2, z_hi - tip), (0, z_hi), (-w_out / 2, z_hi - tip)]
        prism = (cq.Workplane("YZ").workplane(offset=R_IN - 1).polyline(pts).close().extrude(RIB_DEPTH + 3)).val()
        prism = prism.translate(cq.Vector(0, shift, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a)
        cutters.append(prism)
    cage = cage.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(cutters)))
    # seam slot through the seam rib (fabric ends dive in here)
    cage = cage.cut(cq.Workplane("XY").box(RIB_DEPTH + 4, SEAM_SLOT_W, FAB_HI - FAB_LO)
                    .translate((R_IN + RIB_DEPTH / 2, 0, (FAB_LO + FAB_HI) / 2)))
    # bayonet lugs inside the top band, just below the 45 deg cone
    cage = cage.union(lugs_inward(R_IN, H - CONE_W - 0.4, (0.0, 120.0, 240.0)))
    if not local:
        cage = cage.translate((0, 0, CAGE_BOTTOM_WORLD))
    return cage


# =============================================================================
# 4  C-CLAMP RING (snaps into groove over the fabric)
# =============================================================================
def make_cring():
    ri = R_GB + FABRIC_T * FABRIC_COMP - CRING_PRELOAD / 2
    c = ring(2 * (ri + CRING_RAD), 2 * ri, CRING_AX)
    gap_ang = math.degrees(CRING_GAP / ri)
    c = c.cut(_arc_shell(ri + CRING_RAD + 1, ri - 1, -gap_ang / 2, gap_ang / 2, -1, CRING_AX + 1))
    return c


# =============================================================================
# proxies
# =============================================================================
def make_homepod():
    hp = cq.Workplane("XY").sphere(HP_SPHERE_R).intersect(cq.Workplane("XY").box(HP_D + 2, HP_D + 2, HP_H))
    return hp.translate((0, 0, CAGE_BOTTOM_WORLD + Z_C_LOCAL))


def make_power_proxy():
    """socket frame + socket face + Brennenstuhl adapter + 90 deg USB-C + HomePod plug."""
    frame = (cq.Workplane("XY").workplane(offset=-(FRAME_PROTRUSION - 2)).rect(FRAME_W, FRAME_W)
             .extrude(FRAME_PROTRUSION - 2).edges("|Z").fillet(FRAME_CORNER_R))
    face = cq.Workplane("XY").workplane(offset=-FRAME_PROTRUSION).circle(SOCKET_FACE_D / 2).extrude(2.01)
    z_sf = -FRAME_PROTRUSION
    body = cq.Workplane("XY").workplane(offset=z_sf - (ADAPTER_PROTRUSION - 4)).circle(ADAPTER_BODY_D / 2).extrude(ADAPTER_PROTRUSION - 4 + 0.01)
    flange = cq.Workplane("XY").workplane(offset=z_sf - ADAPTER_PROTRUSION).circle(ADAPTER_D / 2).extrude(4.01)
    z_af = z_sf - ADAPTER_PROTRUSION
    angle = cq.Workplane("XY").box(ANGLE_ADAPTER_L, 10, ANGLE_ADAPTER_H).translate((ANGLE_ADAPTER_L / 2 - 5, 0, z_af - ANGLE_ADAPTER_H / 2 - 0.01))
    x0 = ANGLE_ADAPTER_L - 5
    plug = cq.Workplane("XY").box(PLUG_LEN, 12.4, 7.5).translate((x0 + PLUG_LEN / 2, 0, z_af - ANGLE_ADAPTER_H / 2))
    return frame.union(face).union(body).union(flange).union(angle).union(plug)


def fabric_template_dims():
    circ = 2 * math.pi * (R_RIB + FABRIC_T / 2)
    seam_extra = 2 * (RIB_DEPTH + SEAM_TAIL)
    tuck = (R_RIB - R_GB) + CRING_AX + TUCK_TAIL         # down into groove, under ring, tail
    return dict(length=round(circ + seam_extra, 1), height=round((FAB_HI - FAB_LO) + 2 * tuck, 1),
                visible_height=round(FAB_HI - FAB_LO, 1), circumference=round(circ, 1),
                seam_allowance_each=round(RIB_DEPTH + SEAM_TAIL, 1), tuck_allowance_each=round(tuck, 1))


def summary():
    win_w = 2 * math.pi * R_RIB / RIB_N - RIB_W
    open_area = (RIB_N * win_w - (SEAM_RIB_W - RIB_W)) / (2 * math.pi * R_RIB)
    return dict(version="3.1", frame_w=FRAME_W, ring_h=RING_H, hood_wall=HOOD_WALL, floor_t=FLOOR_T, hood_band_wall=round(HOOD_OR_TOP - R_HI, 2), wall_behind_slot=SLOT_BACK, lug=dict(n=len(RL_ANGS), arc_deg=RL_ARC_DEG, radial=RL_D, tip_h=RL_H, root_h=RL_H + RL_D, engagement=round(RL_D - HOOD_FIT_CLR, 2), bearing_radial=round(RL_D - HOOD_FIT_CLR - LEDGE_CH, 2), notch=NOTCH, anti_rotation_engagement=round(NOTCH - ROOF_CLR, 2), z_bearing=round(Z_LUG, 2)), hood_extra=HOOD_EXTRA, bolt_circle_d=2 * BC_R, anchor_angles=list(ANCHOR_ANGS),
                ring_od=round(2 * R_C, 1), ring_od_over_lugs=round(2 * (R_C + RL_D), 1), hood_od_top=round(2 * HOOD_OR_TOP, 1), hood_od_bottom=round(2 * R_BAND, 1),
                hood_visible_height=round(H_VIS, 1), hood_blend_r=round(R_BLEND, 1),
                stack_height_needed=round(Z_STACK - STACK_CLR, 1), side_reach=ANGLE_ADAPTER_L - 5 + PLUG_LEN, hood_inner_r_at_plug_height=round(R_SPIG - SPIGOT_WALL, 2), floor_top_z=round(Z_REF + FLOOR_T, 1),
                reflector_z=round(Z_REF, 1), cage_top_z=round(Z_CT, 1), cage_h=round(CAGE_H, 1),
                cage_rib_od=round(2 * R_RIB, 1), fabric_od=round(2 * R_FAB, 1), band_od=round(2 * R_BAND, 1),
                fabric_zone_local=[round(FAB_LO, 1), round(FAB_HI, 1)], skeleton_open_area=round(open_area, 3),
                acoustic_gap=ACOUSTIC_GAP, hp_protrusion_below_cage=round(HP_PROTRUSION, 2),
                mount_drop_without_homepod=round(-CAGE_BOTTOM_WORLD, 1), total_drop_from_ceiling=round(TOTAL_DROP, 1),
                hp_center_above_cage_bottom=round(Z_C_LOCAL, 2), fabric_template=fabric_template_dims(),
                groove=dict(bottom_d=round(2 * R_GB, 2), width=round(GROOVE_W, 2)))


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "export_v3_1")
    if FRAME_W != 80.0:   # frame variant: only ring + hood differ
        out = os.path.join(out, f"variant_frame{FRAME_W:.0f}x{FRAME_W:.0f}")
    ref = os.path.join(out, "reference"); os.makedirs(ref, exist_ok=True)
    print(json.dumps(summary(), indent=1))
    ringp, hood, cage, cring = make_ring(), make_hood(), make_cage(), make_cring()
    test = make_cage(test_ring=True)
    ring_p = ringp.rotate((0, 0, 0), (1, 0, 0), 180); ring_p = ring_p.translate((0, 0, -ring_p.val().BoundingBox().zmin))
    hood_p = hood.translate((0, 0, -hood.val().BoundingBox().zmin))           # reflector floor on the bed
    parts = {"v3_1_01_ceiling_ring": ring_p, "v3_1_02_hood_reflector": hood_p, "v3_1_03_cage_skeleton": cage,
             "v3_1_04_fabric_c_ring_print2x": cring, "v3_1_05_fit_test_ring": test}
    if FRAME_W != 80.0:
        parts = {k.replace("v3_1_", f"v3_1_frame{FRAME_W:.0f}_"): v for k, v in parts.items() if "ceiling_ring" in k or "hood" in k}
    for name, wp in parts.items():
        cq.exporters.export(wp, os.path.join(out, name + ".stl"), tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(wp, os.path.join(out, name + ".step"))
        bb = wp.val().BoundingBox()
        print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}, vol {wp.val().Volume()/1000:.1f} cm3, valid {wp.val().isValid()}, solids {len(wp.solids().vals())}")
    if FRAME_W != 80.0:
        json.dump(summary(), open(os.path.join(out, "dimensions_summary.json"), "w"), indent=1)
        raise SystemExit
    asm = {"asm_ring": ringp, "asm_hood": hood, "asm_cage": make_cage(local=False), "asm_homepod": make_homepod(),
           "px_power": make_power_proxy()}
    for name, wp in asm.items():
        cq.exporters.export(wp, os.path.join(ref, name + ".stl"), tolerance=0.03, angularTolerance=0.15)
    a = cq.Assembly()
    for name, wp in asm.items():
        a.add(wp, name=name)
    a.export(os.path.join(out, "v3_1_00_assembly_with_proxies.step"))
    json.dump(summary(), open(os.path.join(out, "dimensions_summary_v3_1.json"), "w"), indent=1)
