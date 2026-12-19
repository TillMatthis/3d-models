"""1:1 fabric cutting templates for the v4 cage (closed clamp rings in face grooves, glued butt seam).
-> export_v4/templates/: per cloth thickness (0.6 / 1.0 / 1.4 mm): A4 tiled PDF (2 pages, registration marks),
single-sheet A3 + A2 PDF, SVG, plus a plain-dimension TXT.  All lengths in mm."""
import os, sys, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.backends.backend_pdf import PdfPages
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import homepod_mount_v4 as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export_v4", "templates"); os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans"})


def zones(D):
    y = [0.0]
    for k in ("tuck_bottom", "wrap_bottom", "visible_outside", "wrap_top", "tuck_top"):
        y.append(y[-1] + D[k])
    return y   # 0, groove mouth (bottom), cage bottom edge, cage top edge, top groove edge, H


def draw_piece(ax, ox, oy, D, title_x=None):
    L, H, C = D["length"], D["height"], D["circumference"]
    y = zones(D)
    ax.add_patch(Rectangle((ox, oy), L, H, fill=False, ec="k", lw=1.2, zorder=3))
    ax.add_patch(Rectangle((ox, oy + y[2]), L, y[3] - y[2], fc="0.88", ec="none", alpha=0.45, zorder=1))
    ax.add_patch(Rectangle((ox, oy), V.SEAM_STRIP_W / 2, H, fc="#f6c9a0", ec="none", alpha=0.55, zorder=1))
    ax.add_patch(Rectangle((ox + L - V.SEAM_STRIP_W / 2, oy), V.SEAM_STRIP_W / 2, H, fc="#f6c9a0", ec="none", alpha=0.55, zorder=1))
    lines = [(y[1], "tab:blue", "--", "Nutkante unten (Stoff geht hier in die Nut)"),
             (y[2], "tab:red", "-", "Unterkante Käfig (Außenkante)"),
             (y[3], "tab:red", "-", "Oberkante Käfig (Außenkante)"),
             (y[4], "tab:blue", "--", "Nutkante oben (Stoff geht hier in die Nut)")]
    for yy, c, ls, lab in lines:
        ax.plot([ox, ox + L], [oy + yy, oy + yy], ls=ls, c=c, lw=0.7, zorder=2)
        for xx in (ox + 2, ox + L - 2):
            ax.text(xx, oy + yy + 0.6, lab, fontsize=4.6, color=c, ha="left" if xx < ox + L / 2 else "right", va="bottom", zorder=4)
    # notches on cut edge (small outward ticks) for every line + column ticks (15 hex columns, seam at 0)
    for yy, *_ in lines:
        for xx, d in ((ox, -2.5), (ox + L, 2.5)):
            ax.plot([xx, xx + d], [oy + yy, oy + yy], c="k", lw=1.0, zorder=3)
    s0 = (L - C) / 2
    for i in range(0, V.N_COL + 1):
        x = ox + s0 + C * i / V.N_COL
        for y0 in (oy + y[2], oy + y[3]):
            ax.plot([x, x], [y0 - 1.5, y0 + 1.5], c="0.35", lw=0.5, zorder=2)
    # grain / pattern alignment line + arrows
    ym = oy + y[2] + 0.62 * (y[3] - y[2])
    ax.plot([ox + 20, ox + L - 20], [ym, ym], c="tab:green", lw=0.8, zorder=2)
    for xs, xe in ((ox + 32, ox + 20), (ox + L - 32, ox + L - 20)):
        ax.add_patch(FancyArrowPatch((xs, ym), (xe, ym), arrowstyle="-|>", mutation_scale=8, color="tab:green", zorder=2))
    ax.text(ox + L / 2, ym + 1.2, "MUSTER-/FADENLAUF: Maschenreihen bzw. Musterlinie exakt parallel zu dieser Linie", fontsize=5.5,
            color="tab:green", ha="center", va="bottom", zorder=4)
    tx = ox + L / 2 if title_x is None else title_x
    ty = oy + y[2] + 0.36 * (y[3] - y[2])
    ax.text(tx, ty + 14, "HomePod-mini-Halter v4 – Bespannstoff, 1x zuschneiden", ha="center", fontsize=8.5, weight="bold", zorder=4)
    ax.text(tx, ty + 7, f"Zuschnitt {L:.1f} x {H:.1f} mm entlang der schwarzen Außenlinie  (Stoffdicke {D['cloth_t']:.1f} mm)",
            ha="center", fontsize=6.5, zorder=4)
    ax.text(tx, ty + 1.5, f"Umfang Stoffmitte {C:.1f} + {V.SEAM_EXTRA:.0f} mm Stoß-Zugabe (Naht stumpf auf den 12-mm-Klebesteg)",
            ha="center", fontsize=5.5, zorder=4)
    ax.text(tx, ty - 3.5, "orange = 6 mm Klebezone auf dem Naht-Steg  |  graue Striche = 15 Gitter-Spalten (Ausrichtung)",
            ha="center", fontsize=5.5, zorder=4)
    for yy, t in ((oy + H - 3.2, "OBEN (Haube) ▲"), (oy + 1.6, "UNTEN (sichtbarer Boden) ▼")):
        ax.text(ox + L / 2, yy, t, ha="center", fontsize=6.5, weight="bold", zorder=4, va="bottom" if yy < oy + 5 else "center")
    # small zone dims at the left
    for (a, b), lab in zip(zip(y[:-1], y[1:]), (f"{D['tuck_bottom']:.1f}", f"{D['wrap_bottom']:.1f}", f"{D['visible_outside']:.1f}",
                                               f"{D['wrap_top']:.1f}", f"{D['tuck_top']:.1f}")):
        ax.text(ox + 14, oy + (a + b) / 2, lab, fontsize=4.6, va="center", color="0.25", zorder=4)


