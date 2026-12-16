# The music room, redone (16 Dec 2026, Marie): the wallpaper motif read as something it shouldn't; generic portraits; a harp that didn't
# look like one; and a music room should have instruments. Drawn with cairo so shapes are shaded and rounded, not flat.
#   python3 tools/rooms_art7.py && python3 tools/rooms_finish.py music
import os, sys, math, random, io
sys.path.insert(0, os.path.dirname(__file__))
import rooms_art2 as R2
from rooms_art import *            # noqa
from PIL import Image, ImageDraw, ImageFilter
import cairocffi as cairo

GH = '/home/claude/g/'
def csurf(w=824, h=820, S=2):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * S, h * S); c = cairo.Context(s); c.scale(S, S)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); return s, c
def to_pil(s, size=(824, 820)):
    b = io.BytesIO(); s.write_to_png(b); b.seek(0); return Image.open(b).convert('RGBA').resize(size, Image.BOX)
def rgb(c, r, g, b, a=1): c.set_source_rgba(r / 255, g / 255, b / 255, a)
def lin(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops: g.add_color_stop_rgba(o, col[0] / 255, col[1] / 255, col[2] / 255, col[3] if len(col) > 3 else 1)
    c.set_source(g)
def rad(c, x, y, r0, r1, stops):
    g = cairo.RadialGradient(x, y, r0, x, y, r1)
    for o, col in stops: g.add_color_stop_rgba(o, col[0] / 255, col[1] / 255, col[2] / 255, col[3] if len(col) > 3 else 1)
    c.set_source(g)
INK = (26, 16, 10)
def ink(c, w=2.5): rgb(c, *INK); c.set_line_width(w); c.stroke()
WOOD = [(0, (70, 36, 18)), (.45, (122, 70, 34)), (.55, (140, 84, 42)), (1, (64, 32, 16))]
GOLD = [(0, (120, 84, 30)), (.45, (226, 186, 100)), (.55, (244, 210, 130)), (1, (110, 76, 26))]

# ---------------- the wallpaper: lyres and treble clefs on deep teal ----------------
def muswall7():
    im, d = new(bg=(30, 52, 50, A))
    s, c = csurf()
    for row, y in enumerate(range(70, 540, 96)):
        for x in range(0 if row % 2 == 0 else 54, W + 60, 108):
            c.save(); c.translate(x, y)
            # a little lyre: two horns, a crossbar, strings
            rgb(c, 68, 104, 96, .9); c.set_line_width(2.6)
            c.move_to(-11, 14); c.curve_to(-22, 4, -16, -14, -8, -18); c.stroke()
            c.move_to(11, 14); c.curve_to(22, 4, 16, -14, 8, -18); c.stroke()
            c.move_to(-14, -10); c.line_to(14, -10); c.stroke(); c.move_to(-12, 14); c.line_to(12, 14); c.stroke()
            c.set_line_width(1)
            for k in (-6, -2, 2, 6): c.move_to(k, -10); c.line_to(k, 14); c.stroke()
            c.restore()
            # a small treble clef between them
            c.save(); c.translate(x + 54, y + 48); rgb(c, 58, 92, 84, .75); c.set_line_width(2)
            c.move_to(2, 14); c.curve_to(-8, 10, -6, 0, 2, -2); c.curve_to(10, -4, 8, -16, 2, -18); c.curve_to(-4, -20, -2, -8, 0, 0)
            c.line_to(2, 18); c.curve_to(2, 22, -4, 22, -4, 18); c.stroke(); c.restore()
    im.alpha_composite(to_pil(s)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 20), fill=(220, 210, 190, A))
    d.rectangle((0, 540, W, H), fill=OAK + (A,)); d.rectangle((0, 532, W, 548), fill=OAK_L + (A,), outline=OAK_D + (A,), width=2)
    for x in range(14, W, 136): d.rectangle((x, 570, x + 116, 780), outline=OAK_D + (A,), width=3)
    d.rectangle((0, 796, W, H), fill=OAK_D + (A,))
    return im, d
R2.muswall = muswall7

