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
TOPS = [.865, .69, .525, .365, .205]          # where each flounce is sewn on; the first is under the bodice's skirt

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
        w = min(1, max(0, (.93 - z) / .15)); w = w * w * (3 - 2 * w)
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
    # the bodice's skirt (below the waist) laid close on the new skirt
    cu = bpy.data.objects.get('cuirass')
    if cu:
        for md in list(cu.modifiers):
            if md.type in ('COLLISION', 'CLOTH'): cu.modifiers.remove(md)
        mw = cu.matrix_world; inv = mw.inverted(); n_ = 0
        for v in cu.data.vertices:
            w = mw @ v.co
            if w.z > 1.03 or abs(w.x) > .235: continue
            r0 = math.hypot(w.x, w.y - CY); a = math.atan2(w.y - CY, w.x)
            if r0 > S.plain(a, w.z) + .07: continue                                   # a sleeve or cuff, not the bodice's skirt
            k = min(1, max(0, (1.03 - w.z) / .09)); k = k * k * (3 - 2 * k); back = max(0., math.sin(a))
            q = min(1, max(0, (.95 - w.z) / .12)); tgt = S.r(a, w.z) + .0065 + (.011 + .008 * back) * q * q * (3 - 2 * q)   # clears the first flounce's sewn top, with no step
            r1 = r0 * (1 - k) + tgt * k; w.x = r1 * math.cos(a); w.y = CY + r1 * math.sin(a); v.co = inv @ w; n_ += 1
        cu.data.update(); print('  bodice skirt: %d points laid onto the new skirt' % n_)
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
    tg = Vector((0, 0, .84)); s.render.resolution_x, s.render.resolution_y = 720, 1240; s.cycles.samples = 48; outs = []
    for name in views:
        d = V[name].normalized(); cd = bpy.data.cameras.new(name); cd.lens = 60; c = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(c)
        c.location = tg + d * 4.0; c.rotation_euler = (tg - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
        p = os.path.join(OUT, 'tour-%s.png' % name); s.render.filepath = p; bpy.ops.render.render(write_still=True); outs.append(p)
    return outs

if __name__ == '__main__':
    S, made = build()
    bpy.ops.wm.save_as_mainfile(filepath='/home/claude/scratch/dressed-shell.blend')
    print(render())
