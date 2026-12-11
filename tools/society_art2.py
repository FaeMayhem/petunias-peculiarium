# 11 Dec 2026, afternoon. Guest-room additions (Marie):
#  - a DRESSER in every guest room (left wall, right of the desk)
#  - Marie's ivy: an ivy-vine wallpaper, an ivy quilt, ivy climbing round the window, a potted ivy on the dresser
#  - a room waiting for Max (green and black; he collects dragons, loves fantasy and all kinds of music; Marie hopes he'll voice Atticus):
#    a dragon wallpaper and a dragon-scale quilt, his dragons on a shelf (with an egg that hatches by date), a gramophone on a crate of
#    records, a hand-drawn map of a fantasy land, the Atticus script and a microphone and two inkwells on the dresser, a small door down
#    to Atticus's tunnels, a note on the pillow.
# Run AFTER tools/society_art.py:  python3 tools/society_art2.py
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import society_art as S
from society_art import WOOD, WOOD_D, WOOD_L, BRASS, BRASS_D, BRASS_L, A, save, shadow
from rooms_art3 import sphere, cylinder, vshade, leaf
from PIL import Image, ImageDraw

def lt(c, f=1.3): return tuple(min(255, int(v * f)) for v in c)
def dk(c, f=.6): return tuple(max(0, int(v * f)) for v in c)
IVY, IVY_D, IVY_L = (62, 110, 58), (36, 70, 38), (110, 160, 90)

_LEAF = {}
_IVY = [(0, -1.0), (.2, -.5), (.62, -.42), (.44, -.08), (.7, .16), (.34, .36), (0, .2)]
def _chaikin(pts, keep, n=2):
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            if i in keep: out.append(p)
            out += [(p[0] * .75 + q[0] * .25, p[1] * .75 + q[1] * .25), (p[0] * .25 + q[0] * .75, p[1] * .25 + q[1] * .75)]
        keep = set(); pts = out
    return pts
