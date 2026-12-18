"""Plants modelled in Blender from Python (17 Dec 2026).
moonflower(loc): Marie said the roof's moonflowers didn't read as a plant at all. This is Ipomoea alba as it grows: an urn, an iron
obelisk trellis, three twining stems climbing it anticlockwise, heart-shaped leaves on short stalks, big flat white trumpet flowers
(a long slender tube flaring to a five-sided disc with a faint green-cream star), open at night, and a few furled spiral buds."""
import math, random
import bpy, bmesh
from mathutils import Vector
from room3d import mat, lathe, cyl, sph, _fin


def _mesh(name, verts, faces, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o


def _basis(direction, normal):
    y = Vector(direction).normalized(); n = Vector(normal); x = y.cross(n).normalized(); z = x.cross(y).normalized(); return x, y, z


LEAF_HALF = [(0, .1), (.1, -.03), (.26, -.07), (.42, .0), (.52, .16), (.53, .34), (.46, .53), (.34, .71), (.2, .86), (.08, .96), (0, 1.0)]


def leaf(origin, direction, normal, size, m, name='leaf'):
    """A cordate (heart-shaped) leaf: notch at the stalk, two rounded lobes, a drawn-out tip; folded a little along the midrib, drooping."""
    half = LEAF_HALF
    outline = [(-x, y) for (x, y) in reversed(half[1:])] + [(x, y) for (x, y) in half[1:-1]]
    X, Y, Z = _basis(direction, normal); O = Vector(origin)
    def P(u, v):
        w = -.12 * abs(u) - .18 * v * v + .05 * math.sin(v * math.pi)        # the fold and the droop
        return O + X * (u * size) + Y * (v * size) + Z * (w * size)
    verts = [P(0, .42)]                                                       # a fan from the middle of the blade
    rings = 3
    for r in range(1, rings + 1):
        f = r / rings
        for (u, v) in outline: verts.append(P(u * f, .42 + (v - .42) * f))
    n = len(outline); faces = []
    for i in range(n): faces.append((0, 1 + i, 1 + (i + 1) % n))
    for r in range(rings - 1):
        a, b = 1 + r * n, 1 + (r + 1) * n
        for i in range(n): faces.append((a + i, b + i, b + (i + 1) % n, a + (i + 1) % n))
    return _mesh(name, verts, faces, m)


def flower(origin, direction, size, m_white, m_star, m_tube, name='mflower'):
    """A moonflower: a slender tube flaring to a flat, faintly five-sided disc, with five green-cream bands running out from the throat."""
    prof = [(.03, 0), (.045, .45), (.07, .7), (.13, .8), (.32, .86), (.5, .9), (.56, .93)]
    o = lathe([(r * size, z * size) for (r, z) in prof], (0, 0, 0), m_white, segs=60, name=name)
    me = o.data
    for v in me.vertices:
        r = math.hypot(v.co.x, v.co.y)
        if r > .1 * size:
            a = math.atan2(v.co.y, v.co.x); k = 1 + .07 * math.cos(5 * a); v.co.x *= k; v.co.y *= k
            v.co.z += .02 * size * math.cos(5 * a) * (r / (.56 * size))      # a soft pleat at each band
    parts = [o]
    for i in range(5):                                                       # the star: five narrow bands on the disc
        a = i * 2 * math.pi / 5
        verts = []
        for t, w in ((.12, .006), (.3, .016), (.5, .006)):
            c, s_ = math.cos(a), math.sin(a)
            for sgn in (-1, 1):
                x, y = t * size * c - sgn * w * size * s_, t * size * s_ + sgn * w * size * c
                verts.append((x, y, (.8 + .12 * t / .5) * size + .004 * size))
        parts.append(_mesh(name + 'b%d' % i, verts, [(0, 1, 3, 2), (2, 3, 5, 4)], m_star))
    # the calyx at the foot of the tube
    parts.append(lathe([(0, 0), (.05 * size, .02 * size), (.06 * size, .09 * size), (.035 * size, .12 * size)], (0, 0, 0), m_tube, segs=12, name=name + 'c'))
    d = Vector(direction).normalized(); q = Vector((0, 0, 1)).rotation_difference(d)
    for p in parts:
        p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = q; p.location = Vector(origin)
    return parts


def bud(origin, direction, size, m, name='mbud'):
    """A furled bud: a twisted, pointed spindle."""
    prof = [(0, 0), (.05, .08), (.09, .35), (.07, .6), (.03, .85), (0, 1)]
    o = lathe([(r * size, z * size) for (r, z) in prof], (0, 0, 0), m, segs=10, name=name)
    for v in o.data.vertices:                                                # the twist of the folded petals
        a = math.atan2(v.co.y, v.co.x) + v.co.z / size * 2.2; r = math.hypot(v.co.x, v.co.y) * (1 + .18 * math.cos(5 * a))
        v.co.x, v.co.y = r * math.cos(a), r * math.sin(a)
    d = Vector(direction).normalized(); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); o.location = Vector(origin)
    return o


