"""Weird Victorian food (31 Dec 2026, Marie: "add weird Victorian foods to what shows up in the pantry, the fridge, and on the table, finished or unfinished. I want weird Victorian food to be prominent").
Real dishes, all of them: a calf's head being dressed for mock turtle soup, pigeon pie with three of the bird's feet stood in the crust (Mrs. Beeton, 1861: it "shows what kind of pie it is"), jellied eels, sheep's trotters, soused
pig's face, a tipsy hedgehog stuck with almonds, celery in a vase, and a toast sandwich (Mrs. Beeton again, for invalids).
VICTORIAN: single dishes for the icebox (props_icefood.py look | sprite | glb). TABLE: five spreads for the kitchen's table; SLATE: two for the pantry's cold slate (tools/kitchen_victorian.py, tools/pantry_veg.py).
Everything stands on z = 0 at the origin and faces -y."""
import math, os, random, numpy as np, bpy
from mathutils import Vector, Matrix, Euler
from PIL import Image, ImageDraw
import room3d as R, sdf3d as SD, props_spreads as SP, props_china as CH, props_glass as GL, props_medium as PM, props_veg as PV, props_eyes as PE
C, mix, sculpt = SP.C, SP.mix, SP.sculpt
def F(): import props_icefood as IF; return IF
LIGHT = 1.
few = lambda n: max(80, int(n * LIGHT)); step = lambda s: s * (1. if LIGHT >= 1 else 1.35)
def skin(n, rough=.4, coat=.3): return F().skin(n, rough, coat)
def nz(P, f=30., s=0): return F().nz(P, f, s)
M = lambda n, c, **k: bpy.data.materials.get(n) or R.mat(n, c, **k)
def coat(v): return 0 if F().GLB else v
def rz(P, a): c, s = math.cos(a), math.sin(a); return np.stack([P[..., 0] * c + P[..., 1] * s, -P[..., 0] * s + P[..., 1] * c, P[..., 2]], -1)
def only(objs, pre):
    """keep the parts whose names start so, and take the rest out of the scene"""
    k = [o for o in objs if o.name.startswith(pre)]; [bpy.data.objects.remove(o) for o in objs if o not in k]; return k
def scale(objs, k):
    bpy.context.view_layer.update(); S = Matrix.Scale(k, 4)
    for o in objs: o.matrix_world = S @ o.matrix_world
    return objs

def PV_line(P, pts): return F().line(P, pts)

def calfhead(): import props_heads as PH; return PH.calfhead()
def pigface():
    """boiled with calves' feet, pressed and brined, then glazed; a lemon in its mouth"""
    import props_heads as PH; l = PM.ico(.0105, (.07, 0, .0262), M('lemonrind', (.72, .5, .03), rough=.4), 3 if LIGHT >= 1 else 2, (1.25, 1, .92), .06, 2); l.name = 'turned-lemon'; return PH.pigface() + [l]
def pigplate(): F_ = F(); o = PM.place(pigface(), (.0, .004, .0125), -math.pi / 2 + .55); m = M('mustard', (.55, .36, .03), rough=.35); d = PM.ico(.013, (.07, -.05, .0185), m, 2, (1.3, 1, .5), .3, 4); d.name = 'turned-mustard'; return F_.plate(.122) + o + [d] + sum((sprig((x, y, .0165), k) for k, (x, y) in enumerate(((-.066, -.042), (.07, .032), (-.045, .066)))), [])

