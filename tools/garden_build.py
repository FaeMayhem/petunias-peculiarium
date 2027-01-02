"""Petunia's back garden, as the glasshouse sees it through its south and west glass (1 Jan 2027).

Everything is in the glasshouse's own metres (tools/glass_bake.py): -x SOUTH, +y WEST, the floor at 0, the garden 15 cm below it. A walled town garden behind the
house: flagged paths to a round bed with a sundial, beds down the walls, four old apple trees, a yew or two, ivy, a potting shed, a bench, the water butt by the glass;
over the south and west walls the backs of the North End's houses, with their fire escapes, and windows that light after dark.

No light is baked in but the sky's: each point carries how much open sky it sees. The page (garden() in assets/house3d/house.js) colours that by the day, adds the real
sun where a face turns toward it, and lays snow on whatever faces up when Boston has snow. What grows comes in four sets, one fetched at a time: bare, spring, summer, autumn.

    python3 tools/garden_build.py            writes assets/garden/base.bin, <season>.bin, brick.webp, grass.webp, flags.webp      (about a minute; no Blender scene is touched)

A .bin is gzipped: a length (uint32), that many bytes of JSON [{name, n (points), i (corners), tiled}...], then for each mesh: places (int16 x4, 800 to the metre), normals (int8 x4),
colours (uint8 x4: the square roots of red, green and blue, then open sky), picture places if tiled (int16 x2, 800 to one), corners (uint16, or uint32 past 65535 points), then zeros to a multiple of four.
"""
import os, sys, math, json, random, struct, gzip
import numpy as np
import bpy                                                                 # only for mathutils
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DEST = os.path.join(ROOT, 'assets', 'garden'); os.makedirs(DEST, exist_ok=True)
G0 = -.15; UP = Vector((0, 0, 1)); W2, D2 = 2.5, 2.3                         # the ground; half the glasshouse
GX = -1.0                                                                  # its garden door, in the west glass
SW, WWL, NX = -13., 17., 5.                                                # the south wall, the west wall, where the garden stops to the north

class Set:
    """faces gathered by what they are painted with"""
    def __init__(s): s.B = {}
    def put(s, tex, P, F, col, uv=None, N=None, var=0., rnd=None):
        b = s.B.setdefault(tex, dict(P=[], N=[], C=[], U=[], I=[]))
        for f in F:
            q = [Vector(P[i]) for i in f]; n = (q[1] - q[0]).cross(q[2] - q[0])
            if n.length < 1e-9: continue
            n.normalize(); k = len(b['P']); v = 1 + (rnd.uniform(-var, var) if rnd else 0)
            for j, i in enumerate(f):
                nn = Vector(N[i]).normalized() if N else n; b['P'].append(tuple(q[j])); b['N'].append(tuple(nn)); c = col[i] if isinstance(col, list) else col; b['C'].append(tuple(min(1, max(0, x * v)) for x in c))
                if uv == 'wall':                                                          # a tile 1.47 m across, laid on the face the way bricks lie
                    b['U'].append(((q[j].y if abs(n.x) > .7 else q[j].x) / 1.47, q[j].z / 1.47))
                elif uv == 'flat': b['U'].append((q[j].x / 2., q[j].y / 2.))
                else: b['U'].append((0, 0))
            for j in range(1, len(f) - 1): b['I'] += [k, k + j, k + j + 1]
    def box(s, size, at, col, tex='plain', rot=0., cut=0., skip='', var=0., rnd=None):
        """a box; cut: no face longer than this, so the open sky is taken in enough places. skip: faces left out (d, u, and x, X, y, Y for the sides)"""
        a, b, c = (v / 2 for v in size); cs, sn = math.cos(rot), math.sin(rot); T = lambda p: (at[0] + p[0] * cs - p[1] * sn, at[1] + p[0] * sn + p[1] * cs, at[2] + p[2])
        for key, o, e1, e2 in (('x', (-a, 0, 0), (0, -b, 0), (0, 0, c)), ('X', (a, 0, 0), (0, b, 0), (0, 0, c)), ('y', (0, -b, 0), (a, 0, 0), (0, 0, c)), ('Y', (0, b, 0), (-a, 0, 0), (0, 0, c)), ('u', (0, 0, c), (a, 0, 0), (0, b, 0)), ('d', (0, 0, -c), (-a, 0, 0), (0, b, 0))):
            if key in skip: continue
            o, e1, e2 = Vector(o), Vector(e1), Vector(e2); nu = max(1, math.ceil(2 * e1.length / cut)) if cut else 1; nv = max(1, math.ceil(2 * e2.length / cut)) if cut else 1
            P = [T(o + e1 * (2 * i / nu - 1) + e2 * (2 * j / nv - 1)) for j in range(nv + 1) for i in range(nu + 1)]; F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
            s.put(tex, P, F, col, 'wall' if tex == 'brick' else 'flat' if tex != 'plain' else None, var=var, rnd=rnd)
    def tube(s, pts, r0, r1, n, col, cap=False):
        P = [Vector(p) for p in pts]; V, N = [], []; a = None
        for i, q in enumerate(P):
            tg = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            a = tg.cross(UP if abs(tg.z) < .9 else Vector((1, 0, 0))).normalized() if a is None else (a - tg * a.dot(tg)).normalized(); c = tg.cross(a); r = r0 + (r1 - r0) * i / (len(P) - 1)
            for j in range(n): d = a * math.cos(2 * math.pi * j / n) + c * math.sin(2 * math.pi * j / n); V.append(q + d * r); N.append(d)
        s.put('plain', V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)], col, N=N)
        if cap: k = (len(P) - 1) * n; s.put('plain', V[k:], [tuple(range(n))], col)
    def turn(s, prof, at, n, col):
        V = [(at[0] + r * math.cos(2 * math.pi * j / n), at[1] + r * math.sin(2 * math.pi * j / n), at[2] + z) for r, z in prof for j in range(n)]; N = [(math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n), .25) for _ in prof for j in range(n)]
        s.put('plain', V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)], col, N=N); k = (len(prof) - 1) * n; s.put('plain', V[k:], [tuple(range(n))], col)
    def leaf(s, p, d, l, w, col, soft=None, bend=.25):
        """a leaf, two faces, seen from both sides; soft: the way the whole bush faces here, so a crown is lit as one thing"""
        p, d = Vector(p), Vector(d).normalized(); sd = d.cross(UP); sd = sd.normalized() if sd.length > .05 else Vector((1, 0, 0)); n = sd.cross(d); m = p + d * l * .5 + n * l * bend * .3; V = [p, m + sd * w, p + d * l, m - sd * w]
        nn = (Vector(soft).normalized() * .75 + (n if n.z > 0 else -n) * .35) if soft is not None else (n if n.z > 0 else -n); s.put('leaf', V, [(0, 1, 2, 3)], col, N=[nn] * 4)

