"""Petunia's refuge under Archway Street, the winter of 1871, in the realistic style (30 Dec 2026, segment 5 of the rebuild, sixth chat).

12 ft 6 by 14 ft 5, a coal vault: 7 ft 2 at the walls, 9 ft 2 at the crown. +y is north, the street. The picture room's script (tools/room3d_refuge.py) runs through
roombake.adopt(); its coal heap is kept (Marie passed it on 26 Dec) and the rest is made again (tools/props_vault.py), with the vault itself.
No window: daylight comes down through the glass in the pavement and round the hatch. Closed to visitors, like everything in 1871.

Light, one bake each: `lamp` (one oil lamp, turned low: all she allows herself), `sky` (the thirty-five lenses, and the hatch left open a hand's breadth or two).
New things, from her own lines: the folded page of her father's will under one leg of the table, the knife under the pillow, her gloves, four crates, one of them open.

    python3 tools/refuge1871_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import room3d_refuge as M
import props_vault as V
import props_medium as PM
import props_glass as GL
import props_furniture as PF

NOW = False
W, D, Hh = V.W, V.D, 2.8
SOURCES = ('lamp', 'sky')
TX, TY, TH = 1.44, -.72, .77                                             # the work table's middle, and its top
STANDS = {'wayback': ((-1.2, 1.0, 1.5), (1.25, -1.05, .98), 66),           # just inside the door, looking at her table (the first stand)
          'steps': ((.75, -.02, 1.5), (-.35, -2.2, .98), 66),            # come down the coal hole, looking at the arch
          'table': ((.42, -.6, 1.48), (1.9, -.66, 1.02), 64),            # at the table, under the lease
          'arch': ((-.05, -.85, 1.45), (.02, -2.2, .98), 62),            # at the bricked-up arch
          'cot': ((.1, .15, 1.5), (-1.55, -.5, .55), 62),                # by the cot
          'back': ((-.25, -1.25, 1.5), (.12, 2.2, 1.62), 68)}            # from the arch, looking back at the street wall and up at the glass
TAPS = {'wayback': [-1.96, -1.82, .98, 1.92, 0, 2.12], 'steps': [.46, 1.54, .16, 2.2, 0, 2.95], 'vaultlights': [-.96, .46, .94, 2.01, 2.66, 2.96]}
SOLID = {'round': [], 'box': [[-1.14, .32, 1.46, 2.2], [-1.9, -1.0, -1.28, .7], [-1.9, -.72, -2.2, -1.68], [1.0, 1.9, -1.58, .12], [.46, 1.9, .2, 2.2], [.76, 1.9, -2.2, -1.5]]}     # the coal; the cot, the crates, the table, the stair, the stove
FINER = (('leasepic', 3.2), ('notes', 2.8), ('page-m', 2.8), ('paper-', 2.6), ('stencil', 2.), ('board', 2.4), ('brass', 1.5), ('ivory', 2.), ('pic', 2.4), ('coal', .7), ('hidden', .2))
setup('refuge1871', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='wayback', extra={'name': 'Under Archway Street, 1871', 'thrift': True, 'albq': 74, 'keep_outside': True, 'eyes': [(1.0, .1, 1.5), (.55, -.9, 1.3), (.6, -.2, 1.25), (1.0, 1.0, 2.0)]})


def bare(M):
    """run the picture room's script and keep only its heap of coal"""
    M.NOW = NOW; adopt(M, {}, place=lambda loc, e: None, rose=False); coal = [o for o in M.HOT['coal'] if o][:None if NOW else -2]; keep = {o.name for o in coal}
    for o in list(bpy.data.objects):
        if o.name not in keep: bpy.data.objects.remove(o)
    M.HOT.clear(); return coal


