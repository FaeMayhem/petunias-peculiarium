"""The cellar laboratory in the realistic style (1 Jan 2027). Built fresh: the picture room's things were rough stand-ins. What is made for it is in tools/props_lab.py.

19 ft 8 square, 9 ft 10 high, under the front hall. +y is NORTH, +x EAST; the tunnels lie south.
    +y  NORTH  the zinc slab, wound up nearly upright, the operating lamp over it; the chalkboard; the switchboard and the great lever
    +x  EAST   the twelve jars of the works on three shelves, the copper alembic on its furnace, the great induction coil
    -y  SOUTH  the stair up to the hall's cellar door; the chained door to Atticus's tunnels
    -x  WEST   the workbench under the instrument rack and the bookshelf; the lab kit on its pegs, the bleeding bowl, the demijohn

Light, one bake each: `lamp` (the operating lamp, electric, Atticus's wiring), `bench` (a shaded bulb over the workbench), `fire` (the alembic's furnace), `stair` (the hall's
light down the stairwell; nobody here can put it out). No window.

LOOSE: the Subject's ten sets of bones (`bone-<find>`, shown as they are found), the eleven organs (`organ-<name>`, each in its jar on the shelf), and the great lever (pivot at its pin).
`spots` in room.json: `chalk` (x0, x1, z0, z1, y of the slate), `spark` (x, y, z, half the gap), `jars` (x, y, z of each of the twelve), `slab`.

    python3 tools/lab_bake.py build | albedo | light <src> <shell|things|loose> | ref | export      (see tools/roombake.py)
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
import props_kitchen as K
BOOKS = PM.bound_books()                                                  # (it calls setup() for itself, so it comes before this room's own)

W, D, Hh = 6.0, 6.0, 3.0; LX, RX, BY, FY = -3., 3., -3., 3.
SOURCES = ('lamp', 'bench', 'fire', 'stair')
TX, TW, TH = -2.12, .92, 1.98                                              # the door to the tunnels, in the south wall: where the plan has it
SX0, SX1, SY0, SY1 = -1.25, 1.75, BY, BY + .92                             # the stair, and the well it goes up through
WELL = (.72, 1.95, BY, BY + .98)
SLAB = (0., 2.22, .2)                                                      # the foot of the slab
BT = .93                                                                   # the workbench's top
WORKS = (('brain', 'Brain'), ('eyes', 'Eyes'), ('tongue', 'Tongue'), ('larynx', 'Larynx'), ('lungs', 'Lungs'), ('heart', 'Heart'), ('liver', 'Liver'), ('spleen', 'Spleen'), ('stomach', 'Stomach'), ('kidneys', 'Kidneys'), ('guts', 'Guts'), ('pineal', 'Seat of the s—'))
SHELF = (2.03, 1.53, 1.03); JY = lambda i: 2.3 - .52 * (i % 4)             # the three shelves, and where along them each jar stands
STANDS = {'stairs': ((-1.45, -1.55, 1.55), (.55, 2.6, 1.35), 68), 'slab': ((-.15, .75, 1.55), (.05, 2.6, 1.25), 66), 'board': ((1.55, 1.2, 1.5), (1.95, 3., 1.45), 66), 'jars': ((1.35, 1.35, 1.55), (3., 1.45, 1.5), 64),
          'coil': ((1.0, -.75, 1.5), (2.6, -1.6, .75), 66), 'bench': ((-1.25, .6, 1.55), (-3., .6, 1.25), 70), 'kit': ((-1.5, -1.0, 1.5), (-3., -2.0, 1.2), 66), 'tunneldoor': ((-1.75, -1.5, 1.5), (.9, 1.9, 1.3), 68)}
TAPS = {'pail': [-.1, .21, 1.85, 2.15, 0, .27], 'stairs': [SX0 - .1, WELL[1], SY0, SY1 + .05, 0, 2.9], 'tunneldoor': [TX - TW / 2 - .1, TX + TW / 2 + .1, BY - .1, BY + .2, 0, TH + .1], 'subject': [-.42, .42, 2.1, 2.72, .3, 2.25]}
SOLID = {'round': [[-.5, 1.72, .12], [.62, 1.7, .12]], 'box': [[-.72, .8, 2.0, 3.], [-3., -2.18, -.95, 2.2], [-3., -2.52, -2.72, -.95], [SX0 - .05, 3., -3., SY1 + .05], [2.02, 3., -2.1, -1.1], [1.72, 3., -.95, .25], [2.66, 3., .25, 2.7], [1.35, 2.45, 2.72, 3.], [-2.4, -1.4, 2.8, 3.]]}
FINER = (('dial', 2.4), ('label', 2.2), ('enamel', 2.2), ('lettered', 2.), ('hidden', .2), ('boneof', 1.3), ('deepwell', .2))
EYES = [(0, .9, 1.5), (-.6, 1.2, 1.3), (.7, 1.2, 1.3), (1.4, 1.2, 1.5), (1.5, .4, 1.3), (1.2, -.9, 1.2), (-1.5, .1, 1.5), (-1.5, 1.3, 1.5), (-1.6, -1.3, 1.5), (1.6, 1.9, 1.6), (0, 1.2, 1.0), (1.4, -.5, 1.6)]
setup('lab', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='stairs', extra={'name': 'The laboratory', 'thrift': True, 'albq': 76, 'keep_outside': True, 'sheets': PM.SHEETS, 'eyes': EYES})


def build():
    s = reset(); T = gen_textures(); HOT.clear(); rnd = random.Random(1849); spots = {}
    iron = mat('iron', (.06, .057, .055), rough=.5, metal=.35, tex=T['scratch'], scale=3, amt=.3); rust = mat('rustychain', (.085, .05, .034), rough=.75, metal=.4, tex=T['plaster'], scale=9, amt=.6); steel = mat('steel', (.5, .51, .52), rough=.26, metal=.5, tex=T['scratch'], scale=5, amt=.25); zinc = mat('zinctop', (.4, .425, .43), rough=.36, metal=.55, tex=T['scratch'], scale=2.2, amt=.4)
    brass = mat('brass', (.6, .41, .15), rough=.28, metal=.7, tex=T['scratch'], scale=4, amt=.2); copper = mat('copper', (.52, .22, .11), rough=.26, metal=.75, tex=T['scratch'], scale=3, amt=.3); leather = mat('strapleather', (.14, .07, .035), rough=.55, tex=T['nap'], scale=4, amt=.35, coat=.2); rubber = mat('waderrubber', (.022, .022, .022), rough=.38, coat=.5)
    oak = mat('agedoak', (.13, .08, .046), rough=.62, tex=T['woodv'], scale=1, amt=.5); flat = mat('agedoakflat', (.15, .092, .052), rough=.6, tex=T['wood'], scale=1, amt=.5); deal = mat('deal', (.22, .145, .08), rough=.8, tex=T['wood'], scale=1.2, amt=.5); mah = mat('mahogany', (.1, .034, .02), rough=.3, tex=T['wood'], scale=1.2, amt=.4, coat=.6); cherry = mat('toolhandle', (.2, .085, .04), rough=.4, tex=T['woodv'], scale=2, amt=.35, coat=.3)
    ebon = mat('ebonite', (.016, .015, .015), rough=.3, coat=.5); porc = mat('porcelain', (.74, .73, .68), rough=.15, coat=.8); flex = mat('flexcloth', (.1, .06, .035), rough=.95); slate_m = mat('slatepanel', (.05, .056, .062), rough=.38, tex=T['plaster'], scale=2, amt=.35); chalk_m = mat('chalkslate', (.03, .036, .034), rough=.85, tex=T['plaster'], scale=1.6, amt=.5); holland = mat('holland', (.5, .44, .32), rough=.95, sheen=.3, tex=T['nap'], scale=3, amt=.3)
    clear = GL.glass_m('clearglass', (.62, .68, .66)); cork_ = mat('corkm', (.42, .26, .13), rough=.9); stone = mat('archstone', (.27, .26, .24), rough=.88, tex=T['plaster'], scale=2.4, amt=.7)
    # ---- the cellar: limewashed brick, flags, boards on joists, with the stair's well cut in them
    fl = imgmat('labflags', V.flags_png('lab', W, D, 21), rough=.5); walls = {k: imgmat('labbrick-' + k, V.brickwork('lab-' + k, W, Hh, seed=sd, damp=.42, salts=.3, wash=.84), rough=.9) for k, sd in (('n', 31), ('s', 32), ('e', 33), ('w', 34))}; ceil = imgmat('labboards', H.boards_png('labceil', W, D, ((58, 42, 28), (48, 35, 24), (66, 47, 30)), .17, seed=9), rough=.85)
    x0, x1, y0, y1 = WELL; sh = [V._face('floor', [[(LX, BY, 0), (RX, BY, 0), (RX, FY, 0), (LX, FY, 0)]], fl, lambda p: ((p[0] - LX) / W, 1 - (p[1] - BY) / D), lambda c: Vector((0, 0, 1))),
          L.skin('north', walls['n'], lambda a, z: (LX + a, FY, z), lambda p: ((p[0] - LX) / W, p[2] / Hh), W, Hh, [], lambda c: Vector((0, -1, 0))), L.skin('south', walls['s'], lambda a, z: (LX + a, BY, z), lambda p: ((p[0] - LX) / W, p[2] / Hh), W, Hh, [], lambda c: Vector((0, 1, 0))),
          L.skin('east', walls['e'], lambda a, z: (RX, BY + a, z), lambda p: ((p[1] - BY) / D, p[2] / Hh), D, Hh, [], lambda c: Vector((-1, 0, 0))), L.skin('west', walls['w'], lambda a, z: (LX, BY + a, z), lambda p: ((p[1] - BY) / D, p[2] / Hh), D, Hh, [], lambda c: Vector((1, 0, 0))),
          L.skin('ceiling', ceil, lambda a, b: (LX + a, BY + b, Hh), lambda p: ((p[0] - LX) / W, (p[1] - BY) / D), W, D, [(x0 - LX, x1 - LX, y0 - BY, y1 - BY)], lambda c: Vector((0, 0, -1)))]
    dw = mat('deepwell', (.3, .24, .17), rough=.9, tex=T['planks'], scale=.6, amt=.4); top = Hh + .95
    hot('well', box((.02, y1 - y0, .95), (x0 - .01, (y0 + y1) / 2, Hh + .475), dw, 0), box((.02, y1 - y0, .95), (x1 + .01, (y0 + y1) / 2, Hh + .475), dw, 0), box((x1 - x0, .02, .95), ((x0 + x1) / 2, y1 + .01, Hh + .475), dw, 0), box((x1 - x0, .02, .95), ((x0 + x1) / 2, y0 - .01, Hh + .475), dw, 0))
    gs = glow('glow_stair_hall', (.9, .66, .36), (1., .72, .4), 1.1, rough=.9); g = box((x1 - x0, y1 - y0, .01), ((x0 + x1) / 2, (y0 + y1) / 2, top), gs, 0); g.visible_shadow = False; hot('well', g); light('L_stair0', ((x0 + x1) / 2, (y0 + y1) / 2, Hh + .55), 90, (1, .74, .44), .25)
    J = [-2.55, -1.7, -.85, 0., .85, 1.7, 2.55]
    for x in J:
        a = y1 + .06 if x0 - .1 < x < x1 + .1 else BY; hot('joists', box((.13, FY - a, .21), (x, (a + FY) / 2, Hh - .105), oak, .008))
    hot('joists', box((x1 - x0 + .5, .11, .21), ((x0 + x1) / 2, y1 + .055, Hh - .105), oak, .008), *[box((.1, y1 - y0, .21), (x, (y0 + y1) / 2, Hh - .105), oak, .008) for x in (x0 - .05, x1 + .05)])
    hot('plinth', *[box(sz, at, mat('limeplinth', (.05, .065, .05), rough=.85, tex=T['plaster'], scale=3, amt=.5), .006) for sz, at in (((W, .035, .2), (0, FY - .017, .1)), ((.035, D, .2), (RX - .017, 0, .1)), ((.035, D, .2), (LX + .017, 0, .1)), ((RX - TX - TW / 2 - .3, .035, .2), ((RX + TX + TW / 2 + .3) / 2, BY + .017, .1)))])
    # ---- the drain in the floor, and the worn gutter to it from the foot of the slab
    hot('drain', box((.3, .3, .012), (0, 1.55, .004), iron, .003), *[box((.25, .016, .006), (0, 1.55 - .1 + .04 * k, .0115), mat('drainblack', (.008, .008, .008), rough=1), 0) for k in range(6)])
    # ---- the slab, the lamp over it, the rings in the floor
    st_, wh_, pv_, hw_ = L.slab_stand(SLAB, iron, steel, cherry); loose('slab', L.on_slab(L.slab_top(zinc, iron, leather, brass), SLAB), pivot=pv_); loose('slabstand', st_, pivot=pv_); loose('slabwheel', wh_, pivot=hw_); spots['slab'] = list(SLAB); spots['pivot'] = [round(v, 4) for v in pv_]
    pl_ = [GL.turn([(.1, 0, 1), (.105, .004), (.135, .25), (.14, .255, 1), (.13, .255, 1), (.1, .01), (0, .008, 1)], (.06, 2.0, 0), mat('enamelpail', (.62, .63, .6), rough=.25, coat=.7), 28, 2, 'pail'), CH.tube(CH.smooth([(-.075, 2.0, .24), (-.06, 1.9, .2), (.06, 1.865, .17), (.18, 1.9, .2), (.195, 2.0, .24)], 5), [.003] * 3, iron, 6, 'bail')]; loose('pail', pl_)
    bulb = glow('glow_lamp_bulb', (1, .9, .72), (1, .84, .6), 6.); en = mat('enamelgreen', (.02, .075, .05), rough=.2, coat=.8); wi = glow('glow_lamp_inside', (.72, .7, .62), (1, .84, .6), .5, rough=.3); hot('lamp', *L.op_lamp(0, 1.55, Hh - .2, 2.2, en, wi, bulb, brass, flex, iron, porc)); light('L_lamp0', (0, 1.55, 2.24), 185, (1, .84, .62), .05)
    hot('ring1', *L.floor_ring((-.98, 1.9), math.radians(215), 4, iron, rust, 1)); hot('ring2', *L.floor_ring((1.12, 1.95), math.radians(-38), 4, iron, rust, 2)); hot('ring3', *L.floor_ring((-.55, .55), math.radians(190), 4, iron, rust, 3))
    # ---- the chalkboard, and the switchboard with its lever; the wires from it to the slab
    hot('chalkboard', box((.92, .02, 1.16), (-1.9, FY - .03, 1.62), chalk_m, .002), *[box((.07, .05, 1.3), (-1.9 + q * .495, FY - .03, 1.62), oak, .008) for q in (-1, 1)], *[box((1.06, .052, .07), (-1.9, FY - .03, 1.62 + q * .615), flat, .008) for q in (-1, 1)], box((1.0, .09, .022), (-1.9, FY - .07, .99), flat, .005),
        *[rod for rod in [PM.rod((-2.2 + .1 * k, FY - .085, 1.006), (-2.14 + .1 * k, FY - .08, 1.006), .005, mat('chalkstick', (.8, .79, .74), rough=1), 7) for k in range(3)]], box((.13, .045, .035), (-1.6, FY - .08, 1.02), mat('duster', (.16, .13, .11), rough=1), .006)); spots['chalk'] = [-2.34, -1.46, 1.06, 2.18, FY - .0415]
    hot('panel', *L.switchboard(1.9, FY, slate_m, oak, brass, porc, copper, ebon, iron)); plate, arm = L.lever(1.9, FY - .075, 1.05, iron, cherry, brass, copper); hot('panel', *plate); loose('lever', arm, pivot=(1.9, FY - .075 - .05, 1.05))
    kn = [(1.34, FY, 1.75, (0, -1, 0)), (1.1, FY, 2.2, (0, -1, 0)), (.75, FY, 2.52, (0, -1, 0)), (.3, FY, 2.6, (0, -1, 0))]; w = V.knob_line(kn, porc, flex) + V.knob_line([(1.42, FY, 1.68, (0, -1, 0)), (1.18, FY, 2.13, (0, -1, 0)), (.78, FY, 2.45, (0, -1, 0)), (.38, FY, 2.53, (0, -1, 0))], porc, flex)
    hd = [Vector(SLAB) + Vector((s_ * .2, 2.03 * math.cos(L.TILT) - .034 * math.sin(L.TILT), 2.03 * math.sin(L.TILT))) for s_ in (-1, 1)]; loose('slabwire', [CH.tube(CH.smooth([(.3, FY - .02, 2.6), (.05, FY - .1, 2.42), hd[0] + Vector((-.05, .05, .12)), hd[0]], 6), [.004] * 3, flex, 6, 'flex'), CH.tube(CH.smooth([(.38, FY - .02, 2.53), (.33, FY - .1, 2.4), hd[1] + Vector((.02, .05, .1)), hd[1]], 6), [.004] * 3, flex, 6, 'flex')])
    w += V.knob_line([(1.9, FY, 2.36, (0, -1, 0)), (1.9, FY, 2.66, (0, -1, 0)), (1.28, FY, 2.72, (0, -1, 0)), (.535, FY - .02, Hh - .215, (0, 0, -1)), (.535, 2.3, Hh - .003, (0, 0, -1)), (.535, 1.62, Hh - .003, (0, 0, -1))], porc, flex); hot('wiring', *w)
    # ---- the works: three shelves, twelve jars, eleven of them waiting
    sh_ = []
    for z in SHELF: sh_ += [box((.27, 2.24, .034), (RX - .135, 1.52, z - .017), flat, .005)] + [H.extrude([(0, 0), (.22, 0), (.22, -.016), (.02, -.2), (0, -.2)], .022, iron, (RX - .0, y, z - .035), 'xz', 'bracket') for y in (.55, 1.52, 2.49)]
    for o in sh_:
        if o.name.startswith('bracket'): o.scale.x = -1
    hot('shelves', *sh_); im = L.Image.new('RGB', (900, 220), (214, 200, 164)); d_ = L.ImageDraw.Draw(im); d_.rectangle((10, 10, 889, 209), outline=(60, 34, 22), width=6); d_.text((450, 82), 'THE WORKS', font=L.ImageFont.truetype(L.SERIF_B, 92), fill=(50, 28, 20), anchor='mm'); d_.text((450, 165), 'keep cool', font=GL.FELL('i', 62), fill=(50, 28, 20), anchor='mm'); hot('workslabel', plane_img(PM.put(PM.old(im, 3), 'theworks'), .56, .137, (RX - .006, 1.52, 2.43), (math.pi / 2, 0, -math.pi / 2), name='lettered-works', rough=.9))
    sp = GL.liquid_m('liq-labspirit', (.55, .44, .2), (.8, .7, .4)) if 'deep' in GL.liquid_m.__code__.co_varnames else mat('liq-labspirit', (.5, .4, .18), rough=.05); jr, jh, places, spots['jars'] = .082, .27, {}, []
    for i, (k, word) in enumerate(WORKS):
        x, y, z = RX - .135, JY(i), SHELF[i // 4]; hot('jar-' + k, *V.jar((x, y, z), jr, jh, None, None, word, math.pi)); spots['jars'].append([x, y, z])
        if k != 'pineal': places[k] = (x, y, z, -math.pi / 2)
    for k, ob in L.organs(places, jr, jh, lambda p, n, key: lean(p, n, key)).items(): loose('organ-' + k, ob)
    for k, ob in L.frame_bones(SLAB, lambda p, n, key: lean(p, n, key)).items(): loose('bone-' + k, ob)
    # ---- the alembic on its furnace, and the coil
    bk = img_wall_mat(V.brickwork('lab-furnace', 1.47, 1.47, seed=41, damp=.1, salts=.15, wash=0.), 1 / 1.47, rough=.9); em = glow('glow_fire_embers', (1, .34, .07), (1, .34, .07), 5.); hot('alembic', *L.alembic((RX - .36, -.42, 0), bk, mat('soot', (.012, .01, .009), rough=1), copper, iron, em, clear, GL.liquid_m('liq-rosewater', (.62, .2, .22), (.9, .5, .5)), deal, cork_)); light('L_fire0', (RX - .78, -.42, .26), 24, (1, .42, .14), .06)
    bx = [box((.56, 1.14, .05), (RX - .36, -1.62, .6), flat, .006), box((.5, 1.06, .04), (RX - .36, -1.62, .14), flat, .006)] + [box((.06, .06, .58), (RX - .36 + a * .23, -1.62 + b * .52, .29), oak, .006) for a in (-1, 1) for b in (-1, 1)] + [box((.03, 1.0, .1), (RX - .36 - .23, -1.62, .53), oak, .004)]; hot('coiltable', *bx)
    silk = mat('coilsilk', (.16, .035, .03), rough=.5, sheen=.3, tex=T['scratch'], scale=9, amt=.3); co, sp_, gap = L.coil((RX - .36, -1.62, .625), mah, ebon, brass, silk, clear, zinc, math.pi / 2); hot('coil', *co); spots['spark'] = [sp_.x, sp_.y, sp_.z, gap / 2]
    for k in range(4): hot('leyden', *L.leyden((RX - .36 + (.05 if k % 2 else -.04), -2.0 + .25 * k, .16), clear, mat('tinfoil', (.5, .5, .5), rough=.3, metal=.85, tex=T['scratch'], scale=6, amt=.4), brass, cork_))
    hot('coil', CH.tube(CH.smooth([(RX - .36, -1.28, 1.02), (RX - .2, -1.0, 1.25), (RX - .03, -.9, 1.75), (RX - .02, -.2, 2.25)], 7), [.0045] * 3, flex, 6, 'flex'), *V.knob_line([(RX, -.9, 1.8, (-1, 0, 0)), (RX, -.2, 2.28, (-1, 0, 0)), (RX, .3, 2.62, (-1, 0, 0)), (RX, 1.6, 2.68, (-1, 0, 0)), (RX, 2.85, 2.68, (-1, 0, 0))], porc, flex))
    # ---- the stair, and the door to the tunnels
    tread = mat('treadwood', (.2, .145, .095), rough=.7, tex=T['wood'], scale=1.1, amt=.55); hot('stairs', *L.stair(SX0, SX1, SY0, SY1, Hh, oak, tread, iron)); hot('tunneldoor', *L.arch_door((TX, BY + .05, 0), TW, TH, oak, iron, stone, brass, rust))
    # ---- the west wall: the lab kit, the bowl, the demijohn
    visor = GL.glass_m('clearglass-visor', (.6, .68, .6)); hot('labkit', *L.kit(LX, -2.78, flat, brass, holland, leather, rubber, visor, steel, oak))
    pw = mat('pewter', (.34, .34, .33), rough=.34, metal=.8, tex=T['scratch'], scale=4, amt=.3); bo = [GL.turn([(0, 0, 1), (.045, .002), (.075, .03), (.085, .045, 1), (.083, .047, 1), (.07, .032), (.04, .006), (0, .004, 1)], (0, 0, 0), pw, 30, 2, 'bowl'), box((.07, .05, .004), (0, .105, .044), pw, .001)]; PM.place(bo, (LX + .012, -1.12, 1.62), math.pi / 2, (math.pi / 2, 0, 0)); hot('bowl', *bo, PM.rod((LX, -1.12, 1.74), (LX + .05, -1.12, 1.745), .004, iron, 6))
    sw = mat('stoneware', (.42, .34, .23), rough=.4, coat=.5, tex=T['plaster'], scale=3, amt=.35); hot('demijohn', GL.turn([(.15, 0, 1), (.17, .01), (.175, .2), (.165, .3), (.11, .38), (.045, .42), (.038, .47), (.05, .475), (.05, .495, 1), (.03, .497, 1)], (-2.02, -.78, 0), sw, 32, 3, 'demijohn'), GL.cork(.03, (-2.02, -.78, .492), cork_), CH.tube(CH.smooth([(-2.02, -.735, .455), (-2.02, -.68, .46), (-2.02, -.665, .41), (-2.02, -.7, .37)], 5), [.011] * 3, sw, 8, 'ear'), GL.wrap(GL.paper_label('aqua', [('AQUA', 'r', 58), ('VITAE', 'r', 58)]), .1745, .2, .11, .15, math.pi * .22, (-2.02, -.78, 0), 'aqua'))
    # ---- the workbench: what is on it, over it and under it
    bw, by0, by1 = .7, -.72, 2.18; bn = [box((bw, by1 - by0, .07), (LX + .03 + bw / 2, (by0 + by1) / 2, BT - .035), flat, .012), box((.04, by1 - by0 - .1, .14), (LX + bw - .03, (by0 + by1) / 2, BT - .13), oak, .006), box((bw - .1, by1 - by0 - .12, .03), (LX + .03 + bw / 2, (by0 + by1) / 2, .2), flat, .006)] + [box((.09, .09, BT - .07), (LX + .03 + (.07 if a else bw - .07), y, (BT - .07) / 2), oak, .008) for a in (0, 1) for y in (by0 + .09, (by0 + by1) / 2, by1 - .09)]
    vx = LX + bw + .03; bn += [box((.05, .24, .15), (vx + .005, 1.95, BT - .09), iron, .006), box((.05, .24, .15), (vx + .09, 1.95, BT - .09), iron, .006), PM.rod((vx, 1.95, BT - .1), (vx + .2, 1.95, BT - .1), .013, steel, 10), PM.rod((vx + .185, 1.95, BT - .2), (vx + .185, 1.95, BT), .0075, steel, 8)]; hot('bench', *bn)     # a vice on its end
    hot('rack', *L.instruments(LX, .72, 1.62, mat('rackboard', (.11, .07, .042), rough=.6, tex=T['wood'], scale=1, amt=.45), steel, ebon, brass, leather, cherry)); hot('books', *BOOKS(-.35, 1.8, LX, 'y', 2.1, 2.62, 1, flat, 77, .24))
    hot('retort', *V.retort((LX + .36, -.5, BT), math.pi / 2, iron, brass, GL.liquid_m('liq-purple', (.3, .04, .42), (.62, .2, .8)), True)); fl_ = glow('glow_fire_spirit', (.3, .5, 1), (.35, .55, 1), 3.); q = GL.turn([(.004, 0, 1), (.009, .012), (.006, .028), (0, .042, 1)], (LX + .36, -.5, BT + .078), fl_, 10, 2, 'spiritflame'); q.visible_shadow = False; hot('retort', q)
    hot('scales', *L.balance((LX + .3, .13, BT), brass, mah, math.pi / 2)); hot('ether', *V.phial('squat', (LX + .42, .48, BT), GL.liquid_m('liq-ether', (.5, .42, .25), (.8, .7, .5)), cork_, 'ETHER', .1), *V.phial('tall', (LX + .24, .5, BT), GL.liquid_m('liq-iodine', (.25, .06, .02), (.5, .16, .06)), cork_, 'IODINE', .05), *V.phial('round', (LX + .2, .62, BT), GL.liquid_m('liq-absinthe', (.1, .28, .08), (.3, .55, .2)), cork_, '9', .1))
    hot('mask', *L.ether_mask((LX + .46, .72, BT), steel, mat('gauze', (.7, .68, .6), rough=1., tex=T['nap'], scale=12, amt=.4), .5)); hot('mortar', *L.mortar((LX + .32, 1.02, BT), mat('marblemortar', (.6, .58, .53), rough=.3, tex=T['plaster'], scale=3, amt=.2), cherry, mat('bonedust', (.66, .6, .48), rough=1))); hot('roll', *L.tool_roll((LX + .42, 1.48, BT), leather, mat('lintlining', (.3, .05, .05), rough=.95), steel, ebon, math.pi / 2 + .12))
    bc = Vector((LX + .34, .72, 0)); sg = glow('glow_bench_shade', (.03, .2, .09), (.04, .42, .15), .3); bg = glow('glow_bench_bulb', (1, .86, .6), (1, .78, .46), 5.); hz = 1.98; hot('benchlamp', *V.bulb_drop(LX + .62, .72, Hh, hz, bg, porc, flex, brass), GL.turn([(.15, .0, 1), (.147, .008), (.07, .075), (.026, .095, 1)], (LX + .62, .72, hz + .035), sg, 36, 2, 'shade')); light('L_bench0', (LX + .62, .72, hz + .03), 78, (1, .78, .5), .03)
    hot('crate', *V.crate(-2.42, 1.35, .215, deal, mat('cratedark', (.05, .034, .02), rough=.95), math.pi / 2, None, w=.72, d=.46, h=.4)); im = L.Image.new('RGB', (700, 360), (208, 192, 152)); d_ = L.ImageDraw.Draw(im); d_.rectangle((9, 9, 690, 350), outline=(50, 30, 22), width=5); d_.text((350, 130), 'THE SUBJECT', font=L.ImageFont.truetype(L.SERIF_B, 78), fill=(44, 26, 20), anchor='mm'); d_.text((350, 240), 'parts to follow', font=GL.FELL('i', 74), fill=(130, 26, 20), anchor='mm')
    hot('crate', plane_img(PM.put(PM.old(im, 8), 'subject'), .3, .154, (-2.187, 1.35, .42), (math.pi / 2, 0, math.pi / 2), name='lettered-subject', rough=.95))
    for k, (y, r_, h_) in enumerate(((-.25, .1, .3), (.02, .085, .24), (.3, .11, .26), (.58, .08, .22))): hot('underbench', *V.jar((-2.5 + .05 * (k % 2), y, .215), r_, h_, sp if k != 1 else None, mat('specimen%d' % k, ((.5, .4, .3), (.3, .1, .08), (.55, .46, .36), (.4, .3, .22))[k], rough=.5) if k != 1 else None, None))
    hot('wiring', *V.knob_line([(LX, 2.9, 2.68, (1, 0, 0)), (LX, 2.1, 2.72, (1, 0, 0)), (LX + .62, .95, Hh - .003, (0, 0, -1))], porc, flex))
    s['info'] = json.dumps({'spots': spots}); M_ = type('M', (), {'HOT': HOT}); boxes_from_hot(M_, skip=('well', 'joists', 'plinth', 'wiring', 'slabtop', 'stairs', 'tunneldoor', 'shelves', 'bench', 'coiltable', 'underbench')); finish(sh, None, bounds=[])


if __name__ == '__main__':
    main(build, __doc__)
