# The rest of the house (11 Dec 2026): outside the front door, the landing, the music room, the map room,
# the attic (season museum), Atticus's tunnels. Plus the hall's and the lab's new doors. Writes assets/rooms/.
# Uses the helpers and palette in tools/rooms_art.py. Run: python3 tools/rooms_art2.py
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa: F401,F403  (W, H, A, colours, new, save, shadow, glow, hallwall, labwall, brick ...)
from PIL import Image, ImageDraw, ImageFilter

def door(d, x0, y0, x1, y1, wood=OAK, plate=None, knob=True, glass=False):
    d.rectangle((x0 - 14, y0 - 14, x1 + 14, y1), fill=OAK_D + (A,))
    d.rectangle((x0, y0, x1, y1), fill=wood + (A,), outline=OAK_D + (A,), width=5)
    w, h = x1 - x0, y1 - y0
    if glass: d.rectangle((x0 + w * .16, y0 + h * .06, x1 - w * .16, y0 + h * .4), fill=(150, 160, 160, A), outline=OAK_D + (A,), width=4)
    else: d.rectangle((x0 + w * .14, y0 + h * .05, x1 - w * .14, y0 + h * .42), outline=OAK_D + (A,), width=4)
    d.rectangle((x0 + w * .14, y0 + h * .5, x1 - w * .14, y1 - h * .05), outline=OAK_D + (A,), width=4)
    if knob: d.ellipse((x1 - w * .2 - 8, y0 + h * .46 - 8, x1 - w * .2 + 8, y0 + h * .46 + 8), fill=BRASS + (A,))
    if plate:
        d.rectangle((x0 + w * .22, y0 - 40, x1 - w * .22, y0 - 18), fill=BRASS + (A,))
        d.text((x0 + w * .22 + 8, y0 - 36), plate, fill=(50, 30, 10, A))

# ---------------- the hall's new doors: music room (right wall, left), map room (right wall, right); the book moves ----------------
def hall_right2():
    im, d = hallwall()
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
    door(d, 60, 200, 236, 796, plate='MUSIC ROOM')
    door(d, 680, 200, 810, 796, plate='MAPS')
    return im
