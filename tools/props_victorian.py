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

MOUTH = [(.19, .05), (.15, .044), (.11, .045), (.072, .056)]; LID = [(-.012, .1), (-.002, .0955), (.008, .0945), (.019, .0985)]
def xz(P, pts):
    """how far each point is from a line drawn on the side of the head"""
    q = P[..., [0, 2]]; d = np.full(q.shape[:-1], 9.)
    for a, b in zip(pts, pts[1:]): a, b = np.array(a), np.array(b); k = np.clip(((q - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - k[..., None] * (b - a), axis=-1))
    return d
def calfhead():
    """scalded and shaved, about 14 inches from nose to nape, looking along +x, its eyes shut"""
    A = lambda P: np.stack([P[..., 0], np.abs(P[..., 1]), P[..., 2]], -1)
    def f(P):
        Q = A(P); d = SD.ell(P, (-.07, 0, .098), (.088, .07, .068)); d = SD.U(d, SD.cap(P, (-.03, 0, .098), (.12, 0, .068), .056, .041), .03); d = SD.U(d, SD.ell(P, (.142, 0, .067), (.03, .041, .034)), .018); d = SD.U(d, SD.cap(Q, (-.09, .032, .05), (.105, .014, .033), .036, .022), .02)
        d = SD.U(d, SD.ell(Q, (-.012, .05, .118), (.03, .017, .016)), .012); d = SD.U(d, SD.ell(Q, (.004, .056, .102), (.0165, .009, .0125)), .005)                                                       # the brow, and the shut lid
        e = Q - np.array([-.098, .066, .112]); u = e @ np.array([-.38, .88, .2]); v = e @ np.array([.92, .36, .12]); w = e @ np.array([.03, -.23, .97]); ear = np.maximum(SD.ell(np.stack([u, v, w + 9 * v * v + 1.6 * u * u], -1), (.058, 0, 0), (.068, .038, .0075)), -u - .006); 
        d = SD.S(d, SD.ell(Q, (.163, .02, .078), (.012, .0075, .0065)), .004); d = d + .0085 * np.exp(-(xz(P, MOUTH) / .003) ** 2) - .003 * np.exp(-(xz(P, [(.172, .036), (.09, .038)]) / .008) ** 2) + .0035 * (Q[..., 1] > .03) * np.exp(-(xz(P, LID) / .0016) ** 2)
        d = np.maximum(d, -.142 - P[..., 0]); d = SD.U(d, ear, .01); return np.maximum(d, .004 - P[..., 2]) + .0007 * nz(P, 90, 2)
    def col(P, N):
        Q = A(P); c = mix(C(.74, .56, .46), C(.62, .4, .32), .5 + .9 * nz(P, 26, 1)); c = mix(c, C(.6, .3, .28), np.clip(1.3 - np.linalg.norm(P - [.165, 0, .062], axis=1) / .035, 0, .7)); c = mix(c, C(.5, .22, .2), np.clip(1.25 - np.linalg.norm(Q - [-.12, .115, .118], axis=1) / .045, 0, .45))
        c = mix(c, C(.13, .05, .045), (Q[:, 1] > .03) * np.clip(1.4 - xz(P, LID) / .0024, 0, .9)); c = mix(c, C(.2, .05, .05), np.clip(1.4 - xz(P, MOUTH) / .0036, 0, .9)); c = mix(c, C(.3, .17, .15), np.clip((P[:, 0] - .15) * 45, 0, .75) * np.clip((P[:, 2] - .056) * 90, 0, 1)); c = mix(c, C(.8, .68, .58), np.clip(.5 - np.abs(P[:, 0] - .02) * 6, 0, .35)); cut = (P[:, 0] < -.1405) & (Q[:, 1] < .068)
        r = np.linalg.norm(P[:, 1:] - [0, .088], axis=1); m = mix(mix(C(.42, .06, .05), C(.62, .2, .16), .5 + nz(P, 70, 4)), C(.8, .72, .56), np.clip((.02 - r) * 300, 0, 1)); m = mix(m, C(.5, .12, .1), np.clip((.0075 - r) * 600, 0, 1)); return np.where(cut[:, None], m, c)
    t = lambda P: SD.ell(P, (.0, 0, 0), (.036, .015, .0075)) + .0004 * nz(P, 240, 3)
    return [sculpt(f, (-.21, -.21, -.002), (.185, .21, .19), skin('calfskin', .42, .25), 14000 if LIGHT >= 1 else 11000, .0026, 'turned-calfhead', col)] + PM.place([sculpt(t, (-.04, -.018, -.01), (.04, .018, .01), skin('tonguepink', .3, .5), few(500), step(.0022), 'turned-calftongue', lambda P, N: mix(C(.6, .22, .2), C(.45, .13, .13), .5 + nz(P, 80, 1)))], (.13, -.034, .036), -.75, (0, .22, 0))
def PV_line(P, pts): return F().line(P, pts)

def pigface():
    """boiled with calves' feet, pressed and brined, then glazed; a lemon in its mouth"""
    A = lambda P: np.stack([P[..., 0], np.abs(P[..., 1]), P[..., 2]], -1)
    def f(P):
        Q = A(P); d = SD.ell(P, (-.02, 0, .046), (.062, .056, .05)); d = SD.U(d, SD.ell(Q, (.0, .034, .03), (.05, .03, .03)), .015); d = SD.U(d, SD.cap(P, (.02, 0, .046), (.073, 0, .044), .032, .024), .018); d = SD.U(d, np.maximum(np.linalg.norm(P[..., 1:] * [1, 1.12] - np.array([0, .0515]), axis=-1) - .0255, np.abs(P[..., 0] - .081) - .005), .004)
        d = SD.S(d, SD.ell(Q, (.089, .009, .049), (.007, .0042, .0062)), .002); d = SD.S(d, SD.ell(P, (.082, 0, .017), (.03, .021, .011)), .006); d = SD.U(d, SD.ell(Q, (.018, .037, .066), (.013, .008, .009)), .004); d = SD.S(d, SD.cap(Q, (.028, .0415, .064), (.01, .044, .065), .001), .0012)
        e = Q - np.array([-.026, .036, .078]); u = e @ np.array([-.15, .42, .895]); v = e @ np.array([.96, .28, .03]); w = e @ np.array([-.24, .863, -.445]); ear = np.maximum(SD.ell(np.stack([u, v, w - 7 * v * v + 5 * u * u], -1), (.026, 0, 0), (.044, .027, .0048)), -u - .012); d = SD.U(d, ear, .006)
        for k in range(3): d = d + .0008 * np.exp(-((P[..., 0] - .05 - .0085 * k + .004 * np.abs(P[..., 1]) / .02) / .0016) ** 2) * (P[..., 2] > .05)
        return np.maximum(d, .0005 - P[..., 2])
    def col(P, N): Q = A(P); c = mix(C(.52, .19, .06), C(.3, .085, .025), .42 + .8 * nz(P, 36, 1)); c = mix(c, C(.66, .34, .15), np.clip(N[:, 2] * .5 + nz(P, 22, 5), 0, .5)); c = mix(c, C(.13, .03, .012), np.clip(1.3 - PV_line(Q, [(.028, .0415, .064), (.01, .044, .065)]) / .0022, 0, .9)); c = mix(c, C(.16, .04, .02), np.clip(1.1 - np.linalg.norm(Q - [-.03, .06, .116], axis=1) / .022, 0, .7)); c = mix(c, C(.5, .13, .07), np.clip((P[:, 0] - .076) * 160, 0, .5)); return mix(c, C(.06, .012, .008), np.clip(1.5 - np.linalg.norm((Q - [.086, .009, .049]) * [.6, 1.4, 1], axis=1) / .0058, 0, .92))
    o = [sculpt(f, (-.085, -.1, -.001), (.097, .1, .19), skin('pigglaze', .2, .8), few(9000), step(.0021), 'turned-pigface', col)]; l = PM.ico(.0165, (.082, 0, .018), M('lemonrind', (.72, .5, .03), rough=.4), 3 if LIGHT >= 1 else 2, (1.2, 1, .95), .06, 2); l.name = 'turned-lemon'; return o + [l]
def pigplate(): F_ = F(); o = PM.place(pigface(), (.0, .004, .0125), -math.pi / 2 + .55); m = M('mustard', (.55, .36, .03), rough=.35); d = PM.ico(.013, (.078, -.052, .0145), m, 2, (1.3, 1, .5), .3, 4); d.name = 'turned-mustard'; return F_.plate(.122) + o + [d] + sum((F_.sprig((x, y, .012), k) for k, (x, y) in enumerate(((-.075, -.035), (.075, .03), (-.045, .07)))), [])

def trotter(seed=0):
    """a sheep's foot, boiled: the shank along -x, the two toes at +x"""
    f = lambda P: SD.U(SD.U(SD.U(SD.cap(P, (-.06, 0, .0), (-.005, 0, .0), .0105, .0095), np.linalg.norm(P - [-.062, 0, 0], axis=-1) - .0135, .006), np.linalg.norm(P - [.0, 0, .001], axis=-1) - .0135, .008), np.minimum(SD.cap(P, (.006, .0062, 0), (.03, .0085, -.004), .0085, .0062), SD.cap(P, (.006, -.0062, 0), (.03, -.0085, -.004), .0085, .0062)), .004) + .0004 * nz(P, 120, seed)
    def col(P, N): c = mix(C(.72, .56, .42), C(.55, .36, .26), .5 + .9 * nz(P, 50, seed)); c = mix(c, C(.3, .22, .15), np.clip((P[:, 0] - .0285) * 260, 0, .9)); return mix(c, C(.82, .76, .62), np.clip((-.0735 - P[:, 0]) * 700, 0, 1))
    return [sculpt(f, (-.08, -.02, -.018), (.042, .02, .018), skin('trotterskin', .3, .6), few(1500), step(.0022), 'turned-trotter', col)]
def trotters(n=6):
    F_ = F(); o = F_.enamel(.095, .03); rnd = random.Random(5); L = M('parsleyliquor', (.42, .45, .2), rough=.15, coat=coat(.7)); o.append(SP.radial([lambda a: (.02 + 0 * a, .019), lambda a: (.078 + 0 * a, .019), lambda a: (.081 + 0 * a, .0175)], 48, L, 'turned-liquor'))
    for k in range(n): a = k * 1.05 + .3; r = .032 if k < 4 else .012; o += PM.place(trotter(k), (r * math.cos(a), r * math.sin(a), .031 + (.0 if k < 4 else .022)), a + rnd.uniform(1.0, 2.0), (rnd.uniform(-.4, .4), rnd.uniform(-.35, -.05) * .4, 0))
    for k in range(26): a, r = rnd.uniform(0, 6.28), rnd.uniform(.01, .072); q = R.box((.0045, .003, .0007), (r * math.cos(a), r * math.sin(a), .0197), F_.M('parsley', (.07, .2, .04), rough=.6), .0002, rot=(0, rnd.uniform(-.3, .3), rnd.uniform(0, 3))); q.name = 'turned-parsley'; o.append(q)
    return o

def birdfoot(seed=0):
    """a pigeon's, standing up out of the crust, its toes spread"""
    m = SP.coloured('pigeonfoot', .5, .1); rnd = random.Random(seed); o = [CH.tube([(0, 0, -.012), (.001, 0, .014), (0, 0, .03)], [.0034, .0026, .0031], m, 7, 'tube-shank')]; cl = M('birdclaw', (.05, .035, .025), rough=.35)
    for k, a in enumerate((-.55, .0, .55, math.pi)):
        l = .021 if k < 3 else .013; d = Vector((math.sin(a), -math.cos(a) * .75, 0)); p = [Vector((0, 0, .03)), Vector((0, 0, .03)) + d * l * .45 + Vector((0, 0, l * .42)), Vector((0, 0, .03)) + d * l * .95 + Vector((0, 0, l * .5))]; q = CH.smooth(p, 3); o.append(CH.tube(q, [.0025, .0019, .0021], m, 6, 'tube-toe')); e = p[-1]; o.append(CH.tube([e, e + d * .005 + Vector((0, 0, -.001)), e + d * .008 + Vector((0, 0, -.004))], [.0015, .001, .0003], cl, 5, 'tube-claw'))
    for q in o:
        if not q.name.startswith('tube-claw'): SP.paint(q, lambda P, N: mix(C(.5, .1, .07), C(.32, .05, .04), .5 + .5 * np.sin(P[:, 2] * 1700 + P[:, 1] * 1500)))
    return o
def pigeonpie(r=.092):
    F_ = F()
    def top(x):
        def g(a): n = np.stack([x * r * np.cos(a), x * r * np.sin(a), 0 * a], -1); return x * r, .046 + .026 * (1 - x ** 2.2) + .0016 * nz(n, 70, 3) - (.006 if x > .93 else 0) - (.012 if x < .1 else 0)
        return g
    cr = skin('pigeoncrust', .38, .4); k_ = 120 if LIGHT >= 1 else 48; crust = SP.radial([top(x) for x in (.03, .13, .17, .26, .38, .5, .62, .74, .84, .92, .97)] + [lambda a: (r * 1.04 + .002 * np.sin(a * 26), .047 + .0032 * np.sin(a * 26)), lambda a: (r * 1.09, .043 + .002 * np.sin(a * 26)), lambda a: (r * 1.05, .037 + 0 * a)], k_, cr, 'turned-pcrust'); col = lambda P, N: SP.crust(P, N, 7., (.7, .42, .13), (.4, .16, .03)); SP.paint(crust, col); o = [crust]
    was, PV.LIGHT = PV.LIGHT, .42                                              # the pastry leaves need a real underside: the pie is turned in the hand
    for k in range(6):
        a = k * math.pi / 3 + .3; q = PV.leaf(.044, .024, .3, ((.55, .3, .08), (.68, .42, .14)), (.4, .18, .04), k, .0012, 6, 4, 1.); mt = cr; q.data.materials[0] = mt; q.matrix_world = Euler((0, .2, a)).to_matrix().to_4x4() @ Matrix.Translation((.024, 0, .071)); q.matrix_world = Matrix.Translation((0, 0, .008)) @ q.matrix_world; o.append(q)
    PV.LIGHT = was; pie = M('piedishwhite', (.82, .8, .73), rough=.18, coat=coat(.7)); o.append(GL.turn([(0, 0, 1), (r * .74, 0, 1), (r * .77, .004), (r * .97, .036), (r * 1.1, .041, 1), (r * 1.11, .044, 1), (r * .98, .042, 1)], (0, 0, 0), pie, 44, 2, 'turned-piedish'))
    for k in range(3): a = -1.57 + k * 2.094; o += PM.place(birdfoot(k), (.0085 * math.cos(a), .0085 * math.sin(a), .066), [0, .9, -.8][k], (.16 * math.sin(a) * -1, .22 * math.cos(a), 0))
    return o

def eelchunk(r=.0125, h=.017, seed=0):
    sk = SP.coloured('eelcut', .3, .25); o = GL.turn([(0, 0, 1), (r * .97, 0, 1), (r, .0015), (r, h - .0015), (r * .97, h, 1), (0, h, 1)], (0, 0, 0), sk, 20, 1, 'turned-eelcut')
    def col(P, N): q = np.hypot(P[:, 0], P[:, 1]) / r; b = np.clip(P[:, 1] / r * 3 + 2.5, 0, 1); s = mix(C(.5, .48, .38), C(.012, .016, .013), b); fl = C(.72, .66, .55) * np.ones((len(P), 1)); return np.where((np.abs(N[:, 2]) > .75)[:, None], np.where((q > .9)[:, None], s, fl), s)
    SP.paint(o, col); b = GL.turn([(0, -.0006, 1), (.0026, -.0006, 1), (.0026, h + .0006, 1), (0, h + .0006, 1)], (0, 0, 0), M('eelbone', (.6, .5, .38), rough=.5), 10, 1, 'turned-eelbone'); return [o, b]
def jelliedeels(sized=True):
    F_ = F(); r = .068; g = PE.clear('bowlglass', (.16, .22, .21), .035, .03); jl = PE.clear('eeljelly', (.4, .25, .05), .07 if not F_.GLB else .14, .04); rnd = random.Random(9); o = F_.plate(.108) if sized else []; b = [GL.turn([(0, .001, 1), (.03, .001, 1), (.032, .006), (.048, .013), (r * .97, .042), (r, .066, 1), (r * 1.02, .0675), (r * .985, .066, 1)], (0, 0, 0), g, 40, 3, 'turned-eelbowl')]
    if LIGHT >= 1: b.append(SP.radial([lambda a: (.02 + 0 * a, .063 + .0015 * np.sin(3 * a)), lambda a: (.045 + 0 * a, .061 + .0025 * np.sin(5 * a)), lambda a: (r * .94, .057 + .001 * np.sin(4 * a)), lambda a: (r * .93, .042), lambda a: (.047 + 0 * a, .016), lambda a: (.02 + 0 * a, .0085)], 48, jl, 'turned-eeljelly'))
    for k in range(15): lv = 0 if k < 5 else 1 if k < 11 else 2; a = k * 2.4; d = (.026, .043, .026)[lv] * (.7 + .3 * rnd.random()); b += PM.place(eelchunk(rnd.uniform(.0105, .0135), rnd.uniform(.014, .019), k), (d * math.cos(a), d * math.sin(a), (.014, .031, .05)[lv]), math.pi + rnd.uniform(-1.1, 1.1), (rnd.uniform(-1.3, 1.3), rnd.uniform(-.6, .6), 0))
    b += F_.sprig((.0, -.01, .066), 4); return o + PM.place(b, (0, 0, .0085 if sized else 0))
def eel(pts, r=.0135, seed=0):
    """a live one, through these points, its head at the last"""
    m = SP.coloured('eelskin', .18, .8); P = CH.smooth(pts, 6); n = len(P); rad = [r * .16, r * .6, r * .92, r, r, r * .95, r * .8, r * .62]; o = CH.tube(P, rad, m, 10 if LIGHT >= 1 else 8, 'tube-eel'); SP.paint(o, lambda Q, N: mix(C(.42, .41, .27), C(.04, .05, .03), np.clip(N[:, 2] * 1.3 + .45 + .3 * nz(Q, 60, seed), 0, 1))); h = Vector(P[-1]); d = (h - Vector(P[-3])).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); w = M('fisheye2', (.6, .5, .2), rough=.1); k = M('codpupil', (.01, .01, .01), rough=.08); out = [o]
    hd = PM.ico(r * .66, h, m, 2, (1, 1, 1)); hd.name = 'turned-eelhead'; hd.matrix_world = Matrix.Translation(h) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal((1.7, .95, .8, 1)); SP.paint(hd, lambda Q, N: mix(C(.4, .38, .25), C(.04, .05, .03), np.clip(Q[:, 2] / r * 1.2 + .5, 0, 1))); out.append(hd)
    for q in (-1, 1): e = h + d * r * .45 + s * q * r * .5 + Vector((0, 0, r * .28)); out += [PM.ico(r * .17, e, w, 1), PM.ico(r * .1, e + s * q * r * .1, k, 1)]; out[-1].name = out[-2].name = 'turned-eeleye'
    return out

