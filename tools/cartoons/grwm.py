# Get ready with Petunia: night shift edition (detailed style, 15 Dec)
import sys, math
from hd import *

DUR = 25.0
ROOM = make_room(seed=13)
MOTES = make_motes(seed=9)
GS = 1.45
CW, CH, OX, OY = 900, 720, 234, 60     # item canvas; the 432 x 510 sticker sits at (OX, OY) inside it

def item_layer(k):
    s, c = surf(CW, CH); c.translate(OX, OY)
    if k == 'corset':
        lin(c, 0, 380, 0, 432, [(0, (110, 20, 34)), (.5, (150, 30, 46)), (1, (90, 16, 28))])
        c.move_to(118, 384); c.curve_to(200, 372, 236, 372, 314, 384); c.line_to(314, 432); c.curve_to(236, 444, 200, 444, 118, 432); c.close_path(); c.fill()
        rgb(c, 40, 10, 14); c.set_line_width(2.5)
        for x in (140, 170, 262, 292): c.move_to(x, 380); c.line_to(x, 438); c.stroke()
        rgb(c, 240, 230, 210); c.set_line_width(2.2)
        for i in range(4):
            y = 388 + i * 11; c.move_to(202, y); c.line_to(230, y + 9); c.move_to(230, y); c.line_to(202, y + 9); c.stroke()
    if k == 'apron':
        lin(c, 0, 420, 0, 560, [(0, (250, 248, 242)), (1, (226, 220, 206))])
        c.move_to(150, 424); c.line_to(282, 424); c.line_to(300, 556); c.curve_to(216, 570, 216, 570, 132, 556); c.close_path(); c.fill()
        rgb(c, 160, 150, 130); c.set_line_width(2); c.move_to(150, 424); c.line_to(282, 424); c.line_to(300, 556); c.curve_to(216, 570, 216, 570, 132, 556); c.close_path(); c.stroke()
        rgb(c, 200, 190, 170); c.rectangle(186, 486, 60, 34); c.stroke()
        rgb(c, 150, 60, 50, .55); c.save(); c.translate(258, 536); c.scale(1, .6); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore(); c.fill()   # one faint rust smudge
    if k == 'rouge':
        for x in (148, 284):
            rad(c, x, 336, 0, 26, [(0, (230, 70, 90, .75)), (1, (230, 70, 90, 0))]); c.arc(x, 336, 26, 0, 2 * math.pi); c.fill()
    if k == 'saw':
        c.save(); c.translate(100, 420); c.rotate(-.5)
        lin(c, -10, 0, 30, 0, [(0, (120, 80, 40)), (1, (70, 44, 20))]); c.rectangle(-16, -12, 46, 58); c.fill()
        rgb(c, 30, 20, 10); c.arc(7, 10, 8, 0, 2 * math.pi); c.fill()
        lin(c, 0, -170, 40, -170, [(0, (220, 224, 230)), (1, (150, 156, 166))]); c.rectangle(-8, -180, 34, 168); c.fill()
        rgb(c, 120, 124, 132); c.move_to(26, -180)
        for i in range(14): c.line_to(36, -174 + i * 12); c.line_to(26, -168 + i * 12)
        c.fill(); c.restore()
    if k == 'shovel':
        c.save(); c.translate(390, 560); c.rotate(.22)
        lin(c, -6, 0, 6, 0, [(0, (110, 74, 40)), (.5, (160, 116, 66)), (1, (100, 66, 34))]); c.rectangle(-7, -470, 14, 400); c.fill()
        rgb(c, 110, 74, 40); c.set_line_width(8); c.move_to(-22, -470); c.line_to(22, -470); c.stroke()
        lin(c, -40, 0, 40, 0, [(0, (90, 94, 100)), (.5, (170, 176, 186)), (1, (90, 94, 100))])
        c.move_to(-38, -80); c.line_to(38, -80); c.line_to(32, 20); c.curve_to(0, 50, 0, 50, -32, 20); c.close_path(); c.fill()
        rgb(c, 70, 50, 34, .6); c.arc(-8, 6, 10, 0, 2 * math.pi); c.fill()   # graveyard dirt on the blade
        c.restore()
    return to_pil(s)
