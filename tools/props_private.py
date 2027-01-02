"""What is in Petunia's own room (1 Jan 2027): made for tools/private_bake.py. Plum, black velvet, moths and petunias; her own things from every decade she has been dead in. Lengths in metres.

    bed()          the black velvet four-poster, quilted in plum, a dent at the foot where the cat sleeps
    toilette()     her dressing table, after the carved Nancy work of about 1902: whiplash legs, poppies and petunias on the apron, a moth over the tilting glass
    wardrobe()     one door open on her gowns
    pip()          the skeleton of a canary, on his perch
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
import rugs as RU
from PIL import Image, ImageDraw, ImageFilter
rod, place, ico = PM.rod, PM.place, PM.ico; PI = math.pi
NIGHT, PLUM, MAUVE, GOLD, PALE, LEAF, WINE = '#1d1020', '#3a1a3c', '#7d4f84', '#9c7a3c', '#cdb7a0', '#3c4a34', '#571a34'

def _save(s, name, age=.05):
    a = s.array(); g = np.random.default_rng(len(name)); a = a * (1 + g.normal(0, age, a.shape[:2])[..., None] * .6); p = os.path.join(TEX, 'prv-%s.png' % name); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p); return p

def moth(c, k=1., a='#a88a62', b='#6b4a3a', eye=GOLD):
    """a moth, wings open, seen from above"""
    for sx in (-1, 1):
        c.move_to(0, .03); c.curve_to(sx * .08, .15, sx * .24, .17, sx * .27, .11); c.curve_to(sx * .25, .04, sx * .17, -.01, sx * .03, -.01); c.close_path(); PA.fill(c, a)
        c.move_to(0, .0); c.curve_to(sx * .1, .01, sx * .19, -.04, sx * .17, -.1); c.curve_to(sx * .13, -.16, sx * .05, -.12, 0, -.05); c.close_path(); PA.fill(c, b)
        for q, w in ((.75, .005), (.55, .004)): c.move_to(sx * .05, .03 + .1 * q); c.curve_to(sx * .14, .02 + .15 * q, sx * .2, .0 + .13 * q, sx * .24, .03 + .07 * q); PA.line(c, b, w)
        c.arc(sx * .15, .085, .019, 0, 2 * PI); PA.fill(c, NIGHT); c.arc(sx * .15, .085, .011, 0, 2 * PI); PA.fill(c, eye); c.arc(sx * .1, -.07, .014, 0, 2 * PI); PA.fill(c, eye)
        c.move_to(0, .09); c.curve_to(sx * .03, .15, sx * .06, .17, sx * .09, .17); PA.line(c, a, .005)
    c.save(); c.scale(.022, .1); c.arc(0, 0, 1, 0, 2 * PI); c.restore(); PA.fill(c, '#3b2a24')

def petunia(c, r, col=MAUVE, deep=PLUM):
    """the flower she is named for: five soft lobes round a dark throat"""
    for i in range(5): a = i * 2 * PI / 5; c.save(); c.rotate(a); c.move_to(0, 0); c.curve_to(-r * .75, r * .35, -r * .62, r * 1.05, 0, r * .92); c.curve_to(r * .62, r * 1.05, r * .75, r * .35, 0, 0); c.restore(); PA.fill(c, col)
    for i in range(5): a = i * 2 * PI / 5; c.save(); c.rotate(a); c.move_to(0, 0); c.line_to(0, r * .8); c.restore(); PA.line(c, deep, r * .05)
    c.arc(0, 0, r * .24, 0, 2 * PI); PA.fill(c, deep); c.arc(0, 0, r * .09, 0, 2 * PI); PA.fill(c, GOLD)

def paper():
    """the wall: petunias on climbing stems, and moths come to them after dark"""
    s = PA.Sheet(NIGHT, 1, 1); PA.ground(s, '#281629', 'leaf', 1.2)
    def climb(c):
        c.move_to(0, -.5); c.curve_to(.16, -.3, -.16, -.1, 0, .05); c.curve_to(.12, .2, -.12, .35, 0, .5); PA.line(c, LEAF, .009)
        for y, sx in ((-.36, 1), (-.2, -1), (.02, 1), (.2, -1), (.38, 1)): PA.leaf(c, sx * .03, y, .12, .045, sx * -.95, '#4a5a3e', '#2c382a', .2)
    for x in (.0, .5): s.put(climb, x, .5 if x else 0)
    for x in (.0, .5): s.put(climb, x, 0 if x else .5)
    for x, y, r in ((.09, .18, .085), (.91, .62, .078), (.6, .9, .085), (.41, .36, .078), (.11, .82, .05), (.62, .2, .05)): s.put(lambda c, r=r: petunia(c, r), x, y)
    s.put(lambda c: moth(c), .25, .6, .3, .5); s.put(lambda c: moth(c), .76, .1, -.35, .5)
    return _save(s, 'paper')

def rug(w, l):
    s = RU.Rug(w, l, NIGHT); s.rim(.05, GOLD, .012); s.box(.07, WINE); s.round(.18, .2, lambda c, i: petunia(c, .075, MAUVE if i % 2 else '#8d4058', NIGHT), lambda c: moth(c, 1.) if False else petunia(c, .085, '#8d4058', NIGHT)); s.box(.3, GOLD); s.box(.315, '#241326')
    for i in range(int(w * 2.6)):
        for j in range(int(l * 2.6)): x, y = (i + .5 + (j % 2) / 2) / 2.6 - w / 2, (j + .5) / 2.6 - l / 2; (abs(x) < w / 2 - .45 and abs(y) < l / 2 - .45) and s.at(lambda c: (c.scale(.55, .55), moth(c, 1., '#4a2c4a', '#34203a', '#6b4a3c')), x, y, .5 * ((i + j) % 3 - 1))
    s.at(lambda c: (c.scale(2.3, 2.3), moth(c, 1., '#6f5468', '#4c3340', '#8a6a3c')), 0, 0); s.fringe(PALE); return _save(s, 'rug', .08)

def quilt_png():
    """a silk quilt, diamonds of plum and wine, feather-stitched in gold"""
    n = 1024; im = Image.new('RGB', (n, n), (54, 22, 58)); d = ImageDraw.Draw(im); q = 8; k = n / q; rn = random.Random(3)
    for i in range(-1, q + 1):
        for j in range(-1, 2 * q + 2):
            cx, cy = (i + (j % 2) / 2 + .5) * k, j * k / 2; c = ((66, 26, 70), (84, 24, 52), (44, 18, 54), (92, 50, 96))[rn.randrange(4) if i < q - 1 else 0]; d.polygon([(cx, cy - k / 2), (cx + k / 2, cy), (cx, cy + k / 2), (cx - k / 2, cy)], fill=c)
    for i in range(-q, 2 * q + 1):
        for sg in (1, -1):
            for t in np.arange(0, n * 1.5, 13): x, y = i * k + t * .7071, (t * .7071 if sg > 0 else n - t * .7071); d.line([(x - 4, y), (x + 5, y + 5 * sg)], fill=(168, 128, 70), width=2)
    return PM.put(im, 'prvquilt')

# ------------------------------------------------------------------------------------------------ the bed
def bed(wood, carve, velvet, lin, quilt, gold, L=2.12, w=1.62):
    """a four-poster, its head at y = 0 and running to -y: turned and carved posts, a tester with a fringed valance, hangings tied back at all four corners, a heap of pillows, a cat's dent at the foot"""
    o = []; ph = 2.5; PP = [(.05, 0, 1), (.055, .02), (.04, .06), (.058, .12), (.05, .2), (.052, .46, 1), (.06, .5), (.04, .56), (.058, .68), (.064, .8), (.034, 1.0), (.03, 1.2), (.026, 1.9), (.034, 1.95), (.024, 2.0), (.03, ph, 1)]
    for sx in (-1, 1):
        for y in (-.06, -L + .04): o.append(GL.turn(PP, (sx * (w / 2 + .03), y, 0), carve if y < -1 else wood, 20, 3, 'post'))
        for k in range(9): a = k * .7; o.append(ico(.013, (sx * (w / 2 + .03) + .058 * math.cos(a), -L + .04 + .058 * math.sin(a), .66 + .016 * k), carve, 1, (1, 1, 1.5)))
    o += [box((w + .02, .05, 1.15), (0, -.045, .82), wood, .01)] + [box((w * .29, .02, .6), (q * w * .31, -.075, .98), carve, .012) for q in (-1, 0, 1)] + [H.extrude([(-.8, 0), (.8, 0), (.72, .1), (.5, .12), (.34, .2), (.18, .26), (0, .32), (-.18, .26), (-.34, .2), (-.5, .12), (-.72, .1)], .045, carve, (0, -.045, 1.39), 'xz', 'crest', .008), box((w, .045, .42), (0, -L + .04, .42), wood, .01), box((w - .2, .02, .26), (0, -L + .012, .43), carve, .012)] + [box((.04, L - .1, .24), (q * (w / 2 + .02), -L / 2, .34), wood, .008) for q in (-1, 1)]
    o += [box((w + .22, L + .1, .05), (0, -L / 2, ph + .02), wood, .015), box((w + .3, L + .18, .05), (0, -L / 2, ph + .07), carve, .02)]; o.append(box((w, L - .1, .006), (0, -L / 2, ph - .012), velvet, 0))
    # the mattress, the sheet turned down, the quilt (an even fall, creased, hollowed where the cat lies), the pillows
    mz = .62; o.append(box((w - .05, L - .12, .24), (0, -L / 2, mz - .12), lin, .06, seg=4) if False else box((w - .05, L - .12, .24), (0, -L / 2, mz - .12), lin, .05))
    def q_(u, v):
        x = (u * 2 - 1) * (w / 2 + .3); y = -.66 - v * (L - .66 - .06); e = abs(x) - (w / 2 - .03); top = mz + .035 + .02 * math.sin(y * 9 + x * 3) * .5 + .012 * math.cos(x * 11); dent = .05 * math.exp(-(((x - .38) / .2) ** 2 + ((y + L - .38) / .17) ** 2)); lump = .035 * math.exp(-((x + .3) / .22) ** 2) * (1 - v)
        if e <= 0: return Vector((x, y, top - dent + lump))
        return Vector((math.copysign(w / 2 - .03 + .05 * min(1, e * 8) + .018 * math.sin(y * 16) * min(1, e * 5), x), y, top - e * 1.02))
    o.append(PC._grid('quilt', 54, 46, q_, quilt, uv=lambda u, v: (u * 1.55, v * 1.1), thick=.012, out=(0, 0, 1)))
    o.append(PC._grid('sheet', 40, 6, lambda u, v: Vector(((u * 2 - 1) * (w / 2 - .0), -.5 - .24 * v, mz + .05 + .016 * math.sin(v * PI) + .004 * math.sin(u * 40))), lin, thick=.01, out=(0, 0, 1)))
    PM_ = PC.cloth('prvwine', _solid('wine', (70, 14, 34))), PC.cloth('prvblack', _solid('ink', (20, 14, 22))), PC.cloth('prvmauve', _solid('mauve', (104, 66, 110)))
    for k, (x, y, z, s_, m, rx, rz) in enumerate(((-.41, -.17, .92, .6, lin, -.3, .04), (.41, -.17, .92, .6, lin, -.3, -.04), (-.45, -.33, .88, .5, PM_[0], -.42, .12), (.43, -.32, .88, .5, PM_[1], -.42, -.1), (.02, -.44, .84, .42, PM_[2], -.5, .03), (-.22, -.58, .77, .28, PM_[1], -.62, .28))):
        M = Matrix.Translation((x, y, z)) @ Euler((rx, 0, rz)).to_matrix().to_4x4(); p = PC.pillow(s_, M, m, gold, .15 * s_ / .5, tass=k > 1, seed=k); o += p if isinstance(p, list) else [p]
    # the valance, and the hangings
    def val(ax, n):
        out = []; L0 = (w + .24) if ax == 'x' else (L + .12)
        def f(u, v):
            t = (u - .5) * L0; sc = .2 + .07 * abs(math.sin(u * n * PI)); b = .018 * math.sin(u * n * 6 * PI); z = ph + .03 - v * sc
            return Vector((t, -L - .03 - b * v, z)) if ax == 'x' else Vector((math.copysign(w / 2 + .12 + b * v, n), -L / 2 + t, z))
        g = PC._grid('valance', 120, 5, f, velvet, thick=.006, out=(0, -1, 0)); fr = PC._grid('valfringe', 120, 2, lambda u, v: f(u, 1) + Vector((0, 0, -.035 * v)), gold, thick=.004, out=(0, -1, 0)); return [g, fr]
    o += val('x', 5)
    for sx in (-1, 1):
        def f(u, v, sx=sx): t = (u - .5) * (L + .1); sc = .2 + .07 * abs(math.sin(u * 6 * PI)); b = .016 * math.sin(u * 36 * PI); return Vector((sx * (w / 2 + .12 + b * v), -L / 2 + t, ph + .03 - v * sc))
        o += [PC._grid('valance', 130, 5, f, velvet, thick=.006, out=(sx, 0, 0)), PC._grid('valfringe', 130, 2, lambda u, v, f=f: f(u, 1) + Vector((0, 0, -.035 * v)), gold, thick=.004, out=(sx, 0, 0))]
        for y, wd in ((-L + .1, .34), (-.16, .3)):
            def h(u, v, sx=sx, y=y, wd=wd):
                tie = math.exp(-((v - .56) / .1) ** 2); ww = wd * (1 - .62 * tie) * (1 + .22 * max(0, v - .6)); a = u * 2 - 1; return Vector((sx * (w / 2 + .1 + (.028 + .02 * (1 - tie)) * math.sin(u * 7 * 2 * PI + v)), y + a * ww / 2 + (.05 if y < -1 else -.03) * (1 - tie) * 0, ph - .1 - v * (ph - .16)))
            o += [PC._grid('hanging', 64, 26, h, velvet, thick=.008, out=(sx, 0, 0)), PM.torus(.075, .012, (sx * (w / 2 + .1), y, ph - .1 - .56 * (ph - .16)), gold, rot=(.25 * sx, 0, 0), seg=26, minor=7, scale=(.75, 1, 1))]; o += PC.tassel((sx * (w / 2 + .17), y - .04, ph - .1 - .56 * (ph - .16) - .03), gold, 1.1) or []
    return [x for x in o if x]