_half = _IVY + [(-x, y) for (x, y) in reversed(_IVY[1:-1])]
IVY_SHAPE = _chaikin(_half, {0, 2, 4, 8, 10}, 1)
def _leaf_sprite(s, ang, col):
    """a real ivy leaf: a long pointed top lobe, two pairs of side lobes, a notch where the stalk joins, pale veins.
    ang 0 = tip straight up. Drawn four times larger and shrunk, so the edges are smooth."""
    key = (round(s, 1), int(ang) % 360, col)
    if key in _LEAF: return _LEAF[key]
    K = 4; R = int(s * 1.1 * K) + 4; im = Image.new('RGBA', (2 * R, 2 * R), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    P = lambda x, y: (R + (x * ca - y * sa) * s * K, R + (x * sa + y * ca) * s * K)
    d.polygon([P(x, y) for (x, y) in IVY_SHAPE], fill=col + (255,))
    vein = tuple(min(255, int(v * 1.5 + 20)) for v in col)
    for (tx, ty) in ((0, -1.0), (.62, -.58), (-.62, -.58), (.78, .1), (-.78, .1)):
        d.line((P(0, .26), P(tx * .82, ty * .82 + .26 * .18)), fill=vein + (190,), width=max(1, K // 2))
    sp = im.resize((im.width // K, im.height // K), Image.LANCZOS)
    _LEAF[key] = sp; return sp
def ivy_leaf(d, x, y, s, ang, col):
    img = getattr(d, '_image', None)
    if img is None or img.mode != 'RGBA':
        pts = []
        for k, r in enumerate([1.0, .55, .8, .5, .62, .5, .8, .55]):
            a = math.radians(ang - 90 + k * 45); pts.append((x + r * s * math.cos(a), y + r * s * math.sin(a)))
        d.polygon(pts, fill=col + (A,)); return
    sp = _leaf_sprite(s, ang, col); w, h = sp.size; x0, y0 = int(x - w / 2), int(y - h / 2)
    cx0, cy0 = max(0, -x0), max(0, -y0); cx1, cy1 = min(w, img.width - x0), min(h, img.height - y0)
    if cx1 <= cx0 or cy1 <= cy0: return
    img.alpha_composite(sp.crop((cx0, cy0, cx1, cy1)), (x0 + cx0, y0 + cy0))

def vine(d, pts, leaf_every=3, s=9, col=IVY, stem=(70, 60, 36), rnd=None, width=2):
    rnd = rnd or random.Random(1)
    d.line(pts, fill=stem + (A,), width=width)
    for i in range(1, len(pts), leaf_every):
        x, y = pts[i]; side = 1 if i % 2 else -1
        ivy_leaf(d, x + side * s * .7, y, s * rnd.uniform(.8, 1.15), rnd.randint(0, 359), rnd.choice([col, lt(col, 1.2), dk(col, .85)]))

def wavy(x0, y0, x1, y1, amp=8, n=24, phase=0.0):
    return [(x0 + (x1 - x0) * t / n + amp * math.sin(t * .9 + phase) * (1 if x1 == x0 else 0), y0 + (y1 - y0) * t / n + amp * math.sin(t * .9 + phase) * (1 if y1 == y0 else 0)) for t in range(n + 1)]

def dragon_shape(d, x, y, s, col, flip=False, outline=None):
    """a small stylised dragon in profile: body, neck, head, a bat wing, a curled tail"""
    f = -1 if flip else 1
    P = lambda px, py: (x + f * px * s, y + py * s)
    body = [P(-10, 2), P(-4, -4), P(6, -4), P(12, 2), P(6, 8), P(-6, 8)]
    d.polygon(body, fill=col + (A,), outline=outline)
    d.polygon([P(8, -2), P(16, -14), P(20, -14), P(12, 2)], fill=col + (A,))                 # neck
    d.polygon([P(15, -17), P(24, -16), P(27, -13), P(19, -11)], fill=col + (A,))             # head
    d.polygon([P(16, -16), P(14, -22), P(18, -17)], fill=col + (A,))                         # horn
    d.polygon([P(-2, -4), P(-8, -22), P(0, -16), P(4, -24), P(8, -14), P(12, -20), P(8, -4)], fill=col + (A,))   # wing
    d.line([P(-10, 2), P(-18, 6), P(-22, 0), P(-19, -5), P(-15, -3)], fill=col + (A,), width=max(1, int(2 * s)))   # tail
    for lx in (-6, 6): d.line([P(lx, 8), P(lx, 13)], fill=col + (A,), width=max(1, int(2 * s)))

# ---------------- wallpapers: 'ivy' (Marie) and 'dragon' (Max) ----------------
S.PAPERS['ivy'] = ((34, 46, 38), (46, 62, 48), IVY)
S.PAPERS['dragon'] = ((16, 20, 18), (30, 56, 40), (52, 104, 66))
_paper = S.paper
def paper(d, kind):
    if kind not in ('ivy', 'dragon'): return _paper(d, kind)
    c1, c2, m = S.PAPERS[kind]
    d.rectangle((0, 0, S.W, S.RAIL_Y), fill=c1 + (A,))
    rnd = random.Random(31 if kind == 'ivy' else 47)
    if kind == 'ivy':                       # trailing ivy in columns on deep green, a faint stripe between
        for x in range(30, S.W, 104):
            d.line((x + 52, 0, x + 52, S.RAIL_Y), fill=c2 + (A,), width=2)
            pts = [(x + 12 * math.sin(t / 26), t) for t in range(-10, S.RAIL_Y + 10, 6)]
            d.line(pts, fill=(96, 84, 52, A), width=2)
            for i in range(0, len(pts), 5):
                px, py = pts[i]; side = 1 if (i // 5) % 2 else -1
                lx, ly = px + side * 14, py + 6
                d.line((px, py, lx, ly), fill=(96, 84, 52, A), width=1)
                ivy_leaf(d, lx + side * 4, ly + 2, rnd.uniform(10, 14), side * rnd.randint(25, 55), rnd.choice([m, lt(m, 1.15), dk(m, .85)]))
    else:                                   # green damask on black, a small dragon in every other medallion
        for y in range(48, S.RAIL_Y, 104):
            for i, x in enumerate(range(40 + (y // 104 % 2) * 52, S.W, 104)):
                d.polygon([(x, y - 34), (x + 22, y), (x, y + 34), (x - 22, y)], outline=c2 + (A,), width=3)
                d.arc((x - 36, y - 12, x - 8, y + 22), 200, 340, fill=c2 + (A,), width=3); d.arc((x + 8, y - 12, x + 36, y + 22), 200, 340, fill=c2 + (A,), width=3)
                if (i + y // 104) % 2 == 0: dragon_shape(d, x - 2, y + 6, .9, m, flip=bool(i % 2))
                else: d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(150, 120, 60, A))
    d.rectangle((0, 50, S.W, 58), fill=(70, 46, 30, A))
S.paper = paper

# ---------------- quilts: 'ivy' and 'scales' (drawn over the velvet bed so the bedstead matches) ----------------
def quilt_bed(name, draw):
    S.bed('velvet'); src = os.path.join(S.OUT, 'bed-velvet.png'); im = Image.open(src).convert('RGBA')
    w, h = im.size; qx0, qy0, qx1, qy1 = 30, 160, 330, 262
    q = Image.new('RGBA', (w, h), (0, 0, 0, 0)); qd = ImageDraw.Draw(q); draw(qd, qx0, qy0, qx1, qy1)
    mask = Image.new('L', (w, h), 0); ImageDraw.Draw(mask).polygon([(qx0, qy0 + 6), (qx1, qy0), (qx1 + 6, qy1), (qx0 - 6, qy1 + 6)], fill=255)
    im.paste(q, (0, 0), mask); d = ImageDraw.Draw(im)
    d.line((qx0, qy0 + 6, qx1, qy0), fill=(255, 255, 255, 60), width=3)
    d.rectangle((40, 236, 352, 250), fill=(30, 28, 30, A))
    save(im, 'bed-' + name)
def q_ivy(qd, x0, y0, x1, y1):
    qd.rectangle((x0, y0, x1, y1), fill=(226, 222, 204, A)); rnd = random.Random(5)
    for y in range(y0 + 14, y1, 34):
        pts = [(x, y + 6 * math.sin(x / 14)) for x in range(x0, x1 + 1, 10)]
        vine(qd, pts, leaf_every=2, s=7, col=IVY, stem=(90, 90, 50), rnd=rnd)
    qd.rectangle((x0, y1 - 14, x1, y1), fill=IVY_D + (A,))
def q_scales(qd, x0, y0, x1, y1):
    qd.rectangle((x0, y0, x1, y1), fill=(14, 18, 16, A))
    for r, y in enumerate(range(y0, y1 + 20, 14)):
        for x in range(x0 - 10 + (r % 2) * 11, x1 + 20, 22):
            qd.pieslice((x - 11, y - 11, x + 11, y + 11), 0, 180, fill=(36, 92, 54, A) if (x + y) % 3 else (54, 120, 70, A), outline=(10, 30, 18, A))
    qd.rectangle((x0, y0 + 8, x1, y0 + 14), fill=(150, 120, 60, A))

# ---------------- the dresser (every room) and Marie's potted ivy ----------------
def dresser():
    k = 2; w, h = 232 * k, 260 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    shadow(im, (8 * k, 236 * k, 224 * k, 258 * k), 8 * k, 140, True); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v)
    d.rectangle(Sx(10, 16, 222, 30), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2 * k)          # the top
    d.rectangle(Sx(18, 30, 214, 236), fill=WOOD + (A,), outline=WOOD_D + (A,), width=3 * k)
    vshade(im, Sx(18, 30, 214, 40), WOOD_L, 1.0, .8); d = ImageDraw.Draw(im)
    for i, (y0, y1) in enumerate([(40, 84), (92, 136), (144, 188), (196, 228)]):
        d.rectangle(Sx(28, y0, 204, y1), fill=WOOD + (A,), outline=WOOD_D + (A,), width=2 * k)
        d.line(Sx(30, y0 + 2, 202, y0 + 2), fill=WOOD_L + (A,), width=k)
        for px in (70, 162):
            sphere(im, Sx(px - 7, (y0 + y1) / 2 - 7, px + 7, (y0 + y1) / 2 + 7), BRASS)
        d = ImageDraw.Draw(im)
    d.line(Sx(18, 232, 214, 232), fill=WOOD_D + (A,), width=2 * k)
    for fx in (24, 196): d.rectangle(Sx(fx, 236, fx + 14, 252), fill=WOOD_D + (A,))
    save(im, 'dresser')
def ivyplant():
    k = 2; w, h = 110 * k, 130 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v)
    rnd = random.Random(8)
    for (sx, sy, ex, ey) in [(55, 70, 10, 128), (55, 70, 100, 124), (55, 70, 30, 110), (55, 70, 84, 104)]:   # trailing strands over the pot's edge
        pts = [(sx + (ex - sx) * t / 10 + 6 * math.sin(t), sy + (ey - sy) * t / 10) for t in range(11)]
        vine(d, [(x * k, y * k) for (x, y) in pts], leaf_every=2, s=9 * k, col=IVY, stem=(70, 80, 40), rnd=rnd, width=2 * k)
    d.polygon(Sx(32, 66, 78, 66, 72, 110, 38, 110), fill=(170, 92, 60, A)); d.rectangle(Sx(28, 60, 82, 70), fill=(190, 108, 72, A))
    for _ in range(16):
        x, y = rnd.randint(30, 80), rnd.randint(18, 64); ivy_leaf(d, x * k, y * k, 11 * k, rnd.randint(0, 359), rnd.choice([IVY, IVY_L, IVY_D]))
    save(im, 'ivyplant')
def ivywindow():
    """ivy climbing round the guest-room window (right wall: window 70,120-300,440). A full-wall overlay."""
    im = Image.new('RGBA', (824, 820), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rnd = random.Random(11)
    left = [(40 + 10 * math.sin(t / 30), t) for t in range(600, 70, -14)]
    top = [(t, 72 + 8 * math.sin(t / 26)) for t in range(40, 360, 14)]
    right = [(334 + 10 * math.sin(t / 28), t) for t in range(70, 420, 14)]
    sill = [(t, 470 + 6 * math.sin(t / 20)) for t in range(30, 120, 12)]
    for pts in (left, top, right, sill): vine(d, pts, leaf_every=1, s=13, col=IVY, stem=(66, 70, 40), rnd=rnd, width=3)
    for (x, y) in [(110, 96), (200, 84), (290, 110), (60, 300), (330, 240)]:        # a few strands hanging across the glass
        pts = [(x + 6 * math.sin(t / 3), y + t * 9) for t in range(8)]
        vine(d, pts, leaf_every=2, s=11, col=IVY_L, stem=(66, 70, 40), rnd=rnd, width=2)
    save(im, 'ivywin')

# ---------------- Max's things ----------------
def dragons():
    """his collection on a shelf under the window: five dragons of different makes, room for the egg"""
    k = 2; w, h = 290 * k, 170 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    Sx = lambda *v: tuple(int(x * k) for x in v)
    shadow(im, Sx(6, 140, 284, 160), 6 * k, 120); d = ImageDraw.Draw(im)
    d.rectangle(Sx(0, 128, 290, 142), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2 * k)
    for bx in (20, 262): d.polygon(Sx(bx - 6, 142, bx + 6, 142, bx + 6, 166, bx - 6, 148), fill=WOOD + (A,))
    figs = [(34, (40, 110, 60), False, 1.5, 'jade'), (88, (150, 40, 34), True, 1.25, 'red'), (150, (180, 150, 70), False, 1.9, 'brass'),
            (214, (60, 70, 110), True, 1.3, 'blue'), (262, (30, 30, 34), False, 1.15, 'black')]
    for (x, col, flip, s, _n) in figs:
        base_y = 128
        d.ellipse(Sx(x - 18, base_y - 6, x + 18, base_y + 4), fill=dk(col, .5) + (A,))
        dragon_shape(d, x * k, (base_y - 18 * s) * k, s * k, col, flip=flip, outline=dk(col, .5) + (A,))
        d.ellipse(Sx(x + (-14 if flip else 14) * s - 1, base_y - 34 * s - 1, x + (-14 if flip else 14) * s + 2, base_y - 34 * s + 2), fill=(255, 230, 120, A))   # a glint of an eye
    save(im, 'dragons')
def egg(stage):
    k = 2; w, h = 44 * k, 56 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v)
    d.ellipse(Sx(6, 48, 38, 56), fill=(60, 40, 30, A))
    if stage < 3:
        sphere(im, Sx(8, 6, 36, 52), (60, 120, 80) if stage < 2 else (70, 140, 90)); d = ImageDraw.Draw(im)
        for i in range(6): d.arc(Sx(10 + i * 3, 10 + i * 6, 30, 30 + i * 4), 200, 260, fill=(30, 70, 40, A), width=k)
        if stage >= 1: d.line(Sx(14, 20, 20, 26, 16, 32, 24, 36), fill=(20, 30, 20, A), width=k)
        if stage >= 2: d.line(Sx(26, 14, 22, 22, 28, 28), fill=(20, 30, 20, A), width=k); d.polygon(Sx(20, 26, 26, 22, 24, 30), fill=(10, 10, 10, A))
    else:   # hatched: shell halves and a tiny green dragon
        d.chord(Sx(6, 28, 24, 52), 0, 180, fill=(60, 120, 80, A)); d.chord(Sx(22, 30, 40, 54), 0, 180, fill=(60, 120, 80, A))
        dragon_shape(d, 22 * k, 30 * k, .9 * k, (90, 170, 100), outline=(30, 70, 40, A))
    save(im, 'egg-' + str(stage))
def gramophone():
    k = 2; w, h = 190 * k, 260 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    Sx = lambda *v: tuple(int(x * k) for x in v)
    shadow(im, Sx(6, 236, 184, 258), 6 * k, 140, True); d = ImageDraw.Draw(im)
    d.rectangle(Sx(10, 150, 180, 250), fill=(120, 90, 56, A), outline=(70, 50, 30, A), width=2 * k)      # the crate
    for x in range(24, 172, 10):                                                                       # record sleeves in it
        c = random.Random(x).choice([(150, 40, 40), (40, 60, 120), (200, 170, 60), (30, 30, 30), (90, 130, 80), (180, 100, 150)])
        d.rectangle(Sx(x, 132 + (x % 3) * 4, x + 8, 160), fill=c + (A,))
    d.rectangle(Sx(10, 160, 180, 172), fill=(140, 108, 70, A)); d.text(Sx(40, 196), 'RECORDS', fill=(60, 40, 20, A))
    d.rectangle(Sx(40, 98, 150, 134), fill=WOOD + (A,), outline=WOOD_D + (A,), width=2 * k)            # the box
    d.ellipse(Sx(48, 90, 142, 104), fill=(20, 20, 20, A)); d.ellipse(Sx(88, 94, 102, 100), fill=(160, 40, 40, A))
    d.line(Sx(130, 96, 112, 60), fill=BRASS_D + (A,), width=3 * k)
    # the horn: a flared green tulip horn, its mouth turned toward you and up
    d.polygon([Sx(118, 64), Sx(128, 70), Sx(96, 40), Sx(78, 26)], fill=(36, 92, 58, A))
    d.polygon([Sx(118, 66), Sx(22, 66), Sx(26, 8), Sx(104, 30)], fill=(40, 100, 64, A))
    d.ellipse(Sx(4, 2, 94, 82), fill=(44, 110, 70, A), outline=BRASS + (A,), width=3 * k)
    d.ellipse(Sx(22, 16, 76, 68), fill=(20, 50, 32, A)); d.ellipse(Sx(40, 32, 58, 52), fill=(8, 20, 12, A))
    for a in range(0, 360, 45): d.line(Sx(49 + 18 * math.cos(math.radians(a)), 42 + 16 * math.sin(math.radians(a)), 49 + 42 * math.cos(math.radians(a)), 42 + 38 * math.sin(math.radians(a))), fill=(30, 76, 48, A), width=k)
    d.line(Sx(130, 96, 120, 66), fill=BRASS_D + (A,), width=3 * k)
    save(im, 'gramophone')
def fantasymap(big=False):
    k = 3 if big else 1; w, h = 200 * k, 270 * k
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v)
    shadow(im, Sx(6, 8, 196, 266), 5 * k, 110); d = ImageDraw.Draw(im)
    d.rectangle(Sx(4, 4, 194, 262), fill=(226, 208, 164, A), outline=(150, 120, 70, A), width=2 * k)
    rnd = random.Random(77)
    coast = [Sx(40 + 30 * math.cos(t) + rnd.randint(-8, 8), 130 + 90 * math.sin(t) + rnd.randint(-8, 8)) for t in [i * math.pi / 12 for i in range(24)]]
    coast = [(x + 50 * k, y) for (x, y) in coast]
    d.polygon(coast, fill=(214, 190, 140, A), outline=(110, 80, 40, A))
    for (mx, my) in [(80, 90), (96, 84), (112, 96), (70, 150), (88, 146)]:                            # mountains
        d.polygon(Sx(mx - 10, my + 8, mx, my - 10, mx + 10, my + 8), outline=(90, 60, 30, A), fill=(200, 176, 128, A))
    for (fx, fy) in [(110, 170), (120, 178), (104, 182), (126, 166)]: d.ellipse(Sx(fx - 5, fy - 5, fx + 5, fy + 5), fill=(80, 110, 60, A))   # a forest
    d.line([Sx(70, 100), Sx(80, 130), Sx(100, 140), Sx(96, 200)], fill=(60, 90, 140, A), width=2 * k)                                    # a river
    d.rectangle(Sx(94, 196, 102, 206), fill=(120, 40, 40, A)); d.polygon(Sx(92, 196, 98, 188, 104, 196), fill=(120, 40, 40, A))        # a tower
    dragon_shape(d, 160 * k, 230 * k, 1.1 * k, (140, 40, 40), outline=(80, 20, 20, A))
    d.text(Sx(118, 246), 'here be', fill=(100, 30, 30, A)); d.text(Sx(118, 254), 'dragons', fill=(100, 30, 30, A))
    for a in range(0, 360, 90): d.line(Sx(30, 230, 30 + 14 * math.cos(math.radians(a)), 230 + 14 * math.sin(math.radians(a))), fill=(90, 60, 30, A), width=k)   # compass
    d.text(Sx(26, 210), 'N', fill=(90, 60, 30, A))
    d.text(Sx(60, 20), 'A LAND NOT', fill=(90, 50, 30, A)); d.text(Sx(60, 32), 'ON ANY CHART', fill=(90, 50, 30, A))
    for (px, py) in [(10, 10), (186, 10), (10, 252), (186, 252)]: sphere(im, Sx(px - 4, py - 4, px + 4, py + 4), BRASS)
    save(im, 'fantasymap-big' if big else 'fantasymap')
def maxdesk():
    """what waits on top of Max's dresser: the Atticus script tied with ribbon, two inkwells and a shared notebook, a ribbon microphone"""
    k = 2; w, h = 232 * k, 120 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v)
    # the script, tied with green ribbon
    d.polygon(Sx(8, 104, 92, 98, 98, 116, 12, 120), fill=(236, 228, 206, A)); d.polygon(Sx(10, 100, 94, 94, 98, 104, 12, 110), fill=(246, 240, 222, A))
    d.text(Sx(20, 100), 'ATTICUS', fill=(60, 30, 20, A))
    d.line(Sx(60, 92, 62, 116), fill=(40, 110, 64, A), width=3 * k); d.ellipse(Sx(54, 88, 70, 98), outline=(40, 110, 64, A), width=2 * k)
    # the notebook and two inkwells
    d.rectangle(Sx(104, 100, 162, 116), fill=(20, 40, 28, A), outline=(10, 20, 14, A)); d.line(Sx(133, 100, 133, 116), fill=(150, 120, 60, A), width=k)
    sphere(im, Sx(112, 80, 130, 100), (20, 24, 30)); sphere(im, Sx(138, 80, 156, 100), (20, 50, 30)); d = ImageDraw.Draw(im)
    d.line(Sx(124, 86, 138, 50), fill=(240, 236, 226, A), width=2 * k); d.line(Sx(146, 86, 160, 54), fill=(30, 30, 30, A), width=2 * k)   # a white quill and a black one
    # the ribbon microphone on its stand
    cylinder(im, Sx(196, 48, 204, 112), (40, 40, 44)); d = ImageDraw.Draw(im)
    d.ellipse(Sx(180, 108, 220, 118), fill=(30, 30, 34, A))
    d.rounded_rectangle(Sx(182, 8, 218, 54), 14 * k, fill=(170, 170, 176, A), outline=(80, 80, 86, A), width=2 * k)
    for y in range(14, 52, 4): d.line(Sx(186, y, 214, y), fill=(110, 110, 116, A), width=k)
    save(im, 'maxdesk')
def smalldoor():
    k = 2; w, h = 120 * k, 220 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v)
    d.rectangle(Sx(0, 0, 120, 220), fill=WOOD_D + (A,))
    d.rounded_rectangle(Sx(10, 10, 110, 220), 40 * k, fill=(52, 92, 60, A), outline=BRASS_D + (A,), width=3 * k)
    d.chord(Sx(10, 10, 110, 90), 180, 360, fill=(52, 92, 60, A))
    for y in (40, 110, 180): d.line(Sx(14, y, 106, y), fill=(34, 60, 40, A), width=2 * k)
    for y in (52, 168): d.rectangle(Sx(8, y, 26, y + 12), fill=(30, 30, 34, A))
    sphere(im, Sx(88, 120, 100, 132), BRASS); d = ImageDraw.Draw(im)
    d.text(Sx(48, 70), 'A.N.', fill=(150, 120, 60, A))
    save(im, 'smalldoor')
def note():
    k = 2; w, h = 60 * k, 44 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v)
    d.polygon(Sx(4, 12, 56, 4, 58, 36, 6, 42), fill=(240, 232, 210, A), outline=(170, 150, 120, A))
    d.line(Sx(4, 12, 32, 26, 56, 4), fill=(190, 176, 150, A), width=k)
    sphere(im, Sx(26, 20, 38, 32), (120, 20, 30)); d = ImageDraw.Draw(im)
    d.text(Sx(10, 30), 'Max', fill=(60, 40, 30, A))
    save(im, 'note-max')

if __name__ == '__main__':
    for kind in ('ivy', 'dragon'):
        for side in ('front', 'right', 'back', 'left'): S.gwall(kind, side)
    quilt_bed('ivy', q_ivy); quilt_bed('scales', q_scales); S.bed('velvet')
    dresser(); ivyplant(); ivywindow()
    dragons(); [egg(i) for i in range(4)]; gramophone(); fantasymap(); fantasymap(True); maxdesk(); smalldoor(); note()
    print('done')