def hedgehog(s=1.):
    """sponge soaked in wine and brandy, stuck all over with slivered almonds; currants for its eyes"""
    f = lambda P: np.maximum(SD.U(SD.ell(P, (-.012, 0, .016), (.066, .046, .05)), SD.ell(P, (.056, 0, .017), (.034, .02, .019)), .02), -P[..., 2]) + .0009 * nz(P, 190, 2); col = lambda P, N: mix(mix(C(.7, .46, .17), C(.5, .26, .07), .5 + .8 * nz(P, 60, 1)), C(.3, .13, .035), np.clip(.4 - P[:, 2] * 22, 0, .5))
    o = [sculpt(f, (-.085, -.05, -.002), (.095, .05, .07), skin('sponge', .65, .1), few(3600), step(.0024), 'turned-hedgehog', col)]; al = M('almond', (.8, .68, .46), rough=.5); rnd = random.Random(3); n = 190 if LIGHT >= 1 else 110; k = 0
    while k < n:
        i = k + .5; ph = math.acos(1 - i / n); th = i * 2.39996; d = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph))); k += 1
        p = Vector((-.012 + .066 * d.x, .046 * d.y, .016 + .05 * d.z))
        if p.x > .042 or p.z < .012: continue
        nr = Vector((d.x / .066, d.y / .046, d.z / .05)).normalized(); dr = (nr + Vector((-.55, 0, .15)) + Vector((rnd.gauss(0, .12), rnd.gauss(0, .12), 0))).normalized(); q = PM.ico(1., (0, 0, 0), al, 1); q.name = 'turned-almond'; q.matrix_world = Matrix.Translation(p + dr * .0062) @ dr.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal((.0095, .0024, .0014, 1)); o.append(q)
    cu = M('currant', (.018, .01, .012), rough=.35)
    for p, r in (((.066, .0125, .0305), .0034), ((.066, -.0125, .0305), .0034), ((.0905, 0, .0195), .0045)): q = PM.ico(r, p, cu, 2, (1, 1, 1), .25, 1); q.name = 'turned-currant'; o.append(q)
    return scale(o, s) if s != 1 else o
