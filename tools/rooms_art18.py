# Shackles and bolts (16 Dec 2026, Marie): iron rings bolted into the floor and walls, short chains, open cuffs, in the cellar
# lab, the Society room and Petunia's rooms. Gothic horror and an adult implication; suggestive, never explicit.
# Separate pieces so rooms.js can place them: shackle-wall.png, shackle-floor.png, shackle-velvet.png. Run: python3 tools/rooms_art18.py
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
from rooms_art3 import sphere, dk, lt
from rooms_art9 import shaded
from PIL import Image, ImageDraw, ImageFilter
IR, IR_L, IR_D = (70, 66, 64), (140, 134, 128), (30, 28, 28)
def ring(d, cx, cy, r, w=7):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=IR_D + (A,), width=w + 2); d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=IR + (A,), width=w)
    d.arc((cx - r, cy - r, cx + r, cy + r), 200, 280, fill=IR_L + (A,), width=max(2, w // 3))
def chain(d, pts, link=7):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / link))
        for k in range(n):
            t = (k + .5) / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if k % 2: d.ellipse((x - 6, y - 3, x + 6, y + 3), outline=IR + (A,), width=3)
            else: d.ellipse((x - 3, y - 6, x + 3, y + 6), outline=IR_L + (A,), width=3)
def cuff(d, cx, cy, r, lining=None, open_=True):
    if lining: d.arc((cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3), 30 if open_ else 0, 330 if open_ else 360, fill=lining + (A,), width=6)
    d.arc((cx - r, cy - r, cx + r, cy + r), 30 if open_ else 0, 330 if open_ else 360, fill=IR_D + (A,), width=9); d.arc((cx - r, cy - r, cx + r, cy + r), 30 if open_ else 0, 330 if open_ else 360, fill=IR + (A,), width=6)
    d.arc((cx - r, cy - r, cx + r, cy + r), 150, 230, fill=IR_L + (A,), width=2)
    d.ellipse((cx + r * .7 - 4, cy - r * .55 - 4, cx + r * .7 + 4, cy - r * .55 + 4), fill=IR_L + (A,))      # the hinge pin
def wall():
    im = Image.new('RGBA', (200, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for cx in (50, 150):
        shaded(im, [(cx - 18, 20), (cx + 18, 20), (cx + 18, 56), (cx - 18, 56)], IR, spec=.4); d = ImageDraw.Draw(im)      # the plate, four bolts
        for bx, by in ((-12, 26), (12, 26), (-12, 50), (12, 50)): d.ellipse((cx + bx - 3, by - 3, cx + bx + 3, by + 3), fill=IR_L + (A,))
        ring(d, cx, 66, 14, 5)
        chain(d, [(cx, 80), (cx + (8 if cx < 100 else -8), 150), (cx, 178)])
        cuff(d, cx, 196, 20)
    return im
def floor(lining=None):
    im = Image.new('RGBA', (220, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((10, 70, 210, 116), fill=(0, 0, 0, 120)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im)
    shaded(im, [(20, 70), (76, 70), (84, 96), (12, 96)], IR, vert=True, spec=.4); d = ImageDraw.Draw(im)                  # a floor plate, bolted
    for bx in (22, 74): d.ellipse((bx - 3, 80, bx + 3, 86), fill=IR_L + (A,))
    d.ellipse((30, 60, 66, 84), outline=IR_D + (A,), width=8); d.ellipse((30, 60, 66, 84), outline=IR + (A,), width=5)       # the ring, lying flat
    chain(d, [(64, 76), (110, 92), (150, 84)], 7)
    cx, cy = 176, 84; d.ellipse((cx - 30, cy - 16, cx + 30, cy + 16), outline=IR_D + (A,), width=9)
    if lining: d.ellipse((cx - 26, cy - 12, cx + 26, cy + 12), outline=lining + (A,), width=6)
    d.arc((cx - 30, cy - 16, cx + 30, cy + 16), 0, 300, fill=IR + (A,), width=5); d.arc((cx - 30, cy - 16, cx + 30, cy + 16), 180, 250, fill=IR_L + (A,), width=2)
    return im
if __name__ == '__main__':
    wall().save(os.path.join(OUT, 'shackle-wall.png')); floor().save(os.path.join(OUT, 'shackle-floor.png')); floor((150, 24, 44)).save(os.path.join(OUT, 'shackle-velvet.png'))
