"""What is in the dining room (1 Jan 2027): made for tools/dining_bake.py. Peacock and palm, as Marie asked (28 Dec): "maximalist Victorian, but right for a dining room". Lengths in metres."""
import os, math, random
import numpy as np
from roombake import *                     # noqa
import props_medium as PM
import props_glass as GL
import props_china as CH
import props_hearth as H
import props_cosy as PC
import papers as PA
import rugs as RU
from PIL import Image, ImageDraw, ImageFilter
rod, place = PM.rod, PM.place; PI = math.pi
INK, TEAL, SEA, MOSS, GOLD, PALE = '#10262c', '#16454c', '#2a6f70', '#4d7a4a', '#b08a3e', '#d8c48a'

def _save(s, name, age=.05):
    a = s.array(); g = np.random.default_rng(len(name)); a = a * (1 + g.normal(0, age, a.shape[:2])[..., None] * .6); p = os.path.join(TEX, 'din-%s.png' % name); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p); return p

def feather(c, k=1., eye=True):
    """one feather of a peacock's train: a gold shaft, barbs that close over one another, and the eye"""
    for i in range(34):
        t = i / 33; y = -.46 + t * .5; L = (.03 + .15 * math.sin(PI * min(1, t * .8 + .06))) ; up = .09 + .07 * t
        for sx in (-1, 1): c.move_to(0, y); c.curve_to(sx * L * .4, y + up * .25, sx * L * .85, y + up * .6, sx * L, y + up); PA.line(c, (MOSS, '#6b8a48', SEA, GOLD)[i % 4], .0052, .9)
    c.move_to(0, -.5); c.line_to(0, .0); PA.line(c, PALE, .0062)
    if eye:
        for (q, col) in ((1.12, '#6b8a48'), (1., GOLD), (.86, '#5d8f6a'), (.66, '#1f7d86'), (.44, '#14255c')): c.save(); c.translate(0, .07); c.scale(q, q); c.move_to(0, -.1); c.curve_to(.115, -.06, .105, .09, 0, .1); c.curve_to(-.105, .09, -.115, -.06, 0, -.1); c.restore(); PA.fill(c, col)
        c.move_to(0, .03); c.curve_to(.03, .045, .034, .09, .0, .082); c.curve_to(-.034, .09, -.03, .045, 0, .03); PA.fill(c, '#0a0f2c')

def paper():
    """the wall: feathers in pairs springing from gilt palmettes on deep ink blue, with a fine leaf behind"""
    s = PA.Sheet(INK, 1, 1); PA.ground(s, '#173238', 'leaf', 1.1)
    def spray(c):
        for a, k in ((-.52, .8), (.52, .8), (0, 1.)): c.save(); c.rotate(a); c.translate(0, .36 * k); c.scale(k * .86, k * .86); feather(c); c.restore()
        PA.fan(c, 0, -.13, .2, 7, 1.25, GOLD, INK, .17); PA.scroll(c, -.15, -.1, .07, 0, 1.2, GOLD, .009, .004, 1); PA.scroll(c, .15, -.1, .07, PI, 1.2, GOLD, .009, .004, -1); c.arc(0, -.15, .02, 0, 2 * PI); PA.fill(c, PALE)
    for x, y in ((.25, .19), (.75, .69)): s.put(spray, x, y, 0, .8)
    return _save(s, 'paper')

def frieze():
    """above the rail: gilt palm fronds crossing, on teal"""
    s = PA.Sheet(TEAL, 1, .42); PA.ground(s, '#1d535a', 'pin', .9)
    def frond(c):
        for i in range(17): t = i / 16; x = -.42 + .84 * t; L = .035 + .12 * math.sin(PI * (t * .86 + .1)); y = .1 * math.sin(PI * t) - .05; [PA.leaf(c, x, y, L, L * .2, sg * (1.15 - .5 * t), GOLD if i % 2 else '#c9a659', None, .1) for sg in (-1, 1)]
        c.move_to(-.44, -.06); c.curve_to(-.15, .1, .15, .1, .44, -.05); PA.line(c, PALE, .006)
    s.put(frond, .25, .2, .12, .74); s.put(frond, .75, .2, -.12, .74, True)
    s.put(lambda c: PA.fan(c, 0, -.1, .22, 9, 1.35, '#c9a659', TEAL, .15), .5, .18); s.put(lambda c: PA.fan(c, 0, -.1, .22, 9, 1.35, '#c9a659', TEAL, .15), 0, .18)
    for y in (.012, .408): s.c.rectangle(0, y - .006, 1, .012); PA.fill(s.c, GOLD)
    return _save(s, 'frieze')

