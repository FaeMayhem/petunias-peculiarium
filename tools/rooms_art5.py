# 11 Dec 2026, afternoon, Marie's walk through Petunia's rooms:
# the bed should face you, with depth (it looked like a console); a real chaise longue (a fainting couch); a better cage and a less chalky
# Pip; Victorian and Edwardian gowns in the wardrobe; chairs at every desk (Petunia's desk here, Atticus gets a stool at his bench).
# Run AFTER rooms_art.py, rooms_art2.py, rooms_art3.py, rooms_art4.py:  python3 tools/rooms_art5.py
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
import rooms_art2 as R2
import rooms_art3 as R3
from rooms_art3 import sphere, cylinder, vshade, floorshadow, dk, lt
from rooms_art2 import door
import rooms_art4 as R4
from PIL import Image, ImageDraw

PLUM, PLUM_D = (92, 26, 52), (54, 14, 30)
DARKWOOD, DARKWOOD_L = (40, 24, 18), (70, 44, 30)

def balloon_chair(im, cx, yb, s=1.0, back=True, col=(110, 30, 44)):
    """a balloon-back chair seen from behind, pushed in at a desk: the round back, the seat edge, turned legs"""
    d = ImageDraw.Draw(im)
    w = 90 * s
    for lx in (-w * .42, w * .42): cylinder(im, (cx + lx - 5 * s, yb - 120 * s, cx + lx + 5 * s, yb), DARKWOOD)
    d = ImageDraw.Draw(im)
    d.rectangle((cx - w / 2, yb - 128 * s, cx + w / 2, yb - 112 * s), fill=col + (A,), outline=DARKWOOD + (A,), width=2)
    d.ellipse((cx - w * .42, yb - 230 * s, cx + w * .42, yb - 128 * s), outline=DARKWOOD_L + (A,), width=int(9 * s))
    d.ellipse((cx - w * .42 + 6, yb - 224 * s, cx + w * .42 - 6, yb - 134 * s), outline=DARKWOOD + (A,), width=2)
    d.line((cx - w * .3, yb - 170 * s, cx + w * .3, yb - 170 * s), fill=DARKWOOD_L + (A,), width=int(6 * s))     # the carved rail across the back
    for lx in (-w * .4, w * .4): d.line((cx + lx, yb - 140 * s, cx + lx * .95, yb - 112 * s), fill=DARKWOOD_L + (A,), width=int(7 * s))

POTIONS = [(120, 200, 80), (190, 40, 120), (80, 150, 220), (230, 160, 40), (150, 60, 200), (60, 200, 170), (200, 60, 50)]
def potion(im, x, yb, kind, col, h=44, lit=True):
    """a little bottle of something: a round flask, a tall phial or a square apothecary bottle; cork, label, a glow if it's lively"""
    d = ImageDraw.Draw(im); w = h * .62
    if lit: glow(im, (x - h, yb - h * 1.4, x + h, yb + 10), col, 70, 12); d = ImageDraw.Draw(im)
    glass = (210, 226, 230)
    if kind == 'flask':
        sphere(im, (x - w * .6, yb - w * 1.2, x + w * .6, yb), glass, spec=.9); d = ImageDraw.Draw(im)
        d.chord((x - w * .58, yb - w * 1.18, x + w * .58, yb - 2), 10, 170, fill=col + (A,))
        d.rectangle((x - w * .14, yb - h, x + w * .14, yb - w * 1.1), fill=glass + (A,))
    elif kind == 'phial':
        cylinder(im, (x - w * .22, yb - h, x + w * .22, yb), glass); d = ImageDraw.Draw(im)
        d.rectangle((x - w * .2, yb - h * .55, x + w * .2, yb - 2), fill=col + (A,))
    else:
        cylinder(im, (x - w * .45, yb - h * .8, x + w * .45, yb), dk(col, .8)); d = ImageDraw.Draw(im)
        d.rectangle((x - w * .15, yb - h, x + w * .15, yb - h * .8), fill=dk(col, .7) + (A,))
        d.rectangle((x - w * .36, yb - h * .55, x + w * .36, yb - h * .3), fill=(236, 228, 206, A))
    d.rectangle((x - w * .16, yb - h - 8, x + w * .16, yb - h + 2), fill=(150, 100, 60, A))
def potions_at(im, spots, seed):
    rnd = random.Random(seed)
    for (x, yb, hh) in spots: potion(im, x, yb, rnd.choice(['flask', 'phial', 'square']), rnd.choice(POTIONS), hh, rnd.random() < .6)

def priv_front5():                                                                          # a four-poster you look at from its foot
    im, d = R3.privwall(); floorshadow(im, 412, 806, 600, 34, 180); d = ImageDraw.Draw(im)
    # the canopy: a frame from the back posts to the front posts, black hangings tied back at the front
    bx0, bx1, fx0, fx1 = 250, 574, 168, 656
    d.polygon([(bx0, 120), (bx1, 120), (fx1, 92), (fx0, 92)], fill=(26, 16, 18, A))
    d.rectangle((fx0 - 6, 84, fx1 + 6, 108), fill=DARKWOOD + (A,))
    for x in range(fx0, fx1, 26): d.line((x, 108, x + 8, 128), fill=(60, 20, 36, A), width=6)                 # a short scalloped valance
    # the headboard, carved, against the wall
    d.rectangle((bx0, 230, bx1, 470), fill=DARKWOOD + (A,)); d.rectangle((bx0 + 16, 248, bx1 - 16, 452), outline=DARKWOOD_L + (A,), width=4)
    d.ellipse((380, 270, 444, 334), outline=DARKWOOD_L + (A,), width=4); d.text((402, 292), 'P', fill=(150, 116, 50, A))
    for x in (bx0, bx1): cylinder(im, (x - 9, 120, x + 9, 640), DARKWOOD)
    d = ImageDraw.Draw(im)
    # the mattress top, going back to the headboard, and the pillows against it
    d.polygon([(bx0 + 6, 466), (bx1 - 6, 466), (fx1 - 6, 610), (fx0 + 6, 610)], fill=(70, 20, 40, A))
    vshade(im, (fx0 + 6, 466, fx1 - 6, 470), PLUM, 1, 1); d = ImageDraw.Draw(im)
    top = Image.new('RGBA', im.size, (0, 0, 0, 0)); td = ImageDraw.Draw(top)
    td.polygon([(bx0 + 6, 470), (bx1 - 6, 470), (fx1 - 6, 610), (fx0 + 6, 610)], fill=PLUM + (A,))
    for k in range(1, 6):                                                                        # the folds of the counterpane, running toward you
        t = k / 6; xb = bx0 + (bx1 - bx0) * t; xf = fx0 + (fx1 - fx0) * t; td.line((xb, 470, xf, 610), fill=PLUM_D + (A,), width=3)
    im.alpha_composite(top); d = ImageDraw.Draw(im)
    for x0 in (282, 418):
        d.rounded_rectangle((x0, 432, x0 + 126, 500), 30, fill=(236, 230, 218, A), outline=(190, 182, 170, A), width=2)
        d.line((x0 + 20, 470, x0 + 106, 470), fill=(210, 204, 192, A), width=2)
    d.polygon([(250, 520), (574, 520), (590, 560), (234, 560)], fill=(236, 230, 218, A))         # the sheet turned down over the counterpane
    d.ellipse((470, 560, 580, 600), fill=(44, 12, 28, A))                                          # the dent where Vesalius sleeps
    # the foot of the bed: the counterpane falling to the floor, gold fringe
    d.rectangle((fx0 + 6, 610, fx1 - 6, 770), fill=PLUM + (A,)); vshade(im, (fx0 + 6, 610, fx1 - 6, 770), PLUM, 1.15, .55); d = ImageDraw.Draw(im)
    for x in range(fx0 + 30, fx1 - 20, 60): d.line((x, 612, x - 6, 768), fill=PLUM_D + (A,), width=4)
    for x in range(fx0 + 8, fx1 - 8, 8): d.line((x, 770, x, 784), fill=(200, 160, 70, A), width=2)
    # the front posts, and the black hangings tied back to them
    for x in (fx0, fx1): cylinder(im, (x - 12, 92, x + 12, 800), DARKWOOD); d = ImageDraw.Draw(im); sphere(im, (x - 16, 70, x + 16, 100), DARKWOOD_L)
    d = ImageDraw.Draw(im)
    for (x, sgn) in ((fx0, 1), (fx1, -1)):
        d.polygon([(x, 108), (x + sgn * 70, 108), (x + sgn * 22, 420), (x + sgn * 30, 700), (x + sgn * 4, 700)], fill=(18, 12, 18, A))
        d.ellipse((x + sgn * 6 - 12, 410, x + sgn * 6 + 12, 434), fill=(150, 116, 50, A))         # tie-back
    # the nightstand with the skull lamp
    d.rectangle((690, 600, 800, 800), fill=DARKWOOD + (A,)); d.rectangle((684, 590, 806, 606), fill=DARKWOOD_L + (A,))
    sphere(im, (712, 520, 780, 584), (222, 214, 196)); d = ImageDraw.Draw(im)
    d.ellipse((726, 540, 742, 556), fill=(30, 20, 10, A)); d.ellipse((750, 540, 766, 556), fill=(30, 20, 10, A)); d.rectangle((736, 566, 756, 590), fill=(210, 200, 182, A))
    d.rectangle((740, 500, 748, 522), fill=(236, 228, 206, A)); glow(im, (680, 430, 820, 560), (255, 200, 120), 110, 20)
    potions_at(im, [(700, 590, 30), (794, 590, 26), (128, 800, 40), (100, 800, 30), (700, 800, 34)], 1)
    return im