def _solid(name, col):
    g = np.random.default_rng(len(name)); a = np.clip(np.array(col)[None, None] * (1 + g.normal(0, .09, (256, 256, 1))), 0, 255).astype(np.uint8); return PM.put(Image.fromarray(a), 'prv' + name)

# ------------------------------------------------------------------------------------------------ the toilette
def whip(p0, p1, bow, r, m, r_end=None, n=14):
    p0, p1, bow = Vector(p0), Vector(p1), Vector(bow); P = [p0.lerp(p1, k / n) + bow * (math.sin(PI * k / n) - .35 * math.sin(2 * PI * k / n) * k / n) for k in range(n + 1)]; return CH.tube(P, [r, (r + (r_end or r)) / 2, r_end or r], m, 10, 'whip')

def bloom3(at, r, m, seed, out, kind='petunia'):
    """a carved flower standing off a board: `out` is the way it faces"""
    out = Vector(out).normalized(); u = out.orthogonal().normalized(); v = out.cross(u); o = []; n = 5 if kind == 'petunia' else 4
    for i in range(n): a = i * 2 * PI / n + .3; d = u * math.cos(a) + v * math.sin(a); p = Vector(at) + d * r * .55 + out * r * .12; q = ico(r * .5, tuple(p), m, 2, (1, 1, .42)); q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((out - d * .35).normalized()); o.append(q)
    q = GL.turn([(r * .05, .0, 1), (r * .12, r * .2), (r * .26, r * .34, 1), (r * .1, r * .18, 1)] if kind == 'petunia' else [(0, 0, 1), (r * .2, .0), (r * .22, r * .22), (r * .26, r * .28, 1), (0, r * .3, 1)], (0, 0, 0), m, 12, 1, 'throat'); PM.aim_z(q, at, tuple(Vector(at) + out)); o.append(q); return o

