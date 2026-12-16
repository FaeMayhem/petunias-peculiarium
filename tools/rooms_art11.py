# The cellar laboratory's workbench wall, redone (16 Dec 2026, Marie): "more realistic alchemy equipment that's easily identified...
# the ether jar... we should perhaps also have the mask... equipment should be on the wall, more medical tools, recognizable."
# A rack of surgical instruments on the wall (amputation saw, trephine, bone forceps, catlin, mallet, tourniquet, bleeding bowl),
# and on the bench: an alembic on its furnace, a retort over a spirit lamp running into a receiver, an ether bottle with a
# wire-frame ether mask, a round-bottomed flask, a mortar and pestle, scales. Run: python3 tools/rooms_art11.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
from rooms_art3 import sphere, cylinder, floorshadow, dk, lt
from rooms_art9 import shaded
from PIL import Image, ImageDraw, ImageFilter

STEEL, STEEL_D = (190, 196, 204), (110, 116, 124)
GLASS = (200, 226, 230)
def glassy(im, pts, tint=GLASS, alpha=110, liquid=None, level=.5):
    """a glass vessel: a faint tinted body, a bright edge, a highlight, and optionally liquid in the bottom"""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; y0, y1 = min(ys), max(ys)
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g); d.polygon(pts, fill=tint + (alpha,))
    if liquid:
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
        lq = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lq).rectangle((min(xs), y1 - (y1 - y0) * level, max(xs), y1), fill=liquid + (200,))
        lq.putalpha(Image.fromarray(np.minimum(np.array(lq.getchannel('A')), np.array(m)))); g.alpha_composite(lq)
    d = ImageDraw.Draw(g); d.line(pts + [pts[0]], fill=(236, 246, 248, 200), width=2)
    im.alpha_composite(g)
def round_flask(im, cx, cy, r, neck_h, liquid=None, level=.45, tint=GLASS):
    body = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(-65, 246, 10)]
    neck = [(cx - r * .22, cy - r * .9), (cx - r * .22, cy - r * .9 - neck_h), (cx + r * .22, cy - r * .9 - neck_h), (cx + r * .22, cy - r * .9)]
    glassy(im, body + neck, tint, 100, liquid, level)
    d = ImageDraw.Draw(im); d.arc((cx - r * .7, cy - r * .7, cx + r * .1, cy + r * .1), 200, 260, fill=(255, 255, 255, 200), width=3)