# ---------------- front: the piano becomes a player piano, with a roll window ----------------
def front():
    im = R2.mus_front()
    s, c = csurf()
    lin(c, 0, 360, 0, 510, [(0, (52, 30, 20)), (1, (34, 20, 14))]); c.rectangle(198, 352, 428, 166); c.fill()
    # the roll window: glass, a paper roll with holes punched in it, two spools
    rgb(c, 236, 228, 206); c.rectangle(256, 384, 312, 102); c.fill()
    r = random.Random(4); rgb(c, 50, 36, 26)
    for k in range(90): c.rectangle(266 + r.random() * 290, 392 + r.random() * 86, 3 + r.random() * 10, 2.4); c.fill()
    for y in (380, 486):
        lin(c, 0, y - 7, 0, y + 7, [(0, (90, 60, 30)), (.5, (200, 170, 110)), (1, (80, 54, 26))]); c.rectangle(250, y - 7, 324, 14); c.fill()
    rgb(c, 255, 255, 255, .18); c.move_to(262, 386); c.line_to(300, 386); c.line_to(270, 484); c.line_to(258, 484); c.close_path(); c.fill()
    lin(c, 246, 0, 578, 0, GOLD); c.set_line_width(5); c.rectangle(250, 376, 324, 116); c.stroke()
    # a brass plate: PLAYER PIANO
    lin(c, 340, 0, 484, 0, GOLD); c.rectangle(346, 500, 132, 16); c.fill()
    # pedals
    for x in (376, 432): lin(c, x, 0, x + 20, 0, GOLD); c.rectangle(x, 770, 20, 12); c.fill()
    im.alpha_composite(to_pil(s)); d = ImageDraw.Draw(im)
    d.text((364, 502), 'PLAYER PIANO', fill=(60, 34, 10, A))
    # a stack of piano rolls in boxes on the stool's end
    return im

# ---------------- back: the door, and a proper pedal harp ----------------
def back():
    im, d = muswall7(); R2.door(d, 300, 170, 524, 800, plate='THE HALL')
    shadow(im, (650, 320, 790, 800), 26, 80)
    s, c = csurf()
    # pillar (column) at the front, with a carved crown
    lin(c, 618, 0, 646, 0, GOLD); c.move_to(620, 300); c.line_to(644, 300); c.line_to(646, 770); c.line_to(618, 770); c.close_path(); c.fill_preserve(); ink(c, 2)
    lin(c, 606, 0, 660, 0, GOLD); c.move_to(612, 300); c.curve_to(606, 270, 640, 250, 660, 276); c.line_to(650, 304); c.close_path(); c.fill_preserve(); ink(c, 2)
    # soundboard (the slanted back), wide at the bottom
    lin(c, 700, 0, 800, 0, WOOD); c.move_to(760, 310); c.line_to(790, 300); c.line_to(796, 770); c.line_to(724, 770); c.close_path(); c.fill_preserve(); ink(c, 2)
    # the neck: an S-curve from the pillar top to the soundboard top
    lin(c, 630, 260, 800, 330, GOLD); c.set_line_width(14)
    c.move_to(644, 282); c.curve_to(690, 240, 720, 330, 790, 300); c.stroke()
    rgb(c, *INK); c.set_line_width(1.5); c.move_to(644, 274); c.curve_to(690, 232, 720, 322, 790, 292); c.stroke()
    # strings, from the neck down to the soundboard
    for k in range(16):
        t = k / 15; nx = 650 + t * 138; ny = 286 + math.sin(t * math.pi * 1.2) * -12 + t * 14
        bx = 730 + t * 60; by = 760 - t * 448
        rgb(c, 240, 232, 214, .9) if k % 7 else rgb(c, 200, 60, 50, .9); c.set_line_width(1.1); c.move_to(nx, ny); c.line_to(bx, by); c.stroke()
    # base and pedals
    lin(c, 0, 768, 0, 800, [(0, (110, 76, 26)), (.5, (220, 180, 96)), (1, (100, 70, 24))]); c.rectangle(606, 768, 196, 28); c.fill()
    for x in range(620, 792, 26): rgb(c, 60, 40, 18); c.rectangle(x, 794, 10, 6); c.fill()
    im.alpha_composite(to_pil(s))
    return im

# ---------------- left: three family portraits, two shelves of instruments, the music stand ----------------
def portrait(c, im_list, x, y, w, h, sticker, plate, bg):
    rad(c, x + w / 2, y + h * .4, 4, w, [(0, bg[0]), (1, bg[1])]); c.save(); c.translate(x + w / 2, y + h / 2); c.scale(w / 2, h / 2); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.fill()
    lin(c, x, y, x + w, y + h, GOLD); c.set_line_width(10); c.save(); c.translate(x + w / 2, y + h / 2); c.scale(w / 2, h / 2); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.stroke()
    im_list.append((sticker, x + w * .16, y + h * .14, w * .68))
    lin(c, x + w * .25, 0, x + w * .75, 0, GOLD); c.rectangle(x + w * .22, y + h + 6, w * .56, 14); c.fill()
