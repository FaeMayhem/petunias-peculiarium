# Atticus tries modern things, No. 1: the robot vacuum (detailed style, 15 Dec)
import sys, math
from hd import *

DUR = 21.0
ROOM = make_room(seed=7)
MOTES = make_motes()
GS = 1.45

def make_vac(led, brush_a):
    s, c = surf(440, 170)
    # shadow
    c.save(); c.translate(220, 150); c.scale(1, .18); rad(c, 0, 0, 10, 210, [(0, (0, 0, 0, .55)), (1, (0, 0, 0, 0))]); c.arc(0, 0, 210, 0, 2 * math.pi); c.fill(); c.restore()
    # body side
    lin(c, 0, 60, 0, 140, [(0, (54, 54, 62)), (1, (22, 22, 26))]); c.rectangle(30, 70, 380, 56); c.fill()
    c.save(); c.translate(220, 126); c.scale(1, .16); c.arc(0, 0, 190, 0, math.pi); c.restore(); c.fill()
    # silver bumper band
    lin(c, 0, 82, 0, 100, [(0, (210, 214, 222)), (.5, (130, 134, 146)), (1, (200, 204, 214))]); c.rectangle(30, 84, 380, 16); c.fill()
    # top
    c.save(); c.translate(220, 72); c.scale(1, .2)
    rad(c, -40, -60, 20, 220, [(0, (96, 96, 108)), (1, (38, 38, 44))]); c.arc(0, 0, 190, 0, 2 * math.pi); c.fill()
    rgb(c, 140, 140, 156, .6); c.set_line_width(10); c.arc(0, 0, 90, 0, 2 * math.pi); c.stroke()
    c.restore()
    # LED
    col = (110, 240, 140) if led else (40, 90, 50)
    if led:
        rad(c, 220, 66, 0, 26, [(0, (120, 255, 150, .7)), (1, (120, 255, 150, 0))]); c.arc(220, 66, 26, 0, 2 * math.pi); c.fill()
    rgb(c, *col); c.save(); c.translate(220, 66); c.scale(1, .45); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore(); c.fill()
    # spinning side brush at the front-left
    c.save(); c.translate(50, 132); c.scale(1, .3)
    rgb(c, 80, 80, 90); c.set_line_width(3)
    for k in range(3):
        a = brush_a + k * 2 * math.pi / 3; c.move_to(0, 0); c.line_to(math.cos(a) * 46, math.sin(a) * 46); c.stroke()
    c.restore()
    return to_pil(s)
VACS = {}
def vac_img(led, t):
    k = (led, int(t * 12) % 6)
    if k not in VACS: VACS[k] = make_vac(led, k[1] * math.pi / 9)
    return VACS[k]

def vac_x(t):
    if t < 1.4: return 880
    if t < 4.8: return lerp(880, 215, ease((t - 1.4) / 3.4))
    if t < 5.2: return 215
    if t < 7.4: return lerp(215, 420, ease((t - 5.2) / 2.2))
    if t < 15.4: return 420 + math.sin((t - 7.4) * 1.6) * 45
    if t < 16.4: return 420
    return lerp(420, -320, ease((t - 16.4) / 4.2))
def att(t):
    bob = math.sin(t * 2.3) * 10
    name = 'ghost-atticus-normal'; x = 300; b = VY - 6 + bob; a = 1.0; rot = math.sin(t * 1.4) * 2; sq = math.sin(t * 2.3) * .015
    if t >= 1.7: name = 'ghost-atticus-curious'
    if 3.3 <= t < 5.2:
        name = 'ghost-atticus-surprised'
        if 3.4 <= t < 4.6: a = 0.55
    if t >= 5.2:
        name = 'ghost-atticus-surprised'
        k = ease((t - 5.4) / 1.8); x = lerp(300, 420, k); b = lerp(VY - 6, VY - 300, k) + bob
    if t >= 8.6: name = 'ghost-atticus-cross'
    if t >= 11.0: name = 'ghost-atticus-surprised'
    if t >= 13.2: name = 'ghost-atticus-sleepy'
    if t >= 15.6:
        k = ease((t - 15.6) / 0.8); b = lerp(VY - 300, VY + 2, k) + bob * (1 - k); name = 'ghost-atticus-curious'
        if 16.2 <= t < 16.5: sq = .06    # lands on Gerald with a little squash
    if t >= 16.4:
        name = 'ghost-atticus-tip-happy' if t >= 17.0 else 'ghost-atticus-happy'
        x = vac_x(t) + 10; b = VY + 2 + math.sin(t * 9) * 3; rot = math.sin(t * 3) * 3
    return name, x, b, a, rot, sq
