"""What the glasshouse is made of, in the realistic style (31 Dec 2026, segment 6 of the rebuild, second chat: its DESIGN, by Fable).

GREEN: plants are thousands of small pieces, and a phone must draw them and a map must hold them. `Green` gathers leaves, stems, petals and berries into one mesh for each
material. Every small piece is a closed shape (so it shows from both sides) and gets ONE little square of the map for each of its sides, laid out on a sheet of its own
(roombake.sheets: the face number `sheet` and the map layer `strip`), so the packing sees one rectangle for a whole plant and not ten thousand slivers. A leaf is one colour and
takes one sample of each light. Big pieces (trunks, the tentacle) are given `sheet=False` and are laid out the ordinary way.

Then the plants (fern, palm, shrub, the poison bench, the vine, the baskets, the tentacle) and the ironwork and fittings (pots, staging, columns, the tank, the seed
cabinet, the fern case, the lantern, the winding gear).
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_glass as GL
import props_medium as PM
import props_hearth as H
from PIL import Image, ImageDraw, ImageFilter

TEX = H.TEX
UP = Vector((0, 0, 1))
_SHEETS = [0]


class Green:
    def __init__(s, kind=3):                                                 # kind 3: roombake keeps every face of it without looking (leaves are seen from everywhere)
        _SHEETS[0] += 1; s.id = _SHEETS[0] * 8 + kind; s.B = {}; s.cells = []
    def _m(s, m): return s.B.setdefault(m.name, [m, [], [], [], []])         # material, points, faces, smooth, (cell, corners) or None
    def _cell(s, size): s.cells.append(size); return len(s.cells) - 1
    @staticmethod
    def _size(a): return .018 if a < .0012 else .026 if a < .005 else .04 if a < .02 else .07

    def leaf(s, m, p, d, l, w, t=None, mid=.45, up=None):
        """one leaf or petal: from p along d, l long, w to each side, t thick at its rib"""
        p = Vector(p); d = Vector(d).normalized(); side = d.cross(up or UP)
        if side.length < .05: side = d.cross(Vector((1, 0, 0)))
        side.normalize(); n = side.cross(d).normalized(); t = max(w * .12, .0012) if t is None else t; c = p + d * l * mid
        b = s._m(m); k = len(b[1]); b[1] += [p, c + side * w, c + n * t, c - side * w, c - n * t, p + d * l]; cs = s._size(l * w); a, a2 = s._cell(cs), s._cell(cs)
        for f, uv, ce in (((0, 1, 2), ((0, 0), (1, 0), (.5, .5)), a), ((0, 2, 3), ((0, 0), (.5, .5), (0, 1)), a), ((5, 2, 1), ((1, 1), (.5, .5), (1, 0)), a), ((5, 3, 2), ((1, 1), (0, 1), (.5, .5)), a),
                          ((0, 3, 4), ((0, 0), (0, 1), (.5, .5)), a2), ((0, 4, 1), ((0, 0), (.5, .5), (1, 0)), a2), ((5, 4, 3), ((1, 1), (.5, .5), (0, 1)), a2), ((5, 1, 4), ((1, 1), (1, 0), (.5, .5)), a2)):
            b[2].append(tuple(k + i for i in f)); b[3].append(False); b[4].append((ce, uv))

    def bead(s, m, p, r, z=1., d=(0, 0, 1)):
        d = Vector(d).normalized(); s.leaf(m, Vector(p) - d * r * z, d, 2 * r * z, r, r, .5)

    def blade(s, m, pts, w, t=None, prof=None, up=None):
        """a long leaf through pts (a strap, an aloe's arm, a palm's leaflet that bends): w to each side at its widest"""
        P = [Vector(q) for q in pts]; N = len(P); prof = prof or (lambda u: math.sin(math.pi * min(1., u * .92 + .1)) ** .55); t = w * .14 if t is None else t; b = s._m(m); k = len(b[1])
        for i, q in enumerate(P):
            tg = (P[min(i + 1, N - 1)] - P[max(i - 1, 0)]).normalized(); side = tg.cross(up or UP)
            if side.length < .05: side = tg.cross(Vector((1, 0, 0)))
            side.normalize(); n = side.cross(tg).normalized(); f = max(prof(i / (N - 1)), .03) if 0 < i < N - 1 else .03; b[1] += [q + side * w * f, q + n * t * f, q - side * w * f, q - n * t * f]
        for i in range(N - 1):
            cs = s._size((P[i + 1] - P[i]).length * w * 1.4); a, a2 = s._cell(cs), s._cell(cs); r0, r1 = k + 4 * i, k + 4 * i + 4
            for j, (ce, uv) in enumerate(((a, ((0, 0), (1, 0), (1, .5), (0, .5))), (a, ((0, .5), (1, .5), (1, 1), (0, 1))), (a2, ((0, 0), (1, 0), (1, .5), (0, .5))), (a2, ((0, .5), (1, .5), (1, 1), (0, 1))))):
                b[2].append((r0 + j, r1 + j, r1 + (j + 1) % 4, r0 + (j + 1) % 4)); b[3].append(False); b[4].append((ce, uv))
        for r_ in (k, k + 4 * (N - 1)): b[2].append((r_, r_ + 1, r_ + 2, r_ + 3)); b[3].append(False); b[4].append((s._cell(.018), ((0, 0), (1, 0), (1, 1), (0, 1))))

    def tube(s, m, pts, r0, r1=None, n=6, sheet=True, caps=True, radii=None):
        """a stem, a tendril, a trumpet, a trunk: round, n-sided, through pts; r0 to r1, or a radius for each point"""
        P = [Vector(q) for q in pts]; N = len(P); r1 = r0 if r1 is None else r1; b = s._m(m); k = len(b[1]); a = None
        for i, q in enumerate(P):
            tg = (P[min(i + 1, N - 1)] - P[max(i - 1, 0)]).normalized()
            if a is None: a = tg.cross(UP if abs(tg.z) < .9 else Vector((1, 0, 0))).normalized()
            else: a = (a - tg * a.dot(tg)).normalized()
            c = tg.cross(a); r = radii[i] if radii else r0 + (r1 - r0) * i / (N - 1); b[1] += [q + (a * math.cos(2 * math.pi * j / n) + c * math.sin(2 * math.pi * j / n)) * r for j in range(n)]
        sq = ((0, 0), (1, 0), (1, 1), (0, 1))
        for i in range(N - 1):
            ce = s._cell(s._size((P[i + 1] - P[i]).length * (r0 + r1) * 2)) if sheet else None
            for j in range(n): b[2].append((k + i * n + j, k + i * n + (j + 1) % n, k + (i + 1) * n + (j + 1) % n, k + (i + 1) * n + j)); b[3].append(True); b[4].append((ce, sq) if sheet else None)
        if caps:
            for r_, rev in ((k, True), (k + (N - 1) * n, False)):
                f = tuple(range(r_, r_ + n)); b[2].append(f[::-1] if rev else f); b[3].append(False); b[4].append((s._cell(.018), tuple((.5 + .5 * math.cos(2 * math.pi * j / n), .5 + .5 * math.sin(2 * math.pi * j / n)) for j in (range(n - 1, -1, -1) if rev else range(n)))) if sheet else None)

    def done(s, name='green'):
        tot = sum(c * c for c in s.cells); wide = max(.08, math.sqrt(tot) * 1.03); x = y = row = 0.; pos = []
        for c in s.cells:
            if x + c > wide: x = 0.; y += row; row = 0.
            pos.append((x, y)); x += c; row = max(row, c)
        out = []
        for m, V_, F, S, U in s.B.values():
            if not F: continue
            me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V_], [], F); o = bpy.data.objects.new('%s-%s' % (name, m.name), me); bpy.context.collection.objects.link(o); me.materials.append(m)
            at = me.attributes.new('sheet', 'INT', 'FACE'); lay = me.uv_layers.new(name='strip')
            for p in me.polygons:
                p.use_smooth = S[p.index]; u = U[p.index]
                if not u: continue
                at.data[p.index].value = s.id; (x0, y0), c = pos[u[0]], s.cells[u[0]]
                for q, l in zip(u[1], p.loop_indices): lay.data[l].uv = (x0 + c * (.1 + .8 * q[0]), y0 + c * (.1 + .8 * q[1]))
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); out.append(o)
        return out


def arc(base, az, L, e0, e1, n=8, p=1., sway=0.):
    """a line that leaves `base` at e0 above level, heading az, and bends to e1 by its end (a frond, a stem under its own weight)"""
    P = [Vector(base)]
    for i in range(n):
        u = (i + .5) / n; e = e0 + (e1 - e0) * u ** p; a = az + sway * u; P.append(P[-1] + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * (L / n))
    return P

def along(P, u):
    f = u * (len(P) - 1); i = min(int(f), len(P) - 2); return P[i].lerp(P[i + 1], f - i), (P[i + 1] - P[i]).normalized()


# ------------------------------------------------------------------------------------------------------------ what plants are made of
def greens(T):
    k = dict(rough=.5, sheen=.25, coat=.15); M = {}
    for n, c in dict(fern=(.065, .2, .045), fern2=(.09, .25, .05), fern3=(.045, .15, .05), palm=(.04, .13, .035), palm2=(.055, .16, .04), deep=(.025, .085, .03), deep2=(.035, .105, .03), leaf=(.07, .17, .05), leaf2=(.1, .2, .055),
                     grey=(.2, .27, .2), grey2=(.16, .23, .18), aloe=(.17, .3, .2), lime=(.2, .32, .06), vine=(.06, .17, .04), vine2=(.09, .2, .04), moss=(.13, .22, .04), moss2=(.09, .16, .035), dark=(.03, .06, .035),
                     stem=(.11, .15, .05), wood=(.17, .12, .07), trunk=(.09, .06, .04), fiddle=(.3, .2, .08), deadfrond=(.2, .12, .045), deadfrond2=(.14, .08, .03),
                     fox=(.5, .16, .4), foxpale=(.74, .55, .62), aconite=(.14, .08, .42), poppy=(.72, .04, .03), poppyeye=(.03, .02, .03), pod=(.3, .4, .28), berry=(.012, .008, .018), calyx=(.1, .16, .05),
                     bell=(.32, .15, .3), trumpet=(.82, .66, .4), trumpet2=(.72, .5, .26), daisy=(.86, .86, .8), yolk=(.8, .6, .06), pitcher=(.34, .42, .1), pitcher2=(.5, .1, .07), throat=(.06, .02, .02),
                     orange=(.75, .32, .04), passion=(.82, .8, .86), corona=(.3, .12, .55), bud=(.28, .36, .12), orchid=(.86, .82, .86), lip=(.6, .08, .32), root=(.5, .38, .25), hollow=(.03, .02, .015)).items():
        M[n] = mat('gh-' + n, c, **(dict(rough=.75) if n in ('wood', 'trunk', 'root', 'hollow', 'stem', 'fiddle') else dict(rough=.22, coat=.8) if n in ('berry', 'aloe') else k))
    M['soil'] = mat('gh-soil', (.045, .032, .024), rough=1, tex=T['plaster'], scale=6, amt=.6); return M


# ------------------------------------------------------------------------------------------------------------ plants
def frond(G, M, base, az, L, e0=1.05, e1=-.45, n=11, pl=.15, narrow=.22, bare=.1, leaf='fern', r=.0055, droop=-.25, fwd=.45, each=2, rnd=None, sway=0.):
    """a fern's frond or a palm's leaf: a rib that arches over, leaflets down both sides"""
    P = arc(base, az, L, e0, e1, n, 1.25, sway); G.tube(M['stem'] if leaf.startswith('fern') else M[leaf] if leaf == 'deadfrond' else M['palm'], P, r, r * .3, 5); lm = [M[leaf], M.get(leaf + '2', M[leaf])]
    for i in range(1, len(P)):
        tg = (P[i] - P[i - 1]).normalized(); side = tg.cross(UP); side = side.normalized() if side.length > .05 else Vector((1, 0, 0))
        for f in range(each):
            u = (i - 1 + f / each) / (len(P) - 1)
            if u < bare: continue
            v = (u - bare) / (1 - bare); ln = pl * (math.sin(math.pi * (v * .88 + .1)) ** .65) * (rnd.uniform(.88, 1.08) if rnd else 1); q = P[i - 1].lerp(P[i], f / each)
            for sg in (-1, 1): G.leaf(lm[(i + f) % 2], q, side * sg + tg * fwd + Vector((0, 0, droop)), ln, ln * narrow, up=UP)
    return P

def fern(G, M, at, n=10, L=.3, rnd=None, leaf='fern', e=(.95, -.5), pl=None, seg=9):
    rnd = rnd or random.Random(1)
    for k in range(n): frond(G, M, at, k * 2.4 + rnd.uniform(-.3, .3), L * rnd.uniform(.7, 1.1), e[0] + rnd.uniform(-.25, .2), e[1] + rnd.uniform(-.3, .2), seg, pl or L * .3, leaf=leaf, rnd=rnd, r=.0035 + L * .004)

def tree_fern(G, M, at, h=1.45, n=15, L=1.15, rnd=None):
    rnd = rnd or random.Random(7); x, y, z = at; P = [(x + .03 * math.sin(i * .9), y + .02 * math.cos(i * 1.3), z + h * i / 7) for i in range(8)]
    G.tube(M['trunk'], P, .085, None, 9, sheet=False, radii=[.135, .112, .094, .084, .078, .078, .084, .1]); top = Vector(P[-1]); rad = lambda t: .135 - .057 * min(1, t / .55) + .02 * max(0, (t - .8) / .2)
    for k in range(230):                                                      # the stubs of old fronds, in the spiral they grew in, each broken off at its own length
        a = k * 2.39996; t = .03 + .95 * k / 230; c = P[0][0] + .03 * math.sin(t * 6.3), P[0][1] + .02 * math.cos(t * 9.1); rr = rad(t) - .012
        G.leaf(M[('wood', 'trunk', 'hollow', 'trunk')[k * 7 % 4]], (c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), z + h * t), (math.cos(a) * rnd.uniform(.35, .9), math.sin(a) * rnd.uniform(.35, .9), 1), rnd.uniform(.045, .12), rnd.uniform(.012, .02), .012)
    for k in range(70):                                                       # the dark matted roots that run down it, thickest at the foot
        a = rnd.uniform(0, 6.28); t0 = rnd.uniform(.05, .6); t1 = max(0, t0 - rnd.uniform(.1, .3)); w_ = rnd.uniform(-.25, .25); G.tube(M['hollow' if k % 2 else 'trunk'], [(P[0][0] + .03 * math.sin(t * 6.3) + (rad(t) + .004) * math.cos(a + w_ * i), P[0][1] + .02 * math.cos(t * 9.1) + (rad(t) + .004) * math.sin(a + w_ * i), z + h * t) for i, t in enumerate((t0, (t0 + t1) / 2, t1))], .005, .003, 3)
    for k in range(5): frond(G, M, top + Vector((math.cos(k * 1.3), math.sin(k * 1.3), -.6)) * .07, k * 1.3 + rnd.uniform(-.2, .2), .62 * rnd.uniform(.8, 1.1), -.35, -1.5, 8, .11, .2, .1, leaf='deadfrond', rnd=rnd, r=.008, each=2)       # last year's, brown, hanging against the trunk
    for k in range(n): frond(G, M, top + Vector((math.cos(k * 2.4), math.sin(k * 2.4), 0)) * .05, k * 2.4 + rnd.uniform(-.2, .2), L * rnd.uniform(.8, 1.08), 1.05 + rnd.uniform(-.3, .12) - .25 * (k % 3 == 0), -.75 + rnd.uniform(-.25, .2), 13, .2, .2, .08, rnd=rnd, r=.011, each=3)
    for k in range(3):                                                        # croziers: new fronds still rolled up
        a = k * 2.1 + .5; b = top + Vector((math.cos(a), math.sin(a), 0)) * .03; ht = .16 + .07 * k; R_ = .035
        G.tube(M['fiddle'], [b, b + Vector((math.cos(a) * .02, math.sin(a) * .02, ht))] + [b + Vector((math.cos(a) * (.02 + R_ * (1 - math.cos(t)) * (1 - t / 9)), math.sin(a) * (.02 + R_ * (1 - math.cos(t)) * (1 - t / 9)), ht + R_ * math.sin(t) * (1 - t / 9))) for t in (.8, 1.6, 2.4, 3.2, 4.0, 4.8, 5.6)], .012, .004, 6)

def palm(G, M, at, n=8, L=1.7, rnd=None, lean=0., cane=.3, fan=5.2):
    """a Kentia: long arching leaves on bare stalks from a short cane"""
    rnd = rnd or random.Random(3); x, y, z = at; G.tube(M['palm'], [(x, y, z), (x, y, z + cane)], .04, .03, 8, sheet=False)
    for k in range(n):
        az = lean + (k - (n - 1) / 2) * (fan / n) + rnd.uniform(-.2, .2); e0 = 1.35 - .13 * abs(k - (n - 1) / 2) + rnd.uniform(-.08, .08)
        frond(G, M, (x + .02 * math.cos(az), y + .02 * math.sin(az), z + cane - .02), az, L * rnd.uniform(.72, 1.05), e0, -.55 + rnd.uniform(-.25, .2), 15, .55, .06, .38, 'palm', .012, -.75, .6, 3, rnd)

def shrub(G, M, at, h, n, rnd, ll=.09, lw=.035, dens=8, leaf=('leaf', 'leaf2'), e=(1.25, .75), r=.006, fall=.3, bare=.3):
    """a bushy plant: stems that lean out, leaves up them. Returns each stem's tip and the way it points"""
    tips = []
    for k in range(n):
        az = k * 2.4 + rnd.uniform(-.4, .4); P = arc(Vector(at) + Vector((math.cos(az), math.sin(az), 0)) * .012, az, h * rnd.uniform(.72, 1.05), e[0] + rnd.uniform(-.12, .1), e[1] + rnd.uniform(-.2, .15), 6); G.tube(M['stem'], P, r, r * .4, 5)
        for j in range(dens):
            q, tg = along(P, bare + (1 - bare) * (j + rnd.random()) / dens); a = j * 2.4 + rnd.uniform(-.5, .5); G.leaf(M[leaf[(j + k) % len(leaf)]], q, (math.cos(a), math.sin(a), fall + rnd.uniform(-.25, .25)), ll * rnd.uniform(.7, 1.15), lw * rnd.uniform(.8, 1.1), up=UP)
        tips.append((P[-1], (P[-1] - P[-2]).normalized()))
    return tips