def violin(c, x, y, s=1, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    lin(c, -20, 0, 20, 0, [(0, (90, 36, 12)), (.45, (190, 96, 40)), (.6, (210, 120, 56)), (1, (90, 36, 12))])
    c.move_to(0, -40); c.curve_to(22, -40, 22, -16, 12, -8); c.curve_to(26, 2, 26, 40, 0, 40); c.curve_to(-26, 40, -26, 2, -12, -8); c.curve_to(-22, -16, -22, -40, 0, -40); c.close_path(); c.fill_preserve(); ink(c, 1.6)
    rgb(c, 30, 20, 14); c.rectangle(-3, -78, 6, 66); c.fill(); c.rectangle(-5, -86, 10, 10); c.fill()
    for k in (-1, 1): c.move_to(k * 9, -6); c.curve_to(k * 13, 0, k * 6, 6, k * 10, 12); c.set_line_width(1.6); c.stroke()
    rgb(c, 240, 230, 200, .8); c.set_line_width(.6)
    for k in (-1.5, -.5, .5, 1.5): c.move_to(k * 1.4, -78); c.line_to(k * 2, 28); c.stroke()
    c.restore()
def flute(c, x, y, L=150):
    lin(c, 0, y - 5, 0, y + 5, [(0, (150, 150, 156)), (.4, (236, 236, 242)), (1, (120, 120, 128))]); c.rectangle(x, y - 4, L, 8); c.fill_preserve(); ink(c, 1.2)
    rgb(c, 60, 60, 66)
    for k in range(7): c.arc(x + 40 + k * 14, y, 2.2, 0, 6.3); c.fill()
def horn(c, x, y):
    lin(c, x - 40, y - 40, x + 40, y + 40, GOLD); c.set_line_width(7); c.arc(x, y, 30, 0, 6.3); c.stroke(); c.set_line_width(5); c.arc(x, y, 20, 0, 6.3); c.stroke()
    c.move_to(x + 28, y + 8); c.curve_to(x + 50, y + 20, x + 60, y + 30, x + 66, y + 40); c.set_line_width(8); c.stroke()
    lin(c, x + 50, y + 30, x + 90, y + 70, GOLD); c.move_to(x + 54, y + 36); c.line_to(x + 86, y + 26); c.line_to(x + 92, y + 64); c.close_path(); c.fill_preserve(); ink(c, 1.4)
def concertina(c, x, y):
    for sx in (0, 66): lin(c, x + sx, 0, x + sx + 22, 0, WOOD); c.rectangle(x + sx, y, 22, 50); c.fill_preserve(); ink(c, 1.4)
    for k in range(6):
        rgb(c, 140, 30, 40) if k % 2 else rgb(c, 200, 180, 140); c.move_to(x + 22 + k * 7.3, y + 2); c.line_to(x + 26 + k * 7.3, y + 25); c.line_to(x + 22 + k * 7.3, y + 48); c.line_to(x + 29 + k * 7.3, y + 48); c.line_to(x + 33 + k * 7.3, y + 25); c.line_to(x + 29 + k * 7.3, y + 2); c.close_path(); c.fill()
    rgb(c, 230, 220, 190)
    for k in range(4): c.arc(x + 11, y + 10 + k * 10, 2.4, 0, 6.3); c.fill(); c.arc(x + 77, y + 10 + k * 10, 2.4, 0, 6.3); c.fill()
def banjo(c, x, y):
    lin(c, x - 34, y - 34, x + 34, y + 34, [(0, (236, 230, 214)), (1, (190, 182, 160))]); c.arc(x, y, 32, 0, 6.3); c.fill(); lin(c, 0, 0, 1, 1, GOLD); c.set_line_width(5); c.arc(x, y, 34, 0, 6.3); c.stroke()
    rgb(c, 60, 36, 20); c.save(); c.translate(x, y); c.rotate(-1.0); c.rectangle(-4, -120, 8, 92); c.fill(); c.rectangle(-6, -134, 12, 16); c.fill(); c.restore()
    rgb(c, 250, 248, 240, .8); c.set_line_width(.6)
    for k in range(5): c.move_to(x - 8 + k * 4, y + 20); c.line_to(x - 80 + k * 3, y - 64); c.stroke()
def tambourine(c, x, y):
    lin(c, x - 26, y - 26, x + 26, y + 26, [(0, (236, 222, 196)), (1, (200, 180, 150))]); c.arc(x, y, 24, 0, 6.3); c.fill()
    lin(c, 0, 0, 1, 1, WOOD); c.set_line_width(6); c.arc(x, y, 26, 0, 6.3); c.stroke()
    for k in range(6): a = k * math.pi / 3; lin(c, 0, 0, 1, 1, GOLD); c.arc(x + math.cos(a) * 26, y + math.sin(a) * 26, 4, 0, 6.3); c.fill()
def saw(c, x, y):
    lin(c, x, y, x + 120, y + 30, [(0, (150, 150, 156)), (.5, (236, 236, 240)), (1, (130, 130, 136))])
    c.move_to(x, y); c.curve_to(x + 40, y - 14, x + 80, y + 20, x + 130, y + 6); c.line_to(x + 130, y + 20); c.curve_to(x + 80, y + 34, x + 40, y + 2, x, y + 16); c.close_path(); c.fill_preserve(); ink(c, 1.2)
    rgb(c, 110, 64, 30); c.rectangle(x - 26, y + 2, 28, 16); c.fill()
def shelf(c, x0, x1, y):
    lin(c, 0, y, 0, y + 14, WOOD); c.rectangle(x0, y, x1 - x0, 14); c.fill_preserve(); ink(c, 1.6)
    for x in (x0 + 20, x1 - 30): rgb(c, 50, 30, 16); c.move_to(x, y + 14); c.line_to(x + 10, y + 14); c.line_to(x + 10, y + 34); c.close_path(); c.fill()
def left():
    im, d = muswall7()
    s, c = csurf(); stickers = []
    portrait(c, stickers, 70, 70, 120, 150, 'ghost-petunia-normal.png', 'P.P.', ((90, 60, 70), (30, 20, 26)))
    portrait(c, stickers, 230, 60, 130, 165, 'ghost-atticus-tip.png', 'A.N.', ((60, 70, 90), (20, 22, 30)))
    portrait(c, stickers, 400, 70, 120, 150, 'ghost-petunia-sleepy.png', 'C.P.', ((80, 90, 60), (24, 28, 18)))
    shelf(c, 50, 600, 340); shelf(c, 50, 600, 500)
    # top shelf: a violin on its side, a flute, a horn, a concertina
    violin(c, 120, 300, .9, 1.57); flute(c, 190, 330, 140); horn(c, 380, 296); concertina(c, 470, 288)
    # second shelf: a banjo, a tambourine, a musical saw, a little ocarina
    banjo(c, 140, 462); tambourine(c, 270, 470); saw(c, 330, 474)
    lin(c, 500, 460, 540, 500, [(0, (200, 140, 90)), (1, (130, 80, 50))]); c.save(); c.translate(530, 482); c.scale(1.4, 1); c.arc(0, 0, 16, 0, 6.3); c.restore(); c.fill_preserve(); ink(c, 1.4)
    rgb(c, 50, 30, 20)
    for k in range(4): c.arc(518 + k * 8, 478, 1.8, 0, 6.3); c.fill()
    # a cello leaning on the wainscot below, its bow beside it
    c.save(); c.translate(250, 690); c.rotate(-.12); violin(c, 0, 0, 2.0, 0); c.restore()
    rgb(c, 40, 30, 20); c.set_line_width(3); c.move_to(320, 560); c.line_to(372, 790); c.stroke()
    # the music stand (as before), with music on it
    rgb(c, 24, 24, 24); c.set_line_width(6); c.move_to(700, 460); c.line_to(700, 780); c.stroke()
    c.move_to(670, 790); c.line_to(700, 760); c.line_to(730, 790); c.set_line_width(5); c.stroke()
    rgb(c, 34, 34, 34); c.move_to(640, 380); c.line_to(760, 380); c.line_to(770, 470); c.line_to(630, 470); c.close_path(); c.fill()
    rgb(c, 236, 228, 206); c.rectangle(646, 388, 108, 74); c.fill()
    rgb(c, 60, 40, 30, .7); c.set_line_width(.8)
    for st in range(3):
        for k in range(5): c.move_to(652, 396 + st * 22 + k * 3); c.line_to(748, 396 + st * 22 + k * 3); c.stroke()
    lay = to_pil(s); im.alpha_composite(lay)
    for (name, x, y, w) in stickers:
        g = Image.open(GH + name).convert('RGBA'); g = g.resize((int(w), int(g.height * w / g.width)), Image.LANCZOS); im.alpha_composite(g, (int(x), int(y)))
    d = ImageDraw.Draw(im)
    for (x, w, t) in ((70, 120, 'P.P.'), (230, 130, 'A.N.'), (400, 120, 'C.P.')): d.text((x + w / 2 - 10, 70 + (165 if w == 130 else 150) + (0 if w == 130 else 10) + 7 - (10 if w == 130 else 0), ), t, fill=(60, 34, 10, A))
    return im

if __name__ == '__main__':
    save(front(), 'music-front'); save(R2.mus_right(), 'music-right'); save(back(), 'music-back'); save(left(), 'music-left'); print('ok')
