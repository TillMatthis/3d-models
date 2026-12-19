"""Geometrie des EP/BC-1-Staenders (70 deg). Alle Masse in mm, Seitenansicht: x nach vorn, z nach oben.
Wird von build_staender.py benutzt, um die SolidCraft-Skripte zu erzeugen."""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union

A = math.radians(70.0)
U = (-math.cos(A), math.sin(A))      # Geraete-"oben" entlang der langen Kante (Geraet lehnt nach hinten)
N = (math.sin(A), math.cos(A))       # Frontnormale (Tasten schauen nach vorn/oben)
GAP = 6.0                            # Luft unter der tiefsten Geraeteecke
Z0 = GAP + 16 * math.cos(A)          # Hoehe der vorderen Unterkante
DEV_W, DEV_L, DEV_T = 176.0, 240.0, 16.0

def P(s, d):
    """s = Weg ab Geraete-Unterkante entlang der Front, d = Tiefe hinter der Frontebene (0..16)."""
    return (s * U[0] - d * N[0], Z0 + s * U[1] - d * N[1])

# ---- Parameter -----------------------------------------------------------
CHEEK_T = 8.0            # Wangendicke im Pegbereich
PAD_T = 5.0              # zusaetzliche Dicke des Fusses, NACH AUSSEN (Innenseite bleibt die Wangenebene am Geraet)
BAND_W = 16.0            # Breite des Frontbandes (= Geraetedicke)
S_TOP = 240.0            # Wange endet buendig mit der I/O-Kante (Ebene s=240)
Z_BOT = 0.0              # Wangenunterkante = Strebenunterkante (z = 0); Gummifuss 2.5 hoch, 1.0 versenkt -> 1.5 ueberstehend = Luft zum Tisch
FOOT_H = 18.0            # Hoehe des Fussprofils (abgesenkt, damit das untere Peg-Loch 224 ganz im 8-mm-Bereich liegt)
X_REAR = -200.0          # hinteres Fussende
BRACE_W = 14.0
PEG_D = 5.1
SLOT_EXTRA = 0.4
PEG_DIST_FRONT = 6.0     # Abstand Peg-Lochmitte hinter der Frontebene (v5: 6 statt 8, Wange buendig mit BC-1-Front)
CBORE_D = 6.6            # Senkung auf der Aussenseite (pz=0): rund Ø6.6, Langloch 7.0 x 6.6
CBORE_DEPTH = 1.8        # Senkungstiefe von aussen -> 6.2 mm von der Innenseite bis Senkungsboden (LEGO-Technic-Rastlippe)
INNER_CH = 0.5           # Fase 0.5 x 45 an den Peg-Loechern auf der Innenseite (pz=8, Druckbett)
X_S = -143.0             # Mitte des Strebenschlitzes
GROOVE_W = 7.8           # Schlitzbreite in der Wange (x, entlang Fuss) - kleinster Coupon-Schlitz, von Till als passend getestet
GROOVE_DEPTH = 10.0      # in y
FLOOR_T = 3.5            # Bodenstaerke des Sackschlitzes (vertikaler Anschlag)
GROOVE_BOTTOM = Z_BOT + FLOOR_T   # Oberseite Schlitzboden
TENON_CLEAR = 0.15       # Spiel zwischen Zapfenunterkante und Schlitzboden
FOOT_TOP = Z_BOT + FOOT_H  # 18.0
RUBBER_D = 10.4          # runde Sacktasche fuer Gummifuss Ø 10 x 2,5 (+0,4 Spiel)
RUBBER_DEPTH = 1.0       # Taschentiefe von der Unterseite (z = 0) nach oben -> Gummifuss steht 1,5 ueber
RUBBER_X = (-5.0, -190.0)  # Mitten Vorder-/Hinterfuss
FUNNEL = 1.2

# Strebe
STR_T = FOOT_H           # Strebenhoehe = Fusshoehe 18 (buendig oben und unten)
STR_W = 14.0             # Strebenbreite in Tiefenrichtung (entlang Fuss)
FORK_INTERF = 0.45       # Zapfen entspannt 7.8 + 0.45 = 8.25 (wie getestetes Coupon-Gabelstueck)
TENON_L = 9.6
SLIT_W = 1.5             # gerader, paralleler Schlitz im Zapfen
SLIT_ROOT = 14.0         # Schlitzende (Mitte Rundung) unterhalb der Schulter, in der Strebe
TENON_CH = 0.5           # Fase an der Zapfenspitze
SHOULDER_CLEAR = 0.3                       # Luft je Seite zwischen Strebenschulter und Pad-Innenseite
PAD_FACE = DEV_W / 2                       # 88 : Innenseite der Wange = Geraeteseite (y); Fuss-Pad liegt aussen
SHOULDER = PAD_FACE - SHOULDER_CLEAR       # 87.7 : Schulter der Strebe (K.O. II / BC-1)
SHOULDER_SIDEKICK = 44.0 - SHOULDER_CLEAR  # 43.7 : Sidekick (88 mm breit)

