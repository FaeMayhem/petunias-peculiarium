"""One thing on a baked table swapped for a better one, and nothing else on the map moved (1 Jan 2027: the sheep's trotters, whose first version Marie took for ducks' heads). The old thing's faces are taken out of the loose thing they
are in, the new parts are joined in, cut into a few smooth pieces by the way they face, and laid in whatever part of the loose map is empty. Then that one loose thing is baked again, and only its own pixels are changed.
    python3 tools/loose_swap.py kitchen|pantry          needs the room's saved scene, alb-loose.png and lm-loose-*.npy in the work folder; then, for the kitchen, room_sun.py bounce; then the room's export
To swap something else: a line in WHAT."""
import sys, os, math, json, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); ROOM = sys.argv[1]; sys.argv = sys.argv[:1]
SIZE = {'kitchen': ('6912', '1440'), 'pantry': ('4096', '1024')}[ROOM]; os.environ.update(PEC_ALB_PX=SIZE[0], PEC_LM_PX=SIZE[1])
import numpy as np, bpy, bmesh, cv2, roombake as RB; K = importlib.import_module(ROOM + '_bake'); KEEP = {k: getattr(RB.R, k) for k in ('WORK', 'BLEND', 'DEST', 'W', 'D') if hasattr(RB.R, k)}
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw
import props_icefood, props_victorian as VI, props_medium as PM
[setattr(RB.R, k, v) for k, v in KEEP.items()]
T = lambda x, y, z, a=0., k=1.: Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(k, 4)
import props_veg as PV, props_china as CH
def tab(x=0, y=0, z=0, a=0, k=1.): return T(K.TX, K.TY, K.T0, math.pi / 2) @ T(x, y, z, a, k)
def made():
    """{key: [(the new parts in their place, how far round their middle the old ones are taken out, or the stuffs to take out)]}; the places are props_victorian.table()'s and slate()'s"""
    w = CH.ware(); put = lambda o, M: [setattr(q, 'matrix_world', M @ q.matrix_world) for q in o] and o; U = bpy.context.view_layer.update; silver = VI.M('forknickel', (.6, .6, .58), metal=1, rough=.22); out = {}
    slim = lambda v, n: [PM.few(q, n) for q in v] and v
    def at(key, o, M, c=None, r=0, stuffs=()): U(); put(o, M); out.setdefault(key, []).append((o, c and (M @ Vector((0, 0, 0)) if c is True else c), r, stuffs))
    if ROOM == 'pantry':
        for k, o in enumerate(VI.slate(w)): at('slate-%d' % (3 + k), o, T(.53 - .36, K.FY - .27, .891), True, 9)
        return out
    TUB = ('graniteware', 'sinkenamel2', 'eelwater', 'eelskin', 'fisheye2', 'codpupil'); VI.LIGHT = PV.LIGHT = .42; BOWL = ('fridgewhite', 'enamelblue', 'coldbrain')
    at('spread-morning2', CH.plate((0, 0, 0), .145, w, segs=40) + PM.place(VI.scale(VI.toastsandwich(), 1.3), (0, 0, .0105), .25), tab(-.02, -.07), True, .16); at('spread-morning2', VI.toastrack(silver), tab(.3, .08, 0, .35, 1.2), True, .115)
    for x, y, n in ((.12, -.13, 1), (-.24, -.15, 2), (.17, .1, 3)): at('spread-midday2', VI.sprig((0, 0, 0), n, 1.25), tab(x, y, .0222), None, 0, ('parsley',))
    at('spread-midday2', VI.F().enamel(.09, .045) + PM.place(VI.scale(slim(VI.only(VI.F().brain(), 'turned-brain'), 7000), .62), (0, 0, -.034), .5), tab(.38, -.05), None, 0, BOWL)
    at('spread-afternoon2', VI.celeryvase(), tab(-.3, .07), True, .118)
    at('spread-afternoon2', VI.cakestand(w) + PM.place(VI.hedgehog(1.5), (0, 0, .107), -.5), tab(), True, .175)
    for k, (x, y) in enumerate(((.2, -.13), (.27, -.05), (.3, -.16))): at('spread-afternoon2', VI.jellyglass(((.62, .3, .03), (.5, .02, .04))[k == 1], int(k == 1)), tab(x, y, 0, 0, 1.2), True, .036)
    at('spread-evening2', VI.pigeonpie(.1), tab(-.04, .03, 0, 0, 1.6), True, .2); at('spread-evening2', VI.jelliedeels(), tab(.35, -.05, 0, 0, 1.25), True, .15); at('spread-evening2', VI.soupplate(w), tab(-.4, -.04, 0, 0, 1.15), True, .135)
    at('spread-night2', VI.tub(w), tab(-.12, .02), None, 0, TUB); VI.LIGHT = PV.LIGHT = 1.; return out
