"""The coal vault under Archway Street (30 Dec 2026, segment 5 of the rebuild, sixth chat): what the two offices share, 1871 and today, and the things made for them.
The picture room (tools/room3d_refuge.py) had an arch that came out as a whole ring, a ceiling whose bricks were stretched into planks, black gaps where the vault met its end walls,
a wheel of steps that stopped four feet short of the hatch, a microscope of three sticks and a cot in front of its own door. Here it is a vault somebody could have built.

12 ft 6 by 14 ft 5; 7 ft 2 high at the side walls, 9 ft 2 at the crown. +y is the street (north), -y the old arch.
Everything drawn is drawn in code, over the house's own CC0 scans.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_glass as GL
import props_china as CH
import props_cosy as PC
import props_furniture as PF
import props_medium as PM
from PIL import Image, ImageDraw
from mathutils import Matrix, Vector

W, D = 3.8, 4.4; RX, LX, FY, BY = W / 2, -W / 2, D / 2, -D / 2
RAD, ZC = 3.2, -.4                                                       # the barrel: its radius and the height of its centre
vault = lambda x: ZC + math.sqrt(RAD * RAD - x * x)                      # how high the ceiling is at x
PLATE = (-.95, .45, .95, 2.0)                                            # the iron plate of glass lenses in the pavement: x0, x1, y0, y1
HATCH = (.66, 1.34, 1.42, 2.06)                                          # the coal hole
ZT = 2.95                                                                # the underside of the pavement
AW, AS = .5, 1.25                                                        # the old arch: half its width, the height it springs from
DOOR = (1.45, .8, 1.95)                                                  # the way back, in the left wall
PX = 420                                                                 # dots a metre in the brickwork


# ---------------------------------------------------------------------------------------------------------------- pictures
def _noise(h, w, cell, g): return cv2.resize(g.normal(0, 1, (max(2, int(h / cell) + 2), max(2, int(w / cell) + 2))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)

def brickwork(name, w, h, seed=1, soot=None, damp=.45, salts=.5, wash=0., tint=(1, 1, 1), course=.0735, stretch=.208):
    """old Boston brick in lime mortar, w by h metres: a header course every sixth, no two bricks alike, arrises knocked off, joints sunk. soot(X, Z) says how black each place is (0..1);
    damp climbs from the bottom; salts bloom white above it; wash is what is left of a coat of limewash"""
    g = np.random.default_rng(seed); H, W_ = int(h * PX), int(w * PX); y, x = np.mgrid[0:H, 0:W_].astype(np.float32); z = (H - y) / PX; u = x / PX
    u2 = u + .0022 * _noise(H, W_, 60, g) + .0009 * _noise(H, W_, 9, g); z2 = z + .0020 * _noise(H, W_, 70, g) + .0008 * _noise(H, W_, 9, g)
    r = np.floor(z2 / course).astype(int); hd = (r % 6) == 5; L = np.where(hd, stretch / 2, stretch); off = np.where(hd, .026, (r % 2) * stretch / 2); c = np.floor((u2 + off) / L).astype(int)
    fu = ((u2 + off) / L - c) * L; fz = z2 - r * course; e = np.minimum(np.minimum(fu, L - fu), np.minimum(fz, course - fz)); k = (r * 7919 + c * 104729 + seed * 31) % 4096
    pal = np.array([(110, 74, 60), (102, 68, 56), (117, 80, 63), (96, 66, 57), (122, 88, 70), (90, 64, 58), (107, 75, 62), (80, 60, 56)], np.float32); t = g.integers(0, 8, 4096); v = g.normal(1, .07, 4096); col = pal[t[k]] * v[k][..., None]
    grain = cv2.imread(REAL_DETAIL('plaster'), 0); grain = np.tile(grain, (H // grain.shape[0] + 1, W_ // grain.shape[1] + 1))[:H, :W_].astype(np.float32); grain = grain / grain.mean()
    col = col * (1 + .38 * (cv2.GaussianBlur(grain, (0, 0), 1.1) - 1))[..., None] * (1 + .045 * _noise(H, W_, 9, g))[..., None]
    j = np.clip(1 - (e - .0046 - .0016 * _noise(H, W_, 14, g)) / .0022, 0, 1); mort = np.array((128, 116, 98), np.float32) * (1 + .5 * (grain - 1) + .05 * _noise(H, W_, 5, g))[..., None]
    out = col * (1 - j[..., None]) + mort * j[..., None]
    top = np.clip((fz - (course - .0125)) / .006, 0, 1) * (fz < course - .003); out *= (1 - .42 * j * (fz > course * .5))[..., None]; out *= (1 + .10 * top * (1 - j))[..., None]     # the joint is in the shade of the brick above it; the brick's upper edge takes the light
    lost = np.clip(_noise(H, W_, 90, g) - 1.75, 0, 1)[..., None]; out = out * (1 - .5 * lost) + 40 * lost * .5                                                               # a few places where the face has spalled off
    d = np.clip((damp + .1 * _noise(H, W_, 120, g) - z) / .3, 0, 1); out *= (1 - .42 * d)[..., None]; s = np.clip(1 - abs(z - damp - .16 + .1 * _noise(H, W_, 150, g)) / .17, 0, 1) * np.clip(.35 + .6 * _noise(H, W_, 22, g), 0, 1) * salts
    out = out * (1 - .5 * s[..., None]) + np.array((186, 180, 168), np.float32) * .5 * s[..., None]
    if wash: a = np.clip(wash + .33 * _noise(H, W_, 70, g) + .2 * _noise(H, W_, 12, g) - .5 * d, 0, .78)[..., None]; out = out * (1 - a) + np.array((178, 172, 156), np.float32) * a * (1 + .4 * (grain - 1))[..., None]
    if soot is not None: q = np.clip(soot(u, z) + .1 * _noise(H, W_, 60, g), 0, 1)[..., None]; out = out * (1 - .8 * q)
    p = os.path.join(TEX, 'vault-%s.png' % name); Image.fromarray(np.clip(out * np.array(tint, np.float32), 0, 255).astype(np.uint8)).save(p); return p

def REAL_DETAIL(k): return os.path.join(HERE, 'materials-real', k + '_detail.jpg')

def flags_png(name, w, h, seed=3, coal=None):
    """a floor of big worn flagstones, no two alike, with the grit of the place in the joints. coal = (x, y, r) in the picture's metres: black trodden outward from the heap"""
    g = np.random.default_rng(seed); H, W_ = int(h * PX), int(w * PX); y, x = np.mgrid[0:H, 0:W_].astype(np.float32); u = x / PX + .004 * _noise(H, W_, 60, g); v = (H - y) / PX + .004 * _noise(H, W_, 60, g)
    rows = [0]; [rows.append(rows[-1] + q) for q in g.uniform(.46, .68, 14)]; r = np.clip(np.searchsorted(rows, v) - 1, 0, 12); e = np.minimum(v - np.array(rows)[r], np.array(rows)[r + 1] - v); k = np.zeros((H, W_), int)
    for i in range(13):
        cs = [-g.uniform(.1, .5)]; [cs.append(cs[-1] + q) for q in g.uniform(.5, .92, 12)]; cs = np.array(cs); m = r == i
        if m.any(): c = np.clip(np.searchsorted(cs, u[m]) - 1, 0, 11); k[m] = i * 13 + c; e[m] = np.minimum(e[m], np.minimum(u[m] - cs[c], cs[c + 1] - u[m]))
    pal = np.array([(96, 92, 86), (84, 82, 80), (104, 98, 88), (78, 78, 78), (92, 86, 78)], np.float32); t = g.integers(0, 5, 256); val = g.normal(1, .08, 256); col = pal[t[k]] * val[k][..., None]
    det = cv2.imread(REAL_DETAIL('plaster'), 0); det = np.tile(det, (H // det.shape[0] + 1, W_ // det.shape[1] + 1))[:H, :W_].astype(np.float32); det /= det.mean()
    col = col * (1 + .9 * (det - 1) + .06 * _noise(H, W_, 130, g) + .05 * _noise(H, W_, 5, g))[..., None]; j = np.clip(1 - (e - .005 - .002 * _noise(H, W_, 16, g)) / .004, 0, 1)[..., None]; out = col * (1 - j) + np.array((38, 34, 30), np.float32) * j
    lip = np.clip(1 - abs(e - .013) / .006, 0, 1)[..., None]; out *= 1 + .09 * lip * (1 - j)
    if coal: q = np.clip(1.25 - np.hypot(u - coal[0], (v - coal[1]) * 1.25) / coal[2] + .22 * _noise(H, W_, 40, g), 0, 1)[..., None]; out *= 1 - .72 * q
    p = os.path.join(TEX, 'vault-%s.png' % name); Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(p); return p

def hand(d, x0, x1, y, r, ink, wide=3, size=1.):
    """a line of quick handwriting"""
    x = x0
    while x < x1 - 18:
        l = min(r.randint(18, 78) * size, x1 - x); P = []; a = r.uniform(.8, 1.2)
        for t in range(0, int(l), 3): P.append((x + t + 3 * math.sin(t * .5), y + size * 6 * a * math.sin(t * .62 / size + x) * (1.7 if (t // 9) % 5 == 0 else 1)))
        if len(P) > 1: d.line(P, fill=ink, width=wide)
        x += l + 13 * size

def notes_pngs():
    """her pages: the bloodline formula, attempt thirty-one (a descent with one name struck out and written in again), and a page of measurements with a heart in section"""
    ink = (36, 30, 44); red = (128, 26, 22); out = []; r = random.Random(31); F = GL.FELL
    for k in range(3):
        im = Image.new('RGB', (820, 1100), ((214, 200, 164), (206, 192, 154), (218, 206, 172))[k]); d = ImageDraw.Draw(im)
        if k == 0:
            d.text((410, 92), 'No. 31', font=F('i', 92), fill=ink, anchor='mm'); d.line((240, 148, 580, 148), fill=ink, width=4); N = {(410, 230): 'A', (240, 390): 'O', (580, 390): 'T', (140, 560): 'D', (330, 560): 'C', (580, 560): 'U', (240, 740): 'P'}
            for a, b in (((410, 230), (240, 390)), ((410, 230), (580, 390)), ((240, 390), (140, 560)), ((240, 390), (330, 560)), ((580, 390), (580, 560)), ((140, 560), (240, 740)), ((330, 560), (240, 740))): d.line((a[0], a[1] + 34, b[0], b[1] - 34), fill=ink, width=4)
            for (x, y), t in N.items(): d.ellipse((x - 36, y - 36, x + 36, y + 36), outline=red if t == 'P' else ink, width=5); d.text((x, y - 2), t, font=F('r', 54), fill=red if t == 'P' else ink, anchor='mm')
            d.line((295, 528, 366, 592), fill=red, width=7); d.arc((280, 512, 380, 610), 200, 520, fill=red, width=5); [hand(d, 90, r.randint(560, 730), 850 + i * 46, r, ink) for i in range(5)]
        elif k == 1:
            [hand(d, 80, r.randint(600, 740), 80 + i * 44, r, ink) for i in range(6)]; P = [(410 + 150 * (16 * math.sin(t) ** 3) / 16, 560 - 150 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in np.linspace(0, 6.283, 80)]
            d.line(P, fill=ink, width=6); d.line([(410, 470), (404, 560), (412, 690)], fill=ink, width=4); d.arc((310, 440, 410, 560), 160, 380, fill=red, width=5); d.arc((412, 440, 516, 560), 160, 380, fill=red, width=5)
            for s, y in ((-1, 470), (1, 520), (1, 600)): d.line((410 + s * 90, y, 410 + s * 250, y - 30), fill=ink, width=3); hand(d, 410 + (s * 260 if s > 0 else -360), 410 + (s * 260 if s > 0 else -360) + 100, y - 32, r, ink, 3, .8)
            [hand(d, 80, r.randint(500, 740), 800 + i * 44, r, ink) for i in range(6)]
        else: [hand(d, 80, r.randint(560, 740), 90 + i * 46, r, ink if i % 7 else red) for i in range(21)]
        out.append(PM.put(PM.old(im, 90 + k), 'vault-notes%d' % k))
    return out

def lease_png(now):
    """the lease on the vault: engrossed by a clerk, sealed, and countersigned with one letter"""
    W_, H = 900, 1240; im = Image.new('RGB', (W_, H), (206, 190, 150) if not now else (186, 162, 114)); d = ImageDraw.Draw(im); ink = (40, 26, 20); F = GL.FELL; r = random.Random(5)
    U = ImageFont_uni(150); d.text((92, 70), 'This', font=U, fill=ink); d.text((410, 130), 'Indenture', font=F('r', 88), fill=ink); y = 290
    for t in ('made the first day of December, 1871, for the', 'letting of ONE COAL VAULT beneath the footway', 'of Archway Street, in Boston, with the stair,', 'the hatch, and the glass set over it, for a term', 'of NINE HUNDRED and NINETY-NINE years,', 'the Tenant to keep the lamp low, and to be', 'asked no questions by the Owner’s Agent.'): d.text((92, y), t, font=F('i', 41), fill=ink); y += 58
    [hand(d, 92, 800, y + 24 + i * 34, r, (70, 52, 40), 2, .72) for i in range(4)]; y += 180
    d.line((92, y + 82, 430, y + 82), fill=ink, width=2); hand(d, 110, 400, y + 54, r, ink, 4, 1.35); d.text((92, y + 92), 'for the Owner, his Agent', font=F('i', 28), fill=ink)
    d.line((92, y + 232, 430, y + 232), fill=ink, width=2); d.text((160, y + 122), 'C.', font=F('i', 128), fill=(26, 20, 44)); d.text((92, y + 240), 'Countersigned', font=F('i', 28), fill=ink)
    c = (650, y + 130); s = [(c[0] + (92 + 9 * math.sin(a * 5 + 1) + 6 * math.sin(a * 11)) * math.cos(a), c[1] + (92 + 9 * math.sin(a * 5 + 1) + 6 * math.sin(a * 11)) * math.sin(a)) for a in np.linspace(0, 6.283, 90)]; d.polygon(s, fill=(116, 20, 18)); d.ellipse((c[0] - 62, c[1] - 62, c[0] + 62, c[1] + 62), outline=(78, 10, 10), width=7); d.text(c, 'C', font=F('r', 88), fill=(78, 10, 10), anchor='mm')
    for x in (W_ // 3, 2 * W_ // 3): d.line((0, H * x // W_, W_, H * x // W_), fill=(150, 128, 92), width=3)                         # it was folded in three
    return PM.put(PM.old(im, 71 + now, True), 'vault-lease%d' % now)

def ImageFont_uni(s):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(HERE, 'room3d-art', 'UnifrakturMaguntia.ttf'), s)

def board_png(name, words, bg, fg, w=950, h=160, wood=False, rule=True):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); r = random.Random(3)
    if wood: [d.line((0, y + r.uniform(-2, 2), w, y + r.uniform(-2, 2)), fill=tuple(int(v * r.uniform(.8, 1.1)) for v in bg), width=2) for y in range(0, h, 5)]
    f = GL.FELL('c' if wood else 'r', h * .62); s = min(1, (w - 90) / f.getlength(words)); f = GL.FELL('c' if wood else 'r', h * .62 * s); d.text((w / 2, h * .48), words, font=f, fill=fg, anchor='mm')
    if rule and not wood: d.rectangle((9, 9, w - 10, h - 10), outline=fg, width=5)
    return PM.put(PM.old(im, 12, True), 'vault-' + name)


# ---------------------------------------------------------------------------------------------------------------- the vault itself
def _face(name, quads, m, uv, want):
    """flat or curved pieces of the shell, one skin thick, turned to face `want(centre)`; uv(point) is the place on the picture, in metres over its size"""
    V, F, U = [], [], []
    for q in quads:
        P = [Vector(p) for p in q]; n = (P[1] - P[0]).cross(P[2] - P[0]); c = sum(P, Vector()) / len(P)
        if n.dot(want(c)) < 0: P = P[::-1]
        F.append(tuple(range(len(V), len(V) + len(P)))); V += [tuple(p) for p in P]; U.append([uv(p) for p in P])
    o = GL._mesh(V, F, m, (0, 0, 0), False, name, U); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free(); return o

def cuts(a, b, step, extra): return sorted({round(v, 5) for v in list(np.linspace(a, b, int((b - a) / step) + 1)) + [e for e in extra if a < e < b]})

def shell(now):
    """floor, four walls, the barrel, with real openings: the door, the old arch, the plate of lenses, the coal hole. Returns the pieces"""
    sm = (lambda u, z: np.clip((z - 1.75) / 1.1, 0, .62)); sm2 = (lambda u, z: np.full_like(u, .5))
    if now: stove = lambda u, z: np.clip((z - 1.75) / 1.1, 0, .5) + np.clip(1 - np.hypot(u - 1.8, (z - 1.9) * .8) / .55, 0, 1) * .6                       # above the stove's elbow, a hundred and fifty winters of it
    else: stove = sm
    P = lambda n, w, h, s, so, **k: imgmat('vaultbrick-' + n, brickwork('%s%d' % (n, now), w, h, s, so, **k), .93)
    side = P('side', D, 2.3, 5, sm, damp=.5); sideR = P('sideR', D, 2.3, 6, sm, damp=.4); front = P('front', W, 3.0, 7, stove, damp=.42); back = P('back', W, 3.0, 8, sm, damp=.55)
    top = P('top', 4.3, D, 9, sm2, damp=-1, salts=0., tint=(1, .97, .94)); shaft = P('shaft', 3.0, .5, 10, sm2, damp=-1, salts=0.)
    floor = imgmat('flagstones', flags_png('flags%d' % now, W, D, 3, ((-.57 - LX, 1.8 - BY, 1.05) if not now else (-.95 - LX, 1.8 - BY, .62))), .88); o = []
    fu = lambda p: ((p.x - LX) / W, (p.y - BY) / D); xs = cuts(LX, RX, .475, ()); ys = cuts(BY, FY, .55, ())
    o.append(_face('floor', [((a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)) for a, b in zip(xs, xs[1:]) for c, d in zip(ys, ys[1:])], floor, fu, lambda c: Vector((0, 0, 1))))
    zs = vault(RX); t, dw, dh = DOOR
    for sx, m in ((-1, side), (1, sideR)):
        Y = cuts(BY, FY, .55, (t - dw / 2, t + dw / 2) if sx < 0 else ()); q = []
        for a, b in zip(Y, Y[1:]): z0 = dh if sx < 0 and a > t - dw / 2 - .001 and b < t + dw / 2 + .001 else 0; q.append(((sx * RX, a, z0), (sx * RX, b, z0), (sx * RX, b, zs), (sx * RX, a, zs)))
        o.append(_face('wall', q, m, lambda p, s=sx: ((p.y - BY) / D if s > 0 else (FY - p.y) / D, p.z / 2.3), lambda c, s=sx: Vector((-s, 0, 0))))
    arch = lambda x: AS + math.sqrt(max(0, AW * AW - x * x)) if abs(x) <= AW + 1e-6 else 0.
    for sy, m in ((1, front), (-1, back)):
        X = cuts(LX, RX, .095, [AW * math.cos(k * math.pi / 28) for k in range(29)]) if sy < 0 else cuts(LX, RX, .095, ()); q = []
        for a, b in zip(X, X[1:]):
            c = (a + b) / 2; inn = sy < 0 and abs(c) < AW; q.append(((a, sy * FY, arch(a) if inn else 0), (b, sy * FY, arch(b) if inn else 0), (b, sy * FY, vault(b)), (a, sy * FY, vault(a))))
        o.append(_face('end', q, m, lambda p, s=sy: ((p.x - LX) / W if s > 0 else (RX - p.x) / W, p.z / 3.0), lambda c, s=sy: Vector((0, -s, 0))))
    x0, x1, y0, y1 = PLATE; a0, a1, b0, b1 = HATCH; X = cuts(LX, RX, .095, (x0, x1, a0, a1)); Y = cuts(BY, FY, .275, (y0, y1, b0, b1)); q = []
    for a, b in zip(X, X[1:]):
        for c, d in zip(Y, Y[1:]):
            mx, my = (a + b) / 2, (c + d) / 2
            if (x0 < mx < x1 and y0 < my < y1) or (a0 < mx < a1 and b0 < my < b1): continue
            q.append(((a, c, vault(a)), (b, c, vault(b)), (b, d, vault(b)), (a, d, vault(a))))
    al = lambda p: RAD * (math.asin(p.x / RAD) + math.asin(RX / RAD)) / 4.3
    o.append(_face('barrel', q, top, lambda p: ((p.y - BY) / D * D / 4.3, al(p) * 4.3 / D), lambda c: Vector((-c.x, 0, ZC - c.z))))
    for (p0, p1, q0, q1) in (PLATE, HATCH):                                    # the brick sides of the two shafts, up to the pavement
        r = []
        for x in (p0, p1): r.append(((x, q0, vault(x)), (x, q1, vault(x)), (x, q1, ZT), (x, q0, ZT)))
        XX = [v for v in X if p0 - 1e-6 <= v <= p1 + 1e-6]
        for y in (q0, q1): r += [((a, y, vault(a)), (b, y, vault(b)), (b, y, ZT), (a, y, ZT)) for a, b in zip(XX, XX[1:])]
        mid = Vector(((p0 + p1) / 2, (q0 + q1) / 2, 0)); o.append(_face('shaft', r, shaft, lambda p: ((p.x + p.y + 4) / 3.0, (p.z - 2.4) / .5), lambda c, k=mid: Vector((k.x - c.x, k.y - c.y, 0))))
    return o

def lenses(now, iron):
    """thirty-five bull's-eyes of glass in an iron plate, daylight above them. Today: eleven cracked, one replaced in 1937"""
    x0, x1, y0, y1 = PLATE; w, d = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; z = ZT - .06; o = [box((w + .02, d + .02, .03), (cx, cy, z + .016), iron, 0)]; rnd = random.Random(37)
    new = glow('glow_sky_lens', (.42, .47, .47), (.86, .95, 1.), 2.6); old = glow('glow_sky_lensold', (.3, .32, .27), (.78, .86, .74), 1.25); one = glow('glow_sky_lensnew', (.36, .46, .42), (.8, 1., .92), 2.3); crack = mat('lenscrack', (.03, .03, .028), rough=.9); n = 0; bad = set(rnd.sample([k for k in range(35) if k != 17], 11))
    for i in range(6): o.append(box((.022, d, .03), (x0 + (i + 1) * w / 7, cy, z - .012), iron, .004))
    for j in range(4): o.append(box((w, .0215, .029), (cx, y0 + (j + 1) * d / 5, z - .0115), iron, .004))
    for j in range(5):
        for i in range(7):
            x, y = x0 + (i + .5) * w / 7, y0 + (j + .5) * d / 5; m = new if not now else one if n == 17 else old; r = .068
            g = GL.turn([(0, -.034, 1), (r * .5, -.029), (r * .86, -.014), (r * .97, 0, 1)], (x, y, z), m, 20, 2, 'lens'); g.data.flip_normals(); outward1(g); o.append(g)
            o.append(GL.turn([(r * .97, -.001, 1), (r * 1.02, -.009), (r * 1.13, -.009), (r * 1.2, .002, 1)], (x, y, z), iron, 20, 1, 'rim'))
            if now and n in bad:
                a = rnd.uniform(0, 6.28)
                for q in range(rnd.choice((2, 3))): b = a + q * 2.2 + rnd.uniform(-.3, .3); o.append(box((r * .95, .0035, .004), (x + math.cos(b) * r * .42, y + math.sin(b) * r * .42, z - .0275), crack, 0, rot=(0, -.32, b)))
            n += 1
    M_hot('vaultlights', *o); sky(cx, cy, z - .045, w, d, 95, 'L_sky0'); return o

def outward1(o):
    """a loose cap that has to be seen from below"""
    if sum((p.normal * p.area for p in o.data.polygons), Vector()).z > 0: o.data.flip_normals()

def sky(x, y, z, w, d, e, name):
    import roombake as RB
    return RB.sky_light((x, y, z), (0, 0, 0), d, w, e, name)

M_hot = hot
def glow(*a, **k):
    import roombake as RB
    return bpy.data.materials.get(a[0]) or RB.glow(*a, **k)

def coalhole(now, iron, stone):
    """the coal hole over the steps: an iron kerb, a hatch (propped open in 1871, shut since), four iron rungs let into the wall up to it"""
    a0, a1, b0, b1 = HATCH; cx, cy = (a0 + a1) / 2, (b0 + b1) / 2; o = [box((.03, b1 - b0, .05), (x, cy, ZT - .02), iron, .003) for x in (a0 + .015, a1 - .015)] + [box((a1 - a0, .0295, .049), (cx, y, ZT - .0205), iron, .003) for y in (b0 + .015, b1 - .015)]
    lid = [box((a1 - a0 - .07, b1 - b0 - .07, .022), (0, (b1 - b0 - .07) / 2, .011), iron, .003)] + [box((a1 - a0 - .1, .03, .016), (0, .1 + .16 * k, -.006), iron, .003) for k in range(3)] + [PM.torus(.036, .007, (0, .47, -.014), iron, seg=20, minor=6)]
    if not now:
        pane = box((a1 - a0 + .3, b1 - b0 + .3, .004), (cx, cy, ZT + .06), glow('glow_sky_hatch', (.5, .56, .62), (.84, .93, 1.), 1.7), 0); PM.place(lid, (cx, b0 + .035, ZT + .012), 0, (.95, 0, 0)); o.append(pane); sky(cx, cy, ZT - .03, a1 - a0 - .08, b1 - b0 - .08, 46, 'L_sky1')
        for x in (a0 - .1, a1 + .1): o.append(box((.2, b1 - b0 + .4, .05), (x, cy, ZT + .03), stone, 0))
    else:
        PM.place(lid, (cx, b0 + .035, ZT - .012), 0); o += [box((a1 - a0 - .06, .005, .004), (cx, b1 - .036, ZT - .008), glow('glow_sky_hatch', (.5, .56, .62), (.84, .93, 1.), 1.7), 0)]
    o += lid
    for z in (1.62, 1.92, 2.22, 2.52): o.append(CH.tube(CH.smooth([(cx - .17, FY + .01, z), (cx - .17, FY - .09, z), (cx - .15, FY - .115, z - .012), (cx, FY - .118, z - .016), (cx + .15, FY - .115, z - .012), (cx + .17, FY - .09, z), (cx + .17, FY + .01, z)], 4), [.011] * 3, iron, 9, 'rung'))
    M_hot('steps', *o)

def steps(brick, stone):
    """seven worn stone treads on a brick stair against the street wall"""
    o = []; x0, x1 = .5, 1.5; Y = [.2 + .285 * k for k in range(7)]; q = []; rnd = random.Random(2)
    for k, y in enumerate(Y):
        z = .19 * (k + 1); y1 = Y[k + 1] if k < 6 else FY
        q += [((x0, y, 0), (x0, y1, 0), (x0, y1, z - .055), (x0, y, z - .055)), ((x1, y, 0), (x1, y1, 0), (x1, y1, z - .055), (x1, y, z - .055)), ((x0, y, z - .19), (x1, y, z - .19), (x1, y, z - .055), (x0, y, z - .055))]
        def tread(u, v, y=y, y1=y1, z=z): dip = .011 * math.exp(-((u - .5 + .04 * math.sin(k)) / .22) ** 2) * (1 - .55 * v); return Vector((x0 - .02 + 1.04 * u, y - .022 + (y1 - y + .024) * v, z - dip))
        t = PC._grid('tread', 14, 5, tread, stone, out=(0, 0, 1)); s = t.modifiers.new('s', 'SOLIDIFY'); s.thickness = .055; s.offset = -1; bv = t.modifiers.new('b', 'BEVEL'); bv.width = .008; bv.segments = 2; bv.limit_method = 'ANGLE'; o.append(t)
    mid = Vector((1.0, 9, 0)); o.append(_face('stairbrick', q, brick, lambda p: ((p.y + p.x) / D + .1, p.z / 2.3), lambda c: Vector((c.x - 1.0, 0, 0)) if abs(c.x - 1.0) > .49 else Vector((0, -1, 0)))); M_hot('steps', *o)

def old_arch(now, stone, brickm):
    """the old stone arch in the back wall: seventeen voussoirs and quoined jambs. Bricked up with one brick out, or open on the tunnel"""
    o = []; n = 17; r0, r1 = AW, AW + .19; rnd = random.Random(8)
    def block(P, name='voussoir'):                                              # P: four corners (x, z), going round
        jit = rnd.uniform(0, .014); g = .004; c = [sum(p[i] for p in P) / 4 for i in (0, 1)]; Q = [(p[0] + (c[0] - p[0]) * g / .1, p[1] + (c[1] - p[1]) * g / .1) for p in P]; V = [(x, BY - .16, z) for x, z in Q] + [(x, BY + .035 + jit, z) for x, z in Q]
        b = GL._mesh(V, [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], stone, (0, 0, 0), False, name); bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(b.data); bm.free(); m = b.modifiers.new('b', 'BEVEL'); m.width = .007; m.segments = 2; o.append(b)
    for k in range(n):
        a, b = math.pi * k / n, math.pi * (k + 1) / n; e = .035 if k == n // 2 else 0; block([(r0 * math.cos(a), AS + r0 * math.sin(a)), ((r1 + e) * math.cos(a), AS + (r1 + e) * math.sin(a)), ((r1 + e) * math.cos(b), AS + (r1 + e) * math.sin(b)), (r0 * math.cos(b), AS + r0 * math.sin(b))])
    for s in (-1, 1):
        z = 0.
        for k in range(5): h = AS / 5; w = (.15, .23)[k % 2]; block([(s * AW, z), (s * (AW + w), z), (s * (AW + w), z + h), (s * AW, z + h)], 'jamb'); z += h
    arch = lambda x: AS + math.sqrt(max(0, AW * AW - x * x))
    if not now:
        o.append(box((2 * AW + .02, .2, .04), (0, BY - .092, -.0185), stone, 0))
        X = cuts(-AW, AW, .05, ()); y = BY - .055; bx, bz, bw, bh = .12, .955, .208, .0735; X = sorted(set(X + [bx - bw / 2, bx + bw / 2])); q = []
        for a, b in zip(X, X[1:]):
            c = (a + b) / 2
            q += [((a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)) for z0, z1 in ((0, bz - bh / 2), (bz - bh / 2, bz + bh / 2)) if not (z0 > 0 and abs(c - bx) < bw / 2)] + [((a, y, bz + bh / 2), (b, y, bz + bh / 2), (b, y, arch(b)), (a, y, arch(a)))]
        fill = imgmat('vaultbrick-fill', brickwork('fill', 1.0, 1.8, 19, lambda u, z: np.full_like(u, .22), damp=.5, salts=.8, tint=(.82, .84, .88)), .95); o.append(_face('infill', q, fill, lambda p: (p.x + .5, p.z / 1.8), lambda c: Vector((0, 1, 0))))
        dk = mat('beyondthebrick', (.006, .006, .007), rough=1.); o.append(box((bw, .004, bh), (bx, y - .1, bz), dk, 0)); o += [box((bw, .1, .003), (bx, y - .05, bz + s * bh / 2), dk, 0) for s in (-1, 1)] + [box((.003, .1, bh), (bx + s * bw / 2, y - .05, bz), dk, 0) for s in (-1, 1)]
        lb = mat('loosebrick', (.24, .1, .06), rough=.95, tex=gen_textures()['plaster'], scale=4, amt=.6); o.append(box((bw - .012, .1, bh - .012), (bx + .006, y + .022, bz - .004), lb, .006, rot=(0, .02, .13)))
    else:
        L = 3.5; AR = AW + .007; tb = imgmat('vaultbrick-tunnel', brickwork('tunnel', L, 2.9, 23, lambda u, z: np.full_like(u, .42), damp=-1, salts=0., tint=(.8, .82, .84)), .95); A = [(AR, 0), (AR, .42), (AR, .84), (AR, AS)] + [(AR * math.cos(k * math.pi / 14), AS + AR * math.sin(k * math.pi / 14)) for k in range(1, 14)] + [(-AR, AS), (-AR, .84), (-AR, .42), (-AR, 0)]; S = [0]
        [S.append(S[-1] + math.hypot(q[0] - p[0], q[1] - p[1])) for p, q in zip(A, A[1:])]; Y = np.linspace(BY - .02, BY - .02 - L, 10); bend = lambda y: .55 * max(0, (BY - 1.2 - y)) ** 1.6 / 3.3; V, F, U = [], [], []
        for i in range(len(A) - 1):
            for a, b in zip(Y, Y[1:]): n0 = len(V); V += [(A[i][0] + bend(a), a, A[i][1]), (A[i + 1][0] + bend(a), a, A[i + 1][1]), (A[i + 1][0] + bend(b), b, A[i + 1][1]), (A[i][0] + bend(b), b, A[i][1])]; F.append((n0, n0 + 1, n0 + 2, n0 + 3)); U.append([((BY - a) / L, S[i] / 2.9), ((BY - a) / L, S[i + 1] / 2.9), ((BY - b) / L, S[i + 1] / 2.9), ((BY - b) / L, S[i] / 2.9)])
        t = GL._mesh(V, F, tb, (0, 0, 0), False, 'tunnel', U)
        if t.data.polygons[0].normal.x > 0: t.data.flip_normals()
        o.append(t); fl = imgmat('tunnelflags', flags_png('tflags', 1.2, L, 6), .8); o.append(PC._grid('tunnelfloor', 4, 8, lambda u, v: Vector((-.53 + 1.06 * u + bend(BY + .012 - (L + .16) * v), BY + .012 - (L + .16) * v, .002)), fl, out=(0, 0, 1))); e = BY - .15 - L; o.append(box((1.8, .01, 2.0), (bend(e), e - .02, 1.0), mat('tunnelend', (.01, .009, .008), rough=1.), 0))
    M_hot('arch', *o); return o

def plank_door(oak, iron):
    """the door you came in by: ledged and braced boards on strap hinges, a thumb latch, light under it"""
    t, w, h = DOOR; x = LX; o = []; n = 5
    for k in range(n): o.append(box((.032, w / n - .004, h - .012), (x - .03, t - w / 2 + (k + .5) * w / n, h / 2 + .006), oak, .004))
    for z in (.32, 1.02, 1.66): o.append(box((.026, w - .06, .13), (x - .001, t, z), oak, .006))
    for z0, z1 in ((.39, .95), (1.09, 1.59)): a, b = Vector((x - .002, t - w / 2 + .1, z0)), Vector((x - .002, t + w / 2 - .1, z1)); d = b - a; o.append(box((.022, .1, d.length), tuple((a + b) / 2), oak, .005, rot=(-math.atan2(d.y, d.z), 0, 0)))
    for s in (-1, 1): o.append(box((.13, .11, h + .1), (x - .012, t + s * (w / 2 + .055), (h + .1) / 2), oak, .01))
    o.append(box((.131, w + .28, .13), (x - .0115, t, h + .065), oak, .01))
    for z in (.32, 1.66): o += [box((.006, .52, .038), (x + .0155, t + w / 2 - .27, z), iron, .003), PM.rod((x + .02, t + w / 2 - .004, z - .04), (x + .02, t + w / 2 - .004, z + .04), .012, iron, 12)] + [PM.ico(.009, (x + .02, t + w / 2 - .12 - .13 * k, z), iron, 1) for k in range(3)]
    o.append(box((.16, w + .02, .04), (x - .072, t, -.0185), oak, .003))                                   # the sill: without it the sky shows under the door
    ly = t - w / 2 + .1; o += [box((.008, .045, .2), (x + .018, ly, 1.02), iron, .003), box((.012, .19, .02), (x + .03, ly + .03, 1.085), iron, .003), CH.tube(CH.smooth([(x + .02, ly, 1.08), (x + .062, ly, 1.06), (x + .066, ly, 1.0), (x + .02, ly, .955)], 5), [.008, .011, .008], iron, 9, 'latch')]
    M_hot('wayback', *o)


# ---------------------------------------------------------------------------------------------------------------- furniture and things
def shovel(at, lean, iron, ash):
    """a coal shovel with a turned D grip, stuck in the heap and leaning on the wall"""
    o = [PC._grid('blade', 12, 12, lambda u, v: Vector(((u - .5) * (.23 - .03 * v), .05 * (abs(u - .5) * 2) ** 2.2 + .02 * v * v, v * .3)), iron, out=(0, 1, 0), thick=.0035), CH.tube([(0, .02, .27), (0, .026, .42)], [.02, .017], iron, 10, 'socket'), CH.tube([(0, .026, .4), (.003, .028, .7), (0, .026, 1.0)], [.0165, .015, .0165], ash, 10, 'shaft')]
    o += [CH.tube(CH.smooth([(0, .026, .98), (s * .035, .026, 1.02), (s * .056, .026, 1.07), (s * .056, .026, 1.115)], 4), [.013, .010, .010], ash, 8, 'grip') for s in (-1, 1)] + [PM.rod((-.07, .026, 1.115), (.07, .026, 1.115), .0145, ash, 12)]
    return PM.place(o, at, lean[2], (lean[0], lean[1], 0))

def coal_bin(coal, x0, x1, y0, h0, h1, level, plank, iron, dark, seed=5, strays=4):
    """a planked coal bunker against the street wall (Marie, 30 Dec: "that coal wouldn't just be on the ground. It would be in a bin"): two posts, boards dropped into slots across the front, the
    top one left out so a shovel can get in, sides that slope down to it, iron straps; the house's broken coal heaped inside and highest at the back, where the chute drops it. `coal`: the
    picture room's lumps, its mound first. Returns everything"""
    r = random.Random(seed); y1 = FY - .004; o = []; w = x1 - x0; t = .026
    for x in (x0 + .035, x1 - .035): o.append(box((.07, .07, h0 + .09), (x, y0 + .035, (h0 + .09) / 2), plank, .006))
    n = max(2, round(h0 / .17)); b = h0 / n
    for k in range(n): o.append(box((w - .15, t, b - .007), ((x0 + x1) / 2, y0 + .036, b * (k + .5)), plank, .004, rot=(0, r.uniform(-.004, .004), 0)))
    for x in (x0 + .013, x1 - .013):                                             # the sides: boards cut on the slope
        L = y1 - y0 - .07; m = 4
        for k in range(m): ya, yb = y0 + .07 + L * k / m + .002, y0 + .07 + L * (k + 1) / m - .002; za, zb = [h0 + (h1 - h0) * (q - y0 - .07) / L for q in (ya, yb)]; V = [(x + s * t / 2, y, z) for s in (-1, 1) for y, z in ((ya, 0), (yb, 0), (yb, zb), (ya, za))]; q = GL._mesh(V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], plank, (0, 0, 0), False, 'binside'); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); o.append(q)
        s = -1 if x < (x0 + x1) / 2 else 1; a, c = Vector((x + s * .0145, y0 + .07, h0 - .07)), Vector((x + s * .0145, y1, h1 - .07)); d = c - a; o.append(box((.004, d.length, .036), tuple((a + c) / 2), iron, .001, rot=(math.atan2(d.z, d.y), 0, 0)))
    for z in (h0 * .22, h0 * .8): o.append(box((w + .008, .004, .034), ((x0 + x1) / 2, y0 - .002, z), iron, .001)); o += [PM.ico(.0075, (x, y0 - .005, z), iron, 1, (1, .6, 1)) for x in (x0 + .035, x1 - .035)]
    top = lambda x, y: level + (h1 - level + .02) * max(0, (y - y0 - .06) / (y1 - y0 - .06)) ** 1.15 * (1 - .28 * abs((x - (x0 + x1) / 2) / (w / 2)) ** 2) + .012 * math.sin(x * 19 + y * 13)
    mound = coal[0]; name = mound.name; cm = mound.data.materials[0]; bpy.data.objects.remove(mound); coal.pop(0)
    o.append(PC._grid('coalbed', 18, 12, lambda u, v: (lambda x, y: Vector((x, y, top(x, y) - .03)))(x0 + .028 + (w - .056) * u, y0 + .05 + (y1 - y0 - .05) * v), mat('coaldust', (.012, .011, .011), rough=1.), out=(0, 0, 1)))
    for k, q in enumerate(coal):
        if k < strays: x, y, z = r.uniform(x0 + .1, x1 + .1), y0 - r.uniform(.05, .3), .022
        else: x, y = r.uniform(x0 + .06, x1 - .06), y0 + .09 + (y1 - y0 - .13) * r.random() ** .9; z = top(x, y) + r.uniform(-.012, .018)
        q.location = (x, y, z)
    return o + coal, top

def crate(x, y, z, pine, dark, ang=0., word=None, lid=True, w=.52, d=.4, h=.37):
    """a slatted deal crate with corner battens, rope handles, and what it is stencilled with"""
    o = [box((w - .03, d - .03, h - .03), (0, 0, h / 2), dark, 0)]; rn = random.Random(int(abs(x * 97 + z * 31 + y * 13)))
    for k in range(3):
        zz = .062 + k * (h - .124) / 2; o += [box((w, .014, .1), (0, s * (d / 2 - .007), zz), pine, .003, rot=(0, rn.uniform(-.006, .006), 0)) for s in (-1, 1)] + [box((.0135, d - .03, .099), (s * (w / 2 - .007), 0, zz), pine, .003) for s in (-1, 1)]
    o += [box((.045, .013, h - .004), (s * (w / 2 - .03), q * (d / 2 + .0062), h / 2), pine, .003) for s in (-1, 1) for q in (-1, 1)]
    if lid: o += [box((w + .008, d / 4 - .005, .014), (rn.uniform(-.004, .004), -d / 2 + (k + .5) * d / 4, h + .005), pine, .003) for k in range(4)]
    rope = mat('rope', (.32, .24, .13), rough=1., tex=gen_textures()['nap'], scale=9, amt=.5) if not bpy.data.materials.get('rope') else bpy.data.materials['rope']
    for s in (-1, 1): o.append(CH.tube(CH.smooth([(s * (w / 2), -.07, h * .66), (s * (w / 2 + .02), -.06, h * .58), (s * (w / 2 + .026), 0, h * .5), (s * (w / 2 + .02), .06, h * .58), (s * (w / 2), .07, h * .66)], 4), [.008] * 3, rope, 7, 'rope'))
    if word: o.append(plane_img(stencil(word), .26, .085, (0, d / 2 + .0008, h / 2), (math.pi / 2, 0, math.pi), name='stencil', rough=.9))
    return PM.place(o, (x, y, z), ang)

def stencil(word):
    im = Image.new('RGB', (520, 170), (112, 82, 50)); d = ImageDraw.Draw(im); r = random.Random(4); [d.line((0, y, 520, y + r.uniform(-3, 3)), fill=tuple(int(v * r.uniform(.86, 1.1)) for v in (112, 82, 50)), width=3) for y in range(0, 170, 6)]
    f = GL.FELL('r', 120); s = min(1, 470 / f.getlength(word)); d.text((260, 80), word, font=GL.FELL('r', 120 * s), fill=(34, 24, 18), anchor='mm'); return PM.put(im, 'vault-st-' + ''.join(c for c in word if c.isalnum()))

def straw(x, y, z, w, d, m, n=46, seed=1):
    r = random.Random(seed); V, F = [], []
    for _ in range(n):
        a = r.uniform(0, math.pi); l = r.uniform(.05, .13); c = Vector((x + r.uniform(-w, w) / 2, y + r.uniform(-d, d) / 2, z + r.uniform(0, .03))); t = Vector((math.cos(a), math.sin(a), r.uniform(-.25, .35))) * l / 2; s = Vector((-math.sin(a), math.cos(a), 0)) * .0022; b = len(V)
        V += [tuple(c - t - s), tuple(c - t + s), tuple(c + s + Vector((0, 0, .008))), tuple(c - s + Vector((0, 0, .008))), tuple(c + t - s), tuple(c + t + s)]; F += [(b, b + 3, b + 2, b + 1), (b + 3, b + 4, b + 5, b + 2)]
    o = GL._mesh(V, F, m, (0, 0, 0), False, 'straw')
    if sum(p.normal.z for p in o.data.polygons) < 0: o.data.flip_normals()
    return o

def jar(loc, r, h, liq=None, thing=None, word=None, face=0.):
    """a specimen jar with a ground lid tied down under bladder; whatever is in it, in spirit"""
    g = GL.glass_m('clearglass', (.62, .68, .66)); L = [(r * .9, 0, 1), (r, .006), (r, h * .86), (r * .93, h * .93), (r * .84, h * .95), (r * .84, h, 1)]; sk = bpy.data.materials.get('bladder') or mat('bladder', (.46, .38, .24), rough=.7, tex=gen_textures()['nap'], scale=6, amt=.4); st = bpy.data.materials.get('jarstring') or mat('jarstring', (.2, .13, .07), rough=1.)
    o = [GL.turn(L, loc, g, 22, 2, 'jar'), GL.turn([(r * .95, h * .925, 1), (r * .92, h * .965), (r * .9, h + .003), (r * .6, h + .008), (0, h + .009, 1)], loc, sk, 22, 2, 'bladder'), PM.torus(r * .9, .0028, (loc[0], loc[1], loc[2] + h * .957), st, seg=22, minor=5)]
    if liq: o.append(GL.drink(L, h * .8, loc, liq, segs=20))
    if thing: o.append(PM.ico(r * .5, (loc[0], loc[1], loc[2] + h * .4), thing, 2, (1, .8, 1.25), .35, int(h * 1000)))
    if word: o.append(GL.wrap(GL.paper_label('v' + word, [(word, 'i', 60)], h=130), r + .0006, h * .42, h * .3, r * 1.3, face, loc, 'v' + word))
    return o

def microscope(loc, ang, brass, black):
    """a Zeiss compound stand of about 1870: a horseshoe foot, a pillar, a curved limb, a round stage with a mirror under it, a draw tube that slides"""
    o = []; n = 22; A = [math.pi * (.18 + 1.64 * k / n) for k in range(n + 1)]; V, F = [], []
    for z in (0, .017):
        for a in A: V += [(.062 * math.cos(a), .058 * math.sin(a), z), (.032 * math.cos(a), .03 * math.sin(a), z)]
    N = 2 * (n + 1)
    for k in range(n): b = 2 * k; F += [(b, b + 1, b + 3, b + 2), (N + b, N + b + 2, N + b + 3, N + b + 1), (b, b + 2, N + b + 2, N + b), (b + 1, N + b + 1, N + b + 3, b + 3)]
    F += [(0, N, N + 1, 1), (2 * n, 2 * n + 1, N + 2 * n + 1, N + 2 * n)]; f = GL._mesh(V, F, black, (0, 0, 0), False, 'horseshoe'); bm = bmesh.new(); bm.from_mesh(f.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(f.data); bm.free(); f.modifiers.new('b', 'BEVEL').width = .003; o.append(f)
    o.append(GL.turn([(.012, 0, 1), (.013, .004), (.009, .01), (.0085, .07), (.012, .078), (.012, .09, 1), (0, .09, 1)], (-.045, 0, .016), brass, 18, 2, 'pillar'))
    top = [PM.rod((-.045, -.016, 0), (-.045, .016, 0), .011, brass, 14), GL.turn([(0, 0, 1), (.036, 0, 1), (.037, .002), (.037, .006), (.036, .008, 1), (0, .008, 1)], (.005, 0, .012), black, 28, 1, 'stage'), CH.tube(CH.smooth([(-.045, 0, 0), (-.052, 0, .05), (-.05, 0, .1), (-.03, 0, .128)], 5), [.009, .010, .009], brass, 10, 'limb'), box((.05, .02, .016), (-.012, 0, .128), brass, .003)]
    top += [GL.turn([(.0045, 0, 1), (.008, .004), (.008, .018), (.011, .02, 1), (.0135, .03), (.0135, .098, 1), (.016, .1), (.016, .106, 1), (.0115, .107, 1), (.0115, .168, 1), (.0145, .17), (.0145, .18, 1), (.006, .181, 1), (0, .179, 1)], (.005, 0, .034), brass, 22, 1, 'tube'), PM.rod((-.034, -.022, .118), (-.034, .022, .118), .0045, brass, 8)] + [GL.turn([(0, 0, 1), (.01, 0, 1), (.0115, .002), (.0115, .006), (.01, .008, 1), (0, .008, 1)], (0, 0, 0), brass, 18, 1, 'knob') for _ in (0, 1)]
    for s, k in ((1, top[-1]), (-1, top[-2])): PM.aim_z(k, (-.034, s * .018, .118), (-.034, s * .03, .118))
    top += [box((.026, .075, .0012), (.005, .004, .021), GL.glass_m('clearglass-pane', (.62, .68, .66)), 0)]; PM.place(top, (0, 0, .104), 0, (0, -.24, 0)); o += top
    mr = GL.turn([(0, .003, 1), (.017, .001, 1), (.0195, 0, 1), (.0205, .003), (.019, .006, 1), (0, .006, 1)], (0, 0, 0), brass, 22, 1, 'mirror'); PM.aim_z(mr, (.004, 0, .055), (.05, .02, .12)); o += [mr, PM.rod((-.04, 0, .06), (.0, 0, .055), .003, brass, 7)]
    return PM.place(o, loc, ang)

def retort(loc, ang, iron, brass, liq, flame=False):
    """a glass retort in a ring on an iron stand, a spirit lamp under it, its neck running down into a receiver"""
    g = GL.glass_m('clearglass', (.62, .68, .66)); o = [box((.13, .09, .012), (0, 0, .006), iron, .003), PM.rod((-.052, 0, .01), (-.052, 0, .33), .0045, iron, 8), PM.torus(.036, .0035, (0, 0, .165), iron, seg=26, minor=6), PM.rod((-.052, 0, .165), (-.036, 0, .165), .0035, iron, 7), box((.018, .014, .016), (-.052, 0, .165), brass, .003)]
    b = [(0, 0, 1), (.018, .003), (.041, .022), (.048, .048), (.041, .074), (.026, .092), (.019, .104, 1)]; o += [GL.turn(b, (0, 0, .152), g, 24, 3, 'bulb'), GL.drink(b, .04, (0, 0, .152), liq, segs=22), CH.tube(CH.smooth([(0, 0, .252), (.006, 0, .276), (.035, 0, .283), (.08, 0, .255), (.15, 0, .185), (.196, 0, .135)], 5), [.0195, .015, .0075, .0055], g, 12, 'neck')]
    o += [GL.turn([(.026, 0, 1), (.03, .004), (.031, .022), (.022, .04), (.009, .046, 1), (.009, .054, 1), (.004, .055, 1)], (0, 0, .013), g, 20, 2, 'spiritlamp'), GL.drink([(.026, 0, 1), (.03, .004), (.031, .022), (.022, .04)], .024, (0, 0, .013), GL.glass_m('spiritglass', (.5, .6, .62)), segs=18), GL.turn([(.0095, .052, 1), (.0105, .056), (.0105, .064, 1), (0, .066, 1)], (0, 0, .013), brass, 14, 1, 'cap')]
    f = [(.022, 0, 1), (.033, .006), (.034, .02), (.012, .06), (.0105, .085, 1), (.0135, .087, 1)]; o += [GL.turn(f, (.212, 0, 0), g, 20, 2, 'receiver'), GL.drink(f[:4], .014, (.212, 0, 0), liq, segs=18)]
    return PM.place(o, loc, ang)

def phial(kind, loc, liq, corkm, word=None, face=0.):
    """a chemist's bottle: 'tall', 'squat' or 'round', corked, a paper label on it"""
    g = GL.glass_m('brownglass', (.13, .05, .015)) if kind == 'squat' else GL.glass_m('greenglass', (.05, .13, .05)) if kind == 'round' else GL.glass_m('clearglass', (.62, .68, .66)); L = {'tall': [(.022, 0, 1), (.026, .003), (.0265, .11), (.022, .125), (.0105, .135), (.0095, .155, 1), (.0135, .158, 1), (.0135, .163, 1), (.008, .163, 1)], 'squat': [(.03, 0, 1), (.035, .004), (.0355, .065), (.03, .082), (.0125, .092), (.0115, .108, 1), (.016, .111, 1), (.016, .117, 1), (.0095, .117, 1)], 'round': [(.02, 0, 1), (.034, .012), (.04, .035), (.032, .06), (.013, .075), (.0105, .115, 1), (.0145, .118, 1), (.0145, .123, 1), (.0085, .123, 1)]}[kind]
    lv = {'tall': .082, 'squat': .046, 'round': .04}[kind]; o = [GL.turn(L, loc, g, 20, 2, 'phial'), GL.drink(L, lv, loc, liq, segs=18), GL.cork(L[-1][0] + .0005, (loc[0], loc[1], loc[2] + L[-1][1] - .002), corkm)]
    if word: r = max(p[0] for p in L); o.append(GL.wrap(GL.paper_label('ph' + word, [(word, 'i' if not word.isdigit() else 'r', 78)], h=190), r + .0006, {'tall': .062, 'squat': .036, 'round': .035}[kind], .034, .046, face, loc, 'ph' + word))
    return o

def oil_lamp(loc, brass, flame):
    """a brass hand lamp, turned low: a font with a ring to carry it by, a burner with a wick wheel, a glass chimney"""
    g = GL.glass_m('clearglass-pane', (.62, .68, .66)); x, y, z = loc; o = [GL.turn([(0, 0, 1), (.062, 0, 1), (.066, .004), (.05, .013), (.03, .02), (.028, .028), (.05, .04), (.062, .06), (.06, .082), (.04, .1), (.02, .108), (.019, .118, 1), (.025, .12), (.025, .126, 1), (.019, .127, 1), (.021, .142), (.03, .148), (.031, .154, 1), (.012, .156, 1), (0, .156, 1)], loc, brass, 36, 2, 'font')]
    o.append(PM.torus(.024, .004, (x + .083, y, z + .062), brass, rot=(math.pi / 2, 0, 0), seg=26, minor=7)); o += [PM.rod((x, y - .02, z + .134), (x, y - .043, z + .134), .0022, brass, 6), GL.turn([(0, 0, 1), (.008, 0, 1), (.009, .002), (.008, .004, 1), (0, .004, 1)], (0, 0, 0), brass, 14, 1, 'wheel')]; PM.aim_z(o[-1], (x, y - .041, z + .134), (x, y - .05, z + .134))
    o.append(GL.turn([(.0275, .15, 1), (.0275, .165), (.04, .195), (.038, .225), (.025, .265), (.0235, .33), (.025, .352, 1), (.0238, .352, 1)], loc, g, 26, 3, 'chimney')); f = GL.turn([(.004, .158, 1), (.0105, .168), (.0098, .184), (.004, .204), (0, .214, 1)], loc, flame, 14, 3, 'flame'); f.visible_shadow = False; o.append(f); return o

def camp_cot(cx, cy, L, w, oak, canvas, iron):
    """a folding camp cot: canvas slung between two ash poles, three pairs of crossed legs"""
    h = .43; o = [PM.rod((cx + s * w / 2, cy - L / 2, h), (cx + s * w / 2, cy + L / 2, h), .017, oak, 12) for s in (-1, 1)]
    o.append(PC._grid('cotcanvas', 16, 26, lambda u, v: Vector((cx + (u - .5) * w, cy + (v - .5) * (L - .05), h + .014 - .045 * math.sin(math.pi * u) ** 1.3 * (1 - .25 * abs(v - .5)))), canvas, out=(0, 0, 1), thick=.004))
    for y in (-L / 2 + .16, 0, L / 2 - .16): o += [PM.aim(box((.03, .02, 1.), (0, 0, 0), oak, 0), (cx - s * w * .46, cy + y + s * .011, .0), (cx + s * w * .5, cy + y + s * .011, h - .01)) for s in (-1, 1)] + [PM.rod((cx, cy + y - .03, h / 2), (cx, cy + y + .03, h / 2), .007, iron, 8)]
    for q in o:
        if q.name.startswith('Cube') or (len(q.data.vertices) == 8 and q.dimensions.z > .9): q.scale.z = (Vector((w * .96, 0, h))).length
    return o

def feather_pillow(cx, cy, z, w, d, m, seed=2):
    """a real pillow: plump, slept on, a hollow where a head was, the ticking puckered at its seams"""
    r = random.Random(seed); ph = [r.uniform(0, 6) for _ in range(4)]
    def pt(u, v, s):
        a, b = u * 2 - 1, v * 2 - 1; q = max(0., 1 - abs(a) ** 2.4) * max(0., 1 - abs(b) ** 2.4); f = q ** .5; hol = .3 * math.exp(-((a - .1) ** 2 / .2 + b * b / .3)); e = 1 - f
        k = (.088 if s > 0 else .03) * f * (1 - (hol if s > 0 else 0)) + (.005 * math.sin(a * 6 + ph[0]) * math.sin(b * 5 + ph[1]) + .004 * e * math.sin(a * 31 + ph[2]) * (abs(b) > abs(a)) + .004 * e * math.sin(b * 27 + ph[3]) * (abs(a) >= abs(b))) * f * (s > 0)
        return Vector((cx + a * w / 2 * (1 - .09 * (1 - b * b)), cy + b * d / 2 * (1 - .1 * (1 - a * a)), z + .034 + s * k))
    return [PC._grid('pillow', 34, 26, lambda u, v: pt(u, v, 1), m, uv=lambda u, v: (u * 3, v * 2), out=(0, 0, 1)), PC._grid('pillow', 16, 12, lambda u, v: pt(u, v, -1), m, out=(0, 0, -1))]

def ticking_png():
    im = Image.new('RGB', (512, 512), (178, 168, 142)); d = ImageDraw.Draw(im)
    for x in range(0, 512, 64): [d.line((x + o, 0, x + o, 512), fill=(70, 74, 96), width=w) for o, w in ((6, 9), (20, 3), (27, 3))]
    p = os.path.join(TEX, 'vault-ticking.png'); im.save(p); return p

def wool_png():
    """red blanket wool with two black bands at each end, in a coarse twill"""
    n = 1200; g = np.random.default_rng(12); y, x = np.mgrid[0:n, 0:n].astype(np.float32); im = np.zeros((n, n, 3), np.float32); im[:] = (92, 24, 22)
    for c, w in ((.085, .028), (.15, .010), (.915, .028), (.85, .010)): im[abs(x / n - c) < w] = (24, 17, 18)
    tw = .5 + .5 * np.sin((x + y) * .9); im *= (.86 + .2 * tw + .09 * _noise(n, n, 3, g) + .07 * _noise(n, n, 90, g))[..., None]; p = os.path.join(TEX, 'vault-wool.png'); Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(p); return p

def blanket(cx, cy, w, y0, y1, z, m, over=.2, hem=None):
    """a wool blanket thrown over a bed: it sags with the canvas, falls over the open side in folds, and is pushed back at one corner"""
    f = lambda s: math.sin(s * 17 + 1.2 * math.sin(s * 5)) * .5 + math.sin(s * 39 + 1) * .2; T = w + over
    def fn(u, v):
        q = u * T; y = y0 + (y1 - y0) * v + .06 * math.sin(u * 3.1) * max(0, v - .7) / .3; rum = .009 * math.sin(v * 13 + u * 6) * math.sin(u * 7 + 1) + .008 * math.sin(v * 7 - u * 9) + .012 * math.exp(-((v - .3 - .35 * u) / .05) ** 2) + .010 * math.exp(-((v - .72 + .3 * u) / .04) ** 2); e = .016 * math.sin(min(1, (1 - v) * 9) * math.pi / 2)
        if q < w: return Vector((cx - w / 2 + q, y, z + .034 - .036 * math.sin(math.pi * q / w) + rum + e * .5))
        k = q - w; a = min(1, k / .04); return Vector((cx + w / 2 + .02 + .012 * a + (.016 * f(v * 2.3) + .008) * min(1, k / .16), y, z + .034 + e * .5 + rum * (1 - a) - k + .012 * a))
    return [PC._grid('blanket', 52, 60, fn, m, uv=lambda u, v: (v, u), out=(.3, 0, 1), thick=.007)]

def laid_dress(cx, cy, z, m, lace, jet, w=.44, d=.27, ang=0.):
    """a wool dress folded small and laid down: soft layers that sag over each other, the bodice on top with its jet buttons and a lace collar, one sleeve fallen across"""
    r = random.Random(6); o = []; H = 0.
    for k in range(4):
        w_, d_ = w * (1 - .012 * k) * r.uniform(.985, 1.01), d * (1 - .015 * k) * r.uniform(.98, 1.01); x_, y_ = r.uniform(-.006, .006), r.uniform(-.005, .005); h = (.03, .026, .024, .02)[k]; ph = r.uniform(0, 6)
        def fn(u, v, w_=w_, d_=d_, x_=x_, y_=y_, h=h, H=H, ph=ph, k=k):
            a, b = u * 2 - 1, v * 2 - 1; ed = (max(0, 1 - abs(a) ** 9) * max(0, 1 - abs(b) ** 7)) ** .5; sag = -.006 * (k + 1) / 2 * (abs(a) ** 3 * .5 + abs(b) ** 3 * .4); wr = .004 * math.sin(a * 5 + b * 3 + ph) + .0035 * math.sin(a * 13 - b * 5 + ph * 2) * abs(b)
            return Vector((x_ + a * w_ / 2 * (1 - .006 * math.sin(b * 6 + ph)), y_ + b * d_ / 2 * (1 - .01 * math.sin(a * 7 + ph)), H + h * ed + (sag + wr) * ed))
        o.append(PC._grid('dress', 40, 26, fn, m, out=(0, 0, 1))); H += h * .82
    top = lambda x, y: H + .006 - .007 * (abs(x / w * 2) ** 3 + abs(y / d * 2) ** 3)
    o += [PM.ico(.0062, (-.012 + .001 * k, -.09 + .036 * k, top(0, -.09 + .036 * k) + .003), jet, 2, (1, 1, .7)) for k in range(4)]
    P = [Vector((.052 * math.cos(a) * (1.15 if math.sin(a) < 0 else 1), .075 + .028 * math.sin(a), top(.05, .075) + .004 + .002 * math.sin(a * 9))) for a in np.linspace(-.35 * math.pi, 1.35 * math.pi, 40)]
    o.append(PC._grid('collar', 39, 3, lambda u, v: P[min(39, int(round(u * 39)))] + Vector((math.cos(-.35 * math.pi + u * 1.7 * math.pi), math.sin(-.35 * math.pi + u * 1.7 * math.pi), -.1)) * (.024 * v * (1 + .16 * math.sin(u * 75))), lace, out=(0, 0, 1), thick=.0015))
    S = CH.smooth([(-.15, .06, top(-.15, .06) + .012), (-.06, .0, top(-.06, 0) + .014), (.05, -.04, top(.05, -.04) + .013), (.15, -.05, top(.15, -.05) + .012), (.225, -.02, top(.18, 0) - .012)], 6)
    q = CH.tube(S, [.026, .025, .022, .021, .024], m, 14, 'sleeve'); c = [v.co.z for v in q.data.vertices]
    for v in q.data.vertices: x, y = v.co.x, v.co.y; b = top(min(.2, max(-.2, x)), y); v.co.z = b + (v.co.z - b) * .55
    o.append(q); return PM.place(o, (cx, cy, z), ang)

def folded(cx, cy, z, w, d, n, m, ang=0., t=.017, seed=1):
    """cloth folded and laid in a pile, each fold with a soft round edge"""
    r = random.Random(seed); o = [box((w * (1 - .02 * r.random()), d * (1 - .03 * r.random()), t * .96), (r.uniform(-.004, .004), r.uniform(-.004, .004), t * (k + .5)), m, t * .46, rot=(0, 0, r.uniform(-.015, .015))) for k in range(n)]; return PM.place(o, (cx, cy, z), ang)

def box_stove(loc, ang, iron, lit=None, pipe=None):
    """a small cast-iron box stove on bowed legs: panelled sides, a hearth lip, a barred door, a lid with a lifter, and a pipe that goes through `pipe` (points)"""
    o = [box((.36, .44, .34), (0, 0, .33), iron, .02), box((.42, .5, .03), (0, 0, .515), iron, .012), box((.41, .49, .028), (0, 0, .15), iron, .01), box((.28, .13, .022), (0, -.29, .155), iron, .008), box((.3, .36, .014), (0, 0, .537), iron, .006)]
    o += [box((.012, .32, .22), (s * .183, 0, .33), iron, .006) for s in (-1, 1)] + [box((.008, .24, .14), (s * .19, 0, .33), iron, .005) for s in (-1, 1)]
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(CH.tube(CH.smooth([(sx * .14, sy * .18, .145), (sx * .175, sy * .215, .11), (sx * .168, sy * .21, .055), (sx * .195, sy * .235, .012)], 4), [.02, .017, .013, .018], iron, 9, 'leg'))
    o += [box((.25, .012, .22), (0, -.224, .34), iron, .006)] + [PM.rod((-.13, -.232, .34 + s * .07), (-.13, -.232, .34 + s * .1), .008, iron, 8) for s in (-1, 1)] + [CH.tube([(.095, -.23, .35), (.095, -.262, .35), (.13, -.268, .345)], [.007, .007, .009], iron, 8, 'catch')]
    if lit: g = box((.18, .004, .1), (0, -.2325, .33), lit, 0); g.visible_shadow = False; o += [g] + [box((.0125, .012, .11), (-.085 + .0425 * k, -.238, .33), iron, .002) for k in range(5)] + [box((.2, .013, .014), (0, -.2385, .33 + s * .056), iron, .002) for s in (-1, 1)]
    else: o += [box((.17, .01, .13), (0, -.232, .34), iron, .008), PM.torus(.032, .005, (0, -.238, .34), iron, rot=(math.pi / 2, 0, 0), seg=22, minor=6)]
    o += [GL.turn([(0, 0, 1), (.075, 0, 1), (.078, .004), (.074, .01), (.02, .013, 1), (0, .013, 1)], (0, -.07, .543), iron, 26, 1, 'lid'), GL.turn([(.075, 0, 1), (.078, .004), (.064, .02), (.062, .05, 1)], (0, .12, .543), iron, 26, 1, 'collar')]
    if pipe: P = [Vector(p) for p in pipe]; Q = P[:-3] + CH.smooth(P[-4:], 6)[7:] if len(P) > 5 else P; o.append(CH.tube(Q, [.0615] * 3, iron, 28, 'pipe')); o += [GL.turn([(.0625, -.018, 1), (.066, -.012), (.066, .012), (.0625, .018, 1)], tuple(p), iron, 22, 1, 'joint') for p in P[1:-1] if abs(p.x) < 1e-4 and abs(p.y - .12) < 1e-4]
    return PM.place(o, loc, ang)

def pinned(path, w, h, y, z, brass, tilt=0.):
    """a sheet of paper on the right-hand wall, held by four brass pins, one corner coming away"""
    def fn(u, v): a, b = (u - .5) * w, (v - .5) * h; return Vector((RX - .004 - .016 * max(0, u - .72) ** 1.4 * max(0, .3 - v) ** .8 * 12, y - a * math.cos(tilt) + b * math.sin(tilt), z + b * math.cos(tilt) + a * math.sin(tilt)))
    o = [PC._grid('lease', 14, 18, fn, imgmat('leasepic', path, .9), out=(-1, 0, 0))]
    for u, v in ((.06, .955), (.94, .955), (.06, .05)): p = fn(u, v); o.append(PM.ico(.0065, (p.x - .003, p.y, p.z), brass, 1, (.6, 1, 1)))
    return o

def chaise(cx, y0, y1, wood, vel, brass, depth=.7):
    """a chaise longue of 1889, along the wall: a buttoned seat, a scrolled head at the arch end, a low back that sweeps down from it, turned legs on casters"""
    L = y1 - y0; cy = (y0 + y1) / 2; zs = .3; wall = cx - depth / 2; o = [box((depth - .02, L - .1, .075), (cx, cy + .02, zs - .035), wood, .012), box((depth + .008, L - .08, .02), (cx, cy + .02, zs - .005), wood, .006)]
    for x in (cx - depth / 2 + .06, cx + depth / 2 - .06):
        for y in (y0 + .14, y1 - .1): o += [GL.turn([(.012, .045, 1), (.017, .055), (.013, .075), (.024, .12), (.028, .155), (.018, .19), (.03, .205), (.03, .235, 1)], (x, y, 0), wood, 18, 3, 'leg'), PM.torus(.016, .0085, (x, y, .025), brass, rot=(math.pi / 2, 0, 0), seg=18, minor=7), PM.rod((x, y, .028), (x, y, .05), .008, brass, 8)]
    n = (5, 11); B = [((i + .5 + (.5 if j % 2 else 0)) / (n[0] + .5), (j + .7) / (n[1] + .4)) for j in range(n[1]) for i in range(n[0])]
    def dimple(u, v, su, sv): return sum(math.exp(-(((u - a) * su) ** 2 + ((v - b) * sv) ** 2) / .0011) for a, b in B if abs(v - b) * sv < .1)
    def seat(u, v): a, b = u * 2 - 1, v * 2 - 1; e = max(0., (1 - abs(a) ** 7) * (1 - abs(b) ** 12)) ** .5; return Vector((cx + a * depth / 2 * .985, cy + .02 + b * (L / 2 - .045), zs + .02 + .125 * e + .012 * (1 - a * a) - .024 * dimple(u, v, depth, L) * e))
    o.append(PC._grid('chaiseseat', 60, 130, seat, vel, uv=lambda u, v: (u * 2, v * 5), out=(0, 0, 1))); o += [PM.ico(.0115, tuple(seat(a, b) + Vector((0, 0, .004))), vel, 1, (1, 1, .6)) for a, b in B]
    S = CH.smooth([(y0 + .2, 0, zs + .1), (y0 + .13, 0, zs + .2), (y0 + .09, 0, zs + .33), (y0 + .035, 0, zs + .445), (y0 - .045, 0, zs + .475), (y0 - .1, 0, zs + .43), (y0 - .098, 0, zs + .36), (y0 - .05, 0, zs + .33), (y0 - .01, 0, zs + .3), (y0 + .0, 0, zs + .18), (y0 + .03, 0, zs - .02)], 6); m_ = len(S) - 1
    def head(u, v): p = S[min(m_, int(round(v * m_)))]; a = u * 2 - 1; r = 1 - .03 * abs(a) ** 8; f = .006 * math.cos(u * math.pi * 14) * math.sin(math.pi * min(1, v * 1.6)) ** 2 * (v < .62); return Vector((cx + a * depth / 2 * r, p[0] + f, p[2]))
    o.append(PC._grid('chaisehead', 56, m_, head, vel, uv=lambda u, v: (u * 2, v * 2.4), out=(0, .3, 1)))
    for s in (-1, 1):                                                       # the ends of the scroll: a pleated round, a button
        x = cx + s * depth / 2; c = Vector((x - s * .006, y0 - .032, zs + .4)); V = [tuple(c + Vector((s * .012, 0, 0)))]; ring = [Vector((x - s * .012, p[0], p[2])) for p in S]; V += [tuple(p) for p in ring]; F = [(0, k + 1, k + 2) for k in range(len(ring) - 1)] + [(0, len(ring), 1)]; q = GL._mesh(V, F, vel, (0, 0, 0), False, 'scrollend')
        if sum((p.normal * p.area for p in q.data.polygons), Vector()).x * s < 0: q.data.flip_normals()
        o += [q, PM.ico(.02, tuple(c + Vector((s * .014, 0, 0))), wood, 2, (.6, 1, 1))]
    def back(u, v): t = u; h = (.22 * (1 - t) ** 1.4 + .05) * min(1, .35 + t * 9); y = y0 + .12 + (L * .62) * t; a = v * math.pi; return Vector((wall + .055 + .05 * math.cos(a), y, zs + .13 + h * (math.sin(a) ** .55 if 0 < v < 1 else 0)))
    o.append(PC._grid('chaiseback', 46, 14, back, vel, uv=lambda u, v: (u * 3, v), out=(1, 0, 1))); return o

def cot_rolled(x, y, ash, canvas, iron, lean=.07):
    """the camp cot, folded up and stood against the wall: two poles with the canvas wound round them, the legs shut between"""
    o = [PM.rod((s * .052, 0, 0), (s * .052, 0, 1.78), .016, ash, 12) for s in (-1, 1)]; ph = random.Random(3)
    def fn(u, v): a = u * 2 * math.pi; r = 1 + .05 * math.sin(a * 5 + v * 7) + .045 * math.sin(a * 11 - v * 9) + .02 * math.sin(v * 23); return Vector((.074 * r * math.cos(a) * (1 - .12 * math.exp(-((v - .25) / .03) ** 2) - .12 * math.exp(-((v - .74) / .03) ** 2)), .036 * r * math.sin(a), .16 + 1.38 * v))
    o.append(PC._grid('cotroll', 36, 40, fn, canvas, uv=lambda u, v: (u, v * 4)))
    if sum(p.normal.dot(Vector((p.center.x, p.center.y, 0))) for p in o[-1].data.polygons) < 0: o[-1].data.flip_normals()
    o += [PM.torus(.056, .006, (0, 0, z), bpy.data.materials['rope'], seg=30, minor=6, scale=(1.3, .74, 1)) for z in (.505, 1.181)] + [box((.026, .016, 1.4), (s * .02, 0, .84), ash, .003) for s in (-1, 1)]
    return PM.place(o, (x, y, 0), math.pi / 2, (0, 0, 0)) if not lean else PM.place(o, (x, y, 0), 0, (0, -lean, math.pi / 2))

def desk_lamp(loc, face, brass, shade, bulb):
    """a green-shaded electric desk lamp of 1911: a weighted foot, a stem that bends, a long glass shade, a pull chain"""
    x, y, z = loc; o = [GL.turn([(0, 0, 1), (.08, 0, 1), (.084, .005), (.076, .014), (.03, .022), (.018, .032), (.013, .05, 1)], (0, 0, 0), brass, 40, 2, 'foot'), CH.tube(CH.smooth([(0, 0, .04), (0, 0, .24), (0, .012, .31), (0, .045, .345), (0, .07, .345)], 5), [.0075, .0065, .006], brass, 11, 'stem')]
    def sh(u, v): a = math.pi * (.06 + .88 * v); w = (u - .5) * .27; r = .074 * (1 - .12 * (2 * u - 1) ** 4); return Vector((w, .07 - r * math.cos(a) * 1.05, .3 + r * math.sin(a)))
    s = PC._grid('deskshade', 26, 18, sh, shade, out=(0, 0, 1), thick=.004); s.visible_shadow = True; o.append(s); b = PM.ico(.02, (0, .07, .318), bulb, 2, (2.1, 1, 1)); b.visible_shadow = False; o += [b, PM.rod((.05, .07, .3), (.05, .07, .215), .0011, brass, 5), PM.ico(.005, (.05, .07, .212), brass, 1)]
    return PM.place(o, loc, face)

def knob_line(P, white, flex, brass=None):
    """open wiring of 1911: a pair of cloth-covered wires strained between porcelain knobs"""
    o = []
    for (x, y, z, n) in P: k = GL.turn([(.013, 0, 1), (.0165, .003), (.0165, .012), (.0105, .017), (.0105, .023), (.0155, .028), (.0145, .037), (.006, .041, 1), (0, .041, 1)], (0, 0, 0), white, 16, 2, 'porcelain'); PM.aim_z(k, (x, y, z), (x + n[0], y + n[1], z + n[2])); o.append(k)
    for a, b in zip(P, P[1:]):
        A = Vector(a[:3]) + Vector(a[3]).normalized() * .02; B = Vector(b[:3]) + Vector(b[3]).normalized() * .02; m = (A + B) / 2 - Vector((0, 0, .012 + .02 * (B - A).length)); o.append(CH.tube(CH.smooth([A, m, B], 7), [.0032] * 3, flex, 6, 'flex'))
    return o

def bulb_drop(x, y, z0, z, glass, white, flex, brass):
    """a bare bulb on its flex from the crown of the vault"""
    b = GL.turn([(0, 0, 1), (.014, .003), (.029, .022), (.031, .04), (.022, .066), (.014, .082), (.0135, .092, 1)], (x, y, z), glass, 24, 3, 'bulb'); b.visible_shadow = False
    return [GL.turn([(.03, z0 - .035, 1), (.034, z0 - .03), (.034, z0 - .008), (.03, z0, 1)], (x, y, 0), white, 24, 1, 'rose'), GL.turn([(0, z0 - .035, 1), (.03, z0 - .035, 1)], (x, y, 0), white, 24, 1, 'rose'), CH.tube([(x, y, z0 - .03), (x + .002, y, (z + z0) / 2), (x, y, z + .13)], [.0035] * 3, flex, 7, 'flex'), GL.turn([(.0135, .088, 1), (.0185, .092), (.0185, .115), (.011, .13), (.004, .135, 1)], (x, y, z), brass, 18, 2, 'holder'), b]

def cabinet_of_organs(cx, y0, words, oak, brass, w=.5, d=.5, h=1.36):
    """an oak filing cabinet, four drawers, each with a brass card holder and what is in it"""
    o = PF.panel_case((w, d, h), (cx, y0 + d / 2, 0), math.pi, oak, None, 1, 4, 'drawers', brass, .06, .08); fh = (h - .14) / 4
    for k, t in enumerate(words):
        z = .08 + fh * (3 - k + .5) + fh * .2; o += [box((.15, .006, .05), (cx, y0 + d + .023, z), brass, .002), plane_img(GL.paper_label('cab' + t, [(t, 'r', 50 if len(t) < 9 else 36)], w=300, h=90), .134, .038, (cx, y0 + d + .0265, z), (math.pi / 2, 0, math.pi), name='cabcard', rough=.8)]
    return o

def worn(path, seed=4):
    """a carpet that has been walked on for a hundred years: faded, greyed, thin where people stand, dirty at the edges"""
    im = np.asarray(Image.open(path).convert('RGB')).astype(np.float32); h, w = im.shape[:2]; g = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w].astype(np.float32); gy = im.mean(2, keepdims=True); im = gy + (im - gy) * .72
    t = np.clip(.75 * np.exp(-(((x / w - .5) / .3) ** 2 + ((y / h - .45) / .3) ** 2)) + .22 * _noise(h, w, 70, g), 0, .8)[..., None]; im = im * (1 - t * .6) + np.array((86, 72, 58), np.float32) * t * .6
    im *= (.72 + .06 * _noise(h, w, 3, g) + .05 * _noise(h, w, 110, g))[..., None]; p = path[:-4] + '-worn.png'; Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(p); return p