def toilette(wood, carve, brass, mir, marble):
    """faces -y; its back at y = 0. 1.4 wide"""
    o = []; d = .52; top = []
    for k in range(41): t = k / 40; x = -.7 + 1.4 * t; top.append((x, -d - .035 * math.sin(3 * PI * t) ** 2 - .02 * math.sin(PI * t)))
    o.append(H.extrude(top + [(.7, 0), (-.7, 0)], .035, wood, (0, 0, .765), 'xy', 'top', .01)); o.append(box((1.3, .05, .15), (0, -d + .03, .672), wood, .008)); o += [box((.05, d - .08, .15), (q * .64, -d / 2, .672), wood, .006) for q in (-1, 1)]
    for k in range(9): x = -.56 + .14 * k; o += bloom3((x, -d + .002, .672), .036, carve, k, (0, -1, 0), 'petunia' if k % 2 else 'poppy'); k < 8 and o.append(whip((x + .03, -d + .0, .62), (x + .11, -d + .0, .72), (0, -.004, .018), .0055, carve))
    for sx in (-1, 1):
        for y, dy in ((-d + .05, -.05), (-.06, 0)): o += [whip((sx * .62, y, .64), (sx * .68, y + dy, .03), (sx * .055, dy, 0), .03, wood, .017), ico(.034, (sx * .68, y + dy, .026), wood, 2, (1, 1.2, .76))]
        o.append(whip((sx * .62, y, .3), (sx * .62, -d, .3), (0, 0, -.05), .012, wood))
        cx = sx * .5; o += [box((.3, .3, .17), (cx, -.2, .87), wood, .012), box((.33, .33, .025), (cx, -.2, .965), carve, .01), box((.25, .012, .12), (cx, -.354, .865), carve, .01), ico(.012, (cx, -.366, .865), brass, 2)]; o += bloom3((cx, -.36, .935), .022, carve, 4, (0, -1, .2))
        o += [whip((sx * .4, -.14, .8), (sx * .36, -.14, 1.66), (sx * .1, 0, 0), .021, wood, .012), whip((sx * .36, -.14, 1.66), (sx * .47, -.14, 1.74), (0, 0, .05), .011, carve, .005)]; o += bloom3((sx * .47, -.16, 1.75), .05, carve, 3, (0, -1, .15), 'poppy'); o.append(ico(.014, (sx * .342, -.16, 1.27), brass, 2))
    a = np.linspace(0, 2 * PI, 41); tilt = Matrix.Translation((0, -.15, 1.27)) @ Matrix.Rotation(-.13, 4, 'X'); fr = CH.tube([(.3 * math.cos(t), 0, .4 * math.sin(t)) for t in a], [.022] * 3, carve, 10, 'oval'); gl = H.extrude([(.29 * math.cos(t), .39 * math.sin(t)) for t in a[:-1]], .006, mir, (0, 0, 0), 'xz', 'toiletglass', 0); bk = H.extrude([(.29 * math.cos(t), .39 * math.sin(t)) for t in a[:-1]], .012, wood, (0, .012, 0), 'xz', 'back', 0)
    m3 = [ico(.02, (0, -.015, .43), carve, 2, (.8, 1, 2.6))] + [H.extrude([(sx * x, z) for x, z in ((.0, .41), (.06, .5), (.17, .53), (.2, .49), (.15, .43), (.12, .41), (.1, .37), (.04, .38))][::sx], .014, carve, (0, -.01, 0), 'xz', 'mothwing', .004) for sx in (-1, 1)] + [CH.tube([(0, -.015, .475), (sx * .03, -.02, .53), (sx * .07, -.02, .555)], [.003] * 3, carve, 5, 'feeler') for sx in (-1, 1)]
    bpy.context.view_layer.update()
    for q in (fr, gl, bk, *m3): q.matrix_world = tilt @ q.matrix_world
    return o + [fr, gl, bk, *m3]

