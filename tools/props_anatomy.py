"""The anatomy of The Works and the Subject's frame, sculpted in 3D (17 Dec 2026, Marie: "Scan the entire build for flat items.
I don't want flat items where they shouldn't be flat. It's important to me.") They were engraving-style drawings (assets/stickers)
floating in 3D jars and laid out as the skeleton in the laboratory. These are preserved specimens: pale, waxy, a little translucent,
sculpted as signed distance fields (sdf3d.py) in the same views and proportions as the drawings, so they sit where those sat.
The drawings themselves stay for the flat places (the ledger plates, the reanimation, stickers).
   python3 tools/props_anatomy.py [heart brain ... | organs | bones] [--quick]
Writes assets/rooms/organ-<name>.png (the lab's jars), assets/scene/org-<name>.png (the study desk's jars, fitted to the old boxes)
and assets/rooms/bone-<name>.png (the Subject's frame on the lab wall)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P
import sdf3d as D
import numpy as np
from PIL import Image

QUICK = '--quick' in sys.argv
STK = os.path.join(ROOT, 'assets/stickers/')

def R(P_, axis, deg):
    """rotate the sampling points, so the shape turns by +deg about axis (x, y or z) through the origin"""
    a = math.radians(-deg); c, s = math.cos(a), math.sin(a); X, Y, Z = P_[..., 0], P_[..., 1], P_[..., 2]
    if axis == 'x': return np.stack([X, c * Y - s * Z, s * Y + c * Z], -1)
    if axis == 'y': return np.stack([c * X + s * Z, Y, -s * X + c * Z], -1)
    return np.stack([c * X - s * Y, s * X + c * Y, Z], -1)
def T(P_, d): return P_ - np.asarray(d, np.float32)
def chain(P_, pts, r0, r1=None, k=.006):
    """a smooth tube through the points, its radius running from r0 to r1"""
    r1 = r0 if r1 is None else r1; n = len(pts) - 1; d = None
    for i in range(n):
        ra = r0 + (r1 - r0) * i / n; rb = r0 + (r1 - r0) * (i + 1) / n
        e = D.cap(P_, pts[i], pts[i + 1], ra, rb); d = e if d is None else D.U(d, e, k)
    return d
def sculpt(fn, lo, hi, m, name, step=None):
    st = step or (.0016 if not QUICK else .003)
    v, f = D.mesh(fn, lo, hi, st); o = D.to_blender(v, f, name); o.data.materials.append(m); return o

def flesh(name, col, sss=.35, rough=.42, sheen=.2, tex='plaster', scale=14, amt=.18):
    m = mat(name, col, rough=rough, sheen=sheen, tex=TX[tex], scale=scale, amt=amt, bump=.15, coat=.25)
    b = m.node_tree.nodes['Principled BSDF']
    try: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.008, .004, .003)
    except Exception: pass
    return m
VESSEL = lambda: flesh('vessel', (.72, .56, .46), sss=.3)
VEIN = lambda: flesh('vein', (.32, .32, .44), sss=.2)
CART = lambda: flesh('cartilage', (.84, .78, .64), sss=.45, rough=.35)

# ------------------------------------------------------------------------------------------------ the works
def heart():
    m = flesh('myocard', (.5, .2, .17)); fat = flesh('epifat', (.82, .7, .45), sss=.4)
    def body(P_):
        Q = R(P_, 'y', -28)
        d = D.ell(Q, (0, 0, -.008), (.042, .037, .056))
        d = D.U(d, D.ell(P_, (-.026, .008, .034), (.026, .024, .021)), .01)              # right atrium
        d = D.U(d, D.ell(P_, (.03, -.004, .036), (.016, .012, .011)), .006)              # left auricle
        d = D.U(d, D.ell(P_, (.0, -.004, .022), (.04, .034, .026)), .015)                    # broad at the base
        return d
    sculpt(body, (-.07, -.06, -.08), (.07, .06, .07), m, 'heart')
    def vessels(P_):
        d = chain(P_, [(.002, .004, .035), (.0, .004, .08), (.018, .016, .092), (.03, .03, .07)], .013, .011)   # aorta and its arch
        for (a, b) in (((-.003, .004, .085), (-.008, .004, .112)), ((.008, .008, .09), (.01, .008, .114)), ((.018, .014, .09), (.024, .016, .11))):
            d = D.U(d, D.cap(P_, a, b, .0048, .004), .003)
        d = D.U(d, chain(P_, [(.012, -.018, .03), (.016, -.02, .062), (.03, -.015, .07)], .011, .009), .004)   # pulmonary trunk
        return d
    sculpt(vessels, (-.03, -.04, .02), (.05, .05, .125), VESSEL(), 'vessels')
    sculpt(lambda P_: D.cap(P_, (-.028, .006, .045), (-.028, .006, .092), .0095), (-.045, -.01, .03), (-.01, .025, .105), VEIN(), 'svc')

def brain():
    m = flesh('brain', (.74, .6, .55), sss=.45, tex='plaster', scale=20, amt=.12)
    def f(P_):
        X, Y, Z = P_[..., 0], P_[..., 1], P_[..., 2]
        d = D.ell(P_, (0, 0, .008), (.085, .062, .058))
        d = D.U(d, D.ell(P_, (-.02, 0, -.026), (.05, .052, .03)), .018)                     # temporal lobe
        d = D.S(d, D.ell(P_, (-.005, 0, -.012), (.035, .08, .006)), .006)                     # the lateral fissure
        # gyri: winding folds, a warped interference of waves
        g = np.sin(X * 210 + 3.2 * np.sin(Z * 160 + Y * 90)) * np.sin(Z * 200 + 3 * np.sin(X * 150)) + .35 * np.sin(Y * 260 + X * 120)
        d = d + .0028 * (np.abs(g) - .45) * (d < .006)
        cb = D.ell(P_, (.058, 0, -.042), (.034, .046, .021)); cb = cb + .0012 * np.sin(Z * 520 + X * 60)   # cerebellum, finely leaved
        d = D.U(d, cb, .004)
        d = D.U(d, D.cap(P_, (.026, 0, -.035), (.018, 0, -.082), .012, .009), .008)            # brainstem
        return d
    sculpt(f, (-.1, -.075, -.095), (.1, .075, .075), m, 'brain', step=.0012 if not QUICK else .003)

def eyeball():
    sc = mat('sclera', (.9, .87, .8), rough=.3, coat=.4); sc.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .4; o = []
    e = sph(.012, (0, 0, 0), sc)                                                                 # the globe: a true sphere
    nerve = cyl(.0019, .01, (.0155, 0, 0), sc, rot=(0, math.pi / 2, 0), verts=24); smooth_mod(nerve, 1)
    vein = flesh('evein', (.55, .12, .1), sss=.2)
    rnd = random.Random(3)
    for k in range(7):   # a few fine vessels over the white, running from the back toward the iris
        a0 = rnd.uniform(0, 2 * math.pi); pts = []
        for t in np.linspace(0, 1, 6):
            th = math.radians(70 - 55 * t); ph = a0 + .3 * math.sin(t * 5 + k)
            pts.append((.0121 * math.cos(th) * 1, .0121 * math.sin(th) * math.cos(ph), .0121 * math.sin(th) * math.sin(ph)))
        cu = bpy.data.curves.new('ev', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .00018
        spl = cu.splines.new('POLY'); spl.points.add(len(pts) - 1)
        for q_, c_ in zip(spl.points, pts): q_.co = (c_[0], c_[1], c_[2], 1)
        o_ = bpy.data.objects.new('ev', cu); bpy.context.collection.objects.link(o_); o_.data.materials.append(vein)
    iris = cyl(.0055, .0008, (-.0118, 0, 0), mat('iris', (.25, .38, .45), rough=.4, tex=TX['nap'], scale=200, amt=.5), rot=(0, math.pi / 2, 0), verts=48)
    cyl(.0022, .001, (-.0122, 0, 0), mat('pupil', (.01, .01, .012), rough=.2), rot=(0, math.pi / 2, 0), verts=32)
    sph(.0072, (-.0098, 0, 0), glass((.95, .97, .98), rough=.01), (.45, 1, 1))
    muscle = flesh('emuscle', (.62, .3, .28));
    for ob in list(bpy.context.scene.objects): pass
    for ob in [x for x in bpy.context.scene.objects if x.type == 'MESH']: ob.rotation_euler.z += math.radians(-35)   # turned so the iris shows
    return None

def lungs():
    m = flesh('lung', (.62, .38, .38), sss=.3, tex='plaster', scale=10, amt=.35)
    def f(P_):
        X, Z = P_[..., 0], P_[..., 2]
        rl = D.ell(P_, (-.056, 0, -.005), (.048, .036, .108)); rl = D.I(rl, D.box(P_, (-.06, 0, 0), (.06, .06, .12)), .01)
        rl = D.S(rl, D.cap(P_, (-.1, -.04, .0), (-.02, -.04, -.04), .003), .002)                  # fissures between the lobes
        rl = D.S(rl, D.cap(P_, (-.1, -.04, .035), (-.01, -.04, .01), .003), .002)
        ll = D.ell(P_, (.054, 0, -.012), (.044, .034, .104))
        ll = D.S(ll, D.ell(P_, (.022, -.03, -.035), (.026, .04, .035)), .01)                     # the cardiac notch
        ll = D.S(ll, D.cap(P_, (.1, -.04, .02), (.01, -.04, -.03), .003), .002)
        d = D.U(rl, ll, .003)
        d = d + .0006 * np.sin(X * 260 + 2 * np.sin(Z * 170)) * np.sin(Z * 230 + 2 * np.sin(X * 140))   # lobules
        tr = D.cap(P_, (0, .005, .16), (0, .005, .08), .0095)
        tr = tr + .0012 * np.abs(np.sin(Z * 380))                                               # tracheal rings
        tr = D.U(tr, D.cap(P_, (0, .005, .082), (-.032, .005, .055), .007, .006), .004)
        tr = D.U(tr, D.cap(P_, (0, .005, .082), (.03, .005, .052), .007, .006), .004)
        return d, tr
    sculpt(lambda P_: f(P_)[0], (-.11, -.045, -.12), (.105, .045, .1), m, 'lungs')
    sculpt(lambda P_: f(P_)[1], (-.045, -.01, .045), (.045, .02, .17), CART(), 'trachea')

def liver():
    m = flesh('liver', (.36, .13, .09), sss=.2, rough=.3)
    def f(P_):
        d = D.ell(P_, (-.025, 0, 0), (.085, .055, .048))
        d = D.U(d, D.ell(P_, (.06, -.005, .012), (.065, .04, .024)), .02)                      # left lobe, tapering
        d = D.I(d, -(P_[..., 2] + .04 - .25 * (P_[..., 0] + .1) * .3), .01)                    # flatter underneath
        d = D.S(d, D.cap(P_, (.02, -.06, .06), (.03, -.06, .0), .004), .003)                   # the falciform notch
        return d
    sculpt(f, (-.12, -.065, -.06), (.13, .065, .06), m, 'liver')
    sph(.012, (-.035, -.035, -.042), flesh('gall', (.32, .4, .18), sss=.4), (1, .8, 1.6))

def spleen():   # broad and dark with a notched edge, after Gray's plate; the first one was a plain bent tube, and it read as a hot dog (Marie, 25 Dec)
    m = flesh('spleen', (.2, .045, .1), sss=.12, rough=.3)
    def f(P_):
        Q = R(P_, 'y', 14)
        d = D.U(D.ell(Q, (.004, 0, -.016), (.05, .024, .052)), D.ell(Q, (-.008, .002, .03), (.036, .021, .042)), .022)
        d = D.S(d, D.ell(Q, (-.03, -.034, .004), (.034, .024, .066)), .01)                      # the hollow face, where the stomach lay
        d = D.S(d, D.ell(Q, (.026, -.036, -.036), (.028, .022, .026)), .009)                    # and the kidney's
        for x, z, r in ((.043, .03, .004), (.0535, .002, .005), (.0555, -.022, .004)): d = D.S(d, D.ell(Q, (x + .004, 0, z), (.0095, .03, r)), .007)   # the notches in the front border
        return d + .0005 * np.sin(P_[..., 0] * 190 + P_[..., 2] * 120) * np.sin(P_[..., 2] * 210)
    sculpt(f, (-.075, -.04, -.095), (.08, .04, .095), m, 'spleen')
    def ves(P_, dz, r, y):
        d = chain(P_, [(-.05, y - .006, -.012 + dz), (-.026, y, -.004 + dz), (-.006, y + .004, .002 + dz)], r)
        for e in ((-.002, .024), (.012, .006), (.008, -.016)): d = D.U(d, chain(P_, [(-.014, y + .003, .0 + dz), (e[0], y + .012, e[1] + dz), (e[0] + .006, y + .024, e[1] * 1.3 + dz)], r * .72, r * .45), .003)
        return d
    sculpt(lambda P_: ves(P_, .005, .0042, -.022), (-.06, -.045, -.05), (.04, .02, .055), flesh('splenic artery', (.62, .26, .2), sss=.3), 'artery')
    sculpt(lambda P_: ves(P_, -.008, .0052, -.018), (-.06, -.045, -.06), (.04, .02, .05), VEIN(), 'vein')

def kidney():   # one by itself for the study desk's jar, cut end towards you, with its vessels and ureter left on
    m = flesh('kidney', (.3, .075, .06), sss=.18, rough=.28)
    def f(P_):
        Q = R(P_, 'y', -9)
        d = D.U(D.ell(Q, (.004, 0, .03), (.034, .025, .034)), D.ell(Q, (.004, 0, -.03), (.031, .024, .032)), .012)
        d = D.U(d, D.ell(Q, (.014, 0, 0), (.027, .025, .046)), .012)
        d = D.S(d, D.ell(Q, (-.032, -.006, 0), (.03, .032, .02)), .01)                          # the hilum, bitten well in: it's what makes a kidney a kidney
        return d + .0007 * np.sin(Q[..., 2] * 150 + 1) * np.sin(Q[..., 0] * 120)                 # a memory of the lobes it had before birth
    sculpt(f, (-.05, -.035, -.075), (.055, .035, .075), m, 'kidney')
    def fat(P_):
        d = None
        for x, y, z, r in ((-.013, -.004, .013, .008), (-.012, -.008, -.012, .008), (-.008, -.01, .002, .009), (-.016, .004, .0, .008), (-.018, -.002, .02, .005), (-.017, -.006, -.019, .005)):
            e = D.ell(P_, (x, y, z), (r, r, r)); d = e if d is None else D.U(d, e, .004)
        return d
    sculpt(fat, (-.035, -.03, -.035), (.012, .02, .035), flesh('fat', (.82, .66, .34), sss=.4), 'fat')
    sculpt(lambda P_: chain(P_, [(-.008, -.012, .01), (-.03, -.014, .014), (-.052, -.012, .02)], .005), (-.065, -.03, -.0), (.005, .005, .035), flesh('renal artery', (.66, .2, .15), sss=.3), 'artery')
    sculpt(lambda P_: chain(P_, [(-.008, -.012, .0), (-.03, -.015, .0), (-.055, -.014, .003)], .0065), (-.07, -.032, -.02), (.005, .005, .02), VEIN(), 'vein')
    sculpt(lambda P_: chain(P_, [(-.006, -.01, -.008), (-.022, -.013, -.014), (-.029, -.012, -.034), (-.028, -.01, -.06), (-.032, -.01, -.082)], .0058, .0032), (-.05, -.03, -.092), (.005, .005, .005), flesh('ureter', (.84, .74, .58), sss=.4), 'ureter')

def stomach():
    m = flesh('stomach', (.74, .48, .42), sss=.35)
    def f(P_):
        d = D.cap(P_, (-.03, 0, .085), (-.016, 0, .05), .008)                                     # oesophagus
        d = D.U(d, D.ell(P_, (.01, 0, .042), (.036, .03, .034)), .012)                            # fundus
        d = D.U(d, chain(P_, [(.008, 0, .03), (.02, 0, -.01), (.004, 0, -.042), (-.03, 0, -.05)], .032, .016, k=.012), .012)
        d = D.U(d, chain(P_, [(-.03, 0, -.05), (-.046, 0, -.042), (-.054, 0, -.02)], .009), .004)   # pylorus and duodenum
        return d + .0008 * np.sin(P_[..., 2] * 260)
    sculpt(f, (-.07, -.04, -.09), (.06, .04, .1), m, 'stomach')

def kidneys():
    m = flesh('kidney', (.46, .2, .15), sss=.3, rough=.3)
    def kid(P_, sx, z):
        d = D.ell(P_, (sx * .045, 0, z), (.022, .015, .042))
        return D.S(d, D.ell(P_, (sx * .025, 0, z), (.01, .02, .016)), .006)
    sculpt(lambda P_: D.U(kid(P_, -1, .004), kid(P_, 1, -.004), .001), (-.075, -.02, -.055), (.075, .02, .055), m, 'kidneys')
    def ves(P_):
        a = D.cap(P_, (-.006, .01, .07), (-.006, .01, -.07), .0055)                                # aorta
        for sx, z in ((-1, .004), (1, -.004)): a = D.U(a, D.cap(P_, (-.006, .01, z + .006), (sx * .028, .004, z + .006), .0028), .002)
        return a
    sculpt(ves, (-.04, -.005, -.075), (.035, .02, .075), VESSEL(), 'aorta')
    def vc(P_):
        a = D.cap(P_, (.008, .012, .07), (.008, .012, -.07), .0065)
        for sx, z in ((-1, .004), (1, -.004)): a = D.U(a, D.cap(P_, (.008, .012, z - .004), (sx * .028, .006, z - .004), .0032), .002)
        return a
    sculpt(vc, (-.035, -.005, -.075), (.04, .025, .075), VEIN(), 'ivc')
    sculpt(lambda P_: D.U(chain(P_, [(-.026, -.004, -.006), (-.024, -.004, -.04), (-.012, -.004, -.075)], .0022), chain(P_, [(.026, -.004, -.014), (.024, -.004, -.045), (.012, -.004, -.075)], .0022), .001),
           (-.035, -.015, -.08), (.035, .005, -.0), flesh('ureter', (.8, .7, .55)), 'ureters')

def guts():
    colm = flesh('colon', (.72, .56, .4), sss=.3); smm = flesh('ileum', (.8, .5, .45), sss=.35)
    path = [(-.11, 0, -.1), (-.115, 0, -.02), (-.11, 0, .07), (-.09, 0, .12), (0, 0, .13), (.09, 0, .12), (.115, 0, .07), (.115, 0, -.02),
            (.1, 0, -.1), (.06, 0, -.13), (.015, 0, -.12), (.0, 0, -.16), (.0, 0, -.2)]
    def colon(P_):
        d = chain(P_, path, .024, .015, k=.01)
        X, Z = P_[..., 0], P_[..., 2]
        return d - .003 * np.abs(np.sin((X + Z) * 160))                                           # haustra: the bulging pouches
    sculpt(colon, (-.15, -.035, -.215), (.15, .035, .16), colm, 'colon')
    sculpt(lambda P_: chain(P_, [(-.11, 0, -.1), (-.12, 0, -.13), (-.115, -.004, -.145)], .006, .004), (-.13, -.012, -.155), (-.1, .01, -.09), colm, 'appendix')
    rnd = random.Random(7); pts = []
    for r_, z in enumerate(np.arange(.075, -.09, -.019)):   # the small intestine, folded back and forth through the middle
        xs = np.linspace(-.068, .068, 9) if r_ % 2 == 0 else np.linspace(.068, -.068, 9)
        for x in xs: pts.append((float(x) + rnd.uniform(-.006, .006), -.004 + rnd.uniform(-.006, .006), float(z) + rnd.uniform(-.006, .006)))
    sculpt(lambda P_: chain(P_, pts, .0105, .0105, k=.004), (-.1, -.03, -.11), (.1, .03, .11), smm, 'ileum', step=.002 if not QUICK else .003)

def tongue():
    m = flesh('tongue', (.74, .38, .38), sss=.5, tex='nap', scale=60, amt=.35)
    def f(P_):
        X, Y, Z = P_[..., 0], P_[..., 1], P_[..., 2]
        w = .024 + .014 * np.clip((Z + .04) / .1, 0, 1)
        d = D.ell(P_, (0, 0, .0), (.034, .014, .07)); d = D.U(d, D.ell(P_, (0, .004, .05), (.03, .016, .03)), .02)
        d = D.S(d, D.cap(P_, (0, -.016, -.06), (0, -.016, .03), .0025), .004)                    # the groove down the middle
        d = d + .0007 * np.sin(X * 900) * np.sin(Z * 900) * (Y < 0)                               # papillae
        d = D.U(d, D.ell(P_, (0, .006, .085), (.016, .006, .014)), .006)                         # epiglottis
        return d
    sculpt(f, (-.045, -.03, -.08), (.045, .03, .105), m, 'tongue', step=.0012 if not QUICK else .003)
    for (x, z) in ((-.012, .036), (.012, .036), (0, .043), (-.006, .04), (.006, .04)): sph(.0028, (x, -.016, z), m, (1, .5, 1))   # the V of papillae at the back

def larynx():
    c = CART()
    def f(P_):
        X, Z = P_[..., 0], P_[..., 2]
        d = D.cap(P_, (0, .006, .0), (0, .006, -.16), .011)
        d = d + .0018 * np.abs(np.sin(Z * 330))                                                   # tracheal rings
        th = D.S(D.ell(P_, (0, -.002, .04), (.032, .022, .03)), D.ell(P_, (0, .007, .04), (.029, .022, .04)), .002)   # the thyroid shield, curved round the front
        th = D.S(th, D.ell(P_, (0, -.03, .07), (.009, .03, .01)), .002)                         # the notch at its top
        th = D.U(th, D.ell(P_, (0, -.02, .055), (.005, .005, .007)), .004)                       # the Adam's apple
        d = D.U(d, th, .005)
        d = D.U(d, D.cap(P_, (0, .004, .014), (0, .004, .004), .016), .003)                      # cricoid
        hy = D.cap(P_, (-.024, .0, .085), (0, -.008, .088), .003); hy = D.U(hy, D.cap(P_, (.024, 0, .085), (0, -.008, .088), .003), .003)
        d = D.U(d, hy, .002)
        d = D.U(d, D.ell(R(P_, 'x', -10), (0, .008, .1), (.012, .004, .02)), .003)               # epiglottis
        return d
    sculpt(f, (-.04, -.03, -.175), (.04, .03, .13), c, 'larynx')

def handbones():
    b = bone_mat('hbone')
    def f(P_):
        d = None
        for x in (-.016, -.006, .004, .014):   # two rows of carpals, packed together
            for z in (-.046, -.036):
                e = D.ell(P_, (x, 0, z), (.0062, .0045, .0055)); d = e if d is None else D.U(d, e, .0025)
        fing = [(-.022, -.034, 2, .026, -38), (-.011, -.03, 3, .028, -8), (-.0005, -.03, 3, .031, 0), (.0105, -.031, 3, .029, 7), (.02, -.033, 3, .023, 15)]
        for k, (x, z0, n, L, deg) in enumerate(fing):
            ang = math.radians(deg); p = np.array([x, 0, z0]); dirv = np.array([math.sin(ang), 0, math.cos(ang)])
            mc = .03 if k == 0 else .046
            q = p + dirv * mc; d = D.U(d, D.cap(P_, tuple(p), tuple(q), .0042, .0034), .002)
            d = D.U(d, D.ell(P_, tuple(q), (.0045, .004, .0042)), .002); p = q + dirv * .004
            for j in range(n):
                L_ = L * (1 - .25 * j); q = p + dirv * L_
                d = D.U(d, D.cap(P_, tuple(p), tuple(q), .0034 - .0005 * j, .0028 - .0005 * j), .0015)
                d = D.U(d, D.ell(P_, tuple(q), (.0034 - .0005 * j, .003, .0032)), .0015); p = q + dirv * .0032
        return d
    sculpt(f, (-.07, -.012, -.06), (.06, .012, .14), b, 'hand', step=.0008 if not QUICK else .0016)

# ------------------------------------------------------------------------------------------------ the frame: bones
def longbone(L, head, foot, r=.012, name='bone', bowed=0.):
    """a long bone standing upright: shaft, and the shapes of its two ends"""
    b = bone_mat(name)
    def f(P_):
        d = chain(P_, [(0, 0, -L / 2 + .02), (bowed, 0, 0), (0, 0, L / 2 - .02)], r, r * .9, k=.01)
        for kind, z, sgn in ((head, L / 2, 1), (foot, -L / 2, -1)):
            if kind == 'ball': d = D.U(d, D.ell(P_, (-.012, 0, z - sgn * .012), (.022, .02, .021)), .012); d = D.U(d, D.ell(P_, (.016, 0, z - sgn * .028), (.012, .011, .014)), .01)
            elif kind == 'condyles': d = D.U(d, D.U(D.ell(P_, (-.014, 0, z - sgn * .014), (.016, .02, .016)), D.ell(P_, (.014, 0, z - sgn * .014), (.016, .02, .016)), .006), .012)
            elif kind == 'plateau': d = D.U(d, D.ell(P_, (0, 0, z - sgn * .014), (.032, .024, .014)), .014)
            elif kind == 'knob': d = D.U(d, D.ell(P_, (0, 0, z - sgn * .008), (r * 1.6, r * 1.4, .012)), .008)
            elif kind == 'hook': d = D.U(d, D.ell(P_, (.004, .004, z - sgn * .012), (.012, .013, .02)), .008)
        return d
    sculpt(f, (-.05, -.035, -L / 2 - .02), (.05, .035, L / 2 + .02), b, name)
def femur(): longbone(.44, 'ball', 'condyles', .012, 'femur', bowed=.006)
def humerus(): longbone(.32, 'ball', 'condyles', .010, 'humerus')
def shin():
    longbone(.38, 'plateau', 'knob', .013, 'tibia')
    for o in [x for x in bpy.context.scene.objects if x.type == 'MESH']: o.location.x -= .008
    b = bone_mat('fib'); sculpt(lambda P_: D.U(D.cap(P_, (.026, .006, -.18), (.026, .006, .17), .0055, .006), D.U(D.ell(P_, (.026, .006, .175), (.009, .008, .012)), D.ell(P_, (.026, .006, -.18), (.008, .008, .014)), .006), .006),
                                (.01, -.01, -.2), (.045, .02, .2), b, 'fibula')
def forearm():
    b = bone_mat('fa')
    sculpt(lambda P_: D.U(chain(P_, [(-.008, 0, .13), (-.012, 0, 0), (-.006, 0, -.13)], .0075, .006), D.U(D.ell(P_, (-.008, .004, .14), (.011, .014, .02)), D.ell(P_, (-.006, 0, -.135), (.007, .007, .008)), .006), .006),
           (-.03, -.025, -.16), (.01, .025, .17), b, 'ulna')
    sculpt(lambda P_: D.U(chain(P_, [(.012, 0, .12), (.016, 0, 0), (.01, 0, -.125)], .0055, .008), D.U(D.ell(P_, (.012, 0, .125), (.009, .009, .006)), D.ell(P_, (.008, 0, -.13), (.016, .012, .011)), .008), .006),
           (-.01, -.025, -.155), (.035, .025, .14), b, 'radius')
def spine():
    b = bone_mat('vert')
    def f(P_):
        d = None
        for k in range(17):
            z = .09 - k * .0115; r = .0075 + .0035 * k / 16; x = .004 * math.sin(k / 16 * math.pi * 1.4)
            e = D.ell(P_, (x, 0, z), (r * 1.5, r * 1.1, .0052))
            e = D.U(e, D.cap(P_, (x - r * 2.2, .007, z), (x + r * 2.2, .007, z), .002), .003)       # transverse processes
            e = D.U(e, D.cap(P_, (x, .006, z), (x, .02, z - .006), .002), .002)                  # spinous process, behind
            d = e if d is None else D.U(d, e, .0004)
        return d
    sculpt(f, (-.035, -.015, -.115), (.035, .03, .11), b, 'spine', step=.0011 if not QUICK else .002)
def ribcage():
    b = bone_mat('rib'); c = CART()
    def f(P_):
        d = D.cap(P_, (0, -.07, .09), (0, -.075, -.03), .007)                                     # sternum
        d = D.U(d, D.ell(P_, (0, -.068, .095), (.016, .006, .012)), .004)
        for k in range(10):
            z = .085 - k * .018; w = .05 + .055 * math.sin(min(1, (k + 2) / 7) * math.pi / 2); dep = .07 + .015 * min(1, k / 6)
            pts = []
            for sgn in (-1, 1):
                dr = .03 + .005 * k
                pts = [(sgn * .012, .05, z + .02), (sgn * w * .85, .04, z + .004), (sgn * w, .0, z - dr * .7), (sgn * w * .7, -dep * .85, z - dr * 1.3), (sgn * w * .35, -dep * .97, z - dr * .9), (sgn * .022, -dep, z - .008 * k)]
                d = D.U(d, chain(P_, pts, .0035, .0028, k=.004), .002)
        d = D.U(d, D.cap(P_, (0, .052, .1), (0, .052, -.11), .008), .003)                          # the spine at the back
        return d
    sculpt(f, (-.12, -.09, -.13), (.12, .065, .115), b, 'ribcage', step=.0018 if not QUICK else .003)
def pelvis():
    b = bone_mat('pelv')
    def f(P_):
        X, Y, Z = P_[..., 0], P_[..., 1], P_[..., 2]
        d = None
        for sgn in (-1, 1):   # the ilium wings, flaring out and back
            w = D.ell(R(R(T(P_, (sgn * .068, .008, .03)), 'z', -sgn * 38), 'y', sgn * 28), (0, 0, 0), (.052, .013, .05))
            w = D.S(w, D.ell(R(R(T(P_, (sgn * .06, -.006, .034)), 'z', -sgn * 38), 'y', sgn * 28), (0, 0, 0), (.042, .01, .04)), .006)    # dished inside
            ring = D.ell(P_, (sgn * .04, -.022, -.045), (.032, .016, .03))                          # pubic and ischial ring
            ring = D.S(ring, D.ell(P_, (sgn * .045, -.02, -.048), (.016, .03, .017)), .004)        # the obturator foramen
            sock = D.ell(P_, (sgn * .07, -.012, -.022), (.017, .02, .017))                         # the hip socket
            sock = D.S(sock, D.ell(P_, (sgn * .082, -.022, -.022), (.012, .012, .012)), .003)
            e = D.U(D.U(w, ring, .02), sock, .012)
            d = e if d is None else D.U(d, e, .004)
        sac = D.I(D.ell(P_, (0, .02, .0), (.03, .018, .05)), -(Z + .04 - (np.abs(X) * 1.3)), .01)   # sacrum, a wedge
        for k in range(4): sac = D.S(sac, D.ell(P_, (0, .0, .025 - k * .016), (.004, .03, .003)), .002)
        d = D.U(d, sac, .01)
        d = D.U(d, D.cap(P_, (-.016, -.03, -.055), (.016, -.03, -.055), .0075), .01)                # the pubic symphysis
        return d
    sculpt(f, (-.14, -.06, -.11), (.14, .06, .1), b, 'pelvis', step=.0016 if not QUICK else .003)
def foot():
    b = bone_mat('fbone')
    def f(P_):
        d = D.ell(P_, (0, .008, -.1), (.015, .018, .03))                                             # heel
        d = D.U(d, D.ell(P_, (.0, -.002, -.07), (.018, .016, .02)), .006)                           # talus
        d = D.U(d, D.ell(P_, (.0, 0, -.045), (.027, .014, .014)), .006)                             # the tarsal arch
        for i, x in enumerate((-.016, -.006, .004, .014)): d = D.U(d, D.ell(P_, (x, 0, -.04), (.006, .007, .009)), .002)
        toes = [(-.026, 4, .028, .006), (-.01, 3, .022, .0046), (.004, 3, .02, .0044), (.017, 3, .018, .0042), (.029, 3, .016, .004)]
        for k, (x, n, L, r) in enumerate(toes):
            p = np.array([x * .6, 0, -.032]); dirv = np.array([x * 1.6, 0, 1.]); dirv /= np.linalg.norm(dirv)
            q = p + dirv * .055; d = D.U(d, D.cap(P_, tuple(p), tuple(q), r, r * .8), .002); p = q + dirv * .003
            for j in range(n - 1 if k else 2):
                q = p + dirv * L * (1 - .25 * j); d = D.U(d, D.cap(P_, tuple(p), tuple(q), r * .7, r * .6), .0015); p = q + dirv * .002
        return d
    sculpt(f, (-.045, -.03, -.135), (.045, .04, .12), b, 'foot', step=.0011 if not QUICK else .002)
def skull_b():
    skull((0, 0, 0))

# ------------------------------------------------------------------------------------------------ rendering
def sticker_box(name):
    im = Image.open(STK + name + '.png'); a = np.array(im.convert('RGBA'))[..., 3]; ys, xs = np.nonzero(a > 10)
    return (im.width, im.height), (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
DESK_BOX = {'kidney': ((216, 324), (4, 4, 212, 320))}   # made for the desk only, with no old drawing to fit
ORGANS = {'kidney': kidney, 'heart': heart, 'brain': brain, 'eyeball': eyeball, 'lungs': lungs, 'liver': liver, 'spleen': spleen, 'stomach': stomach,
          'kidneys': kidneys, 'guts': guts, 'tongue': tongue, 'larynx': larynx, 'hand-bones': handbones}
BONES = {'skull': skull_b, 'ribcage': ribcage, 'spine': spine, 'pelvis': pelvis, 'humerus': humerus, 'forearm': forearm, 'hand-bones': handbones,
         'femur': femur, 'shin': shin, 'foot': foot}
VIEW = {'brain': (4, 0), 'eyeball': (6, 0), 'pelvis': (14, 0), 'ribcage': (8, 0), 'skull': (6, 0)}
def organ(name):
    def fn():
        s = reset(); ORGANS[name](); el, yaw = VIEW.get(name, (4, 0))
        if name in DESK_BOX: return shoot(s, ('/home/claude/scratch/q/' if QUICK else 'assets/scene/') + 'org-%s.png' % name, elev=el, yaw=yaw, anchor='center', target=DESK_BOX[name], samples=24 if QUICK else 64)
        W, box_ = sticker_box(name)
        shoot(s, ('/home/claude/scratch/q/' if QUICK else 'assets/rooms/') + 'organ-%s.png' % name, elev=el, yaw=yaw, anchor='center', target=(W, box_), samples=24 if QUICK else 64)
        sp = os.path.join(ROOT, 'assets/scene/org-%s.png' % name)
        if os.path.exists(sp) and not QUICK:   # the study desk's jars: refit to the old drawing's box
            s.render.filepath = sp; shoot(s, 'assets/scene/org-%s.png' % name, elev=el, yaw=yaw, anchor='center', samples=24 if QUICK else 64)
    return fn
def bone(name):
    def fn():
        s = reset(); BONES[name](); el, yaw = VIEW.get(name, (4, 0)); W, box_ = sticker_box(name)
        shoot(s, ('/home/claude/scratch/q/' if QUICK else 'assets/rooms/') + 'bone-%s.png' % name, elev=el, yaw=yaw, anchor='center', target=(W, box_), samples=24 if QUICK else 64)
    return fn

TT = {}
for n in ORGANS: TT['organ-' + n] = organ(n)
for n in BONES: TT['bone-' + n] = bone(n)
if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if 'organs' in args: sys.argv = [sys.argv[0]] + ['organ-' + n for n in ORGANS] + [a for a in sys.argv if a.startswith('--')]
    if 'bones' in args: sys.argv = [sys.argv[0]] + ['bone-' + n for n in BONES] + [a for a in sys.argv if a.startswith('--')]
    run(TT)
