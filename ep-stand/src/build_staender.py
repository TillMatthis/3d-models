#!/usr/bin/env python3
"""Erzeugt die SolidCraft-Skripte (JSON) fuer Waenge L/R, Strebe, Testcoupons und die Montage-Vorschau."""
import json, math, sys
from pathlib import Path
from shapely.geometry import box, Polygon
from geometry import *
from rounding import cheek_rounding, strut_rounding, strut_rounding_v6

OUT = Path(__file__).parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def sketch_cmds(name, plane, loops, circles=(), slots=(), slot_w=PEG_D):
    c = [{"command": "sketch.create", "params": {**plane, "name": name}}]
    for pts in loops:
        c.append({"command": "sketch.line", "params": {"points": rnd(pts), "closed": True}})
    for (cx, cy, dia) in circles:
        c.append({"command": "sketch.circle.center", "params": {"center": [round(cx, 4), round(cy, 4)], "diameter": dia}})
    for (p0, p1) in slots:
        c.append({"command": "sketch.slot.center_to_center", "params": {"p0": rnd([p0])[0], "p1": rnd([p1])[0], "width": slot_w}})
    c.append({"command": "sketch.finish", "params": {}})
    return c

def cheek_commands(side, frame=None, prefix=""):
    """side 'R' oder 'L'. Druckkoordinaten: px = sigma*x, py = z, Pz = 0 an der Aussenseite (Druckbett)."""
    sig = 1.0 if side == "R" else -1.0
    tf = lambda p: (sig * p[0], p[1])
    def plane(off=0.0):
        if frame is None:
            d = {"plane": "XY"}
            if off:
                d["offset"] = off
            return d
        yo = frame["y_outer"]
        # Normale zeigt nach innen (Dicke waechst in Druck-z)
        return {"plane": {"origin": [0, yo, 0], "x_dir": [sig, 0, 0], "y_dir": [0, 0, 1]}, "offset": off}
    _sh = cheek_outline().simplify(1e-6); ext, holes = Polygon(_sh.exterior).simplify(1e-6), [Polygon(r) for r in _sh.interiors]   # v6: scharfe Kontur, Ecken danach per solid.fillet (echte Boegen)
    ext2 = ext   # Gummifuss-Taschen sind jetzt runde Sackloecher von unten (siehe unten), kein Ausschnitt im Profil
    loops = [[tf(p) for p in list(ext2.exterior.coords)[:-1]]]
    for h in holes:
        loops.append([tf(p) for p in list(h.exterior.coords)[:-1]])
    circles = []; slots = []
    for (s, d, kind, dist) in peg_holes():
        x, z = P(s, d)
        if kind == "round":
            circles.append((tf((x, z))[0], z, PEG_D))
        else:
            p0 = P(s - SLOT_EXTRA / 2, d); p1 = P(s + SLOT_EXTRA / 2, d)
            slots.append((tf(p0), tf(p1)))
    nm = f"{prefix}Wange{side}"
    cmds = []
    sk = sketch_cmds(f"{nm}_Profil", plane(), loops, circles, slots)
    # plane may be dict with nested dict -> pass through
    cmds += sk[:-1]
    if frame is None:
        cmds += profile_fillets_v6(nm)
    cmds.append(sk[-1])
    cmds.append({"command": "solid.extrude", "params": {"distance": CHEEK_T, "operation": "new", "body_name": nm, "name": f"{nm}_Basis"}})
    # Fusspad: der ganze Fuss (z <= FOOT_TOP = 24) wird NACH AUSSEN um PAD_T dicker -> 13 mm gleichmaessig
    # von x = -200 bis zum vorderen Fussende. Die Innenseite bleibt die Wangenebene (am Geraet), daher kein
    # Kontakt mit dem Geraet. Das Peg-Band (8 mm) bleibt unveraendert.
    foot = Polygon(ext2.exterior).intersection(box(-400, Z_BOT, 400, FOOT_TOP))
    # (Peg-Loecher werden danach noch einmal durch die ganze Dicke geschnitten, s. u.)
    fps = [foot] if foot.geom_type == "Polygon" else [g for g in foot.geoms if g.geom_type == "Polygon"]
    _pad = sketch_cmds(f"{nm}_Fusspad", plane(0.0), [[tf(p) for p in list(pp.exterior.coords)[:-1]] for pp in fps]
                        + [[tf(p) for p in list(r.coords)[:-1]] for pp in fps for r in pp.interiors])
    cmds += _pad[:-1]
    if frame is None:
        # v6: hinteres Fussende auch im Fusspad runden (oben R8, unten R4), Linien l1 = hintere senkrechte Kante
        cmds.append({"command": "sketch.fillet", "params": {"a": "l1", "b": "l2", "radius": 8}})
        cmds.append({"command": "sketch.fillet", "params": {"a": "l5", "b": "l1", "radius": 4.0}})
    cmds.append(_pad[-1])
    cmds.append({"command": "solid.extrude", "params": {"distance": PAD_T, "direction": "negative", "operation": "join", "targets": [nm], "name": f"{nm}_FusspadJoin"}})
    # Peg-Loecher erneut schneiden: durch Basis (8) und Fusspad aussen (5), damit sie durchgehend bleiben.
    pc, ps = [], []
    for (s_, d_, kind, dist) in peg_holes():
        if kind == "round":
            x, z = P(s_, d_); pc.append((tf((x, z))[0], z, PEG_D))
        else:
            ps.append((tf(P(s_ - SLOT_EXTRA / 2, d_)), tf(P(s_ + SLOT_EXTRA / 2, d_))))
    cmds += sketch_cmds(f"{nm}_PegDurch", plane(-PAD_T - 1.0), [], pc, ps)
    cmds.append({"command": "solid.extrude", "params": {"distance": CHEEK_T + PAD_T + 2.0, "operation": "cut", "targets": [nm], "name": f"{nm}_PegDurchCut"}})
    # v5: Senkung auf der Aussenseite (pz = 0) fuer die Rastlippe des 2L-Technic-/EP-Pegs.
    # Schnitt von pz = 0 um CBORE_DEPTH nach innen (+pz). Aussenseite = Oberseite im Druck -> kein Ueberhang.
    cc, cs = [], []
    for (s_, d_, kind, dist) in peg_holes():
        if kind == "round":
            x, z = P(s_, d_); cc.append((tf((x, z))[0], z, CBORE_D))
        else:
            cs.append((tf(P(s_ - SLOT_EXTRA / 2, d_)), tf(P(s_ + SLOT_EXTRA / 2, d_))))
    cmds += sketch_cmds(f"{nm}_Senkung", plane(0.0), [], cc, cs, slot_w=CBORE_D)
    cmds.append({"command": "solid.extrude", "params": {"distance": CBORE_DEPTH, "operation": "cut", "targets": [nm], "name": f"{nm}_SenkungCut"}})
    # Strebenschlitz (Sackschlitz, Trichter oben): von der Innenseite (Pz = CHEEK_T) nach aussen, Tiefe 10
    xc = sig * X_S
    w = GROOVE_W / 2; f = FUNNEL
    g = [(xc - w, GROOVE_BOTTOM), (xc + w, GROOVE_BOTTOM), (xc + w, FOOT_TOP - f), (xc + w + f, FOOT_TOP), (xc + w + f, FOOT_TOP + 2),
         (xc - w - f, FOOT_TOP + 2), (xc - w - f, FOOT_TOP), (xc - w, FOOT_TOP - f)]
    cmds += sketch_cmds(f"{nm}_Schlitz", plane(CHEEK_T), [g])
    cmds.append({"command": "solid.extrude", "params": {"distance": GROOVE_DEPTH, "direction": "negative", "operation": "cut", "targets": [nm], "name": f"{nm}_SchlitzCut"}})
    # Runde Gummifuss-Taschen: Skizze auf der Fussunterseite, Schnitt 1,0 nach oben.
    # Unterseiten-Ebene: Skizze x = sigma*x, Skizze y = -Dicke (von aussen); Normale zeigt nach unten,
    # daher Schnitt mit direction negative (nach oben ins Teil).
    if frame is None:
        bplane = {"plane": {"origin": [0, 0, 0], "x_dir": [sig, 0, 0], "y_dir": [0, 0, -1]}}
    else:
        yo = frame["y_outer"]
        bplane = {"plane": {"origin": [0, yo, 0], "x_dir": [sig, 0, 0], "y_dir": [0, sig, 0]}}
    cmds.append({"command": "sketch.create", "params": {**bplane, "name": f"{nm}_Gummi"}})
    for cx, tc in rubber_pockets():
        # Druck-Wange links ist in x gespiegelt (x_dir = [-1,0,0] hebt tf = -x auf) -> Skizzen-x = cx.
        # Montage: beide Wangen ungespiegelt in x -> Skizzen-x = sig*cx.
        sx = cx if frame is None else sig * cx
        cmds.append({"command": "sketch.circle.center", "params": {"center": [round(sx, 4), round(-tc, 4)], "diameter": RUBBER_D}})
    cmds.append({"command": "sketch.finish", "params": {}})
    cut = {"distance": RUBBER_DEPTH, "operation": "cut", "targets": [nm], "name": f"{nm}_GummiCut"}
    if sig < 0 and frame is None:
        cut["direction"] = "negative"   # linke Druck-Wange: Ebenennormale zeigt nach unten
    cmds.append({"command": "solid.extrude", "params": cut})
    # v5: Fase 0,5 x 45 an den Peg-Loechern auf der Innenseite (pz = CHEEK_T = 8, Druckbettseite).
    picks = []
    for (s_, d_, kind, dist) in peg_holes():
        if kind == "round":
            x, z = P(s_, d_ + PEG_D / 2)
            picks.append(tf((x, z)))
        else:
            for sgn in (1, -1):
                xm, zm = P(s_, d_)
                # Mitte der geraden Langloch-Seiten (quer zur Geraeterichtung versetzt um PEG_D/2)
                picks.append(tf((xm + sgn * N[0] * PEG_D / 2, zm + sgn * N[1] * PEG_D / 2)))
    if frame is None:
        edges = [[round(p[0], 3), round(p[1], 3), CHEEK_T] for p in picks]
    else:
        yo = frame["y_outer"]
        # Montage: y = yo - sig*pz, pz = CHEEK_T
        edges = [[round(p[0], 3), round(yo - sig * CHEEK_T, 3), round(p[1], 3)] for p in picks]
    cmds.append({"command": "solid.chamfer", "params": {"edges": edges, "distance": INNER_CH, "name": f"{nm}_PegInnenfase", "body": nm}})
    if frame is None:
        cmds += cheek_rounding_v6(side, nm)
    else:
        cmds += cheek_rounding(side, frame, nm)
    return cmds, nm

