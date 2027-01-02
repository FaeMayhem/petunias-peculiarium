"""The morsels you can offer to the tentacle in Petunia's kitchen, and the lost things it pays with (1 Jan 2027, Marie: "can we offer tidbits of the food to the tentacle when it comes up?"). Made with the same food as stands on the
table, one of each, all on one sheet so that the page fetches one file.
    python3 tools/props_tidbits.py [name ...]      renders (the named ones again, or all), then lays out assets/rooms/tidbits.webp; the order of NAMES is the order in KITCHEN.tidbits.sheet in assets/house3d/house.js"""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from PIL import Image
from mathutils import Matrix, Vector, Euler
import props3d as P3, room3d as R, sdf3d as SD, props_spreads as SP, props_china as CH, props_glass as GL, props_medium as PM, props_icefood as IF, props_victorian as VI, props_dishes as D, props_heads as PH
C, mix, nz, sk = SP.C, SP.mix, IF.nz, IF.skin
def sc(f, r, m, c, n=5000, st=.0011, nm='turned-bit'): return [SP.sculpt(f, tuple(-v for v in r), r, m, n, st, nm, c)]
def chunk(r, seed, k=.25, flat=1.): return lambda P: SD.ell(P, (0, 0, 0), r) + k * min(r) * nz(P, .55 / max(r), seed) + .06 * min(r) * nz(P, 2.4 / max(r), seed + 1)
def blob(r, c0, c1, seed=0, rough=.35, coat=.5, k=.3, f=70): e = tuple(v * 1.35 for v in r); return sc(chunk(r, seed, k), e, sk('bit%d' % seed, rough, coat), lambda P, N: mix(C(*c0), C(*c1), .5 + 1.2 * nz(P, f, seed)))
def egg():
    f = lambda P: SD.ell(P * np.array([1 + 0, 1, 1]) / np.stack([1 + .0 * P[..., 0], 1 - 3.2 * P[..., 0], 1 - 3.2 * P[..., 0]], -1), (0, 0, 0), (.029, .0215, .0215)); return sc(f, (.034, .03, .03), sk('eggshell', .45, .1), lambda P, N: mix(C(.72, .5, .33), C(.6, .36, .2), .5 + nz(P, 160, 1)))
def butter(): return [R.box((.04, .032, .017), (0, 0, 0), R.mat('butter', (.82, .64, .2), rough=.42, coat=.15), .003)]
def bread(): return PM.place(D.slice_(.06, .062, .016, 3), (0, 0, 0), .5, (.9, 0, 0))
def beet():
    o = GL.turn([(0, 0, 1), (.024, 0, 1), (.0265, .004), (.024, .008, 1)] + [(.024 - .0024 * k, .0082) for k in range(1, 10)] + [(0, .0082, 1)], (0, 0, 0), SP.coloured('bitbeet', .18, .8), 44, 1, 'turned-bit'); SP.paint(o, lambda P, N: mix(C(.3, .012, .07), C(.1, .003, .025), .5 + .5 * np.sin(np.hypot(P[:, 0], P[:, 1]) * 1400))); return PM.place([o], (0, 0, 0), 0, (.95, 0, 0))
def toast(): return VI.scale(PM.place(D.slice_(.06, .062, .009, 1, False, (.8, 1)) + PM.place(D.slice_(.058, .06, .009, 2, True, (.8, 1)), (0, 0, .0095)) + PM.place(D.slice_(.06, .062, .009, 3, False, (.8, 1)), (0, 0, .019)), (0, 0, 0), .8), 1.)
def feather():
    V, F = [], []; q = R.mat('featherwhite', (.86, .85, .8), rough=.9); ln = lambda t: Vector((.055 * (t * 2 - 1), 0, .012 * math.sin(t * 2.6))); rn = random.Random(4)
    for s in (1, -1):
        for k in range(64): t = .2 + .78 * k / 63; p = ln(t); w = .0125 * math.sin(math.pi * min(1, (t - .12) * 1.08)) ** .6 * rn.uniform(.86, 1.05) + .001; a = Vector((.011 + rn.uniform(-.001, .001), s * w, .0016 * rn.uniform(-1, 1))); i = len(V); V += [p, p + Vector((.0021, 0, 0)), p + a + Vector((.0012, 0, 0)), p + a]; F.append((i, i + 1, i + 2, i + 3))
    o = GL._mesh([tuple(v) for v in V], F, q, (0, 0, 0), False, 'turned-bit'); st = CH.tube([ln(t / 12) for t in range(13)], [.0012, .001, .0004], R.mat('quill', (.75, .66, .48), rough=.4), 6, 'tube-quill'); return PM.place([o, st], (0, 0, 0), .5, (-.95, 0, 0))