HN = np.array([.62, 0, -.785]); HC = np.array([.0295, .0088, -.003])      # the way a hoof's sole faces, and its middle
def trotter(seed=0):
    """a sheep's foot, scalded and boiled (1 Jan 2027, Marie, of the first ones: they "almost look like duck's heads"): the sawn shank along -x with its bone showing, the thick joint with two dew claws behind it, and two hooves with the cleft between, at +x. +z is the front of the leg"""
    mir = lambda P: np.stack([P[..., 0], np.abs(P[..., 1]), P[..., 2]], -1); rn = random.Random(seed); sp = rn.uniform(.0, .0016)
    def f(P):
        Q = mir(P); d = SD.cap(P * [1, 1.06, .94], (-.075, 0, .0005), (-.008, 0, .0005), .0112, .0108); d = SD.U(d, SD.ell(P, (-.004, 0, -.0016), (.021, .0146, .0152)), .016)            # shank, and the joint
        d = SD.U(d, SD.cap(P, (-.06, 0, .0085), (-.012, 0, .0085), .0042, .0042), .005); d = SD.U(d, SD.cap(P, (-.06, 0, -.0095), (-.012, 0, -.0115), .0032, .0036), .003)             # the shin's ridge in front, the tendon behind
        d = SD.U(d, SD.cap(Q, (.004, .0066, 0), (.0195, .0086 + sp, -.0012), .0102, .0094), .007); w = P[..., 0] + .25 * P[..., 2] + .004 * nz(P, 60, seed + 1); d = d + .0009 * np.exp(-((w - .0095) / .0013) ** 2) + .0007 * np.exp(-((w - .0045) / .0011) ** 2) + .0006 * np.exp(-((w + .014) / .0013) ** 2) + .0005 * np.exp(-((w + .0195) / .0011) ** 2)      # the toes, and the creases where it bends
        d = d + .0007 * nz(P, 110, seed) + .0016 * nz(P, 42, seed + 3); return np.maximum(d, -.0588 - P[..., 0])
    def col(P, N):
        w = P[:, 0] + .25 * P[:, 2] + .004 * nz(P, 60, seed + 1); c = mix(C(.55, .39, .25), C(.36, .2, .125), .5 + 1.5 * nz(P, 50, seed)); c = mix(c, C(.63, .52, .35), np.clip(nz(P, 34, seed + 5) * 2, 0, .75)); c = mix(c, C(.27, .095, .07), np.clip(nz(P, 40, seed + 8) * 2 - .4, 0, .65)); c = mix(c, c * .7, np.clip(nz(P, 200, seed + 9) * 1.6, 0, 1))
        for x, k in ((.0095, .7), (.0045, .55), (-.014, .5), (-.0195, .4)): c = mix(c, C(.2, .09, .055), k * np.exp(-((w - x) / .0013) ** 2))
        c = mix(c, C(.16, .085, .055), np.clip((P[:, 0] - .0165) * 130, 0, .75)); c = mix(c, C(.14, .05, .035), .8 * np.clip(1 - np.abs(P[:, 1]) / .0028, 0, 1) * (P[:, 0] > .01)); return mix(c, C(.42, .2, .14), np.clip((-.0585 - P[:, 0]) * 900, 0, .8))
    o = [sculpt(f, (-.066, -.0225, -.0215), (.033, .0225, .0205), skin('trotterskin', .46, .2), 1300 if F().GLB else few(3600), .00125 if LIGHT >= 1 or F().GLB else .0015, 'turned-trotter', col)]
    q, m = (6, 16) if F().GLB else (11, 22); W_ = [(-.0603 + .0006 * rn.uniform(-1, 1) * (k < 7), .0118 * (k + 1) / q * 1.0 * math.cos(a * 2 * math.pi / m), .0005 + .0112 * (k + 1) / q * math.sin(a * 2 * math.pi / m)) for k in range(q) for a in range(m)] + [(-.0592, 0, .0005)]; e = GL._mesh(W_, [(k * m + a, (k + 1) * m + a, (k + 1) * m + (a + 1) % m, k * m + (a + 1) % m) for k in range(q - 1) for a in range(m)] + [(q * m, a, (a + 1) % m) for a in range(m)], skin('trottercut', .4, .3), (0, 0, 0), True, 'turned-trotter-cut')
    if e.data.polygons[m * 4].normal.x > 0: e.data.flip_normals()
    def sawn(P, N): r = np.hypot(P[:, 1], P[:, 2] - .0005) + .0009 * nz(P, 160, seed); c = mix(C(.4, .13, .09), C(.6, .36, .24), .5 + 1.2 * nz(P, 190, 3)); c = mix(c, C(.78, .7, .52), np.clip((.0078 - r) * 1500, 0, 1)); return mix(c, C(.3, .09, .06), np.clip((.0045 - r) * 1500, 0, 1))
    SP.paint(e, sawn); o.append(e)                                                            # the sawn end: bone, and the marrow in it
    def horn(P, N): c = mix(C(.045, .03, .023), C(.1, .068, .045), np.clip(.5 + 1.1 * nz(P * [1, .3, .3], 190, 4), 0, 1)); c = mix(c, C(.3, .21, .13), np.clip((.0235 - P[:, 0] - .5 * P[:, 2]) * 260, 0, .8) * (P[:, 0] > .008)); return mix(c, C(.34, .27, .19), np.clip((N @ HN - .8) * 6, 0, .75))
    for q in (1, -1):
        def hoof(P, q=q): Q = P * [1, q, 1]; e = Q - HC - [0, sp, 0]; d = SD.ell(Q, HC + [0, sp, 0], (.0205, .0112, .0135)); d = SD.I(d, e @ HN - .0062, .0015); d = SD.I(d, .0013 - Q[..., 1] + .04 * (P[..., 0] - .046), .001); return np.maximum(d, .0205 - P[..., 0] - .42 * (P[..., 2] + .003)) + .0003 * nz(P * [1, .3, .3], 170, 4)
        o.append(sculpt(hoof, (.01, min(0, q * .026), -.021), (.054, max(0, q * .026), .016), skin('hoofhorn', .42, .25), 180 if F().GLB else few(620), .0011 if LIGHT >= 1 or F().GLB else .0014, 'turned-trotter-hoof', horn)); o += [sculpt(lambda P, q=q: SD.cap(P, (-.007, q * .0076, -.0112), (-.001, q * .0088, -.0162), .0046, .003), (-.012, min(0, q * .016), -.023), (.006, max(0, q * .016), -.006), skin('hoofhorn', .42, .25), 140 if LIGHT >= 1 and not F().GLB else 70, .0013, 'turned-trotter-claw', horn)]
    return o
