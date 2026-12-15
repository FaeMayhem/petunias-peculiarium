# Petunia rates old cures (detailed style, 15 Dec). "Old cures", not Victorian: smoke enemas were 18th century.
import sys, math
from hd import *

DUR = 24.5
ROOM = make_room(seed=14, portrait=False)
MOTES = make_motes(seed=10)
GS = 1.3
TIERS = [('S', (210, 60, 60)), ('A', (220, 140, 60)), ('B', (220, 200, 80)), ('C', (120, 180, 90)), ('D', (90, 140, 200)), ('F', (140, 100, 170))]
BX, BY, BW, RH = 90, 330, 900, 92

def board():
    s, c = surf()
    lin(c, BX - 24, BY - 24, BX + BW + 24, BY + 6 * RH + 24, [(0, (200, 160, 80)), (.5, (120, 84, 34)), (1, (210, 170, 90))])
    c.rectangle(BX - 24, BY - 24, BW + 48, 6 * RH + 48); c.fill()
    rgb(c, 30, 24, 22); c.rectangle(BX, BY, BW, 6 * RH); c.fill()
    for i, (lab, col) in enumerate(TIERS):
        y = BY + i * RH
        rgb(c, *col); c.rectangle(BX, y + 3, 120, RH - 6); c.fill()
        rgb(c, 60, 50, 44); c.set_line_width(2); c.move_to(BX, y); c.line_to(BX + BW, y); c.stroke()
    im = to_pil(s); d = ImageDraw.Draw(im)
    for i, (lab, col) in enumerate(TIERS):
        d.text((BX + 60, BY + i * RH + RH / 2), lab, font=F(FELLSC, 64), fill=(24, 18, 16), anchor='mm')
    d.text((W / 2, BY - 70), 'Old cures, ranked', font=F(FELLSC, 58), fill=(236, 214, 170), anchor='mm')
    return im
ROOM.alpha_composite(board())