def onion(): return PM.place([PM.torus(.021, .0032, (0, 0, 0), R.mat('onionring', (.82, .74, .66), rough=.15, coat=.8), seg=44, minor=10, scale=(1, .88, 1.5)), PM.torus(.0145, .0026, (.001, 0, .002), R.mat('onionring2', (.74, .5, .62), rough=.15, coat=.8), seg=40, minor=10, scale=(1, .92, 1.5))], (0, 0, 0), .2, (.95, 0, 0))
def liver():
    f = lambda P: np.maximum(np.hypot(P[..., 0] / 1.5, P[..., 1] + .006 * np.sin(P[..., 0] * 70)) - .02 * (1 + .45 * nz(P * [1, 1, 0], 32, 5)), np.abs(P[..., 2] - .006 * np.sin(P[..., 0] * 60 + P[..., 1] * 50)) - .0052) + .0005 * nz(P, 140, 3)
    return PM.place(sc(f, (.042, .032, .016), sk('bitliver', .14, .9), lambda P, N: mix(mix(C(.2, .035, .022), C(.1, .014, .01), .5 + 1.3 * nz(P, 60, 2)), C(.3, .09, .06), np.clip(nz(P, 150, 4) * 2, 0, .5)), 9000, .001), (0, 0, 0), .35, (.8, 0, 0))
def tripe():
    f = lambda P: np.maximum(np.abs(P[..., 2] - .008 * np.sin(P[..., 0] * 90) - .005 * np.sin(P[..., 1] * 110)) - .0032, np.hypot(P[..., 0] / 1.35, P[..., 1]) - .021 + .003 * nz(P, 60, 2)) - .0022 * np.clip(np.abs(np.sin(P[..., 0] * 480 + 260 * P[..., 1]) * np.sin(P[..., 1] * 520 - 200 * P[..., 0])) * -2 + .9, 0, 1); return PM.place(sc(f, (.036, .028, .022), sk('bittripe', .4, .4), lambda P, N: mix(C(.68, .56, .4), C(.5, .36, .22), .5 + nz(P, 90, 3)), 14000, .0009), (0, 0, 0), .2, (.8, 0, 0))
def brain(): return [VI.scale(VI.only(IF.brain(), 'turned-brain'), .36)[0]] if 1 else []
def tongue(): f = lambda P: np.maximum(SD.cap(P * [1, 1, .9], (-.016, 0, 0), (.014, 0, 0), .0195, .0125), np.abs(P[..., 2]) - .0045) + .0004 * nz(P, 260, 2); return PM.place(sc(f, (.038, .022, .008), sk('bittongue', .3, .5), lambda P, N: mix(mix(C(.48, .2, .16), C(.34, .11, .09), .5 + nz(P, 120, 1)), C(.62, .46, .36), np.clip((np.hypot(P[:, 1], P[:, 0] * .5) - .0125) * 300, 0, 1))), (0, 0, 0), .4, (.95, 0, 0))
def scone():
    s = GL.turn([(0, 0, 1), (.022, 0, 1), (.0245, .005), (.023, .011), (.025, .017), (.0225, .024), (.012, .0275), (0, .028, 1)], (0, 0, 0), SP.coloured('bitcrust', .6, 0), 30, 4, 'turned-bit')
    for v in s.data.vertices: v.co *= 1 + .05 * nz(np.array([v.co[:]]), 55, 2)[0]
    SP.paint(s, lambda P, N: mix(C(.74, .56, .3), C(.34, .14, .035), np.clip((P[:, 2] - .016) * 90, 0, 1) * (.8 + .6 * nz(P, 90, 1)))); o = [s]
    for k in range(9): a = k * 2.4; c = PM.ico(.0024, (.023 * math.cos(a), .023 * math.sin(a), .007 + .0016 * k), R.mat('currant', (.02, .01, .012), rough=.35), 2, (1, 1, .8), .2, k); o.append(c)
    return o