def feet(n=6, k=1., z=.0325, seed=5):
    """a heap of them: three side by side, heads to tails, and the rest across the top, hooves outward"""
    rnd = random.Random(seed); o = []
    for i in range(n):
        low = i < 3; fl = i % 2; roll = (.45, -.55, 2.5, .2, -.5, .3, .1)[i % 7] + rnd.uniform(-.12, .12)
        if low: a = (math.pi if fl else 0) + rnd.uniform(-.13, .13); p = ((.008 if not fl else -.008) * k, (i - 1) * .037 * k, z)
        else: j = i - 3; a = (1.4, 1.5 + math.pi, 1.62)[j] + rnd.uniform(-.1, .1); p = (((-.037, .001, .039) if n > 5 else (-.022, .024))[j] * k, (-.006, .006, -.004)[j] * k, z + .0265 * k)
        o += PM.place(scale(trotter(i + 20), k), p, a, (roll, 0, 0))
    return o
def trotters(n=6):
    F_ = F(); o = F_.enamel(.095, .03); rnd = random.Random(5); L = M('parsleyliquor', (.42, .45, .2), rough=.15, coat=coat(.7)); o.append(SP.radial([lambda a: (.02 + 0 * a, .019), lambda a: (.078 + 0 * a, .019), lambda a: (.081 + 0 * a, .0175)], 48, L, 'turned-liquor')); o += feet(n)
    for k in range(26): a, r = rnd.uniform(0, 6.28), rnd.uniform(.01, .072); q = R.box((.0045, .003, .0007), (r * math.cos(a), r * math.sin(a), .0197), F_.M('parsley', (.07, .2, .04), rough=.6), .0002, rot=(0, rnd.uniform(-.3, .3), rnd.uniform(0, 3))); q.name = 'turned-parsley'; o.append(q)
    return o