def cheek_rounding_v6(side, nm):
    """v6 Druck-Wangen: Profil-Ecken per sketch.fillet (in cheek_commands eingefuegt), Kanten ueber die Dicke:
    Ausschnittkanten R1 beidseitig, Aussenkanten der Aussenseite R1, Fussoberkante aussen R1, hinteres Fussende R1,
    Frontkante aussen R1 (Schnittwerkzeug wie v5), Bettkanten (Innenseite) Fase 0.8 wie v5."""
    sig = 1.0 if side == "R" else -1.0
    tmpl = cheek_rounding(side, None, nm)          # liefert v5-Rundung inkl. gespiegelter FrontRound-Schnitte
    names = [c["params"].get("name", "") for c in tmpl]
    i_front = [i for i, c in enumerate(tmpl) if c["command"] == "sketch.create" and names[i].endswith("FrontRound")][0]
    i_ledge = [i for i, c in enumerate(tmpl) if c["command"] == "sketch.create" and names[i].endswith("LedgeRound")][0]
    front = tmpl[i_front:i_ledge]
    bed = [c for c in tmpl if c["params"].get("name", "").endswith("BettFase")]
    def fil(pt, r, name, **kw):
        return {"command": "solid.fillet", "params": {"edges": [[round(sig * pt[0], 3), pt[1], pt[2]]], "radius": r,
                "name": f"{nm}_{name}", "body": nm, **kw}}
    out = []
    out.append(fil((-48.083, 96.798, 0.0), 1.0, "AusschnittAussenR1"))
    out.append(fil((-64.665, 18.0, 8.0), 1.0, "AusschnittInnenR1"))
    out.append(fil((-101.19, 18.0, -5.0), 1.0, "FussOberAussenR1"))
    out += front
    out.append(fil((-121.186, 21.081, 0.0), 1.0, "AussenHintenR1"))
    out.append(fil((-89.602, 234.262, 0.0), 1.0, "OberkanteR1", tangent_chain=False))
    # v6: hintere senkrechte Fusskante aussen wird schon von FussOberAussenR1 (Tangentenkette ueber die R8/R4-Boegen) mit R1 gerundet
    out += bed
    return out

