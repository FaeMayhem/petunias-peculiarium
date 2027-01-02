"""A Wunderkammer (2 Jan 2027, Marie: Petunia's room "should be maximalist, and very esoteric and odd. Think witchy, think medical"; wax and anatomical models and specimens; a cabinet of wonders).
Used by tools/private_bake.py and the doctor's rooms. Lengths in metres; furniture faces -y with its back at y = 0.

    cabinet()     a tall étagère of carved mahogany, its shelves cut up into niches of every size, and what stands in them
    crocodile()   the stuffed crocodile every wonder-room hung from its ceiling
    print_(k)     the pictures: zodiac man, wound man, the hand, the eye, the moon's month, the heart in flower, the tail-eater, the two skeletons
    jar(), head_wax(), phrenology(), hand_wax(), nautilus(), coral(), ostrich(), tusk(), monkey-sized oddities
"""
import os, math, random
import numpy as np
from roombake import *                     # noqa
_gt, _tx = gen_textures, {}
def gen_textures():                                                           # once is enough: it paints every scan again each time it is asked
    if not _tx: _tx.update(_gt())
    return _tx
import props_medium as PM
import props_glass as GL
import props_china as CH
import props_hearth as H
import props_cosy as PC
import papers as PA
from PIL import Image, ImageDraw, ImageFilter
rod, place, ico = PM.rod, PM.place, PM.ico; PI = math.pi
INK, RED, OCH, BLU, PAP = '#2b1c18', '#8e2a22', '#b08236', '#2f4a63', '#cdbb90'

def _png(s, name, seed=1):
    a = s.array(); g = np.random.default_rng(seed); a = np.clip(a * (1 + g.normal(0, .035, a.shape[:2])[..., None]), 0, 1); return PM.put(PM.old(Image.fromarray((a * 255).astype(np.uint8)), seed), name)

def _txt(path, words, size=44):
    im = Image.open(path).convert('RGB'); d = ImageDraw.Draw(im); w, h = im.size
    for (t, x, y, k, st) in words: d.text((x * w, y * h), t, font=GL.FELL(st, int(k * h)), fill=(44, 28, 24), anchor='mm')
    im.save(path); return path

def _man(c, arms=1, k=1.):
    """a plain woodcut man, standing, arms out: outline and a little shading"""
    P = [(.0, .3), (.045, .25), (.13, .235), (.3, .22 + .04 * arms), (.305, .19 + .04 * arms), (.14, .175), (.095, .06), (.105, -.04), (.095, -.2), (.075, -.4), (.1, -.43), (.03, -.43), (.035, -.22), (.0, -.06)]
    c.move_to(0, .265); [c.line_to(x * k, y * k) for x, y in P[1:]]; [c.line_to(-x * k, y * k) for x, y in P[::-1][1:-1]]; c.close_path(); PA.fill(c, '#c9a57c'); c.move_to(0, .265); [c.line_to(x * k, y * k) for x, y in P[1:]]; [c.line_to(-x * k, y * k) for x, y in P[::-1][1:-1]]; c.close_path(); PA.line(c, INK, .006)
    c.save(); c.scale(.05, .063); c.arc(0, 5.15, 1, 0, 2 * PI); c.restore(); PA.fill(c, '#c9a57c'); c.save(); c.scale(.05, .063); c.arc(0, 5.15, 1, 0, 2 * PI); c.restore(); PA.line(c, INK, .006)
    for sx in (-1, 1): c.arc(sx * .018, .333, .004, 0, 2 * PI); PA.fill(c, INK); c.move_to(sx * .05, .17); c.curve_to(sx * .03, .15, sx * .01, .15, 0, .16); PA.line(c, INK, .003)
    c.move_to(-.014, .302); c.line_to(.014, .302); PA.line(c, INK, .004); c.rectangle(-.04, -.075, .08, .06); PA.fill(c, '#a98b66')

