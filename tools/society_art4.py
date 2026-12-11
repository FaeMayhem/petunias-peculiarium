# 11 Dec 2026, afternoon: rugs to choose for the guest room (Marie: "some new rug selections too"), and Cassidy's room:
# she's goth and runs a multigenre music show on Twitch (WhimsicalBlasphemy), so: black lace wallpaper, a quilt of red roses on black,
# a little television set that shows her channel, a candelabra, black and red roses, a raven, a Victorian silhouette cameo, a pillow note.
# Run: python3 tools/society_art4.py
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import society_art as S
from society_art import WOOD, WOOD_D, WOOD_L, BRASS, BRASS_D, BRASS_L, A, save, shadow, OUT
import society_art2 as S2                      # registers the ivy and dragon papers and quilt_bed()
from rooms_art3 import sphere, cylinder, vshade
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = '/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'
def dk(c, f=.6): return tuple(max(0, int(v * f)) for v in c)
def lt(c, f=1.3): return tuple(min(255, int(v * f)) for v in c)

# ---------------- rugs: the study's floorboards with a rug laid on them, one picture per rug (cut into tiles by society.js) ----------------
def rug_floor(name):
    base = Image.new('RGBA', (824, 824), (52, 34, 22, A)); bd = ImageDraw.Draw(base); fr = random.Random(77)   # bare floorboards (the study's floor has its own rug painted in)
    for x in range(0, 824, 41):
        c = fr.choice([(62, 40, 26), (56, 36, 24), (68, 44, 28), (50, 32, 22)]); bd.rectangle((x, 0, x + 40, 824), fill=c + (A,))
        bd.line((x, 0, x, 824), fill=(30, 18, 12, A), width=2)
        for _ in range(6): gx = x + fr.randint(6, 34); bd.line((gx, fr.randint(0, 800), gx + fr.randint(-2, 2), fr.randint(0, 824)), fill=dk(c, .85) + (A,), width=1)
        for y in range(fr.randint(0, 200), 824, 260): bd.line((x, y, x + 40, y), fill=(30, 18, 12, A), width=2)
    k = 2; R = Image.new('RGBA', (824 * k, 824 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(R)
    cx, cy = 412 * k, 412 * k; rnd = random.Random(len(name))
    if name == 'rag':                                   # a braided oval rag rug
        cols = [(120, 60, 50), (150, 126, 90), (70, 80, 96), (110, 40, 50), (90, 110, 70), (160, 140, 110)]
        for i in range(26):
            rx, ry = (300 - i * 11) * k, (210 - i * 7.7) * k
            d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=cols[i % len(cols)] + (A,))
            d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=dk(cols[i % len(cols)], .7) + (A,), width=2 * k)
    elif name == 'persian':                             # a red Persian carpet with a medallion and a border
        x0, y0, x1, y1 = 140 * k, 220 * k, 684 * k, 604 * k
        d.rectangle((x0, y0, x1, y1), fill=(120, 26, 30, A))
        d.rectangle((x0 + 14 * k, y0 + 14 * k, x1 - 14 * k, y1 - 14 * k), outline=(30, 40, 90, A), width=26 * k)
        for t in range(0, 520, 26):
            for (x, y) in [(x0 + 27 * k + t * k, y0 + 27 * k), (x0 + 27 * k + t * k, y1 - 27 * k)]:
                if x < x1 - 20 * k: d.ellipse((x - 6 * k, y - 6 * k, x + 6 * k, y + 6 * k), fill=(200, 160, 80, A))
        d.polygon([(cx, cy - 130 * k), (cx + 170 * k, cy), (cx, cy + 130 * k), (cx - 170 * k, cy)], fill=(30, 40, 90, A))
        d.polygon([(cx, cy - 90 * k), (cx + 118 * k, cy), (cx, cy + 90 * k), (cx - 118 * k, cy)], fill=(200, 160, 80, A))
        d.ellipse((cx - 40 * k, cy - 40 * k, cx + 40 * k, cy + 40 * k), fill=(120, 26, 30, A))
        for (x, y) in [(x0 + 70 * k, y0 + 70 * k), (x1 - 70 * k, y0 + 70 * k), (x0 + 70 * k, y1 - 70 * k), (x1 - 70 * k, y1 - 70 * k)]:
            d.polygon([(x, y - 22 * k), (x + 22 * k, y), (x, y + 22 * k), (x - 22 * k, y)], fill=(200, 160, 80, A))
        for x in range(x0, x1, 10 * k):                 # fringe
            d.line((x, y0, x, y0 - 16 * k), fill=(226, 214, 186, A), width=2 * k); d.line((x, y1, x, y1 + 16 * k), fill=(226, 214, 186, A), width=2 * k)
    elif name == 'bear':                                # a bearskin, head and all, as a Victorian study would have it
        body = [(cx + 200 * k * math.cos(t) * (1 + .12 * math.sin(5 * t)), cy + 130 * k * math.sin(t) * (1 + .1 * math.cos(3 * t))) for t in [i * math.pi / 30 for i in range(60)]]
        d.polygon(body, fill=(58, 40, 30, A))
        for (ax, ay) in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:                                  # four splayed legs with claws
            px, py = cx + ax * 170 * k, cy + ay * 140 * k
            d.ellipse((px - 46 * k, py - 34 * k, px + 46 * k, py + 34 * k), fill=(58, 40, 30, A))
            for c in range(4): d.line((px + ax * 30 * k + (c - 1.5) * 10 * k, py + ay * 20 * k, px + ax * 44 * k + (c - 1.5) * 12 * k, py + ay * 36 * k), fill=(230, 220, 200, A), width=3 * k)
        for _ in range(1600):                                                                 # fur
            t = rnd.random() * 2 * math.pi; r = rnd.random() ** .5
            x, y = cx + 190 * k * r * math.cos(t), cy + 120 * k * r * math.sin(t)
            d.line((x, y, x + rnd.randint(-6, 6) * k, y + rnd.randint(4, 10) * k), fill=rnd.choice([(74, 52, 38), (46, 32, 24), (66, 46, 34)]) + (A,), width=k)
        hx, hy = cx, cy - 150 * k                                                              # the head
        d.ellipse((hx - 62 * k, hy - 56 * k, hx + 62 * k, hy + 50 * k), fill=(62, 44, 32, A))
        d.ellipse((hx - 30 * k, hy - 4 * k, hx + 30 * k, hy + 52 * k), fill=(84, 60, 44, A))
        for ex in (-58, 46): d.ellipse((hx + ex * k, hy - 64 * k, hx + (ex + 18) * k, hy - 44 * k), fill=(50, 34, 26, A))
        for ex in (-26, 16): d.ellipse((hx + ex * k, hy - 22 * k, hx + (ex + 10) * k, hy - 12 * k), fill=(10, 8, 6, A))
        d.ellipse((hx - 10 * k, hy + 28 * k, hx + 10 * k, hy + 40 * k), fill=(10, 8, 6, A))
    elif name == 'moth':                                # black, with a border of pale moths
        x0, y0, x1, y1 = 160 * k, 240 * k, 664 * k, 584 * k
        d.rounded_rectangle((x0, y0, x1, y1), 30 * k, fill=(22, 20, 24, A), outline=(120, 110, 100, A), width=6 * k)
        for t in range(0, 11):
            for (x, y) in [(x0 + 40 * k + t * 42 * k, y0 + 36 * k), (x0 + 40 * k + t * 42 * k, y1 - 36 * k)]:
                d.polygon([(x, y), (x - 16 * k, y - 10 * k), (x - 18 * k, y + 2 * k), (x - 6 * k, y + 8 * k)], fill=(190, 180, 160, A))
                d.polygon([(x, y), (x + 16 * k, y - 10 * k), (x + 18 * k, y + 2 * k), (x + 6 * k, y + 8 * k)], fill=(190, 180, 160, A))
        d.ellipse((cx - 60 * k, cy - 40 * k, cx + 60 * k, cy + 40 * k), outline=(120, 110, 100, A), width=4 * k)
    elif name == 'ivy':                                 # deep green, an ivy border
        x0, y0, x1, y1 = 160 * k, 240 * k, 664 * k, 584 * k
        d.rectangle((x0, y0, x1, y1), fill=(30, 50, 36, A)); d.rectangle((x0 + 30 * k, y0 + 30 * k, x1 - 30 * k, y1 - 30 * k), outline=(150, 130, 80, A), width=3 * k)
        pts = [(x0 + 14 * k, y) for y in range(y0 + 10 * k, y1, 12 * k)] + [(x, y1 - 14 * k) for x in range(x0 + 10 * k, x1, 12 * k)] + [(x1 - 14 * k, y) for y in range(y1 - 10 * k, y0, -12 * k)] + [(x, y0 + 14 * k) for x in range(x1 - 10 * k, x0, -12 * k)]
        for i, (x, y) in enumerate(pts[::2]): S2.ivy_leaf(d, x, y, 10 * k, rnd.randint(0, 359), rnd.choice([S2.IVY, S2.IVY_L, S2.IVY_D]))
    R = R.resize((824, 824), Image.LANCZOS)
    sh = Image.new('RGBA', (824, 824), (0, 0, 0, 0)); sh.putalpha(R.getchannel('A').point(lambda v: int(v * .5)).filter(ImageFilter.GaussianBlur(8)))
    base.alpha_composite(sh, (4, 6)); base.alpha_composite(R)
    save(base, 'floor-' + name)