def build():
    coal = bare(M); T = gen_textures(); iron = mat('iron', (.045, .044, .043), rough=.55, metal=.6, tex=T['scratch'], scale=3, amt=.3); brass = mat('brass', (.6, .43, .18), rough=.3, metal=.75, tex=T['scratch'], scale=4, amt=.25)
    stone = mat('treadstone', (.27, .26, .245), rough=.85, tex=T['plaster'], scale=1.6, amt=.6); archs = mat('archstone', (.3, .285, .255), rough=.88, tex=T['plaster'], scale=2.4, amt=.75); oak = mat('oldoak', (.13, .082, .05), rough=.65, tex=T['woodv'], scale=1, amt=.55); deal = mat('deal', (.3, .2, .11), rough=.8, tex=T['wood'], scale=1.3, amt=.55); dark = mat('cratedark', (.05, .034, .02), rough=.95)
    ash = mat('ashwood', (.34, .24, .13), rough=.6, tex=T['woodv'], scale=1.6, amt=.4); wool = V.PC.cloth('redwool', V.wool_png(), rough=1., sheen=.25); linen = V.PC.cloth('ticking', V.ticking_png(), rough=.95, sheen=.4); canvas = mat('canvas', (.36, .32, .23), rough=.95, tex=T['nap'], scale=4, amt=.4); black = mat('blackwool', (.016, .014, .018), rough=.95, sheen=.5, tex=T['nap'], scale=6, amt=.4); jap = mat('japanned', (.012, .012, .012), rough=.3, coat=.6); cork_ = mat('corkm', (.42, .26, .13), rough=.9)
    blackg = mat('stoveblack', (.085, .085, .09), rough=.42, metal=.45, tex=T['scratch'], scale=3, amt=.3)
    # ---- the vault, its stair, its glass, the arch somebody bricked up
    sh = V.shell(NOW); V.lenses(NOW, iron); V.steps(V.imgmat('vaultbrick-stair', V.brickwork('stair', D, 2.3, 12, None, damp=.35), .93), stone); V.coalhole(NOW, iron, stone); V.old_arch(NOW, archs, None); V.plank_door(oak, iron)
    M.hot('steps', box((.76, .02, .13), (-.2, V.FY - .011, 1.86), oak, .004), plane_img(V.board_png('sign', 'UP TO THE STREET', (58, 42, 28), (206, 190, 150), wood=True), .73, .112, (-.2, V.FY - .0225, 1.86), (math.pi / 2, 0, 0), name='board', rough=.85))
    # ---- the coal in its bin, clear of the door, and the shovel stuck in it
    binw = mat('binwood', (.115, .08, .052), rough=.85, tex=T['wood'], scale=1.1, amt=.6); cb, top = V.coal_bin(coal, -1.12, .3, 1.5, .5, .84, .36, binw, iron, None); M.hot('coal', *cb, *V.shovel((-.72, 1.83, top(-.72, 1.83) - .09), (-.2, .07, .25), iron, ash))
    # ---- the cot: canvas, a feather pillow with a knife under it, a red wool blanket, her black dress folded at the foot, her boots under it
    cx, cy = -1.45, -.3; ct = V.camp_cot(cx, cy, 1.9, .7, ash, canvas, iron) + V.feather_pillow(cx, -1.0, .425, .52, .36, linen) + V.blanket(cx, cy, .7, -.72, .28, .43, wool)
    ct += [box((.034, .1, .02), (cx + .235, -1.03, .437), jap, .006, rot=(0, .1, 1.35)), box((.022, .018, .03), (cx + .188, -1.04, .437), brass, .003, rot=(0, .1, 1.35)), *[PM.ico(.004, (cx + .235 + .024 * k, -1.03 + .006 * k, .448), brass, 1) for k in (-1, 1)]]
    ct += V.laid_dress(cx + .0, .47, .432, black, mat('lacecollar', (.55, .5, .41), rough=.9, tex=T['nap'], scale=14, amt=.6), jap, ang=.07)
    for k, y in enumerate((.36, .5)): ct += boot((cx + .24, y, 0), 0.12 - .2 * k, jap, brass)
    M.hot('cot', *ct)
    # ---- four crates, everything she could carry; one of them open
    cr = V.crate(-1.6, -1.95, 0, deal, dark, .02, 'P. P.') + V.crate(-1.61, -1.94, .372, deal, dark, -.05, 'NOTES') + V.crate(-1.02, -1.95, 0, deal, dark, -.03, 'GLASS') + V.crate(-1.03, -1.94, .372, deal, dark, .06, None, lid=False, h=.3)
    st = mat('straw', (.42, .32, .13), rough=1.); cr.append(V.straw(-1.03, -1.94, .655, .44, .32, st, 90)); flesh = mat('specimen', (.4, .2, .15), rough=.6, tex=T['plaster'], scale=9, amt=.4); sp = GL.liquid_m('liq-spirit', (.36, .3, .13), (.7, .6, .3))
    cr += V.jar((-1.15, -1.96, .56), .052, .23, sp, flesh, 'No. 9', .9) + V.jar((-1.0, -1.88, .56), .043, .2, sp, flesh, 'No. 4', 1.6) + V.jar((-.89, -1.99, .55), .047, .215, sp, flesh, 'No. 17', 1.2)
    np_ = V.notes_pngs(); pap = mat('paperedge', (.52, .46, .33), rough=.95)
    for k in range(4): cr += [box((.24, .31, .022), (-1.62 + .006 * k, -1.94, .372 + .386 + .011 + .023 * k), pap, .002, rot=(0, 0, .3 - .13 * k)), plane_img(np_[k % 3], .236, .306, (-1.62 + .006 * k, -1.94, .372 + .3862 + .0222 + .023 * k), (0, 0, .3 - .13 * k), name='notes%d' % k, rough=.95)]
    M.hot('crates', *cr)
    # ---- the table from the sale in Fleet Street, one leg on a folded page of her father's will
    M.hot('table', *PF.turned_table((TX, TY, .006), -math.pi / 2, deal, 1.62, .82, TH - .006, True, brass)); fx, fy = TX - .82 / 2 + .12, TY - (1.62 / 2 - .14)
    M.hot('table', box((.13, .1, .003), (fx - .03, fy + .01, .0025), pap, 0, rot=(0, 0, .3)), plane_img(np_[2], .127, .097, (fx - .03, fy + .01, .0043), (0, 0, .3), name='notes', rough=.95), box((.095, .1, .003), (fx - .01, fy + .008, .0058), pap, 0, rot=(0, 0, .36)))
    ins = workbench(np_, brass, jap, iron, cork_, NOW); M.hot('instruments', *ins)
    M.hot('instruments', *glove((TX - .24, TY + .3, TH), 2.0, black, 0), *glove((TX - .19, TY + .22, TH + .006), 2.5, black, 1))
    # ---- one lamp, turned low
    fl = glow('glow_lamp_flame', (1, .72, .34), (1, .6, .22), 4.); lx, ly = TX - .14, TY + .56; M.hot('lamp', *V.oil_lamp((lx, ly, TH + .001), brass, fl)); light('L_lamp0', (lx, ly, TH + .31), 48, (1, .69, .38), .03)
    # ---- the lease; the stove, cold
    M.hot('lease', *V.pinned(V.lease_png(0), .3, .413, TY + .02, 1.5, brass, .025))
    M.hot('stove', *V.box_stove((.995, -1.9, 0), math.pi, blackg, None, [(0, .12, .55), (0, .12, 1.0), (0, .12, 1.8), (0, .12, 2.68)]))
    boxes_from_hot(M, skip=('wayback', 'steps', 'vaultlights')); finish(sh, None, bounds=[])