def hogplate():
    F_ = F(); cu = M('custard', (.82, .62, .2), rough=.2, coat=coat(.6)); return F_.plate(.122) + [SP.radial([lambda a: (.02 + 0 * a, .0145), lambda a: (.078 + .006 * np.sin(3 * a) + .003 * np.sin(8 * a), .014), lambda a: (.084 + .006 * np.sin(3 * a) + .003 * np.sin(8 * a), .0128)], 64, cu, 'turned-custard')] + PM.place(hedgehog(), (-.004, 0, .013), -.55) + F_.sprig((-.07, -.052, .016), 3)

# ---- for the table
def slice_(w=.092, h=.098, t=.0115, seed=0, toast=False):
    """a slice of a tin loaf, lying flat"""
    def out(P): d = np.maximum(np.abs(P[..., 0]) - w / 2, np.abs(P[..., 1] + h * .08) - h * .42); b = np.minimum(np.hypot(P[..., 0] - w * .27, P[..., 1] - h * .3) - w * .27, np.hypot(P[..., 0] + w * .27, P[..., 1] - h * .3) - w * .27); return SD.U(d, b, .012)
    f = lambda P: SD.I(out(P), np.abs(P[..., 2] - t / 2) - t / 2, .003) + .0006 * nz(P, 200, seed)
    def col(P, N): e = np.clip((out(P) + .004) / .0025, 0, 1); base = mix(C(.62, .36, .12), C(.3, .12, .03), .35 + 1.1 * nz(P, 34, seed)) if toast else mix(C(.82, .7, .47), C(.68, .52, .29), .4 + nz(P, 200, seed)); return mix(base, C(.33, .14, .04), e)
    return [sculpt(f, (-w * .62, -h * .6, -.003), (w * .62, h * .66, t + .003), skin('tableloaf', .85, 0), few(2600), step(.0026), 'turned-slice', col)]
