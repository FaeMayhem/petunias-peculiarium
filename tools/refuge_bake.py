"""Petunia's office under Archway Street, today, in the realistic style (30 Dec 2026, segment 5 of the rebuild, sixth chat).

The same vault as tools/refuge1871_bake.py, stone for stone (tools/props_vault.py), after a hundred and fifty years of her: 12 ft 6 by 14 ft 5, 7 ft 2 at the walls, 9 ft 2 at
the crown. +y is north, the street. The arch is open onto the old tunnel. Closed to visitors until the tunnel walk reaches it.
No window: daylight comes down through the glass in the pavement, thirty-five lenses, eleven cracked, one replaced in 1937.

Light, one bake each: `lamp` (the green-shaded lamp on the work table), `wall` (the bare bulb from the crown, wired in 1911), `stove` (lit now: she can afford to be noticed),
`far` (a lamp a long way down the tunnel, which nobody here can put out), `sky`.
Moved from the picture room: the folded cot stood in front of the door, so it is stood up against the wall; the stove was hidden behind the stair, so it stands by its coal.

    python3 tools/refuge_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import refuge1871_bake as OLD             # noqa: before setup() below (it calls setup() for itself)
import room3d_refuge as M
import props_vault as V
import props_medium as PM
import props_glass as GL
import props_furniture as PF

NOW = OLD.NOW = True
W, D, Hh = V.W, V.D, 2.8
SOURCES = ('lamp', 'wall', 'stove', 'far', 'sky')
TX, TY, TH = OLD.TX, OLD.TY, OLD.TH; TOP = TH + .052
SX, SY = -.2, 1.86                                                       # the stove, between its coal and the stair
STANDS = {'wayback': ((-1.2, 1.0, 1.5), (1.25, -1.05, .98), 66), 'steps': ((.75, -.02, 1.5), (-.35, -2.2, .98), 66), 'table': ((.42, -.6, 1.48), (1.9, -.66, 1.02), 64),
          'arch': ((-.05, -.85, 1.45), (.02, -2.2, .98), 62), 'chaise': ((.1, .15, 1.5), (-1.55, -.5, .55), 62), 'back': ((-.25, -1.25, 1.5), (.12, 2.2, 1.62), 68)}
TAPS = {'wayback': [-1.96, -1.82, .98, 1.92, 0, 2.12], 'steps': [.46, 1.54, .16, 2.2, 0, 2.95], 'vaultlights': [-.96, .46, .94, 2.01, 2.66, 2.96], 'arch': [-.75, .75, -2.4, -2.1, 0, 1.98]}
SOLID = {'round': [[-1.05, 1.8, .4]], 'box': [[-1.9, -1.1, -1.3, .64], [-1.9, -1.6, .64, .98], [-1.9, -.72, -2.2, -1.68], [.98, 1.9, -1.6, .12], [.46, 1.9, .2, 2.2], [.76, 1.9, -2.2, -1.6], [-.5, .1, 1.5, 2.2]]}
FINER = OLD.FINER + (('cabcard', 3.2), ('carpet', 1.4), ('porcelain', 1.5))
setup('refuge', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='wayback', extra={'name': 'Under Archway Street', 'thrift': True, 'albq': 74, 'keep_outside': True, 'eyes': [(1.0, .1, 1.5), (.55, -.9, 1.3), (.6, -.2, 1.25), (1.0, 1.0, 2.0), (0, -1.9, 1.1), (.2, -1.6, 1.5)]})


def build():
    coal = OLD.bare(M); T = gen_textures(); iron = mat('iron', (.045, .044, .043), rough=.55, metal=.6, tex=T['scratch'], scale=3, amt=.3); brass = mat('brass', (.6, .43, .18), rough=.3, metal=.75, tex=T['scratch'], scale=4, amt=.25); blackg = mat('stoveblack', (.085, .085, .09), rough=.42, metal=.45, tex=T['scratch'], scale=3, amt=.3)
    stone = mat('treadstone', (.25, .24, .225), rough=.85, tex=T['plaster'], scale=1.6, amt=.6); archs = mat('archstone', (.28, .265, .24), rough=.88, tex=T['plaster'], scale=2.4, amt=.75); oak = mat('oldoak', (.13, .082, .05), rough=.65, tex=T['woodv'], scale=1, amt=.55); cab = mat('cabinetoak', (.2, .115, .05), rough=.45, tex=T['woodv'], scale=1, amt=.45, coat=.3)
    deal = mat('deal', (.2, .13, .072), rough=.8, tex=T['wood'], scale=1.3, amt=.55); newtop = mat('newtop', (.085, .042, .024), rough=.55, tex=T['wood'], scale=1., amt=.45, coat=.15); dark = mat('cratedark', (.05, .034, .02), rough=.95); ash = mat('ashwood', (.26, .18, .1), rough=.6, tex=T['woodv'], scale=1.6, amt=.4); mah = mat('mahogany', (.1, .032, .018), rough=.3, tex=T['wood'], scale=1.2, amt=.4, coat=.6)
    canvas = mat('canvas', (.2, .175, .115), rough=.95, tex=T['nap'], scale=4, amt=.45); vel = mat('chaisevelvet', (.15, .012, .028), rough=.95, sheen=.4, tex=T['nap'], scale=5, amt=.35); jap = mat('japanned', (.012, .012, .012), rough=.3, coat=.6); cork_ = mat('corkm', (.42, .26, .13), rough=.9); porc = mat('porcelain', (.72, .7, .64), rough=.15, coat=.8); flex = mat('flexcloth', (.1, .06, .035), rough=.95)
    # ---- the vault, stone for stone; the arch open
    sh = V.shell(NOW); V.lenses(NOW, iron); V.steps(V.imgmat('vaultbrick-stair', V.brickwork('stair', D, 2.3, 12, None, damp=.35), .93), stone); V.coalhole(NOW, iron, stone); lb = mat('loosebrick', (.2, .1, .065), rough=.95, tex=T['plaster'], scale=4, amt=.6); V.old_arch(NOW, archs, lb); V.plank_door(oak, iron)
    M.hot('steps', box((.78, .012, .17), (-.26 + .02, V.FY - .007, 2.1), jap, .003), plane_img(V.board_png('archway', 'ARCHWAY ST.', (20, 30, 52), (214, 208, 190)), .76, .15, (-.24, V.FY - .0142, 2.1), (math.pi / 2, 0, 0), name='board', rough=.25), *[PM.ico(.009, (-.24 + s * .355, V.FY - .015, 2.1), brass, 1, (1, .5, 1)) for s in (-1, 1)])
    rn = random.Random(3); br = [box((.2, .095, .06), (-.92 + rn.uniform(-.01, .01), -1.42 + .1 * (k % 3) + rn.uniform(-.006, .006), .031 + .061 * (k // 3)), lb, .005, rot=(0, 0, rn.uniform(-.06, .06))) for k in range(8)]; M.hot('bricks', *br)            # what came out of the arch, kept
    # ---- a lamp a long way down the tunnel, on a hook
    lz, ly = 1.16, V.BY - 3.05; lx = .55 * (3.05 - 1.2) ** 1.6 / 3.3 - .18; fg = glow('glow_far_lamp', (1, .7, .34), (1, .6, .24), 5.); g = GL.turn([(.03, 0, 1), (.04, .02), (.036, .07), (.026, .1, 1)], (lx, ly, lz), fg, 18, 2, 'farlamp'); g.visible_shadow = False
    M.hot('arch', g, GL.turn([(0, -.03, 1), (.05, -.03, 1), (.05, 0, 1), (0, .002, 1)], (lx, ly, lz), iron, 18, 1, 'farbase'), GL.turn([(.045, .1, 1), (.03, .13), (.012, .15), (0, .152, 1)], (lx, ly, lz), iron, 18, 1, 'farcap'), PM.rod((lx, ly, lz + .15), (lx, ly, 1.66), .004, iron, 6)); light('L_far0', (lx, ly, lz + .05), 26, (1, .62, .3), .05)
    # ---- the coal, what is left of it, and the stove beside it, lit
    for o in coal: o.location.x -= .13
    for o in [o for o in coal if o.location.x > -.56 or o.location.x < -1.6 or (o.location.x < -1.42 and o.location.y < 1.9)]: coal.remove(o); bpy.data.objects.remove(o)
    M.hot('coal', *coal); em = glow('glow_stove_embers', (1, .3, .06), (1, .3, .06), 5.); M.hot('stove', *V.box_stove((SX, SY, 0), 0, blackg, em, [(0, .12, .55), (0, .12, 1.0), (0, .12, 1.5), (0, .15, 1.66), (0, .22, 1.76), (0, .36, 1.78)])); light('L_stove0', (SX, SY - .36, .3), 9, (1, .36, .1), .06)
    pf = GL.turn([(.064, 0, 1), (.1, .002), (.1, .008), (.064, .012, 1)], (0, 0, 0), blackg, 26, 1, 'thimble'); PM.aim_z(pf, (SX, V.FY - .001, 1.78), (SX, V.FY - .1, 1.78)); M.hot('stove', pf)
    # ---- the chaise where the cot was; the cot itself, stood against the wall
    M.hot('chaise', *V.chaise(-1.5, -1.2, .55, mah, vel, brass)); wl = V.PC.cloth('redwool', V.wool_png(), rough=1., sheen=.25); fz = lambda u, v: Vector((-1.5 + (u - .5) * .56, .2 + (v - .5) * .4, .447 + .012 * math.sin(math.pi * u) + .006 * math.sin(v * 9 + u * 4)))
    M.hot('chaise', *[V.PC._grid('throw', 20, 16, lambda u, v, k=k: fz(u, v) + Vector((.006 * k, .008 * k, .018 * k)), wl, uv=lambda u, v: (v * .5, u), out=(0, 0, 1), thick=.016) for k in range(3)])
    mat('rope', (.32, .24, .13), rough=1., tex=T['nap'], scale=9, amt=.5); M.hot('cot', *V.cot_rolled(-1.7, .81, ash, canvas, iron))
    # ---- the crates she never unpacked, and a hundred and fifty years of cabinets
    st = mat('straw', (.3, .22, .1), rough=1.); np_ = V.notes_pngs(); pap = mat('paperedge', (.44, .37, .25), rough=.95); cr = V.crate(-1.6, -1.95, 0, deal, dark, .02, 'P. P.') + V.crate(-1.61, -1.94, .372, deal, dark, -.05, 'NOTES') + V.crate(-1.02, -1.95, 0, deal, dark, -.03, 'GLASS') + V.crate(-1.03, -1.94, .372, deal, dark, .06, 'FRAGILE')
    for k in range(6): cr += [box((.24, .31, .022), (-1.62 + .006 * k, -1.94, .372 + .386 + .011 + .023 * k), pap, .002, rot=(0, 0, .3 - .11 * k)), plane_img(np_[k % 3], .236, .306, (-1.62 + .006 * k, -1.94, .372 + .3862 + .0222 + .023 * k), (0, 0, .3 - .11 * k), name='notes%d' % k, rough=.95)]
    M.hot('crates', *cr); M.hot('cabinets', *V.cabinet_of_organs(1.02, V.BY + .02, ('BRAIN', 'HEART', 'KIDNEY', 'LIVER'), cab, brass), *V.cabinet_of_organs(1.56, V.BY + .02, ('LUNG', 'SPLEEN', 'STOMACH', 'MISCELLANEOUS'), cab, brass))
    # ---- two tables: a newer top laid over the old
    M.hot('table', *PF.turned_table((TX, TY, 0), -math.pi / 2, deal, 1.6, .8, TH, True, brass), box((.86, 1.68, .034), (TX, TY, TH + .034), newtop, .01), box((.84, 1.66, .02), (TX, TY, TH + .0095), newtop, .006)); OLD.NOW = True
    M.hot('instruments', *OLD.workbench(np_, brass, jap, iron, cork_, NOW))
    # ---- the lamps: the desk lamp, the bulb, and the wire of 1911
    lx, ly = TX - .08, TY + .56; sg = glow('glow_lamp_shade', (.02, .16, .07), (.03, .4, .13), .3); bg = glow('glow_lamp_bulb', (1, .86, .6), (1, .78, .46), 5.); M.hot('lamp', *V.desk_lamp((lx, ly, TOP), math.pi / 2, brass, sg, bg)); light('L_lamp0', (lx - .07, ly, TOP + .285), 40, (1, .78, .5), .03)
    bx, by, bz = 0, -.35, 2.18; wg = glow('glow_wall_bulb', (1, .84, .56), (1, .74, .42), 5.); M.hot('bulb', *V.bulb_drop(bx, by, V.vault(bx) + .002, bz, wg, porc, flex, brass)); light('L_wall0', (bx, by, bz + .04), 62, (1, .76, .47), .03)
    R_ = V.RX; n = (-1, 0, 0); K = [(R_, .05, 1.0, n), (R_, .05, 1.5, n), (R_, .05, 2.0, n), (R_, -.35, 2.03, n), (R_, -.9, 2.03, n), (R_, -1.45, 2.03, n), (R_, -2.0, 2.03, n)]; o = V.knob_line(K, porc, flex)
    up = [(x, -.35, V.vault(x) - .001, tuple((Vector((0, 0, V.ZC)) - Vector((x, 0, V.vault(x)))).normalized())) for x in (1.82, 1.35, .85, .32)]; o += V.knob_line(up, porc, flex) + [V.CH.tube(V.CH.smooth([(R_ - .02, .05, 1.0), (R_ - .05, .03, .93), (lx + .15, ly + .03, TOP + .02), (lx + .06, ly, TOP + .012)], 7), [.0032] * 3, flex, 6, 'flex')]
    o.append(V.CH.tube(V.CH.smooth([(R_ - .02, -.35, 2.03), (R_ - .03, -.35, 2.1), (1.82 - .01, -.35, V.vault(1.82) - .02)], 4), [.0032] * 3, flex, 6, 'flex')); o.append(V.CH.tube(V.CH.smooth([(.32, -.35, V.vault(.32) - .02), (.16, -.35, V.vault(.16) - .024), (.03, -.35, V.vault(0) - .02)], 4), [.0032] * 3, flex, 6, 'flex'))
    M.hot('lease', *V.pinned(V.lease_png(1), .3, .413, TY + .02, 1.52, brass, .025))
    # ---- a rug, because a hundred and fifty years is a long time to stand on stone
    M.hot('rug', plane_img(V.worn(carpet('vaultrug', 1.25, 2.0, (70, 24, 26), (104, 44, 38), (30, 28, 46))), 1.25, 2.0, (-.18, -.32, .006), (0, 0, .04), name='carpet', rough=.95))
    boxes_from_hot(M, skip=('wayback', 'steps', 'vaultlights', 'arch', 'rug')); finish(sh, None, bounds=[])


if __name__ == '__main__':
    main(build, __doc__)