def ceiling():
    """pressed tin, painted ivory and rubbed with gold: fans in squares"""
    s = PA.Sheet('#a2977a', 1, 1)
    for x in (0, .5):
        for y in (0, .5):
            s.put(lambda c: (c.rectangle(-.245, -.245, .49, .49), PA.line(c, '#857a5e', .012), c.rectangle(-.225, -.225, .45, .45), PA.line(c, '#b9ae90', .006), [(c.save(), c.rotate(k * PI / 2), c.translate(0, .0), PA.fan(c, 0, .03, .17, 7, 1.0, '#b6ab8c' if k % 2 else '#948a6c', '#857a5e', .17), c.restore()) for k in range(4)], c.arc(0, 0, .035, 0, 2 * PI), PA.fill(c, GOLD)), x + .25, y + .25)
    return _save(s, 'ceiling', .03)

def rug(w, l):
    """the carpet: a great double fan of feathers on ink, palms round the edge"""
    s = RU.Rug(w, l, INK); s.rim(.05, GOLD, .014); s.box(.08, TEAL); s.round(.19, .21, lambda c, i: (PA.fan(c, 0, -.07, .16, 7, 1.2, '#b08a3e' if i % 2 else '#5d8f6a', TEAL, .17)), lambda c: PA.flower(c, 0, 0, .085, 8, GOLD, INK)); s.box(.31, GOLD); s.box(.325, '#142e35')
    for i in range(int(w * 3.2)):
        for j in range(int(l * 3.2)): x, y = (i + .5 + (j % 2) / 2) / 3.2 - w / 2, (j + .5) / 3.2 - l / 2; (abs(x) < w / 2 - .42 and abs(y) < l / 2 - .42) and s.at(lambda c: PA.fan(c, 0, -.04, .09, 5, 1.1, '#1f4a50', '#142e35', .2), x, y)
    for sg in (0, PI):
        for k in range(9): a = (k - 4) * .33; s.at(lambda c: (c.translate(0, .62), c.scale(1.02, 1.02), feather(c)), 0, 0, a + sg, min(w, l) * .36)
    s.at(lambda c: RU.medallion(c, .26, (GOLD, INK, '#1f7d86', GOLD, '#14255c'), 14), 0, 0); s.fringe(PALE); return _save(s, 'rug', .08)

# ------------------------------------------------------------------------------------------------ the bird
def wing_png():
    """a folded wing: small barred coverts at the shoulder, longer ones behind, the rust-coloured quills below"""
    im = Image.new('RGB', (1024, 384), (96, 72, 48)); d = ImageDraw.Draw(im); rn = random.Random(8)
    for k in range(9):                                                      # the quills
        y = 384 - k * 17; c = (128 - k * 5 + rn.randint(-5, 5), 70 - k * 2, 36); d.polygon([(200 + k * 14, y - 30), (1024, y - 16), (1024, y + 4), (200 + k * 14, y + 6)], fill=c, outline=(52, 28, 16))
    for r_ in range(24, -1, -1):                                            # the coverts, laid like slates from the back forward
        L = 46 + r_ * 2.2; x = r_ * 31 - 20
        for q in range(12):
            y = q * 27 + (r_ % 2) * 13 - 8
            if y > 250 - r_ * 1.5 and r_ > 9: continue
            b = rn.randint(-8, 8); d.ellipse((x, y, x + L, y + 34), fill=(150 + b - r_ * 2, 128 + b - r_ * 2, 96 + b - r_), outline=(62, 48, 36)); [d.arc((x + L * .2, y + 3, x + L * f, y + 31), -70, 70, fill=(58, 46, 36), width=4) for f in (.55, .78)]
    return PM.put(im.filter(ImageFilter.GaussianBlur(.8)), 'peawing')

