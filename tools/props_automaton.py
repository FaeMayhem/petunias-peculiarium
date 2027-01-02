"""The receptionist, second figure (2 Jan 2027). Marie: "I know she's an automaton, but let's make her look more realistically like automatons from then. Like Nancy" (Knitting Nancy, a wax
shop-window figure: a modelled wax face with painted brows, rouge and red lips, glass eyes with real lashes, a great curled wig). This one is our own: her own face, her own gown, a pen and not a needle.

The face is MakeHuman's stock head (CC0), shaped here and painted from in front; the hands are its hands. The gown is fitted to the body underneath. Metres, seated, facing -y, her seat at z = 0.
"""
import os, math, random
import numpy as np
from roombake import *                     # noqa
import props_medium as PM
import props_glass as GL
import props_china as CH
import props_cosy as PC
from PIL import Image, ImageDraw, ImageFilter
from mathutils.bvhtree import BVHTree
PI = math.pi; DET = [1]                                                     # 1: for a picture; 0: for the page (about a quarter of the faces)
FACE = {'universal-female-young-averagemuscle-averageweight': 1, 'caucasian-female-young': 1, 'face/head/head-oval': .55, 'face/head/head-fat-incr': .12,
        **{'face/eyes/%s-eye-%s' % (s, k): w for s in 'lr' for k, w in (('scale-incr', .42), ('height2-incr', .5), ('height1-incr', .2), ('eyefold-up', .5), ('bag-decr', .6), ('corner2-up', .15))},
        **{'face/cheek/%s-cheek-%s' % (s, k): w for s in 'lr' for k, w in (('volume-incr', .35), ('bones-decr', .25))},
        'face/nose/nose-greek-incr': .3, 'face/nose/nose-scale-horiz-decr': .25, 'face/nose/nose-point-width-decr': .25, 'face/nose/nose-base-up': .15,
        'face/mouth/mouth-scale-horiz-decr': .42, 'face/mouth/mouth-cupidsbow-incr': .7, 'face/mouth/mouth-lowerlip-volume-incr': .35, 'face/mouth/mouth-upperlip-height-incr': .25, 'face/mouth/mouth-angles-up': .3,
        'face/chin/chin-width-decr': .2, 'face/chin/chin-prominent-incr': .15, 'face/neck/neck-scale-vert-incr': .25, 'face/neck/neck-scale-horiz-decr': .15}