def tool_rack(im, x0, y0, x1, y1):
    shadow(im, (x0 - 4, y0 + 6, x1 + 8, y1 + 10), 8, 150)
    shaded(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (70, 46, 30), amb=.65); d = ImageDraw.Draw(im)
    d.rectangle((x0, y0, x1, y1), outline=(36, 22, 14, A), width=4)
    for x in range(x0 + 20, x1, 40):
        for y in range(y0 + 16, y1, 30): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(40, 26, 16, A))
    def peg(x, y): d.rectangle((x - 3, y - 3, x + 3, y + 8), fill=BRASS_D + (A,))
    # amputation saw: a bow frame and a toothed blade, ebony handle
    x = x0 + 20; peg(x + 70, y0 + 14)
    d.line((x + 10, y0 + 30, x + 150, y0 + 30), fill=STEEL_D + (A,), width=5); d.line((x + 10, y0 + 30, x + 10, y0 + 70), fill=STEEL_D + (A,), width=5); d.line((x + 150, y0 + 30, x + 150, y0 + 70), fill=STEEL_D + (A,), width=5)
    d.rectangle((x + 10, y0 + 66, x + 150, y0 + 76), fill=STEEL + (A,))
    for k in range(28): d.polygon([(x + 12 + k * 5, y0 + 76), (x + 15 + k * 5, y0 + 82), (x + 17 + k * 5, y0 + 76)], fill=STEEL + (A,))
    shaded(im, [(x - 30, y0 + 58), (x + 12, y0 + 62), (x + 12, y0 + 82), (x - 30, y0 + 84)], (30, 22, 20), vert=True, spec=.4); d = ImageDraw.Draw(im)
    # trephine: a T-handle and a crown saw
    x = x0 + 230; peg(x, y0 + 14)
    shaded(im, [(x - 40, y0 + 24), (x + 40, y0 + 24), (x + 40, y0 + 36), (x - 40, y0 + 36)], (60, 40, 26), vert=True, spec=.3)
    cylinder(im, (x - 4, y0 + 36, x + 4, y0 + 100), STEEL); cylinder(im, (x - 14, y0 + 100, x + 14, y0 + 124), STEEL); d = ImageDraw.Draw(im)
    for k in range(7): d.line((x - 14 + k * 4.6, y0 + 124, x - 12 + k * 4.6, y0 + 130), fill=STEEL_D + (A,), width=2)
    # bone forceps (rongeur), hanging by the hinge
    x = x0 + 320; peg(x, y0 + 14)
    for sg in (-1, 1): d.line((x, y0 + 60, x + sg * 22, y0 + 130), fill=STEEL + (A,), width=6); d.line((x, y0 + 60, x - sg * 8, y0 + 24), fill=STEEL + (A,), width=7)
    d.ellipse((x - 6, y0 + 54, x + 6, y0 + 66), fill=STEEL_D + (A,))
    # catlin knife, long and double-edged; a scalpel; a tenaculum hook
    for k, (L, w) in enumerate([(120, 8), (70, 5), (80, 3)]):
        x = x0 + 380 + k * 34; peg(x, y0 + 14)
        shaded(im, [(x - 5, y0 + 20), (x + 5, y0 + 20), (x + 5, y0 + 56), (x - 5, y0 + 56)], (34, 26, 22), spec=.4); d = ImageDraw.Draw(im)
        if k == 2: d.line((x, y0 + 56, x, y0 + 56 + L), fill=STEEL + (A,), width=w); d.arc((x - 12, y0 + 48 + L, x + 2, y0 + 64 + L), 0, 180, fill=STEEL + (A,), width=3)
        else: d.polygon([(x - w / 2, y0 + 56), (x + w / 2, y0 + 56), (x + w / 2, y0 + 56 + L * .8), (x, y0 + 56 + L), (x - w / 2, y0 + 56 + L * .8)], fill=STEEL + (A,)); d.line((x - w / 2 + 1, y0 + 58, x - w / 2 + 1, y0 + 56 + L * .8), fill=(240, 244, 248, A), width=1)
    # a bone mallet
    x = x0 + 500; peg(x, y0 + 14)
    d.line((x, y0 + 22, x, y0 + 110), fill=(110, 76, 44, A), width=7); shaded(im, [(x - 26, y0 + 104), (x + 26, y0 + 104), (x + 26, y0 + 134), (x - 26, y0 + 134)], (150, 110, 70), vert=True, spec=.2); d = ImageDraw.Draw(im)
    # a screw tourniquet, and a pewter bleeding bowl
    x = x0 + 570; peg(x, y0 + 14)
    d.line((x, y0 + 20, x - 20, y0 + 120), fill=(110, 80, 50, A), width=8); d.line((x, y0 + 20, x + 20, y0 + 120), fill=(110, 80, 50, A), width=8)
    cylinder(im, (x - 14, y0 + 40, x + 14, y0 + 64), BRASS); d = ImageDraw.Draw(im); d.line((x, y0 + 28, x, y0 + 80), fill=BRASS_D + (A,), width=3)
    d.text((x0 + 18, y1 - 22), 'SURGERY', fill=(220, 200, 160, A))
def bowl_on_hook(im, x, y):
    d = ImageDraw.Draw(im); d.line((x, y - 30, x, y), fill=(40, 30, 20, A), width=2)
    shaded(im, [(x - 40, y), (x + 40, y), (x + 30, y + 26), (x - 30, y + 26)], (160, 160, 158), spec=.5); d = ImageDraw.Draw(im)
    d.ellipse((x - 40, y - 6, x + 40, y + 8), fill=(120, 120, 118, A)); d.rectangle((x + 40, y - 2, x + 56, y + 4), fill=(140, 140, 138, A))
    for k in range(1, 4): d.arc((x - 30 + k * 4, y + 4, x + 30 - k * 4, y + 22), 20, 160, fill=(90, 90, 90, A), width=1)          # measure lines

