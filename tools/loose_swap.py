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
if ROOM == 'kitchen': WHAT = {'spread-morning2': (lambda: VI.trotters(5), .103, T(K.TX, K.TY, K.T0, math.pi / 2) @ T(-.38, .03, 0, .4, 1.35))}      # key: the new parts; how far from their middle the old ones reach; where props_victorian put them
else: WHAT = {'slate-3': (VI.slatedish, .114, T(.53 - .36, K.FY - .27, .891) @ T(.13, -.04, 0, 0, 1.3))}
W = RB.R.WORK; f = W + '/scene.blend'; alb = cv2.imread(W + '/alb-loose.png', cv2.IMREAD_UNCHANGED); N = alb.shape[0]
bpy.ops.wm.open_mainfile(filepath=f); SCENE = bpy.context.scene; LOOSE = json.loads(SCENE['loose']); charts = []
def drawn(objs, pad=0):
    im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im)
    for o in objs:
        lay = o.data.uv_layers['atlas'].data
        for p in o.data.polygons: dr.polygon([(lay[l].uv[0] * N, (1 - lay[l].uv[1]) * N) for l in p.loop_indices], fill=255, outline=255)
    a = np.array(im) > 0; return cv2.dilate(a.astype(np.uint8), np.ones((2 * pad + 1,) * 2, np.uint8)) > 0 if pad else a
for key, (make, old, M) in WHAT.items():
    o = bpy.data.objects['loose_' + key]; I = M.inverted() @ o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); dead = [g for g in bm.faces if (I @ g.calc_center_median()).xy.length < old]
    # the whole dish, not only what lay in it: what the old things hid of it was never kept (seen_only), and would show as holes
    c = sum((o.matrix_world @ g.calc_center_median() for g in dead), Vector()) / len(dead); print(key, 'taken out', len(dead), 'about', [round(v, 3) for v in c], 'new at', [round(v, 3) for v in M.translation])
    bmesh.ops.delete(bm, geom=dead, context='FACES'); bm.to_mesh(o.data); bm.free()
    for m in o.data.materials:
        if m.name.startswith('trotterskin'): m.name = 'gone-' + m.name
    FREE = ~drawn(RB._loose_objs(), 5); VI.LIGHT = .42; parts = make(); VI.LIGHT = 1.; bpy.context.view_layer.update(); before = len(o.data.polygons)
    bpy.ops.object.select_all(action='DESELECT')
    for q in parts:
        q.matrix_world = M @ q.matrix_world; q.select_set(True); bpy.context.view_layer.objects.active = q
        for v in ('UVMap', 'atlas'):
            if v not in q.data.uv_layers: q.data.uv_layers.new(name=v)
    bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for q in parts:                                                                         # each part in its own few pieces
        me = q.data; n_ = len(me.polygons); C_ = np.array([v.co for v in me.vertices]); ax = np.linalg.svd(C_ - C_.mean(0), full_matrices=False)[2]; flat = 'cut' in q.name; foot = q.name.startswith('turned-trotter'); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); D = [Vector(s * ax[1] + t * ax[2]).normalized() for s, t in ((1, 0), (0, 1), (-1, 0), (0, -1))] if foot and n_ > 700 else [Vector(ax[2]), -Vector(ax[2])] if foot else [Vector((0, 0, 1)), Vector((0, 0, -1))]
        lab = {g.index: 0 if flat else max(range(len(D)), key=lambda k: g.normal.dot(D[k])) for g in bm.faces}; ring = {g.index: {h.index for v in g.verts for h in v.link_faces} for g in bm.faces}; side = {g.index: {h.index for e in g.edges for h in e.link_faces} - {g.index} for g in bm.faces}
        for _ in range(14): lab = {i: max(set(L := [lab[h] for h in ring[i]]), key=lambda k: (L.count(k), k == lab[i])) for i in lab}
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
                if len(P) < min(40, n_ // 8): near = [lab[h] for i in P for h in side[i] if h not in set(P)]; hit += bool(near); near and [lab.__setitem__(i, max(set(near), key=near.count)) for i in P]
            if not hit: break
        of = {i: j for j, P in enumerate(P_) for i in P}
        for e in bm.edges: e.seam = len(e.link_faces) < 2 or of[e.link_faces[0].index] != of[e.link_faces[1].index]
        bm.to_mesh(me); bm.free(); me.uv_layers.active = me.uv_layers['atlas']; bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active = q; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.); bpy.ops.object.mode_set(mode='OBJECT'); lay = me.uv_layers['atlas'].data
        for P in P_:
            L = [l for i in P for l in me.polygons[i].loop_indices]; U = np.array([lay[l].uv[:] for l in L]); a = sum(me.polygons[i].area for i in P); ua = c = 0
            for i in P: m = me.polygons[i].loop_total; pt = U[c:c + m]; c += m; ua += abs(np.dot(pt[:, 0], np.roll(pt[:, 1], 1)) - np.dot(pt[:, 1], np.roll(pt[:, 0], 1))) / 2
            U = (U - U.mean(0)) * math.sqrt(a / max(ua, 1e-12)); th = min(np.linspace(0, math.pi, 90), key=lambda t: np.ptp(U @ np.array([math.sin(t), math.cos(t)]))); U = U @ np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]]); charts.append((q, L, U - U.min(0)))
    print(key, len(charts), 'pieces')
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
den = next((d for d in range(2600, 150, -25) if lay_out(d)), None); assert den, 'no room on the map'; put = lay_out(den); print('laid out at', den, 'pixels a metre;', '%.0f%% of the map was empty' % (100 * FREE.mean()))
for c, (q, L, U) in enumerate(charts):
    lay = q.data.uv_layers['atlas'].data; x, y, turn = put[c]; V = U * den
    if turn: V = np.stack([V[:, 1], V[:, 0].max() - V[:, 0]], 1)
    for l, (u, v) in zip(L, V): lay[l].uv = ((x + u) / N, 1 - (y + V[:, 1].max() - v) / N)
bpy.ops.object.select_all(action='DESELECT'); o.hide_render = False; o.hide_set(False); [q.select_set(True) for q in parts]; o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
for m in o.data.materials:
    nt = m.node_tree
    if 'BAKE' not in nt.nodes: u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; n = nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; nt.links.new(u.outputs['UV'], n.inputs['Vector'])
V_ = np.array([o.matrix_world @ v.co for v in o.data.vertices]); LOOSE[key]['box'] = [round(float(f_(V_[:, i])), 3) for i in range(3) for f_ in (np.min, np.max)]; SCENE['loose'] = json.dumps(LOOSE); print(key, LOOSE[key]['box'], before, '->', len(o.data.polygons), 'faces')
MASK = (drawn([o]) * 255).astype(np.uint8); RB.show_loose(); bpy.ops.wm.save_as_mainfile(filepath=f); real = RB._loose_objs; calls = [0]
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
