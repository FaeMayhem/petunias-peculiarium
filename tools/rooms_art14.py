# The bathroom, warm and inviting (16 Dec 2026, Marie): take the specimen out of the tub (it's a separate piece now and can be
# lifted out), candles on the bath rim, a console table with toiletries, bath oils and flowers, artwork, towels, "a lot of daily
# things", and rounder, less flat shapes. Warm rosebud paper above cream-and-green tiles. Overlays in rooms.js keep their places.
# Run: python3 tools/rooms_art14.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
from rooms_art2 import door
from rooms_art3 import sphere, cylinder, floorshadow, dk, lt
from rooms_art9 import shaded
from rooms_art12 import coat
from rooms_art13 import frame
from PIL import Image, ImageDraw, ImageFilter

CREAM, ROSE, LEAF, TILE, TILE_G = (232, 214, 186), (190, 110, 110), (110, 140, 100), (238, 232, 216), (50, 100, 80)
def bathwall():
    im, d = new(bg=CREAM + (A,)); rnd = random.Random(3)
    for y in range(30, 380, 46):                                                                           # rosebud paper
        for x in range(20 + (y // 46 % 2) * 30, W, 60):
            d.line((x, y + 6, x, y + 18), fill=LEAF + (A,), width=2); d.ellipse((x - 5, y + 8, x - 1, y + 12), fill=LEAF + (A,)); d.ellipse((x - 4, y - 2, x + 4, y + 8), fill=ROSE + (A,))
    vg = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(vg).rectangle((0, 0, W, 60), fill=(80, 50, 30, 50)); im.alpha_composite(vg.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 22), fill=(90, 60, 40, A))
    shaded(im, [(0, 376), (W, 376), (W, 398), (0, 398)], (40, 90, 70), vert=True, spec=.4); d = ImageDraw.Draw(im)
    for y in range(398, 800, 36):
        for x in range(0, W, 36):
            g = (x // 36 + y // 36) % 7 == 0; c = TILE_G if g else tuple(int(v * rnd.uniform(.96, 1.02)) for v in TILE)
            shaded(im, [(x + 1, y + 1), (x + 35, y + 1), (x + 35, y + 35), (x + 1, y + 35)], c, light=-.25, amb=.9, spec=.12, vert=True)
    d = ImageDraw.Draw(im); d.rectangle((0, 796, W, H), fill=(60, 50, 40, A))
    return im, d

def candle(im, cx, foot, h=50, w=14):
    cylinder(im, (cx - w / 2, foot - h, cx + w / 2, foot), (240, 232, 210)); d = ImageDraw.Draw(im)
    d.line((cx, foot - h, cx, foot - h - 6), fill=(30, 20, 14, A), width=2)
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.ellipse((cx - 5, foot - h - 22, cx + 5, foot - h - 4), fill=(255, 214, 120, 240)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(1.5)))
    glow(im, (cx - 50, foot - h - 60, cx + 50, foot - h + 30), (255, 200, 120), 70, 18)
def bottle(im, cx, foot, h, col, w=None, stopper=(150, 110, 70)):
    w = w or h * .45; g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.rounded_rectangle((cx - w / 2, foot - h * .75, cx + w / 2, foot), int(w * .3), fill=col + (200,)); gd.rectangle((cx - w * .16, foot - h, cx + w * .16, foot - h * .72), fill=col + (200,))
    im.alpha_composite(g); d = ImageDraw.Draw(im)
    d.line((cx - w / 2 + 4, foot - h * .7, cx - w / 2 + 4, foot - 6), fill=(255, 255, 255, 150), width=2); d.ellipse((cx - w * .2, foot - h - 8, cx + w * .2, foot - h + 2), fill=stopper + (A,))
def flowers(im, cx, foot):
    cylinder(im, (cx - 22, foot - 70, cx + 22, foot), (90, 120, 150)); d = ImageDraw.Draw(im); rnd = random.Random(7)
    for k in range(9):
        a = math.radians(-150 + k * 15); ex, ey = cx + 70 * math.cos(a), foot - 70 + 70 * math.sin(a)
        d.line((cx, foot - 66, ex, ey), fill=LEAF + (A,), width=3); sphere(im, (ex - 13, ey - 13, ex + 13, ey + 13), rnd.choice([(230, 150, 160), (250, 236, 220), (200, 90, 110), (240, 200, 120)])); d = ImageDraw.Draw(im)
def towels(im, x0, x1, foot, cols):
    y = foot
    for c in cols: h = 22; shaded(im, [(x0, y - h), (x1, y - h), (x1, y), (x0, y)], c, vert=True, amb=.6); y -= h + 2
def botanical(im, box, plant, seed):
    """a hand-coloured botanical plate: foxglove or belladonna, with its Latin name"""
    inner = frame(im, box); x0, y0, x1, y1 = inner; d = ImageDraw.Draw(im); d.rectangle(inner, fill=(236, 226, 200, A)); cx = (x0 + x1) / 2
    d.line((cx, y1 - 30, cx, y0 + 20), fill=(80, 120, 70, A), width=3)
    for k in range(4): leaf_ = [(cx, y1 - 40 - k * 24), (cx + (1 if k % 2 else -1) * 46, y1 - 56 - k * 24), (cx, y1 - 66 - k * 24)]; d.polygon(leaf_, fill=(90, 140, 80, A))
    if plant == 'foxglove':
        for k in range(6): y = y0 + 30 + k * 16; d.ellipse((cx - 2, y, cx + 18 - k, y + 14), fill=(190, 90, 150, A)); d.ellipse((cx + 6, y + 6, cx + 10, y + 10), fill=(90, 30, 60, A))
        name = 'Digitalis purpurea'
    else:
        for k in range(3): y = y0 + 40 + k * 30; sphere(im, (cx + 10, y, cx + 30, y + 20), (30, 20, 30)); d = ImageDraw.Draw(im); d.polygon([(cx - 18, y + 4), (cx - 4, y), (cx - 8, y + 18)], fill=(120, 70, 110, A))
        name = 'Atropa belladonna'
    d.text((x0 + 8, y1 - 18), name, fill=(60, 30, 20, A))

def bath_front14():
    im, d = bathwall()
    botanical(im, (60, 80, 230, 320), 'foxglove', 1); botanical(im, (594, 80, 764, 320), 'belladonna', 2)
    d = ImageDraw.Draw(im)
    # a shelf over the tub: bath oils in coloured glass, a fern
    shadow(im, (260, 300, 560, 320), 5, 140); shaded(im, [(260, 290), (560, 290), (560, 304), (260, 304)], (240, 236, 226), vert=True, spec=.4)
    for k, (c, h) in enumerate([((120, 60, 140), 60), ((200, 120, 60), 48), ((60, 130, 110), 70), ((190, 60, 70), 52)]): bottle(im, 290 + k * 46, 290, h, c)
    d = ImageDraw.Draw(im); cylinder(im, (480, 250, 530, 290), (176, 92, 58)); d = ImageDraw.Draw(im)
    for k in range(9): a = math.radians(-170 + k * 20); d.line((505, 252, 505 + 60 * math.cos(a), 252 + 40 * math.sin(a)), fill=(80, 130, 70, A), width=5)
    # the tub: rolled rim, shaded body, brass lion's feet
    floorshadow(im, 415, 806, 640, 30, 160)
    shaded(im, [(130, 520), (700, 520), (690, 640), (640, 750), (190, 750), (140, 640)], (244, 242, 234), spec=.45, amb=.55)
    cylinder(im, (110, 498, 720, 532), (250, 248, 242), horizontal=True); d = ImageDraw.Draw(im)
    for x in (170, 640): shaded(im, [(x - 20, 740), (x + 34, 740), (x + 46, 800), (x - 32, 800)], BRASS, spec=.6); d = ImageDraw.Draw(im); d.ellipse((x - 36, 790, x + 50, 806), fill=BRASS_D + (A,))
    cylinder(im, (620, 380, 640, 500), BRASS); d = ImageDraw.Draw(im); d.line((610, 400, 690, 400), fill=BRASS + (A,), width=10)
    for x in (600, 680): sphere(im, (x - 14, 386, x + 14, 414), BRASS_L, spec=.8)
    d = ImageDraw.Draw(im)
    # a bath rack across the tub: a book, a glass of something, a sponge
    shaded(im, [(300, 490), (540, 490), (540, 504), (300, 504)], (150, 110, 70), vert=True, spec=.2); d = ImageDraw.Draw(im)
    shaded(im, [(316, 470), (380, 466), (382, 490), (318, 492)], (110, 40, 40), spec=.2); g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.polygon([(400, 440), (430, 440), (424, 488), (406, 488)], fill=(230, 240, 240, 110)); gd.rectangle((404, 468, 426, 488), fill=(160, 220, 120, 180)); im.alpha_composite(g)   # absinthe
    sphere(im, (460, 466, 510, 494), (210, 170, 100)); d = ImageDraw.Draw(im)
    # candles on the rim
    for (x, h) in ((150, 60), (190, 40), (690, 50)): candle(im, x, 500, h)
    # a bath mat on the floor
    d = ImageDraw.Draw(im); d.polygon([(250, 780), (580, 780), (600, 812), (230, 812)], fill=(170, 80, 70, A))
    return im
def bath_right14():
    im, d = bathwall(); shadow(im, (250, 120, 590, 810), 14, 150)
    inner = frame(im, (276, 116, 564, 384)); d = ImageDraw.Draw(im); d.rectangle((296, 136, 544, 364), fill=(150, 170, 170, A))
    d.line((320, 160, 380, 230), fill=(220, 230, 230, A), width=4); d.line((340, 160, 400, 230), fill=(220, 230, 230, A), width=2)
    shaded(im, [(250, 470), (590, 470), (590, 500), (250, 500)], (236, 232, 224), vert=True, spec=.5)
    shaded(im, [(270, 500), (570, 500), (570, 800), (270, 800)], OAK, spec=.15, amb=.6); d = ImageDraw.Draw(im)
    for x0 in (290, 430): d.rectangle((x0, 530, x0 + 120, 770), outline=OAK_D + (A,), width=3); sphere(im, (x0 + 104, 640, x0 + 114, 650), BRASS)
    d = ImageDraw.Draw(im); d.ellipse((300, 440, 450, 490), fill=(244, 244, 238, A), outline=(60, 90, 140, A), width=4)
    shaded(im, [(470, 380), (530, 380), (546, 470), (454, 470)], (244, 244, 238), spec=.4); d = ImageDraw.Draw(im); d.arc((520, 396, 560, 440), 270, 90, fill=(240, 240, 234, A), width=8)
    for k in range(3): d.line((470, 400 + k * 8, 530, 400 + k * 8), fill=(60, 90, 140, A), width=2) if k == 0 else None
    # towels on the brass rail, with folds
    cylinder(im, (636, 296, 804, 312), BRASS, horizontal=True)
    for k, c in enumerate([(240, 232, 214), (190, 70, 80)]): shaded(im, [(650 + k * 70, 312), (716 + k * 70, 312), (720 + k * 70, 520), (646 + k * 70, 520)], c, spec=.15); d = ImageDraw.Draw(im); d.line((683 + k * 70, 330, 684 + k * 70, 510), fill=dk(c, .8) + (A,), width=3)
    d = ImageDraw.Draw(im)
    for k in range(2): d.rectangle((650 + k * 70, 490, 716 + k * 70, 498), fill=(200, 160, 90, A))
    # the shelf: carbolic soap, a cutthroat razor, a shaving brush, tooth powder, a little brown bottle
    shaded(im, [(40, 440), (200, 440), (200, 456), (40, 456)], (240, 236, 226), vert=True, spec=.4); d = ImageDraw.Draw(im)
    shaded(im, [(52, 418), (92, 418), (92, 440), (52, 440)], (230, 190, 140), vert=True, spec=.3); cylinder(im, (104, 410, 122, 440), (230, 226, 214)); sphere(im, (100, 392, 126, 416), (150, 120, 90))
    bottle(im, 150, 440, 42, (110, 60, 20)); d = ImageDraw.Draw(im); d.line((170, 436, 196, 426), fill=(200, 204, 210, A), width=4)
    return im
def bath_back14():
    im, d = bathwall(); door(d, 300, 178, 524, 800, wood=WOOD, plate='THE LANDING')
    d.ellipse((610, 250, 630, 270), fill=BRASS + (A,)); coat(im, 560, 262, 690, 700, (120, 44, 66))
    # the console table: marble top, turned legs; toiletries, bath oils, flowers, a stack of towels on the shelf below
    floorshadow(im, 160, 800, 280, 20, 150)
    shaded(im, [(26, 560), (290, 560), (290, 582), (26, 582)], (240, 236, 228), vert=True, spec=.5)
    for x in (40, 262): cylinder(im, (x, 582, x + 14, 796), OAK)
    shaded(im, [(40, 700), (276, 700), (276, 712), (40, 712)], OAK_L, vert=True)
    towels(im, 60, 250, 700, [(240, 232, 214), (210, 190, 160), (240, 232, 214), (190, 70, 80)])
    flowers(im, 80, 560)
    for k, (c, h) in enumerate([((150, 90, 170), 56), ((230, 160, 80), 44), ((80, 150, 130), 64)]): bottle(im, 150 + k * 34, 560, h, c)
    d = ImageDraw.Draw(im); shaded(im, [(234, 540), (276, 540), (276, 560), (234, 560)], (230, 200, 160), vert=True); sphere(im, (240, 520, 270, 546), (250, 220, 220))   # a powder box
    candle(im, 270, 560, 40, 12)
    # a little painting over the console: a sea at dusk, her own
    inner = frame(im, (60, 330, 230, 470)); x0, y0, x1, y1 = inner; d = ImageDraw.Draw(im)
    for k in range(int(y1 - y0)):
        t = k / (y1 - y0); c = (int(200 - 140 * t), int(130 - 70 * t), int(120 - 30 * t)) if t < .55 else (int(40 + 20 * t), int(60 + 20 * t), int(90 + 10 * t))
        d.line((x0, y0 + k, x1, y0 + k), fill=c + (A,))
    d.text((x1 - 34, y1 - 16), 'P.P.', fill=(230, 220, 200, A))
    # the linen basket, moved right
    shaded(im, [(712, 640), (810, 640), (800, 800), (722, 800)], (170, 130, 80), spec=.1); d = ImageDraw.Draw(im)
    for y in range(650, 800, 10): d.line((716, y, 806, y), fill=(130, 96, 56, A), width=2)
    return im
def bath_left14():
    im, d = bathwall()
    shaded(im, [(90, 120), (290, 120), (290, 200), (90, 200)], IRON, vert=True, spec=.3); d = ImageDraw.Draw(im)
    d.line((260, 200, 260, 470), fill=BRASS_D + (A,), width=3); sphere(im, (248, 470, 272, 500), (240, 236, 226))
    cylinder(im, (180, 200, 196, 600), IRON); shaded(im, [(120, 600), (260, 600), (260, 640), (120, 640)], OAK, vert=True, spec=.3)
    shaded(im, [(130, 640), (250, 640), (230, 790), (150, 790)], (244, 242, 236), spec=.4); d = ImageDraw.Draw(im)
    d.rectangle((380, 130, 520, 330), fill=(0, 0, 0, 0)); d.rectangle((380, 130, 520, 330), outline=(230, 226, 214, A), width=10); d.line((450, 130, 450, 330), fill=(230, 226, 214, A), width=6)
    d.rectangle((370, 330, 530, 346), fill=(236, 232, 222, A)); cylinder(im, (430, 296, 470, 330), (176, 92, 58)); d = ImageDraw.Draw(im)   # a pot of ivy on the sill
    for k in range(7): d.line((450, 300, 400 + k * 15, 360 + (k % 3) * 30), fill=(70, 120, 70, A), width=3)
    shadow(im, (600, 160, 780, 640), 12, 140)
    shaded(im, [(610, 170), (770, 170), (770, 520), (610, 520)], (184, 100, 56), spec=.6); d = ImageDraw.Draw(im)
    d.ellipse((650, 300, 730, 380), fill=(30, 20, 14, A), outline=BRASS + (A,), width=5)
    d.line((690, 170, 690, 40), fill=(120, 60, 30, A), width=14); d.line((690, 520, 690, 600), fill=(120, 60, 30, A), width=10)
    d.rectangle((640, 560, 740, 580), fill=BRASS + (A,)); d.rectangle((640, 420, 740, 470), fill=(236, 228, 206, A)); d.text((650, 430), 'LIGHT WITH', fill=(80, 30, 20, A)); d.text((650, 448), 'CAUTION', fill=(80, 30, 20, A))
    return im
def bath_jar():
    """the specimen jar, as its own piece, so it can come out of the tub"""
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.rounded_rectangle((10, 16, 150, 158), 14, fill=(150, 176, 120, 190)); im.alpha_composite(g)
    cylinder(im, (4, 0, 156, 20), IRON); d = ImageDraw.Draw(im)
    sphere(im, (50, 44, 110, 114), (200, 170, 150), spec=.2); d = ImageDraw.Draw(im); d.line((80, 114, 80, 146), fill=(200, 170, 150, A), width=6)
    d.rectangle((30, 74, 130, 104), fill=(236, 228, 206, A)); d.text((42, 82), '???', fill=(60, 30, 20, A)); d.line((18, 24, 18, 150), fill=(255, 255, 255, 120), width=3)
    return im

if __name__ == '__main__':
    save(bath_front14(), 'bath-front'); save(bath_right14(), 'bath-right'); save(bath_back14(), 'bath-back'); save(bath_left14(), 'bath-left')
    bath_jar().save(os.path.join(OUT, 'bath-jar.png'))