def rosette(G, M, at, n, L, w, rnd, leaf='deep', e=.3, bend=-.5, rings=1):
    for k in range(n):
        a = k * 2.4 + rnd.uniform(-.2, .2); ee = e + .5 * (k / n) * (rings > 1); P = arc(at, a, L * rnd.uniform(.75, 1.05) * (1 - .3 * k / n * (rings > 1)), ee, ee + bend, 5); G.blade(M[leaf if k % 3 else leaf + '2' if leaf + '2' in M else leaf], P, w)

def foxglove(G, M, at, rnd, n=3, face=0.):
    rosette(G, M, at, 12, .28, .06, rnd, 'leaf', .4, -.6)
    for k in range(n):
        az = face + (k - 1) * .9; ht = rnd.uniform(.8, 1.15); P = arc(Vector(at) + Vector((math.cos(az), math.sin(az), 0)) * .03, az, ht, 1.5, 1.38, 6); G.tube(M['stem'], P, .0065, .003, 5); m_ = 16
        for j in range(m_):
            u = .32 + .66 * j / m_; q, tg = along(P, u); sz = 1 - .6 * j / m_; a = face + rnd.uniform(-.8, .8); d = Vector((math.cos(a), math.sin(a), -.75)).normalized()
            if j > m_ - 4: G.bead(M['bud'], q + d * .012, .007 * sz + .003, 1.5, d); continue
            L = .055 * sz + .016; G.tube(M['fox'], [q, q + d * L * .5, q + d * L], .005, None, 7, radii=[.006, .014 * sz + .007, .02 * sz + .009]); G.bead(M['foxpale'], q + d * L * 1.0, .015 * sz + .005, .3, d)
        for j in range(7): q, tg = along(P, .06 + .04 * j); a = j * 2.4; G.leaf(M['leaf2'], q, (math.cos(a), math.sin(a), .4), .16 - .014 * j, .04, up=UP)