def print_(k):
    """(path, width, height) of picture k"""
    W, Ht = .34, .46; s = PA.Sheet(PAP, W / Ht, 1); X = W / Ht; n = 'wk%d' % k; C = X / 2
    rect = lambda a, col, w: (s.c.rectangle(a, a, X - 2 * a, 1 - 2 * a), PA.line(s.c, col, w)); rect(.03, INK, .007); rect(.045, INK, .003); ZD = '♈♉♊♋♌♍♎♏♐♑♒♓'
    if k == 0:                                                              # the zodiac man: which sign rules which part
        s.put(lambda c: (c.scale(1.02, 1.02), _man(c)), C, .5); Q = [(0, .84), (-.05, .735), (.2, .735), (0, .67), (-.07, .62), (.07, .57), (.0, .52), (0, .45), (.055, .36), (-.055, .28), (.055, .19), (-.055, .1)]
        for i, (x, y) in enumerate(Q): s.put(lambda c: (PA.star(c, 0, 0, .034, 8, RED if i % 2 else BLU, .6)), C + x, y)
        p = _png(s, n, k + 3); W_ = [(ZD[i], (C + x) / X, 1 - y, .034) for i, (x, y) in enumerate(Q)]; im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im); w, h = im.size; from PIL import ImageFont; f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(.036 * h)); [d.text((x * w, y * h), t + '\ufe0e', font=f, fill=(240, 226, 190), anchor='mm') for t, x, y, _ in W_]; im.save(p); return _txt(p, [('Homo signorum', .5, .945, .034, 'i')]), W, Ht
    if k == 1:                                                              # the wound man
        s.put(lambda c: _man(c), C, .48); R = random.Random(4)
        for x, y, a, L in ((-.16, .86, -.9, .2), (.17, .78, .6, .2), (.2, .55, 1.2, .22), (-.2, .58, -1.3, .22), (-.13, .4, -1.0, .2), (.12, .32, .9, .2), (.06, .16, .5, .18), (-.09, .18, -.6, .18), (.03, .98 - .1, .1, .1)):
            def w_(c): c.rotate(PI / 2 - a if False else a); c.move_to(0, 0); c.line_to(0, -L * .72); PA.line(c, INK, .006); c.move_to(-.012, -L * .68); c.line_to(0, -L * .82); c.line_to(.012, -L * .68); PA.fill(c, '#6d6a66'); c.move_to(0, 0); [c.line_to(sg * .016, .02 * j) or c.move_to(0, .02 * j - .004) for j in (0, 1) for sg in (-1, 1)]; PA.line(c, RED, .004); c.arc(0, -L * .84, .011, 0, 2 * PI); PA.fill(c, RED)
            s.put(w_, C + x, y)
        return _txt(_png(s, n, k + 3), [('The Wounds, & their Cures', .5, .935, .032, 'i')]), W, Ht
    if k == 2:                                                              # the hand, mapped
        def hand(c, g=0):
            def sh(): c.move_to(-.13, -.33); c.line_to(-.15, -.05); c.curve_to(-.17, .05, -.17, .2, -.155, .27); c.curve_to(-.14, .3, -.11, .3, -.105, .26); c.line_to(-.085, .08); c.line_to(-.075, .36); c.curve_to(-.06, .4, -.025, .4, -.02, .36); c.line_to(-.01, .09); c.line_to(.015, .38); c.curve_to(.03, .42, .065, .41, .066, .37); c.line_to(.062, .08); c.line_to(.095, .3); c.curve_to(.11, .33, .145, .32, .143, .28); c.line_to(.125, -.02); c.curve_to(.16, .04, .2, .09, .23, .1); c.curve_to(.26, .1, .27, .07, .25, .04); c.curve_to(.19, -.06, .17, -.15, .12, -.33); c.close_path()
            sh(); PA.fill(c, '#cfae84'); sh(); PA.line(c, INK, .007)
            for P in ([(.13, -.04), (.04, -.02), (.02, -.2), (.06, -.3)], [(.12, .0), (0, .03), (-.08, -.03), (-.14, -.06)], [(-.14, .03), (-.06, .0), (.02, .03), (.07, .06)], [(0, -.3), (-.01, -.15), (0, 0), (.01, .06)]): c.move_to(*P[0]); c.curve_to(*P[1], *P[2], *P[3]); PA.line(c, RED, .005)
        s.put(hand, C, .47); p = _png(s, n, k + 3); im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im); w, h = im.size; from PIL import ImageFont; f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(.045 * h)); [d.text(((C + x) / X * w, (1 - y) * h), t, font=f, fill=(47, 74, 99), anchor='mm') for t, x, y in (('♃', .1, .57), ('♄', .035, .6), ('☉', -.045, .6), ('☿', -.125, .57), ('♀', .1, .35), ('☽', -.1, .33), ('♂', -.11, .45))]; im.save(p); return _txt(p, [('Your life, as far as it goes', .5, .94, .032, 'i')]), W, Ht
    if k == 3:                                                              # the eye
        for i in range(36): a = i * PI / 18; s.put(lambda c: (c.rotate(a), c.move_to(-.006, .2), c.line_to(0, .34 - .05 * (i % 2)), c.line_to(.006, .2), c.close_path(), PA.fill(c, OCH if i % 2 else RED)), C, .55)
        def eye(c): c.move_to(-.19, 0); c.curve_to(-.09, .13, .09, .13, .19, 0); c.curve_to(.09, -.12, -.09, -.12, -.19, 0); PA.fill(c, '#e4d8b8'); c.move_to(-.19, 0); c.curve_to(-.09, .13, .09, .13, .19, 0); c.curve_to(.09, -.12, -.09, -.12, -.19, 0); PA.line(c, INK, .009); [(c.arc(0, .005, r, 0, 2 * PI), PA.fill(c, q)) for r, q in ((.085, INK), (.078, BLU), (.05, '#5d8496'), (.034, INK))]; c.arc(.014, .022, .011, 0, 2 * PI); PA.fill(c, '#efe6cc'); [(c.move_to(.17 * math.cos(a), .02 + .085 * math.sin(a)), c.line_to(.22 * math.cos(a), .03 + .125 * math.sin(a)), PA.line(c, INK, .005)) for a in np.linspace(.35, PI - .35, 9)]
        s.put(eye, C, .55); return _txt(_png(s, n, k + 3), [('It sees you too', .5, .91, .04, 'i')]), W, Ht
    if k == 4:                                                              # the month of the moon
        for i in range(12):
            a = i * PI / 6; x, y = C + .24 * math.sin(a), .53 + .3 * math.cos(a); ph = i / 12
            def moon(c): c.arc(0, 0, .046, 0, 2 * PI); PA.fill(c, INK); k_ = math.cos(2 * PI * ph); sg = 1 if ph < .5 else -1; c.arc(0, 0, .042, -PI / 2, PI / 2) if sg > 0 else c.arc(0, 0, .042, PI / 2, 3 * PI / 2); c.save(); c.scale(max(.02, abs(k_)), 1); (c.arc_negative if (k_ > 0) else c.arc)(0, 0, .042, PI / 2 if sg > 0 else -PI / 2, -PI / 2 if sg > 0 else PI / 2 - (2 * PI if k_ > 0 else 0)); c.restore(); PA.fill(c, '#e2d6b2')
            s.put(moon, x, y)
        s.put(lambda c: PA.star(c, 0, 0, .13, 16, OCH, .55), C, .53); s.put(lambda c: (c.arc(0, 0, .065, 0, 2 * PI), PA.fill(c, '#d9b25c'), c.arc(0, 0, .065, 0, 2 * PI), PA.line(c, INK, .005), [(c.arc(sx * .022, .012, .006, 0, 2 * PI), PA.fill(c, INK)) for sx in (-1, 1)], c.arc(0, -.008, .026, PI + .4, 2 * PI - .4), PA.line(c, INK, .005)), C, .53); return _txt(_png(s, n, k + 3), [('What to cut, and when', .5, .935, .034, 'i')]), W, Ht
    if k == 5:                                                              # the heart, in flower
        def heart(c):
            c.move_to(0, -.22); c.curve_to(-.2, -.08, -.19, .1, -.07, .13); c.curve_to(-.02, .14, 0, .11, .01, .09); c.curve_to(.06, .15, .18, .12, .16, -.02); c.curve_to(.15, -.1, .08, -.17, 0, -.22); PA.fill(c, '#9c3a30'); c.move_to(0, -.22); c.curve_to(-.2, -.08, -.19, .1, -.07, .13); c.curve_to(-.02, .14, 0, .11, .01, .09); c.curve_to(.06, .15, .18, .12, .16, -.02); c.curve_to(.15, -.1, .08, -.17, 0, -.22); PA.line(c, INK, .008)
            for P in ([(.02, .09), (.0, .0), (.03, -.1), (.0, -.2)], [(.01, .02), (-.05, -.0), (-.1, .02), (-.13, .05)], [(.015, -.04), (.06, -.03), (.1, .0), (.13, .03)], [(.02, -.1), (-.03, -.09), (-.06, -.07), (-.09, -.03)]): c.move_to(*P[0]); c.curve_to(*P[1], *P[2], *P[3]); PA.line(c, BLU, .009)
            for x, w in ((-.05, .03), (.02, .038), (.085, .026)): c.rectangle(x - w / 2, .1, w, .09); PA.fill(c, '#a85a4c'); c.rectangle(x - w / 2, .1, w, .09); PA.line(c, INK, .005)
        s.put(heart, C, .4); [(s.put(lambda c: (c.move_to(0, 0), c.curve_to(b * .3, .07, b, .1, b, .18 + q), PA.line(c, '#4c5f3e', .007), PA.leaf(c, b * .6, .08, .06, .02, .8 if b < 0 else -.8, '#5a6e48'), c.translate(b, .19 + q), PA.flower(c, 0, 0, .045, 6, ('#7d4f84', RED, '#b06a7a')[i % 3], OCH)), C + x, .58)) for i, (x, b, q) in enumerate(((-.05, -.11, .0), (.02, -.01, .07), (.085, .1, .01), (.02, .06, .13), (-.05, -.05, .11)))]; return _txt(_png(s, n, k + 3), [('Cor, in season', .5, .935, .036, 'i')]), W, Ht
    if k == 6:                                                              # the tail-eater, and what it goes round
        for i in range(44): a = .25 + i * (2 * PI - .32) / 44; s.put(lambda c: (c.rotate(-a), c.scale(1, 1), c.arc(0, .235, .034 - .018 * (i / 44) ** 2, 0, 2 * PI), PA.fill(c, '#4f6a4a' if i % 2 else '#7f8a4c'), c.arc(0, .235, .034 - .018 * (i / 44) ** 2, 0, 2 * PI), PA.line(c, INK, .003)), C, .54)
        s.put(lambda c: (c.translate(0, .235), c.move_to(-.05, 0), c.curve_to(-.03, .05, .05, .045, .07, .0), c.curve_to(.05, -.04, -.03, -.045, -.05, 0), PA.fill(c, '#4f6a4a'), c.arc(.02, .014, .008, 0, 2 * PI), PA.fill(c, RED)), C, .54); s.put(lambda c: (c.arc(0, 0, .11, 0, 2 * PI), PA.line(c, INK, .006), c.rectangle(-.078, -.078, .156, .156), PA.line(c, INK, .006), c.move_to(0, .078), c.line_to(.068, -.04), c.line_to(-.068, -.04), c.close_path(), PA.line(c, RED, .006), c.arc(0, .0, .036, 0, 2 * PI), PA.line(c, INK, .006)), C, .54); return _txt(_png(s, n, k + 3), [('I end where I please', .5, .935, .036, 'i')]), W, Ht
    def bones(c):
        ln = lambda a, b, w=.011: (c.move_to(*a), c.line_to(*b), PA.line(c, '#e0d4b0', w)); c.save(); c.scale(.05, .06); c.arc(0, 5.6, 1, 0, 2 * PI); c.restore(); PA.fill(c, '#e0d4b0'); [(c.arc(sx * .019, .335, .012, 0, 2 * PI), PA.fill(c, INK)) for sx in (-1, 1)]; c.rectangle(-.022, .27, .044, .022); PA.fill(c, '#e0d4b0'); ln((0, .27), (0, -.02), .014)
        for j in range(6): c.save(); c.translate(0, .2 - .028 * j); c.scale(1, .32); c.arc(0, 0, .075 - .004 * abs(j - 2), PI, 2 * PI); c.restore(); PA.line(c, '#e0d4b0', .009)
        c.save(); c.scale(1, .6); c.arc(0, -.06, .062, 0, 2 * PI); c.restore(); PA.line(c, '#e0d4b0', .014)
        for sx, e, h_ in ((-1, (-.14, .12), (-.1, .27)), (1, (.15, .1), (.21, -.02))): ln((0, .225), (sx * .085, .22)); ln((sx * .085, .22), e); ln(e, h_)
        for sx, kx in ((-1, -.09), (1, .05)): ln((sx * .045, -.05), (kx, -.22), .014); ln((kx, -.22), (kx + sx * -.02, -.4), .012); ln((kx + sx * -.02, -.4), (kx + sx * .03, -.415))
    s.c.rectangle(.05, .05, X - .1, .9); PA.fill(s.c, '#33231f'); s.put(lambda c: (c.scale(.86, .86), bones(c)), C - .15, .52); s.put(lambda c: (c.scale(-.86, .86), bones(c)), C + .15, .5); p = _png(s, n, k + 3); im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im); w, h = im.size; d.text((w / 2, .925 * h), 'The second waltz', font=GL.FELL('i', int(.038 * h)), fill=(224, 208, 168), anchor='mm'); im.save(p); return p, W, Ht

