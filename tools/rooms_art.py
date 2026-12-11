# Draws the art for the rooms below the study (assets/rooms/*.png): the hall, the séance parlor and the laboratory
# in the basement (11 Dec 2026). Each room is the walk-in's box with new walls: front, right, back, left (824 x 820),
# floor and ceiling (824 x 824). Things you can tap are separate pieces so assets/rooms.js can place them.
# Same flat, chunky style and palette as tools/house_art.py and tools/society_art.py.
# Run: python3 tools/rooms_art.py   (needs Pillow)
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'rooms'); os.makedirs(OUT, exist_ok=True)
W, H = 824, 820
A = 255
WOOD, WOOD_D, WOOD_L = (66, 40, 24), (40, 24, 14), (98, 64, 38)
OAK, OAK_D, OAK_L = (84, 56, 32), (52, 32, 18), (122, 86, 52)
BRASS, BRASS_D, BRASS_L = (176, 136, 64), (120, 88, 36), (226, 190, 110)
IRON, IRON_D, IRON_L = (44, 42, 46), (22, 21, 24), (88, 84, 90)
def save(im, name): im.save(os.path.join(OUT, name + '.png'))
def shadow(im, box, blur=12, alpha=120, ellipse=False):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    (d.ellipse if ellipse else d.rectangle)(box, fill=(0, 0, 0, alpha))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
def glow(im, box, colour, alpha=90, blur=30):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(box, fill=colour + (alpha,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))
def new(w=W, h=H, bg=(0, 0, 0, 0)):
    im = Image.new('RGBA', (w, h), bg); return im, ImageDraw.Draw(im)

