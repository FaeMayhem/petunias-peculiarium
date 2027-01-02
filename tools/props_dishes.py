"""The Victorian dishes gone over again (1 Jan 2027, Marie: "review all the items. Consider if they can be improved"). Close up, the soup's balls were cut like gems, the eels were metal nuts in an empty bowl, the pie's leaves were lifting off,
the toast was the shape of a mushroom, the flat iron was a brick and the parsley was crystals. props_victorian.py calls these in place of its first ones."""
import math, random, numpy as np
from mathutils import Matrix, Vector, Euler
import sdf3d as SD, props_spreads as SP, props_china as CH, props_glass as GL, props_medium as PM, props_eyes as PE, room3d as R
C, mix = SP.C, SP.mix
def V(): import props_victorian as VI; return VI
def nz(P, f, s=0): return V().nz(P, f, s)
def M(*a, **k): return V().M(*a, **k)
def skin(*a): return V().skin(*a)
fine = lambda hi, lo: hi if V().LIGHT >= 1 and not V().F().GLB else lo

def parsley(at, seed=1, k=1., n=9):
    """a curled sprig: frilled leaflets on a stalk"""
    rnd = random.Random(seed); m = SP.coloured('parsleyleaf', .55, .1); o = []; na = fine(28, 16)
    for i in range(n):
        r = rnd.uniform(.0062, .0092) * k; ph = rnd.uniform(0, 6); up = rnd.uniform(.25, .7)
        def ring(t, lift): return lambda a: (r * t * (.72 + .28 * np.abs(np.cos(1.5 * a + ph)) + (.1 * np.sin(9 * a) if t > .7 else 0)), lift + r * (up * t * t + (.15 * np.sin(8 * a + ph) if t > .7 else .05 * np.sin(3 * a)) * t))
        q = SP.radial([ring(.3, 0), ring(.68, 0), ring(1., 0), ring(.95, -.0007 * k), ring(.5, -.0009 * k)], na, m, 'turned-parsley'); SP.paint(q, lambda P, N, r=r, i=i: mix(mix(C(.03, .115, .018), C(.065, .19, .03), .5 + .5 * math.sin(i * 2.1)), C(.15, .3, .06), np.clip(np.hypot(P[:, 0], P[:, 1]) / r * 1.5 - .85, 0, .55)))
        a = i * 2.4 + rnd.uniform(-.3, .3); d = .0125 * k * math.sqrt((i + .2) / n); q.matrix_world = Matrix.Translation((d * math.cos(a) * 1.25, d * math.sin(a), .0015 * k + .0052 * k * (1 - (i / n)) + rnd.uniform(0, .002))) @ Euler((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(0, 6))).to_matrix().to_4x4(); o.append(q)
    st = CH.tube(CH.smooth([(.004 * k, 0, .003 * k), (.016 * k, .003 * k, .0025 * k), (.027 * k, .001 * k, .0016 * k)], 3), [.0011 * k, .0013 * k, .001 * k], M('parsleystalk', (.2, .34, .08), rough=.5), 6, 'turned-parsley-stalk'); return PM.place(o + [st], at, rnd.uniform(0, 6))