W = RB.R.WORK; f = W + '/scene.blend'; alb = cv2.imread(W + '/alb-loose.png', cv2.IMREAD_UNCHANGED); N = alb.shape[0]
bpy.ops.wm.open_mainfile(filepath=f); SCENE = bpy.context.scene; LOOSE = json.loads(SCENE['loose']); charts = []
def drawn(objs, pad=0):
    im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im)
    for o in objs:
        lay = o.data.uv_layers['atlas'].data
        for p in o.data.polygons: dr.polygon([(lay[l].uv[0] * N, (1 - lay[l].uv[1]) * N) for l in p.loop_indices], fill=255, outline=255)
    a = np.array(im) > 0; return cv2.dilate(a.astype(np.uint8), np.ones((2 * pad + 1,) * 2, np.uint8)) > 0 if pad else a
bpy.context.view_layer.update(); WHAT = made(); bpy.context.view_layer.update(); ALL = []; LESS = (('rim', 1.8), ('turned-rim', 1.8), ('turned-syllabub', 1.4), ('turned-eelcut', 1.3), ('turned-pastryleaf', 1.3), ('turned-pot', .5), ('pot', .5), ('turned-cakestand', .9), ('turned-dish', .7), ('turned-rack', .5), ('turned-piedish', .5), ('turned-soupplate', .6), ('turned-eelcrock', .6), ('turned-jellyglass', .4), ('tube-rack', .5), ('turned-pcrust', .8)); SMALL = ('turned-almond', 'turned-parsley', 'turned-eelfin', 'turned-fleck', 'turned-eeleye', 'tube-claw', 'turned-currant')
for key, zones in WHAT.items():
    o = bpy.data.objects['loose_' + key]; names = [m.name for m in o.data.materials]; bm = bmesh.new(); bm.from_mesh(o.data); dead = set()
    for _, c, r, stuffs in zones:
        d = {g for g in bm.faces if (c and (o.matrix_world @ g.calc_center_median() - c).xy.length < r) or names[g.material_index].split('.')[0] in stuffs}; print(key, c and [round(v, 3) for v in c], len(d)); assert d; dead |= d
    # the whole dish goes, not only what lay in it: what the old things hid of it was never kept (seen_only), and would show as holes
    bmesh.ops.delete(bm, geom=list(dead), context='FACES'); bm.to_mesh(o.data); bm.free()
