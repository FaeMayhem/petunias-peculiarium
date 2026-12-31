"""A rug of its own for every room (31 Dec 2026, Marie said yes to "give the rugs different faces"). Seven rooms had one carpet in different wools.

    python3 tools/rugs.py show <room|all>        the rug itself, flat, to look at
    python3 tools/rugs.py paint <room|all>       its part of assets/<room>-baked/alb-things.webp, and nothing else (from the file as it is on main)

Drawn in code. Painted by the method of tools/papers.py: no Blender, no new light."""
from papers import *

class Rug(Sheet):
    """a rug w by l metres, 0,0 in the middle, l up the picture"""
    def __init__(s, w, l, ground):
        s.w, s.h = w, l; k = 420; s.px, s.py = int(w * k), int(l * k); s.im = cairo.ImageSurface(cairo.FORMAT_RGB24, s.px, s.py); s.c = cairo.Context(s.im); s.c.set_source_rgb(*rgb(ground)); s.c.paint(); s.c.translate(s.px / 2, s.py / 2); s.c.scale(k, -k); s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.c.set_line_join(cairo.LINE_JOIN_ROUND)
    def at(s, fn, x, y, a=0., k=1., flip=False): s.c.save(); s.c.translate(x, y); s.c.rotate(a); s.c.scale(-k if flip else k, k); fn(s.c); s.c.restore()
    def box(s, inset, col): s.c.rectangle(-s.w / 2 + inset, -s.h / 2 + inset, s.w - 2 * inset, s.h - 2 * inset); fill(s.c, col)
    def rim(s, inset, col, t): s.c.rectangle(-s.w / 2 + inset, -s.h / 2 + inset, s.w - 2 * inset, s.h - 2 * inset); line(s.c, col, t)
    def round(s, inset, step, fn, corner=None):
        """something set at even steps all the way round, turned to face outward; and something in each corner"""
        a, b = s.w / 2 - inset, s.h / 2 - inset
        for L, H, base in ((a, b, 0), (b, a, PI / 2)):
            n = max(1, int(round((2 * L - step) / step)))
            for i in range(n):
                t = (i + .5) / n * (2 * L - step) - (L - step / 2)
                for sg in (0, 1): s.c.save(); s.c.rotate(base + sg * PI); s.c.translate(t, H); fn(s.c, i); s.c.restore()
        for sx in (-1, 1):
            for sy in (-1, 1): s.c.save(); s.c.translate(sx * a, sy * b); s.c.scale(sx, sy); (corner or (lambda c: fn(c, 0)))(s.c); s.c.restore()
    def fringe(s, col, n=.02):
        for sg in (-1, 1): s.c.rectangle(-s.w / 2, sg * s.h / 2 - (n if sg > 0 else 0), s.w, n); fill(s.c, col)
def arab(c, k, a, b, d):                       # a spray of vine: a curl, leaves, a bud
    scroll(c, .0, 0, .1 * k, PI, 1.25, a, .011 * k, .005 * k, 1)
    for (x, y, an, L) in ((-.09, .03, 1.9, .07), (-.02, .1, .7, .07), (.08, .05, -.1, .06), (.05, -.08, -1., .06), (-.07, -.06, 3.7, .055)): leaf(c, x * k, y * k, L * k, L * .5 * k, an, b, None, .1)
    flower(c, 0, 0, .034 * k, 6, d, a)
def medallion(c, r, cols, n=16):
    for k, col in zip((1., .9, .72, .62, .36), cols):
        for i in range(n * 12 + 1): a = i * 2 * PI / (n * 12); q = r * k * (1 + .07 * abs(math.sin(a * n / 2))); (c.line_to if i else c.move_to)(q * math.cos(a), q * math.sin(a))
        c.close_path(); fill(c, col)

