# 16 Dec 2026 (Marie): the kitchen range wall again.
# - The sampler: "Bless this house" isn't Petunia. Now a proper cross-stitch, more involved: a border, two anatomical hearts,
#   a skull, vines, and "HOME IS WHERE THE HEART IS" with "(the icebox, second shelf)" stitched small underneath. Signed P.P.
# - Vesalius is no longer painted onto the range: he is his own picture (kitchen-cat.png), so he can hop off when it's stoked.
#   python3 tools/rooms_art6.py   then   python3 tools/rooms_finish.py kitchen
import os, sys, random
sys.path.insert(0, os.path.dirname(__file__))
import rooms_art2 as R2
from rooms_art import *            # noqa
from PIL import Image, ImageDraw, ImageFont

ST = 3                              # one stitch = 3 px

def stitch_grid(d, ox, oy, cells, col):
    for (cx, cy) in cells:
        x, y = ox + cx * ST, oy + cy * ST
        d.line((x, y, x + ST - 1, y + ST - 1), fill=col + (A,), width=1); d.line((x + ST - 1, y, x, y + ST - 1), fill=col + (A,), width=1)

GLYPH = {   # a little 5-row stitch alphabet
    'H': ['#.#', '#.#', '###', '#.#', '#.#'], 'O': ['###', '#.#', '#.#', '#.#', '###'], 'M': ['#...#', '##.##', '#.#.#', '#...#', '#...#'],
    'E': ['###', '#..', '##.', '#..', '###'], 'I': ['###', '.#.', '.#.', '.#.', '###'], 'S': ['###', '#..', '###', '..#', '###'],
    'W': ['#...#', '#...#', '#.#.#', '##.##', '#...#'], 'R': ['##.', '#.#', '##.', '#.#', '#.#'], 'T': ['###', '.#.', '.#.', '.#.', '.#.'],
    'A': ['.#.', '#.#', '###', '#.#', '#.#'], ' ': ['.', '.', '.', '.', '.']}
def text_cells(text):
    cells, x = [], 0
    for ch in text:
        g = GLYPH[ch]
        for y, r in enumerate(g):
            for i, c in enumerate(r):
                if c == '#': cells.append((x + i, y))
        x += len(g[0]) + 1
    return cells, x - 1