def pet(t):
    if t < 8.4: return None
    bob = math.sin(t * 2.0 + 1) * 10
    k = ease((t - 8.4) / 1.0); x = lerp(1400, 800, k)
    name = 'ghost-petunia-happy'
    if t >= 11.0: name = 'ghost-petunia-curious'
    if t >= 13.2: name = 'ghost-petunia-wink'
    if t >= 16.4: name = 'ghost-petunia-happy'
    return name, x, VY - 120 + bob, math.sin(t * 1.3) * 2

BUBS = [(1.9, 3.4, 'A', 'Petunia. There is a beetle\nthe size of a hatbox.'),
        (4.2, 6.2, 'A', 'It went straight\nthrough me.'),
        (6.5, 8.5, 'A', "It's following me."),
        (9.0, 11.0, 'P', "That's Gerald.\nHe eats the dust."),
        (11.2, 13.2, 'A', 'Petunia.\nI am mostly dust.'),
        (13.4, 15.4, 'P', 'Then stay\noff the floor.'),
        (16.9, 19.0, 'A', '...I like Gerald.')]
END_T = 19.4

def frame(t):
    f = ROOM.copy(); light(f, t, MOTES)
    vx = vac_x(t)
    led = not (t < 1.2 or (1.2 <= t < 1.6 and int(t * 10) % 2 == 0))
    hop = math.sin((t - 4.8) / 0.4 * math.pi) * 16 if 4.8 <= t < 5.2 else 0
    an, ax, ab, aa, ar, sq = att(t); p = pet(t)
    if p: put(f, ghost(p[0], GS), p[1], p[2], rot=p[3], flip=True, floor_y=VY + 20)
    put(f, ghost(an, GS), ax, ab, rot=ar, alpha=aa, squash=sq, floor_y=VY + 20)
    f.alpha_composite(vac_img(led, t), (int(vx - 220), int(VY - 150 - hop)))
    if t >= 15.9: put(f, ghost(an, GS), ax, ab, rot=ar, squash=sq)
    for s, e, who, txt in BUBS:
        if s <= t < e:
            a = min(ease((t - s) / 0.2), ease((e - t) / 0.2))
            if who == 'A': bubble(f, txt, ax + 50, ab - 600, ax + 80, ab - 770, a, 'A')
            else: bubble(f, txt, p[1] - 60, p[2] - 700, p[1] - 60, p[2] - 870, a, 'P')
    plaque(f, ease(t / 0.6) * (1 - ease((t - 2.2) / 0.5)), 'Atticus tries modern things', 'No. 1: the robot vacuum')
    if t >= END_T:
        endcard(f, ease((t - END_T) / 0.6), [('Atticus tries', FELLSC, 80, (236, 214, 170), 100), ('modern things', FELLSC, 80, (236, 214, 170), 110),
                                             ('No. 1: the robot vacuum', FELLI, 54, (205, 180, 140), 80)])
    return f

EVENTS = [(1.2, chime(), .5), (1.45, blip(), .4), (1.6, blip(), .4)] + [(t, noise(.9, 900, att=.2, rel=.3, seed=int(t)), .25) for t in (1.6, 2.5, 3.4, 5.3, 6.2, 7.6, 8.5, 9.4, 16.4, 17.3, 18.2)] + \
         [(4.8, bonk(), .8), (3.5, whoosh(), .35), (5.4, whoosh(), .4), (16.2, bonk(), .4), (17.0, chime(), .35), (END_T, chime(), .4)]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills': stills('vac', frame, [float(x) for x in sys.argv[2:]]); sys.exit()
    print(render('Atticus tries modern things No1 - robot vacuum', frame, DUR, EVENTS))
