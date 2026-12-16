"""Don't press button case, Gift 3/24. Parametric, manifold3d.

Run:  python case.py   -> STLs, the .3mf plates, assembled STLs, self-checks in ./out/

Coordinates: x right (looking at the front), y back, z up. Right handed, z = 0 is the desk. mm.
Every number that describes a bought part is tagged:
  [DS]  maker's published drawing (Cherry MX datasheet; Tower Pro SG90 datasheet)
  [TYP] the usual size of this generic module as sellers publish it. NOT measured on his unit
  [EST] ESTIMATE, no source. The fit-test plate and trimmable features exist because of these
"""
import json, math, os, zipfile
import numpy as np
import trimesh
import manifold3d as m3
from manifold3d import Manifold as M, CrossSection as CS, JoinType

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

# ---------- bought parts ----------
MX_CUT = 14.0                  # [DS] Cherry MX plate cutout
MX_PLATE = 1.5                 # [DS] plate thickness the clips expect
MX_HOUSING = 15.6              # [DS] housing width
MX_STEM_TOP = 10.2             # [EST] plate top to stem top (blue switches are unbranded/unknown)
MX_TRAVEL = 4.0                # [DS]
MX_CROSS_L, MX_CROSS_W = 4.2, 1.35   # [DS] 4.1 x 1.17/1.35 stem, plus print clearance [EST]
SV_W, SV_L, SV_H = 12.2, 22.8, 22.7  # [DS] SG90 body: width, length, height to top of case
SV_FLANGE_FROM_TOP = 6.8             # [DS] approx, 22.7 - 15.9
SV_FLANGE_L = 32.3                   # [DS]
SV_SCREW = 27.6                      # [TYP] flange hole spacing
SV_SHAFT_OFF = 5.9                   # [TYP] shaft centre from the near end of the body
OL_PCB = (27.3, 27.8)                # [TYP] 0.96" SSD1306 4-pin module
OL_GLASS = (26.9, 19.4)              # [TYP]
OL_GLASS_T = 1.6                     # [EST]
OL_VIEW = (24.0, 13.0)               # [TYP] 21.74 x 10.86 active area + margin
OL_VIEW_DV = 2.0                     # [EST] view centre above PCB centre
ESP = (51.6, 28.4)                   # [TYP] 30-pin ESP32 devkit, USB-C
BB = (47.0, 35.0)                    # [TYP] 170-point mini breadboard
HORN_L, HORN_W0, HORN_W1 = 16.5, 7.4, 4.6   # [EST] single-arm horn from the SG90 bag

# ---------- case ----------
W, D, H = 116.0, 112.0, 56.0
WALL = 2.4
LIP_Z, SLOPE_Y = 8.0, 34.0
R = 10.0
DECK = H - WALL
BTN = (0.0, 72.0)
CUP_R, CUP_IN_R = 26.0, 23.4
FLARE = 4.0
RIM_H = 2.0
PLATE_TOP = H - 15.5
CAP_R = CUP_IN_R - 0.4
CAP_TOP = H + 10.0
BASE_T = 2.4
SV_X = 36.0
SV_Z0 = 8.0
SHAFT_Z = SV_Z0 + SV_L - SV_SHAFT_OFF
SV_TOP_Y = D - WALL - 0.5
TOWER_Y0 = SV_TOP_Y - SV_FLANGE_FROM_TOP
TOWER_T = 3.4
ESP_X0, ESP_Y0 = -54.3, 58.0
ESP_Z0 = BASE_T + 5.0
USB_Y = ESP_Y0 + ESP[1] / 2
ARM = 58.0
SIGN = (44.0, 28.0)


def rect(x0, x1, y0, y1):
    return CS.square((x1 - x0, y1 - y0)).translate((x0, y0))

def rrect(x0, x1, y0, y1, r):
    return rect(x0 + r, x1 - r, y0 + r, y1 - r).offset(r, JoinType.Round, 2.0, 96)

def circle(r, x=0, y=0, n=128):
    return CS.circle(r, n).translate((x, y))

def prism(cs, z0, z1):
    return cs.extrude(z1 - z0).translate((0, 0, z0))