def priv_right5():                                                                          # the dressing table and hatpins (kept); the wardrobe, both doors open on her gowns
    im = R3.priv_right(); fresh, _ = R3.privwall(); im.paste(fresh.crop((470, 60, 824, 820)), (470, 60)); d = ImageDraw.Draw(im)
    floorshadow(im, 640, 806, 320); d = ImageDraw.Draw(im)
    d.rectangle((520, 110, 760, 796), fill=(14, 8, 10, A))                                         # the inside, dark
    d.rectangle((514, 90, 766, 116), fill=DARKWOOD_L + (A,)); d.rectangle((514, 780, 766, 800), fill=DARKWOOD + (A,))
    d.line((526, 150, 754, 150), fill=BRASS_D + (A,), width=5)                                     # the rail
    def gown(x, col, trim, kind):
        d.line((x, 150, x, 166), fill=BRASS + (A,), width=3); d.arc((x - 16, 160, x + 16, 180), 180, 360, fill=BRASS + (A,), width=3)
        if kind == 'bustle':                                                                    # 1880s: fitted bodice, a bustle behind, a train
            d.polygon([(x - 18, 176), (x + 18, 176), (x + 12, 300), (x - 12, 300)], fill=col + (A,))
            d.polygon([(x - 12, 300), (x + 12, 300), (x + 46, 470), (x + 40, 760), (x - 40, 760), (x - 34, 470)], fill=col + (A,))
            d.ellipse((x + 10, 300, x + 60, 380), fill=dk(col, .8) + (A,))
            for k in range(4): d.line((x - 34 + k * 4, 520 + k * 60, x + 38 - k * 2, 520 + k * 60), fill=trim + (A,), width=3)
        elif kind == 'mutton':                                                                  # 1890s: leg-of-mutton sleeves, a bell skirt
            d.ellipse((x - 44, 172, x - 10, 230), fill=col + (A,)); d.ellipse((x + 10, 172, x + 44, 230), fill=col + (A,))
            d.polygon([(x - 16, 176), (x + 16, 176), (x + 10, 290), (x - 10, 290)], fill=col + (A,))
            d.polygon([(x - 10, 290), (x + 10, 290), (x + 52, 760), (x - 52, 760)], fill=col + (A,)); d.line((x - 10, 292, x + 10, 292), fill=trim + (A,), width=5)
        else:                                                                                   # 1900s Edwardian: high lace collar, pigeon front, a long flowing skirt
            d.rectangle((x - 6, 166, x + 6, 184), fill=trim + (A,))
            d.ellipse((x - 26, 180, x + 22, 260), fill=col + (A,)); d.polygon([(x - 16, 240), (x + 14, 240), (x + 8, 286), (x - 10, 286)], fill=col + (A,))
            d.polygon([(x - 10, 286), (x + 8, 286), (x + 34, 600), (x + 58, 760), (x - 44, 760), (x - 30, 600)], fill=col + (A,))
            for y in range(320, 760, 40): d.arc((x - 40, y, x + 50, y + 30), 10, 170, fill=trim + (A,), width=2)
    gown(570, (20, 18, 24), (110, 40, 70), 'bustle')
    gown(646, (70, 30, 80), (200, 170, 210), 'mutton')
    gown(716, (226, 216, 220), (160, 150, 170), 'edwardian')
    # the doors, swung wide
    d.polygon([(514, 110), (470, 90), (470, 812), (514, 796)], fill=(56, 34, 24, A), outline=(24, 14, 10, A))
    d.polygon([(766, 110), (810, 90), (810, 812), (766, 796)], fill=(56, 34, 24, A), outline=(24, 14, 10, A))
    sphere(im, (478, 440, 490, 452), BRASS); sphere(im, (794, 440, 806, 452), BRASS)
    potions_at(im, [(330, 520, 34), (352, 520, 26), (440, 800, 38), (60, 800, 32)], 2)
    return im

def priv_back5():                                                                           # the door, the desk with its chair pushed in, the parcels box
    im = R3.priv_back(); d = ImageDraw.Draw(im)
    potions_at(im, [(760, 500, 30), (586, 500, 28), (250, 800, 40), (276, 800, 30), (110, 556, 28)], 3)
    balloon_chair(im, 690, 800, 1.0)
    return im

def birdcage(im, cx, top, bot, r):
    d = ImageDraw.Draw(im)
    d.line((cx, top - 60, cx, top - 18), fill=BRASS_D + (A,), width=3); d.ellipse((cx - 10, top - 30, cx + 10, top - 10), outline=BRASS + (A,), width=3)
    dome_h = r * .9
    for k in range(-6, 7):                                                                    # bars: straight down the sides, curving into the dome
        t = k / 6; x = cx + r * t * .98
        pts = [(cx + (x - cx) * math.sin(math.radians(a)), top + dome_h * (1 - math.cos(math.radians(a)))) for a in range(0, 91, 10)]
        pts.append((x, bot))
        d.line(pts, fill=lt(BRASS, 1.0 if abs(t) < .9 else .8) + (A,), width=2 if abs(t) < .95 else 3)
    d.arc((cx - r, top - 0, cx + r, top + 2 * dome_h), 180, 360, fill=BRASS + (A,), width=3)
    for y in (top + dome_h + 6, (top + bot) / 2 + 30): d.line((cx - r, y, cx + r, y), fill=BRASS_D + (A,), width=3)
    d.ellipse((cx - r - 6, bot - 8, cx + r + 6, bot + 8), fill=BRASS_D + (A,)); d.rectangle((cx - r - 6, bot, cx + r + 6, bot + 14), fill=BRASS_D + (A,))
    d.ellipse((cx - r - 6, bot + 6, cx + r + 6, bot + 22), fill=dk(BRASS_D, .8) + (A,))
    d.rectangle((cx + r * .35, bot - 64, cx + r * .75, bot - 4), outline=BRASS_L + (A,), width=2)   # the little door
    d.line((cx - r * .7, bot - 74, cx + r * .7, bot - 74), fill=(110, 80, 50, A), width=5)          # the perch
    d.ellipse((cx - r * .9, bot - 40, cx - r * .5, bot - 20), fill=(220, 210, 190, A))               # a seed cup
    return bot - 74

def pip(im, x, y):
    """Pip, a small bird skeleton on the perch: ivory bones with a darker line, so he reads as bone, not chalk"""
    K = 4; w, h = 90 * K, 90 * K; sp = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(sp)
    BONE, LINE = (234, 224, 200), (120, 104, 80)
    S = lambda *v: tuple(int(t * K) for t in v)
    d.ellipse(S(50, 10, 74, 32), fill=BONE + (A,), outline=LINE + (A,), width=K)                    # skull
    d.ellipse(S(60, 16, 68, 24), fill=(30, 20, 14, A))                                              # the eye socket
    d.polygon(S(72, 18, 88, 22, 72, 27), fill=BONE + (A,), outline=LINE + (A,))                     # beak
    d.line(S(54, 30, 44, 40, 36, 52, 30, 60), fill=BONE + (A,), width=3 * K)                        # neck and spine
    for i in range(5): d.arc(S(28 + i * 2, 36 + i * 2, 54 - i, 62 - i * 2), 200, 340, fill=BONE + (A,), width=K)   # ribs
    d.line(S(30, 60, 14, 66, 4, 64), fill=BONE + (A,), width=2 * K)                                 # tail
    d.line(S(44, 40, 30, 30, 14, 34), fill=BONE + (A,), width=2 * K); d.line(S(30, 30, 22, 22), fill=BONE + (A,), width=K)   # a folded wing
    for lx in (40, 48): d.line(S(lx, 60, lx - 2, 74, lx + 2, 80), fill=BONE + (A,), width=2 * K)    # legs
    for lx in (40, 48): d.line(S(lx - 2, 80, lx + 6, 80), fill=BONE + (A,), width=K)                 # toes round the perch
    for seg in [(50, 10, 74, 32)]: pass
    sp = sp.resize((90, 90), Image.LANCZOS)
    im.alpha_composite(sp, (int(x - 45), int(y - 80)))