def framed(k, at, face, frame_m, s=1.):
    """picture k in a frame, hung at `at` on a wall it faces away from: face is (dx, dy)"""
    p, w, h = print_(k); w, h = w * s, h * s; x, y, z = at; dx, dy = face; rz = {(0, -1): 0, (0, 1): PI, (1, 0): PI / 2, (-1, 0): -PI / 2}[face]; o = [box((w + .07, .026, h + .07), (0, .013 * 0, 0), frame_m, .01), box((w + .012, .03, h + .012), (0, 0, 0), mat('mountline', (.42, .3, .12), rough=.4, metal=.5), .002)]; o.append(plane_img(p, w, h, (0, -.0165, 0), (PI / 2, 0, 0), name='picture-wk%d' % k, rough=.6)); return place(o, (x + dx * .016, y + dy * .016, z), rz)

# ------------------------------------------------------------------------------------------------ the creatures and the specimens
def crocodile(a, b, chain_m, L=2.1):
    """stuffed, hung level by chains from the ceiling. a, b: where the two chains meet the ceiling; he looks from a toward b"""
    a, b = Vector(a), Vector(b); d = (b - a); d.z = 0; u = d.normalized(); ang = math.atan2(u.y, u.x); hide = mat('crochide', (.085, .08, .045), rough=.45, tex=gen_textures()['plaster'], scale=5, amt=.6, coat=.35); bel = mat('crocbelly', (.33, .28, .17), rough=.5, tex=gen_textures()['plaster'], scale=6, amt=.35, coat=.3); tooth = mat('croctooth', (.66, .6, .44), rough=.35); eyem = mat('croceye', (.5, .3, .02), rough=.08, coat=1.)
    T = [(-1.1, .008, .008, .02), (-.95, .02, .03, .01), (-.7, .042, .06, .0), (-.45, .07, .08, 0), (-.25, .105, .085, 0), (0, .15, .105, 0), (.2, .155, .105, 0), (.36, .115, .09, .005), (.44, .095, .085, .012), (.52, .105, .075, .012), (.6, .09, .055, .004), (.72, .05, .034, -.006), (.86, .042, .028, -.01), (.93, .03, .018, -.008)]
    X = [t[0] for t in T]; at = lambda x, j: float(np.interp(x, X, [t[j] for t in T]))
    def body(u_, v):
        x = -1.1 + 2.03 * u_; an = v * 2 * PI; w, h, z = at(x, 1), at(x, 2), at(x, 3); sw = .05 * math.sin((x + 1.1) * 2.3) * max(0, -x); bump = .007 * max(0, math.sin(x * 62)) * max(0, math.sin(an)) ** .5 * (1 if math.sin(an) > 0 else 0) * (x < .5); return Vector((x, w * math.cos(an) + sw, z + h * math.sin(an) * (1 if math.sin(an) > 0 else .7) + bump))
    o = [PC._grid('croc', 120, 26, body, hide, uv=lambda p, q: (p * 5, q * 1.4), out=(0, 0, 0))]
    o.append(PC._grid('crocbelly', 60, 8, lambda p, q: body(.12 + .8 * p, .58 + .34 * q) + Vector((0, 0, -.003)), bel, out=(0, 0, -1)))
    for k in range(34):                                                     # the crest: two rows of plates that close to one along the tail
        x = -1.02 + .04 * k; sw = .05 * math.sin((x + 1.1) * 2.3) * max(0, -x); hh = .026 if x < -.3 else .016
        for s in ((-1, 1) if x > -.45 else (0,)): o.append(H.extrude([(-.017, 0), (.014, 0), (-.012, hh)], .006, hide, (x, s * at(x, 1) * .42 + sw, at(x, 3) + at(x, 2) * (.93 if s else 1.) - .003), 'xz', 'scute', .001))
    for s in (-1, 1):
        o += [ico(.02, (.5, s * .05, .088), hide, 2, (1.3, .8, .8)), ico(.0105, (.507, s * .061, .092), eyem, 2), ico(.012, (.9, s * .012, .022), hide, 1)]
        for k in range(13): x = .6 + .025 * k; o.append(GL.turn([(.0042, 0, 1), (.003, .009), (0, .017, 1)], (x, s * at(x, 1) * .97, at(x, 3) - .012), tooth, 6, 1, 'tooth')); o[-1].rotation_euler = (PI, 0, 0) if k % 2 else (0, 0, 0)
        for x0, dr in ((.26, 1), (-.2, -1)):
            P = [(x0, s * .11, .0), (x0 + dr * .02, s * .2, -.03), (x0 + dr * .1, s * .25, -.1), (x0 + dr * .13, s * .255, -.15)]; o.append(CH.tube(CH.smooth(P, 5), [.045, .034, .022], hide, 10, 'leg')); o += [CH.tube([P[-1], (P[-1][0] + .045 * math.cos(q), P[-1][1] + .045 * math.sin(q) * s, P[-1][2] - .022)], [.011, .007, .002], hide, 6, 'toe') for q in (-.7, -.2, .3, .8)]
    zc = a.z - .52; place(o, ((a.x + b.x) / 2, (a.y + b.y) / 2, zc), ang)
    for p, x in ((a, -.42), (b, .33)): q = Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, zc)) + Matrix.Rotation(ang, 3, 'Z') @ Vector((x, 0, .09)); o += [rod(tuple(p), tuple(q), .0042, chain_m, 6), GL.turn([(.03, 0, 1), (.026, -.012), (0, -.02, 1)][::-1], tuple(p), chain_m, 14, 1, 'plate')] + [PM.torus(.011, .0028, tuple(p.lerp(q, t)), chain_m, rot=(PI / 2, 0, (k % 2) * PI / 2), seg=10, minor=5) for k, t in enumerate(np.linspace(.06, .94, 11))]
    return o