def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
BARK, BARK2, IRON, STONE, EARTH, WOOD = (.085, .07, .056), (.1, .075, .058), (.02, .022, .022), (.3, .29, .26), (.035, .026, .019), (.14, .1, .065)

# ------------------------------------------------------------------------------------------------ the trees, grown once so each season dresses the same branches
def grow():
    rnd = random.Random(1882); T = []
    def branch(tr, p, d, L, r, depth):
        b1 = p.lerp(p + d * L, .35) + Vector((rnd.uniform(-.09, .09), rnd.uniform(-.09, .09), rnd.uniform(-.03, .05))) * L; q = p + d * L; b2 = p.lerp(q, .7) + Vector((rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), rnd.uniform(-.02, .08))) * L
        tr['limbs'].append(([p, b1, b2, q] if depth > 1 else [p, b2, q] if depth else [p, q], r, r * (.72 if depth else .3), depth))
        if depth <= 2: tr['tips'].append((q, d))
        if depth == 0: return
        for k in range({5: 4, 4: 3, 3: 3, 2: 3, 1: 3}[depth]):
            a = k * 6.28 / 3 + rnd.uniform(-.7, .7); on = k == 0 and depth < 5; nd = (d * (1.1 if on else .55) + Vector((math.cos(a), math.sin(a), rnd.uniform(-.2, .5))) * (.35 if on else .8)).normalized(); nd.z = max(nd.z, -.2)
            o = q if on or depth == 5 else p.lerp(q, rnd.uniform(.45, 1)); branch(tr, o, nd.normalized(), L * (rnd.uniform(.6, .82) if depth < 5 else rnd.uniform(.55, .75)), r * (.7 if on else .52), depth - 1)
    for x, y, h, r in ((-7.4, 4.9, 1.5, .15), (-10.6, -.6, 1.35, .13), (-4.9, 12.4, 1.6, .16), (-10.2, 12.9, 1.4, .14)):
        tr = dict(at=(x, y), limbs=[], tips=[]); lean = Vector((rnd.uniform(-.14, .14), rnd.uniform(-.14, .14), 1)).normalized(); branch(tr, Vector((x, y, G0 - .05)), lean, h, r, 5); T.append(tr)
    return T
TREES = grow()
BEDS = [(-12.2, -5.5, -12.2, 15.6, .75), (-11.3, 16.2, 1.5, 16.2, .7), (-3.35, -1.95, -3.35, .85, .42), (-.1, 3.05, -.1, 3.05, .3)]          # lines down the middles of the beds, and half their widths
RING = (-6.4, 8.6, 1.5)                                                     # the round bed with the sundial

