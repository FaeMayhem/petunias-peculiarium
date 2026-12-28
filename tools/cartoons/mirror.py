# Petunia at the glass, No. 1: the reflection (detailed style). Celandine's first appearance.
# Her reflection stops copying her; Petunia measures it. Behind her back the glass shows Celandine.
# Celandine's own sticker (ghost-celandine-*.svg) fades in over the reflection.
import sys, math
from hd import *
import hd

DUR = 23.0
GS = 1.25            # Petunia
RS = 1.08            # her reflection (a little farther away, in the glass)
MX, MY, RX, RY = 790, 1250, 230, 360     # the oval glass
PX0 = 270            # where Petunia hovers

# ---------------------------------------------------------------- the standing glass
def draw_frame(c, ring_only=False):
    if not ring_only:
        # two turned posts on feet, the glass hung between them
        for sx in (MX - RX - 58, MX + RX + 58):
            lin(c, sx - 22, 0, sx + 22, 0, [(0, (40, 22, 14)), (.45, (112, 70, 40)), (1, (36, 20, 12))])
            c.rectangle(sx - 20, 870, 40, 830); c.fill()
            rgb(c, 60, 36, 22); c.arc(sx, 862, 26, 0, 2 * math.pi); c.fill()
            lin(c, sx - 110, 1680, sx + 110, 1720, [(0, (54, 32, 20)), (1, (30, 18, 12))])
            c.move_to(sx - 110, 1720); c.curve_to(sx - 60, 1660, sx + 60, 1660, sx + 110, 1720); c.close_path(); c.fill()
            rgb(c, 80, 50, 30, .6); c.set_line_width(3)
            for yy in (980, 1120, 1260, 1400, 1540): c.move_to(sx - 18, yy); c.line_to(sx + 18, yy); c.stroke()
        # the glass itself: dark, bluish, a little of the room in it
        c.save(); c.translate(MX, MY); c.scale(1, RY / RX)
        rad(c, -60, -90, 10, RX, [(0, (62, 66, 78)), (.6, (36, 38, 48)), (1, (18, 18, 24))]); c.arc(0, 0, RX, 0, 2 * math.pi); c.fill()
        c.restore()
    # gilt oval frame with an inner bead and a carved crest
    c.save(); c.translate(MX, MY); c.scale(1, RY / RX)
    lin(c, -RX, -RX, RX, RX, [(0, (226, 184, 92)), (.45, (150, 106, 44)), (.7, (232, 196, 110)), (1, (120, 84, 32))])
    c.set_line_width(30); c.arc(0, 0, RX + 10, 0, 2 * math.pi); c.stroke()
    rgb(c, 70, 44, 14, .9); c.set_line_width(4); c.arc(0, 0, RX - 5, 0, 2 * math.pi); c.stroke()
    rgb(c, 246, 220, 150, .55); c.set_line_width(5); c.arc(0, 0, RX + 18, 0, 2 * math.pi); c.stroke()
    rgb(c, 236, 206, 130, .8); c.set_line_width(3)
    for k in range(36):
        a = k / 36 * 2 * math.pi; c.move_to(math.cos(a) * (RX + 2), math.sin(a) * (RX + 2)); c.line_to(math.cos(a) * (RX + 18), math.sin(a) * (RX + 18)); c.stroke()
    c.restore()
    # crest: a little gilt scroll and a bow at the top
    lin(c, MX - 60, MY - RY - 70, MX + 60, MY - RY - 10, [(0, (226, 184, 92)), (1, (140, 100, 40))])
    c.move_to(MX, MY - RY - 72); c.curve_to(MX + 50, MY - RY - 72, MX + 60, MY - RY - 30, MX + 30, MY - RY - 22)
    c.curve_to(MX + 14, MY - RY - 20, MX + 8, MY - RY - 36, MX, MY - RY - 30)
    c.curve_to(MX - 8, MY - RY - 36, MX - 14, MY - RY - 20, MX - 30, MY - RY - 22)
    c.curve_to(MX - 60, MY - RY - 30, MX - 50, MY - RY - 72, MX, MY - RY - 72); c.fill()
    rgb(c, 90, 60, 20); c.arc(MX, MY - RY - 44, 7, 0, 2 * math.pi); c.fill()
    # the pivots that hold the glass to the posts
    for sx in (MX - RX - 58, MX + RX + 58):
        rgb(c, 210, 170, 80); c.arc(sx, MY, 16, 0, 2 * math.pi); c.fill()
        rgb(c, 90, 60, 20); c.arc(sx, MY, 6, 0, 2 * math.pi); c.fill()

