"""Petunia's skirt built the way the automatons' gowns are built (2 Jan 2027).

Marie, 2 Jan: the hung skirt "still looks completely unnatural ... look at how you would build the automatons' full bodies, or
even build them, and then compare". The receptionist's gown (props_automaton.py) is not simulated at all: her bodice is the
body's own surface, smoothed and pushed out a centimetre, and her skirt, sleeves and frills are surfaces written as shapes,
with folds that are drawn, small at the top and opening toward the hem. That is why they are smooth.

This does the same for Petunia, standing, on the body in the private dressed.blend:

  the foundation skirt   her own hips and thighs measured all round (the hollow between her thighs bridged), plus 12 mm; from the
                         fullest of the hip it falls as a gored skirt: a little flare in front, more at the sides, most behind,
                         over a rounded bustle. Folds are drawn: none over the stomach, soft and few in front, deeper behind.
  five flounces          round the sides and back, each sewn flat at its top (so nothing stands on the hips), opening into
                         gathers toward an even hem, each overlapping the next
  two edge frills        down the front edges of the flounces, covering their ends
  the bodice             the hung one, with its skirt (below the waist) laid close onto the new skirt

  python3 tools/petunia_gown_shell.py [blend]     -> /home/claude/scratch/gown-shell/tour-<view>.png, dressed-shell.blend
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLEND = next((a for a in sys.argv[1:] if a.endswith('.blend')), '/home/claude/scratch/dressed.blend')
OUT = '/home/claude/scratch/gown-shell'; os.makedirs(OUT, exist_ok=True)
CY = -.025                                   # the skirt's axis (costume_tour.SK_CY)
PI = math.pi
HEM = .022; HIP = .84; WAIST = .965
A0, A1 = -PI / 2 + .66, 3 * PI / 2 - .66     # the flounces' reach: all but 38 degrees either side of centre front
TOPS = [.945, .69, .525, .365, .205]          # (Marie, 2 Jan: the flounces go all the way up under the bodice; no line where they stop)          # where each flounce is sewn on; the first is under the bodice's skirt

def taut(r, angs):
    """one level's outline (radius by angle) pulled tight: the convex outline round it, as radii again"""
    P = np.stack([r * np.cos(angs), r * np.sin(angs)], 1); pts = sorted(map(tuple, P)); cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo = []
    for q in pts:
        while len(lo) > 1 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    up = []
    for q in reversed(pts):
        while len(up) > 1 and cr(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    H = np.array(lo[:-1] + up[:-1]); A = H; B = np.roll(H, -1, 0); out = r.copy()
    for k, a in enumerate(angs):
        d = np.array([math.cos(a), math.sin(a)]); e = B - A; den = d[0] * e[:, 1] - d[1] * e[:, 0]
        with np.errstate(divide='ignore', invalid='ignore'):
            t = (A[:, 0] * e[:, 1] - A[:, 1] * e[:, 0]) / den; u = (A[:, 0] * d[1] - A[:, 1] * d[0]) / den
        ok = (np.abs(den) > 1e-12) & (t > 0) & (u >= -1e-6) & (u <= 1 + 1e-6)
        if ok.any(): out[k] = max(out[k], t[ok].max())
    return out

def body_table():
    """her outside, measured from the skirt's axis: T[z][angle]. Below the hips each direction takes the fullest of her within
    20 degrees, so cloth bridges the hollow between her thighs"""
    ob = bpy.data.objects['body']; dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh()
    V = [ob.matrix_world @ v.co for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons if all(V[i].z < 1.1 and abs(V[i].x) < .24 for i in p.vertices)]
    bt = BVHTree.FromPolygons([tuple(v) for v in V], F); ev.to_mesh_clear()
    zs = np.linspace(0., 1.0, 101); angs = np.linspace(-PI, PI, 241)[:-1]; T = np.zeros((len(zs), len(angs)))
    for i, z in enumerate(zs):
        for k, a in enumerate(angs):
            d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((0, CY, z)); h = bt.ray_cast(c + d * .8, -d)
            T[i, k] = (h[0] - c).length if h[0] is not None else 0.
    n = len(angs); w = int(round(20 / 360 * n))
    M = np.max([np.roll(T, k, axis=1) for k in range(-w, w + 1)], axis=0)
    for i, z in enumerate(zs):
        if z > .86: M[i] = T[i]
        elif z > .80: f = (z - .80) / .06; M[i] = T[i] * f + M[i] * (1 - f)
    # Marie, 2 Jan: "why does it take a dip between the legs?" Taking the fullest within 20 degrees still left a shallow hollow
    # at centre front and the skirt followed it to the hem. Cloth held round her spans straight across from thigh to thigh: at
    # each height it takes the outline a string pulled tight round her would take, so no hollow can be left anywhere
    for i in range(len(zs)):
        if zs[i] < .93: M[i] = taut(M[i], angs)
    for _ in range(3): M = (np.roll(M, 1, 1) + 2 * M + np.roll(M, -1, 1)) / 4
    M[1:-1] = (M[:-2] + 2 * M[1:-1] + M[2:]) / 4
    return zs, angs, M

class Skirt:
    def __init__(self):
        self.zs, self.angs, self.T = body_table(); i0, i1 = int(78), int(91)
        self.hip = taut(self.T[i0:i1].max(axis=0), self.angs) + .012
    def body(self, a, z):
        a = (a + PI) % (2 * PI) - PI; fa = (a + PI) / (2 * PI) * len(self.angs); k = int(fa) % len(self.angs); u = fa - int(fa)
        fz = min(max(z, 0), 1) * 100; i = min(99, int(fz)); v = fz - i; T = self.T; k2 = (k + 1) % len(self.angs)
        return (T[i, k] * (1 - u) + T[i, k2] * u) * (1 - v) + (T[i + 1, k] * (1 - u) + T[i + 1, k2] * u) * v
    def hip_at(self, a):
        a = (a + PI) % (2 * PI) - PI; fa = (a + PI) / (2 * PI) * len(self.angs); k = int(fa) % len(self.angs); u = fa - int(fa)
        return self.hip[k] * (1 - u) + self.hip[(k + 1) % len(self.angs)] * u
    def plain(self, a, z):
        """the foundation skirt without its folds"""
        front = max(0., -math.sin(a)); back = max(0., math.sin(a))
        top = self.body(a, z) + .012
        tt = max(0., (HIP - z) / (HIP - HEM))
        flare = .075 + (.05 - .075) * front ** 1.5 + (.24 - .075) * back ** 1.5
        low = self.hip_at(a) - .004 + flare * tt ** 1.15
        low += .085 * back ** 2 * math.exp(-((z - .79) / .12) ** 2) * min(1, max(0, (.93 - z) / .08))      # the bustle pad, rounded
        w = min(1, max(0, (.885 - z) / .085)); w = w * w * (3 - 2 * w)      # it follows her down to the fullest of her hip, and only then falls
        return max(top, top * (1 - w) + max(top, low) * w)
    def r(self, a, z):
        front = max(0., -math.sin(a)); back = max(0., math.sin(a)); side = 1 - front - back
        tt = max(0., (HIP - .06 - z) / (HIP - HEM)); flat = min(1, abs((a + PI / 2 + PI) % (2 * PI) - PI) / .5)      # no fold at all down the middle of the front
        amp = (.004 * front * flat ** 2 + .009 * side + .02 * back) * tt ** 1.25
        fold = math.sin(21 * a + 1.4 * math.sin(3 * a + .6) + .7 * math.sin(7 * a)) + .35 * math.sin(47 * a + 2 * math.sin(5 * a))
        return self.plain(a, z) + amp * fold
    def p(self, a, z, off=0.):
        r = self.r(a, z) + off; return Vector((r * math.cos(a), CY + r * math.sin(a), z))

def grid(name, nu, nv, fn, m, cyclic=False, thick=.0012, sub=1):
    V = [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + (0 if cyclic else 1))]; W = nu + (0 if cyclic else 1)
    F = [(j * W + i, j * W + (i + 1) % W, (j + 1) * W + (i + 1) % W, (j + 1) * W + i) for j in range(nv) for i in range(nu if cyclic else nu)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if thick: s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = thick; s.offset = 0
    if sub: o.modifiers.new('ss', 'SUBSURF').levels = sub; o.modifiers['ss'].render_levels = sub
    return o

def hem_z(a):
    """the bodice's lower edge: a point in front, higher over the hips, a shorter point behind over the bustle"""
    front = max(0., -math.sin(a)); back = max(0., math.sin(a)); return .842 - .06 * front ** 4 - .03 * back ** 5

def beads(name, pts, r, m, squash=(1, 1, 1)):
    bm = bmesh.new()
    for p in pts:
        g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)['verts']
        for v in g: v.co = Vector((v.co.x * squash[0], v.co.y * squash[1], v.co.z * squash[2])) + Vector(p)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for q in me.polygons: q.use_smooth = True
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def bodice(S):
    """bodice, sleeves, collar, plastron and cuffs, made as the automaton's are: the body's own surface smoothed and pushed out,
    and everything else written as a shape and seated on it. Nothing is simulated."""
    M = bpy.data.materials; crepe, black, lace, jet = M['crepe'], M['blackcrepe'], M['lace'], M['jet']
    for n in ('cuirass', 'plastron', 'jet', 'chemisette', 'collar_frill', 'collar_jet', 'flounce_L', 'flounce_R', 'lace_L', 'lace_R'):
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
    body = bpy.data.objects['body']; rig = bpy.data.objects['body-rig']; dg = bpy.context.evaluated_depsgraph_get()
    J = lambda n: rig.matrix_world @ rig.pose.bones[n].head
    me = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(body.matrix_world)
    gn = {g.index: g.name for g in body.vertex_groups}; nv = len(me.vertices); aw = np.zeros(nv); lw = np.zeros(nv)
    for v in me.vertices:
        for g in v.groups:
            n = gn[g.group]
            if n.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')): aw[v.index] += g.weight
            if n.startswith(('wrist', 'finger', 'metacarpal')): lw[v.index] += g.weight
    zn = J('neck01').z; V0 = [v.co.copy() for v in me.vertices]
    # her whole outside for seating things on (collar on her neck), and her trunk alone for the line of the bust
    bt_all = BVHTree.FromPolygons([tuple(v) for v in V0], [tuple(q.vertices) for q in me.polygons])
    trunk = [tuple(q.vertices) for q in me.polygons if max(aw[i] for i in q.vertices) < .3]
    bt_tr = BVHTree.FromPolygons([tuple(v) for v in V0], trunk)
    angs = np.linspace(-PI, PI, 181)[:-1]; bz = np.linspace(1.04, 1.36, 33); BT = np.zeros((len(bz), len(angs)))
    for i, z in enumerate(bz):
        for k, a in enumerate(angs):
            d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((0, CY, z)); h = bt_tr.ray_cast(c + d * .6, -d); BT[i, k] = (h[0] - c).length if h[0] is not None else 0.
        BT[i] = taut(BT[i], angs)                       # a corset gives one low, full curve: the line a tape drawn tight round her would take
    def bust_r(a, z):
        fa = ((a + PI) % (2 * PI)) / (2 * PI) * len(angs); k = int(fa) % len(angs); u = fa - int(fa); fz = (min(max(z, bz[0]), bz[-1]) - bz[0]) / (bz[1] - bz[0]); i = min(len(bz) - 2, int(fz)); w = fz - i
        return (BT[i, k] * (1 - u) + BT[i, (k + 1) % len(angs)] * u) * (1 - w) + (BT[i + 1, k] * (1 - u) + BT[i + 1, (k + 1) % len(angs)] * u) * w
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    def keep(f):
        c = f.calc_center_median(); a_ = sum(aw[v.index] for v in f.verts) / len(f.verts); l_ = sum(lw[v.index] for v in f.verts) / len(f.verts)
        if a_ > .3: return l_ < .3                                                    # a sleeve, to the wrist
        return hem_z(math.atan2(c.y - CY, c.x)) - .012 < c.z < zn + .022
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.verts.ensure_lookup_table()
    idx = [v.index for v in bm.verts]                                               # (indices are renumbered; carry the weights over by position order)
    lay = bm.verts.layers.deform.verify(); gi = {n: i for i, n in gn.items()}
    def armw(v): return sum(w for g, w in v[lay].items() if gn[g].startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')))
    AW = {v: armw(v) for v in bm.verts}
    # (smoothing draws a thin limb in on itself: twelve rounds put the sleeves inside her elbows and her skin showed through.
    # The trunk takes twelve; the sleeves two)
    for it in range(12): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary and (it < 2 or AW[v] < .3)], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update(); sh = {q: J('upperarm01.' + q) for q in 'LR'}
    for v in bm.verts:
        a_ = AW[v]; q = 'L' if v.co.x > 0 else 'R'
        puff = .007 * math.exp(-(((v.co - sh[q]).length) / .075) ** 2) * min(1, a_ * 2)          # a little fullness at the sleeve head
        v.co += v.normal * (.0105 + puff)
        if a_ > .3: continue
        a = math.atan2(v.co.y - CY, v.co.x); r0 = math.hypot(v.co.x, v.co.y - CY); z = v.co.z; r1 = r0
        if 1.06 < z < 1.34:                                                          # the bust: one curve, no hollow between, no points
            w = min(1, (z - 1.06) / .05) * min(1, (1.34 - z) / .05); fr = max(0., -math.sin(a)) ** .6
            r1 = r0 + max(0., bust_r(a, z) + .0095 - r0) * w * fr
        if z < 1.03:                                                                 # below the waist it lies on the skirt, clearing the flounces' sewn tops
            k = min(1, (1.03 - z) / .09); k = k * k * (3 - 2 * k); back = max(0., math.sin(a)); qq = min(1, max(0, (.97 - z) / .1))
            r1 = r0 * (1 - k) + (S.r(a, z) + .0065 + (.006 + .004 * back) * qq * qq * (3 - 2 * qq)) * k
        v.co.x = r1 * math.cos(a); v.co.y = CY + r1 * math.sin(a)
    bust = [v for v in bm.verts if AW[v] < .3 and 1.09 < v.co.z < 1.33 and v.co.y < CY - .02 and not v.is_boundary]      # and rounded once more: no points
    for _ in range(14): bmesh.ops.smooth_vert(bm, verts=bust, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    # last, a check that can't be skipped: no point of a garment may lie inside her or nearer than 5 mm to her skin (smoothing
    # the bust drew it in and her skin showed through in two crescents)
    fixed = 0
    for v in bm.verts:
        hit = bt_all.find_nearest(v.co)
        if hit[0] is None: continue
        if (v.co - hit[0]).dot(hit[1]) < .005: v.co = hit[0] + hit[1] * .0065; fixed += 1
    print('  bodice: %d points lifted clear of her skin' % fixed)
    for v in bm.verts:                                                               # the hem: a clean drawn line
        if v.is_boundary and AW[v] < .3 and v.co.z < .93:
            a = math.atan2(v.co.y - CY, v.co.x); z = hem_z(a); back = max(0., math.sin(a)); r = S.r(a, z) + .0125 + .004 * back
            v.co = Vector((r * math.cos(a), CY + r * math.sin(a), z))
    bm2 = bpy.data.meshes.new('bodice'); bm.to_mesh(bm2); bm.free()
    for q in bm2.polygons: q.use_smooth = True
    bm2.materials.clear(); bm2.materials.append(crepe); bo = bpy.data.objects.new('bodice', bm2); bpy.context.scene.collection.objects.link(bo)
    bo.modifiers.new('ss', 'SUBSURF').levels = 2; bo.modifiers['ss'].render_levels = 2
    out = [bo]
    # a corded edge along the hem
    out.append(grid('hem_cord', 240, 6, lambda u, v: (lambda a: (lambda c, d: c + d * (.0024 * math.cos(v * 2 * PI)) + Vector((0, 0, .0024 * math.sin(v * 2 * PI))))(
        (lambda z, back: Vector(((S.r(a, z) + .0135 + .004 * back) * math.cos(a), CY + (S.r(a, z) + .0135 + .004 * back) * math.sin(a), z)))(hem_z(a) - .001, max(0., math.sin(a))),
        Vector((math.cos(a), math.sin(a), 0))))(-PI / 2 + u * 2 * PI), crepe, cyclic=True, thick=0, sub=0))
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); em = bo.evaluated_get(dg).to_mesh()
    bt = BVHTree.FromPolygons([tuple(v.co) for v in em.vertices], [tuple(q.vertices) for q in em.polygons]); bo.evaluated_get(dg).to_mesh_clear()
    def on(x, z, d=.003):
        h = bt.ray_cast(Vector((x, -.7, z)), Vector((0, 1, 0))); return (h[0] + Vector((0, -d, 0))) if h[0] is not None else Vector((x, -.13, z))
    # the plastron: black, a long V from the collar to the waist, with a close row of jet buttons and jet along its edges
    z0, z1 = .995, zn - .004; half = lambda z: .010 + .058 * max(0., (z - z0) / (z1 - z0)) ** .85
    out.append(grid('plastron', 40, 90, lambda u, v: (lambda z: on((u - .5) * 2 * half(z), z, .0028))(z0 + (z1 - z0) * v), black, thick=0, sub=1))
    out.append(beads('buttons', [on(0, z, .0062) for z in np.linspace(z0 + .02, z1 - .03, 22)], .0046, jet, (1, .55, 1)))
    out.append(beads('jet_edge', [on(sd * (half(z) + .002), z, .0045) for sd in (-1, 1) for z in np.linspace(z0 + .006, z1 - .012, 44)], .0027, jet))
    # the collar: a boned stand that hugs her neck, a narrow pleated frill inside its top, a jet brooch at the throat
    n0, n1 = J('neck01'), J('head')
    def neck(a, z, d):
        t = (z - n0.z) / max(1e-6, n1.z - n0.z); c = Vector((n0.x + (n1.x - n0.x) * t, n0.y + (n1.y - n0.y) * t, z)); dr = Vector((math.cos(a), math.sin(a), 0)); h = bt_all.ray_cast(c + dr * .2, -dr)
        return c + dr * (((h[0] - c).length if h[0] is not None and (h[0] - c).length < .09 else .055) + d)
    c0, c1 = zn - .022, zn + .04
    out.append(grid('collar', 96, 12, lambda u, v: neck(u * 2 * PI, c0 + (c1 - c0) * v, .0042 + .015 * (1 - v) ** 2), black, cyclic=True, thick=.0016, sub=1))
    out.append(grid('collar_frill', 288, 3, lambda u, v: neck(u * 2 * PI, c1 - .002 + .009 * v, .0036 + .0016 * v + .0019 * math.sin(u * 2 * PI * 48) * (.4 + .6 * v)), black, cyclic=True, thick=.0007, sub=0))
    out.append(beads('brooch', [neck(-PI / 2, zn + .012, .0075)], .011, jet, (1, .4, 1.25)))
    # her cuffs: each sleeve ends in a deep flounce, gathered on at a band, with black lace inside it
    for sd in 'LR':
        wr, el = J('wrist.' + sd), J('lowerarm01.' + sd); d = (wr - el).normalized(); w_ = Vector((0, 1, 0)).cross(d).normalized(); n_ = d.cross(w_); st = wr - d * .105
        def cuff(u, v, L=.165, r0=.045, r1=.082, ph=0., amp=.16):
            a = u * 2 * PI; g = math.sin(7 * a + 1.3 * math.sin(2 * a + ph) + ph) + .4 * math.sin(17 * a + ph * 2)
            r = r0 + (r1 - r0) * v ** 1.35; r *= 1 + amp * v ** 1.1 * g * .5
            p = st + d * (L * v) + (w_ * math.cos(a) + n_ * math.sin(a)) * r
            return p + Vector((0, 0, -.03 * v * v)) - Vector((d.x, d.y, 0)) * (.02 * v * v) + Vector(((1 if sd == 'L' else -1) * .022 * v * v, 0, 0))                   # it hangs: the free edge drops toward the floor
        out.append(grid('flounce_' + sd, 160, 18, lambda u, v: cuff(u, v, ph=1. if sd == 'L' else 2.3), crepe, cyclic=True, thick=.0011))
        out.append(grid('lace_' + sd, 160, 14, lambda u, v: cuff(u, v, L=.185, r0=.042, r1=.072, ph=3. if sd == 'L' else .4, amp=.2), lace, cyclic=True, thick=0, sub=1))
        out.append(grid('cuff_band_' + sd, 48, 4, lambda u, v: st + d * (-.006 + .014 * v) + (w_ * math.cos(u * 2 * PI) + n_ * math.sin(u * 2 * PI)) * (.0465 + .002 * math.sin(v * PI)), crepe, cyclic=True, thick=.0012, sub=1))
    # the bow was tied against the old skirt: move it to sit on the new one
    bw = [o for o in bpy.data.objects if o.name.startswith('bow_')]
    if bw:
        kn = bpy.data.objects.get('bow_knot') or bw[0]; c = sum((kn.matrix_world @ v.co for v in kn.data.vertices), Vector()) / len(kn.data.vertices)
        tgt = S.p(PI / 2, c.z, .03); dy = tgt.y - c.y
        for o in bw: o.matrix_world.translation.y += dy
        print('  bow moved %.1f cm' % (dy * 100))
        # its tails hung in the shape of the old skirt and stood off this one: new tails, lying down the back of the skirt
        for o in [o for o in bw if o.name.startswith('bow_tail')]: bpy.data.objects.remove(o, do_unlink=True)
        zk = c.z - .015
        for k, (a_off, L, wd, m_) in enumerate(((-.16, .40, .075, M['copper']), (.17, .44, .075, M['copper']), (.0, .33, .085, crepe))):
            def tail(u, v, a_off=a_off, L=L, wd=wd, k=k):
                z = zk - L * v; r_mid = S.plain(PI / 2, z); a = PI / 2 + a_off * (.25 + .75 * v) + (u - .5) * wd / r_mid * (1 + .15 * v)
                return S.p(a, z - .018 * abs(u - .5) * 2 * (v > .97), .046 + .004 * k + .004 * math.sin(u * PI) + .003 * math.sin(v * 9 + k))
            out.append(grid('bow_tail_%d' % k, 10, 40, tail, m_, thick=.001))
    return out

