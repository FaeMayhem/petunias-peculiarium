"""Atticus's tunnels in the realistic style (1 Jan 2027). Built fresh under the picture room's plan. Opens to visitors on 10 January.

16 ft 5 square, 7 ft to the springing of a brick vault and 9 ft 6 at its crown; rubble walls older than the house. Under the kitchen side of the cellar.
    +y  his furnace; the tunnel running on into the dark; the bricked-up arch marked VAULT          -y  the steps up to the laboratory; his father's cane; THE ANIMUS in chalk; his notes
    +x  the long bench, the retorts, the bottles, the letters, the candle, tools on a rail           -x  the cot, the coat rack, the trunk marked A. N., the drip

Light, one bake each: `fire` (the furnace), `candle`, `wall` (one bare bulb, his own wiring), `stair` (the laboratory's light down the steps; no switch for it here). No window.
`spots` in room.json: `drip` (x, y, the ceiling's height there, the puddle's).

    python3 tools/tunnels_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import props_lab as L
import props_vault as V
import props_medium as PM
import props_glass as GL
import props_china as CH
import props_hearth as H
import props_cosy as PC
import cv2
from PIL import Image, ImageDraw, ImageFont

W, D, Hh = 5.0, 5.0, 2.9; LX, RX, BY, FY = -2.5, 2.5, -2.5, 2.5; ZS = 2.12                                    # the springing of the vault
SOURCES = ('fire', 'candle', 'wall', 'stair')
MW, MH = .62, 2.08                                                         # half the tunnel's mouth, its height at the crown
SW = .58                                                                   # half the stair's width
STANDS = {'steps': ((0, -1.75, 1.55), (-.35, 2.5, 1.2), 70), 'furnace': ((-.7, .9, 1.5), (-1.7, 2.3, .85), 66), 'tunnel': ((.25, .8, 1.5), (0, 2.5, 1.25), 62), 'bench': ((.55, .0, 1.5), (2.5, .1, 1.1), 72), 'notes': ((.3, -.7, 1.5), (1.5, -2.5, 1.5), 64), 'animus': ((-.5, -.6, 1.5), (-1.5, -2.5, 1.45), 62), 'cot': ((-.1, .1, 1.5), (-2.3, -.4, .7), 70), 'vault': ((1.0, 1.1, 1.5), (1.65, 2.5, 1.2), 62)}
TAPS = {'steps': [-SW, SW, BY - 1.2, BY + .1, 0, 2.3], 'tunnel': [-MW, MW, FY - .05, FY + 1.5, 0, MH], 'animus': [-2.3, -.86, BY - .05, BY + .06, 1.42, 2.1], 'tally': [-2.3, -.86, BY - .05, BY + .06, .95, 1.4], 'drip': [-1.72, -1.28, -.42, .02, 0, 2.5]}
SOLID = {'round': [[-1.5, -.2, .0], [-1.98, .9, .28]], 'box': [[-2.5, -1.0, 1.45, 2.5], [1.62, 2.5, -1.75, 1.75], [-2.5, -1.62, -2.1, -.1], [-2.5, -1.54, -.08, .53], [.68, .88, -2.5, -2.2], [-.9, -.62, 2.25, 2.5], [.62, 2.5, 2.3, 2.5]]}
FINER = (('note-', 1.6), ('letter', 1.8), ('lettered', 2.), ('hidden', .2), ('deepdark', .25))
EYES = [(0, .4, 1.5), (.9, -.9, 1.4), (1.0, .8, 1.4), (-.7, .9, 1.4), (-.7, -1.0, 1.4), (.2, 1.5, 1.5), (1.2, 0, 1.6), (0, -1.6, 1.6)]
setup('tunnels', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='steps', extra={'name': 'Atticus’s tunnels', 'thrift': True, 'albq': 76, 'keep_outside': True, 'eyes': EYES})
NOTES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'room3d-art', 'tunnels-notes.json'), encoding='utf-8'))      # the same words as ANOTES in rooms.js (a test compares them)
RISE = Hh - ZS; RAD = (RISE ** 2 + (W / 2) ** 2) / (2 * RISE); ZC = Hh - RAD
def vz(x): return ZC + math.sqrt(RAD * RAD - x * x)                        # the vault's height over x


def rubble(name, w, h, seed, chalk=None, px=330, wet=.55):
    """a wall of old rubble in rough courses: every stone its own size, face and colour, set in sunken dark mortar, damp and slimed at the foot. chalk(draw, scale): what somebody has written on it"""
    g = np.random.default_rng(seed); HH, WW = int(h * px), int(w * px); yy, xx = np.mgrid[0:HH, 0:WW].astype(np.float32); u = xx / px + .012 * V._noise(HH, WW, 60, g) + .004 * V._noise(HH, WW, 16, g); v = (HH - yy) / px + .014 * V._noise(HH, WW, 90, g) + .004 * V._noise(HH, WW, 18, g)
    rows = [-.05]; [rows.append(rows[-1] + q) for q in g.uniform(.13, .27, 40)]; rows = np.array(rows); r = np.clip(np.searchsorted(rows, v) - 1, 0, 38); e = np.minimum(v - rows[r], rows[r + 1] - v); k = np.zeros((HH, WW), np.int32); cx = np.zeros((HH, WW), np.float32)
    for i in range(39):
        m = r == i
        if not m.any(): continue
        cs = [-g.uniform(0, .3)]
        while cs[-1] < w + .4: cs.append(cs[-1] + g.uniform(.16, .5))
        cs = np.array(cs); c = np.clip(np.searchsorted(cs, u[m]) - 1, 0, len(cs) - 2); k[m] = (i * 61 + c) % 997; e[m] = np.minimum(e[m], np.minimum(u[m] - cs[c], cs[c + 1] - u[m])); cx[m] = (u[m] - cs[c]) / (cs[c + 1] - cs[c])
    pal = np.array([(104, 98, 88), (88, 86, 82), (118, 106, 88), (76, 78, 78), (96, 84, 72), (112, 96, 80), (84, 88, 80)], np.float32); t = g.integers(0, 7, 997); val = g.normal(1, .13, 997); tilt = g.normal(0, .16, 997); col = pal[t[k]] * (val[k] * (1 + tilt[k] * (cx - .5)))[..., None]
    det = cv2.imread(V.REAL_DETAIL('plaster'), 0); det = np.tile(det, (HH // det.shape[0] + 1, WW // det.shape[1] + 1))[:HH, :WW].astype(np.float32); det /= det.mean(); col = col * (1 + 1.15 * (det - 1) + .1 * V._noise(HH, WW, 46, g) + .07 * V._noise(HH, WW, 6, g))[..., None]
    n_ = V._noise(HH, WW, 12, g); j = np.clip(1 - (e - .007 - .003 * n_) / .006, 0, 1)[..., None]; lip = np.clip(1 - abs(e - .02) / .012, 0, 1)[..., None]; out = col * (1 + .1 * lip * (1 - j)); out = out * (1 - j) + np.array((38, 34, 29), np.float32) * (1 + .25 * n_)[..., None] * j
    damp = np.clip((.75 - v) / .75 + .3 * V._noise(HH, WW, 120, g), 0, 1) * wet; out = out * (1 - .45 * damp)[..., None] + np.array((20, 32, 16), np.float32) * (damp * np.clip(.5 + .6 * V._noise(HH, WW, 50, g), 0, 1))[..., None]; run = np.clip(V._noise(HH, WW, 30, g)[0:1].repeat(HH, 0) - 1.1, 0, 1) * np.clip((v - .3) / h, 0, 1); out *= (1 - .4 * run)[..., None]
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    if chalk:
        M_ = Image.new('L', im.size, 0); chalk(ImageDraw.Draw(M_), px); a = np.asarray(M_, np.float32) / 255 * np.clip(.95 + .5 * V._noise(HH, WW, 3, g) + .3 * (1 - j[..., 0]) - .55 * j[..., 0], 0, 1); im = Image.fromarray(np.clip(np.asarray(im, np.float32) * (1 - a[..., None]) + np.array((214, 210, 196), np.float32) * a[..., None], 0, 255).astype(np.uint8))
    return PM.put(im, 'rubble-' + name)

def animus(d, s):
    """THE ANIMUS, and the tally under it: on the wall by the steps (the wall's picture is seen from inside, so its left is the room's right)"""
    F = lambda z: GL.FELL('i', z * s); x = 2.5 + .92; X = lambda m: (x + m) * s; Y = lambda z: (2.9 - z) * s
    d.text((X(0), Y(2.08)), 'THE ANIMUS', font=F(.165), fill=255); d.line([(X(0), Y(1.905)), (X(1.02), Y(1.915))], fill=235, width=int(.009 * s))
    for k, w_ in enumerate(('the soul', 'memory', 'the will', 'the name')): z = 1.88 - .102 * k; d.text((X(.04), Y(z)), w_, font=F(.108), fill=150); l = F(.108).getlength(w_) / s; d.line([(X(.02), Y(z - .07)), (X(.07 + l), Y(z - .052))], fill=245, width=int(.008 * s))
    d.text((X(.02), Y(1.47)), 'Is this what remains', font=F(.112), fill=255); d.text((X(.06), Y(1.36)), 'once we’re gone?', font=F(.112), fill=255); rn = random.Random(33); n = 33
    for k in range(n):
        g_, q = divmod(k, 5); gx = .05 + .27 * (g_ % 4); gz = 1.17 - .16 * (g_ // 4)
        if q < 4: a = gx + .038 * q; d.line([(X(a + rn.uniform(-.004, .004)), Y(gz)), (X(a + rn.uniform(-.006, .006)), Y(gz - .105))], fill=215, width=int(.007 * s))
        else: d.line([(X(gx - .02), Y(gz - .085)), (X(gx + .135), Y(gz - .022))], fill=225, width=int(.007 * s))

def note_png(k, words):
    im = Image.new('RGB', (420, 480), ((226, 214, 180), (214, 200, 160), (232, 224, 200))[k % 3]); d = ImageDraw.Draw(im); f = GL.FELL('i', 46 if len(words) < 60 else 38 if len(words) < 90 else 33); rn = random.Random(k); L_, line = [], ''
    for w_ in words.split():
        if f.getlength(line + ' ' + w_) > 350: L_.append(line); line = w_
        else: line = (line + ' ' + w_).strip()
    L_.append(line); hgt = f.size * 1.2; y = 240 - hgt * len(L_) / 2
    for l in L_: d.text((38 + rn.randint(-3, 4), y), l, font=f, fill=(38, 28, 40)); y += hgt
    return PM.put(PM.old(im, k + 3), 'note-%d' % k)


def build():
    s = reset(); T = gen_textures(); HOT.clear(); rnd = random.Random(33); spots = {}; iron = mat('iron', (.06, .057, .055), rough=.5, metal=.35, tex=T['scratch'], scale=3, amt=.3); brass = mat('brass', (.6, .41, .15), rough=.3, metal=.7, tex=T['scratch'], scale=4, amt=.2); steel = mat('steel', (.5, .51, .52), rough=.26, metal=.5); copper = mat('copper', (.52, .22, .11), rough=.26, metal=.75, tex=T['scratch'], scale=3, amt=.3)
    oak = mat('benchoak', (.13, .082, .048), rough=.66, tex=T['wood'], scale=1, amt=.55); oakv = mat('benchoakv', (.12, .075, .044), rough=.66, tex=T['woodv'], scale=1, amt=.55); leather = mat('strapleather', (.15, .075, .036), rough=.55, tex=T['nap'], scale=4, amt=.35, coat=.2); porc = mat('porcelain', (.74, .73, .68), rough=.15, coat=.8); flex = mat('flexcloth', (.1, .06, .035), rough=.95); ebon = mat('ebonwood', (.02, .016, .014), rough=.3, coat=.6)
    stone = mat('dressedstone', (.25, .24, .215), rough=.88, tex=T['plaster'], scale=2.4, amt=.75); clear = GL.glass_m('clearglass', (.62, .68, .66)); cork_ = mat('corkm', (.42, .26, .13), rough=.9); wax = mat('tallow', (.72, .66, .5), rough=.45); dark = mat('deepdark', (.004, .004, .005), rough=1)
    R_ = {k: imgmat('rubble-' + k, rubble(k, 5.0, 2.9, sd, animus if k == 's' else None), rough=.72) for k, sd in (('n', 51), ('s', 52), ('e', 53), ('w', 54))}; fl = imgmat('tunflags', V.flags_png('tunfloor', W, D, 61), rough=.3); vb = imgmat('vaultbrick-tun', V.brickwork('tun', 5.35, D, seed=62, damp=.3, salts=.35, wash=0.), rough=.85); tb = imgmat('rubble-t', rubble('t', 6.0, 2.2, 55), rough=.72)
    # ---- the chamber: four walls of rubble, a segmental vault of brick, wet flags; the mouth of the tunnel and the well of the steps are really open
    def wall(name, m, to3d, uv, openings, want):
        """the wall is cut to the curve of the vault and round its opening in strips"""
        xs = sorted({round(v, 4) for v in np.linspace(-2.5, 2.5, 33)} | {v for o_ in openings for v in o_[:2]}); Q = []
        for a, b in zip(xs, xs[1:]):
            c = (a + b) / 2; top = (lambda x: vz(x)) if name in ('north', 'south') else (lambda x: ZS); z0 = [0., 0.]
            for o_ in openings:
                if o_[0] < c < o_[1]: z0 = [o_[2](a), o_[2](b)]
            Q.append([to3d(a, z0[0]), to3d(b, z0[1]), to3d(b, top(b)), to3d(a, top(a))])
        return V._face(name, Q, m, uv, want)
    zsp = MH - MW; arch = lambda a: zsp + math.sqrt(max(0., MW * MW - min(abs(a), MW) ** 2)); sh = [V._face('floor', [[(LX, BY, 0), (RX, BY, 0), (RX, FY, 0), (LX, FY, 0)]], fl, lambda p: ((p[0] - LX) / W, 1 - (p[1] - BY) / D), lambda c: Vector((0, 0, 1)))]
    arcx = [x for x in np.linspace(-MW, MW, 15)]; sh += [wall('north', R_['n'], lambda a, z: (a, FY, z), lambda p: ((p[0] + 2.5) / 5, p[2] / 2.9), [(float(a), float(b), arch) for a, b in zip(arcx, arcx[1:])], lambda c: Vector((0, -1, 0))), wall('south', R_['s'], lambda a, z: (a, BY, z), lambda p: (1 - (p[0] + 2.5) / 5, p[2] / 2.9), [(-SW, SW, lambda a: 2.3)], lambda c: Vector((0, 1, 0))),
           wall('east', R_['e'], lambda a, z: (RX, a, z), lambda p: ((p[1] + 2.5) / 5, p[2] / 2.9), [], lambda c: Vector((-1, 0, 0))), wall('west', R_['w'], lambda a, z: (LX, a, z), lambda p: ((p[1] + 2.5) / 5, p[2] / 2.9), [], lambda c: Vector((1, 0, 0)))]
    A = np.linspace(-2.5, 2.5, 23); ln = np.concatenate([[0], np.cumsum([math.hypot(b - a, vz(b) - vz(a)) for a, b in zip(A, A[1:])])]); at = lambda p: float(np.interp(p[0], A, ln)); sh.append(V._face('vault', [[(a, y, vz(a)), (b, y, vz(b)), (b, y + 1.25, vz(b)), (a, y + 1.25, vz(a))] for a, b in zip(A, A[1:]) for y in (-2.5, -1.25, 0, 1.25)], vb, lambda p: ((p[1] + 2.5) / 5, at(p) / 5.35), lambda c: Vector((0, 0, ZC)) + Vector((0, c.y, 0)) - c))
    # the tunnel itself: seven yards of it, bending away, then nothing
    pts = [(0, FY), (.02, FY + 1.1), (.14, FY + 2.2), (.42, FY + 3.3), (.95, FY + 4.3), (1.7, FY + 5.2)]; prof = [(-MW, 0), (-MW, .75), (-MW, zsp)] + [(MW * math.cos(a), zsp + MW * math.sin(a)) for a in np.linspace(math.pi, 0, 11)[1:-1]] + [(MW, zsp), (MW, .75), (MW, 0)]; pl = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(prof, prof[1:])])])
    def ring(k): a = pts[max(0, k - 1)]; b = pts[min(len(pts) - 1, k + 1)]; t = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized(); n = Vector((t.y, -t.x, 0)); c = Vector((pts[k][0], pts[k][1], 0)); return [c + n * q[0] + Vector((0, 0, q[1])) for q in prof]
    RG = [ring(k) for k in range(len(pts))]; V_, F_, U_ = [], [], []
    for k in range(len(pts) - 1):
        for j in range(len(prof) - 1): q = [RG[k][j], RG[k + 1][j], RG[k + 1][j + 1], RG[k][j + 1]]; b0 = len(V_); V_ += [tuple(p) for p in q]; F_.append((b0, b0 + 1, b0 + 2, b0 + 3)); U_.append([(k * 1.1 / 6, pl[j] / 4.4), ((k + 1) * 1.1 / 6, pl[j] / 4.4), ((k + 1) * 1.1 / 6, pl[j + 1] / 4.4), (k * 1.1 / 6, pl[j + 1] / 4.4)])
    tn = GL._mesh(V_, F_, tb, (0, 0, 0), False, 'tunnelwall', U_); cz = Vector((.3, FY + 2.5, 1.1))
    if (tn.data.polygons[0].normal).dot(Vector((1, 0, 0))) < 0: tn.data.flip_normals()
    hot('tunnelwalls', tn, V._face('tunnelfloor', [[tuple(RG[k][0]), tuple(RG[k][-1]), tuple(RG[k + 1][-1]), tuple(RG[k + 1][0])] for k in range(len(pts) - 1)], fl, lambda p: ((p[0] + 2) / 5, (p[1] - FY) / 5 % 1), lambda c: Vector((0, 0, 1))), V._face('tunnelend', [[tuple(p) for p in RG[-1]]], dark, lambda p: (0, 0), lambda c: Vector((-1, -1, 0))))
    vs = []; nv = 13
    for k in range(nv): a0, a1 = math.pi * k / nv + .012, math.pi * (k + 1) / nv - .012; am = (a0 + a1) / 2; r0, r1 = MW - .005, MW + .24; vs.append(H.extrude([(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)), (r1 * math.cos(am), r1 * math.sin(am)), (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1)), (r0 * math.cos(am), r0 * math.sin(am))], .2, stone, (0, FY - .02, zsp), 'xz', 'voussoir', .008))
    z = 0; k = 0
    while z < zsp - .04: hh = min((.34, .26, .3)[k % 3], zsp - z); [vs.append(box(((.3 if (k + (q > 0)) % 2 else .2), .2, hh - .01), (q * (MW - .005 + (.3 if (k + (q > 0)) % 2 else .2) / 2), FY - .02, z + hh / 2), stone, .008)) for q in (-1, 1)]; z += hh; k += 1
    hot('tunnelmouth', *vs)
    # ---- the steps up to the laboratory, in their own well
    st = [box((2 * SW, .3, .2), (0, BY - .13 - .27 * k, .1 + .2 * k), stone, .012) for k in range(13)]; sb = imgmat('rubble-st', rubble('st', 4.2, 4.6, 56), rough=.75)
    st += [V._face('stairside%d' % q, [[(q * SW, BY, 0), (q * SW, BY - 4.0, 0), (q * SW, BY - 4.0, 4.5), (q * SW, BY, 4.5)]], sb, lambda p: (-(p[1] - BY) / 4.2, p[2] / 4.6), lambda c, q=q: Vector((-q, 0, 0))) for q in (-1, 1)] + [V._face('stairend', [[(-SW, BY - 3.75, 2.2), (SW, BY - 3.75, 2.2), (SW, BY - 3.75, 4.6), (-SW, BY - 3.75, 4.6)]], dark, lambda p: (0, 0), lambda c: Vector((0, 1, 0))), box((2 * SW + .1, 1.6, .12), (0, BY - .8, 2.36), stone, .01), box((2 * SW + .4, .16, .24), (0, BY - .02, 2.41), stone, .012)]
    gs = glow('glow_stair_lab', (1, .8, .5), (1, .78, .48), .6, rough=.9); g = box((2 * SW - .1, .01, 1.7), (0, BY - 3.72, 3.5), gs, 0); g.visible_shadow = False; st.append(g); hot('stairwell', *st); light('L_stair0', (0, BY - 2.9, 3.6), 130, (1, .78, .5), .2)
    # ---- the furnace: his, and older than the chair he sits in to watch it
    fb = img_wall_mat(V.brickwork('tun-furnace', 1.47, 1.47, seed=71, damp=.05, salts=.1, wash=0.), 1 / 1.47, rough=.9); em = glow('glow_fire_embers', (1, .36, .08), (1, .36, .08), 6.); fx = -1.72; f0 = 1.78
    fu = [box((1.18, FY - f0, 1.5), (fx, (FY + f0) / 2, .75), fb, .012), box((1.26, FY - f0 + .05, .08), (fx, (FY + f0) / 2, 1.53), stone, .012), box((.9, .5, .34), (fx, FY - .25, 1.73), fb, .012), cyl(.125, 1.1, (fx, FY - .3, 2.3), iron, verts=24), PM.torus(.13, .012, (fx, FY - .3, 2.12), iron, seg=26, minor=6)]
    fu += [box((.62, .04, .6), (fx, f0 - .015, .72), iron, .01), box((.02, .004, .02), (fx, f0 - .04, .72), iron, 0)] + [box((.4, .03, .05), (fx, f0 - .04, .72 + q * .2), iron, .004) for q in (-1, 1)]
    em_ = box((.42, .004, .36), (fx, f0 - .0385, .72), em, 0); em_.visible_shadow = False; fu += [em_] + [PM.rod((fx - .18 + .06 * k, f0 - .052, .53), (fx - .18 + .06 * k, f0 - .052, .91), .0085, iron, 7) for k in range(7)] + [PM.rod((fx - .25, f0 - .05, .72 + q * .15), (fx - .25, f0 - .05, .72 + q * .24), .012, iron, 8) for q in (-1, 1)] + [CH.tube([(fx + .25, f0 - .045, .74), (fx + .25, f0 - .1, .74), (fx + .19, f0 - .11, .73)], [.009] * 3, iron, 7, 'latch'), box((.5, .03, .2), (fx, f0 - .012, .22), iron, .006), box((.36, .004, .12), (fx, f0 - .0295, .22), dark, 0), box((.7, .3, .04), (fx, f0 - .17, .02), stone, .008)]
    hot('furnace', *fu); light('L_fire0', (fx, f0 - .22, .74), 52, (1, .42, .14), .12); sc = V.shovel((-1.02, 2.28, 0), (-.13, 0, .1), iron, oakv); hot('furnace', *(sc if isinstance(sc, list) else [sc]))
    # ---- the bricked-up arch
    vx, vr, vs_ = 1.66, .58, 1.42; nb = imgmat('vaultbrick-new', V.brickwork('tun-new', 1.3, 2.1, seed=77, damp=.0, salts=.9, wash=.0, tint=(1.12, 1.05, 1.0)), rough=.92); top = lambda a: vs_ + math.sqrt(max(0., vr * vr - a * a)); xs = [float(a) for a in np.linspace(-vr, vr, 17)]
    va = [V._face('newbricks', [[(vx + a, FY - .03, 0), (vx + b, FY - .03, 0), (vx + b, FY - .03, top(b)), (vx + a, FY - .03, top(a))] for a, b in zip(xs, xs[1:])], nb, lambda p: ((p[0] - vx + .65) / 1.3, p[2] / 2.1), lambda c: Vector((0, -1, 0)))]
    for k in range(13): a0, a1 = math.pi * k / 13 + .012, math.pi * (k + 1) / 13 - .012; va.append(H.extrude([(vr * math.cos(a0), vr * math.sin(a0)), ((vr + .2) * math.cos(a0), (vr + .2) * math.sin(a0)), ((vr + .2) * math.cos(a1), (vr + .2) * math.sin(a1)), (vr * math.cos(a1), vr * math.sin(a1))], .1, stone, (vx, FY - .05, vs_), 'xz', 'voussoir', .006))
    z = 0; k = 0
    while z < vs_ - .04: hh = min((.3, .24, .33)[k % 3], vs_ - z); [va.append(box(((.19 if (k + (q > 0)) % 2 else .14), .1, hh - .01), (vx + q * (vr + (.19 if (k + (q > 0)) % 2 else .14) / 2), FY - .05, z + hh / 2), stone, .006)) for q in (-1, 1)]; z += hh; k += 1
    im = Image.new('RGB', (760, 300), (30, 30, 32)); d_ = ImageDraw.Draw(im); d_.rectangle((12, 12, 747, 287), outline=(190, 184, 166), width=5); d_.text((380, 112), 'VAULT', font=GL.FELL('r', 128), fill=(206, 200, 182), anchor='mm'); d_.text((380, 224), 'not till the thaw', font=GL.FELL('i', 70), fill=(206, 200, 182), anchor='mm'); va += [box((.5, .025, .2), (vx, FY - .045, 1.44), mat('plaqueslate', (.03, .03, .033), rough=.5), .004), plane_img(PM.put(im, 'vaultplaque'), .47, .186, (vx, FY - .0582, 1.44), (math.pi / 2, 0, 0), name='lettered-vault', rough=.5)] + [PM.ico(.009, (vx + a * .225, FY - .06, 1.44 + b * .078), iron, 1, (1, .5, 1)) for a in (-1, 1) for b in (-1, 1)]; hot('vault', *va)
    # ---- the long bench: straps, and what is on it
    bx, bt = RX - .44, .88; bn = [box((.74, 3.3, .075), (bx, 0, bt - .0375), oak, .012), box((.04, 3.1, .15), (bx - .32, 0, bt - .15), oak, .006), box((.6, 3.0, .03), (bx + .02, 0, .2), oak, .006)] + [box((.1, .1, bt - .075), (bx + a * .29, y, (bt - .075) / 2), oakv, .01) for a in (-1, 1) for y in (-1.5, 0, 1.5)]
    for y in (-.35, .32):
        P = CH.smooth([(bx - .36, y, .6), (bx - .395, y, .8), (bx - .385, y, bt + .006), (bx - .1, y + .01, bt + .008), (bx + .12, y - .015, bt + .008)], 5); bn.append(PC._grid('strap', 3, len(P) - 1, lambda u, v, P=P: P[min(len(P) - 1, int(round(v * (len(P) - 1))))] + Vector((0, (u - .5) * .05, 0)), leather, thick=.005, out=(-.3, 0, 1))); e = P[-1]; bn += [PM.torus(.026, .0035, (e.x + .01, e.y, e.z + .003), brass, seg=4, minor=5), PM.rod((e.x - .01, e.y, e.z + .005), (e.x + .034, e.y, e.z + .004), .0024, brass, 5)]
    hot('bench', *bn); G_ = lambda n_, a, b: GL.liquid_m('liq-' + n_, a, b); hot('retorts', *V.retort((bx + .02, -1.28, bt), math.pi / 2 - .15, iron, brass, G_('sulphur', (.55, .42, .05), (.9, .78, .25)), True))
    q = GL.turn([(.004, 0, 1), (.009, .012), (.006, .028), (0, .042, 1)], (bx + .02, -1.28, bt + .078), glow('glow_candle_spirit', (.3, .5, 1), (.35, .55, 1), 3.), 10, 2, 'spiritflame'); q.visible_shadow = False; hot('retorts', q); al = (bx + .1, -.78, bt)
    hot('retorts', GL.turn([(.05, 0, 1), (.085, .02), (.095, .07), (.075, .12), (.04, .14, 1), (.04, .155, 1)], al, copper, 30, 3, 'pot'), GL.turn([(.042, .15, 1), (.06, .18), (.068, .22), (.045, .265), (0, .275, 1)], al, copper, 30, 3, 'head'), CH.tube(CH.smooth([(al[0] - .03, al[1] + .03, bt + .245), (al[0] - .1, al[1] + .08, bt + .25), (al[0] - .17, al[1] + .14, bt + .12), (al[0] - .2, al[1] + .17, bt + .05)], 5), [.02, .012, .006, .005], copper, 10, 'beak'))
    for k, (kd, n_, a, b, word) in enumerate((('tall', 'mercury', (.35, .36, .38), (.6, .62, .64), '☿'), ('round', 'greenone', (.08, .3, .06), (.3, .6, .2), None), ('tall', 'sulphur', (.55, .42, .05), (.9, .78, .25), 'Sulphur'), ('squat', 'salt', (.6, .58, .52), (.85, .82, .76), 'Salt'), ('round', 'goldone', (.6, .36, .05), (.95, .7, .25), None), ('tall', 'thefourth', (.35, .02, .03), (.75, .1, .1), 'IV'))): hot('bottles', *V.phial(kd, (bx + .2 - .03 * (k % 2), -.1 + .1 * k, bt), G_(n_, a, b), cork_, 'Mercury' if word == '☿' else word, math.pi))
    pap = (222, 210, 176); im = Image.new('RGB', (520, 340), pap); d_ = ImageDraw.Draw(im); d_.text((250, 168), 'P.', font=GL.FELL('i', 150), fill=(36, 24, 34), anchor='mm'); d_.line([(190, 250), (330, 244)], fill=(36, 24, 34), width=5); hot('letter', box((.1, .15, .004), (bx - .1, .72, bt + .003), mat('envelope', (.7, .63, .47), rough=.95), .001, rot=(0, 0, .2)), plane_img(PM.put(PM.old(im, 5), 'letterP'), .148, .097, (bx - .1, .72, bt + .0056), (0, 0, .2 - math.pi / 2), name='letterP', rough=.95))
    lp = V.notes_pngs(); hot('letters', *[o for k in range(6) for o in (box((.15, .21, .0035), (bx + .06 + .008 * (k % 3), .98 + .006 * k, bt + .002 + .0042 * k), mat('letterpaper', (.66, .59, .43), rough=.95), 0, rot=(0, 0, .12 * ((k * 5) % 4) - .15)),)], plane_img(lp[1], .148, .207, (bx + .06 + .016, .98 + .03, bt + .0252), (0, 0, .12 * 1 - .15), name='letterT', rough=.95)); hot('letters', *PM.quill((bx - .12, 1.02, bt), 2.2))
    cf = glow('glow_candle_flame', (1, .72, .34), (1, .6, .24), 9.); cx, cy = bx + .0, 1.38; cz_ = [GL.turn([(0, 0, 1), (.055, 0, 1), (.062, .012), (.058, .014), (.02, .008), (.018, .035), (.02, .037, 1)], (cx, cy, bt), iron, 24, 2, 'stick'), GL.turn([(.0165, .03, 1), (.0165, .1), (.0155, .115), (.011, .118), (0, .114, 1)], (cx, cy, bt), wax, 16, 2, 'candle'), PM.torus(.018, .004, (cx + .07, cy, bt + .02), iron, rot=(math.pi / 2, 0, 0), seg=16, minor=5)]; fl_ = GL.turn([(.003, 0, 1), (.0085, .012), (.0065, .028), (0, .045, 1)], (cx, cy, bt + .124), cf, 12, 2, 'flame'); fl_.visible_shadow = False; hot('candle', *cz_, PM.rod((cx, cy, bt + .11), (cx, cy, bt + .126), .0011, ebon, 5), fl_); light('L_candle0', (cx, cy, bt + .145), 12, (1, .62, .28), .012)
    # the rail: lock picks, mostly, and a spoon
    tr = [PM.rod((RX - .05, -1.2, 1.66), (RX - .05, 1.2, 1.66), .009, iron, 9)] + [PM.rod((RX, y, 1.66), (RX - .05, y, 1.66), .007, iron, 7) for y in (-1.15, 0, 1.15)]
    for k in range(13):
        y = -1.02 + .17 * k; z0 = 1.645; tr.append(PM.torus(.0125, .0024, (RX - .05, y, z0), steel, rot=(0, 0, 0) if False else (math.pi / 2, 0, 0), seg=14, minor=5))
        if k == 8: tr += [PM.rod((RX - .05, y, z0 - .012), (RX - .05, y, z0 - .14), .0032, steel, 6), GL.turn([(0, 0, 1), (.016, .003), (.0195, .01, 1), (.018, .011, 1), (.0, .003, 1)], (0, 0, 0), steel, 16, 2, 'spoon')]; PM.aim_z(tr[-1], (RX - .046, y, z0 - .165), (RX - 1, y, z0 - .165)); tr[-1].scale = (1.45, 1, 1); continue
        L_ = .1 + .02 * (k % 4); tr += [PM.rod((RX - .05, y, z0 - .012), (RX - .05, y, z0 - L_), .0024, steel, 6)] + [CH.tube([(RX - .05, y, z0 - L_), (RX - .05, y + .004, z0 - L_ - .03), (RX - .05, y + (.016 if k % 3 == 0 else -.012 if k % 3 == 1 else .004), z0 - L_ - .045)], [.0021] * 3, steel, 5, 'pick')] + ([box((.004, .014, .012), (RX - .05, y + .008, z0 - L_ - .042), steel, .001)] if k % 4 == 2 else [])
    hot('tools', *tr)
    # ---- by the steps: the cane, and the notes he leaves himself
    cn = [CH.tube([(.78, BY + .3, 0), (.765, BY + .17, .45), (.75, BY + .045, .9)], [.0095, .0115, .0125], ebon, 10, 'cane'), cyl(.0115, .03, (.78, BY + .298, .016), brass, verts=12), cyl(.0155, .03, (.75, BY + .047, .9), brass, rot=(.14, 0, 0), verts=14)]; sk = PM.skull((.748, BY + .06, .945), math.pi + .2, .26); hot('cane', *cn, *(sk if isinstance(sk, list) else [sk]))
    for k, w_ in enumerate(NOTES):
        c, r_ = k % 3, k // 3; x = 1.14 + .34 * c + rnd.uniform(-.03, .03); z = 2.04 - .345 * r_ + rnd.uniform(-.025, .025); a = rnd.uniform(-.1, .1); pg = imgmat('note-%d' % k, note_png(k, w_), .95); ca, sa = math.cos(a), math.sin(a)
        def fn(u, v, x=x, z=z, ca=ca, sa=sa, k=k): p, q_ = (.5 - u) * .24, (v - .5) * .275; curl = .03 * max(0, .35 - v) ** 1.5 * (2.2 if k % 2 else 1.2) * (u if k % 3 else 1 - u) * 3; return Vector((x + p * ca - q_ * sa, BY + .006 + curl, z + p * sa + q_ * ca))
        hot('notes', PC._grid('note', 7, 8, fn, pg, out=(0, 1, 0)), PM.ico(.0085, (x - (.12) * sa, BY + .012, z + .12 * ca), mat('pinhead', (.45, .03, .03), rough=.25, coat=.6), 1))
    # ---- his side: the cot with the trunk across its foot, the coat rack, the drip. Nothing stands before the fire door (Marie, 1 Jan: the trunk did)
    canvas = mat('canvas', (.24, .21, .145), rough=.95, tex=T['nap'], scale=4, amt=.45); hot('cot', *V.camp_cot(LX + .46, -1.1, 1.85, .7, mat('ashwood', (.26, .18, .1), rough=.6, tex=T['woodv'], scale=1.6, amt=.4), canvas, iron)); tk = mat('pillowtick', (.6, .56, .47), rough=.95, tex=T['nap'], scale=4, amt=.3); pl_ = V.feather_pillow(LX + .46, -1.82, .47, .5, .3, tk); hot('cot', *(pl_ if isinstance(pl_, list) else [pl_])); wl = PC.cloth('greywool', V.wool_png(), rough=1., sheen=.25); bl = V.blanket(LX + .46, -.95, .7, -1.5, -.22, .47, wl); hot('cot', *(bl if isinstance(bl, list) else [bl]))
    rx, ry = LX + .5, .9; co = [GL.turn([(.02, 0, 1), (.026, .1), (.018, .3), (.022, .9), (.016, 1.5), (.024, 1.72), (.014, 1.8), (.026, 1.86), (0, 1.9, 1)], (rx, ry, 0), ebon, 18, 3, 'pole')] + [CH.tube(CH.smooth([(rx, ry, .22), (rx + .14 * math.cos(a), ry + .14 * math.sin(a), .16), (rx + .25 * math.cos(a), ry + .25 * math.sin(a), .02)], 5), [.016, .014, .016], ebon, 9, 'foot') for a in (.4, 1.97, 3.54, 5.11)] + [CH.tube(CH.smooth([(rx, ry, 1.62), (rx + .1 * math.cos(a), ry + .1 * math.sin(a), 1.68), (rx + .17 * math.cos(a), ry + .17 * math.sin(a), 1.78)], 5), [.01, .009, .008], ebon, 8, 'hook') for a in (0, 2.09, 4.19)]
    wool = mat('coatblack', (.022, .02, .023), rough=.95, sheen=.5, tex=T['nap'], scale=4, amt=.4); red = mat('liningred', (.3, .018, .026), rough=.6, sheen=.3); muf = mat('muffler', (.42, .03, .035), rough=1., sheen=.5, tex=T['nap'], scale=6, amt=.4)
    def coat(u, v):                                                          # the long coat, hung by its loop round the pole: shoulders, then deep folds to the hem, open at the front
        a = (u * 2 - 1) * 2.75; t = v; fl2 = .11 + .05 * min(1, t * 6) + .13 * t; f = 1 + .17 * math.sin(a * 5.5 + 1.2 * t) * min(1, t * 2.2); return Vector((rx + .05 + fl2 * .82 * f * math.cos(a), ry + fl2 * 1.12 * f * math.sin(a), 1.7 - .05 * abs(math.sin(a)) * (1 - t) - 1.3 * t))
    flip = lambda fn, k: (lambda u, v: (lambda p, c: c + (p - c) * k)(fn(u, v), Vector((rx + .05, ry, fn(u, v).z))))
    co += [PC._grid('coat', 64, 26, coat, wool, uv=lambda u, v: (u * 3, v * 3), thick=.007, out=(0, 0, 0)), PC._grid('lining', 64, 26, flip(coat, .955), red, out=(0, 0, 0)), PC._grid('collar', 30, 4, lambda u, v: Vector((rx + .05 + (.085 + .05 * v) * math.cos((u * 2 - 1) * 2.4), ry + (.1 + .055 * v) * math.sin((u * 2 - 1) * 2.4), 1.73 - .085 * v + .02 * math.sin(v * 3))), wool, thick=.008, out=(0, 0, 1))]
    for q in (-1, 1): co.append(CH.tube(CH.smooth([(rx + .05, ry + q * .13, 1.63), (rx + .09, ry + q * .2, 1.45), (rx + .13, ry + q * .22, 1.18), (rx + .15, ry + q * .2, .98)], 6), [.05, .058, .052, .056], wool, 14, 'sleeve'))
    co += [CH.tube(CH.smooth([(rx + .2, ry - .09, .98), (rx + .17, ry - .1, 1.35), (rx + .1, ry - .07, 1.7), (rx - .02, ry, 1.79), (rx + .1, ry + .07, 1.71), (rx + .19, ry + .09, 1.4), (rx + .2, ry + .1, 1.14)], 7), [.03, .032, .026, .024, .026, .032, .03], muf, 10, 'muffler')]
    silkh = mat('hatsilk', (.014, .013, .016), rough=.28, sheen=.4, coat=.5); hz = 1.86; co += [GL.turn([(.0, 0, 1), (.15, .0), (.158, .006), (.15, .013), (.098, .012, 1), (.094, .03), (.09, .1), (.097, .17), (.094, .176, 1), (0, .178, 1)], (rx, ry, hz), silkh, 40, 2, 'tophat'), GL.turn([(.0965, .016, 1), (.0945, .05, 1)], (rx, ry, hz), red, 40, 1, 'hatband')]; co[-2].scale = (1.1, .96, 1); co[-1].scale = (1.1, .96, 1); hot('coat', *co)
    tx, ty = 0., 0.; tl = mat('trunkleather', (.085, .045, .024), rough=.5, tex=T['nap'], scale=3, amt=.4, coat=.3); tk_ = [box((.56, .86, .34), (tx, ty, .2), tl, .015), box((.58, .88, .15), (tx, ty, .455), tl, .03)] + [box((.6, .05, .5), (tx, ty + y, .285), oakv, .006) for y in (-.3, 0, .3)] + [box((.02, .07, .09), (tx + .295, ty + y, .36), brass, .003) for y in (-.16, .16)] + [PM.ico(.02, (tx + a * .285, ty + b * .435, z_), brass, 1) for a in (-1, 1) for b in (-1, 1) for z_ in (.05, .5)] + [CH.tube(CH.smooth([(tx, ty - .44, .3), (tx - .08, ty - .47, .27), (tx - .16, ty - .44, .3)], 4), [.01] * 3, leather, 7, 'handle')]
    im = Image.new('RGB', (420, 160), (150, 112, 48)); d_ = ImageDraw.Draw(im); d_.text((210, 78), 'A. N.', font=GL.FELL('r', 120), fill=(36, 22, 10), anchor='mm'); tk_ = PM.place(tk_, (LX + .5, .22, 0), math.pi / 2); tk_.append(plane_img(PM.put(im, 'trunkAN'), .18, .068, (LX + .5 + .4425, .22, .455), (math.pi / 2, 0, math.pi / 2), name='lettered-trunk', rough=.35)); hot('trunk', *tk_)
    px_, py_ = -1.5, -.2; spots['drip'] = [px_, py_, round(vz(px_) - .05, 3), .006]; pud = mat('puddle', (.016, .018, .016), rough=.03, coat=1.); hot('puddle', H.extrude([((.2 + .05 * math.sin(3 * a + 1) + .03 * math.sin(5 * a)) * math.cos(a), (.17 + .04 * math.sin(2 * a) + .025 * math.sin(7 * a)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 30)[:-1]], .003, pud, (px_, py_, .0016), 'xy', 'puddle', 0)); st_ = mat('limestain', (.5, .47, .4), rough=.6); hot('puddle', GL.turn([(.0, -.06, 1), (.003, -.055), (.006, -.02), (.02, 0, 1)], (px_, py_, vz(px_) + .004), st_, 10, 2, 'stalactite'))
    # ---- his one bulb, and the wire to it
    bg = glow('glow_wall_bulb', (1, .84, .56), (1, .74, .42), 5.); bx_, by_ = .35, .1; hot('bulb', *V.bulb_drop(bx_, by_, vz(bx_) + .002, 2.15, bg, porc, flex, brass)); light('L_wall0', (bx_, by_, 2.19), 115, (1, .76, .47), .03)
    K_ = [(RX, .1, 1.9, (-1, 0, 0)), (RX, .1, 2.08, (-1, 0, 0))]; up = [(x, .1, vz(x) - .001, tuple((Vector((0, 0, ZC)) - Vector((x, 0, vz(x)))).normalized())) for x in (2.2, 1.6, 1.0, .55)]; hot('bulb', *V.knob_line(K_, porc, flex), *V.knob_line(up, porc, flex))
    s['info'] = json.dumps({'spots': spots}); M_ = type('M', (), {'HOT': HOT}); boxes_from_hot(M_, skip=('tunnelwalls', 'tunnelmouth', 'stairwell', 'puddle')); finish(sh, None, bounds=[])


if __name__ == '__main__':
    main(build, __doc__)