def hatpins(at, cloth, steel):
    x, y, z = at; o = [GL.turn([(.05, 0, 1), (.07, .01), (.075, .03), (.055, .055), (0, .068, 1)], at, cloth, 26, 3, 'cushion')]; rn = random.Random(4); heads = [mat('jetbead', (.012, .01, .014), rough=.06, coat=1.), mat('pearlbead', (.72, .68, .6), rough=.15, coat=.8), mat('amberbead', (.5, .2, .02), rough=.08, coat=1.), mat('garnetbead', (.22, .008, .02), rough=.06, coat=1.)]
    for k in range(9): a, t = k * 2.4, .12 + .3 * rn.random(); d = Vector((math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t))); p = Vector((x, y, z + .045)) + Vector((d.x, d.y, 0)) * .08; q = p + d * rn.uniform(.11, .17); o += [rod(tuple(p), tuple(q), .0013, steel, 5), ico((.008, .0105, .007)[k % 3], tuple(q), heads[k % 4], 2, (1, 1, (1, 1.5, .8)[k % 3]))]
    return o

# ------------------------------------------------------------------------------------------------ the wardrobe and the gowns
def gown(at, ang, m, trim, L=1.34, kind=0):
    """a gown on a hanger: a boned bodice, sleeves, a waist, a skirt in deep folds"""
    def f(u, v):
        a = u * 2 * PI; w = .17 if v < .1 else .17 - .07 * min(1, (v - .1) / .2) if v < .3 else .1 + .12 * ((v - .3) / .7) ** .8; fl = 1 + (.16 * math.sin(a * 9 + kind) + .07 * math.sin(a * 17)) * max(0, v - .3) * 1.4; return Vector((w * fl * math.cos(a), w * (.42 + .2 * max(0, v - .3)) * fl * math.sin(a), -.05 * (1 - abs(math.cos(a))) * (v < .06) - v * L))
    o = [PC._grid('gown', 96, 34, f, m, uv=lambda u, v: (u * 3, v * 3), thick=.005, out=(0, 0, 0))]
    for sx in (-1, 1): o.append(CH.tube(CH.smooth([(sx * .15, 0, -.03), (sx * .215, -.02, -.1), (sx * .21, -.03, -.28), (sx * .2, -.05, -.5)], 6), [.05, .072 if kind % 2 else .05, .04, .03], m, 14, 'sleeve')); o.append(PM.torus(.032, .009, (sx * .2, -.05, -.5), trim, seg=16, minor=6))
    o += [PM.torus(.098, .008, (0, 0, -.3 * L), trim, seg=30, minor=6, scale=(1, .46, 1)), rod((-.19, 0, .0), (.19, 0, .0), .008, mat('hangerwood', (.2, .11, .05), rough=.5), 8), CH.tube([(0, 0, .0), (0, 0, .05), (.018, 0, .075), (0, 0, .095), (-.016, 0, .08)], [.0025] * 3, mat('steelwire', (.5, .5, .5), metal=.8, rough=.3), 5, 'hook')] + [ico(.006, (0, -.075 + .03 * (k > 4), -.06 - .032 * k), trim, 1) for k in range(8)]
    return place(o, at, ang)

