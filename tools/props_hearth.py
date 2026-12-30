"""Things for Celandine's kitchen, 1871 (30 Dec 2026, segment 5 of the rebuild, seventh chat): the great hearth with its crane, bake oven and stew pot; herbs drying in bunches; a settle,
a dresser, a wall of tinctures in her hand, a plank door. The picture room (tools/room3d_celkitchen.py) had stand-ins for nearly all of it: balls for herbs, boxes for a settle.
Everything drawn is drawn in code. Metres throughout; +y is the hearth wall.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_glass as GL
import props_china as CH
import props_cosy as PC
import props_medium as PM
import props_vault as V
import props_furniture as PF
from PIL import Image, ImageDraw
from mathutils import Matrix, Vector

FELL = GL.FELL; HERE = os.path.dirname(os.path.abspath(__file__)); INK = (52, 34, 26)

def put(im, name): p = os.path.join(TEX, 'cel-%s.png' % name); im.save(p); return p

# ---------------------------------------------------------------------------------------------------------------- pictures
def boards_png(name, w, h, tones, plank=.2, vary=.09, seed=1, across=False, px=420, wear=None, butt=2.6, roll=False, joint=.0022):
    """boards, each cut from a different place in the same scanned timber: uneven widths, dark joints, butt ends with two nails. Upright, or `across`. wear(X, Y) lightens where feet have been"""
    g = np.random.default_rng(seed); W_, H = (int(h * px), int(w * px)) if across else (int(w * px), int(h * px)); det = cv2.imread(os.path.join(HERE, 'materials-real', 'woodv_detail.jpg'), 0).astype(np.float32).T; det /= det.mean(); out = np.zeros((H, W_, 3), np.float32); x = 0
    while x < W_:
        bw = int(plank * g.uniform(.78, 1.25) * px); bw = W_ - x if W_ - x < bw * 1.5 else bw; y = -int(g.uniform(0, butt) * px)
        while y < H:
            L = int(butt * g.uniform(.8, 1.3) * px); a, b = max(0, y), min(H, y + L)
            if b > a:
                ox, oy = g.integers(0, det.shape[1]), g.integers(0, det.shape[0]); yy, xx = np.mgrid[a:b, 0:bw]; d = det[(yy + oy) % det.shape[0], (xx + ox) % det.shape[1]]; t = np.array(tones[g.integers(0, len(tones))], np.float32) * g.normal(1, vary)
                e = np.minimum(np.minimum(xx, bw - 1 - xx), np.minimum(yy - y, y + L - 1 - yy) * 1.) / px; q = np.clip((e - joint) / .002, 0, 1); s = 1 - .22 * np.clip(1 - (e - joint) / .009, 0, 1)
                out[a:b, x:x + bw] = t * (1 + .5 * (d - 1))[..., None] * s[..., None] * (.13 + .87 * q)[..., None]
                for ny in (y + int(.035 * px), y + L - int(.035 * px)):
                    if a < ny < b: [cv2.circle(out, (x + int(bw * f), int(ny)), max(1, int(.0042 * px)), (26., 20., 16.), -1, cv2.LINE_AA) for f in (.22, .78)]
            y += L
        x += bw
    out *= (1 + .05 * V._noise(H, W_, int(.3 * px), g))[..., None]
    if across: out = out.transpose(1, 0, 2)[::-1]
    if wear: yy, xx = np.mgrid[0:out.shape[0], 0:out.shape[1]].astype(np.float32) / px; k = np.clip(wear(xx, h - yy) + .1 * V._noise(out.shape[0], out.shape[1], 90, g), 0, 1)[..., None]; out = out * (1 - k * .5) + (out * .55 + np.array((92, 80, 64), np.float32)) * k * .5
    if roll: out = np.roll(out, (out.shape[0] // 2, out.shape[1] // 2), (0, 1))
    return put(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), name)

def limewash_png(name='limewash', m=2.4, px=420, seed=4):
    """lime and yellow ochre on old plaster: brush marks every way, a few hair cracks, smoke creeping down from the ceiling. m metres square, laid on every wall; 2.75 m of wall repeats out of sight"""
    g = np.random.default_rng(seed); N = int(m * px); wrap = lambda a: (a + np.roll(a, N // 2, 0) + np.roll(a, N // 2, 1)) / 3; a = np.zeros((N, N), np.float32)
    for c, k in ((300, .5), (90, .35), (24, .22), (6, .12)): a += k * V._noise(N, N, c, g)
    br = cv2.GaussianBlur(g.normal(0, 1, (N, N)).astype(np.float32), (0, 0), sigmaX=22, sigmaY=1.3); br2 = cv2.GaussianBlur(g.normal(0, 1, (N, N)).astype(np.float32), (0, 0), sigmaX=1.3, sigmaY=20); w = np.clip(.5 + V._noise(N, N, 130, g) * .6, 0, 1); a += 2.2 * (br * w + br2 * (1 - w)); a = wrap(a)
    col = np.array((190, 178, 154), np.float32) * (1 + .055 * a)[..., None]; im = np.clip(col, 0, 255).astype(np.uint8).copy()
    for k in range(7):
        x, y, d = g.uniform(100, N - 100), g.uniform(100, N - 100), g.uniform(0, 6.28); P = [(x, y)]
        for s in range(g.integers(8, 26)): d += g.normal(0, .35); x += 13 * math.cos(d); y += 13 * math.sin(d); P.append((x, y))
        cv2.polylines(im, [np.array(P, np.int32)], False, (148, 134, 110), 1, cv2.LINE_AA)
    return put(Image.fromarray(im), name)

def braid_png(px=1100):
    """a rag rug: strips of old dresses plaited three and three and sewn round and round; one stripe near the edge is ivory silk"""
    g = np.random.default_rng(6); yy, xx = np.mgrid[0:px, 0:px].astype(np.float32); x, y = (xx - px / 2) / (px / 2), (yy - px / 2) / (px / 2); r = np.hypot(x, y); th = np.arctan2(y, x); n = 17; k = np.clip((r * n).astype(int), 0, n); f = r * n - k
    P = [(116, 44, 36), (74, 82, 58), (150, 122, 80), (62, 52, 74), (96, 60, 44), (58, 74, 88), (136, 96, 70), (84, 38, 52)]; out = np.zeros((px, px, 3), np.float32)
    for i in range(n + 1):
        m = k == i; c = [np.array(P[(i * 3 + q * (1 + i % 3)) % 8], np.float32) for q in range(3)]
        if i == n - 2: c = [np.array((206, 196, 168), np.float32)] * 2 + [np.array((186, 172, 140), np.float32)]
        t = th[m] * max(1, round((i + .5) * 2.4)) * 3 / (2 * math.pi) * 1.; v = t + np.abs(f[m] - .5) * 1.5; s = (np.floor(v) % 3).astype(int); u = v - np.floor(v); out[m] = np.array(c)[s] * (1 - .5 * np.abs(u - .5) ** 1.5 * 2)[..., None]
    out *= (1 - .55 * np.clip(1 - np.minimum(f, 1 - f) / .1, 0, 1))[..., None] * (1 + .1 * g.normal(0, 1, (px, px)))[..., None] * (1 + .06 * V._noise(px, px, 40, g))[..., None]
    return put(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), 'braid')

def salt_png(kind, seed=1):
    """salt-glazed stoneware, orange-peel grey, with a flower or a bird's wing brushed on in cobalt; kind 0 flower, 1 a plain band of dashes, 2 a leaf spray"""
    g = np.random.default_rng(seed); w, h = 1200, 420; b = np.array((142, 132, 114), np.float32) * (1 + .05 * V._noise(h, w, 60, g) + .05 * g.normal(0, 1, (h, w)))[..., None]; im = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); c = (38, 52, 104)
    for cx in (300, 900):
        if kind == 0:
            for k in range(6): a = k * math.pi / 3 + .3; d.ellipse((cx + 46 * math.cos(a) - 30, 150 + 40 * math.sin(a) - 24, cx + 46 * math.cos(a) + 30, 150 + 40 * math.sin(a) + 24), fill=c)
            d.ellipse((cx - 17, 134, cx + 17, 166), fill=(150, 140, 122))
        if kind in (0, 2):
            d.line([(cx, 180), (cx + 14, 250), (cx - 6, 340)], fill=c, width=13)
            for s, y, l in ((-1, 250, 100), (1, 236, 110), (-1, 306, 80), (1, 300, 86)): d.polygon([(cx + s * 4, y + 12), (cx + s * l * .5, y - 32), (cx + s * l, y - 14), (cx + s * l * .55, y + 12)], fill=c)
    if kind == 1: [d.line((x, 200 + 10 * math.sin(x), x + 26, 190 + 10 * math.sin(x)), fill=c, width=15) for x in range(0, 1200, 60)]
    return put(im, 'salt%d' % kind)

