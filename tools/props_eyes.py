"""A jar of eyes (31 Dec 2026, Marie: "The eyeballs in the fridge don't look right"). Each eye is ONE ball with its iris, pupil and veins painted on it and the cornea raised a little out of the same surface, so
nothing sticks out like a bottle cap; they lie in a heap, as things do in a jar. The brine and glass are drawn see-through (alpha), not as solid refracting glass, which greyed out all that was in them, in Blender and
in the page. Used by tools/props_fridge.py. clear() gives the same brine and glass to any other jar."""
import math, random, numpy as np, bpy
from mathutils import Vector
from PIL import Image
import room3d as R, props_glass as GL
GLB = False      # props_fridge.py sets this when it writes the models for the page

def clear(name, col, alpha, rough=.04):
    m = bpy.data.materials.get(name)
    if m: return m
    m = R.mat(name, col, rough=rough); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = alpha; b.inputs['IOR'].default_value = 1.33
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    if not GLB:                                                                                             # in Blender's pictures the edge of the glass, where you look along it, is denser (the page's format has only one number for this)
        nt = m.node_tree; lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .22; mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = alpha * .8; mr.inputs['To Max'].default_value = min(.85, alpha * 5); nt.links.new(lw.outputs['Facing'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Alpha'])
    return m
brine = lambda: clear('eyebrine', (.36, .43, .17), .17)
glass = lambda: clear('eyejarglass', (.55, .68, .62), .1, .03)

def paint(n, iris, pupil=.36, cloud=0., W=1024, H=512):
    """the ball's picture: across = round the line of sight, up = away from it (0 at the pupil, pi at the nerve)"""
    rnd = np.random.RandomState(40 + n); u = (np.arange(W) + .5) / W * 2 * np.pi; th = np.clip(((np.arange(H) + .5) / H - .05) / .9, 0, 1) * np.pi; row = lambda t: (.05 + .9 * t / np.pi) * H; U, T = np.meshgrid(u, th)
    def wob(freqs, amp): return sum(amp / f ** .5 * np.sin(f * U + rnd.uniform(0, 6.3)) for f in freqs)
    soft = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    RI = .52; rr = T / RI; white = np.array([.86, .81, .7]); c = np.ones((H, W, 3)) * white
    c = c * (1 - .1 * soft(1.2, 3.1, T))[..., None] + np.array([.62, .3, .22]) * (.1 * soft(1.2, 3.1, T))[..., None]; c *= (1 + .025 * np.sin(5 * U + 3 * np.sin(4 * T)) * np.sin(3 * T))[..., None]
    v = np.zeros((H, W))                                                                                     # veins: from the back, branching and thinning toward the iris
    def walk(a, t, w, end, depth):
        while t > end:
            wd = w * (.35 + .65 * (t - end) / 2.4); d = np.abs((U - a + np.pi) % (2 * np.pi) - np.pi) * np.sin(max(t, .3)); near = slice(max(0, int(row(t - .03))), int(row(t + .03)) + 1)
            v[near] = np.maximum(v[near], np.exp(-((d[near] / wd) ** 2 + ((T[near] - t) / .014) ** 2)) * min(1, .45 + wd * 22)); t -= .009; a += rnd.normal(0, .016) / max(.3, math.sin(t)) + .006 * math.sin(t * 9 + n)
            if depth < 2 and rnd.rand() < .012: walk(a, t, w * .62, end + rnd.uniform(.05, .5), depth + 1); a += rnd.choice([-1, 1]) * .02
    for k in range(9): walk(rnd.uniform(0, 6.28), 2.9, rnd.uniform(.010, .021), rnd.uniform(.72, 1.35), 0)
    c = c * (1 - .72 * v[..., None]) + np.array([.55, .08, .06]) * .72 * v[..., None]
    fib = .5 + .5 * np.sin(U * 61 + 2.2 * np.sin(U * 7 + n) + 1.5 * np.sin(rr * 5 + U * 3)); fib = .55 * fib + .45 * (.5 + .5 * np.sin(U * 97 + 3 * np.sin(U * 11 + 2 * n)))
    ic = .62 * np.array(iris)[None, None] * (.5 + .85 * fib)[..., None]; ring = np.exp(-((rr - .56 - wob((3, 5, 8), .03)) / .1) ** 2); ic = ic * (1 - .5 * ring[..., None]) + np.array([.36, .22, .07]) * (.5 * ring * (.5 + fib))[..., None]
    ic *= (1 - .8 * soft(.8, 1., rr))[..., None]; ic *= (.35 + .65 * soft(pupil, pupil + .12, rr))[..., None]
    a = soft(pupil - .025, pupil + .025, rr + wob((2, 5, 9), .012))[..., None]; ic = ic * a + np.array([.004, .004, .005]) * (1 - a)
    e = soft(.93, 1.07, rr + wob((4, 9), .012))[..., None]; c = ic * (1 - e) + c * e
    if cloud: q = (cloud * (1 - soft(.8, 1.15, rr)))[..., None]; c = c * (1 - q) + np.array([.62, .68, .68]) * q      # one gone milky
    c = np.clip(c, 0, 1); s = np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055); f = '/tmp/room3d-tex/eye-%d.png' % n; Image.fromarray((s * 255).astype(np.uint8)).save(f); return f

def eye(n, r, iris, pupil=.36, cloud=0.):
    """one eye at the origin, looking down -z of its own; returns the object"""
    nu, nv = 40, 30; vs, fs, uv = [], [], []
    ths = np.r_[np.linspace(.035, .66, 12), np.linspace(.76, math.pi - .2, nv - 12)]
    prof = [(r * (1 + .075 * max(0, 1 - (t / .62) ** 2)), t) for t in ths]; pts = [(k * math.sin(t), -k * math.cos(t), t) for k, t in prof]
    pts += [(r * .2, r * 1.0, 2.99), (r * .165, r * 1.18, 3.03), (r * .15, r * 1.42, 3.06), (r * .175, r * 1.5, 3.09), (r * .1, r * 1.47, 3.12), (.00001, r * 1.44, 3.14)]     # the nerve, cut short
    for (q, z, t) in pts:
        for i in range(nu + 1):
            a = i / nu * 2 * math.pi; k = 1 + (.12 * math.sin(3 * a + n) if t > 3.0 else 0); bend = max(0, z / r - 1) ** 1.5 * r * .5; vs.append((q * k * math.cos(a) + bend, q * k * math.sin(a), z)); uv.append((i / nu, .95 - .9 * t / math.pi))                       # a margin at top and bottom, or the picture's far edge bleeds into the pupil
    m_ = nu + 1
    for j in range(len(pts) - 1):
        for i in range(nu): fs.append((j * m_ + i, j * m_ + i + 1, (j + 1) * m_ + i + 1, (j + 1) * m_ + i))
    fs.append(tuple(range(nu - 1, -1, -1)))                                                                 # the middle of the pupil: one small face, not a fan of slivers, which caught the light as a star
    me = bpy.data.meshes.new('turned-eye'); me.from_pydata(vs, [], fs); lay = me.uv_layers.new(name='UVMap')
    for l in me.loops: lay.data[l.index].uv = uv[l.vertex_index]
    for p in me.polygons: p.use_smooth = True
    m = R.mat('eye%d' % n, (1, 1, 1), rough=.13, coat=0 if GLB else .6); m.use_backface_culling = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(paint(n, iris, pupil, cloud)); nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    me.materials.append(m); o = bpy.data.objects.new('turned-eye', me); bpy.context.collection.objects.link(o); return o

LOOKS = [((.13, .3, .46), .34, 0), ((.22, .1, .035), .42, 0), ((.2, .3, .14), .3, 0), ((.3, .36, .38), .38, .55), ((.3, .17, .05), .33, 0), ((.1, .22, .38), .4, 0), ((.13, .06, .025), .36, 0), ((.26, .34, .3), .3, 0)]
def jar_of_eyes(r=.0205, Rj=.06, h=.176, count=11, seed=5):
    rnd = random.Random(seed); inner = Rj - .0045 - r * 1.03; put = []
    while len(put) < count:                                                                                  # dropped in one at a time, each to the lowest place it can find
        best = None
        for _ in range(2500):
            a = rnd.uniform(0, 6.283); d = inner * math.sqrt(rnd.random()); x, y = d * math.cos(a), d * math.sin(a); z = .008 + r
            for (X, Y, Z) in put:
                dd = (x - X) ** 2 + (y - Y) ** 2; D = 2.04 * r
                if dd < D * D: z = max(z, Z + math.sqrt(D * D - dd))
            if best is None or z < best[2] - 1e-5: best = (x, y, z)
        put.append(best)
    out = []
    for n, (x, y, z) in enumerate(put):
        d = Vector((x, y, 0)); d = d.normalized() if d.length > .006 else Vector((0, -1, 0)); d = d + Vector((rnd.uniform(-.35, .35), -.55 + rnd.uniform(-.2, .2), rnd.uniform(-.1, .45)))       # outward, and a little toward whoever opened the door
        o = eye(n, r, *LOOKS[n % len(LOOKS)]); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.normalized().to_track_quat('-Z', 'Y'); o.location = (x, y, z); out.append(o)
    P = [(0, 0, 1), (Rj - .006, 0, 1), (Rj, .006), (Rj, h * .8), (Rj - .003, h * .88), (Rj - .009, h * .93), (Rj - .009, h, 1)]; g = GL.turn(P, (0, 0, 0), glass(), 48, 3, 'turned-eyejar')
    top = h * .8; b = GL.turn([(0, .005, 1), (Rj - .009, .005, 1), (Rj - .0045, .01), (Rj - .0045, top, 1), (0, top, 1)], (0, 0, 0), brine(), 48, 2, 'turned-eyebrine')
    brass = R.mat('eyelid', (.5, .37, .15), metal=.75, rough=.36); q = Rj - .0065; lid = GL.turn([(q - .002, h - .016, 1), (q + .0015, h - .016, 1), (q + .0015, h - .012), (q, h - .009), (q, h + .003), (q - .004, h + .0065, 1), (0, h + .0065, 1)], (0, 0, 0), brass, 48, 2, 'turned-eyelid')
    return out + [g, b, lid]

def oysters(c, Rj=.05, count=8):
    """shucked oysters in brine: a plump pale belly, a thin grey body round it and a dark frilled edge. c = the middle of the jar's floor"""
    import props_spreads as SP, sdf3d as SD, props_medium as PM
    m = SP.coloured('coldoyster', .2, 0 if GLB else .8); m.use_backface_culling = True; rnd = random.Random(8); out = []; A = lambda P: np.arctan2(P[..., 1] / .62, P[..., 0])
    for k in range(count):
        def f(P, k=k):
            a = A(P); fr = 1 + .05 * np.sin(a * 3 + k) + .035 * np.sin(a * 5 + 2 * k); q = np.sqrt((P[..., 0] / (.0265 * fr)) ** 2 + (P[..., 1] / (.0185 * fr)) ** 2); qc = np.clip(q, 0, 1)
            flat = np.maximum((q - 1) * .014, np.abs(P[..., 2] + .004 * qc ** 2 - .0013 * np.sin(a * 6 + k) * qc ** 3) - .0036 * np.sqrt(np.clip(1.08 - qc ** 2, .02, 1)))
            return SD.U(flat, SD.ell(P, (-.004, .001, .0035), (.0165, .0118, .0075)), .008)
        def col(P, N, k=k):
            a = A(P); q = np.sqrt((P[:, 0] / .0265) ** 2 + (P[:, 1] / .0185) ** 2); c = SP.mix(SP.C(.52, .45, .31), SP.C(.33, .3, .22), np.clip((q - .4) * 1.6, 0, 1)); return SP.mix(c, SP.C(.11, .1, .075), np.clip((q - .8) * 4 + .25 * np.sin(a * 11), 0, .75))
        o = SP.sculpt(f, (-.034, -.026, -.014), (.034, .026, .016), m, 2600, .0014, 'turned-oyster', col); a = k * 2.4 + rnd.uniform(-.3, .3); low = k < 3; d = .0225 if low else rnd.uniform(.012, .0225)      # Marie, 31 Dec: "disburse them a little more in the brine": three settled, the rest adrift, each at its own height and tilt
        out += PM.place([o], (c[0] + d * math.cos(a), c[1] + d * math.sin(a), c[2] + (.0085 + .003 * k if low else .012 + .0128 * (k - 1))), a + 1.57 + rnd.uniform(-.5, .5), (rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), 0) if low else (rnd.choice([-1, 1]) * rnd.uniform(.25, .95), rnd.uniform(-.5, .5), 0))
    return out