# ------------------------------------------------------------------ pigeon pie
def crust_z(x, y, r): q = np.hypot(x, y) / r; n = np.stack([x, y, 0 * x], -1); return .046 + .026 * (1 - np.clip(q, 0, 1) ** 2.2) + .0016 * nz(n, 70, 3)
def pigeonpie(r=.092):
    VI = V(); k_ = 120 if VI.LIGHT >= 1 else 72; ring = lambda x: (lambda a: (x * r, crust_z(x * r * np.cos(a), x * r * np.sin(a), r) - (.006 if x > .93 else 0) - (.012 if x < .1 else 0))); cr = skin('pigeoncrust', .34, .45); w = lambda a: np.abs(np.sin(a * 17))
    crust = SP.radial([ring(x) for x in (.03, .13, .17, .26, .38, .5, .62, .74, .84, .92, .97)] + [lambda a: (r * (1.02 + .012 * w(a)), .047 + .0042 * w(a)), lambda a: (r * (1.07 + .02 * w(a)), .0475 + .0028 * w(a)), lambda a: (r * (1.1 + .018 * w(a)), .043), lambda a: (r * 1.05, .037 + 0 * a)], k_, cr, 'turned-pcrust')
    SP.paint(crust, lambda P, N: mix(mix(SP.crust(P, N, 7., (.72, .43, .14), (.36, .135, .025)), C(.2, .06, .012), np.clip(nz(P, 30, 5) * 1.6 - .25, 0, .6)), C(.33, .07, .03), .75 * np.clip(1 - np.hypot(P[:, 0], P[:, 1]) / (.2 * r) + .25 * nz(P, 90, 2), 0, 1))); o = [crust]      # egg-washed, caught in places, and a little gravy come up at the hole
    nu, nv = 13, 8
    for k in range(6):                                                                       # pastry leaves, pressed on: each follows the crust under it and its edge goes into it
        a = k * math.pi / 3 + .3; ca, sa = math.cos(a + .12 * math.sin(k * 3)), math.sin(a + .12 * math.sin(k * 3)); W, T = [], []
        for i in range(nu + 1):
            u = i / nu; hw = .0155 * math.sin(math.pi * u ** .8) ** .75 * (1 + .09 * math.sin(u * 30)) + .0002
            for j in range(nv + 1): v = j / nv * 2 - 1; l = .23 * r + u * .5 * r; s = v * hw * r / .092 + .004 * math.sin(u * 3 + k); W.append((l * ca - s * sa, l * sa + s * ca)); T.append((u, v))
        W, T = np.array(W), np.array(T); e = np.minimum(1 - np.abs(T[:, 1]), 3.2 * np.minimum(T[:, 0], 1 - T[:, 0])); vein = np.exp(-(T[:, 1] / .09) ** 2) + .6 * np.exp(-(((T[:, 0] * 6 - np.abs(T[:, 1]) * 1.3) % 1 - .5) / .13) ** 2); z = crust_z(W[:, 0], W[:, 1], r) - .0011 + .0036 * np.clip(e * 4, 0, 1) ** .6 - .0009 * vein * np.clip(e * 3, 0, 1); n_ = nv + 1
        q = GL._mesh([(float(x), float(y), float(h)) for (x, y), h in zip(W, z)], [(i * n_ + j, (i + 1) * n_ + j, (i + 1) * n_ + j + 1, i * n_ + j + 1) for i in range(nu) for j in range(nv)], cr, (0, 0, 0), True, 'turned-pastryleaf'); SP.paint(q, lambda P, N, T=T, vein=vein, e=e, k=k: mix(mix(C(.58, .29, .075), C(.34, .125, .022), .5 + .9 * nz(P, 60, k)), C(.22, .07, .014), np.clip(.75 * vein * (e > .05) + np.clip(.5 - e * 2.2, 0, .6), 0, .85))); o.append(q)
    o.append(GL.turn([(0, 0, 1), (r * .74, 0, 1), (r * .77, .004), (r * .97, .036), (r * 1.12, .041, 1), (r * 1.135, .044, 1), (r * .98, .042, 1)], (0, 0, 0), M('piedishwhite', (.82, .8, .73), rough=.18, coat=VI.coat(.7)), 44, 2, 'turned-piedish'))
    for k in range(3): a = -1.57 + k * 2.094; o += PM.place(birdfoot(k), (.0085 * math.cos(a), .0085 * math.sin(a), .066), [0, .9, -.8][k], (.16 * math.sin(a) * -1, .22 * math.cos(a), 0))
    return o
def birdfoot(seed=0):
    """a pigeon's: a scaled shank, three toes before and one behind, knuckled, each with its claw"""
    m = SP.coloured('pigeonfoot', .48, .12); cl = M('birdclaw', (.05, .035, .025), rough=.3); rnd = random.Random(seed); s = fine(12, 9); top = Vector((0, 0, .031)); o = [CH.tube(CH.smooth([(0, 0, -.012), (.0008, 0, .004), (-.0004, 0, .018), top], 4), [.0036, .0026, .0025, .0027, .0036], m, s, 'tube-shank'), PM.ico(.0039, top, m, 2, (1, 1, .85))]; o[1].name = 'turned-footpad'
    for k, a in enumerate((-.62, .02, .6, math.pi + .1)):
        l = (.019, .023, .019, .012)[k] * rnd.uniform(.93, 1.05); d = Vector((math.sin(a), -math.cos(a) * .85, 0)); c = rnd.uniform(-.03, .1); q = CH.smooth([top, top + d * l * .35 + Vector((0, 0, l * (.3 + c))), top + d * l * .7 + Vector((0, 0, l * (.36 + c))), top + d * l + Vector((0, 0, l * (.2 + c)))], 4); nq = len(q); o.append(CH.tube(q, [.0028, .0019, .0024, .0017, .0022, .0016, .0018], m, s, 'tube-toe')); e = q[-1]; f = (q[-1] - q[-3]).normalized(); o.append(CH.tube(CH.smooth([e - f * .0008, e + f * .0035 + Vector((0, 0, -.0004)), e + f * .0062 + Vector((0, 0, -.003))], 3), [.0017, .0012, .0002], cl, 7, 'tube-claw'))
    for q in o:
        if not q.name.startswith('tube-claw'): SP.paint(q, lambda P, N: mix(mix(C(.46, .1, .075), C(.34, .05, .045), .5 + 1.2 * nz(P, 150, seed)), C(.2, .03, .03), .6 * np.clip(np.sin((P[:, 2] * .8 + np.hypot(P[:, 0], P[:, 1])) * 2900) * 2 - .9, 0, 1)))
    return o