GLYPH = [[(0, 0, 0, 1), (0, .2, .5, .5)], [(0, 0, .5, 1), (.5, 1, .8, .2)], [(.3, 0, .3, 1), (0, .5, .6, .5), (.3, 1, .7, .8)], [(0, 0, .6, 0), (.3, 0, .3, 1)], [(0, .1, .6, .9), (0, .9, .6, .1)], [(.3, 0, 0, .5), (0, .5, .3, 1), (.3, 1, .6, .5)], [(0, 0, 0, 1), (.4, 0, .4, 1), (0, .5, .4, .5)], [(0, 1, .3, 0), (.3, 0, .6, 1)], [(.1, 0, .1, 1), (.1, .3, .6, .1), (.1, .6, .6, .4)]]
def cipher(d, x0, x1, y, r, ink, s=30, wide=3):
    """a line of her other hand: letters of nobody's alphabet"""
    x = x0
    while x < x1 - s:
        if r.random() < .16: x += s * .7; continue
        for a, b, c, e in GLYPH[r.randrange(9)]: d.line((x + a * s, y + b * s, x + c * s, y + e * s), fill=ink, width=wide)
        x += s * .9

def label_hand(name, rows, w=300, h=230, bg=(216, 202, 164), strange=False):
    """a paper label in a slanting hand; strange = in the script that isn't English"""
    r = random.Random(name); im = Image.new('RGB', (w * 2, h * 2), tuple(int(v * r.uniform(.92, 1.04)) for v in bg)); d = ImageDraw.Draw(im); d.rectangle((12, 12, w * 2 - 13, h * 2 - 13), outline=(120, 92, 64), width=3)
    if strange: [cipher(d, 50, w * 2 - 50, 70 + 100 * k, r, INK, 62, 7) for k in range(max(2, h // 60))]
    else:
        tot = sum(s for _, s in rows) * 1.1; y = h - tot
        for t, s in rows: f = FELL('i', s * 2); q = min(1., (w * 2 - 60) / max(1, d.textlength(t, font=f))); f = FELL('i', s * 2 * q); d.text((w + r.uniform(-8, 8), y + s * 1.1), t, font=f, fill=INK, anchor='mm'); y += s * 2.2
    return put(PM.old(im, len(name)), 'lab-' + ''.join(c for c in name if c.isalnum()))

def receipt_pages():
    """the receipt book, open near the back: tonight's page in plain English, and across from it the cipher"""
    r = random.Random(14); F = FELL; a = Image.new('RGB', (840, 1120), (214, 199, 160)); d = ImageDraw.Draw(a); y = 120
    for t, s in (('For one who will', 78), ('not sleep.', 78), ('', 34), ('Lavender,', 66), ('hops,', 66), ('and a door', 66), ('left open.', 66)): d.text((100 + r.uniform(-6, 6), y), t, font=F('i', s), fill=INK); y += s * 1.32
    P = [(420, 1010), (430, 930), (424, 860)]; d.line(P, fill=(70, 84, 48), width=5)
    for k in range(13): s = 1 if k % 2 else -1; d.ellipse((424 + s * 13 - 11, 842 + k * 9 - 7, 424 + s * 13 + 11, 842 + k * 9 + 7), fill=(94, 78, 124))
    b = Image.new('RGB', (840, 1120), (208, 192, 152)); d = ImageDraw.Draw(b); [cipher(d, 96, r.randint(560, 760), 110 + k * 62, r, INK if k % 6 else (128, 34, 24), 36, 4) for k in range(12)]; d.ellipse((330, 880, 510, 1060), outline=INK, width=5)
    for k in range(8): c, s = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4); d.line((420 + 30 * c, 970 + 30 * s, 420 + 90 * c, 970 + 90 * s), fill=INK, width=4)
    return put(PM.old(a, 3), 'receipt0'), put(PM.old(b, 4), 'receipt1')

def upright_png():
    """the scanned timber stood on end, for posts, doors and panels (the scan's own grain lies along the picture)"""
    p = os.path.join(TEX, 'cel-woodup.png'); cv2.imwrite(p, cv2.imread(os.path.join(HERE, 'materials-real', 'woodv_detail.jpg'), 0).T); return p

# ---------------------------------------------------------------------------------------------------------------- shapes
def extrude(poly, th, m, loc=(0, 0, 0), plane='yz', name='cut', bevel=.004):
    """a board sawn to a shape: poly in (along, up), th thick, standing in the yz or the xz plane, or lying flat ('xy')"""
    f = {'yz': lambda a, b, t: (t, a, b), 'xz': lambda a, b, t: (a, t, b), 'xy': lambda a, b, t: (a, b, t)}[plane]; n = len(poly); vs = [f(a, b, -th / 2) for a, b in poly] + [f(a, b, th / 2) for a, b in poly]; me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); bm = bmesh.new(); bm.from_mesh(me)
    if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .6], offset=bevel, segments=1, affect='EDGES')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4]); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; me.materials.append(m); return o