# ---------------- Cassidy's papers and quilt ----------------
S.PAPERS['lace'] = ((14, 12, 16), (44, 36, 50), (96, 84, 104))
_paper = S.paper
def paper(d, kind):
    if kind != 'lace': return _paper(d, kind)
    c1, c2, m = S.PAPERS[kind]
    d.rectangle((0, 0, S.W, S.RAIL_Y), fill=c1 + (A,))
    for y in range(40, S.RAIL_Y, 80):                   # black lace: rosettes joined by scalloped garlands
        for x in range(40 + (y // 80 % 2) * 50, S.W, 100):
            for r in (22, 14, 6): d.ellipse((x - r, y - r, x + r, y + r), outline=m + (A,), width=2)
            for a in range(0, 360, 45): d.ellipse((x + 22 * math.cos(math.radians(a)) - 4, y + 22 * math.sin(math.radians(a)) - 4, x + 22 * math.cos(math.radians(a)) + 4, y + 22 * math.sin(math.radians(a)) + 4), fill=c2 + (A,))
            d.arc((x + 18, y - 10, x + 82, y + 34), 20, 160, fill=c2 + (A,), width=2)
    d.rectangle((0, 50, S.W, 58), fill=(40, 20, 28, A))
S.paper = paper
def q_roses(qd, x0, y0, x1, y1):
    qd.rectangle((x0, y0, x1, y1), fill=(16, 12, 16, A)); rnd = random.Random(13)
    for y in range(y0 + 16, y1 + 10, 34):
        for x in range(x0 + 14 + (y // 34 % 2) * 20, x1, 44):
            for r, c in ((12, (120, 16, 30)), (8, (160, 28, 44)), (4, (90, 10, 20))): qd.ellipse((x - r, y - r, x + r, y + r), fill=c + (A,))
            qd.polygon([(x + 10, y + 4), (x + 22, y + 10), (x + 12, y + 14)], fill=(30, 60, 34, A))
    qd.rectangle((x0, y1 - 12, x1, y1), fill=(60, 10, 20, A))

# ---------------- Cassidy's things ----------------
def television():
    """a little wooden television set on spindly legs; the screen glows green. society.js shows her stream when tapped."""
    k = 2; w, h = 190 * k, 250 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    Sx = lambda *v: tuple(int(x * k) for x in v)
    shadow(im, Sx(20, 232, 170, 248), 5 * k, 140, True); d = ImageDraw.Draw(im)
    for lx in (30, 152): d.line(Sx(lx, 150, lx - 6, 244), fill=WOOD_D + (A,), width=5 * k)
    d.rounded_rectangle(Sx(8, 10, 182, 156), 14 * k, fill=(84, 52, 34, A), outline=(40, 24, 14, A), width=3 * k)
    vshade(im, Sx(14, 16, 176, 30), (110, 70, 46), 1.1, .9); d = ImageDraw.Draw(im)
    d.rounded_rectangle(Sx(18, 22, 136, 128), 18 * k, fill=(12, 20, 14, A), outline=(26, 16, 10, A), width=4 * k)   # the screen
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    g.rounded_rectangle(Sx(26, 30, 128, 120), 14 * k, fill=(40, 120, 60, 150)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(6 * k))); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 12 * k)
    for (txt, y) in (('Whimsical', 58), ('Blasphemy', 76)):
        tw = d.textlength(txt, font=f); d.text(((77 * k - tw / 2), y * k), txt, font=f, fill=(170, 255, 170, A))
    for y in range(26, 126, 4): d.line(Sx(22, y, 132, y), fill=(0, 0, 0, 40), width=k)                       # scan lines
    for cy_ in (46, 84): sphere(im, Sx(146, cy_ - 12, 170, cy_ + 12), (180, 150, 90))
    d = ImageDraw.Draw(im)
    for y in range(112, 146, 6): d.line(Sx(144, y, 172, y), fill=(40, 24, 14, A), width=2 * k)                   # speaker grille
    d.line(Sx(70, 10, 40, -0), fill=(60, 60, 64, A), width=2 * k); d.line(Sx(110, 10, 140, 0), fill=(60, 60, 64, A), width=2 * k)   # rabbit ears
    save(im, 'c-tv')
def candelabra():
    k = 2; w, h = 120 * k, 170 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v)
    d.ellipse(Sx(34, 156, 86, 168), fill=(30, 28, 30, A)); cylinder(im, Sx(56, 70, 64, 160), (40, 38, 42)); d = ImageDraw.Draw(im)
    d.arc(Sx(16, 40, 104, 110), 0, 180, fill=(40, 38, 42, A), width=4 * k)
    for x in (16, 60, 104):
        y = 70 if x != 60 else 60
        d.rectangle(Sx(x - 5, y - 36, x + 5, y), fill=(226, 220, 206, A)); d.polygon(Sx(x - 5, y - 30, x - 2, y - 22, x - 5, y - 18), fill=(200, 190, 170, A))
        d.ellipse(Sx(x - 4, y - 50, x + 4, y - 36), fill=(255, 200, 90, A)); d.ellipse(Sx(x - 2, y - 46, x + 2, y - 38), fill=(255, 250, 220, A))
    save(im, 'c-candelabra')
def roses():
    k = 2; w, h = 110 * k, 150 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v); rnd = random.Random(21)
    for i in range(9):
        x, y = rnd.randint(18, 92), rnd.randint(10, 60); d.line(Sx(55, 100, x, y + 8), fill=(30, 60, 34, A), width=2 * k)
        c = (24, 18, 24) if i % 3 else (130, 14, 30)
        for r, cc in ((12, c), (8, lt(c, 1.5)), (4, c)): d.ellipse(Sx(x - r, y - r, x + r, y + r), fill=cc + (A,))
    cylinder(im, Sx(36, 92, 74, 146), (60, 70, 80)); d = ImageDraw.Draw(im); d.ellipse(Sx(34, 88, 76, 98), fill=(80, 92, 104, A))
    save(im, 'c-roses')