def wolfsbane(G, M, at, rnd, n=3):
    for k in range(n):
        az = k * 2.2; ht = rnd.uniform(.75, 1.0); P = arc(Vector(at) + Vector((math.cos(az), math.sin(az), 0)) * .025, az, ht, 1.5, 1.42, 6); G.tube(M['stem'], P, .005, .0025, 5)
        for j in range(17):
            q, tg = along(P, .48 + .5 * j / 17); a = j * 2.4; sz = 1 - .5 * j / 13; d = Vector((math.cos(a), math.sin(a), .15)); c = q + d * .016
            G.bead(M['aconite'], c + Vector((0, 0, .01 * sz)), .018 * sz, 1.4); G.leaf(M['aconite'], c, d + Vector((0, 0, -.5)), .034 * sz, .014 * sz)
        for j in range(11):                                                   # its leaves are cut into fingers
            q, tg = along(P, .06 + .04 * j); a = j * 2.4 + az
            for f in (-.8, -.4, 0, .4, .8): G.leaf(M['deep2' if j % 2 else 'deep'], q, (math.cos(a + f), math.sin(a + f), .2), .13 - .035 * abs(f), .016, up=UP)

def poppies(G, M, at, rnd, n=6, spread=.16):
    for k in range(n):
        b = Vector(at) + Vector((rnd.uniform(-spread, spread), rnd.uniform(-.08, .08), 0)); az = rnd.uniform(0, 6.28); ht = rnd.uniform(.32, .52); kind = (0, 0, 1, 0, 2, 0)[k % 6]
        P = arc(b, az, ht, 1.5, 1.2 if kind != 1 else -.9, 7, 2.2); G.tube(M['grey'], P, .005, .0035, 5); h = P[-1]
        for j in range(6): q, tg = along(P, .04 + .08 * j); a = j * 2.4 + az; G.leaf(M['grey' if j % 2 else 'grey2'], q, (math.cos(a), math.sin(a), .45), .15 - .012 * j, .036, up=UP)
        if kind == 1: G.bead(M['grey2'], h, .012, 1.6, (P[-1] - P[-2])); continue                       # a bud, hanging its head
        G.bead(M['pod'], h + Vector((0, 0, .012)), .011, 1.2); G.leaf(M['pod'], h + Vector((0, 0, .023)), (0, 0, 1), .004, .012, .012)
        if kind == 2: continue                                                                       # a seed head, its petals gone
        for j in range(4): a = j * math.pi / 2 + az; G.leaf(M['poppy'], h, (math.cos(a), math.sin(a), .55 + rnd.uniform(-.2, .25)), .075, .05, .005, .55); G.leaf(M['poppyeye'], h + Vector((0, 0, .004)), (math.cos(a), math.sin(a), .6), .026, .017, .004)