class Leaves:
    """many little leaves as one mesh: each is a closed sliver with eight faces, so it can be seen from both sides"""
    def __init__(s): s.V, s.F = [], []
    def leaf(s, p, d, l, w, t=None, mid=.45, up=None):
        p = Vector(p); d = Vector(d).normalized(); side = d.cross(up or Vector((.3, .2, 1))); side = side.normalized() if side.length > .05 else Vector((1, 0, 0)); n = side.cross(d).normalized(); t = t or w * .3; c = p + d * l * mid; k = len(s.V)
        s.V += [tuple(p), tuple(c + side * w), tuple(c + n * t), tuple(c - side * w), tuple(c - n * t), tuple(p + d * l)]
        for i in range(4): j = (i + 1) % 4; s.F += [(k, k + 1 + j, k + 1 + i), (k + 5, k + 1 + i, k + 1 + j)]
    def bead(s, p, r, z=1.): s.leaf(Vector(p) - Vector((0, 0, r * z)), (0, 0, 1), 2 * r * z, r, r, .5)
    def done(s, m, name):
        if not s.F: return []
        o = GL._mesh(s.V, s.F, m, (0, 0, 0), True, name); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return [o]

HERBS = {}
def herb_mats(T):
    k = dict(rough=.92, sheen=.3)
    for n, c in dict(stem=(.24, .2, .09), sage=(.2, .235, .15), green=(.13, .17, .06), dry=(.25, .23, .1), dark=(.045, .06, .035), lav=(.17, .115, .27), cream=(.56, .5, .34), yellow=(.5, .32, .05), white=(.62, .59, .5), berry=(.018, .012, .03), rose=(.4, .09, .1), twine=(.4, .3, .16), blackleaf=(.022, .016, .024)).items(): HERBS[n] = mat('herb-' + n, c, **k)

def bunch(kind, L=.3, seed=1, n=None):
    """a bunch of one herb tied at the top and hanging head down from (0, 0, 0)"""
    r = random.Random(seed); st, lf, fl = Leaves(), Leaves(), Leaves(); n = n or {'lavender': 17, 'yarrow': 8, 'tansy': 7, 'sage': 10, 'rosemary': 9, 'feverfew': 9, 'rue': 9, 'night': 6, 'rose': 5}[kind]; lm, fm = {'lavender': ('sage', 'lav'), 'yarrow': ('dry', 'cream'), 'tansy': ('green', 'yellow'), 'sage': ('sage', 'lav'), 'rosemary': ('green', 'lav'), 'feverfew': ('green', 'white'), 'rue': ('sage', 'yellow'), 'night': ('dark', 'berry'), 'rose': ('dry', 'rose')}[kind]
    for i in range(n):
        a = i * 2.4 + r.uniform(-.2, .2); q = math.sqrt((i + .5) / n); sp = q * (.17 if kind == 'lavender' else .24); d = Vector((math.cos(a) * sp, math.sin(a) * sp, -1)).normalized(); l = L * r.uniform(.84, 1.06); o = Vector((math.cos(a) * .009 * q, math.sin(a) * .009 * q, 0)); at = lambda t: o + d * l * t + Vector((0, 0, 0))
        st.leaf(at(0), d, l * .95, .0016, .0016, .3); st.leaf(at(0), Vector((-d.x * 1.3, -d.y * 1.3, 1)), .055 * r.uniform(.7, 1.2), .0017, .0017, .3)
        def spray(t0, t1, k, ll, w, out=.8):
            for j in range(k): t = t0 + (t1 - t0) * (j + r.random() * .6) / k; b = a + r.uniform(-2.2, 2.2); lf.leaf(at(t), d * r.uniform(.35, .9) + Vector((math.cos(b), math.sin(b), 0)) * out, ll * r.uniform(.7, 1.2), w * r.uniform(.8, 1.15))
        if kind == 'lavender':
            for j in range(9): b = j * 2.1; fl.leaf(at(.66 + .036 * j), d + Vector((math.cos(b), math.sin(b), 0)) * .6, .015, .0042, .0042)
            spray(.25, .55, 2, .035, .0022, .3)
        elif kind == 'yarrow':
            c = at(1.)
            for j in range(15): b = j * 2.4; p = c + Vector((math.cos(b), math.sin(b), 0)) * .0105 * math.sqrt(j) + Vector((0, 0, .0012 * j * .3)); fl.bead(p, .0066, .7)
            spray(.2, .85, 7, .05, .0045)
        elif kind == 'tansy':
            for j in range(8): b = j * 2.4; fl.bead(at(.97) + Vector((math.cos(b) * .011 * math.sqrt(j), math.sin(b) * .011 * math.sqrt(j), -.004 * (j % 3))), .0072, .7)
            spray(.2, .9, 9, .05, .0055)
        elif kind == 'sage': spray(.12, 1., 11, .062, .0125)
        elif kind == 'rosemary': spray(.08, 1., 22, .024, .0019, 1.1)
        elif kind == 'feverfew':
            for j in range(3):
                b = a + j * 2.1; c = at(.95) + Vector((math.cos(b), math.sin(b), 0)) * .02
                for w in range(7): e = w * .9; fl.leaf(c, Vector((math.cos(e), math.sin(e), -.3)), .012, .0032, .001)
            spray(.15, .85, 9, .036, .008)
        elif kind == 'rue':
            spray(.1, 1., 20, .022, .0062, 1.); [fl.bead(at(.96) + Vector((r.uniform(-.02, .02), r.uniform(-.02, .02), 0)), .0045) for _ in range(3)]
        elif kind == 'night':
            spray(.1, .95, 9, .075, .0185); [fl.bead(at(r.uniform(.5, .98)) + Vector((r.uniform(-.025, .025), r.uniform(-.025, .025), 0)), .0078) for _ in range(4)]
        elif kind == 'rose':
            for j in range(9): b = j * 2.4; fl.leaf(at(.93), d + Vector((math.cos(b), math.sin(b), 0)) * (.15 + .06 * j), .034, .0125, .003)
            spray(.3, .8, 5, .035, .011)
    o = st.done(HERBS['stem'], 'stems') + lf.done(HERBS[lm], 'leaves') + fl.done(HERBS[fm], 'heads'); o.append(GL.turn([(.013, -.016, 1), (.0175, -.012), (.0185, 0), (.0165, .009), (.012, .013, 1)], (0, 0, 0), HERBS['twine'], 12, 2, 'twine')); return o

def hang(kind, at, L=.3, seed=1, drop=.05, turn=0.):
    """a bunch hung on a loop of twine from `at`"""
    o = bunch(kind, L, seed); PM.place(o, (at[0], at[1], at[2] - drop), turn, (random.Random(seed).uniform(-.07, .07), random.Random(seed + 5).uniform(-.07, .07), 0)); o.append(PM.rod(at, (at[0], at[1], at[2] - drop - .005), .0013, HERBS['twine'], 5)); return o

def plait(at, n, m, neck, r0=.036, seed=1, garlic=False, step=.052):
    """onions or garlic plaited on a cord"""
    r = random.Random(seed); x, y, z = at; o = [CH.tube([(x, y, z), (x + .004, y, z - n * step * .5), (x, y, z - n * step - .02)], [.0065, .008, .005], neck, 7, 'cord')]
    for k in range(n):
        s = r0 * r.uniform(.84, 1.1) * (1 - .15 * k / n); a = k * 2.35 + r.uniform(-.2, .2); L = [(0, 0, 1), (s * .3, .001), (s * .92, s * .5), (s, s * .85), (s * .72, s * 1.4), (s * .24, s * 1.8), (s * .13, s * 2.5, 1), (0, s * 2.5, 1)]; q = GL.turn(L, (0, 0, 0), m, 14, 2, 'bulb')
        if garlic:
            for v in q.data.vertices: b = math.atan2(v.co.y, v.co.x); f = 1 - .1 * abs(math.sin(b * 3.5)) * min(1, v.co.xy.length / s * 1.5); v.co.x *= f; v.co.y *= f
        PM.place([q], (x + math.cos(a) * s * .82, y + math.sin(a) * s * .82, z - .05 - k * step - s), a, (0, -.55, 0)); o.append(q)
    return o