# ------------------------------------------------------------------------------------------------ the face, painted from in front
FX, FZ0, FZ1, PX = .1, -.135, .135, 9000                                     # the picture spans x = -.1 to .1 and z = -.135 to .135 round the eye line, 9 pixels to the millimetre
def paint(path, seed=3, pale=1.):
    """wax tinted by hand: a creamy ground, rouge laid on with a hare's foot, lips with a sharp Cupid's bow, fine brows drawn hair by hair, a soft line and shadow at the lids"""
    W_, H_ = int(2 * FX * PX), int((FZ1 - FZ0) * PX); q = lambda x, z: ((x + FX) * PX, (FZ1 - z) * PX); rn = random.Random(seed); g = np.random.default_rng(seed); SS = 1
    a = np.zeros((H_, W_, 3), np.float32) + np.array([236, 203, 176], np.float32); zz, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); x = xx / PX - FX; z = FZ1 - zz / PX
    def wash(col, k): a[:] = a * (1 - k[..., None]) + np.array(col, np.float32) * k[..., None]
    blob = lambda cx, cz, rx, rz, p=1.: np.exp(-(((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2) ** p)
    mot = cv2.resize(g.normal(0, 1, (34, 26)).astype(np.float32), (W_, H_), interpolation=cv2.INTER_CUBIC); a *= (1 + .012 * mot)[..., None]
    for s in (-1, 1):
        wash((222, 112, 104), .62 * blob(s * .044, -.032, .0165, .0125, .8)); wash((226, 128, 116), .3 * blob(s * .05, -.024, .025, .019)); wash((206, 142, 118), .4 * blob(s * .0315, .0105, .0165, .0055)); wash((214, 156, 134), .22 * blob(s * .0185, .0005, .004, .006))
    wash((224, 150, 132), .2 * blob(0, -.033, .009, .006)); wash((222, 150, 130), .22 * blob(0, -.091, .014, .009)); wash((226, 166, 142), .2 * blob(0, -.112, .05, .012))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); L = Image.new('L', im.size, 0); d = ImageDraw.Draw(L)
    cr = lambda P, n=14: [tuple(v)[:2] for v in CH.smooth([(px_, py_, 0) for px_, py_ in P], n)]
    up = cr([(-.0186, -.0598), (-.0125, -.0555), (-.0056, -.0506), (-.0026, -.0514), (0, -.0532), (.0026, -.0514), (.0056, -.0506), (.0125, -.0555), (.0186, -.0598)]); lo = cr([(.0186, -.0600), (.0125, -.0664), (.006, -.0698), (0, -.0706), (-.006, -.0698), (-.0125, -.0664), (-.0186, -.0600)])
    d.polygon([q(*p) for p in up + lo], fill=255); L = L.filter(ImageFilter.GaussianBlur(2.2)); im = Image.composite(Image.new('RGB', im.size, (164, 22, 30)), im, L); sh_ = Image.new('L', im.size, 0); ImageDraw.Draw(sh_).ellipse((*q(-.006, -.0636), *q(.005, -.0668)), fill=70); im = Image.composite(Image.new('RGB', im.size, (206, 70, 66)), im, sh_.filter(ImageFilter.GaussianBlur(9)))
    sh_ = Image.new('L', im.size, 0); ImageDraw.Draw(sh_).line([q(*p) for p in cr([(-.0182, -.0602), (-.008, -.0598), (0, -.0606), (.008, -.0598), (.0182, -.0602)])], fill=190, width=13); im = Image.composite(Image.new('RGB', im.size, (70, 6, 14)), im, sh_.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(im, 'RGBA')
    for s in (-1, 1):                                                       # the brows: two hundred strokes each, thin and high, as the fashion plates had them
        B = np.array(cr([(s * .0125, .0158), (s * .019, .0205), (s * .029, .0245), (s * .039, .0232), (s * .0485, .0165)], 30)); th = lambda t: .0017 * min(1, .55 + 3 * t) * (1 - t) ** .6 + .00018
        for k in range(330):
            t = rn.random() ** 1.05; i = t * (len(B) - 2); j = int(i); c = B[j] * (1 - i + j) + B[j + 1] * (i - j); T_ = B[j + 1] - B[j]; T_ = T_ / np.hypot(*T_); N_ = np.array([-T_[1], T_[0]]) * s; h = rn.uniform(-1, 1) * th(t); l = rn.uniform(.0022, .0036) * (1 - .35 * t); e = c + N_ * (h * .55 + .0006 * (1 - 1.6 * t)) + T_ * l
            d.line([q(*(c + N_ * h)), q(*e)], fill=(74, 40, 24, rn.randint(90, 190)), width=rn.choice((2, 2, 3)))
    if pale != 1.: im = Image.fromarray(np.clip(np.asarray(im).astype(np.float32) * pale, 0, 255).astype(np.uint8))      # the page's light is stronger than a painter's: wax goes chalk-white in it
    im.save(path); return path

def eye_picture(path):
    """a blown glass eye, seen from in front: grey-green, with the fine spokes and the dark ring the Lauscha glassblowers gave them"""
    n = 512; y, x = np.mgrid[0:n, 0:n].astype(np.float32); x = (x - n / 2) / (n / 2); y = (y - n / 2) / (n / 2); r = np.hypot(x, y); t = np.arctan2(y, x); g = np.random.default_rng(5); a = np.zeros((n, n, 3), np.float32) + np.array([232, 226, 214]); vn = np.abs(np.sin(t * 9 + 3 * np.sin(r * 7))) ** 26 * np.clip((r - .55) * 1.6, 0, 1); a -= vn[..., None] * np.array([10, 60, 60])
    R = .47; sp = sum(g.uniform(.3, 1) * np.sin(t * k + g.uniform(0, 6)) for k in (23, 31, 47, 61, 83)) / 2.4; c = np.array([92, 124, 122], np.float32) + sp[..., None] * np.array([34, 34, 30]); c = c * (1.25 - .75 * np.clip((r / R - .55) / .45, 0, 1) ** 2)[..., None] + np.array([64, 40, 6]) * np.exp(-((r / R - .5) / .13) ** 2)[..., None]
    k = np.clip((R - r) * 40, 0, 1)[..., None]; a = a * (1 - k) + c * k; k = np.clip((.19 - r) * 60, 0, 1)[..., None]; a = a * (1 - k) + np.array([5, 5, 7]) * k; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path); return path

def strands(path, rgb, seed=2):
    """mohair, laid straight: streaks running up the picture"""
    g = np.random.default_rng(seed); n = 512; n = 1024; s = g.normal(0, 1, (6, n)).astype(np.float32); s = cv2.resize(s, (n, n), interpolation=cv2.INTER_CUBIC); b = cv2.resize(g.normal(0, 1, (3, 90)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC); v = np.clip(1 + .2 * s + .1 * b, .35, 1.7)[..., None]
    a = np.array(rgb, np.float32) * v + np.array([14, 8, 3]) * np.clip(b, 0, 2)[..., None]; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path); return path

def brocade(path):
    """the gown's silk: a figured weave, sprigs and trailing stems, as a shade over the plain colour"""
    n = 768; im = Image.new('L', (n, n), 104); d = ImageDraw.Draw(im)
    def sprig(cx, cy, f):
        for wx in (-n, 0, n):
            for wy in (-n, 0, n):
                X = lambda a, r, ox=0, oy=0: (cx + wx + f * ox + f * r * math.sin(a), cy + wy + oy - r * math.cos(a))
                d.line([X(0, 0, 26 * math.sin(t * .06), 150 - t * 3) for t in range(0, 51)], fill=170, width=5)
                for k in range(9): a = (k - 4) * .36; d.polygon([X(a, 0), X(a - .17, 62), X(a, 104 - 5 * abs(k - 4)), X(a + .17, 62)], fill=196 if k % 2 else 160)
                for k in range(4): y_ = 50 + 26 * k; sx = 1 if k % 2 else -1; d.polygon([X(0, 0, 10 * sx, y_), X(0, 0, 44 * sx, y_ - 26), X(0, 0, 66 * sx, y_ - 8), X(0, 0, 38 * sx, y_ + 8)], fill=180)
                d.ellipse((*X(0, 0, -15, -15), *X(0, 0, 15, 15)) if f > 0 else (*X(0, 0, 15, -15), *X(0, 0, -15, 15)), fill=216)
    sprig(n * .25, n * .3, 1); sprig(n * .75, n * .8, -1); im = im.filter(ImageFilter.GaussianBlur(1.3)); a = np.asarray(im).astype(np.float32); a += 7 * np.sin(np.mgrid[0:n, 0:n][0] * 2 * PI / 6) ; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGB').save(path); return path

def project_uv(ob, cx, ez):
    l = ob.data.uv_layers.active or ob.data.uv_layers.new(name='UVMap')
    for lp in ob.data.loops: p = ob.data.vertices[lp.vertex_index].co; l.data[lp.index].uv = (min(.999, max(.001, (p.x - cx + FX) / (2 * FX))), min(.999, max(.001, (p.z - ez - FZ0) / (FZ1 - FZ0)))) if p.y < -.055 else (.5, .93)

def figure(pose=None):
    """the body, unposed or posed: (object, eye centres, eye radius, joints). Everything below the hips is dropped"""
    import mh_body as MB
    b = MB.build_body(FACE, 'autobody'); E = [b.helper('l-eye'), b.helper('r-eye')]; C = [sum(p, Vector()) / len(p) for p in E]; R = max((p - C[0]).length for p in E[0]); J = {n: b.joint(n) for n in ('neck01', 'head', 'upperarm01.L', 'upperarm01.R', 'lowerarm01.L', 'lowerarm01.R', 'wrist.L', 'wrist.R', 'spine01', 'spine03')}
    if pose: pose(b)
    return b, C, R, J

def settle(b, keep, levels):
    """the posed body as a plain mesh, only the faces whose place passes `keep`"""
    ob = b.obj; bpy.context.view_layer.objects.active = ob; [o.select_set(False) for o in bpy.context.selected_objects]; ob.select_set(True); [bpy.ops.object.modifier_apply(modifier=m.name) for m in list(ob.modifiers)]; ob.parent = None; bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES'); bm.to_mesh(ob.data); bm.free()
    levels = levels if DET[0] >= 1 else max(0, levels - 1)
    if levels: ob.modifiers.new('s', 'SUBSURF').levels = levels; bpy.ops.object.modifier_apply(modifier='s')
    return ob

LIDS = {'open': [], 'shut': []}                                              # her two sets of lids, for a page that makes her blink: show one or the other
def head(b, C, R, J, wax_, look=(.12, .03), lids=None):
    """the painted head with its eyes and lashes. Returns the objects and a ray from in front"""
    import face_hair as FH
    ez = C[0].z; tree = BVHTree.FromPolygons([tuple(v.co) for v in b.obj.data.vertices], [tuple(p.vertices) for p in b.obj.data.polygons]); em = imgmat('glasseyes', eye_picture(os.path.join(PM.TEX, 'auto-eye.png')), .04, 0.); em.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 1.; lash = mat('autolash', (.03, .012, .008), rough=.5); liner = mat('autoliner', (.05, .02, .014), rough=.6); o = []
    for c in C:
        r = R * .97; e = PM.ico(r, (0, 0, 0), em, 4 if DET[0] else 3); l = e.data.uv_layers.active or e.data.uv_layers.new(name='UVMap')
        for v in e.data.vertices:                                            # the cornea stands out a little
            k = max(0, -v.co.y / r - .9) / .1; v.co *= 1 + .05 * k
        for lp in e.data.loops: p = e.data.vertices[lp.vertex_index].co; l.data[lp.index].uv = (.5 + p.x / r * .5, .5 + p.z / r * .5) if p.y < 0 else (.02, .02)
        e.rotation_euler = (look[1], 0, look[0]); e.location = c; bpy.context.view_layer.update(); o.append(e); et = BVHTree.FromPolygons([e.matrix_world @ v.co for v in e.data.vertices], [tuple(p.vertices) for p in e.data.polygons]); lat = 1. if c.x > 0 else -1.
        U, Lw = FH.lid_edges(tree, et, np.array(c), r, lat); seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(U, axis=0), axis=1))]); at = lambda P, u: np.array([np.interp(u * seg[-1], seg, P[:, k]) if P is U else np.interp(u, np.linspace(0, 1, len(P)), P[:, k]) for k in range(3)])
        o += [CH.tube([tuple(p) for p in U[3::3]], [.0002, .0005, .00055, .0004], liner, 5, 'lidline')]
        n0 = len(o)
        if lids:                                                             # her lids are plates: each swings on two pins, in a slot cut under the brow
            plate, br_, dk_ = lids; cast = lambda x, z, d: (lambda h: Vector(h[0]) + Vector((0, -d, 0)) if h[0] else Vector((x, float(U[0][1]), z)))(tree.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))); pu = lambda u: at(U, min(1, max(0, u))); hi_ = lambda u: .0012 + .0108 * math.sin(PI * (.04 + .92 * u)) ** .75
            o.append(PC._grid('lidplate', 26, 8, lambda u, v: (lambda e: cast(e[0], e[2] + .0004 + (hi_(u) - .0004) * v, .0006 + .0011 * math.sin(PI * min(1, .12 + v * .88)) ** .5))(pu(.03 + .94 * u)), plate, thick=.0008, out=(0, -1, 0)))
            o.append(CH.tube([tuple(cast(pu(.03 + .94 * u)[0], pu(.03 + .94 * u)[2] + hi_(u) + .0003, .0003)) for u in np.linspace(0, 1, 26)], [.00055] * 3, dk_, 5, 'lidslot')); o.append(CH.tube([tuple(cast(pu(.05 + .9 * u)[0], pu(.05 + .9 * u)[2] + .0011, .0019)) for u in np.linspace(0, 1, 22)], [.00032] * 3, br_, 5, 'lidrim'))
            for u_, dx_ in ((.0, -.0016), (1., .0016)): e = pu(u_); h = cast(e[0] + lat * dx_, e[2] + .0012, .0008); o += [PM.ico(.00165, tuple(h), br_, 2, (1, .7, 1)), PM.rod(tuple(h + Vector((-.0011, -.0012, -.0005))), tuple(h + Vector((.0011, -.0012, .0005))), .00022, dk_, 4)]
        for i in range(30):                                                  # real hair, set one at a time into the wax
            u = .1 + .9 * i / 29; p = at(U, u); L_ = .0078 * (.5 + .5 * min(1, u / .55)) * (1 + .16 * math.sin(i * 2.4)); sd = math.radians(-26 + 88 * u); fw = np.array((lat * math.sin(sd) * .8, -1., 0)); P = [p, p + fw * L_ * .5 + np.array((0, 0, -.06 * L_)), p + fw * L_ * .88 + np.array((0, 0, .22 * L_)), p + fw * L_ * 1.05 + np.array((0, 0, .6 * L_))]; o.append(CH.tube(CH.smooth([tuple(q) for q in P], 3), [.00021, .00018, .00013, .00005], lash, 4, 'lash'))
        if lids:
            LIDS['open'] += o[n0:]; n1 = len(o); eye_y = lambda x, z: (lambda h: h[0].y if h[0] else 9.)(et.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))); skin_y = lambda x, z: (lambda h: h[0].y if h[0] else 9.)(tree.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))))
            lo_ = lambda u: at(Lw, min(1, max(0, (u - .02) / .96))); face_ = lambda x, z, d: Vector((x, min(eye_y(x, z), skin_y(x, z)) - d, z))
            memo = {}
            def shut(u, v):                                                 # one clean curve from the slot to the lower lid: the front of whatever is behind it, with the hollows bridged
                e = pu(.03 + .94 * u); f = lo_(.03 + .94 * u); zt, zb = e[2] + hi_(u), f[2] - .0002; k = round(u, 4)
                if k not in memo: Y_ = [min(eye_y(e[0], zt + (zb - zt) * a), skin_y(e[0], zt + (zb - zt) * a)) for a in np.linspace(0, 1, 15)]; memo[k] = [min([Y_[c]] + [Y_[a] + (Y_[b_] - Y_[a]) * (c - a) / (b_ - a) for a in range(c) for b_ in range(c + 1, 15)]) for c in range(15)]
                return Vector((e[0], float(np.interp(v * 14, range(15), memo[k])) - .0008 - .0009 * math.sin(PI * min(1, .1 + v * .8)) ** .5, zt + (zb - zt) * v))
            o.append(PC._grid('lidshut', 26, 14, shut, plate, thick=.0008, out=(0, -1, 0))); o.append(CH.tube([tuple(shut(u, .985) + Vector((0, -.0005, 0))) for u in np.linspace(.02, .98, 22)], [.00036] * 3, br_, 5, 'lidrim')); o.append(CH.tube([tuple(cast(pu(.03 + .94 * u)[0], pu(.03 + .94 * u)[2] + hi_(u) + .0003, .0003)) for u in np.linspace(0, 1, 26)], [.00055] * 3, dk_, 5, 'lidslot'))
            for i in range(30): u = .05 + .9 * i / 29; p = np.array(shut(u, .99)); L_ = .0078 * (.5 + .5 * min(1, u / .55)) * (1 + .16 * math.sin(i * 2.4)); sd = math.radians(-26 + 88 * u); fw = np.array((lat * math.sin(sd) * .8, -1., -.42)); o.append(CH.tube(CH.smooth([tuple(p), tuple(p + fw * L_ * .5), tuple(p + fw * L_ * .9 + np.array((0, 0, .1 * L_))), tuple(p + fw * L_ * 1.1 + np.array((0, 0, .34 * L_)))], 3), [.00021, .00018, .00013, .00005], lash, 4, 'lash'))
            LIDS['shut'] += o[n1:]
        for i in range(13): u = .25 + .72 * i / 12; p = at(Lw, u); L_ = .0031 * (1 + .2 * math.sin(i * 3.1)); sd = math.radians(-15 + 60 * u); fw = np.array((lat * math.sin(sd) * .8, -1., -.5)); o.append(CH.tube([tuple(p), tuple(p + fw * L_ * .6), tuple(p + fw * L_ + np.array((0, 0, -.0006)))], [.00014, .0001, .00005], lash, 4, 'lash'))
    return o, tree

