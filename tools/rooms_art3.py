# 11 Dec 2026, morning: Marie's walk-through round two.
# Map room (Boston inset, a proper globe, a ceiling), real stairs (hall, landing, attic), the library off the parlor,
# Petunia's private rooms behind the Lantern & Lancet cupboard, the glasshouse off the kitchen, the dumbwaiter.
# Run AFTER rooms_art.py and rooms_art2.py:  python3 tools/rooms_art.py && python3 tools/rooms_art2.py && python3 tools/rooms_art3.py
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa: F401,F403
import rooms_art2 as R2
from rooms_art2 import door, kitwall, mapwall, landwall, atticwall
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

# ---------------- shading helpers: things lit from the upper left, so they look round, not cut from paper ----------------
def sphere(im, box, col, light=(-.45, -.55), spec=.55):
    x0, y0, x1, y1 = [int(v) for v in box]; w, h = x1 - x0, y1 - y0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx + .5 - w / 2) / (w / 2); ny = (yy + .5 - h / 2) / (h / 2); r2 = nx * nx + ny * ny
    inside = r2 <= 1; nz = np.sqrt(np.clip(1 - r2, 0, 1))
    lx, ly = light; lz = math.sqrt(max(0, 1 - lx * lx - ly * ly))
    lam = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    shade = .38 + .78 * lam
    s = np.clip(lam, 0, 1) ** 24 * spec * 255
    c = np.array(col, np.float32)[None, None, :] * shade[..., None] + s[..., None]
    a = np.where(inside, 255, 0).astype(np.uint8)
    tile = np.dstack([np.clip(c, 0, 255).astype(np.uint8), a])
    t = Image.fromarray(tile, 'RGBA'); im.alpha_composite(t, (x0, y0))
def cylinder(im, box, col, horizontal=False):
    """a vertical (or horizontal) round thing: light on the left (top), dark on the far edge"""
    x0, y0, x1, y1 = [int(v) for v in box]; w, h = x1 - x0, y1 - y0
    n = h if horizontal else w
    t = (np.arange(n, dtype=np.float32) + .5) / n * 2 - 1
    nz = np.sqrt(np.clip(1 - t * t, 0, 1)); lam = np.clip(-.5 * t + .85 * nz, 0, 1)
    shade = .42 + .75 * lam + (lam ** 18) * .35
    c = np.clip(np.array(col, np.float32)[None, :] * shade[:, None], 0, 255).astype(np.uint8)
    if horizontal: arr = np.repeat(c[:, None, :], w, axis=1)
    else: arr = np.repeat(c[None, :, :], h, axis=0)
    arr = np.dstack([arr, np.full(arr.shape[:2], 255, np.uint8)])
    im.alpha_composite(Image.fromarray(arr, 'RGBA'), (x0, y0))
def vshade(im, box, col, top=1.15, bot=.7):
    x0, y0, x1, y1 = [int(v) for v in box]; w, h = x1 - x0, y1 - y0
    f = np.linspace(top, bot, h, dtype=np.float32)
    c = np.clip(np.array(col, np.float32)[None, :] * f[:, None], 0, 255).astype(np.uint8)
    arr = np.repeat(c[:, None, :], w, axis=1); arr = np.dstack([arr, np.full((h, w), 255, np.uint8)])
    im.alpha_composite(Image.fromarray(arr, 'RGBA'), (x0, y0))
def floorshadow(im, cx, y, w, h=26, alpha=150):
    shadow(im, (cx - w / 2, y - h / 2, cx + w / 2, y + h / 2), 10, alpha, ellipse=True)
def dk(c, f=.6): return tuple(max(0, int(v * f)) for v in c)
def lt(c, f=1.3): return tuple(min(255, int(v * f)) for v in c)

# ---------------- real stairs: seen from the front, going up away from you ----------------
EYE = 410
def stairs_up(im, x0, x1, ybot, n, rise0, k, tread, riser, runner=(140, 40, 44), wall=(30, 20, 14), depth=.55, rail=True, top_glow=None):
    d = ImageDraw.Draw(im)
    cx = (x0 + x1) / 2; w0 = x1 - x0
    steps = []; y = ybot; w = w0; r = rise0
    for i in range(n):
        t = r * depth * max(0.0, min(1.0, (y - EYE) / 260.0 + .15))
        steps.append((cx - w / 2, cx + w / 2, y, r, t)); y = y - r - t; w *= k; r *= k
    ytop = y
    # the stairwell around the flight
    d.polygon([(x0, ybot), (steps[-1][0], ytop), (steps[-1][1], ytop), (x1, ybot)], fill=wall + (A,))
    d.rectangle((steps[-1][0], ytop - 140 * k ** n - 40, steps[-1][1], ytop), fill=dk(wall, .7) + (A,))
    if top_glow: glow(im, (cx - 80, ytop - 120, cx + 80, ytop + 20), top_glow, 90, 26); d = ImageDraw.Draw(im)
    for (l, rr, yb, rs, tr) in steps:                                                       # risers and treads, nearest last
        pass
    for (l, rr, yb, rs, tr) in reversed(steps):
        d.rectangle((l, yb - rs, rr, yb), fill=riser + (A,))
        d.rectangle((l, yb - rs - tr, rr, yb - rs), fill=tread + (A,))
        d.line((l, yb - rs, rr, yb - rs), fill=lt(tread, 1.25) + (A,), width=max(1, int(rs * .12)))     # the nosing catches the light
        d.line((l, yb, rr, yb), fill=dk(riser, .6) + (A,), width=max(1, int(rs * .08)))
        rw = (rr - l) * .56; rl = (l + rr) / 2 - rw / 2
        d.rectangle((rl, yb - rs, rl + rw, yb), fill=dk(runner, .82) + (A,))
        d.rectangle((rl, yb - rs - tr, rl + rw, yb - rs), fill=runner + (A,))
        if rs > 6: d.line((rl - 3, yb - rs, rl + rw + 3, yb - rs), fill=BRASS_L + (A,), width=max(1, int(rs * .1)))   # stair rod
    # the stringers either side
    d.line([(s[0], s[2]) for s in steps] + [(steps[-1][0], ytop)], fill=dk(tread, .55) + (A,), width=6)
    d.line([(s[1], s[2]) for s in steps] + [(steps[-1][1], ytop)], fill=dk(tread, .55) + (A,), width=6)
    if rail:
        pts = []
        for (l, rr, yb, rs, tr) in steps:
            h = rs * 3.4; pts.append((l - 4, yb - rs - h))
            d.line((l + 6, yb - rs, l + 6, yb - rs - h), fill=dk(tread, .5) + (A,), width=max(2, int(rs * .14)))
        d.line(pts, fill=dk(tread, .45) + (A,), width=10); d.line([(p[0], p[1] - 3) for p in pts], fill=lt(tread, 1.2) + (A,), width=3)
        l, rr, yb, rs, tr = steps[0]; h = rs * 3.8
        cylinder(im, (l - 20, yb - rs - h, l + 16, yb + 4), dk(tread, .8))                     # newel post
        sphere(im, (l - 26, yb - rs - h - 30, l + 22, yb - rs - h + 10), lt(tread, 1.05))
    return ytop

def stairs_down(im, x0, x1, ybot, n, k, tread, wall=(20, 14, 10), runner=(70, 40, 60), glow_col=(255, 200, 130)):
    """looking down a flight from the top: tread tops getting smaller and darker toward the lit hall below"""
    d = ImageDraw.Draw(im); cx = (x0 + x1) / 2
    d.rectangle((x0, 300, x1, ybot), fill=wall + (A,))
    y = ybot; w = (x1 - x0); dpt = 64; steps = []
    for i in range(n):
        steps.append((cx - w / 2, cx + w / 2, y, dpt, i)); y -= dpt; w *= k; dpt *= k
    glow(im, (cx - w * 2, y - 60, cx + w * 2, y + 80), glow_col, 110, 30); d = ImageDraw.Draw(im)
    for (l, r, yb, dp, i) in reversed(steps):
        f = 1 - i / (n + 2) * .7
        d.rectangle((l, yb - dp, r, yb), fill=dk(tread, f) + (A,))
        d.line((l, yb - 2, r, yb - 2), fill=lt(dk(tread, f), 1.35) + (A,), width=max(2, int(dp * .12)))
        rw = (r - l) * .5; d.rectangle((cx - rw / 2, yb - dp, cx + rw / 2, yb), fill=dk(runner, f) + (A,))
    return y

# =====================================================================================================
# THE MAP ROOM, round two
# =====================================================================================================
def map_front3():
    im = R2.map_front(); d = ImageDraw.Draw(im)
    # a Boston inset, lower left: the Shawmut peninsula, the Charles, the harbour islands
    bx0, by0, bx1, by1 = 96, 196, 360, 420
    shadow(im, (bx0, by0, bx1, by1), 6, 120); d = ImageDraw.Draw(im)
    d.rectangle((bx0, by0, bx1, by1), fill=(176, 196, 186, A), outline=(90, 70, 40, A), width=3)
    d.polygon([(bx0, by0 + 40), (150, by0 + 34), (178, 260), (210, 250), (244, 258), (262, 280), (258, 312), (236, 330), (206, 336), (190, 360), (170, 420), (bx0, by1)], fill=(214, 196, 150, A))   # the peninsula and the mainland
    d.polygon([(bx0, by0), (bx1, by0), (bx1, by0 + 30), (280, 236), (250, 232), (214, 236), (178, 232), (150, by0 + 24), (bx0, by0 + 24)], fill=(214, 196, 150, A))   # Charlestown and Cambridge shore
    d.line([(bx0, by0 + 30), (150, by0 + 30), (180, 244), (214, 243), (250, 245)], fill=(120, 150, 150, A), width=6)     # the Charles
    for (x, y, rx, ry) in [(300, 300, 14, 8), (316, 336, 18, 10), (290, 360, 10, 6), (330, 380, 12, 7), (276, 330, 8, 5)]:   # harbour islands
        d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(204, 186, 140, A), outline=(110, 90, 60, A))
    d.rectangle((bx0 + 6, by1 - 26, bx0 + 96, by1 - 6), fill=(236, 226, 196, A)); d.text((bx0 + 14, by1 - 22), 'BOSTON', fill=(80, 50, 30, A))
    d.line((bx1, by1 - 60, 448, 300), fill=(110, 90, 60, A), width=2)                       # a line to where Boston sits on the big chart
    return im
