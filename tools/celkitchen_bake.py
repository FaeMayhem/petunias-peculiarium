"""Celandine's kitchen, 1871, in the realistic style (30 Dec 2026, segment 5 of the rebuild, seventh chat), from its picture room's script (tools/room3d_celkitchen.py) through roombake.adopt().

15 ft 9 square, 9 ft high. It is the same house before it was Petunia's, so it stands where her kitchen stands on the plan and round the same chimney: the hearth wall (+y) is SOUTH, the door
to the hall and the street (-y) is NORTH, and the window (-x) looks EAST, so it gets the real morning sun (heading 90; step 17 of the recipe, after the bakes). The soapstone sink and its pump
are the ones in Petunia's kitchen (tools/props_sink.py), forty years newer.

Kept from the picture room: the room itself, its beams, where things are and every line of Petunia's. Nearly all the things were stand-ins (balls for herbs, boxes for the settle and the
cupboard, the settle and the table run into each other): they are made again in tools/props_hearth.py. Moved: the settle to the hearth's left, the table along under the window clear of it.
New: a bell over the door with a plaque (it is in her lines for the Lodger's dish), a pantry, its door in the wall with the street door, and the cupboard moved from there to the corner beside the chimney; a loaf at the bread end of the table, a stool, bellows and irons, a tin sconce, muslin curtains.

Light, one bake each: `fire`, `lamp` (whale oil, two small flames), `candle` (a brass stick on the dresser, a tin sconce by the jars), `sky`. The sun's bounce has the fourth place.

    python3 tools/celkitchen_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import room3d_celkitchen as M
import props_hearth as H
import props_sink as S
import props_vault as V
import props_medium as PM
import props_china as CH
import props_glass as GL
import props_cosy as PC
import props_furniture as PF

W, D, Hh = 4.8, 4.8, 2.75; LX, RX, BY, FY = -W / 2, W / 2, -D / 2, D / 2
SOURCES = ('fire', 'lamp', 'candle', 'sky')
WIN = (-.4, .95, .95, 1.15)                                              # along the left wall: middle, width, sill, height
PX, PW, PH = 1.72, .74, 1.95                                             # the pantry's door, in the same wall (Marie, 30 Dec: both kitchens have a pantry)
DX, DW, DH = .3, .95, 2.02                                               # the door, along the back wall
TX, TY, TH = -1.72, -.42, .77                                            # the table's middle, and its top
STANDS = {'door': ((DX, -1.8, 1.5), (-.1, 2.3, 1.02), 64),               # just inside the door, looking at the hearth (the first stand)
          'hearth': ((.12, .55, 1.48), (0, 2.3, .95), 64),               # on the rag rug, at the fire
          'table': ((-.55, -.42, 1.5), (-2.3, -.42, .95), 66),           # at the table, under the window
          'pantry': ((1.1, -.9, 1.5), (1.72, -2.4, 1.1), 62),
          'jars': ((.95, .75, 1.5), (2.4, .55, 1.35), 66),               # the jar wall and the dresser
          'back': ((.1, 1.0, 1.5), (-.28, -2.4, 1.05), 66)}              # from the hearth, looking back at the door and the sink
TAPS = {'door': [DX - .6, DX + .6, BY - .06, BY + .12, 0, 2.2], 'window': [LX - .05, LX + .06, -.95, .15, .95, 2.15], 'curtain0': [LX + .02, LX + .24, -1.22, -.9, .84, 2.4], 'curtain1': [LX + .02, LX + .24, .1, .42, .84, 2.4]}
SOLID = {'round': [[-.44, BY + .14, .12], [1.0, 1.12, .2]],              # the besom, the stool
         'box': [[-1.32, 1.32, 1.28, 2.4], [-2.4, -1.82, .72, 1.96], [-2.4, -1.28, -1.36, .52], [-1.14, -.84, -1.1, .3], [-2.4, -.54, -2.4, -1.76], [1.88, 2.4, -1.36, .34], [1.84, 2.4, -2.08, -1.4], [1.2, 2.4, 1.95, 2.4]]}
FINER = (('label', 2.6), ('page-m', 2.8), ('lodgertag', 3.), ('bellplate', 3.), ('salt', 1.8), ('copper', 1.5), ('scrub', 1.6), ('marbleware', 2.), ('pewter', 1.5), ('board', 1.3), ('herb-', 1.25), ('rootskin', 1.8), ('rootpale', 1.8), ('onionskin', 1.5), ('redonion', 1.5), ('garlicskin', 1.5), ('braid', 1.7), ('basketry', .6), ('birch', .5), ('logbark', 1.3), ('hidden', .2))
DIM = {'logbark': .1, 'deadcoal': .16, 'hearthsoot': .5, 'brownglass': .55, 'greenglass': .65, 'steeped': .4, 'steepedgreen': .5}                 # they lie inside the fire's own light, which bleached them pale (the parlor's logs, 27 Dec)
setup('celkitchen', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, dim=DIM, finer=FINER, first='door', win=WIN, extra={'name': 'Celandine’s kitchen, 1871', 'heading': 90, 'thrift': True, 'albq': 80, 'eyes': [(1.75, .9, 1.4), (1.6, 1.3, 1.2), (1.5, -.4, 1.3), (-.7, .1, 1.3), (-.7, -.9, 1.2), (.1, 1.1, 1.1), (.5, 1.15, 1.3), (-1.2, .75, 1.3), (-1.0, -1.4, 1.2), (-.4, -1.5, .9)]})


def build():
    M.window = lambda *a, **k: None
    G = {'back': [(DX - DW / 2 - .1, DX + DW / 2 + .1, DH + .12), (PX - PW / 2 - .1, PX + PW / 2 + .1, PH + .12)], 'left': [(WIN[0] - WIN[1] / 2, WIN[0] + WIN[1] / 2, WIN[2] + WIN[3])], 'front': [(-H.BX + .02, H.BX - .02, Hh)]}
    shell, _ = adopt(M, G, dado=.95, rail=2.2, place=lambda loc, e: None, rose=False); T = gen_textures(); B = bpy.data.materials; names = {o.name for o in shell}
    for o in [o for o in bpy.data.objects if o.name not in names and o.name not in {q.name for q in shell}]:                                       # everything but the room goes
        bpy.data.objects.remove(o)
    M.HOT.clear(); H.herb_mats(T); rnd = random.Random(1806)
    # ---- the room's own surfaces: limewash, upright boards to the dado, wide pine worn between door, table and hearth, plaster gone brown between the beams
    lime = img_wall_mat(H.limewash_png(), 1 / 2.4, .95); lime.name = 'limewashed'; dado = img_wall_mat(H.boards_png('dado', 2.4, 2.4, [(88, 63, 43), (79, 56, 38), (95, 70, 49), (72, 51, 35)], .17, seed=2, butt=4.), 1 / 2.4, .6); dado.name = 'dadoboards'
    way = lambda x, y: np.clip(1.1 - np.hypot((x - 2.7), (y - .6) * .8) / .8, 0, 1) + np.clip(1.2 - np.hypot((x - 2.4) * .7, y - 3.3) / .75, 0, 1) + np.clip(1 - np.abs(x - 2.65 + (y - 2) * .1) / .5, 0, 1) * .8 + np.clip(1 - np.hypot(x - 1.75, (y - 1.95) * .4) / .45, 0, 1)
    pine = img_floor_mat(H.boards_png('pine', W, D, [(116, 88, 60), (104, 78, 53), (124, 96, 67), (96, 72, 49), (111, 83, 56)], .27, .08, 5, wear=way, roll=True, butt=3.4), 1 / W, .62, .06); pine.name = 'pinefloor'
    ceil = B['ceil']; sw = {'plaster': lime, 'floor': pine}
    for o in shell:
        n = o.data.materials[0].name; o.data.materials[0] = sw.get(n, o.data.materials[0])
        if n == 'oak' and abs(max(o.dimensions.z, 0) - .95) < .01: o.data.materials[0] = dado
    up = H.upright_png(); oak = mat('oldoak', (.17, .1, .055), rough=.5, tex=up, scale=1.1, amt=.6, bump=.25, coat=.12); oakh = mat('oakflat', (.17, .1, .055), rough=.5, tex=T['wood'], scale=1.1, amt=.6, bump=.25, coat=.12); panel = mat('panelwood', (.135, .078, .042), rough=.5, tex=up, scale=1.3, amt=.55, coat=.12); back = mat('rackback', (.1, .06, .035), rough=.6, tex=up, scale=1.2, amt=.5)
    pineb = mat('doorboard', (.2, .115, .06), rough=.6, tex=up, scale=.9, amt=.7, bump=.35); beam = mat('beamoak', (.105, .066, .04), rough=.75, tex=T['wood'], scale=.75, amt=.8, bump=.5); scrub = mat('scrubwood', (.5, .4, .275), rough=.82, tex=up, scale=1.1, amt=.5, bump=.25)
    iron = mat('iron', (.05, .047, .044), rough=.5, metal=.7, tex=T['scratch'], scale=3, amt=.3); copper = mat('copperware', (.62, .27, .13), rough=.24, metal=.95, tex=T['scratch'], scale=3, amt=.2); pewter = mat('pewter', (.4, .4, .385), rough=.36, metal=.9, tex=T['scratch'], scale=3, amt=.2); brass = mat('brass', (.6, .43, .18), rough=.28, metal=.95, tex=T['scratch'], scale=4, amt=.2); tin = mat('tinplate', (.46, .46, .45), rough=.32, metal=.9, tex=T['scratch'], scale=5, amt=.3)
    corkm = mat('corkm', (.42, .26, .13), rough=.9); leather = mat('leather', (.16, .07, .03), rough=.6, tex=T['nap'], scale=5, amt=.4); cloth = mat('muslin', (.62, .57, .46), rough=.95, sheen=.4, tex=T['nap'], scale=7, amt=.35); twine = H.HERBS['twine']; wax = mat('tallow', (.72, .62, .42), rough=.55)
    stone = mat('hearthstone', (.21, .195, .175), rough=.85, tex=T['plaster'], scale=1.6, amt=.6); brickm = mat('brickedge', (.27, .115, .07), rough=.92, tex=T['plaster'], scale=5, amt=.6); terra = mat('terracotta', (.38, .17, .085), rough=.85, tex=T['plaster'], scale=6, amt=.4); soil = mat('soil', (.05, .035, .022), rough=1.)
    # ---- overhead: four joists and the summer beam, squared with an adze, and what hangs from them
    for x in (-1.6, -.5, .6, 1.7):
        o = box((.19, D, .2), (x, 0, Hh - .1), beam, .016); M.hot('beams', o)
    M.hot('beams', box((W, .25, .27), (0, .2, Hh - .235), beam, .02)); zj, zs = Hh - .2, Hh - .37; K = ('lavender', 'yarrow', 'sage', 'rosemary', 'tansy', 'feverfew', 'rue', 'rose')
    spots = [(-1.6, -1.25, 0), (-1.58, -.72, 1), (-1.62, .85, 2), (-.5, -1.35, 4), (-.48, -.75, 0), (-.52, .75, 3), (.6, -.95, 1), (.62, -.42, 5), (.58, .78, 0), (1.7, -1.1, 6), (1.68, -.55, 0), (1.72, .8, 4), (1.7, 1.3, 7)]
    for k, (x, y, q) in enumerate(spots): M.hot('herbs', *H.hang(K[q], (x, y, zj + .004), .27 + .02 * (k % 3), k + 11, .05 + .02 * (k % 2), k * 1.3))
    on = mat('onionskin', (.4, .17, .06), rough=.35, coat=.35, tex=T['woodv'], scale=9, amt=.35); on2 = mat('redonion', (.25, .045, .07), rough=.35, coat=.35, tex=T['woodv'], scale=9, amt=.35); ga = mat('garlicskin', (.62, .57, .48), rough=.6, tex=T['woodv'], scale=9, amt=.25); ap = mat('dryapple', (.47, .28, .12), rough=.85, tex=T['plaster'], scale=9, amt=.4)
    for x, m, n, q in ((-1.0, on, 9, 0), (.05, ga, 9, 1), (1.18, on2, 8, 0)): M.hot('onions', *H.plait((x, .2, zs + .004), n, m, twine, .03 if q else .038, n + int(x * 9), bool(q), .042 if q else .054))
    M.hot('onions', *H.apple_rings((.3, .2, zs + .004), 9, ap))
    # ---- ahead: the hearth
    br, solid, st = H.breast(D, Hh, oakh, stone); shell += br; M.hot('hearth', *st, *H.oven(iron, mat('ovenframe', (.07, .066, .062), rough=.6, metal=.5), brickm)); M.hot('hearth', *H.tools(iron, brass, leather, oak))
    bark = mat('logbark', (.055, .036, .024), rough=1, tex=T['wood'], scale=4, amt=.7, bump=.5); em = glow('glow_fire_embers', (.9, .25, .05), (1, .17, .012), 1.5, 1.); fr, co = H.log_fire(iron, bark, em, mat('deadcoal', (.03, .026, .024), rough=1.)); M.hot('fire', *fr, *co); light('L_fire', (0, 1.98, .5), 135, (1, .5, .2), .09)
    cr, pot = H.crane(iron, copper, mat('stewtop', (.24, .13, .045), rough=.22, coat=.5), oak); M.hot('pot', *cr, *pot); M.hot('kettle', *H.kettle(.56, 1.6, .045, copper, iron, -2.2))
    # along the lintel, drying: yarrow, tansy, feverfew, rue; and the one at the end
    for k, (q, x) in enumerate((('yarrow', -.92), ('tansy', -.7), ('feverfew', -.48), ('rue', -.26), ('yarrow', .26), ('tansy', .48), ('rue', .7), ('night', .95))): M.hot('mantel', *H.hang(q, (x, H.BF - .062, 1.625), .185, 40 + k, .025, k), PM.rod((x, H.BF - .02, 1.62), (x, H.BF - .07, 1.632), .006, oak, 8))
    zm = 1.7705; salt = [PC.cloth('saltglaze%d' % k, H.salt_png(k), rough=.32, sheen=0., bump=.12) for k in range(3)]; slip = mat('albanyslip', (.085, .04, .02), rough=.22, coat=.7, tex=T['plaster'], scale=5, amt=.35); red = mat('redware', (.3, .105, .045), rough=.3, coat=.55, tex=T['plaster'], scale=5, amt=.35); my = H.BF - .125
    M.hot('mantel', *H.crock((-1.1, my, zm), .062, .15, salt[2], 'jar', cloth, twine, 1.2, uv=(0, .15)), *H.crock((-.9, my + .01, zm), .056, .19, slip, 'jug', turn=2.6), *H.crock((.86, my, zm), .058, .13, red, 'pot', turn=.2), *H.crock((1.06, my, zm), .06, .155, salt[1], 'jar', cloth, twine, -.4, uv=(0, .155)))
    M.hot('mantel', box((.24, .13, .15), (-.55, my, zm + .075), oakh, .006), box((.255, .145, .016), (-.55, my, zm + .158), oak, .004, rot=(.0, 0, 0)), box((.255, .02, .1), (-.55, my + .06, zm + .2), oak, .005), PM.ico(.009, (-.55, my - .078, zm + .152), iron, 1))                       # the salt box, by the warm
    M.hot('mantel', *[q for s in (-1, 1) for q in PM.candlestick((s * .3 + .03, my, zm), brass, wax, mat('noflame', (.02, .015, .012)), .2, .09 + .05 * (s > 0))[0][:-1]])
    tn = [cyl(.0135, .23, (.52 + .036 * (k % 3), my - .025 + .05 * (k // 3), zm + .125), tin, verts=12, bevel=0) for k in range(6)] + [box((.135, .115, .014), (.556, my, zm + .01), tin, .003), box((.135, .115, .02), (.556, my, zm + .235), tin, .004)]; M.hot('mantel', *tn)          # a tin candle mould, six at a time
    # ---- left of the fire: the settle, her shawl over its back, the morning's basket
    cush = mat('homespun', (.3, .11, .085), rough=.95, sheen=.5, tex=T['nap'], scale=5, amt=.45); M.hot('settle', *H.settle(LX + .055, .74, 1.94, oak, panel, cush, oakh)); lav = mat('lavenderwool', (.225, .15, .27), rough=1., sheen=.6, tex=T['nap'], scale=6, amt=.45)
    M.hot('settle', *PM.shawl((LX + .055 + .06 + .262, 1.6, .415), -math.pi / 2, lav, mat('lavenderfringe', (.29, .21, .32), rough=1.), w=.5, top=1.05, front=.5, back=.1, depth=.09)); wk = mat('basketry', (.36, .23, .1), rough=.8, tex=T['woodv'], scale=5, amt=.5)
    by = 1.08; M.hot('settle', *H.basket((LX + .31, by, .51), wk, .17, .14, .25))
    for k, (q, a, dx) in enumerate((('sage', 1.2, -.05), ('lavender', 1.5, .02), ('yarrow', 1.75, .075), ('rosemary', 1.05, 0))): b = H.bunch(q, .25, 80 + k); M.hot('settle', *PM.place(b, (LX + .31 + dx, by + .13 - .02 * k, .66 + .012 * k), a - 1.5, (-1.36, 0, 0)))
    st_ = [GL.turn([(0, .4, 1), (.13, .4, 1), (.145, .408), (.148, .425), (.14, .434), (0, .43, 1)], (1.0, 1.12, 0), scrub, 30, 2, 'seat')] + [PM.rod((1.0 + .09 * math.cos(a), 1.12 + .09 * math.sin(a), .405), (1.0 + .16 * math.cos(a), 1.12 + .16 * math.sin(a), 0), .0165, oak, 10, .012) for a in (.4, 2.5, 4.6)]; M.hot('stool', *st_)
    # ---- the rag rug, braided from old dresses
    rg = [cyl(.6, .011, (.02, .72, .0055), mat('rugedge', (.18, .1, .08), rough=1.), verts=72, bevel=.002), PM.disc_img(H.braid_png(), .598, (.02, .72, .0118), (0, 0, 0), 'braid', 1.)]
    for o in rg: o.scale = (1.28, .74, 1)
    M.hot('rug', *rg)
    # ---- right: the dresser and what is food
    o, zs_, sx = H.dresser(RX, -1.34, .32, oak, back, iron, oakh); M.hot('dresser', *o); zt = .8625; dy = lambda q: -1.34 + .1 + q * 1.46
    for q, z, r in ((.05, 0, .115), (.36, 0, .125), (.68, 0, .118), (.2, 1, .11), (.52, 1, .118), (.84, 1, .11)): M.hot('dresser', *H.pewter_plate(dy(q), zs_[z] + .012, sx + .02, r, pewter, .2))
    ck = [(.2, 0, .052, .13, salt[0], 'jar', 1), (.52, 0, .054, .14, red, 'jar', 1), (.84, 0, .05, .13, slip, 'jar', 0), (.96, 0, .036, .1, salt[1], 'jar', 0), (.05, 1, .045, .16, slip, 'jug', 0), (.36, 1, .05, .12, salt[2], 'pot', 0), (.68, 1, .05, .125, red, 'jar', 1), (.96, 1, .042, .15, salt[1], 'jug', 0)]
    for k, (q, z, r, h, m, kind, cv) in enumerate(ck): M.hot('dresser', *H.crock((sx - .005 + (.02 if z else 0), dy(q), zs_[z] + .0115), r, h, m, kind, cloth if cv else None, twine, math.pi / 2 + .5 * (k % 3), uv=(0, h)))
    big = [(.93, .1, .27, salt[0], 'jar'), (.74, .078, .2, slip, 'pot'), (.55, .088, .25, salt[2], 'jug'), (.1, .092, .24, salt[1], 'jar')]
    for q, r, h, m, kind in big: M.hot('dresser', *H.crock((RX - .2, dy(q), zt), r, h, m, kind, cloth if kind == 'jar' and q > .5 else None, twine, math.pi / 2 if kind == 'jar' else 2.2, uv=(0, h)))
    M.hot('dresser', GL.wrap(H.label_hand('DONT', [('DON’T', 92)]), .0925, .115, .07, .1, math.pi, (RX - .2, dy(.1), zt), 'dont')); bw = GL.turn([(0, 0, 1), (.045, 0, 1), (.05, .01), (.1, .06), (.112, .075), (.11, .08, 1), (.096, .062), (.044, .014), (0, .012, 1)], (RX - .22, dy(.36), zt), red, 34, 2, 'bowl'); M.hot('dresser', bw)
    fl = glow('glow_candle_flame', (1, .72, .34), (1, .6, .2), 3.2); cs, at = PM.candlestick((RX - .3, dy(.23), zt), brass, wax, fl, .22, .13); M.hot('candle', *cs); light('L_candle0', at, 19, (1, .66, .34), .02)
    # a tin sconce between the dresser and the jars: a crimped back to throw the light, a cup, a tallow dip
    sy, sz = .5, 1.42; n = 9; pl = [(-.055, 0), (.055, 0)] + [(.07 * math.cos(math.pi * k / 16) * (1 + .05 * (k % 2)), .25 + .07 * math.sin(math.pi * k / 16) * (1 + .05 * (k % 2))) for k in range(17)]; tk = [H.extrude(pl, .004, tin, (RX - .006, sy, sz), 'yz', 'tinback', 0), GL.turn([(0, 0, 1), (.045, 0, 1), (.052, .006), (.054, .018, 1), (.05, .018, 1), (.045, .006), (0, .005, 1)], (RX - .06, sy, sz + .02), tin, 26, 1, 'pan'), box((.05, .03, .004), (RX - .03, sy, sz + .02), tin, 0)]
    c2, at = PM.candlestick((RX - .06, sy, sz + .024), tin, wax, fl, .06, .12); M.hot('candle', *tk, *c2[1:]); light('L_candle1', at, 19, (1, .66, .34), .02)
    # ---- the jar wall: every jar on it is not food
    r = random.Random(1871); j0, j1 = .7, 1.99; dark = mat('steeped', (.05, .02, .006), rough=.12, coat=.5); lt = mat('steepedgreen', (.05, .055, .008), rough=.12, coat=.5); zz = [.99, 1.33, 1.67, 2.01]
    for z in zz: M.hot('jars', box((.182, j1 - j0 - .046, .024), (RX - .094, (j0 + j1) / 2, z), oakh, .004)); M.hot('jars', box((.01, j1 - j0 - .046, .012), (RX - .184, (j0 + j1) / 2, z + .017), oak, .002))
    for y in (j0 + .012, j1 - .012): M.hot('jars', H.extrude([(.095, -.06), (.095, 1.32), (-.095, 1.32), (-.095, .0), (-.02, -.06)], .024, oak, (RX - .098, y, .95), 'xz', 'jarside', .003))
    k = 0
    for i, z in enumerate(zz):
        for j in range(9):
            y = j0 + .085 + j * .14 + r.uniform(-.008, .008); x = RX - .105 + r.uniform(-.018, .014)
            if (j * 5 + i * 4) % 9 in (3, 7): M.hot('jars', *H.herb_jar((x, y, z + .0125), ('cream', 'lav', 'rose', 'green', 'yellow', 'dry', 'sage', 'dark')[(i * 2 + j) % 8], cloth, twine, i * 9 + j))
            else: M.hot('jars', *H.tincture(k, (x, y, z + .0125), corkm, dark, lt, r)); k += 1
    # ---- left: the long table under the window, the bench, the herbs on the sill
    tb = PF.turned_table((TX, TY, 0), math.pi / 2, scrub, 1.86, .82, TH, True, iron); scr2 = mat('scrubflat', (.5, .4, .275), rough=.82, tex=T['woodv'], scale=1.1, amt=.5, bump=.25)
    for q in (1, 2, 7, -2): tb[q].data.materials[0] = scr2                                              # the grain runs along the apron, the drawer and the breadboard ends
    tb[0].data.materials.append(scr2)
    for q in tb[0].data.polygons: q.material_index = int(abs(q.normal.z) < .5)
    M.hot('table', *tb); z = TH + .001; ob = mat('choppingboard', (.32, .2, .1), rough=.75, tex=T['wood'], scale=1.6, amt=.5); steel = mat('steel', (.42, .42, .42), metal=1, rough=.3)
    # the bread end
    crust = mat('crust', (.27, .125, .04), rough=.8, tex=T['plaster'], scale=7, amt=.6); crumb = mat('crumb', (.52, .39, .22), rough=.95, tex=T['plaster'], scale=12, amt=.4); lf = GL.turn([(0, 0, 1), (.085, 0), (.118, .022), (.112, .06), (.07, .092), (0, .102, 1)], (0, 0, 0), crust, 34, 3, 'loaf'); lf.data.materials.append(crumb); bm = bmesh.new(); bm.from_mesh(lf.data)
    g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(.045, 0, 0), plane_no=(1, .12, 0), clear_outer=True); f = bmesh.ops.edgeloop_fill(bm, edges=[e for e in g['geom_cut'] if isinstance(e, bmesh.types.BMEdge)], mat_nr=1); bmesh.ops.triangulate(bm, faces=f['faces']); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(lf.data); bm.free(); PM.place([lf], (TX + .06, TY - .62, z + .022), .2)
    sl = GL.turn([(0, 0, 1), (.1, 0, 1), (.104, .007), (.1, .014, 1), (0, .014, 1)], (0, 0, 0), crumb, 28, 1, 'slice'); sl.scale = (.55, 1, 1); PM.place([sl], (TX + .2, TY - .64, z + .024), .25)
    M.hot('bread', box((.34, .27, .02), (TX + .1, TY - .62, z + .0105), ob, .006, rot=(0, 0, .12)), lf, sl, box((.02, .15, .003), (TX + .3, TY - .6, z + .024), steel, 0, rot=(0, 0, .5)), box((.022, .1, .016), (TX + .3 + .058, TY - .6 - .107, z + .027), oak, .005, rot=(0, 0, .5)), *H.crock((TX - .24, TY - .66, z), .048, .11, slip, 'pot', turn=.6))
    # the receipt book; the lamp: whale oil, a glass font on a pewter foot, two small flames
    rp = H.receipt_pages(); M.hot('receipts', *PM.open_book((TX + .13, TY - .2, z), math.pi / 2 + .1, rp, .165, .22, (.17, .085, .04), .024))
    lx, ly = TX - .2, TY - .14; gl = GL.glass_m('clearglass-pane', (.62, .68, .66)); FO = [(.012, .1, 1), (.03, .104), (.058, .13), (.062, .165), (.045, .196), (.02, .208, 1)]; lp = [GL.turn([(0, 0, 1), (.062, 0, 1), (.066, .006), (.052, .016), (.024, .026), (.014, .045), (.021, .06), (.013, .074), (.02, .094), (.024, .104, 1), (0, .104, 1)], (lx, ly, z), pewter, 34, 3, 'foot'), GL.turn(FO, (lx, ly, z), gl, 30, 3, 'font'), GL.drink(FO, .168, (lx, ly, z), GL.liquid_m('liq-whaleoil', (.42, .27, .07), (.6, .45, .16)), base=.106, segs=22), GL.turn([(.022, .204, 1), (.024, .208), (.023, .216, 1), (.008, .22, 1), (0, .22, 1)], (lx, ly, z), pewter, 22, 1, 'collar')]
    lf_ = glow('glow_lamp_flame', (1, .72, .34), (1, .62, .24), 3.6)
    for s in (-1, 1): p, q = (lx + .003 * s, ly + s * .006, z + .216), (lx + .005 * s, ly + s * .015, z + .262); lp.append(PM.rod(p, q, .0042, pewter, 9)); f = GL.turn([(.002, 0, 1), (.0068, .008), (.007, .018), (.0036, .036), (0, .05, 1)], (q[0], q[1], q[2] + .002), lf_, 14, 3, 'flame'); f.visible_shadow = False; lp.append(f)
    M.hot('lamp', *lp); light('L_lamp0', (lx, ly, z + .29), 32, (1, .7, .38), .025)
    # the herb end: the mortar, roots with the earth on them, rosehips
    mb = mat('marbleware', (.6, .575, .53), rough=.32, coat=.25, tex=T['marble'], scale=4, amt=.35); mx, my_ = TX - .16, TY + .16; M.hot('mortar', GL.turn([(0, 0, 1), (.056, 0, 1), (.06, .008), (.05, .022), (.062, .04), (.083, .085), (.09, .108), (.091, .116, 1), (.073, .116, 1), (.064, .08), (.036, .045), (0, .038, 1)], (mx, my_, z), mb, 40, 3, 'mortar'), *PM.place([GL.turn([(0, 0, 1), (.016, .002), (.021, .018), (.014, .045), (.0115, .1), (.0155, .13), (.013, .15), (0, .156, 1)], (0, 0, 0), mb, 20, 3, 'pestle')], (mx - .015, my_ - .02, z + .046), .8, (.42, 0, 0)))
    pu = H.Leaves()
    for k in range(26): a, q = r.uniform(0, 6.28), .04 * math.sqrt(r.random()); pu.leaf((mx + q * math.cos(a), my_ + q * math.sin(a), z + .052), (r.uniform(-1, 1), r.uniform(-1, 1), .2), .016, .005)
    M.hot('mortar', *pu.done(H.HERBS['green'], 'ground')); root = mat('rootskin', (.2, .125, .065), rough=.95, tex=T['plaster'], scale=9, amt=.75, bump=.6); rootp = mat('rootpale', (.4, .29, .165), rough=.9, tex=T['plaster'], scale=9, amt=.6, bump=.5); rx, ry = TX + .18, TY + .22; zb = z + .0215; ro = [box((.3, .4, .02), (rx, ry, z + .0105), ob, .006)]
    for k, (x, y, a, l, q) in enumerate(((-.08, .02, 1.5, .3, .0135), (-.045, -.03, 1.68, .27, .012), (-.012, .03, 1.42, .29, .0125))):                     # burdock: long and straight, tapering
        d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((rx + x, ry + y, zb + q)); ro.append(CH.tube([tuple(p + d * l * (t - .5) + Vector((.004 * math.sin(t * 9 + k), 0, -q * .62 * t))) for t in np.linspace(0, 1, 12)], [q, q * .95, q * .6, q * .2], root, 10, 'burdock'))
    for k, (P, q) in enumerate((([(.055, .15, .016), (.06, .1, .021), (.055, .04, .02)], (.013, .021, .017)), ([(.056, .05, .019), (.034, .0, .014), (.036, -.05, .008)], (.014, .011, .004)), ([(.058, .05, .019), (.082, .005, .013), (.078, -.055, .008)], (.014, .0115, .004)), ([(.06, .11, .02), (.092, .09, .014), (.112, .055, .007)], (.0095, .007, .003)), ([(.058, .112, .02), (.03, .1, .014), (.016, .07, .007)], (.009, .007, .003)))): ro.append(CH.tube(CH.smooth([(rx + a, ry + b, zb + c) for a, b, c in P], 5), list(q), rootp, 10, 'mandrake'))   # mandrake: it has arms and legs
    for o in ro[1:]:
        for v in o.data.vertices: v.co += v.normal * .0032 * PM.noise.noise(v.co * 70)
    e = H.Leaves()
    for k in range(9): a = r.uniform(.9, 2.2); e.leaf((rx + .058, ry + .15, zb + .02), (math.cos(a), math.sin(a), r.uniform(.05, .6)), .05, .009)
    for k in range(34): e.bead((rx + r.uniform(-.14, .15), ry + r.uniform(-.18, .18), zb + .001), r.uniform(.0014, .0034), .6)
    M.hot('roots', *ro, *e.done(soil, 'earth'), box((.017, .15, .003), (rx + .19, ry - .03, z + .004), steel, 0, rot=(0, 0, .1)), box((.021, .1, .017), (rx + .19 + .012, ry - .03 - .125, z + .009), oak, .005, rot=(0, 0, .1)))
    hx, hy = TX - .2, TY + .52; hip = mat('hip', (.42, .035, .015), rough=.28, coat=.6); M.hot('rosehips', GL.turn([(0, 0, 1), (.05, 0, 1), (.054, .008), (.1, .05), (.115, .072), (.113, .078, 1), (.098, .058), (.05, .014), (0, .012, 1)], (hx, hy, z), red, 36, 2, 'bowl'))
    for k in range(44): a = k * 2.4; q = .0135 * math.sqrt(k % 30 + .4); M.hot('rosehips', PM.ico(.0105 * r.uniform(.85, 1.1), (hx + q * math.cos(a), hy + q * math.sin(a), z + .052 + (.014 if k > 29 else 0) + .008 * (1 - q / .08) + r.uniform(0, .004)), hip, 1, (1, 1, 1.25)))
    bt = H.bunch('lavender', .24, 91); M.hot('rosehips', *PM.place(H.bunch('rose', .2, 93), (TX + .16, TY + .5, z + .035), 1.2, (-1.5, 0, 0))); M.hot('table', *PM.place(bt, (TX + .28, TY + .74, z + .036), 2.6, (-1.5, 0, 0)))
    bx = -.99; M.hot('bench', box((.27, 1.4, .036), (bx, TY + .0, .442), oakh, .007), *[H.extrude([(-.12, 0), (-.045, 0), (0, .09), (.045, 0), (.12, 0), (.1, .425), (-.1, .425)], .034, oak, (bx, TY + s * .56, 0), 'xz', 'benchend', .004) for s in (-1, 1)], box((.026, 1.1, .07), (bx, TY, .33), oakh, .004))
    shell += under_window(LX, WIN, lime, dado, B['oak'], .95); M.hot('sash', *open_window(M, LX, WIN, mat('sashpaint', (.5, .46, .36), rough=.6, tex=T['woodv'], scale=2, amt=.3), iron, cloth, cw=.2, waves=8, floor=.88, off=.17))
    for k, y in enumerate((-.75, -.52, -.28, -.05)):
        px, pz = LX + .1, WIN[2] - .0435; M.hot('pots', GL.turn([(0, 0, 1), (.036, 0, 1), (.049, .072, 1), (.054, .073, 1), (.056, .09, 1), (.049, .092, 1), (.046, .082, 1), (0, .082, 1)], (px, y, pz), terra, 26, 1, 'flowerpot'), cyl(.0465, .004, (px, y, pz + .081), soil, verts=20, bevel=0)); lv = H.Leaves(); sm = H.Leaves(); rr = random.Random(k + 5)
        for i in range((9, 26, 9, 11)[k]):
            a = i * 2.4; q = .032 * math.sqrt((i + .5) / (9, 26, 9, 11)[k]); h = (.2, .055, .15, .13)[k] * rr.uniform(.7, 1.1); b = Vector((px + q * math.cos(a), y + q * math.sin(a), pz + .082)); d = Vector((math.cos(a) * (.18, .9, .4, .45)[k], math.sin(a) * (.18, .9, .4, .45)[k], 1)).normalized(); sm.leaf(b, d, h, .0014, .0014, .3)
            for w in range((26, 9, 5, 7)[k]): t = (w + .6) / (26, 9, 5, 7)[k]; c = rr.uniform(0, 6.28); lv.leaf(b + d * h * t, d * (.5, .5, .35, .4)[k] + Vector((math.cos(c), math.sin(c), 0)) * .8, (.022, .009, .055, .048)[k], (.0018, .0032, .0145, .011)[k])
        M.hot('pots', *lv.done(H.HERBS[('green', 'green', 'blackleaf', 'sage')[k]], 'potherb'), *sm.done(H.HERBS['stem'], 'potstem'))
    # ---- behind: the door, the bell over it, a besom; the sink, the pans; what she leaves for Him Below; the cupboard across the corner
    M.hot('door', *H.plank_door(BY, DX, DW, DH, pineb, oak, iron)); bz = 2.5; bp = Image.new('RGB', (760, 150), (170, 128, 58)); from PIL import ImageDraw; dr = ImageDraw.Draw(bp); dr.rectangle((9, 9, 750, 140), outline=(70, 44, 16), width=4); dr.text((380, 76), 'CELANDINE', font=GL.FELL('c', 104), fill=(52, 30, 10), anchor='mm')
    M.hot('bell', box((.37, .012, .082), (DX, BY + .007, 2.33), brass, .003), plane_img(H.put(bp, 'bellplate'), .35, .069, (DX, BY + .0145, 2.33), (math.pi / 2, 0, math.pi), name='bellplate', rough=.35), box((.05, .014, .05), (DX, BY + .008, bz + .06), iron, .003)); sp = [(DX + .055 * math.sin(t * .35) , BY + .02 + .075 * t / 14, bz + .06 + .012 * math.sin(t * 6.283 / 3)) for t in np.linspace(0, 14, 60)]
    M.hot('bell', CH.tube([(DX, BY + .012, bz + .06), (DX, BY + .05, bz + .085), (DX, BY + .085, bz + .06), (DX, BY + .09, bz + .03)], [.003, .003], iron, 7, 'spring'), GL.turn([(.058, 0, 1), (.061, .005), (.048, .024), (.036, .06), (.027, .08), (.01, .09), (.007, .104, 1), (0, .105, 1)], (DX, BY + .09, bz - .068), brass, 30, 3, 'bell'), PM.ico(.0125, (DX, BY + .09, bz - .072), iron, 1))
    tw = mat('birchtwig', (.2, .125, .065), rough=.9); bs = [PM.rod((-.44, BY + .19, .42), (-.44, BY + .035, 1.52), .013, oak, 10)]; rb = random.Random(7)
    for k in range(84): a, q = k * 2.4, math.sqrt((k + .5) / 84); tp = Vector((-.44 + .02 * q * math.cos(a), BY + .186 + .02 * q * math.sin(a), .5)); en = Vector((-.44 + .085 * q * math.cos(a), BY + .2 + .065 * q * math.sin(a), .012 + rb.uniform(0, .05))); mid = (tp + en) / 2 + Vector((math.cos(a), math.sin(a), 0)) * .012 * q; bs.append(CH.tube([tuple(tp), tuple(mid), tuple(en)], [.0036, .0032, .0012], tw, 5, 'twig'))
    bs += [GL.turn([(.028, .43, 1), (.0325, .434), (.0325, .446), (.028, .45, 1)], (-.44, BY + .19, dz), twine, 16, 1, 'binding') for dz in (0, .05)]; M.hot('besom', *bs)
    soap_ = mat('soapstone', (.2, .215, .205), rough=.45, tex=T['plaster'], scale=2.2, amt=.5, coat=.1); sc = -1.1; sk = S.sink(sc, BY + .33, soap_, iron, brass, mat('leatherplug', (.06, .035, .02), rough=.7), mat('drainhole', (.01, .01, .01), rough=1), oak, mat('yellowsoap', (.45, .3, .09), rough=.5), slip); pp, tip, he = S.pump(-1.5, BY + .1, iron, brass, -.6)
    sk += [box((.06, .06, .67), (sc + s, BY + .33 + q, .335), oak, .005) for s in (-.44, .46) for q in (-.24, .24)] + [box((.94, .04, .07), (sc + .01, BY + .33 + q, .62), oak, .004) for q in (-.24, .24)]; M.hot('sink', *sk, *pp)
    for o in sk:
        for i, m in enumerate(o.data.materials): o.data.materials[i] = m or soap_                                        # (the block that hollowed the basin had no paint of its own)
    bk = mat('bucketwood', (.25, .16, .085), rough=.75, tex=T['woodv'], scale=2.4, amt=.6); qx, qy = -1.36, BY + .36; pl_ = GL.turn([(0, 0, 1), (.118, 0, 1), (.14, .25, 1), (.127, .25, 1), (.108, .02, 1), (0, .02, 1)], (0, 0, 0), bk, 36, 1, 'bucket')
    for v in pl_.data.vertices: a = math.atan2(v.co.y, v.co.x) * 9 / math.pi; v.co.xy *= 1 - .012 * (abs(a - round(a)) > .42)
    M.hot('sink', *PM.place([pl_] + [GL.turn([(.001 + q, h, 1), (.004 + q, h, 1), (.0055 + q, h + .022, 1), (.002 + q, h + .022, 1)], (0, 0, 0), iron, 36, 1, 'hoop') for h, q in ((.04, .1215), (.19, .1345))] + [CH.tube(CH.smooth([(-.136, 0, .235), (-.15, .02, .17), (-.08, .13, .14), (.08, .13, .14), (.15, .02, .17), (.136, 0, .235)], 5), [.007] * 2, twine, 7, 'rope')], (qx, qy, 0), .4))
    dx_, dy_ = -.86, BY + .4; ld = [GL.turn([(.052, 0, 1), (.074, 0, 1), (.075, .006), (.071, .009, 1), (.054, .009, 1)], (dx_ - .02, dy_ - .2, .001), iron, 30, 1, 'grate'), cyl(.054, .003, (dx_ - .02, dy_ - .2, .0022), B['drainhole'], verts=24, bevel=0)] + [box((.007, 2 * math.sqrt(.054 ** 2 - q * q), .007), (dx_ - .02 + q, dy_ - .2, .0055), iron, .001) for q in (-.036, -.018, 0, .018, .036)]
    ld.append(GL.turn([(0, 0, 1), (.05, 0, 1), (.055, .004), (.086, .024), (.09, .032, 1), (.084, .032, 1), (.052, .011), (0, .009, 1)], (dx_, dy_ + .02, .001), red, 34, 2, 'dish')); sm_ = mat('scraps', (.22, .075, .04), rough=.4, coat=.4); bo = mat('bone', (.55, .47, .34), rough=.6)
    ld += [PM.ico(.0135 * rb.uniform(.8, 1.3), (dx_ + rb.uniform(-.04, .04), dy_ + .02 + rb.uniform(-.04, .04), .018), sm_, 2, (1.4, 1, .6), .4, k) for k in range(6)] + [CH.tube([(dx_ - .055, dy_ + .06, .034), (dx_, dy_ + .03, .029), (dx_ + .06, dy_ - .0, .036)], [.0125, .0065, .0125], bo, 10, 'bone')] + H.rag([('For Him Below.', 84), ('Mind your manners.', 62), ('                — C.', 74)], (dx_ + .135, dy_ + .1, .047), .125, .085, math.pi - .1, .95); M.hot('lodger', *ld)
    rl = [box((.9, .022, .05), (-.84, BY + .012, 1.98), oak, .005)]                                                    # her copper, on a rail, big to small
    for k, q in enumerate((.135, .115, .1, .085)): x = -1.15 + sum((.27, .235, .205)[:k]); zc = 1.95 - .19 - q; rl += [*PM.place([GL.turn([(0, 0, 1), (q * .9, 0, 1), (q * .98, .006), (q, .055), (q * 1.03, .058, 1), (q * .97, .058, 1), (q * .94, .008, 1), (0, .006, 1)], (0, 0, 0), copper, 40, 2, 'pan')], (x, BY + .082, zc), 0., (math.pi / 2 * -1 * -1, 0, 0)), H.extrude([(-.011, 0), (.011, 0), (.008, .15), (.013, .19), (0, .205), (-.013, .19), (-.008, .15)], .006, iron, (x, BY + .03, zc + q * .97), 'xz', 'panhandle', .001), PM.rod((x, BY + .02, zc + q + .18), (x, BY + .052, zc + q + .186), .004, iron, 7)]
    M.hot('pans', *rl); M.hot('cupboard', *H.alcove_cupboard(1.71, FY, .94, oak, panel, iron))
    M.hot('pantry', *H.plank_door(BY, PX, PW, PH, pineb, oak, iron), *H.air_holes(PX, BY - .0025, 1.6, B['drainhole']))
    bounds = solid + [(Vector([min(c[i] for c in bb) for i in range(3)]), Vector([max(c[i] for c in bb) for i in range(3)])) for bb in ([o.matrix_world @ Vector(c) for c in o.bound_box] for o in shell if len(o.data.vertices) == 8)]
    for kk, vv in M.HOT.items(): assert not [q for q in vv if isinstance(q, (list, tuple))], kk
    boxes_from_hot(M, skip=('door', 'window', 'sash', 'beams')); finish(shell, None, bounds=bounds)


if __name__ == '__main__':
    main(build, __doc__)
