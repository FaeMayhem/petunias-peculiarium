# The séance parlor, furnished (16 Dec 2026, Marie: "the parlor needs more detail, shelves, artwork"; and her answers: spirit
# photography, post-mortem portraits, mourning jewellery, taxidermy). Drawn onto copies of the parlor faces (parlor-*-base.png):
#   front  two spirit photographs, Mumler style, either side of the table; a hanging séance bell
#   right  a whatnot of séance things between the veiled portrait and the necrophone: trumpet, planchette, slate, bell jar of wax flowers
#   back   a hair wreath in a shadow box over the crystal ball's table
#   left   shelves either side of the fireplace: post-mortem cabinet cards, a jet-beaded box, a stuffed owl, candles, books
# Run: python3 tools/rooms_art13.py
import math, random, sys, os, shutil
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
from rooms_art3 import sphere, cylinder, floorshadow, dk, lt
from rooms_art9 import shaded
from PIL import Image, ImageDraw, ImageFilter

SEPIA, SEPIA_D = (196, 170, 128), (90, 66, 40)
def base(face):
    src = os.path.join(OUT, f'parlor-{face}.png'); b = os.path.join(OUT, f'parlor-{face}-base.png')
    if not os.path.exists(b): shutil.copy(src, b)
    return Image.open(b).convert('RGBA')

def frame(im, box, gilt=True, oval=False):
    x0, y0, x1, y1 = box; shadow(im, (x0 - 4, y0 + 6, x1 + 8, y1 + 10), 8, 150); d = ImageDraw.Draw(im)
    col = BRASS if gilt else (30, 24, 22)
    if oval: d.ellipse(box, fill=dk(col, .7) + (A,)); d.ellipse((x0 + 6, y0 + 6, x1 - 6, y1 - 6), fill=col + (A,)); d.ellipse((x0 + 12, y0 + 12, x1 - 12, y1 - 12), fill=dk(col, .6) + (A,))
    else:
        shaded(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, spec=.4); d = ImageDraw.Draw(im); d.rectangle((x0 + 12, y0 + 12, x1 - 12, y1 - 12), fill=dk(col, .55) + (A,))
    return (x0 + 16, y0 + 16, x1 - 16, y1 - 16)

def photo(im, box, kind, seed):
    """a sepia photograph: a seated sitter, and depending on the kind, a ghost behind them, or the sitter asleep forever"""
    x0, y0, x1, y1 = [int(v) for v in box]; w, h = x1 - x0, y1 - y0; rnd = random.Random(seed)
    p = Image.new('RGBA', (w, h), SEPIA + (A,)); d = ImageDraw.Draw(p)
    arr = np.array(p).astype(np.int16); arr[..., :3] += np.random.default_rng(seed).integers(-10, 10, (h, w))[..., None]
    yy, xx = np.mgrid[0:h, 0:w]; v = 1 - .55 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2); arr[..., :3] = arr[..., :3] * np.clip(v, .35, 1)[..., None]
    p = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(p)
    d.rectangle((0, h * .72, w, h), fill=dk(SEPIA, .7) + (A,))                                               # the floor of the studio
    cx = w * (.42 if kind == 'spirit' else .5)
    if kind == 'pm':                                                                                          # post-mortem: lying on a chaise, flowers in hand
        d.rounded_rectangle((w * .1, h * .56, w * .9, h * .74), 10, fill=dk(SEPIA, .5) + (A,))
        d.ellipse((w * .14, h * .44, w * .3, h * .6), fill=dk(SEPIA, .78) + (A,)); d.ellipse((w * .17, h * .47, w * .27, h * .58), fill=lt(SEPIA, 1.1) + (A,))
        d.rounded_rectangle((w * .28, h * .48, w * .82, h * .62), 12, fill=dk(SEPIA, .35) + (A,))
        for k in range(5): d.ellipse((w * .44 + k * 6, h * .44, w * .44 + k * 6 + 8, h * .5), fill=lt(SEPIA, 1.15) + (A,))
    else:
        d.rectangle((cx - w * .2, h * .5, cx + w * .2, h * .74), fill=dk(SEPIA, .5) + (A,))                     # chair
        d.polygon([(cx - w * .16, h * .36), (cx + w * .16, h * .36), (cx + w * .22, h * .8), (cx - w * .22, h * .8)], fill=dk(SEPIA, .32) + (A,))   # dark dress
        d.ellipse((cx - w * .09, h * .18, cx + w * .09, h * .38), fill=lt(SEPIA, 1.08) + (A,)); d.ellipse((cx - w * .1, h * .15, cx + w * .1, h * .26), fill=dk(SEPIA, .4) + (A,))   # face, hair
    p = p.filter(ImageFilter.GaussianBlur(.8))
    if kind == 'spirit':                                                                                       # the extra: a pale figure, hands on the sitter's shoulders
        g = Image.new('RGBA', (w, h), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gx = w * .62; gd.ellipse((gx - w * .1, h * .08, gx + w * .1, h * .3), fill=(250, 246, 236, 150)); gd.polygon([(gx - w * .16, h * .28), (gx + w * .18, h * .28), (gx + w * .24, h * .9), (gx - w * .2, h * .9)], fill=(250, 246, 236, 110))
        gd.ellipse((cx + w * .08, h * .36, cx + w * .16, h * .42), fill=(250, 246, 236, 140))
        p.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)))
    im.alpha_composite(p, (x0, y0))

