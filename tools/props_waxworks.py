"""The doctor's wax (2 Jan 2027). Marie: "I love the idea of the wax anatomical figures, a variety of them in the old-fashioned medieval to Victorian style". Made with what the receptionist taught:
the same stock heads (CC0), shaped and painted here.

  venus       the lady in the glass case, after the anatomical Venuses of Florence, about 1780: asleep, painted, her hair down, pearls on, opened
  vanitas     a bust that is half a belle and half what is underneath: an old sermon, older than medicine
  votives     wax hands, feet, hearts and heads on strings, as sick people hung them in churches from the Middle Ages on
  skeleton    the teaching skeleton on his stand
"""
import os, math, random
import numpy as np
from roombake import *                     # noqa
import props_automaton as AU
import props_doctor as PD
import props_medium as PM
import props_glass as GL
import props_china as CH
import props_cosy as PC
import props_lab as PL
from mathutils.bvhtree import BVHTree
PI = math.pi; rod = PM.rod; ico = PM.ico; place = PM.place
SLEEP = {**{'eye-%s-closure' % s: .62 for s in ('left', 'right')}}
BELLE = {**AU.FACE, 'face/mouth/mouth-scale-horiz-decr': .3}

def _ears_back(path, lips=True): return AU.paint(path)

def venus(wood, brass, glass_, silk, velvet):
    """lying along x, her head at +x, in a glass case 2.1 long on a carved stand; the case's top is at 1.38. Returns her pieces"""
    T = gen_textures(); rn = random.Random(7); random.seed(7); skin = mat('venuswax', (.84, .61, .455), rough=.36, coat=.3); face = imgmat('venusface', AU.paint(os.path.join(PM.TEX, 'venus-face.png'), 8), .38, 0.); face.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .25; K = {}
    def before(b):
        ob = b.obj; e = [b.helper('l-eye'), b.helper('r-eye')]; K['C'] = [sum(p, Vector()) / len(p) for p in e]; K['R'] = max((p - K['C'][0]).length for p in e[0]); K['neck'] = b.joint('neck01'); K['head'] = b.joint('head'); AU.project_uv(ob, 0, K['C'][0].z); ob.data.materials.clear(); [ob.data.materials.append(m) for m in (skin, face)]; K['b'] = b
        for f in ob.data.polygons: f.material_index = 1 if f.center.z > K['neck'].z + .035 and f.center.y < -.055 else 0
        K['rest'] = b.arm.pose.bones['head'].matrix.copy(); K['eyes'] = AU.head(b, K['C'], K['R'], {}, face, (.05, -.12))[0]
    def after(b): K['G'] = b.arm.pose.bones['head'].matrix @ K['rest'].inverted()
    turns = (('upperarm01.L', 'Y', 33), ('upperarm01.R', 'Y', -40), ('lowerarm01.R', 'Y', -8), ('lowerarm01.L', 'X', 12), ('lowerarm01.L', 'Y', 9), ('lowerarm01.R', 'X', 15), ('upperarm01.R', 'X', 4), ('upperleg01.L', 'Y', 2), ('upperleg01.R', 'Y', -2.5), ('upperleg01.L', 'X', -5), ('lowerleg01.L', 'X', 10), ('head', 'Z', 20), ('head', 'X', -9), ('head', 'Y', 6))
    o, L, bot, mid = PD.opened(skin, False, False, BELLE, SLEEP, before, turns, True, after); ob = o[0]; G = K['G']; bpy.context.view_layer.update()
    for q in K['eyes']: q.matrix_world = G @ q.matrix_world
    o += K['eyes']; tree = BVHTree.FromPolygons([tuple(v.co) for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons]); hc = G @ Vector((0, -.03, K['C'][0].z + .028)); R3 = G.to_3x3(); hair = imgmat('venushair', AU.strands(os.path.join(PM.TEX, 'venus-hair.png'), (128, 86, 48), 4), .5, 0.); hair.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .3; under = mat('venushairunder', (.13, .07, .03), rough=.7)
    D_ = lambda a, e: R3 @ Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); hl = lambda a: .5 + .03 * math.cos(a * 3) - .7 * max(0, abs(a) - .42) ** 1.08; skin_ = lambda d: (lambda h: Vector(h[0]) if h[0] else hc + d * .09)(tree.ray_cast(hc, d.normalized())); yp = mid + .088
    o.append(PC._grid('venuscap', 48, 20, lambda u, v: (lambda a: (lambda e: skin_(D_(a, e)) + D_(a, e) * .004)(max(-.6, hl(a)) + (PI / 2 - .001 - max(-.6, hl(a))) * v))((u - .5) * 2 * PI), under, out=None)); cap = o[-1]; cap.data.polygons[200].normal.dot(Vector(cap.data.polygons[200].center) - hc) < 0 and cap.data.flip_normals()
    for k in range(150 if AU.DET[0] else 96):                                                    # her hair, parted in the middle and spread in waves over the pillow
        s_ = 1 if k % 2 else -1; f0 = ((k // 2) * .618) % 1; a = s_ * (.05 + 1.55 * f0); e = hl(a) + rn.uniform(-.02, .05) + (.55 * rn.random() if k % 3 == 0 else 0); th = s_ * (.5 + 2.05 * f0 + rn.uniform(-.1, .1)); ln = rn.uniform(.17, .29) * (1 + .5 * f0); P = []; w0 = 1.9 * f0 * 3 + rn.uniform(-.5, .5); am = rn.uniform(.007, .012); lay_ = .02 * rn.random()
        for i in range(6): f = i / 5; d = D_(a + s_ * .7 * f * (1 - .4 * f0), e + .28 * math.sin(f * PI) * (1 - f0) - .1 * f * f0); P.append(skin_(d) + d * (.002 + .013 * math.sin(f * PI * .8) * (.6 + .8 * rn.random() * (i == 3))))
        q0 = P[-1].copy(); rad = Vector((math.sin(th), 0, math.cos(th)))
        for i in range(1, 13): f = i / 12; bend = .5 * s_ * f * f * (1 if f0 > .3 else .4); r_ = Vector((math.sin(th + bend), 0, math.cos(th + bend))); q = q0 + r_ * ln * f; sm_ = min(1, f * 1.9); q.y = q0.y + (yp - lay_ - q0.y) * sm_ * sm_ * (3 - 2 * sm_); q += Vector((r_.z, 0, -r_.x)) * am * math.sin(w0 + f * 11) * min(1, f * 4); q.y -= .004 * (1 + math.cos(w0 + f * 11)) * min(1, f * 3); P.append(q)
        o.append(AU.lock(CH.smooth([tuple(q) for q in P], 2), rn.uniform(.012, .021), hair, t=.22, n=Vector((hc.x, hc.y - 3, hc.z)) if False else Vector((hc.x, hc.y + .4, hc.z))))
    N0 = K['neck']; ring = [(-.06, .012, .034), (-.056, -.036, .012), (-.03, -.064, -.012), (0, -.073, -.022), (.03, -.064, -.012), (.056, -.036, .012), (.06, .012, .034)]; Q = CH.smooth([tuple(N0 + Vector(r_)) for r_ in ring], 7); pearl = mat('pearl', (.74, .7, .62), rough=.18, coat=.7)
    for q in Q: h = tree.find_nearest(q); o.append(PM.ico(.0052, tuple(h[0] + h[1] * .004), pearl, 2))
    return o, L, bot, mid, K

def drape(tree, x0, x1, hw, z0, m, seed=2, n=(90, 50), lift=.006):
    """a silk sheet let fall over whatever is there: from x0 to x1, hw to either side, onto a bed at z0"""
    nx, ny = n; rn = np.random.default_rng(seed); X = np.linspace(x0, x1, nx + 1); Y_ = np.linspace(-hw, hw, ny + 1); H = np.full((ny + 1, nx + 1), z0, np.float32)
    for j, y in enumerate(Y_):
        for i, x in enumerate(X): h = tree.ray_cast(Vector((x, y, z0 + 1)), Vector((0, 0, -1))); H[j, i] = max(z0, h[0].z) if h[0] else z0
    C = H.copy()
    for _ in range(60): C = np.maximum(H, cv2.GaussianBlur(C, (0, 0), 1.4) - .0006)
    C = cv2.GaussianBlur(np.maximum(C, cv2.GaussianBlur(C, (0, 0), 2)), (0, 0), .8); yy, xx = np.meshgrid(Y_, X, indexing='ij'); wob = cv2.resize(rn.normal(0, 1, (5, 8)).astype(np.float32), (nx + 1, ny + 1), interpolation=cv2.INTER_CUBIC); hi = np.clip((C - z0) / .05, 0, 1)
    fold = .0055 * (1 - np.abs(np.sin(xx * 21 + wob * 2.6 + np.abs(yy) * 9))) ** 2 + .004 * (1 - np.abs(np.sin(xx * 9 - yy * 26 + wob * 3))) ** 2; C = C + lift + fold * (.5 + .8 * (1 - hi)); ed = .012 * np.sin(Y_ * 31) + .008 * np.sin(Y_ * 67)
    return PC._grid('silk', nx, ny, lambda u, v: (lambda i, j: Vector((X[i] + (ed[j] if i in (0, nx) else 0), Y_[j] + (.012 * math.sin(X[i] * 27) if j in (0, ny) else 0), float(C[j, i]))))(int(round(u * nx)), int(round(v * ny))), m, thick=.0025, out=(0, 0, 1))

def venus_case(wood, brass, glass_, silk, velvet):
    """the lady, her bed, and the glass over them, standing on the floor with the long side along x"""
    v, L, bot, mid, K = venus(wood, brass, glass_, silk, velvet); zb = .9; lay(v, L, mid, .83, zb + .09); bpy.context.view_layer.update(); ob = v[0]; M = ob.matrix_world; ag = {g.index for g in ob.vertex_groups if g.name.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'))}; aw = [sum(g.weight for g in q.groups if g.group in ag) > .3 for q in ob.data.vertices]; t = BVHTree.FromPolygons([M @ q.co for q in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons if not any(aw[i] for i in p.vertices)]); hipx = .83 + (bot - .02 - L); gold = mat('goldfringe', (.5, .32, .09), rough=.5, sheen=.4); o = list(v)
    o += [drape(t, hipx - .62, hipx + .035, .36, zb, silk), PC._grid('mattress', 72, 30, lambda u, w_: Vector(((u - .5) * 1.98, (w_ - .5) * .8, zb - .002 - .01 * (1 - abs(math.sin(u * PI * 12)) ** .4 * abs(math.sin(w_ * PI * 5)) ** .4))), velvet, thick=.01, out=(0, 0, 1))]
    o += [PC._grid('pillow', 40, 30, lambda u, w_: (lambda a, b_: Vector((.84 + .17 * a, .34 * b_, zb - .01 + .085 * (max(0, (1 - a ** 4) * (1 - b_ ** 4))) ** .5 - .034 * math.exp(-((a + .1) / .5) ** 2 - (b_ / .33) ** 2) + .003 * math.sin(a * 9 + b_ * 7))))(2 * u - 1, 2 * w_ - 1), silk, out=(0, 0, 1))] + [q for sx in (-1, 1) for sy in (-1, 1) for q in (PM.ico(.014, (.84 + sx * .165, sy * .335, zb + .006), gold, 2), CH.tube([(.84 + sx * .17, sy * .34, zb + .004), (.84 + sx * .19, sy * .365, zb - .004), (.84 + sx * .2, sy * .38, zb - .007)], [.006, .009, .011], gold, 9, 'tassel'))]
    o += [CH.tube([(-.985 + 1.97 * k / 40, s_ * .398, zb - .006 + .003 * (k % 2)) for k in range(41)], [.006] * 3, gold, 6, 'fringe') for s_ in (-1, 1)]
    o += [box((2.14, .92, .05), (0, 0, .835), wood, .012), box((2.08, .86, .13), (0, 0, .745), wood, .012), box((2.16, .94, .022), (0, 0, .862), wood, .008)] + [GL.turn([(.03, 0, 1), (.045, .02), (.03, .06), (.05, .2), (.035, .34), (.052, .5), (.04, .6), (.055, .68, 1)], (sx * .95, sy * .36, 0), wood, 20, 3, 'leg') for sx in (-1, 1) for sy in (-1, 1)]
    zt = 1.38; bx, by = 1.03, .42; o += [rod((sx * bx, sy * by, .872), (sx * bx, sy * by, zt), .008, brass, 8) for sx in (-1, 1) for sy in (-1, 1)] + [rod((-bx, sy * by, zt), (bx, sy * by, zt), .008, brass, 8) for sy in (-1, 1)] + [rod((sx * bx, -by, zt), (sx * bx, by, zt), .008, brass, 8) for sx in (-1, 1)] + [box((2 * bx - .02, .003, zt - .88), (0, sy * by, (zt + .88) / 2), glass_, 0) for sy in (-1, 1)] + [box((.003, 2 * by - .02, zt - .88), (sx * bx, 0, (zt + .88) / 2), glass_, 0) for sx in (-1, 1)] + [box((2 * bx - .02, 2 * by - .02, .003), (0, 0, zt - .002), glass_, 0)] + [PM.ico(.02, (sx * bx, sy * by, zt + .02), brass, 2) for sx in (-1, 1) for sy in (-1, 1)]
    return o

def lay(o, L, mid, x=.9, z=.965):
    """from standing and facing -y to lying on the back, head toward +x"""
    M = Matrix.Translation((x, 0, z)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1))) @ Matrix.Translation((0, -mid - .06, -L)); bpy.context.view_layer.update()
    for p in o: p.matrix_world = M @ p.matrix_world
    return M
def vanitas(loc, ang, plinth, velvet, glass_, k=.72):
    """a bust under a glass dome: on one side a belle of 1690, rouged and curled; on the other, the same woman's skull"""
    import props_anatomy as AN; T = gen_textures(); AN.TX.update(T) if hasattr(AN, 'TX') else None; rn = random.Random(3); b, C, R, J = AU.figure(); ez = C[0].z; zn = J['neck01'].z; fm = bpy.data.materials.get('waxface') or imgmat('waxface', AU.paint(os.path.join(PM.TEX, 'auto-face.png')), .42, 0.); hd = AU.settle(b, lambda p: p.z > zn - .035 and abs(p.x) < .085, 2); AU.project_uv(hd, 0, ez); hd.data.materials.clear(); hd.data.materials.append(fm); b.obj = hd; E, tree = AU.head(b, C, R, J, fm, (.0, 0.)); o = [hd]; cut = lambda q, x0=.0: (lambda bm: (bm.from_mesh(q.data), bmesh.ops.delete(bm, geom=[f for f in bm.faces if (q.matrix_world @ f.calc_center_median()).x > x0 + .0016 * math.sin((q.matrix_world @ f.calc_center_median()).z * 260)], context='FACES'), bm.to_mesh(q.data), bm.free()))(bmesh.new())
    bpy.context.view_layer.update(); cut(hd); o += [q for q in E if q.matrix_world.translation.x < 0 and (sum((v.co.x for v in q.data.vertices), 0.) / max(1, len(q.data.vertices)) + q.matrix_world.translation.x) < 0]; [bpy.data.objects.remove(q) for q in E if q not in o]
    hair = imgmat('vanhair', AU.strands(os.path.join(PM.TEX, 'van-hair.png'), (64, 44, 34), 6), .5, 0.); under = mat('vanhairunder', (.03, .018, .012), rough=.7); W = AU.wig(tree, ez, hair, under, rn, J['neck01']); kx = lambda q: sum(v.co.x for v in q.data.vertices) / len(q.data.vertices); [cut(q, -.002) for q in W[:1]]; keep = [q for q in W if q is W[0] or kx(q) < -.012]; [bpy.data.objects.remove(q) for q in W if q not in keep]; o += keep
    sk = PL.alone(AN.skull_b); P = [q.matrix_world @ v.co for q in sk for v in q.data.vertices]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); H_ = .215; s_ = H_ / (hi.z - lo.z); M = Matrix.Translation((0, -.022, ez + .008)) @ Matrix.Scale(s_, 4) @ Matrix.Translation(-(lo + hi) / 2)
    for q in sk: q.matrix_world = M @ q.matrix_world; len(q.data.polygons) > 3000 and PM.few(q, 5200 if AU.DET[0] else 3000); AU.DET[0] or len(q.data.polygons) > 400 and PM.few(q, int(len(q.data.polygons) * .4))
    o += sk; rim = []; hz = np.linspace(zn - .03, ez + .112, 30)                 # the cut edge, red as a slice of ham
    for z in hz: h = tree.ray_cast(Vector((-.0012, -.5, z)), Vector((0, 1, 0))); h[0] and rim.append(tuple(h[0]))
    o.append(CH.tube(rim, [.0026] * 3, mat('waxrim', (.55, .2, .1), rough=.3, coat=.5), 6, 'cutedge')); lace = mat('autolace', (.66, .6, .47), rough=.9) if not bpy.data.materials.get('autolace') else bpy.data.materials['autolace']
    o += [PM.ico(.014, (0, .0, zn - .02 - .024 * k_), bpy.data.materials.get('boneneck') or mat('boneneck', (.6, .5, .33), rough=.55), 2, (1.25, 1.1, .8)) for k_ in range(3)]
    o.append(PC._grid('bustruff', 150, 6, lambda u, v: (lambda a, r: Vector((r * 1.12 * math.cos(a), r * math.sin(a), zn - .002 + .016 * math.sin(u * 2 * PI * 22) * v ** .6 - .022 * v)))(u * 2 * PI,   .05 + .1 * v), lace, thick=.001, out=(0, 0, 1))); z0 = zn - .1
    AU.DET[0] or PM.few(hd, 6000)
    o.append(GL.turn([(.16, 0, 1), (.165, .012), (.14, .03), (.12, .05), (.1, .075), (.055, .09, 1)], (0, 0, z0 - .03), velvet, 40, 3, 'bustfoot')); S_ = Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, -z0 + .03)); bpy.context.view_layer.update()
    for q in o: q.matrix_world = S_ @ q.matrix_world
    top = (ez + .2 - z0 + .03) * k; r = .158 * k / .72; o += [GL.turn([(r + .03, 0, 1), (r + .034, .01), (r + .016, .028), (r + .01, .034, 1), (0, .034, 1)], (0, 0, -.034), plinth, 44, 3, 'domebase'), GL.turn([(r, 0, 1), (r, top - r * .75), (r * .93, top - r * .4), (r * .7, top - r * .1), (r * .35, top + .008), (0, top + .016, 1)], (0, 0, 0), glass_, 40, 4, 'dome')]; return place(o, (loc[0], loc[1], loc[2] + .034), ang)