def box(x0, x1, y0, y1, z0, z1):
    return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))

def cyl(r, z0, z1, x=0, y=0, r2=None, n=128):
    return M.cylinder(z1 - z0, r, r if r2 is None else r2, n).translate((x, y, z0))

def cyl_y(r, y0, y1, x, z, n=64):
    return M.cylinder(y1 - y0, r, r, n).rotate((-90, 0, 0)).translate((x, y0, z))

def prism_x(cs_yz, x0, x1):
    """polygon given in (y, z), extruded along x"""
    return cs_yz.extrude(x1 - x0).rotate((90, 0, 90)).translate((x0, 0, 0))

def text_cs(s, size):
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    f = os.path.expanduser("~/Library/Fonts/Poppins-Bold.ttf")
    fp = FontProperties(fname=f) if os.path.exists(f) else FontProperties(family="DejaVu Sans", weight="bold")
    cs = CS()
    for p in [np.asarray(p) for p in TextPath((0, 0), s, size=size, prop=fp).to_polygons() if len(p) > 2]:
        g = CS([p.tolist()])
        if g.area() < 1e-6:
            g = CS([p[::-1].tolist()])
        cs = (cs - g) + (g - cs)
    x0, y0, x1, y1 = cs.bounds()
    return cs.translate((-(x0 + x1) / 2, -(y0 + y1) / 2))


profile = CS([[(0, 0), (D, 0), (D, H), (SLOPE_Y, H), (0, LIP_Z)]])
inner_profile = (profile + rect(0, D, -20, 1)).offset(-WALL, JoinType.Miter, 4.0)
foot = rrect(-W / 2, W / 2, 0, D, R)
foot_in = rrect(-W / 2 + WALL, W / 2 - WALL, WALL, D - WALL, R - WALL)
cavity = prism_x(inner_profile, -W, W) ^ prism(foot_in, -5, H - WALL)

# slope frame: u = x, v = up the slope, w = out of the face
ANG = math.degrees(math.atan2(H - LIP_Z, SLOPE_Y))
SL = math.hypot(SLOPE_Y, H - LIP_Z)
OL_V = SL * 0.52


def on_slope(man):
    """from (u, v, w) with w = 0 on the outer face to world"""
    return man.rotate((ANG, 0, 0)).translate((0, 0, LIP_Z))


def shell():
    s = (prism_x(profile, -W, W) ^ prism(foot, 0, H)) - cavity
    # seat for the button cup: thickened deck + 45 degree countersink
    s += cyl(CUP_R + FLARE + 2.5, H - FLARE - 0.8, DECK + 0.01, *BTN) ^ prism(foot_in, 0, H)
    s -= cyl(CUP_R + 0.2, 0, H + 1, *BTN)
    s -= cyl(CUP_R + 0.2, H - FLARE, H + 0.01, *BTN, r2=CUP_R + FLARE + 0.2)
    # OLED: locating corners inside, window through
    px, pv = OL_PCB[0] / 2 + 0.4, OL_PCB[1] / 2 + 0.4
    fence = box(-px - 1.6, px + 1.6, OL_V - OL_VIEW_DV - pv - 1.6, OL_V - OL_VIEW_DV + pv + 1.6, -WALL - 3.5, -WALL + 0.01)
    fence -= box(-px, px, OL_V - OL_VIEW_DV - pv, OL_V - OL_VIEW_DV + pv, -10, 1)
    fence -= box(-px + 4, px - 4, -100, 200, -10, 1)                      # open mid top/bottom (header)
    fence -= box(-100, 100, OL_V - OL_VIEW_DV - pv + 4, OL_V - OL_VIEW_DV + pv - 4, -10, 1)
    s += on_slope(fence)
    gx, gv = OL_GLASS[0] / 2 + 0.4, OL_GLASS[1] / 2 + 0.5
    s -= on_slope(box(-gx, gx, OL_V - gv, OL_V + gv, -WALL - 1, -WALL + OL_GLASS_T))
    vx, vv = OL_VIEW[0] / 2, OL_VIEW[1] / 2
    win = M.batch_hull([box(-vx, vx, OL_V - vv, OL_V + vv, -0.82, -0.8),
                        box(-vx - 1.2, vx + 1.2, OL_V - vv - 1.2, OL_V + vv + 1.2, 0.3, 0.32)])
    s -= on_slope(win + box(-vx, vx, OL_V - vv, OL_V + vv, -WALL - 1, 0))
    # USB-C notch, left wall, open to the bottom so the shell drops over the base
    s -= box(-W, -W / 2 + WALL + 1, USB_Y - 7.25, USB_Y + 7.25, -1, ESP_Z0 + 3.6)
    # servo shaft slot, back wall, open to the bottom
    s -= box(SV_X - 8, SV_X + 8, D - WALL - 1, D + 1, -1, SHAFT_Z)
    s -= cyl_y(8, D - WALL - 1, D + 1, SV_X, SHAFT_Z)
    # sound slots, right wall
    for i in range(5):
        y = 46 + i * 5.5
        s -= box(W / 2 - WALL - 1, W, y, y + 2, 16, 34)
    # groove the base clicks into
    g = foot_in.offset(0.45, JoinType.Round) - foot_in.offset(-1, JoinType.Round)
    s -= prism(g, 5.0, 6.4)
    return s