def wedge(tag=False):
    f = lambda P: np.maximum(np.maximum(np.abs(P[..., 2] - .002 * np.cos(P[..., 0] * 60)) - .0125, np.maximum(P[..., 1] * .92 - .39 * (P[..., 0] + .03), -P[..., 1] * .92 - .39 * (P[..., 0] + .03))), np.hypot(P[..., 0] + .03, P[..., 1]) - .062) + .0006 * nz(P, 150, 2)
    def col(P, N): top = (np.abs(P[:, 2]) > .0095) | (np.hypot(P[:, 0] + .03, P[:, 1]) > .0575); cr = mix(C(.62, .33, .1), C(.3, .11, .025), .5 + 1.1 * nz(P, 70, 3)); me = mix(C(.24, .09, .045), C(.1, .03, .018), .5 + 1.5 * nz(P, 170, 5)); return np.where(top[:, None], cr, me)
    o = PM.place(sc(f, (.036, .026, .016), sk('bitpie', .5, .2), col, 9000, .001), (0, 0, 0), 2.5, (.25, 0, 0))
    if tag:
        from PIL import ImageDraw
        im = Image.new('RGB', (360, 190), (206, 186, 142)); d = ImageDraw.Draw(im); d.rectangle((10, 10, 349, 179), outline=(90, 60, 34), width=5); d.text((180, 95), 'DO NOT', font=GL.FELL('c', 72), fill=(44, 26, 16), anchor='mm'); q = '/tmp/tid/tag.png'; im.save(q); m = R.mat('tagpic', (1, 1, 1), rough=.9); nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(q); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        g = GL._mesh([(-.021, 0, -.011), (.021, 0, -.011), (.021, 0, .011), (-.021, 0, .011)], [(0, 1, 2, 3)], m, (0, 0, 0), False, 'turned-tag', [[(0, 0), (1, 0), (1, 1), (0, 1)]]); o += PM.place([g], (.002, -.034, .004), .12)
    return o
def jelly():
    f = lambda P: np.maximum(np.hypot(P[..., 0], P[..., 1]) - (.0225 - .2 * P[..., 2]) * (1 + .1 * np.cos(8 * np.arctan2(P[..., 1], P[..., 0]))), np.abs(P[..., 2]) - .015); return sc(lambda P: f(P) - .001, (.031, .031, .018), sk('bitjelly', .05, 1.), lambda P, N: mix(C(.42, .012, .03), C(.18, .003, .012), .55 - 14 * P[:, 2]), 9000, .001)
def hog():
    o = VI.only(D.hedgehog(), 'turned-') ; VI.scale(o, .42); return PM.place(o, (0, 0, 0), -.5)
def celery():
    m = SP.coloured('bitcelery', .35, .3); q = CH.tube(CH.smooth([(-.034, 0, -.006), (0, 0, .001), (.016, 0, .006)], 5), [.0088, .008, .0055], m, 16, 'tube-celery'); SP.paint(q, lambda P, N: mix(C(.76, .82, .54), C(.34, .54, .15), np.clip((P[:, 0] + .03) * 18 + .2 * np.sin(np.arctan2(N[:, 2], N[:, 1]) * 9), 0, 1))); return [q] + D.celeryleaves(Vector((.02, 0, .008)), Vector((1, 0, .4)).normalized(), 0, random.Random(3), 4)