def close_up():
    """what stays on the map is moved together, so that the empty part is in one piece: the baked pixels go with their charts, and nothing is baked for it"""
    global alb
    on = drawn(RB._loose_objs()).astype(np.uint8); n_, lab, st, _ = cv2.connectedComponentsWithStats(on, connectivity=4)
    from scipy import ndimage as ND
    iy, ix = ND.distance_transform_edt(lab == 0, return_distances=False, return_indices=True); near = lab[iy, ix]; del iy, ix; up = list(range(n_)); objs = RB._loose_objs(); of = {}      # which piece a face's corners are on; pieces that one face joins are one
    def root(c):
        while up[c] != c: up[c] = up[up[c]]; c = up[c]
        return c
    for o in objs:
        uv = np.zeros(len(o.data.loops) * 2); o.data.uv_layers['atlas'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); at = near[np.clip((( 1 - uv[:, 1]) * N).round().astype(int), 0, N - 1), np.clip((uv[:, 0] * N).round().astype(int), 0, N - 1)]; of[o.name] = at
        for q in o.data.polygons:
            a = root(int(at[q.loop_start]))
            for l in q.loop_indices[1:]: up[root(int(at[l]))] = a
    table_ = np.array([root(c) if c else 0 for c in range(n_)]); u_, inv = np.unique(table_, return_inverse=True); lab = inv[lab].astype(np.int32); of = {k: inv[v] for k, v in of.items()}; n_ = len(u_); st = np.zeros((n_, 5), int)
    for c, sl in enumerate(ND.find_objects(lab), 1): st[c] = (sl[1].start, sl[0].start, sl[1].stop - sl[1].start, sl[0].stop - sl[0].start, 1)
    g = 2; print('pieces', n_, 'boxes', round(float((st[1:, 2] * st[1:, 3]).sum() / N ** 2), 2), 'filled', round(float(on.mean()), 2), 'under 12 px', int((np.minimum(st[1:, 2], st[1:, 3]) < 12).sum()), 'largest', sorted(((int(a[2]), int(a[3]), round(float(a[4] / (a[2] * a[3])), 2)) for a in st[1:]), key=lambda v: -v[0] * v[1])[:14]); n = N // g; free = np.ones((n, n), np.uint8); sh = np.zeros((n_, 2), int); DX = np.zeros((N, N), np.float32); DY = np.zeros((N, N), np.float32); own = np.zeros((N, N), np.uint8)
    for c in sorted(range(1, n_), key=lambda c: -(max(st[c][2], st[c][3]) * 1000 + min(st[c][2], st[c][3]))):
        x, y, w, h = st[c][:4]; a, b = int(math.ceil((w + 5) / g)), int(math.ceil((h + 5) / g)); S = cv2.integral(free); box = S[b:, a:] - S[:-b, a:] - S[b:, :-a] + S[:-b, :-a] == a * b
        if not box.any(): return False
        r_, c_ = np.unravel_index(np.argmax(box), box.shape); free[r_:r_ + b, c_:c_ + a] = 0; X, Y = c_ * g + 2, r_ * g + 2; sh[c] = X - x, Y - y; p = 3; x0, y0, x1, y1 = max(x - p, 0), max(y - p, 0), min(x + w + p, N), min(y + h + p, N); m = cv2.dilate((lab[y0:y1, x0:x1] == c).astype(np.uint8), np.ones((2 * p + 1,) * 2, np.uint8)); yy, xx = np.nonzero(m); yy, xx = yy + y0 + sh[c][1], xx + x0 + sh[c][0]; k = (yy >= 0) & (xx >= 0) & (yy < N) & (xx < N); yy, xx = yy[k], xx[k]; mine = lab[np.clip(yy - sh[c][1], 0, N - 1), np.clip(xx - sh[c][0], 0, N - 1)] == c; k = mine | (own[yy, xx] == 0); DX[yy[k], xx[k]] = sh[c][0]; DY[yy[k], xx[k]] = sh[c][1]; own[yy[k], xx[k]] = 1
    for o in objs:
        uv = np.zeros(len(o.data.loops) * 2); L_ = o.data.uv_layers['atlas'].data; L_.foreach_get('uv', uv); uv = uv.reshape(-1, 2); d = sh[of[o.name]] / N; uv[:, 0] += d[:, 0]; uv[:, 1] -= d[:, 1]; L_.foreach_set('uv', uv.ravel())
    def moved(im): n = im.shape[0]; k = n / N; a = cv2.resize(DX, (n, n), interpolation=cv2.INTER_NEAREST) * k; b = cv2.resize(DY, (n, n), interpolation=cv2.INTER_NEAREST) * k; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); return cv2.remap(im.astype(np.float32) if im.dtype == np.float16 else im, xx - a, yy - b, cv2.INTER_NEAREST if n == N else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(im.dtype)
    alb = moved(alb)
    for src in tuple(RB.R.SOURCES) + (('sun',) if ROOM == 'kitchen' else ()): p = W + '/lm-loose-%s.npy' % src; np.save(p, moved(np.load(p)))
    print('moved together:', n_ - 1, 'pieces'); return True
print('closed up' if close_up() else 'would not close up; left as it was')
FREE = ~drawn(RB._loose_objs(), 5); print('%.0f%% of the map is empty' % (100 * FREE.mean()))
for key, zones in WHAT.items():
    parts = [q for v, *_ in zones for q in v]; bpy.ops.object.select_all(action='DESELECT')
    for q in parts:
        q.select_set(True); bpy.context.view_layer.objects.active = q
        for v in ('UVMap', 'atlas'):
            if v not in q.data.uv_layers: q.data.uv_layers.new(name=v)
    bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); ALL.append((key, parts))