def rnd(pts, n=4):
    return [[round(float(x), n), round(float(y), n)] for x, y in pts]

def cheek_outline():
    front_half = Polygon([(-400, -50), (400, -50), (400, 600), (-400, 600)])
    # Halbebene hinter der Frontebene: N.(p - P(0,0)) <= 0
    p00 = P(0, 0)
    far = 2000
    t = (-U[0], -U[1])  # entlang Frontlinie
    q = (-N[0], -N[1])  # nach hinten
    # Polygon der erlaubten Seite (hinter der Front)
    hp = Polygon([
        (p00[0] + U[0] * far, p00[1] + U[1] * far),
        (p00[0] - U[0] * far, p00[1] - U[1] * far),
        (p00[0] - U[0] * far + q[0] * far, p00[1] - U[1] * far + q[1] * far),
        (p00[0] + U[0] * far + q[0] * far, p00[1] + U[1] * far + q[1] * far)])
    band = Polygon([P(-40, 0), P(S_TOP, 0), P(S_TOP, BAND_W), P(-40, BAND_W)])
    foot = box(X_REAR, Z_BOT, 10.0, Z_BOT + FOOT_H)
    brace_line = LineString([P(222, 8), (-112.0, 14.0)])
    brace = brace_line.buffer(BRACE_W / 2, cap_style="flat")
    brace = brace.union(box(-119, Z_BOT, -105, 14))
    shape = unary_union([band, foot, brace]).intersection(hp).intersection(box(-400, Z_BOT, 400, 400))
    return shape

def rounded_cheek(r_out=1.0, r_in=1.0):   # Fenster-Innenecken R1 (Till: nur kleine Radien, kein R2)
    shape = cheek_outline()
    raw = Polygon(shape.exterior)
    # Aussenkontur mit Gehrungs-Ecken (join_style=2): Ecken bleiben scharf, damit die Oberkante die
    # I/O-Ebene s=240 bis in beide Ecken erreicht (Rundung r=2 wuerde die Ecken um ~2 mm zuruecksetzen).
    ext = raw.buffer(-r_out, join_style=2).buffer(r_out, join_style=2)
    ext = ext.simplify(0.01)
    holes = []
    for ring in shape.interiors:
        h = Polygon(ring).buffer(-r_in, join_style=1).buffer(r_in, join_style=1).simplify(0.01)
        holes.append(h)
    return ext, holes

def peg_shapes():
    """Umriss aller 4 Peg-Loecher (Seitenansicht) als Shapely-Flaeche."""
    from shapely.ops import unary_union
    out = []
    for (s, d, kind, dist) in peg_holes():
        if kind == "round":
            x, z = P(s, d)
            out.append(Point(x, z).buffer(PEG_D / 2, 96))
        else:
            p0 = P(s - SLOT_EXTRA / 2, d); p1 = P(s + SLOT_EXTRA / 2, d)
            out.append(LineString([p0, p1]).buffer(PEG_D / 2, 48))
    return unary_union(out)

def rubber_pockets():
    """Runde Sacktaschen Ø RUBBER_D, Tiefe RUBBER_DEPTH, von der Fussunterseite nach oben.
    Mitte in Dickenrichtung: Mitte der 13 mm (von -PAD_T aussen bis CHEEK_T innen). Rueckgabe: [(cx, dicke_mitte)]."""
    return [(cx, (CHEEK_T - PAD_T) / 2.0) for cx in RUBBER_X]

def peg_holes():
    """(s, d, kind) in Geraetekoordinaten. s=Abstand von der Geraete-Unterkante."""
    out = []
    for dist_from_io in (216.0, 224.0):
        out.append((DEV_L - dist_from_io, PEG_DIST_FRONT, "round", dist_from_io))
    for dist_from_io in (16.0, 24.0):
        out.append((DEV_L - dist_from_io, PEG_DIST_FRONT, "slot", dist_from_io))
    return out

