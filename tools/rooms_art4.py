# 11 Dec 2026, afternoon: Atticus's tunnels done properly, from Marie's own notes (Info 1, the notebook):
# his workshop under the cellar, the furnace, the long bench with its retorts, the Charles coming through the brick at high tide,
# his father's cane, notes to himself against forgetting, THE ANIMUS chalked on the wall, the tally of times he came back,
# and the bricked-up way through to the receiving vault (opens with Ep 8, 27 Dec).
# Run AFTER rooms_art.py, rooms_art2.py, rooms_art3.py:  python3 tools/rooms_art4.py
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
import rooms_art2 as R2
from rooms_art3 import sphere, cylinder, vshade, floorshadow, dk, lt
from PIL import Image, ImageDraw, ImageFont
CHALKF = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf', 24)
CHALKB = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf', 32)

CHALK = (214, 210, 196)
def tunwall():
    im, d = new(bg=(30, 26, 24, A)); d = brick(im, d, 91)
    # the Charles comes through at high tide: a damp band low on every wall, a pale tide line, green at the edge
    vshade(im, (0, 690, W, 800), (34, 40, 38), .9, .6); d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    pts = [(x, 690 + 8 * math.sin(x / 40) + rnd.randint(-3, 3)) for x in range(0, W + 1, 12)]
    d.line(pts, fill=(150, 150, 130, A), width=3); d.line([(x, y + 5) for (x, y) in pts], fill=(60, 90, 60, A), width=3)
    return im, d