def boot(loc, ang, m, brass):
    """a button boot, standing"""
    S = [(0, .0, .034, .036), (.018, .004, .036, .04), (.05, .012, .034, .043), (.09, .02, .031, .038), (.14, .022, .036, .036), (.2, .02, .044, .044), (.225, .02, .046, .046)]; o = []
    def leg(u, v): i = min(5.999, v * 6); k = int(i); t = i - k; z, y, a, b = [S[k][q] * (1 - t) + S[k + 1][q] * t for q in range(4)]; f = u * 2 * math.pi; return Vector((a * math.cos(f), y + b * math.sin(f), z + .018))
    o.append(PM.PC._grid('boot', 22, 18, leg, m))
    def foot(u, v): f = u * 2 * math.pi; y = -.2 * v + .02; w = (.036 + .008 * math.sin(v * 2.6)) * (1 - max(0, v - .6) ** 2 * 5.2) ** .5 if v < .999 else .004; h = .075 * (1 - v) ** 1.2 + .03 * (1 - v ** 6); return Vector((w * math.cos(f), y, .018 + max(0, h * (.5 + .5 * math.sin(f)))))
    o.append(PM.PC._grid('boot', 22, 18, foot, m)); o += [box((.07, .2, .01), (0, -.08, .012), m, .004), box((.055, .055, .02), (0, .02, .01), m, .004)] + [PM.ico(.0042, (.037, -.005 + .002 * k, .07 + .032 * k), m, 1) for k in range(5)]
    for q in o[:2]:
        c = sum((v.co for v in q.data.vertices), Vector()) / len(q.data.vertices)
        if sum(p.normal.dot(p.center - c) for p in q.data.polygons) < 0: q.data.flip_normals()
    return PM.place(o, loc, ang - math.pi / 2 + math.pi)