def slab(c0, c1, rim, seed, r=.03): f = lambda P: np.maximum(np.hypot(P[..., 0] / 1.15, P[..., 1]) - r * (.82 + .25 * nz(P * [1, 1, 0], 26, seed)), np.abs(P[..., 2]) - .0042) + .0006 * nz(P, 210, seed); return PM.place(sc(f, (r * 1.35, r * 1.2, .008), sk('slab%d' % seed, .3, .5), lambda P, N: mix(mix(C(*c0), C(*c1), .5 + 1.3 * nz(P * [1, 3, 1], 70, seed)), C(*rim), np.clip((np.hypot(P[:, 0] / 1.15, P[:, 1]) / (r * (.82 + .25 * nz(P * [1, 1, 0], 26, seed))) - .84) * 12, 0, 1))), (0, 0, 0), .3, (.95, 0, 0))
def roast(): return slab((.42, .15, .1), (.56, .27, .18), (.13, .045, .02), 21)
def kidney(): f = lambda P: SD.S(SD.ell(P, (0, 0, 0), (.029, .019, .015)), SD.ell(P, (.002, .02, 0), (.011, .01, .03)), .007) + .0007 * nz(P, 90, 2); return PM.place(sc(f, (.034, .024, .019), sk('bitkidney', .14, .9), lambda P, N: mix(C(.3, .06, .04), C(.16, .025, .02), .5 + 1.1 * nz(P, 70, 5))), (0, 0, 0), 2.9)
def potato(): return blob((.026, .021, .019), (.62, .4, .14), (.28, .12, .03), 7, .5, .15, .25, 55)
def heart():
    """a thick piece cut out of it: muscle in bands, a rind of fat, and the end of a great vessel"""
    hole = lambda P: np.hypot(P[..., 0] - .006, P[..., 2] - .006) - .0062; f = lambda P: np.maximum(np.maximum(SD.ell(P, (0, .012, 0), (.03, .032, .025)) + .003 * nz(P, 40, 2), -P[..., 1] - .008), -np.maximum(hole(P), P[..., 1] - .012)) + .0005 * nz(P, 180, 3)
    def col(P, N): face = np.clip((-P[:, 1] - .0066) * 1500, 0, 1); m = mix(C(.36, .05, .04), C(.2, .02, .018), .5 + .5 * np.sin(np.hypot(P[:, 0] * .8, P[:, 2]) * 900 + 5 * nz(P, 40, 7))); d = SD.ell(P, (0, .012, 0), (.03, .032, .025)); m = mix(m, C(.74, .6, .38), np.clip((d + .0042) * 700, 0, 1)); out = mix(C(.3, .05, .04), C(.72, .56, .34), np.clip(nz(P, 45, 9) * 3 + .2, 0, 1)); c = mix(out, m, face); return mix(c, C(.62, .42, .32), np.clip(1 - np.abs(hole(P)) / .0016, 0, .9) * face)
    return PM.place(sc(f, (.036, .05, .032), sk('bitheart', .2, .8), col, 12000, .0011), (0, 0, 0), .35, (-.1, 0, 0))
def pigeonfoot(): return PM.place(D.birdfoot(1), (0, 0, -.012), .5)
def eelround(): return VI.scale(PM.place(D.eelchunk(.0125, .016, 2), (0, 0, 0), .35, (1.15, 0, 0)), 1.5)
def meatball(): return blob((.018, .0175, .017), (.44, .24, .1), (.24, .1, .035), 41, .5, .2, .16, 130)
def lemon():
    lm = SP.coloured('bitlemon', .25, .4); l = SP.radial([(lambda a, t=t: (.024 * t + 0 * a, .002 + 0 * a)) for t in (.1, .3, .55, .78, .86, .9, 1.)] + [lambda a: (.024 + 0 * a, -.002), lambda a: (.012 + 0 * a, -.002)], 60, lm, 'turned-bit')
    def lc(P, N): r = np.hypot(P[:, 0], P[:, 1]) / .024; seg = np.abs(np.sin(np.arctan2(P[:, 1], P[:, 0]) * 4.5)); c = mix(C(.86, .78, .5), C(.8, .6, .1), np.clip(seg * 5 - .6, 0, 1) * (r < .82) * (r > .12)); return mix(c, C(.8, .52, .02), np.clip((r - .9) * 14, 0, 1))
    SP.paint(l, lc); return PM.place([l], (0, 0, 0), .3, (.95, 0, 0))
def leech(): return [SP.leech([(-.03, 0, 0), (-.014, .004, .006), (.0, -.002, .002), (.014, .003, .007), (.028, 0, .014)], .0068, R.mat('leechskin', (.04, .045, .022), rough=.14, coat=1.))]
def brined():
    """something out of the crock. Nobody says what: it has a stalk, or a wrist, and five lobes"""
    def f(P):
        d = SD.cap(P, (-.03, 0, 0), (-.008, 0, 0), .0075, .0105)
        for k in range(5): a = (k - 2) * .42; d = SD.U(d, SD.cap(P, (-.004, .004 * (k - 2), 0), (.012 + .014 * math.cos(a), .0235 * math.sin(a) * 1.05, .003 * math.sin(k * 2.)), .0062, .0046), .004)
        return d + .0009 * nz(P, 120, 3) + .0006 * np.sin(P[..., 0] * 900)
    return PM.place(sc(f, (.042, .036, .016), sk('bitbrined', .14, .9), lambda P, N: mix(mix(C(.46, .42, .17), C(.27, .26, .08), .5 + 1.3 * nz(P, 70, 3)), C(.6, .54, .32), np.clip(nz(P, 190, 5) * 2, 0, .5)), 12000, .0011), (0, 0, 0), .4, (.75, 0, 0))
