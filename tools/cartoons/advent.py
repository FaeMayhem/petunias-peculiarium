# Petunia's Advent, detailed style (15 Dec). Atticus's calendar has chocolates; Petunia's has specimen jars.
# Each jar pops up big as its door opens so the eye, heart, tooth and bone read clearly. Door 24 is labelled ATTICUS.
import sys, math
sys.path.insert(0, '/home/claude/kit')
import common as kc          # the Christmas decor helpers (garland, wreath, tree, reindeer skull)
from hd import *

DUR = 21.5
GS = 1.45
CX0, CY0, CW, CH = 270, 372, 540, 520          # the calendar on the wall
COLS, ROWS, CELLW, CELLH = 6, 4, 80, 100
def cell(n):
    i = n - 1; col, row = i % COLS, i // COLS
    return CX0 + 30 + col * CELLW + CELLW / 2 - 4 + col * 4, CY0 + 92 + row * (CELLH + 5) + CELLH / 2
OPENS = [(4.0, 5, 'eye'), (5.9, 11, 'heart'), (7.8, 17, 'tooth'), (9.7, 20, 'bone')]
DOOR24 = 13.2
POP_IN, HOLD = 0.35, 1.1

# ---------------------------------------------------------------- the jars
JW, JH = 420, 540
def specimen_jar(kind):
    s, c = surf(JW, JH)
    k = JW / 260; c.scale(k, k)
    # liquid and glass
    lin(c, 30, 0, 230, 0, [(0, (150, 196, 170, .30)), (.5, (196, 226, 200, .42)), (1, (140, 186, 160, .30))]); c.rectangle(34, 112, 192, 206); c.fill()
    rgb(c, 225, 242, 230, .30); c.rectangle(34, 108, 192, 6); c.fill()
    # the specimen, floating in the middle
    c.save(); c.translate(0, 0)
    if kind == 'eye':
        rgb(c, 214, 150, 140); c.set_line_width(16); c.set_line_cap(1)     # optic nerve trailing off the back
        c.move_to(150, 196); c.curve_to(176, 220, 190, 250, 206, 282); c.stroke()
        rgb(c, 236, 190, 176); c.set_line_width(7); c.move_to(152, 198); c.curve_to(176, 222, 188, 250, 202, 280); c.stroke()
        rad(c, 120, 170, 6, 56, [(0, (255, 252, 246)), (.7, (240, 230, 222)), (1, (206, 186, 176))]); c.arc(124, 182, 54, 0, 2 * math.pi); c.fill()
        rgb(c, 190, 40, 40, .7); c.set_line_width(1.6)     # little veins creeping in from the edge
        for a0, bend in ((2.4, 10), (3.1, -8), (3.9, 6), (0.4, -6), (1.0, 8)):
            x0, y0 = 124 + math.cos(a0) * 52, 182 + math.sin(a0) * 52; x1, y1 = 124 + math.cos(a0) * 30, 182 + math.sin(a0) * 30
            c.move_to(x0, y0); c.curve_to((x0 + x1) / 2 + bend, (y0 + y1) / 2, (x0 + x1) / 2, (y0 + y1) / 2 - bend, x1, y1); c.stroke()
        rad(c, 112, 176, 3, 26, [(0, (60, 120, 160)), (.6, (70, 140, 180)), (1, (30, 70, 100))]); c.arc(112, 176, 25, 0, 2 * math.pi); c.fill()
        rgb(c, 30, 60, 90, .6); c.set_line_width(1.2)
        for kk in range(18):
            a = kk / 18 * 2 * math.pi; c.move_to(112 + math.cos(a) * 11, 176 + math.sin(a) * 11); c.line_to(112 + math.cos(a) * 24, 176 + math.sin(a) * 24); c.stroke()
        rgb(c, 10, 10, 12); c.arc(112, 176, 10, 0, 2 * math.pi); c.fill()
        rgb(c, 255, 255, 255, .95); c.arc(104, 168, 5, 0, 2 * math.pi); c.fill()
        rgb(c, 90, 60, 50, .8); c.set_line_width(2.5); c.arc(124, 182, 54, 0, 2 * math.pi); c.stroke()
    elif kind == 'heart':
        # great vessels first, behind the body
        rgb(c, 120, 110, 168); c.set_line_width(20); c.set_line_cap(1); c.move_to(112, 150); c.curve_to(104, 130, 96, 116, 86, 104); c.stroke()     # pulmonary trunk
        rgb(c, 110, 100, 160); c.set_line_width(16); c.move_to(168, 150); c.line_to(172, 96); c.stroke()                                         # vena cava
        rgb(c, 214, 116, 104); c.set_line_width(24); c.move_to(134, 150); c.curve_to(132, 96, 176, 82, 190, 122); c.stroke()                     # aortic arch
        rgb(c, 236, 150, 136); c.set_line_width(8); c.move_to(132, 140); c.curve_to(132, 102, 170, 92, 184, 118); c.stroke()
        rgb(c, 200, 100, 92); c.set_line_width(8)
        for x in (146, 158, 168): c.move_to(x, 94); c.line_to(x + 2, 76); c.stroke()                                                            # branches off the arch
        # right auricle: a wrinkled flap on the upper left
        c.move_to(96, 140); c.curve_to(72, 136, 62, 160, 74, 176); c.curve_to(80, 186, 96, 184, 104, 172); c.close_path()
        rad(c, 82, 160, 4, 30, [(0, (176, 70, 70)), (1, (120, 36, 40))]); c.fill_preserve(); rgb(c, 70, 14, 20); c.set_line_width(2); c.stroke()
        rgb(c, 90, 20, 26, .7); c.set_line_width(1.4)
        for yy in (152, 162, 172): c.move_to(70, yy); c.curve_to(78, yy - 4, 86, yy + 4, 96, yy); c.stroke()
        # the ventricles: broad at the top, tapering to the apex down and to the right
        c.move_to(100, 150); c.curve_to(86, 190, 100, 236, 134, 258); c.curve_to(152, 270, 168, 280, 182, 284)
        c.curve_to(196, 262, 206, 212, 198, 172); c.curve_to(188, 144, 130, 136, 100, 150); c.close_path()
        rad(c, 132, 188, 10, 120, [(0, (200, 72, 72)), (.65, (150, 36, 44)), (1, (104, 20, 30))]); c.fill_preserve()
        rgb(c, 70, 14, 20); c.set_line_width(2.5); c.stroke()
        rgb(c, 236, 214, 160, .9); c.set_line_width(7)        # fat along the groove between the ventricles, coronary artery in it
        c.move_to(156, 152); c.curve_to(158, 196, 166, 240, 178, 278); c.stroke()
        rgb(c, 176, 36, 36); c.set_line_width(2.6); c.move_to(156, 154); c.curve_to(158, 196, 166, 240, 177, 276); c.stroke()
        rgb(c, 176, 36, 36); c.set_line_width(1.6)
        for y0 in (190, 220): c.move_to(160, y0); c.curve_to(150, y0 + 8, 138, y0 + 10, 126, y0 + 6); c.stroke()
        rgb(c, 255, 226, 216, .45); c.set_line_width(5); c.move_to(108, 170); c.curve_to(100, 196, 106, 222, 120, 238); c.stroke()
    elif kind == 'tooth':
        c.move_to(84, 150); c.curve_to(84, 120, 96, 112, 108, 122); c.curve_to(114, 110, 132, 108, 138, 122); c.curve_to(146, 108, 166, 112, 172, 124)
        c.curve_to(182, 118, 180, 140, 176, 160)                          # crown with its cusps
        c.curve_to(176, 196, 172, 230, 160, 262); c.curve_to(156, 272, 146, 270, 146, 258); c.curve_to(146, 230, 140, 206, 130, 200)     # back root
        c.curve_to(120, 206, 116, 232, 112, 262); c.curve_to(110, 274, 98, 274, 96, 262); c.curve_to(88, 230, 84, 196, 84, 150); c.close_path()   # front root
        lin(c, 0, 110, 0, 270, [(0, (252, 250, 240)), (.42, (240, 232, 212)), (.5, (226, 206, 168)), (1, (196, 166, 112))]); c.fill_preserve()
        rgb(c, 110, 84, 50); c.set_line_width(2.6); c.stroke()
        rgb(c, 170, 140, 96, .7); c.set_line_width(1.6); c.move_to(86, 178); c.curve_to(110, 184, 150, 184, 176, 176); c.stroke()     # where the gum was
        rgb(c, 255, 255, 255, .8); c.set_line_width(5); c.move_to(98, 130); c.curve_to(96, 146, 98, 160, 102, 170); c.stroke()
    elif kind == 'bone':
        c.save(); c.translate(130, 190); c.rotate(-0.72)
        lin(c, 0, -14, 0, 14, [(0, (250, 244, 226)), (.5, (232, 220, 190)), (1, (196, 178, 140))])
        c.rectangle(-66, -12, 132, 24); c.fill()
        for ex in (-1, 1):            # knobbly ends: two rounded condyles at each end
            for ey in (-1, 1):
                c.arc(ex * 72, ey * 15, 19, 0, 2 * math.pi); c.fill()
        rgb(c, 110, 90, 60); c.set_line_width(2.4)
        c.move_to(-56, -12); c.line_to(56, -12); c.move_to(-56, 12); c.line_to(56, 12); c.stroke()
        for ex in (-1, 1):
            for ey in (-1, 1):
                c.new_sub_path(); c.arc(ex * 72, ey * 15, 19, 0, 2 * math.pi); c.stroke()
        rgb(c, 236, 226, 200); c.rectangle(-58, -10, 116, 20); c.fill()
        for ex in (-1, 1):
            rgb(c, 236, 226, 200); c.rectangle(ex * 72 - 14, -12, 28, 24); c.fill()
        rgb(c, 255, 255, 255, .6); c.set_line_width(4); c.move_to(-50, -6); c.line_to(50, -6); c.stroke()
        c.restore()
    c.restore()
    # glass outline, rim and shine
    rgb(c, 226, 240, 232, .55); c.set_line_width(4); c.rectangle(32, 84, 196, 236); c.stroke()
    rgb(c, 255, 255, 255, .40); c.rectangle(44, 96, 12, 210); c.fill()
    rgb(c, 255, 255, 255, .18); c.rectangle(206, 100, 7, 200); c.fill()
    # cork and brass band
    lin(c, 0, 40, 0, 78, [(0, (176, 132, 82)), (1, (120, 84, 46))]); c.rectangle(46, 46, 168, 34); c.fill()
    lin(c, 30, 0, 230, 0, [(0, (120, 90, 36)), (.5, (226, 190, 100)), (1, (120, 90, 36))]); c.rectangle(28, 74, 204, 16); c.fill()
    rgb(c, 90, 60, 30, .6); c.set_line_width(1.2)
    for x in range(56, 210, 14): c.move_to(x, 50); c.line_to(x + 4, 76); c.stroke()
    # paper label
    rgb(c, 0, 0, 0, .25); c.rectangle(66, 272, 132, 40); c.fill()
    lin(c, 0, 268, 0, 306, [(0, (246, 236, 212)), (1, (226, 212, 180))]); c.rectangle(64, 268, 132, 38); c.fill()
    rgb(c, 120, 90, 60); c.set_line_width(1.5); c.rectangle(68, 272, 124, 30); c.stroke()
    im = to_pil(s); d = ImageDraw.Draw(im)
    word = {'eye': 'Oculus', 'heart': 'Cor', 'tooth': 'Dens', 'bone': 'Os', 'empty': 'A.'}[kind]
    d.text((130 * k, 287 * k), word, font=F(FELLI, int(26 * k)), fill=(60, 40, 30, 255), anchor='mm')
    return im
