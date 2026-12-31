"""The other ten of the kitchen table's eleven spreads (31 Dec 2026, segment 7), made in the pattern of the first (spread_morning() in props_kitchen.py): Marie, 31 Dec, "The other 10 spreads need to
also be brought into the remade pattern". Each holds what Petunia's line for it says is there (SPREAD in assets/rooms.js), no more.

The table runs along y (north to south) under the east window; a visitor stands on its +x side, so that is the side each thing shows. Turned things come from GL.turn, tubes from CH.tube, fleshy ones are
sculpted (tools/sdf3d.py) and thinned here; every name begins `turned` or `tube` so that roombake doesn't thin them again. What browns, bleeds or fades is painted on the points of the mesh (`Col`),
and the colour bake reads it like any other paint.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
from PIL import Image, ImageDraw
from mathutils import noise
import props_glass as GL
import props_china as CH
import props_medium as PM
import props_hearth as H
import sdf3d as SD

C = lambda *c: np.array(c, float)
def mix(a, b, t): t = np.clip(np.asarray(t, float), 0, 1)[..., None]; return a * (1 - t) + b * t
def nz(P, s=30., seed=0.): return np.array([noise.noise(Vector((p[0] * s + seed, p[1] * s - seed * .7, p[2] * s + seed * 1.3))) for p in P])

def coloured(name, rough=.6, coat=0., tex=None, scale=8, amt=.2, sheen=0.):
    """a material whose colour is painted on the mesh's own points (`Col`), with a scan's grain over it if it is given one"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, (1, 1, 1), rough=rough, coat=coat, tex=tex, scale=scale, amt=amt, sheen=sheen, bump=.15); nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    mx = next((n for n in nt.nodes if n.type == 'MIX' and n.blend_type == 'MULTIPLY'), None) if tex else None
    if mx: nt.links.new(a.outputs['Color'], mx.inputs['A'])
    else: nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    return m

def paint(o, fn):
    """fn(points, normals) -> colours, in the shape's own frame"""
    me = o.data; n = len(me.vertices); P = np.zeros(n * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); N = np.zeros(n * 3); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3); c = np.clip(fn(P, N), 0, 1)
    a = me.color_attributes.get('Col') or me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([c, np.ones((n, 1))], 1).astype(np.float32).ravel()); return o

def sculpt(fn, lo, hi, m, most, step=.005, name='turned-flesh', col=None):
    v, f = SD.mesh(fn, lo, hi, step); o = SD.to_blender(v, f, name); o.data.materials.append(m); PM.few(o, most)
    for p in o.data.polygons: p.use_smooth = True
    return paint(o, col) if col else o

def radial(rings, n, m, name, close=True):
    """a skin over a disc: rings = [fn(angles) -> (radii, heights)] from the middle out"""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); V = []; F = []
    for fn in rings: r, z = fn(a); r = np.broadcast_to(r, a.shape); z = np.broadcast_to(z, a.shape); V += list(zip((r * np.cos(a)).tolist(), (r * np.sin(a)).tolist(), z.tolist()))
    for k in range(len(rings) - 1):
        for i in range(n): j = (i + 1) % n; F.append((k * n + i, (k + 1) * n + i, (k + 1) * n + j, k * n + j))
    if close: V.append((0, 0, float(np.mean([v[2] for v in V[:n]])))); F += [(len(V) - 1, i, (i + 1) % n) for i in range(n)]
    return GL._mesh(V, F, m, (0, 0, 0), True, name)

def T(): return {'nap': os.path.join(TEX, 'nap.png'), **gen_textures()}

# ------------------------------------------------------------------------------------------------------------ what the food lies on, and what cuts it
def board(at, ang, l, w, m, hole=True):
    """a bread board with a neck and a hole to hang it by"""
    h, n = l / 2, .035; pts = [(-h, -w / 2 + .015), (-h + .015, -w / 2), (h - .03, -w / 2), (h, -w / 2 + .03), (h + .012, -n), (h + .085, -n * .8), (h + .1, 0), (h + .085, n * .8), (h + .012, n), (h, w / 2 - .03), (h - .03, w / 2), (-h + .015, w / 2), (-h, w / 2 - .015)]
    o = [H.extrude(pts, .02, m, (0, 0, .0102), 'xy', 'turned-board', .004)]
    if hole: o.append(cyl(.009, .001, (h + .07, 0, .0212), mat('boardhole', (.03, .02, .012), rough=1), verts=12, bevel=0))
    return PM.place(o, at, ang)

def knife(at, ang, l, steel, wood, deep=.03):
    """a cook's knife lying on its side"""
    o = [H.extrude([(0, -deep * .5), (l * .7, -deep * .5), (l * .92, -deep * .1), (l, deep * .42), (0, deep * .5)], .0022, steel, (0, 0, .006), 'xy', 'turned-blade', 0), H.extrude([(-.115, -.013), (-.06, -.009), (0, -.012), (0, .012), (-.06, .012), (-.115, .015)], .016, wood, (0, 0, .0085), 'xy', 'turned-haft', .004)]
    return PM.place(o + [cyl(.003, .0165, (x, 0, .0088), steel, verts=8, bevel=0) for x in (-.03, -.085)], at, ang)

def cleaver(at, ang, steel, wood):
    o = [H.extrude([(0, -.05), (.19, -.056), (.2, -.05), (.2, .042), (.19, .05), (.02, .045), (0, .03)], .004, steel, (0, 0, .008), 'xy', 'turned-blade', .001), PM.rod((0, .012, .012), (-.13, .012, .013), .012, wood, 12, .015), cyl(.009, .001, (.175, .03, .0104), mat('boardhole', (.03, .02, .012), rough=1), verts=12, bevel=0)]
    return PM.place(o, at, ang)

def fork(at, ang, m, l=.18):
    o = [CH.tube(CH.smooth([(-l * .55, 0, .006), (-l * .1, 0, .004), (l * .12, 0, .009)], 4), [.0052, .0028, .003], m, 7, 'tube-fork')] + [CH.tube(CH.smooth([(l * .1, q * .4, .009), (l * .18, q, .007), (l * .4, q, .004)], 3), [.0024, .002, .0011], m, 5, 'tube-tine') for q in (-.0085, -.0028, .0028, .0085)]
    return PM.place(o, at, ang)

def dish(at, r, h, m, rim=None, base=.72, segs=36):
    """a plain round dish with sloping sides and a rolled rim"""
    o = [GL.turn([(0, 0, 1), (r * base, 0, 1), (r * base + .006, .004), (r * .985, h - .004), (r * 1.06, h, 1), (r * 1.06, h + .0035, 1), (r * .97, h + .001), (r * base - .004, .007), (0, .006, 1)], (0, 0, 0), m, segs, 2, 'turned-dish')]
    if rim: o.append(PM.torus(r * 1.06, .0032, (0, 0, h + .0016), rim, seg=segs, minor=6)); o[-1].name = 'turned-rim'
    return PM.place(o, at)

def tray(at, ang, w, d, m, h=.018):
    """a shallow oblong tray with a turned-up edge"""
    o = [box((w, d, .004), (0, 0, .002), m, .001)] + [box((.004, d, h), (s * w / 2, 0, h / 2), m, .0015, rot=(0, s * .28, 0)) for s in (-1, 1)] + [box((w, .004, h), (0, s * d / 2, h / 2), m, .0015, rot=(-s * .28, 0, 0)) for s in (-1, 1)]
    o.append(CH.tube([(x, y, h) for x, y in ((-w / 2 - .003, -d / 2 - .003), (w / 2 + .003, -d / 2 - .003), (w / 2 + .003, d / 2 + .003), (-w / 2 - .003, d / 2 + .003), (-w / 2 - .003, -d / 2 - .003))], [.003] * 2, m, 6, 'tube-edge')); return PM.place(o, at, ang)

def stripe_png():
    p = os.path.join(TEX, 'sp-towel.png'); q = np.random.default_rng(1).normal(0, 1, (420, 480)); im = C(214, 208, 190) * (1 + .035 * q[..., None])
    for a, b in ((.07, .1), (.115, .125), (.875, .885), (.9, .93)): im[int(a * 420):int(b * 420)] = im[int(a * 420):int(b * 420)] * C(.24, .33, .56)
    for a, b in ((.05, .075), (.925, .95)): im[:, int(a * 480):int(b * 480)] = im[:, int(a * 480):int(b * 480)] * C(.32, .4, .62)
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(p); return p