# ------------------------------------------------------------------------------------------------ the wig
def lock(pts, w, hair, twist=0., t=.32, n=None, name='lock'):
    """a lock of mohair: a ribbon, domed on its outer side, that narrows to its end. pts: its run; the dome faces away from the head (away from `n`, a point inside)"""
    P = [Vector(p) for p in pts]; P = P if DET[0] >= .5 else P[::2] + ([P[-1]] if len(P) % 2 == 0 else []); N_ = len(P); V, UV, F = [], [], []; S_ = 7 if DET[0] >= .5 else 5; L_ = 0.
    for k, p in enumerate(P):
        T_ = (P[min(k + 1, N_ - 1)] - P[max(k - 1, 0)]).normalized(); O = (p - n).normalized() if n is not None else Vector((0, 0, 1)); O = (O - T_ * O.dot(T_)).normalized(); A = T_.cross(O).normalized(); f = k / (N_ - 1); ww = w * (.55 + .45 * min(1, f * 6)) * (1 - max(0, f - .72) / .28 * .8); L_ += (p - P[k - 1]).length if k else 0
        for i in range(S_): a = PI * i / (S_ - 1); V.append(tuple(p + A * math.cos(a) * ww / 2 + O * math.sin(a) * ww * t)); UV.append((.5 + math.cos(a) * .5, L_ / .09))
    F = [(k * S_ + i, k * S_ + i + 1, (k + 1) * S_ + i + 1, (k + 1) * S_ + i) for k in range(N_ - 1) for i in range(S_ - 1)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); l = me.uv_layers.new(name='UVMap'); off = random.random()
    for p in me.polygons: p.use_smooth = True; [setattr(l.data[li], 'uv', (UV[me.loops[li].vertex_index][0] * .45 + off, UV[me.loops[li].vertex_index][1] + off)) for li in p.loop_indices]
    me.materials.append(hair); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); c = P[N_ // 2]; nm = me.polygons[(N_ // 2) * (S_ - 1) + S_ // 2].normal
    if n is not None and nm.dot(c - n) < 0: me.flip_normals()
    return o

def curl(at, axis, r, L_, w, hair, turns, rn, hc, drop=0.):
    """a barrel curl: a ribbon wound round, its turns just overlapping"""
    ax = Vector(axis).normalized(); a = ax.orthogonal().normalized(); b = ax.cross(a); at = Vector(at); n = int(turns * (11 if DET[0] >= 1 else 10 if DET[0] >= .5 else 8)); ph = rn.uniform(0, 6.28); V, UV, F = [], [], []
    for k in range(n + 1):
        f = k / n; t = ph + f * turns * 2 * PI; rr = r * (.86 + .14 * math.sin(f * PI)) * (1 - .25 * max(0, f - .7) / .3); q = at + ax * (f * L_ - L_ / 2) + Vector((0, 0, -drop * f * f)); u = a * math.cos(t) + b * math.sin(t); ww = w * (1 - .5 * max(0, f - .75) / .25)
        for i in range(5): h = (i - 2) / 2; V.append(tuple(q + ax * h * ww / 2 + u * (rr + .1 * ww * (1 - h * h)))); UV.append((i * .09 + ph, f * turns * r * 6.28 / .09 + ph))
    F = [(k * 5 + i, k * 5 + i + 1, (k + 1) * 5 + i + 1, (k + 1) * 5 + i) for k in range(n) for i in range(4)]; me = bpy.data.meshes.new('curl'); me.from_pydata(V, [], F); l = me.uv_layers.new(name='UVMap')
    for p in me.polygons: p.use_smooth = True; [setattr(l.data[li], 'uv', UV[me.loops[li].vertex_index]) for li in p.loop_indices]
    me.materials.append(hair); o = bpy.data.objects.new('curl', me); bpy.context.collection.objects.link(o); m = n // 2 * 4 + 2; p_ = me.polygons[m]; mid = at + ax * (Vector(p_.center) - at).dot(ax)
    if p_.normal.dot(Vector(p_.center) - mid) < 0: me.flip_normals()
    return o

def wig(tree, ez, hair, under, rn, neck):
    """a pompadour rolled back off the forehead over a pad, the crown and sides pinned up in barrel curls, ringlets down behind the ears"""
    hc = Vector((0, -.03, ez + .028)); skin = lambda d: (lambda h: Vector(h[0]) if h[0] else hc + Vector(d) * .09)(tree.ray_cast(hc, Vector(d).normalized())); o = []
    def hl(a): return .5 + .025 * math.cos(a * 3) - .78 * max(0, abs(a) - .42) ** 1.08                        # how high the hair starts, as an angle up from level, going round from the brow's middle (a = 0)
    D_ = lambda a, e: Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    o.append(PC._grid('wigcap', 48, 20, lambda u, v: (lambda a: (lambda e: skin(D_(a, e)) + D_(a, e) * .004)(max(-.55, hl(a)) + (PI / 2 - .001 - max(-.55, hl(a))) * v))((u - .5) * 2 * PI), under, thick=0, out=None)); cap = o[0]; cap.data.polygons[200].normal.dot(Vector(cap.data.polygons[200].center) - hc) < 0 and cap.data.flip_normals()
    n = 46
    for k in range(n):                                                      # the roll: each lock leaves the brow, goes up and out over the pad and dives back behind it
        a = (k + .5) / n * 2 - 1; a = a * 1.75 + rn.uniform(-.03, .03); e0 = hl(a) + rn.uniform(-.03, .05); up = .05 * (1 - .45 * abs(a) / 1.75) * rn.uniform(.86, 1.14); sw = .22 * (1 if a > 0 else -1) * min(1, abs(a) * 2) + rn.uniform(-.1, .1); P = []
        for i in range(9): f = i / 8; e = e0 + (1.42 if abs(a) < 1 else 1.15) * f; d = D_(a + sw * f + .035 * math.sin(f * 8 + a * 3), e) if e < PI / 2 else D_(a + sw * f + PI, PI - e); P.append(tuple(skin(d) + d * (.002 + (up + .006 * math.sin(f * 9 + a * 5)) * math.sin(PI * min(1, f * 1.12)) ** .7) + Vector((0, -.012 * math.sin(PI * min(1, f * 1.4)) * (abs(a) < 1.1), 0))))
        o.append(lock(CH.smooth(P, 2), rn.uniform(.017, .025), hair, t=.36, n=hc))
    for k in range(64):                                                     # the curls, round the crown, the sides and the back
        g = k * 2.399963; e = math.asin(.96 - 1.36 * (k + .5) / 64); a = g; fr = abs(math.atan2(math.sin(a), math.cos(a)))
        if e < hl(0) + 1.02 - .35 * min(1, fr) and fr < 1.15 or (fr < 1.75 and e < .28): continue
        d = D_(a, max(-.5, e)); p = skin(d) + d * rn.uniform(.014, .03); ax = d.cross(Vector((0, 0, 1))) if rn.random() < .55 else Vector((rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(-.4, 1))); ax = ax - d * ax.dot(d) * .8; o.append(curl(p, ax, rn.uniform(.0125, .019), rn.uniform(.032, .05), rn.uniform(.014, .019), hair, rn.uniform(2.1, 3.0), rn, hc))
    for a, r, L_ in ((-.5, .0065, .017), (-.33, .0075, .02), (-.17, .006, .016), (.02, .0078, .021), (.2, .0064, .017), (.36, .0076, .019), (.53, .0062, .018), (-.74, .007, .02), (.76, .007, .02)):                       # a fringe of little curls
        d = D_(a, hl(a) - rn.uniform(.015, .06)); ax = d.cross(Vector((0, 0, 1))) + Vector((0, 0, rn.uniform(-.5, .5))); o.append(curl(skin(d) + d * r * .9, ax, r, L_, r * 1.5, hair, 2.2, rn, hc))
    for s in (-1, 1):
        for a, e, r, L_ in ((1.32, .2, .0135, .032), (1.5, -.02, .0125, .03), (1.72, .16, .016, .036), (1.2, .42, .013, .03), (1.95, -.08, .0145, .034)): d = D_(s * a, e); o.append(curl(skin(d) + d * .012, d.cross(Vector((0, 0, 1))) + Vector((0, 0, rn.uniform(-.7, .7))), r, L_, r * 1.15, hair, 2.4, rn, hc))
    for s in (-1, 1):                                                       # a loose tendril before each ear
        for a, e, r, L_ in ((1.2, -.3, .0062, .062), (1.32, -.34, .0072, .078)): d = D_(s * a, e); o.append(curl(skin(d) + d * .007, (s * .08, rn.uniform(-.1, .1), -1), r, L_, r * 1.5, hair, L_ / (r * 2.1), rn, hc))
    for s in (-1, 1):                                                       # ringlets: three to a side, and one short curl at the temple
        for j, (x, y, z0, L_, r) in enumerate(((.083, -.004, -.018, .1, .0105), (.078, .022, -.03, .135, .012), (.064, .044, -.04, .115, .0115))): o.append(curl((s * (x + rn.uniform(0, .004)), y, ez + z0 - L_ / 2), (s * rn.uniform(-.1, .05), rn.uniform(-.12, .06), -1), r, L_ * rn.uniform(.88, 1.1), r * 1.3, hair, L_ / (r * 1.7), rn, hc))
    for k in range(150 if DET[0] >= 1 else 90 if DET[0] else 50):                                                    # fine short hairs that soften the edge
        a = rn.uniform(-1.7, 1.7); e = hl(a) - rn.uniform(0, .05); d0 = D_(a, e); d1 = D_(a + rn.uniform(-.06, .06), e + .09); d2 = D_(a + rn.uniform(-.1, .1), e + .2); o.append(CH.tube([tuple(skin(d0) + d0 * .0003), tuple(skin(d1) + d1 * .004), tuple(skin(d2) + d2 * .014)], [.00012, .00016, .0001], under, 3, 'babyhair'))
    for k in range(60 if DET[0] >= 1 else 34 if DET[0] else 20):                                                     # a few hairs that won't be told
        a = rn.uniform(-1.6, 1.6); e = hl(a) + rn.uniform(0, .1); P = []; L_ = rn.uniform(.5, .9); w_ = rn.uniform(-.5, .5)
        for i in range(7): f = i / 6; d = D_(a + w_ * f * f, min(1.5, e + L_ * f)); P.append(tuple(skin(d) + d * (.002 + rn.uniform(.034, .05) * math.sin(PI * min(1, f * .9)) ** .8)))
        o.append(CH.tube(CH.smooth(P, 2), [.00035, .0003, .0001], under, 3, 'stray'))
    return o

# ------------------------------------------------------------------------------------------------ the figure at her desk
def posing(b):
    """sat upright, her forearms on the desk, a pen in her right hand, the left lying flat"""
    A = b.arm.pose.bones; up_ = bpy.context.view_layer.update
    def aim(bn, d, roll=0.):
        pb = A[bn]; M = pb.matrix.copy(); v = (pb.tail - pb.head).normalized(); q = v.rotation_difference(Vector(d).normalized()); pb.matrix = Matrix.Translation(pb.head) @ q.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, v) @ Matrix.Translation(-pb.head) @ M; up_()
    for s, S_ in (('R', -1), ('L', 1)):
        u = (S_ * .34, -.30, -.9) if S_ < 0 else (S_ * .36, -.26, -.9); f = (.34, -.93, -.05) if S_ < 0 else (-.42, -.9, -.06)
        [aim(n + s, u) for n in ('upperarm01.', 'upperarm02.')]; [aim(n + s, f) for n in ('lowerarm01.', 'lowerarm02.')]; aim('wrist.' + s, (f[0] * .55, f[1], -.12 if S_ < 0 else -.1))
    def rot(bn, ax, deg):
        pb = A[bn]; M = pb.matrix.copy(); pb.matrix = Matrix.Translation(pb.head) @ Matrix.Rotation(math.radians(deg), 4, Vector(ax)) @ Matrix.Translation(-pb.head) @ M; up_()
    for s, S_, tw in (('R', -1, -52), ('L', 1, 80)):                        # the palms turned down: the forearm takes half of the turn
        d = (A['lowerarm02.' + s].tail - A['lowerarm02.' + s].head).normalized(); rot('lowerarm02.' + s, d, tw * .5); rot('wrist.' + s, (A['wrist.' + s].tail - A['wrist.' + s].head).normalized(), tw * .5); K = lambda k: A['finger%d-1.%s' % (k, s)].head.copy(); ac = (K(5) - K(2)).normalized(); fw = (A['finger3-1.' + s].tail - K(3)).normalized(); nm = fw.cross(ac) * (1 if s == 'R' else -1); nm = nm if nm.z < 0 else -nm
        sg = 1 if (Matrix.Rotation(.5, 3, ac) @ fw).dot(nm) > fw.dot(nm) else -1
        C_ = {2: (44, 38, 18), 3: (48, 46, 24), 4: (54, 52, 30), 5: (58, 54, 30)} if s == 'R' else {2: (10, 14, 8), 3: (13, 16, 9), 4: (15, 17, 10), 5: (14, 16, 10)}
        for k, c in C_.items():
            for j, a in enumerate(c): rot('finger%d-%d.%s' % (k, j + 1, s), ac, sg * a)
        if s == 'R': tip = A['finger2-3.R'].tail; t = A['finger1-1.R']; aim('finger1-1.R', t.tail - t.head + (tip - t.head) * .25 + nm * .012); aim('finger1-2.R', tip + nm * .004 - A['finger1-2.R'].head); aim('finger1-3.R', tip + nm * .003 - A['finger1-3.R'].head)
    return A, aim, up_

