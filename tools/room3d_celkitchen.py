"""Celandine's kitchen, 1871 (22 Dec 2026, Marie, draft: "Celandine's house ... even older in its conventions, architectural details,
interior design, lighting, everything ... lots of exposed wood, brick, an almost cozy cottage version of Petunia's: instead of flasks and
bottles, herbal brews and roots and stew pots, like an herbalist witch would have. You can see the family resemblance, but it is cozier
and warmer").

The same house Petunia lives in now, before it was hers: you reach it through the 1871 door in the clearing. No gas, no bells, no stove:
Celandine keeps the old open hearth on purpose. Firelight, tallow and an oil lamp.

Ahead: the great brick hearth, a crane swung over the fire with the stew pot on its trammel, a kettle on the hob, a bake oven in the brick,
a settle beside it with a shawl and her basket; bunches of herbs drying along the mantel shelf.
Overhead: low smoke-dark beams hung with drying herbs, onions, garlic and roots.
Right: the dresser, its shelves of crocks, stoneware jars and pewter, and the jar wall of tinctures in brown and green glass with her
handwritten labels.
Left: the long scrubbed table: a mortar and pestle, roots laid out, a chopping board and knife, a bowl of rosehips, the open receipt book,
the oil lamp; the window over it with pots of herbs on the sill.
Behind: the door to the hall, and a corner cupboard; a besom by the door.

Run:  python3 tools/room3d_celkitchen.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py celkitchen
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa

ROOM = 'celkitchen'
W, D, Hh = 4.8, 4.8, 2.75
EYE = (0, -.2, 1.55)

def build():
    s = reset(); T = gen_textures()
    rnd = random.Random(1806)
    brick = img_wall_mat(brick_png('celbrick', wash=False, seed=71), .9, rough=.9)
    plaster = mat('plaster', (.78, .7, .56), rough=.95, tex=T['plaster'], scale=1.2, amt=.45, bump=.3)          # warm limewash
    oak = mat('oak', (.24, .14, .07), rough=.55, tex=T['woodv'], scale=1.0, amt=.5, bump=.25)
    beam = mat('beam', (.12, .075, .045), rough=.7, tex=T['wood'], scale=.6, amt=.55, bump=.35)                 # smoke-dark
    floor = mat('floor', (.3, .2, .12), rough=.6, tex=T['planks'], scale=.22, amt=.6, bump=.25)                 # wide pine boards
    scrub = mat('scrub', (.62, .5, .36), rough=.8, tex=T['wood'], scale=1.2, amt=.4, bump=.2)                   # scrubbed tabletop
    ceil = mat('ceil', (.34, .27, .2), rough=.95, tex=T['plaster'], scale=1.5, amt=.4)
    iron = mat('iron', (.05, .045, .04), rough=.6, metal=.7, tex=T['scratch'], scale=3, amt=.2)
    copper = mat('copper', (.72, .36, .2), rough=.3, metal=1)
    pewter = mat('pewter', (.55, .55, .52), rough=.35, metal=.9)
    crock = mat('crock', (.62, .55, .42), rough=.45, coat=.3); crockb = mat('crockb', (.35, .22, .12), rough=.35, coat=.4)
    brown = mat('brownglass', (.25, .1, .03), rough=.08, transmission=.6); green = mat('greenglass', (.1, .25, .1), rough=.08, transmission=.6)
    clear = mat('clearglass', (.85, .85, .8), rough=.05, transmission=.9)
    tinct = mat('tincture', (.35, .14, .04), rough=.1); tinctg = mat('tinctg', (.15, .25, .05), rough=.1)
    herbs = [mat('herb%d' % i, c, rough=.9, sheen=.4) for i, c in enumerate(((.24, .3, .12), (.32, .33, .16), (.4, .35, .2), (.22, .26, .16), (.45, .28, .3), (.5, .42, .2)))]
    room_shell(W, D, Hh, plaster, oak, floor, ceil, oak, dado=.95, rail=2.2, wains_panels=False)
    FY = D / 2; RX = W / 2; BY = -D / 2; LX = -W / 2
    # ------------------------------------------------------------ overhead: the beams, and what hangs from them
    for x in (-1.6, -.5, .6, 1.7):
        box((.2, D, .22), (x, 0, Hh - .11), beam, .02)
    box((W, .24, .26), (0, .2, Hh - .26), beam, .02)                       # the summer beam across them
    for i in range(26):                                                    # bundles of herbs, tied and hung heads down
        x = rnd.choice((-1.6, -.5, .6, 1.7)) + rnd.uniform(-.05, .05); y = rnd.uniform(-1.9, 1.9)
        if abs(y - .2) < .25: continue
        m = rnd.choice(herbs); L = rnd.uniform(.22, .4); z0 = Hh - .22
        cyl(.003, .1, (x, y, z0 - .05), mat('twine', (.6, .5, .35), rough=.9))
        for k in range(7):
            a = k * 2 * math.pi / 7; r = rnd.uniform(.015, .045)
            sph(.016, (x + r * math.cos(a), y + r * math.sin(a), z0 - .1 - L / 2 + rnd.uniform(-.04, .04)), m, (.5, .8, L * 5.5))
    for i in range(6):                                                     # strings of onions and garlic on the summer beam
        x = -2 + i * .75; z = Hh - .4
        for k in range(6): sph(.035 - .002 * k, (x + rnd.uniform(-.02, .02), .2, z - k * .06), mat('onion%d' % (i % 2), ((.55, .3, .14) if i % 2 else (.86, .82, .72)), rough=.5, coat=.3), (1, 1, .9))
    # ------------------------------------------------------------ ahead: the great hearth
    # the chimney breast in pieces, so the fire sits in a real opening 1.5 wide, 1.2 high, .55 deep
    hb = [box((.45, .7, Hh), (-.975, FY - .25, Hh / 2), brick, 0), box((.45, .7, Hh), (.975, FY - .25, Hh / 2), brick, 0),
          box((1.5, .7, Hh - 1.2), (0, FY - .25, 1.2 + (Hh - 1.2) / 2), brick, 0)]
    soot = mat('soot', (.012, .01, .008), rough=1, tex=T['stone'], scale=3, amt=.3)
    hb += [box((1.5, .05, 1.2), (0, FY - .06, .6), soot, 0), box((.03, .6, 1.2), (-.74, FY - .25, .6), soot, 0), box((.03, .6, 1.2), (.74, FY - .25, .6), soot, 0)]
    hb.append(box((1.6, .74, .2), (0, FY - .26, 1.3), beam, .02))                                       # the lintel beam
    hb.append(box((2.5, .3, .06), (0, FY - .72, 1.5), oak, .01))                                       # the mantel shelf
    hb.append(box((1.6, .6, .06), (0, FY - .55, .03), mat('hearthstone', (.22, .2, .18), rough=.85), .01))
    hb.append(box((.4, .1, .4), (.95, FY - .62, .75), mat('ovendoor', (.08, .06, .05), rough=.5, metal=.6), .01))   # the bake oven door
    hot('hearth', *hb)
    # the fire: logs on andirons, embers, flame
    fire = []
    for sx in (-1, 1): fire.append(cyl(.025, .35, (sx * .3, FY - .45, .15), iron, rot=(math.pi / 2, 0, 0))); fire.append(cyl(.03, .25, (sx * .3, FY - .62, .12), iron))
    for k, (a, z) in enumerate(((.2, .2), (-.15, .25), (0, .33))):
        fire.append(cyl(.06, .9, (0, FY - .45 + k * .03, z), mat('log', (.18, .1, .06), rough=.9, tex=T['wood'], scale=2, amt=.5), rot=(0, math.pi / 2, a)))
    ember = mat('ember', (.4, .08, .02), emit=((.8, .12, .02), 2.2))
    for k in range(22): fire.append(sph(.022, (rnd.uniform(-.38, .38), FY - .4 + rnd.uniform(-.12, .08), .07), ember, (1.4, 1, .45)))
    flame = mat('flame', (1, .45, .1), emit=((1, .3, .04), 4), alpha=.7)
    hot('fire', *fire)
    point((0, FY - .62, .75), 110, (1, .46, .14), .35, name='fire')
    point((0, FY - 1.1, .9), 40, (1, .55, .22), .4)
    # the crane, swung over the fire, with the stew pot on its trammel
    cr = [cyl(.025, 1.0, (-.62, FY - .5, .85), iron), cyl(.022, .75, (-.25, FY - .5, 1.15), iron, rot=(0, math.pi / 2, 0)),
          cyl(.012, .55, (-.43, FY - .5, 1.0), iron, rot=(0, math.radians(50), 0)), cyl(.01, .42, (0, FY - .5, .94), iron)]
    pot = [lathe([(.0, 0), (.14, .02), (.2, .12), (.2, .28), (.17, .32), (.18, .34), (0, .34)], (0, FY - .5, .42), iron, segs=40)]
    pot.append(cyl(.165, .01, (0, FY - .5, .73), mat('stew', (.3, .17, .06), rough=.25)))
    bpy.ops.mesh.primitive_torus_add(major_radius=.19, minor_radius=.006, location=(0, FY - .5, .88), rotation=(math.pi / 2, 0, 0)); o = bpy.context.active_object; o.data.materials.append(iron); o.scale = (1, 1, 1.4); pot.append(o)
    hot('pot', *(cr + pot))
    kt = [lathe([(0, 0), (.1, 0), (.12, .08), (.1, .15), (.04, .18), (0, .18)], (.55, FY - .55, .06), copper)]
    kt.append(cyl(.012, .15, (.67, FY - .55, .18), copper, rot=(0, math.radians(60), 0)))
    hot('kettle', *kt)
    # along the mantel: drying bunches, a candlebox, a row of crocks, a salt box, the spice tins
    mt = []
    for k in range(9):
        x = -1.1 + k * .27; m = rnd.choice(herbs)
        for j in range(5): mt.append(sph(.02, (x + rnd.uniform(-.03, .03), FY - .75, 1.42 - j * .03), m, (.6, .6, 3)))
    for k, x in enumerate((-.85, -.6, .55, .8)): mt.append(lathe([(0, 0), (.06, 0), (.07, .1), (.05, .14), (0, .14)], (x, FY - .7, 1.53), crockb if k % 2 else crock))
    mt.append(box((.22, .14, .2), (1.05, FY - .7, 1.63), oak, .01))
    hot('mantel', *mt)
    # the settle beside the fire: high back, a shawl over it, her basket on the seat
    sx = -1.55
    st = [box((.5, 1.3, .05), (sx, FY - 1.1, .45), oak, .01), box((.06, 1.3, 1.35), (sx - .24, FY - 1.1, .7), oak, .01)]
    for sy in (-1, 1): st.append(box((.5, .05, .9), (sx, FY - 1.1 + sy * .64, .45), oak, .01))
    st.append(box((.04, .7, .6), (sx - .2, FY - 1.0, 1.0), mat('shawl', (.42, .22, .14), rough=.95, sheen=.6), .02, rot=(0, .15, 0)))
    st.append(lathe([(0, 0), (.16, 0), (.2, .14), (.21, .16), (0, .16)], (sx + .05, FY - 1.35, .48), mat('wicker', (.55, .4, .22), rough=.9, tex=T['nap'], scale=8, amt=.6, bump=.6)))
    for k in range(5): st.append(sph(.03, (sx + .05 + rnd.uniform(-.1, .1), FY - 1.35 + rnd.uniform(-.1, .1), .66), rnd.choice(herbs), (1, 1, .6)))
    hot('settle', *st)
    # ------------------------------------------------------------ right: the dresser and the jar wall
    dx = RX - .3
    dr = [box((.5, 1.7, .85), (dx, -.5, .43), oak, .01), box((.55, 1.75, .05), (dx - .02, -.5, .88), oak, .01), box((.08, 1.7, 1.25), (dx + .2, -.5, 1.5), oak, .01)]
    for k in range(3): dr.append(box((.25, 1.7, .03), (dx + .06, -.5, 1.15 + k * .38), oak, .005))
    for k in range(3): dr.append(box((.02, .5, .35), (dx - .26, -1.05 + k * .55, .55), oak, .006)); dr.append(sph(.018, (dx - .28, -1.05 + k * .55, .62), iron))
    for k in range(3):                                                    # crocks, jars and pewter on the shelves
        for j in range(6):
            y = -1.2 + j * .28; z = 1.165 + k * .38
            if (j + k) % 3 == 0: dr.append(cyl(.09, .012, (dx + .12, y, z + .1), pewter, rot=(0, math.pi / 2 - .15, 0), verts=40))    # plates on edge
            else: dr.append(lathe([(0, 0), (.05, 0), (.06, .07), (.045, .14), (.05, .16), (0, .16)], (dx + .06, y, z + .015), crockb if (j * 3 + k) % 2 else crock))
    for j in range(4): dr.append(lathe([(0, 0), (.07, 0), (.08, .15), (.06, .22), (.07, .24), (0, .24)], (dx + .02, -1.2 + j * .5, .9), crock if j % 2 else crockb))  # stoneware on the top
    hot('dresser', *dr)
    # the jar wall: three deep shelves of tinctures in brown and green glass, her labels in a slanting hand
    jw = []
    jy0, jy1 = .65, 2.0
    for k in range(4): jw.append(box((.26, jy1 - jy0, .03), (RX - .14, (jy0 + jy1) / 2, .95 + k * .38), oak, .005))
    for k in range(4):
        for j in range(9):
            y = jy0 + .08 + j * .145; z = .965 + k * .38; g, liq = ((brown, tinct) if (j + k) % 3 else (green, tinctg))
            if (j * 5 + k) % 7 == 3: jw.append(lathe([(0, 0), (.04, 0), (.045, .12), (.03, .16), (0, .16)], (RX - .14, y, z), clear)); jw.append(sph(.025, (RX - .14, y, z + .05), rnd.choice(herbs), (1, 1, 1.4))); continue
            h = rnd.choice((.12, .15, .18))
            jw.append(lathe([(0, 0), (.035, 0), (.038, h * .7), (.014, h * .85), (.012, h), (0, h)], (RX - .14, y, z), g))
            jw.append(cyl(.031, h * .55, (RX - .14, y, z + h * .28), liq))
            jw.append(cyl(.013, .03, (RX - .14, y, z + h + .01), mat('cork', (.55, .38, .2), rough=.9)))
            jw.append(box((.002, .045, .035), (RX - .177, y, z + h * .38), mat('lab%d' % (j % 3), (.86, .8, .64), rough=.9), 0))
    hot('jars', *jw)
    # ------------------------------------------------------------ left: the long table under the window
    tx = LX + .75
    window(LX, 'y', .4, .9, 1.25, 1.05, oak, None, name='window')
    for k in range(4): hot('pot%d' % k, lathe([(0, 0), (.045, 0), (.06, .09), (0, .09)], (LX + .1, .05 + k * .24, 1.05), mat('terracotta', (.55, .28, .16), rough=.85)),
                           *[sph(.03, (LX + .1 + rnd.uniform(-.03, .03), .05 + k * .24 + rnd.uniform(-.03, .03), 1.16 + rnd.uniform(0, .06)), herbs[k % 3], (1, 1, 1.4)) for _ in range(5)])
    tb = [box((.85, 2.3, .07), (tx, .1, .78), scrub, .01)]
    for (ox, oy) in ((-.35, -1), (.35, -1), (-.35, 1.2), (.35, 1.2)): tb.append(box((.07, .07, .75), (tx + ox, .1 + oy, .375), oak, .006))
    tb.append(box((.07, 2.1, .07), (tx, .1, .12), oak, .006))
    hot('table', *tb)
    T0 = .815
    mo = [lathe([(0, 0), (.08, 0), (.1, .06), (.1, .1), (.08, .11), (.06, .03), (0, .03)], (tx - .1, -.55, T0), mat('marble', (.8, .78, .74), rough=.3, tex=T['marble'], scale=4, amt=.4)),
          cyl(.018, .2, (tx - .08, -.55, T0 + .12), mat('pestle', (.75, .72, .68), rough=.35), rot=(.35, -.2, 0))]
    hot('mortar', *mo)
    rt = [box((.35, .25, .025), (tx + .12, -.05, T0 + .012), oak, .006)]
    for k in range(6):                                                     # roots: knobbled and forked, earth still on them
        a = rnd.uniform(0, math.pi); cxx, cyy = tx + .05 + rnd.uniform(-.12, .12), -.05 + rnd.uniform(-.1, .1)
        for j in range(4): rt.append(sph(.022 - j * .004, (cxx + j * .04 * math.cos(a), cyy + j * .04 * math.sin(a), T0 + .04), mat('root', (.42, .3, .18), rough=.9, tex=T['stone'], scale=12, amt=.5, bump=.6), (1.5, 1, .9)))
    rt.append(box((.18, .02, .004), (tx + .2, .1, T0 + .03), iron, .002, rot=(0, 0, .5)))
    hot('roots', *rt)
    bw_ = [lathe([(0, 0), (.1, 0), (.14, .07), (.15, .08), (0, .08)], (tx - .15, .45, T0), crock)]
    for k in range(18): bw_.append(sph(.016, (tx - .15 + rnd.uniform(-.08, .08), .45 + rnd.uniform(-.08, .08), T0 + .07 + rnd.uniform(0, .03)), mat('hip', (.6, .1, .05), rough=.3, coat=.5), (1, 1, 1.3)))
    hot('rosehips', *bw_)
    paper = mat('paper', (.85, .78, .6), rough=.85)
    bk = [box((.3, .22, .03), (tx + .1, .65, T0 + .015), mat('calf', (.3, .16, .08), rough=.6), .006)]
    for sy in (-1, 1): bk.append(box((.28, .2, .012), (tx + .1, .65 + sy * .1, T0 + .035), paper, .002, rot=(sy * .05, 0, 0)))
    hot('receipts', *bk)
    lp = [lathe([(.06, 0), (.03, .02), (.02, .12), (.06, .16), (.07, .2), (.04, .23), (0, .23)], (tx + .15, 1.0, T0), brown),
          lathe([(.035, 0), (.04, .05), (.03, .2), (.025, .22), (0, .22)], (tx + .15, 1.0, T0 + .23), clear),
          sph(.012, (tx + .15, 1.0, T0 + .29), mat('lampflame', (1, .75, .35), emit=((1, .7, .3), 25)), (1, 1, 2))]
    hot('lamp', *lp); point((tx + .15, 1.0, T0 + .3), 18, (1, .68, .32), .02); lamp_at('candle', (tx + .15, 1.0, T0 + .29), 1)
    # a bench along the table
    hot('bench', box((.3, 1.8, .05), (tx + .65, .1, .45), oak, .01), *[box((.25, .05, .43), (tx + .65, .1 + sy * .8, .215), oak, .005) for sy in (-1, 1)])
    # ------------------------------------------------------------ behind: the door to the hall, the corner cupboard, a besom
    door(BY, 'x', .3, .95, 2.05, oak, oak, iron, 'door')
    cc = [box((.6, .6, 2.1), (RX - .4, BY + .4, 1.05), oak, .01)]
    hot('cupboard', *cc)
    bs = [cyl(.015, 1.3, (-.55, BY + .12, .72), oak, rot=(.12, 0, 0))]
    for k in range(20): bs.append(cyl(.005, .38, (-.55 + rnd.uniform(-.06, .06), BY + .06 + rnd.uniform(-.03, .03), .18), mat('broom', (.6, .48, .25), rough=.9), rot=(rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), 0)))
    hot('besom', *bs)
    # the soapstone sink by the door, with its pump; by the drain, the supper Celandine leaves out for the Lodger Below
    # (Marie, 22 Dec, 19:17: "Celandine has a good relationship with the beast in the tunnels ... I would bet you anything")
    sx2 = -1.45; soap = mat('soapstone', (.3, .32, .3), rough=.5, tex=T['stone'], scale=3, amt=.4)
    sk = [box((.9, .55, .08), (sx2, BY + .32, .85), soap, .01), box((.9, .05, .22), (sx2, BY + .57, .78), soap, .006), box((.05, .55, .22), (sx2 - .43, BY + .32, .78), soap, .006),
          box((.05, .55, .22), (sx2 + .43, BY + .32, .78), soap, .006), box((.06, .06, .75), (sx2 - .38, BY + .5, .38), oak, .005), box((.06, .06, .75), (sx2 + .38, BY + .5, .38), oak, .005)]
    sk += [cyl(.03, .5, (sx2 - .25, BY + .12, 1.12), iron), cyl(.012, .25, (sx2 - .25, BY + .25, 1.3), iron, rot=(math.pi / 2, 0, 0)),
           cyl(.008, .35, (sx2 - .25, BY + .2, 1.45), iron, rot=(.9, 0, 0))]
    hot('sink', *sk)
    lb = [cyl(.025, .02, (sx2 + .35, BY + .3, .015), iron, verts=24)]                     # the floor drain under the sink, a grate
    lb.append(lathe([(0, 0), (.07, 0), (.09, .035), (0, .035)], (sx2 + .2, BY + .38, 0), crockb))
    for k in range(5): lb.append(sph(.018, (sx2 + .2 + rnd.uniform(-.04, .04), BY + .38 + rnd.uniform(-.04, .04), .035), mat('scraps', (.55, .3, .2), rough=.5, coat=.6), (1.4, 1, .6)))
    lb.append(box((.002, .08, .05), (sx2 + .3, BY + .3, .03), mat('tag', (.86, .8, .64), rough=.9), 0, rot=(0, -.6, .4)))
    hot('lodger', *lb)
    pans = [box((1.0, .04, .06), (sx2, BY + .04, 1.75), oak, .006)]                        # copper pans on the rail over the sink
    for k, r in enumerate((.09, .12, .1, .14)):
        x = sx2 - .36 + k * .24; pans.append(cyl(r, .015, (x, BY + .06, 1.62 - r), copper, rot=(math.pi / 2, 0, 0), verts=40)); pans.append(cyl(.008, .14, (x, BY + .06, 1.69), copper))
    hot('pans', *pans)
    # a rag rug before the hearth
    rug = []
    for r in range(9, 0, -1):
        c = ((.5, .2, .14), (.3, .32, .2), (.55, .45, .3), (.25, .2, .3))[r % 4]
        rug.append(cyl(.09 * r, .006, (0, FY - 1.55, .003 + (9 - r) * .0005), mat('rag%d' % (r % 4), c, rough=1, tex=T['nap'], scale=10, amt=.6, bump=.5), verts=64))
    for o in rug: o.scale = (1.3, .85, 1)
    hot('rug', *rug)
    # the low daylight through the window, and the warm fill
    area((LX + .3, .4, 1.7), 40, 1.2, (.75, .82, 1), rot=(0, math.pi / 2, 0))
    area((0, 0, Hh - .3), 22, 3.0, (1, .78, .55))
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 28)