def towel(at, ang, w, d, m, seed=1, lift=.007):
    """a tea towel laid down in a hurry: thin, creased, its edges following the table"""
    nu, nv = 26, 20; r = random.Random(seed); p = [r.uniform(0, 6.3) for _ in range(6)]; V, F, U = [], [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu * 2 - 1, j / nv * 2 - 1; e = max(abs(u), abs(v)) ** 6; z = .0022 + lift * (1 - e * .75) * (.5 + .5 * math.sin(u * 3.1 + v * 1.7 + p[0] + .8 * math.sin(v * 2.3 + p[1]))) ** 3 + lift * .5 * (1 - e) * (.5 + .5 * math.sin(v * 5.3 - u * 1.2 + p[2])) ** 4
            V.append((u * w / 2 * (1 + .025 * math.sin(v * 3 + p[3])), v * d / 2 * (1 + .03 * math.sin(u * 2.6 + p[4])), z))
    for j in range(nv):
        for i in range(nu): a = j * (nu + 1) + i; F.append((a, a + 1, a + nu + 2, a + nu + 1)); U.append([(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)])
    return PM.place([GL._mesh(V, F, m, (0, 0, 0), True, 'turned-towel', U)], at, ang)

# ------------------------------------------------------------------------------------------------------------ food
def onion_png():
    p = os.path.join(TEX, 'sp-onion.png'); r = np.random.default_rng(3); w, h = 512, 256; x = np.interp(np.arange(w), np.arange(0, w + 1, 8), np.append(r.normal(0, 1, w // 8), 0)); y = np.linspace(0, 1, h)[:, None]; k = (.5 + .16 * x + .1 * r.normal(0, 1, w))[None]
    c = C(150, 82, 30) + (C(214, 150, 78) - C(150, 82, 30)) * np.clip(k, 0, 1)[..., None] * np.ones((h, w, 1)); c *= (1 - .5 * np.clip((.12 - y) / .12, 0, 1) - .35 * np.clip((.1 - (1 - y)) / .1, 0, 1))[..., None]; Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(p); return p
def rings_png(name, core, ringc, n=7, rough=.0, seed=1):
    """the cut face of an onion or a beet"""
    p = os.path.join(TEX, 'sp-%s.png' % name); g = np.linspace(-1, 1, 384); X, Y = np.meshgrid(g, g); a = np.arctan2(Y, X); r = np.hypot(X, Y) * (1 + .03 * np.sin(a * 3 + seed) + .02 * np.sin(a * 7)); k = (.5 + .5 * np.cos(r * n * 2 * math.pi)) ** 5; q = np.random.default_rng(seed).normal(0, 1, X.shape)
    c = C(*core) * (1 - k[..., None]) + C(*ringc) * k[..., None]; c = c * (1 + .03 * q[..., None]); Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(p); return p
def _m(name, path, rough, coat=0.):
    m = bpy.data.materials.get(name)
    if not m: m = imgmat(name, path, rough); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = coat
    return m

def onion(at, r, seed=0):
    k = r / .036; m = _m('onionskin', onion_png(), .38, .3); rd = random.Random(seed)
    o = [GL.turn([(p[0] * k, p[1] * k) + tuple(p[2:]) for p in ((.001, .003, 1), (.012, 0), (.03, .012), (.0365, .03), (.029, .05), (.012, .061), (.0045, .07), (.003, .083), (.0055, .09, 1), (0, .09, 1))], (0, 0, 0), m, 20, 2, 'turned-onion', uv=(0, .09 * k))]
    return PM.place(o, (at[0], at[1], at[2] + (.006 if seed % 2 else 0)), rd.uniform(0, 6), (rd.uniform(-.25, .25), rd.uniform(-.2, .2), 0) if seed % 3 else (0, 0, 0))
def half_onion(at, r, ang):
    a = GL.turn([(0, -r * .82, 1), (r * .5, -r * .7), (r * .93, -r * .3), (r, 0, 1), (0, 0, 1)], (0, 0, 0), _m('onionskin', onion_png(), .38, .3), 22, 2, 'turned-half', uv=(-r, 0)); b = PM.disc_img(rings_png('onioncut', (232, 226, 196), (186, 178, 130), 6), r * .97, (0, 0, .0006), (0, 0, 0), 'onioncut', .35, 22); b.name = 'turned-cut'
    return PM.place([a, b], (at[0], at[1], at[2] + r * .55), ang, (0, .75, 0))

def crust(P, N, seed=0., lo=(.55, .31, .11), hi=(.23, .085, .022), k=1.):
    """baked: darker where it stands up and faces the fire, floury where it doesn't"""
    t = .32 + .42 * np.clip(N[:, 2], 0, 1) * k + .5 * nz(P, 26, seed) + .25 * nz(P, 90, seed); return mix(C(*lo), C(*hi), t)

def loaf(at, ang, m, l=.27, cut=.075, slices=2):
    """a tin loaf with one end cut, its slices fallen in front of it"""
    h = l / 2; crumb = C(.74, .6, .39)
    def solid(P): d = SD.box(P, (0, 0, .052), (h, .056, .052), .022); d = SD.U(d, SD.ell(P, (0, 0, .092), (h * 1.03, .069, .046)), .018); return SD.S(d, SD.cap(P, (-h * .8, .004, .146), (h * .8, -.004, .146), .0095), .008)
    def body(P): return np.maximum(solid(P), P[..., 0] - cut)
    def col(P, N): c = crust(P, N, 2.); c = mix(c, C(.62, .4, .17), np.clip((.055 - np.hypot(P[:, 1], (P[:, 2] - .146) * 2.2)) * 60 - 1.6, 0, .7)); return mix(c, crumb * (1 + .1 * nz(P, 160))[:, None], (P[:, 0] > cut - .0035) & (N[:, 0] > .45))
    o = [sculpt(body, (-h - .01, -.09, -.004), (cut + .012, .09, .16), m, 2300, .0045, 'turned-loaf', col)]
    for k in range(slices):
        def sl(P, k=k): return np.maximum(solid(P + np.array([cut - .05, 0, 0])), np.abs(P[..., 0]) - .0062)
        def sc(P, N): return mix(crust(P, N, 5. + k), crumb * (1 + .1 * nz(P, 160, k))[:, None], np.abs(N[:, 0]) > .5)
        s = sculpt(sl, (-.012, -.09, -.004), (.012, .09, .16), m, 900, .0035, 'turned-slice', sc); PM.place([s], (cut + .075 + .055 * k, .012 * (k * 2 - 1), .007 + .012 * (1 - k)), .12 * (k * 2 - 1), (0, 1.36 + .12 * k, 0)); o.append(s)
    return PM.place(o, at, ang)

def beet(at, r, m, seed=0, stub=True, lie=True):
    """a beet with its root and the stumps of its stalks"""
    rd = random.Random(seed); k = r / .04; o = [GL.turn([(p[0] * k, p[1] * k) + tuple(p[2:]) for p in ((.0004, -.034, 1), (.0025, -.02), (.008, -.007), (.026, .008), (.0395, .03), (.036, .053), (.02, .067), (.01, .071, 1), (0, .071, 1))], (0, 0, 0), m, 18, 2, 'turned-beet')]
    for v in o[0].data.vertices: v.co *= 1 + .07 * noise.noise(v.co * (28 / k) + Vector((seed * 3.1, 0, 0)))
    paint(o[0], lambda P, N: mix(C(.055, .006, .016), C(.12, .03, .028), .4 + .9 * nz(P, 55, seed) + .5 * (np.abs(P[:, 2] - .068 * k) < .01 * k)))
    if stub: o += [paint(CH.tube([(math.cos(a) * .004, math.sin(a) * .004, .066 * k), (math.cos(a) * .011, math.sin(a) * .011, .066 * k + rd.uniform(.02, .035))], [.0032, .0026], m, 5, 'tube-stalk'), lambda P, N: np.tile(C(.3, .03, .08), (len(P), 1))) for a in (rd.uniform(0, 1), rd.uniform(2, 3), rd.uniform(4, 5))]
    return PM.place(o, (at[0], at[1], at[2] + r * (.93 if lie else .05)), rd.uniform(0, 6.3), (rd.uniform(1.2, 1.9), 0, 0) if lie else None)
def crumb_disc(r, z):
    p = os.path.join(TEX, 'sp-brownbread.png')
    if not os.path.exists(p):
        import cv2; g = np.random.default_rng(6); n = 384; a = cv2.GaussianBlur(g.normal(0, 1, (n, n)), (0, 0), 1.6) * 3.2; b = cv2.GaussianBlur(g.normal(0, 1, (n, n)), (0, 0), 5) * 9; c = C(134, 84, 48) * (1 + .1 * a + .06 * b)[..., None]; im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for _ in range(17): x, y, q = *g.uniform(40, n - 40, 2), g.uniform(7, 12); d.ellipse((x - q, y - q * .7, x + q, y + q * .7), fill=(46, 22, 16))
        im.save(p)
    o = PM.disc_img(p, r, (0, 0, z + .0004), (0, 0, 0), 'brownbreadcut', .85, 30); o.name = 'turned-crumb'; return o
def beet_slice(at, r, tilt, ang, face, side):
    a = GL.turn([(r * .96, 0, 1), (r, .003), (r * .97, .006, 1)], (0, 0, 0), side, 20, 1, 'turned-edge'); b = PM.disc_img(rings_png('beetcut', (112, 10, 40), (62, 4, 26), 5, seed=4), r * .972, (0, 0, .0061), (0, 0, 0), 'beetcut', .16, 20); b.name = 'turned-cut'; return PM.place([a, b], at, ang, (0, tilt, 0))

def pie(at, r, m, tin, rim, seed=1, vents=5):
    """a raised crust in an enamel dish: crimped edge, steam cuts, a few pastry leaves"""
    o = dish((0, 0, 0), r, .045, tin, rim, .74, 40); n = 72; w = lambda a: .5 + .5 * np.cos(a * 24)
    R_ = [lambda a, q=q: (r * q, .046 + .036 * (1 - q ** 2.4) + .003 * np.sin(a * 3 + seed) * q) for q in (.12, .3, .5, .68, .82, .9)] + [lambda a: (r * .945, .044 + .004 * w(a)), lambda a: (r * 1.0, .052 + .007 * w(a)), lambda a: (r * (1.045 + .018 * w(a)), .051 + .006 * w(a)), lambda a: (r * (1.06 + .016 * w(a)), .044)]
    c = radial(R_, n, m, 'turned-crust'); paint(c, lambda P, N: mix(crust(P, N, seed * 3.7, k=.7), C(.16, .06, .018), np.clip((np.hypot(P[:, 0], P[:, 1]) / r - .93) * 5, 0, .55) * (.4 + .6 * w(np.arctan2(P[:, 1], P[:, 0]))))); o.append(c); dark = mat('piedark', (.06, .018, .01), rough=.4, coat=.4)
    for k in range(vents): a = 2 * math.pi * k / vents + .3; o.append(PM.place([PM.ico(.02, (0, 0, 0), dark, 2, (1.05, .16, .1))], (r * .42 * math.cos(a), r * .42 * math.sin(a), .0765), a)[0]); o[-1].name = 'turned-vent'
    for k in range(4):
        a = math.pi / 2 * k + .8; lf = sculpt(lambda P: SD.ell(P, (0, 0, 0), (.032, .015, .0045)), (-.036, -.02, -.007), (.036, .02, .007), m, 130, .0035, 'turned-leaf', lambda P, N: mix(crust(P, N, 9.), C(.1, .035, .01), (np.abs(P[:, 1]) < .0025) * .8)); PM.place([lf], (r * .13 * math.cos(a), r * .13 * math.sin(a), .0835), a, (0, .1, 0)); o.append(lf)
    return PM.place(o, at, seed * 1.1)

def feathers(L, pts, rnd, l=(.035, .065), w=.0095):
    for (x, y, z) in pts:                                                      # a feather is two slivers end to end: a round-ended vane and its quill, curling up off the table
        a = rnd.uniform(0, 6.3); q = rnd.uniform(*l); b = a + rnd.uniform(-.5, .5); d = (math.cos(a), math.sin(a), rnd.uniform(0, .12)); L.leaf((x, y, z), d, q, w * rnd.uniform(.8, 1.2), .0016, .62, up=(0, 0, 1)); L.leaf((x + d[0] * q * .55, y + d[1] * q * .55, z + d[2] * q * .55), (math.cos(b), math.sin(b), rnd.uniform(.05, .4)), q * .6, w * .8, .0014, .4, up=(0, 0, 1))

def goose(at, ang, skin, white, orange, black, seed=4):
    """a goose on its back, half plucked: the side toward the room is bare, the far side still in feather, the neck and head trailing over the edge of the board"""
    neck = [(0, .15, .075), (.012, .25, .05), (.05, .33, .034), (.12, .375, .027), (.2, .375, .026)]
    def f(P):
        d = SD.ell(P, (0, .0, .087), (.105, .185, .087)); d = SD.U(d, SD.ell(P, (0, .08, .1), (.085, .1, .08)), .03); d = SD.U(d, SD.ell(P, (0, -.17, .06), (.045, .06, .03)), .03)
        for s in (-1, 1): d = SD.U(d, SD.cap(P, (s * .07, -.05, .1), (s * .072, -.15, .145), .045, .021), .02); d = SD.U(d, SD.cap(P, (s * .1, .1, .085), (s * .125, -.02, .05), .027, .017), .015); d = SD.U(d, SD.cap(P, (s * .125, -.02, .05), (s * .11, .07, .032), .016, .009), .01)
        for a, b, r0, r1 in zip(neck, neck[1:], (.036, .026, .021, .019), (.026, .021, .019, .018)): d = SD.U(d, SD.cap(P, a, b, r0, r1), .014)
        return SD.U(d, SD.ell(P, (.225, .372, .03), (.034, .023, .024)), .01)
    bare = lambda P: np.clip((P[:, 0] + .01 + .02 * nz(P, 18, 2)) * 60, 0, 1) * (P[:, 1] < .2 + .03 * nz(P, 30, 5))
    o = [sculpt(f, (-.16, -.25, -.004), (.27, .42, .2), skin, 5200, .006, 'turned-goose', lambda P, N: mix(C(.83, .82, .77), mix(C(.66, .43, .32), C(.4, .17, .14), .3 + 1.1 * nz(P, 26, 1) + .9 * nz(P, 210, 3)), bare(P)))]
    r = random.Random(seed); L = H.Leaves(); me = o[0].data; V = [(v.co.copy(), v.normal.copy()) for v in me.vertices if v.co.x < .0 and v.co.y < .19 and v.co.z > .02]; r.shuffle(V)
    for p, n in V[:330]: d = (Vector((0, -1, 0)) - n * n.dot(Vector((0, -1, 0)))); d = d.normalized() if d.length > .1 else Vector((-1, 0, 0)); L.leaf(p - n * .002, d + n * .22 + Vector((r.uniform(-.3, .3), 0, 0)), r.uniform(.028, .05), .0075, .003, .5, up=n)
    for k in range(9): L.leaf((-.125, .02 - .012 * k, .05 - .002 * k), (-.35 - .03 * k, -1, .02), .15 - .006 * k, .011, .003, .6, up=(0, 0, 1))      # the far wing's long feathers
    for k in range(7): L.leaf((-.03 + .01 * k, -.2, .055), ((k - 3) * .14, -1, .1), .09, .011, .003, .6, up=(0, 0, 1))
    for k in range(5): L.leaf((.03, .06 + .02 * k - .08, .165 - .002 * k), (.2, -1, .3), .02, .004, .002)                                             # a few she hasn't got to on the bare side
    o += L.done(white, 'turned-feathers')
    for s in (-1, 1):
        o.append(CH.tube(CH.smooth([(s * .072, -.145, .143), (s * .075, -.19, .15), (s * .07, -.235, .13)], 3), [.0085, .0065, .008], orange, 8, 'tube-shank')); w = H.extrude([(0, -.006), (.03, -.032), (.068, -.036), (.056, -.018), (.078, 0), (.056, .018), (.068, .036), (.03, .032), (0, .006)], .004, orange, (0, 0, 0), 'xy', 'turned-foot', .001); PM.place([w], (s * .07, -.232, .13), -math.pi / 2 + s * .25, (0, .6, 0)); o.append(w)
    o += [sculpt(lambda P: SD.U(SD.cap(P, (.248, .371, .028), (.3, .37, .019), .0125, .0065), SD.ell(P, (.254, .371, .032), (.014, .012, .012)), .006), (.23, .35, .004), (.31, .39, .05), orange, 260, .004, 'turned-bill')] + [PM.ico(.0042, (.228, .372 + s * .0205, .035), black, 1) for s in (-1, 1)]
    return PM.place(o, at, ang)

def honeycomb_png():
    p = os.path.join(TEX, 'sp-tripe.png'); w, h = 512, 512; s = 64.; Y, X = np.mgrid[0:h, 0:w].astype(float); best = np.full((2,) + X.shape, 1e9)
    r = np.random.default_rng(2)
    for j in range(-1, 11):
        for i in range(-1, 10):
            cx = (i + .5 * (j % 2)) * s; cy = j * 51.2; g = (r.normal(0, 4), r.normal(0, 4)) if 0 < i < 8 and 0 < j < 10 else (0, 0); d = np.hypot(X - cx - g[0], Y - cy - g[1]); lo = d < best[0]; best[1] = np.where(lo, best[0], np.minimum(best[1], d)); best[0] = np.where(lo, d, best[0])
    e = best[1] - best[0]; k = np.clip(e / 24, 0, 1) ** .6; c = C(226, 212, 182) * (1 - k[..., None]) + C(188, 164, 126) * k[..., None]; Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(p); return p
def tripe(at, r, dishm, rim):
    """honeycomb tripe folded into a shallow dish, one end over the edge"""
    o = dish((0, 0, 0), r, .05, dishm, rim, .7, 36); m = _m('honeycombtripe', honeycomb_png(), .3, .5)
    def sheet(nu, nv, fn, k, name):
        V, F, U = [], [], []
        for j in range(nv + 1):
            for i in range(nu + 1): V.append(fn(i / nu * 2 - 1, j / nv * 2 - 1))
        for j in range(nv):
            for i in range(nu): a = j * (nu + 1) + i; q = (a, a + 1, a + nu + 2, a + nu + 1); F.append(q); U.append([(i / nu * k[0], j / nv * k[1]), ((i + 1) / nu * k[0], j / nv * k[1]), ((i + 1) / nu * k[0], (j + 1) / nv * k[1]), (i / nu * k[0], (j + 1) / nv * k[1])])
        return GL._mesh(V, F, m, (0, 0, 0), True, name, U)
    def pile(u, v): q = min(1., math.hypot(u, v)); s = max(abs(u), abs(v)) / max(math.hypot(u, v), 1e-6); x, y = u * s * r * .9, v * s * r * .9; q = math.hypot(x, y) / (r * .9); return (x, y, .024 + .034 * (1 - q ** 3) + .016 * math.sin(x * 62 + 1.6 * math.sin(y * 34)) * (1 - q ** 6))
    def lap(u, v): y = v * .05 + .012 * math.sin(u * 4); x = .02 + (u + 1) / 2 * (r * 1.24 - .02); z = .072 + .012 * math.sin(v * 5 + u * 3) if x < r * .95 else .062 - (x - r * .95) * 1.5 + .008 * math.sin(v * 5 + u * 3); return (x + (.02 * v * v), y, z)
    o += [sheet(34, 34, pile, (3.4, 3.4), 'turned-tripe'), sheet(24, 14, lap, (2.4, 1.2), 'turned-lap')]; return PM.place(o, at, .5)

def fluted_mould(at, r, h, copper, jelly, n=12):
    """a fluted copper jelly mould, full, setting"""
    f = lambda a, k: 1 + k * np.abs(np.cos(a * n / 2)) ** .7; R_ = [lambda a: (r * .3, .0), lambda a: (r * .56 * f(a, .1), .0), lambda a: (r * .6 * f(a, .13), h * .06), lambda a: (r * .66 * f(a, .15), h * .42), lambda a: (r * .78 * f(a, .04), h * .46), lambda a: (r * .82 * f(a, .13), h * .52), lambda a: (r * .88 * f(a, .13), h * .9), lambda a: (r * 1.02, h * .95), lambda a: (r * 1.02, h), lambda a: (r * 1.1, h + .001), lambda a: (r * 1.1, h + .004), lambda a: (r * .99, h + .004), lambda a: (r * .97, h - .02)]
    c = radial(R_, 72, copper, 'turned-mould', False); c.data.flip_normals(); s = radial([lambda a: (r * .3, h - .010), lambda a: (r * .8, h - .0105), lambda a: (r * .94, h - .009), lambda a: (r * .975, h - .006)], 72, jelly, 'turned-jelly'); ring = PM.torus(.016, .0028, (r * 1.1 + .013, 0, h), copper, seg=16, minor=6); ring.name = 'turned-ring'; return PM.place([c, s, ring], at, .3)

def pot(at, r, h, m, inside, stuff, level):
    """an open soup pot with two ears"""
    o = [GL.turn([(0, 0, 1), (r * .93, 0, 1), (r * .98, .012), (r, h * .5), (r, h - .006, 1), (r * 1.035, h - .004), (r * 1.035, h + .004), (r * .985, h + .004, 1)], (0, 0, 0), m, 40, 2, 'turned-pot'), GL.turn([(r * .985, h + .004, 1), (r * .97, h - .006), (r * .96, level - .004, 1)], (0, 0, 0), inside, 40, 1, 'turned-in'), GL.turn([(r * .962, level + .0015, 1), (r * .93, level), (0, level, 1)], (0, 0, 0), stuff, 40, 1, 'turned-soup')]
    o += [CH.tube(CH.smooth([(s * r * .99, -.045, h * .74), (s * (r + .04), -.032, h * .78), (s * (r + .04), .032, h * .78), (s * r * .99, .045, h * .74)], 5), [.0065] * 3, m, 8, 'tube-ear') for s in (-1, 1)]; return PM.place(o, at, .7)

def ladle(at, ang, m, l=.3):
    return PM.place([GL.turn([(0, -.03, 1), (.025, -.026), (.041, -.006), (.043, .002, 1), (.04, .002, 1), (.024, -.022), (0, -.026, 1)], (0, 0, 0), m, 22, 2, 'turned-ladle'), CH.tube(CH.smooth([(.041, 0, 0), (.055, 0, .05), (.07, 0, l * .7), (.076, 0, l), (.062, 0, l + .02), (.052, 0, l + .004)], 5), [.0055, .0045, .004, .004], m, 7, 'tube-ladle')], at, ang, (0, .5, 0))

def roast(at, ang, m, bone, twine):
    """a rib roast, tied, its bones showing"""
    def f(P):
        d = SD.ell(P, (0, 0, .07), (.125, .083, .066)); d = SD.U(d, SD.box(P, (0, 0, .05), (.1, .062, .042), .03), .02)
        for x in (-.066, 0, .066): d = SD.S(d, SD.cap(P, (x, -.1, .115), (x, .1, .115), .0035, .0035), .02)
        return d
    o = [sculpt(f, (-.14, -.1, -.002), (.14, .1, .15), m, 2600, .005, 'turned-roast', lambda P, N: mix(mix(C(.19, .06, .02), C(.035, .012, .007), .35 + .9 * nz(P, 38, 1) + .4 * nz(P, 120, 2)), C(.46, .24, .08), np.clip(nz(P, 24, 8) * 3 - .9, 0, .6) * (N[:, 2] > .3)))]
    for x in (-.09, -.032, .032, .09): o.append(CH.tube(CH.smooth([(x, .055, .075), (x * 1.04, .085, .094), (x * 1.05, .108, .109)], 4), [.0125, .0105, .0125], bone, 9, 'tube-rib'))
    for x in (-.066, 0, .066):
        a = np.linspace(-.35, math.pi + .35, 22); k = .87 if x else 1.; o.append(CH.tube([(x, .0832 * k * math.cos(t), .0685 + .0665 * k * math.sin(t) - .0) for t in a], [.0021] * 2, twine, 5, 'tube-string'))
    return PM.place(o, at, ang)

def potato(at, r, m, seed): return paint(PM.place([PM.ico(r, (0, 0, 0), m, 2, (1.25, .92, .82), .22, seed)], (at[0], at[1], at[2] + r * .72), seed * 1.7)[0], lambda P, N: mix(C(.58, .36, .12), C(.2, .08, .02), .35 + 1.1 * nz(P, 40, seed)))

def skillet(at, ang, r, iron):
    o = [GL.turn([(0, 0, 1), (r * .84, 0, 1), (r * .9, .006), (r, .04, 1), (r * 1.015, .044), (r * .975, .045, 1), (r * .87, .009), (0, .007, 1)], (0, 0, 0), iron, 40, 2, 'turned-skillet'), H.extrude([(0, -.017), (.05, -.012), (.12, -.015), (.15, -.013), (.162, 0), (.15, .013), (.12, .015), (.05, .012), (0, .017)], .013, iron, (r * .97, 0, .036), 'xy', 'turned-handle', .004)]; return PM.place(o, at, ang)

def liver(at, ang, l, m, seed):
    f = lambda P: SD.U(SD.ell(P, (0, 0, .009), (l, l * .55, .011)), SD.ell(P, (l * .35, l * .24, .009), (l * .5, l * .4, .010)), .012); return PM.place([sculpt(f, (-l - .01, -l * .7, -.003), (l + .01, l * .8, .025), m, 420, .0045, 'turned-liver', lambda P, N: mix(C(.17, .045, .03), C(.06, .018, .014), .4 + 1. * nz(P, 34, seed)))], at, ang)

def heart(at, ang, m):
    """a calf's heart on its side: the fat round its shoulders, the vessels over it, the great pipes cut short"""
    vs = [[(.0, .035, .045), (.01, .02, .0), (.004, .0, -.05), (-.004, -.01, -.075)], [(.01, .02, .0), (.03, .012, -.03), (.03, -.002, -.055)], [(-.03, .03, .03), (-.034, .018, -.02), (-.02, .004, -.055)]]
    def f(P):
        d = SD.ell(P, (0, 0, .0), (.056, .047, .068)); d = SD.U(d, SD.ell(P, (-.002, -.003, -.045), (.034, .03, .045)), .03); d = SD.U(d, SD.ell(P, (.036, .008, .046), (.03, .026, .023)), .012); d = SD.U(d, SD.ell(P, (-.038, .01, .044), (.026, .026, .021)), .012)
        d = SD.U(d, SD.cap(P, (.004, .004, .05), (.016, .006, .105), .021, .0185), .008); d = SD.U(d, SD.cap(P, (-.014, -.004, .05), (-.03, -.004, .092), .016, .0135), .007)
        d = SD.S(d, SD.cap(P, (.0125, .006, .088), (.018, .006, .13), .0125), .003); return SD.S(d, SD.cap(P, (-.027, -.004, .078), (-.036, -.004, .11), .0088), .003)
    def col(P, N):
        c = mix(C(.17, .02, .02), C(.075, .009, .012), .4 + .9 * nz(P, 40, 3)); fat = np.clip(1.15 - np.abs(P[:, 2] - .034 - .008 * nz(P, 30, 6)) / .017, 0, 1); q = np.full(len(P), 1.)
        for L in vs:
            A = [np.array(v) for v in L]
            for a, b in zip(A, A[1:]): t = np.clip(((P[:, [0, 2]] - a[[0, 2]]) @ (b - a)[[0, 2]]) / ((b - a)[[0, 2]] @ (b - a)[[0, 2]]), 0, 1); q = np.minimum(q, np.linalg.norm(P[:, [0, 2]] - a[[0, 2]] - t[:, None] * (b - a)[[0, 2]], axis=1))
        fat = np.maximum(fat, np.clip(1.6 - q / .0035, 0, 1) * (P[:, 1] > -.01) * .8); c = mix(c, C(.62, .46, .25), fat * .8); return mix(c, C(.62, .36, .28), np.clip((P[:, 2] - .066) * 60, 0, 1))
    o = sculpt(f, (-.08, -.06, -.1), (.08, .06, .118), m, 3400, .0038, 'turned-heart', col); return PM.place([o], (at[0], at[1], at[2] + .034), ang, (-1.45, 0, 0))

def tied_jar(at, r, h, glass, water, cloth, twine, level):
    """a wide glass jar with muslin tied over its mouth"""
    out = [(0, 0, 1), (r * .92, 0, 1), (r, .008), (r, h * .84), (r * .84, h * .93), (r * .82, h * .97), (r * .87, h, 1), (r * .83, h, 1)]; o = [GL.turn(out, (0, 0, 0), glass, 36, 3, 'turned-jar'), GL.drink(out, level, (0, 0, 0), water, .0065, .008, 3, 36)]; o[-1].name = 'turned-water'
    if cloth: k = r * .87; o += [radial([lambda a: (k * .4, h + .004), lambda a: (k * .96, h + .0035), lambda a: (k * 1.03, h - .004), lambda a: (k * 1.0, h - .02), lambda a: (k * (1.12 + .1 * np.sin(a * 11)), h - .038 + .004 * np.sin(a * 7)), lambda a: (k * (1.2 + .13 * np.sin(a * 11)), h - .055 + .006 * np.sin(a * 5))], 66, cloth, 'turned-muslin')] + [PM.torus(k * 1.03, .0022, (0, 0, h - .019), twine, seg=30, minor=5)]; o[-1].name = 'turned-tie'
    return PM.place(o, at)

def leech(pts, r, m): return CH.tube(CH.smooth(pts, 4), [r * .45, r * .85, r, r * .9, r * .55, r * .7], m, 8, 'tube-leech')

def bone(at, ang, l, r, m, bend=0.):
    """a small long bone: a shaft and two knuckled ends"""
    o = GL.turn([(0, -l / 2, 1), (r * 1.3, -l / 2 + r * .3), (r * 1.55, -l / 2 + r * 1.3), (r * .8, -l / 2 + r * 3.6), (r * .72, 0), (r * .78, l / 2 - r * 3.4), (r * 1.4, l / 2 - r * 1.2), (r * 1.15, l / 2 - r * .3), (0, l / 2, 1)], (0, 0, 0), m, 8, 1, 'turned-bone')
    for v in o.data.vertices: v.co.x *= 1 + .35 * min(1, abs(v.co.z) / (l * .45)) ** 4; v.co.x += bend * (1 - (2 * v.co.z / l) ** 2)
    return PM.place([o], (at[0], at[1], at[2] + r * 1.2), ang, (0, math.pi / 2, 0))[0]

def marrow(at, ang, r, h, bonem, mar, lie=False):
    o = [GL.turn([(r * .5, 0, 1), (r * .97, 0, 1), (r, .004), (r * .93, h * .5), (r * 1.02, h - .004), (r * .98, h, 1), (r * .56, h, 1), (r * .52, h - .006)], (0, 0, 0), bonem, 20, 2, 'turned-marrow'), GL.turn([(r * .58, h - .006, 1), (r * .5, h - .002), (r * .2, h + .0025), (0, h + .002, 1)], (0, 0, 0), mar, 16, 2, 'turned-pith'), GL.turn([(0, .003, 1), (r * .3, .002), (r * .6, .005, 1)], (0, 0, 0), mar, 16, 1, 'turned-pith')]
    for q in o:
        for v in q.data.vertices: v.co.x *= 1.14 + .1 * math.sin(math.atan2(v.co.y, v.co.x) * 2 + ang)
    return PM.place(o, (at[0], at[1], at[2] + (r if lie else 0)), ang, (0, math.pi / 2, 0) if lie else None)

def tag_png(words):
    p = os.path.join(TEX, 'sp-tag.png'); im = Image.new('RGB', (512, 280), (214, 194, 148)); d = ImageDraw.Draw(im); f = GL.FELL('r', 104); d.text((256 - d.textlength(words, font=f) / 2, 88), words, font=f, fill=(120, 12, 14)); d.line((60, 222, 452, 216), fill=(120, 12, 14), width=6); d.ellipse((244, 14, 268, 38), fill=(60, 44, 24)); im.save(p); return p
def tag(words, at, ang, paper, stick, twine):
    """a luggage tag on a skewer, leaning back so it can be read"""
    o = [PM.rod((0, 0, 0), (0, 0, .13), .002, stick, 6), plane_img(tag_png(words), .105, .0575, (0, -.0042, .108), (math.pi / 2 - .35, 0, 0), name='label-tag', rough=.8)]; b = box((.108, .0014, .0605), (0, -.0024, .1082), paper, 0, rot=(-.35, 0, 0)); return PM.place(o + [b, PM.torus(.006, .0012, (0, -.003, .131), twine, rot=(math.pi / 2, 0, 0), seg=12, minor=4)], at, ang + math.pi / 2)

# ------------------------------------------------------------------------------------------------------------ the ten
def spreads(tx, ty, T0, w):
    """{name: parts}. w = the china's materials (CH.ware())"""
    X = gen_textures(); M = lambda n, c, **k: bpy.data.materials.get(n) or mat(n, c, **k); at = lambda x, y, z=0.: (tx + x, ty + y, T0 + z); rd = random.Random(8); S = {}
    baked = coloured('bakedcrust', .62, 0., X['nap'], 9, .22); flesh = coloured('kitchenflesh', .34, .45); rootm = coloured('beetroot', .5, .15, X['plaster'], 9, .2); skin = coloured('gooseskin', .62, .05, X['nap'], 22, .3)
    elm = M('breadboard', (.4, .25, .12), rough=.7, tex=X['wood'], scale=2.2, amt=.45); steel = M('knifesteel', (.46, .47, .48), metal=.95, rough=.28, tex=X['scratch'], scale=6, amt=.25); haft = M('knifehaft', (.11, .05, .025), rough=.45, tex=X['woodv'], scale=5, amt=.4)
    white = M('featherwhite', (.84, .83, .79), rough=.95, sheen=.5); orange = M('goosefoot', (.72, .27, .035), rough=.45, coat=.2); black = M('goosebead', (.01, .01, .01), rough=.08, coat=1.); enam = M('pieenamel', (.8, .81, .78), rough=.16, coat=.8); navy = M('enamelblue', (.03, .06, .2), rough=.2, coat=.7)
    cloth = M('teacloth', (.8, .78, .72), rough=.95, sheen=.3, tex=X['nap'], scale=9, amt=.3); tin = M('bakingtin', (.13, .125, .12), metal=.75, rough=.42, tex=X['scratch'], scale=4, amt=.4); nick = M('forknickel', (.6, .6, .58), metal=1, rough=.22); iron = M('castiron', (.05, .05, .054), rough=.33, metal=.8, tex=X['plaster'], scale=3, amt=.18)
    copper = M('copperware', (.62, .27, .13), rough=.24, metal=.95, tex=X['scratch'], scale=3, amt=.2); twine = M('stringm', (.55, .44, .26), rough=.95); bonem = M('drybone', (.72, .64, .47), rough=.6, tex=X['plaster'], scale=12, amt=.25); gran = M('graniteware', (.13, .2, .3), rough=.25, coat=.6, tex=X['plaster'], scale=9, amt=.7)
    glass = GL.glass_m('clearglass-jar', (.8, .87, .85)); muslin = M('muslin', (.72, .68, .56), rough=.95, sheen=.4, tex=X['nap'], scale=7, amt=.3); paper = M('tagpaper', (.72, .62, .42), rough=.95)
    beetside = M('pickledbeet', (.2, .008, .04), rough=.15, coat=.7); butter = M('butter', (.82, .64, .2), rough=.42, coat=.15)

    # pickled beets, a loaf and the butter
    o = board(at(.03, .42), 1.35, .34, .2, elm) + loaf(at(.02, .37, .0205), 1.35, baked, .25, .04) + knife(at(.24, .3), 1.75, .19, steel, haft)
    out = [(0, 0, 1), (.05, 0, 1), (.056, .007), (.056, .125), (.045, .143), (.043, .152), (.048, .16, 1), (.045, .16, 1)]; o += [GL.turn(out, at(-.12, -.42), glass, 32, 3, 'turned-jar'), GL.drink(out, .13, at(-.12, -.42), M('beetbrine', (.13, .004, .03), rough=.12, coat=.6), .005, .008, 3, 32)]; o[-1].name = 'turned-brine'
    for k in range(9): a = k * .75; q = .0505; z = .03 + .0105 * k; o += PM.place([GL.turn([(0, 0, 1), (.017, 0, 1), (.0175, .002), (0, .003, 1)], (0, 0, 0), M('pickleface', (.3, .012, .07), rough=.15, coat=.7), 12, 1, 'turned-pickle')], at(-.12 + q * math.cos(a) * .985, -.42 + q * math.sin(a) * .985, z), a, (0, math.pi / 2 - .15, 0))
    o += CH.plate(at(.08, -.4), .1, w) + [q for k in range(7) for q in beet_slice(at(.045 + .011 * k, -.45 + .017 * k, .014 + .0028 * k), .029, .2, 1.0, None, beetside)] + fork(at(.115, -.36, .022), 1.1, nick, .15)
    o += CH.plate(at(.06, -.02), .085, w) + PM.place([box((.095, .058, .042), (0, 0, .0265), butter, .004), box((.007, .056, .04), (.0555, .004, .0255), butter, .002, rot=(0, .3, 0))], at(.06, -.02), .5); S['morning1'] = o

    # a goose, half plucked, onions and the cleaver
    gx, gy = -.02, -.36; o = board(at(gx, gy), math.pi / 2, .52, .34, elm, False)[:1] + goose(at(gx, gy + .02, .0205), 0., skin, white, orange, black); L = H.Leaves(); r = random.Random(5)
    feathers(L, [(tx + gx + r.gauss(.1, .16), ty + gy + r.gauss(.0, .24), T0 + r.choice((.003, .004))) for _ in range(60)], r); feathers(L, [(tx + r.gauss(-.26, .05), ty + r.gauss(-.3, .12), T0 + r.uniform(.004, .04)) for _ in range(70)], r)
    L.V = [(min(max(x, tx - .45), tx + .45), y, z) for x, y, z in L.V]; o += L.done(white, 'turned-drift')
    for k, (x, y, s) in enumerate(((-.14, .36, .04), (-.06, .42, .036), (-.17, .47, .043), (-.02, .33, .034))): o += onion(at(x, y), s, k)
    o += half_onion(at(.1, .37), .037, .2) + cleaver(at(.2, .52), -1.9, steel, haft); S['midday0'] = o

    # tripe, onions and a jug of milk
    o = tripe(at(.02, -.32), .165, enam, navy)
    for k, (x, y, s) in enumerate(((-.12, .3, .04), (.0, .26, .036), (-.04, .38, .042))): o += onion(at(x, y), s, k + 1)
    o += half_onion(at(.12, .33), .038, .1) + knife(at(.23, .4), 1.7, .14, steel, haft, .024) + CH.jug(at(-.08, .06), w, 2.3, .2) + [cyl(.044, .002, at(-.08, .06, .168), M('milk', (.86, .84, .77), rough=.2, coat=.5), verts=24, bevel=0)]; S['midday1'] = o

    # a meat pie cooling, and a tray of scones
    o = towel(at(.0, -.36), .1, .48, .42, _m('stripedtowel', stripe_png(), .95), 2, .013) + pie(at(.0, -.36, .008), .15, baked, enam, navy, 1) + tray(at(.02, .34), math.pi / 2, .42, .3, tin)
    for k in range(8):
        s = GL.turn([(0, 0, 1), (.031, 0, 1), (.034, .006), (.0325, .014), (.0345, .022), (.032, .031), (.018, .036), (0, .037, 1)], (0, 0, 0), baked, 16, 2, 'turned-scone')
        for v in s.data.vertices: v.co *= 1 + .1 * noise.noise(v.co * 40 + Vector((k * 2.3, 0, 0)))
        paint(s, lambda P, N, k=k: mix(C(.7, .53, .28), C(.3, .12, .03), np.clip((P[:, 2] - .02) * 70, 0, 1) * (.7 + .8 * nz(P, 60, k)))); o += PM.place([s], at(-.055 + .15 * (k % 2) + rd.uniform(-.008, .008), .19 + .1 * (k // 2) + rd.uniform(-.008, .008), .0045), k * 1.3)
    S['afternoon0'] = o

    # a jelly setting in its mould, and beets roasting
    o = fluted_mould(at(-.02, -.36), .12, .13, copper, M('calfsjelly', (.16, .005, .01), rough=.05, coat=1.)) + PM.place([GL.turn([(0, 0, 1), (.018, .002), (.022, .007), (.0195, .0075, 1), (0, .0045, 1)], (0, 0, 0), nick, 18, 2, 'turned-spoon'), CH.tube(CH.smooth([(.02, 0, .007), (.07, 0, .011), (.15, 0, .004)], 4), [.0024, .0024, .0045], nick, 6, 'tube-spoon')], at(.2, -.3), -1.9)
    o += tray(at(.02, .36), math.pi / 2, .46, .32, tin, .04) + [GL.turn([(0, 0, 1), (.1, 0, 1), (.13, .0015), (0, .002, 1)], at(.02, .36, .0042), M('beetjuice', (.1, .006, .02), rough=.1, coat=.8), 24, 1, 'turned-juice')]
    for k, (x, y, s) in enumerate(((-.07, .2, .042), (.03, .22, .038), (.1, .31, .044), (-.01, .34, .04), (-.08, .42, .045), (.05, .45, .04), (.11, .52, .036))): o += beet(at(x, y, .005), s, rootm, k + 1)
    S['afternoon1'] = o

    # the soup pot and the roast
    soup = M('soupbroth', (.34, .15, .04), rough=.12, coat=.7); o = pot(at(-.04, -.38), .155, .18, gran, enam, soup, .15) + ladle(at(-.05, -.4, .149), .7, nick, .25)
    for k in range(15): a, q = k * 2.4, .035 + .0078 * k; o.append(PM.place([box((.017, .013, .009), (0, 0, 0), M(('soupcarrot', 'souponion', 'souphalf')[k % 3], ((.62, .2, .02), (.72, .6, .34), (.3, .32, .08))[k % 3], rough=.3, coat=.4), .002)], at(-.04 + q * math.cos(a), -.38 + q * math.sin(a), .151), a)[0])
    pl = CH.plate((0, 0, 0), .2, w, segs=40); [q.data.transform(Matrix.Scale(1.0, 4, (1, 0, 0)) @ Matrix.Scale(.78, 4, (0, 1, 0))) for q in pl]; o += PM.place(pl, at(.0, .33), math.pi / 2) + roast(at(-.005, .33, .014), math.pi / 2 + .12, coloured('roastcrust', .5, .12, X['plaster'], 9, .3), M('roastbone', (.42, .28, .15), rough=.6), twine)
    for k, (x, y) in enumerate(((.11, .22), (.125, .29), (.12, .37), (.1, .45), (.045, .5), (.05, .17))): o.append(potato(at(x, y, .02), .024, baked, k + 1))
    L = H.Leaves(); r = random.Random(2)
    for sx, sy, a0 in ((-.03, .17, 1.2), (.0, .49, -1.9)):
        for k in range(26): t = k / 26 * .09; a = a0 + r.uniform(-.1, .1); L.leaf((tx + sx + t * math.cos(a0), ty + sy + t * math.sin(a0), T0 + .038), (math.cos(a0 + (1 if k % 2 else -1) * .9), math.sin(a0 + (1 if k % 2 else -1) * .9), .35), .016, .0018)
    o += L.done(M('rosemarysprig', (.1, .16, .06), rough=.8), 'turned-sprig') + fork(at(.27, .4), 1.7, nick, .24); S['evening0'] = o

    # liver and onions in the pan, and a calf's heart on the board
    o = skillet(at(-.03, -.36), .45, .165, iron) + [cyl(.138, .0015, at(-.03, -.36, .0085), M('panfat', (.14, .055, .018), rough=.1, coat=.8), verts=32, bevel=0)]
    for k, (x, y, a) in enumerate(((-.06, .04, .4), (.05, .05, 2.1), (-.01, -.065, 1.2))): o += liver(at(-.03 + x, -.36 + y, .009), a, .06, flesh, k)
    on = M('friedonion', (.52, .27, .06), rough=.3, coat=.5)
    for k in range(13): a = k * 2.4; q = .018 + .0078 * k; t = PM.torus(rd.uniform(.014, .024), .0028, (0, 0, 0), on, seg=14, minor=5, scale=(1, rd.uniform(.6, .95), 1)); t.name = 'turned-ring'; o += PM.place([t], at(-.03 + q * math.cos(a), -.36 + q * math.sin(a), .026 + .003 * (k % 3)), a, (rd.uniform(-.25, .25), rd.uniform(-.2, .2), 0))
    o += board(at(.0, .34), math.pi / 2, .3, .22, elm) + [GL.turn([(0, 0, 1), (.052, 0, 1), (.056, .0008), (0, .0012, 1)], at(.01, .32, .0205), M('heartblood', (.13, .006, .008), rough=.12, coat=.7), 24, 1, 'turned-blood')] + heart(at(-.01, .3, .0205), 2.6, flesh) + knife(at(.21, .28), 1.45, .17, steel, haft, .024); S['evening1'] = o

    # a jar of leeches and the brining crock
    J = (-.02, -.36); r_, lv = .085, .15; lm = M('leechskin', (.028, .03, .016), rough=.14, coat=1.); o = tied_jar(at(*J), r_, .225, glass, M('leechwater', (.2, .22, .12), rough=.1, coat=.3), muslin, twine, lv)
    for k in range(8):
        a0 = -1.1 + k * .42 + .2 * (k % 2); z0 = .03 + (k * 37 % 5) * .026; q = r_ - .0025; Pz = [(a0 + .13 * i * (1 if k % 2 else -1), z0 + .011 * i + .006 * math.sin(i * 1.7 + k)) for i in range(6)]; o.append(leech([at(J[0] + q * math.cos(a), J[1] + q * math.sin(a), z) for a, z in Pz], .0072, lm))
    o.append(leech([at(J[0] + (r_ - .004) * math.cos(a), J[1] + (r_ - .004) * math.sin(a), z) for a, z in ((.3, .15), (.33, .16), (.28, .17), (.34, .181), (.3, .19))], .007, lm))
    K_ = (.0, .28); salt = bpy.data.materials.get('saltglaze0'); import props_cosy as PC; salt = salt or PC.cloth('saltglaze0', H.salt_png(0), rough=.32, sheen=0., bump=.12); o += H.crock(at(*K_), .125, .235, salt, 'jar', None, twine, 1.2, uv=(0, .235))
    o += [cyl(.107, .014, at(K_[0], K_[1], .222), elm, verts=30, bevel=.003), PM.ico(.05, at(K_[0] + .01, K_[1] - .01, .254), M('brinestone', (.24, .23, .21), rough=.85, tex=X['plaster'], scale=6, amt=.6), 3, (1.2, .92, .66), .16, 3)]
    for q in o[-1:]: q.name = 'turned-stone'
    S['night0'] = o

    # a tray of very small bones laid out to dry, marrow bones, and a pie with a tag
    o = tray(at(.05, -.38), math.pi / 2, .44, .32, tin); bx, by = .05, -.38; r = random.Random(3)
    for k in range(9): o.append(bone(at(bx - .1, by - .17 + .0425 * k, .0045), r.uniform(-.08, .08), .076 - .0045 * k, .0048 - .0002 * k, bonem))                          # the long ones by size
    for k in range(12): o.append(bone(at(bx - .035, by - .18 + .0325 * k, .0045), r.uniform(-.15, .15), .042 - .0014 * k, .0036, bonem))
    for k in range(9): o.append(bone(at(bx + .035, by - .17 + .0425 * k, .0045), r.uniform(-.1, .1), .066, .0026, bonem, .011))                                             # ribs
    for k in range(13): t = PM.torus(.0072 - .0002 * k, .003, at(bx + .1, by - .18 + .029 * k, .0075), bonem, seg=9, minor=5); t.name = 'turned-vertebra'; o += [t, box((.004, .015 - .0004 * k, .003), at(bx + .1, by - .18 + .029 * k, .0075), bonem, 0)]
    mr = M('marrowpith', (.55, .2, .13), rough=.4, coat=.3); o += marrow(at(-.1, .02), .3, .03, .085, bonem, mr) + marrow(at(-.02, .045), 1.5, .027, .07, bonem, mr) + marrow(at(.075, .03), 1.9, .028, .1, bonem, mr, True)
    o += pie(at(-.02, .38), .145, baked, enam, navy, 2, 5) + tag('DO NOT', at(.045, .38, .072), .12, paper, elm, twine); S['night1'] = o

    # Saturday night: Boston brown bread and a pot of beans
    slip = M('albanyslip', (.085, .04, .02), rough=.22, coat=.7, tex=X['plaster'], scale=5, amt=.35); bp = M('beanpotclay', (.4, .24, .12), rough=.4, coat=.4, tex=X['plaster'], scale=5, amt=.25); P0 = (-.04, -.32); h = .2
    prof = [(0, 0, 1), (.075, 0, 1), (.082, .006), (.122, .06), (.126, .1), (.105, .15)]; o = [GL.turn(prof[:-1] + [(.119, .125, 1)], at(*P0), bp, 40, 3, 'turned-beanpot'), GL.turn([(.119, .125, 1), (.1, .155), (.083, .175), (.084, .19), (.094, h, 1), (.084, h, 1), (.075, .188), (.074, .172, 1)], at(*P0), slip, 40, 3, 'turned-beanpot')]
    o += [CH.tube(CH.smooth([at(P0[0] + math.cos(a) * q, P0[1] + math.sin(a) * q, z) for q, z in ((.085, .185), (.13, .19), (.15, .155), (.135, .12), (.115, .115))], 5), [.009, .011, .009], slip, 9, 'tube-lug') for a in (1.57,)]
    beanm = M('bakedbean', (.25, .075, .02), rough=.22, coat=.7); o.append(cyl(.075, .004, at(P0[0], P0[1], .172), M('beansauce', (.11, .03, .01), rough=.15, coat=.7), verts=28, bevel=0)); r = random.Random(1)
    for k in range(46): a, q = r.uniform(0, 6.3), .064 * math.sqrt(r.random()); b = PM.ico(.0088, (0, 0, 0), beanm, 1, (1.25, .78, .72)); b.name = 'turned-bean'; o += PM.place([b], at(P0[0] + q * math.cos(a), P0[1] + q * math.sin(a), .175 + r.uniform(0, .005)), r.uniform(0, 3.1), (r.uniform(-.4, .4), 0, 0))
    o += PM.place([box((.05, .036, .016), (0, 0, 0), M('saltpork', (.68, .42, .28), rough=.35, coat=.5), .004)], at(P0[0] + .01, P0[1] - .008, .181), .5)
    o += PM.place([GL.turn([(0, 0, 1), (.072, 0, 1), (.074, .01, 1), (.098, .012, 1), (.098, .018), (.06, .03), (.014, .036, 1), (.012, .046), (.02, .055), (0, .06, 1)], (0, 0, 0), slip, 36, 2, 'turned-lid')], at(.17, -.12, .001), 0., None)
    o += board(at(.0, .4), math.pi / 2 - .1, .36, .19, elm); R_ = .052; ridg = [(R_ * (.972 if k % 2 else 1.), -.115 + .012 * k) for k in range(20)]; bb = GL.turn([(0, -.119, 1), (R_ * .93, -.119)] + ridg + [(R_ * .985, .113, 1)], (0, 0, 0), baked, 30, 1, 'turned-brownbread'); cr = lambda P, N, s=1.: mix(C(.11, .042, .016), C(.2, .085, .032), .4 + .9 * nz(P, 40, s)); paint(bb, cr); face = lambda z, s: crumb_disc(R_ * .985, z)
    o += PM.place([bb, face(.113, 1.)], at(-.01, .46, .0205 + R_ * .985), math.pi / 2 - .1 + math.pi, (0, math.pi / 2, 0))
    for k in range(2): sl = paint(GL.turn([(0, 0, 1), (R_ * .97, 0, 1), (R_, .006), (R_ * .97, .012, 1)], (0, 0, 0), baked, 30, 1, 'turned-round'), cr); o += PM.place([sl, face(.012, 3. + k)], at(.0 + .035 * k, .275 - .045 * k, .0208 + .013 * k), k * 1., (0, .16 * k, 0) if k else None)
    o += knife(at(.22, .42), 1.65, .17, steel, haft); S['saturday'] = o
    for v in S.values():
        for q in v:
            if not q.name.startswith(('turned', 'tube')): q.name = 'turned-' + q.name      # nothing here is thinned again by roombake (the crock came out eight-sided)
    return S

# ------------------------------------------------------------------------------------------------------------ what changes by the day
def apple(at, r, m, seed):
    k = r / .036; o = GL.turn([(0, .008, 1), (.012, .003), (.027, .008), (.0365, .032), (.031, .055), (.014, .063), (.004, .056, 1), (0, .055, 1)], (0, 0, 0), m, 18, 2, 'turned-apple')
    for v in o.data.vertices: v.co *= k
    paint(o, lambda P, N: mix(C(.4, .035, .025), C(.5, .42, .1), np.clip(.5 + 1.3 * nz(P, 18, seed) + .12 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 23), 0, 1) ** 1.6)); s_ = CH.tube([(0, 0, .054 * k), (.003, .001, .074 * k)], [.0014, .0018], mat_('applestalk', (.1, .06, .03)), 5, 'tube-stalk'); return PM.place([o, s_], at, seed * 1.9, (.18 * math.sin(seed), .15 * math.cos(seed * 2), 0))
def mat_(n, c, **k): return bpy.data.materials.get(n) or mat(n, c, **{'rough': .8, **k})

def worktops(hoos, dres, drain, w):
    """three sets of things for the Hoosier's enamel top, the dresser's top and the sink's drainboard. hoos: (where it stands, its turn, its top); dres: ((x, z), y at a fraction of its length); drain: a point"""
    X = gen_textures(); at0, ang, top = hoos; flat = bpy.data.materials['hoosierflat']; yel = bpy.data.materials.get('yellowware') or mat('yellowware', (.62, .43, .13), rough=.25, coat=.6); en = bpy.data.materials['sinkenamel']; tin = bpy.data.materials['tinplate']; steel = mat_('knifesteel', (.46, .47, .48)); haft = mat_('knifehaft', (.11, .05, .025)); navy = mat_('enamelblue', (.03, .06, .2)); elm = mat_('breadboard', (.4, .25, .12)); baked = coloured('bakedcrust'); ap = coloured('appleskin', .3, .45)
    P = lambda o: PM.place(o, at0, ang); O = {}
    pin = [PM.rod((.05, -.24, top + .03), (.38, -.2, top + .03), .028, flat, 14)] + [PM.rod(a, b, .011, flat, 8) for a, b in (((-.03, -.25, top + .03), (.05, -.24, top + .03)), ((.38, -.2, top + .03), (.46, -.19, top + .03)))]
    h0 = pin + [GL.turn([(0, 0, 1), (.06, 0, 1), (.066, .008), (.125, .085), (.135, .1), (.133, .106, 1), (.118, .09), (.058, .014), (0, .012, 1)], (.3, .03, top), yel, 28, 2, 'turned-bowl'), PM.rod((.26, .0, top + .03), (.4, .12, top + .14), .007, flat, 7)]
    # biscuits cut from a sheet of dough
    dough = coloured('biscuitdough', .85); sh = radial([lambda a, q=q: (.125 * q * (1 + .06 * np.sin(a * 3 + 1) + .04 * np.sin(a * 5)), .012 if q < 1 else .002) for q in (.3, .7, .94, 1.)], 40, dough, 'turned-dough'); paint(sh, lambda Q, N: mix(C(.72, .62, .44), C(.8, .75, .64), .5 + nz(Q, 30))); h1 = board((-.2, -.215, top), .06, .3, .25, elm)[:1] + PM.place([sh], (-.2, -.215, top + .0205), .4)
    for k in range(7): c = GL.turn([(0, 0, 1), (.026, 0, 1), (.0275, .006), (.026, .017), (.02, .0185, 1), (0, .0185, 1)], (0, 0, 0), dough, 16, 1, 'turned-biscuit'); paint(c, lambda Q, N, k=k: mix(C(.74, .65, .47), C(.82, .77, .66), .5 + nz(Q, 60, k))); h1 += PM.place([c], (.1 + .068 * (k % 4) + .02 * (k // 4), -.275 + .07 * (k // 4), top + .0008), k * .8)
    h1 += [GL.turn([(.0275, 0, 1), (.0285, .03, 1), (.0275, .03, 1), (.0268, .001, 1)], (-.165, -.25, top + .033), tin, 20, 1, 'turned-cutter'), CH.tube(CH.smooth([(-.19, -.25, top + .062), (-.165, -.25, top + .083), (-.14, -.25, top + .062)], 4), [.003] * 2, tin, 6, 'tube-cutter')]
    # apples for a pie
    h2 = dish((.32, -.12, top), .13, .05, en, navy, .7, 30) + [q for k in range(9) for q in apple((.32 + (.075 * math.cos(k * 1.05) if k < 6 else .03 * math.cos(k * 2.1)), -.12 + (.075 * math.sin(k * 1.05) if k < 6 else .03 * math.sin(k * 2.1)), top + (.012 if k < 6 else .062)), .036, ap, k)] + apple((.08, -.26, top), .037, ap, 11) + apple((.02, -.2, top), .034, ap, 12) + knife((-.12, -.24, top), .25, .11, steel, haft, .018)
    O['hoosier'] = [P(h0), P(h1), P(h2)]
    # the drainboard: a jug; the plates and cups from last night; greens in a colander
    dx, dy_, dz = drain; jug = [GL.turn([(0, 0, 1), (.058, 0, 1), (.064, .01), (.072, .1), (.05, .17), (.046, .2), (.054, .225, 1), (.048, .225, 1), (.041, .2), (.045, .17), (.066, .1), (0, .012, 1)], (dx, dy_ + .02, dz), en, 24, 2, 'turned-jug'), CH.tube(CH.smooth([(dx + .05, dy_ + .02, dz + .188), (dx + .1, dy_ + .02, dz + .168), (dx + .1, dy_ + .02, dz + .078), (dx + .068, dy_ + .02, dz + .048)], 5), [.007] * 3, en, 7, 'tube-handle')]
    d1 = [q for k in range(4) for q in CH.plate((dx + .01 + .003 * k, dy_ + .03, dz + .002 + .0085 * k), .108, w)]
    for k, (x, y) in enumerate(((-.22, .06), (-.13, .09), (-.31, .02))): c = CH.cup((0, 0, 0), w, .8 + k * 2, False); d1 += PM.place(c, (dx + x, dy_ + y, dz + .0615), k * 2.1, (math.pi, 0, 0))
    d2 = dish((dx, dy_ + .01, dz + .012), .115, .085, en, navy, .62, 30) + [GL.turn([(.06, 0, 1), (.066, .014, 1), (.062, .014, 1), (.056, 0, 1)], (dx, dy_ + .01, dz), en, 22, 1, 'turned-foot')]; L = H.Leaves(); r = random.Random(12)
    root = coloured('carrotskin', .55, .1, X['plaster'], 9, .2)
    for k in range(11):                                                      # carrots, scrubbed, their tops cut short
        a = k * 2.4; q = .05 * math.sqrt((k % 6) / 6); l = r.uniform(.12, .155); c = GL.turn([(0, 0, 1), (.0035, .002), (.009, l * .35), (.0145, l * .8), (.0135, l * .96), (.006, l, 1), (0, l, 1)], (0, 0, 0), root, 12, 2, 'turned-carrot')
        for v in c.data.vertices: f = v.co.z / l; v.co.x += .012 * math.sin(f * 2.6 + k)
        paint(c, lambda Q, N, k=k, l=l: mix(mix(C(.62, .19, .02), C(.42, .11, .015), .4 + nz(Q, 60, k)), C(.2, .24, .06), np.clip((Q[:, 2] - l * .95) * 200, 0, 1))); z0 = dz + .032 + .021 * (k // 3); t = Matrix.Translation((dx + q * math.cos(a), dy_ + .01 + q * math.sin(a), z0)) @ Matrix.Rotation(a * 1.3 + .5, 4, 'Z') @ Matrix.Rotation(math.pi / 2 - .16 * (k % 3), 4, 'Y') @ Matrix.Translation((0, 0, -l / 2)); c.data.transform(t); d2.append(c)
        for b in range(4): L.leaf(t @ Vector((0, 0, l * .99)), t.to_3x3() @ Vector((math.cos(b * 1.6) * .35, math.sin(b * 1.6) * .35, 1)), r.uniform(.022, .035), .0022, .002, .4)
    d2 += L.done(mat_('carrottop', (.09, .19, .05), rough=.7), 'turned-greens'); O['drain'] = [jug, d1, d2]
    # the dresser's top: the tea things; a cake under its glass; dried flowers in the jug, and the ginger jar
    (sx, zt), dy = dres; s0 = CH.teapot((sx, dy(.2), zt), w, 2.6) + CH.jug((sx, dy(.62), zt), w, 2.2, .17) + CH.ginger_jar((sx, dy(.9), zt), w)
    cy = dy(.4); st = [GL.turn([(0, 0, 1), (.05, 0, 1), (.052, .005), (.018, .02), (.014, .05), (.03, .064), (.125, .07, 1), (.128, .077), (.122, .0775, 1), (0, .0745, 1)], (sx, cy, zt), w['glaze'], 32, 2, 'turned-stand')]; ck = coloured('cakecrumb', .8); zc = zt + .078
    body = GL.turn([(0, 0, 1), (.088, 0, 1), (.09, .004), (.09, .066), (.086, .07, 1), (0, .07, 1)], (0, 0, 0), ck, 40, 2, 'turned-cake'); bm = bmesh.new(); bm.from_mesh(body.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(math.atan2(f.calc_center_median().y, f.calc_center_median().x) - math.pi) < .42 or abs(math.atan2(f.calc_center_median().y, f.calc_center_median().x) + math.pi) < .42], context='FACES'); bm.to_mesh(body.data); bm.free()
    paint(body, lambda Q, N: mix(C(.12, .045, .018), C(.07, .024, .01), .5 + nz(Q, 60))); a0 = math.pi - .39; cut = []
    for s in (-1, 1): a = math.pi + s * .39; V_ = [(0, 0, 0), (.0885 * math.cos(a), .0885 * math.sin(a), 0), (.0885 * math.cos(a), .0885 * math.sin(a), .07), (0, 0, .07)]; q = GL._mesh([tuple(Vector(V_[0]).lerp(Vector(V_[1]), i / 6) + Vector((0, 0, .07 * j / 8))) for j in range(9) for i in range(7)], [(j * 7 + i, j * 7 + i + 1, j * 7 + i + 8, j * 7 + i + 7)[::-s] for j in range(8) for i in range(6)], ck, (0, 0, 0), False, 'turned-cut'); paint(q, lambda Q, N: mix(mix(C(.2, .085, .035), C(.12, .045, .018), .5 + nz(Q, 150)), C(.75, .68, .52), (np.abs(Q[:, 2] - .035) < .005) * 1.)); cut.append(q)
    st += PM.place([body] + cut, (sx, cy, zc), 0.) + [GL.turn([(.112, 0, 1), (.113, .01), (.108, .09), (.07, .13), (.02, .142), (.014, .145, 1), (.018, .16), (0, .168, 1)], (sx, cy, zc), GL.glass_m('clearglass-dome', (.62, .68, .66)), 32, 2, 'turned-dome')]; s1 = st + CH.jug((sx, dy(.86), zt), w, 2.2, .14)
    s2 = CH.ginger_jar((sx, dy(.16), zt), w) + CH.jug((sx, dy(.66), zt), w, 2.2, .15)
    for k, (kind, l) in enumerate((('yarrow', .2), ('rose', .17), ('lavender', .19))): s2 += PM.place(H.bunch(kind, l, 60 + k), (sx + .008 * math.cos(k * 2.1), dy(.66) + .008 * math.sin(k * 2.1), zt + .1), k * 2., (math.pi - .16, .1 * (k - 1), 0))
    O['tea'] = [s0, s1, s2]
    for v in O.values():
        for q in [q for l in v for q in l]:
            if not q.name.startswith(('turned', 'tube')): q.name = 'turned-' + q.name
    return O

def slate(at, shelf, w):
    """what the pantry's cold slate has on it: a cheese under glass; half a pie; a brawn turned out on a plate"""
    X = gen_textures(); x, y, z = at; en = mat_('pieenamel', (.8, .81, .78), rough=.16, coat=.8); navy = mat_('enamelblue', (.03, .06, .2), rough=.2, coat=.7)
    a = [GL.turn([(0, 0, 1), (.15, 0, 1), (.155, .006), (.15, .014, 1), (0, .014, 1)], at, shelf, 26, 1, 'turned-board'), GL.turn([(0, 0, 1), (.09, 0, 1), (.095, .02), (.09, .07), (0, .075, 1)], (x - .02, y, z + .014), mat('cheesewax', (.55, .42, .12), rough=.5), 20, 2, 'turned-cheese'), GL.turn([(.14, 0, 1), (.142, .01), (.12, .12), (.03, .17), (.014, .175, 1), (.016, .19), (.0, .196, 1)], (x - .02, y, z + .014), GL.glass_m('clearglass-dome', (.62, .68, .66)), 26, 2, 'turned-dome')]
    b = pie(at, .13, coloured('bakedcrust', .62, 0., X['nap'], 9, .22), en, navy, 3, 5); m = coloured('brawnjelly', .16, .7)
    q = sculpt(lambda P: SD.box(P, (0, 0, .04), (.095, .055, .04), .016), (-.11, -.07, -.004), (.11, .07, .09), m, 2400, .0045, 'turned-brawn', lambda P, N: mix(mix(C(.36, .17, .1), C(.55, .36, .27), .5 + 1.3 * nz(P, 48, 2)), C(.2, .07, .035), np.clip(nz(P, 70, 5) * 3 - .5, 0, .8))); c = CH.plate(at, .15, w, segs=30) + PM.place([q], (x, y, z + .011), .3) + [q2 for k in range(2) for q2 in onion((x - .24 - .07 * k, y + .03 * (1 - 2 * k), z), .033, k + 1)]
    return [a, b, c]
