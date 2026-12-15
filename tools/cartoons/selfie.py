# Atticus tries modern things, No. 2: the selfie (detailed style, 15 Dec)
import sys, math
from hd import *

DUR = 18.5
ROOM = make_room(seed=8)
MOTES = make_motes(seed=6)
GS = 1.45
HAT = Image.open(G + 'atticus-hat.png').convert('RGBA')
SCR_W, SCR_H = 528, 968
BLUR = ROOM.crop((120, 500, 120 + 760, 500 + 1394)).resize((SCR_W, SCR_H)).filter(ImageFilter.GaussianBlur(6))

def screen(t):
    s = BLUR.copy()
    d = ImageDraw.Draw(s)
    if t < 9.3:
        # live camera: Atticus barely there
        g = ghost('ghost-atticus-curious' if t < 5 else 'ghost-atticus-surprised', .95)
        g = g.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * .16)))
        s.alpha_composite(g, (SCR_W // 2 - g.width // 2, 300))
        a = .6 + .4 * math.sin(t * 6)
        for i in range(0, 300, 24):   # dashed face box
            d.line([(124 + i, 330), (124 + i + 12, 330)], fill=(255, 220, 90, int(255 * a)), width=4)
            d.line([(124 + i, 630), (124 + i + 12, 630)], fill=(255, 220, 90, int(255 * a)), width=4)
            d.line([(124, 330 + i), (124, 330 + i + 12)], fill=(255, 220, 90, int(255 * a)), width=4)
            d.line([(424, 330 + i), (424, 330 + i + 12)], fill=(255, 220, 90, int(255 * a)), width=4)
        d.rounded_rectangle([60, 676, SCR_W - 60, 750], 30, fill=(20, 20, 24, 200))
        d.text((SCR_W / 2, 712), 'No face detected', font=F(FELL, 46), fill=(255, 210, 90), anchor='mm')
        d.ellipse([SCR_W / 2 - 46, SCR_H - 140, SCR_W / 2 + 46, SCR_H - 48], outline=(255, 255, 255), width=6)
        d.ellipse([SCR_W / 2 - 34, SCR_H - 128, SCR_W / 2 + 34, SCR_H - 60], fill=(255, 255, 255))
    else:
        # the photo: only the hat came out
        k = ease((t - 9.3) / .5)
        hat = HAT.resize((int(HAT.width * .95), int(HAT.height * .95)))
        s.alpha_composite(hat, (SCR_W // 2 - hat.width // 2, 300))
        d.rounded_rectangle([90, 30, SCR_W - 90, 86], 26, fill=(20, 20, 24, 200))
        d.text((SCR_W / 2, 58), 'Photo saved', font=F(FELL, 40), fill=(255, 255, 255, int(255 * k)), anchor='mm')
        if t >= 13.9:
            banner(s, 'Posted', 120, ease((t - 13.9) / .3), sub='1 like: Petunia')
    return s

def att(t):
    bob = math.sin(t * 2.3) * 10
    name = 'ghost-atticus-curious'
    if t >= 5.0: name = 'ghost-atticus-surprised'
    if t >= 7.6: name = 'ghost-atticus-cross'
    if t >= 9.0 and t < 9.8: name = 'ghost-atticus-surprised'
    if t >= 10.4: name = 'ghost-atticus-sleepy'
    if t >= 13.0: name = 'ghost-atticus-tip-happy' if t >= 14.4 else 'ghost-atticus-happy'
    return name, 300, VY - 10 + bob, math.sin(t * 1.4) * 2
def pet(t):
    bob = math.sin(t * 2 + 1) * 10
    name = 'ghost-petunia-happy'
    if t >= 7.2: name = 'ghost-petunia-wink'
    if t >= 9.0: name = 'ghost-petunia-surprised'
    if t >= 10.2: name = 'ghost-petunia-curious'
    if t >= 12.6: name = 'ghost-petunia-happy'
    return name, 800, VY - 110 + bob, math.sin(t * 1.3) * 2

BUBS = [(2.4, 4.6, 'P', 'Hold it out and look\nat the little window.'),
        (5.2, 7.2, 'A', 'It says I have\nno face.'),
        (7.4, 9.0, 'P', 'Try the flash.'),
        (10.6, 12.6, 'A', "...That's my\ngood side."),
        (12.8, 14.2, 'P', 'Post it.')]
END_T = 16.2

def frame(t):
    f = ROOM.copy(); light(f, t, MOTES)
    an, ax, ab, ar = att(t); pn, px, pb, pr = pet(t)
    put(f, ghost(pn, GS), px, pb, rot=pr, flip=True, floor_y=VY + 20)
    put(f, ghost(an, GS), ax, ab, rot=ar, floor_y=VY + 20)
    small_phone(f, ax + 150, ab - 240, rot=-10)
    ph_a = ease((t - 3.2) / .4) * (1 - ease((t - 15.6) / .4))
    if ph_a > 0:
        show_phone(f, screen(t), 790, 560, scale=.58, a=ph_a)
    if 9.0 <= t < 9.5:   # the flash
        k = 1 - abs(t - 9.15) / .35
        f.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 250, int(255 * max(0, min(1, k))))))
    for s, e, who, txt in BUBS:
        if s <= t < e:
            a = min(ease((t - s) / 0.2), ease((e - t) / 0.2))
            up = ph_a > .2
            if who == 'A': bubble(f, txt, ax + 40, ab - 560, 300 if up else ax + 60, 700 if up else ab - 740, a, 'A')
            else: bubble(f, txt, px - 230 if up else px - 50, pb - 520 if up else pb - 640, 300 if up else px - 60, 700 if up else pb - 820, a, 'P')
    plaque(f, ease(t / 0.6) * (1 - ease((t - 2.2) / 0.5)), 'Atticus tries modern things', 'No. 2: the selfie')
    if t >= END_T:
        endcard(f, ease((t - END_T) / 0.6), [('Atticus tries', FELLSC, 80, (236, 214, 170), 100), ('modern things', FELLSC, 80, (236, 214, 170), 110),
                                             ('No. 2: the selfie', FELLI, 54, (205, 180, 140), 80)])
    return f

def shutter(): return sumx(noise(.05, 6000, rel=.04, seed=2), noise(.06, 3000, rel=.05, seed=3) * .6)
EVENTS = [(3.2, blip(), .5), (5.0, sine(330, .25, rel=.2), .4), (9.0, shutter(), .9), (9.05, whoosh(), .3), (13.9, chime(), .5), (14.4, sine(660, .2, rel=.15), .3), (END_T, chime(), .4)]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills': stills('selfie', frame, [float(x) for x in sys.argv[2:]]); sys.exit()
    print(render('Atticus tries modern things No2 - the selfie (detailed)', frame, DUR, EVENTS))