def stem_curve(points, radius, m, name='stem'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 2; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(points) - 1)
    for p, c in zip(sp.points, points): p.co = (c[0], c[1], c[2], 1)
    sp.order_u = 4; sp.use_endpoint_u = True; sp.resolution_u = 6
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o


def moonflower(loc, height=1.15, seed=4, n_flowers=6, glow=.35):
    rnd = random.Random(seed); x0, y0, z0 = loc; out = []
    urn_m = mat('mf_urn', (.42, .42, .4), rough=.65, bump=.4)
    soil = mat('mf_soil', (.05, .035, .025), rough=.95)
    iron = mat('mf_iron', (.03, .03, .035), metal=.6, rough=.45)
    stem_m = mat('mf_stem', (.12, .2, .07), rough=.6, sheen=.2)
    leaf_m = mat('mf_leaf', (.035, .11, .03), rough=.55, sheen=.4, coat=.15)
    leaf_m2 = mat('mf_leaf2', (.05, .14, .035), rough=.55, sheen=.4, coat=.15)
    white = mat('mf_white', (.92, .94, .9), rough=.45, sheen=.5, emit=((.75, .82, 1), glow))
    star = mat('mf_star', (.78, .84, .62), rough=.5, emit=((.6, .7, .55), glow * .5))
    tube = mat('mf_tube', (.55, .68, .42), rough=.5)
    budm = mat('mf_bud', (.78, .84, .66), rough=.5, emit=((.6, .7, .6), glow * .3))
    # the urn, with soil in it
    out.append(lathe([(.1, 0), (.07, .04), (.08, .1), (.14, .2), (.17, .3), (.18, .33), (.165, .34)], (x0, y0, z0), urn_m, segs=48, name='mf_urn'))
    out.append(cyl(.155, .02, (x0, y0, z0 + .3), soil, verts=32))
    top = z0 + .32
    # the trellis: an iron obelisk of four rods with three rings and a ball finial
    base_r, top_r, H = .13, .025, height
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        p0 = Vector((x0 + base_r * math.cos(a), y0 + base_r * math.sin(a), top)); p1 = Vector((x0 + top_r * math.cos(a), y0 + top_r * math.sin(a), top + H))
        mid = (p0 + p1) / 2; d = p1 - p0
        c = cyl(.006, d.length, tuple(mid), iron, verts=8, bevel=0); c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); out.append(c)
    for f in (.25, .55, .85):
        r = base_r + (top_r - base_r) * f
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.005, location=(x0, y0, top + H * f), major_segments=32, minor_segments=6)
        t = bpy.context.active_object; t.data.materials.append(iron); out.append(t)
    out.append(sph(.018, (x0, y0, top + H + .01), iron))
    # three stems twining up it, anticlockwise seen from above (as Ipomoea twines), each with its own leaves, buds and flowers
    blooms = []
    for s_i in range(3):
        ph = s_i * 2 * math.pi / 3 + rnd.uniform(-.3, .3); pts = []; turns = 2.3 + rnd.uniform(-.3, .3); h_end = H * rnd.uniform(.85, 1.02)
        N = 40
        for k in range(N + 1):
            f = k / N; z = top + .02 + f * h_end; rr = base_r + (top_r - base_r) * min(1, (z - top) / H) + .012
            a = ph + f * turns * 2 * math.pi
            pts.append((x0 + rr * math.cos(a) + rnd.uniform(-.004, .004), y0 + rr * math.sin(a) + rnd.uniform(-.004, .004), z))
        out.append(stem_curve(pts, .0035, stem_m, name='mf_stem%d' % s_i))
        for k in range(2, N + 1, 2):
            px, py, pz = pts[k]; outv = Vector((px - x0, py - y0, 0)).normalized()
            tan = (Vector(pts[min(N, k + 1)]) - Vector(pts[k - 1])).normalized()
            side = outv.cross(Vector((0, 0, 1))) * rnd.choice((-1, 1))
            stalk = (outv * .7 + side * .4 + Vector((0, 0, .35))).normalized(); L = rnd.uniform(.025, .045)
            base = Vector((px, py, pz)) + stalk * L
            c = cyl(.002, L, tuple(Vector((px, py, pz)) + stalk * L / 2), stem_m, verts=5, bevel=0); c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(stalk); out.append(c)
            ldir = (outv * .6 + Vector((0, 0, -.25)) + side * .3).normalized(); lnorm = (outv * .5 + Vector((0, 0, 1))).normalized()
            sz = rnd.uniform(.11, .16) * (1 - .3 * k / N)
            out.append(leaf(base, ldir, lnorm, sz, leaf_m if rnd.random() < .6 else leaf_m2, name='mf_leaf'))
            if k > N * .45 and rnd.random() < .55: blooms.append((Vector((px, py, pz)), outv, tan))
    # a couple of leaves spilling over the rim of the urn
    for i in range(5):
        a = rnd.uniform(0, 2 * math.pi); o_ = Vector((math.cos(a), math.sin(a), 0))
        out.append(leaf(Vector((x0, y0, top)) + o_ * .15, (o_ * .7 + Vector((0, 0, -.6))).normalized(), (o_ + Vector((0, 0, .8))).normalized(), rnd.uniform(.09, .12), leaf_m, name='mf_rim'))
    # open flowers facing out and a little up, toward the moon; the rest furled buds
    # spread the flowers round the trellis: sort the candidates by angle and take them evenly
    blooms.sort(key=lambda b: math.atan2(b[1].y, b[1].x)); step = max(1, len(blooms) // (n_flowers + 3)); blooms = blooms[::step]; rnd.shuffle(blooms)
    for i, (p, outv, tan) in enumerate(blooms[:n_flowers + 3]):
        d = (outv * .75 + Vector((0, 0, .55)) + Vector((rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), 0))).normalized()
        if i < n_flowers: out += flower(p + outv * .01, d, rnd.uniform(.13, .16), white, star, tube, name='mf_fl%d' % i)
        else: out.append(bud(p + outv * .01, (outv * .5 + Vector((0, 0, .9))).normalized(), rnd.uniform(.05, .07), budm, name='mf_bud%d' % i))
    return out