def birdfoot(seed=0):
    import props_dishes as D; return D.birdfoot(seed)
def pigeonpie(r=.092):
    import props_dishes as D; return D.pigeonpie(r)

def jelliedeels(sized=True):
    import props_dishes as D; return D.jelliedeels(sized)
def eel(pts, r=.0135, seed=0):
    import props_dishes as D; return D.eel(pts, r, seed)

def hedgehog(s=1.):
    import props_dishes as D; return D.hedgehog(s)
def sprig(at, seed=1, k=1.):
    import props_dishes as D; return D.parsley(at, seed, k)
def hogplate():
    F_ = F(); cu = M('custard', (.82, .62, .2), rough=.2, coat=coat(.6)); return F_.plate(.122) + [SP.radial([lambda a: (.02 + 0 * a, .0145), lambda a: (.078 + .006 * np.sin(3 * a) + .003 * np.sin(8 * a), .014), lambda a: (.084 + .006 * np.sin(3 * a) + .003 * np.sin(8 * a), .0128)], 64, cu, 'turned-custard')] + PM.place(hedgehog(), (-.004, 0, .013), -.55) + sprig((-.07, -.052, .016), 3)

# ---- for the table
def toastsandwich():
    import props_dishes as D; return D.toastsandwich()
def toastrack(silver):
    import props_dishes as D; return D.toastrack(silver)
def celeryvase():
    g = GL.glass_m('spiritglass-celery', (.72, .8, .78)); wat = M('vasewater', (.4, .46, .42), rough=.05); o = [GL.turn([(0, 0, 1), (.042, 0, 1), (.043, .004), (.014, .014), (.012, .03), (.03, .046), (.041, .09), (.042, .15), (.05, .178, 1), (.0485, .178, 1), (.0395, .15), (.038, .09), (.026, .052), (0, .046, 1)], (0, 0, 0), g, 30 if LIGHT >= 1 else 20, 3, 'turned-celeryvase')]; m = SP.coloured('celerystalk', .35, .3); rnd = random.Random(4)
    for k in range(8):
        a = k * .785; r = .024 if k else 0; lean = rnd.uniform(.02, .042); p0 = Vector((r * .7 * math.cos(a), r * .7 * math.sin(a), .056)); p1 = Vector((r * 1.1 * math.cos(a), r * 1.1 * math.sin(a), .16)); p2 = Vector(((r + lean) * math.cos(a), (r + lean) * math.sin(a), .245 + rnd.uniform(-.02, .02))); q = CH.tube(CH.smooth([p0, p1, p2], 4), [.0088, .0078, .004], m, 9, 'tube-celery'); SP.paint(q, lambda P, N: mix(C(.72, .78, .5), C(.36, .54, .16), np.clip((P[:, 2] - .08) * 7 + .12 * np.sin(np.arctan2(N[:, 0], N[:, 1]) * 7), 0, 1))); o.append(q)
        import props_dishes as D; o += D.celeryleaves(p2, (p2 - p1).normalized(), a, rnd)
    return o
def jellyglass(col=(.62, .3, .03), k=0):
    import props_dishes as D; return D.jellyglass(col, k)
def soupplate(w):
    import props_dishes as D; return D.soupplate(w)

