"""China for the cabinets (28 Dec 2026; Marie: the cups and glasses "looked kind of rough"): blue-printed cups with real handles on saucers, plates stood up at the back, a ginger jar, a jug, a teapot.
The print is drawn here in code: sprays of peonies and leaves in cobalt, with a border of lattice and flowers. Everything takes a place (x, y, z) and materials from ware()."""
import math, os, random
from room3d import *                       # noqa
import props_glass as GL
from PIL import Image

BLUE = [(150, 78, 28), (176, 110, 58), (206, 158, 112), (228, 200, 172)]              # BGR: the print's darkest to palest; the glaze is a very slightly blue white
WHITE = (236, 240, 238)

def _flower(im, x, y, r, rnd, k=0.):
    A = cv2.LINE_AA
    for ring, (q, c) in enumerate(((1., BLUE[2]), (.78, BLUE[1]), (.52, BLUE[0]))):
        n = 9 - ring * 2
        for i in range(n): t = k + ring * .4 + i * 2 * math.pi / n; cv2.ellipse(im, (int(x + r * q * .55 * math.cos(t)), int(y + r * q * .55 * math.sin(t))), (max(1, int(r * q * .5)), max(1, int(r * q * .34))), math.degrees(t), 0, 360, c, -1, A); cv2.ellipse(im, (int(x + r * q * .55 * math.cos(t)), int(y + r * q * .55 * math.sin(t))), (max(1, int(r * q * .5)), max(1, int(r * q * .34))), math.degrees(t), 0, 360, BLUE[0], max(1, int(r / 22)), A)
    cv2.circle(im, (int(x), int(y)), max(1, int(r * .15)), WHITE, -1, A)

def _leaf(im, x, y, t, l, c=1):
    A = cv2.LINE_AA; p = [(x + math.cos(t) * l * u - math.sin(t) * s * l * .24 * math.sin(math.pi * u ** .8), y + math.sin(t) * l * u + math.cos(t) * s * l * .24 * math.sin(math.pi * u ** .8)) for s in (1, -1) for u in (np.linspace(0, 1, 9) if s > 0 else np.linspace(1, 0, 9))]
    cv2.fillPoly(im, [np.array(p, np.int32)], BLUE[c], A); cv2.line(im, (int(x), int(y)), (int(x + math.cos(t) * l * .9), int(y + math.sin(t) * l * .9)), BLUE[3], max(1, int(l / 22)), A)

def _spray(im, x, y, s, rnd):
    A = cv2.LINE_AA
    for q in range(7):
        t = q * .9 + rnd.uniform(-.25, .25); l = s * rnd.uniform(.9, 1.5); ex, ey = x + math.cos(t) * l, y + math.sin(t) * l * .8; m = (int((x + ex) / 2 - math.sin(t) * s * .25), int((y + ey) / 2 + math.cos(t) * s * .25))
        c = np.array([[(1 - u) ** 2 * x + 2 * u * (1 - u) * m[0] + u * u * ex, (1 - u) ** 2 * y + 2 * u * (1 - u) * m[1] + u * u * ey] for u in np.linspace(0, 1, 12)], np.int32); cv2.polylines(im, [c], False, BLUE[0], max(1, int(s / 18)), A)
        for u in (4, 7, 10): _leaf(im, *map(float, c[u]), t + rnd.choice((-1, 1)) * .9, s * rnd.uniform(.35, .55), rnd.choice((0, 1, 1)))
        if q % 2: _flower(im, ex, ey, s * .24, rnd, q)
    _flower(im, x, y, s * .6, rnd)

def _lattice(im, y0, y1, step):
    A = cv2.LINE_AA; h, w = im.shape[:2]; cv2.rectangle(im, (0, y0), (w, y1), BLUE[1], -1); n = max(1, round(w / step)); st = w / n
    for k in range(-2, n + 2): cv2.line(im, (int(k * st), y0), (int(k * st + (y1 - y0)), y1), WHITE, max(1, int(step / 14)), A); cv2.line(im, (int(k * st), y1), (int(k * st + (y1 - y0)), y0), WHITE, max(1, int(step / 14)), A)
    for y in (y0, y1): cv2.line(im, (0, y), (w, y), BLUE[0], max(2, int((y1 - y0) / 10)), A)