def toastsandwich():
    """a slice of toast, buttered, between two slices of bread and butter. That is all it is"""
    o = slice_(seed=1) + PM.place(slice_(.086, .092, .0095, 2, True), (.003, -.002, .0125), .05) + PM.place(slice_(seed=3), (-.002, .001, .0228), -.04); b = M('butter', (.82, .64, .2), rough=.42, coat=coat(.15))
    for z in (.0118, .0222): q = R.box((.082, .076, .0016), (0, -.006, z), b, .0006); q.name = 'turned-butter'; o.append(q)
    return o
def toastrack(silver):
    o = [R.box((.15, .07, .004), (0, 0, .012), silver, .0015)]; o[0].name = 'turned-rack'
    for k in range(5): x = -.056 + .028 * k; o.append(CH.tube(CH.smooth([(x, -.03, .014), (x, -.031, .05), (x, 0, .082), (x, .031, .05), (x, .03, .014)], 4), [.0018] * 2, silver, 6, 'tube-rack'))
    for x, y in ((-.065, -.03), (.065, -.03), (-.065, .03), (.065, .03)): q = PM.ico(.0062, (x, y, .006), silver, 1); q.name = 'turned-foot'; o.append(q)
    for k in range(4):
        if k != 2: o += PM.place(slice_(.08, .086, .009, 10 + k, True), (-.0465 + .028 * k, 0, .054), math.pi / 2, (math.pi / 2 - .06, 0, 0))
    return o