def articulate(hands, FJ, WR, brass, steel):
    """the fingers and wrists cut through at every joint, and a brass ball with a pin through it set in each gap"""
    ob = hands; o = []; bm = bmesh.new(); bm.from_mesh(ob.data); segs = {k: [(P[j], P[j + 1]) for j in range(3)] for k, P in FJ.items()}
    def dseg(p, a, b_): t = max(0, min(1, (p - a).dot(b_ - a) / max(1e-9, (b_ - a).length_squared))); return (p - a - (b_ - a) * t).length
    own = lambda p: min(segs, key=lambda k: min(dseg(p, *g) for g in segs[k]))
    def cut(p, ax, g, pick, r0):
        for sg in (1, -1):
            fs = [f for f in bm.faces if pick(f.calc_center_median())]; geom = list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts}) + fs; bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p + ax * g * sg, plane_no=ax, dist=1e-6)
        bm.verts.ensure_lookup_table(); gone = [f for f in bm.faces if abs((f.calc_center_median() - p).dot(ax)) < g - 1e-6 and pick(f.calc_center_median())]; R_ = [(v.co - p - ax * (v.co - p).dot(ax)).length for f in gone for v in f.verts]; bmesh.ops.delete(bm, geom=gone, context='FACES'); return sorted(R_)[len(R_) // 2] if R_ else r0
    for k, P in FJ.items():
        for j in (1, 2):
            p = P[j]; ax = ((P[j + 1] - P[j]).normalized() + (P[j] - P[j - 1]).normalized()).normalized(); r = cut(p, ax, .0031, lambda c, k=k, p=p: (c - p).length < .017 and own(c) == k, .0085); r = min(r, .0105); side = ax.cross(Vector((0, 0, 1))); side = side.normalized() if side.length > .2 else Vector((1, 0, 0))
            o += [PM.ico(r * .8, tuple(p), brass, 3 if DET[0] else 2), PM.rod(tuple(p - side * r * .96), tuple(p + side * r * .96), .0019, steel, 8)]
    for q, (w, ax) in WR.items():
        w = w - ax * .004; r = min(.034, cut(w, ax, .0125, lambda c: (c - w).length < .06, .027)); side = ax.cross(Vector((0, 0, 1))).normalized()
        o += [PM.ico(r * .8, tuple(w), brass, 4 if DET[0] else 3)] + [(lambda t: (PM.aim_z(t, tuple(w + ax * sg * .0135), tuple(w + ax * sg * .03)), t)[1])(GL.turn([(r * .6, -.002, 1), (r * 1.03, -.002), (r * 1.06, 0), (r * 1.03, .002), (r * .6, .002, 1)], (0, 0, 0), brass, 34 if DET[0] else 20, 2, 'wristring')) for sg in (-1, 1)] + [PM.rod(tuple(w - side * r * .95), tuple(w + side * r * .95), .0052, steel, 12)] + [PM.rod(tuple(w + side * sg * r * .88 - ax * .0135), tuple(w + side * sg * r * .88 + ax * .0135), .0036, steel, 8) for sg in (-1, 1)]
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=120); bm.to_mesh(ob.data); bm.free(); return o