for key, parts in ALL:
    for q in parts:                                                                         # each part in its own few pieces
        me = q.data; n_ = len(me.polygons); C_ = np.array([v.co for v in me.vertices]); ax = np.linalg.svd(C_ - C_.mean(0), full_matrices=False)[2]; flat = '-cut' in q.name; foot = q.name.startswith('turned-trotter'); scrap = q.name.startswith(SMALL); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); D = [Vector(s * ax[1] + t * ax[2]).normalized() for s, t in ((1, 0), (0, 1), (-1, 0), (0, -1))] if foot and n_ > 700 else [Vector(ax[2]), -Vector(ax[2])] if foot else [Vector((0, 0, 1)), Vector((0, 0, -1))] if scrap or q.name.startswith(('tube', 'turned-pcrust', 'turned-eeljelly', 'turned-mockturtle', 'turned-dish', 'turned-cakestand')) else [Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        ring = {g.index: {h.index for v in g.verts for h in v.link_faces} for g in bm.faces}; NR = {g.index: g.normal.copy() for g in bm.faces}
        for _ in range(0 if scrap or len(D) < 3 else 12): NR = {i: sum((NR[h] for h in ring[i]), Vector()).normalized() for i in NR}      # the way a face's neighbourhood faces: a crease doesn't get a piece of its own
        low = -.35 if len(D) == 2 and not foot and not scrap and not q.name.startswith('tube') else 0; lab = {i: 0 if flat else (int(v.z <= low) if low else max(range(len(D)), key=lambda k: v.dot(D[k]))) for i, v in NR.items()}; side = {g.index: {h.index for e in g.edges for h in e.link_faces} - {g.index} for g in bm.faces}
        if q.name.startswith(('tube-eel', 'tube-celery')): scrap = True; lab = {i: l + 10 * (i // 96) for i, l in lab.items()}      # a long winding thing in lengths: whole, its box would be mostly air
        if n_ > 60 and ('rim' in q.name and not q.name.startswith('tube')): scrap = True; mid = C_.mean(0); lab = {g_.index: 10 * int((math.atan2(*(g_.calc_center_median() - Vector(mid)).xy) + math.pi) / (2 * math.pi) * 7.999) + (g_.normal.z > 0) for g_ in bm.faces}      # a rim in eighths
        for _ in range(0 if scrap else 14): lab = {i: max(set(L := [lab[h] for h in ring[i]]), key=lambda k: (L.count(k), k == lab[i])) for i in lab}
        for _ in range(4):
            left = set(lab); P_ = []
            while left:
                i = left.pop(); st = [i]; P = [i]
                while st:
                    for h in side[st.pop()]:
                        if h in left and lab[h] == lab[i]: left.discard(h); st.append(h); P.append(h)
                P_.append(P)
            hit = 0
            for P in P_:
                if not scrap and len(P) < min(40, n_ // 16): near = [lab[h] for i in P for h in side[i] if h not in set(P)]; hit += bool(near); near and [lab.__setitem__(i, max(set(near), key=near.count)) for i in P]
            if not hit: break
        if len(P_) == 1 and not flat and not any(len(e.link_faces) < 2 for e in bm.edges): P_ = [[i for i in P_[0] if bm.faces[i].normal.z > 0], [i for i in P_[0] if bm.faces[i].normal.z <= 0]]      # a closed thing in one piece can't be laid flat
        of = {i: j for j, P in enumerate(P_) for i in P}
        for e in bm.edges: e.seam = len(e.link_faces) < 2 or of[e.link_faces[0].index] != of[e.link_faces[1].index]
        FN = np.array([v[:] for v in NR.values()]); bm.to_mesh(me); bm.free(); me.transform(Matrix.Scale(64, 4)); me.uv_layers.active = me.uv_layers['atlas']; bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active = q; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.); bpy.ops.object.mode_set(mode='OBJECT'); me.transform(Matrix.Scale(1 / 64, 4)); lay = me.uv_layers['atlas'].data
        for P in P_:
            L = [l for i in P for l in me.polygons[i].loop_indices]; U = np.array([lay[l].uv[:] for l in L]); a = sum(me.polygons[i].area for i in P); ua = c = 0
            for i in P: m = me.polygons[i].loop_total; pt = U[c:c + m]; c += m; ua += abs(np.dot(pt[:, 0], np.roll(pt[:, 1], 1)) - np.dot(pt[:, 1], np.roll(pt[:, 0], 1))) / 2
            vi = np.array([me.loops[l].vertex_index for l in L]); o_ = np.argsort(vi, kind='stable'); torn = np.mean(np.abs(np.diff(U[o_], axis=0)).max(1)[np.diff(vi[o_]) == 0] > 1e-5) if len(P) > 1 else 0      # corners that should be one point and are not
            if torn > .3 or ua > 1.25 * np.prod(np.ptp(U, axis=0)):                                        # it gave up on this one, or folded it over itself: seen flat, from the side it faces
                v = Vector(FN[P].mean(0)).normalized() if np.linalg.norm(FN[P].mean(0)) > 1e-4 else Vector((0, 0, 1)); e1 = v.orthogonal().normalized(); e2 = v.cross(e1); U = np.array([(me.vertices[me.loops[l].vertex_index].co.dot(e1), me.vertices[me.loops[l].vertex_index].co.dot(e2)) for l in L]); flatly = globals().get('flatly', 0) + 1; ua = c = 0
                for i in P: m = me.polygons[i].loop_total; pt = U[c:c + m]; c += m; ua += abs(np.dot(pt[:, 0], np.roll(pt[:, 1], 1)) - np.dot(pt[:, 1], np.roll(pt[:, 0], 1))) / 2
            U = (U - U.mean(0)) * math.sqrt(a / max(ua, 1e-12)); th = min(np.linspace(0, math.pi, 90), key=lambda t: np.ptp(U @ np.array([math.sin(t), math.cos(t)]))); U = U @ np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]]); charts.append((q, L, (U - U.min(0)) * next((k for n, k in LESS if q.name.startswith(n)), 1.)))
    print(key, len(charts), 'pieces so far;', globals().get('flatly', 0), 'seen flat')