def peacock(at, ang, perch_h):
    """a peacock, stuffed, on the corner of a pedestal: body, neck and crest turned over the shoulder, and the train falling to the floor. Faces -y; the train runs back (+y) and down"""
    T = gen_textures(); blue = mat('peablue', (.012, .05, .2), rough=.35, sheen=.5, coat=.35, tex=T['nap'], scale=14, amt=.5); green = mat('peagreen', (.03, .16, .07), rough=.4, sheen=.5, coat=.3, tex=T['nap'], scale=11, amt=.5); wing = imgmat('peawing', wing_png(), rough=.7); leg = mat('pealeg', (.16, .13, .1), rough=.6); white = mat('peawhite', (.7, .68, .6), rough=.7); dark = mat('peadark', (.01, .01, .012), rough=.2, coat=1.); beak = mat('peabeak', (.33, .28, .2), rough=.4)
    z = .2; o = []
    B = CH.smooth([(0, -.13, z + .1), (0, -.06, z + .1), (0, .05, z + .11), (0, .17, z + .12), (0, .27, z + .13)], 7); o.append(CH.tube(B, [float(x) for x in np.interp(np.linspace(0, 1, len(B)), np.linspace(0, 1, 9), [.05, .085, .105, .116, .119, .114, .1, .078, .045])], green, 26, 'body'))
    N = CH.smooth([(0, -.07, z + .12), (0, -.14, z + .2), (.0, -.155, z + .32), (.015, -.13, z + .44), (.035, -.125, z + .53), (.05, -.15, z + .575)], 7); o.append(CH.tube(N, [.085, .07, .046, .034, .029, .027], blue, 18, 'neck'))
    h = Vector((.055, -.168, z + .585)); d = Vector((.35, -.94, -.06)).normalized(); o.append(PM.ico(.033, tuple(h), blue, 3, (.9, 1.15, .95))); tip = h + d * .078; o.append(rod(tuple(h + d * .026), tuple(tip), .0115, beak, 9, .002)); sd = Vector((-d.y, d.x, 0)).normalized()
    for s in (-1, 1): e = h + d * .012 + sd * s * .0275; o += [PM.ico(.0125, tuple(e), white, 2, (.6, 1.2, .9)), PM.ico(.0062, tuple(e + sd * s * .0055 + d * .003), dark, 2)]
    for k in range(11): a = (k - 5) * .15; p0 = h + Vector((0, .0, .028)); q = p0 + Vector((sd.x * math.sin(a) * .07, sd.y * math.sin(a) * .07 + .012, .078 * math.cos(a) + .004)); o += [rod(tuple(p0), tuple(q), .0011, dark, 4), PM.ico(.0072, tuple(q), blue, 1, (1, .6, 1.3))]
    for s in (-1, 1):
        def wg(u, v, s=s):                                                  # the folded wing: round at the shoulder, lying on the side of the bird, drawn out to a point over the train
            y = -.085 + .4 * v; h = .135 * math.sqrt(max(0., 1 - (1 - min(1, v / .28)) ** 2)) * (1 - .8 * max(0, v - .35) / .65) + .004; zz = .172 - .01 * v - h * u; R = .121 * (1 - .28 * max(0, (y - .05) / .26)); dz = zz - .108; return Vector((s * (math.sqrt(max(.0009, R * R - dz * dz)) + .004 + .006 * math.sin(PI * u)), y, z + zz))
        o.append(PC._grid('wing', 16, 24, wg, wing, uv=lambda u, v: (v, 1 - u), thick=.005, out=(s, 0, .2)))
        o += [rod((s * .045, .05, z + .03), (s * .05, .035, .012), .0085, leg, 7)] + [rod((s * .05, .035, .012), (s * .05 + .05 * math.sin(a), .035 - .055 * math.cos(a), .006), .0055, leg, 6, .003) for a in (-.5, 0, .5)] + [rod((s * .05, .035, .012), (s * .05, .075, .006), .005, leg, 6, .003)]
    # the train: a quill, a fringe and an eye to each feather, laid like slates from the back of the bird over the edge and down
    im = Image.new('RGBA', (256, 1024), (0, 0, 0, 0)); rn = random.Random(5); gold = mat('peagold', (.28, .2, .05), rough=.45, sheen=.4, coat=.25); eyeg = mat('peaeyeg', (.06, .2, .09), rough=.35, coat=.4); eyet = mat('peaeyet', (.02, .2, .22), rough=.3, coat=.5); eyeb = mat('peaeyeb', (.008, .016, .1), rough=.25, coat=.6); barb = mat('peabarb', (.05, .12, .035), rough=.5, sheen=.4, coat=.2)
    L = perch_h + .42
    def spine(t, w): y = .2 + .2 * math.sin(min(1, t * 2.4) * PI / 2) + .1 * t; zz = z + .15 - max(0, t - .1) ** 1.25 * (L + .1) * 1.08; return Vector((w * (.05 + .42 * t ** 1.1), y + .02 * math.cos(w * 3), max(zz, -perch_h + .03 + .02 * (1 - t))))
    V, F = {}, {}
    def quad(m, pts): v = V.setdefault(m.name, (m, [], [])); k = len(v[1]); v[1].extend([tuple(p) for p in pts]); v[2].append(tuple(range(k, k + len(pts))))
    for k in range(84):
        w = rn.uniform(-1, 1); t1 = .34 + .66 * (k / 83) ** .75 * rn.uniform(.9, 1.0); lift = .012 + .035 * (1 - t1) + rn.uniform(0, .008); nn = Vector((w * .25, 1, .35)).normalized(); P = [spine(t1 * i / 15, w) + nn * lift for i in range(16)]
        for i in range(5, 16):
            a = P[i]; tg = (P[i] - P[i - 1]).normalized(); sid = tg.cross(nn).normalized()
            for s in (-1, 1): l = .045 + .025 * (i / 15); quad(barb if (i * 5 + k * 3 + (s > 0)) % 7 else gold, [a, a + sid * s * l * .34 - tg * .002, a + sid * s * l * .8 + tg * l * 1.0, a + sid * s * l * .2 + tg * l * .6])
        e = P[-1] + nn * .003; tg = (P[-1] - P[-2]).normalized(); sid = tg.cross(nn).normalized()
        for r_, m_, up in ((.034, gold, 0), (.028, eyeg, .0015), (.0205, eyet, .003), (.0125, eyeb, .0045)): quad(m_, [e + nn * up + tg * (r_ * 1.25 * math.cos(b) + .012) + sid * r_ * math.sin(b) for b in [2 * PI * j / 9 for j in range(9)]])
    for m_, vv, ff in V.values():
        me = bpy.data.meshes.new('train'); me.from_pydata(vv, [], ff); me.update(); [p.flip() for p in me.polygons if p.normal.y < 0]; me.materials.append(m_); q = bpy.data.objects.new('train', me); bpy.context.collection.objects.link(q); o.append(q)
    return place(o, at, ang)

