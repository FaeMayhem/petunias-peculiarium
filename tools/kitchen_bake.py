"""Petunia's kitchen in the realistic style (31 Dec 2026, segment 6 of the rebuild: its DESIGN, by Fable; the full bakes, taps and tests are segment 7's).

17 ft square, 10 ft 6 high. The room, its flags, tiles and beams come from the picture room's script (tools/room3d_kitchen.py) through roombake.adopt(); everything
else is made again in tools/props_kitchen.py, and the table's spreads in tools/props_spreads.py (segment 7). Which way is which (the house plan): the range wall (+y) is SOUTH, the baize door's wall (-y) NORTH, the table's wall (-x) EAST, the glasshouse door's (+x) WEST.

What Marie asked for (30 and 31 Dec; "Petunia's kitchen - what Marie wants in the 3D rebuild"):
  * the window is in the EAST wall now, over the table, as in Celandine's kitchen of 1871 (heading 90: it gets the real morning sun by the recipe's step 17, after the bakes);
  * the pump is gone: a deep enamelled sink with a hot tap and a cold one, and a small gas water heater on the wall beside it, its hot pipe round to the taps;
  * some electric light, of the old kind: cloth-covered wires on porcelain knobs from a switch by the baize door to a shaded bulb over the table and a bare one over the sink;
  * a back door to the yard at the north end of the east wall, and a milk door beside it (Marie, 31 Dec);
  * a pantry: its door is at the west end of the north wall, where Celandine's is. It is a room of its own (tools/pantry_bake.py), and opens into the dining room too;
  * a Hoosier cabinet beside the green dresser; no fitted cupboards;
  * the icebox is electric now, of about 1930 (she still calls it the icebox); the oak one is kept for the root cellar, when that is built;
  * the stove: a black cast-iron range in the old hearth, coal and wood, with a gas side bolted to its left end (she cooks on the gas; the fire is kept in for the kettle, the warmth and the cat).

Light, one bake each: `fire` (the range's firebox, and the heater's pilot), `lamp` (the kerosene lamp on the shelf over the range), `electric` (both bulbs), `sky`. The sun's bounce has the fourth place.

LOOSE THINGS (roombake.loose(): each a mesh of its own, on a third set of maps, which the page shows, hides or swings):
  spread-<name>   the table's eleven spreads (alt 'spread'; morning0 first)        cat-up, cat-down   Vesalius on the range's warm end, and on the floor (alt 'cat')        bell-0 .. bell-8   each on its spring
`spots` in room.json says where the page's own moving things go: the fire, the kettle's steam, the two spouts and taps, the basin, the plug, the waste, the floor drain, the dumbwaiter's opening.

    python3 tools/kitchen_bake.py build | albedo | light <src> <shell|things|loose> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import room3d_kitchen as M
import props_kitchen as K
import props_spreads as SPR
import props_hearth as H
import props_sink as PS
import props_vault as V
import props_medium as PM
import props_china as CH
import props_glass as GL
import props_furniture as PF
import house_props2 as HP

W, D, Hh = 5.2, 5.2, 3.2; LX, RX, BY, FY = -W / 2, W / 2, -D / 2, D / 2
SOURCES = ('fire', 'lamp', 'electric', 'sky')
WIN = (-.2, 1.15, 1.0, 1.35)                                             # along the left (east) wall: middle, width, sill, height
BX, BW, BH = -1.7, .95, 2.2                                              # the baize door, along the back wall
PX, PW, PH = 1.9, .85, 2.05                                              # the pantry's door, in the same wall
GY, GW, GH = -1.9, .9, 2.2                                               # the glasshouse door, along the right wall
EY, EW, EH = -2.0, .85, 2.05                                             # the back door to the yard, along the left (east) wall (Marie, 31 Dec)
MK = (-1.26, 1.3)                                                        # the milk door beside it: its middle along the wall, and its height
SX_ = .8                                                                 # the sink's middle
TX, TY, T0 = LX + 1.15, -.2, .855                                        # the table (where the picture room has it, so its spreads stand on it)
RC = .08                                                                 # the range's middle
STANDS = {'baize': ((-1.2, -1.95, 1.52), (.55, 2.4, 1.0), 68),           # just inside the baize door, looking at the range (the first stand)
          'range': ((.25, .55, 1.5), (.1, 2.5, .95), 66),
          'table': ((-.45, -.2, 1.52), (-2.6, -.2, 1.05), 68),
          'sink': ((.75, -.95, 1.52), (.6, -2.6, 1.3), 66),
          'pantry': ((1.75, -1.5, 1.52), (-.6, 1.5, 1.1), 68),           # just inside the pantry's door
          'glassdoor': ((1.75, -1.75, 1.52), (-2.0, .4, 1.1), 68),
          'backdoor': ((-1.6, -1.95, 1.52), (1.5, .6, 1.1), 68),           # just inside the back door
          'east': ((.3, -1.0, 1.52), (-2.6, -.9, 1.2), 70),                 # the back door, the milk door, the window and the table
          'dresser': ((.7, .55, 1.5), (2.6, .2, 1.2), 68),
          'back': ((.1, 1.0, 1.52), (.2, -2.6, 1.25), 70)}               # from the range, looking back at the doors, the bells and the sink
dbx = lambda t, w, h: [t - w / 2 - .08, t + w / 2 + .08, BY - .06, BY + .14, 0, h + .1]
TAPS = {'gasside': [-.99, -.54, 1.5, 2.6, 0, 1.3], 'taphot': [SX_ - .2, SX_ - .08, BY, BY + .28, 1.01, 1.2], 'tapcold': [SX_ + .08, SX_ + .2, BY, BY + .28, 1.01, 1.2],
        'backdoor': [LX - .06, LX + .14, EY - EW / 2 - .08, EY + EW / 2 + .08, 0, EH + .1], 'baize': dbx(BX, BW, BH), 'pantry': dbx(PX, PW, PH), 'glassdoor': [RX - .14, RX + .06, GY - GW / 2 - .08, GY + GW / 2 + .08, 0, GH + .1], 'window': [LX - .05, LX + .06, WIN[0] - WIN[1] / 2, WIN[0] + WIN[1] / 2, WIN[2], WIN[2] + WIN[3]]}
SOLID = {'round': [[1.62, 2.28, .19], [-1.66, 2.27, .22], [2.3, 2.3, .2], [-1.75, 1.05, .25]],
         'box': [[-1.4, 1.4, 1.62, 2.6], [-2.6, -.95, -1.22, .82], [-2.6, -1.9, 1.45, 2.15], [1.96, 2.6, .08, 2.02], [1.8, 2.6, -1.3, -.18], [-.25, 1.25, -2.6, -1.88]]}
FINER = (('label', 2.6), ('heatdial', 3.), ('sampler', 2.2), ('kdial', 2.4), ('china', 1.6), ('copper', 1.4), ('sinkenamel', 1.3), ('nickel', 1.3), ('hidden', .2))
DIM = {'rangesoot': .4, 'coal': .5}
EYES = [(.1, 1.1, 1.3), (-.9, -.2, 1.3), (.8, -1.6, 1.3), (1.6, -.7, 1.4), (1.7, 1.0, 1.4), (-1.6, 1.3, 1.4), (-1.5, -1.6, 1.6), (.9, 1.3, 1.0), (-.7, 1.3, 1.0), (1.2, -1.4, .8)]
setup('kitchen', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, dim=DIM, finer=FINER, first='baize', win=WIN, extra={'name': 'The kitchen', 'heading': 90, 'thrift': True, 'toppct': 99.94, 'eyes': EYES})


def build():
    M.window = lambda *a, **k: None
    G = {'back': [(BX - BW / 2 - .09, BX + BW / 2 + .09, BH + .11), (PX - PW / 2 - .09, PX + PW / 2 + .09, PH + .11)], 'right': [(GY - GW / 2 - .09, GY + GW / 2 + .09, GH + .11)], 'left': [(EY - EW / 2 - .09, EY + EW / 2 + .09, EH + .11), (WIN[0] - WIN[1] / 2, WIN[0] + WIN[1] / 2, WIN[2] + WIN[3])]}
    shell, _ = adopt(M, G, dado=1.2, rail=2.3, place=lambda loc, e: None, rose=False); T = gen_textures(); B = bpy.data.materials
    keep = {o.name for o in shell} | {o.name for v in M.SP.values() for o in v}
    for o in [o for o in bpy.data.objects if o.name not in keep]: bpy.data.objects.remove(o)                          # everything but the room and the spreads goes
    M.HOT.clear(); H.herb_mats(T); spots = {}
    tile = next(o.data.materials[0] for o in shell if abs(o.dimensions.z - 1.2) < .01 and min(o.dimensions.x, o.dimensions.y) < .05); plaster = B['plaster']; trim = B['wood']
    # ---- what things are made of
    iron = mat('castiron', (.05, .05, .054), rough=.33, metal=.8, tex=T['plaster'], scale=3, amt=.18); top_m = mat('stovetop', (.12, .12, .125), rough=.3, metal=.85, tex=T['scratch'], scale=3, amt=.3); nickel = mat('nickel', (.62, .62, .6), rough=.2, metal=1, tex=T['scratch'], scale=4, amt=.12)
    brass = mat('brass', (.62, .43, .17), rough=.28, metal=.95, tex=T['scratch'], scale=4, amt=.2); copper = mat('copperware', (.62, .27, .13), rough=.24, metal=.95, tex=T['scratch'], scale=3, amt=.2); tin = mat('tinplate', (.46, .46, .45), rough=.32, metal=.9, tex=T['scratch'], scale=5, amt=.3)
    en = mat('sinkenamel', (.84, .85, .82), rough=.12, coat=.85); enw = mat('stoveenamel', (.86, .86, .82), rough=.14, coat=.8); china = mat('tapchina', (.9, .9, .87), rough=.15, coat=.7); porc = mat('porcelain', (.86, .86, .82), rough=.2, coat=.6); flex = mat('flex', (.2, .13, .07), rough=.95)
    scrub = mat('scrub', (.5, .42, .3), rough=.8, tex=T['wood'], scale=.8, amt=.35); oakw = mat('hoosieroak', (.38, .22, .09), rough=.42, tex=T['woodv'], scale=1.1, amt=.45, coat=.35); oakf = mat('hoosierflat', (.38, .22, .09), rough=.42, tex=T['wood'], scale=1.1, amt=.45, coat=.35)
    teal = mat('teal', (.07, .19, .18), rough=.45, coat=.3, tex=T['woodv'], scale=1.2, amt=.4, bump=.15); tealf = mat('tealflat', (.07, .19, .18), rough=.45, coat=.3, tex=T['wood'], scale=1.2, amt=.4, bump=.15); tealb = mat('tealback', (.045, .13, .125), rough=.55, tex=T['woodv'], scale=1.2, amt=.4)
    cream = mat('creampaint', (.6, .55, .42), rough=.5, coat=.2, tex=T['woodv'], scale=1.6, amt=.07); beam = mat('beam', (.16, .1, .055), rough=.7, tex=T['wood'], scale=.8, amt=.6, bump=.4); dark = mat('drainhole', (.01, .01, .01), rough=1); corkm = mat('corkm', (.42, .26, .13), rough=.9)
    cloth = mat('muslin', (.72, .68, .56), rough=.95, sheen=.4, tex=T['nap'], scale=7, amt=.3); twine = H.HERBS['twine']; wk = mat('basketry', (.36, .23, .1), rough=.8, tex=T['woodv'], scale=5, amt=.5); coal = mat('coal', (.02, .02, .022), rough=.35, coat=.3)
    brick = img_wall_mat(brick_png('kbrick', wash=False, seed=4), .9, rough=.85); brick.name = 'breastbrick'; soot = mat('rangesoot', (.05, .042, .038), rough=.95, tex=T['plaster'], scale=3, amt=.6); hstone = mat('hearthstone', (.2, .19, .175), rough=.8, tex=T['plaster'], scale=1.6, amt=.6)
    # ---- overhead: six beams, and what hangs from them
    for k in range(6): M.hot('beams', box((.14, D, .2), (-W / 2 + .45 + k * (W - .9) / 5, 0, Hh - .1), beam, .02))
    bxs = [-W / 2 + .45 + k * (W - .9) / 5 for k in range(6)]; zb = Hh - .2
    for k, (bi, y, q) in enumerate(((1, 1.15, 'sage'), (1, .75, 'lavender'), (2, 1.3, 'rosemary'), (2, .95, 'yarrow'), (3, 1.2, 'tansy'), (3, .8, 'sage'), (4, 1.25, 'rue'), (4, .9, 'lavender'), (1, -1.5, 'rosemary'), (2, -1.6, 'feverfew'))): M.hot('herbs', *H.hang(q, (bxs[bi], y, zb + .004), .3 + .03 * (k % 3), k + 31, .06 + .02 * (k % 2), k * 1.3))
    hm = lean(HP.ham(bxs[0] + .0, .95, zb - .02, True)); M.hot('ham', *hm, PM.rod((bxs[0], .95, zb + .005), (bxs[0], .95, zb - .03), .004, iron, 6))
    # ---- ahead (south): the old hearth, the range in it, the gas side, the kettle; copper on the breast; the sampler and the clock
    br, hs = K.breast(FY, Hh, brick, soot, hstone); shell += br; M.hot('hearthstone', *hs)
    mica = glow('glow_fire_mica', (.5, .2, .06), (1, .36, .08), 3.2, rough=.3); dial = PM.dial_png('kheat', 2, 40, 300); rg, S = K.range_(RC, FY, iron, top_m, nickel, enw, brass, mica, dial); M.hot('range', *rg); light('L_fire0', S['lightat'], 80, (1, .48, .17), .07)
    spots.update({'fire': S['fire'], 'cat': S['cat'], 'catdown': [1.45, 1.25, 0]})
    kt = K.kettle(S['kettle'], copper); M.hot('kettle', *kt); spots['steam'] = [S['kettle'][0] - .14, S['kettle'][1] + .13, S['kettle'][2] + .22]; M.hot('pot', *K.stockpot(S['pot'], iron))
    M.hot('mantel', box((2.5, .2, .05), (0, FY - .6, 1.95), scrub, .008), *[H.extrude([(0, 0), (.17, 0), (.17, -.03), (.04, -.15), (0, -.16)], .03, iron, (x, FY - .503, 1.925), 'yz', 'shelfbracket', .003) for x in (-1.1, 0, 1.1)])
    for o in M.HOT['mantel'][1:]: o.rotation_euler = (0, 0, math.pi)
    rl = [PM.rod((-1.1, FY - .56, 2.72), (1.1, FY - .56, 2.72), .009, iron, 8)] + [PM.rod((x, FY - .5, 2.72), (x, FY - .56, 2.72), .006, iron, 6) for x in (-1.05, 0, 1.05)]
    for k, q in enumerate((.15, .135, .12, .105, .09, .078)): rl += K.hung_pan(-.86 + sum((.34, .31, .28, .25, .22)[:k]), FY - .5, 2.7 - .2, q, copper, iron)
    M.hot('pans', *rl)
    zm = 1.976; salt = [PC_cloth(k) for k in range(3)]; slip = mat('albanyslip', (.085, .04, .02), rough=.22, coat=.7, tex=T['plaster'], scale=5, amt=.35)
    M.hot('mantel', *H.crock((-1.0, FY - .6, zm), .07, .17, salt[0], 'jar', cloth, twine, 1.2, uv=(0, .17)), *H.crock((-.78, FY - .59, zm), .06, .2, slip, 'jug', turn=2.6), *H.crock((.95, FY - .6, zm), .065, .16, salt[1], 'jar', cloth, twine, -.4, uv=(0, .16)))
    wax = mat('tallow', (.72, .62, .42), rough=.55); M.hot('mantel', *[q for s in (-.45, .55) for q in PM.candlestick((s, FY - .6, zm), brass, wax, mat('noflame', (.02, .015, .012)), .2, .12)[0][:-1]])
    gilt = mat('samplerframe', (.2, .11, .05), rough=.45, tex=T['woodv'], scale=2, amt=.4); M.hot('sampler', *frame_pic(os.path.join(TEX, 'sampler.png'), .5, .38, (-2.0, FY - .03, 1.75), (math.pi / 2, 0, 0), gilt, name='sampler', border=.045))
    M.hot('clock', cyl(.19, .07, (2.0, FY - .035, 1.95), gilt, rot=K.RY, verts=40, bevel=.012), cyl(.165, .012, (2.0, FY - .071, 1.95), brass, rot=K.RY, verts=40, bevel=.004), PM.disc_img(PM.dial_png('kdial', 11, 52), .155, (2.0, FY - .0785, 1.95), (math.pi / 2, 0, 0), 'kdial', .35, 40))
    M.hot('scuttle', *K.scuttle((1.62, 2.28, .031), iron, coal)); M.hot('logs', *K.log_basket((-1.66, 2.27, .031), wk, mat('logbark', (.085, .06, .04), rough=1, tex=T['wood'], scale=4, amt=.7, bump=.5), mat('logcut', (.5, .38, .22), rough=.9, tex=T['plaster'], scale=6, amt=.3)))
    # ---- right (west): the glasshouse door, the Hoosier, the green dresser, the bread crock
    gd = door(RX, 'y', GY, GW, GH, trim, trim, brass, 'glassdoor'); M.HOT.pop('glassdoor', None); gp = glow('glow_sky_glasshouse', (.05, .11, .07), (.5, 1., .62), .8, rough=.1); g = box((.012, .6, 1.3), (RX - .088, GY, 1.4), gp, .003); g.visible_shadow = False
    for q in gd[4:8]: bpy.data.objects.remove(q)
    M.hot('glasspanes', g, *[box((.02, .58, .022), (RX - .085, GY, z), trim, .004) for z in (.74, 1.07, 1.4, 1.73, 2.06)], *[box((.02, .022, 1.32), (RX - .085, GY + q, 1.4), trim, .004) for q in (-.3, 0, .3)])                                                                       # its two top panels are glass, the green of the glasshouse behind
    tins = [(label_png(w_, bg=(226, 226, 216), fg=(24, 40, 96), w=300, h=150), r, h) for w_, r, h in (('FLOUR', .085, .2), ('SUGAR', .072, .17), ('TEA', .058, .14), ('COFFEE', .058, .14))]
    hz, top = K.hoosier((RX - .375, -.74, 0), -math.pi / 2, oakw, oakf, tin, en, nickel, tins); M.hot('hoosier', *hz)
    o, zs_, sx = H.dresser(RX - .062, .1, 2.0, teal, tealb, brass, tealf); M.hot('dresser', *o); w = CH.ware(); zt = .8625; dy = lambda q: .1 + .1 + q * 1.7
    for q, z, r in ((.04, 0, .11), (.2, 0, .12), (.36, 0, .11), (.52, 0, .12), (.68, 0, .11), (.84, 0, .12), (1., 0, .11), (.12, 1, .105), (.36, 1, .115), (.6, 1, .105), (.84, 1, .115)): M.hot('dresser', *CH.plate((sx + .035, dy(q), zs_[z] + .012 + r), r, w, 1.3, math.pi))
    for q in (.08, .3, .52, .74, .96): M.hot('dresser', *CH.cup((RX - .4, dy(q), zt), w, 1.2 + q))
    M.hot('crock', *H.crock((2.3, 2.3, 0), .2, .46, mat('breadcrock', (.5, .4, .25), rough=.35, coat=.6, tex=T['plaster'], scale=4, amt=.3), 'jar', None, twine, 0.), GL.turn([(.19, .46, 1), (.2, .47), (.12, .5), (.03, .505, 1), (.03, .53), (.045, .545), (0, .55, 1)], (2.3, 2.3, 0), slip, 26, 2, 'lid'))
    # ---- left (east): the window over the table; the icebox and its lamp
    shell += under_window(LX, WIN, plaster, tile, trim, 1.2); M.hot('sash', *open_window(M, LX, WIN, cream, brass, cloth, cw=.24, waves=8, floor=.92, off=.17))
    # the back door to the yard, bolted; and the milk door: a little cupboard through the wall, a door on each side, for the milkman to leave the bottles in
    bd = door(LX, 'y', EY, EW, EH, cream, cream, brass, 'backdoor'); M.HOT.pop('backdoor', None); M.hot('bolt', box((.012, .16, .04), (LX + .088, EY - EW / 2 + .12, 1.75), iron, .004), PM.rod((LX + .1, EY - EW / 2 + .02, 1.75), (LX + .1, EY - EW / 2 + .2, 1.75), .007, iron, 8), PM.ico(.011, (LX + .112, EY - EW / 2 + .15, 1.75), iron, 1))
    my, mz = MK; M.hot('milkdoor', box((.05, .4, .46), (LX + .025, my, mz), trim, .008), box((.02, .31, .37), (LX + .058, my, mz), cream, .008), box((.012, .22, .27), (LX + .07, my, mz), cream, .014), PM.ico(.012, (LX + .082, my + .11, mz), porc, 2), *[box((.008, .03, .06), (LX + .07, my - .14, mz + q), brass, .002) for q in (-.11, .11)])
    tb = PF.turned_table((TX, TY, 0), math.pi / 2, scrub, w=1.9, d=.95, h=T0, pull_m=iron); M.hot('table', *tb)
    M.hot('chair', *chair((-1.75, 1.02, 0), math.pi, mat('chairwood', (.2, .11, .05), rough=.5, tex=T['woodv'], scale=2, amt=.4), mat('chairseat', (.3, .1, .08), rough=.9, sheen=.4)))
    fr, ftop = K.refrigerator((LX + .37, 1.8, 0), math.pi / 2, mat('fridgeenamel', (.82, .83, .8), rough=.14, coat=.8), nickel, dark, flex); M.hot('icebox', *fr, *K.switch((LX + .001, 2.2, .42), (1, 0, 0), porc, brass))
    fl = glow('glow_lamp_flame', (1, .72, .34), (1, .62, .24), 3.6); lx_, ly_, lz = .12, FY - .6, 1.976; M.hot('lamp', *V.oil_lamp((lx_, ly_, lz), brass, fl)); light('L_lamp0', (lx_, ly_, lz + .2), 30, (1, .7, .38), .03)   # the kerosene lamp stands on the shelf over the range now
    # ---- behind (north): the baize door and the bells over it, the dumbwaiter, the heater, the sink, the pantry's door; the drain in the floor
    baize = mat('baize', (.03, .12, .055), rough=.95, sheen=.7, tex=T['nap'], scale=2, amt=.3); door(BY, 'x', BX, BW, BH, baize, trim, brass, 'baizedoor'); M.HOT.pop('baizedoor', None)
    pd = door(BY, 'x', PX, PW, PH, cream, cream, porc, 'pantrydoor'); M.HOT.pop('pantrydoor', None); M.hot('pantryplate', door_plate('PANTRY', 'back', PX, z=PH + .2, w=.3))
    names = ['FRONT DOOR', 'PARLOR', 'STUDY', 'LIBRARY', 'LABORATORY', 'MADAM', 'MISS PENELOPE', 'LODGER WING', None]
    bb, bells = K.bell_board(BX + .05, BY, 2.72, names, mat('bellboard', (.2, .12, .06), rough=.5, tex=T['woodv'], scale=2, amt=.4), trim, brass, iron, mat('paintedover', (.12, .1, .07), rough=.7)); M.hot('bellboard', *bb)
    dw, at = K.dumbwaiter(-.5, BY + .045, 1.1, 2.0, trim, scrub, mat('shaft', (.02, .015, .012), rough=1), brass, twine); M.hot('dumbwaiter', *dw, box((.78, .05, 1.03), (-.5, BY + .024, 1.545), trim, .004)); spots['dw'] = at
    sk, S2 = K.enamel_sink(SX_, BY + .062, en, nickel, brass, china, mat('rubber', (.05, .04, .035), rough=.7), dark, mat('yellowsoap', (.7, .55, .2), rough=.5, coat=.2), scrub); M.hot('sink', *sk)
    xs = [p[0] for p in S2['spouts']]; zh, zc = S2['back'] + .1, S2['back'] + .17; lead = mat('leadpipe', (.3, .31, .3), rough=.5, metal=.6)
    M.hot('pipes', *K.supply(xs, zh, zc, BY, S2['top'] + .21, copper, lead, brass, -.02, 1.38), PM.rod((1.38, BY + .06, zc), (1.38, BY + .06, 0), .012, lead, 10))
    gy, mc = K.geyser(-.02, BY, 1.62, Hh, copper, brass, iron, glow('glow_fire_pilot', (.36, .27, .16), (1, .42, .12), 2., rough=.2), china, label_png('LIGHT WITH', 'CAUTION', bg=(200, 180, 120), fg=(90, 20, 10), w=240, h=110), (-.02, BY + .03, zh)); M.hot('geyser', *gy)
    M.hot('sinkcurtain', PS.curtain(SX_, BY + .63, .86, .76, .62, imgmat('gingham', PS.gingham_png(), rough=.85)), PM.rod((SX_ - .38, BY + .63, .865), (SX_ + .38, BY + .63, .865), .006, brass, 8))
    spots.update({'spouts': S2['spouts'], 'taps': S2['taps'], 'basin': S2['basin'], 'plug': S2['plug'], 'waste': S2['drain'], 'pilot': mc})
    fx, fy = .2, BY + .95; spots['floordrain'] = [fx, fy, 0]; M.hot('floordrain', GL.turn([(.06, 0, 1), (.085, 0, 1), (.086, .006), (.082, .009, 1), (.062, .009, 1)], (fx, fy, .001), iron, 26, 1, 'grate'), cyl(.062, .003, (fx, fy, .0022), dark, verts=24, bevel=0), *[box((.008, 2 * math.sqrt(.062 ** 2 - q * q), .007), (fx + q, fy, .0055), iron, .001) for q in (-.042, -.021, 0, .021, .042)])
    # ---- the electric light: a switch by the baize door, wires on knobs up the wall and along the ceiling, a shaded bulb over the table, a bare one over the sink
    bg = glow('glow_electric_bulb', (1, .86, .6), (1, .8, .5), 5.); green = mat('shadegreen', (.03, .13, .08), rough=.2, coat=.7); zc_ = Hh - .001; n = (0, 1, 0); dn = (0, 0, -1); sw = (BX + BW / 2 + .3, BY + .001, 1.4)
    M.hot('switch', *K.switch(sw, n, porc, brass)); px_, py_ = -1.25, -.2; bx_, by_ = SX_, BY + .75
    wires = V.knob_line([(sw[0], BY, 1.5, n), (sw[0], BY, 2.1, n), (sw[0], BY, 2.75, n), (sw[0], BY, 3.12, n)], porc, flex) + V.knob_line([(sw[0], BY + .12, zc_, dn), (sw[0], BY + .75, zc_, dn), (bx_ - .5, BY + .75, zc_, dn), (bx_ - .04, by_, zc_, dn)], porc, flex) + V.knob_line([(sw[0], BY + .75, zc_, dn), (sw[0] - .08, -1.3, zc_, dn), (px_ + .3, -.7, zc_, dn), (px_ + .04, py_ - .04, zc_, dn)], porc, flex)
    M.hot('wires', *wires); M.hot('tablelight', *K.shade_lamp(px_, py_, zc_, 2.02, bg, porc, flex, brass, green, )); light('L_electric0', (px_, py_, 2.05), 70, (1, .8, .52), .03)
    M.hot('sinklight', *V.bulb_drop(bx_, by_, zc_, 2.2, bg, porc, flex, brass)); light('L_electric1', (bx_, by_, 2.24), 34, (1, .8, .52), .03)
    # ---- the loose things: the spreads (as the picture room makes them), the cat's two places, the bells
    for v in M.SP.values():
        for o in v: bpy.data.objects.remove(o)
    M.SP.clear()
    gran = mat('graniteware', (.13, .2, .3), rough=.25, coat=.6, tex=T['plaster'], scale=9, amt=.7); M.SP['morning0'] = K.spread_morning(TX, TY, T0, B.get('yellowware') or mat('yellowware', (.62, .43, .13), rough=.25, coat=.6), mat('dough', (.8, .72, .55), rough=.85), mat('teacloth', (.8, .78, .72), rough=.95, sheen=.3, tex=T['nap'], scale=9, amt=.3), gran, w['glaze'], mat('egg', (.55, .36, .22), rough=.55))
    M.SP.update(SPR.spreads(TX, TY, T0, w))                                                     # the other ten, remade in the same pattern (Marie, 31 Dec)
    for nme, objs in M.SP.items(): loose('spread-' + nme, objs, 'spread', nme == 'morning0')
    # the worktops change every day (Marie, 31 Dec: "items in kitchens in particular should change every day"): three sets for each, one shown, picked from the date by the page
    for nme, sets in SPR.worktops(((RX - .375, -.74, 0), -math.pi / 2, top), ((RX - .26, zt), dy), S2['drainboard'], w).items():
        for k, objs in enumerate(sets): loose('%s-%d' % (nme, k), objs, nme, k == 0)
    fur = mat('vesaliusfur', (.05, .034, .026), rough=.5, sheen=.6, tex=T['nap'], scale=30, amt=.3); eye = mat('cateye', (.8, .62, .08), rough=.1, coat=1); pup = mat('catpupil', (0, 0, 0), rough=.1)
    cx_, cy_, cz_ = spots['cat']; M.hot('catblanket', *V.folded(cx_, cy_, cz_, .27, .44, 2, mat('catblanket', (.34, .07, .06), rough=1., sheen=.5, tex=T['nap'], scale=6, amt=.4), .04)); spots['cat'] = [cx_, cy_, cz_ + .036]
    loose('cat-up', K.cat_asleep(spots['cat'], 4.4, fur), 'cat', True); loose('cat-down', K.cat_sitting(spots['catdown'], 2.4, fur, eye, pup), 'cat')
    for k, (b, pv) in enumerate(bells): loose('bell-%d' % k, b, None, False, pv)
    spots['table'] = [TX, TY, T0]; bpy.context.scene['info'] = json.dumps({'spots': spots})
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for i, m in enumerate(o.data.materials): assert m, o.name
    for kk, vv in M.HOT.items(): assert not [q for q in vv if isinstance(q, (list, tuple))], kk
    bounds = [(Vector([min(c[i] for c in bb) for i in range(3)]), Vector([max(c[i] for c in bb) for i in range(3)])) for bb in ([o.matrix_world @ Vector(c) for c in o.bound_box] for o in shell if len(o.data.vertices) == 8)]
    boxes_from_hot(M, skip=('sash', 'beams', 'wires', 'hearthstone', 'pipes')); finish(shell, None, bounds=bounds)


def PC_cloth(k):
    import props_cosy as PC
    return PC.cloth('saltglaze%d' % k, H.salt_png(k), rough=.32, sheen=0., bump=.12)


if __name__ == '__main__':
    main(build, __doc__)
