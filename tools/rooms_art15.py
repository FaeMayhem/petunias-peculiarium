# The landing (16 Dec 2026, Marie): "lengthen the window, a proper Victorian window seat, artwork, a lamp, a small bookshelf,
# a side table"; and the linen cupboard opens onto odd things hidden in the linen, with something at the back that isn't
# accessible yet. Run: python3 tools/rooms_art15.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
from rooms_art2 import landwall, door
from rooms_art3 import sphere, cylinder, floorshadow, dk, lt
from rooms_art9 import shaded
from rooms_art13 import frame, photo
from rooms_art14 import towels, bottle
from PIL import Image, ImageDraw, ImageFilter

PLUM = (110, 40, 50)
def land_left15():
    im, d = landwall()
    door(d, 120, 200, 330, 800, wood=(70, 30, 40))
    d.rectangle((180, 160, 270, 186), fill=BRASS_D + (A,)); d.text((196, 166), 'P. P.', fill=(230, 210, 160, A))
    d.polygon([(296, 520), (318, 516), (322, 556), (298, 560)], fill=(236, 228, 206, A)); d.text((300, 530), 'PRESS', fill=(60, 30, 20, A))
    # the window, longer and lower, with a deep reveal and drapes tied back
    shaded(im, [(452, 60), (800, 60), (800, 610), (452, 610)], WOOD, amb=.6); d = ImageDraw.Draw(im)
    d.rectangle((476, 84, 776, 600), fill=(0, 0, 0, 0))
    for x in (476, 576, 676, 776): d.line((x, 84, x, 600), fill=WOOD_D + (A,), width=8)
    for y in (84, 260, 430, 600): d.line((476, y, 776, y), fill=WOOD_D + (A,), width=8)
    for sg, x in ((1, 452), (-1, 800)):                                                                    # drapes, gathered and tied
        pts = [(x, 40), (x + sg * 70, 40), (x + sg * 40, 330), (x + sg * 56, 620), (x, 620)]
        shaded(im, pts, PLUM, spec=.3); d = ImageDraw.Draw(im)
        for k in range(4): d.line((x + sg * (10 + k * 14), 44, x + sg * (8 + k * 9), 330), fill=dk(PLUM, .6) + (A,), width=3)
        d.ellipse((x + sg * 30 - 14, 320, x + sg * 30 + 14, 344), fill=BRASS + (A,))
    shaded(im, [(430, 30), (822, 30), (822, 46), (430, 46)], BRASS, vert=True, spec=.5)
    # the window seat: a panelled box with shelves for books, a deep tufted cushion, bolsters
    floorshadow(im, 630, 800, 420, 20, 150)
    shaded(im, [(440, 640), (812, 640), (812, 800), (440, 800)], WOOD, amb=.6, spec=.1); d = ImageDraw.Draw(im)
    for k, x in enumerate(range(456, 800, 86)):                                                            # open shelves of books in the seat's base
        d.rectangle((x, 660, x + 74, 786), fill=(30, 18, 12, A)); bx = x + 4; rnd = random.Random(k)
        while bx < x + 70: w = rnd.randint(8, 14); h = rnd.randint(70, 110); c = rnd.choice([(92, 30, 34), (40, 58, 44), (54, 44, 78), (110, 84, 40), (36, 40, 52)]); shaded(im, [(bx, 786 - h), (bx + w, 786 - h), (bx + w, 786), (bx, 786)], c, spec=.1); bx += w + 1
        d = ImageDraw.Draw(im)
    shaded(im, [(436, 610), (816, 610), (816, 644), (436, 644)], (150, 52, 64), vert=True, spec=.35); d = ImageDraw.Draw(im)
    for x in range(470, 800, 50): d.ellipse((x - 4, 622, x + 4, 630), fill=(90, 30, 40, A))                    # tufting buttons
    for x0 in (450, 740): cylinder(im, (x0, 570, x0 + 64, 616), (190, 150, 90), horizontal=True)              # bolsters
    sphere(im, (560, 572, 640, 616), (120, 140, 110), spec=.2); d = ImageDraw.Draw(im)                          # a cushion
    shaded(im, [(660, 600), (720, 596), (722, 612), (662, 614)], (60, 40, 70), spec=.2)                        # a book left open
    # a little side table between the door and the window, with a lamp; a painting above it
    floorshadow(im, 392, 800, 110, 14, 150)
    shaded(im, [(352, 600), (432, 600), (432, 614), (352, 614)], OAK_L, vert=True, spec=.3)
    for x in (360, 418): cylinder(im, (x, 614, x + 8, 796), OAK)
    cylinder(im, (378, 540, 406, 600), (140, 70, 60)); d = ImageDraw.Draw(im)
    shaded(im, [(362, 494), (422, 494), (434, 540), (350, 540)], (236, 210, 160), spec=.2)                     # a fringed shade
    d = ImageDraw.Draw(im); [d.line((350 + k * 6, 540, 350 + k * 6, 548), fill=(200, 160, 100, A), width=2) for k in range(15)]
    glow(im, (320, 450, 466, 600), (255, 210, 140), 80, 18)
    inner = frame(im, (346, 250, 440, 380), oval=True); photo(im, (inner[0] + 8, inner[1] + 8, inner[2] - 8, inner[3] - 8), 'sitter', 77)
    return im