def jaw(hd, ez, wax_, brass, o):
    """her mouth works like a ventriloquist's figure: a block of the lower face, free from the corners of the lips to under the chin, set a hair's breadth back in its slot"""
    X = lambda z: .0205 - .0035 * min(1, max(0, (-.060 - z) / .04)); zt = -.0603
    for v in hd.data.vertices:
        z = v.co.z - ez
        if v.co.y < -.052 and z < zt + .0015 and z > -.125: e = X(z) - abs(v.co.x); k = max(0, min(1, e / .0012)); v.co.y += .0021 * k * max(0, min(1, (zt + .0015 - z) / .002))
    t = BVHTree.FromPolygons([tuple(v.co) for v in hd.data.vertices], [tuple(p.vertices) for p in hd.data.polygons]); dark = mat('jawslot', (.012, .006, .006), rough=.8)
    for s in (-1, 1):
        P = []
        for z in np.linspace(zt, -.1035, 26): h = t.ray_cast(Vector((s * X(z), -.5, ez + z)), Vector((0, 1, 0))); h[0] and P.append(h[0] + Vector((0, .0001, 0)))
        o.append(CH.tube([tuple(p) for p in P], [.00085, .00085, .0008], dark, 6, 'jawslot')); h = t.ray_cast(Vector((s * .0247, -.5, ez - .0615)), Vector((0, 1, 0)))[0]; h and o.append(PM.ico(.0021, tuple(h), brass, 2, (1, .55, 1)))
        h and o.append(PM.rod(tuple(h + Vector((-.0014, -.0013, -.0006))), tuple(h + Vector((.0014, -.0013, .0006))), .00035, dark, 5))