def tub(w):
    """a pot of live eels, one of them leaving"""
    X = SP.gen_textures(); tub = SP.pot((0, 0, 0), .15, .125, M('graniteware', (.13, .2, .3), rough=.25, coat=.6, tex=X['plaster'], scale=9, amt=.7), M('sinkenamel2', (.8, .8, .76), rough=.15, coat=.7), M('eelwater', (.05, .06, .045), rough=.05, coat=1.), .1); rnd = random.Random(6); E = []
    for k in range(7): a = k * .9; E += eel([(.09 * math.cos(a), .09 * math.sin(a), .09), (.1 * math.cos(a + .8), .1 * math.sin(a + .8), .104), (.05 * math.cos(a + 1.9), .05 * math.sin(a + 1.9), .112), (.07 * math.cos(a + 3.0), .07 * math.sin(a + 3.0), .108), (.078 * math.cos(a + 3.6), .078 * math.sin(a + 3.6), .109 + .004 * (k % 2))], .0125, k)
    E += eel([(.02, .04, .1), (.1, -.0, .128), (.158, -.035, .13), (.2, -.06, .06), (.235, -.08, .0135), (.31, -.06, .0125), (.37, -.11, .0125), (.44, -.09, .0125), (.49, -.13, .0135)], .0135, 9); return tub + E
def table(w):
    """{name: parts}, each about its own middle: +y is away from the visitor, 5 ft 6 along x is all there is"""
    global LIGHT; F_ = F(); X = SP.gen_textures(); LIGHT = PV.LIGHT = .42; silver = M('forknickel', (.6, .6, .58), metal=1, rough=.22); elm = M('breadboard', (.4, .25, .12), rough=.7, tex=X['wood'], scale=2.2, amt=.45); steel = M('knifesteel', (.46, .47, .48), metal=.95, rough=.28, tex=X['scratch'], scale=6, amt=.25); haft = M('knifehaft', (.11, .05, .025), rough=.45, tex=X['woodv'], scale=5, amt=.4); slip = M('albanyslip', (.085, .04, .02), rough=.22, coat=.7, tex=X['plaster'], scale=5, amt=.35); S = {}; pl = lambda r, x, y: CH.plate((x, y, 0), r, w, segs=30); at = lambda o, x, y, z=0., a=0.: PM.place(o, (x, y, z), a); par = lambda x, y, z, s: sprig((x, y, z), s)
    S['morning2'] = pl(.145, -.02, -.07) + at(scale(toastsandwich(), 1.3), -.02, -.07, .0105, .25) + at(scale(toastrack(silver), 1.2), .3, .08, 0, .35) + at(scale(trotters(5), 1.35), -.38, .03, 0, .4) + CH.cup((.24, -.19, 0), w, -.6) + SP.knife((-.02, -.27, .002), .2, .22, steel, haft)
    S['midday2'] = SP.board((-.05, .0, 0), .0, .52, .36, elm) + at(scale(calfhead(), 1.08), -.06, .0, .0075, -.62) + SP.knife((-.02, -.24, .002), .1, .33, steel, haft) + at(F_.enamel(.09, .045), .38, -.05) + at(scale(only(F_.brain(), 'turned-brain'), .62), .38, -.05, -.034, .5) + par(.12, -.13, .022, 1) + par(-.24, -.15, .022, 2) + par(.17, .1, .022, 3) + at(PM.open_book((0, 0, 0), 0, bookpage()), -.5, .02, 0, .28)
    S['afternoon2'] = cakestand(w) + at(hedgehog(1.5), 0, 0, .107, -.5) + at(celeryvase(), -.3, .07) + at(scale(jellyglass((.62, .3, .03), 0), 1.2), .2, -.13) + at(scale(jellyglass((.5, .02, .04), 1), 1.2), .27, -.05) + at(scale(jellyglass((.62, .3, .03), 0), 1.2), .3, -.16) + CH.teapot((.42, .08, 0), w, 2.6) + CH.cup((-.2, -.18, 0), w, -.8)
    S['evening2'] = at(scale(pigeonpie(.1), 1.6), -.04, .03) + at(scale(jelliedeels(), 1.25), .35, -.05) + at(scale(soupplate(w), 1.15), -.4, -.04) + SP.fork((-.2, -.2, 0), .1, silver)
    S['night2'] = at(tub(w), -.12, .02) + pl(.135, -.42, -.04) + at(scale(pigface(), 1.15), -.42, -.04, .009, -math.pi / 2 + 1.05) + SP.cleaver((.12, -.2, 0), .3, steel, haft)
    LIGHT = PV.LIGHT = 1.; return S
