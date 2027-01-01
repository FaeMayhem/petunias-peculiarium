"""The calf's head and the pig's face on the kitchen table, taken out and put back as tools/props_heads.py draws them (31 Dec 2026, Marie: "look like water balloons ... make them look proper"). tools/loose_smooth.py again, with three
differences: the old heads are cut out of their spreads and the new ones joined in; the border that held them is laid out afresh, the map growing no more; and both spreads are baked again whole, since the shadows round a new head are new.
    python3 tools/kitchen_heads.py            the kitchen; needs its saved scene, alb-loose.png and lm-loose-*.npy in the work folder
    PEC_ALB_PX=6912 PEC_LM_PX=1440 for the sun's bounce and the export afterwards"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.update(PEC_ALB_PX='6912', PEC_LM_PX='1440')
import numpy as np, bpy, bmesh, cv2, kitchen_bake as K, roombake as RB
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw
W = RB.R.WORK; f = W + '/scene.blend'; alb = cv2.imread(W + '/alb-loose.png', cv2.IMREAD_UNCHANGED); N = alb.shape[0]
tab = lambda x, y, z, a, k: Matrix.Translation((K.TX, K.TY, K.T0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(k, 4)      # where props_victorian.table() put it
WHAT = {'spread-midday2': ('calfskin', tab(-.06, 0, .0075, -.62, 1.08), lambda p: abs(p.y) > .074 and p.x < -.06, (1., 1.5, 1.)), 'spread-night2': ('pigglaze', tab(-.42, -.04, .009, -math.pi / 2 + 1.05, 1.15), lambda p: p.z > .092 and p.x < .01, (1., 1.4, 1.)),
        'spread-afternoon2': ('sponge', tab(0, 0, .107, -.5, 1.5), lambda p: False, (.8, 1., 1.2)), 'spread-evening2': ('pigeoncrust', tab(-.04, .03, 0, 0, 1.6), lambda p: False, (.3, .3, 1.))}
assert N == 3456; GROW = 1; OLD = 3072      # the map is an eighth bigger, what was there keeps its pixels (bottom left), and the new border is for these
bpy.ops.wm.open_mainfile(filepath=f); strips = [[0, OLD, N, N - OLD], [OLD, 0, N - OLD, OLD]]
import json, props_icefood, props_victorian as VI, props_medium as PM
NEW = {'spread-midday2': (VI.calfhead, ('calfskin', 'tonguepink'), 1.08), 'spread-night2': (VI.pigface, ('pigglaze', 'lemonrind'), 1.15)}; SCENE = bpy.context.scene; LOOSE = json.loads(SCENE['loose'])
for key, (make, old, k) in NEW.items():
    o = bpy.data.objects['loose_' + key]; M = WHAT[key][1]; gone = [i for i, m in enumerate(o.data.materials) if m and m.name in old]; bm = bmesh.new(); bm.from_mesh(o.data); dead = [g for g in bm.faces if g.material_index in gone]; print(key, 'taken out', len(dead)); assert dead
    bmesh.ops.delete(bm, geom=dead, context='FACES'); bm.to_mesh(o.data); bm.free()
    for i in gone: o.data.materials[i].name = 'gone-' + o.data.materials[i].name
    VI.LIGHT = .42; parts = make(); VI.LIGHT = 1.; bpy.context.view_layer.update()
    for q in parts: q.matrix_world = M @ q.matrix_world
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); o.hide_render = False; o.hide_set(False)
    for q in parts:
        q.select_set(True); bpy.context.view_layer.objects.active = q
        for v in ('UVMap', 'atlas'):
            if v not in q.data.uv_layers: q.data.uv_layers.new(name=v)
    bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.convert(target='MESH'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    for m in o.data.materials:
        nt = m.node_tree
        if 'BAKE' not in nt.nodes: u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; n = nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; nt.links.new(u.outputs['UV'], n.inputs['Vector'])
    V_ = np.array([o.matrix_world @ v.co for v in o.data.vertices]); LOOSE[key]['box'] = [round(float(f_(V_[:, i])), 3) for i in range(3) for f_ in (np.min, np.max)]; print(key, LOOSE[key]['box'], len(o.data.polygons), 'faces', [m.name for m in o.data.materials])
SCENE['loose'] = json.dumps(LOOSE)
charts = []
D = [Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
for key, (mat_, M, ear, wt) in WHAT.items():
    o = bpy.data.objects['loose_' + key]; me = o.data; NM = [m.name for m in me.materials]; small_ = {i: n for i, n in enumerate(NM) if n in ('calfeye', 'calfteeth', 'calfmeat', 'tonguepink', 'pigeye', 'pigteeth', 'pigmeat', 'lemonrind')}; mi = {NM.index(mat_)} | set(small_); I = M.inverted(); R3 = I.to_3x3(); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=list({v for g in bm.faces if g.material_index in mi for v in g.verts}), dist=2e-6); bm.to_mesh(me); bm.faces.ensure_lookup_table(); F = [g.index for g in bm.faces if g.material_index in mi]; S = set(F); lab = {}
    W0 = o.matrix_world; ring = {i: {h.index for v in bm.faces[i].verts for h in v.link_faces} & S for i in F}; side = {i: {h.index for e in bm.faces[i].edges for h in e.link_faces} & S - {i} for i in F}
    kind = {i: bm.faces[i].material_index for i in F}
    for i in F: g = bm.faces[i]; n = (R3 @ (W0.to_3x3() @ g.normal)).normalized(); p = I @ (W0 @ g.calc_center_median()); lab[i] = (10 if ear(p) else 0) + max(range(6), key=lambda k: n.dot(D[k]) * wt[k // 2])
    for i in F:
        if kind[i] in small_: n = (R3 @ (W0.to_3x3() @ bm.faces[i].normal)).normalized(); nm = small_[kind[i]]; lab[i] = 100 * (kind[i] + 1) + (0 if 'meat' in nm else 1 if (n.z if nm == 'tonguepink' else n.x if 'teeth' in nm or nm == 'lemonrind' else abs(n.y)) > 0 else 2)
    for _ in range(16):                                                                     # borders pulled smooth: each face goes with most of those round it
        new = {}
        for i in F: C = {}; [C.__setitem__(lab[h], C.get(lab[h], 0) + 1) for h in ring[i] if lab[h] // 10 == lab[i] // 10]; new[i] = max(C, key=lambda k: (C[k], k == lab[i]))
        lab = new
    for _ in range(4):                                                                      # connected pieces; scraps join a bigger neighbour
        left = set(F); parts = []
        while left:
            i = left.pop(); st = [i]; P = [i]
            while st:
                for k in side[st.pop()]:
                    if k in left and lab[k] == lab[i]: left.discard(k); st.append(k); P.append(k)
            parts.append(P)
        small = [P for P in parts if len(P) < 40 and kind[P[0]] not in small_]; hit = 0
        for P in small:
            near = [lab[k] for i in P for k in side[i] if k not in set(P)]
            if near: b = max(set(near), key=near.count); hit += 1; [lab.__setitem__(i, b) for i in P]
        if not hit: break
    of = {i: j for j, P in enumerate(parts) for i in P}
    for e in bm.edges: L = [h.index for h in e.link_faces if h.index in S]; e.seam = len(L) < 2 or of[L[0]] != of[L[1]]
    for g in bm.faces: g.select = g.index in S
    bm.to_mesh(me); bm.free(); me.uv_layers.active = me.uv_layers['atlas']; keep = {i: [me.uv_layers['atlas'].data[l].uv[:] for l in me.polygons[i].loop_indices] for i in range(len(me.polygons)) if i not in S}
    bpy.ops.object.select_all(action='DESELECT'); o.hide_render = False; o.hide_set(False); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.); bpy.ops.object.mode_set(mode='OBJECT'); lay = me.uv_layers['atlas'].data
    for i, V in keep.items(): [setattr(lay[l], 'uv', v) for l, v in zip(me.polygons[i].loop_indices, V)]
    for P in parts:
        L = [l for i in P for l in me.polygons[i].loop_indices]; U = np.array([lay[l].uv[:] for l in L]); a = sum(me.polygons[i].area for i in P); ua = c = 0
        for i in P: m = me.polygons[i].loop_total; pt = U[c:c + m]; c += m; ua += abs(np.dot(pt[:, 0], np.roll(pt[:, 1], 1)) - np.dot(pt[:, 1], np.roll(pt[:, 0], 1))) / 2
        U = (U - U.mean(0)) * math.sqrt(a / max(ua, 1e-12)); th = min(np.linspace(0, math.pi, 90), key=lambda q: np.ptp(U @ np.array([math.sin(q), math.cos(q)]))); U = U @ np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]]); charts.append((key, L, U - U.min(0)))
    print(key, len(F), 'faces in', len(parts), 'charts', sorted((len(P) for P in parts), reverse=True)[:9])
def lay_out(den):                                                                           # shelves of charts, tallest first, in the two strips; den = pixels a metre
    todo = sorted(range(len(charts)), key=lambda c: -np.ptp(charts[c][2][:, 1])); out = {}; gap = 10; tops = [y + 6 for x, y, w, h in strips]; rows = []
    for c in todo:
        w, h = np.ptp(charts[c][2], axis=0) * den; r = next((r for r in sorted(rows, key=lambda r: r[3]) if h <= r[3] and r[4] + w <= r[2]), None)
        if not r:
            s_ = next((k for k, (x, y, W_, H_) in enumerate(strips) if w <= W_ - 12 and tops[k] + h <= y + H_ - 6), None)
            if s_ is None: return None
            r = [strips[s_][0] + 6, tops[s_], strips[s_][2] - 12, h, 0]; rows.append(r); tops[s_] += h + gap
        out[c] = (r[0] + r[4], r[1]); r[4] += w + gap
    return out
den = next(d_ for d_ in range(1500, 100, -10) if lay_out(d_)); put = lay_out(den); print('laid out at', den, 'pixels a metre')
for c, (key, L, U) in enumerate(charts):
    lay = bpy.data.objects['loose_' + key].data.uv_layers['atlas'].data; x, y = put[c]
    for l, (u, v) in zip(L, U): lay[l].uv = ((x + u * den) / N, (y + v * den) / N)
mask = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(mask)
for key in NEW:
    me = bpy.data.objects['loose_' + key].data; lay = me.uv_layers['atlas'].data
    for p_ in me.polygons: dr.polygon([(lay[l].uv[0] * N, (1 - lay[l].uv[1]) * N) for l in p_.loop_indices], fill=255)
MASK = np.array(mask)
RB.show_loose(); bpy.ops.wm.save_as_mainfile(filepath=f); real = RB._loose_objs; calls = [0]
def first(): calls[0] += 1; return [q_ for q_ in real() if q_.name[6:] in WHAT] if calls[0] == 1 else real()
RB._loose_objs = first
def take(old, new):                                                                         # what was there, bottom left, and the border from the new bakes (the files are top row first)
    n = new.shape[0]; assert old.shape == new.shape; b = n * (N - OLD) // N; w = n * OLD // N; k = cv2.dilate(cv2.resize(MASK, (n, n), interpolation=cv2.INTER_AREA), np.ones((5, 5), np.uint8)) > 0; k[:b] = True; k[:, w:] = True; out = old.copy(); out[k] = new[k]; return out
g_ = RB.R.GROUPS; RB.R.GROUPS = {}; RB.albedo(); RB.R.GROUPS = g_; cv2.imwrite(W + '/alb-loose.png', take(alb, cv2.imread(W + '/alb-loose.png', cv2.IMREAD_UNCHANGED)))
for src in RB.R.SOURCES + ('sun',):
    p = W + '/lm-loose-%s.npy' % src; old = np.load(p); calls[0] = 0
    if src == 'sun':                                                                        # as tools/room_sun.py does it
        sys.argv = ['room_sun.py', 'kitchen']; import room_sun as RS; was = RB.opened
        def with_sun(): s = was(); RS.add_sun(40., 15., 1.); return s
        RB.opened = with_sun
    RB.bake_light(src, 'loose'); np.save(p, take(old, np.load(p))); print('baked', src)
RB._loose_objs = real; print('now: python3 tools/room_sun.py kitchen bounce; python3 tools/kitchen_bake.py export')