def build():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    for o in list(bpy.data.objects):
        if o.name.startswith(('skirt', 'tier', 'pet', 'vent_ruffle', 'hem_piping', 'floorcol', 'legs_form', 'floor')): bpy.data.objects.remove(o, do_unlink=True)
    M = bpy.data.materials; crepe, tier = M['crepe'], M['tier']
    S = Skirt(); made = []
    made.append(grid('skirt', 360, 110, lambda u, v: S.p(-PI / 2 + u * 2 * PI, WAIST - (WAIST - HEM) * v), crepe, cyclic=True))
    # the flounces, bottom one first in the list only for naming: each sewn flat, opening into gathers, hem even
    for n, zt in enumerate(TOPS):
        zb = (TOPS[n + 1] - .04) if n < 4 else HEM + .004; depth = zt - zb; G = 58 + 5 * n
        def fl(u, v, n=n, zt=zt, depth=depth, G=G):
            a = A0 + (A1 - A0) * u; back = max(0., math.sin(a)); end = min(1, min(u, 1 - u) / .035); end = end * end * (3 - 2 * end)
            # gathers, not pleats: folds of uneven width and depth, some doubled, none ruled
            g = math.sin(.62 * G * a + 3.1 * math.sin(3 * a + n) + 1.3 * math.sin(11 * a + 2 * n) + n * 1.7) * (.7 + .3 * math.sin(7 * a + n)) + .4 * math.sin(1.55 * G * a + 2.5 * math.sin(5 * a + n)) * (.5 + .5 * math.sin(9 * a + 3 * n))
            s = v ** .85; off = .0035 + ((.009 + .008 * back) * s + (.0012 + (.0105 + .005 * back) * s) * g * (.25 + .75 * end)) * (.35 + .65 * end)
            z = zt - depth * v * (1 + .01 * math.sin(.31 * G * a + n) + .006 * g * s); return S.p(a, z, off)
        made.append(grid('tier%d' % (n + 1), 620, 16, fl, tier, thick=.0011))
    # a frill down each front edge of the flounces, turned toward the front, covering their ends
    for sd, a_e in ((-1, A0), (1, A1)):
        def ef(u, v, sd=sd, a_e=a_e):
            z = .815 - (.815 - HEM - .004) * u; rip = math.sin(u * 2 * PI * 13 + 2.4 * math.sin(u * 7) + math.sin(u * 23)); a = a_e - sd * (-.02 + (.085 + .005 * rip) * v)
            return S.p(a, z + .002 * rip * v, .009 + (.003 + .008 * (.5 + .5 * rip)) * v)
        made.append(grid('edge_frill', 240, 6, ef, crepe, thick=.0011))
    made += bodice(S)
    return S, made