def wardrobe(wood, carve, brass, mir, gowns):
    """faces -y, its back at y = 0. 1.5 wide, 2.35 high: the right door shut, the left one open on the gowns"""
    w, d, h = 1.5, .62, 2.3; o = [box((w, .03, h), (0, -.015, h / 2), wood, .004), box((w, d, .12), (0, -d / 2, .06), wood, .012), box((w, d, .05), (0, -d / 2, h - .03), wood, .006), box((w + .1, d + .08, .06), (0, -d / 2 - .02, h + .03), carve, .02), box((w + .18, d + .13, .035), (0, -d / 2 - .03, h + .075), wood, .012), H.extrude([(-.6, 0), (.6, 0), (.46, .07), (.3, .09), (.16, .19), (0, .24), (-.16, .19), (-.3, .09), (-.46, .07)], .05, carve, (0, -d + .0, h + .09), 'xz', 'crest', .01)] + [box((.035, d, h), (q * (w / 2 - .017), -d / 2, h / 2), wood, .006) for q in (-1, 1)]; o += bloom3((0, -d - .03, h + .19), .055, carve, 1, (0, -1, 0))
    def leaf_(mirror): P = [box((w / 2 - .02, .03, h - .22), (0, 0, 0), wood, .006), box((w / 2 - .12, .012, h - .5), (0, -.018, .04), mir if mirror else carve, .004)] + [box((.05, .02, h - .26), (q * (w / 4 - .045), -.022, 0), wood, .006) for q in (-1, 1)] + [box((w / 2 - .06, .02, .06), (0, -.022, q * (h / 2 - .16)), wood, .006) for q in (-1, 1)]; return P
    a = leaf_(True); place(a, (w / 4, -d - .012, .13 + (h - .22) / 2), 0); b = leaf_(False); place(b, (-w / 2 + .01 + math.cos(1.95) * (w / 4), -d - .01 - math.sin(1.95) * (w / 4), .13 + (h - .22) / 2), -1.95); o += a + b + [ico(.016, (.03, -d - .05, 1.15), brass, 2), rod((-w / 2 + .03, -d / 2, h - .16), (w / 2 - .03, -d / 2, h - .16), .011, brass, 10)]
    trims = [mat('jetbead', (.012, .01, .014), rough=.06, coat=1.), mat('goldlace', (.42, .3, .1), rough=.6), mat('bonelace', (.66, .6, .48), rough=.9), mat('garnetbead', (.22, .008, .02), rough=.06, coat=1.)]
    for k, m in enumerate(gowns): o += gown((-.13 - .115 * k, -d / 2, h - .25), PI / 2 - .12 + .1 * (k % 3), m, trims[k % 4], 1.42 - .05 * (k % 3), k)
    return o