def pitchers(G, M, at, rnd, n=7):
    for k in range(n):
        a = k * 2.4; b = Vector(at) + Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(.01, .06); ht = rnd.uniform(.2, .38); d = Vector((math.cos(a) * .14, math.sin(a) * .14, 1)).normalized(); r = .017 + ht * .03
        G.tube(M['pitcher'], [b, b + d * ht * .5, b + d * ht * .82], .005, None, 7, caps=False, radii=[.005, r * .55, r * .85]); G.tube(M['pitcher2'], [b + d * ht * .82, b + d * ht], r, None, 7, radii=[r * .85, r * 1.12]); top = b + d * ht
        G.bead(M['throat'], top - d * .004, r * .95, .25, d); bk = Vector((-math.cos(a), -math.sin(a), 0)); G.leaf(M['pitcher2'], top + bk * r, (-bk + Vector((0, 0, 1.1))), r * 2.6, r * 1.25, .004, .6, up=bk)

def belladonna(G, M, at, rnd):
    tips = shrub(G, M, at, .68, 9, rnd, .13, .055, 15, ('deep', 'deep2', 'leaf'), fall=.15, bare=.15)
    for p, d in tips:
        for j in range(3):
            q = p - d * .05 * j + Vector((rnd.uniform(-.03, .03), rnd.uniform(-.03, .03), -.012))
            if (j + int(p.x * 50)) % 3 == 0: G.tube(M['bell'], [q, q + Vector((0, 0, -.03))], .005, .011, 6)
            else:
                G.bead(M['berry'], q, .011)
                for i in range(5): G.leaf(M['calyx'], q + Vector((0, 0, .006)), (math.cos(i * 1.26), math.sin(i * 1.26), .15), .014, .004)

def feverfew(G, M, at, rnd):
    tips = shrub(G, M, at, .36, 11, rnd, .045, .019, 8, ('lime', 'leaf2'), e=(1.3, 1.0), r=.004)
    for p, d in tips:
        for j in range(4): q = p + Vector((rnd.uniform(-.035, .035), rnd.uniform(-.035, .035), rnd.uniform(-.01, .025))); G.leaf(M['daisy'], q - Vector((.011, 0, 0)), (1, 0, 0), .022, .011, .002, .5, up=UP); G.bead(M['yolk'], q + Vector((0, 0, .002)), .0045, .7)

def cannabis(G, M, at, rnd, h=1.05):
    P = arc(at, 0, h, 1.55, 1.5, 8); G.tube(M['stem'], P, .009, .004, 6)
    for j in range(11):
        u = .18 + .78 * j / 11; q, tg = along(P, u)
        for sg in (0, math.pi):
            a = j * 1.57 + sg; out = Vector((math.cos(a), math.sin(a), .25)); st = .1 * (1 - .5 * u); c = q + out.normalized() * st; G.tube(M['stem'], [q, c], .0022, None, 4, caps=False); sz = (.13 - .06 * u) * rnd.uniform(.85, 1.1)
            for f, s_ in ((-1.15, .5), (-.75, .78), (-.38, .95), (0, 1), (.38, .95), (.75, .78), (1.15, .5)): G.leaf(M['leaf' if j % 2 else 'lime'], c, (math.cos(a + f), math.sin(a + f), -.15 - .2 * abs(f)), sz * s_, sz * s_ * .11, up=UP)
    for j in range(5):                                                        # the flowering tops
        q, tg = along(P, .8 + .05 * j)
        for i in range(5): a = i * 1.26 + j; G.bead(M['lime'], q + Vector((math.cos(a), math.sin(a), 0)) * .012, .011 - .001 * j, 1.5)

def brugmansia(G, M, at, rnd, h=2.05):
    """angel's trumpet: a small tree, every part of it poisonous, its flowers hanging straight down"""
    x, y, z = at; fork = Vector((x + .03, y - .02, z + h * .55)); G.tube(M['wood'], [(x, y, z), (x + .02, y + .01, z + h * .3), fork], .03, .022, 8, sheet=False); k = 0
    for az, ln in ((.4, .9), (1.4, .7), (2.3, .8), (3.3, .75), (4.2, .95), (5.3, .7)):
        P = arc(fork, az, ln, 1.1, .35, 6); G.tube(M['wood'], P, .016, .007, 6)
        for j in range(20):
            q, tg = along(P, .25 + .75 * (j + rnd.random()) / 20); a = j * 2.4 + rnd.uniform(-.4, .4); Q = arc(q, a, .26 * rnd.uniform(.75, 1.1), .3, -.7, 4); G.blade(M['leaf' if j % 3 else 'leaf2'], Q, .062)
        for j in range(3):
            q, tg = along(P, .55 + .2 * j); q = q + Vector((rnd.uniform(-.05, .05), rnd.uniform(-.05, .05), -.02)); L = .25 * rnd.uniform(.85, 1.1); mm = M['trumpet' if (j + k) % 2 else 'trumpet2']
            G.tube(M['calyx'], [q, q + Vector((0, 0, -.07))], .006, .011, 6, caps=False); G.tube(mm, [q + Vector((0, 0, -.05)), q + Vector((0, 0, -L * .55)), q + Vector((0, 0, -L * .85)), q + Vector((0, 0, -L))], .01, None, 8, radii=[.009, .016, .034, .062])
            for i in range(5): a = i * 1.257 + k; G.leaf(mm, q + Vector((math.cos(a) * .058, math.sin(a) * .058, -L + .004)), (math.cos(a), math.sin(a), .5), .04, .014, .002)
        k += 1

def geranium(G, M, at, rnd, col='poppy'):
    """a pelargonium on the sill: round leaves, a head of red flowers held above them"""
    tips = shrub(G, M, at, .2, 6, rnd, .05, .03, 6, ('leaf', 'leaf2'), e=(1.2, .9), r=.004, fall=.5)
    for i, (p, d) in enumerate(tips):
        if i % 2: continue
        c = p + Vector((0, 0, .07)); G.tube(M['stem'], [p, c], .002, None, 4, caps=False)
        for j in range(7): a = j * .9; G.bead(M[col], c + Vector((math.cos(a) * .013, math.sin(a) * .013, .004 * (j % 2))), .0085, .8)

def aspidistra(G, M, at, rnd, n=12, L=.5, w=.05):
    """the cast-iron plant: broad dark leaves that arch straight up out of the pot"""
    for k in range(n): a = k * 2.4 + rnd.uniform(-.3, .3); e = rnd.uniform(1.0, 1.4); P = arc(Vector(at) + Vector((math.cos(a), math.sin(a), 0)) * .02, a, L * rnd.uniform(.65, 1.05), e, e - rnd.uniform(.9, 1.5), 6, 1.6); G.blade(M[('deep', 'deep2', 'palm2')[k % 3]], P, w * rnd.uniform(.8, 1.1), None, lambda u: math.sin(math.pi * min(1., max(.02, (u - .28) / .72 * .93 + .07))) ** .6 if u > .28 else .09)

def aloe(G, M, at, rnd, n=16, L=.3):
    for k in range(n):
        a = k * 2.4; e = 1.2 - .75 * k / n; P = arc(Vector(at) + Vector((math.cos(a), math.sin(a), 0)) * .015, a, L * (.6 + .5 * k / n), e, e - .35, 5); G.blade(M['aloe'], P, .026, .011, lambda u: (1 - u * .92))