def profile_fillets_v6(nm):
    # Linien-Ids des Profils: l8..l10 Ausschnitt, l1..l7 Aussenkontur (siehe sketch.inspect)
    return [
        {"command": "sketch.fillet", "params": {"a": "l9", "b": "l10", "radius": 10}},
        {"command": "sketch.fillet", "params": {"a": "l8", "b": "l9", "radius": 20}},
        {"command": "sketch.fillet", "params": {"a": "l10", "b": "l8", "radius": 20}},
        {"command": "sketch.fillet", "params": {"a": "l2", "b": "l3", "radius": 8}},
        {"command": "sketch.fillet", "params": {"a": "l1", "b": "l2", "radius": 4.0}},
        {"command": "sketch.fillet", "params": {"a": "l4", "b": "l5", "radius": 8}},
        {"command": "sketch.fillet", "params": {"a": "l3", "b": "l4", "radius": 10}},
    ]

def strut_polygon(shoulder=SHOULDER, interf=FORK_INTERF):
    outer, inner, Hw = fork_polygon(interf)
    r_up = [(STR_W / 2, shoulder)] + [(a, shoulder + t) for (a, t) in outer] + [(a, shoulder + t) for (a, t) in inner]
    up_full = r_up + [(-a, b) for (a, b) in reversed(r_up)]
    lower = [(a, -b) for (a, b) in reversed(up_full)]
    return dedupe(up_full + lower)

