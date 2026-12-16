# Atticus's tunnels, retextured (16 Dec 2026, Marie: "textures in Atticus's tunnels need improvement, as do the items").
# A new wall under everything: old granite blocks and brick patches, each block shaded round, damp running down from the joints,
# white salts, moss and the Charles's tide line. The faces from rooms_art4/5 are redrawn on top of it, and the left wall gets
# his coat with real folds, a shelf of his things, and a wash-stand. Run: python3 tools/rooms_art12.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
import rooms_art4 as R4, rooms_art5 as R5
from rooms_art3 import sphere, cylinder, vshade, floorshadow, dk, lt
from rooms_art9 import shaded, cobweb
from PIL import Image, ImageDraw, ImageFilter

def tunwall12(seed=91):
    rnd = random.Random(seed); im, d = new(bg=(22, 20, 20, A))
    y = 0
    while y < 800:
        h = rnd.randint(46, 70); x = -rnd.randint(0, 60)
        while x < W:
            w = rnd.randint(70, 130); c = rnd.choice([(64, 62, 58), (58, 56, 54), (70, 66, 60), (54, 50, 48), (66, 62, 62), (60, 60, 52)]); f_ = rnd.uniform(.85, 1.12); c = tuple(int(v * f_) for v in c)
            if rnd.random() < .05: c = (84, 54, 44)                                                     # a brick patch
            shaded(im, [(x + 3, y + 3), (x + w - 3, y + 3), (x + w - 3, y + h - 3), (x + 3, y + h - 3)], c, light=-.3, amb=.55, spec=.06, vert=rnd.random() < .5)
            x += w
        y += h
    arr = np.array(im).astype(np.int16); n = np.random.default_rng(seed).integers(-14, 14, arr.shape[:2])     # grit
    arr[..., :3] += n[..., None]; im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for _ in range(26):                                                                                    # damp running down from the joints
        x = rnd.randint(0, W); y0 = rnd.randint(0, 400); L = rnd.randint(150, 420)
        gd.line([(x + math.sin(k / 6) * 3, y0 + k * 6) for k in range(L // 6)], fill=(8, 12, 10, 140), width=rnd.randint(8, 22))
    for _ in range(10): x, y = rnd.randint(0, W), rnd.randint(300, 680); gd.ellipse((x - 30, y - 10, x + 30, y + 10), fill=(220, 220, 206, 40))   # white salts
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(4)))
    vshade(im, (0, 680, W, 800), (30, 40, 36), .9, .55); d = ImageDraw.Draw(im)
    pts = [(x, 680 + 8 * math.sin(x / 40) + rnd.randint(-3, 3)) for x in range(0, W + 1, 12)]
    d.line(pts, fill=(150, 150, 130, A), width=3); d.line([(x, y + 5) for (x, y) in pts], fill=(60, 90, 60, A), width=3)
    for _ in range(60): x = rnd.randint(0, W); y = 690 + rnd.randint(0, 100); d.ellipse((x - 6, y - 3, x + 6, y + 3), fill=rnd.choice([(50, 80, 50), (60, 96, 56), (40, 66, 44)]) + (A,))   # moss
    d.rectangle((0, 796, W, H), fill=(16, 16, 16, A))
    return im, ImageDraw.Draw(im)
R4.tunwall = tunwall12

def coat(im, x0, top, x1, foot, col=(26, 24, 30)):
    """a long black frock coat hanging from a hook, with real folds: shaded panels, hollows and ridges"""
    shaded(im, [(x0 + 30, top), (x1 - 30, top), (x1, foot), (x0, foot)], col, spec=.25, amb=.5); d = ImageDraw.Draw(im)
    n = 6
    for k in range(1, n):
        t = k / n; xt = x0 + 30 + (x1 - x0 - 60) * t; xb = x0 + (x1 - x0) * t + (8 if k % 2 else -8)
        g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.line((xt, top + 60, xb, foot), fill=(0, 0, 0, 120), width=10); gd.line((xt + 6, top + 60, xb + 7, foot), fill=(120, 116, 130, 50), width=4)
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(im)
    d.polygon([(x0 + 30, top), (x0 + 60, top), (x0 + 70, top + 160), (x0 + 40, top + 170)], fill=lt(col, 1.6) + (A,))                         # lapel
    d.polygon([(x1 - 30, top), (x1 - 60, top), (x1 - 70, top + 160), (x1 - 40, top + 170)], fill=lt(col, 1.4) + (A,))
    for y in range(top + 180, top + 360, 50): sphere(im, ((x0 + x1) / 2 - 5, y, (x0 + x1) / 2 + 5, y + 10), BRASS_D)
    d = ImageDraw.Draw(im); d.arc((x0 - 4, foot - 20, x1 + 4, foot + 16), 0, 180, fill=dk(col, .5) + (A,), width=4)

def tun_left12():
    im, d = tunwall12(93)
    # the cot, with a rumpled blanket and a pillow that looks slept on
    floorshadow(im, 270, 800, 420, 24, 150)
    shaded(im, [(80, 620), (460, 620), (460, 690), (80, 690)], (120, 110, 90), vert=True, spec=.1); d = ImageDraw.Draw(im)
    d.rectangle((70, 680, 470, 700), fill=OAK_D + (A,))
    for lx in (90, 440): d.rectangle((lx, 700, lx + 14, 790), fill=OAK_D + (A,))
    sphere(im, (90, 596, 200, 648), (204, 198, 182), spec=.1); d = ImageDraw.Draw(im)
    shaded(im, [(230, 610), (420, 600), (450, 690), (380, 720), (220, 690)], (72, 40, 52), spec=.2); d = ImageDraw.Draw(im)
    for k in range(4): d.arc((240 + k * 40, 610, 300 + k * 40, 700), 200, 330, fill=(40, 20, 30, A), width=3)
    # a shelf of his things
    shadow(im, (110, 370, 470, 386), 6, 150); shaded(im, [(110, 360), (470, 360), (470, 376), (110, 376)], OAK_L, vert=True); d = ImageDraw.Draw(im)
    for x in (130, 440): d.polygon([(x, 376), (x + 20, 376), (x, 400)], fill=OAK_D + (A,))
    d.rectangle((130, 286, 196, 360), fill=BRASS_D + (A,)); d.rectangle((138, 294, 188, 352), fill=(180, 170, 150, A))                       # a photograph: a woman in black
    d.ellipse((152, 300, 174, 322), fill=(60, 50, 50, A)); d.polygon([(146, 352), (180, 352), (172, 320), (154, 320)], fill=(40, 34, 40, A))
    sphere(im, (214, 322, 254, 362), BRASS, spec=.8); d = ImageDraw.Draw(im); d.ellipse((222, 330, 246, 354), fill=(236, 230, 214, A)); d.line((234, 342, 234, 334), fill=(20, 20, 20, A), width=2); d.line((234, 342, 241, 345), fill=(20, 20, 20, A), width=2)   # pocket watch, stopped
    for k, c in enumerate([(70, 40, 30), (40, 50, 70), (90, 70, 40)]): shaded(im, [(280 + k * 22, 290), (300 + k * 22, 290), (300 + k * 22, 360), (280 + k * 22, 360)], c, spec=.15)
    d = ImageDraw.Draw(im)
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.rounded_rectangle((360, 300, 420, 360), 10, fill=(200, 230, 220, 70), outline=(230, 240, 240, 160), width=2)
    for k in range(5): x, y = 372 + (k * 13) % 40, 310 + (k * 17) % 40; gd.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(220, 255, 140, 220))   # a jar of fireflies, in December
    im.alpha_composite(g); glow(im, (340, 280, 440, 380), (200, 255, 140), 60, 14); d = ImageDraw.Draw(im)
    # the coat rack: stand, top hat, muffler, and the coat with folds
    floorshadow(im, 580, 806, 170, 26, 160); d = ImageDraw.Draw(im)
    for a_ in (-1, 0, 1): d.line((580, 790, 580 + a_ * 58, 808), fill=OAK_D + (A,), width=8)
    cylinder(im, (572, 170, 588, 796), OAK); sphere(im, (568, 150, 592, 174), OAK_L); d = ImageDraw.Draw(im)
    for (x1, y1) in [(536, 186), (624, 186), (546, 220), (614, 220)]: d.line((580, 200, x1, y1), fill=OAK_D + (A,), width=6)
    coat(im, 490, 196, 600, 660)
    shaded(im, [(630, 200), (660, 200), (668, 460), (640, 470)], (150, 30, 34), spec=.3)                                                       # the red muffler
    d = ImageDraw.Draw(im); [d.line((632 + k * 4, 470, 634 + k * 4, 490), fill=(150, 30, 34, A), width=2) for k in range(9)]
    shaded(im, [(540, 120), (620, 120), (616, 54), (544, 54)], (24, 22, 26), spec=.4); d = ImageDraw.Draw(im)                                    # top hat
    shaded(im, [(520, 118), (640, 118), (640, 132), (520, 132)], (20, 18, 22), vert=True); d = ImageDraw.Draw(im); d.rectangle((544, 104, 616, 116), fill=(70, 20, 26, A))
    # the trunk
    shadow(im, (650, 676, 820, 806), 6, 140); shaded(im, [(656, 690), (814, 690), (814, 800), (656, 800)], (80, 52, 30), spec=.15)
    cylinder(im, (656, 670, 814, 700), (70, 44, 26), horizontal=True); d = ImageDraw.Draw(im)
    d.rectangle((716, 730, 754, 750), fill=(226, 214, 186, A)); d.text((724, 734), 'A. N.', fill=(40, 24, 14, A))
    cobweb(im, 0, 0, 140, 0, 90, 21, 80); cobweb(im, 824, 0, 120, 90, 180, 22, 80)
    return im

