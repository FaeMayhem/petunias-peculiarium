"""Vegetables (31 Dec 2026, Marie: "Don't forget veggies, which can also go in the pantry bins. And BEETS!"). Single vegetables, a wire basket of them for the icebox (four fillings) and a three-tier bin for the pantry.
Used by tools/props_icefood.py (basket0 to basket3) and tools/pantry_veg.py. Everything lies along +x, its leaves toward +x, resting on z = 0."""
import math, random, numpy as np, bpy
from mathutils import Vector, Matrix, Euler
from PIL import Image, ImageDraw
import os, room3d as R, sdf3d as SD, props_spreads as SP, props_china as CH, props_glass as GL, props_medium as PM
C, mix, sculpt = SP.C, SP.mix, SP.sculpt
LIGHT = 1.                                                                # fewer faces: the pantry sets this lower
def F(): import props_icefood as IF; return IF
def skin(n, rough=.55, coat=.1): return F().skin(n, rough, coat)
def nz(P, f=30., s=0): return F().nz(P, f, s)
few = lambda n: max(60, int(n * LIGHT))
STEP = lambda s: s if LIGHT >= 1 else s * 1.5

def leaf(L, W, bend, hue, rib=None, seed=0, crinkle=.006, nu=12, nv=9, point=1.6):
    """a leaf from the origin along +x: bend = how much it droops, hue = (edge colour, middle colour)"""
    if LIGHT < 1: nu, nv = 7, 5
    rnd = random.Random(seed); ph = rnd.uniform(0, 6); V, T = [], []
    for i in range(nu + 1):
        u = i / nu; w = W * (math.sin(math.pi * min(1, u * .92 + .08)) ** .7) * (1 - .25 * u ** point); a = bend * u; x = L * (math.sin(a) / bend if abs(bend) > .01 else u); z = -L * ((1 - math.cos(a)) / bend if abs(bend) > .01 else 0)
        for j in range(nv + 1): v = j / nv * 2 - 1; c = crinkle * (math.sin(v * 8 + u * 11 + ph) + .7 * math.sin(u * 23 + v * 3 + ph)) * abs(v) ** .8; V.append((x, v * w * .5, z + c + .12 * W * v * v)); T.append((u, abs(v)))
    n = nv + 1; G = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(nu) for j in range(nv)]
    if LIGHT < 1: q = len(V); G += [tuple(k + q for k in g[::-1]) for g in G]; A = np.array(V).reshape(nu + 1, n, 3); K = np.cross(np.gradient(A, axis=0), np.gradient(A, axis=1)); K /= np.maximum(np.linalg.norm(K, axis=2, keepdims=True), 1e-9); V += [tuple(v) for v in (A + K * .0022).reshape(-1, 3)]; T += T                # in a baked room a leaf needs a real underside
    m = SP.coloured('vegleaf', .5, .15); m.use_backface_culling = False; o = GL._mesh(V, G, m, (0, 0, 0), True, 'turned-leaf'); T = np.array(T)
    def col(P, N): c = mix(np.array(hue[1]), np.array(hue[0]), T[:, 1] + .35 * nz(P, 90, seed)); return mix(c, np.array(rib), np.clip(1.25 - T[:, 1] * 7 * (1 + T[:, 0]), 0, 1)) if rib is not None else c
    return SP.paint(o, col)