def mandrake(G, M, at, rnd):
    """the mandrake has been pulling itself up: a head and shoulders of root above the soil, its leaves for hair"""
    x, y, z = at; rt = M['root']; o = [PM.ico(.062, (x, y, z + .055), rt, 2, (1, .9, 1.25), .18, 5), PM.ico(.03, (x + .075, y - .01, z + .012), rt, 2, (1.5, .9, .8), .2, 2), PM.ico(.03, (x - .075, y - .01, z + .012), rt, 2, (1.5, .9, .8), .2, 3)]
    for sx in (-1, 1): G.bead(M['hollow'], (x + sx * .023, y + .052, z + .075), .009, 1.3, (0, 1, .1)); G.tube(rt, [(x + sx * .09, y, z + .015), (x + sx * .13, y + .03, z + .0), (x + sx * .15, y + .05, z - .01)], .014, .005, 6)
    G.leaf(M['hollow'], (x - .018, y + .058, z + .04), (1, 0, 0), .036, .008, .004); G.bead(rt, (x, y + .064, z + .058), .009, 1.2, (0, 1, 0))
    for k in range(12): a = k * 2.4; P = arc((x + .02 * math.cos(a), y + .02 * math.sin(a), z + .12), a, .19 * rnd.uniform(.8, 1.1), .95 - .5 * (k % 2), -.5, 5); G.blade(M['deep' if k % 2 else 'deep2'], P, .04)
    for k in range(3): a = k * 2.1 + .4; G.bead(M['orange'], (x + .04 * math.cos(a), y + .04 * math.sin(a), z + .135), .011)
    return o

def orchid(G, M, at, rnd, face=0.):
    for k in range(5): a = face + (k - 2) * .9; P = arc(at, a, .17, .5, -.2, 4); G.blade(M['deep2'], P, .03, .006, lambda u: math.sin(math.pi * (u * .8 + .12)) ** .4)
    P = arc(at, face, .42, 1.45, -.1, 9, 1.8); G.tube(M['stem'], P, .003, .002, 5)
    for j in range(6):
        q, tg = along(P, .5 + .1 * j); q = q + Vector((0, 0, -.012)); f = Vector((math.cos(face), math.sin(face), 0)); sd = f.cross(UP)
        for a in (0, 1.26, 2.51, 3.77, 5.03): G.leaf(M['orchid'], q, sd * math.cos(a) + UP * math.sin(a) + f * .2, .026, .012, .002)
        G.bead(M['lip'], q + f * .006 - UP * .004, .006, 1.3, f)

def vine(G, M, path, rnd, every=.085, flowers=0, r=.007, leafs=('vine', 'vine2', 'vine')):
    """a climber along a line of points: its rod, a leaf every few inches that hangs toward the room, tendrils, and passion flowers"""
    P = [Vector(q) for q in path]; G.tube(M['wood'], P, r, r * .45, 5); L = [0.]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    n = int(L[-1] / every); fl = set(rnd.sample(range(4, n - 2), flowers)) if flowers else ()
    for k in range(n):
        d = (k + rnd.random() * .6) * every; i = max(j for j in range(len(L) - 1) if L[j] <= d); q = P[i].lerp(P[i + 1], (d - L[i]) / max(1e-6, L[i + 1] - L[i])); tg = (P[i + 1] - P[i]).normalized(); sd = tg.cross(UP); sd = sd.normalized() if sd.length > .1 else Vector((1, 0, 0))
        out = sd * (1 if k % 2 else -1) * rnd.uniform(.3, 1) + Vector((0, 0, -rnd.uniform(.4, 1.3))) + tg * rnd.uniform(-.3, .3); st = q + out.normalized() * rnd.uniform(.03, .07); G.tube(M['stem'], [q, st], .0016, None, 4, caps=False); sz = rnd.uniform(.09, .14)
        for f in (-.75, 0, .75): dd = (out.normalized() + sd * f * .9).normalized(); G.leaf(M[leafs[k % len(leafs)]], st, dd, sz * (1 - .25 * abs(f)), sz * .36, up=-tg if abs(tg.z) < .8 else sd)
        if k % 7 == 3: G.tube(M['stem'], [q + Vector((.012 * math.cos(t * 1.9), .012 * math.sin(t * 1.9), -.012 * t)) for t in range(9)], .0012, .0008, 4, caps=False)
        if k in fl:
            c = q + Vector((sd.x * .03, sd.y * .03, -.09)); G.tube(M['stem'], [q, c], .0015, None, 4, caps=False)
            for i in range(10): a = i * .628; G.leaf(M['passion'], c, (math.cos(a), math.sin(a), -.12), .04, .011, .002)
            for i in range(8): a = i * .785 + .3; G.leaf(M['corona'], c + Vector((0, 0, -.004)), (math.cos(a), math.sin(a), -.25), .022, .006, .002)
            G.bead(M['yolk'], c + Vector((0, 0, -.012)), .007, 1.2)

def basket(G, M, at, wire, rnd, r=.19, drop=.62, kind='fern'):
    """a hanging basket: a wire bowl lined with moss, on three chains from a hook"""
    x, y, z = at; o = [PM.ico(r * .96, (x, y, z), M['moss'], 2, (1, 1, .62), .1, int(x * 9)), PM.torus(r, .005, (x, y, z + .005), wire, seg=18, minor=4)]
    for k in range(3): a = k * 2.094 + .5; G.tube(wire, [(x + r * math.cos(a), y + r * math.sin(a), z), (x, y, z + drop)], .0022, None, 4, caps=False)
    for k in range(6): a = k * 1.047; G.tube(wire, [(x + r * math.cos(a) * math.cos(t), y + r * math.sin(a) * math.cos(t), z - r * .62 * math.sin(t)) for t in (0, .5, 1.0, 1.57)], .002, None, 4, caps=False)
    o.append(PM.torus(.016, .004, (x, y, z + drop + .012), wire, rot=(math.pi / 2, 0, 0), seg=10, minor=4))
    if kind == 'fern': fern(G, M, (x, y, z + .03), 15, .55, rnd, 'fern', (.75, -1.3), .12, 11)
    else:
        fern(G, M, (x, y, z + .03), 7, .3, rnd, 'fern3', (1.0, -.6), .09)
        for k in range(9):                                                   # ivy trailing over the rim
            a = k * .7 + rnd.uniform(-.2, .2); P = [Vector((x + r * .9 * math.cos(a), y + r * .9 * math.sin(a), z + .02))]
            for i in range(7): P.append(P[-1] + Vector((math.cos(a) * .03 * (i < 2) + rnd.uniform(-.02, .02), math.sin(a) * .03 * (i < 2) + rnd.uniform(-.02, .02), -.085)))
            G.tube(M['stem'], P, .002, .0012, 4, caps=False)
            for i in range(1, len(P)):
                for sg in (-1, 1): G.leaf(M['dark' if (i + k) % 2 else 'vine'], P[i], (sg * math.sin(a) + rnd.uniform(-.3, .3), -sg * math.cos(a) + rnd.uniform(-.3, .3), -.35), .042, .019, up=UP)
    return o

def staghorn(G, M, at, wall_n, rnd, wood):
    """a staghorn fern wired to a board on the wall"""
    x, y, z = at; n = Vector(wall_n); sd = n.cross(UP); o = [box((.3 if abs(n.x) < .5 else .025, .3 if abs(n.y) < .5 else .025, .36), (x + n.x * .012, y + n.y * .012, z), wood, .003)]
    o.append(PM.ico(.1, (x + n.x * .04, y + n.y * .04, z), M['moss2'], 2, (1.15 if abs(n.x) < .5 else .5, 1.15 if abs(n.y) < .5 else .5, 1.1), .12, 4))
    for k in range(7):
        a = (k - 3) * .45 + rnd.uniform(-.1, .1); d0 = (n * .9 + sd * math.sin(a) + UP * (.2 + .3 * math.cos(a))).normalized(); b = Vector((x, y, z)) + n * .07; mid = b + d0 * .22; G.blade(M['grey' if k % 2 else 'aloe'], [b, b + d0 * .1, mid], .03, .004, lambda u: .5 + .5 * u)
        for f in (-.5, 0, .5): G.blade(M['grey' if k % 2 else 'aloe'], [mid, mid + (d0 + sd * f + UP * -.5).normalized() * .12, mid + (d0 + sd * f * 1.3 + UP * -1.3).normalized() * .24], .02, .003, lambda u: 1 - .8 * u)
    return o