def base():
    plate = foot_in.offset(-0.25, JoinType.Round)
    b = prism(plate, 0, BASE_T)
    lip = plate - plate.offset(-1.6, JoinType.Round)
    keep = rect(-W, W, 16, 50) + rect(-W, W, 92, D - 14) + rect(-30, 20, D - 14, D)
    b += prism(lip ^ keep, 0, 7.0)
    bead = plate.offset(0.3, JoinType.Round) - plate.offset(-0.5, JoinType.Round)
    b += prism(bead ^ keep, 5.25, 6.15)
    # ESP32 cradle: four corners, component side down, pins up
    x0, y0 = ESP_X0, ESP_Y0
    x1, y1 = x0 + ESP[0], y0 + ESP[1]
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        blk = box(*sorted((cx - sx * 1.6, cx + sx * 2.2)), *sorted((cy - sy * 1.6, cy + sy * 2.2)), 0, ESP_Z0 + 3.0)
        blk -= box(*sorted((cx - sx * 0.3, cx + sx * 10)), *sorted((cy - sy * 0.3, cy + sy * 10)), ESP_Z0, 99)
        b += blk ^ prism(plate, 0, 99)
    # breadboard outline, shallow
    b -= prism(rrect(-BB[0] / 2 - 0.5, BB[0] / 2 + 0.5, 12, 12 + BB[1] + 1, 1.5), BASE_T - 0.6, 99) 
    # servo tower: flange rests on its front face, body top pokes through toward the back wall
    t = box(SV_X - 9, SV_X + 9, TOWER_Y0, TOWER_Y0 + TOWER_T, 0, SV_Z0 + SV_L / 2 + SV_FLANGE_L / 2 + 1.2)
    t -= box(SV_X - SV_W / 2 - 0.3, SV_X + SV_W / 2 + 0.3, 0, D, SV_Z0 - 0.3, SV_Z0 + SV_L + 0.3)
    for dz in (-SV_SCREW / 2, SV_SCREW / 2):
        t -= cyl_y(0.85, 0, D, SV_X, SV_Z0 + SV_L / 2 + dz, 32)
    for gx0, gx1 in ((SV_X - 9, SV_X - 6.6), (SV_X + 6.6, SV_X + 9)):
        t += prism_x(CS([[(TOWER_Y0 - 16, 0), (TOWER_Y0 + 0.01, 0), (TOWER_Y0 + 0.01, 24)]]), gx0, gx1)
    return b + t


def cup():
    z0 = PLATE_TOP - MX_PLATE
    c = cyl(CUP_R, z0, H - FLARE + 0.01, *BTN)
    c += cyl(CUP_R, H - FLARE, H, *BTN, r2=CUP_R + FLARE)
    c += cyl(CUP_R + FLARE, H, H + RIM_H, *BTN)
    c -= cyl(CUP_IN_R, PLATE_TOP, H + 10, *BTN)
    h = MX_CUT / 2
    c -= box(BTN[0] - h, BTN[0] + h, BTN[1] - h, BTN[1] + h, 0, 99)
    return c


