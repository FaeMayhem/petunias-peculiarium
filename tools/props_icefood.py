"""More for the icebox (31 Dec 2026). Marie: "Heart, brain and hand could use work. And add at least one dish of leftovers each time, ranging from gourmet food to weird food, international food, and strange combos."
SPECIMENS (heart, brain, hand) replace the old ones in tools/props_fridge.py. LEFTOVERS are ten dishes, each its own see-through picture and its own model, stood by the page on the top shelf, one at a time, so that ten dishes
and three sets of contents make thirty iceboxes.

    python3 tools/props_icefood.py glb name ...        assets/3d/ice-<name>.glb
    python3 tools/props_icefood.py sprite name ...     assets/rooms/icebox-left-<name>.webp, and its size in the icebox picture (898 px to the metre)
    python3 tools/props_icefood.py look name ...       /tmp/look-<name>.png, close to, for judging
Everything stands on z = 0 at the origin and faces -y, where the visitor is.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from scipy import ndimage
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw
import room3d as R, sdf3d as SD, props_spreads as SP, props_china as CH, props_glass as GL, props_medium as PM, props_eyes as PE
C, mix, sculpt = SP.C, SP.mix, SP.sculpt
GLB = False
M = lambda n, c, **k: bpy.data.materials.get(n) or R.mat(n, c, **k)
def skin(name, rough=.3, coat=.5):
    m = SP.coloured(name, rough, 0 if GLB else coat); m.use_backface_culling = True; return m
def plate(r=.12): return CH.plate((0, 0, 0), r, CH.ware(), segs=40)
def enamel(r, h): return SP.dish((0, 0, 0), r, h, M('fridgewhite', (.86, .87, .85), rough=.14, coat=.8), M('enamelblue', (.03, .06, .2), rough=.2, coat=.7), .7, 40)

# ---- noise, quick: a box of random numbers, sampled smoothly. fold() is noise of one size only, whose zero lines wind about like the folds of a brain
_V = {}
def _vol(seed, band=None, n=80):
    if (seed, band) not in _V:
        v = np.random.RandomState(seed).normal(size=(n,) * 3)
        if band: q = np.fft.fftfreq(n) * n; k = np.sqrt(q[:, None, None] ** 2 + q[None, :, None] ** 2 + q[None, None, :] ** 2); v = np.real(np.fft.ifftn(np.fft.fftn(v) * np.exp(-((k - band) / (band * .16)) ** 2)))
        _V[(seed, band)] = (v / v.std()).astype(np.float32)
    return _V[(seed, band)]
def _at(v, Q): return ndimage.map_coordinates(v, [Q[..., i].ravel() for i in range(3)], order=1, mode='grid-wrap').reshape(Q.shape[:-1])
def nz(P, f=30., seed=0): return _at(_vol(100 + int(seed)), P * f + 11.3) * .5
def fold(P, wave, seed=0): return _at(_vol(int(seed), 10), P / wave * 8 + 7.7)

def polar(P, a, b):
    """how far each point is from the line a-b, and how far along it (0 to 1)"""
    a, b = np.array(a, float), np.array(b, float); t = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(P - a - t[..., None] * (b - a), axis=-1), t
def line(P, pts):
    d = np.full(P.shape[:-1], 9.)
    for a, b in zip(pts, pts[1:]): d = np.minimum(d, polar(P, a, b)[0])
    return d

# ------------------------------------------------------------------------------------------------ the specimens
def brain():
    """in a pudding basin, turned so that the cleft between the halves shows"""
    def core(P):
        d = None
        for s in (-1, 1):
            h = SD.ell(P, (-.002, s * .0275, .002), (.084, .0375, .053)); h = SD.U(h, SD.ell(P, (-.022, s * .037, -.026), (.046, .024, .024)), .014); h = SD.S(h, SD.cap(P, (-.066, s * .07, -.02), (.03, s * .074, .008), .0075), .008)       # the lobe at the side, and the cleft over it
            d = h if d is None else SD.U(d, h, .007)
        return SD.S(d, SD.box(P, (0, 0, .05), (.1, .0008, .034)), .004)
    def cereb(P): return np.minimum(SD.ell(P, (.056, .024, -.036), (.033, .03, .021)), SD.ell(P, (.056, -.024, -.036), (.033, .03, .021)))
    groove = lambda P: np.exp(-(fold(P, .0265, 3) / .24) ** 2)
    def f(P): d = core(P) + .0052 * groove(P); c = cereb(P) + .0011 * np.sin(P[..., 2] * 1500 + 30 * P[..., 0]); return SD.U(SD.U(d, c, .003), SD.cap(P, (.028, 0, -.03), (.022, 0, -.07), .013, .01), .006)
    vein = lambda P, w, s, t: np.exp(-(fold(P, w, s) / t) ** 2) * (nz(P, 24, 5) > -.05)
    def col(P, N):
        g = groove(P); c = mix(C(.66, .43, .36), C(.5, .29, .25), .5 + .5 * nz(P, 45, 1)); c = mix(c, C(.2, .05, .045), np.clip(g * 1.15 - .12, 0, 1) * .92); c = mix(c, C(.32, .03, .035), np.clip(vein(P, .05, 8, .055), 0, 1) * .8); c = mix(c, C(.13, .06, .13), np.clip(vein(P, .07, 9, .04), 0, 1) * .75)
        b = (cereb(P) < core(P)).astype(float); return mix(c, mix(C(.5, .3, .24), C(.24, .1, .08), .5 + .5 * np.sin(P[:, 2] * 1500 + 30 * P[:, 0])), b * .85)
    b = sculpt(f, (-.095, -.078, -.082), (.1, .078, .068), skin('coldbrain', .24, .7), 26000, .0016, 'turned-brain', col); cream = M('basin2', (.8, .76, .66), rough=.25, coat=.5)
    bowl = [GL.turn([(0, 0, 1), (.058, 0, 1), (.06, .006), (.068, .02), (.098, .092), (.105, .097, 1), (.107, .104), (.101, .107, 1), (.095, .1), (.062, .018), (0, .014, 1)], (0, 0, 0), cream, 56, 3, 'turned-basin')]
    lp = R.label_png('NOT PUDDING', bg=(236, 229, 208), fg=(60, 30, 25), w=360, h=90); pl = R.plane_img(lp, .092, .023, (0, -.0868, .052), (math.radians(69), 0, 0), name='np2', rough=.85)
    return PM.place([b], (0, .0, .117), .62, (.1, -.06, 0)) + bowl + [pl]

def heart():
    """on a china plate, lying on its side: the front of it to the visitor, the point to the left, the great vessels cut short"""
    sulc = [(.012, -.044, .034), (.004, -.047, .008), (-.008, -.044, -.022), (-.017, -.034, -.05), (-.02, -.02, -.066)]; art = [sulc, [(.004, -.047, .008), (-.018, -.04, -.004), (-.034, -.026, -.02)], [(-.008, -.044, -.022), (-.026, -.032, -.034)], [(.012, -.044, .034), (.032, -.034, .03), (.045, -.012, .02), (.044, .012, .0)], [(.036, -.03, .02), (.028, -.036, -.01), (.014, -.036, -.036)], [(.03, -.034, .005), (.038, -.018, -.022)]]
    def muscle(P):
        d = SD.ell(P, (.0, 0, .0), (.05, .043, .056)); d = SD.U(d, SD.ell(P, (-.012, -.002, -.036), (.031, .029, .038)), .026); d = SD.U(d, SD.ell(P, (.016, -.016, .006), (.034, .03, .042)), .018); d = SD.S(d, line(P, sulc) - .0032, .006)
        return d
    def aur(P): w = .0022 * np.sin(P[..., 0] * 380 + 60 * P[..., 2]) * np.sin(P[..., 2] * 330); return np.minimum(SD.ell(P, (.037, -.012, .046), (.022, .021, .021)), SD.ell(P, (-.03, -.012, .044), (.016, .017, .013))) + w
    pipes = [((.006, .004, .035), (.004, .006, .088), .0165, .015, .0118), ((-.012, -.018, .032), (-.024, -.01, .078), .0155, .014, .0112), ((.034, .006, .045), (.035, .008, .09), .0112, .0104, .0082), ((-.034, .018, .034), (-.056, .022, .046), .0085, .008, .0058)]
    def f(P):
        d = SD.U(muscle(P), aur(P), .005); hole = None
        for a, b, r, r2, h in pipes:
            a, b = np.array(a), np.array(b); u = (b - a) / np.linalg.norm(b - a); c = np.maximum(SD.cap(P, a, b + u * .02, r, r2), (P - b) @ u); d = SD.U(d, c, .007); q = SD.cap(P, a + .5 * (b - a), b + u * .03, h); hole = q if hole is None else np.minimum(hole, q)
        d = SD.U(d, SD.cap(P, (.002, .006, .08), (-.0, .012, .102), .0055, .005), .004); d = SD.S(d, hole, .002)
        for L, r in zip(art, (.0027, .002, .0019, .0025, .002, .0017)): d = SD.U(d, line(P, L) - r, .002)
        return d + .0005 * nz(P, 160, 2)
    def col(P, N):
        gr = nz(P * np.array([1, 1, .35]) @ np.array([[.8, 0, .6], [0, 1, 0], [-.6, 0, .8]]), 210, 4); c = mix(C(.27, .028, .024), C(.12, .009, .013), .5 + .7 * nz(P, 38, 3) + .35 * gr); s = line(P, sulc); av = np.abs(P[:, 2] - .032 - .005 * nz(P, 40, 6)); fat = np.maximum(np.clip(1.5 - av / .009, 0, 1), np.clip(1.45 - s / .0075, 0, 1)); fat = np.maximum(fat, .75 * np.clip(1.3 - line(P, art[3]) / .007, 0, 1))
        c = mix(c, mix(C(.74, .52, .24), C(.62, .36, .17), .5 + nz(P, 90, 7)), np.clip(fat * (1 + .6 * nz(P, 70, 8)), 0, .93)); a_ = aur(P); c = mix(c, mix(C(.3, .06, .07), C(.17, .025, .045), .5 + .8 * nz(P, 90, 9)), np.clip((.0025 - a_) / .002, 0, 1) * .9)
        for L, r, k in zip(art, (.0024, .0018, .0017, .0024, .0018, .0015), (0, 1, 0, 0, 1, 0)): c = mix(c, C(.16, .07, .14) if k else C(.42, .015, .02), np.clip(1.5 - line(P, L) / r, 0, 1))
        for a, b, r, r2, h in pipes:
            d, t = polar(P, a, b); a, b = np.array(a), np.array(b); u = (b - a) / np.linalg.norm(b - a); on = np.clip((r * 1.18 - d) / .002, 0, 1) * np.clip((t - .32) * 6, 0, 1); q = np.clip((h * 1.12 - d) / .0012, 0, 1) * np.clip((t - .5) * 9, 0, 1); c = mix(c, C(.78, .5, .42) if r > .012 else C(.42, .33, .42), on * .92); c = mix(c, C(.13, .008, .012), q)
        return c
    o = sculpt(f, (-.075, -.062, -.085), (.075, .06, .112), skin('coldheart', .2, .8), 24000, .0017, 'turned-heart', col); PM.place([o], (.012, .006, .058), -.12, (.12, -1.36, 0)); bpy.context.view_layer.update(); lo = min((o.matrix_world @ v.co).z for v in o.data.vertices); o.location.z -= lo - .0095
    pool = SP.radial([lambda a: (.02 + 0 * a, .0128), lambda a: (.036 + .006 * np.sin(3 * a + 1) + .003 * np.sin(7 * a), .0124), lambda a: (.04 + .006 * np.sin(3 * a + 1) + .003 * np.sin(7 * a), .0104)], 64, M('heartpool', (.16, .008, .01), rough=.08, coat=0 if GLB else 1.), 'turned-pool'); return plate(.128) + [o] + PM.place([pool], (-.012, -.018, -.0016))

def hand():
    """a right hand lying palm down with its fingers bent, muslin wound round the wrist and palm, a label tied on"""
    F = [((.043, .029, .041), (.041, .025, .02), (.0098, .0089, .0082, .0068), .14, (-.12, -.62, -.98)), ((.047, .0095, .0435), (.046, .029, .021), (.0101, .0091, .0084, .007), .03, (-.06, -.66, -1.0)), ((.044, -.0095, .0425), (.042, .027, .021), (.0097, .0087, .008, .0067), -.07, (-.1, -.7, -1.05)), ((.037, -.027, .039), (.034, .02, .019), (.0085, .0075, .007, .0058), -.2, (-.16, -.66, -.95))]
    J = []
    for (p, L, r, yaw, pit) in F:
        q = [np.array(p)]
        for l, a in zip(L, pit): q.append(q[-1] + l * np.array([math.cos(a) * math.cos(yaw), math.cos(a) * math.sin(yaw), math.sin(a)]))
        J.append((q, r))
    J.append(([np.array(v) for v in ((-.018, .03, .03), (.012, .055, .027), (.038, .066, .019), (.059, .064, .0115))], (.0145, .0112, .0102, .0082)))
    def palm(P):
        d = SD.box(P, (.0, .0005, .034), (.045, .036, .0125), .0125); d = SD.U(d, SD.ell(P, (-.012, .026, .026), (.034, .017, .015)), .012); d = SD.U(d, SD.ell(P, (-.014, -.026, .026), (.036, .013, .015)), .012); Q = P * np.array([1, .78, 1.]); return SD.U(d, SD.cap(Q, (-.035, 0, .034), (-.105, 0, .033), .0215, .022), .016)
    def fing(P):
        d = None
        for q, r in J:
            g = None
            for i in range(3): c = SD.cap(P, q[i], q[i + 1], r[i] * .95, r[i + 1]); g = c if g is None else SD.U(g, c, .0035)
            for i in (1, 2): g = SD.U(g, np.linalg.norm(P - q[i] - np.array([0, 0, .0012]), axis=-1) - r[i] * 1.03, .004)                       # the joints stand out a little
            d = g if d is None else SD.U(d, g, .0025)
        return d
    kn = [q[0] + np.array([0, 0, .0045]) for q, r in J[:4]]
    def body(P):
        d = SD.U(palm(P), fing(P), .008)
        for k in kn: d = SD.U(d, np.linalg.norm(P - k, axis=-1) - .0075, .007); d = SD.U(d, SD.cap(P, k + [0, 0, .001], (-.045, k[1] * .35, .0525), .0022, .0012), .006)          # knuckles, and the cords running back from them
        return d
    turns = lambda P: np.mod((P[..., 0] + .42 * P[..., 1] * np.sign(P[..., 2] - .03) + .0035 * nz(P, 24, 2)) / .0185, 1.)          # a bandage: broad turns, each lapping the last
    folds = lambda P: .0014 * turns(P) + .0006 * nz(P * np.array([1, 2.2, 2.2]), 90, 3)
    def bare(P): d = body(P); return d + .00025 * nz(P, 260, 1)
    def col(P, N):
        c = mix(C(.55, .5, .42), C(.42, .38, .35), .5 + .9 * nz(P, 34, 1)); c = mix(c, C(.38, .26, .34), np.clip(nz(P, 22, 6) * 1.3 - .1, 0, .55)); j = np.full(len(P), 1.); tip = np.zeros(len(P))
        for q, r in J:
            for i in (1, 2): j = np.minimum(j, np.linalg.norm(P - q[i] - [0, 0, .006], axis=1))
            tip = np.maximum(tip, np.clip(1.4 - np.linalg.norm(P - q[3], axis=1) / .013, 0, 1))
        for k in kn: j = np.minimum(j, np.linalg.norm(P - k - [0, 0, .004], axis=1))
        c = mix(c, C(.5, .27, .25), np.clip(1.25 - j / .009, 0, .6)); c = mix(c, C(.27, .19, .27), tip * .62); v = np.exp(-(fold(P, .05, 4) / .06) ** 2) * (P[:, 2] > .038) * (P[:, 0] < .05); return mix(c, C(.24, .27, .34), v * .5)
    o = [sculpt(bare, (-.02, -.05, -.004), (.142, .085, .062), skin('coldhand', .42, .25), 15000, .0016, 'turned-hand', col)]
    nail = M('nailgrey', (.5, .42, .44), rough=.22, coat=0 if GLB else .6); lun = M('nailedge', (.72, .68, .58), rough=.4)
    for n, (q, r) in enumerate(J):
        d = q[3] - q[2]; d /= np.linalg.norm(d); up = np.array([0, 0, 1.]) if n < 4 else np.array([-.15, .55, .85]); up = up - (up @ d) * d; up /= np.linalg.norm(up); s = np.cross(up, d); e = PM.ico(1., (0, 0, 0), nail, 3); e.name = 'turned-nail'; w = r[3]
        mx = Matrix(((d[0], s[0], up[0], 0), (d[1], s[1], up[1], 0), (d[2], s[2], up[2], 0), (0, 0, 0, 1))); T_ = lambda sc, off: Matrix.Translation(Vector(q[3] + d * off + up * w * .52)) @ mx @ Matrix.Diagonal((sc[0], sc[1], sc[2], 1)); e.matrix_world = T_((w * 1.12, w * .8, w * .56), w * .12); o.append(e)
        g = PM.ico(1., (0, 0, 0), lun, 2); g.name = 'turned-nailtip'; g.matrix_world = T_((w * .5, w * .7, w * .42), w * .86); o.append(g)
    lin = SP.coloured('handmuslin', .95, 0); lin.use_backface_culling = True
    def wrap(P): d = palm(P) - .0046 - folds(P); d = np.maximum(d, P[..., 0] - .017 - .004 * np.sin(P[..., 1] * 130)); return np.maximum(d, -.108 - P[..., 0])
    def lc(P, N): u = turns(P); c = mix(C(.66, .6, .47), C(.36, .3, .21), np.clip(np.exp(-u / .07) + np.exp(-(1 - u) / .03) * .6, 0, 1) * .85 + .3 * nz(P, 60, 5)); return mix(c, C(.34, .1, .06), np.clip(1.2 - np.linalg.norm((P - [-.108, 0, .033]) * [.7, 1, 1], axis=1) / .024, 0, .8))
    o.append(sculpt(wrap, (-.115, -.055, .002), (.03, .06, .066), lin, 13000, .0017, 'turned-muslin', lc)); tw = M('stringm', (.55, .44, .26), rough=.95)
    ring = lambda x, k: CH.tube([(x + .001 * math.sin(3 * a), 1.29 * k * math.cos(a), .0335 + k * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)], [.0013] * 2, tw, 5, 'tube-tie'); o += [ring(-.064, .0285), ring(-.0665, .0288)]
    lb = R.label_png('MONDAY', bg=(232, 224, 200), fg=(50, 40, 30), w=260, h=90); pl = R.plane_img(lb, .058, .02, (-.06, .0455, .03), (math.radians(80), 0, math.radians(180)), name='mon2', rough=.85); o += [pl, CH.tube([(-.063, .034, .047), (-.06, .0445, .043), (-.06, .0455, .039)], [.0009] * 2, tw, 5, 'tube-tie')]
    return PM.place(o, (.0, .0, -.0015), math.pi + .42)

# ------------------------------------------------------------------------------------------------ the leftovers
def wellington():
    ax = np.array([math.cos(-.95), math.sin(-.95), 0.]); sd = np.array([-ax[1], ax[0], 0.])
    def loc(P): return P @ ax, P @ sd, P[..., 2] - .033
    prof = lambda s, z: (np.abs(s / .04) ** 2.5 + np.abs(z / .032) ** 2.5) ** (1 / 2.5)
    def lattice(l, s): a = np.sin((l + s) * 260), np.sin((l - s) * 260); return np.maximum(np.clip(a[0] * 3 - 2, 0, 1), np.clip(a[1] * 3 - 2, 0, 1))
    def f(P): l, s, z = loc(P); d = (prof(s, z) - 1) * .031 - .0022 * lattice(l, s) * (z > .005); d = np.maximum(d, l - .034 + .0006 * nz(P, 120, 1)); return SD.I(d, -.058 - l + .02 * np.clip(prof(s, z) - .5, 0, 1), .012)
    def meat(l, s, z, P):
        q = prof(s, z); c = mix(C(.62, .085, .075), C(.42, .13, .09), np.clip((q - .38) * 4, 0, 1)); c = mix(c, C(.2, .085, .045), np.clip((q - .66) * 12, 0, 1)); c = mix(c, C(.075, .05, .03), np.clip((q - .74) * 20, 0, 1)); c = mix(c, C(.72, .55, .3), np.clip((q - .885) * 25, 0, 1)); c = mix(c, C(.52, .27, .09), np.clip((q - .965) * 40, 0, 1)); return c * (1 + .3 * nz(P, 190, 2))[:, None]
    def col(P, N): l, s, z = loc(P); c = SP.crust(P, N, 3., (.62, .36, .12), (.34, .14, .035)); c = mix(c, C(.72, .44, .15), lattice(l, s) * (z > .005) * .5); return np.where(((N @ ax) > .6)[:, None], meat(l, s, z, P), c)
    m = skin('coldpastry', .42, .3); o = [sculpt(f, (-.08, -.085, -.004), (.08, .085, .072), m, 13000, .0017, 'turned-wellington', col)]; o = PM.place(o, (-.026, .024, .012))
    def fs(P): q = prof(P[..., 0], P[..., 1]); return np.maximum((q - 1) * .031, np.abs(P[..., 2]) - .0065 + .0005 * nz(P, 120, 3))
    def cs(P, N): c = SP.crust(P, N, 5., (.62, .36, .12), (.34, .14, .035)); return np.where((np.abs(N[:, 2]) > .6)[:, None], meat(0, P[:, 0], P[:, 1], P), c)
    o += PM.place([sculpt(fs, (-.045, -.036, -.01), (.045, .036, .01), m, 7000, .0014, 'turned-slice', cs)], (.052, -.042, .026), -.12, (.42, 0, 0)); g = M('gravy', (.14, .05, .015), rough=.1, coat=0 if GLB else .8)
    return plate(.125) + o + PM.place([SP.radial([lambda a: (.012 + 0 * a, .002), lambda a: (.03 + .006 * np.sin(2 * a), .0015), lambda a: (.034 + .006 * np.sin(2 * a), .0)], 40, g, 'turned-gravy')], (.035, -.052, .0092)) + sprig((-.07, -.052, .013), 2)

def sprig(at, seed=1, col=(.07, .2, .04)):
    rnd = random.Random(seed); m = M('parsley', col, rough=.6); o = []
    for k in range(16): o.append(PM.ico(.0065, (rnd.gauss(0, .009), rnd.gauss(0, .008), rnd.uniform(.0, .013)), m, 1, (1, .75, .4), .9, seed + k)); o[-1].rotation_euler = (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 6)); o[-1].name = 'turned-parsley'
    return PM.place(o, at)

def orange_png():
    im = Image.new('RGB', (512, 512), (216, 104, 12)); d = ImageDraw.Draw(im); d.ellipse((22, 22, 490, 490), fill=(246, 222, 170)); rnd = random.Random(2)
    for k in range(10):
        a0, a1 = k * 36 + 2.5, k * 36 + 33.5; pts = [(256 + r * math.cos(math.radians(a)), 256 + r * math.sin(math.radians(a))) for r, a in [(26, (a0 + a1) / 2)] + [(212, a0 + (a1 - a0) * t / 8) for t in range(9)]]; d.polygon(pts, fill=(238, 134, 24))
        for _ in range(40): a = math.radians(rnd.uniform(a0 + 4, a1 - 4)); r = rnd.uniform(60, 195); d.line([(256 + q * math.cos(a), 256 + q * math.sin(a)) for q in (r, r + 22)], fill=rnd.choice([(250, 170, 60), (226, 112, 14)]), width=4)
    p = os.path.join(SP.TEX, 'orange-slice.png'); im.save(p); return p

def duck():
    def f(P): d = SD.ell(P, (-.022, 0, .034), (.05, .036, .032)); d = SD.U(d, SD.cap(P, (.01, -.004, .034), (.062, -.012, .026), .021, .0105), .018); d = SD.U(d, SD.cap(P, (.06, -.012, .026), (.092, -.017, .026), .0062, .0056), .004); d = SD.U(d, SD.ell(P, (.094, -.0175, .0265), (.0095, .0095, .0085)), .004); return d + .0009 * np.sin(P[..., 0] * 330 + 3 * nz(P, 60, 1)) * np.sin(P[..., 1] * 360) * (P[..., 0] < .05)
    def col(P, N): c = mix(C(.42, .13, .03), C(.16, .035, .012), .42 + .7 * nz(P, 42, 1) + .3 * np.clip(N[:, 2], 0, 1)); return mix(c, C(.76, .66, .5), np.clip((P[:, 0] - .068) * 200, 0, 1))
    o = PM.place([sculpt(f, (-.08, -.045, -.002), (.11, .045, .074), skin('duckglaze', .16, .9), 11000, .0019, 'turned-duck', col)], (-.01, .022, .01), .2); p = orange_png(); peel = M('orangepeel', (.75, .24, .02), rough=.45)
    def sl(x, y, z, tilt, a): t = [GL.turn([(0, -.0022, 1), (.0265, -.0022, 1), (.0272, 0), (.0265, .0022, 1), (0, .0022, 1)], (0, 0, 0), peel, 36, 2, 'turned-peel')] + [PM.disc_img(p, .0262, (0, 0, s * .0026), (0 if s > 0 else math.pi, 0, 0), 'orange-face', .3) for s in (1, -1)]; return PM.place(t, (x, y, z), a, (tilt, 0, 0))
    for v in ((-.05, -.044, .03, .98, -.25), (-.012, -.05, .031, .95, .05), (.032, -.046, .03, 1.0, .3)): o += sl(*v)
    s = M('orangesauce', (.42, .13, .01), rough=.07, coat=0 if GLB else 1.); return plate(.125) + o + [SP.radial([lambda a: (.02 + 0 * a, .0112), lambda a: (.05 + .005 * np.sin(3 * a + 2) + .003 * np.sin(5 * a), .0108), lambda a: (.054 + .005 * np.sin(3 * a + 2) + .003 * np.sin(5 * a), .0088)], 60, s, 'turned-sauce')] + sprig((.072, -.02, .012), 6)

def lomein():
    white = M('carton', (.82, .81, .77), rough=.55, coat=.1); wire = M('cartonwire', (.6, .61, .62), metal=1., rough=.3); b, t, h = .034, .05, .092
    def wall(k): return [(b * x, b * y * .82, 0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))][k], [(t * x, t * y * .82, h) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))][k]
    V = [wall(k)[0] for k in range(4)] + [wall(k)[1] for k in range(4)]; me = bpy.data.meshes.new('carton'); me.from_pydata(V, [], [(3, 2, 1, 0)] + [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)]); o = bpy.data.objects.new('turned-carton', me); bpy.context.collection.objects.link(o); me.materials.append(white); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .0014; bv = o.modifiers.new('b', 'BEVEL'); bv.width = .0009; bv.segments = 2; out = [o]
    for s, a in ((-1, 2.15), (1, 1.95)):                                                                                # the two big flaps, folded back
        L = .03; T2 = t * .82; q = [(s * t, -s * T2, h), (s * t, s * T2, h), (s * (t + L * math.sin(a)), s * T2 * .8, h + L * math.cos(a)), (s * (t + L * math.sin(a)), -s * T2 * .8, h + L * math.cos(a))]; me = bpy.data.meshes.new('flap'); me.from_pydata(q, [], [(0, 1, 2, 3)]); f_ = bpy.data.objects.new('turned-flap', me); bpy.context.collection.objects.link(f_); me.materials.append(white); f_.modifiers.new('s', 'SOLIDIFY').thickness = .0012; out.append(f_)
    im = Image.new('RGB', (400, 400), (233, 231, 226)); d = ImageDraw.Draw(im); red = (176, 26, 22)                       # a pagoda, in red, as they all have
    for k, w in enumerate((70, 95, 122)): y = 96 + 74 * k; d.polygon([(200 - w - 26, y + 34), (200 - w * .62, y), (200 + w * .62, y), (200 + w + 26, y + 34), (200 + w, y + 28), (200 - w, y + 28)], fill=red); d.rectangle((200 - w * .55, y + 32, 200 + w * .55, y + 70), outline=red, width=6); [d.rectangle((200 + i * w * .3 - 4, y + 34, 200 + i * w * .3 + 4, y + 70), fill=red) for i in (-1, 0, 1)]
    d.rectangle((196, 58, 204, 98), fill=red); d.ellipse((190, 48, 210, 68), fill=red); d.rectangle((52, 316, 348, 326), fill=red); p = os.path.join(SP.TEX, 'pagoda.png'); im.save(p); sl = math.atan((t - b) * .82 / h); out.append(R.plane_img(p, .05, .05, (0, -(b * .82 + (t - b) * .82 * .47) - .0011, h * .47), (math.pi / 2 + sl, 0, 0), name='pagoda', rough=.6))
    nd = SP.coloured('noodles', .28, 0 if GLB else .5); rnd = random.Random(4)
    for k in range(46):
        a = rnd.uniform(0, 6.28); r0 = rnd.uniform(.006, .036); pts = []; w = rnd.uniform(2.2, 4.4) * rnd.choice([-1, 1]); z0 = h - .014 + .03 * (k / 46)
        for i in range(6): r = r0 * (1 + .35 * math.sin(i * 1.7 + k)); pts.append((r * math.cos(a) * 1.1, r * math.sin(a) * .85, z0 + .008 * math.sin(i * 1.9 + k) - .012 * (r / .04) ** 2)); a += w / 5
        q = CH.tube(CH.smooth(pts, 4), [.0021] * 2, nd, 6, 'tube-noodle'); g = rnd.uniform(.0, 1); SP.paint(q, lambda P, N: np.tile(mix(C(.66, .4, .13), C(.4, .19, .05), g), (len(P), 1))); out.append(q)
    grn, rd, br = M('scallion', (.12, .34, .05), rough=.45), M('redpepper', (.55, .03, .02), rough=.25, coat=0 if GLB else .6), M('porkbit', (.42, .14, .08), rough=.45)
    for k in range(13): m = (grn, rd, br)[k % 3]; q = R.box((.013, .004, .0025) if m is not br else (.014, .009, .004), (rnd.uniform(-.036, .036), rnd.uniform(-.03, .03), h + .014 + rnd.uniform(-.003, .004)), m, .001, rot=(rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), rnd.uniform(0, 3))); q.name = 'turned-bit'; out.append(q)
    st = M('chopstick', (.5, .3, .13), rough=.5); out += [PM.rod((.008, .006, .06), (.052, .034, .185), .0022, st, 8, .003), PM.rod((-.002, .01, .06), (.066, .02, .178), .0022, st, 8, .003)]
    out.append(CH.tube(CH.smooth([(-t - .001, 0, h - .012), (-t - .012, -.022, h - .03), (-.03, -t * .82 - .02, h - .046), (.03, -t * .82 - .02, h - .046), (t + .012, -.022, h - .03), (t + .001, 0, h - .012)], 5), [.0009] * 2, wire, 6, 'tube-wire')); PM.place(out, (0, 0, 0), .3); k = Matrix.Scale(.94, 4)
    for o in out: o.matrix_world = k @ o.matrix_world
    return out

def pierogi():
    def f(P):
        r = np.hypot(P[..., 0], P[..., 1]); d = SD.I(SD.ell(P, (0, .004, .012), (.031, .026, .0135)), -P[..., 1] - .002, .008); a = np.arctan2(P[..., 1], P[..., 0]); rim = np.maximum(np.abs(r - .0315) - .0052, np.abs(P[..., 2] - .006 - .001 * np.sin(a * 17)) - .0026); return SD.U(d, np.maximum(rim, -P[..., 1] - .003), .004)
    m = skin('dumpling', .3, .5); o = []; rnd = random.Random(3)
    for k, (x, y, z, a, tx) in enumerate(((-.045, .01, .012, 2.5, .15), (.035, .03, .012, .6, .1), (-.004, -.03, .013, 3.3, -.1), (.048, -.022, .014, 4.5, .15), (-.03, .042, .02, .2, .2), (.004, .012, .031, 1.9, -.15), (-.034, -.018, .03, 3.9, .2))):
        o += PM.place([sculpt(f, (-.04, -.006, -.004), (.04, .04, .028), m, 1700, .0021, 'turned-pierogi', lambda P, N, k=k: mix(mix(C(.78, .66, .42), C(.68, .5, .26), .4 + .6 * nz(P, 60, k)), C(.42, .19, .05), np.clip(nz(P, 38, k + 9) * 2.2 + N[:, 2] * .9 - .9, 0, .85)))], (x, y, z), a, (tx, 0, 0))
    on = SP.coloured('friedonion', .3, 0 if GLB else .5)
    for k in range(26): a = rnd.uniform(0, 6.28); x, y = rnd.gauss(0, .036), rnd.gauss(0, .03); z = .034 + .016 * math.exp(-(x * x + y * y) / .0016); l = rnd.uniform(.007, .016); q = CH.tube(CH.smooth([(x + l * t * math.cos(a) - l * .5 * t * t * math.sin(a), y + l * t * math.sin(a) + l * .5 * t * t * math.cos(a), z + .003 * math.sin(t * 3 + k)) for t in (-1, 0, 1)], 3), [.0011, .0019, .001], on, 5, 'tube-onion'); g = rnd.random(); SP.paint(q, lambda P, N: np.tile(mix(C(.5, .25, .06), C(.17, .06, .015), g), (len(P), 1))); o.append(q)
    cr = M('sourcream', (.85, .82, .74), rough=.45, coat=0 if GLB else .1); o += [PM.ico(.019, (.022, -.006, .044), cr, 3, (1.15, 1, .55), .5, 3)]; o[-1].name = 'turned-cream'
    for k in range(9): q = R.box((.0045, .002, .0008), (.022 + rnd.gauss(0, .009), -.006 + rnd.gauss(0, .008), .055), M('chive', (.1, .28, .04), rough=.5), .0002, rot=(0, rnd.uniform(-.4, .4), rnd.uniform(0, 3))); q.name = 'turned-chive'; o.append(q)
    return enamel(.098, .027) + o

def maki_png(k):
    im = Image.new('RGB', (400, 400), (14, 22, 14)); d = ImageDraw.Draw(im); rnd = random.Random(k); d.ellipse((16, 16, 384, 384), fill=(226, 222, 206))
    for _ in range(420): a, r = rnd.uniform(0, 6.28), 178 * math.sqrt(rnd.random()); x, y, t = 200 + r * math.cos(a), 200 + r * math.sin(a), rnd.uniform(0, 3.14); g = rnd.randint(205, 246); [d.ellipse((x + q * math.cos(t) - 8, y + q * math.sin(t) - 8, x + q * math.cos(t) + 8, y + q * math.sin(t) + 8), fill=(g, g - 3, g - 16)) for q in (-7, 0, 7)]
    d.rounded_rectangle((116, 118, 222, 232), 18, fill=(206, 62, 44) if k % 2 else (150, 22, 30)); [d.line((116 + 14 * i, 124, 134 + 14 * i, 226), fill=(236, 150, 120) if k % 2 else (186, 60, 60), width=4) for i in range(1, 7, 2)]; d.ellipse((214, 128, 296, 212), fill=(126, 170, 62)); d.ellipse((232, 144, 280, 196), fill=(196, 214, 128)); d.rounded_rectangle((168, 226, 268, 290), 14, fill=(232, 178, 52)); p = os.path.join(SP.TEX, 'maki-%d.png' % k); im.save(p); return p
def maki():
    wood = M('sushiwood', (.36, .19, .08), rough=.5); o = [R.box((.21, .115, .012), (0, 0, .026), wood, .003), R.box((.012, .1, .02), (-.075, 0, .01), wood, .002), R.box((.012, .1, .02), (.075, 0, .01), wood, .002)]; nori = M('nori', (.012, .022, .012), rough=.35, coat=0 if GLB else .3)
    def roll(k, x, y, z, a, tilt=None): r, h = .0185, .024; return PM.place([GL.turn([(0, 0, 1), (r, 0, 1), (r * 1.03, .002), (r * 1.03, h - .002), (r, h, 1), (0, h, 1)], (0, 0, 0), nori, 36, 2, 'turned-nori')] + [PM.disc_img(maki_png(k % 4), r * .985, (0, 0, h + .0004), (0, 0, 0), 'maki-top', .45), PM.disc_img(maki_png(k % 4), r * .985, (0, 0, -.0004), (math.pi, 0, 0), 'maki-under', .45)], (x, y, z), a, tilt)
    for k, (x, y) in enumerate(((-.078, .028), (-.036, .03), (.008, .028), (-.06, -.012), (-.016, -.013))): o += roll(k, x, y, .0322, k * 1.3)
    o += roll(5, .034, -.03, .0505, .25, (math.pi / 2, 0, 0)) + roll(6, -.034, .012, .0566, .5) + roll(7, .052, .034, .0505, -.35, (math.pi / 2, 0, 0)); w = PM.ico(.011, (.083, -.028, .04), M('wasabi', (.3, .46, .12), rough=.7), 3, (1.1, 1, .8), .6, 2); w.name = 'turned-wasabi'; o.append(w); g = SP.coloured('ginger', .25, 0 if GLB else .5); rnd = random.Random(1)
    for k in range(7): q = PM.ico(.012, (.082 + rnd.gauss(0, .006), .012 + rnd.gauss(0, .007), .037 + .003 * k), g, 2, (1.1, .8, .13), .7, k); q.rotation_euler = (rnd.uniform(-.7, .7), rnd.uniform(-.5, .5), rnd.uniform(0, 6)); q.name = 'turned-ginger'; SP.paint(q, lambda P, N, k=k: np.tile(C(.8, .5, .38) * (.85 + .04 * k), (len(P), 1))); o.append(q)
    return o

def stargazy():
    def fish(P): d = SD.cap(P, (0, 0, -.03), (0, 0, .012), .0135, .0125); d = SD.U(d, SD.cap(P, (0, 0, .01), (.0, -.002, .034), .0118, .0042), .008); d = SD.S(d, SD.cap(P * np.array([.35, 1, 1]), (0, -.012, .028), (0, -.001, .0375), .0014), .002); g = np.abs(np.linalg.norm((P - [0, 0, .03]) * [1, 1, 1], axis=-1) - .031); return d * 1. + .0012 * np.exp(-(g / .0012) ** 2)
    def fc(P, N): b = np.clip(P[:, 1] * 110 + .35, 0, 1); c = mix(C(.6, .62, .6), C(.05, .09, .14), b); c = mix(c, C(.5, .4, .2), np.clip(1 - np.abs(b - .42) * 6, 0, .5)); g = np.abs(np.linalg.norm(P - [0, 0, .03], axis=1) - .031); return mix(c, C(.12, .05, .05), np.exp(-(g / .0014) ** 2) * .8) * (1 + .25 * nz(P, 210, 2))[:, None]
    m = skin('pilchard', .16, .8); m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .35; ew, ep = M('fisheye', (.78, .74, .5), rough=.1, coat=0 if GLB else 1.), M('codpupil', (.01, .01, .01), rough=.08); r = .1; o = []
    for k in range(6):
        a = math.radians((262, 322, 22, 82, 142, 202)[k]); q = [sculpt(fish, (-.017, -.017, -.03), (.017, .017, .042), m, 2100, .0016, 'turned-fish', fc)] + [PM.ico(.0043, (s * .0088, -.0005, .0215), ew, 2, (.55, 1, 1)) for s in (-1, 1)] + [PM.ico(.0024, (s * .0108, -.0005, .0215), ep, 2, (.5, 1, 1)) for s in (-1, 1)]; o += PM.place(q, (.062 * math.cos(a), .062 * math.sin(a), .053), a + math.pi / 2, (.34 if k % 2 else .24, 0, 0))
    def top(x):
        def g(a): n = np.stack([x * r * np.cos(a), x * r * np.sin(a), 0 * a], -1); return x * r, .044 + .021 * (1 - x ** 2.4) + .0022 * nz(n, 60, 1) - (.004 if x > .93 else 0)
        return g
    cr = skin('fishcrust', .4, .3); crust = SP.radial([top(x) for x in (.04, .12, .22, .32, .42, .52, .62, .72, .82, .9, .96)] + [lambda a: (r * 1.02 + .002 * np.sin(a * 34), .046 + .003 * np.sin(a * 34)), lambda a: (r * 1.07, .044 + .002 * np.sin(a * 34)), lambda a: (r * 1.04, .038 + 0 * a)], 136, cr, 'turned-crust'); SP.paint(crust, lambda P, N: SP.crust(P, N, 4., (.66, .4, .14), (.36, .15, .035))); tin = M('pietin', (.36, .37, .38), metal=.8, rough=.42)
    lv = [];
    for k in range(5): a = k * 1.257; q = PM.ico(.013, (.016 * math.cos(a), .016 * math.sin(a), .068), cr, 2, (1.2, .6, .2)); q.rotation_euler = (0, -.25, a); q.name = 'turned-leaf'; SP.paint(q, lambda P, N: SP.crust(P, N, 6., (.62, .36, .12), (.36, .15, .035))); lv.append(q)
    return [GL.turn([(0, 0, 1), (r * .76, 0, 1), (r * .78, .003), (r * 1.0, .04), (r * 1.1, .043, 1), (r * 1.1, .045, 1), (r * .98, .042, 1)], (0, 0, 0), tin, 48, 2, 'turned-tin'), crust] + lv + o

def aspic():
    jel = PE.clear('aspicjelly', (.5, .38, .08), .3 if GLB else .22, .03); fl = lambda a, k: 1 + k * np.abs(np.cos(a * 5)) ** .6; s = lambda r, z, k: (lambda a: (r * fl(a, k), z)); o = plate(.12); h = .078
    j = SP.radial([s(.014, h, 0), s(.036, h, .03), s(.049, h - .004, .07), s(.055, h - .016, .1), s(.06, .04, .1), s(.066, .012, .1), s(.068, .0, .1), s(.03, .0, .0)], 90, jel, 'turned-aspic'); yolk, wht, pea, car = M('yolk', (.86, .5, .06), rough=.6), M('eggwhite', (.86, .85, .8), rough=.25), M('pea', (.2, .4, .05), rough=.4), M('carrotcoin', (.8, .24, .02), rough=.45); q = []; rnd = random.Random(6)
    for k in range(6): a = -1.57 + k * 1.047; T = [GL.turn([(0, -.002, 1), (.0165, -.002, 1), (.0172, 0), (.0165, .002, 1), (0, .002, 1)], (0, 0, 0), wht, 30, 2, 'turned-egg'), GL.turn([(0, -.0026, 1), (.0092, -.0026, 1), (.0092, .0026, 1), (0, .0026, 1)], (0, 0, 0), yolk, 24, 1, 'turned-yolk')]; q += PM.place(T, (.05 * math.cos(a), .05 * math.sin(a), .022), a + math.pi / 2, (math.pi / 2, 0, 0))
    sh = SP.coloured('shrimp', .25, 0 if GLB else .5)
    for k in range(6):
        a = -1.05 + k * 1.047; pts = [(.0115 * math.cos(t), 0, .0115 * math.sin(t)) for t in np.linspace(-1.1, 3.6, 12)]; b = CH.tube(pts, [.0016, .0034, .0048, .0054, .005, .0036], sh, 9, 'tube-shrimp'); SP.paint(b, lambda P, N: mix(C(.86, .56, .42), C(.8, .2, .09), np.clip(np.sin(np.arctan2(P[:, 2], P[:, 0]) * 9) * 1.6, 0, 1))); tl = PM.ico(.0045, (.0055, 0, -.0125), sh, 1, (1.5, .35, .8)); SP.paint(tl, lambda P, N: np.tile(C(.78, .17, .06), (len(P), 1))); q += PM.place([b, tl], (.043 * math.cos(a), .043 * math.sin(a), .054), a + math.pi / 2, (0, .2 * (-1) ** k, 0))
    for k in range(30): a, r_, z = rnd.uniform(0, 6.28), rnd.uniform(.0, .042), rnd.uniform(.008, .066); e = PM.ico(.0038, (r_ * math.cos(a), r_ * math.sin(a), z), pea, 2); e.name = 'turned-pea'; q.append(e)
    for k in range(6): a = k * 1.05 + .4; q += PM.place([GL.turn([(0, -.0016, 1), (.0075, -.0016, 1), (.0075, .0016, 1), (0, .0016, 1)], (0, 0, 0), car, 18, 1, 'turned-carrot')], (.026 * math.cos(a), .026 * math.sin(a), .07), a)
    lt = skin('lettuce', .5, .1)
    for k in range(9):
        a = k * .7; L = []
        for u in np.linspace(0, 1, 7): L.append([( .055 + .055 * u, (v * .03) * (1 - .35 * u * u), .0095 + .017 * u + .005 * (u > 0) * math.sin(v * 7 + k + u * 4) * u) for v in np.linspace(-1, 1, 11)])
        V = [p for r_ in L for p in r_]; F = [(i * 11 + j_, i * 11 + j_ + 1, (i + 1) * 11 + j_ + 1, (i + 1) * 11 + j_) for i in range(6) for j_ in range(10)]; w = GL._mesh(V, F, lt, (0, 0, 0), True, 'turned-lettuce'); lt.use_backface_culling = False; SP.paint(w, lambda P, N: mix(C(.42, .56, .18), C(.09, .26, .04), (P[:, 0] - .055) * 16)); q += PM.place([w], (0, 0, 0), a)
    return o + PM.place([j] + [e for e in q if not e.name.startswith('turned-lettuce')], (0, 0, .0125)) + [e for e in q if e.name.startswith('turned-lettuce')]

def bananas():
    def ban(P): x = P[..., 0]; zc = .014 + 9. * x ** 2 * .5; yc = 2.2 * x ** 2; r = .0135 * np.clip(1.06 - np.abs(x / .068) ** 5, .25, 1); return np.maximum(np.hypot(P[..., 1] - yc, P[..., 2] - zc) - r, np.abs(x) - .066) * .8
    def ham(P): lap = .0011 * np.sin((P[..., 0] * 150) + np.arctan2(P[..., 2] - .014, P[..., 1])); return np.maximum(np.abs(ban(P) - .0012 - lap) - .0019, np.abs(P[..., 0] + .002 * np.sin(P[..., 1] * 300)) - .044)
    bm_, hm = skin('banana', .45, .2), skin('hamwrap', .25, .6); o = []; hb = lambda P, N: mix(mix(C(.82, .7, .4), C(.72, .55, .24), .5 + .6 * nz(P, 60, 1)), C(.26, .13, .04), np.clip((np.abs(P[:, 0]) - .058) * 130, 0, 1)); hc = lambda P, N: mix(mix(C(.66, .24, .2), C(.76, .38, .32), .5 + .8 * nz(P, 45, 3)), C(.86, .76, .64), np.clip(np.cos(P[:, 0] * 95 + np.arctan2(P[:, 2] - .014, P[:, 1]) * 1.) * 6 - 5, 0, 1))
    for k, y in enumerate((.041, .006, -.029)): o += PM.place([sculpt(ban, (-.074, -.02, -.004), (.074, .03, .054), bm_, 1800, .0022, 'turned-banana', hb), sculpt(ham, (-.052, -.022, -.006), (.052, .03, .042), hm, 4200, .0014, 'turned-hamwrap', hc)], (.004 * k, y, .011), .06 * (k - 1))
    hol = M('hollandaise', (.8, .5, .07), rough=.16, coat=0 if GLB else .8)
    for k, y in enumerate((.041, .006, -.029)):                                                                         # the sauce lies over each one and runs down its side
        def sauce(P, k=k): a = np.arctan2(P[..., 1] - 2.2 * P[..., 0] ** 2, P[..., 2] - .014); e = .021 + .006 * np.sin(a * 2.3 + k * 2) + .004 * np.sin(a * 5 + k); run = .75 + .5 * np.sin(P[..., 0] * 190 + k * 1.7) + .3 * np.sin(P[..., 0] * 330 + k); return SD.I(np.abs(ban(P) - .0062) - .0026, np.maximum(np.abs(P[..., 0] - .004 * (k - 1)) - e, (np.abs(a) - .95 - .45 * run) * .018), .003)
        o += PM.place([sculpt(sauce, (-.045, -.03, -.004), (.045, .034, .046), hol, 3000, .0017, 'turned-sauce')], (.004 * k, y, .011), .06 * (k - 1))
    pool = SP.radial([lambda a: (.02 + 0 * a, .011), lambda a: (.058 + .005 * np.sin(4 * a), .0105), lambda a: (.062 + .005 * np.sin(4 * a), .008)], 60, hol, 'turned-pool'); rnd = random.Random(2)
    for k in range(20): q = R.box((.003, .0016, .0006), (rnd.gauss(0, .012), rnd.uniform(-.04, .055), .0405 + rnd.uniform(-.001, .001)), M('paprika', (.45, .06, .015), rough=.8), .0002, rot=(0, 0, rnd.uniform(0, 3))); q.name = 'turned-fleck'; o.append(q)
    return enamel(.1, .024) + [pool] + PM.place(o, (0, -.004, 0), .35)

def sandwich():
    cr, br = C(.36, .15, .045), C(.8, .66, .42)
    def slab(P): d2 = np.maximum(np.abs(P[..., 0]) - .053, np.abs(P[..., 1] + .006) - .047); b = np.minimum(np.hypot(P[..., 0] - .029, P[..., 1] - .037) - .0275, np.hypot(P[..., 0] + .029, P[..., 1] - .037) - .0275); d2 = SD.U(d2, b, .01); return d2
    cut = lambda P: (P[..., 0] * .72 + P[..., 1] * .694)                                                                # cut corner to corner; the half toward the visitor
    def half(z0, t):
        def f(P): d = SD.I(slab(P), np.abs(P[..., 2] - z0) - t, .004); return np.maximum(d, cut(P) - .001) + .0007 * nz(P, 230, 3)
        return f
    def col(P, N): e = np.clip((slab(P) + .0042) / .0025, 0, 1); c = mix(br, C(.6, .42, .2), .35 + .9 * nz(P, 230, 3)); return mix(c, cr * (1 + .3 * nz(P, 60, 2))[:, None], e)
    m = skin('sandwichbread', .85, 0); o = [sculpt(half(z, .0072), (-.062, -.06, z - .012), (.062, .072, z + .012), m, 5200, .0021, 'turned-bread', col) for z in (.0085, .0335)]
    def pb(P): d = SD.I(slab(P) + .003 + .003 * nz(P, 50, 4), np.abs(P[..., 2] - .0185) - .0034, .003); return np.maximum(d, cut(P) - .005 - .003 * nz(P, 70, 5)) + .0006 * nz(P, 170, 6)
    o.append(sculpt(pb, (-.062, -.06, .012), (.062, .072, .026), M('peanutbutter', (.45, .23, .07), rough=.3, coat=0 if GLB else .4), 4200, .0018, 'turned-pb')); pk, pr = M('pickleflesh', (.42, .5, .12), rough=.2, coat=0 if GLB else .6), M('pickleskin', (.1, .19, .025), rough=.3); rnd = random.Random(3)
    for k, u in enumerate((-.046, -.022, .002, .026, .048)): c = np.array([u * .694 - .009 * .72, -u * .72 - .009 * .694]); q = [GL.turn([(0, -.0014, 1), (.0128, -.0014, 1), (.0128, .0014, 1), (0, .0014, 1)], (0, 0, 0), pk, 26, 1, 'turned-pickle'), GL.turn([(.0126, -.0016, 1), (.0136, -.0012), (.0136, .0012), (.0126, .0016, 1)], (0, 0, 0), pr, 26, 1, 'turned-pickleskin')]; q[0].name = 'turned-pickle'; o += PM.place(q, (c[0], c[1], .0242 + .0012 * (k % 2)), rnd.uniform(0, 6), (rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), 0))
    o = PM.place(o, (0, .026, .0), -.767 + math.pi + .2 - .0); return plate(.118) + PM.place(o, (0, 0, .0105)) + PM.place([GL.turn([(0, -.0014, 1), (.0128, -.0014, 1), (.0128, .0014, 1), (0, .0014, 1)], (0, 0, 0), pk, 26, 1, 'turned-pickle')], (-.045, -.042, .0115), 0, (.06, 0, 0))

def tamales():
    hs = skin('cornhusk', .7, .05)
    def body(P): x = P[..., 0]; w = .0195 * np.clip(1.05 - (np.abs(x) / .062) ** 4 * .5, .3, 1); w = np.where(x > .05, w * np.clip(1 - (x - .05) * 9, .5, 1), w); q = np.hypot(P[..., 1], (P[..., 2] - .018) * 1.22) - w; a = np.arctan2(P[..., 2] - .018, P[..., 1]); return np.maximum(q, np.abs(x) - .068 - .004 * np.sin(a * 5)) * .85 + .0007 * np.sin(a * 34 + 2 * nz(P, 30, 1))
    def hc(P, N): a = np.arctan2(P[:, 2] - .018, P[:, 1]); c = mix(C(.72, .58, .32), C(.5, .36, .16), .5 + .35 * np.sin(a * 34) + .7 * nz(P * [.3, 1, 1], 60, 2)); return mix(c, C(.34, .2, .08), np.clip((np.abs(P[:, 0]) - .055) * 60, 0, .7))
    tie = M('husktie', (.52, .39, .18), rough=.8); o = []
    def one(k, x, y, z, a, t=0.): q = [sculpt(body, (-.075, -.024, -.003), (.075, .024, .04), hs, 3800, .0018, 'turned-tamale', hc)] + [CH.tube([(.03 * s, .0208 * math.cos(b), .018 + .0172 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 17)], [.0015] * 2, tie, 5, 'tube-tie') for s in (-1, 1)]; return PM.place(q, (x, y, z), a, (0, t, 0))
    o += one(0, -.012, .048, .01, .15) + one(1, .0, .012, .01, -.1) + one(2, -.01, .03, .042, .32)
    def masa(P): return np.maximum(np.hypot(P[..., 1], (P[..., 2] - .017) * 1.15) - .0165, np.abs(P[..., 0]) - .042 + .002 * nz(P, 80, 1)) + .0006 * nz(P, 190, 2)
    def mc(P, N): r = np.hypot(P[:, 1], P[:, 2] - .017); c = mix(C(.82, .64, .28), C(.7, .5, .18), .5 + .7 * nz(P, 90, 2)); return mix(c, mix(C(.4, .05, .015), C(.2, .03, .01), .5 + nz(P, 130, 4)), np.clip((.0085 - r) * 500, 0, 1) * (P[:, 0] > .036))
    leaf = [];
    V = [(x, w * .036 * (1 - .3 * (x / .07) ** 2), .002 + .009 * w * w + .0008 * math.sin(w * 40)) for x in np.linspace(-.066, .07, 13) for w in np.linspace(-1, 1, 25)]; F = [(i * 25 + j, i * 25 + j + 1, (i + 1) * 25 + j + 1, (i + 1) * 25 + j) for i in range(12) for j in range(24)]; op = SP.coloured('huskopen', .7, 0); lf = GL._mesh(V, F, op, (0, 0, 0), True, 'turned-husk'); SP.paint(lf, lambda P, N: mix(C(.74, .6, .34), C(.52, .38, .18), .5 + .4 * np.sin(P[:, 1] * 1100) + .5 * nz(P, 40, 3)))
    o += PM.place([lf] + PM.place([sculpt(masa, (-.05, -.022, -.004), (.05, .022, .038), skin('masa', .65, .1), 5200, .0017, 'turned-masa', mc)], (0, 0, .003)), (.004, -.042, .012), -.55); return plate(.128) + o

import props_veg as PV, props_victorian as VI
SPECIMENS = dict(heart=heart, brain=brain, hand=hand); LEFTOVERS = dict(wellington=wellington, lomein=lomein, stargazy=stargazy, duck=duck, bananas=bananas, pierogi=pierogi, aspic=aspic, maki=maki, sandwich=sandwich, tamales=tamales, **PV.LEFT); PX = 898

if __name__ == '__main__':
    sys.modules['props_icefood'] = sys.modules['__main__']; import props3d as P3
    mode, names = sys.argv[1], sys.argv[2:] or list(LEFTOVERS)
    GLB = PE.GLB = mode == 'glb'; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    def one(fn, k):
        def go():
            d = fn(CH.ware()); d = d if isinstance(d, dict) else dict(enumerate(d))
            for n_, v in d.items():
                if n_ != k: [bpy.data.objects.remove(q) for q in v]
            return d[k]
        return go
    import props_cookbooks as CB
    def small(fn):
        VI.LIGHT = PV.LIGHT = .42; o = fn(); VI.LIGHT = PV.LIGHT = 1.; return o
    LOOKS = {'cookbooks': lambda: CB.shelf(R.mat('bookshelfwood', (.07, .19, .18), rough=.45, coat=.3)), 'calf': lambda: PM.place(VI.calfhead(), (0, 0, 0), -.62), 'foot': lambda: PM.place(VI.trotter(1), (-.05, 0, .03), -.6, (.2, 0, 0)) + PM.place(VI.trotter(2), (.03, .05, .03), 2.4, (2.9, 0, 0)), 'eeltable': lambda: small(VI.jelliedeels), 'livetub': lambda: small(lambda: VI.tub(VI.CH.ware())), 'soup': lambda: small(lambda: VI.soupplate(VI.CH.ware())), 'jelly': lambda: small(lambda: VI.jellyglass((.62, .3, .03), 0) + PM.place(VI.jellyglass((.5, .02, .04), 1), (.07, 0, 0))), 'rack': lambda: small(lambda: VI.toastrack(R.mat('forknickel', (.6, .6, .58), metal=1, rough=.22))), 'toast': lambda: small(VI.toastsandwich), 'hog': lambda: small(VI.hedgehog), 'pie': lambda: small(VI.pigeonpie), 'iron': lambda: __import__('props_dishes').flatiron(R.mat('castiron', (.05, .05, .054), rough=.33, metal=.8)), 'brain2': lambda: small(brain), 'celery': lambda: small(VI.celeryvase), 'calfside': lambda: PM.place(VI.calfhead(), (0, 0, 0), -.1), 'calfback': lambda: PM.place(VI.calfhead(), (0, 0, 0), 2.3), 'pig': lambda: PM.place(VI.pigface(), (0, 0, 0), -.75), 'pigside': lambda: PM.place(VI.pigface(), (0, 0, 0), -.1), 'book': lambda: PM.open_book((0, 0, 0), 0, VI.bookpage()), 'chunks': lambda: sum((PM.place(VI.eelchunk(.0125, .017, k), (.04 * k, 0, 0), k * 1.2, (.7 * k, 0, 0)) for k in range(5)), []), **{k: one(VI.table, k) for k in ('morning2', 'midday2', 'afternoon2', 'evening2', 'night2')}, **{'slate%d' % k: one(VI.slate, k) for k in range(2)}}
    for n in names:
        s = P3.reset(); os.makedirs(SP.TEX, exist_ok=True); SP.gen_textures(); objs = {**SPECIMENS, **LEFTOVERS, **PV.BASKETS, **VI.VICTORIAN, **LOOKS}[n](); bpy.context.view_layer.update()
        if mode == 'glb': P3.export_glb('assets/3d/ice-%s.png' % n); continue
        dg = bpy.context.evaluated_depsgraph_get(); c, k = math.cos(math.radians(4)), math.sin(math.radians(4)); X, Y = [], []
        for o in bpy.context.scene.objects:
            if o.type != 'MESH' or o not in objs: continue
            e = o.evaluated_get(dg); me = e.to_mesh(); q = [o.matrix_world @ v.co for v in me.vertices]; X += [v.x for v in q]; Y += [v.z * c + v.y * k for v in q]; e.to_mesh_clear()
        px = PX if mode == 'sprite' else 3600; pad = 6 if mode == 'sprite' else 20; w, h = [math.ceil((max(v) - min(v)) * px) + 2 * pad for v in (X, Y)]; s.cycles.samples = int(os.environ.get('PEC_SAMPLES', 64)); P3.lamp_glow((0, -.45, .1), 3, (.9, .95, 1.), .3)
        f = '/tmp/look-%s.png' % n; P3.shoot(s, f, elev=4 if mode == 'sprite' else 22, yaw=0 if mode == 'sprite' else -12, anchor='center', target=((w, h if mode == 'sprite' else int(h * 1.3)), (pad, pad, w - pad, (h if mode == 'sprite' else int(h * 1.3)) - pad)), key=1.5)
        if mode == 'sprite': Image.open(f).save(os.path.join(ROOT, 'assets/rooms/icebox-left-%s.webp' % n), quality=88, method=6); print('LEFT', n, w, h, 'middle', round(-min(X) * px + pad), 'faces', sum(len(o.data.polygons) for o in objs if o.type == 'MESH'), flush=True)