def smallbone(): return [SP.bone((0, 0, 0), -.35, .066, .0052, R.mat('drybone', (.76, .68, .5), rough=.55))]
def marrow(): return PM.place(SP.marrow((0, 0, -.022), .3, .02, .042, R.mat('drybone', (.72, .64, .47), rough=.6), R.mat('marrowpith', (.55, .2, .13), rough=.4, coat=.3)), (0, 0, 0), 0, (.35, 0, 0))
def eel(): return D.eel([(-.055, 0, 0), (-.032, .01, .01), (-.008, -.004, -.004), (.014, .006, .006), (.022, .004, .008)], .0062, 3)
def pigear():
    Q = PH.PEAR; f = lambda P: PH.pig_ear(P + Q)[0]; return PM.place(sc(f, (.055, .06, .055), sk('bitear', .36, .45), lambda P, N: mix(mix(C(.34, .13, .045), C(.15, .045, .016), .5 + 1.2 * nz(P, 50, 2)), C(.45, .2, .08), np.clip(N[:, 0] * .8, 0, .7)), 6000, .0013), (0, 0, 0), 1.1)
def beans():
    m = R.mat('bakedbean', (.27, .08, .02), rough=.2, coat=.8); s = R.mat('forknickel', (.6, .6, .58), metal=1, rough=.22); o = [GL.turn([(0, -.004, 1), (.012, -.002), (.019, .005), (.0182, .0054, 1), (0, -.0025, 1)], (0, 0, 0), s, 30, 2, 'turned-spoon'), CH.tube(CH.smooth([(.018, 0, .005), (.035, 0, .012), (.062, 0, .012)], 4), [.002, .002, .0035], s, 8, 'tube-spoon')]; rn = random.Random(3)
    for k in range(15): a = k * 2.4; q = .013 * math.sqrt(k / 15); b = PM.ico(.0052, (q * math.cos(a), q * math.sin(a), .006 + .0035 * (k < 5)), m, 2, (1.3, .8, .75)); b.rotation_euler = (rn.uniform(-.4, .4), 0, rn.uniform(0, 3)); o.append(b)
    return PM.place(o, (-.014, 0, 0), .4)