def votives(A, B, drop, iron, cord, seed=1, n=10):
    """wax hands and feet, hung up in thanks or in hope: a bar from A to B, and things on strings of different lengths"""
    import mh_body as MB, props_anatomy as AN; T = gen_textures(); AN.TX.update(T) if hasattr(AN, 'TX') else None; rn = random.Random(seed); wx = [mat('votivewax%d' % k, c, rough=.4, coat=.25) for k, c in enumerate(((.66, .47, .25), (.58, .36, .16), (.72, .57, .36)))]
    b = MB.build_body({'universal-female-young-averagemuscle-averageweight': 1, 'caucasian-female-young': 1}, 'votive'); J = {q: b.joint(q) for q in ('wrist.L', 'lowerarm01.L', 'foot.L', 'lowerleg01.L', 'neck01', 'head')}; ob = b.obj; ob.modifiers.clear(); ob.parent = None; bpy.data.objects.remove(b.arm); ob.vertex_groups.clear(); d = (J['wrist.L'] - J['lowerarm01.L']).normalized()
    nearl = lambda p: (p - J['lowerarm01.L'] - d * (p - J['lowerarm01.L']).dot(d)).length < .1
    def piece(name, keep, axis):
        q = ob.copy(); q.data = ob.data.copy(); q.name = 'votive-' + name; bpy.context.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=80); R_ = axis.rotation_difference(Vector((0, 0, -1))).to_matrix(); bmesh.ops.transform(bm, matrix=R_.to_4x4(), verts=bm.verts); t = max(v.co.z for v in bm.verts); c = [v.co for v in bm.verts if v.co.z > t - .012]; c = sum(c, Vector()) / len(c); [setattr(v, 'co', v.co - Vector((c.x, c.y, t))) for v in bm.verts]; bm.to_mesh(q.data); bm.free(); q.data.materials.clear(); return q
    w, e, ft, kn, nk = J['wrist.L'], J['lowerarm01.L'], J['foot.L'], J['lowerleg01.L'], J['neck01']
    few_ = lambda q, m: (PM.few(q, m) if not AU.DET[0] and len(q.data.polygons) > m else None, q)[1]; K = [(piece('hand', lambda p: nearl(p) and (p - w).dot(d) > -.035, d), .8), (piece('foot', lambda p: p.x > .02 and p.z < ft.z + .06, Vector((0, 0, -1))), .72), (piece('arm', lambda p: nearl(p) and (p - e).dot(d) > -.02, d), .62), (piece('leg', lambda p: p.x > .02 and p.z < kn.z + .03, Vector((0, 0, -1))), .5), (piece('head', lambda p: p.z > nk.z + .015 and abs(p.x) < .11, Vector((0, 0, -1))), .6)]
    [few_(q, m) for (q, _), m in zip(K, (700, 420, 700, 420, 1500))]
    hs = PL.alone(AN.heart); P = [q.matrix_world @ v.co for q in hs for v in q.data.vertices]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); A, B = Vector(A), Vector(B); o = [PM.rod(tuple(A), tuple(B), .008, iron, 9)] + [PM.ico(.014, tuple(p), iron, 2) for p in (A, B)]; face = math.atan2((B - A).y, (B - A).x)
    for k in range(n):
        at = A.lerp(B, (k + .5) / n + rn.uniform(-.02, .02)); dz = drop * rn.uniform(.55, 1.25); tp = at + Vector((rn.uniform(-.02, .02), rn.uniform(-.02, .02), -dz)); o.append(PM.rod(tuple(at), tuple(tp), .0013, cord, 5)); i = (0, 1, 5, 2, 4, 0, 3, 1, 5, 2, 0, 3)[k % 12]
        if i == 5:
            c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z)); s_ = .125 / (hi.z - lo.z); mr = mat('votivered', (.42, .05, .035), rough=.4, coat=.3) if not bpy.data.materials.get('votivered') else bpy.data.materials['votivered']
            for h in hs: q = h.copy(); q.data = h.data.copy(); bpy.context.collection.objects.link(q); [q.modifiers.remove(m_) for m_ in list(q.modifiers)]; q.data.materials.clear(); q.data.materials.append(mr); q.matrix_world = Matrix.Translation(tp) @ Matrix.Rotation(face + rn.uniform(-.5, .5), 4, 'Z') @ Matrix.Scale(s_, 4) @ Matrix.Translation(-c) @ h.matrix_world; len(q.data.polygons) > 700 and PM.few(q, 700); o.append(q)
            continue
        q0, s_ = K[i]; q = q0.copy(); q.data = q0.data.copy(); bpy.context.collection.objects.link(q); q.data.materials.append(wx[k % 3]); [setattr(p, 'use_smooth', True) for p in q.data.polygons]; q.matrix_world = Matrix.Translation(tp) @ Matrix.Rotation(face + rn.uniform(-.7, .7) + (0 if k % 2 else .5), 4, 'Z') @ Matrix.Scale(s_, 4); o.append(q)
    [bpy.data.objects.remove(q) for q in hs + [q for q, _ in K] + [ob]]; return o