# ------------------------------------------------------------------------------------------------ Pip, and the small things
def pip(at, bone, perch_z=0.):
    """a canary's skeleton on his perch: skull and beak, neck, the keel, ribs, wings folded, the little legs. Looks along -y"""
    x, y, z = at; P = lambda a, b, c: (x + a, y + b, z + c); o = [ico(.0125, P(0, -.03, .086), bone, 2, (.85, 1.1, .95)), rod(P(0, -.041, .084), P(0, -.06, .079), .0045, bone, 8, .0006)] + [ico(.0038, P(q * .0092, -.033, .088), mat('socket', (.01, .008, .008), rough=.9), 1) for q in (-1, 1)]
    o += [ico(.0032, P(0, -.022 + .004 * k - .006 * math.sin(k * .6), .078 - .0052 * k), bone, 1) for k in range(7)] + [CH.tube([P(0, -.002, .046), P(0, .012, .05), P(0, .034, .04)], [.0036, .004, .003], bone, 7, 'spine'), H.extrude([(-.02, .036), (-.012, .02), (.01, .016), (.028, .03), (.01, .035)], .0016, bone, P(0, 0, 0), 'yz', 'keel', .0004)]
    for q in (-1, 1):
        o += [CH.tube([P(0, -.004 + .0075 * k, .048), P(q * .0155, -.008 + .0075 * k, .036), P(q * .004, -.012 + .0075 * k, .025)], [.0009] * 3, bone, 5, 'rib') for k in range(5)]
        o += [rod(P(q * .012, -.004, .047), P(q * .018, .018, .034), .0016, bone, 6), rod(P(q * .018, .018, .034), P(q * .016, -.004, .03), .0013, bone, 6), rod(P(q * .016, -.004, .03), P(q * .01, .034, .028), .001, bone, 5), rod(P(q * .006, .016, .034), P(q * .01, .0, .018), .0015, bone, 6), rod(P(q * .01, .0, .018), P(q * .009, .006, .002), .001, bone, 5)] + [rod(P(q * .009, .006, .002), P(q * .009 + d, -.008, .004), .0008, bone, 4) for d in (-.004, 0, .004)]
    return o + [rod(P(d * .004, .034, .04), P(d * .009, .07, .026), .001, bone, 5) for d in (-1, 0, 1)]

