"""The pantry between Petunia's kitchen and the dining room (31 Dec 2026, segment 6 of the rebuild: its DESIGN, by Fable; the full bakes, taps and tests are segment 7's).

Marie, 30 Dec: "Kitchens like this would have a pantry." 31 Dec: it opens into the dining room too, and a visitor can walk into it. 11 ft 6 long (east to west) by 5 ft 1, 10 ft 6 high: the strip
between the two rooms on the house plan. A butler's pantry, so it is two things at once: her stores on the north side and the west end (preserves, tins, crocks, sacks), and on the kitchen's side the
dining room's china over a cupboard with a cold slate top. The dumbwaiter's shaft comes up through its south-east corner, cased in boards. No window; one bare bulb on its flex.
Which way is which (the kitchen's own): +y is SOUTH, the kitchen's wall; -y is NORTH, the dining room's; +x is WEST (the glasshouse is behind it); -x is EAST.

    python3 tools/pantry_bake.py build | albedo | light electric <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import props_kitchen as K
import props_hearth as H
import props_vault as V
import props_medium as PM
import props_china as CH
import props_glass as GL
import props_furniture as PF

W, D, Hh = 3.5, 1.55, 3.2; LX, RX, BY, FY = -W / 2, W / 2, -D / 2, D / 2
SOURCES = ('electric',)
KX, KW, KH = 1.05, .85, 2.05                                             # the kitchen's door, along the front (south) wall
DX, DW, DH = -.85, .85, 2.05                                             # the dining room's door, along the back (north) wall
STANDS = {'kitchendoor': ((KX, .38, 1.52), (-.9, -.5, 1.25), 74),        # just inside the kitchen's door (the first stand)
          'diningdoor': ((DX, -.36, 1.52), (1.3, .25, 1.3), 74),
          'middle': ((.25, -.05, 1.52), (1.75, -.1, 1.35), 74),          # looking at the west end
          'stores': ((.5, .3, 1.52), (.6, -.78, 1.3), 74)}               # at the north shelves
TAPS = {'kitchendoor': [KX - KW / 2 - .08, KX + KW / 2 + .08, FY - .14, FY + .06, 0, KH + .1], 'diningdoor': [DX - DW / 2 - .08, DX + DW / 2 + .08, BY - .06, BY + .14, 0, DH + .1]}
SOLID = {'round': [], 'box': [[-.32, 1.75, -.78, -.44], [1.46, 1.75, -.78, .78], [-1.75, .55, .3, .78]]}
FINER = (('label', 2.4), ('china', 1.6), ('hidden', .2))
setup('pantry', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='kitchendoor', extra={'name': 'The pantry', 'thrift': True, 'eyes': [(.6, 0, 1.2), (.6, 0, 1.9), (-.4, 0, 1.4), (1.2, 0, 1.0), (-1.2, -.3, 1.5)]})


def jar(at, r, h, glass, stuff, lid):
    x, y, z = at; return [cyl(r, h, (x, y, z + h / 2), glass, verts=12, bevel=.003), cyl(r * .9, h * .78, (x, y, z + h * .41), stuff, verts=10, bevel=0), cyl(r * .82, .014, (x, y, z + h + .007), lid, verts=12, bevel=.002)]

def build():
    s = reset(); T = gen_textures(); H.herb_mats(T); rnd = random.Random(1911); HOT.clear()
    lime = img_wall_mat(H.limewash_png(), 1 / 2.4, .95); lime.name = 'limewashed'; cream = mat('creampaint', (.6, .55, .42), rough=.5, coat=.2, tex=T['woodv'], scale=1.6, amt=.07); dado = mat('beadboard', (.5, .46, .35), rough=.5, coat=.2, tex=T['woodv'], scale=3., amt=.12)
    floor = img_floor_mat(flag_png('kflags', seed=8), .6, rough=.55, coat=.2); ceil = mat('ceil', (.6, .55, .45), rough=.9, tex=T['plaster'], scale=.5, amt=.25); trim = mat('wood', (.35, .22, .12), rough=.5, tex=T['woodv'], scale=.9, amt=.4)
    before = set(bpy.data.objects); room_shell_gaps(W, D, Hh, lime, dado, floor, ceil, cream, dado=1.0, rail=2.35, gaps={'front': [(KX - KW / 2 - .09, KX + KW / 2 + .09, KH + .11)], 'back': [(DX - DW / 2 - .09, DX + DW / 2 + .09, DH + .11)]}, panels=False); shell = [o for o in bpy.data.objects if o not in before]
    brass = mat('brass', (.62, .43, .17), rough=.28, metal=.95, tex=T['scratch'], scale=4, amt=.2); porc = mat('porcelain', (.86, .86, .82), rough=.2, coat=.6); flex = mat('flex', (.2, .13, .07), rough=.95); tin = mat('tinplate', (.46, .46, .45), rough=.32, metal=.9, tex=T['scratch'], scale=5, amt=.3); iron = mat('castiron', (.05, .05, .054), rough=.33, metal=.8)
    shelf = mat('shelfpine', (.5, .42, .3), rough=.75, tex=T['wood'], scale=.9, amt=.4); slate = mat('coldslate', (.09, .1, .11), rough=.3, coat=.3, tex=T['plaster'], scale=3, amt=.3); corkm = mat('corkm', (.42, .26, .13), rough=.9); cloth = mat('muslin', (.72, .68, .56), rough=.95, sheen=.4, tex=T['nap'], scale=7, amt=.3); twine = H.HERBS['twine']
    glass = GL.glass_m('clearglass-jar', (.62, .68, .66)); slip = mat('albanyslip', (.085, .04, .02), rough=.22, coat=.7, tex=T['plaster'], scale=5, amt=.35); sack = mat('sacking', (.5, .42, .28), rough=1, tex=T['nap'], scale=12, amt=.5)
    put = [mat('preserve%d' % k, c, rough=.25, coat=.4) for k, c in enumerate(((.32, .02, .03), (.5, .2, .03), (.16, .22, .05), (.4, .3, .08), (.22, .03, .1), (.5, .36, .12), (.12, .05, .03)))]
    # ---- the two doors
    door(FY, 'x', KX, KW, KH, cream, cream, porc, 'kitchendoor'); door(BY, 'x', DX, DW, DH, trim, trim, brass, 'diningdoor'); HOT.pop('kitchendoor', None); HOT.pop('diningdoor', None); hot('diningplate', door_plate('DINING ROOM', 'back', DX, z=DH + .2, w=.36))
    # ---- north: her stores, on five shelves from the dining room's door to the west end
    x0, x1 = DX + DW / 2 + .16, RX - .27; zs = (.5, .92, 1.3, 1.68, 2.06, 2.44)
    for z in zs: hot('stores', box((x1 - x0, .3, .028), ((x0 + x1) / 2, BY + .21, z), shelf, .004))
    for x in (x0 + .012, (x0 + x1) / 2, x1 - .012): hot('stores', box((.03, .285, zs[-1] + .02), (x, BY + .2, (zs[-1] + .02) / 2), shelf, .004))
    for i, z in enumerate(zs[1:5]):
        x = x0 + .1
        while x < x1 - .1:
            r = rnd.choice((.045, .05, .058)); h = rnd.choice((.13, .16, .19)) if i < 3 else .12; yy = BY + .2 + rnd.uniform(-.03, .03)
            if (int(x * 37) + i) % 6 == 0: hot('stores', *H.crock((x, yy, z + .0145), r + .012, h, slip if i % 2 else mat('redware%d' % i, (.3, .105, .045), rough=.3, coat=.55), 'jar', cloth, twine, x))
            elif (int(x * 37) + i) % 6 == 3: hot('tins', cyl(r, h, (x, yy, z + .014 + h / 2), tin, verts=14, bevel=.003))
            else: hot('preserves', *jar((x, yy, z + .014), r, h, glass, put[(int(x * 91) + i * 3) % 7], tin))
            x += 2 * r + rnd.uniform(.02, .05)
    # under them: two sacks, a basket of potatoes, the big crocks
    for k, (x, word) in enumerate(((x0 + .3, 'FLOUR'), (x0 + .72, 'SUGAR'))):
        b = PM.ico(.2, (x, BY + .26, .24), sack, 3, (.95, .75, 1.25), .12, k + 3); hot('sacks', b, plane_img(label_png(word, bg=(128, 108, 72), fg=(40, 28, 20), w=300, h=120), .2, .08, (x, BY + .413, .3), (math.pi / 2 - .12, 0, math.pi), name='label-sack%d' % k, rough=.95))
    wk = mat('basketry', (.36, .23, .1), rough=.8, tex=T['woodv'], scale=5, amt=.5); px = x0 + 1.25; hot('potatoes', *H.basket((px, BY + .27, .001), wk, .2, .17), *[PM.ico(rnd.uniform(.032, .048), (px + rnd.uniform(-.11, .11), BY + .27 + rnd.uniform(-.11, .11), .15 + rnd.uniform(0, .05)), mat('potato', (.36, .26, .15), rough=.9), 2, (1.3, 1, .85), .2, k) for k in range(14)])
    hot('stores', *H.crock((x1 - .28, BY + .26, 0), .15, .34, slip, 'jar', cloth, twine, 1.), *H.crock((x1 - .62, BY + .25, 0), .12, .3, mat('pickleware', (.42, .36, .24), rough=.3, coat=.5), 'jug', None, twine, 2.4))
    # ---- the west end: shallow shelves the whole width, bottles and tins; strings of onions and garlic from a hook rail
    for z in zs[1:]: hot('westshelves', box((.25, D - .04, .026), (RX - .135, 0, z), shelf, .004))
    bagm = [mat('bag%d' % k, c, rough=1, tex=T['nap'], scale=14, amt=.5) for k, c in enumerate(((.55, .5, .38), (.5, .42, .28), (.6, .56, .46)))]; tinm = [mat('tinpaint%d' % k, c, rough=.35, coat=.4, metal=.3) for k, c in enumerate(((.07, .2, .12), (.4, .06, .05), (.5, .4, .12), (.06, .1, .25)))]
    crust = mat('crust', (.33, .17, .06), rough=.8, tex=T['plaster'], scale=7, amt=.6)
    for i, z in enumerate(zs[1:5]):                                                     # bags of beans, rice and oats; painted tins; preserves; bread and a cake tin on the top shelf; one jug of molasses, one bottle of vinegar
        y = BY + .13; k = 0
        while y < FY - .13:
            zz = z + .013; x = RX - .14
            if i == 0: r = rnd.uniform(.055, .07); hot('bags', PM.ico(r, (x, y, zz + r * 1.15), bagm[k % 3], 2, (1, 1, 1.25), .1, k), PM.torus(r * .32, .004, (x, y, zz + r * 2.15), twine, seg=10, minor=4), PM.ico(r * .34, (x, y, zz + r * 2.3), bagm[k % 3], 1, (1, 1, .7), .2, k + 9))
            elif i == 1:
                r = rnd.choice((.05, .06)); h = rnd.choice((.12, .16, .2))
                if k == 2: hot('bottles', *H.crock((x, y, zz), .06, .2, slip, 'jug', None, twine, 2.), GL.turn([(0, 0, 1), (.034, 0, 1), (.034, .12), (.013, .17), (.012, .22, 1), (.008, .22, 1)], (x, y + .13, zz), GL.glass_m('greenglass-vinegar', (.1, .26, .12)), 12, 1, 'bottle'), GL.cork(.011, (x, y + .13, zz + .22), corkm)); y += .16; r = .06
                elif k % 2: hot('tins', box((r * 2, r * 1.6, h * .8), (x, y, zz + h * .4), tinm[k % 4], .006), box((r * 2.04, r * 1.64, .014), (x, y, zz + h * .8), tin, .004))
                else: hot('tins', cyl(r, h, (x, y, zz + h / 2), tinm[k % 4], verts=14, bevel=.003), cyl(r * 1.02, .014, (x, y, zz + h), tin, verts=14, bevel=.003))
            elif i == 2: r = rnd.choice((.042, .05)); hot('preserves', *jar((x, y, zz), r, rnd.choice((.11, .14)), glass, put[(int(y * 71) + i) % 7], tin))
            else:
                r = .1
                if k < 3: l = GL.turn([(0, 0, 1), (.07, 0), (.1, .02), (.095, .055), (.06, .082), (0, .09, 1)], (0, 0, 0), crust, 18, 2, 'loaf'); l.scale = (1, 1.5, 1); PM.place([l], (x, y + .06, zz), rnd.uniform(-.2, .2)); hot('bread', l); r = .16
                else: hot('tins', cyl(.11, .1, (x, y + .03, zz + .05), tinm[1], verts=18, bevel=.004), cyl(.113, .014, (x, y + .03, zz + .1), tin, verts=18, bevel=.004)); r = .13
            y += 2 * r + rnd.uniform(.03, .06); k += 1
    # the lowest shelf on the north side: squashes, cabbages, a basket of apples, a basket of eggs
    zq = zs[0] + .014; sq = mat('squash', (.62, .3, .05), rough=.5, coat=.2); cab = mat('cabbage', (.3, .42, .2), rough=.8); apm = mat('apple', (.5, .08, .05), rough=.35, coat=.4); egg = mat('egg', (.55, .36, .22), rough=.55)
    for k, x in enumerate((x0 + .2, x0 + .52)):
        o = PM.ico(.14, (x, BY + .2, zq + .095), sq, 3, (1, 1, .66), 0, k); [setattr(v.co, 'xy', v.co.xy * (1 + .06 * math.cos(math.atan2(v.co.y, v.co.x) * 9))) for v in o.data.vertices]; hot('squash', o, PM.rod((x, BY + .2, zq + .18), (x + .01, BY + .2, zq + .22), .01, mat('stalk', (.3, .26, .12), rough=.9), 7))
    for k, x in enumerate((x0 + .84, x0 + 1.1)): hot('cabbages', PM.ico(.11, (x, BY + .2, zq + .1), cab, 3, (1, 1, .9), .09, k + 4))
    ax = x0 + 1.45; hot('apples', *H.basket((ax, BY + .21, zq), wk, .15, .1), *[PM.ico(.034, (ax + .08 * math.cos(k * 2.4) * (k % 3) / 2, BY + .21 + .08 * math.sin(k * 2.4) * (k % 3) / 2, zq + .1 + .025 * (k % 2)), apm, 2, (1, 1, .9)) for k in range(11)])
    ex = x1 - .2; hot('eggs', *H.basket((ex, BY + .21, zq), wk, .12, .08), *[PM.ico(.024, (ex + .055 * math.cos(k * 2.4) * (k % 3) / 2, BY + .21 + .055 * math.sin(k * 2.4) * (k % 3) / 2, zq + .085 + .02 * (k % 2)), egg, 2, (1, 1, 1.28)) for k in range(9)])
    # hung from hooks in the ceiling: a ham, and a string of sausages
    import house_props2 as HP
    hot('ham', *HP.ham(-.55, -.1, 2.5, False), PM.rod((-.55, -.1, Hh), (-.55, -.1, 2.47), .004, iron, 6)); sg = mat('sausage', (.38, .13, .09), rough=.4, coat=.3); sx_, sy_ = 1.2, -.3
    P = [(sx_ + .11 * math.sin(t * math.pi), sy_, 2.62 - .5 * math.sin(t * math.pi) ** .8 * (1 if t < .5 else 1)) for t in np.linspace(0.02, .98, 13)]; hot('sausages', PM.rod((sx_, sy_, Hh), (sx_, sy_, 2.62), .004, iron, 6), *[PM.rod(tuple(Vector(a).lerp(Vector(b), .08)), tuple(Vector(a).lerp(Vector(b), .92)), .017, sg, 8) for a, b in zip(P, P[1:])])
    on = mat('onionskin', (.4, .17, .06), rough=.35, coat=.35, tex=T['woodv'], scale=9, amt=.35); ga = mat('garlicskin', (.62, .57, .48), rough=.6, tex=T['woodv'], scale=9, amt=.25)
    hot('rail', box((1.3, .022, .05), (-.28, FY - .012, 2.2), shelf, .005)); [hot('onions', *H.plait((x, FY - .05, 2.19), n, m, twine, .03 if g else .038, k + 5, bool(g), .042 if g else .054)) for k, (x, m, n, g) in enumerate(((-.75, on, 9, 0), (-.35, ga, 9, 1), (.1, on, 8, 0)))]
    # ---- south, between the shaft and the kitchen's door: a cupboard with a cold slate top, and the dining room's china over it
    cx0, cx1 = -1.0, .53; cw = cx1 - cx0; hot('cupboard', *PF.panel_case((cw, .44, .86), ((cx0 + cx1) / 2, FY - .235, 0), math.pi, cream, cream, 3, 1, 'doors', brass, 0, .08), box((cw + .03, .5, .03), ((cx0 + cx1) / 2, FY - .255, .875), slate, .006))
    w = CH.ware(); zc = .891
    for z in (1.3, 1.68): hot('chinashelves', box((cw, .24, .026), ((cx0 + cx1) / 2, FY - .135, z), shelf, .004), box((cw, .012, .02), ((cx0 + cx1) / 2, FY - .225, z + .022), shelf, .002))
    for k in range(7): hot('china', *CH.plate((cx0 + .13 + k * .21, FY - .07, 1.313 + .125), .125, w, 1.32, -math.pi / 2))
    for k in range(6): hot('china', *CH.cup((cx0 + .14 + k * .25, FY - .14, 1.693), w, 1. + k))
    hot('china', *CH.teapot((cx0 + .3, FY - .22, zc), w, -1.2), *CH.jug((cx0 + .62, FY - .2, zc), w, -.6, .17)); hot('cheese', GL.turn([(0, 0, 1), (.15, 0, 1), (.155, .006), (.15, .014, 1), (0, .014, 1)], (cx1 - .35, FY - .27, zc), shelf, 26, 1, 'board'), GL.turn([(0, 0, 1), (.09, 0, 1), (.095, .02), (.09, .07), (0, .075, 1)], (cx1 - .37, FY - .27, zc + .014), mat('cheesewax', (.55, .42, .12), rough=.5), 20, 2, 'cheese'), GL.turn([(.14, 0, 1), (.142, .01), (.12, .12), (.03, .17), (.014, .175, 1), (.016, .19), (.0, .196, 1)], (cx1 - .37, FY - .27, zc + .014), GL.glass_m('clearglass-dome', (.62, .68, .66)), 26, 2, 'dome'))
    # ---- the dumbwaiter's shaft, cased in boards, in the south-east corner; a little door to its works
    bd = mat('shaftboards', (.44, .4, .3), rough=.55, coat=.15, tex=T['woodv'], scale=2.4, amt=.18); sx0, sx1, sy = LX, -1.02, FY - .52
    shell.append(box((sx1 - sx0, FY - sy, Hh), ((sx0 + sx1) / 2, (sy + FY) / 2, Hh / 2), bd, 0)); hot('shaft', box((.42, .016, .5), ((sx0 + sx1) / 2, sy - .008, 1.35), cream, .006), box((.34, .01, .42), ((sx0 + sx1) / 2, sy - .018, 1.35), cream, .012), PM.ico(.014, ((sx0 + sx1) / 2 + .16, sy - .03, 1.35), brass, 2))
    hot('shaft', plane_img(label_png('DUMBWAITER', 'keep shut', bg=(176, 136, 64), fg=(50, 30, 10), w=300, h=110), .22, .08, ((sx0 + sx1) / 2, sy - .0015, 1.72), (math.pi / 2, 0, 0), name='label-shaft', rough=.35))
    # ---- a step stool; the light
    st = [box((.34, .26, .024), (-.6, -.52, .44), shelf, .005), box((.34, .2, .022), (-.6, -.38, .22), shelf, .005)] + [box((.022, .4, .44), (-.6 + sx, -.45, .22), shelf, .004) for sx in (-.16, .16)]; hot('stool', *st)
    bg = glow('glow_electric_bulb', (1, .86, .6), (1, .8, .5), 5.); zc_ = Hh - .001; hot('light', *V.bulb_drop(.3, 0, zc_, 2.3, bg, porc, flex, brass), PM.rod((.34, 0, 2.39), (.34, 0, 1.95), .0012, flex, 5), PM.ico(.01, (.34, 0, 1.94), porc, 1)); light('L_electric0', (.3, 0, 2.34), 46, (1, .8, .52), .03)
    hot('wires', *V.knob_line([(KX - KW / 2 - .22, FY, 1.5, (0, -1, 0)), (KX - KW / 2 - .22, FY, 2.3, (0, -1, 0)), (KX - KW / 2 - .22, FY, 3.1, (0, -1, 0))], porc, flex), *V.knob_line([(KX - KW / 2 - .22, FY - .1, zc_, (0, 0, -1)), (.34, 0, zc_, (0, 0, -1))], porc, flex), *K.switch((KX - KW / 2 - .22, FY - .001, 1.4), (0, -1, 0), porc, brass))
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for i, m in enumerate(o.data.materials): assert m, o.name
    import roombake as RB
    M_ = type('M', (), {'HOT': HOT}); boxes_from_hot(M_, skip=('wires', 'rail', 'westshelves', 'chinashelves')); finish(shell, None)


if __name__ == '__main__':
    main(build, __doc__)
