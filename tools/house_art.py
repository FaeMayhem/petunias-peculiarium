# Draws the art for the walk-in study (assets/house/*.png): the brass key that lets you in,
# and the three other walls of Petunia's study (fireplace, door, bookcase), still under dust sheets.
# Same 824 x 820 "design pixel" canvas and wallpaper as tools/scene_art.py, so the walls match.
# Run: python3 tools/house_art.py   (needs Pillow)
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'house'); os.makedirs(OUT, exist_ok=True)
W, H = 824, 820
PAPER = ((46, 40, 44), (54, 46, 50), (84, 70, 76))      # same as the study backdrop
WOOD, WOOD_D, WOOD_L = (66, 40, 24), (40, 24, 14), (98, 64, 38)
BRASS, BRASS_D, BRASS_L = (176, 136, 64), (120, 88, 36), (226, 190, 110)
SHEET, SHEET_D, SHEET_L = (186, 180, 166), (146, 140, 126), (212, 206, 192)

def save(im, name): im.save(os.path.join(OUT, name + '.png'), optimize=True)

def wall():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    c1, c2, m = PAPER
    d.rectangle((0, 0, W, H), fill=c1 + (255,))
    for x in range(0, W, 64): d.rectangle((x, 0, x + 32, 640), fill=c2 + (255,))
    for y in range(30, 640, 90):
        for x in range(16 + (y // 90 % 2) * 32, W, 64):
            d.ellipse((x - 7, y - 11, x + 7, y + 11), outline=m + (255,), width=2); d.line((x, y - 18, x, y + 18), fill=m + (255,), width=1)
    d.rectangle((0, 56, W, 64), fill=(70, 46, 30, 255))                     # picture rail
    # wainscot below the chair rail
    d.rectangle((0, 640, W, H), fill=WOOD + (255,))
    d.rectangle((0, 634, W, 646), fill=WOOD_L + (255,), outline=WOOD_D + (255,), width=2)
    for x in range(14, W, 136):
        d.rectangle((x, 666, x + 116, 790), outline=WOOD_D + (255,), width=3)
        d.line((x + 3, 669, x + 113, 669), fill=WOOD_L + (255,), width=1)
    d.rectangle((0, 796, W, H), fill=WOOD_D + (255,))                         # skirting
    return im, d

def drape(d, box, seed, hem=26, folds=6):
    """A dust sheet thrown over a box: rounded shoulders, a wavy hem, a few fold lines."""
    rnd = random.Random(seed); x0, y0, x1, y1 = box
    pts = [(x0 + 30, y0), (x1 - 30, y0), (x1, y0 + 40)]
    n = 14
    for i in range(n + 1):                                                   # the hem, right to left
        x = x1 - (x1 - x0) * i / n
        pts.append((x + rnd.uniform(-6, 6), y1 + (hem if i % 2 else 0) * rnd.uniform(.4, 1)))
    pts.append((x0, y0 + 40))
    d.polygon(pts, fill=SHEET + (255,))
    d.line(pts[:3], fill=SHEET_L + (255,), width=4)
    for k in range(folds):                                                   # folds fall from the top edge
        fx = x0 + (x1 - x0) * (k + .5 + rnd.uniform(-.2, .2)) / folds
        d.line((fx, y0 + 30 + rnd.uniform(0, 40), fx + rnd.uniform(-14, 14), y1 + rnd.uniform(-10, 10)), fill=SHEET_D + (255,), width=3)
        d.line((fx + 5, y0 + 60, fx + 5 + rnd.uniform(-10, 10), y1 - 30), fill=SHEET_L + (255,), width=2)

def shadow(im, box, blur=14, alpha=140):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle(box, fill=(0, 0, 0, alpha))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))

# ---------------- wall 2: the fireplace, under a sheet, with something sheeted above it ----------------
def wall_fire():
    im, d = wall()
    shadow(im, (196, 400, 640, 820)); shadow(im, (290, 112, 534, 330), 10, 110); d = ImageDraw.Draw(im)
    d.rectangle((180, 790, 644, 820), fill=(70, 62, 58, 255))               # hearth stone
    d.rectangle((170, 780, 654, 792), fill=(96, 88, 82, 255))
    drape(d, (190, 392, 634, 770), 3, hem=22)
    # the dark mouth of the grate shows through where the sheet sags
    d.polygon([(340, 560), (484, 560), (496, 772), (328, 772)], fill=(120, 114, 102, 255))
    d.polygon([(356, 600), (468, 600), (476, 772), (348, 772)], fill=(30, 24, 22, 255))
    for x in range(360, 470, 18): d.line((x, 700, x + 4, 772), fill=(60, 50, 44, 255), width=3)  # grate bars
    d.rectangle((300, 770, 524, 782), fill=BRASS + (255,), outline=BRASS_D + (255,), width=2)   # fender
    for x in range(304, 524, 22): d.line((x, 770, x, 782), fill=BRASS_D + (255,), width=2)
    drape(d, (296, 110, 528, 320), 7, hem=14, folds=4)                       # a mirror, or a portrait, sheeted
    d.line((412, 64, 330, 110), fill=BRASS_D + (255,), width=2); d.line((412, 64, 494, 110), fill=BRASS_D + (255,), width=2)
    save(im, 'wall-fire')