RED = ((.13, .012, .035), (.24, .03, .07)); GOLD = ((.55, .25, .03), (.72, .4, .08))
def beet(r=.034, kind=RED, tops=4, seed=0, L=.12, droop=1.1, cut=False):
    rnd = random.Random(seed); k0, k1 = kind; f = lambda P: SD.U(SD.U(SD.ell(P, (0, 0, 0), (r * .94, r, r)), SD.cap(P, (-r * .8, 0, 0), (-r * 1.5, 0, -r * .12), r * .3, r * .1), r * .5), SD.U(SD.cap(P, (-r * 1.4, 0, -r * .1), (-r * 2.2, r * .12, -r * .5), r * .1, r * .03), SD.cap(P, (r * .7, 0, 0), (r * 1.12, 0, 0), r * .36, r * .3), .002), r * .3)
    def col(P, N): c = mix(np.array(k0), np.array(k1), .4 + .8 * nz(P, 60, seed)); t = np.clip((P[:, 0] / r - .45) * 1.6, 0, 1); c = mix(c, C(.25, .16, .09), t * (.35 + .4 * (np.sin(P[:, 0] / r * 34) > .2))); return mix(c, C(.2, .13, .08), np.clip(nz(P, 120, seed + 3) * 1.6 - .5, 0, .6))
    o = [sculpt(f, (-r * 2.4, -r * 1.1, -r * 1.1), (r * 1.3, r * 1.1, r * 1.1), skin('beetskin', .5, .12), few(1500), STEP(r * .07), 'turned-beet', col)]; stem = C(.42, .02, .08) if kind is RED else C(.7, .42, .06)
    for k in range(tops):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(.12, .42); l = L * rnd.uniform(.42, .6); p0 = Vector((r * 1.05, r * .16 * math.cos(a), r * .16 * math.sin(a))); d1 = Vector((1, d * math.cos(a), abs(d * math.sin(a)) + .12)); p1 = p0 + d1 * l * .5; p2 = p0 + d1 * l + Vector((0, 0, -l * .16)); q = CH.tube(CH.smooth([p0, p1, p2], 3), [r * .085, r * .06], SP.coloured('vegstem', .4, .2), 6 if LIGHT >= 1 else 4, 'tube-stem'); SP.paint(q, lambda P, N: np.tile(stem, (len(P), 1))); o.append(q)
        lf = leaf(L * rnd.uniform(.75, 1.), r * rnd.uniform(1.5, 1.95), droop * rnd.uniform(.7, 1.2), ((.05, .16, .03), (.1, .25, .05)), tuple(stem), seed * 9 + k); e = Euler((rnd.uniform(-.7, .7), -.05, math.atan2(d1.y, d1.x))); lf.matrix_world = Matrix.Translation(p2 - d1 * .006) @ e.to_matrix().to_4x4(); o.append(lf)
    return o
def beet_half(r=.034, kind='chioggia'):
    p = os.path.join(SP.TEX, 'beet-half-%s.png' % kind); im = Image.new('RGB', (512, 512), (150, 20, 62)); d = ImageDraw.Draw(im); n = 13
    for k in range(n): q = 250 * (1 - k / n); w = 5 * math.sin(k * 2.1); d.ellipse((256 - q + w, 256 - q - w, 256 + q + w, 256 + q - w), fill=((236, 214, 208) if k % 2 else (188, 34, 84)) if kind == 'chioggia' else ((120, 10, 44) if k % 2 else (84, 4, 28)))
    im.save(p); f = lambda P: np.maximum(SD.U(SD.ell(P, (0, 0, 0), (r * .94, r, r)), SD.cap(P, (-r * .8, 0, 0), (-r * 1.7, 0, 0), r * .26, r * .05), r * .4), P[..., 2])
    b = sculpt(f, (-r * 2, -r * 1.1, -r * 1.1), (r * 1.1, r * 1.1, r * .1), skin('beetskin', .5, .12), few(900), STEP(r * .08), 'turned-beethalf', lambda P, N: mix(C(.3, .03, .08), C(.2, .04, .06), .5 + nz(P, 60, 2))); return [b, PM.disc_img(p, r * .93, (0, 0, .0004), (0, 0, 0), 'beet-face-' + kind, .3, 40)]
def tuber(L, r0, col0, col1, seed=0, tops=True, green=((.05, .2, .03), (.1, .3, .05)), name='turned-carrot'):
    """a carrot or a parsnip"""
    f = lambda P: SD.U(SD.cap(P, (0, 0, 0), (-L, L * .04, -r0 * .5), r0, r0 * .13), SD.ell(P, (-.002, 0, 0), (r0 * 1.02,) * 3), .004) + .0004 * np.sin(P[..., 0] * 900 + 3 * np.sin(P[..., 0] * 210))
    def col(P, N): c = mix(np.array(col0), np.array(col1), .5 + .7 * nz(P, 50, seed)); c = mix(c, np.array(col1) * .5, (np.sin(P[:, 0] * 620 + 4 * np.sin(P[:, 0] * 130 + seed) + 2 * np.arctan2(P[:, 1], P[:, 2])) > .88) * .5); return mix(c, C(.14, .2, .05), np.clip((P[:, 0] / r0 - .55) * 2.2, 0, .8))
    o = [sculpt(f, (-L - .004, -r0 * 1.2, -r0 * 1.7), (r0 * 1.2, r0 * 1.2 + L * .05, r0 * 1.2), skin('rootskin', .5, .15), few(1000), STEP(r0 * .13), name, col)]; rnd = random.Random(seed)
    for k in range(5 if tops else 0):
        a = rnd.uniform(0, 6.28); d = Vector((1, .4 * math.cos(a), .35 * math.sin(a) + .2)); l = rnd.uniform(.03, .055); q = CH.tube(CH.smooth([Vector((r0 * .8, 0, 0)), Vector((r0 * .8, 0, 0)) + d * l * .5, Vector((r0 * .8, 0, -l * .1)) + d * l], 2), [.0014, .0009], SP.coloured('vegstem', .4, .2), 5, 'tube-stem'); SP.paint(q, lambda P, N: np.tile(np.array(green[1]), (len(P), 1))); o.append(q)
        for j in range(3): lf = leaf(.022, .016, .8, green, None, seed * 7 + k * 3 + j, .003, 4, 4); lf.matrix_world = Matrix.Translation(Vector((r0 * .8, 0, -l * .1)) + d * l * (.6 + .2 * j)) @ Euler((rnd.uniform(-1, 1), rnd.uniform(-.8, .3), rnd.uniform(-1.2, 1.2))).to_matrix().to_4x4(); o.append(lf)
    return o