def dedupe(pts, tol=1e-6):
    out = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > tol:
            out.append(p)
    if len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= tol:
        out.pop()
    return out

def strut_commands(frame=None, interf=FORK_INTERF, name="Strebe", shoulder=SHOULDER):
    poly = strut_polygon(shoulder, interf)
    if frame is None:
        plane = {"plane": "XY"}
    else:
        plane = {"plane": {"origin": [X_S, 0, Z_BOT], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}}
    cmds = sketch_cmds(f"{name}_Profil", plane, [poly])
    cmds.append({"command": "solid.extrude", "params": {"distance": STR_T, "operation": "new", "body_name": name, "name": f"{name}_Basis"}})
    # Zapfen unten kuerzen: unterhalb von z = GROOVE_BOTTOM + TENON_CLEAR die Zapfen (jenseits der Schultern) wegschneiden.
    # Gedruckt wird die Strebe mit der Oberseite auf dem Bett -> kein Ueberhang.
    zt = GROOVE_BOTTOM + TENON_CLEAR
    for sgn, lab in ((1, "oben"), (-1, "unten")):
        y0, y1 = sorted([sgn * shoulder, sgn * (shoulder + TENON_L + 3)])
        cmds.append({"command": "sketch.create", "params": {**plane, "name": f"{name}_ZapfenKurz_{lab}"}})
        cmds.append({"command": "sketch.line", "params": {"points": rnd([(-STR_W, y0), (STR_W, y0), (STR_W, y1), (-STR_W, y1)]), "closed": True}})
        cmds.append({"command": "sketch.finish", "params": {}})
        cmds.append({"command": "solid.extrude", "params": {"distance": zt, "operation": "cut", "targets": [name], "name": f"{name}_ZapfenKurzCut_{lab}"}})
    if frame is None:
        cmds += strut_rounding_v6(name, shoulder)
    else:
        cmds += strut_rounding(name, shoulder, x_off=X_S)
    return cmds