def check_bar(ax, x, y, vx=None, vy=None):
    ax.plot([x, x + 100], [y, y], c="k", lw=1.2)
    for xx in range(0, 101, 10):
        ax.plot([x + xx, x + xx], [y, y + (4 if xx % 50 == 0 else 2)], c="k", lw=0.8)
    ax.text(x, y - 4.5, "Prüfmaß 100 mm – muss exakt 100 mm messen", fontsize=6.5)
    ax.text(x, y - 8.5, "(Drucker: 100 % / 'Tatsächliche Größe', nicht 'An Seite anpassen')", fontsize=5.8)
    if vx is not None:   # vertical 50 mm bar (checks the other print axis)
        ax.plot([vx, vx], [vy, vy + 50], c="k", lw=1.2, zorder=12)
        for yy in range(0, 51, 10):
            ax.plot([vx, vx + (4 if yy % 50 == 0 else 2)], [vy + yy, vy + yy], c="k", lw=0.8, zorder=12)
        ax.text(vx - 2, vy + 25, "Prüfmaß 50 mm", fontsize=6, rotation=90, va="center", ha="right", zorder=12)


def reg_mark(ax, x, y, s=5, c="k"):
    ax.plot([x - s, x + s], [y, y], c=c, lw=0.6, zorder=8); ax.plot([x, x], [y - s, y + s], c=c, lw=0.6, zorder=8)
    ax.add_patch(plt.Circle((x, y), s * 0.55, fill=False, ec=c, lw=0.6, zorder=8))


def sheet(D, W, Hs, fname, name):
    fig = plt.figure(figsize=(W / 25.4, Hs / 25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, Hs); ax.set_aspect("equal"); ax.axis("off")
    ox = (W - D["length"]) / 2; oy = Hs - 40 - D["height"]
    draw_piece(ax, ox, oy, D)
    ax.text(ox, Hs - 15, f"Zuschnittschablone 1:1 – {name} – Stoffdicke {D['cloth_t']:.1f} mm", fontsize=11, weight="bold")
    ax.text(ox, Hs - 22, "Mit 100 % drucken. Prüfmaß nachmessen. Schablone auf den Stoff legen, Fadenlauf ausrichten, mit Rollschneider schneiden.",
            fontsize=7)
    check_bar(ax, ox, oy - 30, vx=ox - 6, vy=oy - 60)
    txt(ax, D, ox + 140, oy - 14)
    return fig


def txt(ax, D, x, y):
    yz = zones(D)
    lines = [f"Zuschnitt: {D['length']:.1f} x {D['height']:.1f} mm (Länge = rund um den Käfig)",
             f"Höhe von unten: {D['tuck_bottom']:.1f} Nut | {D['wrap_bottom']:.1f} Umschlag | {D['visible_outside']:.1f} sichtbar | "
             f"{D['wrap_top']:.1f} Umschlag | {D['tuck_top']:.1f} Nut",
             f"Linien ab Unterkante Stoff: {yz[1]:.1f} / {yz[2]:.1f} / {yz[3]:.1f} / {yz[4]:.1f} mm",
             f"Klemmringe (2x): v4_04_clamp_ring_cloth{D['cloth_t']:.1f}mm_print2x.stl"]
    for i, l in enumerate(lines):
        ax.text(x, y - i * 5, l, fontsize=6.3, va="top")


def a4_tiled(D, fname):
    PW, PH = 297.0, 210.0
    L, H = D["length"], D["height"]
    SPLIT, OVL = 200.0, 20.0
    oy = 60.0
    pages = ((1, 15.0, (0.0, SPLIT)), (2, 15.0 - (SPLIT - OVL), (SPLIT - OVL, L)))
    with PdfPages(fname) as pdf:
        for pg, ox, (xa, xb) in pages:
            fig = plt.figure(figsize=(PW / 25.4, PH / 25.4))
            ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, PW); ax.set_ylim(0, PH); ax.set_aspect("equal"); ax.axis("off")
            draw_piece(ax, ox, oy, D, title_x=ox + (xa + xb) / 2 + (10 if pg == 2 else 0))
            lo, hi = ox + xa, ox + xb
            ax.add_patch(Rectangle((-600, oy - 25), lo + 600, H + 50, fc="w", ec="none", zorder=5))
            ax.add_patch(Rectangle((hi, oy - 25), 1200, H + 50, fc="w", ec="none", zorder=5))
            # overlap zone + registration marks (same piece coordinates on both pages)
            ax.add_patch(Rectangle((ox + SPLIT - OVL, oy - 12), OVL, H + 24, fc="none", ec="tab:green", hatch="///", lw=0.4, zorder=6, alpha=0.6))
            for yy in (oy + 15, oy + H / 2, oy + H - 15):
                reg_mark(ax, ox + SPLIT - OVL / 2, yy, 4, "tab:green")
            ax.text(ox + SPLIT - OVL / 2, oy - 9, "Überlappung:\nKreuze decken", fontsize=5.5, ha="center", color="tab:green", zorder=7, va="top")
            # page corner marks (sheet registration)
            for cx, cy in ((8, 8), (PW - 8, 8), (8, PH - 8), (PW - 8, PH - 8)):
                reg_mark(ax, cx, cy, 3)
            ax.text(15, 199, f"Zuschnitt Bespannstoff v4 (Stoff {D['cloth_t']:.1f} mm) – Seite {pg}/2, A4 quer", fontsize=11, weight="bold", zorder=10)
            ax.text(15, 192, "Beide Seiten mit 100 % / 'Tatsächliche Größe' drucken, Prüfmaß messen. Seite 2 an der linken Kante des grünen Felds\n"
                    "abschneiden, auf Seite 1 legen bis die grünen Kreuze decken, kleben. Dann den Stoff entlang der schwarzen Linie schneiden.",
                    fontsize=6.8, zorder=10, va="top")
            check_bar(ax, 15, 30, vx=284, vy=62)
            txt(ax, D, 122, 44)
            pdf.savefig(fig); plt.close(fig)