# ------------------------------------------------------------------ eels
def eelchunk(r=.0125, h=.017, seed=0):
    """a cut of eel: dark along the back, silver beneath, white flesh in four parts round the bone"""
    n = fine(28, 20); sk = SP.coloured('eelcut', .32, .3); prof = [(.02, -.0005), (.2, .0002), (.45, .0007), (.7, .0008), (.88, .0003), (.965, -.0012)]; rows = [(p, 0, -z) for p, z in prof] + [(1., 0, .002), (1.01, .5, 0), (1., 1, -.002)] + [(p, 1, z) for p, z in prof[::-1]]; W = []
    for p, t, dz in rows: W += [(p * r * .93 * math.cos(a), p * r * (1.06 if math.sin(a) < 0 else 1.0 + .16 * max(0, 1 - abs(math.cos(a)) * 4)) * math.sin(a), t * h + dz) for a in (2 * math.pi * i / n for i in range(n))]
    F_ = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rows) - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple((len(rows) - 1) * n + i for i in range(n))]; o = GL._mesh(W, F_, sk, (0, 0, 0), True, 'turned-eelcut'); idx = np.repeat([p if 0 < k < 99 else p for k, (p, _, _) in enumerate(rows)], n); side = np.repeat([abs(p) >= .96 for p, _, _ in rows], n)
    def col(P, N):
        y, x = P[:, 1] / r, P[:, 0] / r; b = np.clip(y * 2.6 + .9 + .5 * nz(P, 120, seed), 0, 1); s = mix(mix(C(.62, .62, .55), C(.34, .36, .3), .5 + nz(P, 90, seed)), C(.03, .04, .032), b); f = mix(C(.74, .67, .55), C(.64, .54, .42), .5 + 1.3 * nz(P, 180, seed)); q = idx; f = mix(f, C(.5, .36, .27), .7 * np.exp(-(np.minimum(np.abs(x), np.abs(y)) / .05) ** 2) * (q > .15)); f = mix(f, C(.82, .78, .68), np.clip((.3 - q) * 20, 0, 1)); f = mix(f, C(.35, .1, .08), np.clip((.1 - q) * 20, 0, 1)); return np.where(side[:, None], s, f)
    return [SP.paint(o, col)]