def tentacle(M, at, skin, pale, rnd, h=1.5, toward=(-.75, -.66)):
    """one great arm, standing up out of its pot and curling over at the tip toward the room (Marie, 17 Dec: 'a large and singular tentacle is preferred'). A thing of its own, so the page can sway it"""
    G = Green(); B_ = Vector(at); f = Vector((toward[0], toward[1], 0)).normalized(); sd = f.cross(UP); N = 44; P = []; D_ = []; R0 = .21; k_ = .62
    top = B_ + UP * h * .8 + sd * (.2 * math.sin(3.3)) + f * (.11 * math.sin(2.5) + .3); C = top + f * R0
    for i in range(N + 1):
        u = i / N
        if u <= k_: v = u / k_; P.append(B_ + UP * (h * .8 * v) + sd * (.2 * math.sin(v * 3.3) * v ** .6) + f * (.11 * math.sin(v * 2.1 + .4) * v + .3 * v ** 1.6)); D_.append(f)
        else: a = (u - k_) / (1 - k_) * 8.4; R_ = R0 * math.exp(-.27 * a); P.append(C + (-f * math.cos(a) + UP * math.sin(a)) * R_); D_.append((f * math.cos(a) - UP * math.sin(a)))
    rad = [.11 * (1 - i / N) ** .8 + .011 + (.03 * max(0, 1 - i / 3.)) for i in range(N + 1)]; G.tube(skin, P, .1, None, 12, sheet=False, radii=rad)
    for i in range(2, N):                                                    # its suckers, in two rows down the side that faces the room, and inside the curl
        tg = (P[i + 1] - P[i - 1]).normalized(); d0 = (D_[i] - tg * D_[i].dot(tg)).normalized(); s2 = tg.cross(d0)
        for sg in (-.36, .36): d = (d0 + s2 * sg).normalized(); c = P[i] + d * rad[i] * .97; G.tube(pale, [c, c + d * rad[i] * .07], rad[i] * .24, rad[i] * .19, 7); G.tube(skin, [c + d * rad[i] * .06, c + d * rad[i] * .09], rad[i] * .1, rad[i] * .08, 5)
    o = G.done('tentacle')
    for q in o: q.name = 'tube-' + q.name
    return o


# ------------------------------------------------------------------------------------------------------------ pots and what stands about
def pot(at, r, h, m, soil, segs=16, saucer=False, lip=True):
    x, y, z = at; pr = [(r * .62, 0), (r * .66, 0), (r * .96, h * .84)] + ([(r * 1.07, h * .84), (r * 1.07, h), (r * .93, h)] if lip else [(r * .93, h * .99)])
    o = [lathe(pr, (x, y, z + (.012 if saucer else 0)), m, segs=segs)]
    if soil: o.append(cyl(r * .91, .012, (x, y, z + h * .93 + (.012 if saucer else 0)), soil, verts=segs, bevel=0))
    if saucer: o.append(lathe([(r * .7, 0), (r * .86, 0), (r * .9, .022), (r * .82, .022), (r * .8, .01)], (x, y, z), m, segs=segs))
    return o

def empties(at, r, h, n, m, lean=0.):
    """pots stacked one inside the next"""
    x, y, z = at; o = []
    for k in range(n): o.append(lathe([(r * .62, 0), (r * .66, 0), (r * .96, h * .84), (r * 1.07, h * .84), (r * 1.07, h), (r * .93, h), (r * .9, h * .86)], (x + lean * k * .01, y, z + k * h * .3), m, segs=14, rot=(0, lean * .03 * k, 0)))
    return o

def tub(at, r, h, wood, iron):
    """a coopered tub for a big plant: staves and two iron hoops"""
    x, y, z = at; o = [lathe([(r * .86, 0), (r * .88, 0), (r, h), (r * .93, h), (r * .92, h * .9)], (x, y, z), wood, segs=18)] + [PM.torus(r * (.9 + .09 * f), .007, (x, y, z + h * f), iron, seg=18, minor=4, scale=(1, 1, 2.2)) for f in (.22, .8)]; return o

def staging(x0, x1, y0, y1, top, slat, iron, lower=.3, along='y', legs=None):
    """a greenhouse bench: slats with gaps for the water to run through, on cast-iron legs, a lower shelf of slats under it"""
    o = []; L = (y1 - y0) if along == 'y' else (x1 - x0); Dp = (x1 - x0) if along == 'y' else (y1 - y0); n = max(3, int(Dp / .085)); w = Dp / n
    def bx(sz, c): return box((sz[1], sz[0], sz[2]) if along == 'y' else sz, (c[1], c[0], c[2]) if along == 'y' else c, slat if sz[2] < .03 else iron, .003 if sz[2] < .03 else 0)
    a0, a1, b0 = (y0, y1, x0) if along == 'y' else (x0, x1, y0)
    for z, m_ in ((top - .011, n), (lower, n - 1)):
        for k in range(m_): o.append(bx((L - (0 if z > lower else .1), w - .016, .022), ((a0 + a1) / 2, b0 + (k + .5) * (Dp / m_), z)))
    for t in (legs or [a0 + .08 + k * (L - .16) / max(1, round(L / 1.1)) for k in range(max(1, round(L / 1.1)) + 1)]):
        for b in (b0 + .045, b0 + Dp - .045): o.append(bx((.035, .035, top - .022), (t, b, (top - .022) / 2)))
        for z in (top - .04, lower - .028): o.append(bx((.03, Dp - .05, .035), (t, b0 + Dp / 2, z)))
    for b in (b0 + .045, b0 + Dp - .045): o.append(bx((L - .1, .028, .04), ((a0 + a1) / 2, b, top - .045)))
    return o

def column(x, y, h, iron, purlin_dir='x'):
    """a slender cast-iron column with a leafy capital, and a pierced bracket each way under the purlin"""
    o = [lathe([(.075, 0), (.075, .05), (.058, .07), (.058, .2), (.048, .22), (.044, .26), (.036, .3), (.033, h * .6), (.031, h - .3), (.04, h - .28), (.034, h - .25), (.034, h - .16), (.06, h - .07), (.075, h - .04), (.075, h)], (x, y, 0), iron, segs=12)]
    for sg in (-1, 1):
        G = Green(); c = Vector((x + sg * .34, y, h - .34)) if purlin_dir == 'x' else Vector((x, y + sg * .34, h - .34)); ax = Vector((sg, 0, 0)) if purlin_dir == 'x' else Vector((0, sg, 0))
        G.tube(iron, [c - ax * .34 * math.cos(t) + UP * .34 * math.sin(t) for t in (.0, .26, .52, .79, 1.05, 1.31, 1.57)], .012, None, 6, sheet=False); o += G.done('bracket')
        o.append(PM.torus(.07, .009, tuple(Vector((x, y, h - .12)) + ax * .13), iron, rot=(math.pi / 2, 0, 0) if purlin_dir == 'x' else (0, math.pi / 2, 0), seg=14, minor=4))
    return o

def can(at, ang, zinc, brass):
    x, y, z = at; G = Green(); o = [lathe([(.1, 0), (.105, .01), (.105, .25), (.1, .26), (.07, .27)], (0, 0, 0), zinc, segs=16), PM.rod((.09, 0, .06), (.33, 0, .3), .016, zinc, 8, .011), cyl(.04, .03, (.345, 0, .315), brass, rot=(0, math.atan2(.24, .24), 0), verts=10, bevel=0, r2=.014)]
    G.tube(zinc, [(-.1, 0, .06), (-.19, 0, .1), (-.2, 0, .2), (-.1, 0, .25)], .008, None, 5, sheet=False); G.tube(zinc, [(-.06, 0, .27), (0, 0, .33), (.07, 0, .27)], .007, None, 5, sheet=False); o += G.done('canhandle'); return PM.place(o, (x, y, z), ang)