JARS = {k: specimen_jar(k) for k in ('eye', 'heart', 'tooth', 'bone', 'empty')}
MINI = {k: v.resize((72, 92), Image.LANCZOS) for k, v in JARS.items()}

# ---------------------------------------------------------------- the calendar and the room
def draw_calendar(img):
    s, c = surf()
    x, y = CX0, CY0
    rgb(c, 0, 0, 0, .4); c.rectangle(x + 10, y + 14, CW, CH); c.fill()
    lin(c, x, y, x + CW, y + CH, [(0, (226, 186, 96)), (.5, (140, 100, 40)), (1, (226, 186, 100))]); c.rectangle(x, y, CW, CH); c.fill()
    lin(c, 0, y, 0, y + CH, [(0, (116, 22, 32)), (1, (78, 12, 22))]); c.rectangle(x + 14, y + 14, CW - 28, CH - 28); c.fill()
    rgb(c, 226, 186, 96, .6); c.set_line_width(2); c.rectangle(x + 22, y + 22, CW - 44, CH - 44); c.stroke()
    for n in range(1, 25):          # the dark cubby behind each door
        cx, cy = cell(n)
        rgb(c, 26, 10, 12); c.rectangle(cx - CELLW / 2 + 4, cy - CELLH / 2 + 4, CELLW - 8, CELLH - 8); c.fill()
    img.alpha_composite(to_pil(s))
    d = ImageDraw.Draw(img)
    d.text((x + CW / 2, y + 56), "Petunia's Advent", font=F(FELLI, 46), fill=(246, 226, 180, 255), anchor='mm')