def celeryvase():
    g = GL.glass_m('spiritglass-celery', (.72, .8, .78)); wat = M('vasewater', (.4, .46, .42), rough=.05); o = [GL.turn([(0, 0, 1), (.042, 0, 1), (.043, .004), (.014, .014), (.012, .03), (.03, .046), (.041, .09), (.042, .15), (.05, .178, 1), (.0485, .178, 1), (.0395, .15), (.038, .09), (.026, .052), (0, .046, 1)], (0, 0, 0), g, 30 if LIGHT >= 1 else 20, 3, 'turned-celeryvase')]; m = SP.coloured('celerystalk', .35, .3); rnd = random.Random(4)
    for k in range(8):
        a = k * .785; r = .024 if k else 0; lean = rnd.uniform(.02, .042); p0 = Vector((r * .7 * math.cos(a), r * .7 * math.sin(a), .056)); p1 = Vector((r * 1.1 * math.cos(a), r * 1.1 * math.sin(a), .16)); p2 = Vector(((r + lean) * math.cos(a), (r + lean) * math.sin(a), .245 + rnd.uniform(-.02, .02))); q = CH.tube(CH.smooth([p0, p1, p2], 4), [.0088, .0078, .004], m, 9, 'tube-celery'); SP.paint(q, lambda P, N: mix(C(.72, .78, .5), C(.36, .54, .16), np.clip((P[:, 2] - .08) * 7 + .12 * np.sin(np.arctan2(N[:, 0], N[:, 1]) * 7), 0, 1))); o.append(q)
        for j in range(5): lf = PV.leaf(.042, .034, .7, ((.12, .3, .04), (.24, .44, .1)), (.4, .55, .2), k * 9 + j, .005, 6, 5); d = (p2 - p1).normalized(); lf.matrix_world = Matrix.Translation(p2 - d * .012 * j) @ Euler((0, -.9 + rnd.uniform(-.5, .4), a + (j - 2) * .9)).to_matrix().to_4x4(); o.append(lf)
    return o
