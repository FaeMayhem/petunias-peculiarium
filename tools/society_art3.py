# 11 Dec 2026, afternoon: furniture a lodger can add to the guest room (Marie: things her own room would certainly have):
# a trunk for clothes at the foot of the bed, a reading lamp to stand behind the armchair (the chair is the study's), bookshelves
# over the desk and over the dresser, and a coat stand with a dressing gown, a shawl, a bonnet and slippers, between the window
# and the tea cupboard.   Run: python3 tools/society_art3.py
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from society_art import WOOD, WOOD_D, WOOD_L, BRASS, BRASS_D, BRASS_L, A, save, shadow
from rooms_art3 import sphere, cylinder, vshade
from PIL import Image, ImageDraw

def dk(c, f=.6): return tuple(max(0, int(v * f)) for v in c)
def lt(c, f=1.3): return tuple(min(255, int(v * f)) for v in c)
SP = [(110, 30, 30), (40, 60, 40), (30, 40, 80), (120, 90, 40), (70, 30, 60), (40, 30, 24), (140, 120, 90), (90, 50, 30)]

def trunk():
    k = 2; w, h = 220 * k, 130 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    S = lambda *v: tuple(int(x * k) for x in v)
    shadow(im, S(6, 112, 214, 128), 6 * k, 140, True); d = ImageDraw.Draw(im)
    d.rectangle(S(10, 40, 210, 118), fill=(74, 40, 26, A), outline=(30, 16, 8, A), width=2 * k)
    d.pieslice(S(10, 6, 210, 74), 180, 360, fill=(90, 50, 32, A), outline=(30, 16, 8, A), width=2 * k)
    d.rectangle(S(10, 38, 210, 46), fill=(60, 34, 20, A))
    for x in (44, 166): d.rectangle(S(x, 14, x + 10, 118), fill=(140, 100, 50, A))                # leather straps
    for (x, y) in [(10, 40), (196, 40), (10, 104), (196, 104)]: d.rectangle(S(x, y, x + 14, y + 14), fill=BRASS + (A,))   # corners
    d.rectangle(S(98, 40, 122, 62), fill=BRASS + (A,), outline=BRASS_D + (A,)); d.ellipse(S(107, 48, 113, 54), fill=(20, 12, 6, A))
    d.rectangle(S(76, 76, 144, 96), fill=(232, 222, 196, A)); d.text(S(88, 82), 'CLOTHES', fill=(60, 30, 20, A))
    save(im, 'g-trunk')
def floorlamp():
    k = 2; w, h = 120 * k, 420 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    S = lambda *v: tuple(int(x * k) for x in v)
    shadow(im, S(20, 404, 100, 418), 5 * k, 130, True); d = ImageDraw.Draw(im)
    d.ellipse(S(26, 398, 94, 414), fill=BRASS_D + (A,))
    cylinder(im, S(56, 60, 64, 404), BRASS_D); d = ImageDraw.Draw(im)
    d.line(S(60, 62, 104, 40), fill=BRASS_D + (A,), width=3 * k)                                         # the arm leans out over the chair
    d.polygon(S(70, 40, 118, 40, 112, 92, 76, 92), fill=(110, 40, 50, A))                                 # a tasselled shade
    for x in range(78, 112, 6): d.line(S(x, 92, x, 100), fill=BRASS + (A,), width=k)
    d.polygon(S(76, 92, 112, 92, 104, 96, 84, 96), fill=(255, 220, 150, A))
    save(im, 'g-floorlamp')