def icon(kind):
    s, c = surf(260, 260); c.translate(130, 130)
    if kind == 'leeches':
        rgb(c, 160, 200, 190, .35); c.rectangle(-70, -80, 140, 170); c.fill()
        rgb(c, 230, 240, 235, .6); c.set_line_width(4); c.rectangle(-70, -80, 140, 170); c.stroke()
        lin(c, -80, -110, 80, -86, [(0, (170, 130, 70)), (1, (100, 70, 30))]); c.rectangle(-80, -104, 160, 26); c.fill()
        rgb(c, 40, 30, 30)
        for (x, y, a) in ((-24, 58, .15), (18, 4, -.3), (-14, -46, .35)):
            c.save(); c.translate(x, y); c.rotate(a)
            rgb(c, 40, 30, 30); c.move_to(-44, 0); c.curve_to(-30, -16, 30, -18, 44, -2); c.curve_to(30, 14, -30, 16, -44, 0); c.fill()
            rgb(c, 90, 70, 60, .7); c.set_line_width(1.5)
            for k in range(-30, 40, 10): c.move_to(k, -10); c.line_to(k, 10); c.stroke()
            rgb(c, 20, 14, 14); c.arc(-44, 0, 5, 0, 2 * math.pi); c.fill(); c.restore()
    if kind == 'mercury':
        lin(c, -50, 0, 50, 0, [(0, (150, 156, 166)), (.5, (240, 244, 250)), (1, (140, 146, 156))])
        c.move_to(-26, -100); c.line_to(26, -100); c.line_to(26, -60); c.curve_to(70, -40, 70, 0, 66, 90); c.line_to(-66, 90); c.curve_to(-70, 0, -70, -40, -26, -60); c.close_path(); c.fill()
        rgb(c, 236, 226, 200); c.rectangle(-50, -6, 100, 56); c.fill()
        rgb(c, 60, 40, 30); c.select_font_face('Georgia', cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD); c.set_font_size(22); c.move_to(-42, 28); c.show_text('Mercury')
    if kind == 'laudanum':
        lin(c, -40, 0, 40, 0, [(0, (80, 40, 20)), (.5, (150, 80, 40)), (1, (70, 34, 16))])
        c.move_to(-16, -100); c.line_to(16, -100); c.line_to(16, -60); c.line_to(46, -30); c.line_to(46, 100); c.line_to(-46, 100); c.line_to(-46, -30); c.line_to(-16, -60); c.close_path(); c.fill()
        rgb(c, 236, 226, 200); c.rectangle(-38, 0, 76, 60); c.fill()
        rgb(c, 120, 30, 30); c.set_font_size(15); c.select_font_face('Georgia', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.move_to(-34, 26); c.show_text('LAUDANUM')
        rgb(c, 60, 40, 30); c.set_font_size(12); c.move_to(-28, 46); c.show_text('POISON')
        rgb(c, 160, 120, 70); c.rectangle(-18, -112, 36, 14); c.fill()
    if kind == 'belt':
        lin(c, 0, -20, 0, 20, [(0, (90, 60, 34)), (1, (50, 30, 16))]); c.rectangle(-120, -20, 240, 40); c.fill()
        rgb(c, 200, 170, 90); c.set_line_width(5); c.rectangle(-30, -32, 60, 64); c.stroke()
        rgb(c, 190, 120, 60); c.set_line_width(4)
        for i in range(6): c.arc(-60 + i * 24, 0, 10, 0, 2 * math.pi); c.stroke()
        rgb(c, 120, 200, 255); c.set_line_width(3)
        c.move_to(40, -40); c.line_to(54, -64); c.line_to(48, -64); c.line_to(64, -90); c.stroke()
        c.move_to(-60, -40); c.line_to(-74, -66); c.line_to(-68, -66); c.line_to(-84, -92); c.stroke()
    if kind == 'cocaine':
        lin(c, -80, -60, 80, 60, [(0, (240, 226, 196)), (1, (210, 190, 150))]); c.rectangle(-90, -70, 180, 140); c.fill()
        rgb(c, 140, 40, 40); c.set_line_width(4); c.rectangle(-82, -62, 164, 124); c.stroke()
        c.select_font_face('Georgia', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        rgb(c, 120, 30, 30); c.set_font_size(19); c.move_to(-66, -26); c.show_text('COCAINE')
        c.set_font_size(15); c.move_to(-70, 4); c.show_text('TOOTHACHE')
        c.move_to(-48, 28); c.show_text('DROPS')
        rgb(c, 60, 40, 30); c.set_font_size(12); c.move_to(-52, 50); c.show_text('Instantaneous Cure!')
    if kind == 'enema':
        # a pair of bellows, a tin box, a long pipe
        lin(c, -90, -50, -10, 50, [(0, (150, 100, 56)), (1, (90, 56, 26))])
        c.move_to(-110, -40); c.line_to(-30, -14); c.line_to(-30, 14); c.line_to(-110, 40); c.close_path(); c.fill()
        rgb(c, 60, 34, 20); c.set_line_width(3)
        for i in range(4): c.move_to(-100 + i * 18, -36 + i * 7); c.line_to(-100 + i * 18, 36 - i * 7); c.stroke()
        lin(c, -30, -24, 30, 24, [(0, (180, 180, 190)), (1, (110, 110, 120))]); c.rectangle(-30, -26, 56, 52); c.fill()
        rgb(c, 140, 120, 90); c.set_line_width(8); c.move_to(26, 0); c.curve_to(70, 0, 80, 40, 120, 40); c.stroke()
        rgb(c, 200, 200, 210, .6)
        for (x, y, r) in ((40, -40, 12), (56, -62, 16), (34, -78, 10)): c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    return to_pil(s)

CURES = [('leeches', 'Leeches', 'A', 'Still used in\nsurgery today.'),
         ('mercury', 'Mercury', 'F', 'Your teeth\nfall out.'),
         ('laudanum', 'Laudanum', 'C', 'The cough stops.\nSo does Tuesday.'),
         ('belt', 'The electric belt', 'D', 'It tingles.\nThat is all.'),
         ('cocaine', 'Cocaine toothache drops', 'B', 'It does numb\nthe tooth.'),
         ('enema', 'Tobacco smoke enema', 'S', 'For spectacle.')]
ICONS = {k: icon(k) for (k, _, _, _) in CURES}
T0, STEP = 2.6, 2.6
ROWS = {lab: i for i, (lab, _) in enumerate(TIERS)}

def slot(lab, idx):
    used = [c for c in CURES[:idx] if c[2] == lab]
    return BX + 190 + len(used) * 120, BY + ROWS[lab] * RH + RH / 2

def pet(t):
    bob = math.sin(t * 2 + 1) * 8
    i = int((t - T0) // STEP) if t >= T0 else -1
    name = 'ghost-petunia-normal'
    if 0 <= i < 6:
        ph = (t - T0) - i * STEP
        if ph > .4: name = {'A': 'ghost-petunia-happy', 'F': 'ghost-petunia-cross', 'C': 'ghost-petunia-sleepy', 'D': 'ghost-petunia-normal',
                            'B': 'ghost-petunia-curious', 'S': 'ghost-petunia-happy'}[CURES[i][2]]
    if t >= 18.4: name = 'ghost-petunia-normal'
    if t >= 20.6: name = 'ghost-petunia-wink'
    return name, 830, VY + 40 + bob, math.sin(t * 1.3) * 1.5
def att(t):
    if t < 18.0: return None
    bob = math.sin(t * 2.3) * 10; k = ease((t - 18.0) / .9)
    name = 'ghost-atticus-curious' if t < 20.6 else 'ghost-atticus-surprised'
    return name, lerp(-250, 230, k), VY + 40 + bob, math.sin(t * 1.4) * 2

END_T = 22.4
def frame(t):
    f = ROOM.copy(); light(f, t, MOTES)
    # cures already on the board
    for idx, (k, name, lab, line) in enumerate(CURES):
        s = T0 + idx * STEP
        land = s + 2.3
        if t >= land:
            x, y = slot(lab, idx); ic = ICONS[k].resize((88, 88), Image.LANCZOS)
            f.alpha_composite(ic, (int(x - 44), int(y - 44)))
        elif s <= t < land:
            ph = t - s
            if ph < 1.9:
                k2 = ease(ph / .3); sc = .4 + .9 * k2
                ic = ICONS[k].resize((int(260 * sc), int(260 * sc)), Image.LANCZOS)
                cx, cy = 320, 1290
                # a glow card behind it, with the name
                lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
                d.rounded_rectangle([cx - 210, cy - 190, cx + 210, cy + 210], 26, fill=(248, 240, 222, int(235 * k2)), outline=(196, 156, 74, int(255 * k2)), width=5)
                d.text((cx, cy + 170), name, font=F(FELLSC, 34 if len(name) > 18 else 42), fill=(60, 40, 30, int(255 * k2)), anchor='mm')
                f.alpha_composite(lay)
                f.alpha_composite(ic, (int(cx - ic.width / 2), int(cy - 20 - ic.height / 2)))
                if ph > 1.0:   # the tier stamp
                    st = ease((ph - 1.0) / .2); d = ImageDraw.Draw(f)
                    col = dict(TIERS)[lab]
                    d.ellipse([cx + 120, cy - 220, cx + 240, cy - 100], fill=col + (int(255 * st),), outline=(30, 20, 16, int(255 * st)), width=4)
                    d.text((cx + 180, cy - 160), lab, font=F(FELLSC, 80), fill=(24, 18, 16, int(255 * st)), anchor='mm')
            else:
                k3 = ease((ph - 1.9) / .4); x, y = slot(lab, idx)
                sc = lerp(1.3, .4, k3); ic = ICONS[k].resize((int(260 * sc), int(260 * sc)), Image.LANCZOS)
                f.alpha_composite(ic, (int(lerp(320, x, k3) - ic.width / 2), int(lerp(1270, y, k3) - ic.height / 2)))
    a = att(t)
    if a: put(f, ghost(a[0], GS), a[1], a[2], rot=a[3], floor_y=VY + 40)
    pn, px, pb, pr = pet(t)
    put(f, ghost(pn, GS), px, pb, rot=pr, flip=True, floor_y=VY + 40)
    for idx, (k, name, lab, line) in enumerate(CURES):
        s = T0 + idx * STEP
        if s + .4 <= t < s + 2.2:
            al = min(ease((t - s - .4) / .2), ease((s + 2.2 - t) / .2))
            bubble(f, line, px - 40, pb - 640, px - 60, pb - 740, al, 'P', size=50)
    if a:
        if 18.8 <= t < 20.4: bubble(f, 'Petunia, where does\nthe pipe go?', a[1] + 40, a[2] - 540, a[1] + 140, a[2] - 700, min(ease((t - 18.8) / .2), ease((20.4 - t) / .2)), 'A', size=50)
    if 20.6 <= t < 22.2: bubble(f, 'Look it up.', px - 40, pb - 640, px - 60, pb - 740, min(ease((t - 20.6) / .2), ease((22.2 - t) / .2)), 'P', size=50)
    plaque(f, ease(t / 0.6) * (1 - ease((t - 2.3) / 0.5)), 'Petunia rates', 'old cures')
    if t >= END_T:
        endcard(f, ease((t - END_T) / 0.6), [('Petunia rates', FELLSC, 80, (236, 214, 170), 100), ('old cures', FELLSC, 80, (236, 214, 170), 110),
                                             ('(please don’t try these)', FELLI, 50, (205, 180, 140), 80)])
    return f

def stamp(): return sumx(sine(120, .2, rel=.18, glide=80), noise(.06, 2000, rel=.05, seed=12) * .6)
EVENTS = [(T0 + i * STEP, whoosh(), .3) for i in range(6)] + [(T0 + i * STEP + 1.0, stamp(), .7) for i in range(6)] + \
         [(T0 + i * STEP + 2.3, blip(), .3) for i in range(6)] + [(18.0, whoosh(), .3), (END_T, chime(), .4)]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills': stills('cures', frame, [float(x) for x in sys.argv[2:]]); sys.exit()
    print(render('Petunia rates old cures (detailed)', frame, DUR, EVENTS))
