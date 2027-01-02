"""The glasshouse in the realistic style (31 Dec 2026, segment 6 of the rebuild, second chat: its DESIGN, by Fable; the full bakes, taps and tests are segment 7's).

Built fresh (the picture room's plants were balls and discs). 16 ft 5 from south to north, 15 ft 1 from the house wall to the west glass; the glass stands on a brick wall
2 ft 6 high, the eaves are 9 ft up, and the roof leans up to 14 ft 5 against the kitchen wing. It sits in the angle of the house, so two of its sides are brick:
    -y  EAST   the kitchen wing's wall, with the kitchen's glazed door                    +y  WEST   glass, and the garden door
    -x  SOUTH  glass, the gable end: the sunny side (heading 180)                         +x  NORTH  the dining room's wall, with the dining room's window looking in
(The plan had glass on the north side too, a foot and a half from the dining room's wall. It is brick now: see the rebuild doc for the plan's new numbers.)

What is in it. South staging, in the sun, the poison bench: feverfew, poppies, foxglove, belladonna, wolfsbane, the cannabis plant. West staging: the mandrake, the pitcher
plants, the sowing tray. The corners: a Kentia palm (south-west), the thing with the tentacle in its stone urn (north-west), a tree fern (north-east), an angel's trumpet
by the slate dipping tank (south-east). North wall: the fern case on its stand, a shelf under the dining room's window with the three potions, the mossy skull, an orchid
and the seed packets; staghorn ferns on boards. East wall: the tank and its tap, the hose, the tool board, the seed cabinet, the kitchen's door, the wheel that winds the
roof lights open, the sack of bone meal. In the middle: two cast-iron columns under the purlin, a passion flower up one of them and along the roof, the paraffin lantern
and two baskets hanging from the purlin, a garden chair and a little table. Hot-water pipes run under the staging.

Light, one bake each: `lamp` (the lantern), `house` (what comes through the kitchen door's glass and the dining room's curtains), `potion` (her three bottles), `sky`
(through both glass walls and the roof). The sun's bounce has the fourth place.

LOOSE: `tentacle`, the one great arm, with its pivot at the soil, so the page can sway it and make it grab.
`spots` in room.json: `tent` (the urn's soil), `tray` (the sowing tray's soil: x0, x1, y0, y1, z), `jar` (where the Works' jar stands), `lantern`, `tap`, `tank`.

    python3 tools/glass_bake.py build | albedo | light <src> <shell|things|loose> | ref | export      (see tools/roombake.py)
    PEC_PIC=day|dusk|night python3 tools/glass_bake.py picture      a Cycles picture with a sky, a sun and a winter garden outside (for showing Marie; not part of the bakes)
"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import props_glasshouse as PG
import props_hearth as H
import props_vault as V
import props_medium as PM
import props_glass as GL
import props_kitchen as K
import house_props2 as HP
from props_glasshouse import Green, arc

W, D, Hh = 5.0, 4.6, 4.4; LX, RX, BY, FY = -W / 2, W / 2, -D / 2, D / 2
KN, EV, TOP = .75, 2.75, 4.4                                             # the brick wall under the glass, the eaves, the top of the roof against the house
SL = (TOP - EV) / D; ANG = math.atan(SL)
def zr(y): return TOP - (y - BY) * SL                                    # the roof's height over y
SOURCES = ('lamp', 'house', 'potion', 'sky')
DX, GW, GH = .25, .9, 2.2                                                # the kitchen's door, along the back (east) wall: where the kitchen has it
WY, WW, WS, WH = -1.0, 1.3, 1.05, 1.6                                    # the dining room's window, along the right (north) wall: where the plan has it
GX, GDW, GDH = -1.0, .9, 2.1                                             # the garden door, along the front (west) wall
PY = .2; CA, CB = -.75, .95                                              # the purlin, and the two columns under it
BT = .82                                                                 # the staging's top
WIN = (0., D, KN, EV - KN)
STANDS = {'door': ((.25, -1.9, 1.55), (-1.1, 1.9, 1.45), 64),           # just inside the kitchen's door, looking across to the garden door and the sunny corner (the first stand)
          'garden': ((-.75, 1.5, 1.52), (1.3, -1.9, 1.45), 68),          # just inside the garden door, looking back at the house
          'south': ((-.75, .15, 1.52), (-2.4, .2, 1.05), 70),            # at the poison bench
          'west': ((.45, .55, 1.52), (.55, 2.3, 1.0), 70),               # at the mandrake and the pitcher plants
          'north': ((.6, -.45, 1.52), (2.5, -.4, 1.3), 70),              # at the dining room's window and the shelf under it
          'urn': ((.45, .2, 1.52), (1.85, 1.6, 1.3), 66),              # at the tentacle
          'tank': ((-.75, -.9, 1.52), (-2.0, -2.2, .95), 70),
          'up': ((.2, -.6, 1.52), (.1, .9, 3.6), 78)}                    # looking up at the roof, the vine and the lantern
TAPS = {'kitchendoor': [DX - GW / 2 - .08, DX + GW / 2 + .08, BY - .06, BY + .14, 0, GH + .1], 'gardendoor': [GX - GDW / 2 - .05, GX + GDW / 2 + .05, FY - .14, FY + .06, 0, GDH + .05],
        'vine': [CA - .1, CA + .14, PY - .1, PY + .34, .35, 2.5], 'diningwindow': [RX - .12, RX + .05, WY - WW / 2, WY + WW / 2, WS, WS + WH]}
SOLID = {'round': [[CA, PY, .13], [CB, PY, .13], [1.95, 1.72, .46], [2.0, -1.8, .36], [-1.95, 1.85, .34], [-1.92, -1.36, .3], [1.5, -.2, .34], [1.15, -.85, .3], [-.72, .5, .2], [1.3, -1.95, .3]],
         'box': [[-2.5, -1.5, -1.05, 1.45], [-.4, 1.4, 1.42, 2.3], [-2.5, -1.56, -2.3, -1.66], [-1.56, -.36, -2.3, -1.74], [1.9, 2.5, .15, 1.05], [2.15, 2.5, -1.8, -.2], [-2.5, -2.2, -2.3, 2.3], [-2.5, -1.5, 2.0, 2.3], [-.5, 2.5, 2.0, 2.3]]}
FINER = (('houseglass', .06), ('label', 2.4), ('packet', 2.2), ('hidden', .2))
EYES = [(0, 0, 1.3), (-1.0, -.8, 1.5), (1.0, .8, 1.5), (-1.2, .9, 1.2), (.8, -1.2, 1.2), (0, .8, 1.7), (-.3, -1.4, 1.6), (1.3, .2, 1.0), (-1.3, .2, 1.0)]
setup('glass', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', win=WIN, extra={'name': 'The glasshouse', 'heading': 180, 'thrift': True, 'sheets': {3: 1.}, 'eyes': EYES})


def skin(name, m, to3d, uv, w, h, holes, want):
    """a wall one skin thick, w by h, with openings (a0, a1, z0, z1) left out of it"""
    xs = sorted({0, w} | {v for q in holes for v in q[:2]}); zs = sorted({0, h} | {v for q in holes for v in q[2:]}); Q = []
    for a0, a1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            c = ((a0 + a1) / 2, (z0 + z1) / 2)
            if not any(q[0] < c[0] < q[1] and q[2] < c[1] < q[3] for q in holes): Q.append([to3d(a0, z0), to3d(a1, z0), to3d(a1, z1), to3d(a0, z1)])
    return V._face(name, Q, m, uv, want)


def build():
    s = reset(); T = gen_textures(); HOT.clear(); rnd = random.Random(1871); M = PG.greens(T); spots = {}
    # ---- what things are made of
    ir = mat('ironpaint', (.022, .048, .034), rough=.42, metal=.15, tex=T['plaster'], scale=3, amt=.3); iron = mat('castiron', (.05, .05, .054), rough=.4, metal=.8, tex=T['plaster'], scale=3, amt=.2); lap = mat('glasslap', (.06, .09, .07), rough=.8)
    pane = GL.glass_m('houseglass-pane', (.2, .27, .24)); teak = mat('staging', (.34, .26, .17), rough=.75, tex=T['wood'], scale=.9, amt=.45); terra = mat('terracotta', (.5, .24, .14), rough=.85, tex=T['plaster'], scale=5, amt=.45)   # the pane is dark, because the page draws glass a fifth solid: a pale pane would lie over the garden like fog
    terra2 = mat('terracotta-old', (.38, .23, .16), rough=.9, tex=T['plaster'], scale=4, amt=.7); soil = M['soil']; stone = mat('sillstone', (.42, .4, .36), rough=.8, tex=T['stone'], scale=2.5, amt=.45); slate = mat('tankslate', (.1, .11, .12), rough=.45, tex=T['plaster'], scale=3, amt=.3)
    water = mat('tankwater', (.012, .03, .022), rough=.03, coat=1.); brass = mat('brass', (.62, .43, .17), rough=.28, metal=.95, tex=T['scratch'], scale=4, amt=.2); zinc = mat('zinc', (.5, .51, .5), rough=.42, metal=.85, tex=T['scratch'], scale=4, amt=.3)
    lead = mat('leadpipe', (.3, .31, .33), rough=.55, metal=.6); oak = mat('cabinetoak', (.24, .14, .07), rough=.45, coat=.35, tex=T['woodv'], scale=1.1, amt=.45); drawer = mat('drawerfront', (.3, .18, .09), rough=.45, coat=.35, tex=T['wood'], scale=1.4, amt=.4)
    card = mat('label-card', (.78, .74, .62), rough=.9); pine = mat('dealwood', (.5, .4, .26), rough=.8, tex=T['wood'], scale=.9, amt=.4); rubber = mat('hoserubber', (.1, .04, .03), rough=.6); steel = mat('toolsteel', (.42, .42, .43), rough=.35, metal=.9, tex=T['scratch'], scale=5, amt=.3)
    green = mat('doorgreen', (.022, .06, .04), rough=.45, coat=.3, tex=T['woodv'], scale=1.2, amt=.3); cream = mat('sashpaint', (.62, .58, .46), rough=.5, coat=.2); china = mat('porcelain', (.86, .86, .82), rough=.2, coat=.6); urnm = mat('urnstone', (.33, .33, .3), rough=.75, tex=T['stone'], scale=3, amt=.5)
    skin_m = mat('tentacleskin', (.15, .045, .11), rough=.22, coat=.8, tex=T['plaster'], scale=5, amt=.6); sucker = mat('tentaclepale', (.62, .42, .46), rough=.3, coat=.6); wire = mat('basketwire', (.07, .08, .07), rough=.5, metal=.6)
    # ---- the room itself: the floor, and the two walls that are the house's
    fl = imgmat('quarryfloor', PG.quarry_png(W, D, grate=(DX - .28 - LX, DX + .28 - LX, .55, 3.75)), rough=.5); eastm = imgmat('housebrick-east', V.brickwork('gh-east', W, Hh, seed=11, damp=.5, salts=.5, wash=.3), rough=.9)
    northm = imgmat('housebrick-north', V.brickwork('gh-north', D, Hh, seed=12, damp=.4, salts=.4, wash=.62), rough=.9)
    shell = [V._face('floor', [[(LX, BY, 0), (RX, BY, 0), (RX, FY, 0), (LX, FY, 0)]], fl, lambda p: ((p[0] - LX) / W, 1 - (p[1] - BY) / D), lambda c: Vector((0, 0, 1))),
             skin('eastwall', eastm, lambda a, z: (LX + a, BY, z), lambda p: ((p[0] - LX) / W, p[2] / Hh), W, Hh, [(DX - GW / 2 - .09 - LX, DX + GW / 2 + .09 - LX, 0, GH + .11)], lambda c: Vector((0, 1, 0))),
             skin('northwall', northm, lambda a, z: (RX, BY + a, z), lambda p: ((p[1] - BY) / D, p[2] / Hh), D, Hh, [(WY - WW / 2 - BY, WY + WW / 2 - BY, WS, WS + WH)], lambda c: Vector((-1, 0, 0)))]
    # ---- the low brick walls the glass stands on, and their stone sills
    knee = img_wall_mat(V.brickwork('gh-knee', 1.47, 1.47, seed=13, damp=.6, salts=.6, wash=.15), 1 / 1.47, .9); knee.name = 'kneebrick'; kw = .24
    hot('walls', box((kw, D, KN), (LX + kw / 2, 0, KN / 2), knee, 0), box((GX - GDW / 2 - .03 - LX - kw, kw, KN), ((LX + kw + GX - GDW / 2 - .03) / 2, FY - kw / 2, KN / 2), knee, 0), box((RX - GX - GDW / 2 - .03, kw, KN), ((RX + GX + GDW / 2 + .03) / 2, FY - kw / 2, KN / 2), knee, 0),
        box((kw + .04, D - .02, .05), (LX + kw / 2 + .02, 0, KN + .025), stone, .008), box((GX - GDW / 2 - .03 - LX - kw, kw + .04, .05), ((LX + kw + GX - GDW / 2 - .03) / 2, FY - kw / 2 - .02, KN + .025), stone, .008), box((RX - GX - GDW / 2 - .03, kw + .04, .05), ((RX + GX + GDW / 2 + .03) / 2, FY - kw / 2 - .02, KN + .025), stone, .008))
    # ---- the iron and the glass
    b = lambda sz, loc, rot=(0, 0, 0): box(sz, loc, ir, 0, rot); fr = []
    for k in range(9): y = BY + k * D / 8; y = min(max(y, BY + .025), FY - .03); fr.append(b((.05, .045, zr(y) - KN - .05), (LX + .025, y, (KN + .05 + zr(y)) / 2)))                # the south gable's bars
    fr += [b((.06, D, .05), (LX + .03, 0, KN + .075)), b((.055, D - .06, .045), (LX + .0275, 0, EV)), b((.06, D / math.cos(ANG), .07), (LX + .03, 0, (TOP + EV) / 2 - .035), (-ANG, 0, 0))]
    wx = [LX + .025, -1.975, GX - GDW / 2 - .03, GX + GDW / 2 + .03, .08, .685, 1.29, 1.895, RX - .025]
    for x in wx: d0 = 0 if abs(abs(x - GX) - GDW / 2 - .03) < .01 else KN + .05; fr.append(b((.06 if d0 == 0 else .045, .05, EV - d0), (x, FY - .025, (EV + d0) / 2)))                # the west wall's
    fr += [b((GX - GDW / 2 - LX, .06, .05), ((LX + GX - GDW / 2) / 2, FY - .03, KN + .075)), b((RX - GX - GDW / 2, .06, .05), ((RX + GX + GDW / 2) / 2, FY - .03, KN + .075)), b((W, .055, .045), (0, FY - .0275, GDH + .03)), b((W, .09, .09), (0, FY - .045, EV + .01))]
    for k in range(11): x = min(max(LX + k * W / 10, LX + .03), RX - .03); fr.append(b((.04, D / math.cos(ANG) - .04, .065), (x, 0, (TOP + EV) / 2 - .04), (-ANG, 0, 0)))                # the rafters
    fr += [b((W, .07, .1), (0, PY, zr(PY) - .12)), b((W, .09, .11), (0, BY + .045, TOP - .075)), b((W, .035, .035), (0, BY + .95, zr(BY + .95) - .05))]
    for z in (1.3, 1.82, 2.3): fr.append(box((.004, D - .06, .007), (LX + .017, 0, z), lap, 0)); fr.append(box((W - .06, .004, .007), (0, FY - .017, z), lap, 0))                                # where one pane laps the next: a line of green
    for k in range(1, 9): y = BY + k * D / 9; fr.append(box((W - .06, .008, .004), (0, y, zr(y) + .006), lap, 0, (-ANG, 0, 0)))
    hot('frame', *fr)
    e = .012; G_ = [[(LX + e, BY, KN), (LX + e, FY, KN), (LX + e, FY, EV), (LX + e, BY, TOP)], [(LX, FY - e, KN), (RX, FY - e, KN), (RX, FY - e, EV), (LX, FY - e, EV)], [(LX, BY, TOP + e), (RX, BY, TOP + e), (RX, FY, EV + e), (LX, FY, EV + e)]]
    hot('panes', *[V._face('pane%d' % k, [q], pane, lambda p: (0, 0), w_) for k, (q, w_) in enumerate(zip(G_, (lambda c: Vector((1, 0, 0)), lambda c: Vector((0, -1, 0)), lambda c: Vector((0, -SL, -1)))))])
    for x in (CA, CB): hot('columns', *PG.column(x, PY, zr(PY) - .17, ir))
    # the garden door: iron, glazed above the lock rail
    gd = [b((GDW, .035, .05), (GX, FY - .03, .03)), b((GDW, .035, .07), (GX, FY - .03, KN + .02)), b((GDW, .035, .05), (GX, FY - .03, GDH - .03)), b((.05, .035, GDH - .04), (GX - GDW / 2 + .03, FY - .03, GDH / 2)), b((.05, .035, GDH - .04), (GX + GDW / 2 - .03, FY - .03, GDH / 2)),
          box((GDW - .1, .012, KN - .06), (GX, FY - .028, KN / 2 + .01), ir, 0), box((GDW - .26, .012, KN - .24), (GX, FY - .04, KN / 2 + .01), ir, .006), b((.022, .03, GDH - KN - .08), (GX, FY - .03, (GDH + KN) / 2)), b((GDW - .1, .03, .022), (GX, FY - .03, 1.42)),
          PM.rod((GX + GDW / 2 - .09, FY - .05, 1.05), (GX + GDW / 2 - .09, FY - .1, 1.05), .009, brass, 8), PM.rod((GX + GDW / 2 - .09, FY - .1, 1.05), (GX + GDW / 2 - .21, FY - .1, 1.05), .008, brass, 8), box((.05, .008, .17), (GX + GDW / 2 - .09, FY - .05, 1.05), brass, .002),
          box((GDW + .1, .3, .03), (GX, FY - .15, .0155), stone, .006)]
    hot('gardendoorleaf', *gd)
    # the wheel that winds the roof lights open: a shaft along the house wall, three arms up to the lights, a rod down to the wheel
    vg = [PM.rod((-1.6, BY + .1, 3.95), (1.6, BY + .1, 3.95), .012, iron, 8)] + [PM.rod((x, BY + .1, 3.95), (x, BY + .62, zr(BY + .62) - .04), .008, iron, 6) for x in (-1.25, 0, 1.25)] + [b((.05, .06, .09), (x, BY + .05, 3.95)) for x in (-1.5, -.5, .5, 1.5)]
    vx = 1.02; vg += [PM.rod((vx, BY + .1, 3.95), (vx, BY + .1, 1.42), .007, iron, 6), box((.11, .07, .16), (vx, BY + .04, 1.36), iron, .006), PM.torus(.1, .009, (vx, BY + .11, 1.36), iron, rot=(math.pi / 2, 0, 0), seg=20, minor=5), cyl(.02, .05, (vx, BY + .1, 1.36), iron, rot=(math.pi / 2, 0, 0), verts=8, bevel=0),
                      PM.rod((vx + .1, BY + .11, 1.36), (vx + .1, BY + .17, 1.36), .009, teak, 6)] + [PM.rod((vx, BY + .11, 1.36), (vx + .1 * math.cos(a), BY + .11, 1.36 + .1 * math.sin(a)), .005, iron, 5) for a in (0, 1.57, 3.14, 4.71)]
    hot('vent', *vg)
    # ---- the house's side: the kitchen's door, the dining room's window
    net = mat('netcurtain', (.66, .6, .46), rough=.95, sheen=.4)
    def gathered(P, w, h, waves, deep=.008):                                 # a little curtain in gathers: P(along, out, up) gives the place (1 Jan 2027: the two lit panes were flat cards)
        nu, nv = waves * 8, 5; me = bpy.data.meshes.new('net'); V_ = []; F_ = []
        for side in (0, -.003):
            for j in range(nv + 1):
                for i in range(nu + 1): u = i / nu; V_.append(P((u - .5) * w, side + deep * (1 + math.sin(u * waves * 2 * math.pi + .5 * math.sin(j * .9))) * (.55 + .45 * j / nv), h * (1 - j / nv)))
        n_ = (nu + 1) * (nv + 1)
        for j in range(nv):
            for i in range(nu): a = j * (nu + 1) + i; F_ += [(a, a + 1, a + nu + 2, a + nu + 1), (n_ + a, n_ + a + nu + 1, n_ + a + nu + 2, n_ + a + 1)]
        ring = [j * (nu + 1) for j in range(nv + 1)] + [nv * (nu + 1) + i for i in range(1, nu + 1)] + [j * (nu + 1) + nu for j in range(nv - 1, -1, -1)] + [i for i in range(nu - 1, 0, -1)]
        for a, b_ in zip(ring, ring[1:] + ring[:1]): F_.append((a, b_, n_ + b_, n_ + a))
        me.from_pydata(V_, [], F_); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('net', me); bpy.context.collection.objects.link(o); me.materials.append(net); return o
    kd = door(BY, 'x', DX, GW, GH, green, green, brass, 'kitchendoor'); HOT.pop('kitchendoor', None); [bpy.data.objects.remove(o) for o in kd[4:8]]; kd = kd[:4] + kd[8:]; kp = glow('glow_house_kitchen', (.5, .36, .16), (1., .66, .3), 1.6, rough=.1); g = box((.66, .012, 1.34), (DX, BY + .082, 1.4), kp, .003); g.visible_shadow = False
    hot('kitchendoorleaf', *kd, g, gathered(lambda a, o, z: (DX + a, BY + .0895 + o, .76 + z), .62, .62, 11, .006), PM.rod((DX - .32, BY + .1, 1.385), (DX + .32, BY + .1, 1.385), .005, brass, 6), *[box((.7, .035, .03), (DX, BY + .1, z), green, .006) for z in (.735, 2.065)], *[box((.64, .026, .018), (DX, BY + .1, z), green, .004) for z in (1.4, 1.73)], *[box((.03, .037, 1.35), (DX + q, BY + .1, 1.4), green, .006) for q in (-.335, .335)], box((.018, .028, 1.3), (DX, BY + .1, 1.4), green, .004)); light('L_house0', (DX, BY + .3, 1.5), 22, (1, .68, .36), .12)
    lace = glow('glow_house_dining', (.56, .5, .38), (1., .74, .42), 1.3, rough=.9); wl = box((.012, WW - .06, WH - .06), (RX + .05, WY, WS + WH / 2), lace, 0); wl.visible_shadow = False
    wn = [wl, box((.16, WW + .16, .07), (RX + .02, WY, WS - .035), stone, .008), box((.13, WW + .2, .16), (RX + .005, WY, WS + WH + .08), stone, .006)] + [box((.07, .05, WH), (RX + .025, WY + sg * (WW / 2 - .025), WS + WH / 2), cream, .004) for sg in (-1, 1)]
    wn += [box((.063, WW - .004, .05), (RX + .025, WY, z), cream, .004) for z in (WS + .025, WS + WH / 2, WS + WH - .025)] + [box((.03, .025, WH - .05), (RX + .02, WY + q, WS + WH / 2), cream, .002) for q in (-WW / 6, WW / 6)]
    wn += [gathered(lambda a, o, z, c=c: (RX + .036 - o, WY + c + a * (1 - .45 * max(0, 1 - z / 1.1) * (1 if z < 1.1 else 0)), WS + .06 + z), .36, WH - .12, 7, .005) for c in (-.43, .43)] + [PM.rod((RX + .03, WY - WW / 2 + .04, WS + WH - .07), (RX + .03, WY + WW / 2 - .04, WS + WH - .07), .006, brass, 6)]
    hot('diningwindowframe', *wn); light('L_house1', (RX - .3, WY, WS + WH * .55), 30, (1, .74, .44), .15)
    # ---- the sky's light: through the south glass, the west glass and the roof
    sky_light((LX - .25, 0, (KN + TOP) / 2 - .3), (0, -math.pi / 2, 0), D, 2.3, 200, 'L_sky0'); sky_light((0, FY + .25, (KN + EV) / 2), (-math.pi / 2, 0, 0), 2.0, W, 185, 'L_sky1'); sky_light((0, 0, (TOP + EV) / 2 + .35), (-ANG, 0, 0), D, W, 650, 'L_sky2')
    # ---- hot-water pipes under the staging, from the boiler in the cellar
    pp = []
    for z in (.14, .32):
        pp += [PM.rod((LX + kw + .09, -1.55, z), (LX + kw + .09, FY - kw - .09, z), .052, iron, 10), PM.rod((LX + kw + .09, FY - kw - .09, z), (GX - GDW / 2 - .12, FY - kw - .09, z), .052, iron, 10), PM.rod((GX + GDW / 2 + .12, FY - kw - .09, z), (RX - .5, FY - kw - .09, z), .052, iron, 10)]
        pp += [cyl(.068, .04, (LX + kw + .09, y, z), iron, rot=(math.pi / 2, 0, 0), verts=10, bevel=0) for y in (-1.5, -.2, 1.0)] + [cyl(.068, .04, (x, FY - kw - .09, z), iron, rot=(0, math.pi / 2, 0), verts=10, bevel=0) for x in (-1.7, -.3, 1.0)]
    pp += [box((.12, .06, .4), (LX + kw + .09, y, .2), iron, 0) for y in (-.9, .6)] + [box((.06, .12, .4), (x, FY - kw - .09, .2), iron, 0) for x in (.4, 1.6)] + [PM.rod((LX + kw + .09, -1.55, .14), (LX + kw + .09, -1.55, 0), .052, iron, 10), PM.torus(.05, .007, (LX + kw + .09, -1.55, .42), brass, seg=12, minor=4), PM.rod((LX + kw + .09, -1.55, .32), (LX + kw + .09, -1.55, .42), .01, brass, 6)]
    hot('pipes', *pp)
    # ---- staging
    hot('benchsouth', *PG.staging(LX + kw + .02, -1.58, -1.0, 1.4, BT, teak, ir, along='y')); hot('benchwest', *PG.staging(-.35, 1.35, 1.48, FY - kw - .01, BT, teak, ir, along='x'))
    def planted(key, at, r, h, fn, m=terra, saucer=False, lab=1):
        Gp = Green(); o = PG.pot(at, r, h, m, soil, saucer=saucer); top = (at[0], at[1], at[2] + h * .93 + (.012 if saucer else 0) + .006); extra = fn(Gp, top) or []
        if lab: PG.labels(Gp, card, top, lab, rnd, r * .8)
        hot(key, *o, *Gp.done(key), *extra); return top
    # ---- south, in the sun: the poison bench
    wy0 = (1.48 + FY - kw) / 2
    sx = LX + kw + .36
    planted('feverfew', (sx, -.8, BT), .11, .19, lambda G, p: PG.feverfew(G, M, p, rnd)); planted('foxglove', (sx - .04, .22, BT), .14, .24, lambda G, p: PG.foxglove(G, M, p, rnd, 3, 0.))
    planted('belladonna', (sx, .68, BT), .13, .22, lambda G, p: PG.belladonna(G, M, p, rnd), terra2); planted('wolfsbane', (sx - .05, 1.12, BT), .12, .21, lambda G, p: PG.wolfsbane(G, M, p, rnd))
    Gp = Green(); bx_ = [box((.34, .62, .13), (sx - .02, -.3, BT + .065), pine, .004), box((.31, .59, .02), (sx - .02, -.3, BT + .125), soil, 0)]; PG.poppies(Gp, M, (sx - .02, -.3, BT + .135), rnd, 7, .2); hot('poppies', *bx_, *Gp.done('poppies'))
    planted('cannabis', (sx + .2, -.72 + 2.0, BT), .12, .2, lambda G, p: PG.cannabis(G, M, p, rnd, .95), terra2)
    planted('aloe', (sx + .22, -.52, BT), .095, .15, lambda G, p: PG.aloe(G, M, p, rnd, 14, .2), saucer=True, lab=0)
    for k, (x, y, r) in enumerate(((sx + .22, .0, .07), (sx + .25, .46, .06), (sx + .23, .9, .075), (sx + .26, -.95, .055), (sx + .25, .22, .05))):
        planted('smallpots', (x, y, BT), r, r * 1.7, (lambda G, p, k=k: PG.fern(G, M, p, 8, .16, rnd, 'fern2' if k % 2 else 'fern3')) if k != 3 else (lambda G, p: PG.rosette(G, M, p, 9, .12, .012, rnd, 'grey', .9, -.9)), terra2 if k % 2 else terra, lab=k % 2)
    for k, y in enumerate((-1.9, -1.45, -.62, -.1, .44, .9, 1.35, 1.75)): planted('sillpots', (LX + kw / 2 + .02, y, KN + .05), .075, .12, lambda G, p, k=k: PG.geranium(G, M, p, rnd, ('poppy', 'fox', 'poppy', 'daisy')[k % 4]), terra if k % 2 else terra2, lab=0)
    for k, x in enumerate((-2.1, .12, .62, 1.12, 1.62, 2.12)): planted('sillpots', (x, FY - kw / 2 - .02, KN + .05), .075, .12, (lambda G, p, k=k: PG.geranium(G, M, p, rnd, ('fox', 'poppy', 'daisy')[k % 3])) if k % 3 else (lambda G, p: PG.fern(G, M, p, 9, .22, rnd, 'fern2', (.8, -1.1))), terra2 if k % 2 else terra, lab=0)
    for k, (x, y, L_) in enumerate(((LX + kw + .34, -.7, .34), (LX + kw + .3, .1, .4), (LX + kw + .36, 1.2, .36), (.55, wy0 + .0, .38), (1.15, wy0 + .02, .3))): planted('shadeferns', (x, y, .312), .1, .15, lambda G, p, L_=L_, k=k: PG.fern(G, M, p, 11, L_, rnd, ('fern', 'fern2', 'fern3')[k % 3], (.7, -1.0)), terra2, lab=0)
    for k, (x, y, r, L_) in enumerate(((-1.42, -.86, .15, .62), (-1.38, 1.5, .14, .55), (-.2, 1.28, .15, .6), (1.52, 1.3, .13, .5), (CB + .12, PY + .32, .13, .5))): planted('aspidistra', (x, y, 0), r, r * 1.5, lambda G, p, L_=L_: PG.aspidistra(G, M, p, rnd, 13, L_), terra if k % 2 else terra2, saucer=True, lab=0)
    for k, (x, y) in enumerate(((-1.4, .5), (-1.36, -.2), (.8, 1.25))): planted('floorferns', (x, y, 0), .13, .2, lambda G, p, k=k: PG.fern(G, M, p, 13, .5, rnd, ('fern', 'fern3', 'fern2')[k], (.85, -.9), .13, 11), terra2, lab=0)
    # ---- west: the mandrake, the pitcher plants, the sowing tray
    wy = (1.48 + FY - kw) / 2
    planted('mandrake', (.0, wy + .02, BT), .16, .2, lambda G, p: PG.mandrake(G, M, p, rnd), terra2); planted('pitchers', (.48, wy + .03, BT), .16, .12, lambda G, p: PG.pitchers(G, M, p, rnd, 8), lab=0)
    tx0, tx1, ty0, ty1 = .78, 1.26, wy - .17, wy + .17; hot('tray', box((tx1 - tx0, ty1 - ty0, .075), ((tx0 + tx1) / 2, wy, BT + .0375), pine, .004), box((tx1 - tx0 - .03, ty1 - ty0 - .03, .012), ((tx0 + tx1) / 2, wy, BT + .072), soil, 0)); spots['tray'] = [tx0 + .03, tx1 - .03, ty0 + .03, ty1 - .03, BT + .078]
    planted('smallpots2', (-.22, wy - .12, BT), .06, .1, lambda G, p: PG.rosette(G, M, p, 10, .1, .011, rnd, 'aloe', 1.0, -.8), lab=0); planted('smallpots3', (.25, wy - .17, BT), .05, .09, lambda G, p: PG.fern(G, M, p, 7, .12, rnd, 'fern2'), terra2, lab=0)
    hot('empties', *PG.empties((-.15, wy, .312), .09, .15, 5, terra2), *PG.empties((.15, wy + .05, .312), .07, .12, 4, terra, .6), *PG.empties((LX + kw + .3, .9, .312), .11, .18, 4, terra2), *PG.empties((LX + kw + .32, .55, .312), .075, .13, 6, terra),
        box((.4, .3, .2), (.95, wy, .412), pine, .004), box((.36, .5, .16), (LX + kw + .33, -.45, .392), pine, .004))
    # ---- the corners
    Gp = Green(); PG.palm(Gp, M, (-1.95, 1.85, .44), 10, 1.95, rnd, lean=-.8, cane=.9, fan=3.4); hot('palm', *PG.tub((-1.95, 1.85, 0), .25, .44, pine, iron), cyl(.225, .012, (-1.95, 1.85, .41), soil, verts=18, bevel=0), *Gp.done('palm'))
    Gp = Green(); PG.tree_fern(Gp, M, (2.0, -1.8, .4), 1.4, 15, 1.2, rnd); PG.fern(Gp, M, (2.05, -1.6, .41), 6, .2, rnd, 'fern2'); hot('treefern', *PG.tub((2.0, -1.8, 0), .28, .42, pine, iron), cyl(.255, .012, (2.0, -1.8, .4), soil, verts=18, bevel=0), *Gp.done('treefern'))
    Gp = Green(); PG.brugmansia(Gp, M, (-1.92, -1.36, .34), rnd, 2.1); hot('trumpets', *PG.pot((-1.92, -1.36, 0), .22, .36, terra2, soil, segs=18), *Gp.done('trumpets'))
    ux, uy = 1.95, 1.72; hot('tentacle', lathe([(.2, 0), (.24, 0), (.24, .05), (.16, .09), (.14, .16), (.3, .42), (.4, .56), (.43, .6), (.43, .64), (.37, .64), (.36, .6)], (ux, uy, 0), urnm, segs=24), cyl(.36, .02, (ux, uy, .6), soil, verts=24, bevel=0)); spots['tent'] = [ux, uy, .61]
    loose('tentacle', PG.tentacle(M, (ux, uy, .6), skin_m, sucker, rnd, 1.3), pivot=(ux, uy, .6))
    # ---- north: the fern case, and the shelf under the dining room's window
    wc, wz = PG.wardian(2.2, .6, oak, brass, GL.glass_m('clearglass-case', (.7, .78, .74)), M['moss']); Gp = Green()
    for k in range(5): PG.fern(Gp, M, (2.2 + rnd.uniform(-.08, .08), .34 + k * .13, wz), 7, .2, rnd, ('fern', 'fern2', 'fern3')[k % 3], (1.15, -.1))
    hot('ferns', *wc, *Gp.done('caseferns'))
    sz_ = WS - .1; sh = [box((.3, 1.62, .03), (RX - .15, WY, sz_), slate, .004)] + [H.extrude([(0, 0), (.26, 0), (.26, -.03), (.03, -.24), (0, -.25)], .025, ir, (RX - .0, y, sz_ - .016), 'xz', 'shelfbracket') for y in (WY - .65, WY + .65)]
    for o in sh[1:]: o.scale.x = -1
    hot('shelf', *sh); zt = sz_ + .015; pt = []
    for k, (c, ec) in enumerate((((.5, .05, .22), (1., .12, .4)), ((.1, .45, .25), (.2, 1., .45)), ((.2, .2, .7), (.3, .35, 1.)))):
        y = WY - .62 + .13 * k; gl = glow('glow_potion_%d' % k, c, ec, 2.2, rough=.15); pt += [GL.turn([(0, 0, 1), (.036, 0, 1), (.04, .02), (.04, .075), (.014, .115), (.013, .15, 1), (.009, .15, 1)], (RX - .17, y, zt), GL.glass_m('clearglass-potion', (.75, .8, .78)), 12, 2, 'potion'), GL.cork(.012, (RX - .17, y, zt + .15), mat('corkm', (.42, .26, .13), rough=.9))]
        q = lathe([(.0, .006), (.031, .006), (.034, .02), (.034, .07), (.0, .071)], (RX - .17, y, zt), gl, segs=12); q.visible_shadow = False; pt.append(q); light('L_potion%d' % k, (RX - .17, y, zt + .06), 1.6, ec, .03)
    hot('potions', *pt)
    Gp = Green(); sk = PM.skull((RX - .16, WY - .08, zt), -1.9, .9)
    for k in range(40): a = rnd.uniform(0, 6.28); r_ = rnd.uniform(0, .05); Gp.bead(M['moss' if k % 3 else 'moss2'], (RX - .16 + r_ * math.cos(a), WY - .08 + r_ * math.sin(a) * 1.2, zt + .175 - r_ * r_ * 14 + rnd.uniform(0, .008)), rnd.uniform(.008, .016), .6)
    for k in range(4): Gp.bead(M['yolk'], (RX - .15 + .02 * k, WY - .1 + .013 * k, zt + .187), .005)
    hot('skull', *sk, *Gp.done('skullmoss'))
    planted('orchid', (RX - .17, WY + .3, zt), .06, .1, lambda G, p: PG.orchid(G, M, p, rnd, math.pi + .3), terra, lab=0)
    names = (('MANDRAKE', 'Mandragora'), ('WOLFSBANE', 'Aconitum'), ('NIGHTSHADE', 'Atropa'), ('FOXGLOVE', 'Digitalis'), ('POPPY', 'Papaver'), ('HENBANE', 'Hyoscyamus'))
    hot('seeds', *[plane_img(PG.packet_png(k, *names[k]), .075, .11, (RX - .13 - .012 * (k % 2), WY + .52 + .045 * k, zt + .002 + .0015 * k), (0, 0, 1.2 + .25 * k), name='packet%d' % k, rough=.9) for k in range(6)])
    Gp = Green(); hot('staghorns', *PG.staghorn(Gp, M, (RX, 1.5, 2.05), (-1, 0, 0), rnd, pine), *PG.staghorn(Gp, M, (RX, .0, 2.75), (-1, 0, 0), rnd, pine), *PG.staghorn(Gp, M, (-1.0, BY, 2.55), (0, 1, 0), rnd, pine), *Gp.done('staghorn'))
    # ---- east, along the house: the tank, its tap, the hose, the tools, the seed cabinet, the bone meal
    hot('tank', *PG.tank(LX + kw + .02, -1.62, BY + .02, -1.72, .6, slate, iron, water, lead)); spots['tank'] = [(LX + kw - 1.6) / 2, (BY - 1.7) / 2, .53]
    tpx = -1.95; hot('tap', PM.rod((tpx, BY, 1.08), (tpx, BY + .1, 1.08), .011, brass, 8), PM.rod((tpx, BY + .1, 1.085), (tpx, BY + .1, 1.0), .011, brass, 8, .009), *K.cross_tap((tpx, BY + .1, 1.09), brass, china, (0, 0, 1), 1.2), PM.rod((tpx, BY + .012, 1.08), (tpx, BY + .012, 3.2), .009, lead, 6)); spots['tap'] = [tpx, BY + .1, 1.0]
    hot('hose', *PG.hose((-2.12, BY, 1.62), (0, 1, 0), rubber, brass))
    hot('can', *PG.can((-1.36, -1.52, 0), .9, zinc, brass))
    cx0, cx1 = -1.5, -.42; hot('cabinet', *PG.seed_cabinet(cx0, cx1, BY, oak, drawer, brass, card)); spots['jar'] = [-.62, BY + .22, .89]
    hot('cabinettop', *PG.empties((-1.34, BY + .2, .89), .06, .1, 5, terra), box((.36, .24, .05), (-1.0, BY + .24, .915), pine, .004), box((.36, .24, .05), (-1.02, BY + .25, .967), pine, .004, (0, 0, .12)), PM.ico(.045, (-1.3, BY + .4, .93), mat('twine', (.5, .4, .22), rough=1), 2, (1, 1, .9), .06, 2))
    tb = [box((.9, .025, .62), (-1.05, BY + .0125, 1.62), pine, .004)]; Gt = Green()
    for x in (-1.38, -1.16): Gt.tube(pine, [(x, BY + .04, 1.45), (x, BY + .04, 1.58)], .014, .012, 7, sheet=False); Gt.tube(steel, [(x, BY + .04, 1.58), (x, BY + .04, 1.65)], .005, None, 5, sheet=False)
    for dx in (-.03, 0, .03): Gt.tube(steel, [(-1.16 + dx * .4, BY + .04, 1.65), (-1.16 + dx, BY + .04, 1.7), (-1.16 + dx, BY + .045, 1.8)], .004, .002, 5, sheet=False)                    # a hand fork
    Gt.blade(steel, [(-1.38, BY + .04, 1.65), (-1.38, BY + .05, 1.72), (-1.38, BY + .045, 1.84)], .036, .003, lambda u: 1 - .45 * u * u, up=Vector((0, 1, 0)))                                  # a trowel
    for sg in (-1, 1): Gt.blade(steel, [(-.93, BY + .04, 1.62), (-.93 + sg * .012, BY + .04, 1.75), (-.93 + sg * .004, BY + .04, 1.86)], .014, .003, lambda u: 1 - .7 * u, up=Vector((0, 1, 0))); Gt.tube(rubber, [(-.93, BY + .04, 1.62), (-.93 + sg * .045, BY + .04, 1.52), (-.93 + sg * .03, BY + .04, 1.42)], .009, None, 6, sheet=False)   # shears
    Gt.tube(pine, [(-.74, BY + .04, 1.86), (-.74, BY + .04, 1.7)], .017, .015, 7, sheet=False); Gt.tube(pine, [(-.74, BY + .04, 1.7), (-.74, BY + .04, 1.55)], .015, .003, 7, sheet=False)       # a dibber
    tb += [PM.ico(.05, (-.72 + .0, BY + .05, 1.42), mat('glove', (.4, .28, .14), rough=.9), 2, (.8, .45, 1.5), .15, 3), box((.012, .03, .012), (-1.38, BY + .04, 1.87), iron, 0), box((.012, .03, .012), (-.93, BY + .04, 1.87), iron, 0)]
    hot('tools', *tb, *Gt.done('tools'))
    sk_ = lean(HP.sack(1.32, BY + .36, 'BONE MEAL', False, face=math.pi), 3200, 'sack'); hess = mat('sackcloth', (.27, .185, .1), rough=1, sheen=.3, tex=T['nap'], scale=14, amt=.5)
    for o in sk_:
        for k, m in enumerate(o.data.materials):
            if m and m.name.startswith('hessian'): o.data.materials[k] = hess
    hot('bonemeal', *sk_)
    # ---- the middle: the vine, the lantern, the baskets, the chair
    pz = zr(PY) - .2; Gp = Green(); o = PG.pot((CA + .04, PY + .3, 0), .17, .28, terra2, soil, segs=18)
    up_ = [(CA + .04, PY + .3, .27)] + [(CA + .06 * math.cos(t * 1.7), PY + .06 * math.sin(t * 1.7) + .24 * max(0, 1 - t / 2.5), .35 + t * (pz - .4) / 11) for t in range(1, 12)]
    PG.vine(Gp, M, up_ + [(x, PY + .05, pz + .03 * math.sin(x * 5)) for x in (CA + .3, 0, .5, CB, 1.5, 2.0, 2.4)], rnd, .06, 6); PG.vine(Gp, M, [(CA, PY, pz)] + [(x, PY - .06, pz + .03 * math.cos(x * 4)) for x in (-1.2, -1.7, -2.2)], rnd, .06, 3, .005)
    for x in (-1.5, -.5, 1.0, 2.0): PG.vine(Gp, M, [(x, PY, pz)] + [(x + .04 * math.sin(k), y, zr(y) - .14) for k, y in enumerate((-.2, -.7, -1.2, -1.7, -2.1))], rnd, .065, 2, .005)
    for x in (-1.0, 1.5): PG.vine(Gp, M, [(x, PY, pz)] + [(x + .03 * math.sin(k), y, pz - .12 * (k + 1) - .05 * k * k) for k, y in enumerate((PY + .03, PY + .05, PY + .04, PY + .06))], rnd, .05, 1, .004)
    PG.vine(Gp, M, [(.2, PY, pz)] + [(.2 + .04 * math.sin(k), y, zr(y) - .13) for k, y in enumerate((.6, 1.1, 1.6, 2.1))], rnd, .065, 1, .005)
    PG.vine(Gp, M, [(RX - .04, 2.2, .1), (RX - .05, 2.0, .9), (RX - .04, 2.15, 1.7), (RX - .05, 1.9, 2.5), (RX - .04, 1.2, 3.0), (RX - .05, .5, 3.4), (RX - .04, -.3, 3.3)], rnd, .06, 0, .008, ('dark', 'deep', 'vine')); hot('vine', *o, *Gp.done('vine'))
    lz = 2.02; lg = glow('glow_lamp_chimney', (.8, .6, .3), (1., .62, .26), 9., rough=.1); hot('lantern', *PG.lantern((.12, PY, lz), ir, brass, lg, pz + .02)); light('L_lamp0', (.12, PY, lz + .15), 62, (1, .66, .34), .03); spots['lantern'] = [.12, PY, lz + .15]
    for k, (x, kind, z) in enumerate(((-1.72, 'fern', 2.42), (1.78, 'ivy', 2.5))): Gp = Green(); hot('basket%d' % k, *PG.basket(Gp, M, (x, PY, z), wire, rnd, .23, .6, kind), PM.rod((x, PY, z + .62), (x, PY, pz + .03), .004, wire, 5), *Gp.done('basket%d' % k))
    hot('chair', *PG.chair((1.15, -.85, 0), 2.2, ir, teak)); tbz = .7; hot('table', *PG.round_table((1.5, -.2, 0), ir, slate, .27, tbz), lathe([(.02, 0), (.022, .004), (.04, .045), (.042, .05), (.036, .05), (.034, .012)], (1.44, -.14, tbz + .008), china, segs=14), cyl(.06, .008, (1.44, -.14, tbz + .011), china, verts=14, bevel=0),
        box((.13, .19, .028), (1.58, -.27, tbz + .022), mat('herbalbook', (.16, .05, .05), rough=.6), .004, (0, 0, .5)), box((.122, .182, .022), (1.58, -.27, tbz + .022), card, 0, (0, 0, .5)))
    hot('thermometer', *PG.thermometer((CB - .04, PY - .01, 1.5), (-1, 0, 0), pine, china, mat('spirit', (.6, .05, .04), rough=.3)))
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for m in o.data.materials: assert m, o.name
    s['info'] = json.dumps({'spots': spots})
    M_ = type('M', (), {'HOT': HOT}); boxes_from_hot(M_, skip=('vine', 'walls', 'frame', 'panes', 'pipes', 'kitchendoorleaf', 'gardendoorleaf', 'diningwindowframe', 'empties', 'benchsouth', 'benchwest', 'columns', 'shelf', 'cabinettop', 'smallpots', 'smallpots2', 'smallpots3')); finish(shell, None)


# ---------------------------------------------------------------------------------------------- a picture for Marie: the real sky and a winter garden behind the glass
def picture():
    """not part of the bakes: the saved scene with a sky, a low winter sun (or dusk, or the moon) and a garden outside, so the test picture shows what the glass is for"""
    s = opened(); mode = os.environ.get('PEC_PIC', 'day'); T = gen_textures(); rnd = random.Random(5)
    sources(s, {'day': ('house', 'potion'), 'dusk': ('house', 'potion', 'lamp'), 'night': ('house', 'potion', 'lamp')}[mode]); show_loose()
    if 'hidden' in bpy.data.objects: bpy.data.objects['hidden'].visible_camera = False
    w = s.world.node_tree; bg = w.nodes['Background']; tc = w.nodes.new('ShaderNodeTexCoord'); sp = w.nodes.new('ShaderNodeSeparateXYZ'); cr = w.nodes.new('ShaderNodeValToRGB'); w.links.new(tc.outputs['Generated'], sp.inputs[0]); w.links.new(sp.outputs['Z'], cr.inputs[0]); w.links.new(cr.outputs[0], bg.inputs[0])
    hz, zen, st, sun_e, sun_c, alt, az = {'day': ((.82, .86, .9), (.3, .48, .82), 1.25, 5.5, (1, .9, .76), 21, 205), 'dusk': ((.95, .5, .28), (.12, .16, .38), .32, .9, (1, .5, .25), 4, 238), 'night': ((.03, .045, .09), (.006, .01, .03), .22, .07, (.6, .72, 1), 38, 160)}[mode]
    cr.color_ramp.elements[0].position = .02; cr.color_ramp.elements[0].color = (*hz, 1); cr.color_ramp.elements[1].position = .55; cr.color_ramp.elements[1].color = (*zen, 1); bg.inputs[1].default_value = st
    sd = bpy.data.lights.new('sun', 'SUN'); sd.energy = sun_e; sd.color = sun_c; sd.angle = math.radians(1.2 if mode != 'night' else .6); so = bpy.data.objects.new('sun', sd); bpy.context.collection.objects.link(so)
    off = math.radians(az - 180); a = math.radians(alt); to_sun = Vector((-math.cos(off) * math.cos(a), math.sin(off) * math.cos(a), math.sin(a))); so.rotation_euler = to_sun.to_track_quat('Z', 'Y').to_euler()          # south is -x, west is +y
    snow = mat('snow', (.8, .82, .86), rough=.6, tex=T['plaster'], scale=.4, amt=.12); brick = img_wall_mat(V.brickwork('gh-out', 1.47, 1.47, seed=21, damp=.3, salts=.3, wash=0.), 1 / 1.47, .9); slate_r = mat('roofslate', (.1, .11, .13), rough=.6); dark = mat('twig', (.05, .04, .035), rough=.9)
    yew = mat('yew', (.02, .05, .03), rough=.8); lit = mat('litwindow', (.8, .5, .2), emit=((1, .6, .25), 3.5 if mode != 'day' else .4)); stonem = mat('pathstone', (.4, .39, .37), rough=.9)
    box((80, 80, .2), (-20, 20, -.25), snow, 0)
    box((W + 3.6, .3, 9.), (LX / 2 - 1.8 + RX / 2, BY - .16, 4.5), brick, 0); box((.3, 6.2, 9.), (RX + .3, BY + 3.1 - .3 - .9, 4.5), brick, 0)                    # the kitchen wing, running on south past the glass; the dining room's end of the house
    box((.3, 2.3, 2.6), (RX + .16, FY - 1.15 + .2, 1.3), brick, 0); box((.5, 2.4, .08), (RX + .16, FY - 1.15 + .2, 2.64), snow, .02)                                # the wall that closes the little court, snow on its coping
    box((4.6, 4.6, 4.4), (.15 + 2.3, 3.4 + 2.3, 2.2), brick, 0); box((4.9, 4.9, .12), (.15 + 2.3, 3.4 + 2.3, 4.46), snow, .03)                                      # the room behind the chained case, across a narrow path
    box((.3, 26, 2.3), (-13, 6, 1.15), brick, 0); box((.55, 26, .1), (-13, 6, 2.35), snow, .03); box((30, .3, 2.3), (2, 17, 1.15), brick, 0); box((30, .55, .1), (2, 17, 2.35), snow, .03)   # the garden's walls
    box((1.1, 9, .04), (GX, FY + 4.6, -.14), stonem, 0)
    Gt = Green()
    def branch(p, d, L, r, depth):
        q = p + d * L; Gt.tube(dark, [p, p.lerp(q, .5) + Vector((rnd.uniform(-.06, .06), rnd.uniform(-.06, .06), 0)) * L, q], r, r * .65, 5, sheet=False)
        if depth:
            for k in range(rnd.choice((2, 3))): a_ = rnd.uniform(0, 6.28); nd = (d + Vector((math.cos(a_), math.sin(a_), rnd.uniform(-.1, .5))) * .6).normalized(); branch(q, nd, L * rnd.uniform(.6, .78), r * .62, depth - 1)
    for (x, y, h_) in ((-7.5, 5.5, 2.4), (-10.5, -.5, 2.0), (-4.5, 11.5, 2.6), (-9.5, 12.5, 2.1)): branch(Vector((x, y, -.15)), Vector((0, 0, 1)), h_, .16, 5)
    Gt.done('trees')
    for k in range(26):
        x, y = rnd.uniform(-12.5, -3.2), rnd.uniform(-3, 16.5)
        if x > -4.2 and y < 3.4: continue
        r_ = rnd.uniform(.35, .9); PM.ico(r_, (x, y, r_ * .55 - .15), yew, 3, (1, 1, .8), .1, k); PM.ico(r_ * .93, (x, y, r_ * .68 - .15), snow, 3, (1, 1, .7), .1, k)
    for k in range(7):                                                       # the backs of the houses beyond the garden wall, their windows lit after dark
        y = -14 + k * 6.2; h_ = rnd.uniform(8, 11); box((6, 6., h_), (-44, y, h_ / 2), brick, 0); box((6.3, 6.2, .25), (-44, y, h_ + .1), slate_r, 0)
        for f in range(3):
            for c in (-1.2, 1.2):
                if rnd.random() < (.55 if mode != 'day' else 0): box((.08, .8, 1.3), (-40.97, y + c, 1.6 + f * 2.7), lit, 0)
    for m in bpy.data.materials:
        if m.name.startswith('glow_') and mode == 'day': m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value *= .3
        if m.name.startswith(('houseglass', 'clearglass-case')):
            nt = m.node_tree; b_ = nt.nodes['Principled BSDF']; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .04; mx = nt.nodes.new('ShaderNodeMixShader')
            lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .2; mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = .8; nt.links.new(lw.outputs['Fresnel'], mul.inputs[0]); nt.links.new(mul.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
            tr.inputs['Color'].default_value = (.93, .97, .95, 1)
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith('L_sky'): o.hide_render = True
    s.cycles.samples = int(os.environ.get('PEC_SAMPLES', 96)); s.cycles.use_denoising = True; s.cycles.max_bounces = 8; s.cycles.transparent_max_bounces = 16; s.view_settings.exposure = float(os.environ.get('PEC_EXP', {'day': .1, 'dusk': 1.6, 'night': 2.5}[mode]))
    s.render.resolution_x, s.render.resolution_y = [int(v) for v in os.environ.get('PEC_PX', '1200x800').split('x')]; st_ = os.environ.get('PEC_STAND', R.FIRST); a_, b_, f = R.STANDS[st_]
    if os.environ.get('PEC_CAM'): a_, b_, f = os.environ['PEC_CAM'].split(';'); a_ = [float(v) for v in a_.split(',')]; b_ = [float(v) for v in b_.split(',')]; f = float(f)
    a_ = Vector(a_); b_ = Vector(b_); s.camera.location = a_; s.camera.rotation_euler = (b_ - a_).to_track_quat('-Z', 'Y').to_euler(); s.camera.data.angle_y = math.radians(f); s.camera.data.clip_end = 400
    s.render.filepath = os.path.join(R.WORK, 'pic-%s-%s%s.png' % (mode, st_, os.environ.get('PEC_TAG', ''))); s.render.image_settings.file_format = 'PNG'; s.render.film_transparent = False; bpy.ops.render.render(write_still=True); print('picture', s.render.filepath)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'picture': picture()
    else: main(build, __doc__)