def vase_feathers(loc, h, n, m, seed, quill, mats, lean=.45):
    """peacock feathers standing in a vase"""
    gold, eyeg, eyet, eyeb, barb = mats; rn = random.Random(seed); o = []; V = {}
    def quad(mm, pts): v = V.setdefault(mm.name, (mm, [], [])); k = len(v[1]); v[1].extend([tuple(p) for p in pts]); v[2].append(tuple(range(k, k + len(pts))))
    for k in range(n):
        a = k * 2.4 + rn.uniform(-.3, .3); l = h * rn.uniform(.75, 1.05); ln = lean * rn.uniform(.3, 1); P = [Vector((loc[0] + math.cos(a) * ln * l * t * t, loc[1] + math.sin(a) * ln * l * t * t, loc[2] + l * t * (1 - .12 * t))) for t in np.linspace(0, 1, 9)]; o.append(CH.tube(P, [.0022, .0012], quill, 4, 'quill')); nn = Vector((m[0], m[1], .25)).normalized()
        for i in range(4, 9):
            tg = (P[i] - P[i - 1]).normalized(); sid = tg.cross(nn).normalized()
            for s in (-1, 1):
                q = .03 + .02 * i / 9; quad(barb if (i + k) % 3 else gold, [P[i], P[i] + sid * s * q * .55, P[i] + sid * s * q + tg * q * .8, P[i] + sid * s * q * .35 + tg * q * .6])
        tg = (P[-1] - P[-2]).normalized(); sid = tg.cross(nn).normalized()
        for r_, m_, up in ((.03, gold, 0), (.0245, eyeg, .0015), (.0175, eyet, .003), (.0105, eyeb, .0045)): quad(m_, [P[-1] + nn * up + tg * (r_ * 1.25 * math.cos(b) + .01) + sid * r_ * math.sin(b) for b in [2 * PI * j / 9 for j in range(9)]])
    for m_, vv, ff in V.values():
        me = bpy.data.meshes.new('feather'); me.from_pydata(vv, [], ff); me.update(); [p.flip() for p in me.polygons if p.normal.dot(Vector((m[0], m[1], .25))) < 0]; me.materials.append(m_); q = bpy.data.objects.new('feather', me); bpy.context.collection.objects.link(q); q.modifiers.new('s', 'SOLIDIFY').thickness = .0008; o.append(q)
    return o

# ------------------------------------------------------------------------------------------------ the table
def long_table(L, w, h, wood, brass, legs=6):
    """a dining table with its leaves in: a moulded top, a deep apron, fat fluted legs on brass castors. Long along y"""
    o = [box((w, L, .03), (0, 0, h - .015), wood, .012), box((w - .05, L - .05, .02), (0, 0, h - .038), wood, .006), box((w - .22, L - .22, .1), (0, 0, h - .09), wood, .006)]
    for y in np.linspace(-L / 2 + .2, L / 2 - .2, legs // 2):
        for s in (-1, 1): x = s * (w / 2 - .17); o += [GL.turn([(.028, .05, 1), (.034, .06), (.027, .085), (.036, .12), (.046, .2), (.058, .36), (.064, .46), (.05, .52), (.038, .54), (.056, .565), (.056, .6, 1), (.05, .61, 1), (.05, h - .05, 1)], (x, y, 0), wood, 18, 3, 'leg'), GL.flutes(.19, .0455, .45, .0635, (x, y, 0), wood, 14, .12), PM.torus(.0185, .0095, (x, y, .0285), brass, rot=(PI / 2, 0, 0), seg=18, minor=7), rod((x, y, .03), (x, y, .055), .011, brass, 10)]
    return o

def cloth(L, w, h, m, drop=.24, seed=3):
    """a damask cloth over the table, its fall in soft folds, the corners hanging in cones"""
    rn = random.Random(seed); ph = [rn.uniform(0, 6) for _ in range(6)]; W2, L2 = w / 2 + .004, L / 2 + .004; n = 220; P = []; per = 2 * (w + L)
    for i in range(n):
        d = per * i / n
        if d < w: p, nn = (-W2 + d * (2 * W2 / w), -L2), (0, -1)
        elif d < w + L: p, nn = (W2, -L2 + (d - w) * (2 * L2 / L)), (1, 0)
        elif d < 2 * w + L: p, nn = (W2 - (d - w - L) * (2 * W2 / w), L2), (0, 1)
        else: p, nn = (-W2, L2 - (d - 2 * w - L) * (2 * L2 / L)), (-1, 0)
        cx, cy = W2 - abs(p[0]), L2 - abs(p[1]); corner = math.exp(-(max(cx, cy if False else 0) ** 2 + 0) / .0) if False else math.exp(-((cx + cy) / .09) ** 2); P.append((p, nn, d, corner))
    V = []; F = []; nv = 9
    for j in range(nv + 1):
        t = j / nv
        for (p, nn, d, c) in P: f = (.5 + .5 * math.sin(d * 21 + ph[0] + .8 * math.sin(d * 3.1 + ph[1]))) * .022 * t ** .8 + .008 * math.sin(d * 9 + ph[2]) * t + .045 * c * t; V.append((p[0] + nn[0] * (.005 + f) + (math.copysign(.03 * c * t, p[0]) if nn[1] else 0), p[1] + nn[1] * (.005 + f) + (math.copysign(.03 * c * t, p[1]) if nn[0] else 0), h + .003 - (.004 if j else 0) - (drop + .06 * c) * t))
    for j in range(nv):
        for i in range(n): F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    me = bpy.data.meshes.new('cloth'); me.from_pydata(V, [], F); me.update(); [p.flip() for p in me.polygons if p.normal.x * p.center.x + p.normal.y * p.center.y * .4 < 0]; me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]; q = bpy.data.objects.new('cloth', me); bpy.context.collection.objects.link(q); q.modifiers.new('s', 'SOLIDIFY').thickness = .0015
    return [q, box((w + .012, L + .012, .003), (0, 0, h + .0025), m, 0)]