def cross(z0, z1, w=MX_CROSS_W, x=0, y=0):
    return box(x - MX_CROSS_L / 2, x + MX_CROSS_L / 2, y - w / 2, y + w / 2, z0, z1) + \
           box(x - w / 2, x + w / 2, y - MX_CROSS_L / 2, y + MX_CROSS_L / 2, z0, z1)


def cap():
    top_t = 3.2
    under = CAP_TOP - top_t
    skirt0 = PLATE_TOP + MX_TRAVEL + 1.5
    c = cyl(CAP_R, skirt0, CAP_TOP - 3, *BTN) + cyl(CAP_R, CAP_TOP - 3, CAP_TOP, *BTN, r2=CAP_R - 3)
    c -= cyl(CAP_R - 2.0, 0, under, *BTN)
    stem_top = PLATE_TOP + MX_STEM_TOP
    b0 = stem_top - 3.6
    c += cyl(2.75, b0, under + 0.01, *BTN, n=64)
    c -= cross(b0 - 1, stem_top + 0.2, x=BTN[0], y=BTN[1])
    return c


def flag():
    """modelled in the raised position, in the plane just outside the back wall. front face at y = D + 1.6"""
    y0, t = D + 1.6, 4.0
    cs = circle(9, SV_X, SHAFT_Z) + rect(SV_X - 4.5, SV_X + 4.5, SHAFT_Z, SHAFT_Z + ARM) + \
         rrect(SV_X - SIGN[0] / 2, SV_X + SIGN[0] / 2, SHAFT_Z + ARM - SIGN[1] / 2, SHAFT_Z + ARM + SIGN[1] / 2, 5)
    to_world = lambda m: m.rotate((90, 0, 0)).translate((0, y0 + t, 0))   # (x, z, depth) -> world
    f = to_world(cs.extrude(t))
    horn = CS.batch_hull([circle(HORN_W0 / 2, SV_X, SHAFT_Z), circle(HORN_W1 / 2, SV_X, SHAFT_Z + HORN_L - HORN_W1 / 2)])
    f -= to_world(horn.extrude(2.2).translate((0, 0, t - 2.0)))
    f -= to_world(circle(2.4, SV_X, SHAFT_Z).extrude(20).translate((0, 0, -5)))
    lab = text_cs("NO.", 17).translate((SV_X, SHAFT_Z + ARM))
    f -= to_world(lab.extrude(2).translate((0, 0, t - 0.8)))
    return f


def to_tm(man):
    mesh = man.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=True)

def on_bed(man):
    bb = man.bounding_box()
    return man.translate((-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]))


def fit_parts():
    plate = box(0, 24, 0, 24, 0, MX_PLATE) - box(5, 19, 5, 19, -1, 9)
    posts = box(0, 40, 0, 14, 0, 2)
    for i, w in enumerate((1.25, 1.35, 1.45)):
        x = 7 + i * 13
        posts += cyl(2.75, 1.9, 8, x, 7, n=64)
        posts -= cross(4.2, 9, w=w, x=x, y=7)
        for k in range(i + 1):
            posts -= cyl(0.7, 1.2, 3, x - 2 + k * 2, 1.4, n=24)
    sv = box(0, 22, 0, 40, 0, TOWER_T)
    cy_ = 20
    sv -= box(11 - SV_W / 2 - 0.3, 11 + SV_W / 2 + 0.3, cy_ - SV_L / 2 - 0.3, cy_ + SV_L / 2 + 0.3, -1, 9)
    for d in (-SV_SCREW / 2, SV_SCREW / 2):
        sv -= cyl(0.85, -1, 9, 11, cy_ + d, n=32)
    px, pv = OL_PCB[0] / 2 + 0.4, OL_PCB[1] / 2 + 0.4
    ol = box(-px - 1.6, px + 1.6, -pv - 1.6, pv + 1.6, 0, WALL + 3.5)
    ol -= box(-px, px, -pv, pv, WALL, 99)
    ol -= box(-px + 4, px - 4, -99, 99, WALL, 99) + box(-99, 99, -pv + 4, pv - 4, WALL, 99)
    ol -= box(-OL_GLASS[0] / 2 - 0.4, OL_GLASS[0] / 2 + 0.4, OL_VIEW_DV - OL_GLASS[1] / 2 - 0.5, OL_VIEW_DV + OL_GLASS[1] / 2 + 0.5, WALL - OL_GLASS_T, 99)
    ol -= box(-OL_VIEW[0] / 2, OL_VIEW[0] / 2, OL_VIEW_DV - OL_VIEW[1] / 2, OL_VIEW_DV + OL_VIEW[1] / 2, -1, 99)
    return {"switch": plate, "cap_sockets": posts, "servo": sv, "screen": ol}