def tank(x0, x1, y0, y1, h, slate, iron, water, lead):
    """a slate dipping tank, its slabs bolted at the corners, full of rain water"""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; t = .03; o = [box((x1 - x0, t, h), (cx, y0 + t / 2, h / 2), slate, .003), box((x1 - x0, t, h), (cx, y1 - t / 2, h / 2), slate, .003), box((t, y1 - y0 - .04, h - .005), (x0 + .04, cy, h / 2), slate, .003), box((t, y1 - y0 - .04, h - .005), (x1 - .04, cy, h / 2), slate, .003)]
    o.append(box((x1 - x0 - .1, y1 - y0 - .05, .01), (cx, cy, h - .07), water, 0)); o += [cyl(.006, y1 - y0 + .02, (x, cy, z), iron, rot=(math.pi / 2, 0, 0), verts=6, bevel=0) for x in (x0 + .012, x1 - .012) for z in (.1, h - .1)]
    o += [cyl(.014, .008, (x, y, z), iron, rot=(math.pi / 2, 0, 0), verts=6, bevel=0) for x in (x0 + .012, x1 - .012) for z in (.1, h - .1) for y in (y0 - .004, y1 + .004)]; return o

def seed_cabinet(x0, x1, BY, wood, drawer, brass, card, h=.86, d=.5, rows=3, cols=4):
    cx = (x0 + x1) / 2; w = x1 - x0; o = [box((w, d, h), (cx, BY + d / 2, h / 2), wood, .006), box((w + .04, d + .02, .03), (cx, BY + d / 2 + .01, h + .015), wood, .006)]; dw = (w - .06) / cols; dh = (h - .14) / rows
    for r in range(rows):
        for c in range(cols):
            x = x0 + .03 + (c + .5) * dw; z = .09 + (r + .5) * dh; o += [box((dw - .02, .02, dh - .02), (x, BY + d + .006, z), drawer, .004), box((.07, .004, .034), (x, BY + d + .018, z + .03), card, 0), box((.08, .006, .044), (x, BY + d + .0165, z + .03), brass, 0), PM.ico(.011, (x, BY + d + .026, z - .035), brass, 1)]
    return o

def wardian(cx, cy, wood, brass, glass, moss, top=.78, w=.78, d=.42, h=.46, along='y'):
    """a Wardian case on its stand: a little glass house for ferns"""
    sx, sy = (d, w) if along == 'y' else (w, d); o = []
    for ax in (-1, 1):
        for ay in (-1, 1): o.append(lathe([(.022, 0), (.03, .03), (.018, .06), (.024, .3), (.016, .34), (.022, top - .1), (.03, top - .08), (.03, top - .04)], (cx + ax * (sx / 2 - .04), cy + ay * (sy / 2 - .04), 0), wood, segs=10))
    o += [box((sx, sy, .04), (cx, cy, top - .02), wood, .006), box((sx - .03, sy - .03, .07), (cx, cy, top + .035), wood, .004), box((sx - .08, sy - .08, .02), (cx, cy, top + .075), moss, 0)]; z0 = top + .07; z1 = z0 + h; rz = z1 + .17; b = .012
    for ax in (-1, 1):
        for ay in (-1, 1): o.append(box((b, b, h), (cx + ax * (sx / 2 - .02), cy + ay * (sy / 2 - .02), z0 + h / 2), brass, 0))
        o.append(box((b, sy - .04, b), (cx + ax * (sx / 2 - .02), cy, z1), brass, 0)); o.append(box((sx - .04, b, b), (cx, cy + ax * (sy / 2 - .02), z1), brass, 0))
    hx, hy = sx / 2 - .02, sy / 2 - .02; rl = (hy - hx) if along == 'y' else 0; rw = 0 if along == 'y' else (hx - hy); R0, R1 = Vector((cx - rw, cy - rl, rz)), Vector((cx + rw, cy + rl, rz)); o.append(PM.rod(R0, R1, .007, brass, 6))
    for ax in (-1, 1):
        for ay in (-1, 1): o.append(PM.rod((cx + ax * hx, cy + ay * hy, z1), R1 if (ay if along == 'y' else ax) > 0 else R0, .005, brass, 5))
    V_ = [(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)]; F = []; P = []
    for i in range(4): a, c = V_[i], V_[(i + 1) % 4]; k = len(P); P += [(a[0], a[1], z0), (c[0], c[1], z0), (c[0], c[1], z1), (a[0], a[1], z1)]; F.append((k, k + 1, k + 2, k + 3))
    k = len(P); P += [(V_[0][0], V_[0][1], z1), (V_[1][0], V_[1][1], z1), (V_[2][0], V_[2][1], z1), (V_[3][0], V_[3][1], z1), tuple(R0), tuple(R1)]
    F += ([(k, k + 1, k + 4), (k + 2, k + 3, k + 5), (k + 1, k + 2, k + 5, k + 4), (k + 3, k, k + 4, k + 5)] if along == 'y' else [(k + 3, k, k + 4), (k + 1, k + 2, k + 5), (k, k + 1, k + 5, k + 4), (k + 2, k + 3, k + 4, k + 5)])
    o.append(GL._mesh(P, F, glass, (0, 0, 0), False, 'caseglass')); o.append(PM.ico(.014, (cx, cy, rz + .02), brass, 1, (1, 1, 1.6))); return o, z0 + .012

def lantern(at, iron, brass, chimney, top_z):
    """a paraffin storm lantern on a chain: the one the tunnels want"""
    x, y, z = at; G = Green(); o = [lathe([(.062, 0), (.068, .008), (.068, .045), (.04, .06), (.03, .075)], (x, y, z), brass, segs=14), lathe([(.03, .075), (.05, .11), (.052, .18), (.036, .225)], (x, y, z), chimney, segs=14), lathe([(.04, .225), (.046, .235), (.03, .27), (.036, .285), (.012, .3)], (x, y, z), iron, segs=12)]
    for sg in (-1, 1): G.tube(iron, [(x + sg * .07, y, z + .03), (x + sg * .075, y, z + .15), (x + sg * .07, y, z + .26), (x + sg * .03, y, z + .31)], .0035, None, 5, sheet=False)
    G.tube(iron, [(x - .07, y, z + .24), (x - .06, y, z + .36), (x, y, z + .4), (x + .06, y, z + .36), (x + .07, y, z + .24)], .003, None, 5, sheet=False)
    for k in range(int((top_z - z - .4) / .034)): zz = z + .4 + k * .034; G.tube(iron, [(x + (.008 if k % 2 else 0) * math.cos(t), y + (0 if k % 2 else .008) * math.cos(t), zz + .02 + .02 * math.sin(t)) for t in (0, 1.05, 2.1, 3.14, 4.19, 5.24, 6.28)], .0018, None, 4, sheet=True, caps=False)
    o += G.done('lanternwire'); return o

def trowel(at, ang, steel, wood):
    G = Green(); G.blade(steel, [(0, 0, 0), (.05, 0, -.008), (.11, 0, -.004), (.15, 0, .004)], .034, .003, lambda u: 1 - .5 * u * u); G.tube(steel, [(0, 0, 0), (-.03, 0, .02), (-.06, 0, .022)], .005, None, 5, sheet=False); G.tube(wood, [(-.06, 0, .022), (-.17, 0, .022)], .014, .012, 7, sheet=False); return PM.place(G.done('trowel'), at, ang)