def apple_rings(at, n, m, seed=2):
    """slices of apple threaded on a string, dried brown at the edge"""
    r = random.Random(seed); x, y, z = at; o = [PM.rod(at, (x, y, z - .035 * n - .03), .0012, HERBS['twine'], 5)]
    for k in range(n): o.append(PM.torus(.021 * r.uniform(.85, 1.1), .0095, (x + r.uniform(-.004, .004), y + r.uniform(-.004, .004), z - .04 - .035 * k), m, (r.uniform(-.5, .5), r.uniform(-.5, .5), 0), 15, 6, (1, 1, .55)))
    return o

# ---------------------------------------------------------------------------------------------------------------- the hearth
BX, OX, OH, BF, BK = 1.2, .75, 1.42, 1.78, 2.34                          # half the breast's width, half the opening's, the opening's height, the breast's face, the firebox's back
def breast(D, H, oak, stone):
    """the chimney breast of old brick, one skin thick, with a real firebox in it. Returns (its pieces for the shell, boxes for what is buried in it, tappable pieces)"""
    FY = D / 2; P = lambda n, w, h, s, so, **k: V.imgmat('hearthbrick-' + n, V.brickwork('cel-' + n, w, h, s, so, damp=-1, salts=0., **k), .92)
    so = lambda u, z: np.clip(1 - np.hypot((u - BX) * .55, (z - OH) * 1.) / .95, 0, 1) * .62 * (z > OH - .05) + np.clip(1 - np.abs(np.abs(u - BX) - OX) / .16, 0, 1) * .45 * (z < OH) + np.clip((z - 2.35) / .5, 0, .3)
    f = P('front', 2 * BX, H, 71, so, tint=(1.12, .98, .92)); s = P('side', BK - BF + .06, H, 72, lambda u, z: np.clip((z - 2.3) / .5, 0, .3), tint=(1.12, .98, .92)); b = P('fire', 2 * OX, 1.5, 73, lambda u, z: .62 + .4 * np.clip((z - .25) / .8, 0, 1) + .3 * np.clip(1 - np.abs(u - OX) / .5, 0, 1), tint=(.9, .84, .8)); j = P('jamb', BK - BF, 1.5, 74, lambda u, z: .5 + .45 * np.clip(z / 1.1, 0, 1) + .2 * np.clip(u / .5, 0, 1), tint=(.86, .8, .77)); o = []
    X = [-BX, -OX, -.25, .25, OX, BX]; Z = [0, .7, OH, 2.1, H]; q = [((a, BF, c), (e, BF, c), (e, BF, d), (a, BF, d)) for a, e in zip(X, X[1:]) for c, d in zip(Z, Z[1:]) if not (abs((a + e) / 2) < OX and d <= OH + .001)]
    o.append(V._face('breast', q, f, lambda p: ((p.x + BX) / (2 * BX), p.z / H), lambda c: Vector((0, -1, 0))))
    for x in (-1, 1): o.append(V._face('breast', [((x * BX, BF, c), (x * BX, FY, c), (x * BX, FY, d), (x * BX, BF, d)) for c, d in zip(Z, Z[1:])], s, lambda p: ((p.y - BF) / (FY - BF), p.z / H), lambda c, x=x: Vector((x, 0, 0))))
    o.append(V._face('fireback', [((-OX, BK, c), (OX, BK, c), (OX, BK, d), (-OX, BK, d)) for c, d in ((0, .75), (.75, 1.46))], b, lambda p: ((p.x + OX) / (2 * OX), p.z / 1.5), lambda c: Vector((0, -1, 0))))
    for x in (-1, 1): o.append(V._face('jamb', [((x * OX, BF, c), (x * OX, BK, c), (x * OX, BK, d), (x * OX, BF, d)) for c, d in ((0, .75), (.75, 1.46))], j, lambda p: ((p.y - BF) / (BK - BF), p.z / 1.5), lambda c, x=x: Vector((-x, 0, 0))))
    o.append(V._face('throat', [((-OX, BF, 1.455), (OX, BF, 1.455), (OX, BK, 1.455), (-OX, BK, 1.455))], mat('soot', (.01, .009, .008), rough=1), lambda p: (0, 0), lambda c: Vector((0, 0, -1))))
    # the hearth: three slabs before the fire, two under it, worn and scorched
    st = [box((w, .5, .05), (x, 1.53, .02), stone, .009) for x, w in ((-.72, .66), (0, .765), (.72, .66))] + [box((.744, BK - BF - .004, .046), (x, (BF + BK) / 2 + .001, .018), mat('hearthsoot', (.05, .046, .042), rough=.95, tex=gen_textures()['plaster'], scale=2.2, amt=.6), .006) for x in (-.3745, .3745)]
    # the lintel, an old ship's timber, and the shelf on its three brackets
    dk = mat('lintel', (.1, .062, .036), rough=.72, tex=gen_textures()['wood'], scale=.9, amt=.7, bump=.4); st.append(box((2.06, .19, .24), (0, BF - .03 + .095, OH + .12), dk, .018))
    top = box((2.64, .27, .05), (0, BF - .125, 1.745), oak, .008); st.append(top)
    for x in (-1.08, 0, 1.08): st.append(extrude([(0, 0), (0, -.06), (-.05, -.075), (-.1, -.035), (-.2, 0)][::-1], .06, oak, (x, BF - .031 if abs(x) < 1.03 else BF, 1.72), 'yz', 'bracket', .003))
    solid = [(Vector((-BX, BF, -.1)), Vector((-OX, FY + .2, H + .1))), (Vector((OX, BF, -.1)), Vector((BX, FY + .2, H + .1))), (Vector((-OX - .01, BF, 1.455)), Vector((OX + .01, FY + .2, H + .1))), (Vector((-OX - .01, BK, -.1)), Vector((OX + .01, FY + .2, H + .1)))]
    return o, solid, st

