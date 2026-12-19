"""Labels for the v4 renders (PIL). Pixel mapping from the ortho cameras in render_blender_v4.py."""
import json, os, math
from PIL import Image, ImageDraw
import annotate_v3_1 as A
import homepod_mount_v4 as V
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "renders_v4")
S = json.load(open(os.path.join(H, "export_v4", "dimensions_summary_v4.json")))
label, vdim, F, FS, FB, INK, ACC = A.label, A.vdim, A.F, A.FS, A.FB, A.INK, A.ACC
BLU = (25, 90, 175); RED = (190, 30, 45)
zb = V.CAGE_BOTTOM_WORLD
C = S["cage"]; RH = S["ring_hood_lock"]; CH = S["cage_hood_lock"]


def header(im, title, sub, h=140):
    out = Image.new("RGB", (im.size[0], im.size[1] + h), (246, 246, 246)); out.paste(im, (0, h))
    d = ImageDraw.Draw(out); d.text((40, 22), title, font=FB, fill=INK); d.text((40, 78), sub, font=FS, fill=INK)
    return out


def sec():
    im = Image.open(os.path.join(R, "v4_03_section_view.png")).convert("RGB"); d = ImageDraw.Draw(im)
    P = lambda x, z: (900 + 6 * x, 675 - 6 * (z + 60))
    label(d, P(-V.R_C - 1.0, -4), "Ceiling ring: lugs + 3 V-notches\nfor the hood spring arms", "L", ty=130)
    label(d, P(-V.R_HI - 1.0, -12), f"Hood: J-pockets {RH['pocket_drop']} mm deep,\n3 printed spring arms (zero play)", "L", ty=300, col=ACC)
    label(d, P(-V.R_IN + 0.9, zb + V.LT_W - 2.4), f"Cage lugs 45/45 deg in\n{CH['pocket_drop']} mm hood pockets", "L", ty=470, col=ACC)
    label(d, P(-(V.R_LI + V.R_O) / 2, zb + 45), f"Hex lattice {C['lattice']['columns']} columns,\nstruts 3.5 mm, 4 mm deep", "L", ty=700)
    label(d, P(-49.5, zb + 3), "Seat lip d86", "L", ty=1080)
    label(d, P((V.R_GI + V.R_GO) / 2 - 0.5, zb + V.Z_GT + 3), "Top clamp ring (closed)\nin the face groove", "R", ty=420, col=BLU)
    label(d, P(V.R_O + 0.5, zb + 45), f"Grille cloth, OD {C['cloth_od']}\n(glued butt seam on a\n12 mm closed strip)", "R", ty=760)
    label(d, P((V.R_GI + V.R_GO) / 2 - 0.5, zb + 3), "Bottom clamp ring (closed),\nflush with the cage bottom", "R", ty=1010, col=BLU)
    gx = 900 + 60
    vdim(d, gx, P(0, V.Z_REF)[1], P(0, V.HP_TOP_W)[1], "", ACC)
    label(d, (gx, (P(0, V.Z_REF)[1] + P(0, V.HP_TOP_W)[1]) / 2), f"Acoustic gap {S['acoustic_gap']:.0f} mm", "R", ty=620, col=ACC)
    out = header(im, "SECTION  |  HomePod mini ceiling mount v4",
                 f"Drop: cage bottom {S['mount_drop']} mm, HomePod bottom {S['total_drop']} mm below the ceiling  |  cage d{C['od']} x {C['h']:.1f}  |  "
                 f"hood d{S['hood']['od_top']} / d{S['hood']['od_bottom']}  |  all printed parts new")
    out.save(os.path.join(R, "v4_03_section_view_annotated.png"))