# =====================================================================================================
# THE LABORATORY (basement): limewashed brick, flagstones, low beams
# =====================================================================================================
def brick(im, d, seed=1, y0=0, y1=H):
    rnd = random.Random(seed)
    d.rectangle((0, y0, W, y1), fill=(40, 38, 34, A))
    row = 0
    for y in range(y0, y1, 30):
        off = 0 if row % 2 == 0 else -34
        for x in range(off, W, 68):
            c = rnd.choice([(86, 70, 58), (78, 64, 54), (92, 76, 60), (70, 60, 52), (96, 84, 70)])
            d.rectangle((x + 2, y + 2, x + 66, y + 28), fill=c + (A,))
            if rnd.random() < .25: d.line((x + 8, y + 8, x + 30, y + 10), fill=tuple(v + 12 for v in c) + (A,), width=2)
        row += 1
    wash = Image.new('RGBA', im.size, (0, 0, 0, 0)); wd = ImageDraw.Draw(wash)
    for _ in range(26):                                                   # limewash, flaking
        x, y = rnd.randrange(-60, W), rnd.randrange(y0, int(y0 + (y1 - y0) * .7))
        wd.ellipse((x, y, x + rnd.randint(90, 260), y + rnd.randint(60, 180)), fill=(196, 194, 178, rnd.randint(40, 90)))
    im.alpha_composite(wash.filter(ImageFilter.GaussianBlur(14)))
    damp = Image.new('RGBA', im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(damp)
    dd.rectangle((0, y1 - 150, W, y1), fill=(20, 26, 18, 110))            # rising damp
    im.alpha_composite(damp.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(im)
    d.rectangle((0, y1 - 22, W, y1), fill=(30, 28, 26, A))
    return d
def labwall():
    im, d = new(); d = brick(im, d, 3)
    d.rectangle((0, 0, W, 30), fill=(30, 22, 16, A))                         # the joists above
    for x in range(30, W, 140): d.rectangle((x, 0, x + 36, 44), fill=(48, 32, 20, A), outline=(26, 16, 10, A), width=2)
    return im, d
def lab_front():
    im, d = labwall()
    # the hanging operating lamp over the slab
    d.line((412, 30, 412, 92), fill=IRON_D + (A,), width=4)
    d.polygon([(372, 92), (452, 92), (476, 126), (348, 126)], fill=(46, 80, 60, A), outline=(20, 36, 28, A))
    glow(im, (300, 100, 524, 300), (240, 230, 170), 70, 36); d = ImageDraw.Draw(im)
    d.ellipse((396, 118, 428, 132), fill=(255, 246, 200, A))
    # the slab: an upright dissecting table on a crank stand
    shadow(im, (250, 130, 586, 800), 16, 150); d = ImageDraw.Draw(im)
    d.rectangle((262, 140, 562, 770), fill=(70, 72, 74, A), outline=IRON_D + (A,), width=6)          # zinc top
    d.rectangle((276, 154, 548, 756), fill=(96, 100, 102, A))
    rnd = random.Random(8)
    for _ in range(60):                                                                                # stains and scratches
        x, y = rnd.randrange(280, 540), rnd.randrange(160, 750)
        d.line((x, y, x + rnd.randint(-20, 20), y + rnd.randint(4, 30)), fill=(80, 84, 86, A), width=1)
    for (x, y, r) in [(350, 420, 26), (470, 610, 18), (420, 300, 14)]:
        d.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=(84, 60, 56, 160))
    d.rectangle((246, 140, 262, 770), fill=OAK + (A,)); d.rectangle((562, 140, 578, 770), fill=OAK + (A,))
    d.rectangle((300, 770, 524, 790), fill=IRON + (A,)); d.rectangle((396, 770, 428, 812), fill=IRON_D + (A,))
    d.ellipse((560, 430, 600, 470), outline=IRON_L + (A,), width=5); d.line((580, 450, 604, 480), fill=IRON_L + (A,), width=5)   # crank
    # chalkboard on the left (text is put on it by rooms.js)
    shadow(im, (36, 140, 228, 440), 10, 130); d = ImageDraw.Draw(im)
    d.rectangle((36, 140, 222, 432), fill=OAK + (A,)); d.rectangle((48, 152, 210, 420), fill=(32, 40, 36, A))
    for _ in range(40):
        x, y = rnd.randrange(52, 206), rnd.randrange(156, 416); d.point((x, y), fill=(70, 80, 74, A))
    d.rectangle((40, 432, 218, 442), fill=OAK_L + (A,)); d.rectangle((80, 428, 96, 436), fill=(230, 226, 214, A))
    # the electrical panel on the right, cables to the slab (the lever is a separate piece)
    shadow(im, (612, 210, 800, 610), 10, 130); d = ImageDraw.Draw(im)
    d.rectangle((616, 214, 794, 600), fill=OAK_D + (A,), outline=(20, 12, 6, A), width=4)
    for i, (gx, gy) in enumerate([(650, 250), (730, 250)]):
        d.ellipse((gx, gy, gx + 50, gy + 50), fill=(230, 222, 196, A), outline=BRASS_D + (A,), width=5)
        d.line((gx + 25, gy + 25, gx + 25 + (14 if i else -10), gy + 10), fill=(20, 20, 20, A), width=2)
    for y in (340, 380): d.ellipse((640, y, 656, y + 16), fill=BRASS + (A,)); d.ellipse((760, y, 776, y + 16), fill=BRASS + (A,))
    d.rectangle((676, 420, 734, 440), fill=IRON_D + (A,))                                               # switch base
    d.rectangle((650, 560, 760, 584), fill=BRASS_D + (A,)); d.text((662, 566), 'DANGER  ·  VOLTS', fill=(30, 20, 10, A))
    d.line((620, 300, 600, 300, 578, 200), fill=(20, 20, 20, A), width=5, joint='curve')
    d.line((620, 520, 590, 560, 578, 640), fill=(60, 20, 20, A), width=5, joint='curve')
    return im
def lab_right():
    im, d = labwall()
    # the induction coil on the left
    shadow(im, (54, 560, 320, 812), 14, 160); d = ImageDraw.Draw(im)
    d.rectangle((70, 600, 300, 800), fill=OAK + (A,), outline=OAK_D + (A,), width=4)
    d.rectangle((84, 616, 286, 690), outline=OAK_D + (A,), width=3)
    d.rectangle((150, 270, 220, 600), fill=(70, 50, 30, A))                                             # the coil former
    for y in range(276, 596, 7): d.line((150, y, 220, y + 3), fill=(196, 116, 56, A), width=4)            # copper winding
    d.ellipse((104, 196, 266, 262), fill=IRON_L + (A,), outline=IRON_D + (A,), width=4)                   # the toroid
    d.ellipse((124, 206, 246, 246), fill=IRON + (A,))
    d.line((185, 262, 185, 272), fill=IRON_D + (A,), width=8)
    # three shelves for the jars (rooms.js puts the jars on them)
    for y in (260, 430, 600):
        shadow(im, (372, y, 808, y + 26), 6, 140); d = ImageDraw.Draw(im)
        d.rectangle((376, y, 804, y + 14), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
        for bx in (400, 780): d.polygon([(bx - 6, y + 14), (bx + 6, y + 14), (bx, y + 40)], fill=IRON_D + (A,))
    d.rectangle((470, 110, 710, 148), fill=(222, 210, 180, A), outline=OAK_D + (A,), width=3)
    d.text((498, 122), 'THE WORKS  -  KEEP COOL', fill=(60, 40, 20, A))
    return im
def lab_back():
    im, d = labwall()
    # the stairs up to the hall (redrawn 11 Dec): seen from the bottom, each step a tall riser and a thin worn tread,
    # nearer steps larger, heavy side boards, a handrail on posts, light from under the door on the top steps
    d.rectangle((316, 40, 508, 244), fill=(18, 12, 8, A))
    d.rectangle((338, 56, 486, 240), fill=OAK + (A,), outline=OAK_D + (A,), width=4)                    # the door at the top
    for (y0, y1) in [(72, 140), (156, 228)]: d.rectangle((352, y0, 472, y1), outline=OAK_D + (A,), width=3)
    d.ellipse((462, 140, 474, 152), fill=BRASS + (A,))
    n, top, bot = 12, 244, 806
    ws = [1.16 ** i for i in range(n)]; tot = sum(ws); ys = [top]
    for w_ in ws: ys.append(ys[-1] + (bot - top) * w_ / tot)
    hw = lambda y: 78 + (y - top) / (bot - top) * 196                                                   # half-width at height y
    rnd = random.Random(14)
    for i in range(n):
        y0, y1 = ys[i], ys[i + 1]; ty = y0 + (y1 - y0) * .26                                              # tread above, riser below
        a0, a1, a2 = hw(y0), hw(ty), hw(y1)
        d.polygon([(412 - a0, y0), (412 + a0, y0), (412 + a1, ty), (412 - a1, ty)], fill=(150, 108, 66, A))              # tread
        d.polygon([(412 - a0 * .35, y0), (412 + a0 * .35, y0), (412 + a1 * .35, ty), (412 - a1 * .35, ty)], fill=(170, 126, 80, A))   # worn middle
        d.line((412 - a1, ty, 412 + a1, ty), fill=(186, 140, 90, A), width=3)                           # nosing
        d.polygon([(412 - a1, ty + 2), (412 + a1, ty + 2), (412 + a2, y1), (412 - a2, y1)], fill=(72, 46, 26, A))       # riser
        d.polygon([(412 - a1, ty + 2), (412 + a1, ty + 2), (412 + a1, ty + 2 + (y1 - ty) * .22), (412 - a1, ty + 2 + (y1 - ty) * .22)], fill=(52, 32, 18, A))   # shadow under the nose
        for _ in range(3):                                                                               # grain on the riser
            gy = rnd.uniform(ty + 6, y1 - 3); d.line((412 - a2 * .9, gy, 412 + a2 * rnd.uniform(.2, .9), gy + rnd.uniform(-1, 1)), fill=(84, 54, 30, A), width=1)
    # light from under the door, falling down the top steps
    lt = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lt)
    ld.polygon([(340, 240), (484, 240), (412 + hw(ys[4]) * .8, ys[4]), (412 - hw(ys[4]) * .8, ys[4])], fill=(255, 200, 120, 70))
    im.alpha_composite(lt.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.rectangle((340, 236, 484, 242), fill=(255, 214, 140, A))
    # the side boards (stringers), with a lit top edge
    for side in (-1, 1):
        pts = [(412 + side * hw(top), top), (412 + side * (hw(top) + 16), top), (412 + side * (hw(bot) + 40), bot), (412 + side * hw(bot), bot)]
        d.polygon(pts, fill=(46, 28, 16, A), outline=(24, 14, 8, A))
        d.line((412 + side * (hw(top) + 16), top, 412 + side * (hw(bot) + 40), bot), fill=(110, 76, 44, A), width=3)
    # the handrail on the right, on square posts
    rx0, ry0, rx1, ry1 = 412 + hw(top) + 30, 150, 412 + hw(bot) + 80, 560
    for k in range(7):
        t = k / 6; py = top + t * (bot - top) * .92; px = 412 + hw(py) + 24 + t * 14
        ry = ry0 + (px - rx0) / (rx1 - rx0) * (ry1 - ry0)
        d.rectangle((px - 3 - t * 3, ry, px + 3 + t * 3, py), fill=(60, 38, 22, A))
    d.line((rx0, ry0, rx1, ry1), fill=(40, 24, 12, A), width=14); d.line((rx0, ry0 - 4, rx1, ry1 - 4), fill=(140, 98, 60, A), width=5)
    d.ellipse((rx1 - 12, ry1 - 12, rx1 + 12, ry1 + 12), fill=(90, 60, 34, A))
    shadow(im, (412 - hw(bot) - 40, bot - 6, 412 + hw(bot) + 40, bot + 20), 8, 120); d = ImageDraw.Draw(im)
    # barrels and a coal heap on the left, a leather apron on a hook on the right
    for (bx, by) in [(40, 600), (140, 630)]:
        shadow(im, (bx - 6, by + 150, bx + 106, by + 186), 8, 150, True); d = ImageDraw.Draw(im)
        d.rounded_rectangle((bx, by, bx + 100, by + 176), 24, fill=OAK + (A,), outline=OAK_D + (A,), width=3)
        for yy in (by + 26, by + 150): d.line((bx + 2, yy, bx + 98, yy), fill=IRON_D + (A,), width=6)
    d.polygon([(0, 820), (40, 740), (110, 760), (150, 820)], fill=(18, 18, 20, A))
    d.ellipse((776, 250, 790, 264), fill=IRON_D + (A,))
    d.polygon([(758, 262), (808, 262), (820, 560), (748, 560)], fill=(84, 52, 30, A), outline=(50, 30, 16, A))
    d.line((764, 262, 783, 252, 802, 262), fill=(50, 30, 16, A), width=3)
    d.polygon([(764, 470), (806, 470), (800, 520), (770, 520)], fill=(110, 40, 36, 180))                # an old stain
    return im
def lab_left():
    im, d = labwall()
    # a shelf of books over the bench
    d.rectangle((90, 220, 734, 236), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    rnd = random.Random(12); x = 104
    while x < 700:
        w = rnd.randint(18, 30); hgt = rnd.randint(70, 110)
        d.rectangle((x, 220 - hgt, x + w, 220), fill=rnd.choice([(92, 30, 30), (40, 56, 70), (70, 56, 30), (40, 60, 40), (60, 40, 60)]) + (A,), outline=(20, 14, 10, A))
        d.line((x + 3, 220 - hgt + 12, x + w - 3, 220 - hgt + 12), fill=BRASS + (A,), width=2)
        x += w + rnd.randint(0, 6)
    # the workbench
    shadow(im, (50, 500, 780, 812), 14, 160); d = ImageDraw.Draw(im)
    d.rectangle((60, 500, 766, 528), fill=OAK_L + (A,), outline=OAK_D + (A,), width=3)
    for lx in (80, 380, 726): d.rectangle((lx, 528, lx + 26, 800), fill=OAK + (A,), outline=OAK_D + (A,), width=2)
    d.rectangle((80, 720, 752, 734), fill=OAK + (A,))
    # instrument roll, bone saw, ether bottle, mortar (drawn; rooms.js puts tap targets over them)
    d.rectangle((110, 470, 330, 500), fill=(120, 84, 50, A), outline=(70, 46, 24, A), width=2)
    for i, x in enumerate(range(124, 320, 22)):
        d.line((x, 452 + (i % 3) * 6, x, 492), fill=(200, 202, 204, A), width=3); d.rectangle((x - 3, 476, x + 3, 494), fill=(40, 30, 24, A))
    d.polygon([(360, 486), (500, 486), (500, 498), (360, 500)], fill=(190, 192, 194, A))
    for x in range(362, 498, 6): d.polygon([(x, 500), (x + 3, 506), (x + 6, 500)], fill=(190, 192, 194, A))
    d.rectangle((500, 478, 540, 500), fill=OAK_D + (A,))
    d.rounded_rectangle((580, 400, 632, 500), 10, fill=(150, 96, 30, 220), outline=(90, 54, 14, A), width=3)   # ether
    d.rectangle((594, 380, 618, 402), fill=(40, 30, 20, A)); d.rectangle((586, 440, 626, 470), fill=(230, 220, 190, A))
    d.text((592, 448), 'ETHER', fill=(60, 40, 20, A))
    d.ellipse((660, 456, 730, 500), fill=(170, 168, 160, A), outline=(110, 108, 100, A), width=3)
    d.line((690, 470, 730, 420), fill=(150, 148, 140, A), width=8)
    # the crate under the bench
    d.rectangle((470, 610, 720, 800), fill=(150, 112, 66, A), outline=(90, 62, 30, A), width=4)
    for y in (650, 700, 750): d.line((474, y, 716, y), fill=(110, 80, 44, A), width=3)
    d.line((474, 614, 716, 796), fill=(110, 80, 44, A), width=6)
    d.rectangle((492, 660, 700, 690), fill=(170, 130, 80, A)); d.text((506, 668), 'THE SUBJECT  -  PARTS TO FOLLOW', fill=(40, 24, 10, A))
    return im
def lab_floor():
    im, d = new(824, 824, (34, 34, 32, A))
    rnd = random.Random(21)
    for gy in range(0, 824, 103):
        for gx in range(0, 824, 103):
            j = lambda: rnd.randint(-8, 8)
            c = rnd.choice([(74, 72, 66), (66, 64, 60), (82, 78, 70), (60, 60, 58)])
            d.polygon([(gx + 4 + j(), gy + 4 + j()), (gx + 99 + j(), gy + 4 + j()), (gx + 99 + j(), gy + 99 + j()), (gx + 4 + j(), gy + 99 + j())], fill=c + (A,))
    d.ellipse((372, 372, 452, 452), fill=(24, 24, 24, A)); d.ellipse((380, 380, 444, 444), fill=IRON + (A,))
    for k in range(-24, 32, 10): d.line((388, 412 + k, 436, 412 + k), fill=IRON_D + (A,), width=3)
    d.ellipse((470, 470, 620, 560), fill=(70, 30, 28, 110))
    return im
def lab_ceiling():
    im, d = new(824, 824, (28, 20, 14, A))
    for y in range(0, 824, 140): d.rectangle((0, y, 824, y + 40), fill=(48, 32, 20, A), outline=(20, 12, 6, A), width=2)
    d.line((120, 0, 120, 824), fill=IRON + (A,), width=12); d.line((700, 0, 700, 824), fill=(110, 70, 40, A), width=8)
    return im
def lab_lever(up):
    im, d = new(120, 200)
    d.rectangle((40, 150, 80, 190), fill=IRON_D + (A,))
    if up:
        d.line((60, 170, 60, 30), fill=(200, 200, 204, A), width=10); d.rounded_rectangle((36, 10, 84, 40), 8, fill=(30, 20, 14, A))
    else:
        d.line((60, 170, 60, 30), fill=(200, 200, 204, A), width=10); d.rounded_rectangle((36, 10, 84, 40), 8, fill=(30, 20, 14, A))
    save(im, 'lab-lever')
def lab_jar():
    k = 2; im, d = new(80 * k, 120 * k)
    S = lambda *v: tuple(int(round(x * k)) for x in v)
    d.rounded_rectangle(S(6, 18, 74, 118), 12 * k, fill=(170, 200, 190, 70), outline=(200, 220, 214, 200), width=2 * k)
    d.rectangle(S(14, 6, 66, 20), fill=(150, 110, 66, A), outline=(90, 60, 30, A), width=k)
    d.line(S(16, 30, 16, 100), fill=(240, 250, 246, 150), width=3 * k)
    save(im, 'lab-jar')
def lab_straps():
    im, d = new(300, 630)                                                    # leather straps over the slab (over the bones)
    for y in (90, 250, 380, 520):
        d.rectangle((0, y, 300, y + 22), fill=(92, 58, 34, 235)); d.line((0, y + 3, 300, y + 3), fill=(120, 80, 50, 235), width=2)
        d.rectangle((20, y - 4, 46, y + 26), outline=BRASS + (A,), width=4)
    save(im, 'lab-straps')

# =====================================================================================================
# THE HALL (ground floor): oxblood paper with gold, oak wainscot, black-and-white marble
# =====================================================================================================
RAIL = 520
def hallwall():
    im, d = new(bg=(84, 22, 26, A))
    rnd = random.Random(31)
    for y in range(0, RAIL, 60):
        for x in range(0 if (y // 60) % 2 == 0 else 34, W, 68):
            d.polygon([(x, y + 14), (x + 8, y + 28), (x, y + 42), (x - 8, y + 28)], fill=(150, 104, 50, A))
            d.ellipse((x - 3, y + 6, x + 3, y + 12), fill=(150, 104, 50, A))
    d.rectangle((0, 0, W, 22), fill=(230, 220, 196, A)); d.rectangle((0, 22, W, 30), fill=(150, 104, 50, A))   # cornice
    d.rectangle((0, RAIL, W, H), fill=OAK + (A,)); d.rectangle((0, RAIL - 8, W, RAIL + 8), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    for x in range(16, W, 132): d.rectangle((x, RAIL + 34, x + 112, 778), outline=OAK_D + (A,), width=3)
    d.rectangle((0, 790, W, H), fill=OAK_D + (A,))
    return im, d
def hall_front():
    im, d = hallwall()
    # the front door with its fanlight and sidelights
    d.rectangle((246, 64, 578, 800), fill=OAK_D + (A,))
    d.pieslice((300, 70, 524, 250), 180, 360, fill=(40, 60, 90, A), outline=OAK_D + (A,), width=6)
    for a in range(200, 360, 32):
        d.line((412, 160, 412 + 112 * math.cos(math.radians(a)), 160 + 90 * math.sin(math.radians(a))), fill=OAK_D + (A,), width=4)
    d.ellipse((380, 128, 444, 192), fill=(160, 40, 40, A), outline=OAK_D + (A,), width=4)
    for x0 in (258, 532): d.rectangle((x0, 170, x0 + 34, 780), fill=(40, 60, 90, A), outline=OAK_D + (A,), width=4)
    d.rectangle((300, 160, 524, 800), fill=OAK + (A,), outline=OAK_D + (A,), width=6)
    for (y0, y1) in [(184, 440), (470, 776)]:
        d.rectangle((322, y0, 402, y1), outline=OAK_D + (A,), width=4); d.rectangle((422, y0, 502, y1), outline=OAK_D + (A,), width=4)
    d.ellipse((480, 466, 500, 486), fill=BRASS + (A,)); d.rectangle((388, 330, 436, 342), fill=BRASS + (A,))   # knob and letter plate
    d.rectangle((380, 60, 444, 70), fill=BRASS + (A,)); d.text((392, 60), 'No. 13', fill=(40, 24, 10, A))
    # the hall tree with Petunia's coat and hat
    d.rectangle((120, 200, 136, 800), fill=OAK_D + (A,)); d.rectangle((70, 780, 186, 800), fill=OAK_D + (A,))
    for (hx, hy) in [(96, 220), (162, 230)]: d.line((128, hy - 10, hx, hy), fill=OAK_D + (A,), width=6)
    d.polygon([(92, 250), (166, 250), (184, 620), (76, 620)], fill=(26, 22, 30, A), outline=(10, 8, 12, A))
    d.polygon([(110, 250), (148, 250), (130, 330)], fill=(60, 20, 30, A))
    d.ellipse((60, 196, 196, 226), fill=(20, 18, 22, A)); d.rounded_rectangle((90, 150, 168, 214), 14, fill=(24, 20, 26, A))
    d.rectangle((90, 196, 168, 208), fill=(90, 24, 36, A))
    d.line((166, 170, 200, 120, 214, 104), fill=(40, 80, 70, A), width=5, joint='curve')                # a feather
    # umbrella stand
    d.rounded_rectangle((626, 650, 690, 796), 10, fill=(40, 60, 70, A), outline=(20, 30, 36, A), width=3)
    d.line((640, 650, 630, 520), fill=(20, 20, 20, A), width=5); d.arc((610, 500, 650, 540), 180, 360, fill=(20, 20, 20, A), width=5)
    d.line((672, 650, 690, 540), fill=(60, 40, 30, A), width=6)
    return im
def hall_rules():
    im, d = new(170, 220)
    shadow(im, (6, 8, 166, 216), 6, 140); d = ImageDraw.Draw(im)
    d.rectangle((4, 4, 164, 212), fill=BRASS_D + (A,)); d.rectangle((14, 14, 154, 202), fill=(232, 222, 196, A))
    d.text((40, 24), 'HOUSE RULES', fill=(60, 30, 20, A))
    for i, y in enumerate(range(50, 190, 18)): d.line((26, y, 140 - (i % 3) * 14, y), fill=(120, 100, 80, A), width=2)
    save(im, 'hall-rules')
def hall_right():
    im, d = hallwall()
    # the china cupboard (rooms.js puts the members' cups on its shelves)
    shadow(im, (290, 130, 640, 806), 14, 160); d = ImageDraw.Draw(im)
    d.rectangle((300, 120, 630, 150), fill=OAK_L + (A,), outline=OAK_D + (A,), width=3)
    d.rectangle((306, 150, 624, 796), fill=OAK + (A,), outline=OAK_D + (A,), width=4)
    d.rectangle((322, 166, 608, 560), fill=(50, 30, 30, A))
    for y in (290, 420): d.rectangle((322, y, 608, y + 8), fill=OAK_L + (A,))
    d.rectangle((322, 166, 608, 560), outline=OAK_D + (A,), width=6); d.line((465, 166, 465, 560), fill=OAK_D + (A,), width=6)
    d.line((340, 190, 380, 250), fill=(200, 190, 180, 90), width=3); d.line((486, 190, 526, 250), fill=(200, 190, 180, 90), width=3)
    for x0 in (322, 468): d.rectangle((x0, 580, x0 + 140, 780), outline=OAK_D + (A,), width=4)
    d.ellipse((454, 360, 464, 370), fill=BRASS + (A,)); d.ellipse((466, 360, 476, 370), fill=BRASS + (A,))
    d.rectangle((380, 126, 550, 144), fill=BRASS + (A,)); d.text((394, 128), 'LANTERN & LANCET', fill=(50, 30, 10, A))
    # a barometer, left
    d.rounded_rectangle((120, 200, 196, 500), 38, fill=OAK + (A,), outline=OAK_D + (A,), width=4)
    d.ellipse((124, 300, 192, 368), fill=(232, 222, 196, A), outline=BRASS + (A,), width=4); d.line((158, 334, 176, 316), fill=(20, 20, 20, A), width=2)
    d.text((140, 378), 'CHANGE', fill=(230, 220, 196, A))
    # the visitors' book on its stand, right
    d.rectangle((724, 600, 740, 796), fill=OAK_D + (A,)); d.rectangle((690, 780, 774, 796), fill=OAK_D + (A,))
    d.polygon([(668, 560), (796, 560), (782, 604), (682, 604)], fill=OAK + (A,), outline=OAK_D + (A,))
    d.polygon([(676, 540), (732, 548), (732, 590), (684, 584)], fill=(236, 228, 206, A)); d.polygon([(732, 548), (788, 540), (780, 584), (732, 590)], fill=(226, 218, 196, A))
    for y in range(556, 584, 7): d.line((690, y, 726, y + 1), fill=(130, 110, 90, A)); d.line((738, y + 1, 776, y), fill=(130, 110, 90, A))
    return im
def hall_back():
    im, d = hallwall()
    # the stairs up: a side-on flight rising left to right, banister and balusters, under-stairs door
    d.polygon([(40, 800), (620, 120), (824, 120), (824, 160), (90, 800)], fill=OAK_D + (A,))
    n = 14
    for i in range(n):
        x0 = 60 + i * 42; y0 = 800 - i * 48
        d.rectangle((x0, y0 - 48, x0 + 46, y0), fill=(OAK_L if i % 2 else OAK) + (A,), outline=OAK_D + (A,), width=2)
        d.rectangle((x0 - 2, y0 - 50, x0 + 48, y0 - 44), fill=(140, 40, 44, A))                          # the runner
    d.polygon([(40, 800), (60 + n * 42, 800 - n * 48), (60 + n * 42, 820), (40, 820)], fill=OAK_D + (A,))
    d.line((80, 640, 690, -60), fill=OAK_D + (A,), width=14); d.line((80, 636, 690, -64), fill=OAK_L + (A,), width=4)   # banister
    for i in range(1, n):
        x = 66 + i * 42; y = 800 - i * 48 - 48
        d.line((x + 20, y, x + 20, y - 150), fill=OAK_D + (A,), width=5)
    d.rectangle((62, 560, 96, 800), fill=OAK_D + (A,)); d.ellipse((54, 540, 104, 580), fill=OAK_L + (A,), outline=OAK_D + (A,), width=3)   # newel post
    # the cellar door under the stairs, full height where the stairs are highest (rooms.js puts its tap target here)
    d.rectangle((560, 404, 750, 800), fill=(24, 16, 10, A))
    d.rectangle((574, 418, 736, 800), fill=OAK + (A,), outline=OAK_D + (A,), width=5)
    for (y0, y1) in [(440, 600), (624, 780)]: d.rectangle((594, y0, 716, y1), outline=OAK_D + (A,), width=4)
    d.line((574, 470, 736, 462), fill=IRON_D + (A,), width=8); d.line((574, 750, 736, 742), fill=IRON_D + (A,), width=8)
    for x in (586, 724): d.ellipse((x - 5, 461, x + 5, 471), fill=IRON + (A,))
    d.ellipse((706, 600, 724, 618), fill=IRON + (A,)); d.rectangle((712, 624, 720, 644), fill=(10, 10, 10, A))
    d.rectangle((604, 494, 706, 522), fill=(226, 214, 186, A)); d.text((628, 502), 'CELLAR', fill=(60, 30, 20, A))
    d.rectangle((560, 798, 750, 806), fill=(255, 190, 110, 60))
    # a gas wall lamp above the foot of the stairs
    d.line((300, 230, 300, 270), fill=BRASS_D + (A,), width=6); d.ellipse((280, 190, 320, 234), fill=(236, 226, 200, 220))
    glow(im, (220, 130, 380, 290), (255, 214, 140), 70, 26)
    return im
def hall_left():
    im, d = hallwall()
    # the parlor doors: pocket doors with etched glass
    shadow(im, (250, 150, 580, 806), 12, 150); d = ImageDraw.Draw(im)
    d.rectangle((250, 140, 574, 800), fill=OAK_D + (A,))
    for x0 in (266, 416):
        d.rectangle((x0, 160, x0 + 142, 800), fill=OAK + (A,), outline=OAK_D + (A,), width=4)
        d.rectangle((x0 + 18, 184, x0 + 124, 440), fill=(150, 160, 160, A), outline=OAK_D + (A,), width=4)
        for k in range(5): d.arc((x0 + 34, 210 + k * 44, x0 + 108, 254 + k * 44), 0, 180, fill=(200, 206, 204, A), width=2)
        d.rectangle((x0 + 18, 480, x0 + 124, 770), outline=OAK_D + (A,), width=4)
    d.ellipse((396, 500, 408, 512), fill=BRASS + (A,)); d.ellipse((418, 500, 430, 512), fill=BRASS + (A,))
    d.rectangle((326, 120, 498, 140), fill=BRASS + (A,)); d.text((372, 124), 'THE PARLOR', fill=(50, 30, 10, A))
    glow(im, (300, 760, 530, 840), (255, 200, 120), 80, 14)                                              # candlelight under the doors
    # the longcase clock
    shadow(im, (630, 110, 730, 806), 10, 150); d = ImageDraw.Draw(im)
    d.rectangle((640, 180, 720, 800), fill=OAK_D + (A,), outline=(20, 12, 6, A), width=3)
    d.rectangle((630, 100, 730, 200), fill=OAK + (A,), outline=OAK_D + (A,), width=3)
    d.ellipse((644, 112, 716, 184), fill=(232, 222, 196, A), outline=BRASS + (A,), width=4)
    d.line((680, 148, 680, 124), fill=(20, 20, 20, A), width=3); d.line((680, 148, 700, 160), fill=(20, 20, 20, A), width=3)
    d.rectangle((656, 260, 704, 600), fill=(30, 20, 14, A)); d.line((680, 260, 680, 520), fill=BRASS_D + (A,), width=3)
    d.ellipse((664, 510, 696, 542), fill=BRASS + (A,))
    # the side table for the telephone (the telephone is a separate piece)
    d.rectangle((60, 560, 220, 576), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    for lx in (72, 196): d.rectangle((lx, 576, lx + 12, 796), fill=OAK_D + (A,))
    return im
def hall_phone():
    k = 2; im, d = new(70 * k, 150 * k)
    S = lambda *v: tuple(int(round(x * k)) for x in v)
    d.ellipse(S(10, 130, 60, 148), fill=(18, 18, 18, A))
    d.rectangle(S(30, 50, 40, 134), fill=(24, 24, 24, A))
    d.ellipse(S(22, 34, 48, 58), fill=(30, 30, 30, A)); d.ellipse(S(28, 38, 42, 52), fill=(60, 60, 60, A))   # mouthpiece
    d.line(S(40, 70, 58, 60), fill=(24, 24, 24, A), width=3 * k)
    d.rounded_rectangle(S(52, 40, 64, 96), 4 * k, fill=(24, 24, 24, A)); d.ellipse(S(48, 30, 68, 46), fill=(30, 30, 30, A))   # receiver on its hook
    d.arc(S(0, 100, 50, 150), 90, 200, fill=(40, 30, 24, A), width=2 * k)
    save(im, 'hall-phone')
def hall_floor():
    # small black-and-white marble set on the diagonal, so the angle reads as a floor, not a warped chessboard (11 Dec)
    import numpy as np
    n = 824; s = n / 10.0
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    par = (np.floor((x + y) / s) + np.floor((x - y + n) / s)) % 2
    arr = np.where(par[..., None] > 0, np.array([28, 28, 30], np.uint8), np.array([226, 224, 216], np.uint8)).astype(np.uint8)
    im = Image.fromarray(arr, 'RGB').convert('RGBA'); d = ImageDraw.Draw(im)
    rnd = random.Random(41)
    for _ in range(220):                                                     # veining
        x0, y0 = rnd.randint(0, n), rnd.randint(0, n)
        d.line((x0, y0, x0 + rnd.randint(-20, 20), y0 + rnd.randint(-14, 14)), fill=(140, 138, 132, 110), width=1)
    d.rectangle((310, 0, 514, 824), fill=(120, 30, 36, A)); d.rectangle((320, 0, 504, 824), outline=(180, 140, 60, A), width=4)   # the runner
    return im
def hall_ceiling():
    im, d = new(824, 824, (220, 212, 192, A))
    d.ellipse((292, 292, 532, 532), fill=(232, 224, 206, A), outline=(196, 186, 160, A), width=6)
    for a in range(0, 360, 30):
        x = 412 + 90 * math.cos(math.radians(a)); y = 412 + 90 * math.sin(math.radians(a)); d.ellipse((x - 16, y - 16, x + 16, y + 16), outline=(196, 186, 160, A), width=4)
    d.ellipse((392, 392, 432, 432), fill=BRASS + (A,))
    d.rectangle((0, 0, 824, 824), outline=(196, 186, 160, A), width=24)
    return im

# =====================================================================================================
# THE SÉANCE PARLOR: plum flock, black marble, heavy drapes, a round table
# =====================================================================================================
def parlorwall():
    im, d = new(bg=(40, 22, 38, A))
    for y in range(40, 780, 90):
        for x in range(0 if (y // 90) % 2 == 0 else 50, W, 100):
            d.ellipse((x - 18, y - 28, x + 18, y + 28), outline=(64, 34, 60, A), width=4)
            d.polygon([(x, y - 40), (x + 10, y - 26), (x - 10, y - 26)], fill=(64, 34, 60, A))
    d.rectangle((0, 96, W, 108), fill=(20, 12, 18, A)); d.line((0, 100, W, 100), fill=BRASS_D + (A,), width=2)   # picture rail
    d.rectangle((0, 772, W, H), fill=(14, 10, 12, A)); d.line((0, 772, W, 772), fill=(40, 30, 36, A), width=3)
    return im, d
def parlor_front():
    im, d = parlorwall()
    glow(im, (160, 300, 664, 640), (255, 190, 110), 70, 50); d = ImageDraw.Draw(im)
    for cx in (150, 674):                                                                               # two chairs pulled up
        d.rectangle((cx - 50, 520, cx + 50, 560), fill=(60, 20, 30, A), outline=(20, 8, 10, A), width=3)
        d.rectangle((cx - 44, 380, cx + 44, 520), fill=(70, 24, 36, A), outline=(20, 8, 10, A), width=3)
        for lx in (cx - 44, cx + 36): d.rectangle((lx, 560, lx + 8, 772), fill=(20, 8, 10, A))
    shadow(im, (170, 740, 654, 810), 16, 170, True); d = ImageDraw.Draw(im)
    d.polygon([(196, 560), (628, 560), (664, 780), (160, 780)], fill=(26, 18, 30, A))                    # the black cloth to the floor
    for x in range(200, 640, 38): d.line((x, 580, x - 10 + (x % 3) * 10, 776), fill=(40, 30, 44, A), width=3)
    d.ellipse((196, 520, 628, 604), fill=(36, 26, 40, A), outline=(14, 10, 16, A), width=3)              # the table top
    for (cx, cy, hgt) in [(240, 548, 80), (588, 548, 64)]:                                                # two candlesticks
        d.rectangle((cx - 12, cy - 6, cx + 12, cy + 4), fill=BRASS_D + (A,)); d.rectangle((cx - 6, cy - hgt, cx + 6, cy - 6), fill=(236, 228, 206, A))
    return im
def parlor_board():
    k = 2; im, d = new(240 * k, 120 * k)
    S = lambda *v: tuple(int(round(x * k)) for x in v)
    d.polygon([S(14, 30), S(226, 30), S(240, 110), S(0, 110)], fill=(196, 160, 104, A), outline=(110, 76, 40, A))
    for i, ch in enumerate('ABCDEFGHIJKLM'): d.text(S(26 + i * 15, 52), ch, fill=(70, 40, 20, A))
    for i, ch in enumerate('NOPQRSTUVWXYZ'): d.text(S(24 + i * 15.6, 72), ch, fill=(70, 40, 20, A))
    d.text(S(22, 36), 'YES', fill=(70, 40, 20, A)); d.text(S(196, 36), 'NO', fill=(70, 40, 20, A)); d.text(S(96, 92), 'GOOD BYE', fill=(70, 40, 20, A))
    d.polygon([S(120, 18), S(146, 44), S(120, 62), S(94, 44)], fill=(60, 34, 20, A)); d.ellipse(S(112, 34, 128, 50), fill=(220, 210, 180, 160))   # planchette
    save(im, 'parlor-board')
def parlor_right():
    im, d = parlorwall()
    # the veiled portrait (Aunt Celandine, though nobody says so)
    shadow(im, (70, 120, 320, 480), 12, 150); d = ImageDraw.Draw(im)
    d.rectangle((70, 120, 310, 470), fill=BRASS_D + (A,)); d.rectangle((86, 136, 294, 454), fill=(30, 26, 30, A))
    d.ellipse((150, 190, 230, 290), fill=(150, 130, 120, A)); d.polygon([(110, 454), (270, 454), (240, 300), (140, 300)], fill=(20, 16, 22, A))
    veil = Image.new('RGBA', im.size, (0, 0, 0, 0)); vd = ImageDraw.Draw(veil)
    vd.polygon([(80, 128), (300, 128), (310, 420), (250, 480), (190, 430), (130, 486), (70, 430)], fill=(10, 8, 12, 215))
    im.alpha_composite(veil); d = ImageDraw.Draw(im)
    for x in range(96, 300, 26): d.line((x, 130, x + 4, 440), fill=(30, 26, 34, A), width=2)
    # the necrophone (11 Dec, smaller): a cabinet on legs with a brass horn (rooms.js puts the tap target over it)
    shadow(im, (500, 640, 740, 790), 12, 150); d = ImageDraw.Draw(im)
    for lx in (520, 704): d.rectangle((lx, 700, lx + 14, 772), fill=OAK_D + (A,))
    d.rectangle((506, 590, 732, 704), fill=OAK + (A,), outline=OAK_D + (A,), width=4)
    d.rectangle((520, 602, 718, 634), fill=OAK_D + (A,)); d.ellipse((590, 606, 648, 630), fill=(30, 20, 14, A))
    for x in (532, 684): d.ellipse((x, 654, x + 22, 676), fill=BRASS + (A,), outline=BRASS_D + (A,), width=2)
    d.rectangle((592, 652, 646, 680), fill=(226, 214, 186, A)); d.line((604, 666, 634, 666), fill=(60, 40, 20, A), width=2)
    d.line((619, 590, 619, 540), fill=BRASS_D + (A,), width=8)
    d.polygon([(613, 546), (625, 546), (716, 400), (606, 382)], fill=BRASS + (A,), outline=BRASS_D + (A,))
    d.ellipse((598, 366, 724, 414), fill=BRASS_L + (A,), outline=BRASS_D + (A,), width=4); d.ellipse((620, 376, 702, 404), fill=(30, 20, 14, A))
    d.line((616, 540, 652, 396), fill=BRASS_L + (A,), width=3)
    return im
def parlor_back():
    im, d = parlorwall()
    # the door back to the hall
    d.rectangle((300, 150, 524, 780), fill=(20, 12, 10, A))
    d.rectangle((316, 166, 508, 780), fill=OAK + (A,), outline=OAK_D + (A,), width=5)
    for (y0, y1) in [(190, 450), (480, 760)]: d.rectangle((336, y0, 404, y1), outline=OAK_D + (A,), width=4); d.rectangle((420, y0, 488, y1), outline=OAK_D + (A,), width=4)
    d.ellipse((480, 470, 496, 486), fill=BRASS + (A,))
    # heavy drapes over a window, right; a small occasional table with a crystal ball, left
    d.rectangle((570, 80, 800, 96), fill=BRASS_D + (A,))
    for x0, w in [(574, 116), (684, 116)]:
        d.polygon([(x0, 96), (x0 + w, 96), (x0 + w + 6, 760), (x0 - 6, 760)], fill=(90, 20, 40, A))
        for k in range(4): d.line((x0 + 16 + k * 28, 100, x0 + 12 + k * 28, 756), fill=(60, 12, 28, A), width=4)
    d.rectangle((560, 330, 812, 360), fill=(150, 110, 50, A))                                            # tie-back
    d.rectangle((80, 560, 240, 576), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    d.rectangle((150, 576, 170, 772), fill=OAK_D + (A,)); d.polygon([(110, 772), (210, 772), (160, 740)], fill=OAK_D + (A,))
    return im
def parlor_ball():
    k = 2; im, d = new(90 * k, 100 * k)
    S = lambda *v: tuple(int(round(x * k)) for x in v)
    d.polygon([S(22, 96), S(68, 96), S(58, 74), S(32, 74)], fill=BRASS_D + (A,))
    d.ellipse(S(6, 2, 84, 80), fill=(150, 170, 200, 170), outline=(200, 220, 240, 220), width=2 * k)
    d.ellipse(S(20, 14, 40, 30), fill=(240, 246, 255, 200))
    save(im, 'parlor-ball')
def parlor_left():
    im, d = parlorwall()
    # black marble fireplace with an overmantel mirror; the mantel clock stopped at three
    d.rectangle((250, 130, 574, 380), fill=BRASS_D + (A,)); d.rectangle((266, 146, 558, 364), fill=(24, 24, 32, A))
    d.line((300, 170, 360, 260), fill=(60, 60, 76, A), width=4)
    shadow(im, (220, 380, 604, 790), 14, 160); d = ImageDraw.Draw(im)
    d.rectangle((210, 380, 614, 402), fill=(30, 30, 34, A), outline=(10, 10, 12, A), width=2)          # mantel shelf
    d.rectangle((234, 402, 590, 772), fill=(22, 22, 26, A))
    rnd = random.Random(51)
    for _ in range(30): x, y = rnd.randrange(240, 584), rnd.randrange(406, 768); d.line((x, y, x + rnd.randint(-30, 30), y + rnd.randint(10, 40)), fill=(56, 56, 62, A))
    d.rectangle((322, 500, 502, 772), fill=(10, 8, 8, A))
    d.rectangle((340, 700, 484, 720), fill=IRON + (A,))
    for x in range(346, 480, 14): d.line((x, 660, x, 720), fill=IRON + (A,), width=3)
    glow(im, (340, 650, 484, 740), (200, 80, 40), 70, 18); d = ImageDraw.Draw(im)
    d.rounded_rectangle((250, 318, 322, 382), 18, fill=(30, 20, 14, A)); d.ellipse((258, 324, 314, 376), fill=(232, 222, 196, A))
    d.line((286, 350, 286, 330), fill=(20, 20, 20, A), width=3); d.line((286, 350, 304, 350), fill=(20, 20, 20, A), width=3)
    for (cx, hgt) in [(540, 70), (568, 54)]: d.rectangle((cx - 8, 380 - hgt, cx + 8, 380), fill=(236, 228, 206, A))
    return im
def parlor_floor():
    im, d = new(824, 824, (44, 28, 20, A))
    for y in range(0, 824, 40): d.line((0, y, 824, y), fill=(30, 18, 12, A), width=2)
    d.rectangle((90, 90, 734, 734), fill=(110, 24, 36, A))
    d.rectangle((110, 110, 714, 714), outline=(190, 140, 60, A), width=12)
    d.rectangle((150, 150, 674, 674), outline=(30, 40, 70, A), width=18)
    for a in range(0, 360, 45):
        x = 412 + 180 * math.cos(math.radians(a)); y = 412 + 180 * math.sin(math.radians(a))
        d.polygon([(x, y - 30), (x + 22, y), (x, y + 30), (x - 22, y)], fill=(190, 140, 60, A))
    d.ellipse((322, 322, 502, 502), fill=(30, 40, 70, A), outline=(190, 140, 60, A), width=8)
    return im
def parlor_ceiling():
    im, d = new(824, 824, (24, 14, 22, A))
    d.ellipse((312, 312, 512, 512), outline=(60, 34, 56, A), width=10)
    d.rectangle((0, 0, 824, 824), outline=(16, 8, 14, A), width=30)
    return im

if __name__ == '__main__':
    save(lab_front(), 'lab-front'); save(lab_right(), 'lab-right'); save(lab_back(), 'lab-back'); save(lab_left(), 'lab-left')
    save(lab_floor(), 'lab-floor'); save(lab_ceiling(), 'lab-ceiling'); lab_lever(True); lab_jar(); lab_straps()
    save(hall_front(), 'hall-front'); save(hall_right(), 'hall-right'); save(hall_back(), 'hall-back'); save(hall_left(), 'hall-left')
    save(hall_floor(), 'hall-floor'); save(hall_ceiling(), 'hall-ceiling'); hall_rules(); hall_phone()
    save(parlor_front(), 'parlor-front'); save(parlor_right(), 'parlor-right'); save(parlor_back(), 'parlor-back'); save(parlor_left(), 'parlor-left')
    save(parlor_floor(), 'parlor-floor'); save(parlor_ceiling(), 'parlor-ceiling'); parlor_board(); parlor_ball()