carrot = lambda s=0, L=.13, tops=True: tuber(L, .0125, (.75, .24, .02), (.55, .14, .01), s, tops)
parsnip = lambda s=0, L=.15: tuber(L, .0165, (.72, .6, .38), (.55, .42, .22), s, False, name='turned-parsnip')
def turnip(r=.034, seed=0):
    f = lambda P: SD.U(SD.ell(P, (0, 0, 0), (r * .8, r, r)), SD.cap(P, (-r * .7, 0, 0), (-r * 1.7, 0, -r * .2), r * .16, r * .03), r * .3); o = [sculpt(f, (-r * 1.9, -r * 1.1, -r * 1.1), (r, r * 1.1, r * 1.1), skin('turnipskin', .4, .25), few(900), STEP(r * .085), 'turned-turnip', lambda P, N: mix(C(.74, .7, .58), C(.3, .07, .2), np.clip(P[:, 0] / r * 2.2 + .15 + .9 * nz(P, 40, seed), 0, .95)))]
    for k in range(4): a = k * 1.57 + seed; q = CH.tube([(r * .72, 0, 0), (r * 1.0, r * .12 * math.cos(a), r * .12 * math.sin(a)), (r * 1.18, r * .26 * math.cos(a), r * .26 * math.sin(a))], [r * .07, r * .05], SP.coloured('vegstem', .4, .2), 5, 'tube-stem'); SP.paint(q, lambda P, N: np.tile(C(.3, .4, .12), (len(P), 1))); o.append(q)
    return o
def radish(seed=0): o = turnip(.013, seed); SP.paint(o[0], lambda P, N: mix(C(.6, .02, .05), C(.8, .74, .68), np.clip(-P[:, 0] / .013 * 2 - .9, 0, 1))); return o + [q for k in range(2) for q in [leaf(.045, .02, .7, ((.06, .2, .03), (.12, .3, .05)), None, seed + k, .003, 6, 5)] if not setattr(q, 'matrix_world', Matrix.Translation((.014, 0, 0)) @ Euler((k * 1.4 - .7, -.35, k * .8 - .4)).to_matrix().to_4x4())]
def leek(L=.24, seed=0):
    r = .0125; o = [CH.tube([(-L * .5 + L * .72 * t, .004 * math.sin(t * 3 + seed), 0) for t in np.linspace(0, 1, 9)], [r * 1.1, r * .95, r, r * 1.1], SP.coloured('leekstalk', .35, .3), 14, 'tube-leek')]; SP.paint(o[0], lambda P, N: mix(C(.82, .82, .7), C(.3, .46, .14), np.clip((P[:, 0] + L * .12) / (L * .34) + .1 * np.sin(np.arctan2(P[:, 1], P[:, 2]) * 14), 0, 1))); rnd = random.Random(seed)
    for k in range(6): lf = leaf(L * rnd.uniform(.34, .5), .026, rnd.uniform(.2, .9), ((.035, .13, .05), (.1, .24, .08)), None, seed + k, .002, 8, 5, 3); lf.matrix_world = Matrix.Translation((L * .17, 0, .002)) @ Euler((rnd.uniform(-1.3, 1.3), rnd.uniform(-.3, .1), rnd.uniform(-.28, .28))).to_matrix().to_4x4(); o.append(lf)
    for k in range(9): a = k * .7; q = CH.tube([(-L * .5, r * .5 * math.cos(a), r * .5 * math.sin(a)), (-L * .5 - .012, r * .9 * math.cos(a), r * .9 * math.sin(a)), (-L * .5 - .022, r * 1.2 * math.cos(a * 1.2), r * math.sin(a))], [.0007] * 2, SP.coloured('leekstalk', .35, .3), 4, 'tube-root'); SP.paint(q, lambda P, N: np.tile(C(.62, .54, .38), (len(P), 1))); o.append(q)
    return o