def priv_left5():                                                                           # the window, a proper chaise longue, Pip's cage
    im, d = R3.privwall()
    d.rectangle((420, 110, 720, 520), fill=(0, 0, 0, 0), outline=(30, 18, 14, A), width=12)
    d.line((570, 110, 570, 520), fill=(30, 18, 14, A), width=8); d.line((420, 320, 720, 320), fill=(30, 18, 14, A), width=6)
    d.rectangle((400, 96, 740, 112), fill=BRASS_D + (A,))
    for x0, w in [(396, 70), (674, 70)]: d.polygon([(x0, 112), (x0 + w, 112), (x0 + w + 6, 560), (x0 - 6, 560)], fill=(90, 20, 40, A))
    # the chaise longue: a raised, scrolled end on the left, a low back along half its length, button tufting, turned legs
    floorshadow(im, 570, 806, 440, 28, 170); d = ImageDraw.Draw(im)
    for lx in (380, 520, 640, 770): cylinder(im, (lx - 6, 720, lx + 6, 800), DARKWOOD)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((360, 650, 790, 730), 18, fill=PLUM + (A,))                                   # the seat
    vshade(im, (370, 656, 780, 724), PLUM, 1.25, .7); d = ImageDraw.Draw(im)
    d.line((364, 730, 786, 730), fill=DARKWOOD_L + (A,), width=8)                                     # carved rail under the seat
    d.polygon([(380, 520), (440, 500), (620, 610), (650, 652), (380, 652)], fill=PLUM + (A,))         # the back, sloping away from the head end
    d.line((440, 500, 650, 652), fill=DARKWOOD_L + (A,), width=8)
    d.ellipse((330, 500, 420, 670), fill=PLUM + (A,)); d.ellipse((344, 520, 408, 600), fill=PLUM_D + (A,)); d.ellipse((356, 534, 396, 586), fill=PLUM + (A,))   # the scrolled arm
    for (x, y) in [(450, 560), (500, 590), (550, 620), (420, 610), (470, 630), (520, 640)]: d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=PLUM_D + (A,))   # buttons
    d.rectangle((600, 640, 690, 656), fill=(110, 30, 30, A)); d.text((616, 642), 'POE', fill=(236, 220, 180, A))     # a book left face down: Poe
    d.polygon([(600, 640), (690, 640), (680, 632), (610, 632)], fill=(236, 228, 206, A))
    # Pip's cage on its stand
    cylinder(im, (172, 430, 188, 790), DARKWOOD); d = ImageDraw.Draw(im)
    for a_ in (-1, 0, 1): d.line((180, 784, 180 + a_ * 56, 804), fill=DARKWOOD + (A,), width=7)
    perch = birdcage(im, 180, 170, 420, 76)
    pip(im, 176, perch)
    potions_at(im, [(440, 518, 30), (468, 518, 24), (700, 518, 28), (320, 800, 40), (346, 800, 30), (40, 800, 34)], 4)
    return im

def tun_right5():                                                                           # Atticus's bench, now with a stool
    im = R4.tun_right3(); d = ImageDraw.Draw(im)
    floorshadow(im, 470, 804, 110); d = ImageDraw.Draw(im)
    for (x1, x2) in ((440, 424), (500, 516), (470, 470)): d.line((x1 if x1 != 470 else 470, 680, x2, 800), fill=OAK_D + (A,), width=8)
    d.ellipse((420, 664, 520, 692), fill=OAK + (A,), outline=OAK_D + (A,), width=3); d.ellipse((430, 668, 510, 684), fill=OAK_L + (A,))
    d.line((434, 744, 506, 744), fill=OAK_D + (A,), width=5)
    return im

# ---------------- the landing: the attic becomes a hatch in the ceiling with a ladder (Marie); the lodgers' door becomes the Lodger Wing ----------------
def land_back5():
    im = R4.land_back4(); fresh, _ = R2.landwall(); im.paste(fresh.crop((500, 0, 824, 820)), (500, 0)); d = ImageDraw.Draw(im)
    # the square hole in the ceiling, its frame and the trap door hanging open
    d.polygon([(540, 0), (790, 0), (770, 54), (560, 54)], fill=(12, 8, 6, A)); d.line((560, 54, 770, 54), fill=WOOD_L + (A,), width=8)
    glow(im, (560, -40, 770, 60), (170, 180, 200), 60, 20); d = ImageDraw.Draw(im)
    d.polygon([(560, 54), (600, 54), (606, 230), (566, 226)], fill=(80, 56, 36, A), outline=(40, 26, 16, A))     # the hatch lid, hanging down on its hinge
    for y in (100, 170): d.line((563, y, 603, y + 2), fill=(50, 34, 22, A), width=3)
    d.line((586, 226, 590, 300), fill=(150, 130, 100, A), width=2); d.ellipse((584, 296, 596, 308), fill=BRASS + (A,))   # its pull cord
    # the ladder, leaning from the floor up into the hatch
    floorshadow(im, 690, 806, 200, 20, 140); d = ImageDraw.Draw(im)
    for (xb, xt) in ((628, 668), (748, 742)):
        d.line((xb, 806, xt, 40), fill=(110, 76, 46, A), width=14); d.line((xb - 4, 806, xt - 4, 40), fill=(150, 110, 70, A), width=4)
    for k in range(1, 15):
        t = k / 15; y = 806 - (806 - 40) * t; x0 = 628 + (668 - 628) * t; x1 = 748 + (742 - 748) * t
        d.line((x0, y, x1, y), fill=(96, 66, 40, A), width=9); d.line((x0, y - 3, x1, y - 3), fill=(150, 110, 70, A), width=2)
    d.rectangle((560, 330, 700, 358), fill=(226, 214, 186, A)); d.text((588, 338), 'THE ATTIC', fill=(60, 30, 20, A))
    return im
def attic_back5():                                                                         # from the attic: the hatch in the floor with the ladder's top showing
    im, d = R2.atticwall()
    d.polygon([(300, 640), (524, 640), (560, 800), (264, 800)], fill=(10, 8, 6, A))
    d.line((300, 640, 524, 640), fill=(90, 66, 44, A), width=8)
    for x in (360, 464): d.line((x, 800, x + (412 - x) * .1, 660), fill=(110, 76, 46, A), width=12)
    for y in (700, 760): d.line((356, y, 468, y), fill=(96, 66, 40, A), width=8)
    d.polygon([(300, 640), (524, 640), (540, 500), (316, 500)], fill=(84, 62, 42, A), outline=(50, 36, 24, A))     # the trap door, propped open
    return im
def land_right5():                                                                          # the Lodger Wing (an archway into a corridor of rooms), and the linen cupboard
    im, d = R2.landwall()
    # the archway, showing a glimpse of the corridor beyond
    d.rectangle((70, 180, 300, 800), fill=WOOD_D + (A,)); d.pieslice((70, 100, 300, 260), 180, 360, fill=WOOD_D + (A,))
    d.rectangle((88, 196, 282, 800), fill=(30, 22, 24, A)); d.pieslice((88, 118, 282, 274), 180, 360, fill=(30, 22, 24, A))
    for k in range(5):                                                                     # receding door frames down the corridor
        t = k / 5; m = 14 + t * 70; d.rectangle((88 + m, 196 + m * 1.2, 282 - m, 800 - m * .6), outline=(60, 44, 40, A), width=3)
    d.polygon([(150, 800), (220, 800), (200, 560), (170, 560)], fill=(110, 40, 60, A))                       # the runner going away
    glow(im, (120, 300, 250, 520), (255, 210, 140), 60, 26); d = ImageDraw.Draw(im)
    d.rectangle((100, 70, 270, 98), fill=BRASS + (A,)); d.text((134, 76), 'LODGER WING', fill=(50, 30, 10, A))
    # the linen cupboard
    door(d, 520, 200, 730, 800, wood=WOOD)
    d.rectangle((560, 160, 690, 186), fill=BRASS_D + (A,)); d.text((588, 166), 'LINEN', fill=(230, 210, 160, A))
    d.line((380, 120, 380, 180), fill=BRASS_D + (A,), width=5); d.ellipse((360, 80, 400, 124), fill=(236, 226, 200, 220))
    glow(im, (300, 20, 460, 200), (255, 214, 140), 70, 24)
    return im

# ---------------- the Lodger Wing: a corridor of guest rooms ----------------
def wing_front():                                                                          # the corridor running on, doors either side, gas lamps
    im, d = R2.landwall(); vx, vy = 412, 400
    d.rectangle((0, 0, 824, 820), fill=(36, 26, 30, A))
    d.polygon([(0, 0), (824, 0), (vx + 60, vy - 70), (vx - 60, vy - 70)], fill=(28, 20, 22, A))               # ceiling
    d.polygon([(0, 820), (824, 820), (vx + 60, vy + 40), (vx - 60, vy + 40)], fill=(58, 40, 30, A))           # floor
    d.polygon([(250, 820), (574, 820), (vx + 22, vy + 40), (vx - 22, vy + 40)], fill=(110, 40, 60, A))         # the runner
    d.rectangle((vx - 60, vy - 70, vx + 60, vy + 40), fill=(20, 14, 18, A)); d.rectangle((vx - 24, vy - 50, vx + 24, vy + 40), fill=(60, 40, 30, A))   # the far end, a door
    for side in (-1, 1):
        for k in range(4):                                                                 # doors down each side, smaller as they go
            t0 = .12 + k * .2; t1 = t0 + .1
            def P(t, yy): return (vx + side * (412 - 412 * t) + side * (60 * t), yy)
            x0 = vx + side * (412 * (1 - t0) + 60 * t0); x1 = vx + side * (412 * (1 - t1) + 60 * t1)
            top0 = 0 + (vy - 70) * t0 + 120 * (1 - t0); bot0 = 820 + (vy + 40 - 820) * t0
            top1 = 0 + (vy - 70) * t1 + 120 * (1 - t1); bot1 = 820 + (vy + 40 - 820) * t1
            d.polygon([(x0, top0), (x1, top1), (x1, bot1), (x0, bot0)], fill=(70, 44, 30, A), outline=(40, 24, 14, A))
            d.rectangle((min(x0, x1) + abs(x1 - x0) * .3, top0 - 18 * (1 - t0), max(x0, x1) - abs(x1 - x0) * .3, top0 - 8 * (1 - t0)), fill=BRASS_D + (A,))
        for k in range(3):                                                                 # gas lamps between the doors
            t = .22 + k * .2; x = vx + side * (412 * (1 - t) + 60 * t); y = 130 + (vy - 160) * t
            glow(im, (x - 50 * (1 - t), y - 40 * (1 - t), x + 50 * (1 - t), y + 40 * (1 - t)), (255, 210, 140), 80, 12); d = ImageDraw.Draw(im)
            d.ellipse((x - 8 * (1 - t) - 2, y - 8 * (1 - t) - 2, x + 8 * (1 - t) + 2, y + 8 * (1 - t) + 2), fill=(250, 230, 190, A))
    return im