def jar(loc, r, h, lid, wood=None, liq=None):
    """a ground-glass specimen jar, its lid tied down; what goes in it is put in by the caller"""
    g = GL.glass_m('clearglass', (.66, .7, .68)); o = [GL.turn([(r * .96, 0, 1), (r, .004), (r, h * .9), (r * .86, h * .95), (r * .9, h, 1)], loc, g, 26, 2, 'jarglass'), GL.turn([(r * .96, h, 1), (r * .98, h + .008), (r * .5, h + .013), (r * .16, h + .02), (r * .2, h + .034), (0, h + .042, 1)], loc, lid, 24, 2, 'jarlid')]
    return o

def phrenology(loc, ang, china, blue):
    """a phrenologist's head in glazed china, mapped in blue"""
    o = [GL.turn([(.075, 0, 1), (.078, .008), (.06, .02), (.046, .05), (.044, .085, 1)], (0, 0, 0), china, 30, 3, 'neck')]; h = ico(.09, (0, .006, .17), china, 4, (.84, 1.05, 1.15))
    for v in h.data.vertices:
        p = v.co; q = p.normalized()
        if q.y < 0: p.y -= .018 * math.exp(-((q.x / .13) ** 2 + ((q.z + .12) / .17) ** 2)); p.y += .01 * sum(math.exp(-(((q.x - s * .36) / .16) ** 2 + ((q.z - .06) / .11) ** 2)) for s in (-1, 1)); p.y -= .007 * math.exp(-((q.x / .2) ** 2 + ((q.z + .42) / .07) ** 2)); p.y -= .008 * math.exp(-((q.x / .25) ** 2 + ((q.z + .72) / .14) ** 2))
    o.append(h); S = lambda a, b: Vector((.0768 * math.cos(b) * math.sin(a), .006 - .0955 * math.cos(b) * math.cos(a), .17 + .1048 * math.sin(b)))
    for b in (.35, .7, 1.05): o.append(CH.tube([tuple(S(a, b)) for a in np.linspace(-2.9, 2.9, 40)], [.0011] * 3, blue, 4, 'line'))
    for a in np.linspace(-2.6, 2.6, 9): o.append(CH.tube([tuple(S(a, b)) for b in np.linspace(.35, 1.4, 10)], [.0011] * 3, blue, 4, 'line'))
    o += [ico(.016, (s * .079, .012, .162), china, 2, (.45, .9, 1.3)) for s in (-1, 1)]; return place(o, loc, ang)