def lay_out(den):                                                                           # biggest first, each in the first empty place that holds its box, looked for on a grid of 4 pixels
    g = 4; n = N // g; free = cv2.erode(FREE.astype(np.uint8), np.ones((3, 3), np.uint8))[::g, ::g][:n, :n].copy(); free = np.minimum(free, cv2.resize(FREE.astype(np.uint8), (n, n), interpolation=cv2.INTER_AREA)); free[:2] = free[-2:] = 0; free[:, :2] = free[:, -2:] = 0; out = {}
    for c in sorted(range(len(charts)), key=lambda c: -np.prod(np.ptp(charts[c][2], axis=0))):
        w, h = np.ptp(charts[c][2], axis=0) * den; hit = None
        for turn in (0, 1):
            a, b = (w, h) if not turn else (h, w); a, b = int(math.ceil((a + 10) / g)), int(math.ceil((b + 10) / g)); S = cv2.integral(free); box = S[b:, a:] - S[:-b, a:] - S[b:, :-a] + S[:-b, :-a] == a * b
            if box.any(): y, x = np.unravel_index(np.argmax(box), box.shape); hit = (x * g + 5, y * g + 5, turn); free[y:y + b, x:x + a] = 0; break
        if not hit: return None
        out[c] = hit
    return out
lo, hi = 100, 2600
while hi - lo > 15: den = (lo + hi) // 2; lo, hi = (den, hi) if lay_out(den) else (lo, den)
den = lo; big = sorted(((round(float(np.prod(np.ptp(U, axis=0))) * 1e4), q.name) for q, L, U in charts), reverse=True); print('largest, in square cm of box:', big[:24], 'all', sum(b[0] for b in big)); put = lay_out(den); assert put, 'no room on the map'; print('laid out at', den, 'pixels a metre'); os.environ.get('PEC_DRY') and sys.exit()
for c, (q, L, U) in enumerate(charts):
    lay = q.data.uv_layers['atlas'].data; x, y, turn = put[c]; V = U * den
    if turn: V = np.stack([V[:, 1], V[:, 0].max() - V[:, 0]], 1)
    for l, (u, v) in zip(L, V): lay[l].uv = ((x + u) / N, 1 - (y + V[:, 1].max() - v) / N)