def parlor(w, l):
    """a fine Persian for the hearth: claret, indigo and ivory, a medallion and vines"""
    s = Rug(w, l, '#2b2342'); r, n, iv, au, gr = '#7e2a2c', '#2b2f52', '#d8c6a0', '#b98d4c', '#66764f'; s.rim(.05, au, .012); s.box(.075, r); b = .22
    s.round(.075 + b / 2, .2, lambda c, i: (arab(c, .8, au, gr if i % 2 else iv, iv if i % 2 else '#c56a58')) and None); s.box(.075 + b, au); s.box(.09 + b, n); s.rim(.115 + b, iv, .008); s.box(.13 + b, '#8b3331')
    m = random.Random(4); W, H = w / 2 - .2 - b, l / 2 - .2 - b
    for i in range(int(W * H * 150)): x, y = m.uniform(-W, W), m.uniform(-H, H); s.at(lambda c: arab(c, .62, '#a65246', gr if m.random() < .5 else '#3c4a70', iv if m.random() < .4 else au), x, y, m.random() * 6.28)
    k = min(w, l) * .29; s.at(lambda c: medallion(c, k, (iv, n, au, r, n)), 0, 0)
    for i in range(16): s.at(lambda c: leaf(c, k * .4, 0, k * .24, k * .08, 0, iv if i % 2 else au, r, 0), 0, 0, i * PI / 8)
    for i in range(16): s.at(lambda c: flower(c, k * .82, 0, k * .062, 6, au if i % 2 else '#c56a58', iv), 0, 0, (i + .5) * PI / 8)
    s.at(lambda c: flower(c, 0, 0, k * .27, 12, iv, r, wide=.2, edge=au), 0, 0)
    for sx in (-1, 1):
        for sy in (-1, 1): s.c.save(); s.c.rectangle(-W - .05, -H - .05, 2 * W + .1, 2 * H + .1); s.c.clip(); s.at(lambda c: medallion(c, k * .62, (iv, n, au, r, n), 12), sx * (W + .05), sy * (H + .05)); s.c.restore()
    s.fringe(iv); return s
def music(w, l):
    """a French one, roses and ribbon, sea green on cream"""
    g, cr, au, ro = '#355a50', '#c9b88f', '#b48f4a', '#a8505a'; s = Rug(w, l, '#5a2530'); s.rim(.045, au, .012); s.box(.08, g); s.round(.19, .24, lambda c, i: (scroll(c, 0, -.01, .07, PI, 1.2, cr, .013, .005, 1 if i % 2 else -1), leaf(c, .06, .02, .08, .035, .3, '#7fa08a'), leaf(c, -.06, .02, .08, .035, PI - .3, '#7fa08a')), lambda c: fan(c, -.07, -.07, .16, 5, 1.0, au, g)); s.box(.3, au); s.box(.315, cr); s.box(.37, '#3f6b5f')
    k = min(w, l) / 2 - .5; s.at(lambda c: (c.arc(0, 0, k * 1.03, 0, 2 * PI), fill(c, au), c.arc(0, 0, k, 0, 2 * PI), fill(c, cr), c.arc(0, 0, k * .6, 0, 2 * PI), fill(c, '#5a2530')), 0, 0)
    for i in range(24): s.at(lambda c: (leaf(c, k * .76, 0, .11, .05, .9, '#5f7f5a', cr), leaf(c, k * .76, 0, .11, .05, -.9, '#5f7f5a', cr), flower(c, k * .8, 0, .06 if i % 2 else .045, 7, ro if i % 2 else '#c98a78', au, wide=.4)), 0, 0, i * PI / 12)
    s.at(lambda c: (fan(c, 0, -.02, k * .5, 9, 1.4, au, '#5a2530', .16), scroll(c, k * .2, -k * .16, k * .13, PI, 1.3, cr, .018, .007, 1)), 0, 0); s.at(lambda c: (scroll(c, k * .2, -k * .16, k * .13, PI, 1.3, cr, .018, .007, 1)), 0, 0, 0, 1, True)
    for sx in (-1, 1):
        for sy in (-1, 1): s.at(lambda c: arab(c, 1.5, au, '#7fa08a', ro), sx * (w / 2 - .52), sy * (l / 2 - .52), 0, 1, sx < 0)
    return s