def head_wax(loc, ang, wax_m, red, vein, bone, eye_w, iris, stand, s=1.):
    """an anatomist's wax head: one side whole and asleep, the other laid open to the muscle, the eye and the teeth"""
    o = [GL.turn([(.085, 0, 1), (.088, .01), (.07, .016), (.03, .028), (.026, .05, 1)], (0, 0, 0), stand, 30, 2, 'foot'), GL.turn([(.05, .045, 1), (.052, .06), (.045, .1), (.047, .13, 1)], (0, .008, 0), wax_m, 24, 3, 'neck')]; H_ = []
    for m, side in ((wax_m, 1), (red, -1)):
        h = ico(.092, (0, 0, .215), m, 4, (.82, 1.03, 1.16)); H_.append(h)
        for v in h.data.vertices:
            p = v.co; q = p.normalized()
            if q.y < 0: p.y -= .019 * math.exp(-((q.x / .13) ** 2 + ((q.z + .12) / .17) ** 2)); p.y += .009 * sum(math.exp(-(((q.x - c * .36) / .17) ** 2 + ((q.z - .05) / .12) ** 2)) for c in (-1, 1)); p.y -= .007 * math.exp(-((q.x / .2) ** 2 + ((q.z + .42) / .07) ** 2)); p.y -= .009 * math.exp(-((q.x / .25) ** 2 + ((q.z + .72) / .14) ** 2))
            if side < 0: a = math.atan2(q.z, -q.y); k = .0022 * math.sin(a * 34 + q.x * 7) - .0035; p += q * k
        bm = bmesh.new(); bm.from_mesh(h.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x * side < -.001 * 1], context='FACES'); bm.to_mesh(h.data); bm.free(); o.append(h)
    o += [ico(.0155, (-.031, -.079, .221), eye_w, 3), ico(.008, (-.032, -.0915, .221), iris, 2, (1, .5, 1)), ico(.004, (-.0323, -.0948, .221), mat('pupil', (.005, .005, .005), rough=.1), 1)] + [CH.tube([(.017, -.0875, .223), (.031, -.0885, .2175), (.046, -.077, .222)], [.0016] * 3, mat('lash', (.05, .03, .02), rough=.7), 5, 'lash')]
    o += [box((.0062, .006, .0085), (-.006 - .0068 * k, -.0935 + .00085 * k * k * .7, .172 + sg * .0049), bone, .0012, rot=(0, 0, -.12 * k)) for k in range(6) for sg in (-1, 1)] + [CH.tube(CH.smooth([(-.05, -.02, .29), (-.066, -.03, .25), (-.07, -.035, .2), (-.055, -.05, .165)], 5), [.0022, .0018, .0012], vein, 5, 'vein'), CH.tube(CH.smooth([(-.066, -.03, .25), (-.06, -.055, .255), (-.045, -.072, .262)], 5), [.0016, .0012, .0008], vein, 5, 'vein'), CH.tube([(.0, -.0945 + .01 * abs(t) * 3 if False else -.05, .31) for t in (0,)] * 2, [.001] * 3, vein, 4, 'x')][:-1]
    o += [ico(.017, (.074, .008, .205), wax_m, 2, (.42, .9, 1.35)), CH.tube(CH.smooth([(-.018, -.03, .13), (-.02, -.03, .1), (-.028, -.022, .06)], 4), [.007, .006, .006], red, 8, 'neckcord')]; return [q for q in PM.place(o, loc, ang)] if s == 1 else [q for q in PM.place([(setattr(q, 'matrix_world', Matrix.Scale(s, 4) @ q.matrix_world) or q) for q in (bpy.context.view_layer.update() or o)], loc, ang)]

