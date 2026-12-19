"""Labels / dimension lines for the v3.1 renders (PIL)."""
import json, os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "renders_v3_1")
S = json.load(open(os.path.join(H, "export_v3_1", "dimensions_summary_v3_1.json")))


def font(sz, bold=False):
    for f in (["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if bold else []) + \
             ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]:
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


F, FS, FB = font(25), font(21), font(33, True)
INK = (25, 28, 32); ACC = (220, 95, 20); WH = (246, 246, 246)


def label(d, p, text, side, ty=None, col=INK, f=None, box=False, margin=50):
    f = f or F
    x, y = p; W = d.im.size[0]; ty = y if ty is None else ty
    bb = d.multiline_textbbox((0, 0), text, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    if side == "L":
        tx = margin; end = tx + tw + 14; knee = (min(x - 25, end + 30), ty)
    else:
        tx = W - margin - tw; end = tx - 14; knee = (max(x + 25, end - 30), ty)
    if box:
        d.rounded_rectangle([tx - 10, ty - th / 2 - 12, tx + tw + 10, ty + th / 2 + 6], 8, fill=(250, 250, 250))
    d.line([(x, y), knee, (end, ty)], fill=col, width=3)
    d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=col)
    d.multiline_text((tx, ty - th / 2 - 4), text, font=f, fill=col, align="left" if side == "L" else "right")


def vdim(d, x, y0, y1, text, col, f=None, left=True, tick=16):
    d.line([(x, y0), (x, y1)], fill=col, width=4)
    for y in (y0, y1): d.line([(x - tick, y), (x + tick, y)], fill=col, width=4)
    if text:
        f = f or F; bb = d.multiline_textbbox((0, 0), text, font=f)
        tx = x - (bb[2] - bb[0]) - 22 if left else x + 22
        d.multiline_text((tx, (y0 + y1) / 2 - (bb[3] - bb[1]) / 2 - 4), text, font=f, fill=col)


def sec():
    im = Image.open(os.path.join(R, "v3_1_04_section_view.png")).convert("RGB")
    L = json.load(open(os.path.join(R, "v3_1_04_section_view_labels.json")))
    d = ImageDraw.Draw(im)
    P = lambda x, z: (900 + 6 * x, 675 - 6 * (z + 55))       # ortho 300 / 1800 px, centre z=-55
    # left column
    label(d, L["box"], "Flush box d60\n(existing)", "L", ty=250)
    label(d, L["frame"], f"Schuko socket, frame {S['frame_w']:.0f}x{S['frame_w']:.0f}\n~10 mm proud (assumed)", "L", ty=335)
    label(d, P(-22, -13.5), "Brennenstuhl USB-C PD 20W\nadapter, +9 mm past socket", "L", ty=425)
    label(d, L["coil"], "Coiled HomePod cord\n(annulus around the stack)", "L", ty=515)
    label(d, L["ring"], f"Ceiling ring d{S['ring_od']:.0f}, solid {S['ring_h']:.0f} mm\n(was 4 mm plate + 2.6 collar)", "L", ty=605)
    label(d, L["rlug"], f"Ring lug {S['lug']['radial']} x {S['lug']['root_h']} mm in\nJ-slot, 3 mm back wall", "L", ty=695, col=ACC)
    label(d, L["floor"], f"Reflector floor {S['floor_t']} mm\n(was 2.4; cable hole d15)", "L", ty=785)
    gx = P(14, 0)[0]; y0, y1 = L["gap_top"][1], L["gap_bot"][1]
    vdim(d, gx, y0, y1, "", ACC)
    label(d, (gx, (y0 + y1) / 2), f"Acoustic gap {S['acoustic_gap']:.0f} mm\n(woofer -> reflector)", "L", ty=875, col=ACC)
    label(d, L["touch"], f"Touch surface faces room,\n{S['hp_protrusion_below_cage']:.0f} mm below cage", "L", ty=1180)
    # right column
    label(d, L["anchor"], f"3 anchors on BC d{S['bolt_circle_d']:.0f}\n4.5 x 50, heads hidden", "R", ty=250)
    label(d, L["plug"], "90 deg USB-C adapter\n+ HomePod plug", "R", ty=345)
    sx = P(-8, 0)[0]
    vdim(d, sx, P(0, -10)[1], P(0, S["floor_top_z"])[1], "", (40, 110, 200), tick=10)
    label(d, (sx, P(0, -21)[1]), f"Stack space {-S['floor_top_z'] - 10:.1f} mm\n(socket face -> floor)", "R", ty=440, col=(40, 110, 200))
    label(d, P(63.5, -10), f"Hood d{S['hood_od_top']:.0f}, wall {S['hood_wall']} mm\n(band {S['hood_band_wall']} mm at the lock)", "R", ty=530)
    label(d, L["clamp"], "Top clamp: cloth tucked into\ngroove, snap-in C-ring", "R", ty=620)
    label(d, L["fabric"], f"Grille cloth over 24-rib\nskeleton (d{S['fabric_od']:.1f})", "R", ty=760)
    label(d, L["bclamp"], "Bottom clamp (C-ring)", "R", ty=930)
    label(d, L["seat"], "Spherical seat lip d86", "R", ty=1040)
    d.text((50, 25), "SECTION A-A  |  HomePod mini ceiling mount v3.1 (strengthened ring + lock)", font=FB, fill=INK)
    d.text((50, 70), f"Drop {S['mount_drop_without_homepod']:.0f} mm mount / {S['total_drop_from_ceiling']:.0f} mm incl. HomePod  |  "
           f"hood d{S['hood_od_top']:.0f}  |  BC d{S['bolt_circle_d']:.0f}", font=F, fill=INK)
    im.save(os.path.join(R, "v3_1_04_section_view_annotated.png"))


def lock():
    im = Image.open(os.path.join(R, "v3_1_07_twist_lock_detail.png")).convert("RGB")
    L = json.load(open(os.path.join(R, "v3_1_07_twist_lock_detail_labels.json")))
    d = ImageDraw.Draw(im); g = S["lug"]
    label(d, L["lug"], f"Ring lug (on the ring): {g['radial']} mm radial,\n{g['tip_h']} mm tip / {g['root_h']} mm root, 45 deg top,\n{g['arc_deg']:.0f} deg = 21.5 mm long, 3 lugs", "R", ty=230, box=True)
    label(d, (750 + 50 * (63.2 - 64), 675 - 50 * (-3.15 + 6)), "LOAD FACE: hood hangs on the 45 deg roof\n(~3.1 x 21.5 mm cone contact per lug,\nself-centring, closed hoop band)", "L", ty=560, box=True, col=ACC)
    label(d, L["bearing"], "Flat ledge: only stops the push-up\n(lift 1 mm to unlock)", "R", ty=470, box=True)
    label(d, L["back"], f"Hood band {S['hood_band_wall']} mm,\n>= {S['wall_behind_slot']:.0f} mm behind every slot", "R", ty=640, box=True)
    label(d, (420, 700), f"Solid ring {S['ring_h']:.0f} mm\n(was 4 mm plate)", "L", ty=720, box=True)
    label(d, L["hood"], f"Hood wall {S['hood_wall']} mm", "L", ty=1000, box=True)
    d.rounded_rectangle([40, 1170, im.size[0] - 40, 1320], 10, fill=(250, 250, 250))
    d.text((60, 1180), "DETAIL: ring <-> hood twist-lock (J-slot, section through a lug)", font=FB, fill=INK)
    d.text((60, 1228), f"Push up, twist 22 deg clockwise (from below), release: the hood drops {g['notch']} mm into the pocket ->", font=FS, fill=INK)
    d.text((60, 1258), f"positive lock ({g['anti_rotation_engagement']} mm step blocks rotation). Unlock: push up {g['notch']} mm, twist back.", font=FS, fill=INK)
    im.save(os.path.join(R, "v3_1_07_twist_lock_detail_annotated.png"))


def side():
    im = Image.open(os.path.join(R, "v3_1_03_side_view.png")).convert("RGB")
    L = json.load(open(os.path.join(R, "v3_1_03_side_view_labels.json")))
    d = ImageDraw.Draw(im)
    x = L["ceil"][0] + 60
    vdim(d, x, L["ceil"][1], L["bot"][1], f"{S['mount_drop_without_homepod']:.0f} mm\nmount", WH)
    vdim(d, x + 175, L["ceil"][1], L["hpbot"][1], f"{S['total_drop_from_ceiling']:.0f} mm\nincl.\nHomePod", WH)
    k = 1350 / 230.0   # ortho 230 -> px/mm
    xl = 900 - S["hood_od_top"] / 2 * k - 60
    vdim(d, xl, L["ceil"][1], L["ceil"][1] + (S["hood_visible_height"] + 0.5) * k, f"hood\n{S['hood_visible_height']:.0f} mm", WH)
    d.text((50, 30), f"SIDE VIEW v3.1  |  hood d{S['hood_od_top']:.0f}, fabric cage d{S['band_od']:.0f}", font=FB, fill=WH)
    im.save(os.path.join(R, "v3_1_03_side_view_annotated.png"))


for fn in (sec, lock, side):
    try: fn()
    except Exception as e: print(fn.__name__, "FAILED", e)
print("ok")
