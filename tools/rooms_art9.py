# The attic, weirder (16 Dec 2026, Marie): "a little weirder, creepier, cobwebs and weird items, a classroom skeleton and a dress
# form, another mannequin wearing a big Victorian dress and a giant hat... make the attic explorable... items related to the Sims game."
# Plus her answers: old music recordings (a phonograph and a box of 78s), taxidermy oddities, mourning jewellery.
# Shapes are shaded across their width (shaded()) so cloth and wood read as round, not cardboard. Run: python3 tools/rooms_art9.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
from rooms_art3 import sphere, cylinder, floorshadow, dk, lt
from PIL import Image, ImageDraw, ImageFilter

def shaded(im, pts, col, light=-.55, amb=.45, spec=.0, vert=False):
    """fill a polygon with shading across it, as if it were round: lit on the left, falling into shadow on the right"""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1; w, h = x1 - x0, y1 - y0
    if w < 2 or h < 2: return
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in pts], fill=255)
    n = h if vert else w
    t = (np.arange(n, dtype=np.float32) + .5) / n * 2 - 1
    nz = np.sqrt(np.clip(1 - t * t, 0, 1)); lam = np.clip(light * t + .85 * nz, 0, 1)
    shade = amb + .7 * lam + (lam ** 16) * spec
    c = np.clip(np.array(col, np.float32)[None, :] * shade[:, None], 0, 255).astype(np.uint8)
    arr = np.repeat(c[:, None, :], w, axis=1) if vert else np.repeat(c[None, :, :], h, axis=0)
    tile = Image.fromarray(np.dstack([arr, np.array(m)]), 'RGBA'); im.alpha_composite(tile, (x0, y0))

def atticwall(seed, slope=True):
    im, d = new(bg=(70, 54, 40, A)); rnd = random.Random(seed)
    for x in range(0, W, 46):
        c = rnd.choice([(84, 64, 46), (76, 58, 42), (90, 70, 50), (70, 52, 38)])
        shaded(im, [(x, 0), (x + 45, 0), (x + 45, H), (x, H)], c, amb=.6)
        d = ImageDraw.Draw(im)
        for k in range(1): y = rnd.randint(170, 780); d.arc((x + 12, y, x + 28, y + rnd.randint(30, 60)), 0, 360, fill=dk(c, .85) + (A,), width=1)   # knots and grain
        for y in (190, 520): d.ellipse((x + 20, y, x + 25, y + 5), fill=(40, 36, 34, A))                                          # nail heads
    if slope:
        shaded(im, [(0, 0), (W, 0), (W, 170), (0, 170)], (44, 32, 24), vert=True, amb=.5)
        for x in range(30, W, 180): shaded(im, [(x, 0), (x + 34, 0), (x + 34, 180), (x, 180)], (64, 46, 30))
    d = ImageDraw.Draw(im); d.rectangle((0, 796, W, H), fill=(40, 30, 22, A))
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for _ in range(220): x, y = rnd.randrange(W), rnd.randrange(170, 790); r = rnd.choice([1, 1, 2]); gd.ellipse((x - r, y - r, x + r, y + r), fill=(240, 220, 180, rnd.randint(30, 90)))   # dust in the light
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(.6)))
    return im