def raven():
    k = 2; w, h = 120 * k, 110 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v)
    d.ellipse(Sx(26, 40, 92, 94), fill=(16, 14, 20, A)); d.ellipse(Sx(70, 20, 106, 56), fill=(16, 14, 20, A))
    d.polygon(Sx(102, 36, 120, 44, 102, 48), fill=(40, 36, 30, A))
    d.polygon(Sx(30, 60, 0, 96, 10, 100, 40, 80), fill=(16, 14, 20, A))
    d.ellipse(Sx(88, 30, 96, 38), fill=(220, 200, 120, A))
    d.polygon(Sx(40, 50, 80, 56, 60, 86), fill=(30, 28, 40, A))
    for x in (54, 70): d.line(Sx(x, 92, x, 108), fill=(60, 50, 40, A), width=2 * k)
    save(im, 'c-raven')
def cameo():
    """a Victorian silhouette in an oval frame: a profile with long hair, no likeness, just the shape of a lady of the house"""
    k = 4; w, h = 110 * k, 140 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v)
    d.ellipse(Sx(4, 4, 106, 136), fill=(150, 116, 50, A)); d.ellipse(Sx(9, 9, 101, 131), fill=(186, 150, 70, A)); d.ellipse(Sx(14, 14, 96, 126), fill=(226, 214, 196, A))
    m = Image.new('L', (w, h), 0); md = ImageDraw.Draw(m)
    prof = [(64, 26), (54, 27), (47, 32), (44, 40), (44, 47), (40, 54), (36, 59), (40, 61), (40, 65), (38, 68), (42, 71), (41, 76), (44, 80), (50, 82), (50, 90), (44, 100), (36, 110), (34, 122), (84, 122), (88, 104), (90, 84), (86, 62), (82, 44), (74, 32)]
    md.polygon([Sx(x, y) for (x, y) in prof], fill=255)
    md.ellipse(Sx(58, 22, 82, 44), fill=255)                                                     # the bun of hair at the back of the head
    m = m.filter(ImageFilter.GaussianBlur(1.2 * k)).point(lambda v: 255 if v > 128 else 0)       # smooth the outline
    clip = Image.new('L', (w, h), 0); ImageDraw.Draw(clip).ellipse(Sx(14, 14, 96, 126), fill=255)
    m = Image.composite(m, Image.new('L', (w, h), 0), clip)
    im.paste((20, 16, 22, 255), (0, 0), m)
    d = ImageDraw.Draw(im); d.polygon(Sx(55, 0, 49, 8, 61, 8), fill=(150, 116, 50, A))
    im = im.resize((110 * 2, 140 * 2), Image.LANCZOS)
    save(im, 'c-cameo')