def spirit_wall(im):
    for (box, seed) in (((40, 110, 230, 340), 1), ((594, 110, 784, 340), 2)):
        inner = frame(im, box); photo(im, inner, 'spirit', seed)
    d = ImageDraw.Draw(im)
    for x0 in (40, 594): d.rectangle((x0 + 50, 346, x0 + 140, 364), fill=(226, 214, 186, A)); d.text((x0 + 56, 350), 'W. H. MUMLER', fill=(60, 30, 20, A))

def whatnot(im, x0, x1, top, foot):
    """a corner whatnot: four shelves on turned posts, full of séance things"""
    floorshadow(im, (x0 + x1) / 2, foot, x1 - x0 + 40, 18, 150)
    for x in (x0, x1 - 12): cylinder(im, (x, top, x + 12, foot), OAK)
    shelves = [top + 20, top + 140, top + 260, top + 380, foot - 30]
    for y in shelves: shadow(im, (x0, y + 8, x1, y + 22), 5, 140); shaded(im, [(x0 - 6, y), (x1 + 6, y), (x1 + 6, y + 14), (x0 - 6, y + 14)], OAK_L, vert=True, spec=.2)
    d = ImageDraw.Draw(im); cx = (x0 + x1) / 2
    # 1: a spirit trumpet, cone of aluminium, lying on its side, with a luminous band
    shaded(im, [(x0 + 10, shelves[1] - 10), (x1 - 20, shelves[1] - 34), (x1 - 20, shelves[1] - 2), (x0 + 10, shelves[1] - 2)], (190, 194, 200), vert=True, spec=.6); d = ImageDraw.Draw(im)
    d.line((x1 - 60, shelves[1] - 28, x1 - 60, shelves[1] - 4), fill=(170, 255, 190, A), width=4)
    # 0-1: a bell jar of wax flowers on the top shelf
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.rounded_rectangle((cx - 40, shelves[0] - 110, cx + 40, shelves[0]), 36, fill=(220, 230, 236, 60), outline=(236, 244, 246, 150), width=2); im.alpha_composite(g); d = ImageDraw.Draw(im)
    for k in range(7): x, y = cx - 24 + (k * 17) % 48, shelves[0] - 90 + (k * 23) % 60; sphere(im, (x - 9, y - 9, x + 9, y + 9), [(236, 220, 226), (250, 246, 236), (210, 180, 200)][k % 3]); d = ImageDraw.Draw(im)
    # 2: a planchette on a slate, and a little hand bell
    d.rectangle((x0 + 10, shelves[2] - 60, x0 + 80, shelves[2] - 4), fill=(50, 54, 58, A), outline=(120, 90, 60, A), width=4); d.text((x0 + 18, shelves[2] - 40), 'YES', fill=(220, 220, 214, A))
    d.polygon([(x0 + 90, shelves[2] - 6), (x1 - 20, shelves[2] - 6), (cx + 20, shelves[2] - 40)], fill=(150, 110, 70, A)); d.ellipse((cx + 8, shelves[2] - 30, cx + 26, shelves[2] - 16), fill=(230, 236, 236, A))
    # 3: a skull with a candle stub, and a jet-beaded box
    sphere(im, (x0 + 14, shelves[3] - 62, x0 + 74, shelves[3] - 8), (222, 214, 196), spec=.3); d = ImageDraw.Draw(im)
    for sx in (30, 52): d.ellipse((x0 + sx - 8, shelves[3] - 46, x0 + sx + 6, shelves[3] - 32), fill=(30, 20, 14, A))
    d.rectangle((x0 + 38, shelves[3] - 84, x0 + 48, shelves[3] - 60), fill=(240, 236, 220, A))
    shaded(im, [(x1 - 80, shelves[3] - 36), (x1 - 20, shelves[3] - 36), (x1 - 20, shelves[3] - 2), (x1 - 80, shelves[3] - 2)], (24, 22, 26), spec=.7); d = ImageDraw.Draw(im)
    for k in range(6): d.ellipse((x1 - 76 + k * 9, shelves[3] - 30, x1 - 70 + k * 9, shelves[3] - 24), fill=(90, 90, 100, A))
    # bottom: a tambourine and a stack of hymnals
    d.ellipse((x0 + 8, shelves[4] - 80, x0 + 88, shelves[4] - 4), fill=(200, 170, 120, A), outline=(110, 80, 50, A), width=6)
    for k, c in enumerate([(60, 30, 30), (30, 40, 30), (40, 30, 50)]): shaded(im, [(x1 - 80, shelves[4] - 14 - k * 16), (x1 - 14, shelves[4] - 14 - k * 16), (x1 - 14, shelves[4] - k * 16), (x1 - 80, shelves[4] - k * 16)], c, vert=True)