def nautilus(loc, ang, pearl, band, metal):
    """a nautilus shell mounted as a cup"""
    def f(u, v):
        a = u * 2 * PI * 1.35; r = .012 * math.exp(.19 * a * 1.15); w = r * .62; t = v * 2 * PI; return Vector((w * .8 * math.sin(t), (r + w * math.cos(t)) * math.cos(a) * 1., (r + w * math.cos(t)) * math.sin(a) + .145))
    o = [PC._grid('nautilus', 60, 16, f, pearl, uv=lambda u, v: (u * 6, v), out=(0, 0, 0)), GL.turn([(.045, 0, 1), (.048, .006), (.016, .016), (.011, .04), (.02, .06), (.03, .08, 1)], (0, 0, 0), metal, 24, 3, 'foot')] + [CH.tube([tuple(f(.3 + .6 * k / 8, .25 + .02 * s)) for k in range(9)], [.0035] * 3, metal, 6, 'strap') for s in (-1, 1)]; return place(o, loc, ang)

def coral(loc, m, h=.2, seed=1):
    r = random.Random(seed); o = []
    def grow(p, d, L, w, n):
        q = p + d * L; o.append(CH.tube([tuple(p), tuple((p + q) / 2 + Vector((r.uniform(-.1, .1) * L, r.uniform(-.1, .1) * L, 0))), tuple(q)], [w, w * .85, w * .75], m, 7, 'coral'))
        if n: [grow(q, (d + Vector((r.uniform(-.8, .8), r.uniform(-.35, .35), r.uniform(.1, .6)))).normalized(), L * r.uniform(.66, .84), w * .72, n - 1) for _ in range(2)]
    [grow(Vector(loc), Vector((r.uniform(-.5, .5), r.uniform(-.2, .2), 1)).normalized(), h * .34, h * .05, 3) for _ in range(2)]; return o

def hand_wax(loc, ang, m, cut, stand):
    """a wax hand, standing at the wrist, palm out; something is the matter with it"""
    o = [GL.turn([(.05, 0, 1), (.052, .01), (.036, .018, 1), (0, .018, 1)], (0, 0, 0), stand, 26, 2, 'foot'), GL.turn([(.026, .016, 1), (.025, .05), (.028, .075, 1)], (0, 0, 0), m, 18, 3, 'wrist'), ico(.036, (0, 0, .105), m, 3, (1.0, .42, 1.15))]
    for k, (x, a, L) in enumerate(((-.026, .16, .062), (-.009, .05, .076), (.009, -.04, .078), (.026, -.14, .066))): P = [(x, 0, .13), (x - math.sin(a) * L * .5, -.004, .13 + L * .55), (x - math.sin(a) * L, -.018 - .006 * k, .13 + L)]; o.append(CH.tube(CH.smooth(P, 5), [.0092, .0084, .0058], m, 9, 'finger'))
    o.append(CH.tube(CH.smooth([(.026, -.004, .085), (.046, -.012, .11), (.05, -.02, .145)], 5), [.012, .0095, .0065], m, 9, 'thumb')); rn = random.Random(3); o += [ico(rn.uniform(.0025, .006), (rn.uniform(-.022, .022), -.0145, .085 + rn.uniform(0, .04)), cut, 1) for _ in range(9)]; return place(o, loc, ang)