def write_3mf(path, objs):
    res, build, cfg = [], [], []
    for i, (name, man, ext, (x, y)) in enumerate(objs, 1):
        m = to_tm(man)
        v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        res.append(f'<object id="{i}" name="{name}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>')
        build.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0"/>')
        cfg.append(f'<object id="{i}"><metadata key="name" value="{name}"/><metadata key="extruder" value="{ext}"/></object>')
    model = ('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<resources>{"".join(res)}</resources><build>{"".join(build)}</build></model>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/model_settings.config", f'<?xml version="1.0" encoding="UTF-8"?><config>{"".join(cfg)}</config>')
        z.writestr("Metadata/project_settings.config", json.dumps({"enable_prime_tower": "0", "filament_colour": ["#111111", "#C12E1F", "#F2C200"]}))


if __name__ == "__main__":
    P = {"shell": shell(), "base": base(), "cup": cup(), "cap": cap(), "flag": flag()}
    bad = []
    for n, p in P.items():
        if len(p.decompose()) != 1 or p.status() != m3.Error.NoError:
            bad.append(f"{n}: {len(p.decompose())} pieces, {p.status()}")
    def hit(label, a, b, tol=0.5):
        v = (a ^ b).volume()
        if v > tol: bad.append(f"{label}: {v:.2f} mm3")
    names = list(P)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            hit(f"{a} overlaps {b}", P[a], P[b], 40 if {a, b} == {"shell", "base"} else 0.5)   # base bead seats in the groove
    hz = SV_Z0
    servo = box(SV_X - SV_W / 2, SV_X + SV_W / 2, SV_TOP_Y - SV_H, SV_TOP_Y, hz, hz + SV_L) + \
            box(SV_X - SV_W / 2, SV_X + SV_W / 2, TOWER_Y0 - 2.5, TOWER_Y0, hz + SV_L / 2 - SV_FLANGE_L / 2, hz + SV_L / 2 + SV_FLANGE_L / 2)
    esp = box(ESP_X0, ESP_X0 + ESP[0], ESP_Y0, ESP_Y0 + ESP[1], ESP_Z0, ESP_Z0 + 1.6)
    dupont = box(ESP_X0 + 6, ESP_X0 + ESP[0] - 6, ESP_Y0, ESP_Y0 + ESP[1], ESP_Z0 + 1.6, ESP_Z0 + 24)
    switch = box(BTN[0] - MX_HOUSING / 2, BTN[0] + MX_HOUSING / 2, BTN[1] - MX_HOUSING / 2, BTN[1] + MX_HOUSING / 2, PLATE_TOP + 0.01, PLATE_TOP + 6.0)
    under_switch = box(BTN[0] - 7, BTN[0] + 7, BTN[1] - 7, BTN[1] + 7, PLATE_TOP - 22, PLATE_TOP - MX_PLATE)
    bread = box(-BB[0] / 2, BB[0] / 2, 12.5, 12.5 + BB[1], BASE_T - 0.6, BASE_T + 8)
    oled = on_slope(box(-OL_PCB[0] / 2, OL_PCB[0] / 2, OL_V - OL_VIEW_DV - OL_PCB[1] / 2, OL_V - OL_VIEW_DV + OL_PCB[1] / 2, -WALL - 1.6, -WALL - 0.02))
    plug = box(-W / 2 - 20, ESP_X0, USB_Y - 6.2, USB_Y + 6.2, ESP_Z0 - 4.85, ESP_Z0 + 1.6)
    mocks = {"servo": servo, "esp32": esp, "esp32 wires": dupont, "switch": switch, "wires under switch": under_switch, "breadboard": bread, "oled": oled, "usb plug": plug}
    for mn, mv in mocks.items():
        for pn in ("shell", "base", "cup"):
            if mn == "usb plug" and pn == "base":
                mv2 = mv - box(-99, 99, -99, 999, -9, BASE_T)
                hit(f"{mn} hits {pn}", mv2, P[pn], 25)
            else:
                hit(f"{mn} hits {pn}", mv, P[pn])
    for mn, mv in mocks.items():
        hit(f"cap pressed hits {mn}", P["cap"].translate((0, 0, -MX_TRAVEL)), mv) if mn != "switch" else None
    hit("cap pressed hits cup", P["cap"].translate((0, 0, -MX_TRAVEL)), P["cup"])
    for a in range(0, 91, 5):
        fr = P["flag"].translate((-SV_X, 0, -SHAFT_Z)).rotate((0, -a, 0)).translate((SV_X, 0, SHAFT_Z))
        hit(f"flag at {a} hits shell", fr, P["shell"])
        bb = fr.bounding_box()
        if bb[2] < 1: bad.append(f"flag at {a} hits the desk")
        if a == 90 and bb[5] > H: bad.append(f"flag at rest shows over the top ({bb[5]:.1f})")
        if a == 0: up_bottom = SHAFT_Z + ARM - SIGN[1] / 2
    print("\n".join(bad) if bad else "checks ok: one piece each, no collisions, cap travels 4 mm, flag sweeps 90 deg clear")
    print(f"outside {W:.0f} x {D:.0f} x {CAP_TOP:.0f} mm (to the top of the button); sign clears the deck by {up_bottom - H:.1f} mm when up")

    for n, p in P.items():
        to_tm(p).export(os.path.join(OUT, f"asm_{n}.stl"))
    rest = P["flag"].translate((-SV_X, 0, -SHAFT_Z)).rotate((0, -90, 0)).translate((SV_X, 0, SHAFT_Z))
    to_tm(rest).export(os.path.join(OUT, "asm_flag_rest.stl"))
    colour = {"shell": "black", "base": "black", "cup": "yellow", "cap": "red", "flag": "yellow"}
    ext = {"black": 1, "red": 2, "yellow": 3}
    printed = {
        "shell": on_bed(P["shell"].rotate((180, 0, 0))),     # deck down
        "base": on_bed(P["base"]),
        "cup": on_bed(P["cup"]),                             # plate down
        "cap": on_bed(P["cap"].rotate((180, 0, 0))),         # top face down
        "flag": on_bed(P["flag"].rotate((-90, 0, 0))),        # back face down, lettering up
    }
    for n, p in printed.items():
        to_tm(p).export(os.path.join(OUT, f"dpb_{n}_{colour[n]}.stl"))
        print(n, [round(x, 1) for x in p.bounding_box()], f"{p.volume() * 1.24 / 1000:.0f} g solid")
    pos = {"shell": (66, 66), "base": (192, 62), "cup": (38, 180), "cap": (100, 176), "flag": (195, 185)}
    write_3mf(os.path.join(OUT, "dont-press-button_plate.3mf"), [(n, printed[n], ext[colour[n]], pos[n]) for n in pos])
    fp = fit_parts()
    fpos = {"switch": (40, 40), "cap_sockets": (95, 40), "servo": (50, 105), "screen": (110, 100)}
    fit = {n: on_bed(p) for n, p in fp.items()}
    for n, p in fit.items():
        if len(p.decompose()) != 1: print("FIT PART IN PIECES:", n)
    write_3mf(os.path.join(OUT, "fit-test_plate.3mf"), [(n, fit[n], 1, fpos[n]) for n in fit])
    allfit = M()
    for n, p in fit.items():
        allfit += p.translate((*fpos[n], 0))
    to_tm(allfit).export(os.path.join(OUT, "fit-test.stl"))