def outer_pts(outer, base, sgn):
    return [(a, base + t) for (a, t) in outer]
def inner_pts(inner, base, sgn):
    return [(a, base + t) for (a, t) in inner]

def write(name, cmds, extra=None):
    p = OUT / f"{name}.json"
    p.write_text(json.dumps({"commands": cmds}, indent=1) + "\n")
    print("wrote", p, len(cmds), "steps")

if __name__ == "__main__":
    which = sys.argv[1:] or ["wange_r"]
    if "wange_r" in which:
        c, nm = cheek_commands("R"); write("wange_rechts", c)
    if "wange_l" in which:
        c, nm = cheek_commands("L"); write("wange_links", c)
    if "strebe" in which:
        write("strebe", strut_commands())

def assembly_commands(with_pegs=True):
    cmds = []
    # Geraetedummy 240 x 176 x 16 in Position (70 deg)
    dev = [P(0, 0), P(240, 0), P(240, 16), P(0, 16)]
    cmds += sketch_cmds("Dummy_Profil", {"plane": {"origin": [0, DEV_W / 2, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}}, [dev])
    cmds.append({"command": "solid.extrude", "params": {"distance": DEV_W, "operation": "new", "body_name": "Geraet", "name": "Dummy"}})
    for side, yo in (("R", DEV_W / 2 + CHEEK_T), ("L", -(DEV_W / 2 + CHEEK_T))):
        c, nm = cheek_commands(side, frame={"y_outer": yo}, prefix="")
        cmds += c
    cmds += strut_commands(frame="world")
    if with_pegs:
        k = 0
        for side, yo, ax in (("R", DEV_W / 2 + CHEEK_T, [0, -1, 0]), ("L", -(DEV_W / 2 + CHEEK_T), [0, 1, 0])):
            for (s, d, kind, dist) in peg_holes():
                x, z = P(s, d)
                k += 1
                cmds.append({"command": "solid.cylinder", "params": {"diameter": 4.8, "height": 16, "base": [round(x, 4), yo, round(z, 4)], "axis": ax, "operation": "new", "body_name": f"Peg{k}", "name": f"Peg{k}"}})
    cols = {"Geraet": "#d9dcdf", "WangeR": "#e8742a", "WangeL": "#e8742a", "Strebe": "#2b2f36"}
    for b, c in cols.items():
        cmds.append({"command": "appearance.assign", "params": {"bodies": [b], "color": c}})
    if with_pegs:
        cmds.append({"command": "appearance.assign", "params": {"bodies": [f"Peg{i}" for i in range(1, 9)], "color": "#9aa0a6"}})
    return cmds

if __name__ == "__main__" and "assembly" in sys.argv[1:]:
    write("montage_vorschau", assembly_commands())

def coupon_block_commands():
    widths = [(-30.0, 7.8, "7.8"), (0.0, 8.0, "8.0"), (30.0, 8.2, "8.2")]
    PL_W, PL_H, PL_T = 92.0, FOOT_H, CHEEK_T + PAD_T   # Blockhoehe = Fusshoehe 24
    cmds = sketch_cmds("Block_Profil", {"plane": "XY"}, [[(-PL_W/2, 0), (PL_W/2, 0), (PL_W/2, PL_H), (-PL_W/2, PL_H)]])
    cmds.append({"command": "solid.extrude", "params": {"distance": PL_T, "operation": "new", "body_name": "SchlitzBlock", "name": "Block"}})
    for xc, gw, lab in widths:
        w = gw / 2; f = FUNNEL; top = PL_H; bot = FLOOR_T   # Sackschlitz mit Boden FLOOR_T (wie in der Wange)
        poly = [(xc - w, bot), (xc + w, bot), (xc + w, top - f), (xc + w + f, top), (xc + w + f, top + 2), (xc - w - f, top + 2), (xc - w - f, top), (xc - w, top - f)]
        cmds += sketch_cmds(f"Schlitz_{lab}", {"plane": "XY", "offset": PL_T}, [poly])
        cmds.append({"command": "solid.extrude", "params": {"distance": GROOVE_DEPTH, "direction": "negative", "operation": "cut", "targets": ["SchlitzBlock"], "name": f"Cut_{lab}"}})
    for xc, gw, lab in widths:
        lx = xc + 11.0
        cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": PL_T, "name": f"Label_{lab}"}})
        cmds.append({"command": "sketch.text", "params": {"text": lab, "at": [lx, PL_H / 2], "height": 3.0, "font": FONT, "align": "center", "vertical_align": "middle"}})
        cmds.append({"command": "sketch.finish", "params": {}})
        cmds.append({"command": "solid.emboss", "params": {"sketch": f"Label_{lab}", "depth": 0.4, "mode": "deboss", "face": [lx, PL_H / 2, PL_T], "name": f"Beschriftung_{lab}"}})
    return cmds

def coupon_fork_commands(interf=FORK_INTERF):
    outer, inner, Hw = fork_polygon(interf)
    up = [(STR_W / 2, 0.0)] + [(a, t) for (a, t) in outer] + [(a, t) for (a, t) in inner]
    # obere Haelfte (rechts -> links) und Rueckwand
    poly = dedupe([(STR_W / 2, -36.0)] + up + [(-a, b) for (a, b) in reversed(up)] + [(-STR_W / 2, -36.0)])
    cmds = sketch_cmds("Gabel_Profil", {"plane": "XY"}, [poly])
    cmds.append({"command": "solid.extrude", "params": {"distance": STR_T, "operation": "new", "body_name": "GabelStueck", "name": "Gabel"}})
    zt = GROOVE_BOTTOM + TENON_CLEAR
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "name": "Gabel_ZapfenKurz"}})
    cmds.append({"command": "sketch.line", "params": {"points": rnd([(-STR_W, 0.0), (STR_W, 0.0), (STR_W, TENON_L + 3), (-STR_W, TENON_L + 3)]), "closed": True}})
    cmds.append({"command": "sketch.finish", "params": {}})
    cmds.append({"command": "solid.extrude", "params": {"distance": zt, "operation": "cut", "targets": ["GabelStueck"], "name": "Gabel_ZapfenKurzCut"}})
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": STR_T, "name": "Labels"}})
    cmds.append({"command": "sketch.text", "params": {"text": f"{GROOVE_W+interf:.2f}", "at": [0, -26.0], "height": 3.2, "font": FONT, "align": "center", "vertical_align": "middle"}})
    cmds.append({"command": "sketch.finish", "params": {}})
    cmds.append({"command": "solid.emboss", "params": {"sketch": "Labels", "depth": 0.4, "mode": "deboss", "face": [0, -26.0, STR_T], "name": "Beschriftung"}})
    return cmds

if __name__ == "__main__" and "all" in sys.argv[1:]:
    c, _ = cheek_commands("R"); write("wange_rechts", c)
    c, _ = cheek_commands("L"); write("wange_links", c)
    write("strebe", strut_commands())
    write("strebe_sidekick", strut_commands(name="StrebeSidekick", shoulder=SHOULDER_SIDEKICK))
    # Coupons liegen in test/ (nicht Teil des finalen Pakets): write("coupon_schlitzblock", ...)
    # write("coupon_gabel", ...)
    write("montage_vorschau", assembly_commands())