def throat(hd, zn, brass, steel, o):
    """a gap in the neck under the jaw: the brass rings her head turns on"""
    z0, z1 = zn + .03, zn + .056; bm = bmesh.new(); bm.from_mesh(hd.data); rr = {}
    low = lambda p: p.y > -.075
    for z in (z0, z1): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), dist=1e-6)
    gone = [f for f in bm.faces if z0 < f.calc_center_median().z < z1 and low(f.calc_center_median())]; V = [v.co.copy() for f in gone for v in f.verts]; cx, cy = 0., (min(p.y for p in V) + max(p.y for p in V)) / 2; rx, ry = max(abs(p.x) for p in V), (max(p.y for p in V) - min(p.y for p in V)) / 2; bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(hd.data); bm.free(); n = 5; h = (z1 - z0) / n
    for k in range(n):
        g = GL.turn([(.7, 0, 1), (.93, 0), (.985, h * .2), (1., h * .5), (.985, h * .8), (.93, h * .96), (.7, h * .96, 1)], (0, 0, 0), brass if k % 2 == 0 else steel, 48 if DET[0] else 28, 2, 'neckring'); f = .95 if k % 2 == 0 else .88; g.matrix_world = Matrix.Translation((cx, cy, z0 + h * k)) @ Matrix.Diagonal((rx * f, ry * f, 1, 1)); o.append(g)
    for a in (-2.2, -PI / 2 + .0, -.94): o.append(PM.rod((cx + rx * .9 * math.cos(a), cy + ry * .9 * math.sin(a), z0 + h * 2.5), (cx + rx * 1.02 * math.cos(a), cy + ry * 1.02 * math.sin(a), z0 + h * 2.5), .0032, brass, 10))

