"""Penelope's room, 21 Dec 2026 (Marie: "an ashtray and a pack of cigarettes on the windowsill. She's very much somebody who would
smoke", and an old-timey radio). Overlays for rooms.js, in the 3D style of the icebox and the jars:
   pen-sill.png   a cut-glass ashtray with two stubbed ends and one still lit, and a soft pack (an invented brand, Harbour Lights)
   pen-radio.png  a cathedral wireless: walnut arch, fretwork over the speaker cloth, a lit dial and two knobs
   python3 tools/props_penelope.py [sill] [radio] [--quick]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import numpy as np, cv2

RM = 'assets/rooms/'

def pack_label():
    """the front of the pack, drawn here: cream and oxblood, a lighthouse and the name (an invented brand, nothing real)"""
    W, H = 360, 520
    a = np.full((H, W, 3), (196, 222, 236), np.uint8)                          # BGR cream
    cv2.rectangle(a, (0, 0), (W, 120), (36, 34, 120), -1); cv2.rectangle(a, (0, H - 90), (W, H), (36, 34, 120), -1)
    cv2.rectangle(a, (14, 134), (W - 14, H - 104), (40, 60, 90), 3)
    # the lighthouse, with its beam
    cx = W // 2
    pts = np.array([[cx - 34, 380], [cx + 34, 380], [cx + 20, 220], [cx - 20, 220]], np.int32); cv2.fillPoly(a, [pts], (240, 244, 246))
    for y in range(240, 380, 34): cv2.rectangle(a, (cx - 34 + (y - 220) // 12 - 6, y), (cx + 34 - (y - 220) // 12 + 6, y + 14), (36, 34, 120), -1)
    cv2.rectangle(a, (cx - 16, 196), (cx + 16, 222), (60, 200, 250), -1); cv2.rectangle(a, (cx - 24, 186), (cx + 24, 196), (30, 30, 40), -1)
    cv2.fillPoly(a, [np.array([[cx + 16, 200], [W - 20, 160], [W - 20, 250]], np.int32)], (150, 220, 245))
    cv2.fillPoly(a, [np.array([[cx - 16, 200], [20, 160], [20, 250]], np.int32)], (150, 220, 245))
    cv2.rectangle(a, (20, 380), (W - 20, 404), (120, 90, 60), -1)
    f = cv2.FONT_HERSHEY_TRIPLEX
    def ctext(t, y, s, c, th):
        (tw, _), _ = cv2.getTextSize(t, f, s, th); cv2.putText(a, t, ((W - tw) // 2, y), f, s, c, th, cv2.LINE_AA)
    ctext('HARBOUR', 58, 1.5, (200, 226, 240), 3); ctext('LIGHTS', 104, 1.5, (200, 226, 240), 3)
    ctext('TURKISH BLEND', 444, .8, (36, 34, 120), 2); ctext('TWENTY', H - 36, 1.0, (200, 226, 240), 2)
    return a

def sill():
    s = reset()
    # the ashtray: heavy pressed glass, round, with three rests in the rim
    gl = glass((.86, .9, .88), rough=.08)
    o = lathe([(.0, 0), (.048, 0), (.052, .006), (.05, .02), (.04, .022), (.036, .008), (.0, .008)], (0, 0, 0), gl, name='ashtray')
    ash = mat('ash', (.42, .41, .39), rough=1., tex=TX.get('stone'), scale=8, amt=.4, bump=.3)
    cyl(.034, .002, (0, 0, .009), ash, bevel=0)
    paper = mat('paper', (.92, .9, .84), rough=.8); tip = mat('tip', (.75, .52, .26), rough=.7)
    # two stubbed ends, crushed
    for (x, y, a) in ((-.012, .01, .6), (.014, -.006, -1.1)):
        c = cyl(.0042, .018, (x, y, .0125), paper, rot=(0, math.radians(86), a), bevel=.0008); c.scale = (1, .8, 1)
        cyl(.0043, .006, (x + .011 * math.cos(a), y + .011 * math.sin(a), .0125), tip, rot=(0, math.radians(86), a), bevel=.0005)
    # one still lit, resting in a notch, the ember facing in
    ang = math.radians(25)
    cx, cy = .03 * math.cos(ang), .03 * math.sin(ang)
    cig = cyl(.0042, .058, (cx + .01 * math.cos(ang), cy + .01 * math.sin(ang), .021), paper, rot=(0, math.radians(84), ang), bevel=.0008)
    ex, ey = cx - .018 * math.cos(ang), cy - .018 * math.sin(ang)
    cyl(.0043, .004, (ex, ey, .0183), mat('ember', (1, .3, .05), emit=((1, .32, .06), 6.), rough=.9), rot=(0, math.radians(84), ang), bevel=.0004)
    cyl(.0044, .006, (ex - .004 * math.cos(ang), ey - .004 * math.sin(ang), .018), ash, rot=(0, math.radians(84), ang), bevel=.0005)
    # the pack, standing a little crooked behind, top torn open, two cigarettes showing
    lab = imgmatc('packlabel', pack_label(), rough=.55)
    pk = box((.055, .021, .085), (-.085, .035, .0425), lab, bevel=.002, rot=(0, 0, math.radians(-12)), name='pack'); uvbox(pk)
    foil = mat('foil', (.78, .76, .72), rough=.25, metal=1.)
    box((.05, .018, .006), (-.085, .035, .086), foil, bevel=.001, rot=(0, 0, math.radians(-12)))
    for dx in (-.008, .006):
        cyl(.0042, .02, (-.085 + dx * math.cos(math.radians(-12)), .035 + dx * math.sin(math.radians(-12)), .094), paper, bevel=.0008)
    # a box of matches by the ashtray
    mb = mat('matchbox', (.55, .12, .08), rough=.7); box((.036, .052, .014), (.07, -.03, .007), mb, bevel=.001, rot=(0, 0, math.radians(20)))
    floor_shadow(0.)
    shoot(s, RM + 'pen-sill.png', elev=14, yaw=-8, target=((420, 200), (6, 6, 414, 194)))

def radio():
    s = reset()
    wd = woodm((.17, .075, .03), rough=.38, coat=.45, vertical=True)
    dark = woodm((.07, .03, .012), name='wdark', rough=.4, coat=.4, vertical=True)
    W, D, H = .34, .2, .42
    # the cabinet: a flat-sided box whose top is a round arch (the "cathedral")
    import bmesh
    bm = bmesh.new(); prof = []
    for k in range(25):
        t = math.pi * k / 24; prof.append((W / 2 * math.cos(t), H - .17 + .17 * math.sin(t) * 1.0))
    outline = [(W / 2, 0)] + prof + [(-W / 2, 0)]
    fr = [bm.verts.new((x, -D / 2, z)) for x, z in outline]; bk = [bm.verts.new((x, D / 2, z)) for x, z in outline]
    bm.faces.new(fr[::-1]); bm.faces.new(bk)
    n = len(outline)
    for i in range(n): bm.faces.new((fr[i], fr[(i + 1) % n], bk[(i + 1) % n], bk[i]))
    me = bpy.data.meshes.new('cab'); bm.to_mesh(me); ob = bpy.data.objects.new('cab', me); bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(wd); bv = ob.modifiers.new('bv', 'BEVEL'); bv.width = .008; bv.segments = 3
    # a raised moulding round the arch
    for k in range(24):
        t0, t1 = math.pi * k / 24, math.pi * (k + 1) / 24
        x0, z0 = (W / 2 - .02) * math.cos(t0), H - .17 + (.17 - .02) * math.sin(t0); x1, z1 = (W / 2 - .02) * math.cos(t1), H - .17 + (.17 - .02) * math.sin(t1)
        L_ = math.hypot(x1 - x0, z1 - z0); a = math.atan2(z1 - z0, x1 - x0)
        box((L_ + .003, .012, .012), ((x0 + x1) / 2, -D / 2 - .004, (z0 + z1) / 2), dark, bevel=.003, rot=(0, -a, 0))
    for sx in (-1, 1): box((.012, .012, H - .17 - .04), (sx * (W / 2 - .02), -D / 2 - .004, (H - .17 + .04) / 2 + .0), dark, bevel=.003)
    # the speaker cloth behind a fretwork grille: a gothic window of slats
    cloth_m = cloth((.42, .3, .16), name='grillecloth', sheen=.3)
    box((.22, .004, .2), (0, -D / 2 - .001, .26), cloth_m, bevel=0)
    for k in range(-4, 5):
        h = .16 + .05 * math.cos(k / 4 * math.pi / 2)
        box((.009, .012, h), (k * .025, -D / 2 - .006, .19 + h / 2), dark, bevel=.002)
    for z in (.2, .27): box((.22, .012, .008), (0, -D / 2 - .006, z), dark, bevel=.002)
    # the dial: a lit half-moon window, its numbers and a needle
    dial = mat('dial', (1., .82, .5), emit=((1., .72, .38), 2.2), rough=.6)
    o = cyl(.045, .006, (0, -D / 2 - .004, .1), dial, rot=(math.pi / 2, 0, 0), verts=40, bevel=.001)
    box((.096, .008, .002), (0, -D / 2 - .009, .1), brass(), bevel=0)
    box((.002, .004, .04), (.012, -D / 2 - .011, .108), mat('needle', (.15, .05, .03), rough=.4), bevel=0, rot=(0, math.radians(-25), 0))
    cyl(.05, .004, (0, -D / 2 - .002, .1), brass(), rot=(math.pi / 2, 0, 0), verts=40, bevel=.001)
    # two knobs and a little shelf of base
    bake = mat('bakelite', (.06, .03, .015), rough=.25, coat=.6)
    for sx in (-1, 1): cyl(.018, .02, (sx * .11, -D / 2 - .012, .07), bake, rot=(math.pi / 2, 0, 0), verts=24, bevel=.003)
    box((W + .02, D + .02, .02), (0, 0, -.004), dark, bevel=.004)
    floor_shadow(-.014)
    shoot(s, RM + 'pen-radio.png', elev=6, yaw=-14, target=((268, 368), (4, 4, 264, 364)))

if __name__ == '__main__':
    run({'sill': sill, 'radio': radio})