def damask_png(w, l):
    s = RU.Rug(w, l, '#d9d2c0'); a, b = '#cfc7b3', '#c6bda7'; s.round(.13, .2, lambda c, i: PA.fan(c, 0, -.06, .13, 7, 1.2, b, a, .18), lambda c: PA.flower(c, 0, 0, .07, 8, b, a)); s.rim(.24, b, .006); s.rim(.03, b, .004)
    for i in range(int(w * 5)):
        for j in range(int(l * 5)): x, y = (i + .5 + (j % 2) / 2) / 5 - w / 2, (j + .5) / 5 - l / 2; (abs(x) < w / 2 - .3 and abs(y) < l / 2 - .3) and s.at(lambda c: PA.fan(c, 0, -.05, .1, 5, 1.1, a, '#d9d2c0', .2), x, y)
    return _save(s, 'damask', .03)

def cutlery(x, y, ang, silver, kind, z):
    """a fork, a knife or a spoon, flat on the cloth, pointing in from the table's edge"""
    o = []; S = .0034
    if kind == 'knife': o = [H.extrude([(-.006, -.11), (.006, -.11), (.0075, -.02), (-.0065, -.02)], S, silver, (0, 0, S / 2), 'xy', 'handle', .001), H.extrude([(-.006, -.02), (.0078, -.02), (.0088, .07), (.004, .1), (-.006, .108)], .0016, silver, (0, 0, S / 2), 'xy', 'blade', 0)]
    elif kind == 'fork': o = [H.extrude([(-.0068, -.1), (.0068, -.1), (.003, -.03), (.0035, .03), (-.0035, .03), (-.003, -.03)], .0022, silver, (0, 0, S / 2), 'xy', 'handle', 0), H.extrude([(-.004, .03), (.004, .03), (.0105, .046), (.011, .06), (-.011, .06), (-.0105, .046)], .002, silver, (0, 0, S * .8), 'xy', 'root', 0)] + [box((.0026, .045, .0018), (-.0093 + .0062 * k, .081, S * .9), silver, 0) for k in range(4)]
    else: o = [H.extrude([(-.0068, -.1), (.0068, -.1), (.003, -.03), (.0032, .035), (-.0032, .035), (-.003, -.03)], .0022, silver, (0, 0, S / 2), 'xy', 'handle', 0), GL.turn([(0, -.003, 1), (.011, -.002), (.0165, .003, 1), (.0155, .0038, 1), (.01, .0), (0, -.001, 1)], (0, .062, S), silver, 16, 1, 'bowl')]; o[-1].scale = (1, 1.5, 1)
    return place(o, (x, y, z), ang)

def napkin(loc, ang, m):
    """a napkin folded into a fan, standing on the plate"""
    n = 12; o = []; V = []; F = []
    for k in range(n + 1):
        a = -1.05 + 2.1 * k / n; dy = .009 * (1 if k % 2 else -1); V += [(0 + .012 * math.sin(a), dy * .3, 0), (.135 * math.sin(a), dy, .02 + .135 * math.cos(a))]
    for k in range(n): F.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
    me = bpy.data.meshes.new('fan'); me.from_pydata(V, [], F); me.materials.append(m); q = bpy.data.objects.new('fan', me); bpy.context.collection.objects.link(q); q.modifiers.new('s', 'SOLIDIFY').thickness = .0022; ring_ = None
    return place([q], loc, ang)

