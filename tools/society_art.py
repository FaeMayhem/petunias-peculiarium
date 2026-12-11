# Draws the art for the Lantern & Lancet Society (assets/society/*.png): the open desk drawer seen from above,
# and the guest room upstairs (three wallpapers, three quilts, three lamps, the furniture).
# Same flat, chunky style and palette as tools/house_art.py and tools/scene_art.py.
# Run: python3 tools/society_art.py   (needs Pillow)
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'society'); os.makedirs(OUT, exist_ok=True)
W, H = 824, 820
WOOD, WOOD_D, WOOD_L = (66, 40, 24), (40, 24, 14), (98, 64, 38)
BRASS, BRASS_D, BRASS_L = (176, 136, 64), (120, 88, 36), (226, 190, 110)
A = 255
def save(im, name): im.save(os.path.join(OUT, name + '.png'), optimize=True)
def shadow(im, box, blur=12, alpha=120, ellipse=False):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    (d.ellipse if ellipse else d.rectangle)(box, fill=(0, 0, 0, alpha))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))

# ---------------- the drawer, pulled out, seen from above ----------------
def drawer():
    w, h = 824, 520
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h), fill=WOOD_D + (A,))
    d.rectangle((14, 0, w - 14, h - 70), fill=WOOD + (A,))                         # the drawer's sides
    d.rectangle((40, 0, w - 40, h - 96), fill=(34, 58, 44, A))                    # green baize lining
    rnd = random.Random(4)
    for _ in range(2600):                                                         # the nap of the baize
        x, y = rnd.randrange(40, w - 40), rnd.randrange(0, h - 96)
        c = rnd.choice([(40, 66, 50), (30, 52, 40), (44, 70, 54)]); d.point((x, y), fill=c + (A,))
    for y in range(0, h - 96, 3): d.line((40, y, 52, y), fill=(24, 40, 30, A))     # shadow under the side
    d.rectangle((40, 0, w - 40, 18), fill=(20, 32, 24, A))                        # the dark far end, under the desk
    d.rectangle((14, 0, 40, h - 70), fill=WOOD_L + (A,)); d.rectangle((w - 40, 0, w - 14, h - 70), fill=WOOD_L + (A,))
    for x in (27, w - 27):
        for y in range(10, h - 80, 26): d.line((x - 5, y, x + 5, y + 6), fill=WOOD + (A,), width=1)   # grain
    # the drawer front, its top edge toward you
    d.rectangle((0, h - 96, w, h), fill=WOOD + (A,), outline=WOOD_D + (A,), width=3)
    d.rectangle((0, h - 96, w, h - 84), fill=WOOD_L + (A,))
    for y in range(h - 78, h - 4, 9): d.line((10, y, w - 10, y + rnd.randint(-2, 2)), fill=(58, 34, 20, A), width=1)
    cx = w // 2                                                                   # brass pull
    d.rounded_rectangle((cx - 70, h - 60, cx + 70, h - 36), 10, fill=BRASS + (A,), outline=BRASS_D + (A,), width=3)
    d.line((cx - 60, h - 54, cx + 60, h - 54), fill=BRASS_L + (A,), width=2)
    for x in (cx - 82, cx + 82): d.ellipse((x - 8, h - 56, x + 8, h - 40), fill=BRASS_D + (A,))
    save(im, 'drawer')