def base():
    S = Set(); rnd = random.Random(7); brick = (1, 1, 1)
    # ---- the ground
    def ground(x0, x1, y0, y1, st):
        nx, ny = round((x1 - x0) / st), round((y1 - y0) / st); P = []; C = []
        for j in range(ny + 1):
            for i in range(nx + 1): x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; P.append((x, y, G0 + .03 * math.sin(x * 1.1 + 1) * math.cos(y * .7) - .02)); v = 1 + .18 * math.sin(x * 2.3 + y) * math.sin(y * 1.9 - x * .6); C.append((v * .8, v * .8, v * .8))
        S.put('grass', P, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], C, 'flat', N=[(0, 0, 1)] * len(P))
    ground(SW, NX, -9, WWL, .5)
    S.box((25, 60, .1), (-26.5, 9, G0 - .6), (.05, .05, .05), skip='d')
    # ---- the paths: flags laid in rows from the garden door, round the ring, and along the south glass to the butt
    def flags(line, w, th=.05):
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); u = 0
            while u < L - .1:
                l = min(rnd.uniform(.45, .75), L - u); cut_ = rnd.uniform(.35, .65) * w; c = (u + l / 2)
                for off, ww in (((-w + cut_) / 2, cut_), (cut_ / 2, w - cut_)):
                    g = rnd.uniform(.82, 1.12); S.box((l - .02, ww - .02, th), (x0 + math.cos(a) * c - math.sin(a) * off, y0 + math.sin(a) * c + math.cos(a) * off, G0 + .012 + rnd.uniform(-.006, .006)), (g, g, g * .98), 'flags', a, skip='d')
                u += l
    flags([(GX, D2 + .12), (GX, 8.6)], 1.15); flags([(GX - .6, 8.6), (RING[0] + RING[2] + .55, 8.6)], 1.0); flags([(-3.95, 8.1), (-3.95, -6.5)], .8); flags([(RING[0] - RING[2] - .55, 8.6), (-11.2, 8.6)], .9)
    for k in range(22): a = 2 * math.pi * k / 22; g = rnd.uniform(.8, 1.1); S.box((.62, .6, .05), (RING[0] + (RING[2] + .36) * math.cos(a), RING[1] + (RING[2] + .36) * math.sin(a), G0 + .008), (g, g, g), 'flags', a, skip='d')
    # ---- the beds, edged with tiles on end
    for x0, y0, x1, y1, h in BEDS:
        L = math.hypot(x1 - x0, y1 - y0) + 2 * h; a = math.atan2(y1 - y0, x1 - x0); c = ((x0 + x1) / 2, (y0 + y1) / 2); S.box((L, h * 2, .1), (*c, G0 + .01), EARTH, 'plain', a, .7, skip='d', var=.2, rnd=rnd)
        for sg in (-1, 1):
            n = max(1, int(L / .24))
            for k in range(n):
                u = (k + .5) / n * L - L / 2; S.box((.2, .035, .15), (c[0] + math.cos(a) * u - math.sin(a) * sg * h, c[1] + math.sin(a) * u + math.cos(a) * sg * h, G0 + .06), mix((.28, .13, .08), (.2, .1, .07), rnd.random()), 'plain', a, skip='d')
    S.turn([(RING[2], 0), (RING[2], .09), (.02, .16)], (RING[0], RING[1], G0), 24, EARTH)
    # ---- the sundial on its baluster
    S.turn([(.34, 0), (.34, .1), (.24, .12), (.24, .2), (.13, .26), (.1, .4), (.15, .56), (.11, .74), (.09, .86), (.2, .94), (.22, 1.0)], (RING[0], RING[1], G0 + .1), 14, STONE); S.turn([(.17, 0), (.17, .012)], (RING[0], RING[1], G0 + 1.1), 14, (.22, .17, .07)); S.box((.15, .008, .09), (RING[0], RING[1], G0 + 1.15), (.2, .15, .06))
    # ---- the walls of the garden, with their copings, and piers
    cop = (.36, .34, .31)
    for size, at in (((.34, WWL + 9, 2.3), (SW - .17, (WWL - 9) / 2, G0 + 1.15)), ((NX - SW, .34, 2.3), ((NX + SW) / 2, WWL + .17, G0 + 1.15)), ((9, .34, 2.3), (SW + 4.5, -9.17, G0 + 1.15))):
        S.box(size, at, brick, 'brick', 0, .8, skip='d'); big = size[0] > size[1]; S.box((size[0] + (0 if big else .12), size[1] + (.12 if big else 0), .09), (at[0], at[1], G0 + 2.34), cop, 'plain', 0, 1.)
        L = max(size[:2]); n = round(L / 3.4)
        for k in range(n + 1):
            u = (k / n - .5) * (L - .4); p = (at[0] + (u if big else .12), at[1] + (-.12 if big and at[1] > 0 else .12 if big else u)); S.box((.44, .44, 2.42), (p[0], p[1], G0 + 1.21), brick, 'brick', 0, .9, skip='d'); S.box((.54, .54, .12), (p[0], p[1], G0 + 2.47), cop)
    # ---- the house itself, where it is seen past the glass: the kitchen wing running on south, the room behind the chained case, the library over the north side
    S.box((1.75, .5, 4.6), (-W2 - .875, -D2 - .35, G0 + 2.3), brick, 'brick', 0, .8, skip='d'); S.box((1.95, 5.3, .1), (-W2 - .875, -D2 - 2.7, G0 + 4.65), (.06, .065, .075)); S.box((.5, 4.8, 4.6), (-W2 - 1.5, -D2 - 2.9, G0 + 2.3), brick, 'brick', 0, .8, skip='d')
    # (1 Jan, the corrected plan: the room behind the chained case is in the cellar now, so the court north of the glass is open to the garden, and the library stands across the end of it
    # with the séance parlor over it, Celandine's tower room over that, and the roof walk on top)
    S.box((.6, 6.3, 7.9), (5.25, 4.7, G0 + 3.95), brick, 'brick', 0, .9, skip='d'); S.box((.7, 6.5, .16), (5.22, 4.7, G0 + 7.95), cop); S.box((.5, 4.6, 3.4), (5.75, 3.5, G0 + 9.7), brick, 'brick', 0, .9, skip='d'); S.box((.7, 4.9, .14), (5.7, 3.5, G0 + 11.42), cop)
    for k in range(12): S.box((.03, .03, .95), (5.45, 1.25 + k * .41, G0 + 11.95), (.05, .05, .055))
    S.box((.04, 4.6, .05), (5.45, 3.5, G0 + 12.42), (.05, .05, .055))
    S.box((.4, 9., 8.5), (5.3, 12.4, G0 + 4.25), brick, 'brick', 0, 1.2, skip='d')
    def sash(x, y, z, w, h, face, lit):
        """a window set in a wall that faces `face`: stone sill and lintel, the sash and its bars; the panes are their own set, so some light up at night"""
        n = Vector(face); t = Vector((-n.y, n.x, 0)); sz = lambda a, d, c: (abs(t.x) * a + abs(n.x) * d, abs(t.y) * a + abs(n.y) * d, c); at = lambda a, d, c: (x + t.x * a + n.x * d, y + t.y * a + n.y * d, z + c)
        S.box(sz(w + .3, .14, .12), at(0, .05, -h / 2 - .06), cop, skip='d'); S.box(sz(w + .26, .08, .2), at(0, .03, h / 2 + .1), cop); paint = (.36, .35, .3)
        for a in (-w / 2, w / 2): S.box(sz(.07, .06, h), at(a, .02, 0), paint, skip='ud')
        for c in (-h / 2 + .03, 0, h / 2 - .03): S.box(sz(w, .05, .06), at(0, .02, c), paint, skip='d')
        S.box(sz(.025, .035, h), at(0, .018, 0), paint, skip='ud')
        P = [at(-w / 2, .008, -h / 2), at(w / 2, .008, -h / 2), at(w / 2, .008, h / 2), at(-w / 2, .008, h / 2)]; S.put('lit' if lit else 'dark', P, [(0, 1, 2, 3)], (1, .58, .24) if lit == 1 else (.95, .68, .38) if lit else (.03, .035, .045))
    sash(4.95 - .002, 3.2, G0 + 1.9, 1.3, 1.9, (-1, 0, 0), 2)
    # ---- over the walls: the backs of the houses on the next street, and their fire escapes
    for k in range(6):
        y = -15 + k * 7.1; h = (10.2, 11.6, 9.4, 12.2, 10.6, 11.2)[k]; tone = (.95, .9, .8, 1.05, .85, 1.)[k]; X = -24.; S.box((6, 6.9, h), (X - 3, y, G0 + h / 2), (tone, tone * .97, tone * .95), 'brick', 0, 3., skip='dx'); S.box((6.3, 7., .22), (X - 3, y, G0 + h + .1), (.06, .06, .065)); S.box((.8, 1.1, 1.7), (X - 1.6, y + (2 if k % 2 else -2), G0 + h + .9), (tone, tone, tone), 'brick', skip='d')
        for f in range(4):
            if 2.1 + f * 2.75 > h - 1: continue
            for c in (-2.2, 0, 2.2): sash(X, y + c, G0 + 2.1 + f * 2.75, .95, 1.6, (1, 0, 0), (0, 0, 1, 0, 2, 0, 0)[(k * 5 + f * 3 + int(c * 2)) % 7])
        if k % 2:                                                           # a fire escape: gratings, rails and the stairs between
            for f in range(1, 4):
                z = G0 + .95 + f * 2.75
                if z > h - 1: continue
                S.box((1.1, 3.6, .04), (X + .55, y + 1.1, z), IRON); [S.box((.03, 3.6, .03), (X + 1.1, y + 1.1, z + q), IRON) for q in (.45, .9)]; [S.box((.02, .02, .9), (X + 1.1, y - .7 + .45 * j, z + .45), IRON, skip='ud') for j in range(9)]
                if f > 1: [S.tube([(X + q, y - .3, z), (X + q, y + 2.4, z - 2.75)], .025, .025, 3, IRON) for q in (.3, .8)]; [S.box((.5, .2, .02), (X + .55, y - .3 + 2.7 * j / 10, z - 2.75 * j / 10), IRON) for j in range(1, 10)]
    for k in range(4):
        x = -21 + k * 7.3; h = (11, 9.6, 12, 10.4)[k]; tone = (.85, 1.0, .9, .95)[k]; Yw = 27.; S.box((7.1, 6, h), (x, Yw + 3, G0 + h / 2), (tone, tone * .97, tone * .95), 'brick', 0, 3., skip='dY'); S.box((7.2, 6.3, .22), (x, Yw + 3, G0 + h + .1), (.06, .06, .065)); S.box((1.1, .8, 1.7), (x + (2 if k % 2 else -2), Yw + 1.6, G0 + h + .9), (tone, tone, tone), 'brick', skip='d')
        for f in range(4):
            if 2.1 + f * 2.75 > h - 1: continue
            for c in (-2.3, 0, 2.3): sash(x + c, Yw, G0 + 2.1 + f * 2.75, .95, 1.6, (0, -1, 0), (0, 1, 0, 0, 0, 2, 0)[(k * 3 + f * 5 + int(c * 2)) % 7])
    # ---- the potting shed in the far corner, the bench, the water butt, a stack of pots, the cold frame
    sx, sy = -11.3, 14.4
    for k in range(10): g = rnd.uniform(.8, 1.15); S.box((.04, .22, 2.1), (sx + 1.1, sy - 1.0 + .22 * k, G0 + 1.05), tuple(v * g for v in (.11, .1, .08)), skip='d'); S.box((.22, .04, 2.1 + .0 * k), (sx - 1.1 + .22 * k, sy - 1.1, G0 + 1.05), tuple(v * g for v in (.1, .09, .075)), skip='d')
    S.put('plain', [(sx - 1.3, sy - 1.3, G0 + 2.05), (sx + 1.3, sy - 1.3, G0 + 2.05), (sx + 1.3, sy, G0 + 2.95), (sx - 1.3, sy, G0 + 2.95), (sx + 1.3, sy + 1.3, G0 + 2.05), (sx - 1.3, sy + 1.3, G0 + 2.05)], [(0, 1, 2, 3), (3, 2, 4, 5)], (.07, .075, .08)); S.put('plain', [(sx + 1.1, sy - 1.1, G0 + 2.1), (sx + 1.1, sy + 1.1, G0 + 2.1), (sx + 1.1, sy, G0 + 2.9)], [(0, 1, 2)], (.1, .09, .075))
    sash(sx + 1.12, sy + .45, G0 + 1.35, .6, .7, (1, 0, 0), 0); S.box((.05, .75, 1.85), (sx + 1.13, sy - .5, G0 + .93), (.035, .07, .05), skip='d'); S.box((.03, .04, .12), (sx + 1.17, sy - .22, G0 + .95), IRON)
    bx, by = -8.9, 8.6                                                      # a bench at the end of the path, facing the sundial
    for k in range(5): S.box((.07, 1.5, .03), (bx - .2 + .085 * k, by, G0 + .45), WOOD)
    for k in range(3): S.box((.03, 1.5, .08), (bx - .25 - .03 * k, by, G0 + .6 + .13 * k), WOOD)
    for sg in (-.68, .68): S.tube([(bx + .2, by + sg, G0), (bx + .2, by + sg, G0 + .6), (bx - .2, by + sg, G0 + .66), (bx - .32, by + sg, G0 + .95)], .02, .018, 5, IRON); S.tube([(bx - .22, by + sg, G0), (bx - .24, by + sg, G0 + .62)], .02, .02, 5, IRON)
    tx, ty = -2.95, -1.55; S.turn([(.27, 0), (.33, .3), (.34, .5), (.31, .85), (.28, .95), (.25, .95), (.25, .9)], (tx, ty, G0 + .12), 14, (.12, .085, .055)); [S.turn([(r, z - .02), (r + .012, z), (r, z + .02)], (tx, ty, G0 + .12), 14, IRON) for r, z in ((.3, .14), (.345, .42), (.322, .74))]; S.box((.6, .6, .12), (tx, ty, G0 + .06), STONE)
    for k, (x, y, r, h, n_) in enumerate(((-2.95, .9, .13, .2, 3), (-3.0, 1.3, .1, .16, 2), (-.15, 2.8, .12, .18, 2))):
        for j in range(n_): S.turn([(r * .66, 0), (r * .96, h * .84), (r * 1.07, h * .84), (r * 1.07, h), (r * .9, h)], (x, y, G0 + .05 + j * h * .3), 10, (.36, .17, .1))
    S.box((1.5, 1.0, .3), (-5.6, 1.6, G0 + .15), (.16, .13, .09), skip='du'); S.put('dark', [(-6.35, 1.1, G0 + .3), (-4.85, 1.1, G0 + .3), (-4.85, 2.1, G0 + .42), (-6.35, 2.1, G0 + .42)], [(0, 1, 2, 3)], (.08, .1, .1)); [S.box((.03, 1.02, .03), (-6.35 + .5 * k, 1.6, G0 + .375), (.3, .3, .26)) for k in range(4)]
    # ---- the trees' wood, and the two yews, which never change
    for tr in TREES:
        for pts, r0, r1, dep in tr['limbs']: S.tube(pts, r0, r1, (3, 3, 3, 4, 6, 8)[dep], mix(BARK2, BARK, dep / 5))
    for x, y, h, r, sd in ((-11.9, 6.3, 3.1, .62, 1), (-11.9, 10.9, 2.9, .6, 2), (-1.9, 15.9, 2.4, .7, 3), (-12.1, -4.3, 2.0, .8, 4), (1.1, 15.95, 1.9, .65, 5)):
        rr = random.Random(sd); prof = [(r * .8, 0), (r, h * .18), (r * .97, h * .4), (r * .78, h * .65), (r * .45, h * .87), (.05, h)]; S.turn([(a * .9, b) for a, b in prof], (x, y, G0), 10, (.012, .026, .014))
        for k in range(330):
            t = rr.random() ** .9; z = h * t; i = min(len(prof) - 2, next((j for j in range(len(prof) - 1) if prof[j + 1][1] >= z), 0)); q = (z - prof[i][1]) / (prof[i + 1][1] - prof[i][1]); R = prof[i][0] + (prof[i + 1][0] - prof[i][0]) * q; a = rr.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), .55)); S.leaf((x + R * .9 * math.cos(a), y + R * .9 * math.sin(a), G0 + z), d + Vector((rr.uniform(-.4, .4), rr.uniform(-.4, .4), rr.uniform(-.1, .5))), rr.uniform(.14, .26), rr.uniform(.035, .06), mix((.02, .05, .022), (.04, .085, .03), rr.random()), d)
    ivy(S, rnd); return S