def dining_chair(loc, ang, wood, hide, brass, arms=False):
    """a dining chair of about 1870: a stuffed seat, a tall padded back in a carved frame with a crest, turned front legs, raked back ones. Faces -y"""
    w = .5 if not arms else .58; o = [PC._grid('seat', 14, 14, lambda u, v: Vector(((u - .5) * w * (1 - .06 * v), (v - .5) * .46, .47 + .055 * max(0, (1 - (2 * u - 1) ** 6) * (1 - (2 * v - 1) ** 6)) ** .5)), hide, uv=lambda u, v: (u, v), out=(0, 0, 1)), box((w, .46, .07), (0, 0, .435), wood, .01)]
    for s in (-1, 1):
        o += [GL.turn([(.017, .03, 1), (.021, .04), (.016, .07), (.025, .13), (.031, .25), (.034, .31), (.024, .345), (.034, .365), (.034, .4, 1)], (s * (w / 2 - .035), -.195, 0), wood, 14, 3, 'leg'), PM.torus(.012, .007, (s * (w / 2 - .035), -.195, .019), brass, rot=(PI / 2, 0, 0), seg=14, minor=6)]
        o.append(CH.tube(CH.smooth([(s * (w / 2 - .05), .3, .005), (s * (w / 2 - .045), .225, .25), (s * (w / 2 - .035), .215, .47), (s * (w / 2 - .05), .25, .8), (s * (w / 2 - .075), .295, 1.08)], 5), [.017, .02, .022, .019, .017], wood, 9, 'post'))
        if arms: o += [CH.tube(CH.smooth([(s * (w / 2 - .05), .24, .74), (s * (w / 2 + .01), .05, .73), (s * (w / 2 + .015), -.1, .71), (s * (w / 2 - .0), -.14, .6), (s * (w / 2 - .03), -.15, .47)], 5), [.016, .019, .021, .017, .018], wood, 9, 'arm')]
    o.append(PC._grid('back', 14, 16, lambda u, v: Vector(((u - .5) * (w - .16), .2455 + .0564 * v - .034 * max(0, (1 - (2 * u - 1) ** 6) * (1 - (2 * v - 1) ** 6)) ** .5, .58 + .44 * v)), hide, uv=lambda u, v: (u * .8, v), out=(0, -1, .2))); o.append(box((w - .13, .03, .5), (0, .27, .8), wood, .006, rot=(-.125, 0, 0)))
    o += [CH.tube(CH.smooth([(-(w / 2 - .075), .295, 1.08), (-.14, .305, 1.12), (-.06, .31, 1.17), (0, .312, 1.185), (.06, .31, 1.17), (.14, .305, 1.12), (w / 2 - .075, .295, 1.08)], 5), [.02, .022, .026, .028, .026, .022, .02], wood, 10, 'crest'), rod((-(w / 2 - .05), .243, .555), (w / 2 - .05, .243, .555), .016, wood, 9), PM.ico(.03, (0, .288, 1.17), wood, 2, (1.5, .55, .8))]
    o += [PM.ico(.0062, (s * (w / 2 + .001), y, .462), brass, 1) for s in (-1, 1) for y in np.linspace(-.2, .2, 9)] + [PM.ico(.0062, (x, -.2315, .462), brass, 1) for x in np.linspace(-w / 2 + .03, w / 2 - .03, 9)]
    return place(o, loc, ang)

def candelabra(loc, silver, wax, flame, arms=5, h=.5):
    """a silver candelabrum: a turned stem, scrolled arms, tall candles lit. Returns (objects, flames' places)"""
    x, y, z = loc; o = [GL.turn([(0, 0, 1), (.085, 0, 1), (.09, .008), (.075, .02), (.03, .035), (.018, .06), (.024, .09), (.014, .12), (.012, .24), (.022, .29), (.013, .32), (.016, h - .02), (.03, h, 1), (.012, h + .002, 1)], loc, silver, 26, 3, 'stem')]; at = [(x, y, z + h)]
    for k in range(arms - 1): a = PI / 4 + k * PI / 2; c, s = math.cos(a), math.sin(a); o.append(CH.tube(CH.smooth([(x, y, z + .3), (x + c * .07, y + s * .07, z + .25), (x + c * .15, y + s * .15, z + .28), (x + c * .17, y + s * .17, z + h - .08)], 6), [.0085, .0075, .0065, .0075], silver, 9, 'arm')); at.append((x + c * .17, y + s * .17, z + h - .08))
    for k, p in enumerate(at):
        o += [GL.turn([(.012, -.01, 1), (.033, .0), (.036, .008), (.014, .006), (.0155, .03), (.0135, .034, 1)], p, silver, 18, 2, 'nozzle')]; l = .2 - .014 * (k * 7 % 4); o.append(GL.turn([(.0115, .02, 1), (.0112, l - .006), (.0095, l), (0, l - .003, 1)], p, wax, 12, 1, 'candle'))
        f = GL.turn([(.002, 0, 1), (.0068, .01), (.005, .024), (0, .04, 1)], (p[0], p[1], p[2] + l + .004), flame, 10, 2, 'flame'); f.visible_shadow = False; o.append(f); at[k] = (p[0], p[1], p[2] + l + .024)
    return o, at