def bookshelf(width, seed):
    k = 2; w, h = width * k, 64 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    S = lambda *v: tuple(int(x * k) for x in v)
    shadow(im, S(4, 52, width - 4, 64), 4 * k, 120); d = ImageDraw.Draw(im)
    rnd = random.Random(seed); x = 6
    while x < width - 14:
        bw = rnd.randint(7, 13); bh = rnd.randint(30, 46)
        if rnd.random() < .12:                                                  # a book lying flat, or a little skull bookend
            if rnd.random() < .5: sphere(im, S(x, 30, x + 22, 52), (222, 214, 196)); d = ImageDraw.Draw(im); d.ellipse(S(x + 5, 37, x + 9, 41), fill=(30, 20, 10, A)); d.ellipse(S(x + 13, 37, x + 17, 41), fill=(30, 20, 10, A)); x += 26; continue
            d.rectangle(S(x, 44, x + 34, 52), fill=rnd.choice(SP) + (A,)); x += 38; continue
        cylinder(im, S(x, 52 - bh, x + bw, 52), rnd.choice(SP)); d = ImageDraw.Draw(im)
        if rnd.random() < .6: d.line(S(x + 1, 52 - bh + 6, x + bw - 1, 52 - bh + 6), fill=BRASS + (A,), width=k)
        x += bw + 1
    d.rectangle(S(0, 52, width, 60), fill=WOOD_L + (A,), outline=WOOD_D + (A,), width=k)
    for bx in (12, width - 22): d.polygon(S(bx, 60, bx + 10, 60, bx + 10, 64, bx, 62), fill=WOOD + (A,))
    return im
def coatstand():
    k = 2; w, h = 190 * k, 440 * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    S = lambda *v: tuple(int(x * k) for x in v)
    shadow(im, S(30, 420, 160, 438), 6 * k, 140, True); d = ImageDraw.Draw(im)
    for a in (-1, 0, 1): d.line(S(95, 410, 95 + a * 46, 432), fill=WOOD_D + (A,), width=5 * k)
    cylinder(im, S(89, 30, 101, 414), WOOD); d = ImageDraw.Draw(im)
    sphere(im, S(86, 14, 104, 34), WOOD_L); d = ImageDraw.Draw(im)
    for (x0, x1, y) in [(95, 60, 50), (95, 130, 50), (95, 66, 80), (95, 124, 80)]: d.line(S(x0, y, x1, y - 10), fill=WOOD_D + (A,), width=3 * k)
    # a long dressing gown, plum, with a cord
    d.polygon(S(50, 44, 92, 44, 100, 330, 30, 330), fill=(90, 30, 60, A)); d.polygon(S(50, 44, 66, 44, 62, 140, 46, 140), fill=(110, 40, 76, A))
    d.line(S(40, 180, 96, 184), fill=(200, 160, 80, A), width=2 * k); d.line(S(56, 184, 50, 240), fill=(200, 160, 80, A), width=2 * k)
    for y in range(60, 320, 30): d.line(S(54, y, 50, y + 20), fill=(70, 22, 46, A), width=k)
    # a fringed shawl and a black bonnet on the other side
    d.polygon(S(104, 40, 150, 46, 140, 170, 112, 150), fill=(40, 70, 56, A))
    for x in range(114, 142, 4): d.line(S(x, 156 + (x - 112) * .5, x, 170 + (x - 112) * .5), fill=(40, 70, 56, A), width=k)
    d.pieslice(S(110, 0, 160, 50), 180, 360, fill=(26, 22, 28, A)); d.rectangle(S(108, 24, 162, 30), fill=(26, 22, 28, A)); d.line(S(156, 28, 166, 70), fill=(80, 20, 40, A), width=2 * k)
    # slippers on the floor in front of it
    for x in (52, 104):
        d.ellipse(S(x, 410, x + 40, 432), fill=(110, 30, 44, A)); d.ellipse(S(x + 4, 412, x + 22, 424), fill=(60, 14, 24, A)); d.ellipse(S(x + 18, 412, x + 38, 428), fill=(230, 210, 200, A))
    save(im, 'g-coatstand')

if __name__ == '__main__':
    trunk(); floorlamp(); coatstand()
    save(bookshelf(240, 3), 'g-shelf-desk'); save(bookshelf(230, 9), 'g-shelf-dresser')
    print('done')