def chair(at, ang, iron, slat):
    """a folding garden chair: iron rod and three slats"""
    G = Green(); o = []
    for sy in (-.19, .19):
        G.tube(iron, [(.2, sy, 0), (-.16, sy, .44), (-.22, sy, .86)], .009, None, 6, sheet=False); G.tube(iron, [(-.2, sy, 0), (.2, sy, .44)], .009, None, 6, sheet=False)
    for x in (-.14, -.02, .1, .2): o.append(box((.085, .4, .014), (x, 0, .45), slat, .003))
    for z in (.68, .8): o.append(box((.014, .4, .085), (-.2 - (z - .68) * .15, 0, z), slat, .003))
    return PM.place(G.done('chairiron') + o, at, ang)

def round_table(at, iron, top_m, r=.3, h=.7):
    x, y, z = at; G = Green(); o = [cyl(r, .014, (x, y, z + h), top_m, verts=22, bevel=.002), PM.torus(r - .01, .008, (x, y, z + h - .012), iron, seg=22, minor=4)]
    for k in range(3): a = k * 2.094; G.tube(iron, [(x + .28 * math.cos(a), y + .28 * math.sin(a), z), (x + .04 * math.cos(a), y + .04 * math.sin(a), z + h * .45), (x + .2 * math.cos(a), y + .2 * math.sin(a), z + h - .01)], .009, None, 6, sheet=False)
    return o + G.done('tableiron')

def hose(at, wall_n, rubber, brass, R_=.16):
    """a coil of hose on an iron hook"""
    x, y, z = at; n = Vector(wall_n); o = []; rot = (math.pi / 2, 0, 0) if abs(n.y) > .5 else (0, math.pi / 2, 0)
    for k in range(4): o.append(PM.torus(R_ - .006 * k, .011, (x + n.x * (.03 + .021 * k), y + n.y * (.03 + .021 * k), z - .01 * k), rubber, rot=rot, seg=22, minor=5))
    o.append(PM.rod((x, y, z + R_ - .02), (x + n.x * .13, y + n.y * .13, z + R_ + .01), .008, brass, 6)); return o

def thermometer(at, wall_n, wood, glass, red, ang=0.):
    x, y, z = at; n = Vector(wall_n); sd = n.cross(UP); return [box((.012 + abs(sd.x) * .05, .012 + abs(sd.y) * .05, .24), (x, y, z), wood, .003), box((.004 + abs(sd.x) * .008, .004 + abs(sd.y) * .008, .17), (x + n.x * .008, y + n.y * .008, z), glass, 0), PM.ico(.007, (x + n.x * .009, y + n.y * .009, z - .09), red, 1)]

def labels(G, card, at, n, rnd, r=.08):
    """white wooden plant labels pushed into the soil"""
    for k in range(n): a = rnd.uniform(0, 6.28); q = Vector(at) + Vector((math.cos(a), math.sin(a), 0)) * r * rnd.uniform(.5, .9); G.leaf(card, q, (rnd.uniform(-.15, .15), rnd.uniform(-.15, .15), 1), .075, .009, .0015, .9)


# ------------------------------------------------------------------------------------------------------------ pictures: the floor, the seed packets
def quarry_png(w, d, grate=None, seed=3, px=230):
    """the floor, w by d metres: six-inch red and black quarry tiles laid on the diagonal, worn pale down the middle, green where the water stands by the walls; and a
    cast-iron grating over the pipe trench (grate = x0, x1, y0, y1 in metres from the picture's top left)"""
    g = np.random.default_rng(seed); H_, W_ = int(d * px), int(w * px); y, x = np.mgrid[0:H_, 0:W_].astype(np.float32) / px; s = .152; u = (x + y) / (s * 1.4142); v = (x - y) / (s * 1.4142); iu, iv = np.floor(u), np.floor(v); fu, fv = u - iu, v - iv
    e = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)) * s; k = ((iu * 7919 + iv * 104729) % 4096).astype(int); tone = g.normal(1, .08, 4096)[k]; red = ((iu + iv) % 2) == 0
    col = np.where(red[..., None], np.array((112, 50, 34), np.float32), np.array((34, 31, 30), np.float32)) * tone[..., None]
    def nz(c): return cv2.resize(g.normal(0, 1, (max(2, int(H_ / c) + 2), max(2, int(W_ / c) + 2))).astype(np.float32), (W_, H_), interpolation=cv2.INTER_CUBIC)
    grain = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'materials-real', 'plaster_detail.jpg'), 0); grain = np.tile(grain, (H_ // grain.shape[0] + 1, W_ // grain.shape[1] + 1))[:H_, :W_].astype(np.float32); grain /= grain.mean()
    col *= (1 + .3 * (grain - 1))[..., None]; j = np.clip(1 - (e - .003) / .002, 0, 1)[..., None]; col = col * (1 - j) + np.array((70, 64, 54), np.float32) * j * (1 + .1 * nz(6))[..., None]
    edge = np.minimum(np.minimum(x, w - x), np.minimum(y, d - y)); damp = np.clip(1 - (edge + .12 * nz(90)) / .55, 0, 1) * np.clip(.6 + .5 * nz(40), 0, 1); col = col * (1 - .45 * damp[..., None]) + np.array((38, 52, 26), np.float32) * .45 * damp[..., None]     # algae by the walls
    wear = np.clip(.5 + .5 * nz(120), 0, 1) * np.clip(1 - edge / 1.4, 0, 1) * 0 + np.clip(.35 + .4 * nz(150), 0, 1) * np.clip(edge / 1.2, 0, 1); col = col * (1 + .16 * wear[..., None])
    if grate:
        x0, x1, y0, y1 = grate; m = (x > x0) & (x < x1) & (y > y0) & (y < y1); gx, gy = (x - x0), (y - y0); cell = .058; rx, ry = (gx % cell) / cell, (gy % (cell * 2)) / (cell * 2)
        hole = ((np.abs(rx - .5) < .3) & (np.abs(ry - .5) < .4)); frame = (gx < .02) | (x1 - x < .02) | (gy < .02) | (y1 - y < .02) | (((gy % .9) < .025)); iron = np.array((40, 42, 40), np.float32) * (1 + .25 * (grain - 1))[..., None] * (1 + .08 * nz(30))[..., None]
        gcol = np.where((hole & ~frame)[..., None], np.array((7, 7, 7), np.float32), iron); rust = np.clip(nz(50) - .6, 0, 1)[..., None]; gcol = gcol * (1 - .5 * rust) + np.array((92, 48, 24), np.float32) * .5 * rust * (~hole | frame)[..., None]; col = np.where(m[..., None], gcol, col)
    p = os.path.join(TEX, 'gh-floor.png'); Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(p); return p

def packet_png(k, name, kind):
    """a seed packet of about 1900: a colour-printed flower, the name in a band"""
    im = Image.new('RGB', (150, 220), [(226, 212, 176), (214, 200, 160), (230, 220, 190)][k % 3]); d = ImageDraw.Draw(im); col = [(150, 40, 120), (70, 40, 150), (180, 30, 30), (40, 30, 60), (200, 170, 60), (220, 220, 210)][k % 6]
    d.rectangle((6, 6, 143, 213), outline=(90, 60, 40), width=2); d.rectangle((6, 150, 143, 184), fill=(60, 80, 50)); d.line((75, 140, 70, 70), fill=(50, 90, 40), width=4)
    for i in range(6): a = i * 1.047 + k; d.ellipse((70 + 22 * math.cos(a) - 15, 62 + 22 * math.sin(a) - 15, 70 + 22 * math.cos(a) + 15, 62 + 22 * math.sin(a) + 15), fill=col)
    d.ellipse((60, 52, 80, 72), fill=(230, 200, 60)); d.text((75, 167), name, fill=(236, 226, 196), anchor='mm'); d.text((75, 198), kind, fill=(70, 50, 40), anchor='mm'); p = os.path.join(TEX, 'gh-packet%d.png' % k); im.save(p); return p