def shackle(at, iron, red):
    """an iron ring let into the floor, a chain, and an open cuff lined in red velvet"""
    x, y = at; o = [cyl(.085, .016, (x, y, .008), iron, verts=8), PM.torus(.022, .009, (x, y, .028), iron, rot=(0, PI / 2, 0), seg=18, minor=8), PM.torus(.062, .0095, (x - .035, y, .03), iron, rot=(.42, .25, 0), seg=28, minor=9)]; rn = random.Random(2); p = Vector((x - .1, y, .012)); a = 2.9
    for k in range(13):
        q = p + Vector((math.cos(a), math.sin(a), 0)) * .034; l = PM.torus(.017, .0048, (0, 0, 0), iron, seg=14, minor=6, scale=(1.5, 1, 1)); l.matrix_world = Matrix.Translation(((p + q) / 2) + Vector((0, 0, .003 if k % 2 else .0))) @ Euler((PI / 2 * .78 if k % 2 else .08, 0, a)).to_matrix().to_4x4(); o.append(l); p = q; a += .26 * math.sin(k * .8) + .05
    c = p + Vector((math.cos(a), math.sin(a), 0)) * .075; ring = lambda r, hh, m, a0, a1, ce: PC._grid('cuff', 26, 3, lambda u, v: Vector(ce) + Vector((r * math.cos(a0 + (a1 - a0) * u), r * math.sin(a0 + (a1 - a0) * u), .004 + hh * v)), m, thick=.006, out=(0, 0, 0))
    o += [ring(.058, .05, iron, a + PI - 1.5, a + PI + 1.5, c), ring(.052, .046, red, a + PI - 1.45, a + PI + 1.45, c)]; h = c + Vector((math.cos(a + 1.64), math.sin(a + 1.64), 0)) * .058; c2 = h + Vector((math.cos(a + .5), math.sin(a + .5), 0)) * .058; o += [ring(.058, .05, iron, a - 2.64, a + .36, c2), ring(.052, .046, red, a - 2.6, a + .3, c2), cyl(.008, .06, (h.x, h.y, .03), iron, verts=10)]; return o