def tun_right12():
    im = R5.tun_right5(); bare, _ = tunwall12(91)
    im.paste(bare.crop((120, 196, 700, 340)), (120, 196)); d = ImageDraw.Draw(im)
    shaded(im, [(130, 214), (690, 214), (690, 228), (130, 228)], OAK_L, vert=True, spec=.2); d = ImageDraw.Draw(im)
    STEEL = (170, 176, 184)
    # his tools: tongs, a ball-peen hammer, files, a wrench, calipers, a soldering iron, a coil of copper wire
    d.line((170, 228, 150, 330), fill=STEEL + (A,), width=5); d.line((178, 228, 198, 330), fill=STEEL + (A,), width=5); d.ellipse((166, 240, 182, 256), fill=(90, 94, 100, A))
    d.line((250, 228, 250, 320), fill=(120, 80, 46, A), width=8); shaded(im, [(226, 300), (274, 300), (274, 326), (226, 326)], (80, 84, 90), vert=True, spec=.5); d = ImageDraw.Draw(im)
    for k in range(3): x = 310 + k * 18; d.rectangle((x - 3, 236, x + 3, 320), fill=(110, 114, 120, A)); d.rectangle((x - 5, 228, x + 5, 250), fill=(90, 60, 36, A))
    d.line((400, 230, 400, 320), fill=STEEL + (A,), width=7); d.arc((384, 304, 416, 336), 300, 240, fill=STEEL + (A,), width=8)
    d.line((460, 230, 444, 320), fill=BRASS + (A,), width=3); d.line((460, 230, 476, 320), fill=BRASS + (A,), width=3); d.arc((440, 250, 480, 290), 200, 340, fill=BRASS + (A,), width=2)
    d.line((530, 230, 530, 280), fill=(60, 40, 30, A), width=10); d.line((530, 280, 540, 330), fill=(150, 90, 60, A), width=4)
    for k in range(6): d.ellipse((590 - k * 2, 240 + k * 4, 660 + k * 2, 300 + k * 4), outline=(190, 110, 60, A), width=2)
    return im

def tun_front12():
    im = R4.tun_front3(); d = ImageDraw.Draw(im)
    # the tunnel mouth: faint arch rings going away into the black, and a breath of cold air
    for k in range(1, 6):
        t = k / 6; cx, w = 206 + 0, 0
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for k in range(1, 6):
        m = 18 * k; gd.arc((300 + m, 210 + m * 1.2, 524 - m, 430 + m * .4), 180, 360, fill=(90, 86, 80, 90 - k * 14), width=3)
        gd.line((300 + m, 320 + m * .9, 300 + m, 800 - m * 1.6), fill=(90, 86, 80, 70 - k * 12), width=2); gd.line((524 - m, 320 + m * .9, 524 - m, 800 - m * 1.6), fill=(90, 86, 80, 70 - k * 12), width=2)
    im.alpha_composite(g)
    return im

if __name__ == '__main__':
    save(tun_front12(), 'tunnels-front'); save(tun_right12(), 'tunnels-right'); save(R4.tun_back3(), 'tunnels-back'); save(tun_left12(), 'tunnels-left')