# ------------------------------------------------------------------------------------------------ the cabinet
def cabinet(M, at, ang, w=1.62, h=2.42, d=.42):
    """M: the room's materials {wood, carve, brass, bone, silver, iron, velvet, wax, flame, black}. Returns {key: pieces}"""
    wood, carve, brass, bone = M['wood'], M['carve'], M['brass'], M['bone']; G = {'wonders': []}; C = G['wonders']; add = lambda k, *o: G.setdefault(k, []).extend([q for q in o if q])
    V_ = [(-w / 2, 0), (w / 2, 0)]; C += [box((w, .018, h - .1), (0, -.012, h / 2), M['back'], 0), box((w + .04, d + .03, .1), (0, -d / 2, .05), wood, .012), box((w + .12, d + .08, .05), (0, -d / 2 - .01, h - .02), carve, .018), box((w + .06, d + .05, .035), (0, -d / 2 - .005, h - .06), wood, .01), H.extrude([(-.7, 0), (.7, 0), (.6, .06), (.42, .07), (.34, .15), (.2, .16), (.12, .25), (0, .3), (-.12, .25), (-.2, .16), (-.34, .15), (-.42, .07), (-.6, .06)], .04, carve, (0, -d + .02, h), 'xz', 'crest', .01)]
    zs = [.1, .62, 1.06, 1.44, 1.84, h - .08]; cols = [[-.28, .28], [-.42, .1, .46], [-.5, -.16, .2, .52], [-.34, .3], [-.5, -.12, .24, .5]]
    for q in (-1, 1): C += [box((.03, d, h - .1), (q * (w / 2 - .015), -d / 2, h / 2), wood, .004), GL.turn([(.022, .1, 1), (.03, .14), (.018, .2), (.026, .5), (.016, .62), (.024, .9), (.015, 1.06), (.023, 1.3), (.015, 1.44), (.022, 1.7), (.015, 1.84), (.024, h - .12), (.028, h - .08, 1)], (q * (w / 2 - .012), -d - .002, 0), carve, 14, 2, 'column')]
    for k, z in enumerate(zs[1:-1]): C.append(box((w - .05, d - .01, .022), (0, -d / 2, z), wood, .005))
    for (z0, z1), cs in zip(zip(zs, zs[1:]), cols):
        X = [-w / 2 + .03] + cs + [w / 2 - .03]; C += [box((.016, d - .03, z1 - z0 - .02), (x, -d / 2 + .005, (z0 + z1) / 2), wood, .003) for x in cs]
        for a, b in zip(X, X[1:]):                                          # a little arch over every niche
            r = (b - a) / 2 - .008; n = 9; P = [(a + .008, z1 - .011)] + [((a + b) / 2 - r * math.cos(PI * t / n), z1 - .011 - .05 * (1 - math.sin(PI * t / n)) - .0) for t in range(n + 1)] + [(b - .008, z1 - .011)]; C.append(H.extrude(P, .012, carve, (0, -d + .012, 0), 'xz', 'arch', .002))
    F = lambda a, b, z, y=-.2, t=.5: (a + (b - a) * t, y, z + .012); W = w / 2 - .03; import props_lab as PL, props_anatomy as AN, props_vault as VA; lidm = mat('pewterlid', (.3, .3, .31), metal=.6, rough=.4); lean_ = M['lean']
    # the bottom: a dragon's egg of a stone, a great tusk's root, books; then niche by niche, left to right
    o = ico(.14, F(-W, -.28, zs[0] + .15, -.21), mat('agate', (.22, .1, .09), rough=.25, tex=gen_textures()['marble'] if 'marble' in gen_textures() else gen_textures()['plaster'], scale=5, amt=.8, coat=.8), 3, (1, .8, 1.1)); add('egg', o, PM.torus(.08, .012, F(-W, -.28, zs[0] + .012, -.21), brass, seg=30, minor=8))
    add('skulls', *PM.skull(F(-.28, .28, zs[0], -.24, .3), .15, 1.02), *PM.skull(F(-.28, .28, zs[0], -.17, .72), -.25, .96)); add('phrenology', *phrenology(F(.28, W, zs[0], -.22, .34), -.1, mat('glazehead', (.66, .63, .55), rough=.12, coat=.9), mat('glazeblue', (.04, .09, .26), rough=.2, coat=.6)))
    jars = {'heart': (*F(-W, -.42, zs[1], -.2, .5), 0.), 'eyes': (*F(-.42, .1, zs[1], -.2, .22), 0.), 'kidneys': (*F(-.42, .1, zs[1], -.2, .78), 0.), 'tongue': (*F(.1, .46, zs[1], -.2, .5), 0.)}; org = PL.organs(jars, .082, .27, lean_)
    for k, (x, y, z, _) in jars.items(): add('jar' + k if False else 'wetjars', *jar((x, y, z), .084, .29, lidm), *org[k])
    add('waxhead', *head_wax(F(.46, W, zs[1], -.21), .0, M['wax'], mat('waxmuscle', (.4, .06, .04), rough=.35, coat=.5), mat('waxvein', (.06, .09, .28), rough=.3), bone, mat('glasseye', (.75, .72, .66), rough=.05, coat=1.), mat('glassiris', (.06, .16, .1), rough=.05, coat=1.), M['black']))
    add('shells', *nautilus(F(-W, -.5, zs[2], -.2), .5, mat('nacre', (.55, .44, .36), rough=.18, coat=.9, tex=gen_textures()['woodv'], scale=7, amt=.3), None, brass)); add('owl', *[q for q in PM.owl(F(-.5, -.16, zs[2], -.19), .2, M['bark'])] if False else coral(F(-.5, -.16, zs[2] - .004, -.2), mat('redcoral', (.4, .03, .025), rough=.35, coat=.4), .28, 3)); G['coral'] = G.pop('owl')
    add('waxhand', *hand_wax(F(-.16, .2, zs[2], -.21), .1, M['wax'], mat('waxsore', (.42, .03, .03), rough=.25, coat=.7), M['black'])); add('ostrich', GL.turn([(.0, .1, 1), (.045, .108), (.064, .15), (.066, .18), (.05, .225), (.022, .25), (0, .254, 1)], F(.2, .52, zs[2], -.2), mat('eggshell', (.62, .56, .42), rough=.35, coat=.3), 30, 4, 'egg'), GL.turn([(.05, 0, 1), (.053, .006), (.014, .02), (.01, .06), (.03, .09), (.047, .112, 1)], F(.2, .52, zs[2], -.2), brass, 24, 3, 'mount')); add('meteorites', *[ico(s_, tuple(Vector(F(.52, W, zs[2], y_, t_)) + Vector((0, 0, s_ * .7))), mat('meteorite', (.045, .035, .03), rough=.45, metal=.4, tex=gen_textures()['plaster'], scale=7, amt=.6), 3, (1.1, 1, .8), .5, k) for k, (s_, y_, t_) in enumerate(((.05, -.15, .4), (.036, -.28, .7), (.028, -.3, .25)))])
    add('mandrakes', *mandrake(F(-W, -.34, zs[3], -.2, .36), .24, M['bark'], 2), *mandrake(F(-W, -.34, zs[3], -.22, .78), .19, M['bark'], 5)); ob = PM.owl((0, 0, 0), 0, M['bark']); ob = ob if isinstance(ob, list) else [ob]; bpy.context.view_layer.update(); [setattr(q, 'matrix_world', Matrix.Scale(.66, 4) @ q.matrix_world) for q in ob]; add('owl', *place(ob, F(-.34, .3, zs[3], -.19, .4), .15)); add('crystal', *PM.crystal_ball(F(.3, W, zs[3], -.21), brass, .085))
    add('chalice', PM.chalice(F(-W, -.5, zs[4], -.2), M['silver'])); add('kapala', *PM.skull(F(-.5, -.12, zs[4], -.2), .1, .78)); cv = PM.censer(F(-.12, .24, zs[4], -.2), brass, M['black']); add('censer', *(cv if isinstance(cv, list) else [cv])); add('lungs', *PL.organs({'lungs': (*F(.24, .5, zs[4], -.2), 0.)}, .085, .3, lean_)['lungs'], *jar(F(.24, .5, zs[4], -.2), .09, .3, lidm)); add('nest', *[CH.tube([(F(.5, W, zs[4], -.2)[0] + (.07 - .004 * k) * math.cos(a), -.2 + (.07 - .004 * k) * math.sin(a), zs[4] + .014 + .006 * k) for a in np.linspace(0, 2 * PI, 14) + k], [.006] * 3, M['bark'], 5, 'twig') for k in range(7)], *[ico(.016, (F(.5, W, zs[4])[0] + .024 * math.cos(a), -.2 + .024 * math.sin(a), zs[4] + .05), mat('blueegg', (.2, .38, .38), rough=.4), 2, (1, 1, 1.25)) for a in (.3, 2.4, 4.5)])
    ck = mat('corkm', (.42, .28, .15), rough=.9); rn = random.Random(7); LQ = [GL.liquid_m('liq-wk%d' % k, a, b) for k, (a, b) in enumerate((((.2, .04, .35), (.55, .3, .8)), ((.05, .3, .08), (.3, .75, .35)), ((.5, .25, .03), (.9, .62, .2)), ((.02, .1, .35), (.3, .5, .9)), ((.35, .02, .03), (.75, .1, .1))))]
    for k, (a, b, zi, y, t) in enumerate(((-W, -.5, 4, -.09, .78), (-.5, -.12, 4, -.1, .2), (-.5, -.12, 4, -.13, .82), (-.12, .24, 4, -.1, .84), (.5, W, 4, -.11, .22), (-.34, .3, 3, -.1, .8), (-.34, .3, 3, -.14, .91), (.3, W, 3, -.1, .2), (.3, W, 3, -.13, .84), (-W, -.5, 2, -.1, .22), (-.5, -.16, 2, -.1, .84), (-.16, .2, 2, -.12, .16), (.2, .52, 2, -.1, .84), (-.28, .28, 0, -.1, .5), (-.28, .28, 0, -.09, .62), (.28, W, 0, -.1, .14))): add('phials', *VA.phial(('tall', 'round', 'squat')[k % 3], F(a, b, zs[zi], y, t), LQ[k % 5], ck, None, rn.uniform(-.4, .4)))
    bk = [mat('wkbook%d' % k, c, rough=.6) for k, c in enumerate(((.12, .02, .03), (.03, .06, .05), (.09, .06, .03), (.03, .03, .07)))]; pe = mat('pageedge', (.6, .52, .36), rough=.9)
    for k in range(4): z = zs[0] + .012 + .034 * k; add('books', box((.19 - .012 * k, .25 - .01 * k, .034), F(.28, W, 0, -.22, .78)[:2] + (z + .017,), bk[k], .004, rot=(0, 0, .1 * (k % 3) - .1)), box((.18 - .012 * k, .252 - .01 * k, .026), F(.28, W, 0, -.226, .775)[:2] + (z + .017,), pe, .001, rot=(0, 0, .1 * (k % 3) - .1)))
    for k in list(G): place(G[k], at, ang)
    return G

