"""The cosy corner and the canary for the realistic rooms (28 Dec 2026, segment 4 of the rebuild).

Both come from the old cartoon parlor (assets/experiment/lush.js): the corner divan in its Arts and Crafts print under a claret canopy
on brass spears, with cushions piled to the wall, and Caruso in his brass cage. Here they are modelled for the baked light: cushions with
piped seams and tassels, a canopy that sags and folds, a bird with a beak and tail. The prints are the old parlor's own, drawn again
in code (no pictures from anywhere).
"""
import math, os, random, bpy, bmesh, numpy as np, cv2
from mathutils import Vector, Matrix, Euler
from room3d import box, cyl, sph, lathe, mat, imgmat, TEX
import props_furniture as PF
import sdf3d as D

# ------------------------------------------------------------------------------------------------ the prints
N = 1024
def _hex(c): c = c.lstrip('#'); return (int(c[4:6], 16), int(c[2:4], 16), int(c[0:2], 16))         # BGR for cv2
def _bg(c): im = np.zeros((N, N, 3), np.uint8); im[:] = _hex(c); return im
def _ell(im, x, y, rx, ry, a, c): cv2.ellipse(im, (int(x * 16), int(y * 16)), (int(rx * 16), int(ry * 16)), a, 0, 360, _hex(c), -1, cv2.LINE_AA, 4)
def _leaf(im, x, y, r, a, c, vein):
    t = np.linspace(0, 1, 24); up = -.34 * np.sin(np.pi * t) * (1.1 - .5 * t); dn = .2 * np.sin(np.pi * t)
    p = np.r_[np.c_[t, up], np.c_[t, dn][::-1]] * r; ca, sa = math.cos(a), math.sin(a); q = np.c_[p[:, 0] * ca - p[:, 1] * sa + x, p[:, 0] * sa + p[:, 1] * ca + y]
    cv2.fillPoly(im, [np.round(q * 16).astype(np.int32)], _hex(c), cv2.LINE_AA, 4)
    cv2.line(im, (int(x * 16), int(y * 16)), (int((x + r * ca) * 16), int((y + r * sa) * 16)), _hex(vein), 3, cv2.LINE_AA, 4)