def receptionist(loc=(0, 0, 0), ang=0., texdir=None, seed=11, blink=False, pale=1.):
    """the whole figure: seated at `loc` (her seat), facing -y turned by `ang`. Her desk top belongs .255 above the seat, its near edge about .2 in front"""
    texdir = texdir or PM.TEX; T = gen_textures(); rn = random.Random(seed); random.seed(seed); b, C, R, J0 = figure(posing); A = b.arm.pose.bones; J = {n: A[n].head.copy() for n in ('neck01', 'head', 'upperarm01.L', 'upperarm01.R', 'lowerarm01.L', 'lowerarm01.R', 'wrist.L', 'wrist.R')}; tipR = (A['finger1-3.R'].tail + A['finger2-3.R'].tail) / 2; kn = A['finger2-1.R'].head.copy(); ez = C[0].z; SEAT = .767; HS = 1.17
    big = {q: (lambda p, w=J['wrist.' + q]: w + (p - w) * HS + Vector((0, 0, .009))) for q in 'LR'}; FJ = {(q, k): [big[q](A['finger%d-%d.%s' % (k, j, q)].head.copy()) for j in (1, 2, 3)] + [big[q](A['finger%d-3.%s' % (k, q)].tail.copy())] for q in 'LR' for k in range(1, 6)}; tipR = big['R'](tipR)          # her hands a size larger than life, as showroom figures had them: they have to be seen from the back of a crowd
    base = settle(b, lambda p: p.z > .9, 0); armg = {g.index for g in base.vertex_groups if g.name.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'))}; lowg = {g.index for g in base.vertex_groups if g.name.startswith(('lowerarm', 'wrist', 'finger', 'metacarpal'))}; aw = [sum(g.weight for g in v.groups if g.group in armg) for v in base.data.vertices]; lw = [sum(g.weight for g in v.groups if g.group in lowg) for v in base.data.vertices]
    def part(name, keep, lev):
        o = base.copy(); o.data = base.data.copy(); o.name = name; bpy.context.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median(), sum(aw[v.index] for v in f.verts) / len(f.verts), sum(lw[v.index] for v in f.verts) / len(f.verts))], context='FACES'); bm.to_mesh(o.data); bm.free(); bpy.context.view_layer.objects.active = o; [q.select_set(False) for q in bpy.context.selected_objects]; o.select_set(True)
        lev = lev if DET[0] >= 1 else max(0, lev - 1)
        if lev: o.modifiers.new('s', 'SUBSURF').levels = lev; bpy.ops.object.modifier_apply(modifier='s')
        o.vertex_groups.clear(); return o
    wax_ = imgmat('waxface', paint(os.path.join(texdir, 'auto-face.png'), pale=pale), .42, 0.); q = wax_.node_tree.nodes['Principled BSDF']; q.inputs['Coat Weight'].default_value = .22; q.inputs['Coat Roughness'].default_value = .38; waxh = mat('waxhands', tuple(c * pale ** 2.2 for c in (.835, .597, .434)), rough=.42, coat=.15)
    plum = mat('autoplum', (.1, .018, .058), rough=.42, sheen=.5, tex=brocade(os.path.join(texdir, 'auto-brocade.png')), scale=6.5, amt=1.1); gold = mat('autogold', (.5, .29, .055), rough=.55, sheen=.5, tex=T['nap'], scale=7, amt=.25); lace = mat('autolace', (.66, .6, .47), rough=.9, tex=T['nap'], scale=12, amt=.5); blk = mat('autoblacklace', (.016, .012, .016), rough=.75, sheen=.4); jet = mat('jetbead', (.012, .01, .014), rough=.06, coat=1.); pearl = mat('pearl', (.74, .7, .62), rough=.18, coat=.7); brass = mat('autobrass', (.58, .4, .16), metal=.85, rough=.28); steel = mat('autosteel', (.55, .55, .56), metal=.85, rough=.25)
    hd = part('autohead', lambda p, a, l: p.z > J['neck01'].z - .03 and abs(p.x) < .11 and a < .3, 2); project_uv(hd, 0, ez); hd.data.materials.clear(); hd.data.materials.append(wax_); hands = part('autohands', lambda p, a, l: l > .6 and p.y < -.17, 2); DET[0] >= 1 or PM.few(hands, 11000 if DET[0] else 6000); hands.data.materials.clear(); hands.data.materials.append(waxh)
    for v in hands.data.vertices: q = 'R' if v.co.x < 0 else 'L'; v.co = big[q](v.co)
    o_joint = articulate(hands, FJ, {q: (big[q](J['wrist.' + q]), (J['wrist.' + q] - J['lowerarm01.' + q]).normalized()) for q in 'LR'}, brass, steel); jaw(hd, ez, wax_, brass, o_joint); throat(hd, zn0 := J['neck01'].z, brass, steel, o_joint)
    LIDS['open'].clear(); LIDS['shut'].clear(); b.obj = hd; E, tree = head(b, C, R, J, wax_, lids=(mat('waxlids', (.62, .36, .3), rough=.38, coat=.2), brass, mat('lidslot', (.02, .01, .01), rough=.8))); hair = imgmat('mohair', strands(os.path.join(texdir, 'auto-hair.png'), (96, 66, 46)), .5, 0.); hair.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .3; o = [hd, hands] + o_joint + E + wig(tree, ez, hair, mat('mohairunder', (.05, .027, .015), rough=.7), rn, J['neck01'])
    # the gown: cut to the body underneath, over stays
    bo = part('bodice', lambda p, a, l: .955 < p.z < J['neck01'].z - .012 and a < .62, 0); bm = bmesh.new(); bm.from_mesh(bo.data)
    for _ in range(14): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for v in bm.verts: k = math.exp(-((v.co.z - 1.035) / .075) ** 2); v.co += v.normal * (.011 + .006 * math.exp(-((v.co.z - 1.2) / .05) ** 2) * (v.co.y < 0)); v.co.x *= 1 - .15 * k; v.co.y = -.012 + (v.co.y + .012) * (1 - .08 * k)
    bm.to_mesh(bo.data); bm.free(); bpy.context.view_layer.objects.active = bo; bo.select_set(True); bo.modifiers.new('s', 'SUBSURF').levels = 2 if DET[0] >= 1 else 1; bpy.ops.object.modifier_apply(modifier='s'); bo.data.materials.clear(); bo.data.materials.append(plum); [setattr(p, 'use_smooth', True) for p in bo.data.polygons]; bt = BVHTree.FromPolygons([tuple(v.co) for v in bo.data.vertices], [tuple(p.vertices) for p in bo.data.polygons]); o.append(bo)
    def on(x, z, d=.003): h = bt.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0))); return (h[0] + h[1] * d * (1 if h[1].y < 0 else -1)) if h[0] else Vector((x, -.06, z))
    zn = J['neck01'].z; half = lambda z: .012 + .062 * max(0, (z - .99) / (zn - .03 - .99)) ** .8                        # the front opens in a V, filled with pleated lace
    o.append(PC._grid('plastron', *((84, 30) if DET[0] else (62, 12)), lambda u, v: (lambda z: on((u - .5) * 2 * half(z), z, .0035 + .0016 * math.sin(u * 2 * PI * 10)))(.99 + (zn - .004 - .99) * v), lace, out=(0, -1, 0))); o += [PM.ico(.0058, tuple(on(0, z, .0075)), jet, 2, (1, .7, 1)) for z in np.linspace(1.0, zn - .05, 9)]
    for s in (-1, 1):                                                       # the revers: two frills of gold silk and one of black lace, from the shoulder seam to the waist
        for k, (w_, lift, m_) in enumerate(((.062, .006, blk), (.05, .011, gold), (.034, .016, gold))):
            def frill(u, v, s=s, w_=w_, lift=lift, k=k):
                z = .985 + (zn + .0 - .985) * u; x0 = half(z) + .001; sh = min(1, .3 + 1.3 * u); rip = math.sin(u * 2 * PI * 17 + k * 2) * .0065 * v ** .8; p = on(s * (x0 + w_ * sh * v), z - .018 * v * sh + .5 * rip, lift * (.25 + .9 * v ** .6)); p = p + Vector((0, -abs(rip) * .9 - rip * .6, 0)); return p
            o.append(PC._grid('revers', *((170, 7) if DET[0] else (104, 4)), frill, m_, thick=.0012, out=(0, -1, 0)))
    o.append(PC._grid('waistband', 90, 5, lambda u, v: (lambda a, z: (lambda h: (h[0] if h[0] else Vector((.1 * math.cos(a), .08 * math.sin(a) - .012, z))) + Vector((math.cos(a), math.sin(a), 0)) * (.004 + .0016 * math.sin(v * PI * 3)))(bt.ray_cast(Vector((.4 * math.cos(a), -.012 + .4 * math.sin(a), z)), Vector((-math.cos(a), -math.sin(a), 0)))))(u * 2 * PI, .972 + .042 * v), gold, thick=.0015, out=None)); wb = o[-1]; wb.data.polygons[0].normal.x < 0 and wb.data.flip_normals()
    # a collar up to the jaw, boned, with a frill of lace at the top and a cameo
    ht = tree; cz0, cz1 = zn + .002, zn + .026; ca = Vector((0, .0, 0))
    def neck(a, z, d): dirn = Vector((math.cos(a), math.sin(a), 0)); c_ = Vector((0, -.008 - .25 * (z - zn), z)); h = ht.ray_cast(c_, dirn); return c_ + dirn * ((h[0] - c_).length if h[0] and (h[0] - c_).length < .085 else .058) + dirn * d
    o.append(PC._grid('collar', 72, 10, lambda u, v: neck(u * 2 * PI, cz0 + (cz1 - cz0) * v, .0045 + .005 * (1 - v) ** 3 + .0006 * math.sin(v * PI * 9)), lace, thick=.0012, out=None)); cl = o[-1]; f_ = cl.data.polygons[5]; f_.normal.dot(Vector((f_.center.x, f_.center.y, 0))) < 0 and cl.data.flip_normals()
    def yoke(u, v, k=0): a = u * 2 * PI; r_ = .05 + .052 * v; x_ = r_ * 1.16 * math.cos(a); y_ = -.008 + r_ * math.sin(a); h = bt.ray_cast(Vector((x_, y_, zn + .2)), Vector((0, 0, -1))); z_ = h[0].z if h[0] and h[0].z > zn - .09 else zn - .018 - .03 * v; return Vector((x_, y_, min(z_, zn - .004) + .0135 + .004 * v * math.sin(a * 34)))
    o.append(PC._grid('yokelace', *((204, 6) if DET[0] else (120, 3)), yoke, blk, thick=.0012, out=(0, 0, 1)))
    o.append(PC._grid('collarfrill', *((200, 4) if DET[0] else (120, 2)), lambda u, v: neck(u * 2 * PI, cz1 - .003 + .009 * v, .005 + .006 * v + .0035 * v * math.sin(u * 2 * PI * 30)), lace, thick=.0008, out=None)); bp = neck(-PI / 2, zn + .006, .012); o += [PM.ico(.0135, tuple(bp), mat('cameo', (.45, .1, .08), rough=.3, coat=.5), 3, (1, .35, 1.25)), PM.ico(.0075, tuple(bp + Vector((0, -.0042, .0015))), pearl, 2, (.8, .4, 1.2)), PM.torus(.0142, .0019, tuple(bp), brass, rot=(PI / 2, 0, 0), seg=30, minor=6, scale=(1, 1.25, 1))]
    NS = 128 if DET[0] >= 1 else 90 if DET[0] else 60
    for s, S_ in (('R', -1), ('L', 1)):                                     # leg-of-mutton sleeves
        sh, el, wr = J['upperarm01.' + s], J['lowerarm01.' + s], J['wrist.' + s]; ou = Vector((S_, 0, 0)); d = (wr - el).normalized(); P = [sh + Vector((-S_ * .03, 0, .0)), sh + ou * .012 + Vector((0, 0, .004)), sh.lerp(el, .38) + ou * .018, sh.lerp(el, .74) + ou * .008, el + Vector((0, .006, 0)), el.lerp(wr, .4), wr - d * .05]; Rr = [.055, .092, .104, .076, .05, .041, .034]; L_ = CH.smooth([tuple(p) for p in P], 8); nL = len(L_) - 1
        def f(u, v, L_=L_):
            t = v * nL; i = min(nL - 1, int(t)); q_ = t - i; c = L_[i].lerp(L_[i + 1], q_); D_ = (L_[min(nL, i + 2)] - L_[max(0, i - 1)]).normalized(); w = Vector((0, -1, 0)).cross(D_); w = (w if w.length > .1 else Vector((1, 0, 0))).normalized(); n_ = D_.cross(w); g = t / nL * 6; r_ = float(np.interp(g, range(7), Rr)); a = u * 2 * PI
            sn = lambda x: 1 - 2 * abs(math.sin(x)) ** .55; fold = .085 * sn(a * 6.5 + .5 * math.sin(a * 2)) * math.exp(-((g - .6) / 1.25) ** 2) + .07 * sn(a * 3.5 + g * 1.9 + .7 * math.sin(g * 3)) * math.exp(-((g - 2.5) / 1.) ** 2) + .05 * math.sin(a * 2 + g * 4.5) * math.exp(-((g - 1.9) / 1.1) ** 2) + .03 * sn(g * 5.5 + 1.1 * math.sin(a)) * math.exp(-((g - 4.1) / .75) ** 2); return c + (w * math.cos(a) + n_ * math.sin(a)) * r_ * (1 + fold)
        o.append(PC._grid('sleeve', NS, 64 if DET[0] >= 1 else 48 if DET[0] else 36, f, plum, thick=0, out=None)); sl = o[-1]; f_ = sl.data.polygons[NS * 14]; mid = sum((sl.data.vertices[14 * (NS + 1) + k].co for k in range(NS)), Vector()) / NS; f_.normal.dot(Vector(f_.center) - mid) < 0 and sl.data.flip_normals()
        w = Vector((0, 0, 1)).cross(d).normalized(); n_ = d.cross(w)
        for k, (l_, r0, r1, m_) in enumerate(((.034, .036, .054, blk), (.022, .036, .047, lace))): o.append(PC._grid('cuff', *((130, 5) if DET[0] else (76, 3)), lambda u, v: wr - d * .056 + d * l_ * v + (w * math.cos(u * 2 * PI) + n_ * math.sin(u * 2 * PI)) * (r0 + (r1 - r0) * v ** .8 + .004 * v * math.sin(u * 2 * PI * 15 + k)), m_, thick=.0009, out=None))
        o += [PM.ico(.0042, tuple(el.lerp(wr, t) + ou * 0 + Vector((S_ * .0375 * (1 - .12 * t), 0, .012))), jet, 1) for t in (.34, .48, .62, .76)]
        ev = max((v.co for v in hd.data.vertices if v.co.x * S_ > .065 and abs(v.co.z - ez + .042) < .004), key=lambda p: p.x * S_, default=Vector((S_ * .078, -.03, ez - .042))); at = ev + Vector((-S_ * .002, -.006, -.004))           # drops in her ears: a pearl, a rod of jet, a pearl
        o += [PM.ico(.0036, tuple(at), pearl, 2), PM.rod(tuple(at), tuple(at + Vector((0, 0, -.026))), .0009, brass, 6), PM.ico(.0036, tuple(at + Vector((0, 0, -.013))), jet, 2, (1, 1, 2.2)), PM.ico(.0062, tuple(at + Vector((0, 0, -.032))), pearl, 3, (1, 1, 1.35))]
    up = Vector((-.34, .62, .9)).normalized(); tip = tipR - up * .05; o += [PM.rod(tuple(tip + up * .012), tuple(tip + up * .2), .0031, mat('penwood', (.03, .012, .01), rough=.25, coat=.7), 9, .0019), PM.rod(tuple(tip + up * .01), tuple(tip + up * .03), .0039, brass, 9), PM.rod(tuple(tip), tuple(tip + up * .012), .0005, steel, 6, .0028)]
    o.append(PC._grid('skirt', 120, 22, lambda u, v: (lambda a, r: Vector((r * 1.1 * math.cos(a), -.02 + r * .9 * math.sin(a) - .13 * min(1, v * 2), .985 - .07 * min(1, v * 3) - .56 * max(0, v - .3) / .7)))(u * 2 * PI, .112 + .22 * min(1, v * 2.2) + .018 * math.sin(u * 2 * PI * 17 + 2 * math.sin(u * 2 * PI * 3)) * v), mat('autoskirt', (.1, .018, .058), rough=.42, sheen=.5), out=None)); sk = o[-1]; f_ = sk.data.polygons[120 * 12]; f_.normal.dot(Vector((f_.center.x, f_.center.y + .1, 0))) < 0 and sk.data.flip_normals()
    import props_hearth as H; o += [PM.rod((0, .07, 1.17), (0, .2, 1.17), .0055, steel, 9), PM.ico(.02, (0, .098, 1.17), brass, 2, (1, .25, 1)), H.extrude([(-.045, -.012), (-.045, .012), (-.012, .012), (0, .006), (.012, .012), (.045, .012), (.045, -.012), (.012, -.012), (0, -.006), (-.012, -.012)], .007, steel, (0, .2, 1.17), 'xz', 'key', .001)]
    DET[0] or PM.few(hd, 9000)
    bpy.data.objects.remove(base); M = Matrix.Translation(loc) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation((0, 0, -SEAT)); bpy.context.view_layer.update()
    for q in o: q.matrix_world = M @ q.matrix_world
    if not blink: [o.remove(q) or bpy.data.objects.remove(q) for q in LIDS['shut']]; LIDS['shut'].clear()
    return o