def epergne(loc, silver, glass_, mats, rnd):
    """the silver centrepiece: a tall stem, a wide dish of fruit on top, and three little baskets on arms with grapes hanging over"""
    x, y, z = loc; o = [GL.turn([(0, 0, 1), (.13, 0, 1), (.135, .01), (.11, .025), (.04, .045), (.02, .08), (.03, .12), (.016, .16), (.015, .3), (.03, .34), (.05, .355), (.13, .39), (.165, .42, 1), (.16, .424, 1), (.05, .37), (0, .362, 1)], loc, silver, 34, 3, 'stem')]
    peach, grape, pom, leafm, plum_ = mats
    for k in range(9): a = k * .7; r_ = .09 if k < 6 else .035; o.append(PM.ico(.038, (x + r_ * math.cos(a), y + r_ * math.sin(a), z + .425 + (.0 if k < 6 else .05)), (peach, pom, plum_)[k % 3], 2, (1, 1, .94)))
    for k in range(3):
        a = .6 + k * 2.094; c, s = math.cos(a), math.sin(a); e = (x + .24 * c, y + .24 * s, z + .2); o += [CH.tube(CH.smooth([(x, y, z + .2), (x + .1 * c, y + .1 * s, z + .25), (x + .2 * c, y + .2 * s, z + .23), e], 5), [.007, .006, .006], silver, 8, 'arm'), GL.turn([(0, 0, 1), (.03, .004), (.062, .03), (.068, .04, 1), (.066, .042, 1), (.028, .01), (0, .006, 1)], e, silver, 24, 2, 'dish')]
        for j in range(26): b = j * 2.4; r_ = .03 * (j / 26) ** .5; o.append(PM.ico(.0115, (e[0] + r_ * math.cos(b) + c * .035 * (j % 5 == 0), e[1] + r_ * math.sin(b) + s * .035 * (j % 5 == 0), e[2] + .035 + .028 * (1 - j / 26) - .05 * (j % 5 == 0) * (j % 3)), grape, 1))
    return o

def cloche(loc, silver, r=.17):
    """a covered dish"""
    return [GL.turn([(0, 0, 1), (r * .9, 0, 1), (r * 1.28, .016), (r * 1.3, .022, 1), (r * .95, .012), (0, .01, 1)], loc, silver, 38, 2, 'dish'), GL.turn([(r * 1.0, .014, 1), (r * 1.01, .03), (r * .97, .09), (r * .76, .155), (r * .36, .19), (r * .1, .198), (.016, .205), (.012, .225), (.022, .24), (.016, .256), (0, .26, 1)], loc, silver, 38, 3, 'cover')]

def sideboard(at, ang, wood, carve, marble, brass, mirror_m, w=2.1):
    """the sideboard: doors below with carved game birds' places for panels, drawers, a marble top, a tall back with a mirror between twisted columns, a shelf and a crest. Faces -y; its back is at y = 0"""
    d = .56; o = [box((w, d, .1), (0, -d / 2, .05), wood, .01), box((w - .05, d - .04, .74), (0, -d / 2, .47), wood, .006), box((w + .05, d + .04, .035), (0, -d / 2 - .01, .875), marble, .01), box((w, d, .03), (0, -d / 2, .843), wood, .008)]
    for k in range(4):
        x = -w / 2 + w * (k + .5) / 4; cw = w / 4 - .07; o += [box((cw, .022, .13), (x, -d + .0, .755), carve, .006), box((cw - .05, .016, .08), (x, -d - .012, .755), wood, .006), PM.ico(.016, (x, -d - .034, .755), brass, 2)] + [box((cw, .022, .5), (x, -d + .0, .39), carve, .006), box((cw - .1, .02, .4), (x, -d - .01, .39), wood, .012)]
        o.append(GL.turn([(.0, 0, 1), (.07, .0), (.075, .01), (.05, .02), (0, .03, 1)], (0, 0, 0), carve, 8, 2, 'boss')); PM.aim_z(o[-1], (x, -d - .018, .41), (x, -d - 1, .41)); o += [PM.ico(.03, (x + .075 * math.cos(a), -d - .022, .41 + .1 * math.sin(a)), carve, 1, (.9, .4, 1.3)) for a in [j * PI / 3 for j in range(6)]] + [PM.ico(.009, (x + (cw / 2 - .025) * (1 if k % 2 == 0 else -1), -d - .02, .46), brass, 1)]
    for s in (-1, 0, 1): o.append(GL.turn([(.028, .1, 1), (.034, .11), (.026, .16), (.034, .3), (.03, .5), (.024, .66), (.034, .7), (.034, .82, 1)], (s * (w / 2 - .01), -d - .005, 0), carve, 14, 3, 'pilaster'))
    zb = .893; o += [box((w - .1, .05, 1.22), (0, -.025, zb + .61), wood, .006), box((1.08, .012, .86), (0, -.056, zb + .5), mirror_m, 0)] + [box((.05, .05, .96), (s * .565, -.065, zb + .5), carve, .01) for s in (-1, 1)] + [box((1.2, .05, .06), (0, -.065, z), carve, .01) for z in (zb + .05, zb + .96)]
    for s in (-1, 1):
        x = s * (w / 2 - .12); o += [box((.36, .26, .025), (x - s * .08, -.13, zb + .52), wood, .006), box((.4, .3, .03), (x - s * .08, -.14, zb + 1.0), wood, .008)]
        for xx in (x - s * .24, x + s * .07):
            for z0, z1 in ((zb, zb + .51), (zb + .53, zb + .985)): o.append(CH.tube([(xx + .008 * math.cos(t * 16), -.235 + .008 * math.sin(t * 16), z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 26)], [.015] * 26, carve, 8, 'twist'))
    o += [box((w - .02, .2, .05), (0, -.1, zb + 1.25), wood, .012), box((w - .1, .14, .05), (0, -.08, zb + 1.3), carve, .012), H.extrude([(-.62, 0), (.62, 0), (.5, .08), (.3, .11), (.2, .2), (.1, .25), (0, .28), (-.1, .25), (-.2, .2), (-.3, .11), (-.5, .08)], .05, carve, (0, -.05, zb + 1.325), 'xz', 'crest', .01)]
    o += [PM.ico(.036, (.17 * math.sin(a), -.085, zb + 1.35 + .17 * math.cos(a)), carve, 1, (.55 + .5 * abs(math.sin(a)), .5, 1.5 - .6 * abs(math.sin(a)))) for a in np.linspace(-1.35, 1.35, 9)]
    return place(o, at, ang)