def _save(name, im, thread=.1):
    """the weave: fine threads both ways and an uneven dye, so a print reads as cloth"""
    rng = np.random.default_rng(len(name)); y, x = np.mgrid[0:N, 0:N]
    w = 1 + thread * (.5 * np.sin(x * math.pi / 2.) * (((y // 4) % 2) * 2 - 1) + rng.normal(0, .35, (N, N))) + .05 * cv2.resize(rng.normal(0, 1, (8, 8)).astype(np.float32), (N, N), interpolation=cv2.INTER_CUBIC)
    p = os.path.join(TEX, 'cosy-%s.png' % name); cv2.imwrite(p, np.clip(im * w[..., None], 0, 255).astype(np.uint8)); return p

def morris(rep=2):
    """an Arts and Crafts print of the 1880s kind: big quiet acanthus leaves turning on deep indigo, and over them a finer scroll with
    pomegranate flowers and small eggs of colour"""
    s = N // (2 * rep); im = _bg('#141f30'); k = s / 128.
    cells = [(gx, gy) for gx in range(-1, 2 * rep + 1) for gy in range(-1, 2 * rep + 1)]
    for (gx, gy) in cells:                                                                      # the quiet layer
        ox, oy = gx * s, gy * s; tn = 1 if (gx + gy) % 2 else -1
        for i in range(9):
            a = tn * (i / 8 * 4.4) + (.4 if tn > 0 else 2.6); r = (26 + 30 * i / 8) * k; x, y = ox + 64 * k + math.cos(a) * r, oy + 64 * k + math.sin(a) * r
            _leaf(im, x, y, (40 + 6 * (i % 3)) * k, a + tn * 1.1, ('#1f3d42', '#24483f', '#1c3548')[i % 3], '#17283a')
    for (gx, gy) in cells:                                                                      # the scroll and its flowers
        ox, oy = gx * s, gy * s; fl = (gx + gy) % 2 == 0
        t = np.linspace(0, 1, 40); P = [np.array(v, float) for v in ((10, 120), (30, 60), (100, 90), (118, 14))]
        c = sum(b[:, None] * p for b, p in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), P)) * k + (ox, oy)
        cv2.polylines(im, [np.round(c * 16).astype(np.int32)], False, _hex('#4c6e52'), max(2, int(3 * k)), cv2.LINE_AA, 4)
        for i in range(8):
            q = i / 7; x = ox + (10 + q * 108 + math.sin(q * 6) * 10) * k; y = oy + (120 - q * 106 + math.cos(q * 5) * 14) * k
            _leaf(im, x, y, 30 * k, (.6 if i % 2 else -2.2) + q, '#4a7052' if i % 3 else '#6f8a5e', '#25402f')
        cx, cy = ox + 64 * k, oy + 62 * k
        for (n_, d, rx, ry, col) in ((7, 15, 7, 12, '#7e3a30' if fl else '#8f7038'), (7, 10, 5, 8.5, '#a65a45' if fl else '#b39450')):
            for i in range(n_): a = (i + (.5 if d < 12 else 0)) / n_ * 2 * math.pi; _ell(im, cx + d * math.sin(a) * k, cy - d * math.cos(a) * k, rx * k, ry * k, math.degrees(a), col)
        _ell(im, cx, cy, 6 * k, 6 * k, 0, '#c9a765' if fl else '#5e1f28')
        for j in range(8): _ell(im, cx + 4 * math.cos(j * .785) * k, cy + 4 * math.sin(j * .785) * k, 1.1 * k, 1.1 * k, 0, '#5e1f28' if fl else '#c9a765')
        for (bx, by) in ((22, 30), (104, 100), (30, 96)): _ell(im, ox + bx * k, oy + by * k, 3 * k, 3 * k, 0, '#b9ab86')
    return _save('morris', im)
def strands():
    """the bullion fringe: twisted cords hanging side by side, dark between them"""
    y, x = np.mgrid[0:N, 0:N]; n = 28; q = (x * n / N) % 1; r = np.sin(np.pi * q) ** .7; tw = .82 + .18 * np.sin((y * n / N * .9 + q) * 2 * math.pi)
    im = (np.array(_hex('#a8792c'), np.float32)[None, None] * (.22 + .78 * r * tw)[..., None]); return _save('strands', im, .03)
def _petals(name, bg, fg, border, spots, n=4):
    im = _bg(bg); k = N / 256.
    for (x, y) in spots:
        for i in range(n):
            a = i * 2 * math.pi / n; _ell(im, (x + 26 * math.sin(a)) * k, (y - 26 * math.cos(a)) * k, 10 * k, 22 * k, math.degrees(a), fg)
            _ell(im, (x + 25 * math.sin(a)) * k, (y - 25 * math.cos(a)) * k, 5 * k, 15 * k, math.degrees(a), bg)
        _ell(im, x * k, y * k, 9 * k, 9 * k, 0, fg)
    if border: cv2.rectangle(im, (int(6 * k), int(6 * k)), (int(250 * k), int(250 * k)), _hex(border), int(6 * k))
    return _save(name, im)
def damask(): return _petals('damask', '#4a163a', '#8a6a2a', '#c49a48', ((64, 64), (192, 192), (192, 64), (64, 192)))
def roses():
    im = _bg('#1a1014'); k = N / 256.; r = random.Random(5); pts = []
    while len(pts) < 20:
        p = (r.uniform(14, 242), r.uniform(14, 242))
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 34 for q in pts) or r.random() < .004: pts.append(p)
    for i, (x, y) in enumerate(pts):
        for a in (.5, 2.4, 4.4): _leaf(im, x * k, y * k, 24 * k, a + i, '#2e5a2a', '#1b3a18')
        base = ('#7a1226', '#9a3444', '#b86a74')[i % 3]; hi = ('#a82a40', '#c85a68', '#e0a0a4')[i % 3]
        for j in range(5): a = j * 1.257 + i; _ell(im, (x + 7 * math.cos(a)) * k, (y + 7 * math.sin(a)) * k, 9 * k, 7.5 * k, math.degrees(a), base if j % 2 else hi)
        for (rad, st) in ((8, 0), (5, 2), (2.4, 4)): cv2.ellipse(im, (int(x * k), int(y * k)), (int(rad * k), int(rad * k)), 0, st * 57, st * 57 + 250, _hex('#5a0a18'), int(1.6 * k), cv2.LINE_AA)
    cv2.rectangle(im, (int(5 * k), int(5 * k)), (int(251 * k), int(251 * k)), _hex('#c49a48'), int(5 * k)); return _save('roses', im)
def peacock():
    im = _bg('#0e3e4a'); k = N / 256.
    for row in range(6):
        for c in range(5):
            x, y = c * 62 + (row % 2) * 31, row * 50 + 8
            for j in range(-6, 7): cv2.line(im, (int(x * k), int((y + 34) * k)), (int((x + 27 * math.sin(j * .24)) * k), int((y - 26 * math.cos(j * .24)) * k)), _hex('#2a7a5a'), int(2.2 * k), cv2.LINE_AA)
            for (rx, ry, col, d) in ((16, 21, '#c49a48', 0), (11, 15, '#2a7a6a', 2), (8, 10, '#1a3a8a', 3), (4, 5, '#0a0a20', 4)): _ell(im, x * k, (y + d) * k, rx * k, ry * k, 0, col)
    return _save('peacock', im)
def brocade():
    im = _bg('#8a6420'); k = N / 256.
    for y in range(-1, 5):
        for x in range(-1, 5):
            ox, oy = x * 64 + (y % 2) * 32, y * 64
            for (rx, ry, c) in ((26, 32, '#5a3a10'), (22, 28, '#9a7430'), (11, 17, '#5a3a10'), (7, 12, '#b8924a')): _ell(im, (ox + 32) * k, (oy + 32) * k, rx * k, ry * k, 0, c)
    return _save('brocade', im)

def cloth(name, path, rough=.9, sheen=.6, bump=.25):
    """a printed cloth laid on by the mesh's own map, with the print and weave raised a little and a soft nap at the edges"""
    m = imgmat(name, path, rough); nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .4
    im = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .002
    nt.links.new(im.outputs['Color'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); return m

# ------------------------------------------------------------------------------------------------ meshes
def _grid(name, nu, nv, fn, m, uv=None, thick=0., out=None):
    """a sheet of cloth: fn(u, v) gives a point for u, v in 0..1; uv(u, v) its place on the print; out: the way
    its face should look, on the whole (a sheet facing the wrong way is dropped as never seen)"""
    me = bpy.data.meshes.new(name); V = [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    me.from_pydata(V, [], F); l = me.uv_layers.new(name='UVMap'); uv = uv or (lambda u, v: (u, v))
    for p in me.polygons:
        p.use_smooth = True
        for li in p.loop_indices: k = me.loops[li].vertex_index; l.data[li].uv = uv((k % (nu + 1)) / nu, (k // (nu + 1)) / nv)
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if out is not None and sum((p.normal * p.area for p in me.polygons), Vector()).dot(Vector(out)) < 0: me.flip_normals()
    if thick: s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = thick; s.offset = 0
    return o

def _cord(pts, r, m, closed=False, res=2):
    cu = bpy.data.curves.new('cord', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for (q, p) in zip(sp.points, pts): q.co = tuple(p) + (1,)
    sp.use_cyclic_u = closed; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = not closed
    for q in sp.points: q.radius = 1
    o = bpy.data.objects.new('cord', cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o

def tassel(at, m, s=1.):
    x, y, z = at
    return [sph(.012 * s, (x, y, z), m), lathe([(.013 * s, -.062 * s), (.014 * s, -.05 * s), (.009 * s, -.012 * s), (.006 * s, 0)], (x, y, z - .006 * s), m, segs=12)]

def pillow(size, M, m, cord_m, thick=.15, sag=.12, tass=True, seed=0):
    """a square cushion standing in its own x-z plane, its face to -y: plump in the middle, pinched at the corners, a cord round the seam.
    M places it (a 4x4 matrix)."""
    w = h = size; n = 14; r = random.Random(seed); ph = [r.uniform(0, 6) for _ in range(4)]; parts = []
    def edge(a): return 1 - .07 * (1 - a * a)                                                # sides drawn in between the corners
    def pt(u, v, side):
        a, b = u * 2 - 1, v * 2 - 1; f = max(0., (1 - abs(a) ** 2.6) * (1 - abs(b) ** 2.6)) ** .62
        f *= 1 + .05 * math.sin(a * 4 + ph[0]) * math.sin(b * 3 + ph[1]) - sag * .5 * b
        x = a * w / 2 * edge(b); z = b * h / 2 * edge(a) - sag * .12 * h * (1 - a * a) * (b > 0) * b; return M @ Vector((x, side * thick / 2 * f, z))
    f_ = M.to_3x3() @ Vector((0, -1, 0)); parts.append(_grid('pillow', n, n, lambda u, v: pt(u, v, -1), m, out=f_)); parts.append(_grid('pillow', n, n, lambda u, v: pt(1 - u, v, 1), m, uv=lambda u, v: (1 - u, v), out=-f_))
    t = np.linspace(0, 1, 9)[:-1]; ring = [pt(q, 0, 0) for q in t] + [pt(1, q, 0) for q in t] + [pt(1 - q, 1, 0) for q in t] + [pt(0, 1 - q, 0) for q in t]
    parts.append(_cord(ring, .005, cord_m, closed=True, res=1))
    if tass:
        for (u, v) in ((0, 1), (1, 1), (0, 0), (1, 0)): parts += tassel(pt(u, v, 0), cord_m)
    return parts

def fringe(p0, p1, drop, m, out, waves=None, sag=0.):
    """a bullion fringe between two points: a braid with a corrugated skirt of twisted cords under it"""
    p0, p1 = Vector(p0), Vector(p1); L = (p1 - p0).length; d = (p1 - p0).normalized(); nrm = Vector((-d.y, d.x, 0)).normalized(); waves = waves or int(L / .017); nu = waves * 2
    def fn(u, v):
        p = p0.lerp(p1, u); p.z -= sag * 4 * u * (1 - u); return p + nrm * (.0045 * math.cos(u * waves * 2 * math.pi) * (.4 + .6 * v)) - Vector((0, 0, drop * v))
    o = _grid('fringe', nu, 2, fn, STR['m'], uv=lambda u, v: (u * L / .3, v * .3), out=out); br = _cord([fn(i / 20, 0) for i in range(21)], .008, m, res=1); return [o, br]

# ------------------------------------------------------------------------------------------------ the divan and its canopy
def corner_divan(corner, sx, sy, wood, brass, gold, w=1.3, d=.94, top=3.2, prints=None):
    """a deep divan in the corner of two walls. corner = (x, y) of the walls' meeting; sx, sy = which way is into the room from it.
    It runs w along y and d along x, its long open side facing into the room along x. Canopy, spears, cushions and all."""
    cx, cy = corner; X = lambda a: cx + sx * a; Yy = lambda b: cy + sy * b; parts = []
    cm = {k: cloth('cosy-' + k, f()) for k, f in dict(morris=morris, damask=damask, roses=roses, peacock=peacock, brocade=brocade).items()}
    velvet = mat('cosy-velvet', (.36, .035, .06), rough=.9, sheen=1); claret = mat('cosy-claret', (.27, .02, .045), rough=.82, sheen=.8, tex=PF_T['damask'], scale=1.6, amt=.55, bump=.12)
    # the base: a mahogany box on a plinth, a deep mattress in the print, a fringe to hide the join
    parts.append(box((d - .06, w - .06, .07), (X(d / 2), Yy(w / 2), .035), wood, .01)); parts.append(box((d, w, .2), (X(d / 2), Yy(w / 2), .17), wood, .012))
    n = 16
    def bed(u, v):                                                                         # the mattress: over the open long side, across the top, and to the wall
        L = [(0, .24), (.0, .26), (.02, .41), (.07, .452)]; f = u * 1.0
        if f < .3: k = f / .3 * 3; i = min(2, int(k)); a, z = L[i]; a2, z2 = L[i + 1]; e = k - i; a, z = a + (a2 - a) * e, z + (z2 - z) * e
        else: e = (f - .3) / .7; a = .07 + e * (d - .07); z = .452 + .035 * math.sin(math.pi * min(1, e * 1.1)) * math.sin(math.pi * v) ** .5
        return Vector((X(d + .015 - a), Yy(w * v), z + .006 * math.sin(v * 9 + u * 5)))
    parts.append(_grid('bed', 26, 30, bed, cm['morris'], uv=lambda u, v: (v * 1.7, u * 1.45), out=(sx, 0, 1)))
    parts.append(_grid('bedend', 12, 6, lambda u, v: Vector((X(d + .012 - (.07 + u * (d - .07)) + .055 * (1 - u) * 0), Yy(w + .004 + .012 * math.sin(math.pi * v)), .25 + v * (.455 - .25))), cm['morris'], uv=lambda u, v: (u * 1.2, v * .28), out=(0, sy, 0)))
    parts += fringe((X(d + .022), Yy(.0), .272), (X(d + .022), Yy(w), .272), .1, gold, (sx, 0, 0)); parts += fringe((X(.0), Yy(w + .012), .272), (X(d + .02), Yy(w + .012), .272), .1, gold, (0, sy, 0))
    # cushions, piled to both walls. (print, size, along the wall from the corner, out from the wall, height of its middle, lean back, turn, roll)
    def lean(print_, size, a, off, z, tilt, turn, roll, wall, thick=.16, seed=0):
        """standing against the wall behind (x) or the end wall (y), leaning back on it"""
        base = Vector((sx, 0, 0)) if wall == 'x' else Vector((0, sy, 0)); at = Vector((X(off), Yy(a), z)) if wall == 'x' else Vector((X(a), Yy(off), z))
        yaw = math.atan2(base.y, base.x) + math.pi / 2                                     # its face (-y) turned to look into the room
        M = Matrix.Translation(at) @ Matrix.Rotation(yaw + turn, 4, 'Z') @ Matrix.Rotation(-tilt, 4, 'X') @ Matrix.Rotation(roll, 4, 'Y')
        return pillow(size, M, cm.get(print_, velvet), gold, thick=thick, seed=seed)
    parts += lean('damask', .5, .36, .17, .715, .24, .06, .03, 'x', seed=1); parts += lean('peacock', .48, .84, .16, .705, .26, -.05, -.04, 'x', seed=2)
    parts += lean('roses', .46, .52, .13, .695, .22, -.04, .05, 'y', seed=3)
    parts += lean('velvet', .4, .62, .34, .66, .42, .16, .1, 'x', seed=4); parts += lean('brocade', .34, 1.1, .3, .625, .5, -.2, -.12, 'x', seed=5)
    parts += lean('morris', .36, .72, .3, .635, .46, -.2, -.1, 'y', seed=6)
    # the canopy: two sails of claret damask from high in the corner to a spear, sagging between, a scalloped valance, two tails
    A = Vector((X(.05), Yy(.05), top - .2)); F0 = Vector((X(.05), Yy(w + .02), 2.36)); F1 = Vector((X(d + .14), Yy(w + .02), 2.2)); F2 = Vector((X(d + .14), Yy(.05), 2.36))
    def sail(P, Q, out, seed):
        def fn(u, v):
            q = P.lerp(Q, u); q.z -= .1 * 4 * u * (1 - u); p = A.lerp(q, v); p.z -= .13 * math.sin(math.pi * v) + .02 * math.sin(math.pi * u) * v
            p.z += .016 * math.sin(u * math.pi * 11 + seed) * v * (1 - .3 * v) + .007 * math.sin(u * math.pi * 23) * v; return p
        o = _grid('sail', 66, 18, fn, claret, thick=.005); out_ = Vector(out); val = .2
        def vf(u, v):
            q = fn(u, 1.); sc = val * (.72 + .28 * abs(math.sin(u * math.pi * 5))); return q + out_ * (.012 * math.sin(u * math.pi * 26 + seed) * (.3 + .7 * v) + .012) - Vector((0, 0, sc * v))
        ov = _grid('valance', 104, 5, vf, claret, thick=.004); res = [o, ov, _cord([fn(i / 40, 1.) + out_ * .014 + Vector((0, 0, .003)) for i in range(41)], .009, gold, res=1)]
        nu = 156; res.append(_grid('fringe', nu, 1, lambda u, v: vf(u, 1.) + out_ * (.0035 * (1 if int(round(u * nu)) % 2 else -1) * (.5 + v)) - Vector((0, 0, .055 * v)), STR['m'], uv=lambda u, v: (u * 4., v * .2), thick=.002)); return res
    parts += sail(F0, F1, (0, sy, 0), 0.); parts += sail(F1, F2, (sx, 0, 0), 1.4)
    def tail(at, along, out, z1, seed):                                                    # a tail of the same cloth falling at the wall, caught once on a cord
        al, ou = Vector(along), Vector(out)
        def fn(u, v):
            z = at.z + .02 - v * (at.z - z1); g = .11 * (1 - .55 * math.exp(-((v - .62) / .14) ** 2)); a = (u - .5) * 2 * g
            return Vector((at.x, at.y, z)) + al * a + ou * (.03 + .022 * math.cos(u * math.pi * 7 + seed) * (.7 + .5 * v))
        o = _grid('tail', 42, 26, fn, claret, thick=.005); z = at.z - .62 * (at.z - z1); return [o, _cord([fn(i / 16, .62) + ou * .012 for i in range(17)], .008, gold, res=1)] + tassel(Vector((at.x, at.y, z - .01)) + ou * .085, gold, 2.)
    parts += tail(F2 - Vector((sx * .1, sy * .04, 0)), (sx, 0, 0), (0, sy, 0), .78, .4)
    # the spears: one out from the corner to hold the front point, one along each edge
    def rod(a, b, r=.0095): d_ = b - a; o = cyl(r, d_.length, (a + b) / 2, brass, verts=14, bevel=0); o.rotation_euler = d_.to_track_quat('Z', 'Y').to_euler(); return o
    tipA = F1 + Vector((sx * .16, sy * .16, .02)); parts.append(rod(Vector((X(.01), Yy(.01), 2.42)), tipA)); dirA = (tipA - Vector((X(.01), Yy(.01), 2.42))).normalized()
    head = lathe([(.011, 0), (.017, .01), (.011, .022), (.021, .034), (.029, .07), (.012, .13), (.0, .16)], tipA, brass, segs=18, rot=dirA.to_track_quat('Z', 'Y').to_euler()); parts.append(head)
    parts += tassel(F1 + Vector((sx * .03, sy * .03, -.03)), gold, 2.4)
    for q in (F0, F2): parts.append(lathe([(.03, 0), (.032, .006), (.014, .014), (.02, .03), (.0, .045)], q + (Vector((-sx * .045, 0, .02)) if q is F0 else Vector((0, -sy * .045, .02))), brass, segs=18, rot=(0, sx * math.pi / 2, 0) if q is F0 else (-sy * math.pi / 2, 0, 0)))
    return parts

PF_T = {}; STR = {}
def textures(T): PF_T.update(T); STR['m'] = cloth('cosy-strands', strands(), rough=.6, sheen=.2)

# ------------------------------------------------------------------------------------------------ Caruso
def canary_cage(loc, brass, wood, facing=0.):
    """a canary in a domed brass cage, hung from a turned stand's hook so it stands free of the floor. facing: which way he looks (about z)"""
    x, y, z = loc; parts = []; r = .15; zb = z + 1.22; zc = zb + .2                                             # the cage's floor, and where the dome springs
    parts.append(lathe([(.17, 0), (.175, .012), (.15, .026), (.06, .04), (.028, .07), (.034, .1), (.016, .13), (.013, .5), (.024, .53), (.013, .56), (.012, 1.12), (.03, 1.16), (.05, 1.2), (.055, 1.215)], (x, y, z), brass, segs=28))
    parts.append(lathe([(.148, 0), (.158, .004), (.16, .045), (.156, .05), (.152, .046), (.15, .012)], (x, y, zb), brass, segs=40))                                   # the tray, with sand in it
    parts.append(cyl(.149, .01, (x, y, zb + .014), mat('cagesand', (.5, .4, .24), rough=1), verts=32, bevel=0))
    n = 24
    for i in range(n):                                                                                          # the bars, bent over into the dome
        a = i * 2 * math.pi / n; c, s = math.cos(a), math.sin(a); pts = [Vector((x + c * r, y + s * r, zb + .02)), Vector((x + c * r, y + s * r, zc))]
        for k in range(1, 8): q = k / 7 * math.pi / 2 * .96; pts.append(Vector((x + c * r * math.cos(q), y + s * r * math.cos(q), zc + .155 * math.sin(q))))
        parts.append(_cord(pts, .0019 if i % 6 else .0032, brass, res=1))
    for zz in (zb + .13, zc): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.0034, major_segments=40, minor_segments=8, location=(x, y, zz)); t = bpy.context.active_object; t.data.materials.append(brass); parts.append(t)
    parts.append(lathe([(.02, 0), (.024, .006), (.01, .014), (.016, .03), (.006, .042)], (x, y, zc + .15), brass, segs=18))
    bpy.ops.mesh.primitive_torus_add(major_radius=.018, minor_radius=.003, major_segments=20, minor_segments=8, location=(x, y, zc + .208), rotation=(math.pi / 2, 0, 0)); t = bpy.context.active_object; t.data.materials.append(brass); parts.append(t)
    R = Matrix.Translation((x, y, zb + .118)) @ Matrix.Rotation(facing, 4, 'Z'); W_ = lambda *p: R @ Vector(p)                                                   # his own frame: he looks along -y, the perch runs along x
    parts.append(_cord([W_(-r, 0, 0), W_(r, 0, 0)], .0045, wood, res=2))
    parts.append(lathe([(.012, 0), (.016, .004), (.018, .022), (.016, .022), (.013, .006)], W_(.105, -.05, -.02), mat('china', (.93, .92, .88), rough=.2, coat=.6), segs=18))   # the seed cup
    yel = mat('canary', (.83, .58, .06), rough=.85, sheen=.6, tex=PF_T.get('nap'), scale=26, amt=.22, bump=.2); wing = mat('canarywing', (.62, .43, .06), rough=.8, sheen=.4, tex=PF_T.get('nap'), scale=20, amt=.4, bump=.2)
    def body(P):
        d = D.cap(P, (0, .014, .03), (0, -.006, .05), .021, .0195)          # a round breast
        d = D.U(d, D.ell(P, (0, -.02, .074), (.0148, .016, .0148)), .012); return D.U(d, D.cap(P, (0, .028, .027), (0, .048, .012), .011, .006), .012)
    v, f = D.mesh(body, (-.035, -.045, -.004), (.035, .065, .1), .0032); o = D.to_blender(v, f, 'caruso'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.materials.append(yel); o.matrix_world = R; parts.append(o)
    def at(o_, loc_, rot=(0, 0, 0)): o_.matrix_world = R @ Matrix.LocRotScale(Vector(loc_), Euler(rot), o_.scale.copy()); parts.append(o_); return o_
    for sx in (-1, 1):
        at(sph(.03, (0, 0, 0), wing, (.32, .95, .55)), (sx * .0185, .012, .038), (-.62, 0, sx * .1))
        at(sph(.0024, (0, 0, 0), mat('beadeye', (.005, .005, .006), rough=.05, coat=1)), (sx * .0134, -.0275, .0775))
        at(cyl(.0014, .018, (0, 0, 0), mat('birdleg', (.5, .3, .2), rough=.6), verts=8, bevel=0), (sx * .009, .0, .009))
    for k in (-1, 0, 1): at(box((.009, .05, .003), (0, 0, 0), wing, .001), (k * .0045, .066, .0 + .001 * abs(k)), (-.62, 0, k * .1))
    at(cyl(.0052, .012, (0, 0, 0), mat('beak', (.78, .5, .36), rough=.45), verts=12, bevel=0, r2=.0006), (0, -.0402, .0735), (math.pi / 2 + .12, 0, 0))
    return parts