def wing_side():
    im, d = R2.landwall()
    door(d, 80, 200, 290, 800, wood=WOOD); door(d, 520, 200, 730, 800, wood=WOOD)
    for x0 in (80, 520): d.rectangle((x0 + 50, 156, x0 + 160, 190), fill=BRASS_D + (A,))      # brackets for the name cards (rooms.js writes the names)
    d.line((412, 120, 412, 180), fill=BRASS_D + (A,), width=5); d.ellipse((392, 80, 432, 124), fill=(236, 226, 200, 220))
    glow(im, (330, 20, 490, 200), (255, 214, 140), 70, 24)
    return im
def wing_back():                                                                           # the arch back to the landing
    im, d = R2.landwall()
    d.rectangle((290, 180, 534, 800), fill=WOOD_D + (A,)); d.pieslice((290, 90, 534, 270), 180, 360, fill=WOOD_D + (A,))
    d.rectangle((306, 196, 518, 800), fill=(24, 18, 20, A)); d.pieslice((306, 108, 518, 284), 180, 360, fill=(24, 18, 20, A))
    glow(im, (330, 400, 500, 800), (255, 200, 130), 70, 30); d = ImageDraw.Draw(im)
    d.rectangle((340, 60, 484, 88), fill=BRASS + (A,)); d.text((370, 66), 'THE LANDING', fill=(50, 30, 10, A))
    return im