def tun_front3():                                                                           # the furnace, the tunnel on into the dark, the bricked-up vault
    im, d = tunwall()
    # the tunnel, narrower, in the middle
    for k in range(6):
        t = k / 6; m = 270 + t * 90
        d.arc((m, 180 + t * 160, W - m, 980 - t * 200), 180, 360, fill=(int(60 - 40 * t), int(50 - 34 * t), int(44 - 30 * t), A), width=int(30 - 18 * t))
    d.rectangle((290, 360, 534, 800), fill=(10, 8, 8, A)); d.ellipse((290, 200, 534, 520), fill=(10, 8, 8, A))
    d.ellipse((370, 380, 454, 560), fill=(4, 4, 6, A)); glow(im, (380, 420, 444, 520), (120, 170, 120), 40, 26)
    d = ImageDraw.Draw(im); d.line((412, 200, 412, 250), fill=IRON_D + (A,), width=3); d.rectangle((398, 250, 426, 290), fill=(250, 210, 130, A), outline=IRON_D + (A,), width=3)
    glow(im, (350, 200, 474, 340), (255, 200, 120), 90, 22)
    # the furnace, left
    d = ImageDraw.Draw(im); floorshadow(im, 150, 800, 260, 30, 170); d = ImageDraw.Draw(im)
    d.rectangle((40, 300, 260, 800), fill=(70, 40, 30, A))
    for y in range(300, 800, 26):
        for x in range(40 if (y // 26) % 2 == 0 else 26, 260, 52): d.rectangle((max(x, 40) + 2, y + 2, min(x + 50, 258), y + 24), fill=random.Random(x * y).choice([(110, 56, 40), (96, 48, 36), (120, 64, 44)]) + (A,))
    d.rectangle((70, 560, 230, 720), fill=IRON_D + (A,)); d.rectangle((84, 574, 216, 706), fill=(40, 14, 8, A))
    for k in range(5): d.ellipse((96 + k * 4, 620 - k * 14, 204 - k * 4, 706 - k * 6), fill=(min(255, 200 + k * 12), 80 + k * 30, 20 + k * 6, A))
    glow(im, (40, 520, 300, 800), (255, 120, 40), 120, 30); d = ImageDraw.Draw(im)
    d.rectangle((66, 540, 234, 560), fill=IRON + (A,)); cylinder(im, (130, 40, 170, 300), (60, 56, 54)); d = ImageDraw.Draw(im)
    for x in range(96, 210, 16): d.line((x, 574, x, 706), fill=IRON_D + (A,), width=4)
    # the bricked-up arch on the right: new mortar, a chalk mark
    d.rectangle((560, 230, 800, 800), fill=(24, 20, 18, A)); d.pieslice((560, 150, 800, 330), 180, 360, fill=(24, 20, 18, A))
    rnd = random.Random(14)
    for y in range(240, 800, 24):
        for x in range(570 if (y // 24) % 2 == 0 else 548, 792, 46):
            if y < 260 and (x < 600 or x > 760): continue
            d.rectangle((max(x, 572) + 2, y + 2, min(x + 44, 788), y + 22), fill=rnd.choice([(124, 70, 50), (136, 80, 56), (116, 64, 46)]) + (A,))
    for y in range(240, 800, 24): d.line((572, y, 788, y), fill=(190, 184, 170, A), width=2)          # pale new mortar
    d.text((606, 400), 'VAULT', font=CHALKB, fill=CHALK + (A,)); d.text((600, 440), 'not till', font=CHALKF, fill=CHALK + (A,)); d.text((600, 470), 'the thaw', font=CHALKF, fill=CHALK + (A,))
    d.line((598, 504, 720, 504), fill=CHALK + (A,), width=2)
    return im
def tun_right3():                                                                           # the long bench: retorts, the straps, letters, the candle
    im, d = tunwall(); floorshadow(im, 412, 800, 700, 30, 160); d = ImageDraw.Draw(im)
    d.rectangle((60, 540, 764, 570), fill=OAK + (A,), outline=OAK_D + (A,), width=3); d.line((60, 542, 764, 542), fill=OAK_L + (A,), width=3)
    for lx in (80, 400, 724): d.rectangle((lx, 570, lx + 22, 800), fill=OAK_D + (A,))
    for x in (250, 560):                                                                    # leather straps hanging off the bench
        d.rectangle((x, 540, x + 22, 640), fill=(80, 46, 26, A)); d.rectangle((x - 4, 600, x + 26, 614), fill=BRASS_D + (A,))
    # retorts and an alembic over a spirit lamp
    sphere(im, (110, 430, 200, 520), (150, 190, 170), spec=.9); d = ImageDraw.Draw(im)
    d.polygon([(184, 452), (290, 410), (296, 420), (194, 470)], fill=(150, 190, 170, A))
    d.rectangle((140, 520, 170, 540), fill=BRASS_D + (A,)); glow(im, (120, 500, 190, 560), (120, 160, 255), 60, 10)
    sphere(im, (300, 380, 360, 440), (190, 160, 90), spec=.9); d = ImageDraw.Draw(im)
    cylinder(im, (318, 440, 342, 540), (170, 190, 180)); d = ImageDraw.Draw(im)
    for i, (x, c) in enumerate([(380, (120, 40, 40)), (412, (60, 110, 70)), (444, (190, 150, 60)), (476, (60, 70, 120))]):
        cylinder(im, (x, 470, x + 24, 540), c); d = ImageDraw.Draw(im); d.rectangle((x + 6, 456, x + 18, 470), fill=(120, 90, 60, A))
    # letters, and his letter to Petunia with a seal
    rnd = random.Random(92)
    for _ in range(6):
        x, y = rnd.randint(520, 640), rnd.randint(500, 520); d.polygon([(x, y), (x + 60, y + rnd.randint(-6, 6)), (x + 62, y + 26), (x + 2, y + 28)], fill=(226, 216, 190, A), outline=(160, 140, 110, A))
    d.polygon([(560, 496), (640, 492), (642, 532), (562, 536)], fill=(240, 232, 210, A), outline=(160, 140, 110, A)); sphere(im, (592, 504, 612, 524), (120, 20, 30)); d = ImageDraw.Draw(im)
    d.text((566, 498), 'P.', fill=(60, 40, 30, A))
    cylinder(im, (690, 460, 714, 540), (236, 228, 206)); d = ImageDraw.Draw(im); d.ellipse((696, 440, 708, 462), fill=(255, 200, 90, A)); glow(im, (630, 380, 770, 540), (255, 200, 120), 90, 22)
    # the tools on a rail over the bench, and the sign
    d = ImageDraw.Draw(im); d.rectangle((140, 230, 680, 248), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    for x in range(160, 660, 40): d.line((x, 248, x + 6, 326), fill=(170, 170, 176, A), width=4)
    d.rectangle((300, 140, 540, 196), fill=(232, 222, 196, A)); d.text((330, 160), 'A. N.  -  WORKSHOP', fill=(60, 30, 20, A))
    return im
def tun_back3():                                                                            # the steps up, the cane, the Animus wall, the notes against forgetting
    im, d = tunwall()
    d.rectangle((300, 160, 524, 800), fill=(14, 10, 8, A))
    for i in range(8): d.rectangle((320 + i * 4, 760 - i * 70, 504 - i * 4, 780 - i * 70), fill=(110, 104, 96, A)); d.line((320 + i * 4, 760 - i * 70, 504 - i * 4, 760 - i * 70), fill=(150, 146, 136, A), width=3)
    d.rectangle((260, 120, 564, 160), fill=(70, 66, 62, A)); d.text((350, 132), 'UP TO THE LAB', fill=(200, 196, 180, A))
    # his father's cane, leaning by the steps
    d.line((540, 790, 600, 470), fill=(40, 24, 16, A), width=10); sphere(im, (588, 450, 616, 478), BRASS); d = ImageDraw.Draw(im)
    # THE ANIMUS, chalked on the brick, the older guesses crossed out
    d.text((50, 196), 'THE ANIMUS', font=CHALKB, fill=CHALK + (A,)); d.line((48, 236, 250, 236), fill=CHALK + (A,), width=2)
    for i, w in enumerate(['the soul', 'memory', 'the will', 'the name']):
        y = 246 + i * 30; d.text((60, y), w, font=CHALKF, fill=(176, 172, 156, A)); tw = d.textlength(w, font=CHALKF); d.line((56, y + 17, 64 + tw, y + 13), fill=CHALK + (A,), width=3)
    d.text((60, 370), 'Is this what remains', font=CHALKF, fill=CHALK + (A,)); d.text((60, 400), 'once we’re gone?', font=CHALKF, fill=CHALK + (A,))
    # the tally of times he came back, scratched in
    for g in range(7):
        x0 = 60 + (g % 4) * 52; y0 = 470 + (g // 4) * 56
        for k in range(4): d.line((x0 + k * 9, y0, x0 + k * 9, y0 + 36), fill=CHALK + (A,), width=2)
        if g < 6: d.line((x0 - 4, y0 + 30, x0 + 32, y0 + 6), fill=CHALK + (A,), width=2)
    # notes to himself, pinned up on the right
    rnd = random.Random(70)
    for i in range(11):
        x, y = 610 + (i % 3) * 64 + rnd.randint(-6, 6), 190 + (i // 3) * 92 + rnd.randint(-8, 8)
        a = rnd.uniform(-.12, .12); w, h = 56, 64
        pts = [(x + w * math.cos(a) * u - h * math.sin(a) * v, y + w * math.sin(a) * u + h * math.cos(a) * v) for (u, v) in ((0, 0), (1, 0), (1, 1), (0, 1))]
        d.polygon(pts, fill=rnd.choice([(232, 222, 196), (220, 210, 180), (240, 232, 214)]) + (A,), outline=(150, 130, 100, A))
        for k in range(3): d.line((x + 8, y + 18 + k * 12, x + 46, y + 18 + k * 12 + rnd.randint(-2, 2)), fill=(90, 70, 50, A), width=1)
        d.ellipse((x + 24, y + 2, x + 32, y + 10), fill=(140, 30, 30, A))
    return im
def tun_left3():                                                                            # the cot, a coat rack with his coat and top hat, the trunk; the drip
    im, d = tunwall()
    # the narrow cot
    floorshadow(im, 270, 800, 420, 24, 150); d = ImageDraw.Draw(im)
    d.rectangle((80, 620, 460, 680), fill=(120, 110, 90, A), outline=(60, 50, 40, A), width=3); d.rectangle((70, 680, 470, 700), fill=OAK_D + (A,))
    vshade(im, (84, 624, 456, 676), (130, 118, 96), 1.15, .8); d = ImageDraw.Draw(im)
    for lx in (90, 440): d.rectangle((lx, 700, lx + 14, 790), fill=OAK_D + (A,))
    d.rounded_rectangle((90, 600, 180, 640), 14, fill=(200, 194, 176, A))
    d.polygon([(250, 626), (420, 622), (430, 676), (240, 680)], fill=(60, 40, 50, A))                 # a folded blanket
    # his coat rack (Marie, 11 Dec): a bentwood stand, his long black coat, the top hat on the top hook, a muffler
    floorshadow(im, 580, 806, 170, 26, 160); d = ImageDraw.Draw(im)
    for a_ in (-1, 0, 1): d.line((580, 790, 580 + a_ * 58, 808), fill=OAK_D + (A,), width=8)
    cylinder(im, (572, 170, 588, 796), OAK); d = ImageDraw.Draw(im)
    sphere(im, (568, 150, 592, 174), OAK_L); d = ImageDraw.Draw(im)
    for (x1, y1) in [(536, 186), (624, 186), (546, 220), (614, 220)]: d.line((580, 200, x1, y1), fill=OAK_D + (A,), width=6)
    d.polygon([(528, 196), (566, 196), (586, 640), (500, 640)], fill=(26, 24, 30, A))                 # the frock coat
    d.polygon([(528, 196), (546, 196), (540, 330), (520, 330)], fill=(40, 38, 46, A))                 # its lapel
    for y in (300, 360, 420): sphere(im, (544, y, 552, y + 8), BRASS_D); d = ImageDraw.Draw(im)
    d.line((520, 200, 516, 640), fill=(14, 12, 16, A), width=2)
    d.polygon([(600, 200), (628, 196), (640, 380), (612, 384)], fill=(110, 30, 40, A))                 # a muffler, wine red
    for x in range(614, 640, 5): d.line((x, 380, x + 1, 396), fill=(110, 30, 40, A), width=2)
    d.rectangle((554, 84, 610, 160), fill=(20, 18, 24, A)); d.ellipse((540, 150, 624, 170), fill=(18, 16, 22, A))   # the top hat, on the top of the stand
    d.rectangle((554, 138, 610, 148), fill=(90, 30, 40, A)); d.line((556, 86, 556, 156), fill=(50, 48, 56, A), width=3); d.ellipse((554, 78, 610, 92), fill=(30, 28, 34, A))
    # the trunk, moved along to make room
    floorshadow(im, 735, 800, 160); d = ImageDraw.Draw(im)
    d.rectangle((660, 680, 810, 790), fill=(60, 44, 30, A), outline=(30, 20, 12, A), width=4); d.line((660, 712, 810, 712), fill=BRASS_D + (A,), width=6)
    d.text((718, 742), 'A. N.', fill=BRASS_L + (A,))
    # the drip and its puddle
    d.ellipse((300, 776, 430, 800), fill=(50, 66, 66, A)); d.ellipse((330, 780, 400, 794), fill=(80, 100, 100, A))
    d.line((366, 0, 366, 40), fill=(90, 110, 110, A), width=3); d.ellipse((360, 40, 372, 54), fill=(120, 150, 150, A))
    return im

# ---------------- stairs you could actually climb: an oblique view, so every step shows its tread, its riser and the stringer ----------------
def stair_flight(w, h, xb, yb, xt, yt, n, depth=(46, -26), tread=(150, 104, 66), riser=(96, 62, 38), side=(70, 44, 26), runner=None, rail=True, rail_col=(54, 32, 18)):
    """a flight rising from (xb, yb) at the bottom to (xt, yt) at the top, left to right, drawn on a transparent w x h layer"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    run = (xt - xb) / n; rise = (yb - yt) / n; dx, dy = depth
    pts_edge = []
    for i in range(n):
        x = xb + i * run; y = yb - i * rise
        # riser i: the vertical face, going back into the wall
        d.polygon([(x, y), (x, y - rise), (x + dx, y - rise + dy), (x + dx, y + dy)], fill=riser + (A,))
        if runner: d.polygon([(x, y - rise * .02), (x, y - rise), (x + dx * .8, y - rise + dy * .8), (x + dx * .8, y + dy * .8)], fill=dk(runner, .8) + (A,)) if False else None
        # tread i: the top, the lightest face
        d.polygon([(x, y - rise), (x + run, y - rise), (x + run + dx, y - rise + dy), (x + dx, y - rise + dy)], fill=tread + (A,))
        if runner:
            a, b = .18, .82
            d.polygon([(x + dx * a, y - rise + dy * a), (x + run + dx * a, y - rise + dy * a), (x + run + dx * b, y - rise + dy * b), (x + dx * b, y - rise + dy * b)], fill=runner + (A,))
            d.polygon([(x + dx * a, y + dy * a), (x + dx * a, y - rise + dy * a), (x + dx * b, y - rise + dy * b), (x + dx * b, y + dy * b)], fill=dk(runner, .78) + (A,))
            d.line([(x + dx * a - 2, y - rise + dy * a), (x + dx * b + 2, y - rise + dy * b)], fill=(226, 190, 110, A), width=3)   # stair rod
        d.line([(x, y - rise), (x + run, y - rise)], fill=lt(tread, 1.25) + (A,), width=3)          # the nosing catches the light
        pts_edge += [(x, y), (x, y - rise)]
    pts_edge.append((xt, yt))
    # the near stringer: a solid board under the steps, so the flight looks like it could carry you
    th = max(18, rise * 1.1)
    d.polygon(pts_edge + [(xt, yt + th), (xb + 2, yb + th)], fill=side + (A,))
    d.line(pts_edge, fill=dk(side, .6) + (A,), width=3)
    d.line([(xb, yb + th), (xt, yt + th)], fill=lt(side, 1.3) + (A,), width=4)
    for i in range(1, n, 2):                                                                        # panel lines on the stringer
        x = xb + i * run; d.line([(x, yb - i * rise + 4), (x, yb - i * rise + th - 6)], fill=dk(side, .75) + (A,), width=2)
    if rail:                                                                                        # balusters on every tread, a handrail along the slope
        top = []
        for i in range(n):
            x = xb + i * run + run * .5; y = yb - (i + 1) * rise
            hgt = rise * 3.2 if rise > 20 else 70
            d.line([(x, y), (x, y - hgt)], fill=rail_col + (A,), width=5); top.append((x, y - hgt))
        d.line([(xb, top[0][1] + rise * .5)] + top + [(xt + 10, top[-1][1] - rise * .5)], fill=dk(rail_col, .8) + (A,), width=12)
        d.line([(xb, top[0][1] + rise * .5 - 4)] + [(x, y - 4) for (x, y) in top] + [(xt + 10, top[-1][1] - rise * .5 - 4)], fill=lt(rail_col, 1.6) + (A,), width=3)
        sphere(im, (xb - 16, top[0][1] + rise * .5 - 26, xb + 16, top[0][1] + rise * .5 + 6), lt(rail_col, 1.3)); d = ImageDraw.Draw(im)
    return im

def land_back4():
    im, d = R2.landwall()
    # the stairwell, left: across the gap you see the flight going down along the far wall, past the banister on your side
    d.rectangle((40, 300, 490, 800), fill=(18, 12, 10, A))
    vshade(im, (40, 300, 490, 800), (60, 40, 46), .9, .4); d = ImageDraw.Draw(im)
    glow(im, (40, 640, 260, 860), (255, 200, 130), 90, 30); d = ImageDraw.Draw(im)
    fl = stair_flight(W, H, 20, 930, 470, 600, 9, depth=(60, -30), tread=(150, 104, 66), riser=(92, 58, 36), side=(66, 40, 24), runner=(120, 36, 60), rail=False)
    mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).rectangle((40, 300, 490, 800), fill=255)
    im.paste(fl, (0, 0), Image.composite(fl.getchannel('A'), Image.new('L', (W, H), 0), mask)); d = ImageDraw.Draw(im)
    d.rectangle((40, 300, 60, 800), fill=WOOD + (A,)); d.rectangle((470, 300, 490, 800), fill=WOOD + (A,))
    # your side: the landing's banister, close, along the edge of the well
    # the banister runs only part way: it stops at a newel post, and the gap beyond it is the top of the stairs (Marie: it blocked the way)
    for x in range(56, 270, 34): cylinder(im, (x, 600, x + 14, 800), WOOD_D)
    d = ImageDraw.Draw(im); cylinder(im, (36, 580, 290, 604), WOOD_L, horizontal=True)
    cylinder(im, (20, 560, 64, 800), WOOD); sphere(im, (12, 530, 72, 584), WOOD_L)
    cylinder(im, (272, 560, 314, 800), WOOD); sphere(im, (264, 530, 322, 584), WOOD_L)
    # through the gap, the landing floor runs on to the head of the stairs, with the runner leading onto them
    d = ImageDraw.Draw(im)
    d.polygon([(316, 800), (490, 800), (490, 598), (404, 598)], fill=(86, 58, 38, A))
    for k in range(1, 8): y = 800 - k * 28; d.line((316 + (404 - 316) * (800 - y) / 202, y, 490, y), fill=(66, 44, 28, A), width=2)
    d.polygon([(372, 800), (452, 800), (462, 600), (430, 600)], fill=(120, 36, 60, A))
    # the attic stair, right: steep and narrow, a rail on the open side, a hatch at the top
    d = ImageDraw.Draw(im); d.rectangle((520, 0, 800, 800), fill=(26, 20, 22, A))
    vshade(im, (520, 0, 800, 800), (50, 40, 44), .6, 1.0); d = ImageDraw.Draw(im)
    at = stair_flight(W, H, 540, 800, 770, 70, 12, depth=(26, -16), tread=(150, 108, 70), riser=(96, 64, 40), side=(70, 46, 28), rail=True, rail_col=(60, 38, 22))
    im.alpha_composite(at); d = ImageDraw.Draw(im)
    d.rectangle((600, 0, 800, 40), fill=(10, 8, 6, A)); d.rectangle((596, 36, 804, 48), fill=(70, 50, 34, A))
    glow(im, (620, -40, 800, 70), (180, 190, 210), 60, 20); d = ImageDraw.Draw(im)
    d.rectangle((560, 120, 700, 148), fill=(226, 214, 186, A)); d.text((588, 128), 'THE ATTIC', fill=(60, 30, 20, A))
    return im

if __name__ == '__main__':
    save(land_back4(), 'land-back')
    save(tun_front3(), 'tunnels-front'); save(tun_right3(), 'tunnels-right'); save(tun_back3(), 'tunnels-back'); save(tun_left3(), 'tunnels-left')
    R2.flatten_all()