def oven(iron, dark, brick):
    """the bake oven in the right-hand pier: an iron door with a round head on strap hinges, under a ring of bricks on edge"""
    x, z, w, h = .975, .74, .29, .34; y = BF; r = w / 2; A = lambda q, k=14: [(q * math.cos(math.pi * i / k), h - r + q * math.sin(math.pi * i / k)) for i in range(k + 1)]; o = [extrude([(-r - .022, -.02), (r + .022, -.02)] + A(r + .022), .026, dark, (x, y - .006, z), 'xz', 'ovenframe', .003), extrude([(-r, 0), (r, 0)] + A(r), .02, iron, (x, y - .025, z), 'xz', 'ovendoor', .004)]
    for i in range(11): a = math.pi * (i + .5) / 11; q = r + .055; o.append(box((.058, .03, .036), (x + q * math.cos(a), y - .004, z + h - r + q * math.sin(a)), brick, .004, rot=(0, -a, 0)))
    for k in (.07, .23): o += [box((.21, .007, .026), (x + .035, y - .038, z + k), iron, .003), PM.rod((x + r - .002, y - .04, z + k - .024), (x + r - .002, y - .04, z + k + .024), .008, iron, 10), PM.ico(.0065, (x - .05, y - .042, z + k), iron, 1), PM.ico(.0065, (x + .04, y - .042, z + k), iron, 1)]
    o.append(CH.tube(CH.smooth([(x - .105, y - .036, z + .11), (x - .105, y - .072, z + .12), (x - .105, y - .072, z + .19), (x - .105, y - .036, z + .2)], 4), [.006, .0075, .006], iron, 8, 'grip')); return o

def crane(iron, copper, stew, wood):
    """the crane swung in over the fire: its post in two eyes on the left jamb, a curled brace, the trammel with its saw teeth, and the stew pot on three stub feet hung by its bail. Returns (crane, pot)"""
    px, py = -.68, 2.16; hx, hy = .0, 2.04; za = 1.33; tw = lambda P, r, n='bar': CH.tube(P, r, iron, 9, n); d = Vector((hx - px, hy - py, 0)); at = lambda t, z: (px + d.x * t, py + d.y * t, z)
    c = [PM.rod((px, py, .2), (px, py, za + .03), .0155, iron, 12), PM.rod(at(0, za), at(1.16, za), .0125, iron, 10), PM.ico(.02, at(1.17, za), iron, 2), PM.ico(.019, (px, py, za + .04), iron, 2), tw(CH.smooth([at(.0, .72), at(.12, .98), at(.38, 1.2), at(.72, za - .012)], 6), [.0115, .009])]
    c.append(tw(CH.smooth([at(.12, .98), at(.24, .94), at(.26, 1.03), at(.18, 1.05), at(.17, .99)], 5), [.007, .003], 'curl')); c += [box((.07, .036, .03), (px - .035, py, z), iron, .005) for z in (.3, 1.18)]
    c.append(tw(CH.smooth([at(1, za + .014), at(1.03, za + .002), at(1.02, za - .03), at(1, za - .05)], 4), [.007, .006], 'hook')); zt = za - .05
    P = [(0, 0), (.026, 0), (.026, -.13), (0, -.13)] + [(-.004 - .011 * (k % 2), -.13 + .013 * (k + 1)) for k in range(9)]; c.append(extrude(P[::-1], .006, iron, (hx - .012, hy, zt), 'xz', 'trammel', 0))
    # the pot
    zb, S = .7, 1.; R_ = .2; pot = [GL.turn([(0, .0, 1), (.1, .006), (.172, .055), (.2, .14), (.19, .215), (.165, .255), (.178, .285), (.186, .293, 1), (.176, .294, 1), (.157, .26), (.178, .215), (.18, .2, 1)], (hx, hy, zb + .03), iron, 34, 3, 'pot'), GL.turn([(.1725, .236, 1), (.12, .2385), (.05, .237), (0, .239, 1)], (hx, hy, zb + .03), stew, 26, 2, 'stewtop')]
    pot += [PM.torus(.2015, .0045, (hx, hy, zb + .03 + .14), iron, seg=34, minor=6)] + [CH.tube([(hx + .12 * math.cos(a), hy + .12 * math.sin(a), zb + .045), (hx + .15 * math.cos(a), hy + .15 * math.sin(a), zb - .02)], [.016, .0095], iron, 8, 'foot') for a in (.5, 2.6, 4.7)]
    top = zt - .125; pot.append(tw(CH.smooth([(hx - .186, hy, zb + .295), (hx - .192, hy, zb + .33), (hx - .13, hy, top - .05), (hx, hy, top), (hx + .13, hy, top - .05), (hx + .192, hy, zb + .33), (hx + .186, hy, zb + .295)], 6), [.0062, .0062], 'bail')); pot += [PM.torus(.013, .005, (hx + s * .19, hy, zb + .305), iron, (math.pi / 2, 0, 0), 14, 6) for s in (-1, 1)]
    r = random.Random(4); bits = [mat('leek', (.3, .34, .12), rough=.5), mat('barley', (.5, .4, .2), rough=.55), mat('mutton', (.2, .09, .05), rough=.5)]
    for k in range(15): a = k * 2.4; q = .03 * math.sqrt(k + .4); pot.append(PM.ico(.0135 * r.uniform(.7, 1.2), (hx + q * math.cos(a), hy + q * math.sin(a), zb + .2685), bits[k % 3], 1, (1.2, .9, .5)))
    pot += [CH.tube(CH.smooth([(hx + .06, hy - .05, zb + .26), (hx + .12, hy - .13, zb + .36), (hx + .165, hy - .2, zb + .47), (hx + .19, hy - .215, zb + .5), (hx + .205, hy - .2, zb + .48)], 5), [.0055, .0062, .0045], iron, 8, 'ladle')]
    return c, pot

def log_fire(iron, bark, live, dead):
    """apple logs on a pair of andirons over a bed of coals"""
    o = []
    for s in (-1, 1): x = s * .31; o += [CH.tube(CH.smooth([(x - s * .06, 1.745, .046), (x - s * .02, 1.755, .13), (x, 1.76, .19), (x + s * .02, 1.755, .13), (x + s * .06, 1.745, .046)], 4), [.011, .009, .011], iron, 8, 'dogfoot'), PM.rod((x, 1.76, .17), (x, 1.76, .43), .011, iron, 10), PM.torus(.02, .0065, (x, 1.76, .455), iron, (math.pi / 2, 0, 0), 18, 7), box((.024, .46, .024), (x, 1.98, .17), iron, .004), box((.022, .022, .13), (x, 2.2, .105), iron, .003)]
    r = random.Random(9)
    for y, z, yaw, q, l, xx in ((2.17, .245, .05, .062, .98, .01), (2.01, .238, -.07, .056, .9, -.03), (1.88, .226, .1, .046, .8, .05), (2.08, .345, .13, .054, .86, .02), (2.0, .425, -.24, .038, .62, -.06)):
        P = [Vector((-l / 2 + l * t, .013 * math.sin(t * 7 + q * 90), .01 * math.cos(t * 5 + q * 50))) for t in np.linspace(0, 1, 9)]; b = CH.tube(P, [q * .92, q * 1.05, q, q * .9], bark, 12, 'log')
        for v in b.data.vertices: v.co += v.normal * .006 * PM.noise.noise(v.co * 26 + Vector((q * 100, 0, 0)))
        PM.place([b], (xx, y, z), yaw); o.append(b)
    c, h = PM.coals(0, 2.03, .045, .4, .92, live, dead, 5, 64); return o + c, h