def studio():
    """her broadcast corner, on the dresser: an open laptop with her sound on the screen, a microphone on a stand, headphones"""
    k = 2; w, h = 140 * k, 120 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v)
    # the laptop
    d.polygon(Sx(4, 112, 84, 112, 76, 100, 12, 100), fill=(60, 60, 66, A)); d.line(Sx(4, 112, 84, 112), fill=(30, 30, 34, A), width=2 * k)
    d.rectangle(Sx(14, 40, 74, 100), fill=(30, 30, 36, A)); d.rectangle(Sx(18, 44, 70, 94), fill=(12, 20, 16, A))
    for i, x in enumerate(range(22, 68, 3)):
        hh = 6 + 14 * abs(math.sin(i * .9)) * (1 if i % 3 else .5); d.line(Sx(x, 70 - hh, x, 70 + hh), fill=(120, 230, 140, A), width=k)
    d.text(Sx(22, 46), 'ON AIR', fill=(230, 60, 80, A))
    # the microphone on a little stand, with a round pop shield
    cylinder(im, Sx(104, 60, 110, 112), (40, 40, 44)); d = ImageDraw.Draw(im); d.ellipse(Sx(92, 108, 122, 116), fill=(30, 30, 34, A))
    d.rounded_rectangle(Sx(96, 22, 118, 62), 10 * k, fill=(40, 40, 46, A)); 
    for y in range(26, 58, 4): d.line(Sx(98, y, 116, y), fill=(90, 90, 96, A), width=k)
    d.ellipse(Sx(78, 20, 96, 56), outline=(60, 60, 66, A), width=2 * k); d.ellipse(Sx(80, 22, 94, 54), fill=(30, 30, 36, 120))
    # headphones hung over the laptop's corner
    d.arc(Sx(56, 26, 92, 62), 180, 360, fill=(20, 20, 24, A), width=3 * k)
    d.ellipse(Sx(52, 40, 64, 58), fill=(120, 20, 40, A)); d.ellipse(Sx(84, 40, 96, 58), fill=(120, 20, 40, A))
    save(im, 'c-studio')
def note_c():
    k = 2; w, h = 60 * k, 44 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    Sx = lambda *v: tuple(int(x * k) for x in v)
    d.polygon(Sx(4, 12, 56, 4, 58, 36, 6, 42), fill=(30, 26, 32, A), outline=(90, 80, 96, A))
    d.line(Sx(4, 12, 32, 26, 56, 4), fill=(70, 60, 76, A), width=k)
    sphere(im, Sx(26, 20, 38, 32), (150, 16, 36)); d = ImageDraw.Draw(im)
    d.text(Sx(8, 30), 'Cassidy', fill=(200, 190, 210, A))
    save(im, 'note-cassidy')

if __name__ == '__main__':
    for r in ('rag', 'persian', 'bear', 'moth', 'ivy'): rug_floor(r)
    for side in ('front', 'right', 'back', 'left'): S.gwall('lace', side)
    S2.quilt_bed('roses', q_roses)
    television(); candelabra(); roses(); raven(); cameo(); note_c(); studio()
    print('done')
