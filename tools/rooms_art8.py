# The front yard and the street (16 Dec 2026, Marie): "pots with plants, a cast-iron garden chair and table, a little umbrella,
# a watering can... like a North End backyard. And an actual pathway that walks away, so you can walk up to the cobblestones,
# take a right or a left, and follow it until you hit locked gates."
#   out    the front yard of Pickman House: the path runs out through the open gate to the street; pots, table, parasol, fig
#   street standing on the cobbles outside the gate: the houses opposite; the street running left and right; the house behind
#   gatel  up the hill: the burying ground's gates, chained          gater  down the hill: the Medical College gates, locked
# Drawn in one-point perspective so the street really goes away from you. Run: python3 tools/rooms_art8.py
import math, random, sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
from rooms_art2 import rowhouses, out_side, out_back, door
from rooms_art3 import sphere, cylinder, floorshadow, leaf, dk, lt
from rooms_art5 import iron_table, iron_chair
from PIL import Image, ImageDraw, ImageFilter

CX, HZ, F, EYE = 412, 470, 330, 1.6
def P(X, Y, Z): return (CX + F * X / Z, HZ + F * Y / Z)
def eb(a, b): return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
def quad(d, pts, col, outline=None): d.polygon([P(*p) for p in pts], fill=col + (A,), outline=(outline + (A,)) if outline else None)
BRICKS = [(96, 46, 36), (84, 40, 34), (104, 56, 42), (78, 44, 38)]