def kettle(x, y, z, copper, iron, ang=.5):
    """the copper kettle, on a three-legged trivet at the edge of the hearth"""
    o = [PM.torus(.092, .0065, (0, 0, .062), iron, seg=30, minor=7)] + [CH.tube(CH.smooth([(.09 * math.cos(a), .09 * math.sin(a), .06), (.097 * math.cos(a), .097 * math.sin(a), .03), (.112 * math.cos(a), .112 * math.sin(a), .004)], 3), [.0065, .005], iron, 7, 'leg') for a in (.4, 2.5, 4.6)] + [PM.rod((-.09, 0, .062), (.09, 0, .062), .005, iron, 7), PM.rod((0, -.09, .062), (0, .09, .062), .005, iron, 7)]
    k = .069; o += [GL.turn([(0, 0, 1), (.1, 0, 1), (.112, .008), (.118, .05), (.108, .095), (.074, .13), (.05, .14, 1), (.05, .147, 1), (.045, .148, 1)], (0, 0, k), copper, 36, 3, 'kettle'), GL.turn([(.051, .144, 1), (.048, .151), (.02, .161), (.008, .164, 1), (.007, .172), (.0135, .182), (.008, .191), (0, .193, 1)], (0, 0, k), copper, 28, 2, 'lid')]
    o.append(CH.tube(CH.smooth([(.105, 0, k + .035), (.15, 0, k + .06), (.165, 0, k + .105), (.195, 0, k + .135)], 5), [.0215, .015, .0115, .0095], copper, 12, 'spout')); o += [box((.016, .02, .045), (s * .076, 0, k + .135), copper, .004) for s in (-1, 1)]; o.append(CH.tube(CH.smooth([(-.077, 0, k + .15), (-.082, 0, k + .2), (-.04, 0, k + .25), (.04, 0, k + .25), (.082, 0, k + .2), (.077, 0, k + .15)], 5), [.0055, .0085, .0085, .0055], copper, 9, 'bail')); return PM.place(o, (x, y, z), ang)

def tools(iron, brass, leather, wood):
    """bellows on a peg on the left pier, a poker and a slice leaning under them"""
    x, y = -1.0, BF; P = [(.0, -.2), (.03, -.19), (.06, -.13), (.095, -.04), (.1, .05), (.07, .12), (.028, .15), (.024, .25), (.0, .262)]; full = P + [(-a, b) for a, b in P[-2:0:-1]]; o = [extrude(full, .014, wood, (x, y - .02, 1.02), 'xz', 'bellows'), extrude(full, .014, wood, (x, y - .07, 1.02), 'xz', 'bellows'), extrude([(a * .92, b * (.97 if b < .13 else .5)) for a, b in full], .04, leather, (x, y - .045, 1.02), 'xz', 'bag', .002)]
    o += [CH.tube([(x, y - .045, .84), (x, y - .045, .74), (x, y - .045, .67)], [.018, .012, .0075], brass, 12, 'nozzle'), PM.rod((x, y + .005, 1.255), (x, y - .09, 1.262), .007, wood, 8)] + [PM.ico(.0045, (x + a * .82, y - .078, 1.02 + b * .86), brass, 1) for a, b in full[1:-1:1] if b < .13]
    for dx, k in ((-.13, 0), (.115, 1)):
        a, b = Vector((x + dx, y - .105, .03)), Vector((x + dx * .72, y - .014, .78)); o += [PM.rod(a, b, .0065, iron, 8), PM.torus(.018, .005, tuple(b + Vector((0, -.006, .018))), iron, (math.pi / 2, 0, 0), 16, 6)]
        if k: o.append(box((.075, .006, .11), tuple(a + Vector((0, .0, .045))), iron, .002, rot=(-.12, 0, 0)))
    return o

def alcove_cupboard(cx, FY, w, oak, back, iron):
    """the cupboard built into the corner beside the chimney: a deep one below, a shallower one over it, four panelled doors"""
    return PF.panel_case((w, .36, .88), (cx, FY - .18, 0), 0, oak, back, 2, 1, 'doors', iron, .04, .09) + PF.panel_case((w - .03, .3, 1.24), (cx, FY - .15, .8805), 0, oak, back, 2, 1, 'doors', iron, .07, .012)

def air_holes(t, y, z, dark):
    """holes bored in the top of the pantry door in a diamond, to let the air in"""
    return [cyl(.0085, .003, (t + .034 * (a - b), y, z + .034 * (a + b)), dark, rot=(math.pi / 2, 0, 0), verts=14, bevel=0) for a in (-1, 0, 1) for b in (-1, 0, 1)]

# ---------------------------------------------------------------------------------------------------------------- crocks, baskets, furniture
def crock(loc, r, h, m, kind='jar', cover=None, twine=None, turn=0., uv=None):
    """stoneware thrown on a wheel. kind 'jar' (straight, a rolled lip), 'jug' (round-shouldered, a narrow neck and one handle), 'pot' (wide, two lugs). cover = a cloth tied over it"""
    L = {'jar': [(0, 0, 1), (r * .86, 0, 1), (r * .92, h * .03), (r, h * .3), (r * .97, h * .72), (r * .8, h * .88), (r * .8, h * .92), (r * .87, h * .95), (r * .87, h, 1), (r * .74, h, 1), (r * .72, h * .9, 1), (0, h * .86, 1)], 'jug': [(0, 0, 1), (r * .82, 0, 1), (r * .9, h * .03), (r, h * .32), (r * .93, h * .58), (r * .5, h * .8), (r * .24, h * .88), (r * .22, h * .95), (r * .29, h * .965), (r * .28, h, 1), (r * .17, h, 1), (r * .16, h * .92, 1), (0, h * .92, 1)], 'pot': [(0, 0, 1), (r * .8, 0, 1), (r * .88, h * .05), (r, h * .55), (r * .96, h * .86), (r * 1.03, h * .93), (r * 1.02, h, 1), (r * .9, h, 1), (r * .86, h * .8, 1), (0, h * .76, 1)]}[kind]
    o = [GL.turn(L, (0, 0, 0), m, 26, 2, 'crock', uv)]
    if kind == 'jug': o.append(CH.tube(CH.smooth([(r * .24, 0, h * .93), (r * .62, 0, h * .97), (r * .92, 0, h * .8), (r * .86, 0, h * .62)], 5), [r * .1, r * .09, r * .11], m, 8, 'handle')); o.append(GL.cork(r * .17, (0, 0, h - .004), bpy.data.materials['corkm']))
    if kind == 'pot': o += [CH.tube(CH.smooth([(s * r * .98, -.028, h * .72), (s * r * 1.16, -.02, h * .74), (s * r * 1.16, .02, h * .74), (s * r * .98, .028, h * .72)], 4), [.008, .009, .008], m, 7, 'lug') for s in (-1, 1)]
    if cover:
        n = 40; V_, F = [(0, 0, h + .006)], []; q = r * .87
        for k, (rr, zz) in enumerate(((q * .6, h + .007), (q, h + .002), (q * 1.03, h - .014), (q * 1.02, h - .028), (q * 1.25, h - .055))): V_ += [(rr * (1 + (.05 * math.sin(a * 11) if k == 4 else .012 * math.sin(a * 11) * (k == 3))) * math.cos(a), rr * (1 + (.05 * math.sin(a * 11) if k == 4 else 0)) * math.sin(a), zz + (.006 * math.sin(a * 4) if k == 4 else 0)) for a in [2 * math.pi * i / n for i in range(n)]]
        F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n, 1 + k * n + (i + 1) % n) for k in range(4) for i in range(n)]; o.append(GL._mesh(V_, F, cover, (0, 0, 0), True, 'cover')); o.append(PM.torus(q * 1.035, .0022, (0, 0, h - .026), twine, seg=26, minor=5))
    return PM.place(o, loc, turn)

