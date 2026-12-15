# Petunia tries modern things, No. 1: the smartwatch (detailed style, 15 Dec)
import sys, math
from hd import *

DUR = 21.5
ROOM = make_room(seed=12)
MOTES = make_motes(seed=8)
GS = 1.45
PX, AXX = 330, 790

def watch_face(state, t):
    R = 250
    s, c = surf(2 * R + 40, 2 * R + 40); c.translate(R + 20, R + 20)
    rgb(c, 0, 0, 0, .45); c.arc(8, 12, R, 0, 2 * math.pi); c.fill()
    lin(c, -R, -R, R, R, [(0, (220, 190, 120)), (.5, (140, 100, 44)), (1, (230, 200, 130))]); c.arc(0, 0, R, 0, 2 * math.pi); c.fill()
    rgb(c, 12, 12, 16); c.arc(0, 0, R - 26, 0, 2 * math.pi); c.fill()
    im = to_pil(s); d = ImageDraw.Draw(im); cx = cy = R + 20
    if state == 'measure':
        beat = 1 + .12 * max(0, math.sin(t * 7))
        hs = 60 * beat
        d.text((cx, cy - 60), '♥', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(110 * beat)), fill=(230, 60, 80), anchor='mm')
        d.text((cx, cy + 60), '--  bpm', font=F(FELL, 56), fill=(255, 255, 255), anchor='mm')
        d.text((cx, cy + 130), 'Measuring' + '.' * (1 + int(t * 3) % 3), font=F(FELLI, 40), fill=(180, 180, 190), anchor='mm')
    elif state == 'none':
        d.text((cx, cy - 50), 'No pulse', font=F(FELL, 66), fill=(255, 200, 90), anchor='mm')
        d.text((cx, cy + 30), 'detected', font=F(FELL, 66), fill=(255, 200, 90), anchor='mm')
    elif state == 'call':
        d.text((cx, cy - 80), 'Calling', font=F(FELLI, 46), fill=(180, 180, 190), anchor='mm')
        d.text((cx, cy - 10), 'emergency', font=F(FELL, 56), fill=(255, 255, 255), anchor='mm')
        d.text((cx, cy + 56), 'contact', font=F(FELL, 56), fill=(255, 255, 255), anchor='mm')
        k = int(t * 3) % 3
        for i in range(3): d.ellipse([cx - 50 + i * 40, cy + 120, cx - 34 + i * 40, cy + 136], fill=(120, 230, 140) if i == k else (60, 90, 70))
    return im

def band(f, x, b, scale, beat=0.0):
    """the watch, worn as a band around her middle"""
    s, c = surf(420, 160)
    lin(c, 0, 0, 0, 160, [(0, (60, 36, 24)), (.5, (96, 60, 36)), (1, (50, 30, 20))])
    c.move_to(10, 70); c.curve_to(140, 92, 280, 92, 410, 70); c.line_to(410, 110); c.curve_to(280, 132, 140, 132, 10, 110); c.close_path(); c.fill()
    rgb(c, 200, 170, 100, .6); c.set_line_width(2)
    for xx in range(40, 400, 40): c.arc(xx, 92 + 10 * math.sin(xx / 410 * math.pi), 3, 0, 2 * math.pi); c.fill()
    lin(c, 150, 30, 270, 150, [(0, (230, 200, 130)), (1, (130, 96, 40))]); c.arc(210, 92, 62, 0, 2 * math.pi); c.fill()
    rgb(c, 14, 14, 18); c.arc(210, 92, 50, 0, 2 * math.pi); c.fill()
    rgb(c, 230, 60, 80, .9); c.save(); c.translate(210, 92); c.scale(1 + beat * .15, 1 + beat * .15)
    c.move_to(0, 16); c.curve_to(-30, -4, -18, -26, 0, -12); c.curve_to(18, -26, 30, -4, 0, 16); c.fill(); c.restore()
    im = to_pil(s).resize((int(420 * scale), int(160 * scale)), Image.LANCZOS)
    f.alpha_composite(im, (int(x - im.width / 2), int(b - im.height / 2)))

def pet(t):
    bob = math.sin(t * 2 + 1) * 10
    name = 'ghost-petunia-happy'
    if t >= 5.2: name = 'ghost-petunia-curious'
    if t >= 7.0: name = 'ghost-petunia-surprised'
    if t >= 9.0: name = 'ghost-petunia-normal'
    if t >= 13.6: name = 'ghost-petunia-wink'
    if t >= 15.6: name = 'ghost-petunia-normal'
    if t >= 17.4: name = 'ghost-petunia-happy'
    return name, PX, VY - 110 + bob, math.sin(t * 1.3) * 2