def _save(im, name):
    im = im.astype(np.float32); rng = np.random.default_rng(3); im += cv2.GaussianBlur(rng.normal(0, 1, im.shape[:2]).astype(np.float32), (0, 0), 1.2)[..., None] * 9 * (255 - im) / 160; p = os.path.join(TEX, 'china-%s.png' % name); cv2.imwrite(p, np.clip(im, 0, 255).astype(np.uint8)); return p

def band_png(name, w=1536, h=360, n=4, s=74, top=True):
    """the print that goes once round a cup or a jar"""
    im = np.zeros((h, w, 3), np.uint8); im[:] = WHITE; rnd = random.Random(len(name)); big = np.concatenate([im, im, im], 1)
    for k in range(3 * n): _spray(big, (k + .5) * w / n, h * (.6 if top else .52), s, random.Random(k % n))
    im = big[:, w:2 * w].copy(); (_lattice(im, int(h * .045), int(h * .15), h * .11) if top else None); cv2.rectangle(im, (0, int(h * .955)), (w, int(h * .975)), BLUE[0], -1); return _save(im, name)

def disc_png(name, d=900):
    """the print on a plate or a saucer: a bouquet in the middle, a border of lattice broken by flowers"""
    im = np.zeros((d, d, 3), np.uint8); im[:] = WHITE; c = d / 2; ring = np.zeros((90, 2400, 3), np.uint8); ring[:] = WHITE; _lattice(ring, 6, 84, 52)
    y, x = np.mgrid[0:d, 0:d].astype(np.float32); r = np.hypot(x - c, y - c) / c; a = (np.arctan2(y - c, x - c) / (2 * math.pi) + .5) * 2399; m = (r > .74) & (r < .955); im[m] = cv2.remap(ring, a.astype(np.float32), ((r - .74) / .215 * 89).astype(np.float32), cv2.INTER_LINEAR)[m]
    for k in range(6): t = k * math.pi / 3; p = (c + .845 * c * math.cos(t), c + .845 * c * math.sin(t)); cv2.circle(im, (int(p[0]), int(p[1])), int(c * .135), WHITE, -1, cv2.LINE_AA); [_leaf(im, *p, t + 1.57 + s_, c * .16, 1) for s_ in (0, 3.14)]; _flower(im, *p, c * .1, None, k)
    _spray(im, c, c, c * .3, random.Random(2)); cv2.circle(im, (int(c), int(c)), int(c * .62), BLUE[0], 4, cv2.LINE_AA); cv2.circle(im, (int(c), int(c)), int(c * .985), BLUE[0], 9, cv2.LINE_AA); return _save(im, name)

def ware():
    """the materials: glaze (plain white), cup, jar and plate (printed), gilt"""
    def m(name, path): q = bpy.data.materials.get(name) or imgmat(name, path, rough=.16); q.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .7; return q
    g = bpy.data.materials.get('chinaglaze') or mat('chinaglaze', (.84, .87, .86), rough=.16, coat=.7)
    return {'glaze': g, 'cup': m('china-cup', band_png('cup')), 'jar': m('china-jar', band_png('jar', 1536, 900, 3, 170)), 'plate': m('china-plate', disc_png('plate')), 'gilt': bpy.data.materials.get('chinagilt') or mat('chinagilt', (.8, .58, .2), metal=1, rough=.25)}