def hair_wreath(im, box):
    inner = frame(im, box, gilt=False); x0, y0, x1, y1 = inner; d = ImageDraw.Draw(im)
    d.rectangle(inner, fill=(30, 22, 26, A)); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 6; r = (x1 - x0) * .36
    rnd = random.Random(4)
    for k in range(70):                                                                                         # a horseshoe of tiny loops of hair
        a = math.radians(200 + 300 * k / 70) if False else math.radians(-215 + 250 * k / 70)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a); s = rnd.uniform(5, 9); c = rnd.choice([(90, 60, 36), (60, 40, 26), (120, 90, 50), (40, 30, 24), (150, 120, 80)])
        d.ellipse((x - s, y - s * .6, x + s, y + s * .6), outline=c + (A,), width=2)
    for k in range(5): a = math.radians(-215 + 250 * k / 4); x, y = cx + r * math.cos(a), cy + r * math.sin(a); d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(240, 236, 220, A))   # seed pearls
    d.text((cx - 30, y1 - 22), 'IN MEMORY', fill=(200, 190, 170, A))

def owl(im, cx, foot):
    shaded(im, [(cx - 30, foot - 100), (cx + 30, foot - 100), (cx + 34, foot - 10), (cx - 34, foot - 10)], (120, 96, 70), spec=.2)
    sphere(im, (cx - 30, foot - 130, cx + 30, foot - 80), (130, 104, 76), spec=.2); d = ImageDraw.Draw(im)
    for sx in (-12, 12): d.ellipse((cx + sx - 10, foot - 116, cx + sx + 10, foot - 96), fill=(230, 170, 40, A)); d.ellipse((cx + sx - 4, foot - 110, cx + sx + 4, foot - 102), fill=(10, 8, 6, A))
    d.polygon([(cx - 4, foot - 96), (cx + 4, foot - 96), (cx, foot - 86)], fill=(60, 50, 40, A))
    for k in range(5): d.arc((cx - 20, foot - 80 + k * 12, cx + 20, foot - 66 + k * 12), 20, 160, fill=(90, 70, 50, A), width=2)
    d.rectangle((cx - 40, foot - 10, cx + 40, foot), fill=(60, 40, 26, A))