def linen_open():
    """inside the linen cupboard: shelves of folded linen and towels, odd things tucked among them, and at the back, a faint glow"""
    Wd, Hd = 600, 720; im = Image.new('RGBA', (Wd, Hd), (40, 26, 18, A)); d = ImageDraw.Draw(im)
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for k in range(6): gd.ellipse((300 - 40 - k * 30, 470 - 50 - k * 20, 300 + 40 + k * 30, 470 + 50 + k * 20), outline=(150, 130, 255, 120 - k * 16), width=6)   # the far back: a swirl of light
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im)
    for y in (150, 320, 490, 660): shaded(im, [(10, y), (590, y), (590, y + 16), (10, y + 16)], OAK_L, vert=True, spec=.2)
    d = ImageDraw.Draw(im)
    towels(im, 30, 230, 150, [(240, 232, 214), (232, 222, 200), (240, 232, 214), (216, 200, 176)])
    towels(im, 330, 560, 150, [(190, 70, 80), (240, 232, 214), (120, 140, 170)])
    towels(im, 30, 260, 320, [(236, 230, 216), (236, 230, 216), (226, 220, 206), (236, 230, 216), (230, 224, 210)])
    # odd things among the linen: a pair of false teeth, a doll's arm, a jar of lavender, a horseshoe, a bundle of letters... no, those are elsewhere
    sphere(im, (300, 276, 340, 316), (236, 226, 210), spec=.3); d = ImageDraw.Draw(im); d.arc((300, 290, 340, 320), 0, 180, fill=(200, 80, 90, A), width=6)   # false teeth
    for k in range(5): d.rectangle((308 + k * 6, 300, 312 + k * 6, 306), fill=(250, 250, 244, A))
    bottle(im, 420, 316, 70, (150, 120, 200)); d = ImageDraw.Draw(im); d.text((400, 280), 'lavender', fill=(60, 30, 20, A))
    d.arc((470, 260, 540, 330), 200, 340, fill=(140, 140, 146, A), width=10)                                    # a horseshoe
    cylinder(im, (40, 440, 220, 488), (230, 210, 200), horizontal=True); d = ImageDraw.Draw(im)                # a doll's arm, porcelain
    sphere(im, (210, 452, 240, 482), (236, 220, 210)); d = ImageDraw.Draw(im)
    d.text((60, 520), 'SHEETS - SPARE ROOM', fill=(230, 220, 200, A))
    towels(im, 380, 570, 490, [(240, 232, 214), (240, 232, 214)])
    d.rectangle((200, 560, 400, 600), fill=(30, 20, 30, A)); d.text((218, 572), 'do not move these', fill=(200, 190, 220, A))
    return im

if __name__ == '__main__':
    save(land_left15(), 'land-left')
    linen_open().convert('RGB').save(os.path.join(OUT, 'linen-open.webp'), quality=82)