def land(w, l):
    """a wreath of petunias on aubergine"""
    g, l_, v, gr = '#3a2540', '#b79ac4', '#8d5f9e', '#7d8a5e'; s = Rug(w, l, '#6e7a52'); s.box(.05, g); s.rim(.09, '#c9b27a', .01)
    s.round(.17, .17, lambda c, i: (leaf(c, -.08, 0, .09, .04, .35, gr), leaf(c, .0, 0, .09, .04, -.35, '#5f6d4e')), lambda c: flower(c, 0, 0, .06, 5, l_, '#d8c46e', wide=.6)); s.box(.27, '#c9b27a'); s.box(.28, '#54385e'); a, b = w / 2 - .5, l / 2 - .52
    def blo(c, r): flower(c, 0, 0, r, 5, l_, '#3f2a55', wide=.62); star(c, 0, 0, r * .62, 5, v, .35); c.arc(0, 0, r * .12, 0, 2 * PI); fill(c, '#d8c46e')
    s.at(lambda c: (c.save(), c.scale(a * .8, b * .84), c.arc(0, 0, 1, 0, 2 * PI), c.restore(), fill(c, g)), 0, 0); n = 22
    for i in range(n * 3): t = i / (n * 3) * 2 * PI; s.at(lambda c: leaf(c, 0, 0, .13, .06, 0, gr if i % 2 else '#5f6d4e', g), a * math.cos(t), b * math.sin(t), t + PI / 2 + (.8 if i % 2 else -.8))
    for i in range(n): t = i / n * 2 * PI; s.at(lambda c: blo(c, .105 if i % 2 else .075), a * math.cos(t), b * math.sin(t), t)
    for i in range(5): s.at(lambda c: leaf(c, .05, 0, .2, .08, 0, gr, g), 0, 0, i * 2 * PI / 5 + .3)
    s.at(lambda c: blo(c, .17), 0, 0); return s
def runner(w, l, k=0):
    """the Lodger Wing's runners: toothed diamonds, ochre, rust and black, a plain weaver's rug that has been walked on"""
    s = Rug(w, l, '#2a1d18'); s.box(.03, '#a5793f'); s.box(.05, '#5c2a20'); 
    n = int(l / .07)
    for i in range(n):
        for sg in (-1, 1): y = -l / 2 + (i + .5) * l / n; s.c.move_to(sg * (w / 2 - .05), y - .035); s.c.line_to(sg * (w / 2 - .11), y); s.c.line_to(sg * (w / 2 - .05), y + .035); s.c.close_path(); fill(s.c, '#c9a35c' if i % 2 else '#2a1d18')
    s.box(.125, '#2a1d18'); s.box(.14, '#7a4a2c'); m = max(1, int(round((l - .3) / .55))); hw = w / 2 - .15; st = (l - .3) / m
    for i in range(m):
        y = -l / 2 + .15 + (i + .5) * st
        for q, col in ((1., '#2a1d18'), (.86, '#b8863f'), (.7, '#5c2a20'), (.52, '#d3b676'), (.36, '#33443c'), (.18, '#b8863f')):
            T = 7; P = []
            for (ax, ay, bx, by) in ((0, 1, 1, 0), (1, 0, 0, -1), (0, -1, -1, 0), (-1, 0, 0, 1)):
                for j in range(T): u = j / T; v = (j + 1) / T; P += [(ax + (bx - ax) * u, ay + (by - ay) * u), ((ax + (bx - ax) * v), (ay + (by - ay) * u))] if abs(ay) else [(ax + (bx - ax) * u, ay + (by - ay) * u), ((ax + (bx - ax) * u), (ay + (by - ay) * v))]
            for j, (px, py) in enumerate(P): (s.c.line_to if j else s.c.move_to)(px * hw * q, y + py * st / 2 * q)
            s.c.close_path(); fill(s.c, col)
    s.fringe('#c8b48a', .025); return s