def details():
    ims = []
    for nm, zc, ortho in (("top", C["h"] - 8.0, 24), ("bottom", 6.0, 19)):
        im = Image.open(os.path.join(R, f"v4_07_fabric_clamp_{nm}.png")).convert("RGB"); d = ImageDraw.Draw(im)
        k = 1350 / ortho
        P = lambda r, z: (675 + (r - 55.0) * k, 675 - (z - zc) * k)
        ri, ro = V.R_GI + V.CLAMP_IN_CLR, V.R_GO - V.FABRIC_T
        if nm == "top":
            label(d, P((ri + ro) / 2, V.Z_GT + 3), f"Closed clamp ring\n{V.CLAMP_H:.0f} x {V.clamp_dims(1.0)[1] - V.clamp_dims(1.0)[0]:.2f} mm, pressed onto\nthe groove floor", "R", ty=1180, col=BLU, box=True)
            label(d, P(V.R_GO - 0.5, V.Z_GT + 5.0), "Cloth squeezed between\nring and OUTER wall", "R", ty=880, box=True)
            label(d, P(V.R_GI - 0.3, V.Z_GT + 4), "Ring bears on the\nINNER wall (2.0 mm)", "L", ty=1180, box=True)
            label(d, P(V.R_O - 0.4, V.CAGE_H - 0.5), "Cloth wraps over the\n45 deg top edge", "R", ty=300, box=True)
            label(d, P(V.R_IN - 1.0, V.LT_W - 2.5), "Cage lug in the\nhood pocket", "L", ty=560, col=ACC, box=True)
            label(d, P(V.R_SPIG + 2.0, V.CAGE_H + V.G_V - 1.6), f"Hood bevel, {V.G_V} mm gap\n(room to lift 1.75 mm\nover 1.4 mm cloth)", "L", ty=130, box=True)
        else:
            label(d, P((ri + ro) / 2, 3.0), f"Closed clamp ring,\nflush with the bottom", "L", ty=1150, col=BLU, box=True)
            label(d, P(V.R_GO - 0.5, 4.0), "Cloth between ring\nand outer wall", "R", ty=560, box=True)
            label(d, P((V.R_GI + V.R_GO) / 2, V.GROOVE_DEPTH + 1.0), "45 deg gable roof\n(prints without support)", "L", ty=330, col=ACC, box=True)
            label(d, P(V.R_O + 0.5, 0.0), "Cloth wraps around\nthe bottom edge", "R", ty=1180, box=True)
        ims.append(im)
    W = ims[0].size[0] * 2 + 30; out = Image.new("RGB", (W, ims[0].size[1]), (246, 246, 246))
    out.paste(ims[0], (0, 0)); out.paste(ims[1], (ims[0].size[0] + 30, 0))
    out = header(out, "DETAIL: fabric clamp - top groove (left) / bottom groove (right)",
                 f"Cloth wraps over the edge into the groove; a closed ring is pressed in (interference {V.CLAMP_INTERF[1.0]} mm for 1.0 mm cloth, "
                 f"0.20 / 0.50 for 0.6 / 1.4 mm) and secured with 3-4 drops of CA at the inner wall.")
    out.save(os.path.join(R, "v4_07_fabric_clamp_detail_annotated.png"))


def lockA():
    im = Image.open(os.path.join(R, "v4_04_lock_ring_hood_plan_cutaway.png")).convert("RGB"); d = ImageDraw.Draw(im)
    P = lambda ang, r: (1000 + (r * math.cos(math.radians(ang)) + 3.5) * 20, 400 - (r * math.sin(math.radians(ang)) - 53.0) * 20)
    A0 = V.RL_ANGS[0]
    label(d, P(A0 + 4, 63.4), "Ring lug in the J-pocket", "R", ty=560, col=BLU, box=True)
    label(d, P(A0 + V.TWIST_DEG, 64.0), "Entry leg (open to the\ntop of the hood)", "R", ty=110, box=True)
    label(d, P(A0 + 66, V.R_HI + 1.0), f"Spring arm {V.ARM_T} mm, freed by\na {V.SLIT} mm slit (prints vertical)", "L", ty=110, col=ACC, box=True)
    label(d, P(A0 + V.BUMP_ANG, V.R_C - 0.6), f"V-bump in the {V.VNOTCH_D} mm V-notch\nof the ring, preload {V.BUMP_PRELOAD} mm", "L", ty=740, col=RED, box=True)
    out = header(im, "LOCK ring <-> hood: plan cut at z = -4.6 mm (ceiling removed, seen from above)",
                 f"Locked position. To turn back, the hood must be lifted {RH['anti_rotation_step']} mm AND each arm must deflect "
                 f"{RH['arm']['ride_deflection']} mm (~{RH['arm']['unlock_torque_Nm']} Nm). 3x around the ring.")
    out.save(os.path.join(R, "v4_04_lock_ring_hood_plan_cutaway_annotated.png"))