def ivy(S, rnd):
    """ivy on the walls, in spreading patches: evergreen"""
    for kind, a0, a1, h in (('s', -3.5, 1.2, 2.3), ('s', 9.2, 12.4, 2.4), ('w', -8.6, -4.8, 2.35), ('w', -1.6, 2.6, 2.2), ('k', 0, 1.5, 3.6), ('o', 3.6, 6.6, 3.3)):
        for k in range(int((a1 - a0) * h * 42)):
            a = rnd.uniform(a0, a1); u = (a - a0) / (a1 - a0); top = h * (.45 + .55 * math.sin(u * 3.14) ** .6 * (.75 + .25 * math.sin(a * 5))); z = rnd.random() ** .8 * top; w = rnd.uniform(.01, .07)
            p, n = {'s': ((SW + w, a), (1, 0)), 'w': ((a, WWL - w), (0, -1)), 'k': ((-W2 - a - .1, -D2 - .1 + w), (0, 1)), 'o': ((.15 - w, a), (-1, 0))}[kind]
            S.leaf((p[0], p[1], G0 + z), (n[0] * .35 + rnd.uniform(-.6, .6) * abs(n[1]), n[1] * .35 + rnd.uniform(-.6, .6) * abs(n[0]), rnd.uniform(-1, -.2)), rnd.uniform(.08, .15), rnd.uniform(.035, .06), mix((.018, .05, .016), (.05, .11, .035), rnd.random()), (*n, .35))

