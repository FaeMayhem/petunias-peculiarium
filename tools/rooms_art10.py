# The map cabinet (16 Dec 2026, Marie: "a cabinet that stores various maps, maybe maps that relate to episodes. They should be
# loadable"). A plan chest by the map room door, one shallow drawer per story; open a drawer and the map unrolls.
# The maps are Petunia's own, drawn in ink on old paper: places as she remembers them, not surveys. Written to images/maps/.
# Also furnishes the bare left wall: framed sea charts and a barrel of rolled charts. Run: python3 tools/rooms_art10.py
import math, random, sys, os, shutil
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
from rooms_art3 import sphere, cylinder, floorshadow, dk, lt
from rooms_art9 import shaded
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MAPS = os.path.join(ROOT, 'images', 'maps'); os.makedirs(MAPS, exist_ok=True)
MW, MH = 1100, 760
INK, INK_L, SEA, RED = (58, 40, 26), (120, 96, 70), (150, 170, 166), (150, 40, 34)
def font(sz, italic=False):
    for f in (['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf'] if italic else []) + ['/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf']:
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()

def paper(seed):
    rnd = np.random.default_rng(seed)
    base = np.zeros((MH, MW, 3), np.float32) + np.array([226, 210, 176], np.float32)
    n = rnd.normal(0, 1, (MH // 8 + 1, MW // 8 + 1)).astype(np.float32)
    n = np.array(Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype(np.uint8)).resize((MW, MH), Image.BICUBIC), np.float32) / 255
    base *= (.9 + .14 * n[..., None])
    yy, xx = np.mgrid[0:MH, 0:MW].astype(np.float32); r = np.sqrt(((xx - MW / 2) / (MW / 2)) ** 2 + ((yy - MH / 2) / (MH / 2)) ** 2)
    base *= np.clip(1.08 - .32 * r ** 2.4, .55, 1)[..., None] * np.array([1, .97, .9])                          # browned edges
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    r2 = random.Random(seed)
    for _ in range(5):                                                                                          # foxing spots and a tea ring
        x, y, s = r2.randint(60, MW - 60), r2.randint(60, MH - 60), r2.randint(6, 22); d.ellipse((x - s, y - s, x + s, y + s), fill=(176, 140, 96, 50))
    x, y = r2.randint(700, 980), r2.randint(80, 200); d.ellipse((x - 60, y - 60, x + 60, y + 60), outline=(160, 120, 80, 60), width=5)
    for x in (MW // 3, 2 * MW // 3): d.line((x, 0, x, MH), fill=(190, 170, 136, 120), width=2)                    # fold lines
    d.line((0, MH // 2, MW, MH // 2), fill=(190, 170, 136, 120), width=2)
    return im

def coast(pts, rnd, rough=10, steps=6):
    out = []
    for p, q in zip(pts, pts[1:]):
        for k in range(steps):
            t = k / steps; out.append((p[0] + (q[0] - p[0]) * t + rnd.uniform(-rough, rough), p[1] + (q[1] - p[1]) * t + rnd.uniform(-rough, rough)))
    out.append(pts[-1]); return out
def land(d, pts, rnd, rough=10):
    c = coast(pts, rnd, rough); d.polygon(c, fill=(214, 196, 156, 255)); d.line(c + [c[0]], fill=INK + (255,), width=3)
    for k in range(1, 4):                                                                                       # hachured shoreline, the old way
        d.line([(x + (k * 6 if i % 2 else -k * 6) * 0, y) for i, (x, y) in enumerate(c)], fill=INK_L + (60,), width=1)
    return c
def waves(d, box, rnd, n=40):
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1); d.arc((x, y, x + 16, y + 8), 200, 340, fill=INK_L + (120,), width=1); d.arc((x + 14, y, x + 30, y + 8), 200, 340, fill=INK_L + (120,), width=1)
def compass(d, cx, cy, r):
    for k in range(8):
        a = math.radians(k * 45 - 90); L = r if k % 2 == 0 else r * .6; w = r * .14
        tip = (cx + L * math.cos(a), cy + L * math.sin(a)); l = (cx + w * math.cos(a - math.pi / 2), cy + w * math.sin(a - math.pi / 2)); rr = (cx + w * math.cos(a + math.pi / 2), cy + w * math.sin(a + math.pi / 2))
        d.polygon([l, tip, (cx, cy)], fill=INK + (255,)); d.polygon([rr, tip, (cx, cy)], fill=(226, 210, 176, 255), outline=INK + (255,))
    d.ellipse((cx - r * .7, cy - r * .7, cx + r * .7, cy + r * .7), outline=INK + (255,), width=2); d.text((cx - 6, cy - r - 26), 'N', font=font(20), fill=INK + (255,))
def cartouche(d, title, sub, x=60, y=40):
    f1, f2 = font(34), font(19, True); w = max(d.textlength(title, font=f1), d.textlength(sub, font=f2)) + 60
    d.rounded_rectangle((x, y, x + w, y + 96), 14, fill=(232, 218, 186, 255), outline=INK + (255,), width=3); d.rounded_rectangle((x + 6, y + 6, x + w - 6, y + 90), 10, outline=INK + (255,), width=1)
    d.text((x + 30, y + 14), title, font=f1, fill=INK + (255,)); d.text((x + 30, y + 58), sub, font=f2, fill=RED + (255,))
def sign(d): d.text((MW - 300, MH - 46), 'drawn from memory, P. P.', font=font(18, True), fill=INK + (255,))
def label(d, x, y, t, sz=20, it=True, col=INK): d.text((x, y), t, font=font(sz, it), fill=col + (255,))
def X(d, x, y, s=16): d.line((x - s, y - s, x + s, y + s), fill=RED + (255,), width=5); d.line((x - s, y + s, x + s, y - s), fill=RED + (255,), width=5)
def street(d, pts, w=16): d.line(pts, fill=(236, 226, 200, 255), width=w); d.line(pts, fill=INK + (255,), width=1)
def block(d, box): d.rectangle(box, fill=(204, 184, 146, 255), outline=INK + (255,), width=2)

def m_pickwick():
    im = paper(1); d = ImageDraw.Draw(im); rnd = random.Random(1)
    for x in range(0, MW, 150):
        for y in range(160, MH, 130): block(d, (x + 20, y + 20, x + 130, y + 110))
    street(d, [(0, 300), (MW, 290)], 26); label(d, 40, 262, 'BEACH STREET', 18, False)
    street(d, [(560, 140), (580, MH)], 24); label(d, 590, 560, 'HARRISON AVE.', 18, False)
    street(d, [(300, 140), (290, MH)], 22); label(d, 160, 620, 'WASHINGTON ST.', 18, False)
    street(d, [(0, 520), (MW, 530)], 18)
    d.rectangle((470, 310, 560, 400), fill=(170, 120, 100, 255), outline=INK + (255,), width=3)
    X(d, 515, 355, 22); label(d, 610, 420, 'the Pickwick Club, 4 July 1925.', 22); label(d, 610, 452, 'Forty feet down by morning.', 20); d.line((600, 430, 540, 380), fill=RED + (255,), width=2)
    cartouche(d, 'Beach Street', 'Episode 1: Forty Feet Down'); compass(d, 980, 640, 60); sign(d); return im
def m_harbor():
    im = paper(2); d = ImageDraw.Draw(im); rnd = random.Random(2)
    d.rectangle((0, 0, MW, MH), fill=SEA + (90,)); waves(d, (300, 200, 1050, 720), rnd, 60)
    land(d, [(0, 140), (300, 150), (360, 260), (330, 420), (200, 520), (0, 560)], rnd, 12); label(d, 60, 300, 'BOSTON', 30, False)
    for (x, y, s, n) in [(560, 360, 50, 'Castle I.'), (700, 260, 40, 'Long I.'), (700, 470, 30, 'Gallops I.'), (900, 520, 34, 'Lovells I.')]:
        land(d, [(x - s, y), (x, y - s * .6), (x + s, y), (x, y + s * .6)], rnd, 5); label(d, x - s, y + s * .7, n, 16)
    cx, cy = 840, 400; land(d, [(cx - 70, cy), (cx, cy - 45), (cx + 70, cy), (cx, cy + 45)], rnd, 4)                   # Georges Island
    pts = [(cx + 46 * math.cos(math.radians(a)), cy + 30 * math.sin(math.radians(a))) for a in range(-90, 270, 72)]
    star = []
    for i, p in enumerate(pts): star += [p, (cx + 30 * math.cos(math.radians(-90 + 72 * i + 36)), cy + 20 * math.sin(math.radians(-90 + 72 * i + 36)))]
    d.polygon(star, fill=(150, 140, 126, 255), outline=INK + (255,), width=2)
    X(d, cx + 10, cy - 4, 12); label(d, cx - 240, cy - 170, 'Fort Warren, Georges Island.', 22); label(d, cx - 240, cy - 142, 'She walks the ramparts in black.', 18); d.line((cx - 60, cy - 116, cx - 10, cy - 30), fill=RED + (255,), width=2)
    cartouche(d, 'Boston Harbor', 'Episode 2: The Lady in Black'); compass(d, 980, 650, 56); sign(d); return im
def m_ether():
    im = paper(3); d = ImageDraw.Draw(im)
    # the Bulfinch Building, front elevation, with the dome on top
    d.rectangle((250, 330, 850, 660), fill=(220, 206, 172, 255), outline=INK + (255,), width=3)
    for x in range(290, 830, 80):
        for y in (380, 480, 580): d.rectangle((x, y, x + 36, y + 60), outline=INK + (255,), width=2)
    d.polygon([(430, 330), (670, 330), (550, 270)], outline=INK + (255,), fill=(214, 196, 156, 255), width=3)
    for x in range(440, 670, 40): d.rectangle((x, 520, x + 14, 660), fill=(214, 196, 156, 255), outline=INK + (255,), width=2)           # columns
    d.rectangle((500, 230, 600, 270), outline=INK + (255,), width=3, fill=(214, 196, 156, 255)); d.pieslice((490, 170, 610, 290), 180, 360, fill=(200, 186, 150, 255), outline=INK + (255,), width=3)
    X(d, 550, 220, 14); label(d, 640, 150, 'The Ether Dome, top floor.', 22); label(d, 640, 180, '16 October 1846. Morton, Warren, a tumour.', 18)
    d.line((630, 186, 606, 214), fill=RED + (255,), width=3)
    label(d, 250, 680, 'Massachusetts General Hospital: the Bulfinch Building (elevation, by eye)', 18)
    cartouche(d, 'The Ether Dome', 'Episode 3'); sign(d); return im
def m_college():
    src = os.path.join(ROOT, 'images', 'ep04', 'medical-college-floor-plan-nlm.jpg')
    im = paper(4); d = ImageDraw.Draw(im)
    if os.path.exists(src):
        pl = Image.open(src).convert('L'); pl.thumbnail((820, 520)); pl = Image.merge('RGBA', [pl.point(lambda v: 58 + v * .66), pl.point(lambda v: 40 + v * .66), pl.point(lambda v: 26 + v * .6), Image.new('L', pl.size, 210)])
        im.alpha_composite(pl, ((MW - pl.width) // 2, 170)); d = ImageDraw.Draw(im)
        label(d, 120, MH - 60, 'Copied from the floor plan printed for the trial, 1850. The privy is the part that matters.', 18)
    cartouche(d, 'The Medical College, North Grove St.', 'Episode 4: A Turkey for Mr. Littlefield'); sign(d); return im
def m_scollay():
    im = paper(5); d = ImageDraw.Draw(im)
    street(d, [(0, 420), (420, 400), (1100, 380)], 30); label(d, 40, 380, 'TREMONT ROW', 18, False)
    street(d, [(420, 400), (520, 760)], 26); street(d, [(420, 400), (400, 140)], 22); street(d, [(420, 400), (760, 160)], 24); label(d, 600, 250, 'HANOVER ST.', 18, False); label(d, 290, 220, 'COURT ST.', 18, False)
    d.ellipse((360, 340, 480, 460), fill=(236, 226, 200, 255), outline=INK + (255,), width=2); label(d, 365, 470, 'Scollay Square', 22)
    for (x, y, t) in [(640, 420, 'Austin & Stone’s Dime Museum'), (180, 470, 'the Old Howard'), (720, 300, 'a waxworks, briefly')]:
        block(d, (x, y, x + 100, y + 70)); label(d, x - 10, y + 76, t, 17)
    X(d, 690, 455, 16); label(d, 600, 560, 'Isaac W. Sprague, the Living Skeleton,', 20); label(d, 600, 588, 'paid by the week, and by the pound.', 18)
    cartouche(d, 'Scollay Square', 'Episode 5: Worth His Weight in Dimes'); compass(d, 120, 650, 50); sign(d); return im
def m_boon():
    im = paper(6); d = ImageDraw.Draw(im); rnd = random.Random(6)
    d.rectangle((0, 0, MW, MH), fill=SEA + (90,)); waves(d, (300, 100, 1080, 740), rnd, 70)
    land(d, [(0, 0), (380, 0), (330, 160), (280, 300), (300, 420), (200, 600), (0, 700)], rnd, 14)
    label(d, 70, 200, 'MAINE', 34, False); label(d, 150, 430, 'York', 22); label(d, 120, 600, 'Portsmouth', 20)
    land(d, [(760, 380), (790, 366), (812, 384), (786, 398)], rnd, 3); label(d, 700, 410, 'Boon Island', 24)
    X(d, 786, 382, 14)
    d.line([(1100, 120), (980, 220), (860, 330), (792, 376)], fill=RED + (255,), width=3)
    for k in range(10): t = k / 10; d.line((1100 - 300 * t, 120 + 250 * t, 1100 - 300 * t - 8, 120 + 250 * t + 10), fill=RED + (255,), width=3)
    label(d, 440, 440, 'The Nottingham Galley struck here, 11 December 1710.', 20); label(d, 440, 468, 'Twenty-four days on the rock.', 18)
    label(d, 880, 160, 'from London', 18)
    cartouche(d, 'Boon Island', 'Episode 6: Boon Appétit', 420, 600); compass(d, 980, 650, 50); sign(d); return im
def m_padihershef():
    im = paper(7); d = ImageDraw.Draw(im); rnd = random.Random(7)
    d.rectangle((0, 0, MW, MH), fill=SEA + (70,)); waves(d, (0, 0, MW, MH), rnd, 60)
    land(d, [(0, 60), (260, 40), (300, 300), (180, 500), (0, 520)], rnd, 14); label(d, 40, 200, 'AMERICA', 26, False); label(d, 190, 250, 'Boston', 20)
    land(d, [(700, 80), (1100, 60), (1100, 480), (980, 460), (900, 300), (760, 260)], rnd, 14); label(d, 900, 140, 'EUROPE', 26, False)
    land(d, [(720, 480), (1100, 470), (1100, 760), (700, 760)], rnd, 14); label(d, 820, 640, 'EGYPT', 26, False)
    d.line([(1030, 740), (1040, 600), (1030, 500)], fill=(90, 130, 150, 255), width=4); label(d, 1046, 600, 'Nile', 16)
    X(d, 1036, 690, 12); label(d, 860, 700, 'Thebes', 18); X(d, 1050, 330, 10); label(d, 970, 340, 'Smyrna', 18)
    d.line([(1036, 690), (1030, 500), (1050, 330)], fill=RED + (255,), width=3)
    pts = [(1050, 330), (760, 380), (520, 380), (300, 280), (240, 250)]
    for p, q in zip(pts, pts[1:]):
        for k in range(8): t = k / 8; x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; d.line((x, y, x + (q[0] - p[0]) / 16, y + (q[1] - p[1]) / 16), fill=RED + (255,), width=3)
    label(d, 420, 400, 'by ship, 1823, a gift for the hospital', 20); X(d, 240, 250, 12)
    cartouche(d, 'Padihershef’s Journey', 'Bonus: the mummy at the General'); sign(d); return im

def m_chicopee():
    """Episode 7 (21 Dec 2026): the bad whiskey's road, from Brooklyn up the Sound and the Connecticut River to Chicopee Falls"""
    im = paper(8); d = ImageDraw.Draw(im); rnd = random.Random(8); river = (110, 146, 150, 255)
    sea = [(0, 760), (150, 760), (176, 700), (190, 690), (335, 566), (446, 512), (531, 466), (711, 474), (790, 450), (866, 454), (986, 440), (1100, 424), (1100, 760)]
    c = coast(sea[2:12], rnd, 5); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.polygon([(150, 760)] + c + [(1100, 760)], fill=SEA + (190,)); im.alpha_composite(ov); d = ImageDraw.Draw(im); d.line(c, fill=INK + (255,), width=3)
    waves(d, (760, 480, 1080, 740), rnd, 30)
    li = coast([(205, 712), (269, 640), (474, 596), (632, 588), (743, 520), (700, 588), (863, 552), (664, 652), (411, 732), (221, 752), (205, 712)], rnd, 4, 5)
    d.polygon(li, fill=(214, 196, 156, 255)); d.line(li, fill=INK + (255,), width=3); label(d, 440, 640, 'LONG ISLAND', 20, False); label(d, 545, 528, 'the Sound', 17)
    pts = [(652, 0), (640, 60), (628, 104), (640, 136), (634, 172), (630, 212), (608, 296), (626, 352), (668, 392), (700, 436), (711, 474)]
    d.line(pts, fill=INK + (255,), width=13, joint='curve'); d.line(pts, fill=river, width=9, joint='curve')
    d.line([(638, 138), (672, 128), (720, 136), (770, 120)], fill=INK + (255,), width=6); d.line([(638, 138), (672, 128), (720, 136), (770, 120)], fill=river, width=3)
    label(d, 700, 384, 'the Connecticut River', 17)
    for a in range(0, 1100, 22): d.line((a, 222, a + 11, 222), fill=INK_L + (255,), width=2)
    label(d, 890, 194, 'MASSACHUSETTS', 19, False); label(d, 890, 232, 'CONNECTICUT', 19, False); label(d, 40, 480, 'NEW YORK', 22, False)
    road = [(212, 706), (232, 660), (345, 548), (450, 494), (531, 458), (560, 380), (592, 296), (614, 212), (618, 172), (652, 130)]
    for p, q in zip(road, road[1:]):
        n = max(2, int(math.dist(p, q) / 18))
        for k in range(n): t = k / n; u = (k + .6) / n; d.line((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u), fill=RED + (255,), width=4)
    for x, y, t, lx, ly in ((627, 104, 'Holyoke', 530, 84), (632, 172, 'Springfield', 492, 158), (630, 212, 'Thompsonville', 650, 192), (606, 296, 'Hartford', 640, 284), (531, 458, 'New Haven', 410, 424), (570, 376, 'Meriden', 474, 346), (212, 706, 'Brooklyn', 60, 704)):
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=INK + (255,)); label(d, lx, ly, t, 20)
    X(d, 662, 130, 14); label(d, 690, 142, 'Chicopee Falls', 26); label(d, 690, 58, 'The American House, Christmas Eve 1919.', 18); label(d, 690, 84, 'He only stopped in for one.', 19)
    label(d, 40, 640, 'Two barrels, out', 17); label(d, 40, 662, 'of a warehouse.', 17); label(d, 640, 318, 'thirteen dead here', 17)
    cartouche(d, 'The Whiskey’s Road', 'Episode 7: A Long Winter’s Nap', 40, 40); compass(d, 980, 590, 46); sign(d); return im

DRAWERS = [('ep01', 'Beach Street', m_pickwick), ('ep02', 'Boston Harbor', m_harbor), ('ep03', 'The Ether Dome', m_ether), ('ep04', 'The Medical College', m_college),
           ('ep05', 'Scollay Square', m_scollay), ('ep06', 'Boon Island', m_boon), ('ep07', 'The Whiskey’s Road', m_chicopee), ('padihershef', 'Padihershef', m_padihershef)]

def plan_chest(im, x0, y0, x1, y1):
    """a mahogany plan chest: eight shallow drawers with brass label-holders and pulls"""
    shadow(im, (x0 - 8, y0 + 10, x1 + 12, y1 + 8), 12, 160)
    MAH = (96, 44, 30)
    shaded(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], MAH, amb=.6, spec=.15); d = ImageDraw.Draw(im)
    d.rectangle((x0 - 8, y0 - 14, x1 + 8, y0), fill=lt(MAH, 1.2) + (A,), outline=dk(MAH, .5) + (A,), width=2)
    n = 8; h = (y1 - y0 - 20) / n
    for k in range(n):
        y = y0 + 10 + k * h
        shaded(im, [(x0 + 10, y + 3), (x1 - 10, y + 3), (x1 - 10, y + h - 3), (x0 + 10, y + h - 3)], lt(MAH, 1.08), vert=True, amb=.65); d = ImageDraw.Draw(im)
        d.rectangle((x0 + 10, y + 3, x1 - 10, y + h - 3), outline=dk(MAH, .45) + (A,), width=2)
        cx = (x0 + x1) / 2
        d.rectangle((cx - 30, y + h * .25, cx + 30, y + h * .6), fill=BRASS + (A,)); d.rectangle((cx - 24, y + h * .3, cx + 24, y + h * .55), fill=(236, 226, 200, A))
        for sx in (-60, 60): d.ellipse((cx + sx - 7, y + h * .35, cx + sx + 7, y + h * .55), fill=BRASS_L + (A,))
    # a map left out on top, half unrolled
    cylinder(im, (x0 + 20, y0 - 40, x0 + 130, y0 - 14), (226, 210, 176), horizontal=True); d = ImageDraw.Draw(im)
    d.polygon([(x0 + 130, y0 - 40), (x1 - 20, y0 - 30), (x1 - 30, y0 - 14), (x0 + 130, y0 - 14)], fill=(220, 204, 168, A))
    d.line((x0 + 150, y0 - 26, x1 - 60, y0 - 22), fill=INK + (A,), width=2); d.ellipse((x1 - 80, y0 - 32, x1 - 60, y0 - 18), outline=RED + (A,), width=2)
    d.rectangle((x0 - 2, y0 - 70, x1 + 2, y0 - 50), fill=BRASS + (A,)); d.text((x0 + 20, y0 - 66), 'MAPS OF THE STORIES', fill=(50, 30, 10, A))

def framed_chart(im, box, seed):
    x0, y0, x1, y1 = box; shadow(im, (x0 - 4, y0 + 6, x1 + 8, y1 + 10), 8, 140); d = ImageDraw.Draw(im)
    d.rectangle(box, fill=BRASS_D + (A,)); d.rectangle((x0 + 8, y0 + 8, x1 - 8, y1 - 8), fill=(220, 206, 172, A))
    rnd = random.Random(seed); pts = [(x0 + 12, y0 + 30)]
    for k in range(10): pts.append((x0 + 12 + (x1 - x0 - 24) * (k + 1) / 10, y0 + 30 + rnd.uniform(0, (y1 - y0) * .5)))
    d.line(pts, fill=INK + (A,), width=2); d.polygon(pts + [(x1 - 12, y0 + 12), (x0 + 12, y0 + 12)], fill=(200, 184, 146, A))
    for _ in range(14): x, y = rnd.uniform(x0 + 20, x1 - 20), rnd.uniform(y0 + (y1 - y0) * .55, y1 - 20); d.text((x, y), str(rnd.randint(3, 40)), fill=INK_L + (A,))   # soundings
    for a in range(0, 360, 45): d.line(((x0 + x1) / 2, (y0 + y1) * .5 + 20, (x0 + x1) / 2 + 30 * math.cos(math.radians(a)), (y0 + y1) * .5 + 20 + 30 * math.sin(math.radians(a))), fill=INK_L + (A,), width=1)
def chart_barrel(im, cx, foot):
    floorshadow(im, cx, foot, 160, 16, 140)
    for k, (dx, h, c) in enumerate([(-30, 190, (226, 210, 176)), (-8, 230, (214, 196, 156)), (14, 170, (236, 222, 190)), (34, 210, (220, 204, 168))]):
        cylinder(im, (cx + dx - 11, foot - 100 - h, cx + dx + 11, foot - 60), c)
        d = ImageDraw.Draw(im); d.ellipse((cx + dx - 11, foot - 106 - h, cx + dx + 11, foot - 94 - h), fill=dk(c, .8) + (A,)); d.line((cx + dx - 11, foot - 140, cx + dx + 11, foot - 140), fill=RED + (A,), width=3)
    cylinder(im, (cx - 70, foot - 130, cx + 70, foot), (110, 70, 40)); d = ImageDraw.Draw(im)
    for y in (foot - 110, foot - 20): d.rectangle((cx - 72, y, cx + 72, y + 10), fill=(50, 46, 44, A))
    d.ellipse((cx - 70, foot - 140, cx + 70, foot - 120), fill=(60, 36, 20, A))

if __name__ == '__main__':
    for slug, name, fn in DRAWERS: fn().convert('RGB').save(os.path.join(MAPS, slug + '.webp'), quality=82)
    src = os.path.join(OUT, 'map-back.png'); base = os.path.join(OUT, 'map-back-base.png')
    if not os.path.exists(base): shutil.copy(src, base)
    im = Image.open(base).convert('RGBA'); plan_chest(im, 30, 520, 270, 798); save(im, 'map-back')
    src = os.path.join(OUT, 'map-left.png'); base = os.path.join(OUT, 'map-left-base.png')
    if not os.path.exists(base): shutil.copy(src, base)
    im = Image.open(base).convert('RGBA')
    framed_chart(im, (60, 120, 300, 300), 1); framed_chart(im, (340, 110, 640, 330), 2); framed_chart(im, (680, 130, 790, 290), 3)
    chart_barrel(im, 82, 798); save(im, 'map-left')
