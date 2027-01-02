"""The dining room (1 Jan 2027): a new room, asked for by Marie on 28 Dec. Peacock and palm; a long table laid for ten; "maximalist Victorian, but right for a dining room"; no games table.

17 ft from the library passage to the glasshouse, 19 ft 8 long, 11 ft 2 high, between the hall's west lobby and the hidden stair. What is made for it is in tools/props_dining.py.
    +y  WEST   the fire, under a tall mirror; the peacock on his pedestal to the right of it            -y  EAST   the door to the hall's lobby (x = 2.0), a palm, two pictures
    +x  NORTH  the sideboard                                                                       -x  SOUTH  the window into the glasshouse (y = 1.9), a palm, the pantry's door (y = -2.1)

Light, one bake each: `gas` (the gasolier, low over the table), `candle` (the two candelabra), `fire`, `sconce` (two brackets by the chimney glass), `sky` (the day, as it comes through the
glasshouse: there is no street outside this window, so no `win`).

    python3 tools/dining_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
from math import pi as PI
import props_dining as DN
import props_medium as PM
import props_glass as GL
import props_china as CH
import props_cosy as PC
import props_furniture as PF
import props_glasshouse as PG
import props_hearth as H
import props_vault as V

W, D, Hh = 5.2, 6.0, 3.4; LX, RX, BY, FY = -2.6, 2.6, -3., 3.
SOURCES = ('gas', 'candle', 'fire', 'sconce', 'sky')
DX, DW, DH = 2.0, .95, 2.2                                                 # the door to the hall's lobby, in the back wall
PY, PW = -2.1, .85                                                        # the pantry's door, in the left wall
WY, WW, WS, WH = 1.9, 1.3, 1.05, 1.6                                       # the window into the glasshouse
TL, TW, TH, TY = 3.3, 1.14, .75, -.1                                       # the table, long along y
STANDS = {'door': ((1.62, -2.5, 1.55), (-.5, 2.4, 1.05), 70), 'fire': ((-1.35, 2.1, 1.5), (1.2, -2.6, 1.05), 70), 'sideboard': ((1.25, .35, 1.5), (2.6, .35, 1.2), 72), 'window': ((.9, 2.3, 1.5), (-2.6, 1.95, 1.4), 66), 'pantry': ((-1.7, -2.1, 1.5), (1.4, 1.5, 1.05), 70), 'peacock': ((1.15, 1.45, 1.5), (2.1, 2.35, 1.2), 66), 'table': ((1.28, -1.2, 1.55), (-.25, .35, .85), 66)}
TAPS = {'door': [DX - DW / 2 - .1, DX + DW / 2 + .1, BY - .1, BY + .15, 0, 2.3], 'pantrydoor': [LX - .1, LX + .15, PY - PW / 2 - .1, PY + PW / 2 + .1, 0, 2.3], 'window': [LX - .1, LX + .1, WY - WW / 2, WY + WW / 2, WS, WS + WH], 'fire': [-.42, .42, 2.5, 2.9, .05, .8], 'mantel': [-1.1, 1.1, 2.5, 3.0, 1.06, 1.22]}
SOLID = {'round': [[-2.08, .62, .33], [-2.1, 2.56, .3], [2.02, 2.42, .34]], 'box': [[-1.08, 1.08, -1.78, 1.58], [-.32, .32, -2.28, -1.7], [-.32, .32, 1.5, 2.06], [2.0, 2.6, -.75, 1.45], [-1.1, 1.1, 2.3, 3.], [1.75, 2.3, 1.72, 2.5], [-2.6, -2.3, -1.35, .1], [.45, 1.2, -3., -2.52]]}
FINER = (('picture', 2.2), ('china', 1.8), ('silver', 1.5), ('feather', 1.3), ('label', 2.5), ('pea', 1.5), ('damask', 1.2), ('hidden', .2))
EYES = [(1.3, -1.0, 1.5), (1.3, .3, 1.5), (1.3, 1.6, 1.5), (-1.4, -1.0, 1.5), (-1.4, .3, 1.5), (-1.3, 1.5, 1.5), (0, 2.1, 1.5), (0, -2.4, 1.5), (1.4, .8, 1.2), (1.2, 2.0, 1.1), (-1.6, 1.2, 1.3)]
setup('dining', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', extra={'name': 'The dining room', 'thrift': True, 'eyes': EYES})


def build():
    s = reset(); T = gen_textures(); HOT.clear(); rnd = random.Random(1911); PG_ = PG.greens(T)
    eb = mat('ebonized', (.032, .022, .018), rough=.28, tex=T['woodv'], scale=1, amt=.4, coat=.6); ebf = mat('ebonizedflat', (.036, .024, .019), rough=.28, tex=T['wood'], scale=1, amt=.4, coat=.6); mah = mat('mahogany', (.13, .042, .022), rough=.25, tex=T['wood'], scale=1, amt=.4, coat=.75); mahv = mat('mahoganyv', (.13, .042, .022), rough=.28, tex=T['woodv'], scale=1, amt=.4, coat=.7); carve = mat('mahcarved', (.1, .032, .017), rough=.35, tex=T['woodv'], scale=2.5, amt=.3, coat=.5)
    brass = mat('brass', (.62, .43, .17), rough=.28, metal=.8, tex=T['scratch'], scale=4, amt=.2); silver = mat('silverplate', (.66, .65, .62), rough=.17, metal=.7, tex=T['scratch'], scale=5, amt=.12); iron = mat('iron', (.05, .048, .047), rough=.5, metal=.4); soil = mat('gh-soil2', (.045, .032, .024), rough=1)
    wall = img_wall_mat(DN.paper(), 1 / .82, rough=.8); ceil = img_floor_mat(DN.ceiling(), 1 / 1.1, rough=.75, coat=0.); floor = imgmat('dinfloor', H.boards_png('dinfloor', W, D, ((96, 62, 36), (84, 52, 30), (108, 72, 42)), .13, seed=12), rough=.32)
    shell0 = set(bpy.data.objects); room_shell_gaps(W, D, Hh, wall, eb, floor, ceil, ebf, dado=.95, rail=2.62, gaps={'back': [(DX - DW / 2 - .09, DX + DW / 2 + .09, DH + .11)], 'left': [(PY - PW / 2 - .09, PY + PW / 2 + .09, DH + .11), (WY - WW / 2, WY + WW / 2, WS + WH)]}); sh = [o for o in bpy.data.objects if o not in shell0]
    for o in sh:                                                             # the floor is a picture laid once across the room, not a tile
        if o.data.materials and o.data.materials[0] == floor:
            l = o.data.uv_layers.active or o.data.uv_layers.new()
            for lp in o.data.loops: c = o.matrix_world @ o.data.vertices[lp.vertex_index].co; l.data[lp.index].uv = ((c.x - LX) / W, (c.y - BY) / D)
    sh += [box((.1, WW, WS), (LX - .05, WY, WS / 2), wall, 0), box((.03, WW, .95), (LX + .015, WY, .475), eb, .004), box((.05, WW, .18), (LX + .025, WY, .09), ebf, .006), box((.06, WW, .05), (LX + .03, WY, .95), ebf, .01)] + [box((.02, WW / 2 - .12, .57), (LX + .035, WY + q * WW / 4, .515), eb, .012) for q in (-1, 1)]
    fz = imgmat('frieze', DN.frieze(), rough=.75); fh = .52; z0, z1 = 2.64, 2.64 + fh; k_ = fh / .42                        # the frieze, a hand's breadth under the cornice
    sh += [V._face('friezeN', [[(LX + .004, y0 * 1., z0), (LX + .004, y0 + 1., z0), (LX + .004, y0 + 1., z1), (LX + .004, y0, z1)] for y0 in np.arange(-3, 3, 1.)], fz, lambda p: (p[1] / k_, (p[2] - z0) / fh), lambda c: Vector((1, 0, 0))), V._face('friezeS', [[(RX - .004, y0, z0), (RX - .004, y0 + 1., z0), (RX - .004, y0 + 1., z1), (RX - .004, y0, z1)] for y0 in np.arange(-3, 3, 1.)], fz, lambda p: (p[1] / k_, (p[2] - z0) / fh), lambda c: Vector((-1, 0, 0)))]
    sh += [V._face('friezeF', [[(x0, FY - .004, z0), (x0 + 1.04, FY - .004, z0), (x0 + 1.04, FY - .004, z1), (x0, FY - .004, z1)] for x0 in np.arange(-2.6, 2.59, 1.04)], fz, lambda p: (p[0] / k_, (p[2] - z0) / fh), lambda c: Vector((0, -1, 0))), V._face('friezeB', [[(x0, BY + .004, z0), (x0 + 1.04, BY + .004, z0), (x0 + 1.04, BY + .004, z1), (x0, BY + .004, z1)] for x0 in np.arange(-2.6, 2.59, 1.04)], fz, lambda p: (p[0] / k_, (p[2] - z0) / fh), lambda c: Vector((0, 1, 0)))]
    hot('rose', GL.turn([(0, .0, 1), (.1, .004), (.14, .03), (.3, .02), (.33, .045), (.46, .03), (.5, .07, 1)], (0, TY, Hh - .07), mat('ceilrose', (.42, .38, .28), rough=.7), 48, 3, 'rose'))
    # ---- the doors
    hot('doorleaf', *door(BY, 'x', DX, DW, DH, eb, ebf, brass, 'door_')); hot('pantryleaf', *door(LX, 'y', PY, PW, DH, eb, ebf, brass, 'pantry_')); [HOT.pop(k, None) for k in ('door_', 'pantry_')]
    # ---- the window: the glasshouse is on the other side, and it shows as leaves against the light
    gl = glow('glow_sky_glasshouse', (.3, .42, .3), (.72, 1., .74), 1.0, rough=.4); g = box((.01, WW, WH), (LX - .085, WY, WS + WH / 2), gl, 0); g.visible_shadow = False; lf = mat('leafshadow', (.012, .03, .014), rough=.8); Gp = PG.Green(); M2 = dict(PG_); M2['palm'] = M2['palm2'] = M2['stem'] = lf
    wn = [g, box((.14, WW + .2, .05), (LX + .0, WY, WS - .02), ebf, .008)] + [box((.05, .06, WH), (LX - .03, WY + q * (WW / 2 - .03), WS + WH / 2), ebf, .004) for q in (-1, 1)] + [box((.05, WW, .055), (LX - .03, WY, z), ebf, .004) for z in (WS + .028, WS + WH / 2, WS + WH - .028)] + [box((.03, .025, WH), (LX - .03, WY + q * WW / 6, WS + WH / 2), ebf, .002) for q in (-1, 1)]
    for o in wn[3:]: o.location.x += .002 * (wn.index(o) % 3)
    for (y, z, az, L_) in ((1.45, 1.0, 1.9, .8), (1.6, 1.02, 1.5, .95), (2.35, 1.0, 1.2, .9), (2.2, 1.0, 1.75, .8), (1.9, 1.0, 1.4, .6)):
        P = PG.arc((LX - .062, y, z), PI / 2 if az < 1.6 else -PI / 2, L_, 1.35, -.2, 9); Gp.tube(lf, P, .004, .002, 4)
        for i in range(2, 10): q = P[i - 1]; tg = (P[i] - P[i - 1]).normalized(); [Gp.leaf(lf, q, Vector((0, tg.y * .5 + sg * tg.z * .9, tg.z * .5 - sg * tg.y * .9 - .2)), .16 * math.sin(PI * i / 10.5) + .03, .012, .001, up=Vector((1, 0, 0))) for sg in (-1, 1)]
    hot('windowframe', *wn, *Gp.done('shadowleaf')); sky_light((LX + .12, WY, WS + WH / 2), (0, -PI / 2, 0), WW, WH, 70, 'L_sky0')
    vel = PC.cloth('peavelvet', (lambda p: p)(DN._save((lambda s_: ([s_.put(lambda c: PA_leaf(c), x, y) for x, y in ((.25, .25), (.75, .75))], s_)[1])(DN.PA.Sheet('#123f47', 1, 1)), 'velvet')) if False else V.wool_png(), rough=.95, sheen=.5) if False else mat('peavelvet', (.012, .095, .11), rough=.95, sheen=.5, tex=T['nap'], scale=3, amt=.4)
    fo = folds(LX, (WY, WW, WS, WH), vel, .34, 7, .03, .13); hot('curtain', *fo); pz = WS + WH + .2; hot('curtain', PM.rod((LX + .13, WY - WW / 2 - .5, pz), (LX + .13, WY + WW / 2 + .36, pz), .018, brass, 12), *[PM.ico(.036, (LX + .13, y, pz), brass, 2) for y in (WY - WW / 2 - .5, WY + WW / 2 + .36)]); gf = mat('goldfringe', (.42, .29, .09), rough=.7, sheen=.3)
    hot('curtain', *[CH.tube([(LX + .08 + .09 * math.sin(a), WY + q * (WW / 2 + .28) + .17 * math.cos(a), 1.12 - .03 * math.sin(a)) for a in np.linspace(0, PI, 14)], [.011] * 3, gf, 8, 'tieback') for q in (-1, 1)])
    # ---- the fire: a green marble chimneypiece under a tall glass
    marb = mat('greenmarble', (.035, .085, .062), rough=.16, tex=T['marble'] if 'marble' in T else T['plaster'], scale=1.1, amt=.7, coat=.7); tile = mat('peatile', (.02, .17, .19), rough=.1, coat=.9); mp = PF.mantelpiece((0, FY - .17, 0), 0, marb, 1.9, 1.22, .34, (.8, .78), tile, iron, brass); hot('mantel', *mp); em = glow('glow_fire_embers', (1, .34, .07), (1, .34, .07), 4.); r_ = random.Random(6)
    co = [PM.ico(r_.uniform(.03, .05), (r_.uniform(-.27, .27), FY - .2 + r_.uniform(-.05, .05), .2 + r_.uniform(0, .07)), em if k % 3 else mat('coal', (.02, .018, .017), rough=.8), 1, (1, .8, .7), .3, k) for k in range(30)]; [setattr(o, 'visible_shadow', False) for o in co]; hot('fire_', *co); HOT.pop('fire_'); light('L_fire', (0, FY - .32, .38), 46, (1, .45, .16), .1)
    mir = mat('chimneyglass', (.8, .82, .84), metal=1, rough=.04); gm = box((1.3, .012, 1.42), (0, FY - .052, 2.02), mir, 0); gilt = mat('giltframe', (.5, .34, .1), rough=.32, metal=.6, tex=T['plaster'], scale=5, amt=.3); hot('mirrorframe', *[box((.1, .06, 1.58), (q * .69, FY - .03, 2.02), gilt, .014) for q in (-1, 1)], *[box((1.48, .062, .1), (0, FY - .031, z), gilt, .014) for z in (1.28, 2.76)], *[PM.ico(.03, (q * .69 + 0, FY - .066, 1.4 + .155 * k), gilt, 1, (1, .5, 1.2)) for q in (-1, 1) for k in range(9)])
    Fg = (gilt, mat('featheyeg', (.08, .24, .1), rough=.5), mat('featheyet', (.02, .22, .24), rough=.4, coat=.3), mat('featheyeb', (.01, .02, .13), rough=.35, coat=.4), mat('feathbarb', (.07, .14, .04), rough=.6)); qm = mat('quillm', (.5, .44, .3), rough=.6); w_ = CH.ware()
    for q in (-1, 1): hot('vase', *CH.ginger_jar((q * .72, FY - .2, 1.245), w_, .22) if False else [GL.turn([(.035, 0, 1), (.045, .01), (.03, .03), (.06, .1), (.066, .16), (.04, .21), (.03, .235), (.042, .25, 1), (.03, .248, 1)], (q * .74, FY - .2, 1.245), mat('peaglaze', (.015, .13, .15), rough=.08, coat=1.), 26, 3, 'vase')], *DN.vase_feathers((q * .74, FY - .2, 1.47), .62, 9, (0, -1), 3 + q, qm, Fg, .5))
    hot('clock', *PM.slate_clock((0, FY - .2, 1.245), 0, 8, 0))
    gs = glow('glow_sconce_shade', (.9, .74, .5), (1, .74, .44), 2.6); [hot('sconce', *sconce((q * 1.3, FY - .0, 1.86), (0, -1), brass, gs, 'L_sconce%d' % k, 18)) for k, q in enumerate((-1, 1))]
    # ---- the gasolier, low over the table
    gb = glow('glow_gas_globe', (.95, .82, .6), (1, .76, .46), 3.2); bf = set(bpy.data.objects); gasolier((0, TY, 2.16), brass, gb, Hh - .03, 5, .46, 30, 'gas'); hot('gasolier', *[o for o in bpy.data.objects if o not in bf and o.type == 'MESH'], *[CH.tube(CH.smooth([(0, TY, 2.34), (.2 * math.cos(a), TY + .2 * math.sin(a), 2.28), (.46 * math.cos(a), TY + .46 * math.sin(a), 2.06)], 6), [.007, .006, .006], brass, 7, 'scroll') for a in [PI / 2 + k * 2 * PI / 5 for k in range(5)]], GL.turn([(.0, 0, 1), (.02, .01), (.035, .04), (.02, .08), (.012, .1, 1)], (0, TY, 1.95), brass, 20, 2, 'drop'))
    # ---- the carpet and the table
    rp = DN.rug(3.9, 4.9); hot('carpet', plane_img(rp, 3.9, 4.9, (-.05, TY + .05, .006), (0, 0, 0), name='carpet', rough=.95)); place = PM.place
    hot('tablelegs', *place(DN.long_table(TL, TW, TH, mah, brass), (0, TY, 0))); da = mat('damaskfall', (.6, .565, .47), rough=.9, sheen=.3, tex=T['nap'], scale=6, amt=.15); ct = DN.cloth(TL, TW, TH, da); dt = plane_img(DN.damask_png(TW, TL), TW + .008, TL + .008, (0, 0, TH + .0055), (0, 0, 0), name='damasktop', rough=.85); hot('table', *place(ct + [dt], (0, TY, 0)))
    ZT = TH + .006; cg = GL.glass_m('clearglass', (.66, .7, .68)); lin = mat('napkinlinen', (.72, .69, .6), rough=.95); wine = GL.liquid_m('liq-claret', (.2, .01, .02), (.5, .05, .07)); seats = [(q * TW / 2, TY + y, q * PI / 2) for y in (-1.14, -.38, .38, 1.14) for q in (-1, 1)] + [(0, TY - TL / 2, 0), (0, TY + TL / 2, PI)]
    for k, (x, y, a) in enumerate(seats):
        f = lambda u, v, x=x, y=y, a=a: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), ZT); p = f(0, .19); hot('places', *CH.plate(p, .128, w_, segs=22), *CH.plate((p[0], p[1], p[2] + .0175), .09, w_, segs=20))
        for u, kd in ((-.165, 'fork'), (-.195, 'fork'), (.163, 'knife'), (.195, 'spoon')): c_ = f(u, .17); hot('places', *DN.cutlery(c_[0], c_[1], a, silver, kd, ZT))
        c_ = f(.17, .36); hot('glasses', *GL.wineglass(c_, cg, .165, .036, wine if k in (3, 8) else None, 'rummer', False, 14)); c_ = f(.1, .385); hot('glasses', *GL.wineglass(c_, cg, .12, .028, None, 'sherry', False, 12))
        if k != 9: c_ = (p[0], p[1], p[2] + .03); hot('napkins', *DN.napkin(c_, a + .1 * math.sin(k * 5), lin))
    fruit = (mat('peachskin', (.62, .28, .1), rough=.7, sheen=.4), mat('grapeskin', (.07, .02, .07), rough=.3, coat=.4), mat('pomskin', (.34, .04, .04), rough=.4, coat=.2), None, mat('plumskin', (.08, .025, .09), rough=.5)); ep = DN.epergne((0, TY, ZT), silver, cg, fruit, rnd); hot('epergne', *ep, *DN.vase_feathers((0, TY, ZT + .42), .42, 7, (.5, -.9), 11, qm, Fg, .7))
    fm = glow('glow_candle_flame', (1, .74, .36), (1, .62, .26), 9.); wax = mat('wax', (.76, .7, .55), rough=.45)
    for k, y in enumerate((-.78, .78)):
        o, at = DN.candelabra((0, TY + y, ZT), silver, wax, fm, 5, .44); hot('candelabra', *o); light('L_candle%d' % k, (0, TY + y, ZT + .62), 26, (1, .62, .28), .1)
    hot('cloche', *DN.cloche((.0, TY + 1.2, ZT), silver, .15)); im = DN.Image.new('RGB', (360, 220), (222, 212, 184)); d_ = DN.ImageDraw.Draw(im); d_.rectangle((9, 9, 350, 210), outline=(150, 112, 50), width=4); d_.text((180, 108), 'Reserved', font=GL.FELL('i', 74), fill=(40, 24, 34), anchor='mm'); cp = (.37, TY + TL / 2 - .1, ZT + .0); hot('placecard', plane_img(PM.put(PM.old(im, 2), 'reserved'), .09, .055, (cp[0], cp[1] - .012, cp[2] + .028), (PI / 2 - .22, 0, PI), name='label-reserved', rough=.95), box((.09, .002, .056), (cp[0], cp[1] - .016, cp[2] + .0285), mat('cardstock', (.66, .6, .46), rough=.95), 0, rot=(-.22, 0, 0)))
    hide = mat('seathide', (.014, .062, .056), rough=.5, tex=T['nap'], scale=3, amt=.35, coat=.3)
    for k, (x, y, a) in enumerate(seats):
        out = .2 if k != 5 else .42; n = Vector((-math.sin(a), math.cos(a))) ; c = (x - n.x * out, y - n.y * out, 0); hot('chairs' if k < 8 else 'headchair' if k == 9 else 'footchair', *DN.dining_chair(c, a + PI + (.0 if k != 5 else -.5), mahv, hide, brass, k > 7))
    # ---- the sideboard and what is on it; the peacock
    smir = mat('sideboardglass', (.8, .82, .84), metal=1, rough=.14); hot('sideboard', *DN.sideboard((RX - .03, .35, 0), -PI / 2, mah, carve, marb, brass, smir)); zs = .893; sx = RX - .32
    hot('tureen', GL.turn([(.06, 0, 1), (.075, .006), (.05, .03), (.11, .07), (.15, .13), (.14, .175), (.152, .185, 1), (.13, .2), (.07, .25), (.02, .265), (.014, .28), (.026, .295), (0, .31, 1)], (sx, .35, zs), w_['jar'], 34, 3, 'tureen'), *[PM.torus(.03, .008, (sx + .0, .35 + q * .165, zs + .135), w_['glaze'], rot=(0, PI / 2, 0), seg=16, minor=6) for q in (-1, 1)])
    for k, y in enumerate((-.32, -.14)): hot('decanters', *GL.cart_glass(('sherry', 'whiskey')[k] if False else 'sherry', (sx - .02 * k, y, zs), PI, brass) if False else [GL.turn([(.05, 0, 1), (.056, .005), (.058, .08), (.045, .13), (.018, .17), (.016, .215), (.026, .225, 1), (.018, .226, 1)], (sx - .03 * k, y, zs), cg, 22, 3, 'decanter'), GL.drink([(.05, 0, 1), (.056, .005), (.058, .08), (.045, .13)], .1 - .04 * k, (sx - .03 * k, y, zs), wine if k else GL.liquid_m('liq-sherry', (.45, .2, .04), (.8, .5, .16)), segs=18), *GL.stopper('ball', .02, (sx - .03 * k, y, zs + .222), cg)])
    for k in range(4): hot('decanters', *GL.wineglass((sx - .1 - .03 * (k % 2), -.02 + .07 * k - .25, zs), cg, .11, .027, None, 'sherry', False, 12))
    hot('platepile', *[o for k in range(6) for o in CH.plate((sx - .04, .9, zs + .012 * k), .125, w_, segs=22)], *[o for k in range(3) for o in CH.plate((RX - .09, .8 + .28 * k - .28, zs + .66 if False else zs + .545), .0, w_)] if False else []); ps = [CH.plate((RX - .15, .35 + q * .97, zs + .535 + .125), .11, w_, 1.3, PI, 24) for q in (-1, 1)]; hot('platepile', *[o for p in ps for o in p], *[o for q in (-1, 1) for o in CH.ginger_jar((RX - .17, .35 + q * .97, zs + 1.015), w_, .24)])
    ped = (2.02, 2.42); ph = 1.02; hot('peacock', GL.turn([(.2, 0, 1), (.21, .03), (.17, .07), (.12, .1), (.1, .2), (.12, .5), (.13, .8), (.11, .88), (.18, .93), (.21, .96), (.215, ph, 1), (0, ph, 1)], (*ped, 0), marb, 30, 3, 'pedestal'), *DN.peacock((ped[0], ped[1], ph), PI + .12, ph))
    im = DN.Image.new('RGB', (420, 130), (150, 112, 48)); d_ = DN.ImageDraw.Draw(im); d_.text((210, 62), 'LORD BYRON', font=GL.FELL('r', 62), fill=(36, 22, 10), anchor='mm'); hot('peacock', plane_img(PM.put(im, 'byron'), .13, .04, (ped[0] - .134, ped[1] - .0, .62), (PI / 2, 0, -PI / 2), name='label-byron', rough=.35))
    # ---- palms, and a console for the plates on the left wall
    for k, (x, y, lean_) in enumerate(((-2.08, .62, -.2), (-2.1, 2.56, -.9))):
        G_ = PG.Green(); gz = mat('jardglaze', (.02, .15, .15), rough=.1, coat=1.); hot('palm', *DN.plant_stand((x, y, 0), .2, .52, mahv), *DN.jardiniere((x, y, .52), .2, .3, gz, soil)); PG.palm(G_, PG_, (x, y, .79), 9 - 2 * k, 1.25 - .2 * k, random.Random(k + 4), lean=lean_, cane=.35, fan=5.6); hot('palm', *G_.done('palm%d' % k))
    hot('gong', *DN.gong((.82, -2.74, 0), mahv, brass, gf, mat('gongfelt', (.16, .02, .03), rough=1, sheen=.5)))
    hot('wallplates', *[o for x, z, r_ in ((.82, 2.14, .15), (.5, 1.78, .115), (1.14, 1.78, .115), (.82, 1.5, .1)) for o in PM.place(CH.plate((0, 0, 0), r_, w_, 0, 0, 26), (x, BY + .03, z), 0, (-PI / 2, 0, 0))])
    cy = -.62; hot('console', box((.28, 1.3, .03), (LX + .19, cy, .88), marb, .008), box((.24, 1.22, .09), (LX + .17, cy, .82), mah, .006), *[CH.tube(CH.smooth([(LX + .27, cy + q * .52, .78), (LX + .3, cy + q * .55, .6), (LX + .2, cy + q * .52, .3), (LX + .26, cy + q * .53, .02)], 6), [.03, .026, .018, .026], carve, 9, 'console') for q in (-1, 1)]); hot('tantalus', *[o for q in (-1, 0, 1) for o in CH.plate((LX + .085, cy + q * .36, .895 + .125), .12, w_, 1.3, 0, 24)], *CH.teapot((LX + .22, cy + .1, .895), w_, .6), *CH.jug((LX + .2, cy - .22, .895), w_, .4))
    s['info'] = json.dumps({'spots': {}}); M_ = type('M', (), {'HOT': HOT}); boxes_from_hot(M_, skip=('doorleaf', 'pantryleaf', 'windowframe', 'tablelegs', 'rose', 'mantel')); gm.name = 'mirror'; finish(sh, gm)


if __name__ == '__main__':
    main(build, __doc__)