if __name__ == '__main__':   # a close-up test render: python3 tools/plants3d.py out.png
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from room3d import reset, area, point
    s = reset(); objs = moonflower((0, 0, 0))
    w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.05, .06, .1, 1); w.inputs[1].default_value = .6
    area((1.5, -2, 3), 120, 2, (.75, .82, 1), rot=(.7, 0, .6)); point((-1.5, -1, 1.2), 25, (1, .75, .5), .2)
    cd = bpy.data.cameras.new('c'); cd.lens = 50; c = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(c); s.camera = c
    c.location = (0, -3.1, 1.0); c.rotation_euler = (math.radians(87), 0, 0)
    s.render.resolution_x, s.render.resolution_y = 600, 800; s.cycles.samples = 24; s.render.filepath = sys.argv[-1]
    bpy.ops.render.render(write_still=True); print('wrote', sys.argv[-1])


def hung_sheet(x0, x1, y, z_line, drop, m, seed=1, billow=.07, name='sheet'):
    """a sheet hung over a washing line: folded over the line (a short back flap, a long front), soft vertical folds,
    bellied a little by the wind, the hem uneven; with two wooden pegs"""
    rnd = random.Random(seed); W_ = x1 - x0; nx, nz = 36, 30
    ph = [rnd.uniform(0, 6.3) for _ in range(3)]
    def surf(u, v, side):
        x = x0 + u * W_
        sag = .02 * math.sin(math.pi * u)                                                   # the line sags between pegs
        folds = (.018 * math.sin(u * 2 * math.pi * 3 + ph[0]) + .01 * math.sin(u * 2 * math.pi * 7 + ph[1])) * (.3 + v)
        belly = billow * (v ** 1.4) * (.7 + .3 * math.sin(u * math.pi))
        z = z_line - sag - v * drop * (1 if side > 0 else .45) + .012 * math.sin(u * 9 + ph[2]) * v * v
        return (x, y + side * (.004 + folds + belly * (1 if side > 0 else .3)), z)
    verts, faces = [], []
    for side in (1, -1):
        base = len(verts)
        for j in range(nz + 1):
            for i in range(nx + 1): verts.append(surf(i / nx, j / nz, side))
        for j in range(nz):
            for i in range(nx):
                a = base + j * (nx + 1) + i; faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = _mesh(name, verts, faces, m)
    mod = o.modifiers.new('solid', 'SOLIDIFY'); mod.thickness = .003
    peg = mat('peg', (.45, .32, .18), rough=.7)
    out = [o]
    for px in (x0 + .06, x1 - .06):
        out.append(cyl(.008, .07, (px, y, z_line - .015), peg, verts=8))
    return out