def alembic(im, cx, foot):
    """a copper alembic: the cucurbit on a little brick furnace, the domed head, and its long beak running down into a receiver"""
    COP = (184, 100, 60)
    shaded(im, [(cx - 60, foot - 90), (cx + 60, foot - 90), (cx + 60, foot), (cx - 60, foot)], (120, 60, 44), amb=.6); d = ImageDraw.Draw(im)   # the furnace
    for y in range(int(foot - 90), int(foot), 18):
        for x in range(int(cx - 60) + (y // 18 % 2) * 15, int(cx + 60), 30): d.rectangle((x, y, x + 28, y + 16), outline=(80, 40, 28, A), width=1)
    d.rounded_rectangle((cx - 24, foot - 50, cx + 24, foot - 14), 6, fill=(30, 14, 8, A))
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((cx - 22, foot - 46, cx + 22, foot - 18), fill=(255, 140, 50, 220)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(4)))
    sphere(im, (cx - 56, foot - 196, cx + 56, foot - 84), COP, spec=.7); d = ImageDraw.Draw(im)                                                  # the cucurbit
    cylinder(im, (cx - 18, foot - 228, cx + 18, foot - 190), COP); sphere(im, (cx - 40, foot - 290, cx + 40, foot - 214), lt(COP, 1.05), spec=.8)   # the head
    d = ImageDraw.Draw(im)
    for k in range(14): t = k / 13; x = cx + 30 + 150 * t; y = foot - 250 + 110 * t; d.ellipse((x - 6 + t * 2, y - 6 + t * 2, x + 6 - t * 2, y + 6 - t * 2), fill=COP + (A,))   # the beak
    round_flask(im, cx + 200, foot - 50, 40, 36, (120, 200, 120), .35)                                                                         # the receiver
    for k in range(3): x, y = cx + 186, foot - 132 + k * 14; d = ImageDraw.Draw(im); d.ellipse((x - 2, y - 3, x + 2, y + 3), fill=(140, 220, 140, 220))   # drops
def retort(im, cx, foot):
    """a glass retort on an iron ring stand over a spirit lamp"""
    d = ImageDraw.Draw(im)
    d.line((cx - 70, foot, cx - 70, foot - 120), fill=IRON + (A,), width=5); d.rectangle((cx - 100, foot - 6, cx - 30, foot), fill=IRON + (A,))
    d.line((cx - 70, foot - 70, cx - 10, foot - 70), fill=IRON + (A,), width=4); d.ellipse((cx - 30, foot - 76, cx + 30, foot - 64), outline=IRON + (A,), width=4)
    cylinder(im, (cx - 14, foot - 30, cx + 14, foot), (190, 210, 214)); d = ImageDraw.Draw(im); d.line((cx, foot - 30, cx, foot - 40), fill=(40, 30, 20, A), width=3)
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.polygon([(cx - 5, foot - 40), (cx, foot - 62), (cx + 5, foot - 40)], fill=(110, 160, 255, 220)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(1.5)))
    body = [(cx + 34 * math.cos(math.radians(a)), foot - 96 + 28 * math.sin(math.radians(a))) for a in range(100, 381, 15)]
    neck = [(cx + 30, foot - 114), (cx + 120, foot - 84), (cx + 122, foot - 76), (cx + 28, foot - 100)]
    glassy(im, body, GLASS, 100, (150, 60, 140), .45); glassy(im, neck, GLASS, 90)
    d = ImageDraw.Draw(im); d.arc((cx - 24, foot - 120, cx + 6, foot - 90), 200, 280, fill=(255, 255, 255, 220), width=2)
def ether_and_mask(im, cx, foot):
    """a brown ether bottle with a paper label, and beside it a wire-frame ether mask with its gauze, ready on the bench"""
    shaded(im, [(cx - 24, foot - 110), (cx + 24, foot - 110), (cx + 24, foot), (cx - 24, foot)], (110, 60, 20), spec=.5)
    cylinder(im, (cx - 10, foot - 136, cx + 10, foot - 108), (100, 54, 18)); d = ImageDraw.Draw(im)
    d.rectangle((cx - 12, foot - 146, cx + 12, foot - 134), fill=(60, 40, 24, A))
    d.rectangle((cx - 20, foot - 80, cx + 20, foot - 40), fill=(236, 226, 200, A)); d.text((cx - 17, foot - 70), 'ETHER', fill=(60, 20, 20, A)); d.line((cx - 16, foot - 52, cx + 16, foot - 52), fill=(60, 20, 20, A), width=1)
    mx = cx + 70                                                                                                                               # the mask: an oval wire cage over gauze, with a handle
    d.ellipse((mx - 34, foot - 30, mx + 34, foot - 8), fill=(70, 70, 74, A))
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.pieslice((mx - 32, foot - 74, mx + 32, foot + 6), 180, 360, fill=(240, 236, 226, 200)); im.alpha_composite(g); d = ImageDraw.Draw(im)
    for k in range(-3, 4): d.arc((mx - 32 + abs(k) * 0, foot - 74, mx + 32, foot + 6), 180, 360, fill=STEEL_D + (A,), width=2) if k == 0 else d.line((mx + k * 9, foot - 20, mx + k * 7, foot - 70 + abs(k) * 7), fill=STEEL_D + (A,), width=2)
    d.line((mx + 32, foot - 22, mx + 70, foot - 40), fill=STEEL_D + (A,), width=4)
def mortar(im, cx, foot):
    shaded(im, [(cx - 34, foot - 50), (cx + 34, foot - 50), (cx + 24, foot - 6), (cx - 24, foot - 6)], (196, 190, 176), spec=.3); d = ImageDraw.Draw(im)
    d.rectangle((cx - 20, foot - 8, cx + 20, foot), fill=(160, 154, 140, A)); d.ellipse((cx - 34, foot - 56, cx + 34, foot - 44), fill=(120, 116, 104, A))
    d.line((cx + 4, foot - 52, cx + 40, foot - 104), fill=(210, 204, 190, A), width=10); d.ellipse((cx + 32, foot - 112, cx + 48, foot - 96), fill=(210, 204, 190, A))