def map_right3():
    im, d = mapwall()
    for y in (240, 400):                                                                        # two shelves with real depth
        d.rectangle((360, y, 780, y + 10), fill=OAK_L + (A,)); d.rectangle((360, y + 10, 780, y + 20), fill=OAK_D + (A,))
        shadow(im, (366, y + 18, 774, y + 34), 6, 110); d = ImageDraw.Draw(im)
    d.rectangle((420, 90, 720, 130), fill=(222, 210, 180, A), outline=OAK_D + (A,), width=3); d.text((452, 104), 'SOUVENIRS OF THE ROUTE', fill=(60, 40, 20, A))
    # the globe on its stand: a round shadow, a shaded sphere with real continents, a brass meridian
    floorshadow(im, 180, 796, 170, 26, 160)
    cylinder(im, (172, 610, 188, 790), OAK_D); d = ImageDraw.Draw(im)
    d.polygon([(110, 800), (250, 800), (200, 776), (160, 776)], fill=OAK_D + (A,))
    for a in (-1, 1): d.line((180, 786, 180 + a * 70, 800), fill=OAK_D + (A,), width=8)
    gl = Image.new('RGBA', (180, 180), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    g.ellipse((0, 0, 179, 179), fill=(64, 104, 132, A))
    land = (186, 168, 112, A)
    g.polygon([(22, 40), (50, 26), (72, 34), (80, 54), (66, 70), (58, 92), (46, 84), (36, 64), (20, 58)], fill=land)              # North America
    g.polygon([(64, 100), (80, 96), (92, 110), (86, 140), (74, 166), (68, 150), (66, 124)], fill=land)                              # South America
    g.polygon([(108, 44), (126, 36), (150, 40), (168, 58), (176, 80), (150, 70), (130, 64), (118, 60)], fill=land)                  # Europe and Asia, turning away
    g.polygon([(112, 74), (134, 72), (148, 92), (142, 124), (128, 140), (118, 120), (106, 96)], fill=land)                           # Africa
    g.polygon([(40, 10), (90, 4), (130, 10), (100, 18), (60, 18)], fill=(230, 232, 228, A))                                       # the ice
    for yy in (45, 90, 135): g.arc((4, yy - 40, 175, yy + 40), 0, 180, fill=(220, 210, 170, 90), width=1)
    g.line((90, 0, 90, 180), fill=(220, 210, 170, 70), width=1)
    g.ellipse((62, 58, 70, 66), fill=(120, 20, 24, A))                                              # the skull somebody drew on Massachusetts (a dot, from here)
    arr = np.array(gl).astype(np.float32); hgt, wid = arr.shape[:2]
    yy, xx = np.mgrid[0:hgt, 0:wid].astype(np.float32); nx = (xx - 90) / 90; ny = (yy - 90) / 90; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    lam = np.clip(-.45 * nx - .55 * ny + .7 * nz, 0, 1); sh = .4 + .8 * lam
    arr[..., :3] = np.clip(arr[..., :3] * sh[..., None] + (lam ** 30)[..., None] * 140, 0, 255)
    im.alpha_composite(Image.fromarray(arr.astype(np.uint8), 'RGBA'), (90, 420)); d = ImageDraw.Draw(im)
    d.arc((76, 406, 284, 614), 240, 120, fill=BRASS_D + (A,), width=9); d.arc((78, 408, 282, 612), 250, 100, fill=BRASS_L + (A,), width=3)
    return im
def star(d, cx, cy, r, pts=5, col=(226, 180, 70), out=(150, 104, 30), rot=-90):
    P = []
    for i in range(pts * 2):
        rr = r if i % 2 == 0 else r * .45; a = math.radians(rot + i * 180 / pts)
        P.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(P, fill=col + (A,), outline=out + (A,))
def map_ceiling3():
    """a painted night sky in the old manner: ultramarine, gold stars with fat points, a moon with a face, a sun with a face, a border"""
    im, d = new(824, 824, (30, 44, 110, A))
    vshade(im, (0, 0, 824, 824), (34, 50, 120), 1.05, .8); d = ImageDraw.Draw(im)
    rnd = random.Random(1300)
    # the border: a gold band with red rosettes, and a scalloped inner edge
    d.rectangle((0, 0, 824, 824), outline=(170, 120, 50, A), width=46)
    d.rectangle((46, 46, 778, 778), outline=(120, 30, 30, A), width=8)
    for t in range(23, 824, 52):
        for (x, y) in [(t, 23), (t, 801), (23, t), (801, t)]:
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(140, 30, 34, A), outline=(90, 20, 20, A)); d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(226, 180, 70, A))
    for t in range(54, 780, 40):
        for (x, y, a0) in [(t, 54, 0), (t, 770, 180), (54, t, 270), (770, t, 90)]:
            d.pieslice((x - 20, y - 20, x + 20, y + 20), a0, a0 + 180, fill=(170, 120, 50, A))
    # stars: big chubby ones, small ones, and a few with eight points
    placed = []
    def free(x, y, r):
        for (px, py, pr) in placed:
            if (px - x) ** 2 + (py - y) ** 2 < (pr + r + 8) ** 2: return False
        return True
    # the moon (crescent with a sleepy face) and the sun (round with a face and rays)
    mx, my = 250, 250
    d.ellipse((mx - 80, my - 80, mx + 80, my + 80), fill=(236, 220, 160, A), outline=(160, 120, 50, A), width=3)
    d.ellipse((mx - 40, my - 96, mx + 120, my + 64), fill=(34, 50, 120, A))
    d.arc((mx - 66, my - 30, mx - 36, my - 10), 0, 180, fill=(120, 80, 40, A), width=4)                         # a closed eye
    d.polygon([(mx - 78, my + 8), (mx - 92, my + 20), (mx - 74, my + 22)], fill=(236, 220, 160, A))              # nose
    d.arc((mx - 70, my + 24, mx - 40, my + 48), 200, 320, fill=(140, 50, 50, A), width=4)                       # a little smile
    placed.append((mx, my, 90))
    sx, sy = 590, 600
    for i in range(16):
        a = math.radians(i * 22.5); r1, r2 = 70, 112 if i % 2 == 0 else 92
        d.polygon([(sx + r1 * math.cos(a - .14), sy + r1 * math.sin(a - .14)), (sx + r2 * math.cos(a), sy + r2 * math.sin(a)), (sx + r1 * math.cos(a + .14), sy + r1 * math.sin(a + .14))], fill=(226, 170, 60, A), outline=(150, 100, 30, A))
    d.ellipse((sx - 72, sy - 72, sx + 72, sy + 72), fill=(236, 190, 80, A), outline=(160, 110, 40, A), width=3)
    for ex in (-26, 26): d.ellipse((sx + ex - 9, sy - 22, sx + ex + 9, sy - 8), fill=(255, 250, 230, A)); d.ellipse((sx + ex - 4, sy - 18, sx + ex + 4, sy - 10), fill=(60, 40, 20, A))
    d.polygon([(sx, sy - 6), (sx - 8, sy + 14), (sx + 6, sy + 14)], fill=(210, 150, 60, A)); d.arc((sx - 30, sy + 4, sx + 30, sy + 40), 20, 160, fill=(150, 60, 40, A), width=4)
    for ex in (-36, 36): d.ellipse((sx + ex - 10, sy + 4, sx + ex + 10, sy + 18), fill=(236, 150, 100, A))
    placed.append((sx, sy, 120))
    tries = 0
    while tries < 3000 and len(placed) < 80:
        tries += 1
        r = rnd.choice([10, 12, 14, 16, 22, 28]); x, y = rnd.randint(80, 744), rnd.randint(80, 744)
        if not free(x, y, r): continue
        placed.append((x, y, r)); star(d, x, y, r, 8 if r >= 22 and rnd.random() < .35 else 5, rot=-90 + rnd.randint(-15, 15))
    # a few tiny dots between, like gold leaf flecks
    for _ in range(140):
        x, y = rnd.randint(70, 754), rnd.randint(70, 754)
        if free(x, y, 2): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(226, 190, 100, A))
    return im