def glove(loc, ang, m, k):
    """a kid glove, laid down empty"""
    o = [PM.PC._grid('glove', 10, 10, lambda u, v: Vector(((u - .5) * (.062 + .012 * (1 - v)), v * .13, .010 * (1 - (2 * u - 1) ** 4) + .002 * math.sin(v * 20 + k))), m, out=(0, 0, 1), thick=.003)]
    for i in range(4): x = -.024 + .016 * i; l = (.055, .066, .07, .056)[i]; o.append(V.CH.tube(V.CH.smooth([(x, .124, .006), (x * 1.12, .124 + l * .5, .009 + .003 * (i % 2)), (x * 1.3 + .004 * (k * 2 - 1), .124 + l, .005)], 4), [.0078, .0074, .0052], m, 8, 'finger'))
    o.append(V.CH.tube(V.CH.smooth([(-.028, .055, .006), (-.05, .085, .008), (-.057, .12, .005)], 4), [.0095, .0085, .006], m, 8, 'thumb')); return PM.place(o, loc, ang)

def workbench(np_, brass, jap, iron, cork_, now):
    """what is on the work table: the microscope, a retort over its lamp, her bottles, attempt thirty-one, the notebook, a scalpel"""
    lq = [GL.liquid_m('liq-blood', (.13, .008, .006), (.4, .03, .02)), GL.liquid_m('liq-bile', (.13, .16, .03), (.4, .46, .1)), GL.liquid_m('liq-tinct', (.24, .11, .02), (.6, .32, .08))]; z = TH + (.053 if now else .0005); o = V.microscope((TX + .13, TY + .24, z), math.pi - .35, brass, jap) + V.retort((TX + .2, TY - .3, z), -2.0, iron, brass, lq[0])
    for kind, x, y, k, w in (('tall', .27, -.02, 2, 'Ether'), ('squat', .3, .06, 0, '31'), ('tall', .2, .02, 0, '30'), ('round', .31, -.62, 1, 'Bile'), ('squat', .22, -.67, 2, 'Aconite'), ('tall', .12, -.68, 1, 'Mercury')): o += V.phial(kind, (TX + x, TY + y, z), lq[k], cork_, w, math.pi + .15 * (k - 1))
    for k, (x, y, a) in enumerate(((-.2, -.42, -1.5), (-.08, -.36, -1.72), (-.21, -.02, -1.36))): o.append(plane_img(np_[k], .2, .268, (TX + x, TY + y, z + .0012 + .0012 * k), (0, 0, a), name='notes%d' % (4 + k), rough=.95))
    bk = PM.open_book((TX - .19, TY - .2, z + .004), -math.pi / 2 + .08, [np_[1], np_[0]], .135, .19, (.09, .02, .02), .02); o += bk; st = mat('steel', (.5, .5, .5), metal=1, rough=.25)
    o += [box((.075, .008, .004), (TX - .26, TY - .52, z + .006), jap, .002, rot=(0, 0, .5)), box((.045, .009, .0014), (TX - .26 + .053, TY - .52 + .029, z + .006), st, 0, rot=(0, 0, .5))]; o += PM.quill((TX + .02, TY + .02, z), 2.4); return o


if __name__ == '__main__':
    main(build, __doc__)