def decor(img):
    kc.garland(img, y=330, swags=3, sag=44)
    kc.xmas_tree(img, 100, FLOOR + 8, 520)
    kc.reindeer_skull(img, 965, 470, 1.0)
    draw_calendar(img)
ROOM = make_room(seed=7, portrait=False, jar=False, drape=False, decor=decor)
MOTES = make_motes()

def door(n, k):
    """a closed door, swung open by k (0 shut, 1 fully open), hinged on its left edge"""
    cx, cy = cell(n); w0 = CELLW - 8; h0 = CELLH - 8
    w = max(2, int(w0 * (1 - k)))
    s, c = surf(w0 + 4, h0 + 4)
    lin(c, 0, 0, w, h0, [(0, (176, 52, 60)), (1, (130, 30, 40))]); c.rectangle(2, 2, w, h0); c.fill()
    rgb(c, 226, 186, 96); c.set_line_width(2.5); c.rectangle(4, 4, w - 4, h0 - 4); c.stroke()
    im = to_pil(s)
    if k < 0.5:
        d = ImageDraw.Draw(im); tx = 2 + w / 2
        if n == 24:
            d.text((tx, h0 / 2 - 10), '24', font=F(FELLSC, 34), fill=(250, 228, 170, 255), anchor='mm')
            d.text((tx, h0 / 2 + 22), 'ATTICUS', font=F(FELLSC, 13), fill=(250, 228, 170, 255), anchor='mm')
        else:
            d.text((tx, h0 / 2), str(n), font=F(FELLSC, 36), fill=(250, 228, 170, 255), anchor='mm')
    return im, (int(cx - w0 / 2), int(cy - h0 / 2))

