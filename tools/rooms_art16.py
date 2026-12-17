# The glasshouse, filled (16 Dec 2026, Marie): "see that greenhouse entirely filled with plants"; the shears float, so they go
# on a tool board; a seed cabinet like a card catalogue of rare, medicinal and poisonous seeds. Drawn over copies of the
# faces (glass-*-base.png): hanging baskets of ivy and ferns from the roof bars, palms, aspidistras and ferns on the floor,
# a vine climbing the glazing, the tool board, the seed cabinet with a seed tray on top. Run: python3 tools/rooms_art16.py
import math, random, sys, os, shutil
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
from rooms_art3 import sphere, cylinder, floorshadow, dk, lt, leaf
from rooms_art9 import shaded
from PIL import Image, ImageDraw, ImageFilter

G1, G2, G3, G4 = (60, 120, 60), (80, 140, 70), (40, 96, 54), (110, 160, 80)
def base(face):
    src = os.path.join(OUT, f'glass-{face}.png'); b = os.path.join(OUT, f'glass-{face}-base.png')
    if not os.path.exists(b): shutil.copy(src, b)
    return Image.open(b).convert('RGBA')

def frond(d, x, y, ang, ln, col, rnd, n=14, droop=.5):
    pts = []
    for k in range(n + 1):
        t = k / n; a = math.radians(ang + droop * 60 * t * t)
        pts.append((x + ln * t * math.cos(a), y + ln * t * math.sin(a) + droop * 40 * t * t))
    d.line(pts, fill=dk(col, .7) + (A,), width=2)
    for k in range(1, n):
        px, py = pts[k]; t = k / n; L = ln * .16 * (1 - abs(t - .4))
        a = math.atan2(pts[k + 1][1] - py, pts[k + 1][0] - px)
        for sg in (-1, 1):
            b = a + sg * 1.1; c = rnd.choice([col, lt(col, 1.15), dk(col, .9)])
            d.polygon([(px, py), (px + L * math.cos(b) + 2, py + L * math.sin(b)), (px + L * math.cos(b) - 2, py + L * math.sin(b) + 3)], fill=c + (A,))
def fern(im, cx, y, size, rnd):
    d = ImageDraw.Draw(im)
    for k in range(11): frond(d, cx, y, -180 + k * 18 + rnd.uniform(-6, 6), size * rnd.uniform(.8, 1.1), rnd.choice([G1, G2, G4]), rnd, droop=.6)
def palm(im, cx, y, size, rnd):
    d = ImageDraw.Draw(im); d.line((cx, y, cx + rnd.uniform(-8, 8), y - size * .6), fill=(110, 90, 60, A), width=8); top = (cx, y - size * .6)
    for k in range(9):
        a = -170 + k * 20; L = size * rnd.uniform(.7, 1)
        pts = [(top[0] + L * t * math.cos(math.radians(a)), top[1] + L * t * math.sin(math.radians(a)) + 50 * t * t) for t in [i / 12 for i in range(13)]]
        d.line(pts, fill=G3 + (A,), width=3)
        for i, (px, py) in enumerate(pts[1:-1]):
            for sg in (-1, 1): d.line((px, py, px + sg * 6, py + 22 - i), fill=rnd.choice([G1, G2]) + (A,), width=2)
def aspidistra(im, cx, y, size, rnd):
    for k in range(9):
        a = -150 + k * 15 + rnd.uniform(-5, 5); L = size * rnd.uniform(.75, 1.05); rad = math.radians(a)
        ex, ey = cx + L * math.cos(rad), y + L * math.sin(rad) * 1.1; mx, my = (cx + ex) / 2, (y + ey) / 2; w = L * .14
        px, py = -math.sin(rad) * w, math.cos(rad) * w
        shaded(im, [(cx, y), (mx + px, my + py), (ex, ey), (mx - px, my - py)], rnd.choice([G3, G1, (50, 106, 60)]), spec=.4, amb=.6)