for key, parts in ALL:
    o = bpy.data.objects['loose_' + key]; before = len(o.data.polygons); bpy.ops.object.select_all(action='DESELECT'); o.hide_render = False; o.hide_set(False); [q.select_set(True) for q in parts]; o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    for m in o.data.materials:
        nt = m.node_tree
        if 'BAKE' not in nt.nodes: u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; n = nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; nt.links.new(u.outputs['UV'], n.inputs['Vector'])
    V_ = np.array([o.matrix_world @ v.co for v in o.data.vertices]); LOOSE[key]['box'] = [round(float(f_(V_[:, i])), 3) for i in range(3) for f_ in (np.min, np.max)]; print(key, LOOSE[key]['box'], before, '->', len(o.data.polygons), 'faces')
SCENE['loose'] = json.dumps(LOOSE)
MASK = (drawn([bpy.data.objects['loose_' + k] for k in WHAT]) * 255).astype(np.uint8); RB.show_loose(); bpy.ops.wm.save_as_mainfile(filepath=f); real = RB._loose_objs; calls = [0]
def first(): calls[0] += 1; return [q_ for q_ in real() if q_.name[6:] in WHAT] if calls[0] == 1 else real()
RB._loose_objs = first
def take(old, new): n = new.shape[0]; assert old.shape == new.shape; k = cv2.dilate(cv2.resize(MASK, (n, n), interpolation=cv2.INTER_AREA), np.ones((5, 5), np.uint8)) > 0; out = old.copy(); out[k] = new[k]; return out
g_ = RB.R.GROUPS; RB.R.GROUPS = {}; RB.albedo(); RB.R.GROUPS = g_; cv2.imwrite(W + '/alb-loose.png', take(alb, cv2.imread(W + '/alb-loose.png', cv2.IMREAD_UNCHANGED)))
for src in tuple(RB.R.SOURCES) + (('sun',) if ROOM == 'kitchen' else ()):
    p = W + '/lm-loose-%s.npy' % src; old = np.load(p); calls[0] = 0
    if src == 'sun':                                                                        # as tools/room_sun.py does it
        sys.argv = ['room_sun.py', 'kitchen']; import room_sun as RS; was = RB.opened
        def with_sun(): s = was(); RS.add_sun(40., 15., 1.); return s
        RB.opened = with_sun
    RB.bake_light(src, 'loose'); np.save(p, take(old, np.load(p))); print('baked', src)