def jelliedeels(sized=True):
    """set in their own jelly. In the icebox they are in a glass bowl, for the sake of the view; on the table, in enamel, where what is seen is the jelly's top with the cuts standing out of it"""
    VI = V(); F_ = VI.F(); rnd = random.Random(9); o = F_.plate(.108) if sized else []; b = []
    if VI.LIGHT < 1:
        R_ = .078; jm = SP.coloured('eeljellytop', .07, .9); b = F_.enamel(.082, .05); top = []
        for k in range(13): a = k * 2.4 + .4; d = .06 * math.sqrt((k + .35) / 13); top.append((d * math.cos(a), d * math.sin(a), k))
        jl = SP.radial([(lambda a, t=t: (R_ * t, .0385 + .0007 * np.sin(5 * a + t * 7) + (.0022 if t > .97 else 0))) for t in (.06, .14, .22, .3, .38, .46, .54, .62, .7, .78, .86, .93, .98, 1.)], 60, jm, 'turned-eeljelly')
        def col(P, N):
            c = mix(C(.42, .33, .16), C(.56, .47, .26), .5 + nz(P, 40, 2)); D = np.min([np.hypot(P[:, 0] - x, P[:, 1] - y) for x, y, _ in top], axis=0); c = mix(c, C(.2, .17, .09), np.clip((.021 - D) * 110, 0, .75))
            for x, y in ((.035, -.045), (-.05, -.02), (.055, .025), (-.01, .06), (-.035, .045)): c = mix(c, C(.16, .15, .1), .55 * np.clip(1.3 - np.hypot(P[:, 0] - x, P[:, 1] - y) / .009, 0, 1))      # the ones that lie deeper
            return mix(c, C(.66, .58, .36), np.clip((np.hypot(P[:, 0], P[:, 1]) - R_ * .93) * 200, 0, .6))
        b.append(SP.paint(jl, col))
        for x, y, k in top: b += PM.place(eelchunk(rnd.uniform(.0125, .015), rnd.uniform(.015, .019), k), (x, y, .0335 + rnd.uniform(-.002, .004)), rnd.uniform(0, 6), (rnd.uniform(-.55, .55), rnd.uniform(-.55, .55), 0))
        return o + PM.place(b + parsley((.0, -.004, .052), 4, 1.25), (0, 0, .0085 if sized else 0))
    r = .068; g = PE.clear('bowlglass', (.16, .22, .21), .035, .03); jl = PE.clear('eeljelly', (.4, .25, .05), .07 if not F_.GLB else .14, .04); b = [GL.turn([(0, .001, 1), (.03, .001, 1), (.032, .006), (.048, .013), (r * .97, .042), (r, .066, 1), (r * 1.02, .0675), (r * .985, .066, 1)], (0, 0, 0), g, 40, 3, 'turned-eelbowl')]
    b.append(SP.radial([lambda a: (.02 + 0 * a, .063 + .0015 * np.sin(3 * a)), lambda a: (.045 + 0 * a, .061 + .0025 * np.sin(5 * a)), lambda a: (r * .94, .057 + .001 * np.sin(4 * a)), lambda a: (r * .93, .042), lambda a: (.047 + 0 * a, .016), lambda a: (.02 + 0 * a, .0085)], 48, jl, 'turned-eeljelly'))
    for k in range(15):
        lv = 0 if k < 5 else 1 if k < 11 else 2; a = k * 2.4 + (.35 if lv else 0); d = (.025, .043, .026)[lv] * (.78 + .22 * rnd.random()); ha = (rnd.uniform(-.35, .35)); q = eelchunk(rnd.uniform(.0115, .014), rnd.uniform(.014, .018), k); q = PM.place(q, (0, 0, 0), 0, (math.pi / 2, 0, 0)) ; b += PM.place(q, (d * math.cos(a), d * math.sin(a), (.0165, .0335, .0515)[lv]), ha * 2.2 + (0 if math.sin(a) < .3 else .5), (rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), 0))      # most with a cut face to the front
    return o + PM.place(b + parsley((.0, -.01, .066), 4, 1.3), (0, 0, .0085 if sized else 0))
def eel(pts, r=.0135, seed=0):
    """a live one, through these points, its head at the last: flat tail, one long fin down the back, a pointed snout"""
    m = SP.coloured('eelskin', .16, .8); P = CH.smooth(pts, fine(14, 9)); L = [0.]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    n = len(P); tot = L[-1]; s_ = fine(18, 12); W, U = [], []; hl = r * 4.6; prev = Vector((0, 0, 1))
    extra = [P[-1] + (P[-1] - P[-3]).normalized() * hl * f for f in (.16, .32, .48, .62, .75, .86, .94, 1.)]; P = P + extra; L = L + [tot + hl * f for f in (.16, .32, .48, .62, .75, .86, .94, 1.)]; n = len(P)
    prof = lambda f: np.interp(f, [-9, 0, .16, .32, .48, .62, .75, .86, .94, 1.], [0, .98, 1.02, 1.05, 1.0, .9, .75, .58, .42, .1])
    for k, p in enumerate(P):
        t = (P[min(k + 1, n - 1)] - P[max(k - 1, 0)]).normalized(); up = (Vector((0, 0, 1)) - t * t.z); up = (up if up.length > .25 else prev - t * prev.dot(t)).normalized(); prev = up; sd = t.cross(up).normalized(); f = (L[k] - tot) / hl; x = L[k] / tot
        rad = r * (float(prof(f)) if f > 0 else float(np.interp(x, [0, .05, .2, .45, .8, 1], [.12, .4, .74, .96, 1, .98]))); flat = float(np.interp(x, [0, .25, .5, 1], [.45, .7, .92, 1])) if f <= 0 else 1.; fin = float(np.interp(x, [0, .1, .55, .68, .74], [.5, .6, .45, .3, 0])) if f <= 0 else 0.; hv = 1. if f <= 0 else float(np.interp(f, [0, .5, 1], [1, .84, .62]))
        for i in range(s_): a = 2 * math.pi * i / s_; c, s = math.cos(a), math.sin(a); W.append(tuple(p + sd * s * rad * flat * (1.06 if f > 0 else 1) + up * (c * rad * hv + r * fin * max(0, 1 - abs(s) * 2.6) * (c > 0) + r * fin * .5 * -max(0, 1 - abs(s) * 2.6) * (c < 0) * (x < .5)))); U.append((x, f, c, s))
    o = GL._mesh(W, [(k * s_ + i, (k + 1) * s_ + i, (k + 1) * s_ + (i + 1) % s_, k * s_ + (i + 1) % s_) for k in range(n - 1) for i in range(s_)] + [tuple(range(s_)), tuple((n - 1) * s_ + i for i in range(s_))[::-1]], m, (0, 0, 0), True, 'tube-eel'); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); U = np.array(U)
    def col(Q, N): x, f, c, s = U.T; b = mix(C(.52, .5, .33), C(.05, .062, .034), np.clip(c * 1.7 + .75 + .45 * nz(Q, 70, seed), 0, 1)); b = mix(b, C(.13, .14, .07), np.clip(nz(Q, 130, seed + 2) * 2 - .1, 0, .6) * (c > -.3)); b = mix(b, C(.015, .018, .012), .85 * np.exp(-((c + .22) / .13) ** 2) * (f > .42)); return mix(b, C(.03, .03, .02), .7 * np.exp(-((f - .1) / .05) ** 2) * (np.abs(c + .2) < .5))      # the mouth, and the gill
    SP.paint(o, col); out = [o]; h = P[-5]; t = (P[-1] - P[-4]).normalized(); up = (Vector((0, 0, 1)) - t * t.z).normalized(); sd = t.cross(up).normalized(); w, k_ = M('eeliris', (.5, .36, .08), rough=.12, coat=V().coat(1.)), M('codpupil', (.01, .01, .01), rough=.08)
    for q in (-1, 1): e = h + sd * q * r * .66 + up * r * .34; out += [PM.ico(r * .2, e, w, 2), PM.ico(r * .145, e + sd * q * r * .085, k_, 2)]; out[-1].name = out[-2].name = 'turned-eeleye'
    return out

