"""2D mechanism diagrams for v4, sampled from the real export meshes (not hand-drawn):
unrolled J-slots of both locks with the lug path, and the spring-arm detent in plan."""
import os, math, json
import numpy as np, trimesh, manifold3d as mf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
import shapely
from shapely.geometry import Polygon
import homepod_mount_v4 as V
H = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(H, "export_v4", "reference"); OUT = os.path.join(H, "renders_v4")
L = lambda n: V.to_man(trimesh.load(os.path.join(REF, n + ".stl")))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
HOODC, RINGC, CAGEC, SLOTC = "#e9a35c", "#4d7bb8", "#9a9a96", "#ffffff"


def slice_geom(m, z):
    polys = [Polygon(p) for p in m.slice(z).to_polygons() if len(p) >= 3]
    g = None
    for p in polys:                             # even-odd
        g = p if g is None else g.symmetric_difference(p)
    return g


def unrolled(m, r, a0, a1, z0, z1, da=0.2, dz=0.04, rot=0.0, lift=0.0):
    A = np.arange(a0, a1 + 1e-9, da); Z = np.arange(z0, z1 + 1e-9, dz)
    img = np.zeros((len(Z), len(A)), bool)
    th = np.radians(A - rot)
    x, y = r * np.cos(th), r * np.sin(th)
    for i, z in enumerate(Z):
        g = slice_geom(m, z - lift)
        if g is None or g.is_empty: continue
        img[i] = shapely.contains_xy(g, x, y)
    return A, Z, img


def draw_mask(ax, A, Z, img, color, alpha=1.0, label=None):
    from matplotlib.colors import ListedColormap
    cm = ListedColormap([(1, 1, 1, 0), matplotlib.colors.to_rgba(color, alpha)])
    ax.imshow(img, origin="lower", extent=(A[0], A[-1], Z[0], Z[-1]), cmap=cm, interpolation="nearest", aspect="auto")
    if label: ax.plot([], [], "s", color=color, label=label, ms=12)


# ---------------------------------------------------------------- ring <-> hood
hood_nb, ring = L("asm_hood_nobumps"), L("asm_ring")
A0 = V.RL_ANGS[0]
r_s = V.R_C + 1.6
fig, ax = plt.subplots(figsize=(15, 7.2))
A, Z, hm = unrolled(hood_nb, r_s, A0 - 20, A0 + 45, -12.5, -1.5)
draw_mask(ax, A, Z, hm, HOODC, label="hood band (section at r = %.1f mm)" % r_s)
lug = unrolled(ring, r_s, A0 - 20, A0 + 45, -12.5, -1.5)
# lug states in hood coordinates
states = [("1  insert (hood lifted)", +V.TWIST_DEG, -V.NOTCH - 3.0, "#9db7dc"), ("2  push up to ceiling", +V.TWIST_DEG, -V.NOTCH, "#7c9fd0"),
          ("3  turn 25° (lifted)", 0.0, -V.NOTCH, "#5f88c3"), ("4  locked: hood drops 1.75 mm", 0.0, 0.0, RINGC)]
for lab, da, dzz, col in states:
    Al, Zl, lm = unrolled(ring, r_s, A0 - 20, A0 + 45, -12.5, -1.5, rot=da, lift=dzz)
    draw_mask(ax, Al, Zl, lm, col, 0.85 if col != RINGC else 1.0)
    ys, xs = np.nonzero(lm)
    if len(xs):
        lx = Al[xs].mean(); ly = {0: -12.3, 1: -6.4, 2: -8.6, 3: -4.6}[states.index((lab, da, dzz, col))]
        ax.text(lx, ly, lab, ha="center", va="center", fontsize=9.5, color="white" if col == RINGC else "#10203a", weight="bold",
                bbox=None)
ax.annotate("", xy=(A0 + 2, V.Z_TRAVEL + 1.0), xytext=(A0 + V.TWIST_DEG - 2, V.Z_TRAVEL + 1.0),
            arrowprops=dict(arrowstyle="-|>", lw=2, color="#1d2f4a"))
ax.annotate("", xy=(A0 + V.TWIST_DEG + 9, V.Z_TRAVEL + 0.3), xytext=(A0 + V.TWIST_DEG + 9, V.Z_TRAVEL - 3.0),
            arrowprops=dict(arrowstyle="-|>", lw=2, color="#1d2f4a"))
ax.annotate("", xy=(A0 - 13, V.Z_LUG), xytext=(A0 - 13, V.Z_TRAVEL),
            arrowprops=dict(arrowstyle="<->", lw=1.5, color="k"))
ax.text(A0 - 13.6, (V.Z_LUG + V.Z_TRAVEL) / 2, "pocket drop\n%.2f mm\n(step %.2f mm)" % (V.NOTCH, V.NOTCH - V.ROOF_CLR), ha="right", va="center", fontsize=10)
ax.axhline(-V.HOOD_CEIL_GAP, color="k", lw=0.8, ls="--"); ax.text(A0 + 44, -V.HOOD_CEIL_GAP + 0.15, "hood top (2.1 mm below ceiling)", ha="right", fontsize=9)
ax.set_xlabel("angle in hood coordinates [deg]  (unrolled, seen from outside)"); ax.set_ylabel("z below ceiling [mm]")
ax.set_title("Ring <-> hood twist-lock, unrolled J-slot (sampled from the STL).  Hood hangs on the 45° slot roof; to turn back it must be lifted 1.55 mm AND the spring bumps must leave their V-notches")
ax.title.set_fontsize(10.5)
ax.legend(loc="lower right", fontsize=9); ax.grid(alpha=0.25)
ax.set_xlim(A0 - 20, A0 + 45); ax.set_ylim(-12.5, -1.5)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "v4_10_unrolled_ring_hood_J_slot.png"), dpi=130); plt.close(fig)