def cauliflower(r=.05, seed=0):
    def f(P):
        q = P * np.array([1, 1, 1.25]); d = np.linalg.norm(q, axis=-1) - r; n = P / np.maximum(np.linalg.norm(P, axis=-1, keepdims=True), 1e-5); c = F().fold(n * r, .034, 21 + seed); return np.maximum(d + .0045 * np.exp(-(c / .42) ** 2) + .0016 * np.sin(P[..., 0] * 900) * np.sin(P[..., 1] * 900) * np.sin(P[..., 2] * 900), -P[..., 2] - r * .5)
    o = [sculpt(f, (-r * 1.1, -r * 1.1, -r * .6), (r * 1.1, r * 1.1, r), skin('curd', .75, 0), few(6000), STEP(.0016), 'turned-cauliflower', lambda P, N: mix(C(.8, .75, .6), C(.55, .46, .28), np.exp(-(F().fold(P / np.maximum(np.linalg.norm(P, axis=1), 1e-5)[:, None] * r, .034, 21 + seed) / .3) ** 2) * .8))]
    for k in range(9): lf = leaf(r * 1.5, r * .95, -1.15, ((.16, .3, .08), (.45, .56, .28)), (.7, .74, .5), seed + k, .004); lf.matrix_world = Euler((0, 0, k * .698)).to_matrix().to_4x4() @ Matrix.Translation((r * .45, 0, -r * .62)) @ Euler((0, -.12, 0)).to_matrix().to_4x4(); o.append(lf)
    return PM.place(o, (0, 0, r * .55))
def cabbage_half(r=.052):
    p = os.path.join(SP.TEX, 'redcabbage.png'); im = Image.new('RGB', (640, 640), (74, 16, 62)); d = ImageDraw.Draw(im); rnd = random.Random(4)
    for k in range(15):
        q = 1 - k / 15.5; pts = [(320 + 310 * q * math.cos(a) * (1 + .05 * math.sin(a * 5 + k * 1.7) + .03 * math.sin(a * 11 + k)), 330 + 310 * q * math.sin(a) * (1 + .05 * math.sin(a * 4 + k) + .03 * math.sin(a * 9 + k * 2))) for a in np.linspace(0, 6.283, 90)]; d.line(pts, fill=(226, 206, 218), width=int(5 + 4 * q)); d.line([(x + 5, y + 6) for x, y in pts], fill=(112, 30, 92), width=4)
    d.polygon([(286, 640), (354, 640), (338, 420), (324, 330), (304, 420)], fill=(232, 220, 220)); im.save(p); f = lambda P: np.maximum(np.linalg.norm(P * np.array([1, 1, 1.0]), axis=-1) - r + .0012 * nz(P, 50, 3), -P[..., 1])
    o = [sculpt(f, (-r * 1.1, -.003, -r * 1.1), (r * 1.1, r * 1.1, r * 1.1), skin('redcabbage', .3, .3), few(1200), STEP(.0026), 'turned-cabbage', lambda P, N: mix(C(.16, .03, .12), C(.3, .1, .22), np.exp(-(F().fold(P, .05, 6) / .1) ** 2)))]; return PM.place(o + [PM.disc_img(p, r * .985, (0, -.0005, 0), (math.pi / 2, 0, 0), 'cabbage-face', .4, 48)], (0, 0, r * .95))
