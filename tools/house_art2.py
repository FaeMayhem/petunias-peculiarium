# The study without its dust sheets (16 Dec 2026, Marie: "I want them off"). The bookcase full of books, and the mirror
# hung bare beside the fireplace. Redraws wall-books.png and wall-fire-open.png. Run: python3 tools/house_art2.py
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house_art as HA
from house_art import W, H, WOOD, WOOD_D, WOOD_L, BRASS, BRASS_D, BRASS_L, wall, shadow
from PIL import Image, ImageDraw, ImageFilter
A = 255
SPINES = [(92, 30, 34), (40, 58, 44), (54, 44, 78), (110, 84, 40), (70, 30, 24), (36, 40, 52), (120, 100, 70), (128, 46, 40), (60, 76, 60), (30, 30, 34), (140, 120, 90)]

def shade(im, box, depth=18):
    """the inside of a shelf bay: darker at the back and under the shelf above"""
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    x0, y0, x1, y1 = box
    for k in range(depth): d.rectangle((x0, y0 + k, x1, y0 + k + 1), fill=(0, 0, 0, int(150 * (1 - k / depth))))
    im.alpha_composite(g)

def book(d, x, base, w, h, c, rnd, lean=0):
    if lean:
        dx = h * math.sin(math.radians(lean)); pts = [(x, base), (x + w, base), (x + w + dx, base - h), (x + dx, base - h)]
        d.polygon(pts, fill=c + (A,), outline=(20, 12, 6, A)); return x + w + abs(dx)
    d.rectangle((x, base - h, x + w, base), fill=c + (A,), outline=(20, 12, 6, A))
    d.line((x + 2, base - h + 2, x + 2, base - 2), fill=tuple(min(255, v + 30) for v in c) + (A,), width=2)          # a little roundness on the spine
    d.line((x + w - 2, base - h + 2, x + w - 2, base - 2), fill=tuple(int(v * .6) for v in c) + (A,), width=2)
    for yy in (base - h + 10, base - 12): d.line((x + 3, yy, x + w - 3, yy), fill=BRASS_D + (A,), width=2)        # gilt bands
    if w > 18 and rnd.random() < .6: d.rectangle((x + 4, base - h * .62, x + w - 4, base - h * .5), fill=(30, 20, 14, A))   # a title label
    return x + w + 1