# ------------------------------------------------------------------ the hedgehog
def hedgehog(s=1.):
    """sponge soaked in wine and brandy, stuck all over with slivered almonds; currants for its eyes"""
    VI = V(); f = lambda P: np.maximum(SD.U(SD.ell(P, (-.012, 0, .016), (.066, .046, .05)), SD.ell(P, (.056, 0, .017), (.034, .02, .019)), .02), -P[..., 2]) + .0011 * nz(P, 170, 2) + .0008 * nz(P, 320, 4)
    col = lambda P, N: mix(mix(mix(C(.68, .43, .15), C(.48, .24, .065), .5 + 1.1 * nz(P, 60, 1)), C(.78, .58, .28), np.clip(nz(P, 260, 7) * 1.6, 0, .6)), C(.27, .11, .03), np.clip(.42 - P[:, 2] * 22, 0, .6))
    o = [VI.sculpt(f, (-.085, -.05, -.002), (.095, .05, .07), skin('sponge', .65, .1), 1700 if VI.F().GLB else fine(4200, 2400), .0022, 'turned-hedgehog', col)]; rnd = random.Random(3); n = 300 if VI.LIGHT >= 1 else 250; W, F_, T = [], [], []
    for k in range(n):
        i = k + .5; ph = math.acos(1 - i / n); th = i * 2.39996; d = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph))); p = Vector((-.012 + .066 * d.x, .046 * d.y, .016 + .05 * d.z))
        if p.x > .04 or p.z < .011: continue
        nr = Vector((d.x / .066, d.y / .046, d.z / .05)).normalized(); t = (nr + Vector((-.62, 0, .12)) + Vector((rnd.gauss(0, .1), rnd.gauss(0, .1), rnd.gauss(0, .06)))).normalized(); a = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized(); b = t.cross(a); L = rnd.uniform(.0165, .021); c = rnd.uniform(-.0012, .0012); q = len(W)
        for u, w in ((-.2, .8), (.25, 1.), (.65, .85), (1., .25)): e = p + t * L * u + b * c * u * u; W += [tuple(e + a * x * .00185 * w + b * y * .00115 * w) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; T += [u] * 4
        F_ += [(q + 4 * j + i_, q + 4 * j + (i_ + 1) % 4, q + 4 * j + 4 + (i_ + 1) % 4, q + 4 * j + 4 + i_) for j in range(3) for i_ in range(4)] + [(q + 12, q + 13, q + 14, q + 15)]
    al = GL._mesh(W, F_, SP.coloured('almondsliver', .45, .1), (0, 0, 0), True, 'turned-almond'); T = np.array(T); SP.paint(al, lambda P, N: mix(mix(C(.84, .74, .53), C(.76, .62, .38), .5 + nz(P, 120, 2)), C(.55, .32, .12), np.clip(T * 1.6 - .95, 0, .75))); o.append(al)      # toasted at the tips
    import bmesh; bm = bmesh.new(); bm.from_mesh(al.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(al.data); bm.free(); cu = M('currant', (.018, .01, .012), rough=.3)
    for p, r in (((.066, .0125, .0305), .0034), ((.066, -.0125, .0305), .0034), ((.0905, 0, .0195), .0045)): q = PM.ico(r, p, cu, 2, (1, 1, 1), .25, 1); q.name = 'turned-currant'; o.append(q)
    return VI.scale(o, s) if s != 1 else o

# ------------------------------------------------------------------ toast
def outline(P, w, h):
    """a tin loaf's slice: straight sides, a low crown that just overhangs them"""
    x, y = np.abs(P[..., 0]), P[..., 1]; body = np.maximum(x - w * .485 + .0012 * np.sin(y * 140), np.abs(y + h * .14) - h * .36); q = np.hypot(x / (w * .525), (y - h * .2) / (h * .25)); return SD.U(body, (q - 1) * h * .25, .006)
def slice_(w=.092, h=.098, t=.0115, seed=0, toast=False, cut=None):
    """a slice, lying flat; cut=(angle, side) leaves one half of it"""
    VI = V(); n = None if cut is None else (math.cos(cut[0]) * cut[1], math.sin(cut[0]) * cut[1]); knife = lambda P: P[..., 0] * n[0] + P[..., 1] * n[1]
    def f(P): d = SD.I(outline(P, w, h), np.abs(P[..., 2] - t / 2) - t / 2, .003) + .0007 * nz(P, 210, seed) + .0009 * nz(P, 60, seed + 1); return d if n is None else np.maximum(d, knife(P))
    def col(P, N):
        d = outline(P, w, h); crumb = mix(C(.84, .73, .51), C(.72, .57, .34), .45 + 1.3 * nz(P, 240, seed)); c = crumb
        if toast: face = np.clip(1.25 - np.minimum(np.abs(P[:, 2]), np.abs(P[:, 2] - t)) / .0026, 0, 1); br = mix(C(.58, .29, .075), C(.25, .085, .018), .42 + 1.3 * nz(P, 32, seed) + .5 * nz(P, 200, seed)); br = mix(br, C(.72, .47, .2), np.clip((d + .016) / .012, 0, 1) * np.clip(-d / .004, 0, 1) * .5); c = mix(mix(crumb, C(.74, .5, .22), .45), br, face)
        return mix(c, mix(C(.36, .15, .04), C(.22, .075, .02), .5 + nz(P, 50, seed)), np.clip((d + .0036) / .0018, 0, 1))
    return [VI.sculpt(f, (-w * .62, -h * .6, -.003), (w * .62, h * .56, t + .003), skin('tableloaf', .85, 0), 1300 if VI.F().GLB else fine(4200, 2100), .0021, 'turned-slice', col)]
def toastsandwich():
    """a slice of toast, buttered, between two slices of bread and butter, cut across so that the toast can be seen. That is all it is"""
    cutang = 1.03; out = []; bt = M('butter', (.82, .64, .2), rough=.35, coat=V().coat(.3)); a = np.linspace(0, 2 * math.pi, 56, endpoint=False)
    def half(side, seed):
        h = slice_(seed=seed, cut=(cutang, side)) + PM.place(slice_(.0885, .095, .0105, seed + 1, True, (cutang, side)), (0, 0, .0124)) + PM.place(slice_(seed=seed + 2, cut=(cutang, side)), (0, 0, .0238))
        for z in (.0112, .0226):                                                             # the butter, a thin sheet to the cut's very edge
            rs = np.linspace(.01, .06, 120); d = np.stack([rs[None] * np.cos(a)[:, None], rs[None] * np.sin(a)[:, None]], -1); q = outline(d, .092, .098) < -.0032; r_ = np.array([rs[max(np.nonzero(v)[0].max(), 0)] for v in q]); pt = np.stack([r_ * np.cos(a), r_ * np.sin(a)], 1); n = np.array([math.cos(cutang) * side, math.sin(cutang) * side]); k = np.maximum(pt @ n + .0003, 0); pt = pt - k[:, None] * n
            m = len(a); b = GL._mesh([(x, y, z) for x, y in pt] + [(x, y, z + .0016) for x, y in pt], [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], bt, (0, 0, 0), False, 'turned-butter'); h.append(b)
        return h
    up = -math.pi / 2 - cutang                                                                # turns the cut face to the front
    a_ = PM.place(half(1, 1), (.004, .012, 0), up); b_ = PM.place(half(1, 5), (-.006, .012, .0352), up + .42); return PM.place(a_ + b_, (0, 0, 0), 0)
def toastrack(silver):
    o = [R.box((.15, .07, .004), (0, 0, .012), silver, .0015)]; o[0].name = 'turned-rack'
    for k in range(5): x = -.056 + .028 * k; o.append(CH.tube(CH.smooth([(x, -.03, .014), (x, -.031, .05), (x, 0, .082), (x, .031, .05), (x, .03, .014)], 6), [.0018] * 2, silver, 8, 'tube-rack'))
    o.append(CH.tube(CH.smooth([(0, -.012, .08), (0, -.013, .096), (0, 0, .106), (0, .013, .096), (0, .012, .08)], 5), [.0022] * 2, silver, 8, 'tube-handle'))
    for x, y in ((-.065, -.03), (.065, -.03), (-.065, .03), (.065, .03)): q = PM.ico(.0062, (x, y, .006), silver, 2); q.name = 'turned-foot'; o.append(q)
    for k in range(4):
        if k != 2: o += PM.place(slice_(.08, .086, .0098, 10 + k, True), (-.0468 + .028 * k, 0, .0575), math.pi / 2, (math.pi / 2 - .07 - .05 * (k == 3), 0, 0))
    return o

# ------------------------------------------------------------------ mock turtle soup, jellies, and the iron on the eels
def soupplate(w):
    VI = V(); s = SP.coloured('mockturtlesoup', .2, .5); rnd = random.Random(2); o = [GL.turn([(0, 0, 1), (.05, 0, 1), (.052, .004), (.078, .024), (.112, .034, 1), (.113, .036, 1), (.08, .028), (.05, .008), (0, .007, 1)], (0, 0, 0), w['glaze'], 44, 2, 'turned-soupplate')]; at = []
    while len(at) < 11:
        a, r = rnd.uniform(0, 6.28), .06 * math.sqrt(rnd.random()); p = (r * math.cos(a), r * math.sin(a))
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > .0205 for q in at) and math.hypot(p[0] + .026, p[1] - .024) > .026: at.append(p)
    soup = SP.radial([(lambda a, t=t: (.0745 * t, .0232 + (.0008 if t > .98 else 0) + 0 * a)) for t in (.05, .13, .21, .29, .37, .45, .53, .61, .69, .77, .85, .92, .97, 1.)], 64, s, 'turned-mockturtle')
    def col(P, N):
        c = mix(C(.13, .048, .014), C(.2, .085, .026), .5 + 1.2 * nz(P, 45, 1)); g = nz(P, 110, 6); c = mix(c, C(.38, .2, .06), np.clip(g * 5 - 1.6, 0, .6)); D = np.min([np.hypot(P[:, 0] - x, P[:, 1] - y) for x, y in at], axis=0); return mix(c, C(.07, .022, .006), np.clip((.0125 - D) * 300, 0, .7))
    o.append(SP.paint(soup, col)); fm = SP.coloured('forcemeatball', .55, .15)
    for k, (x, y) in enumerate(at):
        egg = k % 3 == 0; q = PM.ico(.0098 if not egg else .0085, (0, 0, 0), fm, 3 if VI.LIGHT >= 1 else 2, (1, 1, 1), .16 if not egg else .05, k); q.scale = (1, 1, .9); q.name = 'turned-forcemeat'
        SP.paint(q, (lambda P, N, k=k: mix(mix(C(.8, .54, .13), C(.7, .42, .08), .5 + nz(P, 90, k)), C(.3, .13, .03), np.clip(.3 - P[:, 2] * 90, 0, .6))) if egg else (lambda P, N, k=k: mix(mix(mix(C(.4, .21, .085), C(.24, .1, .035), .5 + 1.4 * nz(P, 120, k)), C(.12, .19, .04), np.clip(nz(P, 330, k + 3) * 4 - 1.3, 0, .8)), C(.14, .05, .015), np.clip(.3 - P[:, 2] * 90, 0, .6)))); q.location = (x, y, .0262 if not egg else .0252); o.append(q)
    lm = SP.coloured('lemonslice', .25, .4); l = SP.radial([(lambda a, t=t: (.0195 * t + 0 * a, .0268 + 0 * a)) for t in (.1, .3, .55, .78, .86, .9, 1.)] + [lambda a: (.0195 + 0 * a, .0238), lambda a: (.01 + 0 * a, .0236)], 50, lm, 'turned-lemonslice')
    def lc(P, N): r = np.hypot(P[:, 0], P[:, 1]) / .0195; a = np.arctan2(P[:, 1], P[:, 0]); seg = np.abs(np.sin(a * 4.5)); c = mix(C(.86, .78, .5), C(.8, .6, .12), np.clip(seg * 5 - .6, 0, 1) * (r < .82) * (r > .12)); return mix(c, C(.78, .5, .02), np.clip((r - .9) * 14, 0, 1))
    SP.paint(l, lc); PM.place([l], (-.026, .024, 0), .4); o.append(l)
    for k in range(16): a, r = rnd.uniform(0, 6.28), .066 * math.sqrt(rnd.random()); q = R.box((.0036, .0021, .0005), (r * math.cos(a), r * math.sin(a), .0236), M('parsley', (.07, .2, .04), rough=.6), .0002, rot=(0, 0, rnd.uniform(0, 3))); q.name = 'turned-fleck'; o.append(q)
    return o
def jellyglass(col=(.62, .3, .03), k=0):
    VI = V(); n = fine(36, 28); g = GL.glass_m('spiritglass-jelly', (.74, .8, .78)); j = M('fruitjelly%d' % k, col, rough=.06, coat=VI.coat(1.)); cr = M('syllabub', (.86, .8, .66), rough=.5); out = [GL.turn([(0, 0, 1), (.026, 0, 1), (.0265, .003), (.006, .008), (.0055, .03), (.014, .04), (.023, .06), (.026, .092, 1), (.0245, .092, 1), (.0215, .062), (.0, .044, 1)], (0, 0, 0), g, n, 3, 'turned-jellyglass'), GL.turn([(0, .045, 1), (.0125, .0505), (.0205, .061), (.0236, .081, 1), (.0225, .0822), (.012, .0812), (0, .0814, 1)], (0, 0, 0), j, n, 3, 'turned-glassjelly')]
    pr = [(.0008, .1), (.0024, .0992), (.0042, .0972), (.0064, .0955), (.0088, .0937), (.0104, .0914), (.0122, .0893), (.0136, .0865), (.0138, .084), (.0128, .0815)]; c = SP.radial([(lambda a, q=q, z=z, i=i: (q * (1 + .035 * np.sin(4 * a + i * .8)), z + .0004 * np.sin(4 * a + i * .8))) for i, (q, z) in enumerate(pr)], n, cr, 'turned-syllabub'); return out + [c]
def celeryleaves(p, d, a, rnd, n=6):
    """the leafy top of a stalk: flat cut leaves on short stems, going every way"""
    m = SP.coloured('celeryleaf', .5, .1); o = []
    for j in range(n):
        R_ = rnd.uniform(.016, .025); ph = rnd.uniform(0, 6); cup = rnd.uniform(-.25, .45); f = lambda a_: (.5 + .5 * np.abs(np.cos(1.5 * a_)) ** .7) * (1 + .13 * np.sin(13 * a_)); ring = lambda t, dz=0.: (lambda a_: (R_ * t * (f(a_) if t > .5 else .75), dz + R_ * cup * t * t + R_ * .1 * t * np.sin(5 * a_ + ph)))
        q = SP.radial([ring(.22), ring(.6), ring(1.), ring(.96, -.0009), ring(.5, -.0011)], 36, m, 'turned-parsley-celery'); SP.paint(q, lambda P, N, R_=R_, j=j: mix(mix(C(.13, .3, .045), C(.07, .2, .03), .5 + .5 * math.sin(j * 2.3)), C(.36, .5, .17), np.clip(1 - np.abs(np.sin(1.5 * np.arctan2(P[:, 1], P[:, 0]))) * 7, 0, .7)))
        b = a + j * 2.4; e = p + d * rnd.uniform(-.045, .002) + Vector((math.cos(b), math.sin(b), rnd.uniform(-.1, .5))) * .015; q.matrix_world = Matrix.Translation(e) @ Euler((rnd.uniform(-.2, .2), rnd.uniform(.35, 1.1), b)).to_matrix().to_4x4(); o.append(q)
    return o
def flatiron(iron):
    """a sad iron: pointed in front, square behind, with a bent handle"""
    def f(P): y = P[..., 1]; w = .043 * np.sqrt(np.clip(1 - np.clip((y + .03) / .105, 0, 1) ** 1.9, 0, 1)) - .09 * np.clip(P[..., 2] - .006, 0, 1); return SD.I(SD.I((np.abs(P[..., 0]) - w) * .75, np.maximum(-.058 - y, y - .076), .004), np.abs(P[..., 2] - .0155) - .0155, .0035) + .0004 * nz(P, 120, 3)
    b = V().sculpt(f, (-.05, -.066, -.002), (.05, .082, .035), iron, fine(3000, 1500), .0022, 'turned-flatiron', None); hd = [CH.tube(CH.smooth(p, 5), q, iron, 10, 'tube-iron') for p, q in (([(0, -.038, .028), (0, -.044, .05), (0, -.03, .066), (0, .0, .07), (0, .03, .066), (0, .042, .05), (0, .036, .028)], [.0062, .0055, .006, .0075, .006, .0055, .0062]),)]; return [b] + hd