results = {}
for t in (0.6, 1.0, 1.4):
    D = V.fabric_dims(t); results[str(t)] = D
    tag = f"v4_fabric_template_cloth{t:.1f}mm"
    a4_tiled(D, os.path.join(OUT, tag + "_A4_tiled_2pages.pdf"))
    for W, Hs, nm in ((420, 297, "A3"), (594, 420, "A2")):
        fig = sheet(D, W, Hs, None, f"{nm} quer, 1 Blatt")
        fig.savefig(os.path.join(OUT, f"{tag}_{nm}_single.pdf"))
        if nm == "A3":
            fig.savefig(os.path.join(OUT, f"{tag}_1to1.svg"))
            fig.savefig(f"/tmp/{tag}_A3.png", dpi=60)
        plt.close(fig)
    y = zones(D)
    with open(os.path.join(OUT, tag + "_dimensions.txt"), "w") as f:
        f.write(f"""Bespannstoff-Zuschnitt v4 – Stoffdicke {t:.1f} mm  (alle Maße in mm)
=====================================================================
Rechteck  LÄNGE {D['length']:.1f}  x  HÖHE {D['height']:.1f}
  Länge  = Umfang auf Stoffmitte {D['circumference']:.1f} + {V.SEAM_EXTRA:.1f} Stoß-Zugabe (Stumpfstoß auf dem 12-mm-Naht-Steg)
  Höhe   = {D['tuck_bottom']:.1f} (in die untere Nut) + {D['wrap_bottom']:.1f} (um die Unterkante) + {D['visible_outside']:.1f} (sichtbar außen)
           + {D['wrap_top']:.1f} (über die 45°-Oberkante) + {D['tuck_top']:.1f} (in die obere Nut)
Markierlinien parallel zur langen Kante, gemessen von der UNTEREN Stoffkante:
  {y[1]:6.1f}  Nutkante unten
  {y[2]:6.1f}  Unterkante Käfig
  {y[3]:6.1f}  Oberkante Käfig
  {y[4]:6.1f}  Nutkante oben
Fadenlauf / Musterlinie: parallel zur langen Kante (Maschenreihen laufen rund um den Zylinder).
Klemmring: v4_04_clamp_ring_cloth{t:.1f}mm_print2x.stl  (Übermaß {V.CLAMP_INTERF[t]:.2f} mm radial)
Zuschneiden mit Lineal: Rechteck {D['length']:.1f} x {D['height']:.1f} mit Rollschneider; Linien mit Kreide/Trickmarker anzeichnen.
""")
json.dump(results, open(os.path.join(OUT, "v4_fabric_template_dims.json"), "w"), indent=1)
print(json.dumps(results["1.0"], indent=1))