# =====================================================================================================
# THE STAIRS
# =====================================================================================================
def hall_back3():
    im, d = hallwall()
    # the opening for the staircase, with an architrave
    d.rectangle((40, 60, 552, 800), fill=OAK_D + (A,))
    ytop = stairs_up(im, 60, 532, 800, 13, 46, .9, tread=OAK_L, riser=OAK, runner=(140, 40, 44), wall=(70, 22, 26), top_glow=(255, 210, 140))
    d = ImageDraw.Draw(im)
    d.rectangle((40, 60, 60, 800), fill=OAK + (A,)); d.rectangle((532, 60, 552, 800), fill=OAK + (A,)); d.rectangle((40, 50, 552, 70), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    # the cellar door, right of the stairs
    d.rectangle((560, 404, 750, 800), fill=(24, 16, 10, A))
    d.rectangle((574, 418, 736, 800), fill=OAK + (A,), outline=OAK_D + (A,), width=5)
    for (y0, y1) in [(440, 600), (624, 780)]: d.rectangle((594, y0, 716, y1), outline=OAK_D + (A,), width=4)
    d.line((574, 470, 736, 462), fill=IRON_D + (A,), width=8); d.line((574, 750, 736, 742), fill=IRON_D + (A,), width=8)
    for x in (586, 724): d.ellipse((x - 5, 461, x + 5, 471), fill=IRON + (A,))
    sphere(im, (704, 598, 726, 620), IRON_L); d = ImageDraw.Draw(im); d.rectangle((712, 624, 720, 644), fill=(10, 10, 10, A))
    d.rectangle((604, 494, 706, 522), fill=(226, 214, 186, A)); d.text((628, 502), 'CELLAR', fill=(60, 30, 20, A))
    d.rectangle((560, 798, 750, 806), fill=(255, 190, 110, 60))
    # the gas lamp, now right of the cellar door
    d.line((790, 230, 790, 270), fill=BRASS_D + (A,), width=6); sphere(im, (770, 186, 810, 232), (236, 226, 200)); glow(im, (710, 130, 870, 290), (255, 214, 140), 70, 26)
    return im
def land_back3():
    im, d = landwall()
    # stairs down, left: look over the banister and down the flight to the hall
    d.rectangle((40, 300, 490, 800), fill=WOOD_D + (A,))
    stairs_down(im, 60, 470, 800, 9, .86, tread=(96, 60, 36), runner=(110, 40, 60)); d = ImageDraw.Draw(im)
    d.rectangle((40, 300, 60, 800), fill=WOOD + (A,)); d.rectangle((470, 300, 490, 800), fill=WOOD + (A,))
    for x in range(52, 486, 32): cylinder(im, (x, 560, x + 12, 800), WOOD_D)                  # the balusters along the landing edge
    d = ImageDraw.Draw(im); cylinder(im, (36, 540, 504, 562), WOOD_L, horizontal=True)           # the handrail
    cylinder(im, (22, 520, 62, 800), WOOD); sphere(im, (14, 494, 70, 544), WOOD_L)                  # the newel
    # the attic stair, right: narrow and steep, but stairs
    d = ImageDraw.Draw(im); d.rectangle((548, 0, 790, 800), fill=WOOD_D + (A,))
    stairs_up(im, 566, 772, 800, 11, 64, .9, tread=(110, 72, 44), riser=(80, 52, 32), runner=(80, 52, 32), wall=(40, 30, 32), depth=.35, rail=False)
    d = ImageDraw.Draw(im); d.rectangle((560, 0, 780, 40), fill=(14, 10, 8, A))
    d.rectangle((600, 60, 740, 90), fill=(226, 214, 186, A)); d.text((624, 66), 'THE ATTIC', fill=(60, 30, 20, A))
    return im
def attic_back3():
    im, d = atticwall()
    # the hatch in the floor with the top of the stair showing
    d.rectangle((300, 600, 524, 800), fill=(14, 10, 8, A))
    for i in range(4): d.rectangle((316 + i * 6, 640 + i * 40, 508 - i * 6, 660 + i * 40), fill=dk((110, 72, 44), 1 - i * .2) + (A,))
    d.rectangle((290, 590, 534, 604), fill=(90, 66, 44, A))
    d.polygon([(300, 590), (524, 590), (560, 470), (330, 470)], fill=(84, 62, 42, A), outline=(50, 36, 24, A))     # the hatch lid, propped open
    d.line((520, 590, 560, 470), fill=IRON_D + (A,), width=4)
    return im

# =====================================================================================================
# THE LIBRARY (off the parlor)
# =====================================================================================================
LIB = (46, 30, 24)
SPINES = [(110, 30, 30), (40, 60, 40), (30, 40, 80), (120, 90, 40), (70, 30, 60), (40, 30, 24), (140, 120, 90), (90, 50, 30)]
def shelves(im, x0, y0, x1, y1, seed=1, rows=None):
    d = ImageDraw.Draw(im); rnd = random.Random(seed)
    d.rectangle((x0 - 10, y0 - 10, x1 + 10, y1), fill=OAK_D + (A,))
    h = (y1 - y0); rows = rows or max(2, int(h // 110)); rh = h / rows
    for r in range(rows):
        top = y0 + r * rh; bot = top + rh - 14
        d.rectangle((x0, top, x1, bot), fill=(20, 12, 8, A))
        x = x0 + 4
        while x < x1 - 8:
            bw = rnd.randint(10, 22); bh = rnd.randint(int(rh * .55), int(rh * .85)); c = rnd.choice(SPINES)
            if rnd.random() < .06: x += bw; continue
            if x + bw > x1 - 4: break
            cylinder(im, (x, bot - bh, x + bw, bot), c)
            dd = ImageDraw.Draw(im)
            if rnd.random() < .6:
                for yy in (bot - bh + 10, bot - 14): dd.line((x + 1, yy, x + bw - 2, yy), fill=BRASS + (A,), width=2)
            x += bw + 1
        d = ImageDraw.Draw(im)
        d.rectangle((x0 - 6, bot, x1 + 6, bot + 14), fill=OAK + (A,)); d.line((x0 - 6, bot, x1 + 6, bot), fill=OAK_L + (A,), width=3)
    return im
def libwall():
    im, d = new(bg=LIB + (A,))
    d.rectangle((0, 0, W, 34), fill=(30, 20, 14, A)); d.rectangle((0, 34, W, 44), fill=BRASS_D + (A,))
    d.rectangle((0, 790, W, H), fill=OAK_D + (A,))
    return im, d
def lib_front():                                                                            # wall of books, the rolling ladder, a lectern
    im, d = libwall(); shelves(im, 30, 60, 794, 780, 11, rows=6); d = ImageDraw.Draw(im)
    d.line((20, 70, 804, 70), fill=BRASS + (A,), width=8)                                       # the ladder rail
    for x in (470, 560):
        d.line((x, 72, x - 40, 790), fill=OAK_L + (A,), width=12)
    for i in range(9):
        y = 140 + i * 74; f = (y - 72) / (790 - 72); xl = 470 - 40 * f; xr = 560 - 40 * f
        d.line((xl, y, xr, y), fill=OAK_L + (A,), width=8)
    for x in (430, 520): sphere(im, (x - 12, 776, x + 12, 800), BRASS)
    # the lectern with a great book
    d = ImageDraw.Draw(im); floorshadow(im, 220, 800, 200); d = ImageDraw.Draw(im)
    cylinder(im, (204, 560, 236, 796), OAK)
    d = ImageDraw.Draw(im); d.polygon([(120, 520), (320, 520), (300, 580), (140, 580)], fill=OAK_D + (A,))
    d.polygon([(126, 490), (220, 500), (220, 560), (136, 548)], fill=(236, 226, 200, A)); d.polygon([(220, 500), (314, 490), (304, 548), (220, 560)], fill=(226, 216, 190, A))
    for y in range(506, 546, 7): d.line((140, y, 212, y + 3), fill=(120, 100, 80, A)); d.line((228, y + 3, 298, y), fill=(120, 100, 80, A))
    d.line((220, 500, 220, 560), fill=(180, 160, 130, A), width=2); d.line((180, 500, 186, 580), fill=(140, 30, 30, A), width=3)    # ribbon
    return im
def lib_right():                                                                            # the reading chair, the lamp, the card catalogue
    im, d = libwall(); shelves(im, 30, 60, 794, 300, 12, rows=2); d = ImageDraw.Draw(im)
    # the card catalogue
    floorshadow(im, 590, 800, 300); d = ImageDraw.Draw(im)
    d.rectangle((440, 420, 740, 796), fill=OAK + (A,), outline=OAK_D + (A,), width=5)
    vshade(im, (440, 420, 740, 440), OAK_L); d = ImageDraw.Draw(im)
    for r in range(7):
        for c in range(4):
            x = 456 + c * 70; y = 450 + r * 48
            d.rectangle((x, y, x + 62, y + 40), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
            d.rectangle((x + 18, y + 6, x + 44, y + 16), fill=(236, 226, 200, A))
            sphere(im, (x + 26, y + 22, x + 36, y + 32), BRASS); d = ImageDraw.Draw(im)
    d.rectangle((460, 400, 720, 420), fill=(222, 210, 180, A)); d.text((520, 404), 'THE CATALOGUE', fill=(60, 30, 20, A))
    # the wing chair and a lamp
    floorshadow(im, 210, 800, 300); d = ImageDraw.Draw(im)
    d.rounded_rectangle((80, 380, 340, 700), 60, fill=(110, 40, 36, A))
    vshade(im, (100, 400, 320, 690), (130, 48, 42), 1.2, .65); d = ImageDraw.Draw(im)
    cylinder(im, (60, 520, 120, 720), (100, 36, 32)); cylinder(im, (300, 520, 360, 720), (100, 36, 32))
    d = ImageDraw.Draw(im); d.rectangle((100, 640, 320, 720), fill=(120, 44, 38, A)); d.rectangle((100, 640, 320, 652), fill=(150, 60, 52, A))
    for x in (90, 330): d.rectangle((x - 6, 720, x + 6, 796), fill=OAK_D + (A,))
    cylinder(im, (378, 320, 388, 796), BRASS_D); d = ImageDraw.Draw(im)
    d.polygon([(340, 330), (426, 330), (406, 270), (360, 270)], fill=(190, 140, 70, A)); glow(im, (300, 250, 470, 420), (255, 210, 140), 110, 24)
    return im
def lib_back():                                                                             # the double doors back to the parlor; books either side
    im, d = libwall(); shelves(im, 20, 60, 260, 780, 13); shelves(im, 564, 60, 804, 780, 14); d = ImageDraw.Draw(im)
    for x0 in (290, 414):
        d.rectangle((x0, 160, x0 + 120, 800), fill=OAK + (A,), outline=OAK_D + (A,), width=4)
        d.rectangle((x0 + 16, 184, x0 + 104, 440), fill=(150, 160, 160, A), outline=OAK_D + (A,), width=4)
        d.rectangle((x0 + 16, 480, x0 + 104, 770), outline=OAK_D + (A,), width=4)
    sphere(im, (396, 494, 410, 508), BRASS); sphere(im, (418, 494, 432, 508), BRASS); d = ImageDraw.Draw(im)
    d.rectangle((336, 120, 488, 140), fill=BRASS + (A,)); d.text((372, 124), 'THE PARLOR', fill=(50, 30, 10, A))
    return im
def lib_left():                                                                             # a tall window; the restricted case
    im, d = libwall()
    d.rectangle((70, 90, 330, 640), fill=(0, 0, 0, 0), outline=OAK_D + (A,), width=12)          # window (sky, rooms.js)
    d.line((200, 90, 200, 640), fill=OAK_D + (A,), width=8); d.line((70, 300, 330, 300), fill=OAK_D + (A,), width=6); d.line((70, 480, 330, 480), fill=OAK_D + (A,), width=6)
    d.rectangle((50, 80, 350, 96), fill=BRASS_D + (A,))
    for x0, w in [(46, 60), (294, 60)]:
        d.polygon([(x0, 96), (x0 + w, 96), (x0 + w + 6, 790), (x0 - 6, 790)], fill=(60, 30, 40, A))
    d.rectangle((60, 640, 340, 700), fill=OAK + (A,), outline=OAK_D + (A,), width=3)
    # the restricted case: glass front, a chain, a few nasty books
    floorshadow(im, 590, 800, 320); d = ImageDraw.Draw(im)
    d.rectangle((430, 150, 750, 796), fill=OAK_D + (A,))
    shelves(im, 450, 190, 730, 640, 15, rows=3); d = ImageDraw.Draw(im)
    d.rectangle((446, 186, 734, 644), outline=(200, 220, 220, A), width=3)
    d.line((450, 190, 520, 280), fill=(220, 236, 236, 160), width=3); d.line((470, 190, 540, 280), fill=(220, 236, 236, 120), width=2)
    d.line((440, 300, 740, 520), fill=(150, 150, 156, A), width=7); d.line((440, 520, 740, 300), fill=(150, 150, 156, A), width=7)
    d.rectangle((576, 392, 604, 428), fill=BRASS_D + (A,))
    d.rectangle((500, 110, 680, 140), fill=(226, 214, 186, A)); d.text((520, 118), 'NOT FOR LENDING', fill=(120, 30, 30, A))
    d.rectangle((450, 660, 730, 780), outline=OAK + (A,), width=4)
    return im
def lib_floor():
    im, d = new(824, 824, OAK + (A,))
    for y in range(0, 824, 30): d.line((0, y, 824, y), fill=OAK_D + (A,), width=2)
    d.rectangle((150, 150, 674, 674), fill=(90, 30, 34, A), outline=(170, 130, 70, A), width=12)
    d.rectangle((200, 200, 624, 624), outline=(170, 130, 70, A), width=4); d.ellipse((330, 330, 494, 494), outline=(170, 130, 70, A), width=6)
    return im
def lib_ceiling():
    im, d = new(824, 824, (60, 40, 30, A))
    for i in range(0, 824, 206):
        for j in range(0, 824, 206): d.rectangle((i + 14, j + 14, i + 192, j + 192), fill=(76, 52, 38, A), outline=(40, 26, 18, A), width=6)
    return im

def parlor_back3():                                                                         # the drapes give way to double doors to the library
    im, d = parlorwall()
    d.rectangle((300, 150, 524, 780), fill=(20, 12, 10, A))
    d.rectangle((316, 166, 508, 780), fill=OAK + (A,), outline=OAK_D + (A,), width=5)
    for (y0, y1) in [(190, 450), (480, 760)]: d.rectangle((336, y0, 404, y1), outline=OAK_D + (A,), width=4); d.rectangle((420, y0, 488, y1), outline=OAK_D + (A,), width=4)
    sphere(im, (480, 470, 496, 486), BRASS); d = ImageDraw.Draw(im)
    d.rectangle((578, 140, 806, 772), fill=OAK_D + (A,))
    for x0 in (590, 698):
        d.rectangle((x0, 160, x0 + 104, 772), fill=OAK + (A,), outline=OAK_D + (A,), width=4)
        d.rectangle((x0 + 14, 184, x0 + 90, 440), fill=(150, 160, 160, A), outline=OAK_D + (A,), width=4)
        d.rectangle((x0 + 14, 480, x0 + 90, 750), outline=OAK_D + (A,), width=4)
    d.rectangle((620, 118, 772, 138), fill=BRASS + (A,)); d.text((654, 122), 'THE LIBRARY', fill=(50, 30, 10, A))
    glow(im, (600, 740, 790, 800), (255, 200, 120), 70, 12); d = ImageDraw.Draw(im)
    floorshadow(im, 160, 772, 120)
    d = ImageDraw.Draw(im); d.rectangle((80, 560, 240, 576), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    cylinder(im, (150, 576, 170, 772), OAK_D); d = ImageDraw.Draw(im); d.polygon([(110, 772), (210, 772), (160, 740)], fill=OAK_D + (A,))
    return im

# =====================================================================================================
# PETUNIA'S PRIVATE ROOMS (behind the Lantern & Lancet cupboard)
# =====================================================================================================
PRIV = (38, 22, 34)
def privwall():
    im, d = new(bg=PRIV + (A,))
    for y in range(30, 560, 70):
        for x in range(0 if (y // 70) % 2 == 0 else 40, W, 80):
            d.ellipse((x - 10, y - 10, x + 10, y + 10), outline=(70, 40, 62, A), width=2); d.line((x, y + 10, x, y + 26), fill=(70, 40, 62, A), width=2)   # moths, faintly
            d.polygon([(x - 18, y - 4), (x - 4, y - 2), (x - 14, y + 8)], fill=(66, 38, 58, A)); d.polygon([(x + 18, y - 4), (x + 4, y - 2), (x + 14, y + 8)], fill=(66, 38, 58, A))
    d.rectangle((0, 0, W, 20), fill=(20, 12, 18, A))
    d.rectangle((0, 560, W, H), fill=(30, 18, 26, A)); d.rectangle((0, 552, W, 568), fill=(60, 36, 50, A))
    for x in range(14, W, 136): d.rectangle((x, 590, x + 116, 780), outline=(20, 12, 18, A), width=3)
    d.rectangle((0, 796, W, H), fill=(14, 8, 12, A))
    return im, d
def priv_front():                                                                           # the four-poster bed, black hangings, a skull for a lamp
    im, d = privwall(); floorshadow(im, 412, 800, 560, 30, 170); d = ImageDraw.Draw(im)
    for x in (150, 674): cylinder(im, (x - 14, 120, x + 14, 800), (40, 24, 18))
    d = ImageDraw.Draw(im); d.rectangle((120, 100, 704, 140), fill=(30, 18, 14, A))
    for x0, w in [(124, 100), (600, 100)]:
        d.polygon([(x0, 140), (x0 + w, 140), (x0 + w - 20, 720), (x0 + 10, 720)], fill=(20, 14, 20, A))
        for k in range(4): d.line((x0 + 14 + k * 22, 146, x0 + 16 + k * 20, 716), fill=(36, 26, 36, A), width=3)
    d.rectangle((210, 300, 614, 460), fill=(60, 30, 24, A))                                         # headboard
    d.rectangle((180, 520, 644, 700), fill=(220, 214, 200, A))
    vshade(im, (180, 560, 644, 720), (70, 20, 40), 1.2, .7); d = ImageDraw.Draw(im)              # the counterpane
    for x0 in (230, 430):
        d.rounded_rectangle((x0, 470, x0 + 170, 540), 26, fill=(236, 232, 222, A)); d.line((x0 + 20, 520, x0 + 150, 520), fill=(200, 196, 186, A), width=2)
    d.ellipse((480, 600, 600, 640), fill=(40, 16, 32, A))                                         # a dent where the cat sleeps
    # nightstand with the skull lamp
    d.rectangle((690, 600, 800, 800), fill=(40, 24, 18, A)); d.rectangle((684, 590, 806, 606), fill=(60, 36, 26, A))
    sphere(im, (712, 520, 780, 584), (222, 214, 196)); d = ImageDraw.Draw(im)
    d.ellipse((726, 540, 742, 556), fill=(30, 20, 10, A)); d.ellipse((750, 540, 766, 556), fill=(30, 20, 10, A)); d.rectangle((736, 566, 756, 590), fill=(210, 200, 182, A))
    d.rectangle((740, 500, 748, 522), fill=(236, 228, 206, A)); glow(im, (680, 430, 820, 560), (255, 200, 120), 110, 20)
    return im
def priv_right():                                                                           # the dressing table, the hatpins, the wardrobe
    im, d = privwall()
    floorshadow(im, 260, 800, 360); d = ImageDraw.Draw(im)
    d.rectangle((90, 520, 430, 548), fill=(60, 36, 26, A)); d.rectangle((100, 548, 420, 790), fill=(46, 28, 20, A))
    for x0 in (120, 280): d.rectangle((x0, 570, x0 + 120, 760), outline=(30, 18, 12, A), width=3)
    d.ellipse((140, 170, 380, 510), fill=(40, 24, 18, A)); d.ellipse((158, 188, 362, 492), fill=(120, 130, 140, A))   # oval mirror
    d.line((190, 230, 240, 300), fill=(200, 210, 220, A), width=4)
    for i, (x, c) in enumerate([(130, (200, 180, 200)), (180, (120, 160, 150)), (380, (190, 150, 110))]): sphere(im, (x, 478, x + 34, 520), c)   # powder jars
    d = ImageDraw.Draw(im)
    sphere(im, (240, 470, 300, 520), (150, 30, 50))                                                 # the pincushion
    d = ImageDraw.Draw(im)
    for k, a in enumerate(range(-50, 60, 14)):
        x = 270 + 46 * math.sin(math.radians(a)); y = 490 - 46 * math.cos(math.radians(a)); d.line((270, 494, x, y), fill=(200, 200, 206, A), width=2)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=[(30, 30, 30), (200, 30, 40), (230, 230, 220)][k % 3] + (A,))
    # the wardrobe, one door ajar on a black gown
    floorshadow(im, 640, 800, 300); d = ImageDraw.Draw(im)
    d.rectangle((500, 110, 780, 796), fill=(46, 28, 20, A), outline=(24, 14, 10, A), width=5)
    d.rectangle((500, 90, 780, 116), fill=(60, 36, 26, A))
    d.rectangle((520, 140, 636, 770), fill=(10, 6, 8, A))
    d.polygon([(546, 180), (614, 180), (630, 300), (600, 300), (640, 740), (520, 740), (560, 300), (530, 300)], fill=(26, 16, 26, A))
    d.line((546, 180, 614, 180), fill=BRASS_D + (A,), width=4)
    d.polygon([(500, 140), (560, 120), (560, 790), (500, 770)], fill=(56, 34, 24, A), outline=(24, 14, 10, A))   # the open door
    d.rectangle((646, 140, 760, 770), outline=(24, 14, 10, A), width=4); sphere(im, (650, 440, 664, 454), BRASS)
    return im
def priv_back():                                                                            # the door back to the society room, the writing desk
    im, d = privwall()
    door(d, 300, 200, 520, 800, wood=(50, 24, 34), plate='THE SOCIETY')
    # the writing desk with the scripts and a lamp
    floorshadow(im, 680, 800, 260); d = ImageDraw.Draw(im)
    d.rectangle((570, 500, 800, 524), fill=(70, 44, 30, A)); d.rectangle((580, 524, 610, 796), fill=(46, 28, 20, A)); d.rectangle((760, 524, 790, 796), fill=(46, 28, 20, A))
    d.rectangle((600, 470, 700, 500), fill=(236, 228, 206, A)); d.rectangle((606, 460, 706, 490), fill=(226, 218, 196, A))
    for y in range(466, 488, 5): d.line((614, y, 696, y), fill=(120, 100, 80, A))
    d.text((612, 474), 'SCRIPTS', fill=(120, 30, 30, A))
    d.line((720, 500, 740, 440), fill=(240, 236, 226, A), width=3); sphere(im, (712, 482, 740, 504), (20, 20, 30))      # quill and ink
    cylinder(im, (776, 380, 784, 500), BRASS_D); d = ImageDraw.Draw(im); d.polygon([(746, 390), (810, 390), (796, 350), (760, 350)], fill=(120, 30, 40, A)); glow(im, (700, 320, 860, 460), (255, 200, 130), 100, 20)
    d = ImageDraw.Draw(im); d.rectangle((50, 600, 230, 790), fill=(60, 36, 26, A), outline=(30, 18, 12, A), width=4)  # a locked strongbox: the parcels
    d.rectangle((44, 590, 236, 614), fill=(70, 44, 30, A)); d.rectangle((124, 640, 154, 680), fill=BRASS_D + (A,))
    d.rectangle((70, 560, 210, 586), fill=(226, 214, 186, A)); d.text((90, 566), 'PARCELS', fill=(60, 30, 20, A))
    return im
def priv_left():                                                                            # a chaise, a window, a birdcage with a skeleton bird
    im, d = privwall()
    d.rectangle((420, 110, 720, 520), fill=(0, 0, 0, 0), outline=(30, 18, 14, A), width=12)
    d.line((570, 110, 570, 520), fill=(30, 18, 14, A), width=8); d.line((420, 320, 720, 320), fill=(30, 18, 14, A), width=6)
    d.rectangle((400, 96, 740, 112), fill=BRASS_D + (A,))
    for x0, w in [(396, 70), (674, 70)]: d.polygon([(x0, 112), (x0 + w, 112), (x0 + w + 6, 560), (x0 - 6, 560)], fill=(90, 20, 40, A))
    floorshadow(im, 560, 800, 420); d = ImageDraw.Draw(im)
    d.rounded_rectangle((360, 600, 780, 720), 30, fill=(110, 30, 50, A))
    vshade(im, (370, 610, 770, 712), (120, 34, 56), 1.25, .7); d = ImageDraw.Draw(im)
    d.ellipse((330, 540, 420, 720), fill=(100, 28, 46, A))
    for x in (380, 760): d.rectangle((x - 6, 720, x + 6, 796), fill=(40, 24, 18, A))
    d.rectangle((560, 630, 640, 650), fill=(120, 30, 30, A)); d.text((566, 634), 'Poe', fill=(236, 220, 180, A))   # a book left face down
    # the birdcage
    d.line((180, 40, 180, 140), fill=BRASS_D + (A,), width=3)
    for k in range(9): x = 110 + k * 17.5; d.line((x, 200 + abs(k - 4) * -6 + 24, x, 420), fill=BRASS + (A,), width=2)
    d.arc((110, 140, 250, 280), 180, 360, fill=BRASS + (A,), width=4); d.rectangle((104, 420, 256, 432), fill=BRASS_D + (A,))
    d.line((130, 340, 230, 340), fill=BRASS_D + (A,), width=3)
    d.ellipse((160, 300, 190, 324), outline=(236, 230, 214, A), width=3); d.ellipse((184, 296, 200, 310), outline=(236, 230, 214, A), width=3)   # the little skeleton bird
    d.line((170, 324, 166, 340), fill=(236, 230, 214, A), width=2); d.line((180, 324, 182, 340), fill=(236, 230, 214, A), width=2); d.polygon([(200, 302), (210, 306), (200, 308)], fill=(236, 230, 214, A))
    d.rectangle((60, 440, 300, 790), fill=(40, 24, 18, A)); cylinder(im, (168, 440, 192, 790), (46, 28, 20))
    return im
def priv_floor():
    im, d = new(824, 824, (40, 24, 18, A))
    for y in range(0, 824, 30): d.line((0, y, 824, y), fill=(26, 16, 12, A), width=2)
    d.ellipse((160, 200, 664, 640), fill=(60, 20, 40, A), outline=(120, 80, 60, A), width=8); return im
def priv_ceiling():
    im, d = new(824, 824, (30, 18, 26, A)); d.ellipse((312, 312, 512, 512), outline=(60, 36, 50, A), width=10)
    rnd = random.Random(4)
    for _ in range(30): x, y = rnd.randrange(824), rnd.randrange(824); d.polygon([(x, y), (x + 10, y + 4), (x, y + 8), (x - 10, y + 4)], fill=(60, 40, 56, A))   # moths on the ceiling
    return im
def hall_right3():                                                                          # the Lantern & Lancet cupboard, with its hinges showing if you know to look
    im = R2.hall_right2(); d = ImageDraw.Draw(im)
    for y in (200, 520, 740): d.rectangle((296, y, 306, y + 30), fill=IRON + (A,))
    return im


# =====================================================================================================
# THE LANTERN & LANCET SOCIETY ROOM (behind the cupboard in the hall; members). Petunia's private rooms open off it.
# =====================================================================================================
SOCC = (30, 34, 40)
def socwall():
    im, d = new(bg=SOCC + (A,))
    for x in range(0, W, 92): d.rectangle((x, 60, x + 86, 540), outline=(44, 50, 58, A), width=3)
    d.rectangle((0, 0, W, 44), fill=(18, 20, 24, A)); d.rectangle((0, 44, W, 56), fill=BRASS_D + (A,))
    d.rectangle((0, 540, W, H), fill=(40, 28, 20, A)); d.rectangle((0, 532, W, 548), fill=(60, 42, 28, A))
    for x in range(14, W, 136): d.rectangle((x, 570, x + 116, 780), outline=(24, 16, 10, A), width=3)
    d.rectangle((0, 796, W, H), fill=(18, 12, 8, A))
    return im, d
def crest(im, cx, cy, s=1.0):
    d = ImageDraw.Draw(im)
    w, h = 150 * s, 180 * s
    d.polygon([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)], fill=(70, 20, 30, A), outline=BRASS + (A,))
    d.line((cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2), fill=BRASS + (A,), width=int(6 * s))
    # the lancet, blade up-right; the lantern, hanging left
    d.line((cx - 40 * s, cy + 50 * s, cx + 40 * s, cy - 50 * s), fill=(220, 220, 226, A), width=int(8 * s))
    d.polygon([(cx + 34 * s, cy - 44 * s), (cx + 58 * s, cy - 72 * s), (cx + 44 * s, cy - 38 * s)], fill=(240, 240, 246, A))
    d.rectangle((cx - 48 * s, cy - 40 * s, cx - 12 * s, cy + 6 * s), fill=BRASS_D + (A,)); d.rectangle((cx - 42 * s, cy - 32 * s, cx - 18 * s, cy - 2 * s), fill=(255, 210, 120, A))
    d.polygon([(cx - 52 * s, cy - 40 * s), (cx - 8 * s, cy - 40 * s), (cx - 30 * s, cy - 58 * s)], fill=BRASS_D + (A,))
    glow(im, (cx - 70 * s, cy - 60 * s, cx + 10 * s, cy + 20 * s), (255, 200, 110), 80, 12)
def soc_front():                                                                            # the long table set for a meeting, the crest above
    im, d = socwall()
    d.rectangle((300, 70, 524, 100), fill=(20, 14, 10, A))
    crest(im, 412, 250, 1.1); d = ImageDraw.Draw(im)
    d.rectangle((292, 370, 532, 400), fill=(226, 214, 186, A)); d.text((330, 378), 'LANTERN  &  LANCET', fill=(60, 30, 20, A))
    floorshadow(im, 412, 800, 700, 34, 170); d = ImageDraw.Draw(im)
    d.polygon([(60, 560), (764, 560), (800, 640), (24, 640)], fill=(60, 36, 24, A)); d.rectangle((24, 640, 800, 664), fill=(40, 24, 16, A))
    for x in (60, 764): d.rectangle((x - 10, 664, x + 10, 796), fill=(40, 24, 16, A))
    for i, x in enumerate(range(110, 760, 108)):                                                    # chairs along the far side
        d.rectangle((x - 30, 440, x + 30, 566), fill=(70, 24, 34, A), outline=(30, 10, 16, A), width=3)
        d.arc((x - 30, 420, x + 30, 470), 180, 360, fill=(30, 10, 16, A), width=6)
    for x in (260, 564):                                                                            # candelabra
        cylinder(im, (x - 6, 500, x + 6, 600), BRASS_D); d = ImageDraw.Draw(im)
        d.line((x - 40, 520, x + 40, 520), fill=BRASS_D + (A,), width=6)
        for dx in (-40, 0, 40):
            d.rectangle((x + dx - 4, 480, x + dx + 4, 520), fill=(236, 228, 206, A)); d.ellipse((x + dx - 4, 464, x + dx + 4, 482), fill=(255, 200, 90, A))
        glow(im, (x - 80, 420, x + 80, 560), (255, 200, 110), 100, 22); d = ImageDraw.Draw(im)
    for x in range(140, 720, 120): d.ellipse((x - 26, 592, x + 26, 612), fill=(236, 232, 222, A), outline=(160, 150, 130, A))   # places laid
    return im
def soc_right():                                                                            # cloaks on pegs, the members' roll
    im, d = socwall()
    d.rectangle((40, 120, 440, 136), fill=OAK_D + (A,))
    for x in range(80, 440, 72):
        sphere(im, (x - 8, 124, x + 8, 140), BRASS); d = ImageDraw.Draw(im)
        d.polygon([(x - 6, 140), (x + 6, 140), (x + 34, 540), (x - 34, 540)], fill=(24, 20, 28, A), outline=(10, 8, 12, A))
        d.ellipse((x - 18, 132, x + 18, 170), fill=(30, 26, 34, A))
    d.rectangle((520, 110, 770, 500), fill=OAK_D + (A,)); d.rectangle((536, 126, 754, 484), fill=(232, 222, 196, A))
    d.text((568, 140), 'THE ROLL', fill=(80, 30, 20, A)); d.line((560, 160, 730, 160), fill=(120, 90, 60, A), width=2)
    for y in range(180, 470, 22): d.line((560, y, 560 + random.Random(y).randint(80, 170), y), fill=(90, 70, 50, A), width=2)
    floorshadow(im, 640, 800, 220); d = ImageDraw.Draw(im)
    d.rectangle((540, 600, 740, 796), fill=(50, 32, 22, A), outline=(24, 14, 8, A), width=4); d.rectangle((530, 586, 750, 606), fill=(70, 44, 30, A))
    sphere(im, (620, 540, 660, 590), (150, 30, 40)); d = ImageDraw.Draw(im); d.text((594, 680), 'BALLOT', fill=(200, 180, 140, A))
    return im
def soc_back():                                                                             # the back of the cupboard: the way back to the hall
    im, d = socwall()
    d.rectangle((290, 140, 534, 800), fill=(34, 22, 16, A), outline=(20, 12, 8, A), width=5)
    for y in range(160, 800, 40): d.line((296, y, 528, y), fill=(26, 16, 12, A), width=2)
    for y in (200, 700): d.rectangle((282, y, 300, y + 40), fill=IRON + (A,))
    sphere(im, (500, 460, 520, 480), BRASS); d = ImageDraw.Draw(im)
    d.rectangle((340, 100, 484, 124), fill=BRASS_D + (A,)); d.text((360, 106), 'TO THE HALL', fill=(240, 220, 170, A))
    for x in (120, 700):
        cylinder(im, (x - 6, 230, x + 6, 300), BRASS_D); d = ImageDraw.Draw(im); sphere(im, (x - 22, 190, x + 22, 236), (236, 226, 200)); glow(im, (x - 80, 140, x + 80, 300), (255, 214, 140), 80, 24)
    return im
def soc_left():                                                                             # Petunia's door, marked private; the minute book
    im, d = socwall()
    door(d, 280, 200, 500, 800, wood=(50, 24, 34))
    d.rectangle((316, 150, 464, 176), fill=BRASS + (A,)); d.text((330, 156), 'P. P.  PRIVATE', fill=(50, 30, 10, A))
    d = ImageDraw.Draw(im); d.rectangle((370, 470, 410, 520), fill=BRASS_D + (A,)); d.ellipse((380, 480, 400, 500), fill=(10, 8, 6, A))
    floorshadow(im, 660, 800, 200); d = ImageDraw.Draw(im)
    cylinder(im, (648, 560, 672, 796), OAK); d = ImageDraw.Draw(im)
    d.polygon([(570, 520), (750, 520), (734, 570), (586, 570)], fill=OAK_D + (A,))
    d.polygon([(580, 490), (660, 500), (660, 550), (588, 540)], fill=(236, 226, 200, A)); d.polygon([(660, 500), (740, 490), (732, 540), (660, 550)], fill=(226, 216, 190, A))
    d.rectangle((590, 440, 730, 466), fill=(226, 214, 186, A)); d.text((604, 446), 'MINUTES', fill=(60, 30, 20, A))
    crest(im, 120, 300, .6)
    return im
def soc_floor():
    im, d = new(824, 824, (40, 28, 20, A))
    for y in range(0, 824, 30): d.line((0, y, 824, y), fill=(26, 18, 12, A), width=2)
    d.rectangle((90, 210, 734, 614), fill=(60, 20, 30, A), outline=(160, 120, 60, A), width=10); return im
def soc_ceiling():
    im, d = new(824, 824, (24, 26, 30, A))
    d.ellipse((262, 262, 562, 562), outline=(60, 54, 40, A), width=10)
    for a in range(0, 360, 30): d.line((412, 412, 412 + 150 * math.cos(math.radians(a)), 412 + 150 * math.sin(math.radians(a))), fill=(50, 46, 36, A), width=4)
    return im

# =====================================================================================================
# THE GLASSHOUSE (off the kitchen) and the kitchen's new doors: the glasshouse door and the dumbwaiter
# =====================================================================================================
GLASS = (38, 44, 36)
def glasswall(sky=True):
    im, d = new(bg=(0, 0, 0, 0))
    brick(im, d, 21, 520, H); d = ImageDraw.Draw(im)                                            # a low brick wall
    d.rectangle((0, 508, W, 528), fill=(160, 150, 130, A))
    for x in range(0, W + 1, 103): d.rectangle((x - 6, 0, x + 6, 512), fill=(30, 40, 34, A)); d.line((x - 2, 0, x - 2, 512), fill=(70, 90, 76, A), width=2)
    for y in (0, 170, 340): d.rectangle((0, y, W, y + 10), fill=(30, 40, 34, A))
    if not sky: d.rectangle((0, 0, W, 508), fill=GLASS + (A,))
    return im, d
def bench(im, x0, x1, y=560):
    d = ImageDraw.Draw(im); d.rectangle((x0, y, x1, y + 18), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    for x in (x0 + 10, x1 - 22): d.rectangle((x, y + 18, x + 12, 796), fill=OAK_D + (A,))
def pot(im, cx, y, w=70, col=(170, 90, 56)):
    d = ImageDraw.Draw(im); d.polygon([(cx - w / 2, y - w * .8), (cx + w / 2, y - w * .8), (cx + w * .36, y), (cx - w * .36, y)], fill=col + (A,))
    d.rectangle((cx - w / 2 - 4, y - w * .8 - 10, cx + w / 2 + 4, y - w * .8), fill=lt(col, 1.15) + (A,))
    return y - w * .8 - 10
def leaf(d, x, y, ang, ln, col, wd=.35):
    a = math.radians(ang); ex, ey = x + ln * math.cos(a), y + ln * math.sin(a)
    px, py = -math.sin(a) * ln * wd / 2, math.cos(a) * ln * wd / 2
    mx, my = (x + ex) / 2, (y + ey) / 2
    d.polygon([(x, y), (mx + px, my + py), (ex, ey), (mx - px, my - py)], fill=col + (A,))
def glass_front():                                                                          # foxglove, belladonna, mandrake, the tentacled thing (its tentacles are a piece)
    im, d = glasswall(); bench(im, 20, 804)
    # foxglove
    t = pot(im, 110, 560)
    d = ImageDraw.Draw(im); d.line((110, t, 110, 260), fill=(60, 100, 50, A), width=5)
    for i in range(9):
        y = 280 + i * 26; cylinder(im, (96 + (i % 2) * 14, y, 118 + (i % 2) * 14, y + 24), (190, 90, 170))
    d = ImageDraw.Draw(im)
    for a in (200, 230, 310, 340): leaf(d, 110, t - 4, a, 60, (70, 120, 60))
    d.rectangle((70, 590, 150, 612), fill=(236, 228, 206, A)); d.text((76, 594), 'FOXGLOVE', fill=(60, 30, 20, A))
    # belladonna: shiny black berries
    t = pot(im, 250, 560); d = ImageDraw.Draw(im)
    for a in range(190, 360, 24): leaf(d, 250, t, a, 80, (50, 90, 50))
    for (x, y) in [(214, 420), (262, 400), (290, 440), (236, 452), (276, 470)]: sphere(im, (x, y, x + 20, y + 20), (30, 24, 34), spec=.9)
    d = ImageDraw.Draw(im); d.rectangle((200, 590, 300, 612), fill=(236, 228, 206, A)); d.text((206, 594), 'BELLADONNA', fill=(60, 30, 20, A))
    # mandrake, with a face in the root peeking out of the soil
    t = pot(im, 380, 560, 90, (150, 80, 50)); d = ImageDraw.Draw(im)
    for a in range(200, 340, 30): leaf(d, 380, t, a, 70, (60, 110, 60), .5)
    sphere(im, (352, t - 4, 408, t + 30), (190, 160, 120)); d = ImageDraw.Draw(im)
    d.ellipse((364, t + 6, 372, t + 14), fill=(30, 20, 10, A)); d.ellipse((388, t + 6, 396, t + 14), fill=(30, 20, 10, A)); d.arc((370, t + 12, 390, t + 26), 200, 340, fill=(30, 20, 10, A), width=2)
    d.rectangle((330, 590, 430, 612), fill=(236, 228, 206, A)); d.text((338, 594), 'MANDRAKE', fill=(60, 30, 20, A))
    # the big pot for the tentacled thing (unlabelled)
    floorshadow(im, 640, 800, 260); d = ImageDraw.Draw(im)
    d.rectangle((500, 560, 790, 580), fill=(0, 0, 0, 0))
    vshade(im, (530, 520, 750, 790), (110, 120, 130), 1.1, .6); d = ImageDraw.Draw(im)
    d.rectangle((516, 506, 764, 530), fill=(140, 150, 160, A))
    d.ellipse((540, 488, 740, 540), fill=(40, 30, 24, A))
    d.rectangle((580, 640, 700, 670), fill=(236, 228, 206, A)); d.text((594, 648), 'DO NOT FEED', fill=(140, 30, 30, A))
    return im
def glass_tentacle():
    """a separate piece so rooms.js can make it sway: fat purple tentacles with pale suckers, tips curling"""
    k = 2; im, d = new(240 * k, 380 * k)
    def tent(bx, by, ang, ln, w, col, curl):
        pts = []; x, y = bx, by; a = math.radians(ang); seg = ln / 40
        for i in range(60):
            t = i / 59
            if t > .55: a += curl * (t - .55) * .9                                        # the tip curls into a spiral
            x += math.cos(a) * seg * (1 - t * .3); y += math.sin(a) * seg * (1 - t * .3)
            pts.append((x, y, w * (1 - t * .82)))
        for (x, y, r) in pts: d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=col + (A,))
        for (x, y, r) in pts: d.ellipse(((x - r * .55 - 2) * k, (y - r * .55 - 2) * k, (x - r * .05) * k, (y - r * .05) * k), fill=lt(col, 1.25) + (A,))   # the lit side
        for i, (x, y, r) in enumerate(pts[4:50:4]):
            d.ellipse(((x + r * .2) * k, (y + r * .1) * k, (x + r * .75) * k, (y + r * .65) * k), fill=(236, 190, 200, A), outline=dk(col, .7) + (A,))     # suckers
    tent(120, 372, -112, 280, 24, (112, 62, 112), .7)
    tent(120, 372, -70, 270, 24, (100, 54, 104), -.75)
    tent(120, 372, -92, 250, 28, (124, 70, 120), .55)
    tent(120, 372, -140, 96, 18, (96, 50, 98), 1.0)
    tent(120, 372, -40, 96, 18, (96, 50, 98), -1.0)
    save(im, 'glass-tentacle')
def glass_right():                                                                          # the poppies, the pitcher plants, wolfsbane, the watering can
    im, d = glasswall(); bench(im, 20, 804)
    for i, x in enumerate((90, 150, 210)):                                                      # opium poppies
        t = pot(im, x, 560, 54); d = ImageDraw.Draw(im); d.line((x, t, x + (i - 1) * 10, 330 + i * 20), fill=(90, 120, 80, A), width=4)
        hx, hy = x + (i - 1) * 10, 330 + i * 20
        for a in range(0, 360, 72): leaf(d, hx, hy, a, 36, (200, 40, 50), .9)
        sphere(im, (hx - 10, hy - 10, hx + 10, hy + 10), (60, 60, 40)); d = ImageDraw.Draw(im)
    d.rectangle((90, 590, 220, 612), fill=(236, 228, 206, A)); d.text((104, 594), 'PAPAVER S.', fill=(60, 30, 20, A))
    # wolfsbane: hooded blue-purple flowers
    t = pot(im, 360, 560); d = ImageDraw.Draw(im); d.line((360, t, 360, 280), fill=(60, 100, 60, A), width=5)
    for i in range(8):
        y = 290 + i * 28; x = 360 + (8 if i % 2 else -8)
        d.pieslice((x - 16, y - 14, x + 16, y + 18), 180, 360, fill=(70, 60, 160, A)); d.rectangle((x - 12, y + 2, x + 12, y + 10), fill=(90, 80, 180, A))
    for a in (210, 250, 290, 330): leaf(d, 360, t - 6, a, 60, (60, 110, 60), .6)
    d.rectangle((316, 590, 404, 612), fill=(236, 228, 206, A)); d.text((322, 594), 'WOLFSBANE', fill=(60, 30, 20, A))
    # pitcher plants
    for i, x in enumerate((500, 570, 640)):
        t = pot(im, x, 560, 58, (120, 110, 90)); d = ImageDraw.Draw(im)
        for j, dx in enumerate((-16, 4, 22)):
            top = t - 70 - 30 * ((i + j) % 3)
            cylinder(im, (x + dx - 9, top, x + dx + 9, t), (120, 150, 60)); d = ImageDraw.Draw(im)
            d.ellipse((x + dx - 12, top - 8, x + dx + 12, top + 6), fill=(150, 40, 50, A)); d.ellipse((x + dx - 7, top - 4, x + dx + 7, top + 3), fill=(30, 20, 14, A))
    d.rectangle((500, 590, 640, 612), fill=(236, 228, 206, A)); d.text((516, 594), 'SARRACENIA', fill=(60, 30, 20, A))
    # a watering can on the floor
    floorshadow(im, 740, 798, 100); d = ImageDraw.Draw(im)
    cylinder(im, (700, 720, 780, 796), (130, 140, 140)); d = ImageDraw.Draw(im); d.line((700, 740, 660, 700), fill=(120, 130, 130, A), width=10); d.arc((710, 690, 770, 740), 180, 360, fill=(120, 130, 130, A), width=6)
    return im
def glass_back():                                                                           # the glazed door back to the kitchen; aloe and feverfew on a shelf
    im, d = glasswall(sky=True)
    d.rectangle((290, 120, 534, 800), fill=(30, 40, 34, A))
    d.rectangle((304, 136, 520, 800), fill=OAK + (A,), outline=OAK_D + (A,), width=4)
    d.rectangle((320, 150, 504, 520), fill=(0, 0, 0, 0), outline=OAK_D + (A,), width=4)          # the door's glass (the kitchen glow behind it is painted)
    d.rectangle((324, 154, 500, 516), fill=(200, 160, 100, A)); glow(im, (330, 200, 500, 500), (255, 220, 160), 120, 30); d = ImageDraw.Draw(im)
    d.line((412, 150, 412, 520), fill=OAK_D + (A,), width=4)
    sphere(im, (480, 560, 496, 576), BRASS); d = ImageDraw.Draw(im)
    d.rectangle((340, 96, 484, 118), fill=BRASS + (A,)); d.text((372, 100), 'THE KITCHEN', fill=(50, 30, 10, A))
    bench(im, 20, 270); bench(im, 554, 804)
    t = pot(im, 140, 560, 80, (150, 90, 60)); d = ImageDraw.Draw(im)                              # aloe
    for a in range(200, 345, 18): leaf(d, 140, t, a, 110, (110, 150, 110), .25)
    d.rectangle((96, 590, 186, 612), fill=(236, 228, 206, A)); d.text((118, 594), 'ALOE', fill=(60, 30, 20, A))
    t = pot(im, 680, 560, 70); d = ImageDraw.Draw(im)                                             # feverfew: little daisies
    rnd = random.Random(3)
    for _ in range(14):
        x, y = 680 + rnd.randint(-50, 50), t - rnd.randint(30, 120); d.line((680, t, x, y), fill=(70, 120, 60, A), width=2)
        for a in range(0, 360, 45): d.ellipse((x + 7 * math.cos(math.radians(a)) - 4, y + 7 * math.sin(math.radians(a)) - 4, x + 7 * math.cos(math.radians(a)) + 4, y + 7 * math.sin(math.radians(a)) + 4), fill=(246, 246, 240, A))
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(230, 190, 40, A))
    d.rectangle((630, 590, 730, 612), fill=(236, 228, 206, A)); d.text((640, 594), 'FEVERFEW', fill=(60, 30, 20, A))
    return im
def glass_left():                                                                           # the fern case, the potting table, a skull used as a planter
    im, d = glasswall(); bench(im, 20, 804)
    # a Wardian case (a glass fern case)
    d.rectangle((60, 380, 330, 560), fill=(0, 0, 0, 0)); d.rectangle((60, 380, 330, 560), outline=(30, 40, 34, A), width=6)
    d.polygon([(60, 380), (195, 300), (330, 380)], outline=(30, 40, 34, A), fill=None); d.line((60, 380, 195, 300), fill=(30, 40, 34, A), width=6); d.line((195, 300, 330, 380), fill=(30, 40, 34, A), width=6)
    d.rectangle((66, 386, 324, 554), fill=(80, 110, 90, A))
    for a in range(190, 350, 14): leaf(d, 195, 550, a, 120, (60, 130, 70), .25)
    d.rectangle((60, 540, 330, 560), fill=(60, 44, 30, A))
    # a skull with something growing out of it
    sphere(im, (440, 470, 530, 560), (222, 214, 196)); d = ImageDraw.Draw(im)
    d.ellipse((456, 496, 476, 516), fill=(30, 20, 10, A)); d.ellipse((492, 496, 512, 516), fill=(30, 20, 10, A)); d.rectangle((470, 530, 500, 558), fill=(200, 190, 172, A))
    for a in (220, 250, 280, 310): leaf(d, 485, 476, a, 60, (70, 130, 70), .4)
    for (x, y) in [(470, 420), (500, 410), (514, 430)]: sphere(im, (x - 6, y - 6, x + 6, y + 6), (240, 220, 80))
    d = ImageDraw.Draw(im)
    # trowel, string, seed packets
    d.rectangle((600, 540, 660, 548), fill=(90, 60, 36, A)); d.polygon([(660, 536), (700, 544), (660, 552)], fill=(160, 160, 166, A))
    for i, c in enumerate([(200, 170, 120), (180, 140, 160), (150, 180, 140)]): d.rectangle((600 + i * 50, 480 + (i % 2) * 6, 640 + i * 50, 536), fill=c + (A,), outline=(90, 70, 50, A))
    sphere(im, (720, 500, 770, 550), (150, 120, 80)); d = ImageDraw.Draw(im)
    return im
def glass_floor():
    im, d = new(824, 824, (110, 60, 46, A))
    for y in range(0, 824, 46):
        for x in range(0 if (y // 46) % 2 == 0 else -46, 824, 92): d.rectangle((x + 2, y + 2, x + 44, y + 44), fill=(150, 80, 56, A)); d.rectangle((x + 48, y + 2, x + 90, y + 44), fill=(220, 206, 180, A))
    return im
def glass_ceiling():
    im, d = new(824, 824, (60, 80, 96, A))
    for x in range(0, 825, 103): d.rectangle((x - 6, 0, x + 6, 824), fill=(30, 40, 34, A))
    for y in range(0, 825, 206): d.rectangle((0, y - 6, 824, y + 6), fill=(30, 40, 34, A))
    rnd = random.Random(8)
    for _ in range(26): x, y = rnd.randrange(824), rnd.randrange(824); leaf(d, x, y, rnd.randrange(360), 60, (50, 90, 60), .4)   # vines across the glass
    return im

def kit_right3():                                                                           # a glazed door to the glasshouse, left of the dresser
    im = R2.kit_right(); d = ImageDraw.Draw(im)
    fresh, _ = kitwall(); im.paste(fresh.crop((660, 600, 824, 820)), (660, 600)); d = ImageDraw.Draw(im)      # the old flat bread circle goes
    floorshadow(im, 735, 798, 120); d = ImageDraw.Draw(im)
    d.rectangle((684, 720, 786, 736), fill=OAK_L + (A,)); d.rectangle((692, 736, 704, 796), fill=OAK_D + (A,)); d.rectangle((766, 736, 778, 796), fill=OAK_D + (A,))   # a stool
    cylinder(im, (694, 610, 776, 720), (196, 170, 120)); d = ImageDraw.Draw(im)                   # a stoneware crock
    d.rectangle((694, 640, 776, 652), fill=(110, 80, 50, A)); d.text((712, 664), 'BREAD', fill=(90, 60, 30, A))
    d.ellipse((690, 600, 780, 620), fill=(176, 150, 104, A)); sphere(im, (726, 588, 744, 606), (150, 120, 80)); d = ImageDraw.Draw(im)
    d.rectangle((14, 150, 186, 800), fill=OAK_D + (A,))
    d.rectangle((26, 162, 174, 800), fill=OAK + (A,), outline=OAK_D + (A,), width=4)
    d.rectangle((40, 176, 160, 470), fill=(140, 170, 140, A), outline=OAK_D + (A,), width=4)
    for a in (200, 230, 300, 330): leaf(d, 100, 470, a, 90, (60, 110, 60), .35)                       # leaves pressed against the glass
    d.line((100, 176, 100, 470), fill=OAK_D + (A,), width=3); d.line((40, 320, 160, 320), fill=OAK_D + (A,), width=3)
    d.rectangle((40, 500, 160, 780), outline=OAK_D + (A,), width=4)
    sphere(im, (146, 480, 162, 496), BRASS); d = ImageDraw.Draw(im)
    d.rectangle((30, 120, 170, 142), fill=BRASS + (A,)); d.text((46, 124), 'THE GLASSHOUSE', fill=(50, 30, 10, A))
    return im
def kit_back3():                                                                            # the dumbwaiter hatch, between the baize door and the sink
    im = R2.kit_back(); d = ImageDraw.Draw(im)
    d.rectangle((268, 260, 376, 480), fill=OAK_D + (A,))
    d.rectangle((276, 268, 368, 472), fill=(14, 10, 8, A))
    d.rectangle((282, 360, 362, 466), fill=OAK + (A,), outline=OAK_D + (A,), width=3)                   # the little car, waiting
    d.rectangle((282, 410, 362, 416), fill=OAK_D + (A,))
    d.line((300, 268, 300, 360), fill=(200, 180, 140, A), width=3); d.line((344, 268, 344, 360), fill=(200, 180, 140, A), width=3)   # ropes
    d.line((372, 280, 372, 470), fill=(200, 180, 140, A), width=3); sphere(im, (366, 460, 378, 472), (170, 140, 90))
    d = ImageDraw.Draw(im); d.rectangle((270, 486, 374, 506), fill=BRASS + (A,)); d.text((278, 490), 'DUMBWAITER', fill=(50, 30, 10, A))
    sphere(im, (300, 230, 320, 250), BRASS); d = ImageDraw.Draw(im); d.text((326, 234), 'ring', fill=(80, 60, 40, A))   # the bell
    return im

if __name__ == '__main__':
    save(map_front3(), 'map-front'); save(map_right3(), 'map-right'); save(map_ceiling3(), 'map-ceiling')
    save(hall_back3(), 'hall-back'); save(land_back3(), 'land-back'); save(attic_back3(), 'attic-back'); save(hall_right3(), 'hall-right')
    save(parlor_back3(), 'parlor-back')
    save(lib_front(), 'library-front'); save(lib_right(), 'library-right'); save(lib_back(), 'library-back'); save(lib_left(), 'library-left'); save(lib_floor(), 'library-floor'); save(lib_ceiling(), 'library-ceiling')
    save(soc_front(), 'society-front'); save(soc_right(), 'society-right'); save(soc_back(), 'society-back'); save(soc_left(), 'society-left'); save(soc_floor(), 'society-floor'); save(soc_ceiling(), 'society-ceiling')
    save(priv_front(), 'private-front'); save(priv_right(), 'private-right'); save(priv_back(), 'private-back'); save(priv_left(), 'private-left'); save(priv_floor(), 'private-floor'); save(priv_ceiling(), 'private-ceiling')
    save(glass_front(), 'glass-front'); save(glass_right(), 'glass-right'); save(glass_back(), 'glass-back'); save(glass_left(), 'glass-left'); save(glass_floor(), 'glass-floor'); save(glass_ceiling(), 'glass-ceiling'); glass_tentacle()
    save(kit_right3(), 'kitchen-right'); save(kit_back3(), 'kitchen-back')
    R2.FLAT.update({'society': SOCC, 'library': LIB, 'private': PRIV, 'glass': (90, 110, 90)})
    R2.flatten_all()