def pattern(rows):
    return [(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == '#']

HEART = pattern(['.##.##..', '#######.', '#######.', '.#####..', '..###...', '...#....'])
AHEART = pattern(['..#..#...', '.##.##...', '#######..', '########.', '#######..', '.######..', '..####...', '...##....', '....#....'])   # with vessels
SKULL = pattern(['.#####.', '#######', '#.#.#.#', '#######', '.#.#.#.', '.#####.'])
LEAF = pattern(['.#.', '###', '.#.'])

def sampler(im):
    d = ImageDraw.Draw(im)
    d.rectangle((250, 120, 430, 300), fill=OAK_D + (A,)); d.rectangle((262, 132, 418, 288), fill=(234, 224, 198, A))
    ox, oy = 266, 136                                   # stitch grid origin; 50 x 50 cells
    RED, GREEN, BLACK, GOLD = (130, 34, 40), (46, 84, 62), (40, 30, 30), (176, 136, 60)
    border = [(x, 0) for x in range(50)] + [(x, 49) for x in range(50)] + [(0, y) for y in range(50)] + [(49, y) for y in range(50)]
    stitch_grid(d, ox, oy, [c for c in border if (c[0] + c[1]) % 2 == 0], RED)
    vine = [(x, 2 + (1 if (x // 3) % 2 else 0)) for x in range(3, 47)]
    stitch_grid(d, ox, oy, vine, GREEN)
    for x in range(4, 46, 6): stitch_grid(d, ox + x * ST, oy + 4 * ST, LEAF, GREEN)
    for t, y, col in (('HOME IS', 8, RED), ('WHERE THE', 15, RED), ('HEART IS', 22, RED)):
        cells, w = text_cells(t)
        stitch_grid(d, ox + max(0, (50 - w) // 2) * ST, oy + y * ST, cells, col)
    stitch_grid(d, ox + 5 * ST, oy + 31 * ST, AHEART, RED); stitch_grid(d, ox + 36 * ST, oy + 31 * ST, AHEART, RED)
    stitch_grid(d, ox + 21 * ST, oy + 31 * ST, SKULL, BLACK)
    stitch_grid(d, ox + 16 * ST, oy + 33 * ST, HEART, GREEN); stitch_grid(d, ox + 28 * ST, oy + 33 * ST, HEART, GREEN)
    small = ImageFont.load_default()
    d.text((282, 266), '(the icebox, 2nd shelf)', fill=(70, 60, 50, A), font=small)
    d.text((394, 254), 'P.P.', fill=GOLD + (A,), font=small)

_orig_ellipse = None
def kit_front6():
    # draw the old wall, but with the cat left out: run the original, then repaint the cat's patch from a cat-less redraw
    im = Image.open(os.path.join(OUT, 'kitchen-front.png')).convert('RGBA')   # the wall as it is on the site
    clean = catless()                                                          # the same wall drawn without him
    im.paste(clean.crop((530, 376, 700, 486)), (530, 376))
    sampler(im)
    return im

def catless():
    """Redraw kit_front with ImageDraw calls that hit the cat's shapes skipped (the cat is drawn last, from 'Vesalius' on)."""
    src = open(os.path.join(os.path.dirname(__file__), 'rooms_art2.py')).read()
    a = src.index('def kit_front():'); b = src.index('    # Vesalius, the cat, curled on the warm end', a)
    body = src[a:b].replace('def kit_front():', 'def _kf_nocat():') + '    return im\n'
    ns = dict(vars(R2)); exec(body, ns); return ns['_kf_nocat']()

def cat():
    S = 2; im = Image.new('RGBA', (170 * S, 110 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def B(x0, y0, x1, y1): return ((x0 - 530) * S, (y0 - 376) * S, (x1 - 530) * S, (y1 - 376) * S)
    def P(pts): return [((x - 530) * S, (y - 376) * S) for x, y in pts]
    K = (26, 24, 26, 255)
    d.ellipse(B(560, 418, 690, 470), fill=K); d.ellipse(B(644, 398, 690, 440), fill=K)
    d.polygon(P([(648, 406), (654, 386), (664, 404)]), fill=K); d.polygon(P([(672, 404), (684, 386), (688, 410)]), fill=K)
    d.ellipse(B(660, 414, 668, 420), fill=(200, 190, 60, 255)); d.ellipse(B(676, 414, 684, 420), fill=(200, 190, 60, 255))
    d.arc(B(540, 430, 600, 480), 90, 250, fill=K, width=10 * S)
    im.save(os.path.join(OUT, 'kitchen-cat.png'))

def _front():
    save(kit_front6(), 'kitchen-front'); cat(); print('ok')

# ---------------- 16 Dec, later: knives, a bone saw, and proper jars on the sill ----------------
import cairocffi as cairo
def csurf(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)
def to_pil(s):
    import io
    b = io.BytesIO(); s.write_to_png(b); b.seek(0); return Image.open(b).convert('RGBA')
def rgb(c, r, g, b, a=1): c.set_source_rgba(r / 255, g / 255, b / 255, a)
def steel(c, x0, x1):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for o, v in ((0, 150), (.45, 226), (.55, 240), (1, 130)): g.add_color_stop_rgb(o, v / 255, v / 255, (v + 8) / 255)
    c.set_source(g)

def kitchen_left():
    im = Image.open(os.path.join(OUT, 'kitchen-left.png')).convert('RGBA')
    S = 2; s, c = csurf(824 * S, 820 * S); c.scale(S, S); c.set_line_join(cairo.LINE_JOIN_ROUND)
    INK = (34, 24, 18)
    # the rack: an iron rail with hooks
    rgb(c, 46, 40, 36); c.rectangle(70, 326, 440, 8); c.fill()   # the rail
    for x in (70, 506): pass
    def hook(x): rgb(c, 46, 40, 36); c.set_line_width(3); c.move_to(x, 334); c.line_to(x, 346); c.arc(x + 4, 346, 4, 3.14, 0); c.stroke()
    # a cleaver
    hook(100); steel(c, 80, 140); c.rectangle(82, 352, 58, 62); c.fill_preserve(); rgb(c, *INK); c.set_line_width(2); c.stroke()
    c.arc(128, 362, 4, 0, 6.3); rgb(c, 60, 50, 44); c.fill(); rgb(c, 90, 56, 30); c.rectangle(102, 414, 16, 46); c.fill()
    # the bone saw: a bow frame, a toothed blade, a turned handle
    hook(190); rgb(c, 60, 56, 54); c.set_line_width(5); c.move_to(170, 360); c.line_to(170, 352); c.line_to(250, 352); c.line_to(250, 392); c.stroke()
    steel(c, 166, 256); c.rectangle(166, 388, 90, 10); c.fill()
    rgb(c, *INK); c.set_line_width(1.2)
    for x in range(168, 254, 4): c.move_to(x, 398); c.line_to(x + 2, 403); c.line_to(x + 4, 398); c.stroke()
    rgb(c, 92, 58, 32); c.move_to(170, 360); c.curve_to(150, 370, 150, 400, 160, 420); c.line_to(176, 414); c.curve_to(168, 396, 170, 376, 178, 364); c.close_path(); c.fill_preserve(); rgb(c, *INK); c.stroke()
    # a long amputation knife
    hook(290); steel(c, 284, 300); c.move_to(286, 350); c.line_to(298, 350); c.line_to(296, 440); c.line_to(291, 452); c.line_to(286, 440); c.close_path(); c.fill_preserve(); rgb(c, *INK); c.set_line_width(1.5); c.stroke()
    rgb(c, 30, 26, 24); c.rectangle(284, 336, 16, 16); c.fill()
    # a butcher's knife
    hook(476); steel(c, 466, 492); c.move_to(468, 352); c.line_to(490, 352); c.curve_to(494, 400, 486, 430, 470, 446); c.close_path(); c.fill_preserve(); rgb(c, *INK); c.stroke()
    rgb(c, 90, 56, 30); c.rectangle(470, 334, 18, 20); c.fill()
    # a meat hook and a mallet
    hook(390); rgb(c, 70, 66, 64); c.set_line_width(5); c.move_to(390, 350); c.line_to(390, 400); c.arc_negative(402, 400, 12, 3.14, 0.2); c.stroke()
    hook(430); rgb(c, 120, 90, 60); c.rectangle(418, 350, 26, 30); c.fill_preserve(); rgb(c, *INK); c.set_line_width(1.5); c.stroke(); rgb(c, 92, 58, 32); c.rectangle(428, 380, 6, 60); c.fill()
    # the knife block on the table, behind the board: a big one, every slot full
    rgb(c, 104, 66, 36); c.move_to(296, 520); c.line_to(300, 440); c.line_to(372, 426); c.line_to(380, 520); c.close_path(); c.fill_preserve(); rgb(c, *INK); c.set_line_width(2.5); c.stroke()
    rgb(c, 130, 86, 48); c.move_to(300, 440); c.line_to(372, 426); c.line_to(376, 436); c.line_to(302, 450); c.close_path(); c.fill()
    for i, (x, h) in enumerate(((306, 40), (318, 52), (330, 34), (342, 58), (354, 44), (364, 30))):
        rgb(c, *(INK if i % 2 else (60, 36, 22))); c.rectangle(x, 440 - (x - 300) * .2 - h, 8, h); c.fill()
        rgb(c, 200, 170, 90); c.arc(x + 4, 440 - (x - 300) * .2 - h + 8, 1.6, 0, 6.3); c.fill()
    lay = to_pil(s).resize((824, 820), Image.LANCZOS)
    im.alpha_composite(lay); save(im, 'kitchen-left')

def kitchen_back():
    im = Image.open(os.path.join(OUT, 'kitchen-back.png')).convert('RGBA')
    clean = Image.open(os.path.join(OUT, 'kitchen-back.png')).convert('RGBA')
    # cover the two little green pots: night glass above y 409, the sill below
    d = ImageDraw.Draw(im); d.rectangle((424, 370, 520, 409), fill=(0, 0, 0, 255)); d.rectangle((424, 409, 520, 420), fill=(230, 226, 214, 255))
    S = 3; s, c = csurf(130 * S, 70 * S); c.scale(S, S)
    def jar(x, w, h, liquid, thing):
        rgb(c, *liquid, .75); c.rectangle(x + 2, 64 - h * .8, w - 4, h * .8 - 2); c.fill()
        thing(x, w, h)
        rgb(c, 220, 236, 236, .35); c.rectangle(x, 64 - h, w, h); c.fill()
        rgb(c, 240, 250, 250, .9); c.set_line_width(1.6); c.rectangle(x, 64 - h, w, h); c.stroke()
        rgb(c, 255, 255, 255, .7); c.rectangle(x + 3, 66 - h, 3, h - 8); c.fill()
        rgb(c, 150, 116, 50); c.rectangle(x - 2, 60 - h, w + 4, 6); c.fill()
        rgb(c, 236, 226, 196); c.rectangle(x + 4, 64 - h * .55, w - 8, 9); c.fill()
    def eggs(x, w, h):
        for k in range(4): rgb(c, 250, 244, 220); c.save(); c.translate(x + 9 + (k % 2) * 12, 56 - (k // 2) * 12); c.scale(1, 1.3); c.arc(0, 0, 5, 0, 6.3); c.restore(); c.fill()
    def eye(x, w, h):
        rgb(c, 250, 250, 245); c.arc(x + w / 2, 50, 8, 0, 6.3); c.fill(); rgb(c, 60, 120, 140); c.arc(x + w / 2 + 2, 49, 4, 0, 6.3); c.fill(); rgb(c, 10, 10, 10); c.arc(x + w / 2 + 2, 49, 2, 0, 6.3); c.fill()
    def herbs(x, w, h):
        rgb(c, 60, 110, 50)
        for k in range(5): c.set_line_width(2); c.move_to(x + 6 + k * 4, 62); c.line_to(x + 8 + k * 4, 30); c.stroke()
    jar(4, 30, 40, (230, 200, 120), eggs); jar(46, 28, 52, (170, 200, 140), eye); jar(90, 30, 36, (150, 120, 70), herbs)
    j = to_pil(s).resize((130, 70), Image.BOX)
    im.alpha_composite(j, (408, 347))
    save(im, 'kitchen-back')

if __name__ == '__main__':
    # front: run once (it reads the site's kitchen-front.png); more: the knife rack, block and sill jars (run once on the original walls)
    if len(sys.argv) > 1 and sys.argv[1] == 'more': kitchen_left(); kitchen_back(); print('more ok')
    else: _front()