ALLEY = [(118, 58, 44), (104, 52, 40), (132, 72, 54), (96, 50, 42), (124, 66, 50)]
GRANITE, GRANITE_D, IRON_K = (176, 170, 160), (130, 124, 116), (22, 22, 24)
def facade_side(im, d, s, z0, z1, rnd, h=13.0):
    """a run of brick rowhouses along one side of the lane, from Marie's photo of a Beacon Hill alley (16 Dec): deep red brick
    in fine courses, granite lintels and sills, barred ground-floor windows, iron fire escapes on some, ivy, pots by the doors"""
    X = s * 4.2; z = z0
    while z < z1:
        w = rnd.uniform(4.0, 6.0); ze = min(z1, z + w); c = rnd.choice(ALLEY); hh = h + rnd.uniform(-1.5, 1.5)
        quad(d, [(X, EYE, z), (X, EYE, ze), (X, EYE - hh, ze), (X, EYE - hh, z)], c, dk(c, .5))
        y = EYE - .14                                                               # brick coursing
        while y > EYE - hh:
            a_, b_ = P(X, y, z), P(X, y, ze)
            if abs(a_[0] - b_[0]) > 3: d.line((a_, b_), fill=lt(c, 1.18) + (45,), width=1)
            y -= .16 if z > 4 else .12
        quad(d, [(X, EYE - hh, z), (X, EYE - hh, ze), (X, EYE - hh - .35, ze), (X, EYE - hh - .35, z)], (50, 34, 30))      # cornice
        quad(d, [(X, EYE - .9, z), (X, EYE - .9, ze), (X, EYE - 1.05, ze), (X, EYE - 1.05, z)], GRANITE_D)                  # a granite water table
        floors = int((hh - 1.5) // 2.6)
        for r in range(floors):
            y0 = EYE - 1.6 - r * 2.6
            for k in range(2):
                wz = z + .8 + k * (w - 1.8) / 2; lit = rnd.random() < .28
                quad(d, [(X, y0, wz), (X, y0, wz + .9), (X, y0 - 1.6, wz + .9), (X, y0 - 1.6, wz)], (238, 192, 112) if lit else (26, 28, 40), (60, 40, 34))
                quad(d, [(X, y0 - 1.6, wz - .12), (X, y0 - 1.6, wz + 1.02), (X, y0 - 1.85, wz + 1.02), (X, y0 - 1.85, wz - .12)], GRANITE)   # lintel
                quad(d, [(X, y0 + .02, wz - .08), (X, y0 + .02, wz + .98), (X, y0 + .14, wz + .98), (X, y0 + .14, wz - .08)], GRANITE)       # sill
                a_, b_ = P(X, y0 - .8, wz), P(X, y0 - .8, wz + .9); d.line((a_, b_), fill=(210, 200, 180, 160), width=1)
                if r == 0:                                                          # iron bars on the ground floor
                    for q in range(5): t = (q + .5) / 5; a_, b_ = P(X, y0, wz + .9 * t), P(X, y0 - 1.6, wz + .9 * t); d.line((a_, b_), fill=IRON_K + (A,), width=max(1, int(30 / max(wz, 1))))
        # a fire escape down the front of some houses: platforms at each floor, ladders between, railings
        if rnd.random() < .45 and floors >= 3:
            fz = z + w * .55; fx = X - s * .55
            for r in range(1, floors):
                y0 = EYE - 1.6 - r * 2.6 + .1
                quad(d, [(X, y0, fz - .2), (fx, y0, fz - .2), (fx, y0, fz + 1.4), (X, y0, fz + 1.4)], IRON_K)
                for t in (0, .5, 1): a_, b_ = P(fx, y0, fz - .2 + 1.6 * t), P(fx, y0 - .9, fz - .2 + 1.6 * t); d.line((a_, b_), fill=IRON_K + (A,), width=1)
                a_, b_ = P(fx, y0 - .9, fz - .2), P(fx, y0 - .9, fz + 1.4); d.line((a_, b_), fill=IRON_K + (A,), width=2)
                a_, b_ = P(fx - s * .1, y0, fz + 1.3), P(fx - s * .1, y0 + 2.5, fz - .1); d.line((a_, b_), fill=IRON_K + (A,), width=2)   # the ladder down
        dz = z + .25
        quad(d, [(X, EYE, dz), (X, EYE, dz + 1), (X, EYE - 2.4, dz + 1), (X, EYE - 2.4, dz)], (20, 16, 14))                       # door
        quad(d, [(X, EYE - 2.4, dz - .1), (X, EYE - 2.4, dz + 1.1), (X, EYE - 2.65, dz + 1.1), (X, EYE - 2.65, dz - .1)], GRANITE)
        for k in range(2): quad(d, [(X, EYE - k * .18, dz - .1), (X - s * (.5 - k * .2), EYE - k * .18, dz - .1), (X - s * (.5 - k * .2), EYE - k * .18, dz + 1.1), (X, EYE - k * .18, dz + 1.1)], GRANITE)   # granite steps
        if rnd.random() < .6:                                                       # ivy climbing beside the door
            iz = dz + (1.3 if rnd.random() < .5 else -.6); top = rnd.uniform(2.5, 6)
            for _ in range(int(40 * top)):
                yy = EYE - rnd.uniform(0, top); zz = iz + rnd.uniform(-.35, .35) * (1 + (EYE - yy) / top); px, py = P(X - s * .02, yy, zz)
                r_ = max(1, 6 / zz * 2); d.ellipse((px - r_, py - r_, px + r_, py + r_), fill=rnd.choice([(52, 96, 48), (70, 120, 56), (40, 80, 44)]) + (A,))
        for k in range(rnd.randint(0, 2)):                                          # pots by the door
            pz = dz + 1.2 + k * .5; a_, b_ = P(X - s * .25, EYE, pz), P(X - s * .25, EYE - .45, pz); r_ = max(2, 10 / pz * 2.4)
            d.polygon([(a_[0] - r_, b_[1]), (a_[0] + r_, b_[1]), (a_[0] + r_ * .7, a_[1]), (a_[0] - r_ * .7, a_[1])], fill=(150, 80, 52, A))
            d.ellipse((a_[0] - r_ * 1.4, b_[1] - r_ * 1.8, a_[0] + r_ * 1.4, b_[1] + r_ * .3), fill=rnd.choice([(60, 110, 56), (80, 130, 60)]) + (A,))
        z = ze + .05

def ground(im, d, z0, z1, rnd, cobble=True):
    GRANITE = (176, 170, 160)
    quad(d, [(-4.2, EYE, z0), (4.2, EYE, z0), (4.2, EYE, z1), (-4.2, EYE, z1)], (110, 70, 56))          # brick walks
    for s in (-1, 1):
        z = z0
        while z < z1:
            for k in range(3): x0 = s * (2.9 + k * .44); quad(d, [(x0, EYE, z + (k % 2) * .2), (x0 + s * .42, EYE, z + (k % 2) * .2), (x0 + s * .42, EYE, z + .4 + (k % 2) * .2), (x0, EYE, z + .4 + (k % 2) * .2)], rnd.choice([(126, 74, 58), (112, 66, 52), (134, 82, 64)]), (80, 50, 40))
            z += .42
        quad(d, [(s * 2.8, EYE, z0), (s * 2.95, EYE, z0), (s * 2.95, EYE, z1), (s * 2.8, EYE, z1)], GRANITE)                 # granite kerb
    quad(d, [(-2.8, EYE, z0), (2.8, EYE, z0), (2.8, EYE, z1), (-2.8, EYE, z1)], (52, 50, 52))
    z = z0; row = 0
    while z < z1:
        dz = .32; x = -2.8 + (row % 2) * .2
        while x < 2.8:
            a, b = P(x, EYE, z), P(x + .36, EYE, z + dz)
            if abs(a[1] - b[1]) > 1.2: d.ellipse(eb(a, b), fill=rnd.choice([(70, 68, 70), (62, 60, 62), (80, 76, 76)]) + (A,))
            x += .4
        z += dz; row += 1

def lamp_at(im, X, Z, lit=True):
    d = ImageDraw.Draw(im)
    b, t = P(X, EYE, Z), P(X, EYE - 3.6, Z); w = max(2, 12 * 4 / Z)
    d.rectangle((b[0] - w / 2, t[1], b[0] + w / 2, b[1]), fill=(24, 24, 26, A))
    s = 1.6 * F / Z * .25
    d.polygon([(t[0] - s, t[1] - s * 1.4), (t[0] + s, t[1] - s * 1.4), (t[0] + s * .7, t[1]), (t[0] - s * .7, t[1])], fill=(250, 220, 150, A), outline=(24, 24, 26, A))
    d.polygon([(t[0] - s * 1.2, t[1] - s * 1.4), (t[0] + s * 1.2, t[1] - s * 1.4), (t[0], t[1] - s * 2)], fill=(24, 24, 26, A))
    if lit: glow(im, (t[0] - s * 5, t[1] - s * 5, t[0] + s * 5, t[1] + s * 4), (255, 210, 130), 90, max(6, s * 1.5))

def gates(im, Z, kind):
    """locked iron gates across the end of the street, between stone piers; what's behind them shows through the bars"""
    d = ImageDraw.Draw(im)
    # behind: the burying ground (a slope of old slate stones, a bare tree) or the Medical College (a dark front, one lit window)
    if kind == 'grave':
        quad(d, [(-4.2, EYE, Z + .2), (4.2, EYE, Z + .2), (4.2, EYE - 1.2, Z + 8), (-4.2, EYE - 1.2, Z + 8)], (40, 44, 40))
        rnd = random.Random(81)
        for k in range(26):
            x = rnd.uniform(-3.8, 3.8); z = Z + rnd.uniform(1, 7); y = EYE - (z - Z) * .15; h = rnd.uniform(.6, 1.1); w = rnd.uniform(.35, .55)
            a, b = P(x - w / 2, y - h, z), P(x + w / 2, y, z)
            d.rectangle((a[0], a[1] + (b[0] - a[0]) * .4, b[0], b[1]), fill=(58, 62, 66, A)); d.pieslice((a[0], a[1], b[0], a[1] + (b[0] - a[0]) * .8), 180, 360, fill=(58, 62, 66, A))
        bx, by = P(2.2, EYE - .9, Z + 5)
        for k in range(7):
            ang = math.radians(-160 + k * 22); ln = 50 + (k % 3) * 18
            d.line((bx, by - 70, bx + ln * math.cos(ang), by - 70 + ln * math.sin(ang)), fill=(26, 24, 26, A), width=3)
        d.line((bx, by, bx, by - 80), fill=(26, 24, 26, A), width=7)
    else:
        quad(d, [(-4.2, EYE, Z + 3), (4.2, EYE, Z + 3), (4.2, EYE - 8, Z + 3), (-4.2, EYE - 8, Z + 3)], (52, 50, 56))
        for k in range(5):
            x = -3.4 + k * 1.6
            quad(d, [(x, EYE - 1, Z + 3), (x + .5, EYE - 1, Z + 3), (x + .5, EYE - 6.5, Z + 3), (x, EYE - 6.5, Z + 3)], (230, 200, 120) if k == 3 else (28, 30, 40))
        quad(d, [(-4.2, EYE - 8, Z + 3), (0, EYE - 9.5, Z + 3), (4.2, EYE - 8, Z + 3)], (70, 66, 72))   # pediment
    for s in (-1, 1):                                                                                         # stone piers with a ball on top
        quad(d, [(s * 2.2, EYE, Z), (s * 3.2, EYE, Z), (s * 3.2, EYE - 3.4, Z), (s * 2.2, EYE - 3.4, Z)], (150, 142, 130), (90, 84, 80))
        c = P(s * 2.7, EYE - 3.8, Z); r = .45 * F / Z; sphere(im, (c[0] - r, c[1] - r, c[0] + r, c[1] + r), (150, 142, 130)); d = ImageDraw.Draw(im)
        quad(d, [(s * 3.2, EYE, Z), (s * 4.2, EYE, Z), (s * 4.2, EYE - 1.8, Z), (s * 3.2, EYE - 1.8, Z)], (120, 112, 104))  # the wall beside
    for k in range(17):                                                                                       # the bars, spear-topped
        x = -2.2 + k * 4.4 / 16; a, b = P(x, EYE - 3.1, Z), P(x, EYE, Z)
        d.line((a, b), fill=IRON + (A,), width=max(2, int(.07 * F / Z))); d.polygon([(a[0] - 3, a[1]), (a[0], a[1] - 9 * 4 / Z), (a[0] + 3, a[1])], fill=IRON + (A,))
    for y in (EYE - 2.8, EYE - .3, EYE - 1.6): d.line((P(-2.2, y, Z), P(2.2, y, Z)), fill=IRON + (A,), width=max(2, int(.08 * F / Z)))
    m = P(0, EYE - 1.6, Z); r = .35 * F / Z                                                                     # chain and padlock
    for k in range(-4, 5):
        d.ellipse((m[0] + k * r * .5 - r * .3, m[1] - r * .2 + abs(k) * r * .1, m[0] + k * r * .5 + r * .3, m[1] + r * .2 + abs(k) * r * .1), outline=(140, 136, 130, A), width=max(1, int(r * .12)))
    d.rectangle((m[0] - r * .45, m[1] + r * .3, m[0] + r * .45, m[1] + r * 1.1), fill=BRASS + (A,)); d.arc((m[0] - r * .3, m[1] - r * .1, m[0] + r * .3, m[1] + r * .6), 180, 360, fill=(150, 146, 140, A), width=max(1, int(r * .12)))

def street_away(end, seed):
    """standing on the cobbles, looking along the street to its far end"""
    im, d = new(); rnd = random.Random(seed); ZE = 26
    ground(im, d, 1.0, ZE, rnd)
    for s in (-1, 1): facade_side(im, d, s, .6, ZE, rnd)
    for z in (5, 13, 21): lamp_at(im, -3.3, z); lamp_at(im, 3.3, z + 4)
    d = ImageDraw.Draw(im)
    if end in ('grave', 'college'): gates(im, ZE, end)
    else:   # back towards Pickman House: its lamp and its railings, small, at the far end
        quad(d, [(-4.2, EYE, ZE), (4.2, EYE, ZE), (4.2, EYE - 9, ZE), (-4.2, EYE - 9, ZE)], (110, 66, 50))
        quad(d, [(-1, EYE - .5, ZE), (1, EYE - .5, ZE), (1, EYE - 4, ZE), (-1, EYE - 4, ZE)], (26, 22, 24)); lamp_at(im, 2.4, ZE - .5)
    return im

def sky_cut(im, y=0):
    return im

# ---------------- THE FRONT YARD ----------------
def flag_path(im, d, rnd, z0, z1, hw=.85):
    z = z0
    while z < z1:
        dz = rnd.uniform(.5, .8)
        for x0, x1 in ((-hw, -hw * .05), (hw * .05, hw)) if rnd.random() < .6 else ((-hw, hw),):
            quad(d, [(x0, EYE, z), (x1, EYE, z), (x1, EYE, z + dz - .05), (x0, EYE, z + dz - .05)], rnd.choice([(150, 144, 134), (138, 132, 124), (160, 152, 140)]), (96, 90, 84))
        z += dz
def yard_bricks(im, d, rnd, z0, z1, X=6):
    quad(d, [(-X, EYE, z0), (X, EYE, z0), (X, EYE, z1), (-X, EYE, z1)], (80, 54, 46))
    z = z0; r = 0
    while z < z1:
        x = -X + (r % 2) * .25
        while x < X: quad(d, [(x, EYE, z), (x + .48, EYE, z), (x + .48, EYE, z + .22), (x, EYE, z + .22)], rnd.choice([(110, 70, 56), (100, 64, 52), (118, 76, 60)])); x += .5
        z += .24; r += 1
def potted(im, X, Z, kind, rnd):
    """a terracotta pot on the bricks at (X, Z) with something in it"""
    b = P(X, EYE, Z); s = F / Z; w = .55 * s
    floorshadow(im, b[0], b[1], w * 1.6, max(4, w * .25), 130); d = ImageDraw.Draw(im)
    d.polygon([(b[0] - w / 2, b[1] - w * .8), (b[0] + w / 2, b[1] - w * .8), (b[0] + w * .36, b[1]), (b[0] - w * .36, b[1])], fill=(176, 92, 58, A))
    d.rectangle((b[0] - w / 2 - 2, b[1] - w * .8 - w * .14, b[0] + w / 2 + 2, b[1] - w * .8), fill=(196, 110, 70, A))
    top = b[1] - w * .94
    if kind == 'geranium':
        for k in range(9): leaf(d, b[0], top, -180 + k * 22, w * .7, (60, 110, 60), .7)
        for k in range(5): x, y = b[0] + rnd.uniform(-w * .5, w * .5), top - rnd.uniform(w * .3, w * .7); sphere(im, (x - w * .12, y - w * .12, x + w * .12, y + w * .12), (200, 40, 50))
    elif kind == 'rosemary':
        for k in range(14): ang = -150 + k * 9 + rnd.uniform(-4, 4); d.line((b[0], top, b[0] + w * .9 * math.cos(math.radians(ang)), top + w * .9 * math.sin(math.radians(ang))), fill=(70, 100, 80, A), width=max(2, int(w * .05)))
    elif kind == 'basil':
        for k in range(12): leaf(d, b[0] + rnd.uniform(-w * .2, w * .2), top, -170 + k * 14, w * .45, (70, 140, 60), .8)
    elif kind == 'tomato':     # December: the vines are dry, tied to their stakes; one stubborn green tomato
        for sx in (-.25, .25): d.line((b[0] + sx * w, top, b[0] + sx * w, top - w * 1.8), fill=(130, 100, 60, A), width=max(2, int(w * .06)))
        for k in range(8): d.line((b[0] + rnd.uniform(-.3, .3) * w, top - k * w * .2, b[0] + rnd.uniform(-.4, .4) * w, top - (k + 1) * w * .2), fill=(110, 100, 60, A), width=max(1, int(w * .04)))
        sphere(im, (b[0] - w * .1, top - w * .9, b[0] + w * .1, top - w * .7), (110, 150, 70))
    elif kind == 'fig':        # a fig tree, wrapped up for the winter the way every North End fig is: burlap, twine, a bucket on top
        d.polygon([(b[0] - w * .45, top), (b[0] + w * .45, top), (b[0] + w * .35, top - w * 2.4), (b[0] - w * .35, top - w * 2.4)], fill=(150, 118, 74, A))
        for k in range(6): y = top - w * (.3 + k * .38); d.line((b[0] - w * .43, y, b[0] + w * .43, y + w * .05), fill=(90, 70, 40, A), width=max(1, int(w * .04)))
        d.polygon([(b[0] - w * .45, top - w * 2.4), (b[0] + w * .45, top - w * 2.4), (b[0] + w * .32, top - w * 2.9), (b[0] - w * .32, top - w * 2.9)], fill=(120, 124, 130, A))
    return im
def watering_can(im, cx, foot, s=1.0):
    d = ImageDraw.Draw(im); floorshadow(im, cx, foot, 110 * s, 12 * s, 130); d = ImageDraw.Draw(im)
    cylinder(im, (cx - 36 * s, foot - 70 * s, cx + 36 * s, foot), (110, 120, 110)); d = ImageDraw.Draw(im)
    d.line((cx + 30 * s, foot - 20 * s, cx + 90 * s, foot - 90 * s), fill=(100, 110, 100, A), width=int(9 * s))
    d.ellipse((cx + 80 * s, foot - 104 * s, cx + 104 * s, foot - 80 * s), fill=(90, 100, 90, A))
    d.arc((cx - 30 * s, foot - 110 * s, cx + 30 * s, foot - 50 * s), 180, 360, fill=(90, 100, 90, A), width=int(7 * s))
def parasol(im, cx, top, foot, w=300):
    d = ImageDraw.Draw(im)
    d.line((cx, top, cx, foot), fill=(60, 50, 40, A), width=6)
    pts = [(cx - w / 2, top + 70), (cx, top), (cx + w / 2, top + 70)]
    for k in range(6):                                                   # striped canvas, scalloped edge
        x0 = cx - w / 2 + k * w / 6; x1 = x0 + w / 6
        d.polygon([(cx, top), (x0, top + 70), (x1, top + 70)], fill=((200, 70, 60) if k % 2 else (236, 226, 204)) + (A,))
        d.pieslice((x0, top + 56, x1, top + 86), 0, 180, fill=((200, 70, 60) if k % 2 else (236, 226, 204)) + (A,))
    d.line(pts, fill=(120, 40, 36, A), width=2); sphere(im, (cx - 8, top - 16, cx + 8, top), BRASS)
def yard_left():
    im = out_side(65); d = ImageDraw.Draw(im); rnd = random.Random(66)
    parasol(im, 520, 300, 700, 340)
    iron_table(im, 520, 640, 790)
    d = ImageDraw.Draw(im); d.rectangle((486, 606, 520, 628), fill=(236, 230, 214, A)); d.ellipse((530, 600, 566, 630), fill=(236, 230, 214, A)); d.ellipse((538, 606, 558, 620), fill=(90, 50, 30, A))   # a book, a cup
    iron_chair(im, 360, 660, 796, 1); iron_chair(im, 690, 660, 796, -1)
    for x, k in ((90, 'fig'), (210, 'rosemary'), (790, 'basil')):
        potted_flat(im, x, 796, 90 if k == 'fig' else 70, k, rnd)
    return im
def potted_flat(im, cx, foot, w, kind, rnd):
    """the same pots, drawn flat on a side wall (no perspective): fake a Z so potted() sizes them"""
    Z = F * .55 / w; X = (cx - CX) * Z / F
    # place the pot's foot at the requested y by shifting: draw on a temp layer, then paste
    tmp = Image.new('RGBA', im.size, (0, 0, 0, 0)); potted(tmp, X, Z, kind, rnd)
    by = P(X, EYE, Z)[1]; sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.paste(tmp, (0, int(foot - by))); im.alpha_composite(sh)
def crow_yard(im):
    """16 Dec (Marie: Petunia gets on with animals, crows especially): a crow playground instead of a birdbath the birds ignore.
    A feeding post with a platform of peanuts, a perching branch nailed across it, a shallow water dish, and a saucer of
    shiny things the crows have brought her: buttons, a key, a thimble, a bit of foil."""
    from rooms_art9 import shaded
    WOOD_ = (110, 80, 50)
    floorshadow(im, 622, 796, 220, 16, 140)
    shaded(im, [(612, 560), (632, 560), (632, 796), (612, 796)], WOOD_, spec=.1)                     # the post
    shaded(im, [(540, 548), (704, 548), (704, 566), (540, 566)], (130, 96, 60), vert=True, spec=.2)  # the platform
    d = ImageDraw.Draw(im); d.rectangle((540, 538, 704, 548), fill=(100, 72, 44, A))
    rnd = random.Random(70)
    for k in range(18): x = rnd.uniform(552, 690); y = rnd.uniform(536, 546); d.ellipse((x - 5, y - 3, x + 5, y + 3), fill=(196, 160, 110, A))   # peanuts in the shell
    d.line((470, 470, 760, 452), fill=(90, 64, 40, A), width=9)                                      # a perching branch
    for (x, y, l, a_) in ((520, 466, 40, -40), (700, 455, 34, -140), (600, 461, 30, -60)): d.line((x, y, x + l * math.cos(math.radians(a_)), y + l * math.sin(math.radians(a_))), fill=(90, 64, 40, A), width=4)
    d.line((622, 456, 622, 560), fill=(90, 64, 40, A), width=6)
    shaded(im, [(660, 770), (760, 770), (750, 792), (670, 792)], (150, 146, 140), spec=.4)          # a water dish
    d = ImageDraw.Draw(im); d.ellipse((664, 764, 756, 780), fill=(80, 110, 130, A))
    d.ellipse((520, 770, 600, 794), fill=(230, 226, 214, A), outline=(160, 150, 130, A), width=2)   # the saucer of gifts
    for (x, y, c) in ((540, 778, (200, 170, 60)), (556, 782, (190, 196, 204)), (572, 776, (220, 220, 230)), (586, 782, (150, 40, 40))): d.ellipse((x - 5, y - 4, x + 5, y + 4), fill=c + (A,))
    d.line((548, 788, 566, 776), fill=BRASS + (A,), width=3); d.ellipse((544, 784, 552, 792), outline=BRASS + (A,), width=2)   # a little key
    d.rectangle((640, 580, 700, 600), fill=(226, 214, 186, A)); d.text((646, 584), 'CROWS ONLY', fill=(60, 30, 20, A))

def crow_sprite():
    """a crow, for the yard: glossy black, a sharp beak, a bright eye; drawn on its own so it can hop"""
    from rooms_art9 import shaded
    im = Image.new('RGBA', (120, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    shaded(im, [(20, 40), (80, 30), (100, 60), (70, 86), (24, 80)], (24, 24, 30), spec=.7)             # body
    shaded(im, [(4, 66), (30, 60), (32, 80), (0, 92)], (20, 20, 26), spec=.5)                           # tail
    sphere(im, (66, 16, 104, 52), (28, 28, 34), spec=.8); d = ImageDraw.Draw(im)                          # head
    d.polygon([(100, 30), (119, 36), (100, 42)], fill=(40, 40, 44, A)); d.ellipse((86, 26, 94, 34), fill=(30, 30, 30, A)); d.ellipse((88, 27, 92, 31), fill=(230, 230, 230, A))
    for x in (50, 62): d.line((x, 84, x - 2, 104), fill=(30, 30, 30, A), width=3); d.line((x - 2, 104, x + 6, 106), fill=(30, 30, 30, A), width=2)
    d.arc((28, 44, 74, 76), 180, 300, fill=(70, 80, 110, A), width=2)                                     # a blue-black sheen on the wing
    return im

def yard_right():
    im = out_side(67); d = ImageDraw.Draw(im); rnd = random.Random(68)
    for x in range(0, W, 32):                                       # a grapevine along the railings, bare for winter
        d.line((x, 520 + 6 * math.sin(x / 40), x + 32, 520 + 6 * math.sin((x + 32) / 40)), fill=(100, 72, 46, A), width=4)
        if x % 96 == 0: d.line((x, 520, x + 10, 600), fill=(100, 72, 46, A), width=3)
    crow_yard(im)
    for x, k in ((70, 'tomato'), (170, 'tomato'), (300, 'geranium'), (400, 'geranium'), (770, 'basil')): potted_flat(im, x, 796, 74, k, rnd)
    watering_can(im, 480, 796, .9)
    return im
def yard_front():
    im, d = new(); rnd = random.Random(69)
    # across the street, beyond the gate: the houses opposite, face on
    Zh = 15; quad(d, [(-30, EYE, Zh), (30, EYE, Zh), (30, EYE - 9, Zh), (-30, EYE - 9, Zh)], (90, 46, 38))
    x = -30
    while x < 30:
        w = rnd.uniform(4.5, 6.5); c = rnd.choice(BRICKS); hh = 9 + rnd.uniform(-1, 1.3)
        quad(d, [(x, EYE, Zh), (x + w, EYE, Zh), (x + w, EYE - hh, Zh), (x, EYE - hh, Zh)], c, (40, 20, 16))
        for r in range(3):
            for k in range(3):
                wx = x + .7 + k * (w - 1.4) / 3; wy = EYE - 3 - r * 2.4
                quad(d, [(wx, wy, Zh), (wx + .8, wy, Zh), (wx + .8, wy - 1.5, Zh), (wx, wy - 1.5, Zh)], (240, 196, 110) if rnd.random() < .3 else (24, 26, 40), (200, 190, 170))
        quad(d, [(x + w / 2 - .5, EYE, Zh), (x + w / 2 + .5, EYE, Zh), (x + w / 2 + .5, EYE - 2.2, Zh), (x + w / 2 - .5, EYE - 2.2, Zh)], (24, 18, 16)); x += w + .05
    quad(d, [(-30, EYE, 9), (30, EYE, 9), (30, EYE, Zh), (-30, EYE, Zh)], (110, 106, 100))                      # far pavement
    quad(d, [(-30, EYE, 7.2), (30, EYE, 7.2), (30, EYE, 9), (-30, EYE, 9)], (52, 50, 52))                          # the cobbled street, side to side
    z = 7.2; r = 0
    while z < 9:
        x = -12 + (r % 2) * .2
        while x < 12:
            a, b = P(x, EYE, z), P(x + .36, EYE, z + .28)
            d.ellipse(eb(a, b), fill=rnd.choice([(70, 68, 70), (62, 60, 62), (80, 76, 76)]) + (A,)); x += .4
        z += .28; r += 1
    quad(d, [(-30, EYE, 6.2), (30, EYE, 6.2), (30, EYE, 7.2), (-30, EYE, 7.2)], (118, 112, 106)); quad(d, [(-30, EYE, 7.1), (30, EYE, 7.1), (30, EYE, 7.25), (-30, EYE, 7.25)], (150, 146, 140))
    lamp_at(im, 1.9, 6.7); d = ImageDraw.Draw(im)
    # the yard: bricks, and the flagstone path out to the gate
    yard_bricks(im, d, rnd, 1.0, 6.0); flag_path(im, d, rnd, 1.0, 6.0)
    # railings along the front, with the gate standing open in the middle
    Zr = 6.0
    for k in range(-40, 41):
        x = k * .2
        if abs(x) < .9: continue
        a, b = P(x, EYE - 1.5, Zr), P(x, EYE, Zr); d.line((a, b), fill=IRON + (A,), width=4); d.polygon([(a[0] - 4, a[1]), (a[0], a[1] - 10), (a[0] + 4, a[1])], fill=IRON + (A,))
    for y in (EYE - 1.35, EYE - .15):
        for s in (-1, 1): d.line((P(s * .95, y, Zr), P(s * 9, y, Zr)), fill=IRON + (A,), width=5)
    for s in (-1, 1):                                                                       # gateposts, and the gate swung back into the yard
        a, b = P(s * .95, EYE - 1.8, Zr), P(s * .95, EYE, Zr); d.rectangle((a[0] - 6, a[1], a[0] + 6, b[1]), fill=IRON + (A,)); sphere(im, (a[0] - 9, a[1] - 16, a[0] + 9, a[1] + 2), IRON_L); d = ImageDraw.Draw(im)
        for k in range(6):
            zz = Zr - .15 - k * .14; xx = s * (.95 + .02 * k)
            a, b = P(xx, EYE - 1.4, zz), P(xx, EYE - .05, zz); d.line((a, b), fill=IRON + (A,), width=4)
        d.line((P(s * .95, EYE - 1.3, Zr), P(s * 1.05, EYE - 1.3, Zr - .9)), fill=IRON + (A,), width=4); d.line((P(s * .95, EYE - .2, Zr), P(s * 1.05, EYE - .2, Zr - .9)), fill=IRON + (A,), width=4)
    # pots along the path
    for (X, Z, k) in ((-1.5, 2.2, 'geranium'), (1.5, 2.4, 'geranium'), (-1.4, 3.8, 'rosemary'), (1.4, 4.0, 'basil'), (-2.6, 5.4, 'tomato'), (2.8, 5.2, 'fig')): potted(im, X, Z, k, rnd)
    return im

# ---------------- THE STREET, THE GATES ----------------
def street_front():
    im, d = new(); d.rectangle((0, 640, W, H), fill=(52, 50, 52, A)); d = rowhouses(im, d, 71)
    rnd = random.Random(72)
    for y in range(650, H, 14):
        for x in range(-((y // 14) % 2) * 12, W, 24): d.ellipse((x, y, x + 22, y + 12), fill=rnd.choice([(70, 68, 70), (62, 60, 62), (78, 74, 74)]) + (A,))
    d.rectangle((0, 636, W, 648), fill=(110, 106, 100, A))
    return im
def street_back():
    """Pickman House from the street: its railings across the front, the gate open, the path up to the stoop"""
    house = out_back().resize((560, 557), Image.LANCZOS)
    im, d = new(); left = out_side(73).crop((0, 0, 140, H)); im.alpha_composite(left, (0, 0)); im.alpha_composite(out_side(74).crop((684, 0, W, H)), (684, 0))
    im.alpha_composite(house, (132, 60)); d = ImageDraw.Draw(im)
    d.rectangle((0, 617, W, H), fill=(80, 54, 46, A))
    for y in range(617, H, 18):
        for x in range(-((y // 18) % 2) * 20, W, 40): d.rectangle((x + 1, y + 1, x + 39, y + 17), fill=(110, 70, 56, A))
    d.polygon([(370, 617), (454, 617), (520, H), (304, H)], fill=(146, 140, 130, A))
    for y in range(630, H, 34): d.line((370 - (y - 617) * .3, y, 454 + (y - 617) * .3, y), fill=(100, 94, 88, A), width=2)
    for x in range(0, W, 30):
        if 330 < x < 494: continue
        d.line((x, 560, x, 680), fill=IRON + (A,), width=5); d.polygon([(x - 6, 564), (x, 546), (x + 6, 564)], fill=IRON + (A,))
    for y in (570, 670): d.line((0, y, 330, y), fill=IRON + (A,), width=6); d.line((494, y, W, y), fill=IRON + (A,), width=6)
    for x in (330, 494): d.rectangle((x - 8, 540, x + 8, 680), fill=IRON + (A,)); sphere(im, (x - 12, 522, x + 12, 546), IRON_L); d = ImageDraw.Draw(im)
    return im
def gate_front(kind):
    im, d = new(); rnd = random.Random(75 if kind == 'grave' else 76)
    ground(im, d, 1.0, 3.2, rnd); gates(im, 3.2, kind)
    return im
def cobble_floor():
    im, d = new(824, 824, (52, 50, 52, A)); rnd = random.Random(77)
    for y in range(0, 824, 22):
        for x in range(-((y // 22) % 2) * 18, 824, 36): d.ellipse((x + 1, y + 1, x + 35, y + 21), fill=rnd.choice([(70, 68, 70), (62, 60, 62), (80, 76, 76)]) + (A,))
    return im
def out_floor8():
    im, d = new(824, 824, (80, 54, 46, A)); rnd = random.Random(78)
    for y in range(0, 824, 24):
        for x in range(-((y // 24) % 2) * 26, 824, 52): d.rectangle((x + 1, y + 1, x + 51, y + 23), fill=rnd.choice([(110, 70, 56), (100, 64, 52), (118, 76, 60)]) + (A,))
    for y in range(0, 412, 46):                                                    # the flagstone path, running out to the gate (the front)
        d.rectangle((330, y + 2, 494, y + 44), fill=rnd.choice([(150, 144, 134), (138, 132, 124), (160, 152, 140)]) + (A,), outline=(96, 90, 84, A))
    return im

if __name__ == '__main__':
    crow_sprite().save(os.path.join(OUT, 'yard-crow.png'))
    save(yard_front(), 'out-front'); save(yard_left(), 'out-left'); save(yard_right(), 'out-right'); save(out_floor8(), 'out-floor')
    save(street_front(), 'street-front'); save(street_away('grave', 79), 'street-left'); save(street_away('college', 80), 'street-right'); save(street_back(), 'street-back')
    save(cobble_floor(), 'street-floor')
    for k, kind in (('gatel', 'grave'), ('gater', 'college')):
        save(gate_front(kind), k + '-front'); save(out_side(82 if kind == 'grave' else 83), k + '-left'); save(out_side(84 if kind == 'grave' else 85), k + '-right')
        save(street_away('home', 86 if kind == 'grave' else 87), k + '-back'); save(cobble_floor(), k + '-floor')
    for r in ('street', 'gatel', 'gater'): shutil.copy(os.path.join(OUT, 'out-ceiling.png'), os.path.join(OUT, r + '-ceiling.png'))