def cakestand(w): return [GL.turn([(0, 0, 1), (.075, 0, 1), (.076, .006), (.03, .018), (.018, .05), (.024, .085), (.06, .097), (.155, .1, 1), (.158, .104), (.155, .108, 1), (.14, .105), (0, .104, 1)], (0, 0, 0), w['glaze'], 40, 2, 'turned-cakestand')]
def bookpage():
    """two pages of a receipt book; the words are ours, set to be seen and not read"""
    ims = []
    for n in range(2):
        im = Image.new('RGB', (700, 960), (222, 208, 172)); d = ImageDraw.Draw(im); ink = (56, 38, 24); d.text((350, 70), ('MOCK TURTLE.', 'TO DRESS A HEAD.')[n], font=GL.FELL('c', 54), fill=ink, anchor='mm'); d.line((250, 112, 450, 112), fill=ink, width=2); rnd = random.Random(n); y = 160
        while y < 880:
            x = 70 + (30 if rnd.random() < .15 else 0); e = 630 if rnd.random() > .15 else rnd.randint(200, 560)
            while x < e: q = rnd.randint(18, 70); d.rounded_rectangle((x, y, min(x + q, e), y + 9), 4, fill=(96, 76, 54)); x += q + 12
            y += 30
        d.ellipse((430, 640, 560, 760), outline=(170, 120, 70), width=9); p = os.path.join(SP.TEX, 'receipt-%d.png' % n); im.save(p); ims.append(p)
    return ims
def slatedish(): return F().enamel(.105, .04) + feet(6, 1.15, .036, 9)
def slate(w):
    """two more for the pantry's cold slate"""
    global LIGHT; LIGHT = PV.LIGHT = .42; F_ = F(); X = SP.gen_textures(); o = slatedish(); rnd = random.Random(1)
    slip = M('albanyslip', (.085, .04, .02), rough=.22, coat=.7, tex=X['plaster'], scale=5, amt=.35); iron = M('castiron', (.05, .05, .054), rough=.33, metal=.8); q = [GL.turn([(0, 0, 1), (.075, 0, 1), (.082, .01), (.088, .06), (.084, .115), (.09, .124, 1), (.09, .13, 1), (.08, .13, 1), (.076, .11), (.07, .02), (0, .014, 1)], (0, 0, 0), slip, 26, 2, 'turned-eelcrock')] + CH.plate((0, 0, .122), .098, w, segs=26)
    import props_dishes as D; q += PM.place(D.flatiron(iron), (-.004, 0, .1365), .5) + eel([(.05, .02, .1), (.078, -.01, .128), (.1, -.03, .13), (.112, -.05, .1), (.118, -.075, .062)], .0115, 3)
    at = lambda v, x, y, k=1.: PM.place(scale(v, k), (x, y, 0), 0); a = at(o, .13, -.04, 1.3) + at(pigeonpie(.1), -.24, .0, 1.5); b = at(q, .12, .02, 1.3) + at(cakestand(w) + PM.place(hedgehog(1.35), (0, 0, .115), -.4), -.26, .02); LIGHT = PV.LIGHT = 1.; return [a, b]

def toastplate(): return F().plate(.112) + PM.place(toastsandwich(), (0, 0, .0125), .3)
VICTORIAN = dict(pigeonpie=lambda: pigeonpie(), eels=jelliedeels, hedgehog=hogplate, trotters=lambda: PM.place(trotters(), (0, 0, 0), -.85), pigface=pigplate, toastsandwich=toastplate)