def scales(im, cx, foot):
    d = ImageDraw.Draw(im); d.rectangle((cx - 30, foot - 8, cx + 30, foot), fill=BRASS_D + (A,)); d.line((cx, foot - 8, cx, foot - 100), fill=BRASS + (A,), width=4)
    d.line((cx - 50, foot - 96, cx + 50, foot - 100), fill=BRASS + (A,), width=4)
    for sx in (-50, 50):
        d.line((cx + sx, foot - 98, cx + sx - 14, foot - 50), fill=BRASS_D + (A,), width=1); d.line((cx + sx, foot - 98, cx + sx + 14, foot - 50), fill=BRASS_D + (A,), width=1)
        shaded(im, [(cx + sx - 20, foot - 52), (cx + sx + 20, foot - 52), (cx + sx + 12, foot - 42), (cx + sx - 12, foot - 42)], BRASS, spec=.6); d = ImageDraw.Draw(im)

def lab_left11():
    im, d = labwall()
    # the shelf of books, now shaded
    shadow(im, (88, 226, 740, 246), 6, 150)
    shaded(im, [(90, 220), (734, 220), (734, 238), (90, 238)], OAK_L, vert=True, spec=.2); d = ImageDraw.Draw(im)
    rnd = random.Random(12); x = 104
    while x < 700:
        w = rnd.randint(18, 30); hgt = rnd.randint(70, 110); c = rnd.choice([(92, 30, 30), (40, 56, 70), (70, 56, 30), (40, 60, 40), (60, 40, 60)])
        shaded(im, [(x, 220 - hgt), (x + w, 220 - hgt), (x + w, 220), (x, 220)], c, spec=.15); d = ImageDraw.Draw(im)
        d.line((x + 3, 220 - hgt + 12, x + w - 3, 220 - hgt + 12), fill=BRASS + (A,), width=2); x += w + rnd.randint(0, 6)
    tool_rack(im, 90, 248, 720, 384)
    bowl_on_hook(im, 770, 300)
    # the workbench
    shadow(im, (50, 500, 790, 812), 14, 160)
    shaded(im, [(60, 504), (800, 504), (800, 530), (60, 530)], OAK_L, vert=True, spec=.2); d = ImageDraw.Draw(im)
    for x in (80, 760): shaded(im, [(x, 530), (x + 24, 530), (x + 24, 800), (x, 800)], OAK)
    d = ImageDraw.Draw(im); d.rectangle((80, 700, 784, 716), fill=OAK_D + (A,))
    # on the bench, left to right
    d.rectangle((96, 478, 330, 504), fill=(90, 50, 30, A)); d.rectangle((96, 474, 330, 480), fill=(110, 66, 40, A))          # an instrument roll, open
    for k in range(9): x = 110 + k * 24; d.line((x, 480, x + 4, 500), fill=STEEL + (A,), width=3); d.rectangle((x - 2, 476, x + 4, 484), fill=(30, 24, 20, A))
    retort(im, 400, 504)
    ether_and_mask(im, 600, 504)
    mortar(im, 720, 504)
    scales(im, 520, 504)
    # under the bench: the crate (kept), and a stone demijohn
    shadow(im, (470, 610, 724, 804), 8, 140)
    shaded(im, [(470, 610), (720, 610), (720, 800), (470, 800)], (150, 116, 72), vert=True, amb=.65); d = ImageDraw.Draw(im)
    d.line((470, 610, 720, 800), fill=(110, 80, 46, A), width=6); d.line((720, 610, 470, 800), fill=(110, 80, 46, A), width=6)
    d.rectangle((520, 690, 680, 724), fill=(226, 214, 186, A)); d.text((530, 700), 'THE SUBJECT: PARTS TO FOLLOW', fill=(60, 30, 20, A))
    sphere(im, (160, 640, 300, 800), (186, 170, 140), spec=.3); d = ImageDraw.Draw(im); cylinder(im, (216, 610, 244, 650), (170, 154, 126)); d = ImageDraw.Draw(im)
    d.text((186, 720), 'AQUA VITAE', fill=(70, 50, 30, A))
    return im

def lab_right_alembic():
    """the alembic gets its own place, on the right wall's floor beside the coil"""
    base = os.path.join(OUT, 'lab-right-base.png')
    if not os.path.exists(base): import shutil; shutil.copy(os.path.join(OUT, 'lab-right.png'), base)
    im = Image.open(base).convert('RGBA')
    floorshadow(im, 360, 800, 200, 18, 150)
    alembic(im, 340, 798)
    return im

if __name__ == '__main__':
    save(lab_left11(), 'lab-left')
    save(lab_right_alembic(), 'lab-right')