def brownbread(): r = .027; o = GL.turn([(0, 0, 1), (r * .97, 0, 1), (r, .006), (r * .97, .0115, 1)] + [(r * (.97 - .1 * k), .0118) for k in range(1, 9)] + [(0, .0118, 1)], (0, 0, 0), SP.coloured('bitbrown', .7, .05), 50, 1, 'turned-bit'); SP.paint(o, lambda P, N: mix(mix(C(.2, .085, .03), C(.11, .04, .014), .5 + 1.4 * nz(P, 190, 2)), C(.07, .022, .008), np.clip((np.hypot(P[:, 0], P[:, 1]) - r * .93) * 900, 0, 1))); return PM.place([o], (0, 0, 0), .3, (.9, 0, 0))
# ---- what it pays with
brass = lambda: R.mat('bitbrass', (.62, .42, .13), metal=1, rough=.28)
def g_spoon(): s = R.mat('forknickel', (.6, .6, .58), metal=1, rough=.2); b = GL.turn([(0, -.004, 1), (.009, -.003), (.0135, .002), (.0128, .0024, 1), (0, -.0028, 1)], (0, 0, 0), s, 30, 2, 'turned-spoon'); b.scale = (1.45, 1, 1); return PM.place([b, CH.tube(CH.smooth([(.018, 0, .002), (.03, 0, .008), (.06, 0, .005), (.078, 0, .0055)], 5), [.0021, .0015, .002, .0042], s, 9, 'tube-spoon')], (-.028, 0, 0), .45)
def g_button(): m = brass(); o = [GL.turn([(0, 0, 1), (.019, 0, 1), (.021, .002), (.0195, .0045), (.016, .0042), (.0148, .003), (.008, .0052), (0, .006, 1)], (0, 0, 0), m, 48, 3, 'turned-button')]; a = [CH.tube([(-.0055, 0, .006), (.0055, 0, .006)], [.0009] * 2, m, 7, 'tube-a'), CH.tube([(0, -.0085, .0052), (0, .0075, .006)], [.001] * 2, m, 7, 'tube-b'), CH.tube([(-.0065 * math.cos(t) , -.0035 - .005 * math.sin(t), .0052) for t in np.linspace(0, math.pi, 10)], [.001] * 2, m, 7, 'tube-c')]; return PM.place(o + a, (0, 0, 0), .15, (.9, 0, 0))
def g_key(): m = R.mat('bitiron', (.2, .17, .14), metal=.9, rough=.42); r = PM.torus(.0125, .0028, (-.026, 0, 0), m, seg=40, minor=10); o = [r, CH.tube([(-.0135, 0, 0), (.03, 0, 0)], [.0027, .0025], m, 12, 'tube-k'), R.box((.0045, .012, .0026), (.0245, -.007, 0), m, .0004), R.box((.0035, .009, .0026), (.0175, -.0055, 0), m, .0004), PM.torus(.003, .0018, (-.0115, 0, 0), m, seg=20, minor=8)]; o[-1].rotation_euler = (0, math.pi / 2, 0); return PM.place(o, (0, 0, 0), .4, (.95, 0, 0))
def g_thimble():
    o = GL.turn([(.0105, 0, 1), (.0115, .0008), (.0112, .003), (.0096, .0045), (.0088, .012), (.0075, .018), (.004, .0208), (0, .0212, 1)], (0, 0, 0), R.mat('bitsilver', (.72, .71, .68), metal=1, rough=.25), 64, 5, 'turned-thimble')
    for v in o.data.vertices:
        if v.co.z > .006: a = math.atan2(v.co.y, v.co.x); v.co *= 1 - .03 * max(0, math.sin(a * 16) * math.sin(v.co.z * 2600))
    return VI.scale([o], 1.7)
def g_eye():
    o = PM.ico(.016, (0, 0, 0), SP.coloured('biteye', .06, 1.), 5); ax = Vector((-.2, -.95, .25)).normalized(); ax = np.array(ax)
    def col(P, N): t = np.degrees(np.arccos(np.clip(N @ ax, -1, 1))); c = mix(C(.86, .84, .78), C(.7, .2, .15), np.clip(nz(P, 300, 2) * 3 - 1.1, 0, .6) * (t > 45)); c = mix(c, mix(C(.28, .13, .04), C(.13, .05, .015), .5 + .5 * np.sin(np.arctan2(N[:, 0], N[:, 2]) * 30)), np.clip((28 - t) * .7, 0, 1)); return mix(c, C(.008, .006, .006), np.clip((12 - t) * 1., 0, 1))
    SP.paint(o, col); return [o]