def lantern_layer(t):
    s, c = surf(CW, CH); c.translate(OX, OY)
    c.save(); c.translate(390, 560); c.rotate(.22); c.translate(0, -470)
    sw = math.sin(t * 3) * .12
    c.rotate(sw)
    rgb(c, 40, 30, 20); c.set_line_width(3); c.move_to(0, 0); c.line_to(0, 24); c.stroke()
    rad(c, 0, 70, 0, 110, [(0, (255, 210, 120, .55)), (1, (255, 210, 120, 0))]); c.arc(0, 70, 110, 0, 2 * math.pi); c.fill()
    rgb(c, 40, 30, 20); c.rectangle(-26, 24, 52, 10); c.fill(); c.rectangle(-26, 104, 52, 10); c.fill()
    rgb(c, 255, 224, 150, .85); c.rectangle(-22, 34, 44, 70); c.fill()
    rgb(c, 40, 30, 20); c.set_line_width(3); c.move_to(-22, 34); c.line_to(-22, 104); c.move_to(22, 34); c.line_to(22, 104); c.stroke()
    fl = 1 + .1 * math.sin(t * 13)
    rgb(c, 255, 250, 220); c.save(); c.translate(0, 70); c.scale(1, 1.6 * fl); c.arc(0, 0, 7, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()
    return to_pil(s)

ITEMS = {k: item_layer(k) for k in ('corset', 'apron', 'rouge', 'saw', 'shovel')}
STEPS = [(2.6, 'corset', 'Step 1: corset (for posture)'), (4.8, 'apron', 'Step 2: apron (wipes clean)'), (7.0, 'rouge', 'Step 3: a little rouge'),
         (9.2, 'saw', 'Step 4: bone saw, just in case'), (11.4, 'shovel', 'Step 5: shovel'), (13.6, 'lantern', 'Step 6: lantern')]

def sparkles(f, x, y, k):
    if k <= 0 or k >= 1: return
    d = ImageDraw.Draw(f); r = random.Random(int(x))
    for i in range(10):
        a = r.uniform(0, 2 * math.pi); dist = 40 + 140 * k; px, py = x + math.cos(a) * dist, y + math.sin(a) * dist
        s = 14 * (1 - k) + 3
        d.polygon([(px, py - s), (px + s / 4, py - s / 4), (px + s, py), (px + s / 4, py + s / 4), (px, py + s), (px - s / 4, py + s / 4), (px - s, py), (px - s / 4, py - s / 4)], fill=(255, 240, 190, int(255 * (1 - k))))

def pet(t):
    bob = math.sin(t * 2 + 1) * 8
    x = 540 if t < 15.4 else lerp(540, 660, ease((t - 15.4) / .8))
    name = 'ghost-petunia-normal'
    if t >= 2.6: name = 'ghost-petunia-happy'
    if 9.2 <= t < 11.4: name = 'ghost-petunia-normal'
    if t >= 16.0: name = 'ghost-petunia-normal'
    if t >= 17.5: name = 'ghost-petunia-happy'
    if t >= 20.4: name = 'ghost-petunia-wink'
    return name, x, VY - 110 + bob, math.sin(t * 1.3) * 1.5
def att(t):
    if t < 15.4: return None
    bob = math.sin(t * 2.3) * 10; k = ease((t - 15.4) / 1.0)
    name = 'ghost-atticus-curious'
    if t >= 19.2: name = 'ghost-atticus-surprised'
    if t >= 20.4: name = 'ghost-atticus-cross'
    return name, lerp(-250, 220, k), VY - 10 + bob, math.sin(t * 1.4) * 2

BUBS = [(16.0, 17.3, 'A', 'Where are you going?'), (17.5, 19.0, 'P', 'The cemetery.\nI have a date.'),
        (19.2, 20.2, 'A', 'With whom?'), (20.4, 22.4, 'P', "I'll know him when\nI dig him up.")]
END_T = 22.8

def frame(t):
    f = ROOM.copy(); light(f, t, MOTES)
    a = att(t)
    if a: put(f, ghost(a[0], GS), a[1], a[2], rot=a[3], floor_y=VY + 20)
    pn, px, pb, pr = pet(t)
    g = ghost(pn, GS)
    # what she has on so far, drawn in the sticker's own space then scaled with her
    lay = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    base = Image.open(G + pn + '.png').convert('RGBA')
    shown = [k for (s, k, _) in STEPS if t >= s + .3]
    order = ['shovel', 'apron', 'corset', 'rouge', 'saw']
    behind = 'shovel' in shown
    if behind: lay.alpha_composite(ITEMS['shovel'])
    lay.alpha_composite(base, (OX, OY))
    for k in order[1:]:
        if k in shown: lay.alpha_composite(ITEMS[k])
    if 'lantern' in shown: lay.alpha_composite(lantern_layer(t))
    lay = lay.resize((int(CW * GS), int(CH * GS)), Image.LANCZOS)
    # aura + shadow from the ghost helper, then her dressed layer on top
    put(f, g, px, pb, rot=pr, floor_y=VY + 20, alpha=.0001)
    aura = g.copy(); aura.putalpha(g.getchannel('A').point(lambda v: int(v * .5)))
    put(f, aura, px, pb, rot=pr)
    if pr: lay = lay.rotate(pr, resample=Image.BICUBIC, center=(OX * GS + 216 * GS, OY * GS + 510 * GS))
    f.alpha_composite(lay, (int(px - (OX + 216) * GS), int(pb - (OY + 510) * GS)))
    for s, k, txt in STEPS:
        if s <= t < s + 2.1:
            caption(f, txt, min(ease((t - s) / .2), ease((s + 2.1 - t) / .2)), y=1560, size=54)
        sparkles(f, px + (220 if k in ('shovel', 'lantern') else -140 if k == 'saw' else 0), pb - 200, (t - s - .3) / .7)
    for s, e, who, txt in BUBS:
        if s <= t < e:
            al = min(ease((t - s) / 0.2), ease((e - t) / 0.2))
            if who == 'A': bubble(f, txt, a[1] + 40, a[2] - 600, a[1] + 80, a[2] - 780, al, 'A')
            else: bubble(f, txt, px - 40, pb - 660, px - 40, pb - 860, al, 'P')
    plaque(f, ease(t / 0.6) * (1 - ease((t - 2.3) / 0.5)), 'Get ready with Petunia', 'night shift edition')
    if t >= END_T:
        endcard(f, ease((t - END_T) / 0.6), [('Get ready', FELLSC, 80, (236, 214, 170), 100), ('with Petunia', FELLSC, 80, (236, 214, 170), 110),
                                             ('night shift edition', FELLI, 54, (205, 180, 140), 80)])
    return f

def pop(): return sumx(sine(1600, .15, rel=.12), sine(2400, .12, rel=.1) * .5)
EVENTS = [(s + .3, pop(), .4) for (s, _, _) in STEPS] + [(15.4, whoosh(), .3), (END_T, chime(), .4)]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills': stills('grwm', frame, [float(x) for x in sys.argv[2:]]); sys.exit()
    print(render('Get ready with Petunia - night shift edition (detailed)', frame, DUR, EVENTS))