def att(t):
    bob = math.sin(t * 2.3) * 10
    name = 'ghost-atticus-normal'
    if t >= 7.0: name = 'ghost-atticus-curious'
    if t >= 11.0: name = 'ghost-atticus-surprised'
    if t >= 12.2: name = 'ghost-atticus-curious'
    if t >= 13.6: name = 'ghost-atticus-cross'
    if t >= 15.6: name = 'ghost-atticus-sleepy'
    if t >= 17.4: name = 'ghost-atticus-cross'
    return name, AXX, VY - 10 + bob, math.sin(t * 1.4) * 2

def state(t):
    if t < 3.4: return None
    if t < 6.8: return 'measure'
    if t < 9.0: return 'none'
    if t < 12.0: return 'call'
    return None

BUBS = [(1.0, 3.2, 'P', 'Atticus, look. It counts\nmy heartbeats.'),
        (9.2, 11.0, 'A', 'Do you want to tell it,\nor shall I?'),
        (12.2, 13.4, 'A', 'Hello?'),
        (13.6, 15.4, 'P', "You're my emergency\ncontact."),
        (15.6, 17.2, 'A', 'Petunia. I am\nalso dead.'),
        (17.4, 19.0, 'P', "Then you'll understand.")]
END_T = 19.4

def frame(t):
    f = ROOM.copy(); light(f, t, MOTES)
    pn, px, pb, pr = pet(t); an, ax, ab, ar = att(t)
    put(f, ghost(an, GS), ax, ab, rot=ar, flip=True, floor_y=VY + 20)
    put(f, ghost(pn, GS), px, pb, rot=pr, floor_y=VY + 20)
    gh = ghost(pn, GS)
    band(f, px, pb - gh.height * .17, 1.25, beat=max(0, math.sin(t * 7)) if 3.4 <= t < 6.8 else 0)
    # Atticus's phone rings
    if 11.0 <= t < 15.6:
        wig = math.sin(t * 40) * 6 if t < 12.2 else 0
        small_phone(f, ax - 140, ab - 300, rot=wig)
        if t < 12.2:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle([ax - 330, ab - 520, ax + 40, ab - 420], 28, fill=(236, 236, 240, 235))
            d.text((ax - 145, ab - 470), 'Petunia calling', font=F(FELL, 42), fill=(20, 20, 24), anchor='mm')
            f.alpha_composite(lay)
    st = state(t)
    if st:
        a = min(ease((t - 3.4) / .4), ease((12.0 - t) / .4))
        wf = watch_face(st, t); wf = wf.resize((int(wf.width * .86), int(wf.height * .86)), Image.LANCZOS)
        if a < 1: wf.putalpha(wf.getchannel('A').point(lambda v: int(v * a)))
        f.alpha_composite(wf, (int(W / 2 - wf.width / 2), 250))
    for s, e, who, txt in BUBS:
        if s <= t < e:
            a = min(ease((t - s) / 0.2), ease((e - t) / 0.2))
            if who == 'A': bubble(f, txt, ax - 30, ab - 600, ax - 60, ab - 720, a, 'A')
            else: bubble(f, txt, px + 40, pb - 650, px + 60, pb - 830, a, 'P')
    plaque(f, ease(t / 0.6) * (1 - ease((t - 2.6) / 0.5)), 'Petunia tries modern things', 'No. 1: the smartwatch')
    if t >= END_T:
        endcard(f, ease((t - END_T) / 0.6), [('Petunia tries', FELLSC, 80, (236, 214, 170), 100), ('modern things', FELLSC, 80, (236, 214, 170), 110),
                                             ('No. 1: the smartwatch', FELLI, 54, (205, 180, 140), 80)])
    return f

def ring(): return sumx(sine(1000, .18, rel=.05), sine(1250, .18, rel=.05) * .7)
EVENTS = [(3.4, blip(), .4)] + [(3.6 + i * .5, sine(90, .12, rel=.1), .3) for i in range(6)] + [(7.0, sine(440, .5, rel=.4, glide=330), .4), (9.0, blip(), .4), (9.4, blip(), .4)] + \
         [(11.0 + i * .4, ring(), .45) for i in range(3)] + [(END_T, chime(), .4)]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills': stills('watch', frame, [float(x) for x in sys.argv[2:]]); sys.exit()
    print(render('Petunia tries modern things No1 - the smartwatch (detailed)', frame, DUR, EVENTS))