# ---------------------------------------------------------------- cage <-> hood
cage = L("asm_cage")
c0 = V.CAGE_LUG_ANGS[0]
r_c = V.R_IN - V.CAGE_LUG_D / 2 - 0.15
zsp = V.Z_SPT
fig, ax = plt.subplots(figsize=(15, 7.2))
A, Z, hm = unrolled(hood_nb, r_c, c0 - 40, c0 + 20, V.Z_REF - 0.5, zsp + 1.0)
draw_mask(ax, A, Z, hm, HOODC, label="hood spigot (section at r = %.1f mm)" % r_c)
states = [("1  insert cage", -V.TWIST_DEG, V.CAGE_POCKET - 3.5, "#c9c9c4"), ("2  push up", -V.TWIST_DEG, V.CAGE_POCKET, "#b4b4ae"),
          ("3  turn 25°", 0.0, V.CAGE_POCKET, "#a5a5a0"), ("4  locked: cage drops 1.75 mm", 0.0, 0.0, "#6d6d69")]
for lab, da, dzz, col in states:
    Al, Zl, lm = unrolled(cage, r_c, c0 - 40, c0 + 20, V.Z_REF - 0.5, zsp + 1.0, rot=da, lift=dzz)
    draw_mask(ax, Al, Zl, lm, col)
    ys, xs = np.nonzero(lm)
    if len(xs):
        ly = {0: -35.5, 1: -31.5, 2: -31.2, 3: -34.2}[states.index((lab, da, dzz, col))]
        ax.text(Al[xs].mean(), ly, lab, ha="center", va="center", fontsize=9.5, color="white" if dzz == 0.0 else "k", weight="bold")
ax.set_xlabel("angle in hood coordinates [deg]  (unrolled)"); ax.set_ylabel("z [mm]")
ax.set_title("Cage <-> hood twist-lock, unrolled J-slot in the hood spigot. The cage hangs on its 45° lug underside (self-centring cone); pocket 1.75 mm deep, 0.15 mm side clearance")
ax.title.set_fontsize(10.5)
ax.annotate("", xy=(c0 - 3, zsp - 2.8), xytext=(c0 - V.TWIST_DEG + 3, zsp - 2.8), arrowprops=dict(arrowstyle="-|>", lw=2, color="k"))
ax.legend(loc="lower left", fontsize=9); ax.grid(alpha=0.25)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "v4_11_unrolled_cage_hood_J_slot.png"), dpi=130); plt.close(fig)

# ---------------------------------------------------------------- spring arm detent, plan
hood = L("asm_hood")
z = -4.6
fig, axs = plt.subplots(1, 2, figsize=(16, 7.0))
for ax, (title, rot) in zip(axs, (("LOCKED: bump sits in the V-notch, arm preloaded 0.3 mm", 0.0),
                                  ("TURNING (hood 10° back): bump rides on the ring OD, arm deflects 1.5 mm", -10.0))):
    for m, col, rr in ((hood, HOODC, rot), (ring, RINGC, 0.0)):
        g = slice_geom(m.rotate((0, 0, rr)), z)
        geoms = getattr(g, "geoms", [g])
        for p in geoms:
            # rotate the view so that the bump region is horizontal
            from shapely import affinity
            q = affinity.rotate(p, 90 - (V.RL_ANGS[1] + 0), origin=(0, 0))
            xs, ys = q.exterior.xy
            ax.fill(xs, ys, color=col, alpha=0.85 if col == HOODC else 0.95, lw=0.6, ec="k")
            for h in q.interiors:
                xs, ys = h.xy; ax.fill(xs, ys, color="white", lw=0.6, ec="k", zorder=0 if col == RINGC else 1)
    ax.set_aspect("equal")
    # centre on the bump at A+74 (A = 180 -> 254 deg, rotated by -90 -> 164 deg ... ) compute
    a_b = math.radians(V.RL_ANGS[1] + V.BUMP_ANG + (90 - V.RL_ANGS[1]) + rot)
    a_c = math.radians(V.RL_ANGS[1] + 70 + (90 - V.RL_ANGS[1]))
    cx, cy = 62 * math.cos(a_c), 62 * math.sin(a_c)
    ax.set_xlim(cx - 13, cx + 13); ax.set_ylim(cy - 9, cy + 9)
    ax.set_title(title, fontsize=11); ax.grid(alpha=0.2)
    ax.set_xlabel("mm"); ax.set_ylabel("mm")
fig.suptitle("Spring-arm detent (plan section z = -4.6 mm, ring blue, hood orange). Arm 2.0 mm thick x %.0f mm long, freed by a 0.7 mm slit; "
             "90° V-bump in a 1.2 mm deep V-notch in the ring OD" % (math.radians(V.ARM_A1 - V.ARM_A0) * V.R_HI), fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "v4_12_spring_detent_plan.png"), dpi=130); plt.close(fig)
print("ok")