def society(w, l):
    """the Society's: a great compass of lancets round a lantern, laurel at the edge, claret and black"""
    g, bk, au, gr, st = '#5e1a22', '#1c1a20', '#b18a47', '#4d5f52', '#8f9a98'; s = Rug(w, l, bk); s.rim(.06, au, .014); s.box(.1, '#2a2b33'); s.round(.21, .16, lambda c, i: (leaf(c, -.07, 0, .12, .05, .42, gr, bk), leaf(c, -.07, 0, .12, .05, -.42, '#6d8069', bk), (c.arc(.06, 0, .016, 0, 2 * PI), fill(c, au))), lambda c: flower(c, 0, 0, .085, 8, au, g)); s.box(.32, au); s.box(.335, g)
    for i in range(int(w * 5)):
        for j in range(int(l * 5)): x, y = (i + .5 + (j % 2) / 2) / 5 - w / 2, (j + .5) / 5 - l / 2; (abs(x) < w / 2 - .4 and abs(y) < l / 2 - .4) and s.at(lambda c: star(c, 0, 0, .03, 4, '#83303a', .3), x, y)
    for cy in ((0,) if l < w * 1.3 else (-l * .3, 0, l * .3)):
        k = min(w, l) * (.3 if cy == 0 else .17)
        s.at(lambda c: (c.arc(0, 0, k * 1.08, 0, 2 * PI), fill(c, au), c.arc(0, 0, k * 1.05, 0, 2 * PI), fill(c, bk)), 0, cy)
        for i in range(16): s.at(lambda c: (c.move_to(0, -k * .05), c.line_to(k * (1 if i % 2 == 0 else .7), 0), c.line_to(0, k * .05), c.close_path(), fill(c, st if i % 2 == 0 else au)), 0, cy, i * PI / 8)
        s.at(lambda c: (c.arc(0, 0, k * .36, 0, 2 * PI), fill(c, au), c.arc(0, 0, k * .33, 0, 2 * PI), fill(c, g)), 0, cy); s.at(lambda c: (c.rectangle(-.1, -.14, .2, .24), fill(c, au), c.rectangle(-.07, -.11, .14, .18), fill(c, '#ddc487'), leaf(c, 0, -.1, .14, .06, PI / 2, '#b5663a', None, 0), c.move_to(-.13, .1), c.line_to(0, .2), c.line_to(.13, .1), c.close_path(), fill(c, au), c.arc(0, .23, .035, 0, 2 * PI), line(c, au, .014)), 0, cy, 0, k * .95)
    s.fringe('#c8b48a'); return s
def penelope(w, l):
    """nineteen twenty-six: fans, all the way across. She bought it new and Petunia has never got over it"""
    s = Rug(w, l, '#2f4a45'); s.box(.05, '#e0cfa4'); s.box(.075, '#b9604a'); s.box(.16, '#e0cfa4'); s.box(.185, '#2f4a45'); W, H = w / 2 - .185, l / 2 - .185; s.c.rectangle(-W, -H, 2 * W, 2 * H); s.c.clip(); r = 2 * W / max(3, round(2 * W / .42)); rows = int(2 * H / (r * .5)) + 3
    for j in range(rows, -2, -1):
        for i in range(-1, int(2 * W / r) + 2):
            x, y = -W + (i + (j % 2) / 2) * r, -H + j * r * .5 - .05
            for q, col in ((1., '#2f4a45'), (.93, '#e0cfa4'), (.88, '#5f8f86'), (.7, '#e0cfa4'), (.65, '#d08a52'), (.42, '#2f4a45'), (.36, '#e6c56e')): s.c.move_to(x, y); s.c.arc(x, y, r / 2 * q, 0, PI); s.c.close_path(); fill(s.c, col)
            for q in range(1, 8): a = q * PI / 8; s.c.move_to(x + r * .19 * math.cos(a), y + r * .19 * math.sin(a)); s.c.line_to(x + r * .43 * math.cos(a), y + r * .43 * math.sin(a)); line(s.c, '#e0cfa4', .005)
    return s