# ---------------- PENELOPE'S ROOM: a 1920s reporter, wholesome and inquisitive, and a bit of a socialite ----------------
PEN = (196, 182, 150)
def penwall():
    im, d = new(bg=PEN + (A,))
    for x in range(0, W, 60):                                                               # an art-deco paper: pale gold with fans
        for y in range(40, 600, 70):
            cx = x + (30 if (y // 70) % 2 else 0)
            for k in range(5): d.arc((cx - 22, y - 22, cx + 22, y + 22), 200 + k * 28, 214 + k * 28, fill=(170, 150, 104, A), width=2)
            d.line((cx, y, cx, y + 20), fill=(170, 150, 104, A), width=1)
    d.rectangle((0, 0, W, 16), fill=(60, 70, 64, A)); d.rectangle((0, 590, W, 606), fill=(70, 60, 44, A))
    d.rectangle((0, 606, W, 800), fill=(76, 92, 84, A))
    for x in range(14, W, 136): d.rectangle((x, 626, x + 116, 780), outline=(56, 70, 62, A), width=3)
    d.rectangle((0, 796, W, H), fill=(40, 34, 28, A))
    return im, d
def pen_front():                                                                           # her desk: the typewriter, a telephone, a green lamp, newspapers; the case wall
    im, d = penwall()
    # the case wall: a corkboard of clippings, photographs and red string
    d.rectangle((150, 60, 680, 380), fill=(150, 110, 70, A), outline=(80, 56, 34, A), width=10)
    rnd = random.Random(19); pins = []
    for i in range(9):
        x, y = 180 + (i % 3) * 165 + rnd.randint(-10, 10), 84 + (i // 3) * 96 + rnd.randint(-6, 6)
        w, h = rnd.choice([(110, 70), (80, 84), (120, 60)])
        if i in (1, 5): d.rectangle((x, y, x + w, y + h), fill=(40, 40, 40, A)); d.rectangle((x + 6, y + 6, x + w - 6, y + h - 6), fill=(180, 176, 168, A)); d.ellipse((x + w / 2 - 12, y + 14, x + w / 2 + 12, y + 40), fill=(90, 86, 80, A))
        else:
            d.rectangle((x, y, x + w, y + h), fill=(236, 230, 212, A)); d.rectangle((x + 6, y + 6, x + w - 6, y + 16), fill=(60, 56, 50, A))
            for k in range(4): d.line((x + 6, y + 24 + k * 9, x + w - 8, y + 24 + k * 9), fill=(150, 146, 136, A), width=2)
        pins.append((x + w / 2, y + 6)); d.ellipse((x + w / 2 - 5, y + 1, x + w / 2 + 5, y + 11), fill=(200, 30, 40, A))
    for a, b in [(0, 4), (4, 8), (1, 4), (2, 4), (3, 7), (6, 4), (5, 8)]: d.line((pins[a], pins[b]), fill=(190, 20, 30, A), width=3)
    d.rectangle((300, 384, 530, 412), fill=(236, 230, 212, A)); d.text((326, 392), 'WHO? WHY? WHERE NEXT?', fill=(150, 20, 30, A))
    # the desk
    floorshadow(im, 412, 806, 600, 30, 160); d = ImageDraw.Draw(im)
    d.rectangle((110, 560, 714, 590), fill=(96, 64, 40, A), outline=(50, 32, 20, A), width=3)
    for x0 in (124, 560): d.rectangle((x0, 590, x0 + 140, 796), fill=(84, 56, 36, A), outline=(50, 32, 20, A), width=3)
    for x0 in (124, 560):
        for y in (610, 670, 730): d.rectangle((x0 + 12, y, x0 + 128, y + 48), outline=(50, 32, 20, A), width=2); sphere(im, (x0 + 62, y + 18, x0 + 78, y + 32), BRASS)
    d = ImageDraw.Draw(im)
    # the typewriter, a page in it
    d.polygon([(330, 560), (500, 560), (486, 500), (344, 500)], fill=(24, 24, 26, A))
    d.rectangle((326, 488, 504, 504), fill=(40, 40, 44, A)); sphere(im, (318, 486, 334, 506), (60, 60, 64)); sphere(im, (496, 486, 512, 506), (60, 60, 64))
    d.rectangle((360, 410, 470, 492), fill=(244, 240, 228, A))
    for k in range(5): d.line((370, 424 + k * 12, 460 - (k % 2) * 20, 424 + k * 12), fill=(80, 80, 80, A), width=1)
    for r in range(3):
        for k in range(10): d.ellipse((352 + k * 13 + r * 4, 520 + r * 12, 360 + k * 13 + r * 4, 528 + r * 12), fill=(210, 206, 196, A))
    # a candlestick telephone, a green banker's lamp, newspapers, a press camera
    cylinder(im, (210, 470, 222, 556), (24, 24, 26)); d = ImageDraw.Draw(im); d.ellipse((196, 548, 236, 562), fill=(24, 24, 26, A)); d.ellipse((204, 456, 228, 476), fill=(30, 30, 32, A))
    d.line((236, 500, 250, 470), fill=(30, 30, 32, A), width=4); d.ellipse((244, 456, 262, 476), fill=(30, 30, 32, A))
    cylinder(im, (606, 490, 616, 556), BRASS_D); d = ImageDraw.Draw(im); d.ellipse((590, 548, 632, 562), fill=BRASS_D + (A,))
    d.chord((570, 456, 650, 500), 180, 360, fill=(30, 110, 60, A)); glow(im, (560, 460, 660, 580), (255, 230, 170), 90, 18); d = ImageDraw.Draw(im)
    for k in range(4): d.rectangle((130 + k * 3, 552 - k * 7, 190 + k * 3, 560 - k * 7), fill=(226, 220, 204, A), outline=(160, 156, 146, A))
    d.rectangle((660, 520, 706, 556), fill=(30, 30, 32, A)); d.ellipse((672, 528, 694, 550), fill=(80, 90, 100, A)); d.polygon([(700, 500), (716, 492), (716, 520)], fill=(200, 200, 206, A))   # camera and flash
    return im
def pen_right():                                                                           # a brass daybed with a deco quilt; her first front page framed; a cathedral radio
    im, d = penwall()
    d.rectangle((250, 90, 560, 330), fill=(60, 44, 30, A)); d.rectangle((264, 104, 546, 316), fill=(236, 230, 212, A))      # the framed front page
    d.text((300, 112), 'THE BOSTON DAILY', fill=(30, 30, 30, A)); d.line((276, 130, 534, 130), fill=(30, 30, 30, A), width=2)
    d.rectangle((276, 140, 534, 176), fill=(30, 30, 30, A)); d.text((290, 150), 'PICKWICK CLUB COLLAPSES', fill=(236, 230, 212, A))
    for k in range(9): d.line((276, 190 + k * 13, 400, 190 + k * 13), fill=(120, 116, 106, A), width=2); d.line((410, 190 + k * 13, 534, 190 + k * 13), fill=(120, 116, 106, A), width=2)
    d.text((276, 298), 'by P. Pickman', fill=(150, 20, 30, A))
    floorshadow(im, 412, 806, 560, 30, 160); d = ImageDraw.Draw(im)
    for x in (150, 680):                                                                     # the brass bedstead
        cylinder(im, (x - 8, 430, x + 8, 800), BRASS); d = ImageDraw.Draw(im); sphere(im, (x - 14, 418, x + 14, 444), BRASS_L)
    d = ImageDraw.Draw(im)
    for k in range(5): d.line((150, 470 + k * 30, 150, 470 + k * 30), fill=BRASS + (A,))
    d.rounded_rectangle((180, 560, 400, 610), 20, fill=(240, 236, 226, A))
    d.rectangle((158, 600, 672, 690), fill=(240, 236, 226, A))
    q = [(70, 110, 140), (230, 190, 110), (180, 70, 80), (240, 236, 226)]
    for i, x in enumerate(range(400, 672, 34)):                                               # an art-deco quilt in bands
        d.rectangle((x, 596, x + 34, 720), fill=q[i % 4] + (A,))
    for i in range(6): d.polygon([(420 + i * 44, 720), (442 + i * 44, 680), (464 + i * 44, 720)], fill=(30, 30, 40, A))
    d.rectangle((158, 690, 400, 720), fill=(70, 110, 140, A))
    d.ellipse((610, 380, 690, 420), fill=(60, 40, 70, A)); d.rectangle((630, 360, 670, 396), fill=(60, 40, 70, A)); d.line((620, 400, 690, 404), fill=(220, 190, 120, A), width=4)   # a cloche hat on the bedpost
    # a cathedral radio on a little table
    d.rectangle((700, 640, 800, 660), fill=(96, 64, 40, A)); d.line((720, 660, 716, 800), fill=(84, 56, 36, A), width=6); d.line((780, 660, 784, 800), fill=(84, 56, 36, A), width=6)
    d.pieslice((704, 500, 796, 640), 180, 360, fill=(110, 70, 40, A)); d.rectangle((704, 570, 796, 640), fill=(110, 70, 40, A))
    d.chord((716, 520, 784, 610), 180, 360, fill=(200, 170, 120, A)); d.rectangle((716, 565, 784, 600), fill=(200, 170, 120, A))
    for x in range(722, 782, 8): d.line((x, 530, x, 598), fill=(110, 70, 40, A), width=2)
    sphere(im, (726, 610, 744, 628), (60, 40, 24)); sphere(im, (756, 610, 774, 628), (60, 40, 24))
    return im
def pen_back():                                                                            # the door, a coat stand with her trench coat and a press card in the hat; a travel trunk
    im, d = penwall()
    door(d, 300, 200, 520, 800, wood=(70, 30, 40), plate='THE LANDING')
    floorshadow(im, 660, 806, 160); d = ImageDraw.Draw(im)
    cylinder(im, (652, 170, 666, 800), (84, 56, 36)); d = ImageDraw.Draw(im)
    for a in (-1, 0, 1): d.line((659, 790, 659 + a * 50, 806), fill=(60, 40, 26, A), width=7)
    d.polygon([(626, 200), (690, 200), (712, 600), (604, 600)], fill=(170, 140, 96, A)); d.line((658, 230, 658, 600), fill=(130, 104, 70, A), width=3)    # trench coat
    d.line((612, 380, 704, 384), fill=(130, 104, 70, A), width=8)                                   # its belt
    d.ellipse((616, 146, 702, 172), fill=(60, 56, 54, A)); d.rectangle((630, 110, 688, 160), fill=(70, 66, 62, A)); d.rectangle((630, 140, 688, 150), fill=(30, 30, 30, A))   # a fedora
    d.rectangle((672, 118, 692, 140), fill=(236, 230, 212, A)); d.text((674, 122), 'PRESS', fill=(150, 20, 30, A))
    d.rectangle((80, 680, 250, 790), fill=(120, 80, 50, A), outline=(60, 40, 24, A), width=4); d.line((80, 720, 250, 720), fill=(60, 40, 24, A), width=4)
    for (x, y, c, t) in [(96, 736, (200, 60, 60), 'PARIS'), (160, 744, (60, 110, 160), 'NY'), (200, 696, (220, 180, 80), 'CAIRO')]:
        d.ellipse((x, y, x + 44, y + 30), fill=c + (A,)); d.text((x + 6, y + 9), t, fill=(240, 236, 226, A))
    return im
def pen_left():                                                                            # the window; a bookshelf of detective stories; a gramophone with jazz; a fern; her pearls on a stand
    im, d = penwall()
    d.rectangle((300, 110, 560, 470), fill=(0, 0, 0, 0), outline=(240, 236, 226, A), width=12)
    d.line((430, 110, 430, 470), fill=(240, 236, 226, A), width=8); d.line((300, 290, 560, 290), fill=(240, 236, 226, A), width=6)
    d.rectangle((286, 470, 574, 486), fill=(240, 236, 226, A))
    for x0, w in [(270, 40), (550, 40)]: d.polygon([(x0, 100), (x0 + w, 100), (x0 + w + 4, 520), (x0 - 4, 520)], fill=(200, 120, 130, A))
    # a short bookcase of detective novels and notebooks
    floorshadow(im, 150, 806, 220); d = ImageDraw.Draw(im)
    d.rectangle((50, 520, 250, 796), fill=(96, 64, 40, A), outline=(50, 32, 20, A), width=4)
    rnd = random.Random(31)
    for y in (540, 630, 720):
        x = 60
        while x < 236:
            bw = rnd.randint(9, 15); bh = rnd.randint(50, 72)
            cylinder(im, (x, y + 76 - bh, x + bw, y + 76), rnd.choice([(150, 40, 40), (40, 80, 120), (200, 170, 60), (60, 120, 80), (30, 30, 34)])); x += bw + 1
        d = ImageDraw.Draw(im); d.rectangle((52, y + 76, 248, y + 84), fill=(70, 46, 28, A))
    d.rectangle((70, 470, 140, 520), fill=(236, 230, 212, A)); d.rectangle((74, 474, 136, 516), outline=(60, 40, 24, A), width=2); d.ellipse((92, 482, 116, 506), fill=(120, 110, 100, A))   # a framed photograph
    # a portable gramophone with a jazz record
    d.rectangle((600, 640, 790, 796), fill=(96, 64, 40, A), outline=(50, 32, 20, A), width=3)
    d.rectangle((614, 600, 776, 640), fill=(30, 60, 90, A)); d.ellipse((640, 596, 740, 628), fill=(20, 20, 20, A)); d.ellipse((682, 606, 698, 618), fill=(220, 180, 80, A))
    d.polygon([(614, 600), (776, 600), (760, 480), (630, 480)], fill=(30, 60, 90, A), outline=(20, 40, 60, A))   # its open lid
    # a fern
    for k in range(14):
        a = math.radians(200 + k * 10); d.line((480, 600, 480 + 90 * math.cos(a), 600 + 70 * math.sin(a)), fill=(60, 120, 60, A), width=5)
    d.polygon([(450, 600), (510, 600), (500, 660), (460, 660)], fill=(200, 120, 80, A)); d.rectangle((452, 660, 508, 796), fill=(84, 56, 36, A))
    # pearls on a little stand on the windowsill
    for k in range(14): d.ellipse((380 + 30 * math.cos(k * .45) - 4, 444 + 14 * math.sin(k * .45) - 4, 380 + 30 * math.cos(k * .45) + 4, 444 + 14 * math.sin(k * .45) + 4), fill=(246, 242, 232, A))
    return im
def pen_floor():
    im, d = new(824, 824, (90, 64, 44, A))
    for y in range(0, 824, 34): d.line((0, y, 824, y), fill=(70, 48, 32, A), width=2)
    d.rectangle((230, 280, 594, 544), fill=(40, 60, 80, A), outline=(220, 180, 90, A), width=8)          # a deco rug: navy, gold border, a small sunburst
    d.rectangle((250, 300, 574, 524), outline=(220, 180, 90, A), width=2)
    for k in range(12):
        a = k * math.pi / 6; d.line((412, 412, 412 + 60 * math.cos(a), 412 + 46 * math.sin(a)), fill=(220, 180, 90, A), width=3)
    d.ellipse((396, 398, 428, 426), fill=(220, 180, 90, A))
    return im
def pen_ceiling():
    im, d = new(824, 824, (220, 210, 186, A)); d.ellipse((330, 330, 494, 494), outline=(180, 160, 120, A), width=8)
    for k in range(12): a = k * math.pi / 6; d.line((412, 412, 412 + 82 * math.cos(a), 412 + 82 * math.sin(a)), fill=(180, 160, 120, A), width=3)
    return im

# ---------------- THE OCCULT WING (off the library): the family's esoteric inheritance, studied by a sceptic ----------------
OCC = (30, 22, 30)
GOLD = (196, 160, 80)
def occwall():
    im, d = new(bg=OCC + (A,))
    for x in range(0, W, 82):                                                               # dark red damask with small gold stars
        for y in range(40, 600, 82):
            cx = x + (41 if (y // 82) % 2 else 0); d.polygon([(cx, y - 14), (cx + 4, y - 4), (cx + 14, y), (cx + 4, y + 4), (cx, y + 14), (cx - 4, y + 4), (cx - 14, y), (cx - 4, y - 4)], fill=(70, 30, 40, A))
    d.rectangle((0, 0, W, 20), fill=(14, 10, 14, A)); d.rectangle((0, 600, W, 800), fill=(24, 16, 20, A)); d.rectangle((0, 592, W, 606), fill=(60, 40, 30, A))
    d.rectangle((0, 796, W, H), fill=(10, 8, 10, A))
    return im, d
def hexagram(d, cx, cy, r, col, width=3):
    """the unicursal hexagram, drawn as one line"""
    pts = []
    for k in [0, 4, 2, 5, 1, 3, 0]:
        a = math.radians(-90 + k * 60); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.line([(cx, cy - r), (cx + r * .87, cy + r * .5), (cx - r * .5, cy - r * .2), (cx + r * .5, cy - r * .2), (cx - r * .87, cy + r * .5), (cx, cy - r)], fill=col + (A,), width=width)
    d.ellipse((cx - r * .28, cy - r * .08, cx + r * .28, cy + r * .48), outline=col + (A,), width=width)
def baphomet(im, x0, y0, x1, y1):
    """a framed print after Eliphas Lévi's Baphomet (1856): winged, goat-headed, a torch between the horns, a pentagram on the brow, SOLVE and COAGULA on the arms"""
    d = ImageDraw.Draw(im)
    d.rectangle((x0, y0, x1, y1), fill=(30, 20, 12, A)); d.rectangle((x0 + 10, y0 + 10, x1 - 10, y1 - 10), fill=(226, 214, 186, A))
    cx = (x0 + x1) / 2; top = y0 + 30; INK = (40, 30, 24)
    d.polygon([(cx - 6, top + 8), (cx + 6, top + 8), (cx + 3, top + 30), (cx - 3, top + 30)], fill=INK + (A,)); d.polygon([(cx, top - 10), (cx + 8, top + 8), (cx - 8, top + 8)], fill=(200, 120, 40, A))   # the torch
    for sg in (-1, 1): d.arc((cx + sg * 6 - 40 if sg > 0 else cx - 34, top + 14, cx + 34 if sg > 0 else cx - 6 + 40, top + 70), 180 if sg < 0 else 270, 270 if sg < 0 else 360, fill=INK + (A,), width=5)   # horns
    d.ellipse((cx - 22, top + 34, cx + 22, top + 92), fill=INK + (A,))                                       # the goat's head
    d.polygon([(cx - 10, top + 86), (cx + 10, top + 86), (cx, top + 112)], fill=INK + (A,))                 # beard
    for sg in (-1, 1): d.polygon([(cx + sg * 20, top + 50), (cx + sg * 46, top + 44), (cx + sg * 26, top + 60)], fill=INK + (A,))   # ears
    st = [(cx + 8 * math.cos(math.radians(-90 + k * 144)), top + 50 + 8 * math.sin(math.radians(-90 + k * 144))) for k in range(6)]
    d.line(st, fill=(226, 214, 186, A), width=1)                                                            # pentagram on the brow
    d.polygon([(cx - 28, top + 108), (cx + 28, top + 108), (cx + 34, top + 220), (cx - 34, top + 220)], fill=INK + (A,))   # body
    for sg in (-1, 1):                                                                                      # wings
        d.polygon([(cx + sg * 28, top + 116), (cx + sg * 110, top + 70), (cx + sg * 100, top + 120), (cx + sg * 118, top + 140), (cx + sg * 96, top + 160), (cx + sg * 108, top + 190), (cx + sg * 34, top + 180)], fill=(60, 48, 40, A))
    d.line((cx - 28, top + 120, cx - 60, top + 60), fill=INK + (A,), width=8); d.line((cx + 28, top + 130, cx + 60, top + 200), fill=INK + (A,), width=8)   # one arm up, one down
    d.text((cx - 76, top + 54), 'SOLVE', fill=INK + (A,)); d.text((cx + 40, top + 206), 'COAGULA', fill=INK + (A,))
    d.ellipse((cx - 50, top + 214, cx + 50, top + 250), fill=(60, 48, 40, A))                               # the globe he sits on
    d.text((x0 + 18, y1 - 26), 'after E. Levi, 1856', fill=(90, 70, 50, A))
def occ_front():                                                                           # the altar, Thelemic fashion, under the Baphomet print
    im, d = occwall()
    baphomet(im, 262, 40, 562, 360)
    floorshadow(im, 412, 806, 480, 30, 170); d = ImageDraw.Draw(im)
    d.rectangle((210, 470, 614, 500), fill=(20, 16, 20, A)); d.rectangle((220, 500, 604, 796), fill=(26, 18, 24, A))
    d.polygon([(200, 476), (624, 476), (640, 700), (184, 700)], fill=(14, 12, 16, A))                         # black altar cloth
    hexagram(d, 412, 590, 52, GOLD, 3)                                                                      # embroidered on the cloth
    d.line((184, 700, 640, 700), fill=GOLD + (A,), width=3)
    for x in (250, 574):                                                                                    # two candles
        cylinder(im, (x - 10, 380, x + 10, 470), (236, 228, 206)); d = ImageDraw.Draw(im); d.ellipse((x - 6, 360, x + 6, 384), fill=(255, 200, 90, A))
        glow(im, (x - 70, 300, x + 70, 480), (255, 190, 100), 110, 22); d = ImageDraw.Draw(im)
    d.polygon([(372, 470), (452, 470), (440, 446), (384, 446)], fill=(110, 20, 30, A)); d.text((386, 450), 'LIBER AL', fill=GOLD + (A,))   # the book
    sphere(im, (300, 430, 340, 470), (180, 150, 70)); d = ImageDraw.Draw(im); d.rectangle((314, 466, 326, 472), fill=(180, 150, 70, A))       # a cup
    d.ellipse((480, 448, 540, 470), fill=(190, 160, 80, A)); d.ellipse((490, 452, 530, 466), fill=(120, 100, 50, A))                       # a paten
    d.polygon([(400, 430), (424, 430), (412, 404)], fill=(200, 30, 40, A)); d.rectangle((410, 430, 414, 446), fill=(60, 100, 50, A))       # a rose
    return im
def occ_right():                                                                           # the grimoires; Aunt Celandine's case
    im, d = occwall()
    R3.shelves(im, 40, 70, 500, 560, 41, rows=4); d = ImageDraw.Draw(im)
    d.rectangle((150, 36, 390, 62), fill=(226, 214, 186, A)); d.text((168, 42), 'ESOTERICA  &  OCCULTA', fill=(90, 20, 30, A))
    floorshadow(im, 650, 806, 260); d = ImageDraw.Draw(im)
    d.rectangle((540, 260, 780, 796), fill=(40, 26, 20, A), outline=(20, 12, 8, A), width=4)               # a glass-fronted case: Aunt Celandine's things
    d.rectangle((556, 280, 764, 600), fill=(20, 16, 20, A), outline=(200, 220, 220, A), width=2)
    d.polygon([(570, 420), (640, 360), (650, 372), (584, 430)], fill=(170, 140, 70, A)); d.ellipse((560, 414, 592, 440), fill=(150, 120, 60, A))   # a spirit trumpet
    for k in range(3): d.rectangle((660 + k * 30, 420, 684 + k * 30, 500), fill=[(60, 30, 40), (40, 40, 60), (50, 40, 30)][k] + (A,))      # her notebooks
    d.ellipse((600, 500, 660, 560), outline=(200, 200, 210, A), width=3); d.ellipse((616, 516, 644, 544), fill=(14, 12, 16, A))             # a black scrying mirror
    d.text((574, 296), 'C.', fill=GOLD + (A,)); d.line((574, 314, 600, 314), fill=GOLD + (A,), width=1)
    d.rectangle((556, 610, 764, 780), outline=(20, 12, 8, A), width=3)
    return im
def occ_back():                                                                            # the arch back to the library, a zodiac wheel, an alchemical chart
    im, d = occwall()
    d.rectangle((300, 170, 524, 800), fill=(60, 40, 26, A)); d.pieslice((300, 80, 524, 260), 180, 360, fill=(60, 40, 26, A))
    d.rectangle((316, 186, 508, 800), fill=(46, 30, 24, A)); d.pieslice((316, 96, 508, 276), 180, 360, fill=(46, 30, 24, A))
    glow(im, (330, 300, 500, 800), (255, 200, 130), 60, 30); d = ImageDraw.Draw(im)
    d.rectangle((340, 60, 484, 86), fill=BRASS + (A,)); d.text((370, 66), 'THE LIBRARY', fill=(50, 30, 10, A))
    cx, cy = 150, 300                                                                       # a zodiac wheel
    d.ellipse((cx - 110, cy - 110, cx + 110, cy + 110), fill=(226, 214, 186, A), outline=(60, 40, 24, A), width=4)
    d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), outline=(60, 40, 24, A), width=2)
    for k in range(12):
        a = math.radians(k * 30); d.line((cx + 70 * math.cos(a), cy + 70 * math.sin(a), cx + 110 * math.cos(a), cy + 110 * math.sin(a)), fill=(60, 40, 24, A), width=2)
        b = math.radians(k * 30 + 15); d.ellipse((cx + 90 * math.cos(b) - 4, cy + 90 * math.sin(b) - 4, cx + 90 * math.cos(b) + 4, cy + 90 * math.sin(b) + 4), fill=(120, 30, 40, A))
    d.ellipse((cx - 20, cy - 20, cx + 20, cy + 20), fill=GOLD + (A,))
    x0, y0 = 590, 120                                                                       # an alchemical chart: the tria prima
    d.rectangle((x0, y0, x0 + 200, y0 + 300), fill=(226, 214, 186, A), outline=(60, 40, 24, A), width=4)
    d.polygon([(x0 + 100, y0 + 40), (x0 + 170, y0 + 170), (x0 + 30, y0 + 170)], outline=(120, 30, 40, A), width=3)
    d.ellipse((x0 + 80, y0 + 100, x0 + 120, y0 + 140), outline=(60, 40, 24, A), width=3)
    for (tx, ty, t) in [(x0 + 84, y0 + 18, 'SAL'), (x0 + 150, y0 + 180, 'SULPHUR'), (x0 + 10, y0 + 180, 'MERCURIUS')]: d.text((tx, ty), t, fill=(60, 40, 24, A))
    d.text((x0 + 40, y0 + 250), 'TRIA PRIMA', fill=(120, 30, 40, A))
    return im
def occ_left():                                                                            # the divination table: cards, a pendulum, runes, a teacup, an astrolabe
    im, d = occwall()
    floorshadow(im, 412, 806, 520, 30, 170); d = ImageDraw.Draw(im)
    d.ellipse((150, 520, 674, 610), fill=(50, 30, 34, A), outline=(20, 12, 14, A), width=3)
    cylinder(im, (396, 600, 428, 796), (40, 26, 20)); d = ImageDraw.Draw(im); d.polygon([(330, 796), (494, 796), (412, 760)], fill=(40, 26, 20, A))
    d.ellipse((190, 530, 634, 600), fill=(30, 50, 40, A))                                                  # green baize
    for k, (x, ang) in enumerate([(300, -8), (360, 0), (420, 6)]):                                         # a tarot spread
        d.rectangle((x - 22, 540, x + 22, 584), fill=(236, 228, 206, A), outline=(60, 40, 24, A), width=2); d.rectangle((x - 16, 546, x + 16, 578), outline=(150, 30, 40, A), width=1)
    d.rectangle((460, 548, 500, 586), fill=(60, 20, 40, A), outline=GOLD + (A,), width=2)                  # the deck
    d.line((560, 420, 560, 560), fill=(200, 200, 206, A), width=2); d.polygon([(552, 560), (568, 560), (560, 580)], fill=(150, 200, 220, A))   # a pendulum on a stand
    d.line((530, 420, 590, 420), fill=BRASS_D + (A,), width=4); d.line((560, 420, 560, 600), fill=BRASS_D + (A,), width=2) if False else None
    for (x, y) in [(230, 560), (250, 570), (244, 550)]: d.rounded_rectangle((x, y, x + 14, y + 10), 3, fill=(190, 170, 140, A))   # runes
    d.ellipse((596, 556, 634, 580), fill=(236, 230, 220, A)); d.ellipse((602, 558, 628, 572), fill=(110, 80, 40, A))   # a teacup of leaves
    # an astrolabe and a crystal on the wall shelf above
    d.rectangle((180, 300, 640, 314), fill=(60, 40, 26, A))
    d.ellipse((220, 200, 320, 300), fill=BRASS_D + (A,)); d.ellipse((232, 212, 308, 288), outline=BRASS_L + (A,), width=2)
    for k in range(8): a = math.radians(k * 45); d.line((270, 250, 270 + 36 * math.cos(a), 250 + 36 * math.sin(a)), fill=BRASS_L + (A,), width=1)
    d.polygon([(440, 300), (460, 220), (480, 300)], fill=(180, 160, 210, A)); d.polygon([(460, 220), (470, 300), (480, 300)], fill=(150, 130, 190, A))   # a quartz point
    d.rectangle((520, 230, 620, 300), fill=(226, 214, 186, A)); d.text((530, 250), 'I CHING', fill=(90, 20, 30, A)); d.ellipse((560, 274, 574, 288), fill=BRASS + (A,))
    return im
def occ_floor():
    im, d = new(824, 824, (30, 22, 24, A))
    for y in range(0, 824, 30): d.line((0, y, 824, y), fill=(22, 16, 18, A), width=2)
    d.ellipse((152, 152, 672, 672), outline=(200, 196, 180, A), width=4); d.ellipse((182, 182, 642, 642), outline=(200, 196, 180, A), width=2)   # a chalk circle
    for k in range(5):
        a = math.radians(-90 + k * 72); b = math.radians(-90 + (k + 2) * 72)
        d.line((412 + 230 * math.cos(a), 412 + 230 * math.sin(a), 412 + 230 * math.cos(b), 412 + 230 * math.sin(b)), fill=(200, 196, 180, A), width=2)
    return im
def occ_ceiling():
    im, d = new(824, 824, (18, 16, 30, A)); rnd = random.Random(7)
    for _ in range(80): x, y = rnd.randrange(824), rnd.randrange(824); r = rnd.choice([1, 2, 2, 3]); d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD + (A,))
    return im
def lib_front5():                                                                          # the library's front wall gets an arch: the occult wing
    im = R3.lib_front(); d = ImageDraw.Draw(im)
    d.rectangle((604, 120, 800, 800), fill=(40, 26, 20, A)); d.pieslice((604, 40, 800, 200), 180, 360, fill=(40, 26, 20, A))
    d.rectangle((620, 136, 784, 800), fill=(22, 14, 18, A)); d.pieslice((620, 56, 784, 216), 180, 360, fill=(22, 14, 18, A))
    glow(im, (620, 300, 784, 700), (200, 120, 160), 70, 30); d = ImageDraw.Draw(im)
    hexagram(d, 702, 140, 26, GOLD, 2)
    d.rectangle((614, 196, 790, 222), fill=(226, 214, 186, A)); d.text((634, 202), 'ESOTERICA & OCCULTA', fill=(90, 20, 30, A))
    return im
def parlor_tarot():
    k = 2; w, h = 120 * k, 60 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    S = lambda *v: tuple(int(t * k) for t in v)
    for (x, rot) in [(20, -10), (52, 0), (84, 10)]:
        c = Image.new('RGBA', S(26, 40), (236, 228, 206, 255)); cd = ImageDraw.Draw(c); cd.rectangle(S(2, 2, 24, 38), outline=(150, 30, 40, 255), width=k); cd.ellipse(S(8, 12, 18, 22), outline=(60, 40, 24, 255), width=k)
        c = c.rotate(rot, expand=True); im.alpha_composite(c, (int((x - 13) * k), int(8 * k)))
    d = ImageDraw.Draw(im); d.rectangle(S(100, 14, 118, 46), fill=(60, 20, 40, A), outline=(196, 160, 80, A), width=k)
    save(im, 'parlor-tarot')

# ---------------- GLASSHOUSE, LEFT WALL (redo): real ferns in the Wardian case, potions, shears, an iron table and chair, a tiny spirit stove ----------------
IRON = (34, 34, 38)
def frond(d, x, y, ang, ln, col, curve=.35, rnd=None):
    """a fern frond: a curving stem with paired leaflets that shrink toward the tip, each leaflet a row of tiny lobes"""
    rnd = rnd or random.Random(1); a0 = math.radians(ang); n = 26; pts = []
    for i in range(n + 1):
        t = i / n; a = a0 + curve * t * t
        if i == 0: px, py = x, y
        else: px += math.cos(a) * ln / n; py += math.sin(a) * ln / n
        pts.append((px, py, a))
    d.line([(q[0], q[1]) for q in pts], fill=dk(col, .7) + (A,), width=2)
    for i in range(2, n):
        px, py, a = pts[i]; t = i / n; pl = ln * .26 * (1 - t) ** .8 * (.6 + .4 * math.sin(math.pi * min(1, t * 1.6)))
        for sg in (-1, 1):
            b = a + sg * math.radians(62 - 20 * t); c = lt(col, 1 + .12 * rnd.random()) if sg > 0 else col
            ex, ey = px + pl * math.cos(b), py + pl * math.sin(b)
            for k in range(1, 5):                                                                   # little lobes along each leaflet
                u = k / 5; lx, ly = px + (ex - px) * u, py + (ey - py) * u; r = max(1.2, pl * .16 * (1 - u * .6))
                d.ellipse((lx - r, ly - r, lx + r, ly + r), fill=c + (A,))
            d.line((px, py, ex, ey), fill=c + (A,), width=2)
def fiddlehead(d, x, y, r, col):
    d.line((x, y, x, y - r * 3), fill=col + (A,), width=3)
    d.arc((x - r, y - r * 4, x + r, y - r * 2), 90, 450, fill=col + (A,), width=3); d.ellipse((x - 2, y - r * 3 - 2, x + 2, y - r * 3 + 2), fill=col + (A,))
def wardian(im, x0, y0, x1, y1):
    """a glass fern case on a mahogany base: hipped glass roof, brass ridge finial, ferns crowding inside, a little condensation"""
    d = ImageDraw.Draw(im); mid = (x0 + x1) / 2; roof = y0 - (x1 - x0) * .28
    floorshadow(im, mid, y1 + 4, (x1 - x0) * 1.1, 14, 120); d = ImageDraw.Draw(im)
    d.rectangle((x0 - 8, y1 - 26, x1 + 8, y1), fill=(84, 40, 28, A)); d.rectangle((x0 - 8, y1 - 26, x1 + 8, y1 - 20), fill=(120, 64, 40, A))
    d.rectangle((x0, y0, x1, y1 - 26), fill=(70, 100, 82, 150)); d.polygon([(x0, y0), (mid, roof), (x1, y0)], fill=(90, 120, 104, 130))
    d.rectangle((x0 + 4, y1 - 60, x1 - 4, y1 - 26), fill=(50, 36, 26, A))                            # soil
    rnd = random.Random(12); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for (bx, ang, ln, col) in [(mid - 60, -150, 110, (56, 120, 60)), (mid - 30, -120, 150, (70, 140, 70)), (mid, -95, 170, (60, 130, 64)),
                               (mid + 34, -64, 150, (76, 146, 72)), (mid + 62, -36, 110, (56, 120, 60)), (mid - 10, -80, 120, (90, 156, 84)), (mid + 10, -108, 120, (82, 150, 80))]:
        frond(d, bx, y1 - 56, ang, ln, col, .55 if ang > -90 else -.55, rnd)
    fiddlehead(d, mid - 80, y1 - 58, 7, (100, 150, 80)); fiddlehead(d, mid + 86, y1 - 58, 6, (100, 150, 80))
    m = Image.new('L', im.size, 0); md = ImageDraw.Draw(m); md.rectangle((x0 + 3, y0, x1 - 3, y1 - 26), fill=255); md.polygon([(x0 + 3, y0), (mid, roof + 4), (x1 - 3, y0)], fill=255)
    lay.putalpha(Image.composite(lay.getchannel('A'), Image.new('L', im.size, 0), m)); im.alpha_composite(lay); d = ImageDraw.Draw(im)
    for k in range(14): cx, cy = rnd.randint(x0 + 6, x1 - 6), rnd.randint(y0 + 6, y1 - 70); d.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=(230, 240, 236, 120))   # condensation
    for x in (x0, mid, x1): d.line((x, y0, x, y1 - 26), fill=BRASS_D + (A,), width=4)
    d.line((x0, y0, x1, y0), fill=BRASS_D + (A,), width=4); d.line((x0, y0, mid, roof, x1, y0), fill=BRASS_D + (A,), width=4, joint='curve')
    sphere(im, (mid - 9, roof - 18, mid + 9, roof), BRASS)
def shears(d, x, y):
    """pruning shears lying open: two curved blades, red-wrapped handles, a brass pivot"""
    d.line((x, y, x + 46, y - 10), fill=(120, 30, 30, A), width=8); d.line((x, y + 10, x + 46, y + 2), fill=(120, 30, 30, A), width=8)
    d.polygon([(x + 46, y - 12), (x + 86, y - 26), (x + 80, y - 18), (x + 48, y - 4)], fill=(170, 174, 180, A))
    d.polygon([(x + 46, y + 6), (x + 84, y + 12), (x + 80, y + 4), (x + 48, y - 2)], fill=(150, 154, 160, A))
    d.ellipse((x + 42, y - 8, x + 52, y + 2), fill=BRASS + (A,))
def iron_scroll(d, cx, cy, r, sg, w=3):
    pts = [(cx + sg * r * (1 - t) * math.cos(t * 4.5), cy + r * (1 - t) * math.sin(t * 4.5)) for t in [i / 20 for i in range(21)]]
    d.line(pts, fill=IRON + (A,), width=w)
def iron_table(im, cx, top, foot):
    floorshadow(im, cx, foot + 4, 200, 20, 140); d = ImageDraw.Draw(im)
    d.ellipse((cx - 100, top - 16, cx + 100, top + 16), fill=IRON + (A,)); d.ellipse((cx - 92, top - 12, cx + 92, top + 10), fill=(56, 56, 62, A))
    for k in range(10): a = math.radians(k * 36); d.ellipse((cx + 60 * math.cos(a) - 9, top + 6 * math.sin(a) - 4, cx + 60 * math.cos(a) + 9, top + 6 * math.sin(a) + 4), outline=IRON + (A,), width=2)   # the pierced top
    d.rectangle((cx - 5, top + 14, cx + 5, foot - 30), fill=IRON + (A,))
    for sg in (-1, 1):
        d.line((cx, foot - 40, cx + sg * 70, foot), fill=IRON + (A,), width=6); iron_scroll(d, cx + sg * 72, foot - 10, 12, sg)
        iron_scroll(d, cx + sg * 20, top + 40, 18, sg)
def iron_chair(im, cx, seat, foot, facing=1):
    """a garden chair in black ironwork: scrolled back, round seat, splayed legs"""
    floorshadow(im, cx, foot + 4, 120, 16, 130); d = ImageDraw.Draw(im)
    bx = cx - facing * 40
    d.line((bx, seat, bx - facing * 6, seat - 160), fill=IRON + (A,), width=6); d.line((bx + facing * 70, seat, bx + facing * 64, seat - 160), fill=IRON + (A,), width=6)
    d.arc((bx - facing * 6 - 4 if facing > 0 else bx + facing * 64 - 4, seat - 190, bx + facing * 64 + 4 if facing > 0 else bx - facing * 6 + 4, seat - 130), 180, 360, fill=IRON + (A,), width=6)
    for k in range(3): iron_scroll(d, bx + facing * (14 + k * 20), seat - 70 - (k % 2) * 30, 14, 1 if k % 2 else -1, 3)
    d.ellipse((cx - 56, seat - 12, cx + 56, seat + 12), fill=IRON + (A,)); d.ellipse((cx - 48, seat - 8, cx + 48, seat + 6), fill=(64, 64, 70, A))
    for dx in (-44, -16, 16, 44): d.line((cx + dx * .8, seat + 8, cx + dx * 1.2, foot), fill=IRON + (A,), width=5)
    d.ellipse((cx - 44, seat + 60, cx + 44, seat + 76), outline=IRON + (A,), width=3)
def spirit_stove(im, cx, foot):
    """a tiny brass spirit stove, about the size of a teapot: a round burner, a little blue flame, a pot-stand and a small dented kettle"""
    floorshadow(im, cx, foot + 2, 90, 10, 150); d = ImageDraw.Draw(im)
    glow(im, (cx - 90, foot - 140, cx + 90, foot + 10), (255, 160, 80), 90, 26); d = ImageDraw.Draw(im)
    cylinder(im, (cx - 26, foot - 26, cx + 26, foot), BRASS); d = ImageDraw.Draw(im); d.ellipse((cx - 26, foot - 32, cx + 26, foot - 20), fill=BRASS_L + (A,))
    for k in range(5): a = math.radians(200 + k * 35); d.ellipse((cx + 18 * math.cos(a) - 4, foot - 28 + 4 * math.sin(a) - 6, cx + 18 * math.cos(a) + 4, foot - 28 + 4 * math.sin(a)), fill=(90, 150, 255, A))   # blue flame ring
    for sg in (-1, 1): d.line((cx + sg * 26, foot - 26, cx + sg * 30, foot - 50), fill=(60, 50, 40, A), width=3)
    d.line((cx - 32, foot - 50, cx + 32, foot - 50), fill=(60, 50, 40, A), width=3)
    sphere(im, (cx - 24, foot - 84, cx + 24, foot - 48), (120, 124, 130)); d = ImageDraw.Draw(im)
    d.line((cx + 20, foot - 66, cx + 40, foot - 80), fill=(110, 114, 120, A), width=6); d.arc((cx - 16, foot - 100, cx + 16, foot - 74), 180, 360, fill=(60, 50, 40, A), width=3)
    for k in range(3): d.arc((cx + 34 + k * 4, foot - 120 - k * 14, cx + 52 + k * 4, foot - 96 - k * 14), 90 if k % 2 else 270, 270 if k % 2 else 450, fill=(240, 240, 240, 110), width=2)   # steam
def glass_left5():
    im, d = R3.glasswall(); R3.bench(im, 20, 430)
    wardian(im, 50, 360, 300, 560)
    potions_at(im, [(340, 558, 50), (376, 558, 36), (408, 558, 44)], 51)
    d = ImageDraw.Draw(im); shears(d, 322, 440)                                                     # hmm: shears hang on a nail above the potions
    d.ellipse((364, 430, 372, 438), fill=(40, 40, 40, A))
    # the iron table and chair, where she sits to write up her cuttings
    iron_table(im, 600, 600, 796); d = ImageDraw.Draw(im)
    R3.sphere(im, (560, 530, 620, 590), (222, 214, 196)); d = ImageDraw.Draw(im)                   # the skull planter, kept
    d.ellipse((570, 548, 584, 562), fill=(30, 20, 10, A)); d.ellipse((594, 548, 608, 562), fill=(30, 20, 10, A))
    for a in (220, 250, 290, 320): R3.leaf(d, 590, 534, a, 44, (70, 130, 70), .4)
    for (x, y) in [(576, 500), (600, 492), (610, 508)]: sphere(im, (x - 5, y - 5, x + 5, y + 5), (240, 220, 80))
    d = ImageDraw.Draw(im)
    for i, c in enumerate([(200, 170, 120), (180, 140, 160)]): d.rectangle((630 + i * 34, 572 - i * 4, 660 + i * 34, 596 - i * 4), fill=c + (A,), outline=(90, 70, 50, A))   # seed packets
    d.rectangle((660, 586, 690, 592), fill=(90, 60, 36, A)); d.polygon([(690, 582), (716, 589), (690, 596)], fill=(160, 160, 166, A))    # trowel
    iron_chair(im, 470, 640, 796, 1)
    spirit_stove(im, 760, 796)
    return im

if __name__ == '__main__':
    save(priv_front5(), 'private-front'); save(priv_right5(), 'private-right'); save(priv_back5(), 'private-back'); save(priv_left5(), 'private-left')
    save(tun_right5(), 'tunnels-right')
    save(land_back5(), 'land-back'); save(attic_back5(), 'attic-back'); save(land_right5(), 'land-right')
    save(wing_front(), 'wing-front'); save(wing_side(), 'wing-left'); save(wing_side(), 'wing-right'); save(wing_back(), 'wing-back')
    import shutil
    for n in ('floor', 'ceiling'): shutil.copy(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'rooms', 'land-' + n + '.png'), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'rooms', 'wing-' + n + '.png'))
    save(pen_front(), 'penelope-front'); save(pen_right(), 'penelope-right'); save(pen_back(), 'penelope-back'); save(pen_left(), 'penelope-left'); save(pen_floor(), 'penelope-floor'); save(pen_ceiling(), 'penelope-ceiling')
    save(occ_front(), 'occult-front'); save(occ_right(), 'occult-right'); save(occ_back(), 'occult-back'); save(occ_left(), 'occult-left'); save(occ_floor(), 'occult-floor'); save(occ_ceiling(), 'occult-ceiling')
    save(lib_front5(), 'library-front'); parlor_tarot()
    save(glass_left5(), 'glass-left')
    R2.FLAT['occult'] = OCC
    R2.FLAT['penelope'] = PEN
    R2.FLAT['wing'] = R2.FLAT.get('land', (40, 32, 38)); R2.flatten_all()