# ------------------------------------------------------------------------------------------------ what the year does
def clump(S, rnd, x, y, h, r, n, cols, lw=.3, stem=None, up=.9):
    for k in range(n): a = rnd.uniform(0, 6.28); q = r * rnd.random() ** .5; z = h * rnd.uniform(.05, .8); S.leaf((x + q * .6 * math.cos(a), y + q * .6 * math.sin(a), G0 + .05 + z * .5), (math.cos(a) * .7, math.sin(a) * .7, up * rnd.uniform(.5, 1.5)), h * rnd.uniform(.3, .6), h * .3 * lw * rnd.uniform(.5, 1), mix(cols[0], cols[1], rnd.random()), (math.cos(a) * .6, math.sin(a) * .6, .8))
def blooms(S, rnd, x, y, h, r, n, cols, s=.035, spike=0):
    for k in range(n):
        a = rnd.uniform(0, 6.28); q = r * rnd.random() ** .5; X, Y_ = x + q * math.cos(a), y + q * math.sin(a); z = G0 + h * rnd.uniform(.85, 1.12)
        for j in range(max(1, spike)):
            zz = z - j * s * 1.5; c = cols[(k + j) % len(cols)]
            for m in range(3): b = m * 2.1 + k + j; S.leaf((X, Y_, zz), (math.cos(b), math.sin(b), .5), s * (1.3 + .05 * j), s * .6, c, (math.cos(b) * .4, math.sin(b) * .4, 1))