def artichoke(r=.036, seed=0):
    m = SP.coloured('artichoke', .5, .1); o = []; rnd = random.Random(seed)
    for ring in range(6):
        n = (6, 9, 10, 10, 8, 5)[ring]; z = -r * .75 + r * 1.75 * ring / 5.; rr = r * (.55, .93, 1., .88, .62, .28)[ring]
        for k in range(n): a = (k + .5 * (ring % 2)) / n * 6.283; q = PM.ico(1., (0, 0, 0), m, 2 if LIGHT >= 1 else 1, (1, 1, 1)); q.name = 'turned-scale'; q.matrix_world = Euler((0, 0, a)).to_matrix().to_4x4() @ Matrix.Translation((rr, 0, z)) @ Euler((0, -.18 - .1 * ring, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((r * .16, r * .36, r * .52, 1)); SP.paint(q, lambda P, N, s=rnd.random(): mix(mix(C(.26, .36, .14), C(.17, .27, .1), s), C(.3, .13, .16), np.clip(P[:, 2] * 1.6 - .75, 0, .8))); o.append(q)
    st = PM.rod((0, 0, -r * 1.9), (0, 0, -r * .6), r * .2, m, 9); SP.paint(st, lambda P, N: np.tile(C(.3, .4, .16), (len(P), 1))); return PM.place(o + [st], (0, 0, 0), 0, (0, math.pi / 2, 0))
def eggplant(L=.1, seed=0):
    f = lambda P: SD.U(SD.ell(P, (-L * .22, 0, 0), (L * .36, L * .25, L * .25)), SD.cap(P, (-L * .1, 0, 0), (L * .3, 0, L * .02), L * .19, L * .13), L * .12); cx = L * .4
    o = [sculpt(f, (-L * .62, -L * .28, -L * .28), (L * .46, L * .28, L * .28), skin('eggplant', .12, .9), few(1300), STEP(L * .024), 'turned-eggplant', lambda P, N: mix(C(.035, .008, .045), C(.012, .004, .018), .5 + nz(P, 30, seed)))]; m = SP.coloured('vegstem', .4, .2)
    for k in range(5): q = PM.ico(1., (0, 0, 0), m, 2); q.name = 'turned-calyx'; a = k * 1.257; q.matrix_world = Matrix.Translation((cx - L * .07, L * .1 * math.cos(a), L * .02 + L * .1 * math.sin(a))) @ Euler((a - 1.57, 0, 0)).to_matrix().to_4x4() @ Euler((0, 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((L * .16, L * .075, L * .03, 1)); SP.paint(q, lambda P, N: np.tile(C(.2, .3, .1), (len(P), 1))); o.append(q)
    q = CH.tube(CH.smooth([(cx - L * .02, 0, L * .02), (cx + L * .1, 0, L * .05), (cx + L * .2, 0, L * .12)], 3), [L * .05, L * .035, L * .045], m, 8, 'tube-stem'); SP.paint(q, lambda P, N: np.tile(C(.22, .3, .1), (len(P), 1))); return o + [q]

BW, BD, BH, HANG = .5, .24, .066, .195                                   # the basket: about 20 inches wide, its hooks 7 1/2 above its floor
def wire_basket():
    wire = R.mat('basketwire', (.6, .61, .62), metal=1., rough=.25) if not bpy.data.materials.get('basketwire') else bpy.data.materials['basketwire']; o = []; x1, y1 = BW / 2, BD / 2; t = 1.06
    loop = lambda k, z, r: CH.tube([(x * k, y * k, z) for x, y in ((-x1, -y1), (0, -y1), (x1, -y1), (x1, 0), (x1, y1), (0, y1), (-x1, y1), (-x1, 0), (-x1, -y1))], [r] * 2, wire, 7, 'tube-wire'); o += [loop(1., .003, .0022), loop(1.03, BH * .5, .0013), loop(t, BH, .003)]
    for x in np.linspace(-x1, x1, 21): o.append(CH.tube([(x * t, -y1 * t, BH), (x, -y1, .003), (x, y1, .003), (x * t, y1 * t, BH)], [.0012] * 2, wire, 5, 'tube-wire'))
    for y in np.linspace(-y1, y1, 9)[1:-1]: o.append(CH.tube([(-x1 * t, y * t, BH), (-x1, y, .003), (x1, y, .003), (x1 * t, y * t, BH)], [.0012] * 2, wire, 5, 'tube-wire'))
    for s in (-1, 1):
        for y in (-y1 * .8, y1 * .8): o.append(CH.tube(CH.smooth([(s * x1 * t, y, BH), (s * (x1 * t + .012), y, BH + .05), (s * (x1 * t + .012), y, HANG - .01), (s * (x1 * t + .004), y, HANG), (s * (x1 * t - .012), y, HANG)], 3), [.0022] * 2, wire, 6, 'tube-hook'))
    return o
def lay(objs, x, y, z, a, t=(0, 0, 0)): return PM.place(objs, (x, y, z), a, t)
def basket(n):
    o = wire_basket(); rnd = random.Random(n + 20)
    if n == 0:                                                                                                       # beets, with their greens over the edge
        for k, (x, y, z, a, r, kd) in enumerate(((-.19, .05, .042, 2.0, .036, RED), (-.1, .06, .04, 1.9, .034, GOLD), (.0, .06, .042, 1.2, .037, RED), (.1, .05, .04, .8, .034, RED), (.19, .05, .042, 1.1, .036, GOLD), (-.185, -.045, .04, -1.95, .034, RED), (-.1, -.045, .042, -2.45, .036, RED), (.115, -.045, .041, -.75, .036, RED), (.19, -.04, .04, -1.2, .034, RED), (-.14, .005, .088, -2.2, .034, RED), (-.03, .02, .092, -1.7, .036, RED), (.13, .01, .088, -1.0, .035, GOLD))): o += lay(beet(r, kd, 5 if y < .02 else 3, k, .11, 1.5 if y < 0 else 1.1), x, y, z, a, (rnd.uniform(-.5, .5), -.12, 0))
        o += lay(beet_half(.037), .045, -.085, .083, .15, (1.25, 0, 0)) + lay(beet_half(.034, 'red'), -.03, -.09, .066, 3.0, (-1.2, 0, 0))
    elif n == 1:                                                                                                     # carrots, parsnips, radishes
        for k in range(20): o += lay(carrot(k, rnd.uniform(.12, .15), k > 8), -.15 + .024 * (k % 5) + .01 * (k // 5), rnd.uniform(-.085, .07), .026 + .023 * (k // 5), 2.7 + rnd.uniform(-.35, .45), (rnd.uniform(-1, 1), rnd.uniform(-.1, .1), 0))
        for k in range(9): o += lay(parsnip(k, rnd.uniform(.13, .16)), .07 + .02 * (k % 4), rnd.uniform(-.07, .07), .03 + .026 * (k // 3), rnd.uniform(-.5, .6), (0, rnd.uniform(-.12, .08), 0))
        for k in range(22): o += lay(radish(k), .18 + rnd.uniform(-.04, .05), -.055 + rnd.uniform(-.045, .1), .035 + .021 * (k // 5), rnd.uniform(-2.4, .2), (rnd.uniform(-1, 1), rnd.uniform(-.4, .2), 0))
    elif n == 2:                                                                                                     # leeks, a cauliflower, half a red cabbage, celery's place taken by more leeks
        for k in range(10): o += lay(leek(.25, k), -.12 + .012 * (k % 3), -.085 + .034 * (k % 4) + .017 * (k // 4), .024 + .024 * (k // 4), math.pi - .06 + rnd.uniform(-.1, .1), (0, 0, 0))
        o += lay(cauliflower(.056, 1), .075, .0, .03, .3) + lay(cabbage_half(.055), .19, -.045, .012, .12) + lay(cabbage_half(.052), .19, .05, .012, 2.9)
    else:                                                                                                            # artichokes, two eggplants, and beets again
        o += lay(artichoke(.038, 1), -.185, -.03, .045, 2.0) + lay(artichoke(.036, 2), -.115, .05, .045, 1.3, (0, -.2, 0)) + lay(artichoke(.036, 3), -.1, -.05, .05, -1.9, (0, -.5, 0)) + lay(artichoke(.034, 4), -.15, .01, .1, -2.4, (0, -.4, 0)) + lay(eggplant(.15, 1), .02, -.03, .042, .35) + lay(eggplant(.14, 2), .01, .055, .046, 2.8, (0, .0, 0)) + lay(eggplant(.13, 3), .05, .01, .098, .1)
        for k, (x, y, z, a, kd) in enumerate(((.19, .05, .042, 1.2, RED), (.13, .06, .042, 1.6, GOLD), (.2, -.04, .042, -1.25, RED), (.13, -.05, .042, -1.5, RED), (.165, .0, .09, -1.1, RED))): o += lay(beet(.034, kd, 4, k + 30, .11, 1.4), x, y, z, a, (rnd.uniform(-.4, .4), -.1, 0))
    return o

# ---- three more dishes of leftovers
def harvardbeets():
    F_ = F(); o = F_.enamel(.1, .024); syr = R.mat('beetsyrup', (.3, .008, .04), rough=.06, coat=0 if F_.GLB else 1.); rnd = random.Random(5); p = beet_half(.02, 'red'); [bpy.data.objects.remove(q) for q in p]; tex = os.path.join(SP.TEX, 'beet-half-red.png'); sk = R.mat('beetside', (.16, .008, .025), rough=.15, coat=0 if F_.GLB else .8)
    o.append(SP.radial([lambda a: (.02 + 0 * a, .012), lambda a: (.066 + .005 * np.sin(3 * a), .0125), lambda a: (.071 + .005 * np.sin(3 * a), .0095)], 60, syr, 'turned-syrup'))
    for k in range(30):
        lv = 0 if k < 13 else 1 if k < 23 else 2; r = rnd.uniform(.019, .025); a = k * 2.4; d = (.052, .036, .016)[lv] * (.35 + .65 * rnd.random() ** .5); T = [GL.turn([(0, 0, 1), (r, 0, 1), (r * 1.015, .002), (r, .004, 1), (0, .004, 1)], (0, 0, 0), sk, 26, 1, 'turned-slice')] + [PM.disc_img(tex, r * .985, (0, 0, .0043), (0, 0, 0), 'beet-glazed', .12, 26)]; o += PM.place(T, (d * math.cos(a), d * math.sin(a), .013 + .009 * lv + .004 * rnd.random()), rnd.uniform(0, 6), (rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), 0))
    return o + F_.sprig((.012, -.018, .043), 9)
def borscht():
    F_ = F(); import props_eyes as PE; g = PE.clear('bowlglass', (.4, .48, .46), .06, .03); r = .072; out = [(0, .001, 1), (.032, .001, 1), (.034, .006), (.05, .014), (r * .97, .045), (r, .078, 1)]; soup = R.mat('borscht', (.23, .004, .03), rough=.1, coat=0 if F_.GLB else .8); bits = SP.coloured('borschtbits', .4, .2); rnd = random.Random(3)
    o = F_.plate(.112); b = [GL.turn(out + [(r * 1.02, .0795), (r * .985, .078, 1)], (0, 0, 0), g, 48, 3, 'turned-bowl'), GL.turn([(0, .008, 1), (.034, .009), (.048, .017), (r * .94, .046), (r * .965, .062, 1), (0, .062, 1)], (0, 0, 0), soup, 48, 3, 'turned-soup')]
    cr = R.mat('sourcream2', (.86, .83, .76), rough=.4); q = PM.ico(.023, (-.006, -.018, .067), cr, 3, (1.2, 1, .55), .4, 5); q.name = 'turned-cream'; b.append(q)
    for k in range(34): a, d = rnd.uniform(0, 6.28), rnd.uniform(.02, .064); q = R.box((rnd.uniform(.009, .017), .003, .0025), (d * math.cos(a), d * math.sin(a), .0628), bits, .0006, rot=(0, rnd.uniform(-.2, .2), rnd.uniform(0, 3))); q.name = 'turned-shred'; SP.paint(q, lambda P, N, s=k % 3: np.tile((C(.32, .01, .04), C(.6, .2, .06), C(.5, .16, .2))[s], (len(P), 1))); b.append(q)
    b += F_.sprig((.0, -.02, .076), 12, (.06, .22, .04)); return o + PM.place(b, (0, 0, .0085))
def peppers():
    F_ = F(); o = F_.plate(.12); rnd = random.Random(8); m = skin('pepperskin', .16, .9)
    for k, (x, y, c0, c1, sc) in enumerate(((-.05, .015, (.42, .015, .015), (.22, .01, .01), 1.), (.03, .035, (.62, .3, .02), (.45, .14, .01), .95), (.035, -.042, (.1, .24, .03), (.04, .1, .015), .97))):
        lob = lambda P: np.arctan2(P[..., 1], P[..., 0]); f = lambda P, k=k: np.maximum(SD.ell(P * np.stack([1 / (1 + .085 * np.cos(4 * lob(P) + k))] * 2 + [np.ones(P.shape[:-1])], -1), (0, 0, .03), (.034, .034, .04)), P[..., 2] - .055)
        q = [sculpt(f, (-.042, -.042, -.014), (.042, .042, .06), m, 3200, .0018, 'turned-pepper', lambda P, N, c0=c0, c1=c1, k=k: mix(np.array(c0), np.array(c1), .4 + .7 * nz(P, 34, k) + .5 * np.cos(4 * np.arctan2(P[:, 1], P[:, 0]) + k + 3.14)))]
        q.append(sculpt(lambda P, k=k: SD.ell(P, (0, 0, .051), (.031, .031, .015)) + .0012 * nz(P, 200, k), (-.036, -.036, .032), (.036, .036, .072), skin('ricetop', .6, .1), 1400, .0022, 'turned-rice', lambda P, N: mix(C(.62, .27, .09), C(.42, .12, .03), .5 + nz(P, 90, k)))); gm, hm = R.mat('ricegrain', (.82, .66, .42), rough=.45) if not bpy.data.materials.get('ricegrain') else bpy.data.materials['ricegrain'], R.mat('mincebit', (.26, .1, .04), rough=.6) if not bpy.data.materials.get('mincebit') else bpy.data.materials['mincebit']
        for g in range(95): a, d = rnd.uniform(0, 6.28), .0285 * rnd.random() ** .5; e = PM.ico(1., (0, 0, 0), hm if g % 6 == 0 else gm, 1); e.name = 'turned-grain'; e.matrix_world = Matrix.Translation((d * math.cos(a), d * math.sin(a), .051 + .0155 * math.sqrt(max(0, 1 - (d / .031) ** 2)))) @ Euler((rnd.uniform(-.7, .7), rnd.uniform(-.7, .7), rnd.uniform(0, 6))).to_matrix().to_4x4() @ Matrix.Diagonal((.0036, .0015, .0014, 1)); q.append(e)
        for g in range(8): e = R.box((.0045, .003, .0007), (rnd.gauss(0, .009), rnd.gauss(0, .009), .0665), F_.M('parsley', (.07, .2, .04), rough=.6), .0002, rot=(rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(0, 3))); e.name = 'turned-parsley'; q.append(e)
        for e in q: e.matrix_world = Matrix.Scale(sc, 4) @ e.matrix_world
        o += PM.place(q, (x, y, .0215), k * 1.1)
    s = R.mat('tomatosauce', (.45, .05, .012), rough=.15, coat=0 if F_.GLB else .7); return o + [SP.radial([lambda a: (.02 + 0 * a, .0112), lambda a: (.05 + .005 * np.sin(4 * a), .0108), lambda a: (.054 + .005 * np.sin(4 * a), .0088)], 60, s, 'turned-tomato')]

LEFT = dict(harvardbeets=harvardbeets, borscht=borscht, peppers=peppers); BASKETS = {'basket%d' % n: (lambda n=n: basket(n)) for n in range(4)}

# ---- the pantry's bin: three tiers of slatted wood, tipped a little forward, at the west end; 22 inches wide, 10 deep, 34 high. Faces -x once it is placed
def bin_(wood, iron):
    w, d, h = .56, .25, .86; o = [R.box((.022, d, h), (s * (w / 2 - .011), 0, h / 2), wood, .003) for s in (-1, 1)]; tiers = []
    for k, z in enumerate((.05, .32, .59)):
        o += [R.box((w - .044, d - .02, .012), (0, .0, z), wood, .002)] + [R.box((w - .044, .012, .042), (0, -d / 2 + .008 - .006 * j, z + .03 + .052 * j), wood, .002, rot=(.12, 0, 0)) for j in range(2)] + [R.box((w - .044, .01, .262), (0, d / 2 - .012, z + .13), wood, .002)]; tiers.append(z + .006)
        o += [PM.ico(.005, (s * (w / 2 - .0), -d / 2 + .03, z + .06), iron, 1) for s in (-1, 1)]
    return o + [R.box((w + .03, d + .01, .018), (0, .004, h + .004), wood, .004)], tiers
def pantry_bin(wood, iron):
    global LIGHT; LIGHT = .22; rnd = random.Random(12); o, T = bin_(wood, iron); b = []
    for k in range(15): row = k // 5; b += lay(beet(rnd.uniform(.036, .043), GOLD if k % 6 == 4 else RED, (3, 0, 1)[row], k, .098, 1.0), -.2 + .1 * (k % 5) + rnd.uniform(-.012, .012), (-.06, .04, -.02)[row], T[2] + (.05, .055, .115)[row], -1.57 - .3 * ((k % 5) - 2) * .5 + rnd.uniform(-.3, .3) if row != 1 else rnd.uniform(.8, 2.3), (rnd.uniform(-.5, .5), -.1, 0))
    c = []
    for k in range(16): c += lay(carrot(k, .15, k % 3 == 0), -.2 + .032 * (k % 8), -.115 + .02 * (k // 8), T[1] + .118 + .024 * (k // 8) + .008 * (k % 2), -1.57 + rnd.uniform(-.2, .2), (0, -.3, 0))
    for k in range(9): c += lay(parsnip(k, .15), .08 + .035 * (k % 5), -.11 + .02 * (k // 5), T[1] + .12 + .03 * (k // 5), -1.57 + rnd.uniform(-.2, .2), (0, -.3, 0))
    n = []
    for k in range(13): row = k // 5; n += lay(turnip(rnd.uniform(.036, .046), k), -.2 + .1 * (k % 5) + .03 * (row == 2), (-.055, .045, -.01)[row], T[0] + (.05, .055, .115)[row], rnd.uniform(0, 6), (rnd.uniform(-.5, .5), rnd.uniform(-1.1, -.3), 0))
    LIGHT = 1.; return o, b, c, n