def seance(w, l):
    """a Turkoman, oxblood and ink: rows of stepped octagons, and somebody's idea of an eye in each"""
    g, bk, iv, or_, pl = '#54181f', '#17131c', '#cdb98f', '#a4502f', '#6d2c4e'; s = Rug(w, l, bk); s.box(.04, or_); s.box(.055, bk); s.round(.14, .15, lambda c, i: (star(c, 0, 0, .062, 4, iv if i % 2 else or_, .5, PI / 4), star(c, 0, 0, .035, 4, bk, .6)), None); s.box(.225, iv); s.box(.235, or_); s.box(.25, g); W, H = w / 2 - .25, l / 2 - .25; nx = max(2, int(round(2 * W / .72))); ny = max(2, int(round(2 * H / .56))); a, b = 2 * W / nx, 2 * H / ny
    def oct_(c, x, y, col): c.move_to(-x, -y * .42); [c.line_to(*p) for p in ((-x * .7, -y * .42), (-x * .7, -y * .72), (-x * .42, -y * .72), (-x * .42, -y), (x * .42, -y), (x * .42, -y * .72), (x * .7, -y * .72), (x * .7, -y * .42), (x, -y * .42), (x, y * .42), (x * .7, y * .42), (x * .7, y * .72), (x * .42, y * .72), (x * .42, y), (-x * .42, y), (-x * .42, y * .72), (-x * .7, y * .72), (-x * .7, y * .42), (-x, y * .42))]; c.close_path(); fill(c, col)
    def gul(c):
        for q, col in ((1, bk), (.92, iv), (.86, pl), (.6, bk), (.52, or_)): oct_(c, a * .43 * q, b * .42 * q, col)
        c.move_to(-a * .17, 0); c.curve_to(-a * .06, b * .16, a * .06, b * .16, a * .17, 0); c.curve_to(a * .06, -b * .16, -a * .06, -b * .16, -a * .17, 0); fill(c, iv); c.arc(0, 0, b * .085, 0, 2 * PI); fill(c, bk); c.arc(0, 0, b * .035, 0, 2 * PI); fill(c, or_)
        for sx in (-1, 1): star(c, sx * a * .3, 0, .03, 4, iv, .4)
    for i in range(nx):
        for j in range(ny): s.at(gul, -W + (i + .5) * a, -H + (j + .5) * b)
    for i in range(1, nx):
        for j in range(1, ny): s.at(lambda c: (star(c, 0, 0, .075, 4, bk, .55), star(c, 0, 0, .05, 4, or_, .5), star(c, 0, 0, .022, 4, iv, .5)), -W + i * a, -H + j * b)
    s.fringe(iv); return s
def refuge(w, l):
    """a kilim, striped and stepped, brought down here because upstairs didn't deserve it"""
    C = ['#7c2f26', '#2f3a4a', '#b9823f', '#d2bd8e', '#5a6248', '#3a201c']; s = Rug(w, l, C[5]); s.box(.03, C[3]); y = -l / 2 + .04; i = 0; H = l / 2 - .04; W = w / 2 - .04; s.c.rectangle(-W, -H, 2 * W, 2 * H); s.c.clip(); hh = (.05, .17, .05, .03, .24, .03)
    while y < H:
        h = hh[i % 6]; k = i // 6; s.c.rectangle(-W, y, 2 * W, h + .001); fill(s.c, C[(i * 2 + k) % 5] if i % 6 != 3 and i % 6 != 5 else C[3])
        if h > .1:
            n = int(round(2 * W / (h * 1.25))); st = 2 * W / n
            for j in range(n):
                for q, col in ((1, C[5]), (.8, C[2] if k % 2 else C[3]), (.55, C[0] if k % 2 else C[1]), (.28, C[3])):
                    c = s.c; x = -W + (j + .5) * st; cy = y + h / 2; T = 5
                    for sg in (1, -1):
                        c.move_to(x - st / 2 * q, cy)
                        for t in range(T): c.line_to(x - st / 2 * q * (1 - t / T), cy + sg * h / 2 * q * (t + 1) / T); c.line_to(x - st / 2 * q * (1 - (t + 1) / T), cy + sg * h / 2 * q * (t + 1) / T)
                        for t in range(T): c.line_to(x + st / 2 * q * (t + 1) / T, cy + sg * h / 2 * q * (1 - t / T)); c.line_to(x + st / 2 * q * (t + 1) / T, cy + sg * h / 2 * q * (1 - (t + 1) / T))
                        c.close_path(); fill(c, col)
        y += h; i += 1
    s.fringe(C[3], .025); return s
RUGS = {'parlor': {'carpet-m': parlor}, 'music': {'carpet-m': music}, 'land': {'carpet-m': land, 'carpetr-m': runner}, 'wing': {'carpet-m': runner, 'carpetfar-m': runner, 'carpetr-m': runner}, 'society': {'carpet-m': society}, 'penelope': {'carpet-m': penelope}, 'seance': {'carpet-m': seance}, 'refuge': {'carpet-m': refuge}}