def fork_polygon(interf=FORK_INTERF):
    """Zapfenende der Strebe mit geradem Schlitz (lokal: a = x quer, t = Abstand von der Schulter nach aussen).
    Rueckgabe: outer = Aussenkontur der rechten Zapfenhaelfte von der Schulter zur Spitze,
               inner = Schlitzkontur der rechten Haelfte von der Spitze zum Schlitzgrund (inkl. Rundung)."""
    Hw = (GROOVE_W + interf) / 2.0          # halbe Zapfenbreite entspannt
    hs = SLIT_W / 2.0
    ch = TENON_CH
    outer = [(Hw, 0.0), (Hw, TENON_L - ch), (Hw - ch, TENON_L)]
    inner = [(hs, TENON_L)]
    # Rundung am Schlitzgrund: Halbkreis mit Radius hs, Mittelpunkt bei t = -SLIT_ROOT
    n = 12
    for k in range(n + 1):
        ang = (math.pi / 2) * k / n    # 0 .. pi/2, rechte Haelfte der Rundung
        inner.append((hs * math.cos(ang), -SLIT_ROOT - hs * math.sin(ang)))
    return outer, inner, Hw

# ---- v6: organischere Kontur (Till, 15.12.2026) ------------------------------
V6_CUT_TOP_R = 10.0       # obere Innenecke des Ausschnitts
V6_CUT_BOTTOM_R = 20.0    # untere Innenecken des Ausschnitts: weicher Bogen wie Referenz R20
V6_OUT_R = 8.0            # freie Aussenecken (hinteres Fussende oben/unten, hinteres oberes Knie)
V6_CONC_R = 10.0          # konkaver Uebergang Fussoberseite -> Strebe

def _v6_unit(v):
    return v / np.linalg.norm(v)

def _v6_arc(P0, P1, P2, r, n=32):
    u = _v6_unit(P0 - P1); v = _v6_unit(P2 - P1)
    ang = np.arccos(np.clip(u @ v, -1, 1)); t = r / np.tan(ang / 2)
    T1 = P1 + u * t; T2 = P1 + v * t
    cen = P1 + _v6_unit(u + v) * (r / np.sin(ang / 2))
    a1 = np.arctan2(*(T1 - cen)[::-1]); a2 = np.arctan2(*(T2 - cen)[::-1])
    da = (a2 - a1 + np.pi) % (2 * np.pi) - np.pi
    return [cen + r * np.array([np.cos(a1 + da * k / n), np.sin(a1 + da * k / n)]) for k in range(n + 1)]

def _v6_dedupe(pts):
    out = []
    for p in pts:
        p = np.asarray(p, float)
        if not out or np.linalg.norm(p - out[-1]) > 1e-6:
            out.append(p)
    if np.linalg.norm(out[0] - out[-1]) < 1e-6:
        out.pop()
    return out

def _v6_round(pts, radii, n=32):
    pts = _v6_dedupe(pts); m = len(pts); out = []
    for i in range(m):
        r = radii.get(i, 0.0)
        if r <= 0:
            out.append(pts[i])
        else:
            out += _v6_arc(pts[i - 1], pts[i], pts[(i + 1) % m], r, n)
    return out

def rounded_cheek_v6():
    """v6-Profil: Kontur aus v5 (scharf), Ecken gezielt gerundet. Ecken an I/O-Ebene s=240, Front und
    Tischunterseite bleiben scharf (Kanten dort hoechstens R1 ueber die Dicke)."""
    import numpy as np
    shape = cheek_outline()
    ext = _v6_dedupe(list(shape.exterior.coords))
    cut = _v6_dedupe(list(shape.interiors[0].coords))
    re_ = {}
    for i, p in enumerate(ext):
        q = (round(float(p[0]), 1), round(float(p[1]), 1))
        if q in ((-200.0, 0.0), (-200.0, 18.0), (-90.9, 214.5)):
            re_[i] = V6_OUT_R
        elif q == (-118.5, 18.0):
            re_[i] = V6_CONC_R
    rc = {}
    for i, p in enumerate(cut):
        rc[i] = V6_CUT_TOP_R if p[1] > 100 else V6_CUT_BOTTOM_R
    new_ext = Polygon(_v6_round(ext, re_))
    new_cut = Polygon(_v6_round(cut, rc, n=48))
    return new_ext, [new_cut]