def jellyglass(col=(.62, .3, .03), k=0):
    g = GL.glass_m('spiritglass-jelly', (.74, .8, .78)); j = M('fruitjelly%d' % k, col, rough=.06, coat=coat(1.)); n = 20; return [GL.turn([(0, 0, 1), (.026, 0, 1), (.0265, .003), (.006, .008), (.0055, .03), (.014, .04), (.023, .06), (.026, .092, 1), (.0245, .092, 1), (.0215, .062), (.0, .044, 1)], (0, 0, 0), g, n, 3, 'turned-jellyglass'), GL.turn([(0, .045, 1), (.0205, .061), (.0238, .086, 1), (.015, .094), (0, .097, 1)], (0, 0, 0), j, n, 2, 'turned-glassjelly')]
def soupplate(w):
    s = M('mockturtle', (.13, .055, .018), rough=.42, coat=coat(.15)); rnd = random.Random(2); o = [GL.turn([(0, 0, 1), (.05, 0, 1), (.052, .004), (.078, .024), (.112, .034, 1), (.113, .036, 1), (.08, .028), (.05, .008), (0, .007, 1)], (0, 0, 0), w['glaze'], 34, 2, 'turned-soupplate'), GL.turn([(.0735, .0225, 1), (0, .0225, 1)], (0, 0, 0), s, 30, 1, 'turned-mockturtle')]; fb, yk = M('forcemeat', (.4, .22, .09), rough=.5), M('eggball', (.8, .56, .14), rough=.5)
    for k in range(9): a, r = rnd.uniform(0, 6.28), rnd.uniform(.01, .058); q = PM.ico(.0095, (r * math.cos(a), r * math.sin(a), .0245), yk if k % 3 == 0 else fb, 2 if LIGHT >= 1 else 1, (1, 1, 1), .1, k); q.name = 'turned-forcemeat'; o.append(q)
    return o