def skeleton(loc, ang, lean_, iron, wood, k=.94):
    """the ten sets of bones the laboratory knows, strung upright from a hook in the crown, his feet a hand's breadth off the base"""
    B = PL.frame_bones((0, 0, 0), lean_); [PM.few(q, int(len(q.data.polygons) * .6)) for v in B.values() for q in v if not AU.DET[0] and len(q.data.polygons) > 300]; o = [q for v in B.values() for q in v]; bpy.context.view_layer.update(); U = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Matrix.Rotation(-PL.TILT, 4, 'X')
    SH = {'teeth': (0, -.062), 'spiders': (.058, -.012), 'notebook': (.055, .0), 'splinter': (.052, .028), 'orange-oil': (0, .012), 'spectacles': (0, .02), 'dime': (0, .036)}      # drawn together where the table had them laid apart
    for n_, v in B.items():
        sx, sz = SH.get(n_, (0, 0)); c_ = lambda q: sum((q.matrix_world @ Vector(c)).x for c in q.bound_box) / 8
        for q in v: g = c_(q); q.matrix_world = Matrix.Translation((0, 0, .1)) @ Matrix.Scale(k, 4) @ Matrix.Translation((-sx * (1 if g > 0 else -1), 0, sz)) @ U @ q.matrix_world
    bpy.context.view_layer.update(); top = max((q.matrix_world @ Vector(c)).z for q in o for c in q.bound_box); o += [PM.rod((0, .2, .03), (0, .2, top + .12), .011, iron, 10), CH.tube(CH.smooth([(0, .2, top + .11), (0, .17, top + .17), (0, .06, top + .17), (0, -.02, top + .11), (0, -.02, top - .005)], 6), [.0085, .007, .004], iron, 9, 'hook'), box((.5, .46, .035), (0, .06, .0175), wood, .008)]; return place(o, loc, ang)