def rugs_in(room, al):
    """each rug lying in the room: its name, its triangles, its middle and its size. Where a room's surfaces were merged (thrift), a rug is any big flat sheet a hair above the floor"""
    out = []
    for m, T in al.items():
        q = np.asarray(T, np.float64).reshape(-1, 3, 5); ar = np.abs(np.cross(q[:, 1, 2:] - q[:, 0, 2:], q[:, 2, 2:] - q[:, 0, 2:])[:, 2]) / 2; ok = (q[..., 4].max(1) < .02) & (q[..., 4].min(1) > .004) & (ar > .5)
        if not ok.any() or m == 'floor': continue
        q = q[ok]; lo, hi = q[..., 2:4].reshape(-1, 2).min(0), q[..., 2:4].reshape(-1, 2).max(0); out.append((m if m in RUGS[room] else 'carpet-m', m, q.reshape(-1, 5), (lo + hi) / 2, hi - lo))
    return out
def paint(room):
    al = tris(room, 'things', '*full'); old = master(room, 'alb-things.webp'); im = old.copy()
    for key, m, T, mid, size in rugs_in(room, al):
        long_y = size[1] >= size[0]; w, l = (size if long_y else size[::-1]); s = RUGS[room][key](float(w), float(l)); own, pos, nrm, d = lay(T); rest = {k: v for k, v in al.items() if k != m}; own[(others(rest, ()) > 0) & (d > 0)] = 0; ok = own > 0
        x, y = pos[..., 0] - mid[0], pos[..., 1] - mid[1]; u, v = (x, y) if long_y else (y, -x); a = lin(s.array()); k = a.shape[1] / w; a = cv2.GaussianBlur(a, (0, 0), .8).astype(np.float32)
        new = cv2.remap(a, ((u + w / 2) * k - .5).astype(np.float32), ((l / 2 - v) * k - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        rng = np.random.default_rng(3); band = np.interp(np.arange(4000), np.arange(0, 4001, 160), rng.normal(0, 1, 26)); ab = 1 + .055 * band[np.clip(((v + l / 2) / l * 3999).astype(int), 0, 3999)]            # abrash: the dye lots change up the loom
        wear = 1 + .16 * np.exp(-(u / (w * .3)) ** 2) * .6; knot = 1 + .09 * rng.normal(0, 1, u.shape); new = new * (ab * wear * knot)[..., None]; new = new * .92 + new.mean(-1, keepdims=True) * .08
        lum = np.array([.2126, .7152, .0722]); core = ok & (d <= 0); was = float((lin(old[core][::3] / 255.) @ lum).mean()); now = float((new[core][::3] @ lum).mean()); g = min(1.15, max(.55, (was / now) ** .55)); im[ok] = np.clip(srgb(new[ok] * g) * 255 + .5, 0, 255).astype(np.uint8)
        print('%-9s %-12s %.2f by %.2f m, strength %.2f' % (room, key, w, l, g), flush=True)
    # the walls you see through an arch or up a stair belong to the next room, so they wear its paper
    if room == 'land': im = hang(im, al, 'wall', lambda x, y, z: np.where(x > 2.35, 'wing', 'land'), 3.3)
    if room == 'wing': im = hang(im, al, 'wall', lambda x, y, z: np.where(y < -2.45, 'land', 'wing'), 3.3)
    return im
def main():
    what, rooms = sys.argv[1], sys.argv[2:]; rooms = list(RUGS) if rooms == ['all'] else rooms; os.makedirs(OUT, exist_ok=True); size = {'parlor': (2.3, 3.1), 'music': (2.4, 2.6), 'land': (1.75, 2.35), 'wing': (.98, 4.9), 'society': (3.2, 4.9), 'penelope': (2, 2.6), 'seance': (3.2, 3.2), 'refuge': (1.6, 2.4)}
    for r in rooms:
        if what == 'show': a = RUGS[r]['carpet-m'](*size[r]).array(); Image.fromarray((a * 255).astype(np.uint8)).save(os.path.join(OUT, 'rug-%s.png' % r))
        else: im = paint(r); p = os.path.join(ROOT, 'assets/%s-baked/alb-things.webp' % r); Image.fromarray(im).save(p, quality=86, method=6); print(r, os.path.getsize(p) // 1000, 'kB')
if __name__ == '__main__': main()