def tube(pts, rad, m, sides=8, name='tube'):
    """a bent tube through the points (a handle, a spout), its thickness going from one end's to the other's through `rad`"""
    P = [Vector(p) for p in pts]; V, F = [], []; n = len(P); up = Vector((0, 0, 1))
    for k, p in enumerate(P):
        t = (P[min(k + 1, n - 1)] - P[max(k - 1, 0)]).normalized(); a = t.cross(up); a = a.normalized() if a.length > .05 else Vector((1, 0, 0)); a = (P[-1] - P[0]).cross(P[n // 2] - P[0]).normalized() if (P[-1] - P[0]).cross(P[n // 2] - P[0]).length > 1e-7 else a; b = t.cross(a).normalized(); r = np.interp(k / (n - 1), np.linspace(0, 1, len(rad)), rad)
        V += [tuple(p + (a * math.cos(2 * math.pi * i / sides) + b * math.sin(2 * math.pi * i / sides)) * r) for i in range(sides)]
    for k in range(n - 1):
        for i in range(sides): j = (i + 1) % sides; F.append((k * sides + i, k * sides + j, (k + 1) * sides + j, (k + 1) * sides + i))
    o = GL._mesh(V, F, m, (0, 0, 0), True, name); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o

def smooth(pts, n=5):
    """a smooth line through points in space"""
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = [P[1]]
    for i in range(1, len(P) - 2):
        for k in range(1, n + 1): t = k / n; a, b, c, d = P[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out

def ring(r, z, loc, m, t=.0011, segs=24): return GL.turn([(r - t * .2, z - t * 1.6, 1), (r + t * .5, z - t), (r + t * .4, z + t * .5), (r - t, z + t * .5, 1)], loc, m, segs, 1, 'rim')

def handle(loc, face, prof, r, m):
    """an ear-shaped handle: prof = [(out, up), ...] from the top of the cup to the bottom"""
    x, y, z = loc; return tube(smooth([(x + q * math.cos(face), y + q * math.sin(face), z + h) for q, h in prof], 3), r, m, 6, 'handle')

def plate(loc, r, w, tilt=0., face=0., segs=26):
    """a plate or a saucer. tilt: how far it is stood up (0 lies flat); face: the way it then looks"""
    pr = [(r * .5, .0, 1), (r * .52, r * .035), (r * .8, r * .1), (r, r * .185, 1)]; top = [(r, r * .185, 1), (r * .985, r * .2, 1), (r * .78, r * .13), (r * .6, r * .075), (r * .5, r * .065), (.0, r * .065, 1)]
    a = GL.turn(pr, (0, 0, 0), w['glaze'], segs, 1, 'plate'); b = GL.turn(top, (0, 0, 0), w['plate'], segs, 1, 'plate', uv=(0, 1)); l = b.data.uv_layers[0]
    for lp in b.data.loops: v = b.data.vertices[lp.vertex_index].co; l.data[lp.index].uv = (.5 + v.x / r * .497, .5 + v.y / r * .497)
    g = ring(r * .992, r * .195, (0, 0, 0), w['gilt'], r * .012 if r < .09 else .0011, segs); mx = Matrix.Translation(loc) @ Matrix.Rotation(face, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y')
    for o in (a, b, g): o.data.transform(mx)
    return [a, b, g]

def cup(loc, w, turned=0., saucer=True, s=1.):
    """a teacup on its saucer: a foot, a round bowl with a thin flared lip, an ear handle, a gilt edge"""
    x, y, z = loc; o = []
    if saucer: o += plate(loc, .07 * s, w, segs=20); z += .0046 * s
    k = lambda P: [(p[0] * s, p[1] * s) + tuple(p[2:]) for p in P]; at = (x, y, z)
    o.append(GL.turn(k([(.0, .002, 1), (.0195, .002, 1), (.0205, 0, 1), (.0225, .001), (.0212, .0065), (.0245, .0105, 1)]), at, w['glaze'], 20, 1, 'cupfoot'))
    o.append(GL.turn(k([(.0245, .0105, 1), (.0345, .0215), (.04, .036), (.0425, .05), (.0468, .0605, 1)]), at, w['cup'], 22, 2, 'cup', uv=(.0095 * s, .0605 * s)))
    o.append(GL.turn(k([(.0468, .0605, 1), (.0458, .061, 1), (.0413, .05), (.0387, .036), (.033, .0225), (.022, .0145), (0, .0135, 1)]), at, w['glaze'], 22, 1, 'cupin')); o.append(ring(.0465 * s, .0605 * s, at, w['gilt'], .0011, 22))
    o.append(handle(at, turned, k([(.0405, .0505), (.052, .0575), (.0635, .0525), (.0635, .038), (.054, .025), (.0365, .0225)]), [.0026 * s, .0032 * s, .0034 * s, .003 * s, .0024 * s], w['glaze'])); return o

def ginger_jar(loc, w, h=.2):
    """a round-shouldered jar with a domed lid"""
    k = h / .2; P = lambda L: [(p[0] * k, p[1] * k) + tuple(p[2:]) for p in L]; body = P([(.042, 0, 1), (.045, .003), (.052, .03), (.066, .075), (.072, .11), (.064, .143), (.043, .158), (.036, .163, 1)])
    return [GL.turn(body, loc, w['jar'], 26, 2, 'jar', uv=(0, .163 * k)), GL.turn(P([(.036, .163, 1), (.036, .17, 1), (.045, .1705, 1), (.0455, .183), (.041, .194), (.02, .2005), (.009, .2015), (.0065, .206), (.0115, .211), (.009, .2175), (0, .219, 1)]), loc, w['glaze'], 22, 1, 'lid'), ring(.0452 * k, .172 * k, loc, w['gilt'], .0013)]

def jug(loc, w, turned=0., h=.15):
    """a milk jug: a pear-shaped body, a lip pulled out to pour, a tall handle"""
    k = h / .15; x, y, z = loc; P = lambda L: [(p[0] * k, p[1] * k) + tuple(p[2:]) for p in L]; o = [GL.turn(P([(.034, 0, 1), (.037, .003), (.036, .008), (.05, .035), (.053, .058), (.043, .09), (.034, .115), (.038, .14), (.043, .15, 1)]), loc, w['jar'], 24, 2, 'jug', uv=(0, .15 * k)), GL.turn(P([(.043, .15, 1), (.0415, .151, 1), (.0355, .138), (.031, .115), (.0405, .088), (.045, .06, 1)]), loc, w['glaze'], 22, 1, 'jugin'), ring(.0427 * k, .1502 * k, loc, w['gilt'], .0012, 28)]
    for q in o:                                                             # the lip
        for v in q.data.vertices:
            if v.co.z > .118 * k: a = math.cos(math.atan2(v.co.y, v.co.x) - turned - math.pi); f = max(0., a) ** 5 * ((v.co.z / k - .118) / .032); v.co.x += math.cos(turned + math.pi) * .019 * f * k; v.co.y += math.sin(turned + math.pi) * .019 * f * k; v.co.z += .008 * f * k
    o.append(handle(loc, turned, P([(.036, .132), (.055, .146), (.075, .13), (.076, .095), (.064, .062), (.05, .048)]), [.0042 * k, .005 * k, .005 * k, .0045 * k, .0035 * k], w['glaze'])); return o

def teapot(loc, w, turned=0., h=.15):
    k = h / .15; x, y, z = loc; P = lambda L: [(p[0] * k, p[1] * k) + tuple(p[2:]) for p in L]; c, s_ = math.cos(turned + math.pi), math.sin(turned + math.pi)
    o = [GL.turn(P([(.038, 0, 1), (.042, .003), (.041, .008), (.066, .03), (.079, .06), (.07, .09), (.047, .106), (.041, .109, 1)]), loc, w['jar'], 26, 2, 'pot', uv=(0, .109 * k)), GL.turn(P([(.041, .109, 1), (.044, .1115, 1), (.042, .118), (.025, .128), (.009, .131), (.007, .135), (.012, .1405), (.009, .148), (0, .1495, 1)]), loc, w['glaze'], 22, 1, 'lid'), ring(.0438 * k, .1115 * k, loc, w['gilt'], .0012, 28)]
    o.append(tube(smooth([(x + c * q * k, y + s_ * q * k, z + u * k) for q, u in ((.06, .04), (.094, .05), (.112, .078), (.124, .104), (.137, .112))], 4), [.017 * k, .0125 * k, .009 * k, .0075 * k, .0065 * k], w['glaze'], 12, 'spout'))
    o.append(handle(loc, turned, P([(.055, .097), (.085, .117), (.115, .1), (.116, .066), (.095, .038), (.07, .034)]), [.0055 * k, .0062 * k, .0062 * k, .0055 * k, .0045 * k], w['glaze'])); return o