def side_shelves(im, x0, x1, top, foot, seed):
    rnd = random.Random(seed)
    shadow(im, (x0 - 6, top + 8, x1 + 10, foot + 6), 10, 150); shaded(im, [(x0, top), (x1, top), (x1, foot), (x0, foot)], (40, 24, 20), amb=.6)
    d = ImageDraw.Draw(im); n = 4; hh = (foot - top) / n
    for k in range(n + 1):
        y = top + k * hh; shaded(im, [(x0, y - 6), (x1, y - 6), (x1, y + 6), (x0, y + 6)], (70, 40, 30), vert=True, spec=.2)
    return [top + k * hh - 6 for k in range(1, n + 1)]

def left_shelves(im):
    L = side_shelves(im, 40, 236, 140, 780, 1); R = side_shelves(im, 590, 786, 140, 780, 2); d = ImageDraw.Draw(im)
    # cabinet cards of the departed, propped on the shelves
    for k, (x, y) in enumerate([(50, L[0]), (130, L[0]), (600, R[0]), (680, R[0])]):
        w, h = 64, 90; frame(im, (x, y - h - 10, x + w + 10, y - 4), gilt=k % 2 == 0); photo(im, (x + 16, y - h + 6, x + w - 6, y - 20), 'pm' if k % 2 else 'sitter', 30 + k)
    owl(im, 690, R[1])
    d = ImageDraw.Draw(im); rnd = random.Random(5); x = 50
    while x < 220: w = rnd.randint(14, 24); h = rnd.randint(70, 110); c = rnd.choice([(60, 20, 24), (30, 30, 40), (50, 40, 30), (20, 20, 20)]); shaded(im, [(x, L[1] - h), (x + w, L[1] - h), (x + w, L[1]), (x, L[1])], c, spec=.15); x += w + 2
    d = ImageDraw.Draw(im)
    for x in (70, 110, 150): cylinder(im, (x, L[2] - 120, x + 16, L[2]), (236, 230, 214)); d = ImageDraw.Draw(im); d.line((x + 8, L[2] - 120, x + 8, L[2] - 130), fill=(30, 20, 14, A), width=2)   # black-ribboned candles
    shaded(im, [(610, R[2] - 50), (760, R[2] - 50), (760, R[2]), (610, R[2])], (24, 22, 26), spec=.7); d = ImageDraw.Draw(im)                                             # a jet casket
    for k in range(12): d.ellipse((616 + k * 12, R[2] - 44, 622 + k * 12, R[2] - 38), fill=(100, 100, 110, A))
    for k in range(3): sphere(im, (60 + k * 50, L[3] - 44, 100 + k * 50, L[3] - 4), [(120, 40, 60), (40, 60, 90), (60, 90, 60)][k], spec=.8)                                   # witch balls
    d = ImageDraw.Draw(im); d.text((610, R[3] - 30), 'Mourning Customs, 1862', fill=(200, 180, 150, A)); shaded(im, [(608, R[3] - 40), (780, R[3] - 40), (780, R[3]), (608, R[3])], (60, 30, 30), vert=True)

if __name__ == '__main__':
    im = base('front'); spirit_wall(im); save(im, 'parlor-front')
    im = base('right'); whatnot(im, 330, 480, 300, 790); save(im, 'parlor-right')
    im = base('back'); hair_wreath(im, (60, 200, 260, 410)); save(im, 'parlor-back')
    im = base('left'); left_shelves(im); save(im, 'parlor-left')