def mandrake(loc, h, m, seed):
    """a root that is trying to be a person"""
    r = random.Random(seed); x, y, z = loc; T = lambda P, R_: CH.tube(CH.smooth([(x + a, y + b, z + c) for a, b, c in P], 5), R_, m, 9, 'root'); k = h / .24
    return [T([(0, 0, .235 * k), (.004, 0, .2 * k), (-.004, 0, .15 * k), (0, 0, .1 * k)], [.014 * k, .03 * k, .026 * k]), ico(.022 * k, (x, y, z + .225 * k), m, 2, (1, .9, 1.15), .2, seed)] + [T([(s * .012, 0, .11 * k), (s * .03, -.004, .07 * k), (s * (.022 + r.uniform(0, .02)), .004, .035 * k), (s * .04, -.002, .0)], [.019 * k, .012 * k, .004]) for s in (-1, 1)] + [T([(s * .02, 0, .185 * k), (s * .05, -.008, .165 * k), (s * .06, -.02, .13 * k + r.uniform(0, .05)), (s * .055, -.035, .11 * k + r.uniform(0, .08))], [.01 * k, .007 * k, .002]) for s in (-1, 1)] + [T([(0, 0, .24 * k), (a * .02, 0, .265 * k), (a * .05, r.uniform(-.02, .02), .285 * k)], [.004, .003, .001]) for a in (-1, -.3, .5, 1.1)]
