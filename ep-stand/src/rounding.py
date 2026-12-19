"""Kantenrundungen (Till: nur kleine Radien R0.8-1.0, kein R2).
Wange (Druckkoordinaten px = sigma*x, py = Hoehe z, pz = Dicke; pz=0 Aussenseite Wange, pz=-5 Aussenseite Fusspad, pz=8 Innenseite/Druckbett):
  - Aussenkanten (Handkontakt): Verrundung R0.9 (Kernel), vordere Aussenkante oberhalb des Fusses per Schnitt-Werkzeug R1.0
    (Kernel-Verrundung scheitert dort), konkave Stufe Fussoberseite/Wangenseite per Wulst R0.9.
  - Druckbett-Kanten (Innenseite pz=8): 45-Grad-Fase 0.8.
  - Unterkanten (Tisch): bleiben scharf.
  - Die beiden Profil-Ecken der Oberkante (I/O-Ebene s=240) bleiben scharf, damit die Oberkante bis in die Ecken buendig bleibt.
Strebe (Druck: Oberseite z=18 auf dem Bett): Oberkanten Fase 0.8, senkrechte Aussenkanten an den Schultern R0.9, Unterkanten scharf.
"""
import copy, json
from pathlib import Path

HERE = Path(__file__).parent
R_OUT = 0.9
BED_CH = 0.8

def _cheek_template():
    return json.load(open(HERE / "rounding_cheek_template.json"))

def _pt(p, sig, yo, asm, sx=None):
    px, py, pz = p
    if asm:
        return [round(sx * px, 5), round(yo - sig * pz, 5), round(py, 5)]
    return [round(sx * px, 5), round(py, 5), round(pz, 5)]

def _vec(v, sig, yo, asm, sx=None):
    vx, vy, vz = v
    if asm:
        return [round(sx * vx, 9), round(-sig * vz, 9), round(vy, 9)]
    return [round(sx * vx, 9), round(vy, 9), round(vz, 9)]

def self_trim(out, c):
    # gehoert die Linie zu einer T1/T2/T3-Beschnittskizze (letzte sketch.create davor)?
    for prev in reversed(out):
        if prev["command"] == "sketch.create":
            return prev["params"].get("name", "").split("_")[-1] in ("T1", "T2", "T3")
    return False

def cheek_rounding(side, frame=None, nm=None):
    sig = 1.0 if side == "R" else -1.0
    yo = 0.0 if frame is None else frame["y_outer"]
    nm = nm or f"Wange{side}"
    asm = frame is not None
    # Montage: die Ebenen-x-Richtung der linken Wange ist bereits [-1,0,0] UND die Skizzenpunkte sind gespiegelt
    # -> die linke Montage-Wange ist in x NICHT gespiegelt. Nur die linke Druck-Wange ist gespiegelt.
    sx = sig if not asm else 1.0
    out = []
    for c in _cheek_template():
        c = copy.deepcopy(c)
        p = c["params"]
        if "edges" in p:
            p["edges"] = [_pt(e, sig, yo, asm, sx) for e in p["edges"]]
        if "plane" in p and isinstance(p["plane"], dict):
            pl = p["plane"]
            o = pl["origin"]
            pl["origin"] = _pt(o, sig, yo, asm, sx)
            pl["x_dir"] = _vec(pl["x_dir"], sig, yo, asm, sx)
            pl["y_dir"] = _vec(pl["y_dir"], sig, yo, asm, sx)
        nm_ = p.get("name", "")
        if sig < 0 and c["command"] == "solid.extrude" and nm_.endswith("FrontRoundCut"):
            p["direction"] = "negative"   # gespiegelte linke Druck-Wange: Ebenennormale zeigt nach unten
        if sx < 0 and c["command"] == "sketch.create" and nm_.split("_")[-1] in ("T1", "T2", "T3"):
            # Beschnitt-Rechtecke sind in Welt-x definiert: Skizzen-x nicht spiegeln
            p["plane"]["x_dir"] = [abs(v) if k == 0 else v for k, v in enumerate(p["plane"]["x_dir"])]
        if sx < 0 and c["command"] == "sketch.line" and self_trim(out, c):
            p["points"] = [[-q[0], q[1]] for q in p["points"]]
        for key in ("body", "body_name", "target"):
            if key in p and str(p[key]).startswith("Wange"):
                p[key] = nm
        for key in ("targets", "tools"):
            if key in p:
                p[key] = [nm if t.startswith("Wange") else t for t in p[key]]
        if "name" in p:
            p["name"] = f"{nm}_{p['name']}"
        out.append(c)
    return out

def strut_rounding(name="Strebe", shoulder=87.7, x_off=0.0):
    dy = shoulder - 87.7
    tmpl = [
        {"command": "solid.chamfer", "params": {"edges": [[7, 0, 18], [-7, 0, 18], [0.75, 85.5, 18], [-0.75, 85.5, 18], [0.75, -85.5, 18], [-0.75, -85.5, 18],
            [5.56, 87.7, 18], [-5.56, 87.7, 18], [5.56, -87.7, 18], [-5.56, -87.7, 18], [2.19, 97.3, 18], [-2.19, 97.3, 18], [2.19, -97.3, 18], [-2.19, -97.3, 18]],
            "distance": BED_CH, "name": "BettFase", "body": name}},
        {"command": "solid.fillet", "params": {"edges": [[7, -87.7, 9], [7, 87.7, 9], [-7, -87.7, 9], [-7, 87.7, 9]], "radius": R_OUT, "name": "AussenR09", "body": name}},
    ]
    for c in tmpl:
        for e in c["params"]["edges"]:
            if e[1] > 1: e[1] = round(e[1] + dy, 4)
            elif e[1] < -1: e[1] = round(e[1] - dy, 4)
        for e in c["params"]["edges"]:
            e[0] = round(e[0] + x_off, 4)
    return tmpl

def strut_rounding_v6(name="Strebe", shoulder=87.7, x_off=0.0):
    """v6: wie v5, zusaetzlich die beiden unteren Laengskanten (Tischseite, sichtbar) R1.5.
    Die Zapfen sind nur 8.25 breit (|x| <= 4.125), die Rundung an |x| = 7 beruehrt keine Passflaeche."""
    out = strut_rounding(name, shoulder, x_off)
    out.append({"command": "solid.fillet", "params": {"edges": [[round(7.0 + x_off, 4), 0, 0.0], [round(-7.0 + x_off, 4), 0, 0.0]],
                "radius": 1.5, "name": "UnterkantenR15", "body": name}})
    return out
