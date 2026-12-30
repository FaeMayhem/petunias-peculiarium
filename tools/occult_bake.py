"""The room behind the library's chained case, in the realistic style (30 Dec 2026, segment 5 of the rebuild), from its picture room's script (tools/room3d_occult.py) through roombake.adopt().

4.6 m square (15 ft 1), 3.2 m high (10 ft 6), south of the library. In the house -y here is NORTH: the back of the chained case, which you came in by, is behind you. +y is south: the altar.
No window. Closed to visitors.

Light, one bake each: `candle` (the two on the altar), `lantern` (a pierced brass lamp in the Cairo taste over the chalk circle; new, because the
pictures were lit by a soft light that wasn't there), `lamp` (a fringed silk shade low over the card table). She keeps the altar's candles lit; the rest wait for whoever comes in.

Made again, because the pictures had stand-ins (tools/props_medium.py): the altar and its cloth, the cup, the book, the censer; Celandine's case (it was a solid block with its things
sealed inside); the back of the case and its chain; the wheel and the chart (both were cut off by their frames); the cards; the chalk. The print is Lévi's own engraving, sharp.

    python3 tools/occult_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import library_bake                        # noqa: before setup() below (it calls setup() for itself)
import room3d_occult as M
import props_medium as PM
import props_glass as GL
import props_china as CH
import props_cosy as PC

W, D, Hh = 4.6, 4.6, 3.2
SOURCES = ('candle', 'lantern', 'lamp')
AX = -.05                                                                # the way back, along the back wall (where the library's chained case stands)
CY = 1.42                                                                # Celandine's case, along the right-hand wall
TX, TY, TH = -W / 2 + .72, .3, .7755                                     # the card table's middle, and its top
STANDS = {'arch': ((AX, -1.7, 1.5), (0, 2.3, 1.25), 62),                 # through the case, looking over the circle at the altar (the first stand)
          'altar': ((0, .85, 1.5), (0, 2.3, 1.2), 62),                   # at the altar
          'case': ((.75, .75, 1.5), (2.3, 1.0, 1.25), 62),               # at Celandine's case
          'cards': ((-.55, .25, 1.45), (-2.3, .0, .85), 64),             # at the card table and the orrery
          'back': ((.35, 1.0, 1.5), (-.15, -2.3, 1.35), 66)}             # from the altar, looking back at the way out
TAPS = {'arch': [AX - .62, AX + .62, -D / 2 - .1, -D / 2 + .16, 0, 2.6], 'lantern': [-.24, .24, -.24, .24, 1.95, 3.1], 'shade': [TX - .27, TX + .27, TY - .27, TY + .27, 1.42, 1.8]}
SOLID = {'round': [[-1.75, -1.3, .45]], 'box': [[-.98, .98, 1.55, 2.3], [1.78, 2.3, -1.95, .28], [1.72, 2.3, .85, 2.0], [-2.3, -1.12, -.2, .8]]}      # the orrery; the altar, the grimoires, Celandine's case, the card table
FINER = (('pic', 2.4), ('chalk', 3.), ('oldtooth', 2.), ('label', 2.5), ('card', 3.), ('page', 2.6), ('wheelpic', 2.4), ('china', 1.6), ('blackmirror', 1.5), ('bookmat', 1.3), ('zodband', 2.), ('notebook', 2.))
setup('occult', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='arch', extra={'name': 'Behind the chained case', 'thrift': True, 'sheets': PM.SHEETS, 'eyes': [(1.55, y, z) for y in (-1.7, -1.2, -.7, -.2) for z in (1.3, 1.65)]})


def first(o): return o.data.materials[0].name if getattr(o.data, 'materials', None) and o.data.materials[0] else ''

def chain(P, m, r=.0042, link=.021):
    """an iron chain along a line"""
    P = CH.smooth(P, 8); L = [0]; [L.append(L[-1] + (b - a).length) for a, b in zip(P, P[1:])]; o = []; n = int(L[-1] / link)
    at = lambda s: next((P[i].lerp(P[i + 1], (s - L[i]) / max(1e-6, L[i + 1] - L[i])) for i in range(len(P) - 1) if L[i + 1] >= s), P[-1])
    for k in range(n): c = at((k + .5) * link); t = (at((k + .9) * link) - at((k + .1) * link)).normalized(); q = PM.torus(link * .42, r, (0, 0, 0), m, seg=12, minor=5, scale=(1.55, 1, 1)); T = t.to_track_quat('X', 'Z').to_matrix().to_4x4(); q.matrix_world = Matrix.Translation(c) @ T @ Matrix.Rotation(math.pi / 2 * (k % 2), 4, 'X') @ Matrix.Diagonal((1.55, 1, 1, 1)); o.append(q)
    return o

def altar_cloth(y0, y1, w, z, drop, m, edge):
    """a black cloth over the altar: flat on top, falling over the front and the ends in folds, a gold edge"""
    o = []; f = lambda s: math.sin(s * 21 + 1.1 * math.sin(s * 5)) * .5 + math.sin(s * 47 + 1) * .22
    def fn(u, v):
        x = (u * 2 - 1) * w / 2; T_ = (y1 - y0) + drop; q = v * T_
        if q < y1 - y0: return Vector((x, y1 - q, z + .003))
        k = q - (y1 - y0); a = min(1, k / .05); return Vector((x * (1 + .008 * k), y0 - .006 - .012 * a - (.018 * f(u * 3) + .012) * min(1, k / .25), z + .003 - k + .012 * a * (1 - a)))
    o.append(PC._grid('altarcloth', 110, 44, fn, m, out=(0, -1, .6)))
    for s in (-1, 1):
        def side(u, v, s=s): y = y1 + (y0 - .02 - y1) * u; k = v * drop * .62; return Vector((s * (w / 2 + .004 + .012 * min(1, k / .05) + (.014 * f(u * 2 + 4) + .01) * min(1, k / .2)), y, z + .003 - k))
        o.append(PC._grid('altarcloth', 40, 20, side, m, out=(s, 0, 0)))
    P = [fn(i / 90, 1) + Vector((0, -.004, .012)) for i in range(91)]; o.append(PC._cord(P, .0065, edge, res=1)); P = [fn(i / 90, .93) + Vector((0, -.004, 0)) for i in range(91)]; o.append(PC._cord(P, .0035, edge, res=1))
    return o


def build():
    look = {'wood': {'col': (.1, .05, .034), 'amt': .45}, 'wall': {'col': (.085, .045, .12)}, 'star': {'emit': None, 'col': (.8, .6, .28), 'metal': .6, 'rough': .35}, 'chalk': {'emit': None}, 'sun': {'emit': None, 'col': (.85, .56, .16), 'metal': 1., 'rough': .22}, 'drumglass': {'alpha': None}, 'floor': {'col': (.14, .078, .042)}}
    M.bookcase = PM.bound_books(); shell, brass = adopt(M, {'back': [(AX - .5, AX + .5, 2.3)]}, dado=.9, rail=2.4, look=look, place=lambda loc, e: None, rose=False)
    B = bpy.data.materials; wood, gilt, wax, black, mah, chalk = (B[k] for k in ('wood', 'gilt', 'wax', 'blackcloth', 'mahog', 'chalk')); RX, LX, FY, BY = W / 2, -W / 2, D / 2, -D / 2; T = gen_textures(); names = {o.name for o in shell}; iron = mat('caseiron', (.03, .028, .027), metal=.7, rough=.5, tex=T['scratch'], scale=3, amt=.3)
    drop(M, keys=('print', 'altar', 'celandine', 'arch', 'zodiac', 'chart'))
    drop(M, lambda o, lo, hi: o.name not in names and (first(o) in ('chalk', 'pic-m', 'flame', 'drumglass') or first(o).startswith(('smoke', 'card', 'crystal', 'cup')) or (first(o) == 'wood' and hi[1] < BY + .3 and hi[2] > 2.5) or (first(o) == 'brass' and lo[1] > TY + .15 and hi[1] < TY + .35 and lo[0] < -1.2) or (first(o) == 'gilt' and hi[1] < BY + .2)))
    # ---- the painted stars were balls: gold leaf, flat on the ceiling
    for o in [o for o in bpy.data.objects if first(o) == 'star']: x, y = o.location.x, o.location.y; bpy.data.objects.remove(o)
    rnd = random.Random(4); st = B['star']; pts = [(rnd.uniform(-2.05, 2.05), rnd.uniform(-2.05, 2.05), rnd.choice((.014, .018, .024, .034))) for _ in range(170)]; V, F = [], []
    for x, y, r in pts: b = len(V); a0 = rnd.uniform(0, 1); n = 10; V += [(x + (r if i % 2 == 0 else r * .42) * math.cos(a0 + i * math.pi / 5), y + (r if i % 2 == 0 else r * .42) * math.sin(a0 + i * math.pi / 5), Hh - .003) for i in range(n)]; F.append(tuple(range(b + n - 1, b - 1, -1)))
    GL._mesh(V, F, st, (0, 0, 0), False, 'stars')
    # ---- the circle on the floor, in chalk
    ring_ = lambda r, n=120: [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)]; P = [(1.02 * math.cos(math.pi / 2 + k * 4 * math.pi / 5), 1.02 * math.sin(math.pi / 2 + k * 4 * math.pi / 5)) for k in range(6)]
    PM.chalk_line(ring_(1.24), .016, chalk, 1); PM.chalk_line(ring_(1.03), .013, chalk, 2); [PM.chalk_line(P[k:k + 2], .015, chalk, 3 + k, z=.0022 + .0002 * k) for k in range(5)]
    for k, ch in enumerate('☉☽☿♀♂♃♄'): a = math.pi / 2 + k * 2 * math.pi / 7; PM.glyph(ch, (1.133 * math.cos(a), 1.133 * math.sin(a), .0022), .2, chalk, a - math.pi / 2)

    # ---- ahead: the altar, under Lévi's print
    M.hot('print', *frame_pic(os.path.join(HERE, '..', 'assets', 'rooms', 'occult-print-big.webp'), .74, .98, (0, FY - .01, 2.0), (math.pi / 2, 0, 0), gilt, border=.075))
    ay0, ay1, az = FY - .66, FY - .03, .95; al = [box((1.7, .62, .04), (0, (ay0 + ay1) / 2, az - .02), wood, .006), box((1.56, .54, .86), (0, (ay0 + ay1) / 2 + .02, .47), wood, .004), box((1.66, .6, .07), (0, (ay0 + ay1) / 2, .035), wood, .01)]
    gold = mat('goldbraid', (.55, .36, .1), rough=.55, sheen=.4); al += altar_cloth(ay0, ay1, 1.7, az, .72, black, gold)
    fl = glow('glow_candle_flame', (1, .7, .3), (1, .6, .2), 3.) if not B.get('glow_candle_flame') else B['glow_candle_flame']
    for k, sx in enumerate((-1, 1)): c, f = PM.candlestick((sx * .66, FY - .36, az + .004), brass, wax, fl, h=.34, c=(.24, .19)[k]); al += c; light('L_candle%d' % k, f, 19, (1, .62, .3), .018)
    al += [PM.chalice((-.28, FY - .38, az + .004), gilt), GL.turn([(0, 0, 1), (.0435, 0, 1), (.0435, .002, 1), (0, .002, 1)], (-.28, FY - .38, az + .004 + .196), mat('liqdark', (.05, .004, .008), rough=.05, coat=1.), 28, 1, 'wine')]
    bk = PM.open_book((0, 0, 0), 0, PM.grimoire_pages(), w=.185, h=.27, cover=(.09, .02, .015), thick=.034); PM.place(bk, (.14, FY - .37, az + .058), 0, (.42, 0, 0)); al += bk + [box((.3, .02, .14), (.14, FY - .27, az + .06), wood, .004, rot=(-.3, 0, 0)), box((.34, .03, .016), (.14, FY - .505, az + .012), wood, .003), box((.34, .22, .008), (.14, FY - .39, az + .048), wood, .003, rot=(.42, 0, 0))]
    al += PM.censer((-.02, FY - .56, az + .005), brass, mat('censerhole', (.01, .008, .008), rough=.9)); M.hot('altar', *al)
    # ---- the right-hand wall: Celandine's case, with its things where you can see them
    cw, cd, ch = 1.04, .44, 2.05; x0 = RX - cd; cc = [box((.02, cw, ch), (RX - .012, CY, ch / 2), wood, 0), box((cd, cw - .002, .1), (RX - cd / 2, CY, .05), wood, .006), box((cd + .06, cw + .08, .07), (RX - cd / 2 - .02, CY, ch + .02), wood, .015), box((cd + .02, cw + .03, .04), (RX - cd / 2 - .008, CY, ch - .035), wood, .01)] + [box((cd, .03, ch - .1), (RX - cd / 2, CY + s * (cw / 2 - .015), ch / 2 + .02), wood, .004) for s in (-1, 1)]
    Z = (.62, 1.06, 1.5); cc += [box((cd - .04, cw - .06, .02), (RX - cd / 2 + .01, CY, z), wood, .003) for z in Z] + [box((cd - .02, cw - .06, .02), (RX - cd / 2, CY, .11), wood, .003)]
    for s in (-1, 1):                                                          # two glazed doors
        yc = CY + s * (cw / 4 - .008); dw = cw / 2 - .034; cc += [box((.03, .045, ch - .22), (x0 - .004, yc + q * (dw / 2 - .0225), ch / 2 + .03), wood, .005) for q in (-1, 1)] + [box((.0295, dw - .088, .05), (x0 - .004, yc, z), wood, .005) for z in (.165, ch - .105)] + [box((.02, dw - .088, .014), (x0 - .004, yc, z), wood, .002) for z in (.64, 1.08, 1.52)]
        cc += [box((.004, dw - .086, ch - .31), (x0 + .006, yc, ch / 2 + .03), GL.glass_m('clearglass-pane', (.62, .68, .66)), 0), PM.ico(.013, (x0 - .032, CY + s * .03, 1.05), brass, 2)]
    xs = RX - .22; tin = mat('tin', (.42, .42, .4), metal=1, rough=.35, tex=T['scratch'], scale=3, amt=.3); lum = mat('luminous', (.5, .62, .42), rough=.6)
    cc += PM.trumpet((xs + .05, CY + .4, 1.585), (xs - .02, CY - .22, 1.592), .017, .082, tin, lum) + PM.crystal_ball((xs - .02, CY - .36, 1.51), brass, .062)[1:] + [GL.turn([(0, 0, 1), (.05, 0, 1), (.052, .006), (.036, .016), (.034, .03, 1), (0, .028, 1)], (xs - .02, CY - .36, 1.51), wood, 26, 2, 'foot')]
    bm_ = mat('blackmirror', (.004, .004, .005), metal=.2, rough=.03, coat=1.); q = [GL.turn([(0, 0, 1), (.122, 0, 1), (.122, .004), (.12, .007, 1), (0, .007, 1)], (0, 0, 0), bm_, 48, 1, 'blackmirror'), GL.turn([(.121, -.006, 1), (.136, -.006, 1), (.14, .003), (.134, .012), (.121, .009, 1)], (0, 0, 0), B['gilt'], 48, 2, 'mirrorrim')]; cc += PM.place(q, (xs + .06, CY + .2, 1.215), 0, (0, -math.pi / 2 + .2, 0)) + [box((.05, .16, .02), (xs + .01, CY + .2, 1.082), wood, .003), PM.rod((xs + .12, CY + .2, 1.09), (xs + .09, CY + .2, 1.24), .006, brass, 8)]
    rn = random.Random(9); cols = ((.2, .12, .05), (.05, .08, .16), (.16, .04, .07), (.09, .1, .07), (.24, .17, .08)); pg = mat('notepaper', (.66, .58, .4), rough=.9)
    for k in range(8): h_ = rn.uniform(.2, .26); y = CY - .42 + k * .043; cc += [box((.17, .034, h_), (xs + .02, y, 1.072 + h_ / 2), mat('notebook%d' % k, cols[k % 5], rough=.65, tex=T['plaster'], scale=8, amt=.3), .003), box((.165, .026, h_ - .012), (xs + .027, y, 1.0745 + h_ / 2), pg, 0)] + [box((.0015, .0345, .005), (xs - .0655, y, 1.072 + h_ * q_), gilt, 0) for q_ in (.2, .8)]
    cc += PM.wax_flowers((xs, CY + .3, .631), wood, .32, .085, 8) + PM.slate((xs - .03, CY - .06, .632), -math.pi / 2, wood, 1.3) + PM.skull((xs, CY - .33, .63), -math.pi / 2 + .3, .92)
    crp = mat('ghostcloth', (.55, .52, .46), rough=.9, sheen=.5, tex=T['nap'], scale=6, amt=.3); cc += [box((.3, .42 - .02 * k, .026), (xs, CY - .24 + .008 * k, .135 + k * .027), crp, .011, rot=(0, 0, .02 * k)) for k in range(5)] + [box((.28, .3, .17), (xs, CY + .28, .206), mat('letterbox', (.05, .03, .05), rough=.5, coat=.3), .006), box((.286, .306, .012), (xs, CY + .28, .262), brass, .002)]
    M.hot('celandine', *cc)
    # ---- behind: the back of the chained case, standing in its opening; the chain comes through and hangs
    bw, bh = 1.0, 2.3; plank = mat('caseback', (.085, .05, .032), rough=.6, tex=T['woodv'], scale=1.1, amt=.55, coat=.15); ar = [box((.1665 - .003, .03, bh - .02), (AX - bw / 2 + (k + .5) * bw / 6, BY - .03, bh / 2), plank, .004) for k in range(6)] + [box((bw - .04, .028, .11), (AX, BY - .003, z), wood, .006) for z in (.3, 1.15, 2.0)] + [aim_box((AX - .4, BY - .002, .38), (AX + .4, BY - .002, 1.07), .09, .024, wood), aim_box((AX - .4, BY - .002, 1.23), (AX + .4, BY - .002, 1.92), .09, .024, wood)]
    for s in (-1, 1): ar.append(box((.13, .1, bh + .13), (AX + s * (bw / 2 + .06), BY + .035, (bh + .13) / 2), wood, .01)); ar.append(box((.17, .12, .2), (AX + s * (bw / 2 + .06), BY + .04, .1), wood, .012))
    ar += [box((bw + .36, .11, .14), (AX, BY + .04, bh + .1), wood, .012), box((bw + .44, .14, .05), (AX, BY + .055, bh + .195), wood, .012)]
    for z in (.3, 2.0): ar += [box((.3, .012, .04), (AX - bw / 2 + .16, BY + .016, z), iron, .003), PM.rod((AX - bw / 2 + .005, BY + .03, z - .045), (AX - bw / 2 + .005, BY + .03, z + .045), .013, iron, 12)] + [PM.ico(.008, (AX - bw / 2 + .07 + .09 * k, BY + .023, z), iron, 1) for k in range(3)]
    hx = AX + .34; ar += [GL.turn([(.016, 0, 1), (.034, .001, 1), (.036, .006), (.03, .01), (.017, .008, 1)], (0, 0, 0), iron, 24, 1, 'eye')]; PM.aim_z(ar[-1], (hx, BY + .012, 1.15), (hx, 0, 1.15)); ar += chain([(hx, BY - .01, 1.15), (hx, BY + .035, 1.14), (hx + .004, BY + .05, 1.05), (hx - .01, BY + .05, .7), (hx - .012, BY + .06, .42)], iron) + [box((.055, .024, .055), (hx - .012, BY + .062, .375), brass, .008), CH.tube(CH.smooth([(hx - .03, BY + .062, .4), (hx - .03, BY + .062, .435), (hx - .012, BY + .062, .453), (hx + .006, BY + .062, .435), (hx + .012, BY + .062, .43)], 4), [.0045] * 3, iron, 8, 'shackle')]
    M.hot('arch', *ar)
    M.hot('zodiac', GL.turn([(0, .0, 1), (.4, 0, 1), (.422, .006), (.426, .02), (.414, .034), (.4, .03), (.394, .022, 1), (0, .022, 1)], (0, 0, 0), gilt, 80, 2, 'wheelframe'), PM.disc_img(PM.wheel_png(), .395, (-1.5, BY + .0225, 1.72), (math.pi / 2, 0, math.pi), 'wheelpic', .75)); PM.aim_z(M.HOT['zodiac'][-2], (-1.5, BY, 1.72), (-1.5, 0, 1.72))
    M.hot('chart', *frame_pic(PM.principles_png(), .64, .925, (1.42, BY + .008, 1.72), (math.pi / 2, 0, math.pi), gilt, border=.055))
    # ---- the card table: seven cards dealt, the rest of the pack, a teacup that has been read, a pendulum on its stand, five runes
    for o in M.HOT['divination']: o.location.x += .1
    fr, bkp = PM.cards_png(); rn = random.Random(2); dv = [plane_img(p, .066, .109, (TX - .1 + .085 * (k % 4) - (.0 if k < 4 else -.042), TY - .02 + (.065 if k < 4 else -.065), TH + .0012 + .0003 * k), (0, 0, -math.pi / 2 * 0 + rn.uniform(-.09, .09)), name='card%d' % k, rough=.65) for k, p in enumerate(fr)]
    dv = PM.place(dv, (0, 0, 0)); T_ = Matrix.Translation((TX, TY, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation((-TX, -TY, 0)); bpy.context.view_layer.update()
    for o in dv: o.matrix_world = T_ @ o.matrix_world                          # dealt to whoever sits with their back to the room
    dv += [box((.066, .109, .022), (TX + .25, TY + .27, TH + .011), mat('packedge', (.62, .55, .42), rough=.8), .002, rot=(0, 0, .3)), plane_img(bkp, .064, .107, (TX + .25, TY + .27, TH + .0223), (0, 0, .3), name='cardback', rough=.6)]
    dv += CH.cup((TX + .24, TY - .26, TH), CH.ware(), 2.2) + [GL.turn([(0, .0, 1), (.036, .0, 1), (.036, .002, 1), (0, .002, 1)], (TX + .24, TY - .26, TH + .0225), mat('tealeaves', (.07, .035, .012), rough=.8, tex=T['plaster'], scale=30, amt=.8), 22, 1, 'leaves')]
    px, py = TX - .26, TY + .26; dv += [GL.turn([(0, 0, 1), (.055, 0, 1), (.058, .006), (.03, .014), (.012, .024), (.008, .04, 1), (0, .04, 1)], (px, py, TH), brass, 28, 3, 'foot'), CH.tube(CH.smooth([(px, py, TH + .03), (px, py, TH + .24), (px + .015, py - .005, TH + .3), (px + .06, py - .02, TH + .325), (px + .1, py - .035, TH + .31), (px + .108, py - .038, TH + .295)], 5), [.0055, .0045, .003], brass, 9, 'arm')]
    x_, y_ = px + .108, py - .038; dv += [CH.tube([(x_, y_, TH + .295), (x_ + .006, y_, TH + .2), (x_ + .013, y_, TH + .1)], [.0009] * 3, mat('silk', (.05, .02, .03), rough=.8), 4, 'thread'), GL.turn([(0, 0, 1), (.013, .032), (.015, .04), (.011, .048), (.003, .052, 1), (0, .052, 1)], (x_ + .013, y_, TH + .05), mat('amethyst', (.11, .03, .17), rough=.05, coat=1.), 6, 1, 'bob')]; [setattr(p, 'use_smooth', False) for p in dv[-1].data.polygons]
    bn = mat('runebone', (.55, .46, .3), rough=.6); rk = mat('runecut', (.1, .015, .012), rough=.8)
    for k in range(5): a = .8 + k * 1.35; x, y = TX - .24 + .05 * math.cos(a) * (1 + .2 * k), TY - .24 + .05 * math.sin(a) * (1 + .2 * k); dv += [box((.024, .032, .008), (x, y, TH + .004), bn, .003, rot=(0, 0, a))] + rune(k, x, y, TH + .0085, a, rk)
    M.hot('divination', *dv)
    silk = glow('glow_lamp_silk', (.24, .03, .035), (.95, .16, .06), .8); so, sg = PM.table_lamp_shade(TX, TY, 1.5, .25, silk, gold, brass, Hh); light('L_lamp0', (TX, TY, 1.56), 62, (1, .7, .42), .05)
    # ---- the lantern over the circle
    ps = [glow('glow_lantern_' + n, c, e, k) for n, c, e, k in (('foot', (.5, .24, .05), (1, .5, .13), 1.1), ('ruby', (.3, .02, .03), (.9, .05, .03), .8), ('amber', (.5, .24, .05), (1, .46, .1), 1.2), ('blue', (.03, .1, .2), (.05, .22, .5), .8), ('mouth', (.5, .3, .1), (1, .58, .2), 1.2))]
    PM.rib_lantern(0, 0, 2.08, brass, ps, Hh); light('L_lantern0', (0, 0, 2.23), 150, (1, .66, .38), .018)
    boxes_from_hot(M, skip=('arch',)); finish(shell, None)

def aim_box(a, b, w, t, m):
    """a plank from a to b on the back wall"""
    a, b = Vector(a), Vector(b); d = b - a; return box((d.length, t, w), tuple((a + b) / 2), m, .005, rot=(0, -math.atan2(d.z, d.x), 0))

def rune(k, x, y, z, a, m):
    """a few cuts in a bit of bone"""
    S = (((0, -.01, 0, .01), (0, .01, .006, .005), (0, .004, .006, -.001)), ((0, -.01, 0, .01), (0, .01, .006, .005), (.006, .005, 0, 0), (0, 0, .006, -.01)), ((0, -.01, 0, .01), (0, .001, .006, .01), (0, .001, -.006, .01)), ((0, .01, .006, .003), (0, .01, -.006, .003), (.006, .003, -.005, -.01), (-.006, .003, .005, -.01)), ((0, -.01, 0, .01), (0, .01, .006, .004), (0, .01, -.006, .004)))[k]; o = []
    for (u0, v0, u1, v1) in S: c = (u0 + u1) / 2, (v0 + v1) / 2; q = math.atan2(v1 - v0, u1 - u0); o.append(box((math.hypot(u1 - u0, v1 - v0), .0018, .0008), (x + c[0] * math.cos(a) - c[1] * math.sin(a), y + c[0] * math.sin(a) + c[1] * math.cos(a), z), m, 0, rot=(0, 0, a + q)))
    return o


if __name__ == '__main__':
    main(build, __doc__)