def wall_books2():
    im, d = wall(); rnd = random.Random(12)
    shadow(im, (128, 70, 696, 806), 16, 160); d = ImageDraw.Draw(im)
    d.rectangle((140, 88, 684, 800), fill=(30, 18, 10, A), outline=(20, 12, 6, A), width=3)
    d.rectangle((128, 70, 696, 92), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=3)                       # cornice
    d.rectangle((134, 92, 690, 100), fill=WOOD + (A,))
    shelves = [212, 330, 448, 566, 684, 786]
    top = 100
    for i, sy in enumerate(shelves):
        shade(im, (152, top, 672, sy)); d = ImageDraw.Draw(im)
        x = 154; rnd2 = random.Random(40 + i)
        while x < 664:
            r = rnd2.random(); room = 664 - x
            if r < .05 and room > 70 and i in (1, 3):                                                       # a skull bookend
                cx = x + 30; R = 26
                d.ellipse((cx - R, sy - 60, cx + R, sy - 10), fill=(222, 214, 196, A)); d.rectangle((cx - 16, sy - 22, cx + 16, sy), fill=(222, 214, 196, A))
                d.ellipse((cx - 16, sy - 46, cx - 4, sy - 32), fill=(30, 20, 10, A)); d.ellipse((cx + 4, sy - 46, cx + 16, sy - 32), fill=(30, 20, 10, A))
                for k in range(4): d.line((cx - 10 + k * 7, sy - 14, cx - 10 + k * 7, sy - 2), fill=(120, 110, 96, A), width=1)
                x += 62; continue
            if r < .09 and room > 60 and i in (2, 4):                                                       # a specimen jar
                d.rectangle((x + 4, sy - 70, x + 48, sy), fill=(160, 180, 150, 200), outline=(90, 100, 90, A), width=2)
                d.rectangle((x + 2, sy - 80, x + 50, sy - 70), fill=(80, 70, 60, A)); d.ellipse((x + 14, sy - 50, x + 38, sy - 26), fill=(170, 110, 100, A))
                x += 56; continue
            if r < .14 and room > 90:                                                                       # a stack lying flat
                yb = sy
                for k in range(rnd2.randint(2, 4)):
                    w = rnd2.randint(70, 86); h = rnd2.randint(12, 18); c = rnd2.choice(SPINES)
                    d.rectangle((x + rnd2.randint(0, 6), yb - h, x + w, yb), fill=c + (A,), outline=(20, 12, 6, A)); yb -= h
                x += 92; continue
            w = rnd2.randint(13, 28); h = min(sy - top - 10, rnd2.randint(78, 108))
            if r > .95 and room > 40: x = book(d, x + 2, sy, w, h - 6, rnd2.choice(SPINES), rnd2, lean=rnd2.choice((-12, 12))) + 3
            else: x = book(d, x, sy, w, h, rnd2.choice(SPINES), rnd2)
        d.rectangle((146, sy, 678, sy + 14), fill=WOOD + (A,), outline=WOOD_D + (A,)); d.line((146, sy + 2, 678, sy + 2), fill=WOOD_L + (A,), width=2)
        top = sy + 14
    for x0 in (140, 670): d.rectangle((x0, 92, x0 + 14, 800), fill=WOOD + (A,), outline=WOOD_D + (A,))      # uprights
    # the red book that slipped out, as before, leaning on the case
    b = Image.new('RGBA', (40, 150), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    bd.rectangle((2, 2, 37, 147), fill=(92, 30, 34, A), outline=(20, 12, 6, A), width=2)
    for yy in (18, 124): bd.line((6, yy, 33, yy), fill=BRASS + (A,), width=3)
    b = b.rotate(-14, expand=True, resample=Image.BICUBIC); im.alpha_composite(b, (700, 636))
    basket(im, 16, 128, 796)
    HA.save(im, 'wall-books')

def basket(im, x0, x1, foot):
    """a wicker basket of novels beside the case: not on show, not hidden (Marie's answer, 16 Dec)"""
    shadow(im, (x0 - 4, foot - 70, x1 + 8, foot + 6), 8, 140); d = ImageDraw.Draw(im); rnd = random.Random(9)
    for k, c in enumerate([(128, 46, 40), (200, 150, 170), (60, 76, 60), (180, 60, 90), (40, 40, 60)]):          # paperbacks and dreadfuls poking out
        bx = x0 + 10 + k * 20; ang = rnd.uniform(-12, 12); h = rnd.randint(60, 84)
        d.polygon([(bx, foot - 50), (bx + 18, foot - 50), (bx + 18 + h * math.sin(math.radians(ang)) * .3, foot - 50 - h), (bx + h * math.sin(math.radians(ang)) * .3, foot - 50 - h)], fill=c + (A,), outline=(20, 12, 6, A))
    d.polygon([(x0, foot - 64), (x1, foot - 64), (x1 - 8, foot), (x0 + 8, foot)], fill=(150, 112, 62, A))
    for y in range(int(foot - 60), int(foot), 8): d.line((x0 + 4, y, x1 - 4, y), fill=(110, 78, 40, A), width=3)
    for x in range(x0 + 10, x1, 14): d.line((x, foot - 64, x + 2, foot), fill=(170, 130, 74, A), width=2)
    d.rectangle((x0 - 2, foot - 70, x1 + 2, foot - 60), fill=(170, 128, 70, A), outline=(110, 78, 40, A))

def mirror(im, box):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(im)
    shadow(im, (x0 - 4, y0 + 6, x1 + 6, y1 + 10), 10, 130); d = ImageDraw.Draw(im)
    d.ellipse((x0, y0, x1, y1), fill=BRASS_D + (A,)); d.ellipse((x0 + 6, y0 + 6, x1 - 6, y1 - 6), fill=BRASS + (A,))
    d.ellipse((x0 + 12, y0 + 12, x1 - 12, y1 - 12), fill=BRASS_D + (A,))
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)                                     # the glass: dark, foxed, a soft sheen
    gd.ellipse((x0 + 16, y0 + 16, x1 - 16, y1 - 16), fill=(52, 58, 62, A))
    gd.ellipse((x0 + 26, y0 + 22, x0 + (x1 - x0) * .55, y0 + (y1 - y0) * .5), fill=(110, 118, 120, 90))
    rnd = random.Random(3)
    for k in range(18): cx, cy = rnd.uniform(x0 + 30, x1 - 30), rnd.uniform(y0 + 30, y1 - 30); gd.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=(90, 84, 70, 120))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(im)
    for k in range(10):                                                                                     # beading round the frame
        a = 2 * math.pi * k / 10; cx = (x0 + x1) / 2 + (x1 - x0) / 2 * .97 * math.cos(a); cy = (y0 + y1) / 2 + (y1 - y0) / 2 * .97 * math.sin(a)
        d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=BRASS_L + (A,))
    d.ellipse((x0 + (x1 - x0) / 2 - 12, y0 - 18, x0 + (x1 - x0) / 2 + 12, y0 + 4), fill=BRASS + (A,), outline=BRASS_D + (A,))   # a bow at the top

def wall_fire_open2():
    got = {}
    real = HA.save; HA.save = lambda im, name: got.__setitem__(name, im)
    HA.wall_fire_open(); HA.save = real
    im = got['wall-fire-open']; bare, _ = wall()
    im.paste(bare.crop((30, 64, 230, 380)), (30, 64))                                                      # take the sheet down
    ImageDraw.Draw(im).line((124, 64, 82, 106), fill=BRASS_D + (A,), width=2); ImageDraw.Draw(im).line((124, 64, 166, 106), fill=BRASS_D + (A,), width=2)
    mirror(im, (60, 100, 188, 334))
    HA.save(im, 'wall-fire-open')

if __name__ == '__main__':
    wall_books2(); wall_fire_open2()