# ---------------- the guest room ----------------
FLOOR_Y, RAIL_Y = 662, 600
PAPERS = {
    'damask': ((38, 54, 44), (46, 64, 52), (92, 120, 96)),      # bottle green damask
    'stripe': ((58, 34, 48), (70, 42, 58), (120, 80, 98)),      # plum stripe
    'moth':   ((52, 52, 58), (60, 60, 66), (140, 136, 120)),    # grey with pale moths
}
def paper(d, kind):
    c1, c2, m = PAPERS[kind]
    d.rectangle((0, 0, W, RAIL_Y), fill=c1 + (A,))
    if kind == 'stripe':
        for x in range(0, W, 48): d.rectangle((x, 0, x + 16, RAIL_Y), fill=c2 + (A,)); d.line((x + 30, 0, x + 30, RAIL_Y), fill=m + (A,), width=1)
    elif kind == 'damask':
        for y in range(40, RAIL_Y, 96):
            for x in range(36 + (y // 96 % 2) * 48, W, 96):
                d.polygon([(x, y - 30), (x + 18, y), (x, y + 30), (x - 18, y)], outline=m + (A,), width=2)
                d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=m + (A,))
                d.arc((x - 30, y - 10, x - 6, y + 20), 200, 340, fill=c2 + (A,), width=3); d.arc((x + 6, y - 10, x + 30, y + 20), 200, 340, fill=c2 + (A,), width=3)
    else:   # moths
        for y in range(44, RAIL_Y, 88):
            for x in range(30 + (y // 88 % 2) * 44, W, 88):
                d.polygon([(x, y), (x - 16, y - 10), (x - 18, y + 2), (x - 6, y + 8)], fill=m + (A,))
                d.polygon([(x, y), (x + 16, y - 10), (x + 18, y + 2), (x + 6, y + 8)], fill=m + (A,))
                d.line((x, y - 6, x, y + 10), fill=c1 + (A,), width=3)
                d.line((x - 2, y - 6, x - 6, y - 12), fill=m + (A,)); d.line((x + 2, y - 6, x + 6, y - 12), fill=m + (A,))
    d.rectangle((0, 50, W, 58), fill=(70, 46, 30, A))                             # picture rail

def room(kind):
    im = Image.new('RGBA', (W, H), (0, 0, 0, A)); d = ImageDraw.Draw(im)
    paper(d, kind)
    # wainscot and chair rail
    d.rectangle((0, RAIL_Y, W, FLOOR_Y), fill=WOOD + (A,))
    d.rectangle((0, RAIL_Y - 6, W, RAIL_Y + 6), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2)
    for x in range(14, W, 136): d.rectangle((x, RAIL_Y + 16, x + 116, FLOOR_Y - 12), outline=WOOD_D + (A,), width=3)
    # floorboards, running away from you
    d.rectangle((0, FLOOR_Y, W, H), fill=(58, 38, 26, A))
    for i, y in enumerate(range(FLOOR_Y, H, 22)):
        d.line((0, y, W, y), fill=(40, 26, 16, A), width=2)
        off = (i * 157) % 240
        for x in range(off, W, 240): d.line((x, y, x, y + 22), fill=(40, 26, 16, A), width=2)
    d.rectangle((0, FLOOR_Y - 4, W, FLOOR_Y + 2), fill=WOOD_D + (A,))                # skirting
    # a rag rug
    shadow(im, (300, 760, 640, 812), 6, 90, True); d = ImageDraw.Draw(im)
    for k, c in enumerate([(120, 60, 50), (150, 126, 90), (70, 80, 96), (120, 60, 50)]):
        d.ellipse((300 + k * 14, 756 + k * 5, 640 - k * 14, 808 - k * 5), outline=c + (A,), width=6)
    # the window: night outside, a sliver of moon, curtains
    wx0, wy0, wx1, wy1 = 46, 104, 196, 372
    shadow(im, (wx0 - 10, wy0 - 6, wx1 + 10, wy1 + 16), 8, 120); d = ImageDraw.Draw(im)
    d.rectangle((wx0, wy0, wx1, wy1), fill=(18, 24, 44, A))
    rnd = random.Random(9)
    for _ in range(26): x, y = rnd.randrange(wx0 + 4, wx1 - 4), rnd.randrange(wy0 + 4, wy1 - 60); d.point((x, y), fill=(220, 220, 200, A))
    d.ellipse((wx1 - 60, wy0 + 26, wx1 - 30, wy0 + 56), fill=(236, 228, 196, A)); d.ellipse((wx1 - 52, wy0 + 22, wx1 - 24, wy0 + 52), fill=(18, 24, 44, A))
    for x in range(wx0, wx1, 30): d.polygon([(x, wy1), (x + 14, wy1 - 50 - rnd.randint(0, 40)), (x + 30, wy1)], fill=(30, 30, 40, A))   # rooftops
    d.rectangle((wx0, wy0, wx1, wy1), outline=WOOD_D + (A,), width=8)
    d.line(((wx0 + wx1) // 2, wy0, (wx0 + wx1) // 2, wy1), fill=WOOD_D + (A,), width=5); d.line((wx0, (wy0 + wy1) // 2, wx1, (wy0 + wy1) // 2), fill=WOOD_D + (A,), width=5)
    d.rectangle((wx0 - 14, wy1, wx1 + 14, wy1 + 12), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2)   # sill
    d.rectangle((wx0 - 26, wy0 - 30, wx1 + 26, wy0 - 22), fill=BRASS_D + (A,))                     # curtain rod
    for side in (0, 1):
        x0 = wx0 - 24 if side == 0 else wx1 - 22
        pts = [(x0, wy0 - 22), (x0 + 46, wy0 - 22), (x0 + (36 if side == 0 else 10), wy1 + 40), (x0 + (6 if side == 0 else 40), wy1 + 40)]
        d.polygon(pts, fill=(96, 28, 34, A))
        for k in range(3): d.line((x0 + 10 + k * 12, wy0 - 20, x0 + 10 + k * 12 + (6 if side == 0 else -6), wy1 + 36), fill=(70, 18, 24, A), width=3)
    # the mirror (oval, gilt frame); stickers go round it on the page
    mx0, my0, mx1, my1 = 252, 112, 384, 322
    shadow(im, (mx0 - 6, my0, mx1 + 6, my1 + 10), 8, 110, True); d = ImageDraw.Draw(im)
    d.ellipse((mx0, my0, mx1, my1), fill=BRASS_D + (A,)); d.ellipse((mx0 + 6, my0 + 6, mx1 - 6, my1 - 6), fill=BRASS + (A,))
    d.ellipse((mx0 + 14, my0 + 14, mx1 - 14, my1 - 14), fill=(120, 132, 140, A))
    d.ellipse((mx0 + 18, my0 + 18, mx1 - 18, my1 - 18), fill=(84, 96, 106, A))
    d.line((mx0 + 34, my0 + 50, mx0 + 54, my0 + 30), fill=(170, 184, 190, A), width=4); d.line((mx0 + 38, my0 + 70, mx0 + 70, my0 + 38), fill=(140, 154, 162, A), width=2)
    d.polygon([((mx0 + mx1) // 2 - 12, my0 + 2), ((mx0 + mx1) // 2, my0 - 14), ((mx0 + mx1) // 2 + 12, my0 + 2)], fill=BRASS + (A,))
    # the specimen shelf: two boards on brackets, room for ten jars
    for sy in (236, 356):
        shadow(im, (462, sy, 800, sy + 22), 6, 120); d = ImageDraw.Draw(im)
        d.rectangle((462, sy, 800, sy + 12), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2)
        for bx in (486, 776): d.polygon([(bx - 6, sy + 12), (bx + 6, sy + 12), (bx + 6, sy + 44), (bx - 6, sy + 20)], fill=WOOD + (A,))
    d.rectangle((520, 110, 742, 150), fill=WOOD_D + (A,)); d.rectangle((524, 114, 738, 146), fill=(222, 210, 180, A))   # a label board
    save(im, 'room-' + kind)

def bed(quilt):
    w, h = 400, 300
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    shadow(im, (10, 270, 392, 298), 8, 130, True); d = ImageDraw.Draw(im)
    # headboard at the right, footboard at the left (iron bedstead, painted black)
    IRON, IRON_L = (30, 28, 30), (70, 66, 70)
    for x0, top in ((350, 10), (10, 110)):
        d.rectangle((x0, top, x0 + 12, 290), fill=IRON + (A,)); d.rectangle((x0 + 30, top + 10, x0 + 40, 290), fill=IRON + (A,))
        d.arc((x0 - 4, top - 10, x0 + 44, top + 38), 180, 360, fill=IRON + (A,), width=6)
        d.ellipse((x0 + 1, top - 6, x0 + 11, top + 4), fill=BRASS + (A,)); d.ellipse((x0 + 29, top + 4, x0 + 41, top + 14), fill=BRASS + (A,))
        for k in range(3): d.line((x0 + 12, top + 40 + k * 40, x0 + 30, top + 40 + k * 40), fill=IRON_L + (A,), width=3)
    # mattress and pillow
    d.rectangle((40, 170, 352, 236), fill=(214, 206, 188, A))
    d.rounded_rectangle((272, 132, 352, 176), 14, fill=(236, 230, 214, A), outline=(190, 182, 166, A), width=2)
    # the quilt, drawn over the mattress and hanging down
    qx0, qy0, qx1, qy1 = 30, 160, 330, 262
    q = Image.new('RGBA', (w, h), (0, 0, 0, 0)); qd = ImageDraw.Draw(q)
    rnd = random.Random(len(quilt))
    if quilt == 'crazy':          # crazy quilt: odd patches with gold stitching
        cols = [(110, 40, 50), (60, 70, 100), (150, 120, 60), (70, 90, 60), (90, 50, 90), (40, 40, 44)]
        x = qx0
        while x < qx1:
            y = qy0; pw = rnd.randint(30, 60)
            while y < qy1:
                ph = rnd.randint(24, 44); qd.rectangle((x, y, x + pw, y + ph), fill=rnd.choice(cols) + (A,))
                for k in range(x + 3, x + pw, 7): qd.point((k, y + 1), fill=BRASS_L + (A,))
                y += ph
            for k in range(qy0, qy1, 7): qd.point((x + 1, k), fill=BRASS_L + (A,))
            x += pw
    elif quilt == 'star':         # a red and white star quilt
        qd.rectangle((qx0, qy0, qx1, qy1), fill=(232, 224, 206, A))
        for cx in range(qx0 + 30, qx1, 60):
            for cy in range(qy0 + 28, qy1 + 30, 56):
                pts = []
                for k in range(16):
                    r = 22 if k % 2 == 0 else 9; a = math.pi * k / 8
                    pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
                qd.polygon(pts, fill=(156, 36, 40, A))
    else:                         # black velvet with a band of embroidered vines
        qd.rectangle((qx0, qy0, qx1, qy1), fill=(26, 22, 28, A))
        for y in (qy0 + 20, qy1 - 22):
            for x in range(qx0 + 6, qx1 - 6, 18):
                qd.arc((x, y - 6, x + 18, y + 6), 0, 180, fill=(120, 30, 46, A), width=2); qd.ellipse((x + 7, y - 9, x + 11, y - 5), fill=(170, 60, 70, A))
        for _ in range(60): qd.point((rnd.randrange(qx0, qx1), rnd.randrange(qy0, qy1)), fill=(52, 46, 58, A))
    mask = Image.new('L', (w, h), 0); ImageDraw.Draw(mask).polygon([(qx0, qy0 + 6), (qx1, qy0), (qx1 + 6, qy1), (qx0 - 6, qy1 + 6)], fill=255)
    im.paste(q, (0, 0), mask); d = ImageDraw.Draw(im)
    d.line((qx0, qy0 + 6, qx1, qy0), fill=(255, 255, 255, 60), width=3)               # the turned-down edge catches the light
    d.rectangle((40, 236, 352, 250), fill=IRON + (A,))                                  # side rail
    save(im, 'bed-' + quilt)

def nightstand():
    w, h = 120, 170
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    shadow(im, (6, 150, 114, 168), 6, 130, True); d = ImageDraw.Draw(im)
    d.rectangle((4, 0, 116, 14), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2)
    d.rectangle((12, 14, 108, 160), fill=WOOD + (A,), outline=WOOD_D + (A,), width=2)
    d.rectangle((20, 24, 100, 70), outline=WOOD_D + (A,), width=2); d.ellipse((54, 42, 66, 54), fill=BRASS + (A,))
    d.rectangle((20, 80, 100, 150), outline=WOOD_D + (A,), width=2); d.ellipse((86, 110, 94, 118), fill=BRASS + (A,))
    save(im, 'nightstand')

def lamp(kind):
    w, h = 120, 150
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == 'oil':
        d.ellipse((30, 128, 90, 146), fill=BRASS_D + (A,)); d.rectangle((52, 96, 68, 132), fill=BRASS + (A,))
        d.ellipse((30, 70, 90, 110), fill=(120, 40, 40, A)); d.ellipse((40, 76, 60, 90), fill=(170, 80, 70, A))
        d.rectangle((50, 30, 70, 74), fill=(230, 226, 210, 170)); d.ellipse((54, 44, 66, 66), fill=(255, 214, 120, A))
        d.ellipse((44, 22, 76, 36), outline=(230, 226, 210, 200), width=3)
    elif kind == 'candle':
        d.ellipse((24, 128, 96, 148), fill=BRASS_D + (A,)); d.ellipse((30, 126, 90, 142), fill=BRASS + (A,))
        d.arc((80, 112, 110, 140), 270, 90, fill=BRASS + (A,), width=5)
        d.rectangle((50, 112, 70, 132), fill=BRASS + (A,)); d.rectangle((52, 56, 68, 114), fill=(236, 230, 210, A))
        d.polygon([(52, 60), (56, 56), (60, 74), (56, 80)], fill=(250, 246, 230, A))       # a drip
        d.line((60, 46, 60, 56), fill=(30, 20, 10, A), width=2); d.ellipse((54, 28, 66, 50), fill=(255, 200, 90, A)); d.ellipse((57, 36, 63, 48), fill=(255, 244, 200, A))
    else:   # dragonfly shade
        d.ellipse((34, 132, 86, 148), fill=BRASS_D + (A,)); d.rectangle((56, 70, 64, 136), fill=BRASS_D + (A,))
        d.pieslice((4, 20, 116, 120), 180, 360, fill=(60, 90, 70, A))
        rnd = random.Random(3)
        for _ in range(70):
            x, y = rnd.randrange(14, 106), rnd.randrange(30, 70)
            if (x - 60) ** 2 / 56 ** 2 + (y - 70) ** 2 / 50 ** 2 < 1: d.rectangle((x, y, x + 4, y + 4), fill=rnd.choice([(220, 160, 60), (110, 150, 90), (180, 110, 50)]) + (A,))
        for x in (30, 60, 90): d.line((x - 12, 58, x + 12, 58), fill=(40, 60, 80, A), width=3); d.line((x, 52, x, 64), fill=(40, 60, 80, A), width=2)
        d.line((4, 70, 116, 70), fill=BRASS_D + (A,), width=4)
    save(im, 'lamp-' + kind)

def desk():
    w, h = 240, 210
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    shadow(im, (6, 192, 234, 208), 6, 130, True); d = ImageDraw.Draw(im)
    d.rectangle((0, 40, 240, 56), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2)                       # top
    d.rectangle((8, 56, 232, 92), fill=WOOD + (A,), outline=WOOD_D + (A,), width=2)                         # apron with a drawer
    d.rectangle((80, 62, 160, 86), outline=WOOD_D + (A,), width=2); d.ellipse((114, 68, 126, 80), fill=BRASS + (A,))
    for x in (14, 210): d.rectangle((x, 92, x + 16, 200), fill=WOOD + (A,), outline=WOOD_D + (A,), width=2)
    d.rectangle((10, 0, 230, 40), fill=(0, 0, 0, 0))
    # a blotter and an inkwell
    d.rectangle((40, 34, 150, 44), fill=(40, 70, 56, A)); d.rectangle((186, 22, 208, 42), fill=(30, 30, 40, A)); d.ellipse((188, 16, 206, 26), fill=BRASS + (A,))
    d.line((200, 18, 224, -2), fill=(230, 226, 210, A), width=3)                                             # a quill
    save(im, 'desk')

if __name__ == '__main__':
    drawer()
    for k in PAPERS: room(k)
    for q in ('crazy', 'star', 'velvet'): bed(q)
    for l in ('oil', 'candle', 'dragonfly'): lamp(l)
    nightstand(); desk()
    print('done:', sorted(os.listdir(OUT)))

# ---------------- the guest room as a 360 room (9 Dec): four walls per wallpaper, gwall-<paper>-<side>.png ----------------
# side: front = the bed wall (bed, nightstand, a painting are placed by society.js); right = window + specimen shelves;
# back = the door to the landing + the mirror; left = the writing desk wall (desk, notes, art placed by society.js).
GRAIL = 600
def gbase(kind):
    im = Image.new('RGBA', (W, H), (0, 0, 0, A)); d = ImageDraw.Draw(im)
    paper(d, kind)
    d.rectangle((0, GRAIL, W, H), fill=WOOD + (A,))
    d.rectangle((0, GRAIL - 6, W, GRAIL + 6), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2)
    for x in range(14, W, 136):
        d.rectangle((x, GRAIL + 26, x + 116, 788), outline=WOOD_D + (A,), width=3); d.line((x + 3, GRAIL + 29, x + 113, GRAIL + 29), fill=WOOD_L + (A,), width=1)
    d.rectangle((0, 796, W, H), fill=WOOD_D + (A,))
    return im, d
def gwall(kind, side):
    im, d = gbase(kind)
    if side == 'right':
        wx0, wy0, wx1, wy1 = 70, 120, 300, 440
        shadow(im, (wx0 - 12, wy0 - 6, wx1 + 12, wy1 + 18), 8, 120); d = ImageDraw.Draw(im)
        d.rectangle((wx0, wy0, wx1, wy1), fill=(18, 24, 44, A))
        rnd = random.Random(9)
        for _ in range(40): x, y = rnd.randrange(wx0 + 4, wx1 - 4), rnd.randrange(wy0 + 4, wy1 - 80); d.point((x, y), fill=(220, 220, 200, A))
        d.ellipse((wx1 - 80, wy0 + 30, wx1 - 40, wy0 + 70), fill=(236, 228, 196, A)); d.ellipse((wx1 - 70, wy0 + 24, wx1 - 32, wy0 + 64), fill=(18, 24, 44, A))
        for x in range(wx0, wx1, 34): d.polygon([(x, wy1), (x + 16, wy1 - 60 - rnd.randint(0, 50)), (x + 34, wy1)], fill=(30, 30, 40, A))
        d.rectangle((wx0, wy0, wx1, wy1), outline=WOOD_D + (A,), width=10)
        d.line(((wx0 + wx1) // 2, wy0, (wx0 + wx1) // 2, wy1), fill=WOOD_D + (A,), width=6); d.line((wx0, (wy0 + wy1) // 2, wx1, (wy0 + wy1) // 2), fill=WOOD_D + (A,), width=6)
        d.rectangle((wx0 - 16, wy1, wx1 + 16, wy1 + 14), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2)
        d.rectangle((wx0 - 30, wy0 - 34, wx1 + 30, wy0 - 25), fill=BRASS_D + (A,))
        for side_ in (0, 1):
            x0 = wx0 - 28 if side_ == 0 else wx1 - 26
            pts = [(x0, wy0 - 25), (x0 + 54, wy0 - 25), (x0 + (42 if side_ == 0 else 12), wy1 + 50), (x0 + (8 if side_ == 0 else 46), wy1 + 50)]
            d.polygon(pts, fill=(96, 28, 34, A))
            for k in range(3): d.line((x0 + 12 + k * 14, wy0 - 22, x0 + 12 + k * 14 + (7 if side_ == 0 else -7), wy1 + 46), fill=(70, 18, 24, A), width=3)
        for sy in (236, 356):
            shadow(im, (432, sy, 800, sy + 22), 6, 120); d = ImageDraw.Draw(im)
            d.rectangle((432, sy, 800, sy + 12), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2)
            for bx in (456, 776): d.polygon([(bx - 6, sy + 12), (bx + 6, sy + 12), (bx + 6, sy + 44), (bx - 6, sy + 20)], fill=WOOD + (A,))
        d.rectangle((500, 110, 742, 150), fill=WOOD_D + (A,)); d.rectangle((504, 114, 738, 146), fill=(222, 210, 180, A))
    if side == 'back':
        x0, y0, x1, y1 = 296, 178, 528, 800
        shadow(im, (x0 - 34, y0 - 34, x1 + 34, H), 12, 120); d = ImageDraw.Draw(im)
        d.rectangle((x0 - 30, y0 - 30, x1 + 30, H), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=3)
        d.rectangle((x0 - 44, y0 - 46, x1 + 44, y0 - 26), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=3)
        d.rectangle((x0, y0, x1, y1), fill=WOOD + (A,), outline=WOOD_D + (A,), width=4)
        for (a, b, c, e) in [(x0 + 22, y0 + 24, x1 - 22, y0 + 250), (x0 + 22, y0 + 280, x1 - 22, y0 + 380), (x0 + 22, y0 + 410, x1 - 22, y1 - 26)]:
            d.rectangle((a, b, c, e), outline=WOOD_D + (A,), width=4); d.line((a + 4, b + 4, c - 4, b + 4), fill=WOOD_L + (A,), width=2)
        kx, ky = x1 - 34, y0 + 340
        d.ellipse((kx - 15, ky - 15, kx + 15, ky + 15), fill=BRASS + (A,), outline=BRASS_D + (A,), width=3)
        d.rounded_rectangle((kx - 11, ky + 26, kx + 11, ky + 74), 8, fill=BRASS + (A,), outline=BRASS_D + (A,), width=2)
        d.ellipse((kx - 5, ky + 36, kx + 5, ky + 46), fill=(12, 8, 6, A))
        for hy in (y0 + 40, y1 - 70): d.rectangle((x0 - 4, hy, x0 + 10, hy + 36), fill=BRASS_D + (A,))
        # the mirror, right of the door: oval, gilt, dark glass (the reflection is laid over it by society.js)
        mx0, my0, mx1, my1 = 598, 150, 770, 430
        shadow(im, (mx0 - 6, my0, mx1 + 6, my1 + 12), 8, 120, True); d = ImageDraw.Draw(im)
        d.ellipse((mx0, my0, mx1, my1), fill=BRASS_D + (A,)); d.ellipse((mx0 + 7, my0 + 7, mx1 - 7, my1 - 7), fill=BRASS + (A,))
        d.ellipse((mx0 + 16, my0 + 16, mx1 - 16, my1 - 16), fill=(60, 72, 80, A)); d.ellipse((mx0 + 20, my0 + 20, mx1 - 20, my1 - 20), fill=(34, 42, 48, A))
        d.polygon([((mx0 + mx1) // 2 - 14, my0 + 2), ((mx0 + mx1) // 2, my0 - 16), ((mx0 + mx1) // 2 + 14, my0 + 2)], fill=BRASS + (A,))
    save(im, 'gwall-' + kind + '-' + side)

# ---------------- the little wood stove in the guest room (11 Dec, Marie: "can my room have a little wood stove") ----------------
# A cast-iron pot-bellied stove in the back-left corner (back wall, left of the door), under a dust sheet until the lodger
# unveils it. Drawn at 2x for sharpness. stove.png (cold), stove-lit.png (fire behind the mica window), stovepipe.png, stove-sheet.png.
IRON, IRON_D, IRON_L, NICKEL = (44, 42, 46), (22, 21, 24), (88, 84, 90), (196, 194, 186)
def stove(lit):
    k = 2; w, h = 200 * k, 310 * k
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    shadow(im, (14 * k, 288 * k, 186 * k, 308 * k), 8 * k, 150, True); d = ImageDraw.Draw(im)
    S = lambda *v: tuple(int(round(x * k)) for x in v)
    # three curled feet
    for fx in (40, 100, 160):
        d.polygon([S(fx - 10, 262), S(fx + 10, 262), S(fx + 14, 300), S(fx + 4, 304), S(fx - 6, 296)], fill=IRON_D + (A,))
    # ash-pit base with its little door
    d.rounded_rectangle(S(30, 222, 170, 268), 6 * k, fill=IRON + (A,), outline=IRON_D + (A,), width=3 * k)
    d.rounded_rectangle(S(72, 232, 128, 258), 4 * k, fill=IRON_D + (A,))
    for vx in range(80, 124, 10): d.rectangle(S(vx, 238, vx + 4, 252), fill=((230, 120, 40) if lit else (34, 32, 34)) + (A,))
    d.rectangle(S(24, 214, 176, 226), fill=NICKEL + (A,), outline=IRON_D + (A,), width=2 * k)
    # the round belly
    d.ellipse(S(18, 92, 182, 226), fill=IRON + (A,), outline=IRON_D + (A,), width=3 * k)
    d.arc(S(30, 100, 150, 214), 150, 250, fill=IRON_L + (A,), width=5 * k)                     # light on the curve
    # feed door with a mica window
    d.rounded_rectangle(S(64, 128, 136, 194), 10 * k, fill=IRON_D + (A,), outline=NICKEL + (A,), width=3 * k)
    win = S(72, 136, 128, 186)
    if lit:
        d.rounded_rectangle(win, 7 * k, fill=(150, 46, 12, A))
        rnd = random.Random(7)
        for i in range(9):
            x = rnd.randint(76, 122); d.polygon([S(x - 7, 186), S(x, 186 - rnd.randint(18, 40)), S(x + 7, 186)], fill=(rnd.choice([235, 250, 255]), rnd.choice([130, 170, 200]), 40, A))
        d.rounded_rectangle(S(78, 174, 122, 186), 5 * k, fill=(255, 226, 140, A))
    else:
        d.rounded_rectangle(win, 7 * k, fill=(46, 40, 36, A))
        d.line(S(80, 180, 112, 176), fill=(70, 66, 60, A), width=3 * k); d.ellipse(S(84, 172, 98, 182), fill=(60, 56, 52, A))   # a cold log
    d.line(S(100, 136, 100, 186), fill=IRON_D + (A,), width=2 * k); d.line(S(72, 161, 128, 161), fill=IRON_D + (A,), width=2 * k)  # the mica panes
    d.rounded_rectangle(S(134, 152, 148, 168), 3 * k, fill=NICKEL + (A,))                       # door latch
    # neck, the flat top with its nickel rim, and the collar the pipe goes into
    d.rectangle(S(44, 70, 156, 98), fill=IRON + (A,), outline=IRON_D + (A,), width=3 * k)
    d.rectangle(S(32, 60, 168, 72), fill=NICKEL + (A,), outline=IRON_D + (A,), width=2 * k)
    for bx in range(40, 164, 16): d.ellipse(S(bx, 63, bx + 5, 68), fill=IRON_L + (A,))
    d.rectangle(S(80, 16, 120, 62), fill=IRON + (A,), outline=IRON_D + (A,), width=3 * k)
    d.rectangle(S(76, 40, 124, 48), fill=IRON_D + (A,))
    d.ellipse(S(82, 4, 118, 22), fill=IRON_D + (A,))
    # a kettle-warming trivet rail on the belly
    d.line(S(26, 120, 174, 120), fill=NICKEL + (A,), width=2 * k)
    if lit:
        gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
        gd.ellipse(S(54, 118, 146, 204), fill=(255, 150, 60, 110))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10 * k)))
    save(im, 'stove-lit' if lit else 'stove')
def stovepipe():
    k = 2; w, h = 44 * k, 520 * k
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    S = lambda *v: tuple(int(round(x * k)) for x in v)
    d.rectangle(S(4, 0, 40, 520), fill=IRON + (A,), outline=IRON_D + (A,), width=2 * k)
    d.rectangle(S(10, 0, 16, 520), fill=IRON_L + (A,))
    for jy in (110, 250, 390): d.rectangle(S(0, jy, 44, jy + 10), fill=IRON_D + (A,))
    d.rectangle(S(0, 0, 44, 14), fill=NICKEL + (A,), outline=IRON_D + (A,), width=2 * k)             # ceiling plate
    d.line(S(-2, 330, 46, 322), fill=NICKEL + (A,), width=3 * k); d.ellipse(S(36, 316, 48, 330), fill=NICKEL + (A,))   # damper key
    save(im, 'stovepipe')
def stovesheet():
    k = 2; w, h = 224 * k, 330 * k
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    shadow(im, (10 * k, 308 * k, 214 * k, 328 * k), 8 * k, 150, True); d = ImageDraw.Draw(im)
    S = lambda *v: tuple(int(round(x * k)) for x in v)
    CL, CM, CD = (214, 208, 192), (186, 178, 160), (150, 142, 124)
    outline = [S(102, 8), S(122, 8), S(128, 40), S(170, 60), S(176, 76), S(196, 130), S(204, 196), S(198, 250), S(212, 316),
               S(186, 320), S(170, 312), S(150, 322), S(126, 314), S(100, 324), S(76, 314), S(52, 322), S(30, 312), S(12, 318),
               S(24, 250), S(18, 196), S(26, 130), S(46, 76), S(54, 60), S(96, 40)]
    d.polygon(outline, fill=CM + (A,), outline=CD + (A,))
    d.polygon([S(104, 10), S(120, 10), S(124, 42), S(150, 58), S(120, 64), S(100, 44)], fill=CL + (A,))
    # folds: long creases from the shoulders and the belly down to the hem
    for (x0, y0, x1, y1, c) in [(60, 70, 40, 312, CD), (90, 64, 80, 314, CL), (130, 66, 150, 318, CD), (160, 76, 186, 318, CL),
                                (112, 70, 114, 300, CD), (36, 140, 26, 300, CL), (186, 150, 198, 300, CD)]:
        d.line(S(x0, y0, (x0 + x1) / 2 + 6, (y0 + y1) / 2, x1, y1), fill=c + (A,), width=3 * k, joint='curve')
    d.arc(S(30, 110, 194, 230), 200, 340, fill=CL + (A,), width=4 * k)                        # the belly showing through
    rnd = random.Random(11)
    for _ in range(140):                                                                      # dust
        x, y = rnd.randint(30, 190), rnd.randint(50, 300); d.point(S(x, y), fill=(120, 112, 96, 90))
    save(im, 'stove-sheet')

# ---------------- tea by the stove (11 Dec, Marie: "be able to make tea on the stove ... a little tea and pantry cabinet") ----------------
# kettle.png sits on the stove top; pantry.png / pantry-open.png is a small cupboard in the corner beside the stove (right wall,
# under the specimen shelves): tea tins, a jar of sugar, a tin of biscuits, a honey pot, a spare cup.
COPPER, COPPER_D, COPPER_L = (176, 98, 52), (112, 56, 28), (232, 160, 104)
def kettle():
    k = 2; w, h = 70 * k, 60 * k
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    S = lambda *v: tuple(int(round(x * k)) for x in v)
    d.polygon([S(52, 40), S(68, 20), S(70, 24), S(58, 48)], fill=COPPER_D + (A,))                  # spout
    d.chord(S(8, 18, 62, 98), 180, 360, fill=COPPER + (A,), outline=COPPER_D + (A,), width=2 * k)   # domed body
    d.rectangle(S(8, 54, 62, 60), fill=COPPER_D + (A,))                                            # base band
    d.arc(S(14, 24, 44, 70), 190, 250, fill=COPPER_L + (A,), width=3 * k)
    d.ellipse(S(26, 16, 44, 24), fill=COPPER_D + (A,)); d.ellipse(S(32, 12, 38, 18), fill=(30, 22, 16, A))   # lid and knob
    d.arc(S(14, 0, 56, 40), 190, 350, fill=(30, 22, 16, A), width=3 * k)                           # handle
    save(im, 'kettle')
def sconce():
    k = 2; w, h = 70 * k, 110 * k
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    S = lambda *v: tuple(int(round(x * k)) for x in v)
    d.ellipse(S(4, 62, 26, 104), fill=BRASS_D + (A,)); d.ellipse(S(7, 66, 23, 100), fill=BRASS + (A,))   # wall plate
    d.line(S(16, 84, 40, 82, 46, 70), fill=BRASS_D + (A,), width=5 * k, joint='curve')                    # arm
    d.line(S(16, 82, 40, 80, 46, 68), fill=BRASS + (A,), width=3 * k, joint='curve')
    d.ellipse(S(38, 62, 54, 70), fill=BRASS + (A,), outline=BRASS_D + (A,), width=k)                     # burner cup
    d.line(S(40, 74, 50, 74), fill=BRASS_D + (A,), width=2 * k)
    # frosted tulip shade, open at the top
    d.polygon([S(30, 62), S(62, 62), S(68, 24), S(60, 16), S(32, 16), S(24, 24)], fill=(236, 226, 200, 215), outline=(190, 176, 140, A))
    d.line(S(28, 22, 64, 22), fill=(250, 244, 226, A), width=2 * k)
    for x in (38, 46, 54): d.line(S(x, 26, x - 2, 58), fill=(214, 200, 168, 180), width=k)             # etched lines
    d.ellipse(S(42, 34, 50, 52), fill=(255, 214, 120, A)); d.ellipse(S(44, 40, 48, 50), fill=(255, 246, 210, A))   # the flame behind the glass
    save(im, 'sconce')
def pantry(opened):
    k = 2; w, h = 240 * k, 360 * k
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    S = lambda *v: tuple(int(round(x * k)) for x in v)
    shadow(im, (18 * k, 330 * k, 222 * k, 356 * k), 8 * k, 140, True); d = ImageDraw.Draw(im)
    # on top: a tea caddy and a stack of saucers
    d.rounded_rectangle(S(40, 20, 84, 60), 4 * k, fill=(120, 30, 34, A), outline=(60, 14, 16, A), width=2 * k)
    d.rectangle(S(48, 30, 76, 46), fill=(220, 190, 120, A)); d.rectangle(S(38, 14, 86, 22), fill=BRASS + (A,))
    for i in range(3): d.ellipse(S(140, 48 - i * 6, 196, 60 - i * 6), fill=(236, 230, 214, A), outline=(160, 150, 130, A), width=k)
    # the cupboard
    d.rectangle(S(20, 60, 220, 70), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2 * k)
    d.rectangle(S(28, 70, 212, 336), fill=WOOD + (A,), outline=WOOD_D + (A,), width=3 * k)
    d.rectangle(S(24, 328, 216, 340), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2 * k)
    for fx in (34, 200): d.rectangle(S(fx, 340, fx + 8, 352), fill=WOOD_D + (A,))
    inner = (36, 80, 204, 326)
    def tins():
        rnd = random.Random(5)
        d.rectangle(S(*inner), fill=(34, 22, 14, A))
        for sy in (160, 244): d.rectangle(S(36, sy, 204, sy + 6), fill=WOOD_L + (A,))
        TIN = [((150, 40, 40), (226, 196, 120)), ((40, 70, 110), (230, 220, 190)), ((40, 90, 60), (226, 196, 120)), ((60, 40, 80), (220, 210, 180)), ((150, 110, 40), (60, 30, 20))]
        for i, (c, l) in enumerate(TIN):                                                           # top shelf: five tea tins
            x = 42 + i * 32; d.rounded_rectangle(S(x, 112, x + 26, 160), 3 * k, fill=c + (A,), outline=(20, 14, 10, A), width=k)
            d.rectangle(S(x + 3, 126, x + 23, 142), fill=l + (A,)); d.rectangle(S(x - 1, 108, x + 27, 114), fill=(c[0] // 2, c[1] // 2, c[2] // 2, A))
        d.rounded_rectangle(S(46, 196, 86, 244), 6 * k, fill=(220, 226, 228, 200), outline=(150, 160, 160, A), width=k)   # sugar jar
        for _ in range(30): d.point(S(rnd.randint(52, 80), rnd.randint(214, 240)), fill=(250, 250, 250, A))
        d.ellipse(S(100, 206, 140, 244), fill=(200, 140, 40, A)); d.rectangle(S(110, 198, 130, 208), fill=(140, 90, 30, A))   # honey pot
        d.rounded_rectangle(S(150, 210, 198, 244), 4 * k, fill=(160, 40, 40, A), outline=(80, 20, 20, A), width=k); d.text(S(158, 220), 'BISC', fill=(240, 220, 160, A))
        d.rounded_rectangle(S(50, 286, 102, 326), 6 * k, fill=(236, 230, 214, A), outline=(160, 150, 130, A), width=k)     # a spare cup
        d.rectangle(S(120, 280, 196, 326), fill=(190, 170, 130, A)); d.text(S(132, 296), 'OATS', fill=(70, 50, 30, A))
    if opened:
        tins()
        # the doors swung open to either side
        d.polygon([S(36, 80), S(4, 70), S(4, 334), S(36, 326)], fill=WOOD_L + (A,), outline=WOOD_D + (A,))
        d.polygon([S(204, 80), S(236, 70), S(236, 334), S(204, 326)], fill=WOOD_L + (A,), outline=WOOD_D + (A,))
        d.ellipse(S(8, 196, 16, 204), fill=BRASS + (A,)); d.ellipse(S(224, 196, 232, 204), fill=BRASS + (A,))
    else:
        for x0 in (36, 122):
            d.rectangle(S(x0, 80, x0 + 82, 326), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=2 * k)
            d.rectangle(S(x0 + 10, 92, x0 + 72, 196), fill=(52, 40, 30, A), outline=WOOD_D + (A,), width=2 * k)    # glass pane
            d.line(S(x0 + 18, 100, x0 + 34, 120), fill=(120, 110, 96, A), width=k)                                  # a glint
            d.rectangle(S(x0 + 10, 210, x0 + 72, 314), outline=WOOD_D + (A,), width=2 * k)
        d.ellipse(S(110, 196, 118, 204), fill=BRASS + (A,)); d.ellipse(S(126, 196, 134, 204), fill=BRASS + (A,))
        for i in range(4): d.rectangle(S(54 + i * 14, 150, 64 + i * 14, 190), fill=[(150, 40, 40), (40, 70, 110), (40, 90, 60), (150, 110, 40)][i] + (150,))
    # a little brass label: TEA & SUNDRIES
    d.rectangle(S(84, 64, 156, 76), fill=BRASS + (A,)); d.text(S(90, 65), 'TEA & SUNDRIES', fill=(60, 40, 16, A))
    save(im, 'pantry-open' if opened else 'pantry')