def decor(img):
    s, c = surf(); draw_frame(c); img.alpha_composite(to_pil(s))
ROOM = make_room(seed=12, drape=False, decor=decor)
MOTES = make_motes(seed=4)
_s, _c = surf(); draw_frame(_c, ring_only=True); RING = to_pil(_s)
GLASS_MASK = Image.new('L', (W, H), 0); ImageDraw.Draw(GLASS_MASK).ellipse([MX - RX, MY - RY, MX + RX, MY + RY], fill=255)
SHINE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); _d = ImageDraw.Draw(SHINE)
_d.polygon([(MX - 150, MY - 300), (MX - 90, MY - 320), (MX + 60, MY + 280), (MX, MY + 300)], fill=(220, 230, 255, 26))
_d.polygon([(MX - 60, MY - 330), (MX - 40, MY - 335), (MX + 120, MY + 200), (MX + 100, MY + 210)], fill=(220, 230, 255, 18))
SHINE = SHINE.filter(ImageFilter.GaussianBlur(6))
from PIL import ImageChops
SHINE.putalpha(ImageChops.multiply(SHINE.getchannel('A'), GLASS_MASK))

# ---------------------------------------------------------------- Celandine: her own sticker, cross-faded in
_cc = {}
def celandine(name, scale, k):
    """k 0..1: how far the glass has gone from Petunia's reflection to Celandine"""
    kk = round(k, 2); key = (name, scale, kk)
    if key in _cc: return _cc[key]
    p = ghost(name, scale); c = ghost('ghost-celandine-' + name.split('-')[-1], scale)
    w, h = max(p.width, c.width), max(p.height, c.height)
    A = Image.new('RGBA', (w, h), (0, 0, 0, 0)); A.alpha_composite(p, ((w - p.width) // 2, h - p.height))
    B = Image.new('RGBA', (w, h), (0, 0, 0, 0)); B.alpha_composite(c, ((w - c.width) // 2, h - c.height))
    _cc[key] = Image.blend(A, B, kk); return _cc[key]

def glint(f, x, y, t, a):
    if a <= 0: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    r = 22 + 6 * math.sin(t * 9)
    d.polygon([(x, y - r), (x + r * .22, y - r * .22), (x + r, y), (x + r * .22, y + r * .22), (x, y + r), (x - r * .22, y + r * .22), (x - r, y), (x - r * .22, y - r * .22)], fill=(255, 226, 120, int(255 * a)))
    d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 250, 220, int(255 * a)))
    lay = lay.filter(ImageFilter.GaussianBlur(1.2))
    f.alpha_composite(lay)

# ---------------------------------------------------------------- the beats
def pet(t):
    bob = math.sin(t * 2.1) * 10
    name = 'ghost-petunia-normal'; x = PX0; flip = True; sq = 0
    if 5.0 <= t < 7.6: name = 'ghost-petunia-curious'
    if 7.6 <= t < 9.6:                       # leans in and taps the glass
        k = ease((t - 7.6) / .5) * (1 - ease((t - 9.1) / .5)); x = PX0 + 90 * k; sq = .04 * k
        name = 'ghost-petunia-curious'
    if 9.6 <= t < 11.8: name = 'ghost-petunia-happy'
    if 11.8 <= t < 15.6:                     # turns her back to write her notes
        flip = False; name = 'ghost-petunia-sleepy'; x = PX0 - 60 * ease((t - 11.8) / .5)
    if 15.6 <= t < 16.4: name = 'ghost-petunia-surprised'
    if t >= 16.4: name = 'ghost-petunia-sleepy' if t < 18.6 else 'ghost-petunia-curious'
    return name, x, VY + bob, math.sin(t * 1.3) * 2, flip, sq

def refl(t):
    """the thing in the glass: a copy of her, until it isn't"""
    bob = math.sin(t * 2.1) * 10
    if t < 3.0: return 'ghost-petunia-normal', bob, 0, 0.0
    if t < 7.6:
        wave = math.sin((t - 3.0) * 7) * 6 * (1 - ease((t - 5.0) / .6))
        name = 'ghost-petunia-happy' if t < 5.0 else 'ghost-petunia-wink'
        return name, 0, wave, 0.0
    if t < 11.8:
        tap = 10 * math.sin((t - 9.0) * 20) * (1 if 9.0 <= t < 9.4 else 0)
        return 'ghost-petunia-cross', 0, tap * .3, 0.0
    if t < 15.5:
        k = ease((t - 12.4) / 1.0)
        wave = math.sin((t - 13.4) * 6) * 7 * ease((t - 13.4) / .4) * (1 - ease((t - 15.0) / .4))
        return 'ghost-petunia-happy', math.sin(t * 2.4) * 8, wave, k
    return 'ghost-petunia-normal', bob, 0, 0.0

BUBS = [(3.6, 5.4, 'C', 'Hello, dear.'),
        (5.6, 7.6, 'P', 'Hm. Silvering defect.'),
        (9.8, 11.8, 'P', 'Remarkable.\nIt mimics irritation.'),
        (16.2, 18.4, 'P', 'Possible fatigue.\nIncrease dosage.'),
        (18.6, 20.4, 'C', 'Stubborn.')]
END_T = 20.6

def frame(t):
    f = ROOM.copy(); light(f, t, MOTES)
    # what the glass shows, clipped to the oval
    rn, rbob, rrot, ck = refl(t)
    g = celandine(rn, RS, ck) if ck > 0 else ghost(rn, RS)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    hd._put_plain(lay, g, MX + 10, MY + RY - 40 + rbob, rot=rrot, alpha=.92)
    if ck > 0: glint(lay, MX + 28, MY - 40 + rbob, t, min(1, ck * 1.4) * (.6 + .4 * math.sin(t * 5)))
    arr = np.asarray(lay, np.float32); arr[..., :3] *= np.array([.84, .9, 1.0], np.float32)   # cool, behind glass
    lay = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
    lay.putalpha(ImageChops.multiply(lay.getchannel('A'), GLASS_MASK))
    f.alpha_composite(lay); f.alpha_composite(SHINE); f.alpha_composite(RING)
    # Petunia herself
    pn, px, pb, pr, fl, sq = pet(t)
    put(f, ghost(pn, GS), px, pb, rot=pr, flip=fl, squash=sq, floor_y=VY + 20)
    for s, e, who, txt in BUBS:
        if s <= t < e:
            a = min(ease((t - s) / 0.2), ease((e - t) / 0.2))
            if who == 'P': bubble(f, txt, px + 30, pb - 560, px + 120, pb - 800, a, 'P')
            else: bubble(f, txt, MX - 30, MY - RY + 60, MX - 120, 700, a, 'C')
    plaque(f, ease(t / 0.6) * (1 - ease((t - 2.4) / 0.5)), 'Petunia at the glass', 'No. 1: the reflection')
    if t >= END_T:
        endcard(f, ease((t - END_T) / 0.6), [('Petunia at the glass', FELLSC, 80, (236, 214, 170), 110),
                                             ('No. 1: the reflection', FELLI, 54, (205, 180, 140), 80)])
    return f

def tap(seed=2): return sumx(sine(2400, .05, rel=.04), noise(.04, 5000, rel=.03, seed=seed) * .4)
def windchime(seed=1):
    """Celandine's sound: a few hollow chimes brushing each other, soft and uneven"""
    r = random.Random(seed); notes = [1319, 1568, 1760, 2093, 2349, 2637]
    parts = []
    for i in range(r.randint(4, 6)):
        f0 = r.choice(notes); d = r.uniform(.9, 1.6); t0 = i * r.uniform(.08, .22)
        tone = sumx(sine(f0, d, att=.004, rel=d * .85) * .5, sine(f0 * 2.76, d * .6, att=.004, rel=d * .5) * .12)
        parts.append(np.concatenate([np.zeros(int(t0 * SR), np.float32), tone]))
    return sumx(*parts)
EVENTS = [(3.0, windchime(2), .55), (3.6, windchime(3), .4),
          (8.0, tap(), .8), (8.3, tap(3), .8),              # Petunia taps
          (9.0, tap(4), .6), (9.2, tap(5), .6), (9.4, tap(6), .6),   # it taps back
          (12.4, windchime(4), .7), (13.4, windchime(5), .5),       # the glass changes
          (15.5, whoosh(), .35), (15.7, sine(330, .25, rel=.2), .4),
          (18.6, windchime(6), .5), (END_T, chime(), .4)]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills': stills('mirror', frame, [float(x) for x in sys.argv[2:]]); sys.exit()
    print(render('Petunia at the glass No1 - the reflection (detailed)', frame, DUR, EVENTS))