def cobweb(im, cx, cy, r, a0, a1, seed, alpha=110):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g); rnd = random.Random(seed)
    spokes = [a0 + (a1 - a0) * k / 7 for k in range(8)]
    for a in spokes: d.line((cx, cy, cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))), fill=(220, 220, 214, alpha), width=1)
    for rr in range(int(r * .15), int(r), int(r / 7)):
        pts = []
        for a in spokes:
            q = rr * rnd.uniform(.9, 1.05); pts.append((cx + q * math.cos(math.radians(a)), cy + q * math.sin(math.radians(a))))
        for p, q in zip(pts, pts[1:]):
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; sx, sy = (mx - cx) * .07, (my - cy) * .07   # each thread sags inward
            d.line([p, (mx - sx, my - sy), q], fill=(220, 220, 214, alpha), width=1)
    for _ in range(3):                                                                                   # a few loose strands hanging down
        x = cx + rnd.uniform(-r * .6, r * .6) * (1 if a1 > 90 else .5); d.line((x, cy + 6, x + rnd.uniform(-8, 8), cy + r * rnd.uniform(.6, 1.2)), fill=(220, 220, 214, alpha // 2), width=1)
    im.alpha_composite(g)

def skeleton(im, cx, top):
    """the classroom skeleton, hung from its stand by a hook through the skull; bones shaded round"""
    BONE = (226, 216, 190); d = ImageDraw.Draw(im)
    floorshadow(im, cx, 798, 170, 18, 140); d = ImageDraw.Draw(im)
    d.line((cx, top - 40, cx, 790), fill=(40, 34, 30, A), width=6); d.line((cx - 60, 792, cx + 60, 792), fill=(40, 34, 30, A), width=8)        # the stand
    d.line((cx - 60, 792, cx - 76, 800), fill=(40, 34, 30, A), width=6); d.line((cx + 60, 792, cx + 76, 800), fill=(40, 34, 30, A), width=6)
    d.arc((cx - 14, top - 52, cx + 14, top - 24), 180, 360, fill=(120, 116, 110, A), width=4)
    sphere(im, (cx - 34, top, cx + 34, top + 72), BONE, spec=.3); d = ImageDraw.Draw(im)                                                  # the skull
    shaded(im, [(cx - 24, top + 52), (cx + 24, top + 52), (cx + 20, top + 92), (cx - 20, top + 92)], BONE); d = ImageDraw.Draw(im)        # jaw
    for sx in (-14, 14): d.ellipse((cx + sx - 11, top + 26, cx + sx + 11, top + 48), fill=(26, 18, 14, A))
    d.polygon([(cx, top + 50), (cx - 6, top + 62), (cx + 6, top + 62)], fill=(40, 28, 20, A))
    for k in range(-4, 5): d.line((cx + k * 4, top + 68, cx + k * 4, top + 80), fill=(120, 110, 92, A), width=2)                               # teeth
    for k in range(17): y = top + 96 + k * 13; shaded(im, [(cx - 7, y), (cx + 7, y), (cx + 7, y + 10), (cx - 7, y + 10)], BONE)           # the spine
    d = ImageDraw.Draw(im)
    for k in range(8):                                                                                                                         # ribs, curving round
        y = top + 128 + k * 17; w = 50 + 14 * math.sin(k / 7 * math.pi) - k * 2
        for sg in (-1, 1): d.arc((cx - w if sg < 0 else cx - 4, y - 10, cx + 4 if sg < 0 else cx + w, y + 26), 180 if sg < 0 else 270, 270 if sg < 0 else 360, fill=BONE + (A,), width=5); d.arc((cx - w if sg < 0 else cx - 4, y - 4, cx + 4 if sg < 0 else cx + w, y + 34), 90 if sg < 0 else 0, 180 if sg < 0 else 90, fill=dk(BONE, .75) + (A,), width=4)
    for sg in (-1, 1):                                                                                                                         # collarbones, shoulders, arms
        d.line((cx, top + 116, cx + sg * 56, top + 108), fill=BONE + (A,), width=6); sphere(im, (cx + sg * 56 - 9, top + 100, cx + sg * 56 + 9, top + 118), BONE); d = ImageDraw.Draw(im)
        ex, ey = cx + sg * 70, top + 230; hx, hy = cx + sg * 62, top + 330
        d.line((cx + sg * 56, top + 112, ex, ey), fill=BONE + (A,), width=9); d.line((ex, ey, hx, hy), fill=BONE + (A,), width=7); d.line((ex + sg * 4, ey, hx + sg * 6, hy), fill=dk(BONE, .8) + (A,), width=4)
        for f in range(4): d.line((hx + sg * f * 3, hy, hx + sg * (f * 4 - 2), hy + 34), fill=BONE + (A,), width=3)
    shaded(im, [(cx - 52, top + 300), (cx + 52, top + 300), (cx + 36, top + 360), (cx, top + 344), (cx - 36, top + 360)], BONE); d = ImageDraw.Draw(im)   # pelvis
    for sg in (-1, 1): d.ellipse((cx + sg * 22 - 7, top + 322, cx + sg * 22 + 7, top + 336), fill=(150, 136, 110, A))
    for sg in (-1, 1):                                                                                                                         # legs
        kx, ky = cx + sg * 30, top + 500; fx, fy = cx + sg * 32, top + 640
        d.line((cx + sg * 34, top + 350, kx, ky), fill=BONE + (A,), width=11); sphere(im, (kx - 12, ky - 10, kx + 12, ky + 12), BONE); d = ImageDraw.Draw(im)
        d.line((kx, ky, fx, fy), fill=BONE + (A,), width=9); d.line((kx + sg * 7, ky + 4, fx + sg * 7, fy), fill=dk(BONE, .8) + (A,), width=4)
        d.polygon([(fx - 10, fy), (fx + 10, fy), (fx + sg * 34, fy + 18), (fx - sg * 2, fy + 20)], fill=BONE + (A,))
    d.rectangle((cx + 46, top + 380, cx + 120, top + 410), fill=(236, 228, 206, A), outline=(90, 70, 50, A)); d.text((cx + 52, top + 388), 'MR. BONES', fill=(40, 24, 14, A))   # a school label

def dress_form(im, cx, top, foot, dress, bustle=False):
    """a dress form on its iron stand, in a mourning dress with a bodice, a fitted waist and a full skirt"""
    floorshadow(im, cx, foot, 190, 20, 140); d = ImageDraw.Draw(im)
    d.line((cx, top + 380, cx, foot - 20), fill=(30, 26, 24, A), width=8)
    for sg in (-1, 0, 1): d.line((cx, foot - 30, cx + sg * 60, foot), fill=(30, 26, 24, A), width=7)
    shaded(im, [(cx - 52, top), (cx + 52, top), (cx + 60, top + 60), (cx + 34, top + 170), (cx - 34, top + 170), (cx - 60, top + 60)], (150, 130, 106)); d = ImageDraw.Draw(im)   # the linen torso
    sphere(im, (cx - 14, top - 26, cx + 14, top + 4), (110, 90, 60))
    shaded(im, [(cx - 50, top + 40), (cx + 50, top + 40), (cx + 34, top + 170), (cx - 34, top + 170)], dress, spec=.25); d = ImageDraw.Draw(im)   # bodice
    pts = [(cx - 34, top + 168), (cx + 34, top + 168), (cx + 120 + (30 if bustle else 0), top + 420), (cx - 120, top + 420)]
    shaded(im, pts, dress, spec=.3); d = ImageDraw.Draw(im)                                                                                    # skirt
    for k in range(-3, 4): d.line((cx + k * 8, top + 176, cx + k * 34, top + 416), fill=dk(dress, .55) + (A,), width=3)                     # folds
    for k in range(-2, 3): d.line((cx + k * 8 + 4, top + 176, cx + k * 34 + 14, top + 410), fill=lt(dress, 1.6) + (90,), width=2)
    d.line((cx - 34, top + 170, cx + 34, top + 170), fill=(20, 18, 22, A), width=6)                                                            # the waist
    for y in range(int(top + 60), int(top + 160), 16): d.ellipse((cx - 3, y, cx + 3, y + 6), fill=(60, 60, 70, A))                           # jet buttons

def lady(im, cx, top, foot):
    """the mannequin in the enormous dress and the enormous hat: a lady of 1885, a bustle, a feathered cartwheel hat, a parasol"""
    DRESS = (110, 40, 60); floorshadow(im, cx, foot, 300, 26, 150); d = ImageDraw.Draw(im)
    pts = [(cx - 40, top + 200), (cx + 40, top + 200), (cx + 150, foot - 10), (cx + 160, foot), (cx - 150, foot), (cx - 140, foot - 10)]
    shaded(im, pts, DRESS, spec=.35); d = ImageDraw.Draw(im)
    shaded(im, [(cx + 30, top + 220), (cx + 110, top + 260), (cx + 140, top + 420), (cx + 60, top + 400)], dk(DRESS, .85), spec=.3); d = ImageDraw.Draw(im)   # the bustle
    for k in range(4):                                                                                                                          # flounces
        y = top + 380 + k * 90; w = 40 + (y - top - 200) * .26
        d.arc((cx - w, y - 20, cx + w, y + 24), 10, 170, fill=lt(DRESS, 1.4) + (A,), width=5)
    shaded(im, [(cx - 46, top + 90), (cx + 46, top + 90), (cx + 40, top + 204), (cx - 40, top + 204)], DRESS, spec=.3); d = ImageDraw.Draw(im)   # bodice
    for sg in (-1, 1): shaded(im, [(cx + sg * 46, top + 96), (cx + sg * 70, top + 110), (cx + sg * 74, top + 250), (cx + sg * 56, top + 250)], dk(DRESS, .9)); d = ImageDraw.Draw(im)   # sleeves
    d.polygon([(cx - 20, top + 92), (cx + 20, top + 92), (cx, top + 130)], fill=(236, 226, 206, A))                                          # lace at the throat
    sphere(im, (cx - 30, top + 20, cx + 30, top + 92), (196, 180, 160), spec=.2); d = ImageDraw.Draw(im)                                       # a blank wooden head
    shaded(im, [(cx - 130, top + 26), (cx + 130, top + 6), (cx + 120, top + 40), (cx - 120, top + 52)], (40, 34, 44), vert=True); d = ImageDraw.Draw(im)   # the hat brim, tilted
    shaded(im, [(cx - 50, top + 30), (cx + 50, top + 22), (cx + 40, top - 30), (cx - 40, top - 24)], (40, 34, 44)); d = ImageDraw.Draw(im)
    d.line((cx - 50, top + 26, cx + 50, top + 18), fill=(110, 40, 60, A), width=8)                                                            # ribbon
    for k, (ang, col) in enumerate([(-60, (236, 230, 220)), (-35, (60, 60, 70)), (-80, (190, 160, 200)), (-20, (236, 230, 220))]):          # ostrich plumes
        bx, by = cx + 20 + k * 10, top - 20
        for j in range(16):
            t = j / 15; x = bx + 140 * t * math.cos(math.radians(ang + 40 * t)); y = by + 140 * t * math.sin(math.radians(ang + 40 * t))
            d.line((x, y, x + 14 * math.cos(math.radians(ang + 120)), y + 14 * math.sin(math.radians(ang + 120))), fill=col + (A,), width=3)
            d.line((x, y, x + 12 * math.cos(math.radians(ang + 60)), y + 12 * math.sin(math.radians(ang + 60))), fill=col + (A,), width=3)
    sx, sy = cx + 160, top + 140                                                                                                                # a stuffed bird perched on the brim side
    d.line((cx - 76, top + 250, cx - 150, foot - 20), fill=(60, 40, 30, A), width=4)                                                          # a folded parasol leaning
    shaded(im, [(cx - 90, top + 300), (cx - 76, top + 250), (cx - 140, top + 520), (cx - 152, top + 500)], (220, 200, 210))

def phonograph(im, cx, foot):
    """a phonograph with a great brass horn, and a crate of 78s beside it (her collection of old recordings)"""
    floorshadow(im, cx, foot, 200, 18, 150); d = ImageDraw.Draw(im)
    shaded(im, [(cx - 70, foot - 110), (cx + 70, foot - 110), (cx + 70, foot), (cx - 70, foot)], (100, 60, 34), spec=.2); d = ImageDraw.Draw(im)
    d.rectangle((cx - 70, foot - 116, cx + 70, foot - 106), fill=(70, 40, 22, A)); d.ellipse((cx - 50, foot - 130, cx + 50, foot - 110), fill=(20, 18, 18, A))
    d.ellipse((cx - 8, foot - 124, cx + 8, foot - 116), fill=(180, 40, 40, A))
    d.line((cx + 30, foot - 124, cx + 50, foot - 200), fill=BRASS_D + (A,), width=8)
    horn = [(cx + 46, foot - 196), (cx + 60, foot - 206), (cx + 130, foot - 360), (cx - 20, foot - 380)]
    shaded(im, horn, BRASS, spec=.6); d = ImageDraw.Draw(im)
    d.ellipse((cx - 30, foot - 400, cx + 140, foot - 340), fill=(30, 22, 14, A), outline=BRASS_L + (A,), width=4)
    for k in range(5): d.line((cx + 52 + k * 3, foot - 204, cx - 16 + k * 34, foot - 370), fill=BRASS_D + (A,), width=2)
    bx = cx + 90                                                                                                                                # the crate of records
    d.rectangle((bx, foot - 70, bx + 120, foot), fill=(120, 90, 56, A), outline=(60, 40, 24, A), width=3)
    for k in range(7): d.rectangle((bx + 8 + k * 15, foot - 96 + (k % 3) * 4, bx + 18 + k * 15, foot - 70), fill=[(40, 30, 30), (110, 60, 40), (30, 40, 60)][k % 3] + (A,))
    d.text((bx + 14, foot - 50), '78s - TANGO', fill=(40, 24, 14, A))

def rocking_horse(im, cx, foot):
    floorshadow(im, cx, foot, 240, 18, 140); d = ImageDraw.Draw(im)
    d.arc((cx - 130, foot - 70, cx + 130, foot + 30), 15, 165, fill=(90, 44, 30, A), width=12)
    for sx in (-70, 70): d.line((cx + sx, foot - 30, cx + sx * .8, foot - 150), fill=(150, 130, 110, A), width=12)
    shaded(im, [(cx - 100, foot - 200), (cx + 70, foot - 200), (cx + 80, foot - 140), (cx - 100, foot - 140)], (196, 180, 160), vert=True, spec=.2); d = ImageDraw.Draw(im)
    shaded(im, [(cx + 50, foot - 200), (cx + 80, foot - 270), (cx + 140, foot - 250), (cx + 130, foot - 220), (cx + 80, foot - 180)], (196, 180, 160), spec=.2); d = ImageDraw.Draw(im)
    for k in range(12): d.line((cx + 54 + k * 3, foot - 204 - k * 5, cx + 40 + k * 2, foot - 190 - k * 4), fill=(60, 40, 30, A), width=4)     # mane
    for sp in [(cx - 60, foot - 186), (cx - 20, foot - 170), (cx + 20, foot - 188)]: d.ellipse((sp[0] - 9, sp[1] - 6, sp[0] + 9, sp[1] + 6), fill=(80, 70, 60, A))   # dapples
    d.ellipse((cx + 112, foot - 254, cx + 122, foot - 244), fill=(20, 14, 10, A))
    d.rectangle((cx - 40, foot - 214, cx + 10, foot - 196), fill=(140, 30, 30, A))                                                             # saddle
    d.line((cx + 112, foot - 236, cx + 80, foot - 160), fill=(240, 236, 226, 120), width=1)                                                     # a cobweb thread from its nose

def trunk(im, x, y, w, h, col, label=None):
    shadow(im, (x - 6, y + 10, x + w + 10, y + h + 8), 8, 140)
    shaded(im, [(x, y + h * .25), (x + w, y + h * .25), (x + w, y + h), (x, y + h)], col, spec=.15)
    cylinder(im, (x, y, x + w, int(y + h * .28)), dk(col, .95), horizontal=True); d = ImageDraw.Draw(im)
    for xx in (x + 14, x + w - 24): d.rectangle((xx, y, xx + 10, y + h), fill=BRASS_D + (A,))
    d.rectangle((x + w / 2 - 14, y + h * .22, x + w / 2 + 14, y + h * .4), fill=BRASS + (A,)); d.ellipse((x + w / 2 - 4, y + h * .28, x + w / 2 + 4, y + h * .36), fill=(20, 14, 10, A))
    if label: d.rectangle((x + 30, y + h * .5, x + 120, y + h * .7), fill=(230, 220, 196, A)); d.text((x + 36, y + h * .55), label, fill=(60, 30, 20, A))

def front():
    im = atticwall(91); d = ImageDraw.Draw(im)
    d.ellipse((330, 200, 494, 364), fill=(0, 0, 0, 0)); d.ellipse((330, 200, 494, 364), outline=OAK_D + (A,), width=12)
    d.line((412, 200, 412, 364), fill=OAK_D + (A,), width=6); d.line((330, 282, 494, 282), fill=OAK_D + (A,), width=6)
    shadow(im, (170, 400, 660, 810), 14, 160)
    shaded(im, [(180, 420), (644, 420), (644, 800), (180, 800)], OAK, spec=.1); d = ImageDraw.Draw(im)
    d.rectangle((200, 440, 624, 640), fill=(46, 40, 38, A), outline=OAK_D + (A,), width=4)
    for k, (x, c) in enumerate([(250, (150, 120, 80)), (340, (90, 140, 150)), (430, (170, 60, 60)), (520, (120, 110, 80))]):              # shapes behind the glass: last season's things
        d.rounded_rectangle((x, 520 - k % 2 * 30, x + 50, 630), 6, fill=dk(c, .5) + (A,))
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).polygon([(210, 450), (300, 450), (220, 630), (204, 630)], fill=(255, 255, 255, 40)); im.alpha_composite(g); d = ImageDraw.Draw(im)
    d.rectangle((300, 660, 524, 700), fill=(232, 222, 196, A)); d.text((320, 668), 'SEASON ONE', fill=(60, 30, 20, A)); d.text((310, 684), 'opens when it closes', fill=(110, 30, 30, A))
    d.rectangle((398, 700, 426, 740), fill=BRASS + (A,)); d.ellipse((404, 708, 420, 724), fill=(20, 14, 10, A))
    # a stuffed raven on top of the case, and a two-headed lamb under a dome beside it
    sphere(im, (230, 340, 300, 410), (30, 30, 36), spec=.5); d = ImageDraw.Draw(im)
    d.polygon([(232, 370), (190, 400), (240, 396)], fill=(24, 24, 30, A)); sphere(im, (270, 318, 310, 358), (30, 30, 36), spec=.5); d = ImageDraw.Draw(im)
    d.polygon([(306, 336), (330, 342), (306, 348)], fill=(60, 56, 50, A)); d.ellipse((290, 330, 298, 338), fill=(200, 160, 60, A))
    for lx in (250, 270): d.line((lx, 408, lx, 420), fill=(60, 50, 40, A), width=3)
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.rounded_rectangle((500, 300, 620, 420), 50, fill=(220, 230, 236, 50), outline=(230, 236, 240, 120), width=2); im.alpha_composite(g)
    sphere(im, (520, 350, 600, 400), (220, 210, 196)); d = ImageDraw.Draw(im)
    for hx in (522, 548): sphere(im, (hx - 18, 330, hx + 10, 360), (226, 216, 200)); d = ImageDraw.Draw(im); d.ellipse((hx - 10, 340, hx - 4, 346), fill=(20, 14, 10, A))
    for lx in (530, 556, 578, 592): d.line((lx, 396, lx, 418), fill=(200, 190, 176, A), width=4)
    d.rectangle((500, 414, 620, 420), fill=OAK_D + (A,))
    cobweb(im, 0, 170, 170, 0, 90, 1); cobweb(im, 824, 170, 150, 90, 180, 2); cobweb(im, 644, 420, 70, 180, 270, 3, 90); cobweb(im, 180, 420, 60, 270, 360, 4, 90)
    return im
def right():
    im = atticwall(92)
    trunk(im, 40, 620, 260, 176, (90, 40, 30), 'LIVERPOOL'); trunk(im, 70, 500, 200, 126, (40, 50, 70)); trunk(im, 320, 660, 200, 136, (70, 60, 30), 'CALCUTTA')
    d = ImageDraw.Draw(im)
    for k, c in enumerate([(240, 236, 226), (200, 160, 120), (190, 150, 200)]): d.ellipse((96 + k * 46, 470 - k * 4, 140 + k * 46, 500 - k * 4), fill=c + (A,))   # hatboxes on top
    dress_form(im, 660, 260, 796, (30, 26, 36))
    # mourning jewellery on a tray on the small trunk: jet beads, a hairwork brooch
    d = ImageDraw.Draw(im); d.ellipse((350, 640, 490, 668), fill=(150, 120, 70, A))
    for k in range(9): d.ellipse((364 + k * 12, 646 + (k % 2) * 4, 372 + k * 12, 654 + (k % 2) * 4), fill=(20, 20, 24, A))
    d.ellipse((440, 640, 470, 660), fill=(60, 40, 30, A), outline=BRASS_L + (A,), width=2)
    cobweb(im, 0, 170, 140, 0, 90, 5); cobweb(im, 824, 170, 190, 90, 180, 6)
    return im
def left():
    im = atticwall(93)
    skeleton(im, 150, 150)
    lady(im, 470, 170, 798)
    rocking_horse(im, 700, 796)
    cobweb(im, 0, 170, 150, 0, 90, 7); cobweb(im, 824, 170, 170, 90, 180, 8)
    return im
def back():
    im = atticwall(94, slope=False)
    d = ImageDraw.Draw(im)
    d.polygon([(300, 640), (524, 640), (560, 800), (264, 800)], fill=(10, 8, 6, A)); d.line((300, 640, 524, 640), fill=(90, 66, 44, A), width=8)
    for x in (360, 464): d.line((x, 800, x + (412 - x) * .1, 660), fill=(110, 76, 46, A), width=12)
    for y in (700, 760): d.line((356, y, 468, y), fill=(96, 66, 40, A), width=8)
    shaded(im, [(300, 640), (524, 640), (540, 500), (316, 500)], (84, 62, 42), vert=True); d = ImageDraw.Draw(im)
    phonograph(im, 130, 796)
    # boxes for when the neighbours move in (Keeping House): a tea set in straw, linens, a box marked "A. N. – coats"
    for (x, y, w, h, lab) in [(600, 700, 180, 96, 'GUEST ROOM'), (620, 610, 140, 90, 'TEA SET - FRAGILE'), (640, 540, 110, 70, 'A.N. - COATS')]:
        shadow(im, (x - 4, y + 6, x + w + 8, y + h + 6), 6, 130)
        shaded(im, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], (170, 130, 84), vert=True, amb=.65); d = ImageDraw.Draw(im)
        d.line((x + w / 2, y, x + w / 2, y + h), fill=(130, 96, 60, A), width=2); d.text((x + 10, y + h / 2 - 6), lab, fill=(60, 30, 20, A))
    for k in range(10): d.line((620 + k * 12, 610, 616 + k * 13, 598), fill=(210, 180, 110, A), width=2)                                      # straw
    cobweb(im, 0, 170, 160, 0, 90, 9); cobweb(im, 824, 170, 150, 90, 180, 10)
    return im

if __name__ == '__main__':
    save(front(), 'attic-front'); save(right(), 'attic-right'); save(left(), 'attic-left'); save(back(), 'attic-back')
