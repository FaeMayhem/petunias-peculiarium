"""Low Middle Eastern-style sectional seating for the 3D test room, in place of the bed (21 Dec 2026, Marie: "Keep all elements except
the bed. The bed should be transformed into a series of sectional couches that are very Middle Eastern inspired.")
A majlis: long, low seats along the wall, thick seat cushions on a carved wooden base, firm back cushions leaning on the wall, round
bolsters at the ends, everything in woven kilim patterns (madder red, indigo, saffron, ivory) with tasselled corners; a round brass
tray table (a sini on a folding stand) in front.
   PEC_GLB=1 python3 tools/props_majlis.py [majlis-long majlis-corner majlis-short sini]   ->  assets/3d/<name>.glb
   python3 tools/props_majlis.py [...]   ->  a still of each, assets/rooms/_test/<name>.png, to look at"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import numpy as np, cv2

def kilim(seed, base, a, b, c, size=256):
    """a woven kilim repeat: bands of stepped diamonds and hooks, with a little weave noise (BGR)"""
    rng = np.random.default_rng(seed); im = np.zeros((size, size, 3), np.uint8); im[:] = base
    band = size // 4
    for r in range(4):
        y0 = r * band; col = (a, b, c, a)[r]
        cv2.rectangle(im, (0, y0), (size, y0 + size // 50), c, -1); cv2.rectangle(im, (0, y0 + band - size // 50), (size, y0 + band), c, -1)
        for k in range(4):
            cx, cy = k * size // 4 + size // 8, y0 + band // 2; h = band // 2 - size // 28
            for st in range(6, 0, -1):                           # stepped diamond, each step a different colour
                w = int(h * st / 6); pts = np.array([[cx, cy - w], [cx + w, cy], [cx, cy + w], [cx - w, cy]], np.int32)
                cv2.fillPoly(im, [pts], (col, base, b, c, a, base)[st % 6] if st > 1 else (240, 236, 226))
            for sx in (-1, 1):                                    # the hooks between diamonds
                x = cx + sx * (size // 8); cv2.line(im, (x, cy - size // 36), (x, cy + size // 36), b, 3); cv2.line(im, (x, cy - size // 36), (x + sx * size // 64, cy - size // 36), b, 3)
    n = rng.integers(-14, 14, (size, size, 1)).astype(np.int16)
    weave = ((np.arange(size)[:, None] + np.arange(size)[None, :]) % 4 < 2).astype(np.int16)[:, :, None] * 8
    return np.clip(im.astype(np.int16) + n + weave, 0, 255).astype(np.uint8)

RED, INDIGO, SAFFRON, IVORY, GREEN = (40, 34, 150), (110, 50, 30), (40, 150, 215), (210, 226, 236), (60, 90, 40)
def fabric(name, seed, base, a, b, c):
    m = imgmatc(name, kilim(seed, base, a, b, c), rough=.85)
    bs = m.node_tree.nodes['Principled BSDF']; bs.inputs['Sheen Weight'].default_value = .4
    return m

def tassel(loc, m):
    cyl(.012, .02, loc, m, verts=10, bevel=.003)
    for k in range(8):
        a = k / 8 * 2 * math.pi
        cyl(.0025, .06, (loc[0] + .006 * math.cos(a), loc[1] + .006 * math.sin(a), loc[2] - .04), m, verts=5, bevel=0)

def section(length, with_left=True, with_right=True, seed=1):
    """one straight section: base, seat cushion, back cushions against the wall (+y), bolsters at the open ends"""
    D, H0 = .78, .2
    walnut = woodm((.16, .07, .03), rough=.45, coat=.35)
    # carved base: a plinth with a row of pointed arches cut in front (as raised panels)
    box((length, D, H0), (0, 0, H0 / 2), walnut, bevel=.012)
    n = max(2, int(length / .3)); inl = woodm((.09, .04, .016), name='inlay', rough=.4, coat=.4)
    for k in range(n):
        x = -length / 2 + (k + .5) * length / n
        box((length / n * .62, .012, H0 * .55), (x, -D / 2 - .004, H0 * .42), inl, bevel=.004)
        sph(length / n * .31, (x, -D / 2 - .004, H0 * .7), inl, scale=(1, .04, .9))
    seat = fabric('seat%d' % seed, seed, RED, INDIGO, SAFFRON, IVORY)
    o = box((length - .02, D - .02, .16), (0, -.02, H0 + .08), seat, bevel=.05); o.modifiers.new('s', 'SUBSURF').levels = 0 if os.environ.get('PEC_GLB') else 2
    piping = mat('piping', (.75, .55, .18), rough=.5, sheen=.3)
    box((length - .03, .012, .012), (0, -D / 2 - .008, H0 + .12), piping, bevel=.005)
    # back cushions, one per ~70 cm, leaning on the wall, alternating colourways
    m_back = [fabric('back%da' % seed, seed + 10, INDIGO, RED, SAFFRON, IVORY), fabric('back%db' % seed, seed + 20, (60, 70, 140), INDIGO, IVORY, SAFFRON)]
    nb = max(1, round(length / .7))
    for k in range(nb):
        x = -length / 2 + (k + .5) * length / nb
        o = box((length / nb - .03, .18, .5), (x, D / 2 - .14, H0 + .16 + .24), m_back[k % 2], bevel=.07, rot=(math.radians(-12), 0, 0))
        o.modifiers.new('s', 'SUBSURF').levels = 0 if os.environ.get('PEC_GLB') else 2
        for sx in (-1, 1): tassel((x + sx * (length / nb / 2 - .05), D / 2 - .2, H0 + .64), piping)
    # bolsters at open ends
    m_bol = fabric('bol%d' % seed, seed + 30, SAFFRON, RED, INDIGO, IVORY)
    for (on, sx) in ((with_left, -1), (with_right, 1)):
        if not on: continue
        b = cyl(.11, D - .2, (sx * (length / 2 - .12), -.06, H0 + .27), m_bol, rot=(math.pi / 2, 0, 0), verts=32, bevel=.03)
        for sy in (-1, 1): sph(.035, (sx * (length / 2 - .12), -.06 + sy * (D - .2) / 2, H0 + .27), piping, scale=(1, .5, 1))
    floor_shadow(0.)

def sini():
    """a round engraved brass tray on a folding wooden stand, with a coffee pot (dallah) and two little cups"""
    br = brass((.8, .56, .22), rough=.3)
    walnut = woodm((.16, .07, .03), rough=.45)
    for a in (0, math.pi / 2):          # the folding stand: two crossed frames
        for sx in (-1, 1):
            cyl(.014, .5, (sx * .2 * math.cos(a), sx * .2 * math.sin(a), .22), walnut, rot=(0, math.radians(20) * sx * (1 if a == 0 else 0), 0), verts=10)
    lathe([(0, 0), (.34, 0), (.36, .02), (.35, .03), (0, .012)], (0, 0, .44), br, segs=72)
    for r in (.1, .2, .3): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.003, location=(0, 0, .455)); bpy.context.active_object.data.materials.append(mat('engrave', (.4, .26, .1), rough=.5, metal=1.))
    lathe([(0, 0), (.06, 0), (.07, .05), (.045, .12), (.035, .15), (.05, .17), (.03, .2), (0, .22)], (-.1, .05, .455), br, segs=40)
    cyl(.006, .12, (-.03, .05, .59), br, rot=(0, math.radians(55), 0), verts=10)
    for (x, y) in ((.12, -.06), (.17, .04)):
        lathe([(0, 0), (.02, 0), (.028, .04), (0, .04)], (x, y, .455), mat('cup', (.94, .92, .86), rough=.15, coat=.6), segs=24)
    floor_shadow(0.)

def job(name, fn):
    def run_():
        s = reset(); fn()
        out = 'assets/rooms/_test/' + name + '.png'
        os.makedirs(os.path.join(ROOT, 'assets/rooms/_test'), exist_ok=True)
        shoot(s, out, elev=14, yaw=-25, target=((700, 500), (10, 10, 690, 490)))
    return run_

if __name__ == '__main__':
    run({'majlis-long': job('majlis-long', lambda: section(1.7, True, False, 1)),
         'majlis-short': job('majlis-short', lambda: section(1.0, False, True, 2)),
         'sini': job('sini', sini)})