def render(views=('front', 'tq', 'side', 'back')):
    from room3d import mat, area
    s = bpy.context.scene; s.render.engine = 'CYCLES'
    if s.world is None: s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.30, .29, .29, 1); w.inputs[1].default_value = .7
    area((-1.6, -2.2, 2.4), 300, 1.6, (1, .95, .88), rot=(.9, 0, -.6)); area((2.0, -1.4, 1.6), 90, 1.6, (.9, .94, 1), rot=(1.2, 0, .95)); area((0, 2.4, 2.2), 160, 1.6, (1, .96, .9), rot=(-1.0, 0, 0))
    fm = bpy.data.meshes.new('floor'); fm.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)]); fm.materials.append(mat('floor', (.25, .24, .23), rough=.8))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new('floor', fm))
    V = {'front': Vector((0, -1, .06)), 'back': Vector((0, 1, .06)), 'tq': Vector((-.65, -.76, .08)), 'tqb': Vector((.7, .7, .08)), 'side': Vector((1, -.05, .06))}
    CLOSE = {'upper': (Vector((0, -.05, 1.2)), Vector((-.35, -1, .1)), 1.45), 'upperback': (Vector((0, 0, 1.15)), Vector((.4, 1, .15)), 1.6), 'cuff': (Vector((.27, -.08, .95)), Vector((.5, -1, .1)), .95)}
    s.cycles.samples = 48; outs = []
    for name in views:
        tg, dd, dist = CLOSE.get(name, (Vector((0, 0, .84)), V.get(name), 4.0)); s.render.resolution_x, s.render.resolution_y = (900, 900) if name in CLOSE else (720, 1240)
        d = dd.normalized(); cd = bpy.data.cameras.new(name); cd.lens = 60; c = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(c)
        c.location = tg + d * dist; c.rotation_euler = (tg - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
        p = os.path.join(OUT, 'tour-%s.png' % name); s.render.filepath = p; bpy.ops.render.render(write_still=True); outs.append(p)
    return outs

if __name__ == '__main__':
    S, made = build()
    bpy.ops.wm.save_as_mainfile(filepath='/home/claude/scratch/dressed-shell.blend')
    print(render(('front', 'tq', 'side', 'back', 'upper', 'upperback', 'cuff')))