# ---------------- wall 3: the door (turn around and there it is) ----------------
DOOR = (296, 178, 528, 800)
def wall_door():
    im, d = wall()
    x0, y0, x1, y1 = DOOR
    d.rectangle((x0 - 30, y0 - 30, x1 + 30, H), fill=(28, 18, 10, 255))     # cut the wainscot for the doorway
    shadow(im, (x0 - 34, y0 - 34, x1 + 34, H), 12, 120); d = ImageDraw.Draw(im)
    # architrave
    d.rectangle((x0 - 30, y0 - 30, x1 + 30, H), fill=WOOD_L + (255,), outline=WOOD_D + (255,), width=3)
    d.rectangle((x0 - 44, y0 - 46, x1 + 44, y0 - 26), fill=WOOD_L + (255,), outline=WOOD_D + (255,), width=3)
    # transom (fanlight) above the door: dark glass, the glow is added by css
    d.rectangle((x0, y0 - 2 - 0, x1, y0), fill=WOOD_D + (255,))
    # the door leaf
    d.rectangle((x0, y0, x1, y1), fill=WOOD + (255,), outline=WOOD_D + (255,), width=4)
    for (a, b, c, e) in [(x0 + 22, y0 + 24, x1 - 22, y0 + 250), (x0 + 22, y0 + 280, x1 - 22, y0 + 380), (x0 + 22, y0 + 410, x1 - 22, y1 - 26)]:
        d.rectangle((a, b, c, e), outline=WOOD_D + (255,), width=4); d.line((a + 4, b + 4, c - 4, b + 4), fill=WOOD_L + (255,), width=2)
        d.line((a + 4, b + 4, a + 4, e - 4), fill=WOOD_L + (255,), width=2)
    for x in range(x0 + 40, x1 - 20, 34): d.line((x, y0 + 30, x - 4, y1 - 30), fill=(58, 34, 20, 255), width=1)   # grain
    # brass knob and the keyhole escutcheon
    kx, ky = x1 - 34, y0 + 340
    d.ellipse((kx - 15, ky - 15, kx + 15, ky + 15), fill=BRASS + (255,), outline=BRASS_D + (255,), width=3)
    d.ellipse((kx - 7, ky - 9, kx + 3, ky - 1), fill=BRASS_L + (255,))
    d.rounded_rectangle((kx - 11, ky + 26, kx + 11, ky + 74), 8, fill=BRASS + (255,), outline=BRASS_D + (255,), width=2)
    d.ellipse((kx - 5, ky + 36, kx + 5, ky + 46), fill=(12, 8, 6, 255)); d.polygon([(kx - 3, ky + 44), (kx + 3, ky + 44), (kx + 5, ky + 62), (kx - 5, ky + 62)], fill=(12, 8, 6, 255))
    # hinges on the left
    for hy in (y0 + 40, y1 - 70): d.rectangle((x0 - 4, hy, x0 + 10, hy + 36), fill=BRASS_D + (255,))
    # the gap under the door (light is added by css)
    d.rectangle((x0 + 4, y1 - 2, x1 - 4, y1 + 6), fill=(8, 5, 3, 255))
    # (the hook left of the door is drawn with Petunia's ring of keys: keyring.png, placed by house.js)
    save(im, 'wall-door')