def lockV():
    # J-pocket section through a ring lug (60 deg)
    im = Image.open(os.path.join(R, "v4_05_lock_ring_hood_J_pocket_section.png")).convert("RGB"); d = ImageDraw.Draw(im)
    k = 1500 / 16; P = lambda r, z: (750 + (r - 62.5) * k, 675 - (z + 5.0) * k)
    label(d, P(V.R_C + 1.2, V.Z_LUG + 1.0), "Ring lug", "L", ty=900, col=BLU, box=True)
    label(d, P(V.R_C + V.RL_D - 1.0, V.Z_LUG + V.RL_H + 1.0 + 0.1), "Hood hangs on the 45 deg\nroof (self-centring cone)", "R", ty=180, col=ACC, box=True)
    label(d, P(V.R_HI + 1.5, V.Z_LUG - 0.8), f"Ledge = push-up stop. The pocket side walls\nblock turning until the hood is lifted {RH['anti_rotation_step']} mm", "R", ty=1180, box=True)
    out = header(im, "LOCK ring <-> hood: vertical section through a lug (locked)",
                 f"J-pocket {RH['pocket_drop']} mm deep (v3.1: 1.0), roof clearance {RH['roof_clr']} mm, radial {RH['radial_slot_clr']} mm; ceiling gap {RH['ceiling_gap']} mm")
    out.save(os.path.join(R, "v4_05_lock_ring_hood_J_pocket_section_annotated.png"))
    im = Image.open(os.path.join(R, "v4_06_lock_cage_hood_section.png")).convert("RGB"); d = ImageDraw.Draw(im)
    k = 1500 / 20; zc = V.Z_SPT - 3.5; P = lambda r, z: (750 + (r - 51.0) * k, 675 - (z - zc) * k)
    zl = V.LB_W + zb
    label(d, P(V.R_IN - 0.9, zl + V.CAGE_LUG_D + 0.5), "Cage lug: 45 deg underside bears on\nthe 45 deg pocket floor (centres the cage)", "R", ty=1150, box=True)
    label(d, P(V.R_SPIG - 2.0, V.Z_SPT - 3.0), f"Hood spigot, J-pocket {CH['pocket_drop']} mm deep,\n{CH['pocket_clr_per_side_mm']} mm side clearance", "L", ty=1150, col=ACC, box=True)
    label(d, P(V.R_GI + 1.8, zb + V.Z_GT + 4), "Top groove (clamp ring\n+ cloth go here)", "R", ty=200, col=BLU, box=True)
    out = header(im, "LOCK cage <-> hood: vertical section through a cage lug (locked)",
                 f"Push up {CH['pocket_drop']} mm, twist {CH['twist']:.0f} deg clockwise (seen from below), let go: the cage drops into the pocket.")
    out.save(os.path.join(R, "v4_06_lock_cage_hood_section_annotated.png"))


def RL_mid():
    return V.RL_D * 0.4


def printing():
    im = Image.open(os.path.join(R, "v4_09_print_orientation_cage_coupon_ring.png")).convert("RGB")
    out = header(im, "Print orientation, no supports: cage seat-down | test coupon | clamp ring flat",
                 f"Print the coupon + 3 test rings first and pick the interference. Cage {C['lattice']['n_windows']} windows, "
                 f"open area {C['lattice']['open_area_window_zone']*100:.0f} % of the lattice zone; glue strip at +X (no windows).")
    out.save(os.path.join(R, "v4_09_print_orientation_annotated.png"))


for fn in (sec, details, lockA, lockV, printing):
    try: fn()
    except Exception:
        import traceback; traceback.print_exc()
print("ok")