def table(w):
    """{name: parts}, each about its own middle: +y is away from the visitor, 5 ft 6 along x is all there is"""
    global LIGHT; F_ = F(); X = SP.gen_textures(); LIGHT = PV.LIGHT = .42; silver = M('forknickel', (.6, .6, .58), metal=1, rough=.22); elm = M('breadboard', (.4, .25, .12), rough=.7, tex=X['wood'], scale=2.2, amt=.45); steel = M('knifesteel', (.46, .47, .48), metal=.95, rough=.28, tex=X['scratch'], scale=6, amt=.25); haft = M('knifehaft', (.11, .05, .025), rough=.45, tex=X['woodv'], scale=5, amt=.4); slip = M('albanyslip', (.085, .04, .02), rough=.22, coat=.7, tex=X['plaster'], scale=5, amt=.35); S = {}; pl = lambda r, x, y: CH.plate((x, y, 0), r, w, segs=30); at = lambda o, x, y, z=0., a=0.: PM.place(o, (x, y, z), a); par = lambda x, y, z, s: F_.sprig((x, y, z), s)
    S['morning2'] = pl(.145, -.02, -.07) + at(scale(toastsandwich(), 1.3), -.02, -.07, .0105, .25) + at(scale(toastrack(silver), 1.2), .3, .08, 0, .35) + at(scale(trotters(5), 1.35), -.38, .03, 0, .4) + CH.cup((.24, -.19, 0), w, -.6) + SP.knife((-.02, -.27, .002), .2, .22, steel, haft)
    S['midday2'] = SP.board((-.05, .0, 0), .0, .52, .36, elm) + at(scale(calfhead(), 1.08), -.06, .0, .0075, -.62) + SP.knife((-.02, -.24, .002), .1, .33, steel, haft) + at(F_.enamel(.09, .045), .38, -.05) + at(scale(only(F_.brain(), 'turned-brain'), .62), .38, -.05, -.034, .5) + par(.12, -.13, .022, 1) + par(-.24, -.15, .022, 2) + par(.17, .1, .022, 3) + at(PM.open_book((0, 0, 0), 0, bookpage()), -.5, .02, 0, .28)
    S['afternoon2'] = cakestand(w) + at(hedgehog(1.5), 0, 0, .107, -.5) + at(celeryvase(), -.3, .07) + at(scale(jellyglass((.62, .3, .03), 0), 1.2), .2, -.13) + at(scale(jellyglass((.5, .02, .04), 1), 1.2), .27, -.05) + at(scale(jellyglass((.62, .3, .03), 0), 1.2), .3, -.16) + CH.teapot((.42, .08, 0), w, 2.6) + CH.cup((-.2, -.18, 0), w, -.8)
    S['evening2'] = at(scale(pigeonpie(.1), 1.6), -.04, .03) + at(scale(jelliedeels(), 1.25), .35, -.05) + at(scale(soupplate(w), 1.15), -.4, -.04) + SP.fork((-.2, -.2, 0), .1, silver)
    tub = SP.pot((0, 0, 0), .15, .125, M('graniteware', (.13, .2, .3), rough=.25, coat=.6, tex=X['plaster'], scale=9, amt=.7), M('sinkenamel2', (.8, .8, .76), rough=.15, coat=.7), M('eelwater', (.05, .06, .045), rough=.05, coat=1.), .1); rnd = random.Random(6); E = []
    for k in range(7): a = k * .9; E += eel([(.09 * math.cos(a), .09 * math.sin(a), .09), (.1 * math.cos(a + .8), .1 * math.sin(a + .8), .104), (.05 * math.cos(a + 1.9), .05 * math.sin(a + 1.9), .112), (.07 * math.cos(a + 3.0), .07 * math.sin(a + 3.0), .108), (.105 * math.cos(a + 3.7), .105 * math.sin(a + 3.7), .106)], .0125, k)
    E += eel([(.02, .04, .1), (.1, -.0, .128), (.158, -.035, .13), (.2, -.06, .06), (.235, -.08, .0135), (.31, -.06, .0125), (.37, -.11, .0125), (.44, -.09, .0125), (.49, -.13, .0135)], .0135, 9); S['night2'] = at(tub, -.12, .02) + at(E, -.12, .02) + pl(.135, -.42, -.04) + at(scale(pigface(), 1.15), -.42, -.04, .009, -math.pi / 2 + 1.05) + SP.cleaver((.12, -.2, 0), .3, steel, haft)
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
def slate(w):
    """two more for the pantry's cold slate"""
    global LIGHT; LIGHT = PV.LIGHT = .42; F_ = F(); X = SP.gen_textures(); o = F_.enamel(.105, .04); rnd = random.Random(1)
    for k in range(7): a = k * .9; o += PM.place(scale(trotter(k + 20), 1.25), (.036 * math.cos(a) * (k < 5), .036 * math.sin(a) * (k < 5), .04 + .026 * (k > 4)), a + 1.3, (rnd.uniform(-.4, .4), rnd.uniform(-.3, 0), 0))
    slip = M('albanyslip', (.085, .04, .02), rough=.22, coat=.7, tex=X['plaster'], scale=5, amt=.35); iron = M('castiron', (.05, .05, .054), rough=.33, metal=.8); q = [GL.turn([(0, 0, 1), (.075, 0, 1), (.082, .01), (.088, .06), (.084, .115), (.09, .124, 1), (.09, .13, 1), (.08, .13, 1), (.076, .11), (.07, .02), (0, .014, 1)], (0, 0, 0), slip, 26, 2, 'turned-eelcrock')] + CH.plate((0, 0, .122), .098, w, segs=26)
    q += [R.box((.05, .088, .024), (.0, 0, .149), iron, .008), CH.tube(CH.smooth([(0, -.036, .16), (0, -.03, .198), (0, .03, .198), (0, .036, .16)], 4), [.006] * 2, iron, 7, 'tube-iron')] + eel([(.05, .02, .1), (.078, -.01, .128), (.1, -.03, .13), (.112, -.05, .1), (.118, -.075, .062)], .0115, 3)
    at = lambda v, x, y, k=1.: PM.place(scale(v, k), (x, y, 0), 0); a = at(o, .13, -.04, 1.3) + at(pigeonpie(.1), -.24, .0, 1.5); b = at(q, .12, .02, 1.3) + at(cakestand(w) + PM.place(hedgehog(1.35), (0, 0, .115), -.4), -.26, .02); LIGHT = PV.LIGHT = 1.; return [a, b]

def toastplate(): return F().plate(.112) + PM.place(toastsandwich(), (0, 0, .0125), .3)
VICTORIAN = dict(pigeonpie=lambda: pigeonpie(), eels=jelliedeels, hedgehog=hogplate, trotters=trotters, pigface=pigplate, toastsandwich=toastplate)