def line(k):
    x0, y0, x1, y1, h = BEDS[k]; L = math.hypot(x1 - x0, y1 - y0); return lambda u, off: (x0 + (x1 - x0) * u + off * h * (0 if abs(x1 - x0) > abs(y1 - y0) else 1), y0 + (y1 - y0) * u + off * h * (1 if abs(x1 - x0) > abs(y1 - y0) else 0))

def crown(S, rnd, cols, each, size, fall=0., petals=None):
    for tr in TREES:
        c = Vector((*tr['at'], G0 + 3.0))
        for q, d in tr['tips']:
            for k in range(each):
                if rnd.random() < fall: continue
                p = q + Vector((rnd.gauss(0, .2), rnd.gauss(0, .2), rnd.gauss(0, .16))); o = (p - c); S.leaf(p, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.7, .4)), size * rnd.uniform(.7, 1.25), size * .36 * rnd.uniform(.8, 1.2), mix(cols[0], cols[1], rnd.random()), (o.x, o.y, o.z + .6))
            if petals:
                for k in range(petals[1]): p = q + Vector((rnd.gauss(0, .17), rnd.gauss(0, .17), rnd.gauss(0, .13))); o = p - c; S.leaf(p, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.2, 1)), .075, .04, petals[0][rnd.randrange(len(petals[0]))], (o.x, o.y, o.z + .8))

def tufts(S, rnd, n, cols, h):
    """longer grass where the mower never goes: along the walls, the beds and the feet of things"""
    for k in range(n):
        x, y = rnd.uniform(SW + .3, NX - .5), rnd.uniform(-8.5, WWL - .3)
        if abs(x) < W2 + .5 and y < D2 + .4: continue
        if abs(x - GX) < .75 and y < 9.2 or abs(x + 3.95) < .6 and y < 9 or math.hypot(x - RING[0], y - RING[1]) < RING[2] + .8 or abs(y - 8.6) < .6: continue
        for j in range(3): a = rnd.uniform(0, 6.28); S.leaf((x + rnd.gauss(0, .05), y + rnd.gauss(0, .05), G0 - .01), (math.cos(a) * .5, math.sin(a) * .5, 1), h * rnd.uniform(.6, 1.3), .008, mix(cols[0], cols[1], rnd.random()), (0, 0, 1))