def g_tooth(): f = lambda P: SD.U(SD.I(SD.ell(P, (0, 0, .009), (.0125, .0105, .012)), P[..., 2] - .0165 + .0022 * np.cos(P[..., 0] * 420) * np.cos(P[..., 1] * 420), .003), SD.U(SD.cap(P, (-.006, 0, .004), (-.0085, 0, -.017), .0055, .002), SD.cap(P, (.006, 0, .004), (.008, 0, -.016), .0055, .002), .002), .004); return PM.place(sc(f, (.017, .014, .023), R.mat('bitgold', (.8, .52, .12), metal=1, rough=.2), None, 7000, .0009), (0, 0, 0), .3, (0, .5, 0))
def dough(): return blob((.026, .022, .018), (.8, .7, .5), (.7, .57, .37), 61, .7, 0., .35, 60)
def parsley(): return D.parsley((0, 0, 0), 2, 1.4)
def trotter(): return PM.place(VI.trotter(1), (0, 0, 0), -.5, (.2, 0, 0))
def g_book():
    """one of the cookbooks, held open: calf boards, two leaves of print with the place marked in red ribbon"""
    from PIL import ImageDraw
    im = Image.new('RGB', (900, 640), (214, 196, 154)); d = ImageDraw.Draw(im); rn = random.Random(8)
    for s in (0, 1):
        x0, x1 = 60 + s * 450, 390 + s * 450; d.text(((x0 + x1) / 2, 70), ('To make a', 'Another way')[s], font=GL.FELL('i', 54), fill=(60, 34, 20), anchor='mm'); d.line((x0 + 60, 108, x1 - 60, 108), fill=(110, 40, 26), width=4)
        for k in range(13): y = 142 + k * 35; d.line([(x, y + rn.uniform(-1, 1)) for x in range(x0, int(x1 if k not in (5, 12) else x0 + 170), 11)], fill=(92, 72, 50), width=9)
    for k in range(70): x = 450 + rn.gauss(0, 60); d.point((x, rn.randrange(640)), fill=(170, 140, 96))
    d.ellipse((640, 420, 800, 560), outline=(168, 136, 88), width=12); q = '/tmp/tid/page.png'; im.save(q); m = R.imgmat('openpage', q, .9)
    n = 24; V, U, F = [], [], []; zz = lambda u: .006 * math.sin(min(1, abs(u)) * math.pi * .9) + .0012
    for i in range(n + 1): u = -1 + 2 * i / n; V += [(u * .05, -.036, zz(u)), (u * .05, .036, zz(u))]; U += [((u + 1) / 2, 0), ((u + 1) / 2, 1)]
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; top = GL._mesh(V, F, m, (0, 0, 0), True, 'label-page', [[U[k] for k in f] for f in F]); calf = R.mat('bitcalf', (.13, .045, .02), rough=.5, coat=.25); edge = R.mat('bitedge', (.5, .41, .26), rough=.95)
    o = [top, R.box((.104, .078, .0025), (0, 0, -.0055), calf, .001), R.box((.098, .071, .0045), (0, 0, -.002), edge, .0008), CH.tube(CH.smooth([(.004, .036, .004), (.003, 0, .0035), (.006, -.036, .004), (.01, -.047, -.004), (.008, -.056, -.006)], 5), [.0016] * 2, R.mat('ribbon', (.5, .02, .02), rough=.5), 6, 'tube-ribbon')]
    return PM.place(o, (0, 0, 0), .12, (.95, 0, 0))

ALL = dict(egg=egg, butter=butter, bread=bread, beet=beet, trotter=trotter, toast=toast, parsley=parsley, feather=feather, onion=onion, liver=liver, tripe=tripe, brain=brain, tongue=tongue, scone=scone, pie=wedge, jelly=jelly, hedgehog=hog, celery=celery, roast=roast, kidney=kidney, potato=potato, heart=heart, pigeonfoot=pigeonfoot, eelround=eelround, meatball=meatball, lemon=lemon, leech=leech, brined=brined, smallbone=smallbone, marrow=marrow, donot=lambda: wedge(True), eel=eel, pigear=pigear, beans=beans, brownbread=brownbread,
           spoon=g_spoon, button=g_button, key=g_key, thimble=g_thimble, eye=g_eye, tooth=g_tooth, dough=dough, book=g_book); NAMES = list(ALL); TILE, COLS = 144, 7
if __name__ == '__main__':
    os.makedirs('/tmp/tid', exist_ok=True)
    for n in sys.argv[1:] or NAMES:
        s = P3.reset(); os.makedirs(SP.TEX, exist_ok=True); SP.gen_textures()
        try: objs = ALL[n]()
        except Exception as e: import traceback; traceback.print_exc(); print('FAILED', n); continue
        bpy.context.view_layer.update(); s.cycles.samples = 48; P3.lamp_glow((0, -.45, .1), 3, (.9, .95, 1.), .3); P3.shoot(s, '/tmp/tid/%s.png' % n, elev=24, yaw=-12, anchor='center', target=((2 * TILE, 2 * TILE), (14, 14, 2 * TILE - 14, 2 * TILE - 14)), key=1.5)
    sh = Image.new('RGBA', (TILE * COLS, TILE * math.ceil(len(NAMES) / COLS)))
    for k, n in enumerate(NAMES):
        if os.path.exists('/tmp/tid/%s.png' % n): sh.paste(Image.open('/tmp/tid/%s.png' % n).convert('RGBA').resize((TILE, TILE), 3), (k % COLS * TILE, k // COLS * TILE))
    sh.save(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/rooms/tidbits.webp'), quality=86, method=6); print('sheet', sh.size, NAMES)