def basket(loc, m, r=.17, h=.15, ang=0.):
    """a willow basket: rods over and under upright stakes, a plaited rim, a hoop handle"""
    nu, nv = 72, 14; V_, F = [], []
    for j in range(nv + 1):
        t = j / nv; q = r * (.78 + .22 * math.sin(t * 1.5))
        for i in range(nu): a = 2 * math.pi * i / nu; w = .0042 * (1 if (i // 3 + j) % 2 else -1); V_.append(((q + w) * math.cos(a), (q + w) * .82 * math.sin(a), h * t))
    F = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]; o = [GL._mesh(V_, F, m, (0, 0, 0), False, 'weave')]; inn = GL._mesh([(x * .955, y * .955, z) for x, y, z in V_], [f[::-1] for f in F], m, (0, 0, 0), False, 'weave'); o.append(inn)
    ring = [(r * 1.0 * math.cos(a), r * .82 * math.sin(a), h + .004 * math.sin(a * 24)) for a in np.linspace(0, 2 * math.pi, 73)]; o.append(CH.tube(ring, [.0085] * 2, m, 6, 'rim')); o.append(cyl(r * .76, .008, (0, 0, .004), m, verts=36, bevel=0)); o[-1].scale = (1, .82, 1); o.append(CH.tube(CH.smooth([(0, -r * .82, h - .03), (0, -r * .84, h + .06), (0, -r * .5, h + .17), (0, 0, h + .205), (0, r * .5, h + .17), (0, r * .84, h + .06), (0, r * .82, h - .03)], 5), [.0075] * 2, m, 7, 'hoop')); return PM.place(o, loc, ang)

def settle(x0, y0, y1, oak, panel, cush, flat):
    """a high-backed settle against the draught, facing +x: tongued boards behind, winged ends sawn to a curve, a boxed seat with a lid. x0 is its back"""
    w = y1 - y0; cy = (y0 + y1) / 2; prof = [(0, 0), (.47, 0), (.47, .5), (.46, .63), (.41, .69), (.33, .71), (.25, .76), (.215, .86), (.22, 1.0), (.27, 1.14), (.31, 1.26), (.31, 1.36), (.25, 1.43), (0, 1.43)]; o = []
    for y in (y0 + .018, y1 - .018): o.append(extrude(prof, .036, oak, (x0, y, 0), 'xz', 'wing', .006))
    n = 7; iw = w - .072
    for k in range(n): o.append(box((.022, iw / n - .003, 1.4), (x0 + .013, y0 + .036 + (k + .5) * iw / n, .71), panel, .003))
    o += [box((.03, iw, .07), (x0 + .037, cy, 1.385), flat, .006), box((.024, iw, .05), (x0 + .036, cy, .78), flat, .005), box((.07, w + .03, .03), (x0 + .03, cy, 1.442), flat, .008)]
    o += [box((.42, iw, .032), (x0 + .245, cy, .434), flat, .007), box((.024, iw, .37), (x0 + .43, cy, .225), flat, .003), box((.03, iw, .05), (x0 + .437, cy, .065), flat, .004)]
    for k in range(2): o.append(box((.012, iw / 2 - .13, .21), (x0 + .4445, y0 + .036 + iw * (.25 + .5 * k), .24), panel, .007))
    return o + PF.cushion((iw - .05, .37, .055), (x0 + .25, cy, .482), math.pi / 2, cush, .25, 0)

def dresser(x1, y0, y1, oak, back, iron, flat):
    """the dresser against the +x wall (x1): doors, a row of drawers, an open rack over them with a rail to lean plates on"""
    w = y1 - y0; cy = (y0 + y1) / 2; d = .46; a = -math.pi / 2; o = PF.panel_case((w, d, .62), (x1 - d / 2 - .005, cy, 0), a, oak, back, 3, 1, 'doors', iron, 0, .08) + PF.panel_case((w, d, .24), (x1 - d / 2 - .005, cy, .621), a, oak, flat, 3, 1, 'drawers', iron, .05, .004, top_m=flat); z0 = .862; x = x1 - .13
    o += [box((.02, w - .06, 1.2), (x1 - .013, cy, z0 + .6), back, .002)]
    for y in (y0 + .03, y1 - .03): o.append(extrude([(-.115, 0), (.115, 0), (.115, 1.21), (-.08, 1.21), (-.1, 1.12), (-.1, .5), (-.085, .42), (-.115, .3)], .028, oak, (x, y, z0), 'xz', 'side', .004))
    zs = [z0 + .42, z0 + .8]
    for z in zs: o += [box((.2, w - .088, .022), (x + .008, cy, z), flat, .003), box((.012, w - .09, .02), (x - .03, cy, z + .0205), flat, .002)]
    n = 9; sc = [(-w / 2 - .02, .09), (-w / 2 - .02, 0)] + [(-w / 2 + .03 + (w - .06) * k / (n * 6), .022 * abs(math.sin(math.pi * k / 6))) for k in range(n * 6 + 1)] + [(w / 2 + .02, 0), (w / 2 + .02, .09)]
    o += [extrude(sc, .02, flat, (x - .1, cy, z0 + 1.115), 'yz', 'scallop', 0), box((.27, w + .05, .035), (x - .008, cy, z0 + 1.222), flat, .009)]; return o, zs, x

def pewter_plate(y, z, x, r, m, lean=.2):
    """a plate standing on a shelf, leaning back, its face to -x"""
    o = [GL.turn([(0, 0, 1), (r * .62, .001), (r * .72, .012), (r * .97, .018), (r, .02, 1), (r * .99, .024, 1), (r * .72, .017), (r * .62, .006), (0, .005, 1)], (0, 0, 0), m, 34, 2, 'plate')]; bpy.context.view_layer.update(); T = Matrix.Translation((x, y, z + r * math.cos(lean))) @ Matrix.Rotation(-math.pi / 2 + lean, 4, 'Y')
    o[0].matrix_world = T; return o

TINCT = [('Valerian', 'for sleep'), ('Motherwort', 'for the heart'), ('Skullcap', 'for nerves'), ('Black Cohosh', 'for women'), ('Feverfew', 'for the head'), ('Yarrow', 'to stop blood'), ('Mullein', 'for the chest'), ('Horehound', 'for a cough'), ('Rue', 'with care'), ('Comfrey', 'to knit bone'), ('Elder', 'for fever'), ('Wormwood', 'one drop'), ('Hyssop', 'for the throat'), ('Lovage', 'for Mr. Dow'), ('Delphine', ''), ('Hops', 'for Hannah'), ('Angelica', 'keep back'), ('Petunia', 'when she asks'), ('Tansy', 'NOT for tea'), ('Mugwort', 'for dreams')]
def tincture(k, loc, corkm, dark, light_, r):
    """a bottle of something steeped in brandy: brown or green glass, corked, a label in her hand facing -x"""
    kind = ('tall', 'round', 'flask')[k % 3]; g = GL.glass_m('brownglass', (.13, .05, .015)) if k % 5 not in (1, 4) else GL.glass_m('greenglass', (.05, .13, .05)); s = r.uniform(.94, 1.08)
    L = {'tall': [(.034, 0, 1), (.039, .004), (.04, .125), (.034, .148), (.0155, .165), (.0135, .196, 1), (.0185, .199, 1), (.0185, .207, 1), (.011, .207, 1)], 'round': [(.038, 0, 1), (.045, .005), (.0465, .08), (.036, .113), (.016, .128), (.014, .156, 1), (.0195, .159, 1), (.0195, .167, 1), (.0115, .167, 1)], 'flask': [(.03, 0, 1), (.035, .004), (.036, .1), (.031, .122), (.013, .136), (.0115, .162, 1), (.016, .165, 1), (.016, .172, 1), (.0095, .172, 1)]}[kind]; L = [(p[0] * s, p[1] * s) + tuple(p[2:]) for p in L]
    top = max(p[1] for p in L); o = [GL.turn(L, loc, g, 20, 2, 'bottle'), GL.drink(L, top * r.uniform(.4, .6), loc, dark if k % 5 not in (1, 4) else light_, segs=16, n=1), GL.cork(L[-1][0] + .0005, (loc[0], loc[1], loc[2] + top - .002), corkm)]; rr = max(p[0] for p in L)
    a, b = TINCT[k % len(TINCT)]; odd = k % 11 == 6 or k >= len(TINCT) + 6; o.append(GL.wrap(label_hand('odd%d' % k if odd else a + b, [(a, 50)] + ([(b, 34)] if b else []), strange=odd), rr + .0004, L[2][1] * .5 + .006, .056, .066, math.pi + r.uniform(-.16, .16), loc, 'cel%d' % k)); return o

def herb_jar(loc, kind, cloth, twine, seed=1):
    """a wide clear jar of something dried, a cloth tied over it"""
    g = GL.glass_m('clearglass', (.62, .68, .66)); L = [(.036, 0, 1), (.043, .004), (.044, .12), (.038, .135), (.036, .145, 1), (.041, .147, 1), (.041, .155, 1), (.034, .155, 1)]; r = random.Random(seed); f = Leaves()
    for k in range(54): a, q, z = r.uniform(0, 6.28), .031 * math.sqrt(r.random()), .008 + .085 * r.random(); f.leaf((loc[0] + q * math.cos(a), loc[1] + q * math.sin(a), loc[2] + z), (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.5, .5)), .017, .006, .0035)
    o = [GL.turn(L, loc, g, 22, 2, 'jar')] + f.done(HERBS[kind], 'dried'); c = GL.turn([(.054, .118, 1), (.045, .142), (.044, .157), (.03, .161), (0, .162, 1)], loc, cloth, 26, 2, 'cover')
    for v in c.data.vertices:
        if v.co.z < .13: b = math.atan2(v.co.y, v.co.x); v.co.xy *= 1 + .07 * math.sin(b * 9)
    return o + [c, PM.torus(.0455, .002, (loc[0], loc[1], loc[2] + .143), twine, seg=22, minor=5)]