def pot(im, cx, foot, w, col=(176, 92, 58)):
    floorshadow(im, cx, foot, w * 1.5, max(6, w * .2), 140)
    shaded(im, [(cx - w / 2, foot - w * .8), (cx + w / 2, foot - w * .8), (cx + w * .36, foot), (cx - w * .36, foot)], col, spec=.2)
    shaded(im, [(cx - w / 2 - 4, foot - w * .92), (cx + w / 2 + 4, foot - w * .92), (cx + w / 2 + 4, foot - w * .8), (cx - w / 2 - 4, foot - w * .8)], lt(col, 1.12), vert=True)
    return foot - w * .9
def hanging(im, cx, top, drop, rnd, kind='ivy'):
    d = ImageDraw.Draw(im); by = top + drop
    for sx in (-30, 0, 30): d.line((cx, top, cx + sx, by), fill=(60, 50, 40, A), width=2)
    if kind == 'fern': fern(im, cx, by - 6, 70, rnd)
    shaded(im, [(cx - 34, by), (cx + 34, by), (cx + 24, by + 30), (cx - 24, by + 30)], (150, 110, 70), spec=.2); d = ImageDraw.Draw(im)
    for k in range(int(by), int(by) + 30, 6): d.line((cx - 30, k, cx + 30, k), fill=(110, 80, 50, A), width=1)
    if kind == 'ivy':
        for k in range(7):
            x = cx - 30 + k * 10; L = rnd.randint(60, 160); pts = [(x + 8 * math.sin(i / 3), by + 20 + i * 6) for i in range(L // 6)]
            d.line(pts, fill=G3 + (A,), width=2)
            for i, (px, py) in enumerate(pts[::2]): d.polygon([(px, py), (px + 7, py - 4), (px + 5, py + 5)], fill=rnd.choice([G1, G2, G4]) + (A,))
def vine(im, x0, y0, x1, y1, rnd):
    d = ImageDraw.Draw(im); n = 40; pts = [(x0 + (x1 - x0) * t + 20 * math.sin(t * 9), y0 + (y1 - y0) * t) for t in [i / n for i in range(n + 1)]]
    d.line(pts, fill=(90, 70, 40, A), width=4)
    for (px, py) in pts[1::2]:
        for sg in (-1, 1): leaf(d, px, py, -90 + sg * 60 + rnd.uniform(-20, 20), rnd.randint(14, 24), rnd.choice([G1, G2, G4]), .6)
def tool_board(im, x0, y0, x1, y1):
    shadow(im, (x0 - 4, y0 + 6, x1 + 8, y1 + 8), 6, 150)
    shaded(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (120, 90, 56), amb=.65); d = ImageDraw.Draw(im)
    for x in range(x0 + 4, x1, 16): d.line((x, y0, x, y1), fill=(96, 70, 40, A), width=1)
    for x in (x0 + 14, x1 - 14): d.line((x, 0, x, y0), fill=(60, 50, 40, A), width=2)                                # hung from the roof bar on wires
    STEEL = (180, 184, 190)
    cx = x0 + 34; d.ellipse((cx - 3, y0 + 14, cx + 3, y0 + 20), fill=BRASS_D + (A,))                                 # the shears, on their nail now
    d.line((cx, y0 + 20, cx - 12, y0 + 100), fill=STEEL + (A,), width=5); d.line((cx, y0 + 20, cx + 12, y0 + 100), fill=STEEL + (A,), width=5)
    d.line((cx - 12, y0 + 100, cx - 18, y0 + 140), fill=(140, 40, 40, A), width=8); d.line((cx + 12, y0 + 100, cx + 18, y0 + 140), fill=(140, 40, 40, A), width=8)
    cx = x0 + 74; d.line((cx, y0 + 16, cx, y0 + 70), fill=(110, 80, 50, A), width=6); d.polygon([(cx - 10, y0 + 70), (cx + 10, y0 + 70), (cx, y0 + 120)], fill=STEEL + (A,))   # a trowel
    cx = x0 + 108; d.line((cx, y0 + 16, cx, y0 + 80), fill=(110, 80, 50, A), width=6)
    for k in range(3): d.line((cx - 8 + k * 8, y0 + 80, cx - 8 + k * 8, y0 + 120), fill=STEEL + (A,), width=3)                # a hand fork
    d.polygon([(x0 + 20, y0 + 150), (x0 + 60, y0 + 150), (x0 + 64, y0 + 190), (x0 + 16, y0 + 190)], fill=(200, 170, 120, A))   # gardening gloves
    d.polygon([(x0 + 70, y0 + 150), (x0 + 110, y0 + 150), (x0 + 114, y0 + 190), (x0 + 66, y0 + 190)], fill=(190, 160, 110, A))
    d.line((x0 + 120, y0 + 140, x0 + 120, y0 + 196), fill=(140, 110, 70, A), width=6); d.polygon([(x0 + 114, y0 + 196), (x0 + 126, y0 + 196), (x0 + 120, y0 + 214)], fill=(140, 110, 70, A))   # a dibber
def seed_cabinet(im, x0, y0, x1, y1):
    floorshadow(im, (x0 + x1) / 2, y1, x1 - x0 + 30, 16, 150)
    shaded(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (110, 66, 40), amb=.6, spec=.15); d = ImageDraw.Draw(im)
    cols, rows = 4, 4; w = (x1 - x0 - 20) / cols; h = (y1 - y0 - 30) / rows
    for r in range(rows):
        for c in range(cols):
            bx, by = x0 + 10 + c * w, y0 + 10 + r * h
            shaded(im, [(bx + 2, by + 2), (bx + w - 2, by + 2), (bx + w - 2, by + h - 2), (bx + 2, by + h - 2)], (130, 80, 50), vert=True, amb=.7); d = ImageDraw.Draw(im)
            d.rectangle((bx + w / 2 - 12, by + h * .25, bx + w / 2 + 12, by + h * .45), fill=BRASS + (A,)); d.rectangle((bx + w / 2 - 9, by + h * .28, bx + w / 2 + 9, by + h * .42), fill=(236, 226, 200, A))
            d.ellipse((bx + w / 2 - 4, by + h * .58, bx + w / 2 + 4, by + h * .74), fill=BRASS_L + (A,))
    d.rectangle((x0 - 6, y0 - 12, x1 + 6, y0), fill=(130, 80, 50, A))
    shaded(im, [(x0 + 10, y0 - 40), (x1 - 10, y0 - 40), (x1 - 10, y0 - 12), (x0 + 10, y0 - 12)], (90, 60, 40), vert=True)       # the seed tray on top
    d = ImageDraw.Draw(im); d.rectangle((x0 + 14, y0 - 36, x1 - 14, y0 - 16), fill=(60, 40, 28, A))
    d.rectangle((x0 + 20, y0 - 70, x1 - 20, y0 - 50), fill=BRASS + (A,)); d.text((x0 + 30, y0 - 66), 'SEEDS: RARE, MEDICINAL, POISONOUS', fill=(50, 30, 10, A))

if __name__ == '__main__':
    rnd = random.Random(16)
    im = base('front')
    for x in (120, 330, 690): hanging(im, x, 0, 90 + rnd.randint(0, 40), rnd, 'ivy' if x != 330 else 'fern')
    t = pot(im, 70, 798, 90); palm(im, 70, t, 200, rnd); t = pot(im, 450, 798, 70); aspidistra(im, 450, t, 130, rnd)
    save(im, 'glass-front')
    im = base('right')
    for x in (150, 420, 640): hanging(im, x, 0, 80 + rnd.randint(0, 50), rnd, 'fern' if x == 420 else 'ivy')
    vine(im, 790, 620, 760, 40, rnd); seed_cabinet(im, 300, 660, 560, 800); t = pot(im, 120, 798, 80); fern(im, 120, t, 110, rnd)
    save(im, 'glass-right')
    im = base('back')
    for x in (70, 740): hanging(im, x, 0, 110, rnd, 'ivy')
    vine(im, 250, 800, 260, 60, rnd); vine(im, 575, 800, 570, 60, rnd)
    t = pot(im, 200, 798, 90); palm(im, 200, t, 220, rnd); t = pot(im, 690, 798, 80); aspidistra(im, 690, t, 150, rnd)
    save(im, 'glass-back')
    im = base('left')
    tool_board(im, 286, 236, 430, 494)
    for x in (200, 560, 760): hanging(im, x, 0, 90 + rnd.randint(0, 40), rnd, 'fern' if x == 560 else 'ivy')
    t = pot(im, 60, 798, 70); fern(im, 60, t, 100, rnd)
    save(im, 'glass-left')