def frame(t):
    f = ROOM.copy(); light(f, t, MOTES)
    opens = OPENS + [(DOOR24, 24, 'empty')]
    for n in range(1, 25):
        t0, kind = next(((a, k) for a, m, k in opens if m == n), (None, None))
        k = 0 if t0 is None else ease((t - t0) / 0.3)
        cx, cy = cell(n)
        if k > 0 and kind and t >= t0 + POP_IN + HOLD + 0.3:       # the jar has gone home into its cubby
            put(f, MINI[kind], cx, cy + 46)
        if k < 1:
            im, pos = door(n, k); f.alpha_composite(im, pos)
    # the jar that's just been opened, held up close
    for t0, n, kind in opens:
        hold = HOLD + (0.9 if kind == 'empty' else 0)
        if t0 + 0.2 <= t < t0 + 0.2 + POP_IN * 2 + hold:
            u = t - t0 - 0.2; cx, cy = cell(n)
            if u < POP_IN: z = ease(u / POP_IN)
            elif u < POP_IN + hold: z = 1.0
            else: z = 1 - ease((u - POP_IN - hold) / POP_IN)
            sc = lerp(0.17, 1.2, z); x = lerp(cx, 540, z); y = lerp(cy + 46, 1080, z)
            dim = Image.new('RGBA', (W, H), (8, 4, 6, int(150 * z))); f.alpha_composite(dim)   # the room drops away while she holds it up
            im = JARS[kind].resize((max(1, int(JW * sc)), max(1, int(JH * sc))), Image.LANCZOS)
            glow = Image.new('RGBA', im.size, (255, 236, 190, 0)); glow.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .5 * z)))
            f.alpha_composite(glow, (int(x - im.width / 2), int(y - im.height)))
            put(f, im, x, y)
    # Atticus, right; Petunia, left
    bob = math.sin(t * 2.3) * 10
    an = 'ghost-atticus-happy'
    if t >= 4.3: an = 'ghost-atticus-surprised'
    if t >= 6.3: an = 'ghost-atticus-curious'
    if t >= 8.2: an = 'ghost-atticus-surprised'
    if t >= 11.0: an = 'ghost-atticus-curious'
    if t >= DOOR24 + 0.5: an = 'ghost-atticus-surprised'
    if t >= 16.6: an = 'ghost-atticus-cross'
    ax, ab = 830, VY - 6 + bob
    put(f, ghost(an, GS), ax, ab, rot=math.sin(t * 1.4) * 2, floor_y=VY + 20)
    pn = 'ghost-petunia-happy'
    if t >= 4.3: pn = 'ghost-petunia-curious'
    if t >= 11.0: pn = 'ghost-petunia-happy'
    if t >= 15.0: pn = 'ghost-petunia-wink'
    px, pb = 250, VY - 30 + math.sin(t * 2.0 + 1) * 10
    put(f, ghost(pn, GS), px, pb, rot=math.sin(t * 1.3) * 2, floor_y=VY + 20)
    if t < 3.8:      # Atticus's chocolate, in gold foil
        d = ImageDraw.Draw(f); d.ellipse((640, 1290, 700, 1350), fill=(214, 170, 70, 255), outline=(110, 80, 30, 255), width=3)
        d.ellipse((652, 1300, 670, 1312), fill=(255, 236, 170, 255))
    BUBS = [(1.0, 3.8, 'A', 'Mine has chocolates.\nWhat does yours have?'),
            (11.0, 13.0, 'A', "What's behind\ntwenty-four?"),
            (15.1, 16.9, 'P', 'Reserved.'),
            (17.1, 18.8, 'A', '...Merry Christmas?')]
    for s0, e, who, txt in BUBS:
        if s0 <= t < e:
            a = min(ease((t - s0) / 0.2), ease((e - t) / 0.2))
            if who == 'A': bubble(f, txt, ax - 60, ab - 560, ax - 160, 990, a, 'A', size=50)
            else: bubble(f, txt, px + 70, pb - 560, px + 120, 1000, a, 'P', size=52)
    plaque(f, ease(t / 0.6) * (1 - ease((t - 3.3) / 0.5)), 'Advent calendars', 'chocolates, or specimens?')
    if t >= 19.2:
        endcard(f, ease((t - 19.2) / 0.6), [("Petunia's Advent", FELLSC, 80, (236, 214, 170), 110), ('twenty-three jars, one reserved', FELLI, 50, (205, 180, 140), 80)])
    return f

def creak(): return sumx(noise(.4, 900, att=.06, rel=.25, seed=9) * .6, sine(230, .4, glide=150, rel=.3) * .25)
def pop(): return sumx(sine(660, .18, rel=.14) * .5, sine(990, .16, rel=.12) * .3)
EVENTS = [(1.0, blip(), .3)] + [(t0, creak(), .6) for t0, _, _ in OPENS] + [(t0 + .2, pop(), .5) for t0, _, _ in OPENS] + \
         [(DOOR24, creak(), .8), (DOOR24 + .2, chime(), .4), (15.1, blip(), .3), (19.2, chime(), .4)]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills': stills('advent', frame, [float(x) for x in sys.argv[2:]]); sys.exit()
    print(render('Petunias Advent - detailed', frame, DUR, EVENTS))