# ---------------- Petunia's ring of house keys, on its own hook (left of the study door) ----------------
def keyring():
    S = 3
    w, h = 90 * S, 150 * S
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = 45 * S
    # hook screwed to the wall: rosette and a J
    d.ellipse((cx - 7 * S, 2 * S, cx + 7 * S, 16 * S), fill=BRASS_D + (255,)); d.ellipse((cx - 4 * S, 5 * S, cx + 4 * S, 13 * S), fill=BRASS + (255,))
    d.ellipse((cx - 1 * S, 8 * S, cx + 1 * S, 10 * S), fill=BRASS_D + (255,))
    d.line((cx, 16 * S, cx, 24 * S), fill=BRASS + (255,), width=3 * S); d.arc((cx - 6 * S, 18 * S, cx + 6 * S, 32 * S), 0, 180, fill=BRASS + (255,), width=3 * S)
    # keys first, so the ring sits over their bows
    IRON, IRON_D, IRON_L = (78, 74, 72), (34, 32, 32), (128, 122, 116)
    def one(length, metal, bow):
        c, dk, lt = metal
        k = Image.new('RGBA', (30 * S, (length + 30) * S), (0, 0, 0, 0)); kd = ImageDraw.Draw(k); m = 15 * S
        if bow == 'loop':
            kd.ellipse((m - 9 * S, 2 * S, m + 9 * S, 20 * S), fill=c + (255,), outline=dk + (255,), width=2 * S); kd.ellipse((m - 4 * S, 7 * S, m + 4 * S, 15 * S), fill=(0, 0, 0, 0))
        else:
            for (ox, oy) in [(-6, 14), (6, 14), (0, 6)]:
                kd.ellipse((m + (ox - 6) * S, (oy - 5) * S + 2 * S, m + (ox + 6) * S, (oy + 7) * S), fill=c + (255,), outline=dk + (255,), width=2 * S)
            kd.ellipse((m - 3 * S, 8 * S, m + 3 * S, 14 * S), fill=(0, 0, 0, 0))
        kd.rectangle((m - 2 * S, 19 * S, m + 2 * S, (length + 22) * S), fill=c + (255,), outline=dk + (255,), width=1 * S)
        kd.line((m - 1 * S, 21 * S, m - 1 * S, (length + 20) * S), fill=lt + (255,), width=1 * S)
        by = (length + 12) * S
        kd.rectangle((m + 2 * S, by, m + 10 * S, by + 10 * S), fill=c + (255,), outline=dk + (255,), width=1 * S)
        kd.rectangle((m + 5 * S, by + 3 * S, m + 8 * S, by + 10 * S), fill=(0, 0, 0, 0))
        return k
    ring_c = (cx, 37 * S); R = 13 * S
    BRS = (BRASS, BRASS_D, BRASS_L); IRN = (IRON, IRON_D, IRON_L)
    for (ang, length, metal, bow) in [(30, 58, IRN, 'loop'), (12, 76, BRS, 'trefoil'), (-6, 66, IRN, 'trefoil'), (-24, 50, BRS, 'loop')]:
        k = one(length, metal, bow)
        # hang from the bottom of the ring, swung out at an angle
        kr = k.rotate(ang, expand=True, resample=Image.BICUBIC, center=(15 * S, 4 * S))
        ax = ring_c[0] + int(math.sin(math.radians(-ang)) * R * 0.6); ay = ring_c[1] + int(R * 0.7)
        im.alpha_composite(kr, (ax - kr.width // 2, ay - 6 * S))
    d = ImageDraw.Draw(im)
    d.ellipse((ring_c[0] - R, ring_c[1] - R, ring_c[0] + R, ring_c[1] + R), outline=IRON_D + (255,), width=4 * S)
    d.ellipse((ring_c[0] - R + S, ring_c[1] - R + S, ring_c[0] + R - S, ring_c[1] + R - S), outline=IRON_L + (255,), width=1 * S)
    d.arc((cx - 6 * S, 18 * S, cx + 6 * S, 32 * S), 20, 160, fill=BRASS + (255,), width=3 * S)     # the hook passes through the ring
    im = im.crop(im.getbbox()); im = im.resize((im.width * 2 // S, im.height * 2 // S), Image.LANCZOS)   # 2x for sharp phones
    save(im, 'keyring')

# ---------------- wall 4: the bookcase, sheeted, a few spines showing at the hem ----------------
def wall_books():
    im, d = wall()
    shadow(im, (130, 80, 694, 800)); d = ImageDraw.Draw(im)
    d.rectangle((140, 88, 684, 800), fill=WOOD_D + (255,), outline=(20, 12, 6, 255), width=3)
    rnd = random.Random(11)
    x = 152
    cols = [(92, 30, 34), (40, 58, 44), (54, 44, 78), (110, 84, 40), (70, 30, 24), (36, 40, 52), (120, 100, 70)]
    while x < 672:                                                            # bottom shelf of books under the hem
        w = rnd.randint(14, 26); h = rnd.randint(100, 136); c = rnd.choice(cols)
        d.rectangle((x, 786 - h, x + w, 786), fill=c + (255,), outline=(20, 12, 6, 255), width=1)
        d.line((x + 3, 786 - h + 14, x + w - 3, 786 - h + 14), fill=BRASS_D + (255,), width=2)
        x += w + 2
    d.rectangle((140, 786, 684, 800), fill=WOOD + (255,))
    drape(d, (126, 76, 698, 650), 5, hem=28, folds=8)
    # one book has slipped out and leans against the sheet
    b = Image.new('RGBA', (40, 150), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    bd.rectangle((2, 2, 37, 147), fill=(92, 30, 34, 255), outline=(20, 12, 6, 255), width=2)
    for yy in (18, 124): bd.line((6, yy, 33, yy), fill=BRASS + (255,), width=3)
    b = b.rotate(-14, expand=True, resample=Image.BICUBIC); im.alpha_composite(b, (700, 636))
    save(im, 'wall-books')

# ---------------- the brass key on its hook, with a paper tag ----------------
def key():
    S = 3                                     # drawn big, scaled down for smooth edges
    w, h = 60 * S, 150 * S
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = 30 * S
    # hook screwed to the wall
    d.ellipse((cx - 6 * S, 2 * S, cx + 6 * S, 14 * S), fill=BRASS_D + (255,)); d.ellipse((cx - 3 * S, 5 * S, cx + 3 * S, 11 * S), fill=BRASS + (255,))
    d.line((cx, 14 * S, cx, 22 * S), fill=BRASS + (255,), width=3 * S); d.arc((cx - 6 * S, 16 * S, cx + 6 * S, 30 * S), 0, 180, fill=BRASS + (255,), width=3 * S)
    # ring
    d.ellipse((cx - 7 * S, 24 * S, cx + 7 * S, 38 * S), outline=BRASS_D + (255,), width=2 * S)
    # bow: a trefoil
    for (ox, oy) in [(-8, 50), (8, 50), (0, 40)]:
        d.ellipse((cx + (ox - 9) * S, (oy - 9) * S, cx + (ox + 9) * S, (oy + 9) * S), fill=BRASS + (255,), outline=BRASS_D + (255,), width=2 * S)
        d.ellipse((cx + (ox - 4) * S, (oy - 4) * S, cx + (ox + 4) * S, (oy + 4) * S), fill=(0, 0, 0, 0))
    d.ellipse((cx - 6 * S, 52 * S, cx + 6 * S, 64 * S), fill=BRASS + (255,), outline=BRASS_D + (255,), width=2 * S)
    # shaft
    d.rectangle((cx - 3 * S, 62 * S, cx + 3 * S, 128 * S), fill=BRASS + (255,), outline=BRASS_D + (255,), width=1 * S)
    d.line((cx - 1 * S, 64 * S, cx - 1 * S, 126 * S), fill=BRASS_L + (255,), width=1 * S)
    # bit
    d.rectangle((cx + 3 * S, 112 * S, cx + 15 * S, 128 * S), fill=BRASS + (255,), outline=BRASS_D + (255,), width=1 * S)
    d.rectangle((cx + 7 * S, 117 * S, cx + 11 * S, 128 * S), fill=(0, 0, 0, 0))
    d.ellipse((cx - 4 * S, 126 * S, cx + 4 * S, 134 * S), fill=BRASS_D + (255,))
    # the paper tag, tied to the ring by a string
    d.line((cx + 5 * S, 34 * S, cx + 18 * S, 70 * S), fill=(120, 96, 70, 255), width=1 * S)
    tag = Image.new('RGBA', (22 * S, 34 * S), (0, 0, 0, 0)); td = ImageDraw.Draw(tag)
    td.polygon([(5 * S, 0), (17 * S, 0), (22 * S, 6 * S), (22 * S, 34 * S), (0, 34 * S), (0, 6 * S)], fill=(232, 220, 190, 255), outline=(150, 128, 96, 255))
    td.ellipse((9 * S, 3 * S, 13 * S, 7 * S), fill=(150, 128, 96, 255))
    for yy in (14, 20, 26): td.line((4 * S, yy * S, 18 * S, yy * S), fill=(110, 70, 50, 200), width=1 * S)
    tag = tag.rotate(12, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(tag, (cx + 6 * S, 66 * S))
    im = im.resize((w // S * 2, h // S * 2), Image.LANCZOS)    # 120 x 300 (placed at ~50 design px wide)
    save(im, 'key')

if __name__ == '__main__':
    wall_fire(); wall_door(); wall_books(); key(); keyring()
    print('drew', sorted(os.listdir(OUT)))

# ---------------- floor (boards + rug) and ceiling (plaster + rose), square, cut into tiles by house.js ----------------
def floor():
    N = 824; im = Image.new('RGBA', (N, N), (0, 0, 0, 255)); d = ImageDraw.Draw(im); rnd = random.Random(4)
    x = 0
    while x < N:
        w = 38; c = rnd.choice([(58, 36, 20), (66, 41, 26), (52, 32, 18)])
        d.rectangle((x, 0, x + w, N), fill=c + (255,)); d.line((x + w, 0, x + w, N), fill=(34, 20, 10, 255), width=2)
        y = rnd.randint(0, 300)
        while y < N: d.line((x, y, x + w, y), fill=(34, 20, 10, 255), width=2); y += rnd.randint(260, 420)
        x += w + 2
    # rug
    r0, r1 = 150, 674
    d.rectangle((r0, r0, r1, r1), fill=(90, 26, 32, 255), outline=(138, 106, 58, 255), width=12)
    d.rectangle((r0 + 22, r0 + 22, r1 - 22, r1 - 22), outline=(58, 16, 20, 255), width=6)
    for k in range(r0 + 40, r1 - 40, 22): d.line((k, r0 + 40, k, r1 - 40), fill=(80, 22, 28, 255), width=8)
    d.ellipse((312, 312, 512, 512), fill=(122, 42, 46, 255), outline=(138, 106, 58, 255), width=6)
    d.ellipse((372, 372, 452, 452), fill=(90, 26, 32, 255))
    for k in range(r0, r1, 14): d.line((k, r0 - 12, k + 2, r0 - 2), fill=(200, 180, 140, 255), width=2); d.line((k, r1 + 2, k + 2, r1 + 12), fill=(200, 180, 140, 255), width=2)
    im = im.filter(ImageFilter.GaussianBlur(.6)); save(im, 'floor')
def ceiling():
    N = 824; im = Image.new('RGBA', (N, N), (28, 23, 27, 255)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, N - 1, N - 1), outline=(56, 46, 50, 255), width=26)          # cornice
    d.rectangle((26, 26, N - 27, N - 27), outline=(20, 16, 20, 255), width=6)
    for r, c in [(120, (40, 34, 38)), (96, (52, 44, 48)), (70, (36, 30, 34))]: d.ellipse((412 - r, 412 - r, 412 + r, 412 + r), fill=c + (255,))
    for a in range(0, 360, 30):
        x, y = 412 + 96 * math.cos(math.radians(a)), 412 + 96 * math.sin(math.radians(a)); d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(60, 52, 56, 255))
    d.ellipse((402, 402, 422, 422), fill=(176, 136, 64, 255))                           # where the gasolier hangs
    save(im, 'ceiling')
floor(); ceiling()

# ---------------- wall 2 after Ep 6 (Boon Appétit, 13 Dec 2026): the fireplace unveiled ----------------
# Marie chose: fire lit, a ship in a bottle and a framed sprig of seaweed on the mantel, a deer skull over it.
# The covered mirror has been moved aside, still under its sheet. The flames are css (house.css .h-fire).
STONE, STONE_D, STONE_L = (74, 66, 64), (44, 38, 38), (104, 94, 90)
def wall_fire_open():
    im, d = wall()
    # the mirror, moved aside, still sheeted
    shadow(im, (52, 112, 196, 330), 10, 110); d = ImageDraw.Draw(im)
    drape(d, (56, 110, 192, 320), 7, hem=12, folds=3)
    d.line((124, 64, 72, 110), fill=BRASS_D + (255,), width=2); d.line((124, 64, 176, 110), fill=BRASS_D + (255,), width=2)
    # chimney breast shadow and the surround
    shadow(im, (170, 380, 654, 820), 16, 150); d = ImageDraw.Draw(im)
    d.rectangle((196, 404, 628, 792), fill=STONE + (255,), outline=STONE_D + (255,), width=3)
    d.rectangle((206, 414, 618, 470), fill=STONE_L + (255,), outline=STONE_D + (255,), width=2)          # frieze
    for x in (300, 412, 524): d.ellipse((x - 16, 428, x + 16, 456), outline=STONE_D + (255,), width=3)   # carved roundels
    for x0 in (206, 566):                                                                          # pilasters
        d.rectangle((x0, 470, x0 + 52, 792), fill=STONE_L + (255,), outline=STONE_D + (255,), width=2)
        for yy in range(492, 780, 40): d.line((x0 + 12, yy, x0 + 40, yy), fill=STONE + (255,), width=2)
    d.rectangle((176, 388, 648, 406), fill=WOOD_L + (255,), outline=WOOD_D + (255,), width=3)           # mantel shelf
    d.rectangle((182, 406, 642, 412), fill=WOOD_D + (255,))
    # the firebox: arched opening, brick back, grate
    d.rectangle((264, 504, 560, 792), fill=(22, 14, 10, 255))
    d.pieslice((264, 440, 560, 568), 180, 360, fill=(22, 14, 10, 255))
    for yy in range(520, 790, 16):
        off = 0 if (yy // 16) % 2 else 14
        for xx in range(276 + off, 552, 28): d.rectangle((xx, yy, min(xx + 24, 548), yy + 12), fill=(58, 26, 18, 255))
    d.rectangle((300, 740, 524, 752), fill=(30, 26, 24, 255))
    for x in range(306, 524, 20): d.line((x, 712, x, 752), fill=(40, 36, 34, 255), width=5)
    d.rectangle((164, 792, 660, 820), fill=(70, 62, 58, 255)); d.rectangle((156, 784, 668, 796), fill=(96, 88, 82, 255))  # hearth
    d.rectangle((276, 770, 548, 784), fill=BRASS + (255,), outline=BRASS_D + (255,), width=2)          # fender
    for x in range(280, 548, 22): d.line((x, 770, x, 784), fill=BRASS_D + (255,), width=2)
    # the deer skull on a shield-shaped plaque over the mantel
    cx = 412
    d.polygon([(cx - 56, 208), (cx + 56, 208), (cx + 56, 300), (cx, 348), (cx - 56, 300)], fill=WOOD + (255,), outline=WOOD_D + (255,))
    BONE, BONE_D = (226, 214, 188), (150, 136, 112)
    for s in (-1, 1):                                                                              # antlers
        pts = [(cx + s * 22, 236), (cx + s * 54, 204), (cx + s * 78, 158), (cx + s * 92, 112)]
        d.line(pts, fill=BONE + (255,), width=9, joint='curve')
        d.line((cx + s * 54, 204, cx + s * 96, 196), fill=BONE + (255,), width=7)
        d.line((cx + s * 72, 170, cx + s * 110, 150), fill=BONE + (255,), width=6)
        d.line((cx + s * 84, 136, cx + s * 70, 100), fill=BONE + (255,), width=5)
        d.ellipse((cx + s * 22 - 9, 228, cx + s * 22 + 9, 246), fill=BONE_D + (255,))              # burrs
    d.polygon([(cx - 34, 230), (cx + 34, 230), (cx + 30, 262), (cx + 14, 318), (cx, 334), (cx - 14, 318), (cx - 30, 262)], fill=BONE + (255,), outline=BONE_D + (255,))
    for s in (-1, 1): d.ellipse((cx + s * 18 - 9, 248, cx + s * 18 + 9, 266), fill=(40, 30, 24, 255))   # eye sockets
    d.polygon([(cx - 6, 290), (cx + 6, 290), (cx + 3, 320), (cx - 3, 320)], fill=(60, 48, 38, 255))   # nasal
    # the ship in a bottle, on a little stand, left end of the mantel
    bx0, by0, bx1, by1 = 216, 340, 352, 384
    d.rectangle((bx0 + 20, by1, bx0 + 34, 390), fill=WOOD_D + (255,)); d.rectangle((bx1 - 40, by1, bx1 - 26, 390), fill=WOOD_D + (255,))
    d.rounded_rectangle((bx0, by0, bx1 - 22, by1), 20, fill=(70, 110, 96, 90), outline=(170, 210, 190, 200), width=3)
    d.rectangle((bx1 - 24, by0 + 13, bx1 - 4, by1 - 13), fill=(70, 110, 96, 90), outline=(170, 210, 190, 200), width=3)
    d.rectangle((bx1 - 6, by0 + 14, bx1 + 4, by1 - 14), fill=(150, 110, 70, 255))                     # cork
    d.polygon([(242, 372), (316, 372), (306, 380), (250, 380)], fill=(70, 44, 26, 255))                # hull
    d.line((262, 372, 262, 346), fill=(60, 40, 24, 255), width=2); d.line((290, 372, 296, 350), fill=(60, 40, 24, 255), width=2)  # one mast leaning
    d.polygon([(263, 350), (263, 368), (282, 366)], fill=(220, 210, 186, 255)); d.polygon([(295, 354), (293, 368), (309, 366)], fill=(200, 190, 166, 255))
    d.line((246, 381, 312, 381), fill=(80, 130, 140, 200), width=2)                                    # painted sea
    # the framed sprig of seaweed, propped at the right end
    fx0, fy0, fx1, fy1 = 500, 296, 590, 388
    d.polygon([(fx0, fy0), (fx1, fy0 + 4), (fx1, fy1), (fx0, fy1)], fill=(232, 222, 196, 255), outline=WOOD_D + (255,))
    d.rectangle((fx0, fy0, fx1, fy1), outline=(120, 84, 44, 255), width=7)
    # rockweed: wavy olive-brown strands with little air bladders, pressed flat
    rnd = random.Random(9); sx = (fx0 + fx1) // 2
    for k, (dx, ln) in enumerate([(-14, 52), (0, 66), (12, 58), (-4, 40), (20, 38)]):
        pts = []
        for i in range(12):
            t = i / 11; y = fy1 - 12 - t * ln; x = sx + dx * t + 5 * math.sin(t * 7 + k)
            pts.append((x, y))
        d.line(pts, fill=(104, 78, 34, 255), width=3, joint='curve')
        for j in (4, 7, 10):
            x, y = pts[j]; d.ellipse((x - 3, y - 4, x + 3, y + 4), fill=(126, 98, 44, 255), outline=(80, 58, 24, 255))
    save(im, 'wall-fire-open')
wall_fire_open()

# ---------------- paintings (9 Dec): Uncle Mortimer (eyes follow you; pupils are added by house.js) ----------------
MORT_EYES = [(83, 118), (117, 118)]          # eye centres in the 200 x 290 portrait, design px (pupils placed from these)
def portrait_mortimer():
    S = 4; W0, H0 = 200, 290
    im = Image.new('RGBA', (W0 * S, H0 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def B(x0, y0, x1, y1): return (x0 * S, y0 * S, x1 * S, y1 * S)
    # gilt oval frame
    d.ellipse(B(0, 0, 200, 290), fill=(120, 88, 36, 255)); d.ellipse(B(6, 6, 194, 284), fill=(196, 156, 74, 255))
    d.ellipse(B(12, 12, 188, 278), fill=(98, 70, 28, 255)); d.ellipse(B(18, 18, 182, 272), fill=(28, 26, 30, 255))
    # canvas: murky green-brown background with a vignette
    bg = Image.new('RGBA', im.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(bg)
    for r in range(40, 0, -1):
        t = r / 40; c = (int(30 + 40 * (1 - t)), int(34 + 34 * (1 - t)), int(26 + 18 * (1 - t)), 255)
        bd.ellipse(B(100 - 82 * t, 145 - 125 * t, 100 + 82 * t, 145 + 125 * t), fill=c)
    mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).ellipse(B(18, 18, 182, 272), fill=255)
    im.paste(bg, (0, 0), mask); d = ImageDraw.Draw(im)
    SKIN, SKIN_D, SKIN_L = (196, 168, 140, 255), (150, 120, 96, 255), (222, 200, 176, 255)
    # coat and shoulders
    d.polygon([(30 * S, 272 * S), (40 * S, 210 * S), (72 * S, 188 * S), (128 * S, 188 * S), (160 * S, 210 * S), (170 * S, 272 * S)], fill=(18, 16, 20, 255))
    # high white collar, black cravat, a pin
    d.polygon([(78 * S, 178 * S), (100 * S, 206 * S), (122 * S, 178 * S), (126 * S, 196 * S), (100 * S, 224 * S), (74 * S, 196 * S)], fill=(226, 220, 204, 255))
    d.polygon([(88 * S, 200 * S), (112 * S, 200 * S), (106 * S, 236 * S), (94 * S, 236 * S)], fill=(30, 22, 30, 255))
    d.ellipse(B(97, 212, 103, 218), fill=(150, 30, 40, 255))
    # neck and head (long, gaunt, bald), mutton-chop whiskers
    d.rectangle(B(86, 160, 114, 186), fill=SKIN_D)
    d.ellipse(B(62, 60, 138, 178), fill=SKIN)
    d.ellipse(B(70, 62, 120, 96), fill=SKIN_L)                          # shine on the dome
    for side in (-1, 1):
        cx = 100 + side * 34
        d.polygon([(cx * S, 112 * S), ((cx + side * 6) * S, 120 * S), ((cx + side * 4) * S, 162 * S), ((100 + side * 14) * S, 172 * S), ((100 + side * 22) * S, 150 * S)], fill=(176, 172, 164, 255))
    # brows, eye whites (the pupils are separate), bags, nose, a thin unhappy mouth
    for (ex, ey) in MORT_EYES:
        d.polygon([((ex - 12) * S, (ey - 9) * S), ((ex + 12) * S, (ey - 12) * S), ((ex + 12) * S, (ey - 8) * S), ((ex - 12) * S, (ey - 5) * S)], fill=(150, 146, 140, 255))
        d.ellipse(B(ex - 9, ey - 5, ex + 9, ey + 5), fill=(226, 222, 206, 255), outline=SKIN_D, width=S)
        d.arc(B(ex - 9, ey + 2, ex + 9, ey + 10), 20, 160, fill=SKIN_D, width=S)
    d.polygon([(100 * S, 120 * S), (94 * S, 146 * S), (104 * S, 148 * S)], fill=SKIN_D)
    d.line([(88 * S, 160 * S), (112 * S, 158 * S)], fill=(110, 60, 56, 255), width=2 * S)
    # craquelure: fine cracks over the paint
    rnd = random.Random(5)
    for _ in range(70):
        x, y = rnd.randint(24, 176), rnd.randint(24, 266)
        if ((x - 100) / 82) ** 2 + ((y - 145) / 125) ** 2 < 1:
            d.line([(x * S, y * S), ((x + rnd.randint(-6, 6)) * S, (y + rnd.randint(-6, 6)) * S)], fill=(0, 0, 0, 60), width=1)
    # keep the painting inside the oval, then put the gilt frame back on top (his shoulders were escaping)
    inner = Image.new('L', im.size, 0); ImageDraw.Draw(inner).ellipse(B(18, 18, 182, 272), fill=255)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.paste(im, (0, 0), inner); im = out; d = ImageDraw.Draw(im)
    d.ellipse(B(0, 0, 200, 290), outline=(120, 88, 36, 255), width=6 * S)
    d.ellipse(B(6, 6, 194, 284), outline=(196, 156, 74, 255), width=6 * S)
    d.ellipse(B(12, 12, 188, 278), outline=(98, 70, 28, 255), width=6 * S)
    # brass plate
    d.rounded_rectangle(B(66, 276, 134, 290), 2 * S, fill=(196, 156, 74, 255), outline=(98, 70, 28, 255), width=S)
    im = im.resize((W0 * 2, H0 * 2), Image.LANCZOS)
    ImageDraw.Draw(im).text((200, 566), 'MORTIMER', fill=(70, 46, 16, 255), anchor='mm', font=__import__('PIL.ImageFont', fromlist=['x']).truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 15))
    save(im, 'portrait-mortimer')

# ---------------- paintings: Boon Island light at sea (the sea changes whenever you look away; house.js swaps the 4 states) ----------------
def seascape(state):
    S = 4; W0, H0 = 220, 170
    im = Image.new('RGBA', (W0 * S, H0 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def B(x0, y0, x1, y1): return (x0 * S, y0 * S, x1 * S, y1 * S)
    d.rectangle(B(0, 0, 220, 170), fill=(42, 26, 14, 255)); d.rectangle(B(5, 5, 215, 165), fill=(150, 112, 50, 255)); d.rectangle(B(10, 10, 210, 160), fill=(70, 46, 20, 255))
    sky = {'calm': (120, 128, 140), 'storm': (46, 50, 62), 'ship': (100, 104, 120), 'empty': (150, 140, 130)}[state]
    sea = {'calm': (60, 84, 96), 'storm': (30, 42, 50), 'ship': (50, 70, 84), 'empty': (90, 96, 98)}[state]
    for i in range(70):
        t = i / 70; c = tuple(int(sky[k] * (1 - .35 * t)) for k in range(3)) + (255,)
        d.rectangle(B(14, 14 + i, 206, 15 + i), fill=c)
    d.rectangle(B(14, 84, 206, 156), fill=sea + (255,))
    rnd = random.Random(7 if state != 'storm' else 9)
    for _ in range(60 if state == 'storm' else 30):
        x, y = rnd.randint(16, 200), rnd.randint(88, 152); l = rnd.randint(4, 14)
        d.line([(x * S, y * S), ((x + l) * S, y * S)], fill=(200, 210, 214, 120 if state != 'storm' else 200), width=S)
    # the rock and the lighthouse
    d.polygon([(120 * S, 100 * S), (150 * S, 86 * S), (186 * S, 92 * S), (200 * S, 104 * S)], fill=(40, 36, 34, 255))
    d.polygon([(156 * S, 88 * S), (160 * S, 44 * S), (170 * S, 44 * S), (174 * S, 88 * S)], fill=(214, 206, 190, 255))
    d.rectangle(B(158, 36, 172, 44), fill=(30, 30, 30, 255)); d.polygon([(156 * S, 36 * S), (165 * S, 28 * S), (174 * S, 36 * S)], fill=(30, 30, 30, 255))
    lit = state in ('storm', 'ship')
    d.rectangle(B(160, 38, 170, 43), fill=(255, 226, 120, 255) if lit else (90, 90, 90, 255))
    if lit:
        beam = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(beam).polygon([(165 * S, 40 * S), (40 * S, 24 * S), (40 * S, 58 * S)], fill=(255, 230, 150, 60))
        im.alpha_composite(beam); d = ImageDraw.Draw(im)
    if state == 'storm':
        d.line([(60 * S, 14 * S), (52 * S, 40 * S), (64 * S, 44 * S), (54 * S, 74 * S)], fill=(236, 236, 255, 255), width=2 * S)
    if state == 'ship':                                                  # a small ship, coming too close
        d.polygon([(54 * S, 104 * S), (96 * S, 104 * S), (90 * S, 112 * S), (60 * S, 112 * S)], fill=(30, 22, 18, 255))
        d.line([(74 * S, 104 * S), (74 * S, 64 * S)], fill=(30, 22, 18, 255), width=2 * S)
        d.polygon([(76 * S, 68 * S), (92 * S, 84 * S), (76 * S, 98 * S)], fill=(200, 194, 176, 255))
    if state == 'empty':                                                  # someone standing on the rock
        d.rectangle(B(140, 76, 143, 90), fill=(16, 14, 14, 255)); d.ellipse(B(139, 72, 144, 77), fill=(16, 14, 14, 255))
    im = im.resize((W0 * 2, H0 * 2), Image.LANCZOS)
    save(im, 'seascape-' + state)

# ---------------- by the fireplace (9 Dec, Marie): a wingback armchair; a small table with a craft basket and a kerosene lamp ----------------
def armchair():
    S = 4; W0, H0 = 180, 300
    im = Image.new('RGBA', (W0 * S, H0 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(*pts): return [(x * S, y * S) for (x, y) in pts]
    V, VD, VL = (92, 26, 36, 255), (58, 14, 22, 255), (124, 44, 54, 255)
    WD, WM = (34, 20, 12, 255), (78, 48, 26, 255)
    # legs
    for x in (26, 146): d.polygon(P((x, 262), (x + 10, 262), (x + 7, 298), (x + 3, 298)), fill=WM, outline=WD)
    # back with wings
    d.rounded_rectangle([30 * S, 10 * S, 150 * S, 200 * S], 26 * S, fill=V, outline=VD, width=2 * S)
    d.polygon(P((30, 40), (6, 58), (8, 190), (34, 200)), fill=VD); d.polygon(P((150, 40), (174, 58), (172, 190), (146, 200)), fill=VD)
    # buttons on the back (tufting)
    for yy in (52, 92, 132):
        for xx in (60, 90, 120): d.ellipse(P((xx - 2.5, yy - 2.5), (xx + 2.5, yy + 2.5)), fill=VD)
    d.ellipse(P((48, 22), (100, 46)), fill=VL)
    # arms (scrolled), seat cushion, skirt
    for (x0, x1) in ((0, 40), (140, 180)):
        d.rounded_rectangle([x0 * S, 168 * S, x1 * S, 262 * S], 12 * S, fill=V, outline=VD, width=2 * S)
        d.ellipse(P((x0 + 2, 160), (x1 - 2, 196)), fill=VL, outline=VD, width=2 * S)
    d.rounded_rectangle([36 * S, 196 * S, 144 * S, 236 * S], 10 * S, fill=VL, outline=VD, width=2 * S)
    d.rectangle([6 * S, 236 * S, 174 * S, 264 * S], fill=V, outline=VD, width=2 * S)
    for x in range(12, 172, 8): d.ellipse(P((x - 1.5, 238), (x + 1.5, 241)), fill=(200, 160, 80, 255))
    # a knitted throw slung over the back corner and down the right arm (10 Dec: the old flat
    # rectangle read as "a weird green patch"). Soft draped edges, knit rows that follow the folds,
    # a fringe at the hem, and the knitting needles still in the unfinished top edge.
    G, GD, GL, GS = (78, 104, 70), (44, 62, 40), (104, 134, 92), (170, 140, 80)
    def wav(x0, x1, y, amp, n=24, ph=0.0):
        return [(x0 + (x1 - x0) * i / n, y + amp * math.sin(i / n * math.pi * 3 + ph)) for i in range(n + 1)]
    top = [(118, 34), (130, 26), (144, 30), (156, 40), (166, 52)]
    right = [(170, 80), (176, 130), (178, 176), (176, 220), (174, 246)]
    hem = list(reversed(wav(132, 174, 250, 3.5)))
    left = [(128, 214), (134, 186), (140, 150), (136, 110), (126, 70)]
    body = top + right + hem + left
    d.polygon(P(*body), fill=G + (255,), outline=GD + (255,))
    # shading: the fold where it turns over the arm, and a shadow down the inside edge
    d.polygon(P(*(wav(137, 176, 154, 2.5, 12) + list(reversed(wav(135, 177, 172, 3, 12, 1.0))))), fill=(60, 82, 54, 255))
    d.line(P(*wav(135, 177, 172, 3, 12, 1.0)), fill=GD + (255,), width=S)
    d.polygon(P((128, 70), (136, 110), (140, 150), (146, 150), (142, 108), (134, 66)), fill=(60, 82, 54, 255))
    # knit rows (little V stitches) that bend with the drape
    for row, yy in enumerate(range(44, 246, 7)):
        if 150 <= yy <= 178: continue
        x0 = 132 if yy < 120 else 140 if yy < 150 else 134
        x1 = 166 if yy < 70 else 172
        for k, xx in enumerate(range(int(x0), int(x1), 5)):
            sag = 2.2 * math.sin((xx - x0) / max(1, x1 - x0) * math.pi)
            y0 = yy + sag
            d.line(P((xx, y0), (xx + 2.5, y0 + 3)), fill=GL + (255,), width=S)
            d.line(P((xx + 2.5, y0 + 3), (xx + 5, y0)), fill=GL + (255,), width=S)
    # two ochre stripes near the hem
    for yy in (226, 234):
        d.line(P(*wav(134, 175, yy, 1.8, 12)), fill=GS + (255,), width=2 * S)
    # fringe
    for i, (x, y) in enumerate(wav(134, 172, 250, 3.5, 16)):
        d.line(P((x, y), (x + (1 if i % 2 else -1), y + 10)), fill=GD + (255,), width=S)
    # the unfinished edge: two needles poking out of the top, a strand of yarn to the ball on the seat
    d.line(P((116, 40), (150, 14)), fill=(190, 190, 196, 255), width=2 * S); d.ellipse(P((147, 10), (153, 16)), fill=(150, 112, 44, 255))
    d.line(P((124, 42), (162, 22)), fill=(190, 190, 196, 255), width=2 * S); d.ellipse(P((159, 18), (165, 24)), fill=(150, 112, 44, 255))
    d.line(P((126, 70), (118, 120), (112, 180), (108, 206)), fill=GL + (255,), width=S)
    d.ellipse(P((98, 200), (118, 220)), fill=G + (255,), outline=GD + (255,), width=S)
    d.arc(P((101, 203), (115, 217)), 200, 340, fill=GL + (255,), width=S)
    d.arc(P((101, 203), (115, 217)), 20, 160, fill=GL + (255,), width=S)
    im = im.resize((W0 * 2, H0 * 2), Image.LANCZOS); save(im, 'armchair')

def sidetable():
    S = 4; W0, H0 = 150, 220
    im = Image.new('RGBA', (W0 * S, H0 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(*pts): return [(x * S, y * S) for (x, y) in pts]
    WD, WM, WL = (34, 20, 12, 255), (86, 54, 30, 255), (124, 84, 48, 255)
    # pedestal table: round top seen edge-on, turned column, three feet
    d.polygon(P((70, 132), (80, 132), (84, 200), (66, 200)), fill=WM, outline=WD)
    d.ellipse(P((62, 150), (88, 164)), fill=WL, outline=WD)
    for (a, b) in (((66, 196), (34, 218)), ((84, 196), (116, 218)), ((72, 200), (76, 220))):
        d.line(P(a, b), fill=WM, width=6 * S); d.line(P(a, b), fill=WD, width=S)
    d.ellipse(P((10, 118), (140, 140)), fill=WD); d.rectangle(P((10, 126), (140, 132)), fill=WM); d.ellipse(P((10, 114), (140, 134)), fill=WL, outline=WD, width=S)
    # lace doily
    d.ellipse(P((24, 118), (126, 132)), fill=(232, 222, 200, 255))
    for k in range(14):
        x = 26 + k * 7.2; d.ellipse(P((x, 128), (x + 5, 133)), fill=(232, 222, 200, 255))
    # craft basket (wicker) with yarn balls and needles, a pair of scissors hanging out
    d.polygon(P((18, 92), (78, 92), (72, 124), (24, 124)), fill=(160, 120, 70, 255), outline=(90, 62, 30, 255))
    for yy in range(96, 124, 5): d.line(P((20, yy), (76, yy)), fill=(120, 86, 46, 255), width=S)
    d.arc(P((20, 64), (76, 116)), 190, 350, fill=(120, 86, 46, 255), width=3 * S)               # handle
    for (cx, cy, r, c) in ((34, 88, 10, (140, 30, 44)), (52, 86, 11, (70, 96, 64)), (66, 90, 9, (200, 180, 140))):
        d.ellipse(P((cx - r, cy - r), (cx + r, cy + r)), fill=c + (255,), outline=tuple(int(v * .7) for v in c) + (255,), width=S)
        d.arc(P((cx - r + 3, cy - r + 3), (cx + r - 3, cy + r - 3)), 200, 340, fill=tuple(min(255, int(v * 1.3)) for v in c) + (255,), width=S)
    d.line(P((44, 96), (30, 60)), fill=(190, 190, 196, 255), width=2 * S); d.line(P((48, 96), (40, 58)), fill=(190, 190, 196, 255), width=2 * S)
    # kerosene lamp: brass foot, glass font with oil, burner, tall chimney (the flame and glow are added by css)
    d.ellipse(P((92, 110), (130, 120)), fill=(150, 112, 44, 255), outline=(96, 68, 24, 255), width=S)
    d.polygon(P((104, 110), (118, 110), (114, 96), (108, 96)), fill=(176, 136, 60, 255))
    d.ellipse(P((96, 72), (126, 100)), fill=(170, 210, 190, 170), outline=(220, 236, 230, 220), width=S)
    d.ellipse(P((99, 84), (123, 99)), fill=(214, 170, 70, 200))                              # the oil
    d.rectangle(P((104, 64), (118, 74)), fill=(176, 136, 60, 255), outline=(96, 68, 24, 255))
    d.polygon(P((105, 64), (117, 64), (121, 46), (117, 20), (105, 20), (101, 46)), fill=(230, 240, 236, 70), outline=(240, 246, 244, 200))
    d.line(P((106, 24), (104, 46)), fill=(255, 255, 255, 140), width=S)
    im = im.resize((W0 * 2, H0 * 2), Image.LANCZOS); save(im, 'sidetable')

# ---------------- a braided hearth rug (lies on the floor in front of the fireplace; house.js lays it flat) ----------------
def hearthrug():
    S = 4; W0, H0 = 300, 200
    im = Image.new('RGBA', (W0 * S, H0 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cols = [(90, 26, 34), (150, 120, 80), (60, 74, 58), (110, 40, 44), (170, 140, 96), (70, 30, 36), (130, 100, 64), (52, 62, 50), (96, 30, 36)]
    for k, c in enumerate(cols):
        m = k * 10
        d.ellipse(((4 + m) * S, (4 + m) * S, (W0 - 4 - m) * S, (H0 - 4 - m) * S), fill=c + (255,))
        if k < len(cols) - 1:
            for t in range(0, 360, 6):
                import math as _m
                a = _m.radians(t); rx = (W0 - 8 - 2 * m) / 2 - 3; ry = (H0 - 8 - 2 * m) / 2 - 3
                x = W0 / 2 + _m.cos(a) * rx; y = H0 / 2 + _m.sin(a) * ry
                d.line(((x - 1.5) * S, (y - 1.5) * S, (x + 1.5) * S, (y + 1.5) * S), fill=tuple(int(v * .75) for v in c) + (255,), width=S)
    im = im.resize((W0 * 2, H0 * 2), Image.LANCZOS); save(im, 'hearthrug')