def jardiniere(loc, r, h, glaze, soil): return [GL.turn([(r * .62, 0, 1), (r * .66, .012), (r * .6, .03), (r * .86, h * .3), (r, h * .62), (r * .9, h * .88), (r * 1.02, h, 1), (r * .94, h + .003, 1), (r * .86, h * .86, 1)], loc, glaze, 34, 3, 'jardiniere'), cyl(r * .87, .012, (loc[0], loc[1], loc[2] + h * .9), soil, verts=22, bevel=0)] + [PM.torus(r * .07, .008, (loc[0] + r * 1.0 * math.cos(a), loc[1] + r * 1.0 * math.sin(a), loc[2] + h * .66), glaze, rot=(PI / 2, 0, a), seg=16, minor=6) for a in (0, PI)]

def gong(loc, wood, brass, cord, felt):
    """the dinner gong: a beaten disc on two cords in a turned frame, and its stick across the foot. Faces +y"""
    bz = mat('gongbronze', (.5, .32, .1), rough=.3, metal=.85, tex=gen_textures()['scratch'], scale=3, amt=.35); o = []
    post = [(.03, 0, 1), (.032, .04), (.018, .07), (.026, .14), (.016, .22), (.02, .5), (.016, .78), (.026, .86), (.018, .92), (.03, .97), (.0, 1.03, 1)]
    for q in (-1, 1): o += [GL.turn(post, (q * .3, 0, .06), wood, 18, 3, 'post'), box((.06, .3, .045), (q * .3, 0, .045), wood, .012), CH.tube([(q * .17, 0, .955), (q * .165, .004, .86), (q * .15, .006, .8)], [.005] * 3, cord, 6, 'cord')]
    o += [box((.64, .04, .05), (0, 0, .97), wood, .012), box((.58, .035, .04), (0, 0, .2), wood, .008)]
    d = GL.turn([(0, .012, 1), (.05, .014), (.06, .004), (.15, 0), (.2, -.002), (.215, -.012), (.212, -.04, 1), (.206, -.03, 1), (.19, -.01), (0, -.004, 1)], (0, 0, 0), bz, 44, 2, 'gong'); PM.few(d, 1e9); PM.aim_z(d, (0, .0, .62), (0, 1, .62)); o.append(d)
    o += [PM.rod((-.2, .03, .232), (.13, .03, .232), .009, wood, 8), PM.ico(.032, (.16, .03, .238), felt, 2)]
    return PM.place(o, loc)

def plant_stand(loc, r, h, wood): return [GL.turn([(r * .2, h - .03, 1), (r, h - .02), (r * 1.02, h, 1), (0, h, 1)], loc, wood, 30, 1, 'top'), GL.turn([(.03, .12, 1), (.045, .2), (.022, .34), (.03, h * .7), (.05, h - .05), (.03, h - .02, 1)], loc, wood, 18, 3, 'stem')] + [CH.tube(CH.smooth([(loc[0], loc[1], loc[2] + .17), (loc[0] + .09 * math.cos(a), loc[1] + .09 * math.sin(a), loc[2] + .13), (loc[0] + .19 * math.cos(a), loc[1] + .19 * math.sin(a), loc[2] + .015)], 5), [.024, .019, .016], wood, 8, 'foot') for a in (.5, 2.6, 4.7)]