def corner_cupboard(cx, cy, oak, back, iron, a=.8, e=.14, H=2.06):
    """a cupboard across the corner at (cx, cy), the +x -y one"""
    P = [(cx, cy), (cx, cy + a), (cx - e, cy + a), (cx - a, cy + e), (cx - a, cy)]; o = [extrude(P, H, oak, (0, 0, H / 2), 'xy', 'carcase', .004)]; th = -3 * math.pi / 4; k = (a + e) / 2; f = lambda q: (cx - k - q * .7071, cy + k + q * .7071, 0); w = (a - e) * math.sqrt(2) - .03
    for z, h, n in ((.0, .86, .09), (.86, 1.2, .03)): p = f(.021); o += PF.panel_case((w, .04, h - .004), (p[0], p[1], z), th, oak, back, 2, 1, 'doors', iron, 0, n)
    p = f(.0); o.append(box((w + .11, .15, .05), (p[0], p[1], H + .02), oak, .012, rot=(0, 0, th))); return o

def plank_door(BY, t, w, h, oak, frame, iron):
    """the street door in the -y wall: ledged and braced, strap hinges, a thumb latch, a bar"""
    o = []; n = 5; y = BY
    for k in range(n): o.append(box((w / n - .004, .032, h - .012), (t - w / 2 + (k + .5) * w / n, y - .02, h / 2 + .006), oak, .004))
    for z in (.3, 1.05, 1.76): o.append(box((w - .05, .028, .13), (t, y + .0095, z), oak, .006))
    for z0, z1 in ((.37, .98), (1.12, 1.69)): a, b = Vector((t - w / 2 + .1, y + .0085, z0)), Vector((t + w / 2 - .1, y + .0085, z1)); d = b - a; o.append(box((.1, .022, d.length), tuple((a + b) / 2), oak, .005, rot=(0, math.atan2(d.x, d.z), 0)))
    for s in (-1, 1): o.append(box((.12, .15, h + .02), (t + s * (w / 2 + .06), y - .005, h / 2 + .01), frame, .01))
    o.append(box((w + .36, .17, .15), (t, y - .003, h + .085), frame, .012)); o.append(box((w + .02, .16, .035), (t, y - .07, -.012), frame, .003))
    for z in (.3, 1.76): o += [box((.56, .007, .04), (t + w / 2 - .285, y + .0265, z), iron, .003), PM.rod((t + w / 2 - .003, y + .031, z - .045), (t + w / 2 - .003, y + .031, z + .045), .012, iron, 12)] + [PM.ico(.0095, (t + w / 2 - .1 - .13 * k, y + .031, z), iron, 1) for k in range(4)]
    lx = t - w / 2 + .1; o += [box((.05, .008, .22), (lx, y + .001, 1.2), iron, .003), box((.21, .012, .022), (lx + .03, y + .017, 1.29), iron, .003), CH.tube(CH.smooth([(lx, y + .004, 1.28), (lx, y + .05, 1.255), (lx, y + .054, 1.18), (lx, y + .004, 1.13)], 5), [.0085, .0115, .0085], iron, 9, 'latch')]; return o

def rag(words, loc, w, h, ang, tilt):
    """a paper tag propped on the floor, both sides of it paper"""
    im = Image.new('RGB', (620, 420), (212, 196, 154)); d = ImageDraw.Draw(im); y = 60
    for t, s in words: d.text((44, y), t, font=FELL('i', s), fill=INK); y += s * 1.18
    p = put(PM.old(im, 8), 'tag'); o = [box((w, h, .002), (0, 0, -.0012), mat('tagback', (.5, .43, .28), rough=.95), 0), plane_img(p, w, h, (0, 0, .0002), (0, 0, 0), name='lodgertag', rough=.95)]; bpy.context.view_layer.update(); T = Matrix.Translation(loc) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
    for q in o: q.matrix_world = T @ q.matrix_world
    return o