def season(name):
    S = Set(); rnd = random.Random({'bare': 1, 'spring': 2, 'summer': 3, 'autumn': 4}[name]); G1, G2 = (.03, .075, .018), (.085, .16, .035)
    south, west, butt = line(0), line(1), line(2)
    if name == 'bare':                                                      # seed heads left standing for the birds, brown stems, the last of the leaves, roses cut to their bones; Christmas roses by the glass
        tufts(S, rnd, 420, ((.1, .085, .04), (.15, .13, .065)), .1)
        for k in range(46):
            f, u = (south, west)[k % 2], rnd.random(); x, y = f(u, rnd.uniform(-.6, .6)); h = rnd.uniform(.35, 1.0)
            for j in range(4):
                a = rnd.uniform(0, 6.28); e = Vector((x + .12 * math.cos(a), y + .12 * math.sin(a), G0 + h * rnd.uniform(.8, 1.1))); S.tube([(x, y, G0), (x + .05 * math.cos(a), y + .05 * math.sin(a), G0 + h * .55), e], .006, .004, 3, (.13, .09, .05))
                if k % 3: S.turn([(.004, -.02), (.022, 0), (.014, .02), (.002, .025)], e, 5, (.075, .05, .03))
            clump(S, rnd, x, y, .18, .2, 7, ((.1, .065, .03), (.15, .1, .045)), .5)
        for tr in TREES:
            for k in range(60): a = rnd.uniform(0, 6.28); q = rnd.uniform(.2, 2.6); S.leaf((tr['at'][0] + q * math.cos(a), tr['at'][1] + q * math.sin(a), G0 + .012), (rnd.uniform(-1, 1), rnd.uniform(-1, 1), .06), .07, .03, mix((.12, .07, .03), (.2, .11, .04), rnd.random()), (0, 0, 1))
        for k in range(9): x, y = butt(rnd.random(), rnd.uniform(-.6, .6)); clump(S, rnd, x, y, .2, .16, 12, ((.025, .06, .025), (.05, .1, .04)), .55); blooms(S, rnd, x, y, .24, .12, 4, [(.72, .7, .62), (.6, .42, .45)], .034)
        for k in range(8): x, y = RING[0] + .95 * math.cos(k * .785), RING[1] + .95 * math.sin(k * .785); [S.tube([(x, y, G0 + .1), (x + .1 * math.cos(b), y + .1 * math.sin(b), G0 + .3), (x + .2 * math.cos(b), y + .2 * math.sin(b), G0 + rnd.uniform(.42, .6))], .011, .006, 4, (.07, .075, .035)) for b in (k, k + 2, k + 4.2)]
    if name == 'spring':
        tufts(S, rnd, 950, (G1, (.11, .2, .04)), .11); crown(S, rnd, ((.09, .18, .035), (.15, .25, .06)), 1, .1, .45, ([(.75, .66, .67), (.8, .76, .74), (.72, .46, .52)], 4))
        for k in range(64):
            f, u = (south, west, butt)[k % 3], rnd.random(); x, y = f(u, rnd.uniform(-.7, .7)); clump(S, rnd, x, y, .3, .1, 9, (G1, (.07, .16, .05)), .22, up=2.2); c = [[(.72, .5, .03), (.8, .66, .1)], [(.5, .02, .03), (.62, .05, .04)], [(.1, .1, .42), (.2, .17, .5)], [(.78, .76, .68)], [(.2, .03, .14)]][k % 5]; blooms(S, rnd, x, y, .36, .12, 6, c, .034, 2 if k % 5 == 2 else 1)
        for k in range(8): x, y = RING[0] + .95 * math.cos(k * .785), RING[1] + .95 * math.sin(k * .785); clump(S, rnd, x, y, .5, .25, 26, ((.12, .07, .03), (.08, .17, .04)), .5)
        for k in range(22): a = rnd.uniform(0, 6.28); blooms(S, rnd, RING[0] + .55 * math.cos(a), RING[1] + .55 * math.sin(a), .34, .05, 2, [(.15, .02, .1), (.5, .02, .03)], .04); clump(S, rnd, RING[0] + .55 * math.cos(a), RING[1] + .55 * math.sin(a), .25, .06, 4, (G1, G2), .25, up=2)
    if name in ('summer', 'autumn'):
        A = name == 'autumn'; g1, g2 = ((.1, .085, .025), (.17, .14, .035)) if A else (G1, G2); tufts(S, rnd, 900 if not A else 650, (((.06, .09, .025), (.14, .15, .05)) if A else (G1, G2)), .13)
        crown(S, rnd, ((.3, .12, .02), (.42, .26, .04)) if A else ((.022, .07, .016), (.06, .135, .03)), 3 if A else 4, .19, .3 if A else 0)
        for tr in TREES[:3]:                                                # apples, red on the sunny side
            for k in range(16 if A else 7): q, d = tr['tips'][rnd.randrange(len(tr['tips']))]; S.turn([(.012, -.07), (.036, -.05), (.04, -.025), (.03, 0), (.006, .004)], q - Vector((0, 0, .06)), 7, (.42, .05, .03) if A else (.16, .24, .04))
            if A:
                for k in range(130): a = rnd.uniform(0, 6.28); q = rnd.uniform(.1, 2.7); S.leaf((tr['at'][0] + q * math.cos(a), tr['at'][1] + q * math.sin(a), G0 + .014), (rnd.uniform(-1, 1), rnd.uniform(-1, 1), .08), .09, .036, mix((.36, .17, .03), (.45, .28, .05), rnd.random()), (0, 0, 1))
        K = [((.1, .08, .4), (.2, .16, .55)), ((.72, .66, .6), (.78, .5, .56)), ((.5, .03, .05), (.62, .1, .08)), ((.7, .46, .05), (.75, .58, .12)), ((.3, .06, .3), (.45, .2, .46))] if not A else [((.3, .1, .36), (.42, .2, .46)), ((.55, .2, .03), (.62, .32, .05)), ((.35, .03, .04), (.45, .08, .05)), ((.6, .5, .3), (.66, .56, .38))]
        for k in range(92):
            f = (south, west)[k % 2]; u = (k + rnd.random()) / 92; x, y = f(u, rnd.uniform(-.75, .75)); h = rnd.uniform(.45, 1.15) * (1 if not A else .85); clump(S, rnd, x, y, h, .26, 22, (g1, g2), .28, up=1.2); blooms(S, rnd, x, y, h, .2, 5, K[k % len(K)], .04, 7 if k % 5 == 0 and not A else 1)
        for k in range(12): x, y = butt(rnd.random(), rnd.uniform(-.6, .6)); clump(S, rnd, x, y, .4, .2, 18, (G1, G2), .6); blooms(S, rnd, x, y, .5, .18, 5, K[(k * 3) % len(K)], .036)
        for k in range(8): x, y = RING[0] + .95 * math.cos(k * .785), RING[1] + .95 * math.sin(k * .785); clump(S, rnd, x, y, .8, .32, 46, (G1, G2) if not A else (g1, G1), .5); blooms(S, rnd, x, y, .8, .28, 9 if not A else 3, [(.5, .02, .05), (.62, .05, .1), (.35, .01, .03)], .05)
    return S

# ------------------------------------------------------------------------------------------------ how much open sky each point sees
RAYS = None
def skylight(S, bvh):
    global RAYS
    if RAYS is None:
        RAYS = []
        for i in range(40): z = 1 - (i + .5) / 40; a = i * 2.39996; r = math.sqrt(1 - z * z); RAYS.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    for tex, b in S.B.items():
        memo = {}; out = []
        for p, n in zip(b['P'], b['N']):
            key = (round(p[0], 2), round(p[1], 2), round(p[2], 2), round(n[0], 1), round(n[1], 1), round(n[2], 1))
            if key not in memo:
                N = Vector(n); o = Vector(p) + N * .03 + Vector((0, 0, .01)); w = t = 0
                for d in RAYS:
                    c = d.dot(N) if tex != 'leaf' else .5 + .5 * d.dot(N)
                    if c <= 0: continue
                    t += c
                    if bvh.ray_cast(o, d, 30)[0] is None: w += c
                full = sum(max(0, d.z) for d in RAYS); up = .5 + .5 * N.z; memo[key] = min(1, w / full if tex != 'leaf' else w / max(t, 1e-6) * (.62 + .38 * up)) + .1 * (1 - up)           # a little comes up off the ground
            out.append(min(1, memo[key]))
        b['A'] = out