def radiator(at, ang, m, n=9, h=.62):
    """a cast-iron radiator on its own feet, a scroll cast on every column"""
    o = []
    for k in range(n): x = (k - (n - 1) / 2) * .068; o += [CH.tube(CH.smooth([(x, -.06, .1), (x, -.065, h * .5), (x, -.06, h - .05), (x, 0, h), (x, .06, h - .05), (x, .065, h * .5), (x, .06, .1), (x, 0, .07), (x, -.06, .1)], 4), [.0225] * 3, m, 10, 'column'), box((.03, .1, h - .2), (x, 0, h / 2), m, .008)]
    o += [CH.tube([((k) * .034 * (n - 1), sy * .05, .1), (k * .034 * (n - 1), sy * .07, .0)], [.02, .018, .024], m, 9, 'foot') for k in (-1, 1) for sy in (-1, 1)] + [rod((.034 * (n - 1) + .03, 0, .1), (.034 * (n - 1) + .12, 0, .1), .013, m, 10), rod((.034 * (n - 1) + .12, 0, .1), (.034 * (n - 1) + .12, 0, -.0), .013, m, 10), GL.turn([(.018, 0, 1), (.02, .03), (.01, .035), (.026, .05), (.024, .062), (0, .066, 1)], (.034 * (n - 1) + .12, 0, .1), m, 14, 2, 'valve')]; return place(o, at, ang)

def lava(at, metal, glow_m, lump):
    """a lava lamp, 1968: a spun metal foot and cap, and what rises and falls between them"""
    x, y, z = at; g = GL.turn([(.042, .0, 1), (.05, .05), (.046, .1), (.026, .215, 1)], (x, y, z + .13), glow_m, 28, 3, 'lavaglass'); g.visible_shadow = False; o = [GL.turn([(.062, 0, 1), (.064, .006), (.036, .07), (.034, .08), (.046, .132, 1)], at, metal, 30, 2, 'foot'), g, GL.turn([(.027, 0, 1), (.02, .05), (0, .052, 1)], (x, y, z + .343), metal, 26, 1, 'cap')]
    for dx, dz, r, s in ((.01, .165, .024, 1.3), (-.012, .225, .019, 1.5), (.006, .285, .014, 1.1), (.0, .14, .034, .5)): b = ico(r, (x + dx, y - .02, z + dz), lump, 2, (1, .8, s)); b.location.y = y - .025 * (1 if dz > .2 else 1.2); b.visible_shadow = False; o.append(b)
    return o