def hall_front2():
    im = hall_front(); d = ImageDraw.Draw(im)
    # cover the umbrella stand with wainscot, then the visitors' book on its stand
    d.rectangle((600, RAIL + 8, 720, 790), fill=OAK + (A,)); d.rectangle((600, RAIL - 8, 720, RAIL + 8), fill=OAK_L + (A,))
    d.rectangle((594, 470, 720, RAIL - 8), fill=(84, 22, 26, A))
    rnd = random.Random(31)
    for y in range(0, RAIL, 60):
        for x in range(0 if (y // 60) % 2 == 0 else 34, W, 68):
            if 594 <= x <= 720 and y + 42 >= 470:
                d.polygon([(x, y + 14), (x + 8, y + 28), (x, y + 42), (x - 8, y + 28)], fill=(150, 104, 50, A)); d.ellipse((x - 3, y + 6, x + 3, y + 12), fill=(150, 104, 50, A))
    d.rectangle((600, 778, 720, 790), fill=OAK_D + (A,))
    d.rectangle((652, 600, 668, 796), fill=OAK_D + (A,)); d.rectangle((618, 780, 702, 796), fill=OAK_D + (A,))
    d.polygon([(596, 560), (724, 560), (710, 604), (610, 604)], fill=OAK + (A,), outline=OAK_D + (A,))
    d.polygon([(604, 540), (660, 548), (660, 590), (612, 584)], fill=(236, 228, 206, A)); d.polygon([(660, 548), (716, 540), (708, 584), (660, 590)], fill=(226, 218, 196, A))
    for y in range(556, 584, 7): d.line((618, y, 654, y + 1), fill=(130, 110, 90, A)); d.line((666, y + 1, 704, y), fill=(130, 110, 90, A))
    d.line((700, 540, 730, 500), fill=(240, 236, 226, A), width=3)                                   # a quill
    return im

# ---------------- OUTSIDE: the front steps of Pickman House, at night ----------------
def street_base(sky_top=0, sky_bot=360):
    im, d = new(bg=(0, 0, 0, 0))
    d.rectangle((0, sky_bot, W, H), fill=(40, 30, 34, A))
    return im, d
def rowhouses(im, d, seed, y_base=640, top=200):
    rnd = random.Random(seed); x = -20
    while x < W:
        w = rnd.randint(150, 220); h = rnd.randint(300, 420); c = rnd.choice([(96, 46, 36), (84, 40, 34), (104, 56, 42), (70, 40, 36)])
        y0 = y_base - h
        d.rectangle((x, y0, x + w, y_base), fill=c + (A,), outline=(40, 20, 16, A))
        d.rectangle((x, y0 - 14, x + w, y0), fill=(40, 30, 30, A))
        for r in range(3):
            for k in range(3):
                wx = x + 20 + k * (w - 40) / 3; wy = y0 + 30 + r * 90
                if wy + 60 > y_base - 90: continue
                lit = rnd.random() < .3
                d.rectangle((wx, wy, wx + 30, wy + 56), fill=((240, 196, 110) if lit else (24, 26, 40)) + (A,), outline=(220, 210, 190, A), width=2)
        dx = x + w // 2 - 22; d.rectangle((dx, y_base - 90, dx + 44, y_base), fill=(20, 16, 14, A)); d.rectangle((dx - 10, y_base - 4, dx + 54, y_base + 6), fill=(120, 116, 110, A))
        x += w + 4
    return d
def out_front():
    im, d = street_base(); d = rowhouses(im, d, 61)
    # cobbles and the far kerb
    d.rectangle((0, 640, W, H), fill=(52, 50, 52, A))
    rnd = random.Random(62)
    for y in range(650, H, 14):
        for x in range(-((y // 14) % 2) * 12, W, 24): d.ellipse((x, y, x + 22, y + 12), fill=rnd.choice([(70, 68, 70), (62, 60, 62), (78, 74, 74)]) + (A,))
    d.rectangle((0, 636, W, 648), fill=(110, 106, 100, A))
    # the gas lamp at the kerb
    d.rectangle((640, 300, 652, 800), fill=(24, 24, 26, A)); d.rectangle((630, 780, 662, 800), fill=(24, 24, 26, A))
    d.polygon([(616, 230), (676, 230), (666, 300), (626, 300)], fill=(250, 220, 150, A), outline=(24, 24, 26, A))
    d.polygon([(610, 230), (682, 230), (646, 206)], fill=(24, 24, 26, A))
    glow(im, (520, 120, 780, 420), (255, 210, 130), 110, 40); glow(im, (560, 720, 760, 820), (255, 210, 130), 60, 30)
    return im
def out_side(seed):
    im, d = street_base(); d = rowhouses(im, d, seed)
    d.rectangle((0, 640, W, H), fill=(80, 54, 46, A))                                         # brick pavement
    for y in range(640, H, 18):
        for x in range(-((y // 18) % 2) * 20, W, 40): d.rectangle((x + 1, y + 1, x + 39, y + 17), fill=(110, 70, 56, A))
    for x in range(0, W, 32): d.line((x, 520, x, 640), fill=(20, 20, 22, A), width=4)            # iron railings
    d.line((0, 520, W, 520), fill=(20, 20, 22, A), width=6); d.line((0, 600, W, 600), fill=(20, 20, 22, A), width=4)
    for x in range(0, W, 32): d.polygon([(x - 6, 524), (x, 508), (x + 6, 524)], fill=(20, 20, 22, A))
    return im
def out_back():
    # the front of Pickman House: brownstone, the stoop, the door with its fanlight, the sign
    im, d = new(bg=(110, 66, 50, A))
    rnd = random.Random(63)
    for y in range(0, 700, 34):
        d.line((0, y, W, y), fill=(92, 54, 40, A), width=2)
        for x in range((y // 34) % 2 * 40, W, 80): d.line((x, y, x, y + 34), fill=(92, 54, 40, A), width=2)
    for wx in (40, 640):                                                                       # parlor-floor windows
        d.rectangle((wx, 120, wx + 150, 420), fill=(30, 22, 30, A), outline=(220, 210, 190, A), width=8)
        d.line((wx + 75, 120, wx + 75, 420), fill=(220, 210, 190, A), width=5); d.line((wx, 270, wx + 150, 270), fill=(220, 210, 190, A), width=5)
        d.rectangle((wx - 14, 100, wx + 164, 120), fill=(220, 210, 190, A))
    glow(im, (640, 130, 790, 410), (255, 190, 110), 70, 18); d = ImageDraw.Draw(im)
    d.rectangle((48, 128, 182, 412), fill=(22, 18, 26, A)); d.line((115, 128, 115, 412), fill=(220, 210, 190, A), width=5); d.line((48, 270, 182, 270), fill=(220, 210, 190, A), width=5)
    # the door and fanlight at the top of the stoop
    d.rectangle((280, 80, 544, 600), fill=(60, 36, 28, A))
    d.pieslice((300, 60, 524, 230), 180, 360, fill=(40, 60, 90, A), outline=(220, 210, 190, A), width=8)
    door(d, 316, 150, 508, 600, wood=(26, 22, 24))
    d.rectangle((388, 300, 436, 312), fill=BRASS + (A,)); d.ellipse((396, 230, 428, 262), outline=BRASS + (A,), width=5)   # letter slot, knocker
    d.text((380, 120), '13', fill=BRASS_L + (A,))
    # the stoop
    for i in range(6):
        y = 600 + i * 36; hw = 150 + i * 30
        d.rectangle((412 - hw, y, 412 + hw, y + 36), fill=((150, 140, 130) if i % 2 == 0 else (136, 126, 118)) + (A,), outline=(90, 84, 80, A))
    for side in (-1, 1):
        d.line((412 + side * 160, 600, 412 + side * 330, 816), fill=(20, 20, 22, A), width=8)
        for k in range(8):
            t = k / 7; x = 412 + side * (160 + t * 170); y = 600 + t * 216
            d.line((x, y, x, y - 60), fill=(20, 20, 22, A), width=4)
        d.line((412 + side * 160, 540, 412 + side * 330, 756), fill=(20, 20, 22, A), width=6)
    # the sign
    d.rectangle((560, 480, 780, 560), fill=(232, 222, 196, A), outline=(60, 40, 20, A), width=4)
    d.text((586, 494), 'PICKMAN HOUSE', fill=(40, 24, 10, A)); d.text((600, 522), 'Rooms to Let', fill=(110, 30, 30, A))
    d.line((600, 480, 600, 450), fill=(40, 30, 20, A), width=3); d.line((740, 480, 740, 450), fill=(40, 30, 20, A), width=3)
    return im
def out_floor():
    im, d = new(824, 824, (80, 54, 46, A))
    for y in range(0, 824, 24):
        for x in range(-((y // 24) % 2) * 26, 824, 52): d.rectangle((x + 1, y + 1, x + 51, y + 23), fill=random.Random(x * 7 + y).choice([(110, 70, 56), (100, 64, 52), (118, 76, 60)]) + (A,))
    return im
def out_ceiling():
    im, d = new(824, 824, (14, 20, 40, A))
    rnd = random.Random(64)
    for _ in range(160): x, y = rnd.randrange(824), rnd.randrange(824); d.point((x, y), fill=(230, 230, 220, rnd.randint(120, 255)))
    return im

# ---------------- THE LANDING (upstairs) ----------------
def landwall():
    im, d = new(bg=(52, 44, 48, A))
    for y in range(20, 560, 70):
        for x in range(0 if (y // 70) % 2 == 0 else 40, W, 80): d.ellipse((x - 4, y - 14, x + 4, y + 14), outline=(76, 66, 70, A), width=2)
    d.rectangle((0, 0, W, 18), fill=(30, 24, 26, A))
    d.rectangle((0, 560, W, H), fill=WOOD + (A,)); d.rectangle((0, 552, W, 568), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2)
    for x in range(14, W, 136): d.rectangle((x, 590, x + 116, 780), outline=WOOD_D + (A,), width=3)
    d.rectangle((0, 796, W, H), fill=WOOD_D + (A,))
    return im, d
def land_front():                                                                           # the study door
    im, d = landwall(); door(d, 296, 178, 528, 800, wood=WOOD, plate='THE STUDY')
    glow(im, (296, 780, 528, 840), (255, 200, 120), 90, 12)
    return im
def land_right():                                                                           # the lodgers' doors; yours has your name card (rooms.js)
    im, d = landwall()
    door(d, 80, 200, 290, 800, wood=WOOD); door(d, 520, 200, 730, 800, wood=WOOD)
    for x0 in (80, 520): d.rectangle((x0 + 60, 160, x0 + 150, 186), fill=BRASS_D + (A,))
    d.line((380, 120, 380, 180), fill=BRASS_D + (A,), width=5); d.ellipse((360, 80, 400, 124), fill=(236, 226, 200, 220))
    glow(im, (300, 20, 460, 200), (255, 214, 140), 70, 24)
    return im
def land_left():                                                                            # Penelope's door, locked; a window seat
    im, d = landwall(); door(d, 120, 200, 330, 800, wood=(70, 30, 40))
    d.rectangle((180, 160, 270, 186), fill=BRASS_D + (A,)); d.text((196, 166), 'P. P.', fill=(230, 210, 160, A))
    d.polygon([(296, 520), (318, 516), (322, 556), (298, 560)], fill=(236, 228, 206, A)); d.text((300, 530), 'PRESS', fill=(60, 30, 20, A))
    d.rectangle((470, 120, 760, 520), fill=(0, 0, 0, 0), outline=WOOD_D + (A,), width=10)          # window (sky behind it, rooms.js)
    d.line((615, 120, 615, 520), fill=WOOD_D + (A,), width=6); d.line((470, 320, 760, 320), fill=WOOD_D + (A,), width=6)
    d.rectangle((450, 520, 780, 600), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=3)
    d.rectangle((464, 500, 766, 528), fill=(110, 40, 50, A)); d.ellipse((480, 480, 560, 520), fill=(140, 60, 70, A))
    return im
def land_back():                                                                            # stairs down (banister), the attic stair up
    im, d = landwall()
    d.rectangle((60, 300, 470, 820), fill=(20, 14, 10, A))                                      # the stairwell going down
    for i in range(7): d.rectangle((70 + i * 14, 560 + i * 36, 460 - i * 10, 596 + i * 36), fill=((92, 58, 34) if i % 2 else (80, 50, 30)) + (A,))
    d.line((40, 520, 500, 520), fill=WOOD_D + (A,), width=14); d.line((40, 514, 500, 514), fill=WOOD_L + (A,), width=4)
    for x in range(56, 500, 30): d.line((x, 524, x, 800), fill=WOOD_D + (A,), width=5)
    d.rectangle((24, 480, 64, 800), fill=WOOD_D + (A,)); d.ellipse((18, 462, 70, 500), fill=WOOD_L + (A,))
    # the narrow attic stair, right, up to a hatch
    d.rectangle((560, 0, 780, 120), fill=(16, 12, 10, A)); d.rectangle((560, 0, 780, 18), fill=WOOD_D + (A,))
    for i in range(10):
        y = 800 - i * 70
        d.rectangle((590, y - 12, 760, y), fill=WOOD_L + (A,), outline=WOOD_D + (A,))
    d.line((580, 820, 600, 0), fill=WOOD_D + (A,), width=12); d.line((770, 820, 750, 0), fill=WOOD_D + (A,), width=12)
    d.rectangle((600, 60, 740, 90), fill=(226, 214, 186, A)); d.text((624, 66), 'THE ATTIC', fill=(60, 30, 20, A))
    return im
def land_floor():
    im, d = new(824, 824, WOOD + (A,))
    for y in range(0, 824, 46): d.line((0, y, 824, y), fill=WOOD_D + (A,), width=3)
    d.rectangle((280, 0, 544, 824), fill=(70, 40, 60, A)); d.rectangle((292, 0, 532, 824), outline=(170, 130, 70, A), width=4)
    return im
def land_ceiling():
    im, d = new(824, 824, (60, 52, 56, A)); d.rectangle((0, 0, 824, 824), outline=(40, 34, 36, A), width=20); return im

# ---------------- THE MUSIC ROOM (ground floor) ----------------
def muswall():
    im, d = new(bg=(30, 52, 50, A))
    for y in range(30, 540, 64):
        for x in range(0 if (y // 64) % 2 == 0 else 36, W, 72):
            d.arc((x - 16, y - 16, x + 16, y + 16), 200, 340, fill=(60, 92, 86, A), width=3); d.line((x, y - 16, x, y + 18), fill=(60, 92, 86, A), width=2)
    d.rectangle((0, 0, W, 20), fill=(220, 210, 190, A))
    d.rectangle((0, 540, W, H), fill=OAK + (A,)); d.rectangle((0, 532, W, 548), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    for x in range(14, W, 136): d.rectangle((x, 570, x + 116, 780), outline=OAK_D + (A,), width=3)
    d.rectangle((0, 796, W, H), fill=OAK_D + (A,))
    return im, d
def mus_front():                                                                            # the upright piano
    im, d = muswall(); shadow(im, (170, 360, 660, 810), 16, 160); d = ImageDraw.Draw(im)
    d.rectangle((180, 330, 644, 800), fill=(30, 18, 14, A), outline=(10, 6, 4, A), width=4)
    d.rectangle((196, 350, 628, 520), fill=(40, 24, 18, A)); d.rectangle((240, 370, 584, 500), outline=BRASS_D + (A,), width=3)
    for k in range(5): d.arc((260 + k * 64, 390, 320 + k * 64, 480), 0, 360, fill=(60, 36, 26, A), width=2)
    d.rectangle((170, 560, 654, 590), fill=(30, 18, 14, A))
    d.rectangle((184, 590, 640, 640), fill=(240, 236, 226, A))
    for x in range(184, 640, 19): d.line((x, 590, x, 640), fill=(150, 146, 140, A), width=1)
    for i, x in enumerate(range(184, 630, 19)):
        if i % 7 not in (2, 6): d.rectangle((x + 12, 590, x + 24, 620), fill=(16, 14, 14, A))
    for (cx, hgt) in [(240, 60), (590, 60)]:                                                    # candle sconces on the piano
        d.rectangle((cx - 16, 326, cx + 16, 334), fill=BRASS + (A,)); d.rectangle((cx - 5, 326 - hgt, cx + 5, 326), fill=(236, 228, 206, A))
    d.rectangle((330, 280, 494, 330), fill=(236, 228, 206, A)); d.text((350, 296), 'Rocked in the Cradle', fill=(60, 40, 20, A))   # sheet music
    d.rectangle((300, 700, 520, 760), fill=(60, 20, 30, A))                                    # the stool
    return im
def mus_right():                                                                            # the record cabinet with the gramophone
    im, d = muswall(); shadow(im, (260, 470, 600, 810), 14, 160); d = ImageDraw.Draw(im)
    d.rectangle((270, 480, 590, 800), fill=OAK + (A,), outline=OAK_D + (A,), width=4)
    for y in range(500, 780, 36):
        for x in range(290, 570, 10): d.line((x, y, x, y + 30), fill=random.Random(x + y).choice([(20, 20, 20), (60, 20, 20), (20, 30, 60), (70, 60, 20)]) + (A,), width=8)
    d.rectangle((300, 440, 560, 480), fill=OAK_D + (A,))
    d.ellipse((340, 430, 520, 470), fill=(20, 20, 20, A)); d.ellipse((416, 442, 444, 458), fill=(160, 40, 40, A))
    d.line((500, 440, 470, 340), fill=BRASS_D + (A,), width=8)
    d.polygon([(466, 350), (478, 346), (600, 160), (470, 150)], fill=BRASS + (A,), outline=BRASS_D + (A,))
    d.ellipse((450, 120, 620, 190), fill=BRASS_L + (A,), outline=BRASS_D + (A,), width=4); d.ellipse((476, 134, 594, 176), fill=(30, 20, 14, A))
    d.rectangle((300, 210, 420, 400), fill=BRASS_D + (A,)); d.rectangle((310, 220, 410, 390), fill=(236, 228, 206, A))
    d.text((322, 240), 'THE', fill=(60, 30, 20, A)); d.text((322, 260), 'PECULIARIUM', fill=(60, 30, 20, A)); d.text((322, 280), 'THEME', fill=(60, 30, 20, A))
    return im
def mus_back():                                                                             # the door back to the hall, a harp in the corner
    im, d = muswall(); door(d, 300, 170, 524, 800, plate='THE HALL')
    d.line((660, 260, 760, 780), fill=BRASS_D + (A,), width=12); d.line((660, 260, 780, 300), fill=BRASS_D + (A,), width=10)
    d.arc((680, 240, 900, 560), 120, 210, fill=BRASS_D + (A,), width=12)
    for k in range(10): d.line((672 + k * 9, 270 + k * 3, 690 + k * 9, 760 - k * 30), fill=(230, 226, 210, A), width=1)
    d.rectangle((640, 770, 800, 800), fill=BRASS_D + (A,))
    return im
def mus_left():                                                                             # a music stand and a fiddle case; portraits of composers, sort of
    im, d = muswall()
    for i, x0 in enumerate((80, 300, 520)):
        d.rectangle((x0, 140, x0 + 170, 360), fill=BRASS_D + (A,)); d.rectangle((x0 + 12, 152, x0 + 158, 348), fill=(40, 34, 30, A))
        d.ellipse((x0 + 50, 180, x0 + 120, 260), fill=(170, 150, 130, A)); d.polygon([(x0 + 30, 348), (x0 + 140, 348), (x0 + 120, 270), (x0 + 50, 270)], fill=(20, 18, 22, A))
        if i == 1: d.ellipse((x0 + 66, 200, x0 + 104, 238), fill=(220, 220, 210, A))           # one of them is a skull
    d.line((700, 460, 700, 780), fill=(20, 20, 20, A), width=6); d.polygon([(640, 380), (760, 380), (770, 470), (630, 470)], fill=(30, 30, 30, A))
    d.rectangle((646, 390, 754, 460), fill=(236, 228, 206, A))
    d.rounded_rectangle((100, 640, 400, 720), 36, fill=(30, 20, 14, A)); d.ellipse((330, 650, 400, 710), fill=(30, 20, 14, A))
    return im
def mus_floor():
    im, d = new(824, 824, OAK + (A,))
    for x in range(0, 824, 30): d.line((x, 0, x, 824), fill=OAK_D + (A,), width=2)
    d.ellipse((160, 160, 664, 664), fill=(40, 60, 70, A), outline=(170, 130, 70, A), width=10)
    return im
def mus_ceiling():
    im, d = new(824, 824, (210, 200, 180, A)); d.ellipse((330, 330, 494, 494), outline=(180, 168, 140, A), width=8); return im

# ---------------- THE MAP ROOM (ground floor): the season's route, filled in as episodes come out ----------------
def mapwall():
    im, d = new(bg=(26, 40, 58, A))
    for x in range(0, W, 24): d.line((x, 0, x, 540), fill=(30, 46, 66, A), width=10)
    d.rectangle((0, 0, W, 20), fill=(210, 200, 180, A))
    d.rectangle((0, 540, W, H), fill=OAK + (A,)); d.rectangle((0, 532, W, 548), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    for x in range(14, W, 136): d.rectangle((x, 570, x + 116, 780), outline=OAK_D + (A,), width=3)
    d.rectangle((0, 796, W, H), fill=OAK_D + (A,))
    return im, d
def map_front():                                                                            # the big chart (pins are put on by rooms.js)
    im, d = mapwall(); shadow(im, (60, 60, 770, 520), 14, 160); d = ImageDraw.Draw(im)
    d.rectangle((60, 60, 764, 512), fill=BRASS_D + (A,)); d.rectangle((76, 76, 748, 496), fill=(214, 196, 150, A))
    # the sea and a coast, very freely drawn: Cape Ann, Boston harbour, Cape Cod, Maine to the north
    sea = [(76, 76), (748, 76), (748, 496), (560, 496), (540, 440), (600, 400), (640, 420), (660, 380), (590, 350), (520, 380), (470, 340),
           (430, 300), (450, 250), (420, 210), (450, 170), (420, 130), (470, 100), (430, 76)]
    d.polygon([(430, 76), (748, 76), (748, 496), (560, 496), (540, 440), (600, 400), (640, 420), (660, 380), (590, 350), (520, 380), (470, 340), (430, 300), (450, 250), (420, 210), (450, 170), (420, 130), (470, 100)], fill=(176, 196, 186, A))
    d.line([(430, 76), (470, 100), (420, 130), (450, 170), (420, 210), (450, 250), (430, 300), (470, 340), (520, 380), (590, 350), (660, 380), (640, 420), (600, 400), (540, 440), (560, 496)], fill=(90, 70, 40, A), width=3)
    rnd = random.Random(71)
    for _ in range(40): x, y = rnd.randint(500, 740), rnd.randint(90, 480); d.arc((x, y, x + 16, y + 8), 200, 340, fill=(130, 150, 140, A), width=1)
    d.text((620, 120), 'GULF OF MAINE', fill=(70, 80, 80, A)); d.text((150, 300), 'MASSACHUSETTS', fill=(110, 90, 60, A)); d.text((200, 110), 'MAINE  ·  NEW HAMPSHIRE', fill=(110, 90, 60, A))
    d.text((300, 470), 'THE ROUTE OF SEASON ONE', fill=(80, 50, 30, A))
    d.ellipse((96, 420, 156, 480), outline=(110, 90, 60, A), width=2); d.text((118, 424), 'N', fill=(110, 90, 60, A)); d.line((126, 432, 126, 470), fill=(110, 90, 60, A), width=2)
    return im
def map_right():                                                                            # a globe and the souvenir shelf
    im, d = mapwall()
    for y in (240, 400):
        d.rectangle((360, y, 780, y + 14), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    d.rectangle((420, 90, 720, 130), fill=(222, 210, 180, A), outline=OAK_D + (A,), width=3); d.text((452, 104), 'SOUVENIRS OF THE ROUTE', fill=(60, 40, 20, A))
    shadow(im, (60, 560, 300, 812), 12, 150); d = ImageDraw.Draw(im)
    d.line((180, 620, 180, 790), fill=OAK_D + (A,), width=10); d.polygon([(120, 800), (240, 800), (180, 770)], fill=OAK_D + (A,))
    d.ellipse((90, 420, 270, 600), fill=(60, 100, 120, A), outline=BRASS_D + (A,), width=5)
    d.polygon([(130, 470), (180, 450), (220, 500), (190, 560), (150, 540)], fill=(170, 150, 100, A))
    d.arc((76, 406, 284, 614), 250, 110, fill=BRASS + (A,), width=6)
    return im
def map_back():
    im, d = mapwall(); door(d, 300, 170, 524, 800, plate='THE HALL')
    d.rectangle((600, 160, 780, 420), fill=BRASS_D + (A,)); d.rectangle((612, 172, 768, 408), fill=(214, 196, 150, A))
    for k in range(6): d.line((630, 200 + k * 34, 750, 196 + k * 34), fill=(120, 100, 70, A), width=2)
    d.text((640, 180), 'TIDE TABLES', fill=(80, 50, 30, A))
    return im
def map_left():                                                                             # a sea chest, a ship in a bottle, a brass telescope
    im, d = mapwall()
    d.rectangle((120, 620, 420, 790), fill=(90, 60, 36, A), outline=(50, 30, 16, A), width=4); d.rectangle((110, 600, 430, 640), fill=(70, 46, 26, A))
    for x in (160, 380): d.rectangle((x, 600, x + 14, 790), fill=IRON_D + (A,))
    d.rounded_rectangle((180, 540, 380, 600), 24, fill=(180, 210, 200, 160), outline=(220, 236, 230, 200), width=3)
    d.polygon([(230, 590), (330, 590), (316, 576), (244, 576)], fill=(90, 50, 30, A)); d.line((280, 576, 280, 548), fill=(60, 40, 30, A), width=3)
    d.polygon([(282, 550), (310, 572), (282, 572)], fill=(236, 228, 206, A))
    d.line((520, 760, 600, 600), fill=OAK_D + (A,), width=6); d.line((680, 760, 600, 600), fill=OAK_D + (A,), width=6); d.line((600, 760, 600, 600), fill=OAK_D + (A,), width=6)
    d.line((560, 590, 760, 520), fill=BRASS + (A,), width=18); d.line((560, 590, 640, 562), fill=BRASS_D + (A,), width=22)
    return im
def map_floor():
    im, d = new(824, 824, OAK + (A,))
    for y in range(0, 824, 34): d.line((0, y, 824, y), fill=OAK_D + (A,), width=2)
    d.ellipse((262, 262, 562, 562), outline=BRASS + (A,), width=8)                            # a compass rose set in the floor
    for a in range(0, 360, 45):
        r = 150 if a % 90 == 0 else 90; x = 412 + r * math.sin(math.radians(a)); y = 412 - r * math.cos(math.radians(a))
        d.polygon([(412, 412), (x, y), (412 + 14 * math.cos(math.radians(a)), 412 + 14 * math.sin(math.radians(a)))], fill=BRASS + (A,))
    return im
def map_ceiling():
    im, d = new(824, 824, (24, 34, 50, A))
    rnd = random.Random(72)
    for _ in range(90): x, y = rnd.randrange(824), rnd.randrange(824); d.ellipse((x, y, x + 3, y + 3), fill=BRASS_L + (A,))   # painted stars
    return im

# ---------------- THE ATTIC: the season museum ----------------
def atticwall(slope=True):
    im, d = new(bg=(70, 54, 40, A))
    for x in range(0, W, 46): d.rectangle((x, 0, x + 44, H), fill=random.Random(x).choice([(84, 64, 46), (76, 58, 42), (90, 70, 50)]) + (A,))
    if slope: d.polygon([(0, 0), (W, 0), (W, 160), (0, 160)], fill=(40, 30, 22, A))
    for x in range(30, W, 180): d.rectangle((x, 0, x + 30, 170), fill=(52, 38, 26, A))
    d.rectangle((0, 796, W, H), fill=(40, 30, 22, A))
    return im, d
def attic_front():                                                                          # a round window, the museum's case (shut until the season ends)
    im, d = atticwall()
    d.ellipse((330, 200, 494, 364), fill=(0, 0, 0, 0), outline=OAK_D + (A,), width=12)
    d.line((412, 200, 412, 364), fill=OAK_D + (A,), width=6); d.line((330, 282, 494, 282), fill=OAK_D + (A,), width=6)
    shadow(im, (170, 400, 660, 810), 14, 160); d = ImageDraw.Draw(im)
    d.rectangle((180, 420, 644, 800), fill=OAK + (A,), outline=OAK_D + (A,), width=5)
    d.rectangle((200, 440, 624, 640), fill=(60, 50, 44, A), outline=OAK_D + (A,), width=4)
    d.line((220, 460, 280, 540), fill=(160, 150, 140, 100), width=3)
    d.rectangle((300, 660, 524, 700), fill=(232, 222, 196, A)); d.text((320, 668), 'SEASON ONE', fill=(60, 30, 20, A)); d.text((310, 684), 'opens when it closes', fill=(110, 30, 30, A))
    d.rectangle((398, 540, 426, 580), fill=BRASS + (A,)); d.ellipse((404, 548, 420, 564), fill=(20, 14, 10, A))
    return im
def attic_right():                                                                          # trunks and a dress form
    im, d = atticwall()
    for (x, y, w, h, c) in [(60, 620, 260, 180, (90, 40, 30)), (100, 500, 200, 120, (40, 50, 70)), (380, 660, 220, 140, (70, 60, 30))]:
        d.rectangle((x, y, x + w, y + h), fill=c + (A,), outline=(20, 14, 10, A), width=4)
        d.line((x, y + 30, x + w, y + 30), fill=BRASS_D + (A,), width=6); d.rectangle((x + w // 2 - 12, y + 20, x + w // 2 + 12, y + 50), fill=BRASS + (A,))
    d.line((700, 420, 700, 790), fill=(30, 20, 14, A), width=8); d.polygon([(660, 790), (740, 790), (700, 760)], fill=(30, 20, 14, A))
    d.polygon([(650, 260), (750, 260), (770, 420), (630, 420)], fill=(150, 130, 110, A)); d.ellipse((670, 230, 730, 270), fill=(150, 130, 110, A))
    d.polygon([(640, 330), (760, 330), (790, 560), (610, 560)], fill=(30, 26, 34, 230))           # a mourning dress on it
    return im
def attic_back():                                                                           # the hatch back down
    im, d = atticwall(False)
    d.rectangle((300, 620, 524, 800), fill=(14, 10, 8, A)); d.rectangle((300, 600, 524, 620), fill=OAK_D + (A,))
    for i in range(4): d.rectangle((340, 640 + i * 40, 484, 652 + i * 40), fill=OAK_L + (A,))
    d.rectangle((330, 540, 494, 580), fill=(232, 222, 196, A)); d.text((360, 552), 'DOWN TO THE LANDING', fill=(60, 30, 20, A))
    return im
def attic_left():                                                                           # cobwebs, a rocking horse, picture frames leaning
    im, d = atticwall()
    for k, (x, w) in enumerate([(60, 160), (200, 120), (300, 180)]):
        d.polygon([(x, 790), (x + w, 790), (x + w + 30, 500 + k * 30), (x + 30, 500 + k * 30)], fill=BRASS_D + (A,))
        d.polygon([(x + 12, 780), (x + w - 10, 780), (x + w + 20, 516 + k * 30), (x + 42, 516 + k * 30)], fill=(40, 34, 30, A))
    d.arc((520, 600, 760, 700), 0, 180, fill=(80, 40, 30, A), width=10)
    d.polygon([(560, 600), (720, 600), (720, 540), (560, 540)], fill=(160, 140, 120, A)); d.polygon([(700, 500), (760, 470), (760, 540), (700, 560)], fill=(160, 140, 120, A))
    for lx in (580, 700): d.line((lx, 600, lx - 10, 660), fill=(80, 40, 30, A), width=8)
    for (cx, cy) in [(0, 160), (824, 160)]:
        for r in (40, 80, 120): d.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, fill=(200, 200, 196, 90), width=1)
        for a in range(0, 360, 30): d.line((cx, cy, cx + 130 * math.cos(math.radians(a)), cy + 130 * math.sin(math.radians(a))), fill=(200, 200, 196, 80), width=1)
    return im
def attic_floor():
    im, d = new(824, 824, (90, 70, 50, A))
    for x in range(0, 824, 52): d.line((x, 0, x, 824), fill=(60, 44, 30, A), width=3)
    rnd = random.Random(81)
    for _ in range(400): x, y = rnd.randrange(824), rnd.randrange(824); d.point((x, y), fill=(160, 150, 130, 120))   # dust
    return im
def attic_ceiling():
    im, d = new(824, 824, (52, 38, 26, A))
    for x in range(40, 824, 160): d.rectangle((x, 0, x + 36, 824), fill=(70, 52, 36, A), outline=(30, 20, 12, A), width=2)
    d.rectangle((396, 0, 428, 824), fill=(80, 60, 40, A))
    return im

# ---------------- ATTICUS'S TUNNELS (under the lab; open from 3 Jan) ----------------
def tunwall():
    im, d = new(bg=(30, 26, 24, A)); d = brick(im, d, 91)
    return im, d
def tun_front():                                                                            # the tunnel going on into the dark
    im, d = tunwall()
    for k in range(6):
        t = k / 6; m = 60 + t * 300
        d.arc((m, m * .9, W - m, H + 300 - m), 180, 360, fill=(int(60 - 40 * t), int(50 - 34 * t), int(44 - 30 * t), A), width=int(46 - 30 * t))
    d.ellipse((330, 330, 494, 700), fill=(4, 4, 6, A))
    glow(im, (360, 380, 470, 520), (120, 160, 120), 40, 30)
    for x in (180, 640):
        d.line((x, 240, x, 300), fill=IRON_D + (A,), width=4); d.rectangle((x - 16, 300, x + 16, 350), fill=(250, 210, 130, A), outline=IRON_D + (A,), width=3)
        glow(im, (x - 70, 250, x + 70, 400), (255, 200, 120), 90, 24)
    return im
def tun_right():                                                                            # Atticus's workbench: letters, a candle, tools
    im, d = tunwall(); shadow(im, (100, 520, 740, 812), 14, 160); d = ImageDraw.Draw(im)
    d.rectangle((110, 520, 720, 548), fill=OAK_L + (A,), outline=OAK_D + (A,), width=3)
    for lx in (130, 680): d.rectangle((lx, 548, lx + 24, 800), fill=OAK + (A,))
    rnd = random.Random(92)
    for _ in range(9):
        x, y = rnd.randint(140, 520), rnd.randint(470, 506); d.polygon([(x, y), (x + 60, y + rnd.randint(-6, 6)), (x + 62, y + 30), (x + 2, y + 32)], fill=(226, 216, 190, A), outline=(160, 140, 110, A))
    d.rectangle((560, 450, 600, 520), fill=(236, 228, 206, A)); d.rectangle((550, 516, 610, 524), fill=BRASS_D + (A,))
    glow(im, (500, 380, 660, 520), (255, 200, 120), 90, 24); d = ImageDraw.Draw(im)
    d.rectangle((160, 230, 680, 250), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    for x in range(180, 660, 40): d.line((x, 250, x + 6, 330), fill=(170, 170, 176, A), width=4)    # tools hanging
    d.rectangle((300, 140, 540, 200), fill=(232, 222, 196, A)); d.text((330, 160), 'A. N.  -  WORKSHOP', fill=(60, 30, 20, A))
    return im
def tun_back():                                                                             # the way back up to the lab
    im, d = tunwall()
    d.rectangle((300, 160, 524, 800), fill=(14, 10, 8, A))
    for i in range(8): d.rectangle((320 + i * 4, 760 - i * 70, 504 - i * 4, 780 - i * 70), fill=(110, 104, 96, A))
    d.rectangle((260, 120, 564, 160), fill=(70, 66, 62, A)); d.text((350, 132), 'UP TO THE LAB', fill=(200, 196, 180, A))
    return im
def tun_left():                                                                             # a cot, a trunk marked A. N., a coat on a nail
    im, d = tunwall()
    d.rectangle((80, 620, 460, 680), fill=(120, 110, 90, A), outline=(60, 50, 40, A), width=3); d.rectangle((70, 680, 470, 700), fill=OAK_D + (A,))
    for lx in (90, 440): d.rectangle((lx, 700, lx + 14, 790), fill=OAK_D + (A,))
    d.rounded_rectangle((90, 600, 180, 640), 14, fill=(200, 194, 176, A))
    d.rectangle((520, 640, 760, 790), fill=(60, 44, 30, A), outline=(30, 20, 12, A), width=4); d.line((520, 680, 760, 680), fill=BRASS_D + (A,), width=6)
    d.text((610, 720), 'A. N.', fill=BRASS_L + (A,))
    d.ellipse((640, 250, 654, 264), fill=IRON + (A,)); d.polygon([(610, 262), (690, 262), (720, 560), (580, 560)], fill=(30, 28, 34, A))
    d.ellipse((620, 216, 680, 254), fill=(20, 18, 24, A)); d.rectangle((630, 180, 670, 236), fill=(20, 18, 24, A))     # his top hat
    return im
def tun_floor():
    im, d = new(824, 824, (40, 36, 32, A))
    rnd = random.Random(93)
    for _ in range(500): x, y = rnd.randrange(824), rnd.randrange(824); d.ellipse((x, y, x + rnd.randint(6, 20), y + rnd.randint(4, 12)), fill=rnd.choice([(54, 48, 42), (60, 54, 46), (34, 30, 28)]) + (A,))
    d.rectangle((380, 0, 444, 824), fill=(30, 40, 44, 160))                                   # a trickle of water down the middle
    return im
def tun_ceiling():
    im, d = new(824, 824, (34, 30, 28, A))
    for y in range(0, 824, 30): d.line((0, y, 824, y), fill=(24, 20, 18, A), width=3)
    return im

# ---------------- the lab's back wall gets the chained door to the tunnels (replacing the barrels) ----------------
def lab_back2():
    im = lab_back(); d = ImageDraw.Draw(im)
    d.rectangle((0, 560, 250, 820), fill=(0, 0, 0, 0))
    sub = Image.new('RGBA', im.size, (0, 0, 0, 0)); brick(sub, ImageDraw.Draw(sub), 3)
    im.paste(sub.crop((0, 560, 250, 820)), (0, 560)); d = ImageDraw.Draw(im)
    d.rectangle((0, 798, 250, 820), fill=(30, 28, 26, A))
    d.pieslice((36, 420, 236, 620), 180, 360, fill=(20, 16, 12, A)); d.rectangle((36, 520, 236, 800), fill=(20, 16, 12, A))
    d.pieslice((50, 434, 222, 606), 180, 360, fill=(60, 40, 24, A)); d.rectangle((50, 520, 222, 800), fill=(60, 40, 24, A))
    for x in range(70, 222, 30): d.line((x, 450, x, 800), fill=(40, 26, 14, A), width=3)
    for y in (560, 700): d.rectangle((50, y, 222, y + 14), fill=IRON_D + (A,))
    d.line((60, 600, 212, 680), fill=(150, 150, 156, A), width=7); d.line((60, 680, 212, 600), fill=(150, 150, 156, A), width=7)    # the chains
    d.rectangle((120, 624, 152, 662), fill=BRASS_D + (A,)); d.ellipse((128, 610, 144, 630), outline=BRASS_D + (A,), width=4)
    return im

# ---------------- 11 Dec, later: the KITCHEN (off the hall, through a green baize door) and the BATHROOM (off the landing) ----------------
def hall_left2():
    im = hall_left(); fresh, _ = hallwall()
    im.paste(fresh.crop((0, 0, 248, H)), (0, 0)); d = ImageDraw.Draw(im)
    # the green baize door to the kitchen (servants' side of the house)
    d.rectangle((30, 186, 230, 800), fill=OAK_D + (A,))
    d.rectangle((44, 200, 216, 800), fill=(36, 70, 44, A), outline=(20, 40, 24, A), width=4)
    for y in range(230, 790, 46):
        for x in (60, 200): d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=BRASS + (A,))
    for x in range(60, 210, 35): d.ellipse((x - 4, 216, x + 4, 224), fill=BRASS + (A,)); d.ellipse((x - 4, 776, x + 4, 784), fill=BRASS + (A,))
    d.rectangle((96, 470, 164, 486), fill=BRASS + (A,))                                       # push plate, no knob: it swings
    d.rectangle((70, 150, 190, 172), fill=BRASS + (A,)); d.text((106, 154), 'KITCHEN', fill=(50, 30, 10, A))
    glow(im, (40, 770, 220, 840), (255, 190, 110), 70, 12)
    # a little wall shelf for the telephone, right of the clock
    d = ImageDraw.Draw(im)
    d.rectangle((740, 560, 820, 574), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    d.polygon([(750, 574), (810, 574), (780, 620)], fill=OAK_D + (A,))
    return im

def kitwall():
    im, d = new(bg=(196, 184, 156, A))
    rnd = random.Random(7)
    for _ in range(40):
        x, y = rnd.randrange(W), rnd.randrange(480)
        d.ellipse((x, y, x + rnd.randint(40, 140), y + rnd.randint(20, 70)), fill=(186, 172, 142, A))
    d.rectangle((0, 0, W, 26), fill=(70, 50, 34, A))
    for y in range(480, 800, 40):                                                               # white tiles, a blue band
        for x in range(0 if (y // 40) % 2 == 0 else -20, W, 40): d.rectangle((x + 1, y + 1, x + 39, y + 39), fill=(226, 224, 214, A), outline=(170, 166, 156, A))
    d.rectangle((0, 470, W, 486), fill=(60, 90, 130, A))
    d.rectangle((0, 796, W, H), fill=(60, 54, 48, A))
    return im, d
def kit_front():                                                                            # the range, the cat on the warm end, copper pans
    im, d = kitwall()
    d.rectangle((150, 60, 680, 400), fill=(60, 50, 44, A))                                      # the chimney breast
    d.rectangle((140, 380, 690, 404), fill=OAK_L + (A,), outline=OAK_D + (A,), width=3)        # mantel shelf
    rnd = random.Random(9)
    for y in range(60, 380, 30):                                                                # sooty brick on the breast
        for x in range(150 if (y // 30) % 2 == 0 else 120, 680, 60):
            c = rnd.choice([(92, 60, 48), (84, 54, 44), (100, 66, 52), (76, 50, 42)]); d.rectangle((max(x, 152) + 2, y + 2, min(x + 58, 678), y + 28), fill=c + (A,))
    d.rectangle((250, 120, 430, 300), fill=OAK_D + (A,)); d.rectangle((262, 132, 418, 288), fill=(232, 222, 196, A))   # a sampler
    d.text((282, 150), 'BLESS THIS HOUSE', fill=(120, 40, 40, A)); d.text((282, 176), 'AND WHATEVER', fill=(40, 70, 60, A)); d.text((282, 196), 'IS IN IT', fill=(40, 70, 60, A))
    for x in range(278, 404, 14): d.text((x, 250), 'x', fill=(120, 40, 40, A))
    d.ellipse((510, 150, 610, 250), fill=OAK + (A,)); d.ellipse((520, 160, 600, 240), fill=(236, 228, 206, A))   # a kitchen clock
    d.line((560, 200, 560, 172), fill=(20, 20, 20, A), width=3); d.line((560, 200, 584, 210), fill=(20, 20, 20, A), width=3)
    for i, x in enumerate(range(190, 650, 64)):                                                 # copper pans
        r = 22 + (i % 3) * 6
        d.line((x, 410, x, 432), fill=IRON + (A,), width=3)
        d.ellipse((x - r, 432, x + r, 432 + 2 * r), fill=(184, 100, 56, A), outline=(120, 60, 30, A), width=3)
    shadow(im, (150, 470, 690, 810), 14, 170); d = ImageDraw.Draw(im)
    d.rectangle((160, 470, 680, 800), fill=IRON + (A,), outline=IRON_D + (A,), width=5)        # the range
    d.rectangle((150, 456, 690, 480), fill=IRON_L + (A,))
    for x0 in (190, 450): d.rectangle((x0, 540, x0 + 200, 760), fill=IRON_D + (A,), outline=IRON_L + (A,), width=4); d.rectangle((x0 + 70, 640, x0 + 130, 652), fill=BRASS + (A,))
    d.rectangle((400, 540, 440, 760), fill=(20, 12, 8, A))
    for k in range(4): d.ellipse((404 + k * 3, 690 - k * 30, 436 - k * 3, 730 - k * 30), fill=(250, 140 + k * 25, 50, A))   # the firebox
    glow(im, (360, 600, 480, 800), (255, 140, 60), 120, 20); d = ImageDraw.Draw(im)
    KG, KG_D, KG_L = (128, 126, 130), (84, 82, 88), (176, 174, 178)
    d.ellipse((410, 380, 530, 460), fill=KG + (A,), outline=KG_D + (A,), width=3); d.rectangle((414, 420, 526, 462), fill=KG + (A,))   # the kettle, grey, well clear of the cat
    d.line((414, 462, 526, 462), fill=KG_D + (A,), width=3); d.ellipse((440, 392, 474, 412), fill=KG_L + (A,))                       # a shine
    d.polygon([(420, 420), (370, 390), (364, 400), (414, 432)], fill=KG + (A,), outline=KG_D + (A,)); d.arc((420, 350, 520, 430), 180, 360, fill=KG_D + (A,), width=5)
    d.ellipse((458, 374, 482, 386), fill=KG_D + (A,))                                                                                # the lid knob
    d.rectangle((220, 400, 300, 458), fill=(120, 110, 100, A)); d.rectangle((214, 396, 306, 406), fill=(90, 84, 78, A))   # a stockpot
    # Vesalius, the cat, curled on the warm end
    d.ellipse((560, 418, 690, 470), fill=(26, 24, 26, A)); d.ellipse((644, 398, 690, 440), fill=(26, 24, 26, A))
    d.polygon([(648, 406), (654, 386), (664, 404)], fill=(26, 24, 26, A)); d.polygon([(672, 404), (684, 386), (688, 410)], fill=(26, 24, 26, A))
    d.ellipse((660, 414, 668, 420), fill=(200, 190, 60, A)); d.ellipse((676, 414, 684, 420), fill=(200, 190, 60, A))
    d.arc((540, 430, 600, 480), 90, 250, fill=(26, 24, 26, A), width=10)
    return im
def kit_right():                                                                            # the dresser full of china, a bread crock
    im, d = kitwall(); shadow(im, (190, 110, 650, 810), 14, 160); d = ImageDraw.Draw(im)
    d.rectangle((200, 100, 640, 470), fill=(70, 96, 90, A), outline=(40, 56, 52, A), width=5)
    for y in (200, 300, 400): d.rectangle((210, y, 630, y + 10), fill=(50, 70, 66, A))
    rnd = random.Random(12)
    for y in (120, 220, 320):
        for x in range(222, 620, 52):
            d.ellipse((x, y, x + 46, y + 74), fill=(236, 234, 226, A), outline=(60, 90, 140, A), width=4); d.ellipse((x + 14, y + 22, x + 32, y + 52), outline=(60, 90, 140, A), width=2)
    for x in range(224, 620, 40): d.arc((x, 420, x + 26, 450), 200, 340, fill=(236, 234, 226, A), width=6); d.line((x + 13, 404, x + 13, 420), fill=BRASS_D + (A,), width=2)   # cups on hooks
    d.rectangle((190, 470, 650, 500), fill=(70, 96, 90, A))
    d.rectangle((200, 500, 640, 800), fill=(60, 86, 80, A), outline=(40, 56, 52, A), width=5)
    for x0 in (220, 430): d.rectangle((x0, 530, x0 + 190, 780), outline=(40, 56, 52, A), width=4); d.ellipse((x0 + 90, 640, x0 + 102, 652), fill=BRASS + (A,))
    d.ellipse((680, 640, 790, 800), fill=(190, 160, 110, A), outline=(120, 96, 60, A), width=3); d.text((706, 700), 'BREAD', fill=(90, 60, 30, A))
    for k, c in enumerate([(160, 60, 40), (200, 170, 60), (90, 120, 60)]):                      # jars on the dresser top
        d.rectangle((240 + k * 70, 60, 290 + k * 70, 100), fill=c + (A,), outline=(40, 30, 20, A), width=2)
    return im
def kit_back():                                                                             # the baize door back to the hall; the sink under the window
    im, d = kitwall()
    d.rectangle((60, 186, 260, 800), fill=OAK_D + (A,))
    d.rectangle((74, 200, 246, 800), fill=(36, 70, 44, A), outline=(20, 40, 24, A), width=4)
    for y in range(230, 790, 46):
        for x in (90, 230): d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=BRASS + (A,))
    d.rectangle((126, 470, 194, 486), fill=BRASS + (A,)); d.rectangle((100, 150, 220, 172), fill=BRASS + (A,)); d.text((136, 154), 'THE HALL', fill=(50, 30, 10, A))
    d.rectangle((410, 90, 740, 420), fill=(0, 0, 0, 0), outline=(230, 226, 214, A), width=12)      # the window over the sink (sky behind, rooms.js)
    d.line((575, 90, 575, 420), fill=(230, 226, 214, A), width=8); d.line((410, 255, 740, 255), fill=(230, 226, 214, A), width=8)
    d.rectangle((396, 416, 754, 434), fill=(230, 226, 214, A))
    for k, c in enumerate([(90, 130, 60), (110, 150, 70)]): d.ellipse((430 + k * 40, 380, 470 + k * 40, 416), fill=c + (A,)); d.rectangle((440 + k * 40, 396, 460 + k * 40, 416), fill=(160, 90, 50, A))   # herbs in pots
    d.rectangle((380, 520, 770, 620), fill=(214, 206, 186, A), outline=(150, 140, 120, A), width=5)   # the stone sink
    d.rectangle((400, 534, 750, 600), fill=(120, 116, 106, A))
    d.rectangle((640, 440, 660, 530), fill=IRON + (A,)); d.rectangle((600, 440, 680, 458), fill=IRON + (A,))   # the hand pump
    d.line((670, 450, 740, 410), fill=IRON + (A,), width=10); d.rectangle((596, 456, 616, 490), fill=IRON + (A,))
    d.rectangle((400, 620, 420, 800), fill=(150, 140, 120, A)); d.rectangle((730, 620, 750, 800), fill=(150, 140, 120, A))
    d.rectangle((440, 700, 560, 780), fill=(150, 140, 110, A))                                   # a bucket
    return im
def kit_left():                                                                             # the scrubbed table, the icebox, herbs and a ham
    im, d = kitwall(); shadow(im, (60, 470, 520, 800), 12, 140); d = ImageDraw.Draw(im)
    d.rectangle((60, 520, 520, 546), fill=(200, 176, 136, A), outline=(140, 116, 80, A), width=3)
    for x in (80, 480): d.rectangle((x, 546, x + 24, 800), fill=(170, 146, 106, A))
    d.ellipse((110, 460, 230, 524), fill=(190, 140, 80, A), outline=(130, 90, 40, A), width=3)          # a loaf
    for x in range(130, 220, 22): d.line((x, 474, x + 10, 504), fill=(130, 90, 40, A), width=3)
    d.rectangle((270, 490, 400, 520), fill=(150, 110, 70, A)); d.polygon([(300, 470), (380, 470), (380, 492), (300, 492)], fill=(180, 180, 186, A))   # board and cleaver
    d.rectangle((370, 478, 410, 488), fill=(60, 40, 24, A))
    d.ellipse((420, 476, 500, 520), fill=(240, 236, 226, A)); d.ellipse((436, 470, 484, 492), fill=(220, 120, 60, A))   # a bowl of oranges
    d.line((60, 80, 520, 80), fill=OAK_D + (A,), width=8)                                       # herbs drying, and a ham, from the rack
    for i, x in enumerate(range(90, 500, 60)):
        if i == 3:
            d.line((x, 80, x, 150), fill=(120, 100, 70, A), width=3); d.ellipse((x - 40, 140, x + 40, 280), fill=(150, 80, 60, A), outline=(100, 50, 30, A), width=4); d.ellipse((x - 14, 260, x + 14, 300), fill=(230, 220, 200, A))
        else:
            d.line((x, 80, x, 120), fill=(120, 100, 70, A), width=3); d.polygon([(x - 18, 120), (x + 18, 120), (x + 8, 220), (x - 8, 220)], fill=random.Random(x).choice([(90, 120, 60), (110, 130, 70), (150, 120, 60)]) + (A,))
    shadow(im, (580, 260, 790, 810), 12, 160); d = ImageDraw.Draw(im)
    d.rectangle((590, 260, 780, 800), fill=OAK_L + (A,), outline=OAK_D + (A,), width=5)          # the icebox
    for y0, y1 in ((280, 500), (520, 780)): d.rectangle((610, y0, 760, y1), outline=OAK_D + (A,), width=4); d.rectangle((736, y0 + 70, 756, y0 + 110), fill=BRASS + (A,))
    d.rectangle((630, 230, 740, 256), fill=BRASS_D + (A,)); d.text((654, 236), 'ICE', fill=(240, 220, 170, A))
    return im
def kit_floor():
    im, d = new(824, 824, (80, 74, 66, A)); rnd = random.Random(5)
    for y in range(0, 824, 103):
        for x in range(0 if (y // 103) % 2 == 0 else -60, 824, 120):
            c = rnd.choice([(104, 96, 84), (96, 90, 80), (112, 104, 90), (90, 86, 78)]); d.rectangle((x + 3, y + 3, x + 117, y + 100), fill=c + (A,))
    d.rectangle((300, 240, 524, 584), fill=(140, 50, 40, A), outline=(90, 30, 20, A), width=8)   # a rag rug
    for y in range(260, 580, 24): d.line((310, y, 514, y), fill=(170, 80, 60, A), width=4)
    return im
def kit_ceiling():
    im, d = new(824, 824, (170, 156, 130, A))
    for x in range(40, 824, 150): d.rectangle((x, 0, x + 50, 824), fill=(70, 50, 34, A), outline=(50, 34, 22, A), width=3)
    return im

def bathwall():
    im, d = new(bg=(214, 222, 210, A))
    d.rectangle((0, 0, W, 22), fill=(60, 80, 70, A))
    d.rectangle((0, 380, W, 396), fill=(40, 90, 70, A))
    for y in range(396, 800, 36):
        for x in range(0, W, 36): d.rectangle((x + 1, y + 1, x + 35, y + 35), fill=(232, 236, 228, A) if (x // 36 + y // 36) % 7 else (60, 120, 96, A), outline=(180, 186, 176, A))
    d.rectangle((0, 796, W, H), fill=(40, 60, 50, A))
    return im, d
def bath_front():                                                                           # the claw-foot tub, and what's in it
    im, d = bathwall(); shadow(im, (110, 520, 720, 810), 16, 150); d = ImageDraw.Draw(im)
    d.rounded_rectangle((120, 520, 710, 760), 90, fill=(240, 240, 234, A), outline=(170, 170, 160, A), width=5)
    d.rectangle((120, 510, 710, 560), fill=(240, 240, 234, A)); d.rectangle((110, 500, 720, 530), fill=(250, 250, 246, A), outline=(170, 170, 160, A), width=4)
    for x in (160, 640):
        d.polygon([(x, 740), (x + 30, 740), (x + 44, 800), (x - 14, 800)], fill=BRASS + (A,)); d.ellipse((x - 20, 788, x + 50, 806), fill=BRASS_D + (A,))
    d.rectangle((620, 380, 640, 500), fill=BRASS + (A,)); d.line((610, 400, 690, 400), fill=BRASS + (A,), width=10)   # taps
    for x in (600, 680): d.ellipse((x - 14, 386, x + 14, 414), fill=BRASS_L + (A,))
    # a large specimen jar, standing in the tub (rule one, broken)
    d.rectangle((330, 380, 470, 520), fill=(150, 170, 120, A), outline=(90, 100, 80, A), width=4)
    d.rectangle((320, 366, 480, 386), fill=IRON + (A,))
    d.ellipse((370, 410, 430, 480), fill=(200, 170, 150, A)); d.line((400, 480, 400, 510), fill=(200, 170, 150, A), width=6)
    d.rectangle((350, 440, 450, 470), fill=(236, 228, 206, A)); d.text((362, 448), '???', fill=(60, 30, 20, A))
    d.rectangle((40, 120, 780, 140), fill=BRASS_D + (A,))                                      # the curtain rail and a pulled-back curtain
    d.polygon([(40, 140), (130, 140), (110, 480), (60, 500)], fill=(200, 210, 200, A), outline=(160, 170, 160, A))
    return im
def bath_right():                                                                           # washstand, basin and jug; the mirror; towels
    im, d = bathwall(); shadow(im, (250, 120, 590, 810), 14, 150); d = ImageDraw.Draw(im)
    d.rectangle((280, 120, 560, 380), fill=BRASS_D + (A,)); d.rectangle((296, 136, 544, 364), fill=(150, 170, 170, A))   # mirror
    d.line((320, 160, 380, 230), fill=(220, 230, 230, A), width=4); d.line((340, 160, 400, 230), fill=(220, 230, 230, A), width=2)
    d.rectangle((250, 470, 590, 500), fill=(230, 228, 220, A), outline=(160, 156, 146, A), width=3)   # the marble top
    d.rectangle((270, 500, 570, 800), fill=OAK + (A,), outline=OAK_D + (A,), width=4)
    for x0 in (290, 430): d.rectangle((x0, 530, x0 + 120, 770), outline=OAK_D + (A,), width=3)
    d.ellipse((300, 440, 450, 490), fill=(240, 240, 234, A), outline=(60, 90, 140, A), width=4)   # basin
    d.polygon([(470, 380), (530, 380), (546, 470), (454, 470)], fill=(240, 240, 234, A), outline=(60, 90, 140, A)); d.arc((520, 396, 560, 440), 270, 90, fill=(240, 240, 234, A), width=8)
    d.rectangle((640, 300, 800, 316), fill=BRASS + (A,))
    for k, c in enumerate([(240, 236, 226), (200, 60, 70)]): d.rectangle((650 + k * 70, 316, 714 + k * 70, 520), fill=c + (A,))
    d.rectangle((40, 440, 200, 460), fill=(230, 228, 220, A))                                   # a shelf: soap, a razor, a bottle
    d.rectangle((60, 420, 100, 440), fill=(230, 200, 160, A)); d.rectangle((120, 400, 140, 440), fill=(90, 50, 40, A)); d.rectangle((160, 426, 190, 440), fill=(180, 180, 186, A))
    return im
def bath_back():                                                                            # the door back to the landing, a hook with a dressing gown
    im, d = bathwall(); door(d, 300, 178, 524, 800, wood=WOOD, plate='THE LANDING')
    d.ellipse((610, 250, 630, 270), fill=BRASS + (A,))
    d.polygon([(590, 260), (650, 260), (700, 700), (540, 700)], fill=(110, 40, 60, A), outline=(70, 20, 40, A)); d.line((620, 400, 620, 700), fill=(80, 26, 44, A), width=4)
    d.rectangle((90, 600, 200, 800), fill=(120, 100, 80, A), outline=(80, 60, 40, A), width=3); d.text((110, 680), 'LINEN', fill=(230, 220, 200, A))   # a linen basket
    return im
def bath_left():                                                                            # the high-cistern WC with its chain; the gas geyser; a small window
    im, d = bathwall()
    d.rectangle((90, 120, 290, 200), fill=IRON + (A,), outline=IRON_D + (A,), width=3)          # the cistern
    d.line((260, 200, 260, 470), fill=BRASS_D + (A,), width=3); d.ellipse((248, 470, 272, 500), fill=(240, 236, 226, A))
    d.rectangle((180, 200, 196, 600), fill=IRON + (A,))
    d.rectangle((120, 600, 260, 640), fill=OAK + (A,), outline=OAK_D + (A,), width=3); d.polygon([(130, 640), (250, 640), (230, 790), (150, 790)], fill=(240, 240, 234, A), outline=(170, 170, 160, A))
    d.rectangle((380, 130, 520, 330), fill=(0, 0, 0, 0), outline=(230, 226, 214, A), width=10)    # a small window (sky behind, rooms.js)
    d.line((450, 130, 450, 330), fill=(230, 226, 214, A), width=6)
    shadow(im, (600, 160, 780, 640), 12, 140); d = ImageDraw.Draw(im)
    d.rounded_rectangle((610, 170, 770, 520), 30, fill=(184, 100, 56, A), outline=(120, 60, 30, A), width=5)   # the copper geyser
    d.ellipse((650, 300, 730, 380), fill=(30, 20, 14, A), outline=BRASS + (A,), width=5)
    for k in range(3): d.ellipse((676 + k * 10 - 8, 350 - k * 14, 690 + k * 10, 374 - k * 14), fill=(110, 150, 255, A))
    d.line((690, 170, 690, 40), fill=(120, 60, 30, A), width=14); d.line((690, 520, 690, 600), fill=(120, 60, 30, A), width=10)
    d.rectangle((640, 560, 740, 580), fill=BRASS + (A,)); d.rectangle((640, 420, 740, 470), fill=(236, 228, 206, A)); d.text((650, 430), 'LIGHT WITH', fill=(80, 30, 20, A)); d.text((650, 448), 'CAUTION', fill=(80, 30, 20, A))
    return im
def bath_floor():
    im, d = new(824, 824, (230, 232, 226, A))
    for y in range(0, 824, 24):
        for x in range(0 if (y // 24) % 2 == 0 else 14, 824, 28): d.regular_polygon((x, y, 12), 6, fill=(60, 120, 96, A) if (x * 7 + y * 3) % 11 == 0 else (240, 242, 236, A), outline=(190, 194, 186, A))
    return im
def bath_ceiling():
    im, d = new(824, 824, (226, 230, 222, A)); d.ellipse((350, 350, 474, 474), outline=(190, 196, 186, A), width=8); return im

def land_front2():                                                                          # the study door, and now the bathroom door beside it
    im = land_front(); d = ImageDraw.Draw(im)
    door(d, 610, 220, 790, 800, wood=WOOD, plate='BATH')
    return im

if __name__ == '__main__':
    save(hall_right2(), 'hall-right'); save(hall_front2(), 'hall-front'); save(lab_back2(), 'lab-back')
    save(out_front(), 'out-front'); save(out_side(65), 'out-right'); save(out_side(66), 'out-left'); save(out_back(), 'out-back'); save(out_floor(), 'out-floor'); save(out_ceiling(), 'out-ceiling')
    save(land_front(), 'land-front'); save(land_right(), 'land-right'); save(land_back(), 'land-back'); save(land_left(), 'land-left'); save(land_floor(), 'land-floor'); save(land_ceiling(), 'land-ceiling')
    save(mus_front(), 'music-front'); save(mus_right(), 'music-right'); save(mus_back(), 'music-back'); save(mus_left(), 'music-left'); save(mus_floor(), 'music-floor'); save(mus_ceiling(), 'music-ceiling')
    save(map_front(), 'map-front'); save(map_right(), 'map-right'); save(map_back(), 'map-back'); save(map_left(), 'map-left'); save(map_floor(), 'map-floor'); save(map_ceiling(), 'map-ceiling')
    save(attic_front(), 'attic-front'); save(attic_right(), 'attic-right'); save(attic_back(), 'attic-back'); save(attic_left(), 'attic-left'); save(attic_floor(), 'attic-floor'); save(attic_ceiling(), 'attic-ceiling')
    save(hall_left2(), 'hall-left'); save(land_front2(), 'land-front')
    save(kit_front(), 'kitchen-front'); save(kit_right(), 'kitchen-right'); save(kit_back(), 'kitchen-back'); save(kit_left(), 'kitchen-left'); save(kit_floor(), 'kitchen-floor'); save(kit_ceiling(), 'kitchen-ceiling')
    save(bath_front(), 'bath-front'); save(bath_right(), 'bath-right'); save(bath_back(), 'bath-back'); save(bath_left(), 'bath-left'); save(bath_floor(), 'bath-floor'); save(bath_ceiling(), 'bath-ceiling')
    save(tun_front(), 'tunnels-front'); save(tun_right(), 'tunnels-right'); save(tun_back(), 'tunnels-back'); save(tun_left(), 'tunnels-left'); save(tun_floor(), 'tunnels-floor'); save(tun_ceiling(), 'tunnels-ceiling')

# Shapes drawn with part-transparent colours replace the pixels under them instead of blending, which would leave holes
# in a wall. Finish every room picture by blending those pixels onto the room's own colour; fully clear pixels (the
# windows, where rooms.js puts the live sky) stay clear.
FLAT = {'hall': (70, 30, 32), 'lab': (64, 62, 58), 'parlor': (40, 22, 38), 'land': (52, 44, 48), 'music': (30, 52, 50),
        'map': (26, 40, 58), 'attic': (70, 54, 40), 'tunnels': (52, 48, 44), 'kitchen': (196, 184, 156), 'bath': (214, 222, 210)}
def flatten_all():
    import numpy as np
    for f in sorted(os.listdir(OUT)):
        room = f.split('-')[0]
        if room not in FLAT or not any(f.endswith('-' + s_ + '.png') for s_ in ('front', 'right', 'back', 'left', 'floor', 'ceiling')): continue
        im = Image.open(os.path.join(OUT, f)).convert('RGBA'); a = np.array(im).astype(np.float32)
        al = a[..., 3:4] / 255.0; part = (al > 0) & (al < 1)
        bg = np.array(FLAT[room], np.float32)
        rgb = a[..., :3] * al + bg * (1 - al)
        out = a.copy(); m = part[..., 0]
        out[m, :3] = rgb[m]; out[m, 3] = 255
        Image.fromarray(out.astype(np.uint8), 'RGBA').save(os.path.join(OUT, f))
if __name__ == '__main__':
    flatten_all()