def save(S, name):
    head, body = [], b''
    for tex, b in S.B.items():
        C = np.clip(np.array([(*c, a) for c, a in zip(b['C'], b['A'])], np.float32), 0, 1); C[:, :3] = np.sqrt(C[:, :3]); rows = np.hstack([np.round(np.array(b['P'], np.float32), 4), np.round(np.array(b['N'], np.float32) * 127).clip(-127, 127), np.round(C * 255), np.round(np.array(b['U'], np.float32), 4)]).astype(np.float32)
        u, inv = np.unique(rows, axis=0, return_inverse=True); inv = inv.reshape(-1); I = inv[np.array(b['I'])].astype(np.uint32); n = len(u); head.append(dict(name=tex, n=n, i=len(I)))
        tiled = tex in ('brick', 'grass', 'flags'); pos = np.hstack([np.round(u[:, :3] * 800), np.zeros((n, 1))]).astype('<i2')           # 1.25 mm steps, to 40 m either way
        body += pos.tobytes() + np.hstack([u[:, 3:6], np.zeros((n, 1))]).astype(np.int8).tobytes() + u[:, 6:10].astype(np.uint8).tobytes() + (np.round(u[:, 10:12] * 800).astype('<i2').tobytes() if tiled else b'') + (I.astype('<u2').tobytes() if n < 65536 else I.astype('<u4').tobytes()); body += b'\0' * (-len(body) % 4)
        head[-1]['tiled'] = tiled
    h = json.dumps(head).encode(); h += b' ' * (-len(h) % 4); open(os.path.join(DEST, name + '.bin'), 'wb').write(gzip.compress(struct.pack('<I', len(h)) + h + body, 9, mtime=0)); print(name, 'faces', sum(x['i'] for x in head) // 3, 'KB', (len(body) + len(h)) // 1024, head)

def pictures():
    rng = np.random.default_rng(3); sz = 512
    def noise(cells, seed):
        r = np.random.default_rng(seed).random((cells, cells)).astype(np.float32); r = np.pad(r, ((0, 1), (0, 1)), mode='wrap'); x = np.linspace(0, cells, sz, endpoint=False); i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f); a = r[i][:, i] * (1 - f) + r[i][:, i + 1] * f; b = r[i + 1][:, i] * (1 - f) + r[i + 1][:, i + 1] * f; return a * (1 - f[:, None]) + b * f[:, None]
    out = lambda a, n: Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(os.path.join(DEST, n), quality=82, method=6)
    # bricks: 22 courses of 7, each its own colour, sooty, in a pale old mortar
    img = np.zeros((sz, sz, 3), np.float32) + np.array([.3, .27, .23]); rows, cols = 20, 7; hh, ww = sz / rows, sz / cols
    for r in range(rows):
        for c in range(cols + 1):
            x0 = (c - (.5 if r % 2 else 0)) * ww; k = rng.random(); col = np.array([.3, .105, .065]) * (1 - k) + np.array([.2, .075, .055]) * k; col = col * rng.uniform(.72, 1.25)
            for xo in (0, sz if x0 < 0 else 0):
                a, b_ = int(round(x0 + xo + 1.6)), int(round(x0 + xo + ww - 1.6)); a, b_ = max(a, 0), min(b_, sz)
                if b_ > a: img[int(r * hh + 1.6):int((r + 1) * hh - 1), a:b_] = col
    m = .78 + .3 * noise(64, 1) + .22 * noise(7, 2) - .1 * noise(190, 4); out(img * m[..., None], 'brick.webp')
    # the grass, grey so the season colours it: blades and hollows
    g = .55 + .35 * noise(90, 5) + .25 * noise(200, 6) - .25 * noise(11, 7) + .1 * noise(4, 8); out(np.repeat(g[..., None], 3, 2) * .6, 'grass.webp')
    f = (.3 + .1 * noise(9, 9) + .1 * noise(60, 10) + .05 * noise(220, 11))[..., None] * np.array([1., .98, .93]); moss = np.clip(noise(14, 12) * 2.2 - 1.45, 0, 1)[..., None]; out(f * (1 - moss * .6) + np.array([.07, .1, .04]) * moss * .6, 'flags.webp')

if __name__ == '__main__':
    pictures(); B = base(); V, F = [], []
    for tex, b in B.B.items():
        if tex == 'leaf': continue
        k = len(V); V += b['P']; F += [(b['I'][i] + k, b['I'][i + 1] + k, b['I'][i + 2] + k) for i in range(0, len(b['I']), 3)]
    for (x0, y0, x1, y1, z) in ((-W2, -D2, W2, D2, 3.),): k = len(V); V += [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]                                                     # (the glass itself keeps no sky out)
    tree = BVHTree.FromPolygons(V, F); skylight(B, tree); save(B, 'base')
    for n in ('bare', 'spring', 'summer', 'autumn'):
        S = season(n); extra = S.B.get('leaf', {'P': [], 'I': []}); vv = V + extra['P']; ff = F + ([(extra['I'][i] + len(V), extra['I'][i + 1] + len(V), extra['I'][i + 2] + len(V)) for i in range(0, len(extra['I']), 3)] if n != 'bare' else []); skylight(S, BVHTree.FromPolygons(vv, ff)); save(S, n)
