"""The séance parlor in the realistic style (30 Dec 2026, segment 5 of the rebuild), from its picture room's script (tools/room3d_parlor.py) through roombake.adopt().
(The picture room is called `parlor` in assets/rooms.js; the front parlor is `parlor` on the house page, so this one is `seance` there.)

5 m square (16 ft 5), 3.3 m high (10 ft 10), upstairs behind the library's swinging bookcase. In the house -y here is EAST: the bookcase back to the library and the blue door to the
astrology room are behind you as you come in. +x is north, -x south: the fireplace. No window.

Light, one bake each: `gas` (a three-armed gasolier under the ceiling's middle, new: the pictures were lit by soft lights that weren't there), `candle` (the two on the table),
`ember` (the banked fire, which never quite goes out). She keeps the candles and the embers lit and the gas off: "Atticus prefers it dim. He says the dead are shy."

Made again, because the pictures had stand-ins (tools/props_medium.py): the spirit board and planchette, the chairs, the photographs, the veiled portrait, the whatnot and everything on
it, the necrophone and its horn, the crystal ball and its table, the hair wreath, the clock, the owl and the jet casket, the grate and its coals; the dark mirror is a real one.

    python3 tools/seance_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import library_bake                        # noqa: before setup() below (it calls setup() for itself)
import room3d_parlor as M
import props_medium as PM
import props_glass as GL

W, D, Hh = 5.0, 5.0, 3.3
SOURCES = ('gas', 'candle', 'ember')
AX, SX = -.2, -1.425                                                     # along the back wall: the astrology door, the swinging bookcase
TY = 1.55                                                                # the table
STANDS = {'door': ((SX + .15, -1.6, 1.5), (.35, 1.9, .95), 60),          # out of the bookcase, looking at the table (the first stand)
          'astro': ((AX, -1.65, 1.5), (0, 1.9, .95), 60),                # out of the astrology door
          'table': ((0, .42, 1.42), (0, 1.75, .72), 58),                 # sat down to it, nearly
          'fire': ((-.75, .1, 1.45), (-2.5, 0, 1.15), 62),               # by the hearth
          'necro': ((.75, .35, 1.5), (2.5, .45, 1.15), 64),              # by the whatnot, looking at the necrophone's wall
          'back': ((.2, .55, 1.5), (.1, -2.5, 1.3), 66)}                 # from the table, looking back at the two ways out
TAPS = {'astro': [AX - .58, AX + .58, -D / 2 - .1, -D / 2 + .15, 0, 2.5], 'gasolier': [-.5, .5, -.5, .5, 2.2, 3.2]}
SOLID = {'round': [[0, TY, .86], [-1.0, TY + .06, .33], [1.0, TY + .06, .33], [1.6, -1.8, .3]],                       # the table, the two chairs, the crystal ball
         'box': [[1.85, 2.5, .85, 1.75], [2.0, 2.5, -.72, .12], [-2.5, -1.5, -.75, .75], [-2.5, -2.1, -2.2, -1.0], [-1.95, -.92, -2.5, -2.1]]}      # the necrophone, the whatnot, the hearth, the shelves, the bookcase
FINER = (('pic', 2.2), ('oldtooth', 2.), ('board', 3.), ('slate', 2.5), ('clockdial', 3.), ('necrodial', 3.), ('carpet', 1.2), ('label', 2.5), ('wax', 1.6), ('owlpale', 1.8), ('bookmat', 1.2))
setup('seance', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', extra={'name': 'The séance parlor', 'thrift': True, 'sheets': PM.SHEETS, 'eyes': [(x, -1.9, z) for x in (-1.8, -1.4, -1.05) for z in (1.3, 1.65)] + [(-1.85, y, z) for y in (-2., -1.6, -1.2) for z in (1.3, 1.65)]})


def first(o): return o.data.materials[0].name if getattr(o.data, 'materials', None) and o.data.materials[0] else ''

def build():
    G = {'back': [(AX - .575, AX + .575, 2.32)]}
    look = {'redv': {'col': (.24, .018, .04)}, 'wood': {'col': (.11, .055, .035), 'amt': .45}, 'trim': {'col': (.09, .045, .03)}, 'velvet': {'col': (.1, .018, .085)}, 'wall': {'col': (.17, .06, .19)}}
    M.bookcase = PM.bound_books(); shell, brass = adopt(M, G, dado=.9, rail=2.4, look=look, place=lambda loc, e: None, rose=False)
    B = bpy.data.materials; wood, gilt, velvet, redv, wax, marble = (B[k] for k in ('wood', 'gilt', 'velvet', 'redv', 'wax', 'marble')); RX, LX, FY, BY = W / 2, -W / 2, D / 2, -D / 2
    flame = B.get('glow_candle_flame') or glow('glow_candle_flame', (1, .7, .3), (1, .6, .2), 3.); black = mat('crape', (.012, .011, .014), rough=.92, sheen=.35); ebony = mat('ebonyframe', (.018, .013, .012), rough=.28, coat=.8)
    drop(M, keys=('chair1', 'chair2', 'candle1', 'candle2', 'sp1', 'sp2', 'veil', 'whatnot', 'necro', 'balltable', 'wreath', 'clock', 'pmirror', 'cab1', 'cab2', 'owl', 'embers'))
    drop(M, lambda o, lo, hi: first(o) in ('pic-m', 'fringe', 'doily', 'rug', 'embers', 'firebackdark', 'ctrim', 'rose', 'flame') or first(o).startswith('frm') or first(o) == 'slip' or (first(o) == 'marble' and hi[2] - lo[2] > 1.2 and hi[1] - lo[1] > 1.7))
    # the ceiling: beams that pass over each other instead of lying in one plane, and a rose where the gas hangs
    ct = mat('ctrim2', (.12, .065, .075), rough=.55, tex=gen_textures()['woodv'], scale=.9, amt=.3)
    for k in (-1, 0, 1): box((.12, D, .124), (k * 1.25, 0, Hh - .062), ct, .014); box((W, .12, .116), (0, k * 1.25, Hh - .058), ct, .014)
    lathe([(.0, -.05), (.04, -.05), (.1, -.036), (.17, -.014), (.22, -.022), (.27, -.008), (.28, 0)], (0, 0, Hh - .1235), B['rose'], segs=48)
    M.hot('carpet', plane_img(carpet('seance', 3.3, 3.1, (58, 10, 24), (92, 24, 38), (18, 14, 30)), 3.3, 3.1, (0, .52, .008), (0, 0, 0), name='carpet', rough=.95))
    [PM.few(o, 99999) for o in M.HOT['table'] if o and first(o) == 'velvet']                       # the cloth was inside out: its sides were thrown away as never seen
    # ---- the table: a bullion fringe that follows the cloth's folds, the board, the candles, the chairs
    r_ = lambda a: .64 + .16 * .9 ** 1.6 + (math.sin(a * 12) * .5 + math.sin(a * 7 + 1.3) * .3) * (.012 + .07 * .9) + .004
    M.hot('table', PM.ring_fringe(0, TY, .1, .8, .085, mat('bullion', (.42, .28, .08), rough=.6, sheen=.4), waves=190, shape=r_, flare=.016), *PM.spirit_board(0, TY - .1, .7965, .62))
    for k, sx in enumerate((-1, 1)):
        c, f = PM.candlestick((sx * .43, TY + .2, .796), brass, wax, flame, h=.26, c=(.17, .125)[k]); M.hot('table', *c); light('L_candle%d' % k, f, 17, (1, .62, .3), .018)
        M.hot('chair%d' % (k + 1), *PM.balloon_chair((sx * 1.02, TY + .06, 0), math.pi / 2 * sx + sx * .1, wood, redv, B['bullion']))
        frame_pic(PM.photograph('spirit%d' % k, ('woman', 'man')[k], ('veil', 'girl')[k], 31 + k), .5, .667, (sx * 1.65, FY - .02, 1.87), (math.pi / 2, 0, 0), gilt, name=None, border=.055)
        TAPS['sp%d' % (k + 1)] = [sx * 1.65 - .33, sx * 1.65 + .33, FY - .1, FY + .02, 1.45, 2.3]
    # ---- the right-hand wall: the portrait nobody looks at, the whatnot, the necrophone
    M.hot('veil', *PM.veiled(1.82, RX, -1.62, .74, .98, gilt, mat('veil2', (.014, .013, .016), rough=.85, sheen=.5, tex=gen_textures()['nap'], scale=6, amt=.4)))
    wx, wy = RX - .24, -.3; zs = (.14, .6, 1.08, 1.56); wn = [box((.38, .72, .024), (wx, wy, z), wood, .005) for z in zs]
    for sx in (-1, 1):
        for sy in (-1, 1):
            wn.append(GL.turn([(0, 0, 1), (.016, 0, 1), (.019, .012), (.011, .035), (.016, .1), (.018, .128, 1), (.018, .152, 1)] + [q for z0, z1 in zip(zs, zs[1:]) for q in ((.012, z0 + .03), (.0165, z0 + .08), (.011, z0 + .15), (.0145, (z0 + z1) / 2), (.011, z1 - .15), (.0165, z1 - .08), (.012, z1 - .03), (.018, z1 - .012, 1), (.018, z1 + .012, 1))] + [(.012, 1.6), (.02, 1.63), (.008, 1.665), (0, 1.675, 1)], (wx + sx * .165, wy + sy * .335, 0), wood, 16, 3, 'post'))
    wn += [box((.012, .65, .03), (wx + .172, wy, z + .06), wood, .004) for z in zs]
    tin = mat('tin', (.42, .42, .4), metal=1, rough=.35, tex=gen_textures()['scratch'], scale=3, amt=.3); lum = mat('luminous', (.5, .62, .42), rough=.6)
    wn += PM.skull((wx - .02, wy + .04, 1.572), -math.pi / 2 - .35, .95) + PM.wax_flowers((wx, wy + .16, 1.092), wood, .33, .088) + PM.slate((wx - .03, wy - .17, 1.092), -math.pi / 2 + .25, wood, 1.32)
    wn += PM.trumpet((wx, wy + .19, 1.046), (wx, wy + .19, .612), .016, .078, tin, lum) + [GL.turn([(.038, 0, 1), (.04, .004), (.03, .03), (.022, .055), (.012, .064), (.006, .068, 1), (.009, .075), (.0075, .11), (.011, .13), (0, .138, 1)], (wx - .06, wy - .16, .612), brass, 26, 3, 'handbell'), GL.turn([(.1, 0, 1), (.104, .004), (.104, .04), (.1, .044, 1), (.0, .044, 1)], (wx + .03, wy - .19, .153), mat('drumskin', (.5, .42, .28), rough=.8), 36, 1, 'tambour')]
    wn += [PM.cyl(.0135, .003, (wx + .03 + .1055 * math.cos(a), wy - .19 + .1055 * math.sin(a), .175), brass, rot=(math.pi / 2, 0, a + math.pi / 2), verts=14, bevel=0) for a in np.linspace(0, 2 * math.pi, 9)[:-1]] + [box((.2, .26, .17), (wx, wy + .16, .238), mat('cashbox', (.05, .035, .06), rough=.5, coat=.3), .006), box((.206, .266, .014), (wx, wy + .16, .29), brass, .002)]
    M.hot('whatnot', *wn); M.hot('necro', *PM.necrophone((RX - .275, 1.3, 0), -math.pi / 2, wood, brass))
    # ---- behind: the plate on the astrology door, the crystal ball, the wreath, a handle on the bookcase that swings
    door_plate('ASTROLOGY', 'back', AX, w=.44); M.hot('balltable', *PM.tripod_table((1.6, BY + .7, 0), .235, .74, wood), *PM.crystal_ball((1.6, BY + .7, .74), brass)); M.hot('wreath', *frame_pic(PM.wreath_png(), .52, .52, (1.55, BY + .014, 1.85), (math.pi / 2, 0, math.pi), ebony, depth=.075, border=.055))
    # ---- the fireplace: a recess with a grate of coals in it, the clock, the mirror, the ribboned candles
    F0 = LX + .17; ow, oh = .8, .78; sm = mat('firebrick', (.03, .024, .022), rough=.95, tex=gen_textures()['plaster'], scale=5, amt=.5); fp = [box((.17, (1.8 - ow) / 2, 1.25), (LX + .085, s * (ow / 2 + (1.8 - ow) / 4), .625), marble, .004) for s in (-1, 1)] + [box((.17, ow, 1.25 - oh), (LX + .085, 0, (1.25 + oh) / 2), marble, 0)]
    fp += [box((.01, ow, oh), (LX + .05, 0, oh / 2), sm, 0)] + [box((.165, .012, oh), (LX + .083, s * (ow / 2 - .005), oh / 2), sm, 0) for s in (-1, 1)] + [box((.165, ow, .012), (LX + .083, 0, oh - .006), sm, 0), box((.17, ow, .13), (LX + .085, 0, .065), sm, 0)]
    tg, th = [mat('fptile%d' % k, c, rough=.1, coat=.9) for k, c in enumerate(((.02, .07, .055), (.02, .035, .1)))]; t_ = .0985; nz = 9
    for c in range(-6, 6):                                                    # tiles round the opening, one in four plum
        for r in range(nz + 2):
            y, z = (c + .5) * t_ * 1.025, (r + .5) * t_ * 1.025 + .005
            if abs(y) > .625 or z > 1.02 or (abs(y) - t_ / 2 < ow / 2 - .02 and z - t_ / 2 < oh): continue
            fp.append(box((.012, t_, t_), (F0 + .007, y, z), th if (c + r) % 4 == 0 else tg, .003))
    fp += [box((.02, .03, oh + .02), (F0 + .008, s * (ow / 2 - .01), (oh + .02) / 2), B['grateiron'], .004) for s in (-1, 1)]
    live = glow('glow_ember_coal', (.9, .16, .02), (1, .2, .03), 1.5); dead = mat('coal', (.014, .012, .012), rough=.6, tex=gen_textures()['plaster'], scale=9, amt=.5); q, h = PM.coals(LX + .118, 0, .15, .56, .1, live, dead); fp += q; M.hot('fire', *fp, *h); light('L_ember0', (LX + .27, 0, .36), 13, (1, .3, .08), .09)
    M.hot('clock', *PM.slate_clock((LX + .185, 0, 1.281), math.pi / 2, 3, 0)); black2 = mat('blackribbon', (.01, .01, .012), rough=.4, sheen=.4); [M.hot('mantel', *PM.ribbon_candle((LX + .17, y, 1.281), h_, wax, black2, brass)) for y, h_ in ((-.62, .15), (-.52, .1), (.53, .13), (.63, .17))]
    my, mz, mw, mh = 0, 2.03, 1.2, .86; gm = box((.012, mw, mh), (LX + .024, my, mz), mat('mirrorglass0', (.3, .3, .32), metal=1, rough=.05), 0, name='mirror')
    M.hot('pmirror', *[box((.05, mw + .16, .08), (LX + .027, my, mz + s * (mh / 2 + .04)), gilt, .014) for s in (-1, 1)], *[box((.0495, .08, mh), (LX + .0265, my + s * (mw / 2 + .04), mz), gilt, .014) for s in (-1, 1)], *[box((.03, mw + .012, .012), (LX + .026, my, mz + s * (mh / 2 - .004)), ebony, .003) for s in (-1, 1)], *[box((.0295, .012, mh), (LX + .0255, my + s * (mw / 2 - .001), mz), ebony, .003) for s in (-1, 1)], *[PM.ico(.03, (LX + .053, my + s * .14 * k, mz + mh / 2 + .05 + .014 * (2 - k)), gilt, 2, (.5, 1.5, .8)) for s in (-1, 1) for k in range(3)])
    # ---- the photographs of the departed, the shelves' top, the owl and the casket
    for n, yc, who in (('cab1', -1.6, (('dead', None), ('girl', None), ('woman', None))), ('cab2', 1.6, (('man', None), ('woman', None), ('man', 'veil')))):
        for j, (w_, e_) in enumerate(who): M.hot(n, *frame_pic(PM.photograph('%s-%d' % (n, j), w_, e_, 40 + j + 7 * (n == 'cab2')), .2, .267, (LX + .006, yc + (-.29, 0, .29)[j], (2.05, 2.12, 2.05)[j]), (math.pi / 2, 0, math.pi / 2), ebony, border=.022, depth=.03))
    M.hot('shelves', *PM.witch_ball((LX + .17, -1.98, 1.6), .075, (.05, .16, .1), brass, 'witchgreen'), *PM.witch_ball((LX + .19, -1.77, 1.6), .055, (.28, .03, .04), brass, 'witchred'), *PM.witch_ball((LX + .16, -1.24, 1.6), .068, (.34, .3, .2), brass, 'witchsilver'), *PM.ribbon_candle((LX + .15, -1.6, 1.6), .1, wax, black2, brass), *PM.ribbon_candle((LX + .19, -1.46, 1.6), .07, wax, black2, brass))
    sy = 1.63; M.hot('owl', box((.3, .74, .028), (LX + .15, sy, 1.216), wood, .006), box((.27, .7, .018), (LX + .135, sy, 1.194), wood, .005), *[PM.CH.tube(PM.CH.smooth([(LX + .02, sy + s * .27, .98), (LX + .06, sy + s * .27, 1.03), (LX + .1, sy + s * .27, 1.12), (LX + .23, sy + s * .27, 1.18)], 5), [.013, .019, .017, .012], wood, 9, 'bracket') for s in (-1, 1)], *[box((.02, .04, .24), (LX + .01, sy + s * .27, 1.065), wood, .004) for s in (-1, 1)], *PM.owl((LX + .16, 1.47, 1.23), math.pi / 2 + .25, wood), *PM.jet_casket((LX + .15, 1.83, 1.23), math.pi / 2 - .12))
    globe = glow('glow_gas_globe', (.95, .82, .62), (1, .7, .38), 2.2); gasolier((0, 0, 2.42), brass, globe, Hh - .12, watts=50)
    boxes_from_hot(M, skip=('astro', 'carpet', 'mantel')); s = bpy.context.scene; t = json.loads(s['taps']); t.update({k: [round(v, 3) for v in TAPS[k]] for k in ('sp1', 'sp2')}); t['ball'] = [1.49, 1.71, BY + .59, BY + .81, .74, .99]; s['taps'] = json.dumps(t); finish(shell, gm)


if __name__ == '__main__':
    main(build, __doc__)
